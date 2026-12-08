"""Overlay figure: best and worst test-set segmentations of one experiment.

Usage:
    python scripts/seg_overlays.py --experiment seg_unet_r34 --n 4

Reads every fold's ``predictions.csv`` for the experiment and the saved
out-of-fold masks; draws the expert contour (blue) and the prediction contour
(orange) on the original image. Blue/orange stays distinguishable for
red-green colour-blind readers.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from busbra.data.meta import read_image, read_mask
from busbra.experiment import OUTPUTS_DIR
from busbra.paths import FIGURES_DIR, PROCESSED_DIR, data_root
from busbra.viz import apply_style, save

EXPERT_RGB = (0, 114, 178)  # blue
PRED_RGB = (230, 159, 0)  # orange


def select_extremes(predictions: pd.DataFrame, n: int) -> tuple[list[str], list[str]]:
    """IDs of the ``n`` highest-Dice (descending) and ``n`` lowest-Dice (ascending) images."""
    valid = predictions.dropna(subset=["dice"]).sort_values("dice", kind="mergesort")
    worst = valid["ID"].head(n).tolist()
    best = valid["ID"].iloc[::-1].head(n).tolist()
    return best, worst


def read_pred_mask(path: Path) -> np.ndarray:
    """Saved 0/255 prediction PNG -> uint8 {0, 1}.

    Read with PIL: ``cv2.imread`` returns None for non-ASCII paths on Windows
    (the project lives under "Masaüstü").
    """
    return (np.array(Image.open(path).convert("L")) > 0).astype(np.uint8)


def load_predictions(experiment: str, output_root: Path) -> pd.DataFrame:
    frames = []
    for run_file in sorted(Path(output_root).glob("*/run.json")):
        run = json.loads(run_file.read_text(encoding="utf-8"))
        csv = run_file.parent / "predictions.csv"
        if run["experiment"] == experiment and csv.is_file():
            frames.append(pd.read_csv(csv))
    if not frames:
        raise FileNotFoundError(f"No predictions for experiment {experiment!r} under {output_root}.")
    return pd.concat(frames, ignore_index=True)


def _overlay(image: np.ndarray, expert: np.ndarray, pred: np.ndarray) -> np.ndarray:
    rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    for mask, colour in ((expert, EXPERT_RGB), (pred, PRED_RGB)):
        contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(rgb, contours, -1, colour, 2)
    return rgb


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--processed", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args()

    predictions = load_predictions(args.experiment, args.outputs)
    best, worst = select_extremes(predictions, args.n)
    rows = predictions.set_index("ID")
    root = data_root()

    apply_style()
    fig, axes = plt.subplots(2, args.n, figsize=(2.6 * args.n, 5.6), squeeze=False)
    for row_axes, ids, title in ((axes[0], best, "En iyi"), (axes[1], worst, "En kötü")):
        for ax, image_id in zip(row_axes, ids):
            fold = int(rows.loc[image_id, "fold"])
            pred_path = args.processed / "pred_masks" / args.experiment / f"fold_{fold}" / f"{image_id}.png"
            pred = read_pred_mask(pred_path)
            ax.imshow(_overlay(read_image(root, image_id), read_mask(root, image_id), pred))
            ax.set_title(f"{title}: {image_id}\nDice {rows.loc[image_id, 'dice']:.3f}", fontsize=8)
            ax.axis("off")
        for ax in row_axes[len(ids):]:
            ax.axis("off")
    fig.suptitle(f"{args.experiment} — mavi: uzman maskesi, turuncu: tahmin", fontsize=9)
    out = FIGURES_DIR / f"seg_overlay_{args.experiment}"
    save(fig, out)
    print(f"Saved {out}.png / .pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
