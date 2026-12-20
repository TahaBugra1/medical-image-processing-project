"""T7 error analysis figure: worst segmentations and most confident classification errors.

Usage:
    python scripts/t7_error_analysis.py [--n 4] [--out reports/figures]

Selection is fixed in advance, never picked by eye, one image per patient:
- segmentation row: lowest Dice of the proposed segmentation (seg_ensemble);
- missed malignant / false alarm rows: the full-auto pipeline (cls_r50_roi_predmask) errors whose score
  sits farthest from the threshold, measured as the within-fold percentile rank (scores of different
  folds come from different models and are not on one scale).
Contours: expert mask blue, predicted mask orange (DeepLabV3+ mask for the classification rows, since
that is the mask the full-auto pipeline crops with). Refuses to overwrite.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import cv2  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

from busbra.analysis import load_runs, percentile_within_fold  # noqa: E402
from busbra.data.meta import load_metadata, read_image, read_mask  # noqa: E402
from busbra.experiment import OUTPUTS_DIR  # noqa: E402
from busbra.paths import FIGURES_DIR, PROCESSED_DIR, data_root  # noqa: E402

FIGURE_NAME = "t7_hata_analizi"
SEG_EXPERIMENT, CLS_EXPERIMENT, CLS_MASKS = "seg_ensemble", "cls_r50_roi_predmask", "seg_deeplabv3plus_r34"
TEXT_2 = "#666666"
EXPERT_RGB, PRED_RGB = (0, 114, 178), (230, 159, 0)  # same blue / orange as scripts/seg_overlays.py


def _read_pred_mask(path: Path) -> np.ndarray:
    # PIL, not cv2.imread: cv2 cannot open non-ASCII Windows paths ("Masaüstü")
    return (np.array(Image.open(path).convert("L")) > 0).astype(np.uint8)


def _overlay(image: np.ndarray, expert: np.ndarray, pred: np.ndarray) -> np.ndarray:
    rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    for mask, colour in ((expert, EXPERT_RGB), (pred, PRED_RGB)):
        contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(rgb, contours, -1, colour, 2)
    return rgb


def select_worst_segmentations(frame: pd.DataFrame, n: int) -> list[str]:
    ordered = frame.sort_values("dice", kind="mergesort").drop_duplicates("patient_id")
    return ordered["ID"].head(n).tolist()


def select_errors(frame: pd.DataFrame, n: int) -> tuple[list[str], list[str]]:
    """(missed malignant, false alarm) IDs, most confident first, one per patient."""
    ranked = frame.assign(rank=percentile_within_fold(frame))
    missed = ranked[(ranked["label"] == 1) & (ranked["prediction"] == 0)].sort_values("rank", kind="mergesort")
    false_alarm = ranked[(ranked["label"] == 0) & (ranked["prediction"] == 1)].sort_values(
        "rank", ascending=False, kind="mergesort")
    return ([*missed.drop_duplicates("patient_id")["ID"].head(n)],
            [*false_alarm.drop_duplicates("patient_id")["ID"].head(n)])


def make_error_figure(outputs: Path, processed: Path, out_dir: Path, metadata: pd.DataFrame, root: Path,
                      n: int = 4) -> list[Path]:
    out_dir = Path(out_dir)
    paths = [out_dir / f"{FIGURE_NAME}.png", out_dir / f"{FIGURE_NAME}.pdf"]
    existing = [p for p in paths if p.exists()]
    if existing:
        raise FileExistsError(f"Refusing to overwrite: {', '.join(map(str, existing))}")

    seg = load_runs(outputs, SEG_EXPERIMENT, metadata).set_index("ID", drop=False)
    cls = load_runs(outputs, CLS_EXPERIMENT, metadata).set_index("ID", drop=False)
    missed, false_alarm = select_errors(cls.reset_index(drop=True), n)
    rows = [
        ("En düşük Dice\n(önerilen segmentasyon)", select_worst_segmentations(seg.reset_index(drop=True), n),
         SEG_EXPERIMENT, lambda r: f"Dice {seg.loc[r, 'dice']:.2f}"),
        ("Kaçırılan malign\n(tam otomatik hat)", missed, CLS_MASKS,
         lambda r: f"skor {cls.loc[r, 'score']:.3f} (eşik {cls.loc[r, 'threshold']:.2f})"),
        ("Yanlış malign alarmı\n(tam otomatik hat)", false_alarm, CLS_MASKS,
         lambda r: f"skor {cls.loc[r, 'score']:.3f} (eşik {cls.loc[r, 'threshold']:.2f})"),
    ]
    fig, axes = plt.subplots(len(rows), n, figsize=(2.5 * n + 1.2, 2.7 * len(rows)), squeeze=False)
    for row_axes, (label, ids, masks, caption) in zip(axes, rows):
        for ax, image_id in zip(row_axes, ids):
            fold = int(seg.loc[image_id, "fold"])
            pred = _read_pred_mask(Path(processed) / "pred_masks" / masks / f"fold_{fold}" / f"{image_id}.png")
            ax.imshow(_overlay(read_image(root, image_id), read_mask(root, image_id), pred))
            device = str(seg.loc[image_id, "Device"]).split("@")[0].strip()
            ax.set_title(f"{image_id} · {device}\n{caption(image_id)}", fontsize=7.5)
        for ax in row_axes:
            ax.axis("off")
        row_axes[0].text(-0.08, 0.5, label, transform=row_axes[0].transAxes, ha="right", va="center", fontsize=8.5)
    fig.text(0.01, -0.01, "Mavi: uzman maskesi; turuncu: tahmin maskesi (1. satır önerilen segmentasyon, 2.–3. satır "
             "DeepLabV3+). Seçim önceden sabit: en düşük Dice / eşikten en uzak skor (fold içi sıra), hasta başına "
             "bir görüntü.", color=TEXT_2, fontsize=7.5)
    fig.tight_layout()
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(paths[0], dpi=200, bbox_inches="tight")
    fig.savefig(paths[1], bbox_inches="tight")
    plt.close(fig)
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--processed", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--out", type=Path, default=FIGURES_DIR)
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    args = parser.parse_args(argv)
    root = args.root or data_root()
    written = make_error_figure(args.outputs, args.processed, args.out, load_metadata(args.root), root, args.n)
    print("\n".join(map(str, written)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
