"""Benign/malignant classification model (timm), weighted loss and parameter groups.

Mirrors :class:`busbra.models.segmentation.SegmentationNet`: ImageNet normalization
lives inside the model so training and inference cannot disagree on it.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import timm
import torch
from torch import nn

from busbra.models.segmentation import IMAGENET_MEAN, IMAGENET_STD


class ClassificationNet(nn.Module):
    """Wrap a timm model: input in [0, 1] (N x 3 x H x W), output one logit (N x 1)."""

    def __init__(self, net: nn.Module) -> None:
        super().__init__()
        self.net = net
        self.register_buffer("mean", torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor(IMAGENET_STD).view(1, 3, 1, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net((x - self.mean) / self.std)


def build_classification_model(model_cfg: Mapping[str, Any]) -> ClassificationNet:
    net = timm.create_model(
        model_cfg["name"],
        pretrained=bool(model_cfg.get("pretrained", False)),
        num_classes=1,
    )
    return ClassificationNet(net)


def param_groups(model: ClassificationNet, lr_backbone: float, lr_head: float) -> list[dict]:
    """Classifier head parameters get ``lr_head``; everything else gets ``lr_backbone``."""
    head_ids = {id(p) for p in model.net.get_classifier().parameters()}
    backbone = [p for p in model.parameters() if id(p) not in head_ids]
    head = [p for p in model.parameters() if id(p) in head_ids]
    return [
        {"params": backbone, "lr": lr_backbone},
        {"params": head, "lr": lr_head},
    ]


def positive_weight(labels: Sequence[int]) -> float:
    """Benign count / malignant count (label 1 = malignant)."""
    n_pos = sum(1 for y in labels if int(y) == 1)
    if n_pos == 0:
        raise ValueError("No malignant (label 1) samples; cannot compute pos_weight.")
    return (len(labels) - n_pos) / n_pos


def build_loss(pos_weight: float) -> nn.Module:
    return nn.BCEWithLogitsLoss(pos_weight=torch.tensor([float(pos_weight)]))
