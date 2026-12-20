"""Filtered BUS-BRA images written once under ``data/processed/preprocessed/<method>/``.

``scripts/preprocess_images.py`` fills a method folder with one lossless PNG per image
and writes ``<method>.json`` next to it; :func:`read_preprocessed` reads them back.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from busbra.paths import PROCESSED_DIR
from busbra.preprocessing.filters import METHODS, default_params

CACHE_DIRNAME = "preprocessed"


def method_steps(method: str) -> list[str]:
    """Validated filter names of a cacheable method; ``"none"`` is the raw image and is not cached."""
    steps = [step.strip() for step in method.split("+")]
    unknown = [step for step in steps if step not in METHODS]
    if unknown:
        raise ValueError(f"Unknown preprocessing method(s) {unknown}; choose from {METHODS}.")
    if "none" in steps:
        raise ValueError("'none' is the raw image; read it with busbra.data.meta.read_image.")
    return steps


def method_params(method: str) -> dict[str, dict[str, Any]]:
    return {step: default_params(step) for step in method_steps(method)}


def preprocessed_dir(method: str, root: Path | None = None) -> Path:
    name = "+".join(method_steps(method))
    return Path(root if root is not None else PROCESSED_DIR) / CACHE_DIRNAME / name


def provenance_path(method: str, root: Path | None = None) -> Path:
    folder = preprocessed_dir(method, root)
    return folder.with_name(f"{folder.name}.json")


def require_preprocessed(method: str, root: Path | None = None) -> None:
    """Fail before training if ``method`` is unknown or its cache folder is missing; ``"none"`` passes."""
    if method == "none":
        return
    folder = preprocessed_dir(method, root)
    if not folder.is_dir():
        raise FileNotFoundError(
            f"No preprocessed cache {folder}; run: python scripts/preprocess_images.py --method {method}"
        )


def read_preprocessed(method: str, image_id: str, root: Path | None = None) -> np.ndarray:
    """Cached filtered image as grayscale uint8 (H, W), same size as the raw image."""
    path = preprocessed_dir(method, root) / f"{image_id}.png"
    if not path.is_file():
        raise FileNotFoundError(
            f"No cached image {path}; run: python scripts/preprocess_images.py --method {method}"
        )
    return np.array(Image.open(path).convert("L"))
