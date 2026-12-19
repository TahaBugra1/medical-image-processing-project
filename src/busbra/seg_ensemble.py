"""Proposed segmentation: equal-weight mean of four models' hflip-TTA probability maps.

The model list is fixed before any result is seen (PLAN decision log 2026-12-19); no
model is dropped or added based on validation or test scores. Averaging happens on
the letterboxed maps: un-letterboxing is a crop plus bilinear resize, which is linear,
so it equals averaging at the original size as long as every model shares one input
size (the caller checks this).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import torch
import yaml

from busbra.models.segmentation import build_segmentation_model
from busbra.segmentation import restore_prediction

ENSEMBLE_MODELS = (
    "seg_unet_r34",
    "seg_deeplabv3plus_r34",
    "seg_unet_r34_cos60",
    "seg_deeplabv3plus_r34_cos60",
)
# T3's pre-registered predicted-mask model; used where the ensemble mask is empty.
FALLBACK_MODEL = "seg_deeplabv3plus_r34"


def predict_probs(
    model: torch.nn.Module, loader, device: str, use_amp: bool, tta_hflip: bool
) -> dict[str, np.ndarray]:
    """Sigmoid maps per image ID; with ``tta_hflip`` the mean of the plain and the flipped-back flipped prediction."""
    model.eval()
    probs: dict[str, np.ndarray] = {}
    with torch.no_grad():
        for batch in loader:
            images = batch["image"].to(device, non_blocking=True)
            with torch.autocast(device_type=device, enabled=use_amp):
                prob = torch.sigmoid(model(images).float())
                if tta_hflip:
                    flipped = torch.sigmoid(model(torch.flip(images, dims=[-1])).float())
                    prob = (prob + torch.flip(flipped, dims=[-1])) / 2
            for image_id, value in zip(batch["ID"], prob[:, 0].float().cpu().numpy()):
                probs[image_id] = value
    return probs


def mean_probs(maps: Sequence[Mapping[str, np.ndarray]]) -> dict[str, np.ndarray]:
    if not maps:
        raise ValueError("maps must contain at least one model's predictions.")
    ids = set(maps[0])
    for other in maps[1:]:
        if set(other) != ids:
            raise ValueError("All models must predict the same image IDs.")
    out = {}
    for image_id in maps[0]:
        stack = [np.asarray(m[image_id], dtype=np.float32) for m in maps]
        if len({a.shape for a in stack}) != 1:
            raise ValueError(f"Probability maps for {image_id} differ in shape.")
        out[image_id] = np.mean(stack, axis=0)
    return out


def apply_empty_fallback(
    probs: Mapping[str, np.ndarray],
    fallback: Mapping[str, np.ndarray],
    original_hw: Mapping[str, tuple[int, int]],
    size: int,
    threshold: float,
    keep_largest: bool,
) -> tuple[dict[str, np.ndarray], list[str]]:
    """Swap in the fallback map wherever the restored mask would be empty; returns the swapped IDs."""
    out, replaced = dict(probs), []
    for image_id, prob in probs.items():
        hw = tuple(original_hw[image_id])
        if restore_prediction(prob, hw, size, threshold, keep_largest).any():
            continue
        if not restore_prediction(fallback[image_id], hw, size, threshold, keep_largest).any():
            raise ValueError(f"Ensemble and fallback masks are both empty for {image_id}.")
        out[image_id] = fallback[image_id]
        replaced.append(image_id)
    return out, replaced


def find_run(outputs: Path, experiment: str, fold: int) -> Path:
    """The one finished run folder ``<timestamp>_<experiment>_f<fold>`` (metrics.json and best.pt present)."""
    suffix = f"_{experiment}_f{fold}"
    matches = [
        path
        for path in Path(outputs).glob(f"*{suffix}")
        if path.is_dir()
        and "_" not in path.name[: -len(suffix)]
        and (path / "metrics.json").is_file()
        and (path / "best.pt").is_file()
    ]
    if not matches:
        raise FileNotFoundError(f"No finished run for {experiment} fold {fold} under {outputs}")
    if len(matches) > 1:
        raise ValueError(f"Several finished runs for {experiment} fold {fold}: {sorted(p.name for p in matches)}")
    return matches[0]


def load_model(run_dir: Path, device: str) -> tuple[torch.nn.Module, dict]:
    run_dir = Path(run_dir)
    cfg = yaml.safe_load((run_dir / "config.yaml").read_text(encoding="utf-8"))
    model = build_segmentation_model(cfg["model"])
    checkpoint = torch.load(run_dir / "best.pt", map_location=device, weights_only=True)
    model.load_state_dict(checkpoint["state_dict"])
    return model.to(device).eval(), cfg
