"""Per-image lesion descriptors used for exploratory data analysis.

These are quick, mask-based descriptors to understand the data. The full,
documented feature set for classification lives in ``busbra.features``.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.stats import mannwhitneyu
from skimage.measure import label, regionprops
from sklearn.metrics import roc_auc_score

from busbra.data.meta import read_image, read_mask

RING_PX = 10  # width of the peri-lesional ring used for contrast


def lesion_stats(img: np.ndarray, mask: np.ndarray) -> dict:
    h, w = mask.shape
    lab = label(mask)
    largest = max(regionprops(lab), key=lambda r: r.area)
    lesion = lab == largest.label

    minr, minc, maxr, maxc = largest.bbox
    ring = ndimage.binary_dilation(lesion, iterations=RING_PX) & ~lesion
    inside = img[lesion].astype(float)
    outside = img[ring].astype(float)
    cy, cx = largest.centroid
    return {
        "img_h": h,
        "img_w": w,
        "area_px": int(mask.sum()),
        "area_frac": float(mask.sum() / (h * w)),
        "depth_width_ratio": (maxr - minr) / (maxc - minc),  # >1 = "taller than wide"
        "solidity": float(largest.solidity),
        "circularity": float(4 * np.pi * largest.area / largest.perimeter**2) if largest.perimeter else np.nan,
        "eccentricity": float(largest.eccentricity),
        "mean_in": float(inside.mean()),
        "mean_ring": float(outside.mean()) if outside.size else np.nan,
        "contrast_ring_minus_in": float(outside.mean() - inside.mean()) if outside.size else np.nan,
        "std_in": float(inside.std()),
        "centroid_x": float(cx / w),
        "centroid_y": float(cy / h),
        "img_mean": float(img.mean()),
    }


def compute_lesion_stats(root: Path, meta: pd.DataFrame, cache: Path | None = None) -> pd.DataFrame:
    if cache is not None and cache.exists():
        return pd.read_parquet(cache)
    rows = [{"ID": i, **lesion_stats(read_image(root, i), read_mask(root, i))} for i in meta["ID"]]
    stats = meta.merge(pd.DataFrame(rows), on="ID")
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        stats.to_parquet(cache, index=False)
    return stats


def univariate_separability(stats: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Per-descriptor benign vs malignant comparison (exploratory, whole dataset).

    AUC is direction-free (max(AUC, 1-AUC)). Image-level and descriptive only — not a
    model result, so no train/test split is involved.
    """
    out = []
    b, m = stats[stats.label == 0], stats[stats.label == 1]
    for c in cols:
        auc = roc_auc_score(stats["label"], stats[c])
        out.append(
            {
                "descriptor": c,
                "benign_median": b[c].median(),
                "benign_iqr": f"{b[c].quantile(.25):.3g}-{b[c].quantile(.75):.3g}",
                "malignant_median": m[c].median(),
                "malignant_iqr": f"{m[c].quantile(.25):.3g}-{m[c].quantile(.75):.3g}",
                "mannwhitney_p": mannwhitneyu(b[c], m[c]).pvalue,
                "auc": max(auc, 1 - auc),
                "higher_in": "malignant" if auc > 0.5 else "benign",
            }
        )
    return pd.DataFrame(out).sort_values("auc", ascending=False)
