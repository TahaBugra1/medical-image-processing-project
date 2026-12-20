"""Train and evaluate one benign/malignant classification fold.

Usage:
    python -m busbra.train_cls --config configs/cls_r50_full.yaml --fold 1 [--trial] [--device cuda]

Early stopping and model selection use validation AUC; the decision threshold
(Youden J) is chosen on validation scores and applied unchanged to the test
fold, which is predicted once with the best weights. In ``--trial`` mode the
test fold is not touched at all (CLAUDE.md rule 3).

``data.input: roi`` trains on expert-mask ROIs and, besides the expert-ROI test
(``<experiment>``), evaluates the same model on ROIs cut from our segmentation
model's out-of-fold predicted masks (``<experiment>_predmask``). That run takes
its threshold from predicted-mask ROIs of the validation images; no retraining.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import time
from pathlib import Path
from typing import Any, Mapping

import albumentations
import pandas as pd
import timm
import torch
import yaml
from torch.utils.data import DataLoader, Dataset, get_worker_info

from busbra.data.artifacts import save_processed_predictions
from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import load_metadata
from busbra.data.roi import PRED_PREFIX, ROIDataset, build_roi_transforms, count_empty_masks
from busbra.data.splits import make_fold_split
from busbra.data.transforms import build_transforms
from busbra.experiment import OUTPUTS_DIR, _json_safe, create_run, save_run_results
from busbra.metrics import classification_metrics, youden_threshold
from busbra.models.classification import (
    build_classification_model,
    build_loss,
    param_groups,
    positive_weight,
)
from busbra.paths import PROCESSED_DIR, data_root
from busbra.preprocessing.cache import require_preprocessed
from busbra.train import build_scheduler, reseed_transform

INPUTS = ("full", "roi")
EXPERT = "expert"
PREDICTION_COLUMNS = ["ID", "patient_id", "fold", "label", "score", "prediction", "threshold"]


def _worker_init(worker_id: int) -> None:
    # Every DataLoader worker receives a pickled copy of the same Compose RNG state;
    # torch's per-worker seed differs per worker and follows the loader's seeded
    # generator, so augmentation stays distinct and reproducible.
    reseed_transform(get_worker_info().dataset, torch.initial_seed() % 2**32)


def make_loader(
    dataset: Dataset,
    *,
    batch_size: int,
    shuffle: bool,
    drop_last: bool,
    num_workers: int,
    seed: int,
    pin_memory: bool = False,
) -> DataLoader:
    """Seeded loader whose workers each reseed the dataset's augmentation RNG."""
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        drop_last=drop_last,
        num_workers=num_workers,
        # Spawned workers re-import the whole stack (~11 s each on Windows); keep them for
        # the loader's lifetime. _worker_init runs once per worker and its Compose RNG
        # keeps advancing across epochs, so augmentation stays distinct and reproducible.
        persistent_workers=num_workers > 0,
        worker_init_fn=_worker_init,
        generator=torch.Generator().manual_seed(seed),
        pin_memory=pin_memory,
    )


def _check_config(cfg: Mapping[str, Any]) -> None:
    """Reject options this trainer does not implement instead of silently ignoring them."""
    task = cfg.get("task")
    if task != "classification":
        raise ValueError(f"task={task!r}: busbra.train_cls only runs task: classification.")
    data = cfg["data"]
    if (cfg.get("eval") or {}).get("tta_hflip", False):
        raise ValueError("eval.tta_hflip is not implemented; set it to false.")
    if data.get("input") not in INPUTS:
        raise ValueError(f"data.input={data.get('input')!r}; expected one of {INPUTS}.")


def _require_pred_masks(frame: pd.DataFrame, experiment: str, processed_root: Path) -> None:
    """Fail before training, not after it, if a predicted mask this run will read is missing."""
    for image_id, fold5 in zip(frame["ID"], frame["fold5"]):
        path = processed_root / "pred_masks" / experiment / f"fold_{int(fold5)}" / f"{image_id}.png"
        if not path.is_file():
            raise FileNotFoundError(f"Predicted mask not found: {path}")


def _train_epoch(model, loader, loss_fn, optimizer, scheduler, scaler, device, use_amp) -> float:
    model.train()
    total, count = 0.0, 0
    for batch in loader:
        images = batch["image"].to(device, non_blocking=True)
        targets = batch["label"].to(device, non_blocking=True).float().unsqueeze(1)
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device, enabled=use_amp):
            logits = model(images)
        loss = loss_fn(logits.float(), targets)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        scheduler.step()
        total += float(loss.detach()) * len(images)
        count += len(images)
    return total / max(count, 1)


