"""Paired comparisons for BUS-BRA predictions and per-image segmentation scores."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike
from scipy.stats import binomtest, norm, wilcoxon


@dataclass(frozen=True)
class DeLongResult:
    auc_a: float
    auc_b: float
    auc_difference: float
    p_value: float
    variance: float = float("nan")


def _paired_arrays(
    labels: ArrayLike, first: ArrayLike, second: ArrayLike
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    truth = np.asarray(labels)
    a, b = np.asarray(first), np.asarray(second)
    if truth.ndim != 1 or not truth.size or a.shape != truth.shape or b.shape != truth.shape:
        raise ValueError("Expected non-empty one-dimensional arrays of the same length.")
    if not np.isin(truth, [0, 1]).all():
        raise ValueError("Labels must be binary.")
    return truth, a, b


def _midrank_fraction(reference: np.ndarray, observations: np.ndarray) -> np.ndarray:
    """Count values below each observation, with half credit for ties."""
    ordered = np.sort(reference)
    left = np.searchsorted(ordered, observations, side="left")
    right = np.searchsorted(ordered, observations, side="right")
    return (left + right) / (2 * ordered.size)


def delong_test(labels: ArrayLike, scores_a: ArrayLike, scores_b: ArrayLike) -> DeLongResult:
    """Compare two correlated AUCs using scores in identical observation order."""
    truth, a, b = _paired_arrays(labels, scores_a, scores_b)
    a, b = a.astype(float), b.astype(float)
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Scores must be finite.")
    positive = truth == 1
    n_positive, n_negative = int(positive.sum()), int((~positive).sum())
    if min(n_positive, n_negative) < 2:
        raise ValueError("DeLong requires at least two observations in each class.")

    positive_a = _midrank_fraction(a[~positive], a[positive])
    positive_b = _midrank_fraction(b[~positive], b[positive])
    negative_a = 1 - _midrank_fraction(a[positive], a[~positive])
    negative_b = 1 - _midrank_fraction(b[positive], b[~positive])
    auc_a, auc_b = float(positive_a.mean()), float(positive_b.mean())
    positive_difference = positive_a - positive_b
    negative_difference = negative_a - negative_b
    difference = float(positive_difference.mean())
    variance = (
        positive_difference.var(ddof=1) / n_positive
        + negative_difference.var(ddof=1) / n_negative
    )
    if difference == 0:
        p_value = 1.0
    elif variance == 0:
        p_value = 0.0
    else:
        p_value = float(2 * norm.sf(abs(difference) / np.sqrt(variance)))
    return DeLongResult(auc_a, auc_b, difference, p_value, float(variance))


@dataclass(frozen=True)
class StratifiedDeLongResult:
    auc_a: float
    auc_b: float
    auc_difference: float
    p_value: float
    n_strata: int


def stratified_delong(
    frame: pd.DataFrame, score_a: str, score_b: str, *, label: str = "label", stratum: str = "fold"
) -> StratifiedDeLongResult:
    """DeLong within each stratum (fold), combined with equal weights.

    Each fold has its own model, so scores are not on one scale across folds and are
    never ranked together. The tested quantity is the mean over folds of the per-fold
    AUC difference: d = mean_k d_k, Var(d) = sum_k v_k / K**2.
    """
    parts = [delong_test(g[label], g[score_a], g[score_b]) for _, g in frame.groupby(stratum, sort=True)]
    if not parts:
        raise ValueError("No strata to compare.")
    k = len(parts)
    difference = float(np.mean([p.auc_difference for p in parts]))
    variance = float(sum(p.variance for p in parts) / k**2)
    if difference == 0:
        p_value = 1.0
    elif variance == 0:
        p_value = 0.0
    else:
        p_value = float(2 * norm.sf(abs(difference) / np.sqrt(variance)))
    return StratifiedDeLongResult(
        float(np.mean([p.auc_a for p in parts])), float(np.mean([p.auc_b for p in parts])), difference, p_value, k
    )


def holm(p_values: Sequence[float]) -> np.ndarray:
    """Holm step-down adjusted p-values, in the input order."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("p-values must be a one-dimensional sequence in [0, 1].")
    m = len(p)
    order = np.argsort(p, kind="stable")
    stepped = np.maximum.accumulate((m - np.arange(m)) * p[order])
    adjusted = np.empty(m)
    adjusted[order] = np.minimum(stepped, 1.0)
    return adjusted


def mcnemar_test(labels: ArrayLike, predictions_a: ArrayLike, predictions_b: ArrayLike) -> float:
    """Return the exact two-sided McNemar p-value for paired binary predictions."""
    truth, a, b = _paired_arrays(labels, predictions_a, predictions_b)
    if not np.isin(a, [0, 1]).all() or not np.isin(b, [0, 1]).all():
        raise ValueError("Predictions must be binary.")
    correct_a, correct_b = a == truth, b == truth
    a_only = int((correct_a & ~correct_b).sum())
    b_only = int((correct_b & ~correct_a).sum())
    discordant = a_only + b_only
    return float(binomtest(a_only, discordant).pvalue) if discordant else 1.0


def paired_wilcoxon(first: pd.Series, second: pd.Series) -> float:
    """Return the two-sided Wilcoxon p-value for series indexed by image ID."""
    for index in (first.index, second.index):
        if isinstance(index, pd.RangeIndex) or index.hasnans or not index.is_unique:
            raise ValueError("Provide a unique, non-missing image ID index in each series.")
    if first.empty or not first.index.equals(second.index):
        raise ValueError("Both series must contain the same image IDs in the same order.")
    differences = first.to_numpy(dtype=float) - second.to_numpy(dtype=float)
    if not np.isfinite(differences).all():
        raise ValueError("Paired score differences must be finite.")
    return float(wilcoxon(differences).pvalue) if np.any(differences) else 1.0


def aggregate_patient_scores(
    predictions: pd.DataFrame, *, score_columns: Sequence[str] = ("score",)
) -> pd.DataFrame:
    """Average image scores per patient and retain the single patient label."""
    scores = list(score_columns)
    if not scores or len(scores) != len(set(scores)) or {"patient_id", "label"} & set(scores):
        raise ValueError("Provide distinct score columns separate from the patient ID and label.")
    required = ["patient_id", "label", *scores]
    missing = set(required) - set(predictions.columns)
    if missing:
        raise ValueError(f"Missing patient-score columns: {sorted(missing)}")
    if predictions.empty or predictions["patient_id"].isna().any():
        raise ValueError("Provide image scores with non-missing patient IDs.")
    if not predictions["label"].isin([0, 1]).all():
        raise ValueError("Labels must be binary.")
    values = predictions[scores].astype(float)
    if not np.isfinite(values.to_numpy()).all():
        raise ValueError("Scores must be finite.")
    frame = pd.concat([predictions[["patient_id", "label"]], values], axis=1)
    patients = frame.groupby("patient_id", sort=True, observed=True)
    if patients["label"].nunique().gt(1).any():
        raise ValueError("A patient has conflicting image labels.")
    return patients.agg({"label": "first", **dict.fromkeys(scores, "mean")}).reset_index()
