"""Letterbox resizing and augmentation for BUS-BRA images and masks.

Images are resized keeping their aspect ratio and zero-padded to a square
(letterbox). Masks always use nearest interpolation, so they stay binary.
Predictions are mapped back to the original size with :func:`unletterbox`
before metrics are computed (CLAUDE.md).

No vertical flip, transpose or 90-degree rotation is ever used: the direction
of posterior acoustic features is diagnostic (CLAUDE.md rule 6).
"""

from __future__ import annotations

from typing import Any, Mapping

import albumentations as A
import cv2
import numpy as np

DEFAULT_IMAGE_SIZE = 256

DEFAULT_AUGMENT: dict[str, Any] = {
    "hflip_p": 0.5,
    "affine_p": 0.5,
    "scale": [0.9, 1.1],
    "rotate": [-10, 10],
    "translate": [-0.05, 0.05],
    "brightness_contrast_p": 0.5,
    "brightness": 0.2,
    "contrast": 0.2,
    "noise_p": 0.2,
    "noise_std": [0.01, 0.04],
}


def letterbox(size: int = DEFAULT_IMAGE_SIZE) -> A.Compose:
    """Resize the longest side to ``size`` and zero-pad (centered) to ``size x size``."""
    return A.Compose(_letterbox_steps(size))


def _letterbox_steps(size: int) -> list[A.BasicTransform]:
    return [
        A.LongestMaxSize(
            max_size=size,
            interpolation=cv2.INTER_LINEAR,
            mask_interpolation=cv2.INTER_NEAREST,
        ),
        A.PadIfNeeded(
            min_height=size,
            min_width=size,
            position="center",
            border_mode=cv2.BORDER_CONSTANT,
            fill=0,
            fill_mask=0,
        ),
    ]


def _resized_shape(original_hw: tuple[int, int], size: int) -> tuple[int, int]:
    """Shape after ``LongestMaxSize`` (Albumentations rounds each side)."""
    h, w = original_hw
    scale = size / max(h, w)
    return max(1, int(round(h * scale))), max(1, int(round(w * scale)))


def unletterbox(
    pred: np.ndarray,
    original_hw: tuple[int, int],
    size: int = DEFAULT_IMAGE_SIZE,
) -> np.ndarray:
    """Undo :func:`letterbox`: crop the centered padding and resize to ``original_hw``.

    Integer (binary) masks use nearest interpolation; float probability maps
    use linear interpolation and keep their dtype.
    """
    array = np.asarray(pred)
    if array.shape != (size, size):
        raise ValueError(f"pred must have shape ({size}, {size}), got {array.shape}.")
    new_h, new_w = _resized_shape(original_hw, size)
    top = (size - new_h) // 2
    left = (size - new_w) // 2
    cropped = array[top : top + new_h, left : left + new_w]
    is_float = np.issubdtype(array.dtype, np.floating)
    interpolation = cv2.INTER_LINEAR if is_float else cv2.INTER_NEAREST
    source = cropped if is_float else cropped.astype(np.uint8)
    restored = cv2.resize(source, (original_hw[1], original_hw[0]), interpolation=interpolation)
    return restored.astype(array.dtype, copy=False)


def build_transforms(cfg: Mapping[str, Any], train: bool, seed: int | None = None) -> A.Compose:
    """Build the transform for ``BUSBRADataset(transform=...)``.

    ``cfg["data"]["image_size"]`` sets the letterbox size (default 256) and
    ``cfg["augment"]`` overrides :data:`DEFAULT_AUGMENT`. Evaluation transforms
    are letterbox only. Pass the run ``seed``: Albumentations keeps its own RNG,
    so seeding ``random``/``numpy``/``torch`` does not make augmentation
    reproducible (CLAUDE.md rule 8).

    Intensity changes run *before* letterboxing so the pad area stays 0 exactly
    as at evaluation; the affine keeps the lesion aspect ratio (depth/width
    ratio is diagnostic).
    """
    size = int((cfg.get("data") or {}).get("image_size", DEFAULT_IMAGE_SIZE))
    if not train:
        return A.Compose(_letterbox_steps(size), seed=seed)

    aug = {**DEFAULT_AUGMENT, **dict(cfg.get("augment") or {})}
    steps: list[A.BasicTransform] = [
        A.RandomBrightnessContrast(
            brightness_limit=aug["brightness"],
            contrast_limit=aug["contrast"],
            p=aug["brightness_contrast_p"],
        ),
        A.GaussNoise(std_range=tuple(aug["noise_std"]), p=aug["noise_p"]),
        *_letterbox_steps(size),
        A.HorizontalFlip(p=aug["hflip_p"]),
        A.Affine(
            scale=tuple(aug["scale"]),
            keep_ratio=True,
            rotate=tuple(aug["rotate"]),
            translate_percent=tuple(aug["translate"]),
            interpolation=cv2.INTER_LINEAR,
            mask_interpolation=cv2.INTER_NEAREST,
            border_mode=cv2.BORDER_CONSTANT,
            fill=0,
            fill_mask=0,
            p=aug["affine_p"],
        ),
    ]
    return A.Compose(steps, seed=seed)
