"""Handcrafted grayscale features measured on a lesion mask (expert or predicted)."""

from __future__ import annotations

import copy
from functools import lru_cache
from numbers import Integral
from typing import Any, Mapping

import cv2
import numpy as np
import yaml
from scipy import ndimage
from skimage.feature import graycoprops, local_binary_pattern
from skimage.measure import perimeter as mask_perimeter, regionprops

from busbra.paths import PROJECT_ROOT

CONFIG_PATH = PROJECT_ROOT / "configs" / "handcrafted.yaml"
GLCM_PROPERTIES = ("contrast", "correlation", "energy", "homogeneity", "dissimilarity", "ASM")


@lru_cache(maxsize=1)
def _load_config() -> dict[str, Any]:
    with open(CONFIG_PATH, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def default_params() -> dict[str, Any]:
    """A fresh copy of ``configs/handcrafted.yaml``; editing it never changes the defaults."""
    return copy.deepcopy(_load_config())


def _merge(base: dict[str, Any], override: Mapping[str, Any], where: str = "params") -> dict[str, Any]:
    """Recursively overlay ``override`` on ``base``; lists and scalars are replaced whole.

    Keys missing from ``base`` are rejected so that a misspelled override cannot be
    silently ignored.
    """
    unknown = sorted(set(override) - set(base))
    if unknown:
        raise ValueError(f"Unknown handcrafted setting(s) {unknown} in {where}; choose from {sorted(base)}.")
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(merged[key], dict):
            merged[key] = _merge(merged[key], value, f"{where}.{key}")
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _glcm_offsets(distance: int) -> dict[int, tuple[int, int]]:
    """Row/column offsets per angle in degrees, following Haralick et al. (1973).

    Angles are measured in the displayed image (row axis pointing down): 45 degrees is
    the up-right / down-left diagonal, 135 the up-left / down-right one. Diagonal
    neighbours at distance ``d`` are ``d`` rows and ``d`` columns away. skimage's
    ``graycomatrix`` differs on both points (its pi/4 is our 135 degrees and its
    distance-2 diagonal is rounded to one pixel), so values are comparable only for 0
    and 90 degrees.
    """
    return {0: (0, distance), 45: (distance, -distance), 90: (distance, 0), 135: (distance, distance)}


def _glcm_features(
    image: np.ndarray, lesion: np.ndarray, levels: int, distances: list[int], prefix: str = "glcm"
) -> dict[str, float]:
    """Symmetric GLCM properties for every distance and angle, kept separate (not averaged)."""
    if isinstance(levels, bool) or not isinstance(levels, Integral) or not 2 <= levels <= 256:
        raise ValueError(f"GLCM levels must be an integer between 2 and 256, got {levels!r}.")
    quantized = image.astype(np.int32) * levels // 256
    height, width = image.shape
    features = {}
    for distance in distances:
        for angle, (dy, dx) in _glcm_offsets(distance).items():
            names = [f"{prefix}_d{distance}_a{angle}_{name.lower()}" for name in GLCM_PROPERTIES]
            inside = np.zeros((0, 0), dtype=bool)
            if height > dy and width > abs(dx):
                y = slice(0, height - dy)
                other_y = slice(dy, height)
                x = slice(max(0, -dx), min(width, width - dx))
                other_x = slice(max(0, dx), min(width, width + dx))
                inside = lesion[y, x] & lesion[other_y, other_x]
            if not inside.any():
                features.update(dict.fromkeys(names, np.nan))
                continue
            pair_ids = quantized[y, x][inside] * levels + quantized[other_y, other_x][inside]
            counts = np.bincount(pair_ids, minlength=levels**2).reshape(levels, levels)
            glcm = (counts + counts.T)[:, :, None, None]
            for name, prop in zip(names, GLCM_PROPERTIES):
                features[name] = float(graycoprops(glcm, prop)[0, 0])
    return features


def _contour_features(lesion: np.ndarray, resample: int, fourier_coefficients: int,
                      radial_bins: int) -> dict[str, float]:
    """Radial-length and Fourier descriptors of the largest outer contour.

    Only the largest connected component is traced, whereas the regionprops shape
    features use every foreground pixel; the two differ only for multi-part masks
    (3 of 1875 BUS-BRA expert masks).
    """
    contours, _ = cv2.findContours(lesion.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    points = max(contours, key=cv2.contourArea)[:, 0, :].astype(float)
    step = np.r_[0.0, np.cumsum(np.hypot(*np.diff(np.vstack((points, points[:1])), axis=0).T))]
    samples = np.linspace(0, step[-1], resample, endpoint=False)
    closed = np.vstack((points, points[:1]))
    x = np.interp(samples, step, closed[:, 0])
    y = np.interp(samples, step, closed[:, 1])

    radial = np.hypot(x - x.mean(), y - y.mean())
    radial = radial / radial.max()
    radial_mean = float(radial.mean())
    histogram = np.histogram(radial, bins=radial_bins, range=(0, 1))[0] / resample
    occupied = histogram[histogram > 0]
    above = radial[radial > radial_mean] - radial_mean
    features = {
        "shape_radial_mean": radial_mean,
        "shape_radial_std": float(radial.std()),
        "shape_radial_entropy_bits": float(-np.sum(occupied * np.log2(occupied))),
        "shape_radial_area_ratio": float(above.sum() / (resample * radial_mean)),
        "shape_radial_roughness": float(np.abs(np.diff(np.r_[radial, radial[:1]])).mean()),
    }

    spectrum = np.abs(np.fft.fft(x + 1j * y))
    scale = max(spectrum[1], spectrum[-1]) or np.nan
    for index in range(2, fourier_coefficients + 2):
        features[f"shape_fourier_{index}"] = float((spectrum[index] + spectrum[-index]) / scale)
    return features


def _ring_features(
    image: np.ndarray, lesion: np.ndarray, lesion_mean: float, width_ratio: float,
    glcm_levels: int, glcm_distances: list[int],
) -> dict[str, float]:
    """Peritumoral band of width ``width_ratio`` times the equivalent radius."""
    width = max(1, round(width_ratio * np.sqrt(lesion.sum() / np.pi)))
    distance = ndimage.distance_transform_edt(~lesion)
    ring = (distance > 0) & (distance <= width)
    names = ["ring_mean", "ring_std", "ring_p10", "ring_p50", "ring_p90", "ring_entropy_bits",
             "ring_lesion_contrast"]
    if not ring.any():
        features = dict.fromkeys(names, np.nan)
        empty = np.zeros_like(lesion)
        features.update(_glcm_features(image, empty, glcm_levels, glcm_distances, "ring_glcm"))
        return features
    values = image[ring].astype(float) / 255.0
    histogram = np.bincount(image[ring], minlength=256) / values.size
    occupied = histogram[histogram > 0]
    ring_mean = float(values.mean())
    p10, p50, p90 = np.percentile(values, (10, 50, 90))
    features = {
        "ring_mean": ring_mean,
        "ring_std": float(values.std()),
        "ring_p10": float(p10),
        "ring_p50": float(p50),
        "ring_p90": float(p90),
        "ring_entropy_bits": float(-np.sum(occupied * np.log2(occupied))),
        "ring_lesion_contrast": (ring_mean - lesion_mean) / (ring_mean + lesion_mean)
        if ring_mean + lesion_mean > 0 else np.nan,
    }
    rows, cols = np.nonzero(ring)
    box = slice(rows.min(), rows.max() + 1), slice(cols.min(), cols.max() + 1)
    features.update(_glcm_features(image[box], ring[box], glcm_levels, glcm_distances, "ring_glcm"))
    return features


def _acoustic_features(
    image: np.ndarray,
    lesion: np.ndarray,
    bbox: tuple[int, int, int, int],
    lesion_mean: float,
    ring_px: int,
) -> dict[str, float]:
    top, left, bottom, right = bbox
    depth = max(1, (bottom - top) // 2)
    width = max(1, (right - left) // 2)
    below = image[bottom : bottom + depth, left:right]
    lateral = np.concatenate((
        image[bottom : bottom + depth, max(0, left - width) : left].ravel(),
        image[bottom : bottom + depth, right : right + width].ravel(),
    ))
    lateral_mean = float(lateral.mean()) if lateral.size else np.nan
    ring = ndimage.binary_dilation(lesion, iterations=ring_px) & ~lesion
    edge = lesion & ~ndimage.binary_erosion(lesion)
    intensity = image.astype(float) / 255.0
    gradient = np.hypot(ndimage.sobel(intensity, axis=0), ndimage.sobel(intensity, axis=1)) / 8
    return {
        "posterior_lateral_ratio": float(below.mean() / lateral_mean)
        if below.size and lateral_mean > 0 else np.nan,
        "ring_minus_lesion_mean": float(intensity[ring].mean() - lesion_mean)
        if ring.any() else np.nan,
        "boundary_gradient_mean": float(gradient[edge].mean()),
    }


def extract_handcrafted(
    image: np.ndarray, mask: np.ndarray, params: Mapping[str, Any] | None = None
) -> dict[str, float]:
    """Return shape, intensity, texture and acoustic features for one aligned image.

    ``params`` overrides ``configs/handcrafted.yaml`` section by section, e.g.
    ``{"ring": {"enabled": False}}``; unspecified values keep their configured defaults.
    """
    params = _merge(default_params(), params or {})
    if image.dtype != np.uint8 or image.ndim != 2 or image.shape != mask.shape:
        raise ValueError("Expected a grayscale uint8 image and an aligned 2D mask.")
    lesion = mask != 0
    if not lesion.any():
        raise ValueError("The lesion mask is empty.")

    # Give all foreground components a single label so no part of the mask is discarded.
    region, = regionprops(lesion.astype(np.uint8))
    area = float(region.area)
    perimeter = float(region.perimeter)
    convex_perimeter = float(mask_perimeter(region.image_convex))
    top, left, bottom, right = region.bbox
    inside = image[lesion].astype(float) / 255.0
    mean, std = float(inside.mean()), float(inside.std())
    standardized = (inside - mean) / std if std > 0 else np.zeros_like(inside)
    histogram = np.bincount(image[lesion], minlength=256) / area
    occupied = histogram[histogram > 0]

    features = {
        "shape_area_px": area,
        "shape_perimeter_px": perimeter,
        "shape_solidity": float(region.solidity),
        "shape_circularity": 4 * np.pi * area / perimeter**2 if perimeter else np.nan,
        "shape_depth_width_ratio": (bottom - top) / (right - left),
        "shape_eccentricity": float(region.eccentricity),
        "shape_perimeter_to_convex_perimeter": perimeter / convex_perimeter if convex_perimeter else np.nan,
        "shape_extent": float(region.extent),
        "shape_orientation_deg": float(np.degrees(abs(region.orientation))),
        "intensity_mean": mean,
        "intensity_std": std,
        "intensity_skewness": float(np.mean(standardized**3)),
        "intensity_excess_kurtosis": float(np.mean(standardized**4) - 3) if std else 0.0,
        "intensity_entropy_bits": float(-np.sum(occupied * np.log2(occupied))),
    }
    features.update(_contour_features(lesion, **params["contour"]))
    for percentile, value in zip((10, 25, 50, 75, 90), np.percentile(inside, (10, 25, 50, 75, 90))):
        features[f"intensity_p{percentile}"] = float(value)

    cropped_image = image[top:bottom, left:right]
    cropped_lesion = lesion[top:bottom, left:right]
    features.update(_glcm_features(cropped_image, cropped_lesion, **params["glcm"]))
    for lbp_params in params["lbp"]:
        points, radius = lbp_params["points"], lbp_params["radius"]
        # Retain neighboring image pixels while computing LBP around the lesion.
        patch_y = slice(max(0, top - radius), bottom + radius)
        patch_x = slice(max(0, left - radius), right + radius)
        lbp = local_binary_pattern(image[patch_y, patch_x], points, radius, method="uniform")
        counts = np.bincount(lbp[lesion[patch_y, patch_x]].astype(int), minlength=points + 2)
        for index, count in enumerate(counts):
            features[f"lbp_p{points}_r{radius}_bin{index}"] = float(count / area)
    if params["ring"]["enabled"]:
        ring_params = {key: value for key, value in params["ring"].items() if key != "enabled"}
        features.update(_ring_features(image, lesion, mean, **ring_params))
    ring_px = params["acoustic"]["ring_px"]
    features.update(_acoustic_features(image, lesion, region.bbox, mean, ring_px))
    return features
