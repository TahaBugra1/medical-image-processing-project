"""Frozen ImageNet CNN features of lesion ROIs (no training, no labels).

The extractor sees exactly the T4 ROI eval input (``build_roi_transforms(train=False)``,
3 grayscale-replicated channels in [0, 1]) and returns the pooled penultimate features.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd
import timm
import torch
from torch import nn
from torch.utils.data import DataLoader

from busbra.data.roi import ROIDataset, build_roi_transforms
from busbra.experiment import set_seed
from busbra.models.segmentation import IMAGENET_MEAN, IMAGENET_STD


class CNNFeatureExtractor(nn.Module):
    """ImageNet-normalise a [0, 1] batch and return the network's pooled features."""

    def __init__(self, net: nn.Module) -> None:
        super().__init__()
        self.net = net
        self.register_buffer("mean", torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor(IMAGENET_STD).view(1, 3, 1, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net((x - self.mean) / self.std)


def build_feature_extractor(model_cfg: Mapping[str, Any]) -> CNNFeatureExtractor:
    """timm backbone without classifier head, in ``eval()`` mode."""
    net = timm.create_model(
        model_cfg["name"], pretrained=bool(model_cfg.get("pretrained", False)), num_classes=0
    )
    return CNNFeatureExtractor(net).eval()


def configure_exact_inference(seed: int) -> dict[str, bool]:
    """Seed and switch off TF32; returns the flags as read back from torch."""
    set_seed(seed)
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    return {
        "cudnn_allow_tf32": bool(torch.backends.cudnn.allow_tf32),
        "matmul_allow_tf32": bool(torch.backends.cuda.matmul.allow_tf32),
        "cudnn_deterministic": bool(torch.backends.cudnn.deterministic),
        "cudnn_benchmark": bool(torch.backends.cudnn.benchmark),
    }


def extract_cnn_features(
    metadata: pd.DataFrame,
    root: Path,
    cfg: Mapping[str, Any],
    *,
    mask_source: str,
    model: nn.Module,
    device: str = "cpu",
    batch_size: int = 32,
    num_workers: int = 0,
    processed_root: Path | None = None,
) -> pd.DataFrame:
    """One row per image (metadata order): ``ID`` plus float32 ``f0..f{D-1}``."""
    preprocessing = cfg["data"].get("preprocessing") or "none"
    if preprocessing != "none":
        raise ValueError(
            f"data.preprocessing={preprocessing!r} is not wired into CNN feature extraction; use 'none'."
        )
    transform = build_roi_transforms(cfg, train=False, seed=int(cfg.get("seed", 42)))
    dataset = ROIDataset(
        metadata,
        root,
        transform=transform,
        channels=3,
        mask_source=mask_source,
        processed_root=processed_root,
    )
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=False, num_workers=num_workers)
    model = model.to(device).eval()
    ids: list[str] = []
    chunks: list[np.ndarray] = []
    with torch.inference_mode():
        for batch in loader:
            out = model(batch["image"].to(device))
            chunks.append(out.float().cpu().numpy().astype(np.float32))
            ids.extend(batch["ID"])
    values = np.concatenate(chunks, axis=0)
    table = pd.DataFrame(values, columns=[f"f{i}" for i in range(values.shape[1])])
    table.insert(0, "ID", ids)
    return table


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
