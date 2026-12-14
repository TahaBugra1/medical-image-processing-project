"""Grad-CAM figure: where does a classification experiment look?

Usage:
    python scripts/gradcam_figures.py --experiment cls_r50_roi_predmask

Rows are TP, TN, FP, FN; each holds the two test images the model is most
confident about (largest ``|score - threshold|``). Every image is explained by
the model of its own test fold and drawn as that model saw it (letterboxed whole
image, or ROI crop; for ``*_predmask`` the ROI is cut from our predicted mask),
in gray with the Grad-CAM heat map (inferno, perceptually uniform) on top.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import yaml
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.model_targets import BinaryClassifierOutputTarget

from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import load_metadata
from busbra.data.roi import PRED_PREFIX, ROIDataset, build_roi_transforms
from busbra.data.transforms import build_transforms
from busbra.experiment import OUTPUTS_DIR
from busbra.models.classification import ClassificationNet, build_classification_model
from busbra.paths import FIGURES_DIR, PROCESSED_DIR, data_root
from busbra.viz import apply_style, save

GROUPS = ("TP", "TN", "FP", "FN")
EXPERIMENTS = ("cls_r50_full", "cls_r50_roi", "cls_r50_roi_predmask")
CMAP = "inferno"


def select_examples(predictions: pd.DataFrame, per_group: int = 2) -> pd.DataFrame:
    """Add a ``group`` column (TP/TN/FP/FN) and keep the most confident rows of each group.

    Confidence is ``|score - threshold|``; fewer rows are returned for short groups.
    A patient appears at most once in the whole selection (most patients have two
    images, and a pair would show the same lesion twice).
    """
    frame = predictions.copy()
    label, pred = frame["label"].astype(int), frame["prediction"].astype(int)
    frame["group"] = np.select(
        [(label == 1) & (pred == 1), (label == 0) & (pred == 0), (label == 0) & (pred == 1)],
        ["TP", "TN", "FP"],
        default="FN",
    )
    frame["confidence"] = (frame["score"] - frame["threshold"]).abs()
    parts = []
    used_patients: set = set()
    for group in GROUPS:
        rows = frame[frame["group"] == group].sort_values("confidence", ascending=False, kind="mergesort")
        rows = rows[~rows["patient_id"].isin(used_patients)].drop_duplicates("patient_id")
        rows = rows.head(per_group)
        used_patients.update(rows["patient_id"])
        parts.append(rows)
    return pd.concat(parts, ignore_index=True).drop(columns="confidence")


def gradcam_map(model: ClassificationNet, image: torch.Tensor, predicted: int) -> np.ndarray:
    """Grad-CAM of the last ResNet block for the predicted class; ``H x W`` in [0, 1]."""
    model.eval()
    with GradCAM(model=model, target_layers=[model.net.layer4[-1]]) as cam:
        with torch.enable_grad():
            maps = cam(
                input_tensor=image.unsqueeze(0).float(),
                targets=[BinaryClassifierOutputTarget(int(predicted))],
            )
    return np.clip(maps[0], 0.0, 1.0)


def find_run(experiment: str, fold: int, output_root: Path) -> Path:
    """The single finished (has metrics.json) run directory of ``experiment`` and ``fold``."""
    matches = []
    for run_file in sorted(Path(output_root).glob("*/run.json")):
        run = json.loads(run_file.read_text(encoding="utf-8"))
        if not (run_file.parent / "metrics.json").is_file():
            continue  # crashed or unfinished attempt (same rule as scripts/aggregate_results.py)
        if run.get("experiment") == experiment and int(run.get("fold", -1)) == fold:
            matches.append(run_file.parent)
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected exactly one run of {experiment!r} fold {fold} under {output_root}, found {len(matches)}."
        )
    return matches[0]


def load_run_model(run_dir: Path, predmask: bool) -> tuple[ClassificationNet, dict[str, Any]]:
    """Config and best-checkpoint model of a run (predmask runs point to their source run)."""
    cfg = yaml.safe_load((run_dir / "config.yaml").read_text(encoding="utf-8"))
    checkpoint = Path(cfg["eval"]["checkpoint"]) if predmask else run_dir / "best.pt"
    state = torch.load(checkpoint, map_location="cpu", weights_only=False)
    model = build_classification_model({**cfg["model"], "pretrained": False})
    model.load_state_dict(state["state_dict"])
    return model.eval(), cfg


def load_predictions(experiment: str, processed_root: Path) -> pd.DataFrame:
    files = sorted((Path(processed_root) / "predictions" / experiment).glob("fold_*.csv"))
    if not files:
        raise FileNotFoundError(f"No prediction CSVs for {experiment!r} under {processed_root}.")
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


def model_input(cfg: dict, metadata: pd.DataFrame, image_id: str, root: Path, predmask: bool, processed: Path):
    """The 3 x H x W tensor the model saw for one test image."""
    frame = metadata[metadata["ID"] == image_id]
    seed = int(cfg.get("seed", 42))
    if cfg["data"]["input"] == "full":
        dataset = BUSBRADataset(
            frame, root, transform=build_transforms(cfg, train=False, seed=seed),
            load_mask=False, channels=3,
        )
    else:
        source = PRED_PREFIX + cfg["roi"]["pred_masks"] if predmask else "expert"
        dataset = ROIDataset(
            frame, root, transform=build_roi_transforms(cfg, train=False, seed=seed),
            channels=3, mask_source=source, processed_root=processed,
        )
    return dataset[0]["image"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", required=True, choices=EXPERIMENTS)
    parser.add_argument("--per-group", type=int, default=2)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--processed", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args()

    predmask = args.experiment.endswith("_predmask")
    chosen = select_examples(load_predictions(args.experiment, args.processed), args.per_group)
    root = data_root()
    metadata = load_metadata(root)

    models: dict[int, tuple[ClassificationNet, dict]] = {}
    apply_style()
    fig, axes = plt.subplots(
        len(GROUPS), args.per_group, figsize=(2.8 * args.per_group, 2.9 * len(GROUPS)), squeeze=False
    )
    for ax in axes.ravel():
        ax.axis("off")
    for r, group in enumerate(GROUPS):
        rows = chosen[chosen["group"] == group]
        for c, (_, row) in enumerate(rows.iterrows()):
            fold = int(row["fold"])
            if fold not in models:
                models[fold] = load_run_model(find_run(args.experiment, fold, args.outputs), predmask)
            model, cfg = models[fold]
            image = model_input(cfg, metadata, str(row["ID"]), root, predmask, args.processed)
            cam = gradcam_map(model, image, int(row["prediction"]))
            ax = axes[r, c]
            ax.imshow(image[0].numpy(), cmap="gray", vmin=0, vmax=1)
            ax.imshow(cam, cmap=CMAP, alpha=0.5, vmin=0, vmax=1)
            truth = "malign" if int(row["label"]) else "benign"
            ax.set_title(f"{group} {row['ID']}\n{truth}, skor {row['score']:.2f}", fontsize=8)
    fig.suptitle(f"{args.experiment} — Grad-CAM (öngörülen sınıf)", fontsize=9)
    out = FIGURES_DIR / f"gradcam_{args.experiment}"
    save(fig, out)
    print(f"Saved {out}.png / .pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
