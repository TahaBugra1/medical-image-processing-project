"""Visual comparison of the S1 preprocessing filters on BUS-BRA lesions.

Usage:
    python scripts/preprocessing_figure.py --n 2

Rows are images (the first ``n`` benign and ``n`` malignant IDs in sorted order,
one image per patient),
columns are methods. Each panel is cropped to the lesion bounding box plus a
margin so that speckle and lesion borders are visible.
"""

from __future__ import annotations

import argparse

import matplotlib.pyplot as plt

from busbra.data.meta import load_metadata, read_image
from busbra.paths import FIGURES_DIR, data_root
from busbra.preprocessing import METHODS, apply
from busbra.viz import CLASS_NAMES_TR, apply_style, save

TITLES_TR = {
    "none": "Filtresiz",
    "median": "Median",
    "bilateral": "Bilateral",
    "nlm": "NLM",
    "srad": "SRAD",
    "clahe": "CLAHE",
    "srad+clahe": "SRAD + CLAHE",
}


def crop_box(row, shape: tuple[int, int], margin: float) -> tuple[int, int, int, int]:
    """Half-open ``(y0, x0, y1, x1)`` lesion box from metadata, enlarged by ``margin``."""
    pad_y, pad_x = int(margin * row.bbox_h), int(margin * row.bbox_w)
    y0, x0 = max(0, row.bbox_y - pad_y), max(0, row.bbox_x - pad_x)
    y1 = min(shape[0], row.bbox_y + row.bbox_h + pad_y)
    x1 = min(shape[1], row.bbox_x + row.bbox_w + pad_x)
    return y0, x0, y1, x1


def pick_rows(meta, n: int) -> list:
    """First ``n`` benign then ``n`` malignant images by sorted ID, one image per patient."""
    ordered = meta.sort_values("ID", kind="mergesort").drop_duplicates("patient_id")
    return [row for label in (0, 1) for row in ordered[ordered["label"] == label].head(n).itertuples()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=2, help="Images per class.")
    parser.add_argument("--methods", nargs="+", default=[*METHODS, "srad+clahe"])
    parser.add_argument("--margin", type=float, default=0.5)
    args = parser.parse_args()

    root = data_root()
    rows = pick_rows(load_metadata(root), args.n)

    apply_style()
    fig, axes = plt.subplots(
        len(rows), len(args.methods), figsize=(1.9 * len(args.methods), 1.9 * len(rows)), squeeze=False
    )
    for row_axes, row in zip(axes, rows):
        image = read_image(root, row.ID)
        y0, x0, y1, x1 = crop_box(row, image.shape, args.margin)
        for ax, method in zip(row_axes, args.methods):
            ax.imshow(apply(image, method)[y0:y1, x0:x1], cmap="gray", vmin=0, vmax=255)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.grid(False)
        row_axes[0].set_ylabel(f"{row.ID}\n{CLASS_NAMES_TR[row.label]}", fontsize=8)
    for ax, method in zip(axes[0], args.methods):
        ax.set_title(TITLES_TR.get(method, method), fontsize=9)
    fig.suptitle("Ön işlem filtreleri — lezyon çevresi", fontsize=10)
    out = FIGURES_DIR / "preprocessing_comparison"
    save(fig, out)
    print(f"Saved {out}.png / .pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
