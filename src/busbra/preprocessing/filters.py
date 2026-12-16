"""Speckle reduction and contrast enhancement filters for BUS-BRA images.

Every filter takes and returns a grayscale ``uint8`` (H, W) array. Parameters are
read from ``configs/preprocessing.yaml``; :func:`apply` can override them and can
chain filters left to right, e.g. ``apply(img, "srad+clahe")``.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Callable, Mapping

import cv2
import numpy as np
import yaml

from busbra.paths import PROJECT_ROOT

CONFIG_PATH = PROJECT_ROOT / "configs" / "preprocessing.yaml"


@lru_cache(maxsize=1)
def _config() -> dict[str, dict[str, Any]]:
    return yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))


def default_params(method: str) -> dict[str, Any]:
    """Configured parameters of one filter (empty for ``"none"``)."""
    return dict(_config().get(method, {}))


def median(img: np.ndarray, ksize: int) -> np.ndarray:
    return cv2.medianBlur(img, ksize)


def bilateral(img: np.ndarray, d: int, sigma_color: float, sigma_space: float) -> np.ndarray:
    return cv2.bilateralFilter(img, d, sigma_color, sigma_space)


def nlm(img: np.ndarray, h: float, template_window: int, search_window: int) -> np.ndarray:
    return cv2.fastNlMeansDenoising(img, None, h, template_window, search_window)


def clahe(img: np.ndarray, clip_limit: float, tile_grid: int) -> np.ndarray:
    return cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_grid, tile_grid)).apply(img)


def srad(img: np.ndarray, iterations: int, dt: float, rho: float) -> np.ndarray:
    """Speckle reducing anisotropic diffusion (Yu and Acton, 2002).

    The speckle scale starts as the coefficient of variation of the non-zero
    pixels and decays as ``q0(t) = q0 * exp(-rho * t)``. Borders are replicated.
    """
    if not 0 < dt <= 0.25:
        raise ValueError("SRAD needs 0 < dt <= 0.25 for a stable update.")
    image = img.astype(np.float64) + 1.0  # keep every pixel positive for the ratios below
    valid = img > 0
    if not valid.any():
        return img.copy()
    q0_initial = image[valid].std() / image[valid].mean()
    if q0_initial == 0:
        return img.copy()

    for step in range(iterations):
        q0_sq = (q0_initial * np.exp(-rho * step * dt)) ** 2
        padded = np.pad(image, 1, mode="edge")
        d_north = padded[:-2, 1:-1] - image
        d_south = padded[2:, 1:-1] - image
        d_west = padded[1:-1, :-2] - image
        d_east = padded[1:-1, 2:] - image

        gradient_sq = (d_north**2 + d_south**2 + d_west**2 + d_east**2) / image**2
        laplacian = (d_north + d_south + d_west + d_east) / image
        q_sq = (0.5 * gradient_sq - laplacian**2 / 16) / (1 + 0.25 * laplacian) ** 2
        coefficient = 1.0 / (1.0 + (q_sq - q0_sq) / (q0_sq * (1 + q0_sq)))
        coefficient = np.clip(coefficient, 0.0, 1.0)

        c_padded = np.pad(coefficient, 1, mode="edge")
        divergence = (
            c_padded[2:, 1:-1] * d_south
            + coefficient * d_north
            + c_padded[1:-1, 2:] * d_east
            + coefficient * d_west
        )
        image = image + dt / 4 * divergence

    return np.clip(np.rint(image - 1.0), 0, 255).astype(np.uint8)


FILTERS: dict[str, Callable[..., np.ndarray]] = {
    "median": median,
    "bilateral": bilateral,
    "nlm": nlm,
    "srad": srad,
    "clahe": clahe,
}
METHODS = ("none", *FILTERS)


def apply(
    img: np.ndarray,
    method: str = "none",
    params: Mapping[str, Mapping[str, Any]] | None = None,
) -> np.ndarray:
    """Apply one filter or a ``+``-separated chain; ``"none"`` returns the image unchanged.

    ``params`` overrides configured values per filter, e.g. ``{"median": {"ksize": 3}}``.
    """
    if img.dtype != np.uint8 or img.ndim != 2:
        raise ValueError("Expected a grayscale uint8 image of shape (H, W).")
    steps = [step.strip() for step in method.split("+")]
    unknown = [step for step in steps if step not in METHODS]
    if unknown:
        raise ValueError(f"Unknown preprocessing method(s) {unknown}; choose from {METHODS}.")

    out = img.copy()
    for step in steps:
        if step == "none":
            continue
        kwargs = {**default_params(step), **dict((params or {}).get(step, {}))}
        out = FILTERS[step](out, **kwargs)
    return out
