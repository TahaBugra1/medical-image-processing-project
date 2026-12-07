"""Shared classification and lesion-segmentation metrics."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from scipy import ndimage
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def classification_metrics(
    y_true: Sequence[int] | np.ndarray,
    y_pred: Sequence[int] | np.ndarray,
    y_score: Sequence[float] | np.ndarray | None = None,
) -> dict[str, float | int]:
    """Compute binary metrics with malignancy (1) as the positive class."""
    truth = np.asarray(y_true)
    prediction = np.asarray(y_pred)
    if truth.ndim != 1 or prediction.ndim != 1 or len(truth) == 0:
        raise ValueError("y_true and y_pred must be non-empty one-dimensional arrays.")
    if len(truth) != len(prediction):
        raise ValueError("y_true and y_pred must have the same length.")
    if not set(np.unique(truth)).issubset({0, 1}) or not set(np.unique(prediction)).issubset({0, 1}):
        raise ValueError("Classification labels and predictions must be binary (0 or 1).")

    tn, fp, fn, tp = (
        int(np.sum((truth == 0) & (prediction == 0))),
        int(np.sum((truth == 0) & (prediction == 1))),
        int(np.sum((truth == 1) & (prediction == 0))),
        int(np.sum((truth == 1) & (prediction == 1))),
    )
    specificity = tn / (tn + fp) if tn + fp else math.nan
    sensitivity = recall_score(truth, prediction, zero_division=0)
    auc = math.nan
    if y_score is not None:
        score = np.asarray(y_score, dtype=float)
        if score.ndim != 1 or len(score) != len(truth):
            raise ValueError("y_score must be one-dimensional and match y_true.")
        if not np.isfinite(score).all():
            raise ValueError("y_score must contain only finite values.")
        if len(np.unique(truth)) == 2:
            auc = float(roc_auc_score(truth, score))

    return {
        "accuracy": float(accuracy_score(truth, prediction)),
        "precision": float(precision_score(truth, prediction, zero_division=0)),
        "recall": float(sensitivity),
        "sensitivity": float(sensitivity),
        "specificity": float(specificity),
        "balanced_accuracy": float((sensitivity + specificity) / 2) if math.isfinite(specificity) else math.nan,
        "f1": float(f1_score(truth, prediction, zero_division=0)),
        "auc": auc,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def _surface(mask: np.ndarray) -> np.ndarray:
    structure = ndimage.generate_binary_structure(2, 1)
    return mask & ~ndimage.binary_erosion(mask, structure=structure, border_value=0)


def _hd95(truth: np.ndarray, prediction: np.ndarray) -> float:
    if not truth.any() and not prediction.any():
        return 0.0
    if not truth.any() or not prediction.any():
        return math.nan

    truth_surface = _surface(truth)
    prediction_surface = _surface(prediction)
    to_truth = ndimage.distance_transform_edt(~truth_surface)[prediction_surface]
    to_prediction = ndimage.distance_transform_edt(~prediction_surface)[truth_surface]
    return float(np.percentile(np.concatenate((to_truth, to_prediction)), 95))


def segmentation_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    threshold: float = 0.5,
) -> dict[str, float]:
    """Return mean per-image Dice, IoU, HD95, pixel precision/recall, and failure rate.

    Inputs may be one ``H x W`` mask or a batch of ``N x H x W`` masks. Empty
    ground-truth/prediction pairs receive Dice/IoU/HD95 of 1/1/0; HD95 is
    undefined (NaN) when exactly one mask is empty.
    """
    truth = np.asarray(y_true)
    prediction = np.asarray(y_pred)
    if truth.shape != prediction.shape or truth.ndim not in (2, 3):
        raise ValueError("y_true and y_pred must have matching HxW or NxHxW shapes.")
    if truth.size == 0:
        raise ValueError("Masks must not be empty.")
    if not np.isfinite(truth).all() or not np.isfinite(prediction).all():
        raise ValueError("Masks must contain only finite values.")
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1.")

    if truth.ndim == 2:
        truth = truth[np.newaxis, ...]
        prediction = prediction[np.newaxis, ...]
    truth_masks = truth > 0
    prediction_masks = prediction >= threshold

    dice_scores: list[float] = []
    iou_scores: list[float] = []
    hd95_scores: list[float] = []
    precisions: list[float] = []
    recalls: list[float] = []
    for true_mask, pred_mask in zip(truth_masks, prediction_masks):
        intersection = int(np.logical_and(true_mask, pred_mask).sum())
        true_count = int(true_mask.sum())
        pred_count = int(pred_mask.sum())
        union = true_count + pred_count - intersection
        dice_scores.append(2 * intersection / (true_count + pred_count) if true_count + pred_count else 1.0)
        iou_scores.append(intersection / union if union else 1.0)
        precisions.append(intersection / pred_count if pred_count else float(true_count == 0))
        recalls.append(intersection / true_count if true_count else float(pred_count == 0))
        hd95_scores.append(_hd95(true_mask, pred_mask))

    return {
        "dice": float(np.mean(dice_scores)),
        "iou": float(np.mean(iou_scores)),
        "hd95": float(np.mean(hd95_scores)) if np.isfinite(hd95_scores).all() else math.nan,
        "pixel_precision": float(np.mean(precisions)),
        "pixel_recall": float(np.mean(recalls)),
        "dice_below_0_5": float(np.mean(np.asarray(dice_scores) < 0.5)),
    }