def _predict(model: torch.nn.Module, loader: DataLoader, device: str, use_amp: bool) -> pd.DataFrame:
    """One row per image: ID, patient_id, label, logit and malignancy score (sigmoid).

    Runs in fp32 (no autocast) and takes the sigmoid in float64: under fp16 the logits
    saturate and confident images tie at exactly 1.0, which breaks DeLong's tie handling.
    ``use_amp`` is kept for call-site symmetry with training.
    """
    model.eval()
    ids, patients, labels, logits = [], [], [], []
    with torch.no_grad():
        for batch in loader:
            out = model(batch["image"].to(device, non_blocking=True))
            logits.append(out.float()[:, 0].cpu())
            ids.extend(batch["ID"])
            patients.extend(int(p) for p in batch["patient_id"])
            labels.extend(int(y) for y in batch["label"])
    logit = torch.cat(logits)
    # float64 so the threshold (one of these scores) and the CSV round-trip compare exactly.
    return pd.DataFrame(
        {
            "ID": ids,
            "patient_id": patients,
            "label": labels,
            "logit": logit.double().numpy(),
            "score": torch.sigmoid(logit.double()).numpy(),
        }
    )


def _auc(frame: pd.DataFrame) -> float:
    return classification_metrics(frame["label"], (frame["score"] >= 0.5).astype(int), frame["score"])["auc"]


def _loss(frame: pd.DataFrame, loss_fn: torch.nn.Module, device: str) -> float:
    logits = torch.tensor(frame["logit"].to_numpy(), dtype=torch.float32, device=device).unsqueeze(1)
    targets = torch.tensor(frame["label"].to_numpy(), dtype=torch.float32, device=device).unsqueeze(1)
    return float(loss_fn(logits, targets))


