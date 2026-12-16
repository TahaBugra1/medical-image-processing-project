"""Writers for shared artifacts under ``data/processed``."""

from __future__ import annotations

import hashlib
import json
import re
from numbers import Integral
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd
from PIL import Image

from busbra.paths import PROCESSED_DIR

_SAFE_COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


def _component(value: str, name: str) -> str:
    if not isinstance(value, str) or not _SAFE_COMPONENT.fullmatch(value):
        raise ValueError(f"{name} must contain only letters, numbers, '.', '_' or '-'.")
    return value


def _fold_number(fold: int) -> int:
    if isinstance(fold, bool) or not isinstance(fold, Integral) or fold < 1:
        raise ValueError("fold must be a positive integer.")
    return int(fold)


def _processed_root(root: Path | None) -> Path:
    return Path(root) if root is not None else PROCESSED_DIR


def _check_image_rows(frame: pd.DataFrame, artifact: str) -> None:
    if frame.empty:
        raise ValueError(f"{artifact} must contain at least one image row.")
    if "ID" not in frame.columns:
        raise ValueError(f"{artifact} must contain an 'ID' column.")
    if frame["ID"].isna().any() or frame["ID"].duplicated().any():
        raise ValueError(f"{artifact} image IDs must be present and unique.")


def _check_new_path(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite processed artifact: {path}")


def save_prediction_masks(
    masks: Mapping[str, np.ndarray],
    *,
    experiment: str,
    fold: int,
    root: Path | None = None,
    threshold: float = 0.5,
) -> Path:
    """Write one binary 8-bit PNG per image under ``pred_masks/<experiment>/fold_N``."""
    experiment = _component(experiment, "experiment")
    fold = _fold_number(fold)
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1.")
    if not masks:
        raise ValueError("masks must contain at least one image.")

    binary_masks = {}
    for image_id, mask in masks.items():
        image_id = _component(image_id, "image ID")
        array = np.asarray(mask)
        if array.ndim != 2 or array.size == 0:
            raise ValueError(f"Mask for {image_id} must be a non-empty HxW array.")
        if not np.isfinite(array).all():
            raise ValueError(f"Mask for {image_id} contains non-finite values.")
        binary_masks[image_id] = (array >= threshold).astype(np.uint8) * 255

    output_dir = _processed_root(root) / "pred_masks" / experiment / f"fold_{fold}"
    _check_new_path(output_dir)
    output_dir.mkdir(parents=True)
    for image_id, binary_mask in binary_masks.items():
        Image.fromarray(binary_mask).save(output_dir / f"{image_id}.png")
    return output_dir


def save_feature_table(
    features: pd.DataFrame,
    *,
    name: str,
    root: Path | None = None,
) -> Path:
    """Write an image-level feature table as Parquet under ``features/``."""
    name = _component(name, "name")
    _check_image_rows(features, "Feature table")
    output_path = _processed_root(root) / "features" / f"{name}.parquet"
    _check_new_path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    features.to_parquet(output_path, index=False)
    return output_path


def write_feature_provenance(table_path: Path, info: Mapping[str, Any]) -> Path:
    """Write ``<table>.json`` with ``info`` plus file hash and table shape; never overwrites."""
    table_path = Path(table_path)
    sidecar = table_path.with_suffix(".json")
    if sidecar.exists():
        raise FileExistsError(f"Provenance file already exists: {sidecar}")
    frame = pd.read_parquet(table_path)
    record = {
        **info,
        "table": table_path.name,
        "sha256": hashlib.sha256(table_path.read_bytes()).hexdigest(),
        "n_rows": int(len(frame)),
        "n_features": int(len(frame.columns) - 1),
    }
    sidecar.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    return sidecar


def save_processed_predictions(
    predictions: pd.DataFrame,
    *,
    experiment: str,
    fold: int,
    root: Path | None = None,
) -> Path:
    """Write per-image predictions as CSV under ``predictions/<experiment>/``."""
    experiment = _component(experiment, "experiment")
    fold = _fold_number(fold)
    _check_image_rows(predictions, "Predictions")
    output_path = (
        _processed_root(root)
        / "predictions"
        / experiment
        / f"fold_{fold}.csv"
    )
    _check_new_path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(output_path, index=False)
    return output_path
