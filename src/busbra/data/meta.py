"""Metadata loading and image/mask I/O for BUS-BRA."""

from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from busbra.paths import data_root

LABELS = {"benign": 0, "malignant": 1}


def image_path(root: Path, image_id: str) -> Path:
    return root / "Images" / f"{image_id}.png"


def mask_path(root: Path, image_id: str) -> Path:
    # bus_0001-l -> mask_0001-l
    return root / "Masks" / f"mask_{image_id.split('_', 1)[1]}.png"


def load_metadata(root: Path | None = None) -> pd.DataFrame:
    """One row per image: bus_data.csv + official fold assignments.

    Added columns: patient_id, label (0 benign / 1 malignant), view (l/r/s),
    bbox_x/y/w/h, fold5, fold10. The official ``valid_k`` columns are dropped on
    purpose: their inner train/validation split is NOT patient-level.
    """
    root = Path(root) if root else data_root()
    df = pd.read_csv(root / "bus_data.csv")
    f5 = pd.read_csv(root / "5-fold-cv.csv")[["ID", "kFold"]].rename(columns={"kFold": "fold5"})
    f10 = pd.read_csv(root / "10-fold-cv.csv")[["ID", "kFold"]].rename(columns={"kFold": "fold10"})
    df = df.merge(f5, on="ID", how="left", validate="one_to_one")
    df = df.merge(f10, on="ID", how="left", validate="one_to_one")

    df["patient_id"] = df["Case"].astype(int)
    df["label"] = df["Pathology"].map(LABELS).astype(int)
    df["view"] = df["ID"].str.rsplit("-", n=1).str[1]
    bbox = df["BBOX"].map(ast.literal_eval)
    df[["bbox_x", "bbox_y", "bbox_w", "bbox_h"]] = pd.DataFrame(bbox.tolist(), index=df.index)
    return df


def read_image(root: Path, image_id: str) -> np.ndarray:
    """Grayscale uint8 array (H, W)."""
    return np.array(Image.open(image_path(root, image_id)).convert("L"))


def read_mask(root: Path, image_id: str) -> np.ndarray:
    """Binary uint8 array (H, W) with values {0, 1}."""
    return (np.array(Image.open(mask_path(root, image_id)).convert("L")) > 0).astype(np.uint8)
