"""Lesion ROI cropping and a dataset that can read predicted segmentation masks.

The ROI is the bounding box of the lesion mask plus a relative margin. It is cut
*before* letterboxing/augmentation (see :func:`build_roi_transforms`). Masks come
either from the expert annotation or from our own segmentation model
(``data/processed/pred_masks/<experiment>/fold_<N>/<ID>.png``).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Mapping

import albumentations as A
import numpy as np
import pandas as pd
from PIL import Image

from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import read_mask
from busbra.data.transforms import build_transforms
from busbra.paths import PROCESSED_DIR

PRED_PREFIX = "pred:"


def roi_box(
    mask: np.ndarray, margins: tuple[float, float, float, float]
) -> tuple[int, int, int, int] | None:
    """Half-open ``(y0, x0, y1, x1)`` box of all foreground pixels plus margins.

    ``margins`` are (top, left, bottom, right) fractions of the box height/width,
    rounded up with ``ceil`` and clipped to the image. ``None`` for an empty mask.
    """
    ys, xs = np.nonzero(np.asarray(mask))
    if ys.size == 0:
        return None
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    height, width = y1 - y0, x1 - x0
    top, left, bottom, right = (
        math.ceil(round(frac * size, 9))
        for frac, size in zip(margins, (height, width, height, width))
    )
    h, w = mask.shape[:2]
    return max(0, y0 - top), max(0, x0 - left), min(h, y1 + bottom), min(w, x1 + right)


class CropToMaskROI(A.DualTransform):
    """Crop image and mask to the mask's bounding box plus a (jittered) margin.

    Each side's margin is ``U(margin - jitter, margin + jitter)`` (lower bound 0),
    drawn from the transform's own ``random_generator`` so that Compose seeding and
    ``set_random_seed`` control it. An empty mask leaves the input unchanged.
    """

    def __init__(self, margin: float = 0.2, jitter: float = 0.0, p: float = 1.0) -> None:
        super().__init__(p=p)
        self.margin = margin
        self.jitter = jitter

    def get_params_dependent_on_data(
        self, params: Mapping[str, Any], data: Mapping[str, Any]
    ) -> dict[str, Any]:
        if self.jitter > 0:
            low = max(0.0, self.margin - self.jitter)
            margins = tuple(
                float(v) for v in self.random_generator.uniform(low, self.margin + self.jitter, 4)
            )
        else:
            margins = (self.margin,) * 4
        return {"roi": roi_box(data["mask"], margins)}

    def apply(self, img: np.ndarray, roi: tuple[int, int, int, int] | None, **params: Any) -> np.ndarray:
        if roi is None:
            return img
        y0, x0, y1, x1 = roi
        return img[y0:y1, x0:x1]

    def apply_to_mask(
        self, mask: np.ndarray, roi: tuple[int, int, int, int] | None, **params: Any
    ) -> np.ndarray:
        return self.apply(mask, roi)

    def get_transform_init_args_names(self) -> tuple[str, ...]:
        return ("margin", "jitter")


def build_roi_transforms(cfg: Mapping[str, Any], train: bool, seed: int | None) -> A.Compose:
    """ROI crop (box jitter only in training) followed by the usual transforms."""
    roi = cfg["roi"]
    crop = CropToMaskROI(roi["margin"], roi["train_jitter"] if train else 0.0)
    return A.Compose([crop, *build_transforms(cfg, train, seed).transforms], seed=seed)


def read_pred_mask(processed_root: Path, experiment: str, fold: int, image_id: str) -> np.ndarray:
    """Predicted mask PNG (0/255) as uint8 {0, 1}; raises if the file is missing."""
    path = Path(processed_root) / "pred_masks" / experiment / f"fold_{fold}" / f"{image_id}.png"
    if not path.is_file():
        raise FileNotFoundError(f"Predicted mask not found: {path}")
    return (np.array(Image.open(path).convert("L")) > 0).astype(np.uint8)


def _parse_source(mask_source: str) -> str | None:
    """Experiment name for ``pred:<experiment>``, ``None`` for ``expert``."""
    if mask_source == "expert":
        return None
    if mask_source.startswith(PRED_PREFIX) and len(mask_source) > len(PRED_PREFIX):
        return mask_source[len(PRED_PREFIX) :]
    raise ValueError(f"mask_source must be 'expert' or 'pred:<experiment>', got {mask_source!r}.")


class ROIDataset(BUSBRADataset):
    """``BUSBRADataset`` whose mask (needed for cropping) may be a predicted one."""

    def __init__(
        self,
        metadata: pd.DataFrame,
        root: Path | None = None,
        *,
        mask_source: str = "expert",
        processed_root: Path | None = None,
        **kwargs: Any,
    ) -> None:
        kwargs["load_mask"] = True
        super().__init__(metadata, root, **kwargs)
        self.mask_source = mask_source
        self._experiment = _parse_source(mask_source)
        self.processed_root = Path(processed_root) if processed_root is not None else PROCESSED_DIR
        if self._experiment is not None and "fold5" not in self.metadata.columns:
            raise ValueError("Metadata needs a 'fold5' column to read predicted masks.")

    def _read_mask(self, row: pd.Series) -> np.ndarray:
        if self._experiment is None:
            return super()._read_mask(row)
        return read_pred_mask(
            self.processed_root, self._experiment, int(row["fold5"]), str(row["ID"])
        )


def count_empty_masks(
    frame: pd.DataFrame, mask_source: str, root: Path, processed_root: Path | None
) -> int:
    """Number of rows whose mask has no foreground pixel (they fall back to the whole image)."""
    experiment = _parse_source(mask_source)
    processed = Path(processed_root) if processed_root is not None else PROCESSED_DIR
    empty = 0
    for _, row in frame.iterrows():
        image_id = str(row["ID"])
        if experiment is None:
            mask = read_mask(root, image_id)
        else:
            mask = read_pred_mask(processed, experiment, int(row["fold5"]), image_id)
        empty += int(not mask.any())
    return empty
