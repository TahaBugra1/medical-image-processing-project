"""Segmentation models (U-Net / DeepLabV3+), loss, and optimizer parameter groups.

Models come from ``segmentation_models_pytorch`` with an ImageNet-pretrained
encoder (transfer learning). The grayscale image is repeated to 3 channels by
the dataset; ImageNet normalization is applied inside :class:`SegmentationNet`
so training and inference can never disagree on it.
"""

from __future__ import annotations

from typing import Any, Mapping

import segmentation_models_pytorch as smp
import torch
from torch import nn

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

ARCHITECTURES = {
    "Unet": smp.Unet,
    "DeepLabV3Plus": smp.DeepLabV3Plus,
}


class SegmentationNet(nn.Module):
    """Wrap an smp model: input in [0, 1] (N x 3 x H x W), output logits (N x 1 x H x W)."""

    def __init__(self, net: nn.Module) -> None:
        super().__init__()
        self.net = net
        self.register_buffer("mean", torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor(IMAGENET_STD).view(1, 3, 1, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net((x - self.mean) / self.std)


def build_segmentation_model(model_cfg: Mapping[str, Any]) -> SegmentationNet:
    arch = model_cfg.get("arch")
    if arch not in ARCHITECTURES:
        raise ValueError(f"Unknown segmentation arch {arch!r}; expected one of {sorted(ARCHITECTURES)}.")
    net = ARCHITECTURES[arch](
        encoder_name=model_cfg.get("encoder", "resnet34"),
        encoder_weights=model_cfg.get("encoder_weights"),
        in_channels=3,
        classes=1,
    )
    return SegmentationNet(net)


class DiceBCELoss(nn.Module):
    """Binary Dice loss + BCE, both on logits."""

    def __init__(self) -> None:
        super().__init__()
        self.dice = smp.losses.DiceLoss(mode="binary", from_logits=True)
        self.bce = nn.BCEWithLogitsLoss()

    def forward(self, logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return self.dice(logits, target) + self.bce(logits, target)


def build_loss(loss_cfg: Mapping[str, Any]) -> nn.Module:
    name = loss_cfg.get("name")
    if name != "dice_bce":
        raise ValueError(f"Unknown loss {name!r}; only 'dice_bce' is supported.")
    return DiceBCELoss()


def param_groups(model: SegmentationNet, lr_encoder: float, lr_decoder: float) -> list[dict]:
    """Encoder parameters get ``lr_encoder``; everything else (decoder, head) gets ``lr_decoder``."""
    encoder_ids = {id(p) for p in model.net.encoder.parameters()}
    encoder = [p for p in model.parameters() if id(p) in encoder_ids]
    rest = [p for p in model.parameters() if id(p) not in encoder_ids]
    return [
        {"params": encoder, "lr": lr_encoder},
        {"params": rest, "lr": lr_decoder},
    ]