def _test_results(val: pd.DataFrame, test: pd.DataFrame, fold: int) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Youden threshold from validation scores only, applied unchanged to the test fold."""
    threshold = youden_threshold(val["label"], val["score"])
    rows = pd.DataFrame(
        {
            "ID": test["ID"],
            "patient_id": test["patient_id"],
            "fold": fold,
            "label": test["label"].astype(int),
            "score": test["score"],
            "prediction": (test["score"] >= threshold).astype(int),
            "threshold": threshold,
        },
        columns=PREDICTION_COLUMNS,
    )
    metrics = classification_metrics(rows["label"], rows["prediction"], rows["score"])
    return rows, {**metrics, "val_auc": _auc(val)}


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(
        json.dumps(_json_safe(payload), indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )


def run_fold(
    cfg: dict,
    fold: int,
    *,
    trial: bool = False,
    root: Path | None = None,
    metadata: pd.DataFrame | None = None,
    output_root: Path = OUTPUTS_DIR,
    processed_root: Path | None = None,
    device: str | None = None,
) -> dict[str, Path]:
    """Train on the training folds, select on validation AUC, evaluate the test fold once.

    Returns experiment name -> run directory (two entries for ``data.input: roi``
    outside trial mode).
    """
    _check_config(cfg)
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("device='cuda' was requested but CUDA is not available; refusing to fall back to CPU.")
    roi = cfg["data"]["input"] == "roi"
    experiment = cfg["experiment"] + ("_trial" if trial else "")
    predmask_experiment = cfg["experiment"] + "_predmask"
    main_source = EXPERT if roi else None  # None = whole image
    pred_source = PRED_PREFIX + cfg["roi"]["pred_masks"] if roi else None
    processed_root = Path(processed_root) if processed_root is not None else PROCESSED_DIR
    preprocessing = cfg["data"].get("preprocessing") or "none"
    require_preprocessed(preprocessing, processed_root)
    if not trial:
        # Fail before hours of training, not at the final write.
        for name in [experiment] + ([predmask_experiment] if roi else []):
            target = processed_root / "predictions" / name / f"fold_{fold}.csv"
            if target.exists():
                raise FileExistsError(f"Processed predictions already exist: {target}")

    root = Path(root) if root is not None else data_root()
    metadata = metadata if metadata is not None else load_metadata(root)
    seed = int(cfg.get("seed", 42))
    split = make_fold_split(
        metadata, fold, val_fraction=float(cfg["data"].get("val_fraction", 0.15)), seed=seed
    )
    if roi:
        # A trial reads predicted masks of validation images only; the test fold stays unseen.
        needed = split.validation if trial else pd.concat([split.validation, split.test])
        _require_pred_masks(needed, cfg["roi"]["pred_masks"], processed_root)

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}", flush=True)
    train_cfg = cfg["train"]
    use_amp = bool(train_cfg.get("amp", False)) and device == "cuda"
    batch_size = int(train_cfg["batch_size"])
    workers = int(train_cfg.get("num_workers", 0))

    def loader(frame: pd.DataFrame, source: str | None, *, train: bool = False) -> DataLoader:
        if source is None:
            transform = build_transforms(cfg, train=train, seed=seed)
            dataset = BUSBRADataset(
                frame, root, transform=transform, load_mask=False, channels=3,
                preprocessing=preprocessing, processed_root=processed_root,
            )
        else:
            transform = build_roi_transforms(cfg, train=train, seed=seed)
            dataset = ROIDataset(
                frame, root, transform=transform, channels=3,
                mask_source=source, processed_root=processed_root, preprocessing=preprocessing,
            )
        return make_loader(
            dataset, batch_size=batch_size, shuffle=train, drop_last=train,
            num_workers=workers, seed=seed, pin_memory=device == "cuda",
        )

    run_dir = create_run(experiment, fold, cfg, seed, output_root=output_root)
    train_loader = loader(split.train, main_source, train=True)
    val_loader = loader(split.validation, main_source)

    model = build_classification_model(cfg["model"]).to(device)
    loss_fn = build_loss(positive_weight(split.train["label"])).to(device)
    optimizer = torch.optim.AdamW(
        param_groups(model, float(train_cfg["lr_backbone"]), float(train_cfg["lr_head"])),
        weight_decay=float(train_cfg["weight_decay"]),
    )
    epochs = int(train_cfg["epochs"])
    scheduler = build_scheduler(optimizer, int(train_cfg["warmup_epochs"]), epochs, len(train_loader))
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    patience = int(train_cfg["early_stopping_patience"])

    history, best_state, best_auc, best_epoch, stale = [], None, -math.inf, 0, 0
    started = time.perf_counter()
    for epoch in range(1, epochs + 1):
        epoch_start = time.perf_counter()
        train_loss = _train_epoch(model, train_loader, loss_fn, optimizer, scheduler, scaler, device, use_amp)
        val = _predict(model, val_loader, device, use_amp)
        val_auc = _auc(val)
        history.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "val_loss": _loss(val, loss_fn, device),
                "val_auc": val_auc,
                "lr_backbone": optimizer.param_groups[0]["lr"],
                "lr_head": optimizer.param_groups[1]["lr"],
                "seconds": time.perf_counter() - epoch_start,
            }
        )
        print(f"[{experiment} f{fold}] epoch {epoch}/{epochs} loss={train_loss:.4f} val_auc={val_auc:.4f}", flush=True)
        if val_auc > best_auc:
            best_auc, best_epoch, stale = val_auc, epoch, 0
            # Kept in memory: rewriting a ~100 MB file every epoch inside OneDrive invites lock errors.
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= patience:
                break
    train_seconds = time.perf_counter() - started
    # Persistent workers stay alive while their loader does; free them before evaluation spawns more.
    del train_loader, val_loader

    pd.DataFrame(history).to_csv(run_dir / "history.csv", index=False)
    if best_state is None:
        raise RuntimeError("Validation AUC was never finite; there is no model to keep.")
    torch.save({"state_dict": best_state, "epoch": best_epoch, "val_auc": best_auc}, run_dir / "best.pt")
    summary = {
        "best_epoch": best_epoch,
        "best_val_auc": best_auc,
        "n_train": len(split.train),
        "n_val": len(split.validation),
        "train_seconds": train_seconds,
        "timm_version": timm.__version__,
        "albumentations_version": albumentations.__version__,
        "gpu": torch.cuda.get_device_name(0) if device == "cuda" else "cpu",
        "data_root": str(root),
    }
    model.load_state_dict(best_state)
    if trial:
        if roi:
            pred_val = _predict(model, loader(split.validation, pred_source), device, use_amp)
            summary["val_auc_predmask"] = _auc(pred_val)
        _write_json(run_dir / "metrics.json", summary)
        return {experiment: run_dir}

    # Every scenario takes its threshold from validation images prepared the same way
    # as its test images. All inference finishes before anything is written.
    scenarios = [(experiment, main_source)] + ([(predmask_experiment, pred_source)] if roi else [])
    results = {}
    for name, source in scenarios:
        val = _predict(model, loader(split.validation, source), device, use_amp)
        test = _predict(model, loader(split.test, source), device, use_amp)
        rows, metrics = _test_results(val, test, fold)
        metrics.update(summary, n_test=len(split.test))
        if roi:
            metrics["n_empty_masks_val"] = count_empty_masks(split.validation, source, root, processed_root)
            metrics["n_empty_masks_test"] = count_empty_masks(split.test, source, root, processed_root)
        results[name] = (rows, metrics)

    runs: dict[str, Path] = {}
    for name, (rows, metrics) in results.items():
        if name == experiment:
            target_dir = run_dir
        else:
            source_cfg = copy.deepcopy(cfg)
            source_cfg["eval"] = {
                **(cfg.get("eval") or {}),
                "source_run": str(run_dir),
                "checkpoint": str(run_dir / "best.pt"),
            }
            target_dir = create_run(name, fold, source_cfg, seed, output_root=output_root)
        # Processed CSV first: metrics.json (written last) is what marks a fold as finished.
        save_processed_predictions(rows, experiment=name, fold=fold, root=processed_root)
        save_run_results(target_dir, metrics, rows)
        runs[name] = target_dir
    return runs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Train and evaluate one classification fold.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--fold", type=int, required=True)
    parser.add_argument("--trial", action="store_true", help="validation only; test fold untouched")
    parser.add_argument("--device", choices=["cpu", "cuda"], default=None)
    args = parser.parse_args(argv)
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    runs = run_fold(copy.deepcopy(cfg), args.fold, trial=args.trial, device=args.device)
    for name, run_dir in runs.items():
        print(f"Run finished: {name} -> {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
