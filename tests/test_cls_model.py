"""Tests for the classification model, loss and parameter groups."""

import pytest
import torch

from busbra.models.classification import (
    build_classification_model,
    build_loss,
    param_groups,
    positive_weight,
)
from busbra.models.segmentation import IMAGENET_MEAN, IMAGENET_STD


def _model():
    return build_classification_model({"name": "resnet18", "pretrained": False})


def test_output_is_one_logit_per_image():
    model = _model().eval()
    out = model(torch.rand(3, 3, 64, 64))
    assert out.shape == (3, 1)


def test_normalization_inside_model():
    model = _model()
    assert torch.allclose(model.mean.flatten(), torch.tensor(IMAGENET_MEAN))
    assert torch.allclose(model.std.flatten(), torch.tensor(IMAGENET_STD))


def test_param_groups_partition_all_parameters():
    model = _model()
    groups = param_groups(model, 1e-4, 1e-3)
    assert [g["lr"] for g in groups] == [1e-4, 1e-3]
    backbone_ids = {id(p) for p in groups[0]["params"]}
    head_ids = {id(p) for p in groups[1]["params"]}
    assert backbone_ids and head_ids
    assert backbone_ids.isdisjoint(head_ids)
    assert backbone_ids | head_ids == {id(p) for p in model.parameters()}
    assert head_ids == {id(p) for p in model.net.get_classifier().parameters()}


def test_positive_weight():
    assert positive_weight([0, 0, 0, 1]) == 3.0
    with pytest.raises(ValueError):
        positive_weight([0, 0])


def test_loss_uses_pos_weight():
    logits = torch.tensor([[0.3]])
    target = torch.tensor([[1.0]])
    weighted = build_loss(3.0)(logits, target)
    plain = build_loss(1.0)(logits, target)
    assert torch.isclose(weighted, 3 * plain)
