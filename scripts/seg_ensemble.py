"""Score the proposed segmentation (4-model hflip-TTA mean) and each model alone, fold by fold.

Usage:
    python scripts/seg_ensemble.py --split validation [--device cpu]
    python scripts/seg_ensemble.py --split test       # once, after the validation check

Inference only, from each run's ``best.pt`` and ``config.yaml`` (``busbra.seg_ensemble``).
For every fold and model the plain and the hflip-TTA predictions are scored at the
original image size, then the ensemble. ``validation`` writes
``<tables>/validation_per_fold.csv``; ``test`` additionally writes one ``seg_ensemble``
run per fold (run.json, predictions.csv, metrics.json) and its masks under
``pred_masks/seg_ensemble/fold_N``. Nothing existing is overwritten.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import torch
from torch.utils.data import DataLoader

from busbra.data.artifacts import save_prediction_masks
from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import load_metadata, read_mask
from busbra.data.splits import make_fold_split
from busbra.data.transforms import build_transforms
from busbra.experiment import OUTPUTS_DIR, create_run, save_run_results
from busbra.paths import PROCESSED_DIR, TABLES_DIR, data_root
from busbra.seg_ensemble import (
    ENSEMBLE_MODELS,
    FALLBACK_MODEL,
    apply_empty_fallback,
    find_run,
    load_model,
    mean_probs,
    predict_probs,
)
from busbra.segmentation import evaluate_images

EXPERIMENT = "seg_ensemble"
SUMMARY_KEYS = ("dice", "iou", "hd95", "hd95_undefined", "dice_below_0_5", "n_images")


def _shared(cfgs: dict[str, dict]) -> dict:
    """Settings every model must share for one loader and a valid letterbox-space mean."""
    values = {
        "image_size": {int(c["data"]["image_size"]) for c in cfgs.values()},
        "preprocessing": {c["data"].get("preprocessing") or "none" for c in cfgs.values()},
        "seed": {int(c.get("seed", 42)) for c in cfgs.values()},
        "val_fraction": {float(c["data"].get("val_fraction", 0.15)) for c in cfgs.values()},
        "threshold": {float((c.get("eval") or {}).get("threshold", 0.5)) for c in cfgs.values()},
        "keep_largest": {bool((c.get("eval") or {}).get("keep_largest_component", True)) for c in cfgs.values()},
    }
    for key, found in values.items():
        if len(found) != 1:
            raise ValueError(f"Ensemble models disagree on {key}: {sorted(found)}")
    return {key: found.pop() for key, found in values.items()}


def _row(fold: int, method: str, summary: dict, n_fallback: int = 0) -> dict:
    return {"fold": fold, "method": method, **{k: summary[k] for k in SUMMARY_KEYS}, "n_fallback": n_fallback}


def run_split(
    split_name: str,
    folds: list[int],
    device: str,
    outputs: Path,
    processed_root: Path,
    tables_dir: Path,
    *,
    root: Path | None = None,
    metadata: pd.DataFrame | None = None,
) -> pd.DataFrame:
    if split_name not in ("validation", "test"):
        raise ValueError("split must be 'validation' or 'test'.")
    table = Path(tables_dir) / f"{split_name}_per_fold.csv"
    targets = [table]
    if split_name == "test":
        targets += [Path(processed_root) / "pred_masks" / EXPERIMENT / f"fold_{f}" for f in folds]
    for target in targets:
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite {target}")
    root = Path(root) if root is not None else data_root()
    metadata = metadata if metadata is not None else load_metadata(root)
    use_amp = device == "cuda"

    rows = []
    for fold in folds:
        runs = {name: find_run(outputs, name, fold) for name in ENSEMBLE_MODELS}
        loaded = {name: load_model(run, device) for name, run in runs.items()}
        shared = _shared({name: cfg for name, (_, cfg) in loaded.items()})
        split = make_fold_split(metadata, fold, val_fraction=shared["val_fraction"], seed=shared["seed"])
        frame = split.validation if split_name == "validation" else split.test
        any_cfg = next(iter(loaded.values()))[1]
        dataset = BUSBRADataset(
            frame, root, transform=build_transforms(any_cfg, train=False), channels=3,
            preprocessing=shared["preprocessing"], processed_root=processed_root,
        )
        loader = DataLoader(dataset, batch_size=16, shuffle=False, num_workers=0)
        truths = {image_id: read_mask(root, image_id) for image_id in frame["ID"]}
        hw = {image_id: mask.shape for image_id, mask in truths.items()}
        size, threshold, keep = shared["image_size"], shared["threshold"], shared["keep_largest"]

        tta_maps = {}
        for name, (model, _) in loaded.items():
            for tta in (False, True):
                probs = predict_probs(model, loader, device, use_amp, tta_hflip=tta)
                _, summary, _ = evaluate_images(probs, truths, size, threshold, keep)
                rows.append(_row(fold, f"{name}+tta" if tta else name, summary))
                if tta:
                    tta_maps[name] = probs
            del model
        ensemble, replaced = apply_empty_fallback(
            mean_probs([tta_maps[name] for name in ENSEMBLE_MODELS]), tta_maps[FALLBACK_MODEL],
            hw, size, threshold, keep,
        )
        per_image, summary, masks = evaluate_images(ensemble, truths, size, threshold, keep)
        rows.append(_row(fold, "ensemble", summary, len(replaced)))
        print(f"fold {fold} {split_name}: ensemble dice={summary['dice']:.4f} fallback={len(replaced)}", flush=True)

        if split_name == "test":
            record = {
                "experiment": EXPERIMENT,
                "models": list(ENSEMBLE_MODELS),
                "runs": {name: run.name for name, run in runs.items()},
                "tta_hflip": True,
                "fallback_model": FALLBACK_MODEL,
                **shared,
            }
            run_dir = create_run(EXPERIMENT, fold, record, shared["seed"], output_root=outputs)
            labels = frame.set_index("ID")["label"]
            per_image.insert(1, "fold", fold)
            per_image.insert(2, "label", per_image["ID"].map(labels).astype(int))
            save_prediction_masks(masks, experiment=EXPERIMENT, fold=fold, root=processed_root)
            save_run_results(
                run_dir,
                {**summary, "n_fallback": len(replaced), "fallback_ids": replaced, "n_test": len(frame)},
                per_image,
            )
        if device == "cuda":
            torch.cuda.empty_cache()

    result = pd.DataFrame(rows)
    table.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(table, index=False)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--split", choices=["validation", "test"], required=True)
    parser.add_argument("--folds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    parser.add_argument("--device", choices=["cpu", "cuda"], default=None)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--processed-root", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--tables-dir", type=Path, default=TABLES_DIR / "seg_ensemble")
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    args = parser.parse_args(argv)
    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    result = run_split(args.split, args.folds, device, args.outputs, args.processed_root, args.tables_dir, root=args.root)
    print(result.groupby("method")[["dice", "iou", "hd95"]].mean().round(4).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
