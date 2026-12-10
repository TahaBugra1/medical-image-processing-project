"""Handcrafted grayscale features measured on the expert lesion mask."""

from __future__ import annotations

import numpy as np
from scipy import ndimage
from skimage.feature import graycoprops, local_binary_pattern
from skimage.measure import perimeter as mask_perimeter, regionprops


def _glcm_features(image: np.ndarray, lesion: np.ndarray) -> dict[str, float]:
    """Average symmetric 16-level GLCM properties over four directions and two distances."""
    levels = 16
    quantized = image.astype(np.int32) // (256 // levels)
    height, width = image.shape
    matrices = []
    for distance in (1, 2):
        for dy, dx in ((0, distance), (distance, 0), (distance, distance), (distance, -distance)):
            y = slice(0, height - dy)
            other_y = slice(dy, height)
            x = slice(max(0, -dx), min(width, width - dx))
            other_x = slice(max(0, dx), min(width, width + dx))
            if height <= dy or width <= abs(dx):
                continue
            inside = lesion[y, x] & lesion[other_y, other_x]
            if not inside.any():
                continue
            pair_ids = quantized[y, x][inside] * levels + quantized[other_y, other_x][inside]
            counts = np.bincount(pair_ids, minlength=levels**2).reshape(levels, levels)
            matrices.append(counts + counts.T)
    properties = ("contrast", "correlation", "energy", "homogeneity", "dissimilarity", "ASM")
    if not matrices:
        return {f"glcm_{name.lower()}": np.nan for name in properties}
    glcm = np.stack(matrices, axis=-1)[:, :, None, :]
    return {f"glcm_{name.lower()}": float(graycoprops(glcm, name).mean()) for name in properties}


def _acoustic_features(
    image: np.ndarray,
    lesion: np.ndarray,
    bbox: tuple[int, int, int, int],
    lesion_mean: float,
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
    ring = ndimage.binary_dilation(lesion, iterations=5) & ~lesion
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


def extract_handcrafted(image: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    """Return shape, intensity, texture and acoustic features for one aligned image."""
    if image.dtype != np.uint8 or image.ndim != 2 or image.shape != mask.shape:
        raise ValueError("Expected a grayscale uint8 image and an aligned 2D mask.")
    lesion = mask != 0
    if not lesion.any():
        raise ValueError("The expert mask is empty.")

    # Give all foreground components a single label so no expert annotation is discarded.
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
        "intensity_mean": mean,
        "intensity_std": std,
        "intensity_skewness": float(np.mean(standardized**3)),
        "intensity_excess_kurtosis": float(np.mean(standardized**4) - 3) if std else 0.0,
        "intensity_entropy_bits": float(-np.sum(occupied * np.log2(occupied))),
    }
    for percentile, value in zip((10, 25, 50, 75, 90), np.percentile(inside, (10, 25, 50, 75, 90))):
        features[f"intensity_p{percentile}"] = float(value)

    cropped_image = image[top:bottom, left:right]
    cropped_lesion = lesion[top:bottom, left:right]
    features.update(_glcm_features(cropped_image, cropped_lesion))
    for points, radius in ((8, 1), (16, 2)):
        # Retain neighboring image pixels while computing LBP around the lesion.
        patch_y = slice(max(0, top - radius), bottom + radius)
        patch_x = slice(max(0, left - radius), right + radius)
        lbp = local_binary_pattern(image[patch_y, patch_x], points, radius, method="uniform")
        counts = np.bincount(lbp[lesion[patch_y, patch_x]].astype(int), minlength=points + 2)
        for index, count in enumerate(counts):
            features[f"lbp_p{points}_r{radius}_bin{index}"] = float(count / area)
    features.update(_acoustic_features(image, lesion, region.bbox, mean))
    return features
