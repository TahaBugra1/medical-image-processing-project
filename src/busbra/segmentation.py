"""Turn letterboxed probability maps into original-size masks and score them.

Metrics are always computed at the original image size (CLAUDE.md): the
probability map is un-letterboxed with linear interpolation, thresholded, and
post-processed (largest connected component + hole filling).
"""

from __future__ import annotations

import math
from typing import Mapping

import numpy as np
import pandas as pd
from scipy import ndimage

from busbra.data.transforms import unletterbox
from busbra.metrics import segmentation_metrics

_EIGHT_CONNECTED = np.ones((3, 3), dtype=bool)


def postprocess_mask(mask: np.ndarray, keep_largest: bool = True) -> np.ndarray:
    """Keep the largest 8-connected component (optional) and fill holes; returns uint8 {0, 1}."""
    binary = np.asarray(mask) > 0
    if keep_largest and binary.any():
        labels, count = ndimage.label(binary, structure=_EIGHT_CONNECTED)
        if count > 1:
            sizes = np.bincount(labels.ravel())
            sizes[0] = 0
            binary = labels == int(np.argmax(sizes))
    return ndimage.binary_fill_holes(binary).astype(np.uint8)


def restore_prediction(
    prob: np.ndarray,
    original_hw: tuple[int, int],
    size: int,
    threshold: float = 0.5,
    keep_largest: bool = True,
) -> np.ndarray:
    """Letterboxed ``size x size`` probability map -> original-size binary uint8 mask."""
    restored = unletterbox(np.asarray(prob, dtype=np.float32), tuple(original_hw), size)
    return postprocess_mask(restored >= threshold, keep_largest=keep_largest)


def _overlap_scores(truth: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    """Dice/IoU/pixel precision/recall with the same empty-mask conventions as busbra.metrics."""
    true_mask, pred_mask = truth > 0, pred > 0
    intersection = int(np.logical_and(true_mask, pred_mask).sum())
    true_count, pred_count = int(true_mask.sum()), int(pred_mask.sum())
    union = true_count + pred_count - intersection
    return {
        "dice": 2 * intersection / (true_count + pred_count) if true_count + pred_count else 1.0,
        "iou": intersection / union if union else 1.0,
        "pixel_precision": intersection / pred_count if pred_count else float(true_count == 0),
        "pixel_recall": intersection / true_count if true_count else float(pred_count == 0),
        "hd95": math.nan,
    }


def evaluate_images(
    probs: Mapping[str, np.ndarray],
    truths: Mapping[str, np.ndarray],
    size: int,
    threshold: float,
    keep_largest: bool,
    compute_hd95: bool = True,
) -> tuple[pd.DataFrame, dict[str, float], dict[str, np.ndarray]]:
    """Score each image at its original size.

    Returns per-image rows (``ID, dice, iou, hd95``), a summary (means, HD95
    over defined images, ``hd95_undefined`` count, ``n_images``) and the
    original-size binary masks keyed by ID.
    """
    missing = set(probs) - set(truths)
    if missing:
        raise ValueError(f"No ground-truth mask for {len(missing)} image(s), e.g. {sorted(missing)[0]}.")
    if not probs:
        raise ValueError("probs must contain at least one image.")

    rows, masks = [], {}
    for image_id, prob in probs.items():
        truth = np.asarray(truths[image_id])
        pred = restore_prediction(prob, truth.shape, size, threshold, keep_largest)
        masks[image_id] = pred
        if compute_hd95:
            scores = segmentation_metrics(truth, pred)
        else:
            scores = _overlap_scores(truth, pred)
        rows.append({"ID": image_id, **{k: scores[k] for k in ("dice", "iou", "hd95", "pixel_precision", "pixel_recall")}})

    frame = pd.DataFrame(rows)
    hd95 = frame["hd95"].to_numpy(dtype=float)
    defined = np.isfinite(hd95)
    summary = {
        "dice": float(frame["dice"].mean()),
        "iou": float(frame["iou"].mean()),
        "pixel_precision": float(frame["pixel_precision"].mean()),
        "pixel_recall": float(frame["pixel_recall"].mean()),
        "dice_below_0_5": float((frame["dice"] < 0.5).mean()),
        "hd95": float(hd95[defined].mean()) if compute_hd95 and defined.any() else math.nan,
        "hd95_undefined": int((~defined).sum()) if compute_hd95 else math.nan,
        "n_images": int(len(frame)),
    }
    return frame[["ID", "dice", "iou", "hd95"]], summary, masks
