"""Patient-level outer and inner splits for BUS-BRA."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


@dataclass(frozen=True)
class FoldSplit:
    """Image metadata for one outer test fold and its inner validation split."""

    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame


def make_fold_split(
    metadata: pd.DataFrame,
    fold: int,
    *,
    fold_column: str = "fold5",
    val_fraction: float = 0.15,
    seed: int = 42,
) -> FoldSplit:
    """Split metadata without allowing a patient to cross train/val/test.

    The official fold is reserved as the outer test set. The remaining patients
    are divided with ``StratifiedGroupKFold`` to form train and validation sets.
    """
    required = {"ID", "patient_id", "label", fold_column}
    missing = required - set(metadata.columns)
    if missing:
        raise ValueError(f"Metadata is missing required columns: {sorted(missing)}")
    if metadata.empty:
        raise ValueError("Metadata must contain at least one image.")
    if metadata[list(required)].isna().any().any():
        raise ValueError("Metadata contains missing IDs, labels, patient IDs, or fold values.")
    if metadata["ID"].duplicated().any():
        raise ValueError("Metadata contains duplicate image IDs.")
    if not 0 < val_fraction < 0.5:
        raise ValueError("val_fraction must be greater than 0 and less than 0.5.")
    if not pd.api.types.is_numeric_dtype(metadata["label"].dtype):
        raise ValueError("Labels must be numeric binary values (0=benign, 1=malignant).")
    if not set(metadata["label"].unique()).issubset({0, 1}):
        raise ValueError("Labels must use 0=benign and 1=malignant.")

    patients = metadata.groupby("patient_id", sort=False).agg(
        label_count=("label", "nunique"),
        fold_count=(fold_column, "nunique"),
    )
    if (patients["label_count"] != 1).any():
        raise ValueError("Each patient must have exactly one label.")
    if (patients["fold_count"] != 1).any():
        raise ValueError(f"Each patient must belong to exactly one {fold_column} fold.")

    if fold not in set(metadata[fold_column].unique()):
        raise ValueError(f"Fold {fold!r} is not present in {fold_column}.")

    test_mask = metadata[fold_column] == fold
    test = metadata.loc[test_mask].copy().reset_index(drop=True)
    pool = metadata.loc[~test_mask].copy()
    patient_table = (
        pool[["patient_id", "label"]]
        .drop_duplicates("patient_id")
        .reset_index(drop=True)
    )
    n_splits = max(2, ceil(1 / val_fraction))
    class_counts = patient_table["label"].value_counts()
    if len(class_counts) != 2 or class_counts.min() < n_splits:
        raise ValueError(
            f"Cannot create {n_splits} stratified validation folds: "
            "each class needs at least that many training patients."
        )

    splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    train_patient_idx, val_patient_idx = next(
        splitter.split(
            X=np.zeros((len(patient_table), 1)),
            y=patient_table["label"],
            groups=patient_table["patient_id"],
        )
    )
    train_patients = set(patient_table.iloc[train_patient_idx]["patient_id"])
    val_patients = set(patient_table.iloc[val_patient_idx]["patient_id"])
    train = pool.loc[pool["patient_id"].isin(train_patients)].copy().reset_index(drop=True)
    validation = pool.loc[pool["patient_id"].isin(val_patients)].copy().reset_index(drop=True)

    if (
        set(train["patient_id"]) & set(validation["patient_id"])
        or set(train["patient_id"]) & set(test["patient_id"])
        or set(validation["patient_id"]) & set(test["patient_id"])
    ):
        raise RuntimeError("Patient leakage detected while constructing fold split.")
    if len(train) + len(validation) + len(test) != len(metadata):
        raise RuntimeError("Fold split did not assign every image exactly once.")

    return FoldSplit(train=train, validation=validation, test=test)
