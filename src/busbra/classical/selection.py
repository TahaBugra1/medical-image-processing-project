"""Fold-local feature selectors for classical BUS-BRA experiments."""

from __future__ import annotations

from collections.abc import Mapping
from functools import partial
from numbers import Integral
from typing import Any

import numpy as np
import pandas as pd
from sklearn import __version__ as sklearn_version
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import (
    RFE,
    SelectFromModel,
    SelectKBest,
    f_classif,
    mutual_info_classif,
)
from sklearn.linear_model import LogisticRegression
from sklearn.utils.validation import check_is_fitted


class MRMRSelector(TransformerMixin, BaseEstimator):
    """scikit-learn-compatible mRMR transformer with deterministic column names."""

    def __init__(self, k: int | str, *, n_jobs: int = 1) -> None:
        self.k = k
        self.n_jobs = n_jobs

    def fit(self, X: Any, y: Any) -> MRMRSelector:
        values = np.asarray(X, dtype=float)
        labels = np.asarray(y)
        if values.ndim != 2 or values.shape[0] != len(labels):
            raise ValueError("mRMR expects a 2D feature matrix aligned with y.")
        if values.shape[1] == 0:
            raise ValueError("mRMR requires at least one feature.")
        count = _feature_count(self.k, values.shape[1])

        try:
            from mrmr import mrmr_classif
        except ImportError as exc:
            raise ImportError("The mRMR selector requires the 'mrmr-selection' package.") from exc

        self.n_features_in_ = values.shape[1]
        self.feature_names_in_ = np.asarray(
            [f"feature_{index}" for index in range(self.n_features_in_)],
            dtype=object,
        )
        frame = pd.DataFrame(values, columns=self.feature_names_in_)
        selected_names = mrmr_classif(
            X=frame,
            y=pd.Series(labels),
            K=count,
            n_jobs=self.n_jobs,
            show_progress=False,
        )
        self.selected_indices_ = np.asarray(
            [frame.columns.get_loc(name) for name in selected_names],
            dtype=int,
        )
        return self

    def transform(self, X: Any) -> np.ndarray:
        check_is_fitted(self, "selected_indices_")
        values = np.asarray(X, dtype=float)
        if values.ndim != 2 or values.shape[1] != self.n_features_in_:
            raise ValueError("mRMR transform input has a different feature shape from fit.")
        return values[:, self.selected_indices_]

    def get_support(self, indices: bool = False) -> np.ndarray:
        check_is_fitted(self, "selected_indices_")
        if indices:
            return self.selected_indices_.copy()
        support = np.zeros(self.n_features_in_, dtype=bool)
        support[self.selected_indices_] = True
        return support


def _feature_count(k: int | str, n_features: int) -> int:
    if k == "all":
        return n_features
    if isinstance(k, bool) or not isinstance(k, Integral) or not 1 <= k <= n_features:
        raise ValueError(f"k must be 'all' or an integer from 1 to {n_features}.")
    return int(k)


def build_selector(
    method: str,
    k: int | str,
    *,
    options: Mapping[str, Any] | None = None,
    seed: int = 42,
) -> Any:
    """Create one selector to be fitted inside the model pipeline."""
    settings = dict(options or {})
    if k != "all" and (
        isinstance(k, bool) or not isinstance(k, Integral) or k < 1
    ):
        raise ValueError("k must be 'all' or a positive integer.")
    if method == "anova":
        return SelectKBest(score_func=f_classif, k=k)
    if method == "mutual_info":
        return SelectKBest(
            score_func=partial(mutual_info_classif, random_state=seed),
            k=k,
        )
    if method == "mrmr":
        return MRMRSelector(k, n_jobs=int(settings.get("n_jobs", 1)))
    if method == "rfe":
        estimator = LogisticRegression(
            C=float(settings.get("C", 1.0)),
            class_weight="balanced",
            max_iter=int(settings.get("max_iter", 2000)),
            random_state=seed,
            solver="liblinear",
        )
        return RFE(
            estimator=estimator,
            n_features_to_select=1.0 if k == "all" else k,
            step=settings.get("step", 1),
        )
    if method == "lasso":
        lasso_options = {
            "C": float(settings.get("C", 1.0)),
            "class_weight": "balanced",
            "max_iter": int(settings.get("max_iter", 2000)),
            "random_state": seed,
        }
        version = tuple(int(part) for part in sklearn_version.split(".")[:2])
        if version >= (1, 8):
            lasso_options.update(l1_ratio=1.0, solver="saga")
        else:
            lasso_options.update(penalty="l1", solver="liblinear")
        estimator = LogisticRegression(**lasso_options)
        return SelectFromModel(
            estimator=estimator,
            max_features=None if k == "all" else k,
            threshold=np.nextafter(0.0, 1.0) if k == "all" else -np.inf,
        )
    if method == "rf_importance":
        estimator = RandomForestClassifier(
            class_weight="balanced",
            n_estimators=int(settings.get("n_estimators", 300)),
            n_jobs=int(settings.get("n_jobs", 1)),
            random_state=seed,
        )
        return SelectFromModel(
            estimator=estimator,
            max_features=None if k == "all" else k,
            threshold=-np.inf,
        )
    if method == "pca":
        return PCA(
            n_components=None if k == "all" else k,
            svd_solver="full",
        )
    raise ValueError(
        "Unknown feature selector {!r}; expected one of anova, mutual_info, "
        "mrmr, rfe, lasso, rf_importance, or pca.".format(method)
    )


def selected_feature_names(
    selector: Any,
    feature_names: list[str],
    *,
    method: str | None,
    k: int | str | None,
) -> list[str]:
    """Map a fitted selector back to source features for fold stability reports."""
    if method is None:
        return list(feature_names)
    if method == "pca":
        importance = np.abs(selector.components_).mean(axis=0)
        count = len(feature_names) if k == "all" else min(int(k), len(feature_names))
        indices = np.argsort(-importance, kind="stable")[:count]
    else:
        indices = np.flatnonzero(selector.get_support())
    return [feature_names[int(index)] for index in indices]
