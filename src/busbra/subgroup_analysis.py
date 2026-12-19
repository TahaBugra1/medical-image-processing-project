"""Summarize binary test predictions by device or BI-RADS group."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from busbra.metrics import classification_metrics


def _wilson_rate(name: str, count: int, total: int) -> dict[str, float]:
    if total == 0:
        return {name: np.nan, f"{name}_ci_low": np.nan, f"{name}_ci_high": np.nan}
    interval = binomtest(count, total).proportion_ci(confidence_level=0.95, method="wilson")
    return {name: count / total, f"{name}_ci_low": interval.low, f"{name}_ci_high": interval.high}


def subgroup_metrics(
    predictions: pd.DataFrame, metadata: pd.DataFrame, *, group_column: str = "Device"
) -> pd.DataFrame:
    """Return image-level rates with Wilson intervals, and patient counts, by group."""
    if group_column not in {"Device", "BIRADS"}:
        raise ValueError("group_column must be 'Device' or 'BIRADS'.")
    columns = ["ID", "patient_id", "label", "score", "prediction"]
    required_metadata = ["ID", "patient_id", "label", group_column]
    for name, frame, required in (
        ("Predictions", predictions, columns), ("Metadata", metadata, required_metadata)
    ):
        missing = set(required) - set(frame.columns)
        if missing:
            raise ValueError(f"{name} is missing columns: {sorted(missing)}")
        if frame["ID"].isna().any() or not frame["ID"].is_unique:
            raise ValueError(f"{name} must contain unique, non-missing image IDs.")
    if predictions.empty or predictions["patient_id"].isna().any():
        raise ValueError("Predictions must contain image rows with patient IDs.")
    if not predictions["label"].isin([0, 1]).all() or not predictions["prediction"].isin([0, 1]).all():
        raise ValueError("Labels and predictions must be binary.")
    scores = predictions["score"].to_numpy(dtype=float)
    if not np.isfinite(scores).all():
        raise ValueError("Scores must be finite.")
    truth = metadata.set_index("ID")
    if not predictions["ID"].isin(truth.index).all():
        raise ValueError("A prediction image ID is absent from the metadata.")
    matched = truth.loc[predictions["ID"]]
    for column in ("patient_id", "label"):
        if not np.array_equal(predictions[column].to_numpy(), matched[column].to_numpy()):
            raise ValueError(f"Predictions do not match metadata {column} values.")
    if matched[group_column].isna().any():
        raise ValueError(f"Metadata contains missing {group_column} values for predicted images.")
    grouped = predictions[columns].assign(
        score=scores, **{group_column: matched[group_column].to_numpy()}
    )

    rows = []
    for group, images in grouped.groupby(group_column, sort=True, observed=True):
        metrics = classification_metrics(images["label"], images["prediction"], images["score"])
        tn, fp, fn, tp = (int(metrics[key]) for key in ("tn", "fp", "fn", "tp"))
        rows.append({
            group_column: group,
            "n_images": len(images),
            "n_patients": images["patient_id"].nunique(),
            "n_malignant": tp + fn,
            **_wilson_rate("sensitivity", tp, tp + fn),
            **_wilson_rate("specificity", tn, tn + fp),
            **_wilson_rate("malignant_miss_rate", fn, tp + fn),
            "auc": metrics["auc"],
        })
    return pd.DataFrame(rows)
