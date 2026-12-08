"""Patient-aware nested-CV experiments for handcrafted BUS-BRA features."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from busbra.data.splits import make_fold_split
from busbra.experiment import OUTPUTS_DIR, create_run, save_run_results
from busbra.metrics import classification_metrics
from busbra.classical.selection import build_selector, selected_feature_names

_NON_FEATURE_COLUMNS = {
    "id",
    "case",
    "case_id",
    "patient_id",
    "patientid",
    "subject_id",
    "patient",
    "label",
    "target",
    "outcome",
    "class",
    "y",
    "y_true",
    "diagnosis",
    "pathology",
    "histology",
    "birads",
    "bi-rads",
    "bi_rads",
    "device",
    "width",
    "height",
    "side",
    "bbox",
    "view",
}


def feature_columns(frame: pd.DataFrame) -> list[str]:
    """Return numeric feature columns while excluding identifiers and targets."""
    columns = []
    for column in frame.columns:
        normalized = str(column).strip().lower()
        if (
            normalized in _NON_FEATURE_COLUMNS
            or normalized.startswith(("fold", "valid_", "bbox_"))
            or not pd.api.types.is_numeric_dtype(frame[column].dtype)
            or pd.api.types.is_bool_dtype(frame[column].dtype)
            or pd.api.types.is_complex_dtype(frame[column].dtype)
        ):
            continue
        columns.append(column)
    if not columns:
        raise ValueError("Feature table contains no usable numeric feature columns.")
    return columns


def youden_threshold(y_true: Sequence[int], y_score: Sequence[float]) -> float:
    """Select the score threshold maximizing sensitivity + specificity - 1."""
    from sklearn.metrics import roc_curve

    truth = np.asarray(y_true)
    scores = np.asarray(y_score, dtype=float)
    if truth.ndim != 1 or scores.ndim != 1 or len(truth) != len(scores) or not len(truth):
        raise ValueError("y_true and y_score must be non-empty matching one-dimensional arrays.")
    if not set(np.unique(truth)).issubset({0, 1}) or len(np.unique(truth)) != 2:
        raise ValueError("Youden threshold requires both binary classes (0 and 1).")
    if not np.isfinite(scores).all():
        raise ValueError("y_score must contain only finite values.")

    false_positive_rate, true_positive_rate, thresholds = roc_curve(truth, scores)
    finite = np.isfinite(thresholds)
    if not finite.any():
        raise ValueError("Unable to select a finite Youden threshold.")
    youden_j = true_positive_rate[finite] - false_positive_rate[finite]
    return float(thresholds[finite][int(np.argmax(youden_j))])


def build_pipeline(
    estimator: Any,
    *,
    select_k: int | str | None = None,
    selection_method: str | None = None,
    selection_options: Mapping[str, Any] | None = None,
    seed: int = 42,
) -> Pipeline:
    """Build preprocessing and classification steps fitted within each CV split."""
    selector: Any = "passthrough"
    if selection_method is not None:
        if select_k is None:
            raise ValueError("select_k is required when selection_method is set.")
        selector = build_selector(
            selection_method,
            select_k,
            options=selection_options,
            seed=seed,
        )
    elif select_k is not None:
        selector = build_selector("anova", select_k, seed=seed)
    return Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
            ("scaler", StandardScaler()),
            ("selector", selector),
            ("classifier", estimator),
        ]
    )


def make_estimator(name: str, options: Mapping[str, Any]) -> Any:
    """Create one configured classifier; XGBoost stays an optional import."""
    if name == "svm":
        return SVC(**dict(options))
    if name == "random_forest":
        return RandomForestClassifier(**dict(options))
    if name == "knn":
        return KNeighborsClassifier(**dict(options))
    if name == "logistic_regression":
        return LogisticRegression(**dict(options))
    if name == "xgboost":
        try:
            from xgboost import XGBClassifier
        except ImportError as exc:
            raise ImportError("The xgboost model requires the 'xgboost' package.") from exc
        return XGBClassifier(**dict(options))
    raise ValueError(f"Unknown classifier {name!r}.")


def _scores(estimator: Pipeline, features: pd.DataFrame) -> np.ndarray:
    if hasattr(estimator, "decision_function"):
        return np.asarray(estimator.decision_function(features), dtype=float)
    return np.asarray(estimator.predict_proba(features)[:, 1], dtype=float)


def run_classical_fold(
    feature_table: pd.DataFrame,
    metadata: pd.DataFrame,
    *,
    fold: int,
    model_name: str,
    estimator_options: Mapping[str, Any],
    param_grid: Mapping[str, Sequence[Any]],
    seed: int = 42,
    val_fraction: float = 0.15,
    inner_splits: int = 4,
    select_k: int | str | None = None,
    selection_method: str | None = None,
    selection_options: Mapping[str, Any] | None = None,
    experiment_name: str | None = None,
    n_jobs: int = 1,
    output_root: Path = OUTPUTS_DIR,
    pipeline_cache: Path | None = None,
) -> dict[str, Any]:
    """Tune on patient-grouped inner CV, choose a threshold on validation, test once."""
    if inner_splits < 2:
        raise ValueError("inner_splits must be at least 2.")
    if selection_method is not None and select_k is None:
        raise ValueError("select_k is required when selection_method is set.")
    if "ID" not in feature_table.columns or feature_table["ID"].duplicated().any():
        raise ValueError("Feature table must contain unique image IDs in an 'ID' column.")

    feature_names = feature_columns(feature_table)
    if (
        select_k is not None
        and select_k != "all"
        and isinstance(select_k, (int, np.integer))
        and select_k > len(feature_names)
    ):
        raise ValueError(
            f"select_k={select_k} exceeds the {len(feature_names)} available features."
        )
    features = feature_table[["ID", *feature_names]].copy()
    features[feature_names] = features[feature_names].astype("float64")
    numeric_features = features[feature_names].to_numpy(dtype=float)
    if np.isinf(numeric_features).any():
        raise ValueError("Feature table contains infinite values.")
    required_metadata = ("ID", "patient_id", "label", "fold5")
    missing = set(required_metadata) - set(metadata.columns)
    if missing:
        raise ValueError(f"Metadata is missing required columns: {sorted(missing)}")
    joined = metadata[list(required_metadata)].merge(
        features,
        on="ID",
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    if not joined["_merge"].eq("both").all():
        raise ValueError("Feature table must contain exactly the metadata image IDs.")
    joined = joined.drop(columns="_merge")
    if len(features) != len(metadata):
        raise ValueError("Feature table must contain exactly the metadata image IDs.")

    split = make_fold_split(joined, fold=fold, val_fraction=val_fraction, seed=seed)
    x_train = split.train[feature_names]
    y_train = split.train["label"].to_numpy(dtype=int)
    groups = split.train["patient_id"].to_numpy()
    x_validation = split.validation[feature_names]
    y_validation = split.validation["label"].to_numpy(dtype=int)
    x_test = split.test[feature_names]
    y_test = split.test["label"].to_numpy(dtype=int)

    for name, labels in (("training", y_train), ("validation", y_validation), ("test", y_test)):
        if len(np.unique(labels)) != 2:
            raise ValueError(f"The {name} split must contain both classes.")
    patient_counts = (
        split.train[["patient_id", "label"]]
        .drop_duplicates("patient_id")["label"]
        .value_counts()
    )
    if len(patient_counts) != 2 or patient_counts.min() < inner_splits:
        raise ValueError(
            f"Each class needs at least {inner_splits} training patients for inner CV."
        )

    estimator = make_estimator(model_name, estimator_options)
    pipeline = build_pipeline(
        estimator,
        select_k=select_k,
        selection_method=selection_method,
        selection_options=selection_options,
        seed=seed,
    )
    if pipeline_cache is not None:
        pipeline.set_params(memory=str(pipeline_cache))
    search = GridSearchCV(
        pipeline,
        param_grid={
            f"classifier__{key}": values for key, values in param_grid.items()
        },
        scoring="roc_auc",
        cv=StratifiedGroupKFold(
            n_splits=inner_splits,
            shuffle=True,
            random_state=seed,
        ),
        refit=True,
        n_jobs=n_jobs,
        error_score="raise",
    )
    search.fit(x_train, y_train, groups=groups)

    validation_scores = _scores(search.best_estimator_, x_validation)
    threshold = youden_threshold(y_validation, validation_scores)
    test_scores = _scores(search.best_estimator_, x_test)
    test_predictions = (test_scores >= threshold).astype(int)
    metrics = classification_metrics(y_test, test_predictions, test_scores)
    selected_features = selected_feature_names(
        search.best_estimator_.named_steps["selector"],
        feature_names,
        method=selection_method or ("anova" if select_k is not None else None),
        k=select_k,
    )

    run_config = {
        "task": "classification",
        "model": model_name,
        "fold": fold,
        "seed": seed,
        "inner_splits": inner_splits,
        "val_fraction": val_fraction,
        "select_k": select_k,
        "selection_method": selection_method or ("anova" if select_k is not None else None),
        "selection_options": dict(selection_options or {}),
        "selection_basis": (
            "top_mean_absolute_pca_loading"
            if selection_method == "pca"
            else "selector_support"
            if selection_method is not None or select_k is not None
            else None
        ),
        "selected_features": selected_features,
        "feature_columns": feature_names,
        "estimator_options": dict(estimator_options),
        "parameter_grid": dict(param_grid),
        "best_params": search.best_params_,
        "validation_auc": float(roc_auc_score(y_validation, validation_scores)),
        "validation_youden_threshold": threshold,
    }
    run_dir = create_run(
        experiment_name or f"classical_{model_name}",
        fold=fold,
        config=run_config,
        seed=seed,
        output_root=output_root,
    )
    predictions = pd.DataFrame(
        {
            "ID": split.test["ID"].to_numpy(),
            "patient_id": split.test["patient_id"].to_numpy(),
            "label": y_test,
            "score": test_scores,
            "prediction": test_predictions,
            "threshold": threshold,
        }
    )
    save_run_results(run_dir, metrics, predictions)
    return {
        "metrics": metrics,
        "best_params": search.best_params_,
        "threshold": threshold,
        "selected_features": selected_features,
        "run_dir": run_dir,
    }
