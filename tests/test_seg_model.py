import pytest
import torch

from busbra.models.segmentation import build_loss, build_segmentation_model, param_groups


def _cfg(arch="Unet"):
    # No pretrained weights: tests must run offline and on CPU (CI).
    return {"arch": arch, "encoder": "resnet18", "encoder_weights": None}


@pytest.mark.parametrize("arch", ["Unet", "DeepLabV3Plus"])
def test_both_archs_output_logits_with_input_shape(arch):
    model = build_segmentation_model(_cfg(arch))
    logits = model(torch.rand(2, 3, 64, 64))
    assert logits.shape == (2, 1, 64, 64)


def test_unknown_arch_rejected():
    with pytest.raises(ValueError):
        build_segmentation_model(_cfg("Foo"))


def test_dice_bce_near_zero_for_perfect_prediction():
    torch.manual_seed(0)
    target = (torch.rand(2, 1, 32, 32) > 0.5).float()
    loss_fn = build_loss({"name": "dice_bce"})
    perfect = loss_fn((target * 2 - 1) * 20, target)
    wrong = loss_fn(-(target * 2 - 1) * 20, target)
    assert perfect.item() < 0.01
    assert wrong.item() > 1.0


def test_unknown_loss_rejected():
    with pytest.raises(ValueError):
        build_loss({"name": "focal"})


def test_param_groups_partition_all_parameters():
    model = build_segmentation_model(_cfg())
    groups = param_groups(model, lr_encoder=1e-4, lr_decoder=1e-3)
    assert sorted(group["lr"] for group in groups) == [1e-4, 1e-3]
    ids = [{id(p) for p in group["params"]} for group in groups]
    assert not ids[0] & ids[1]
    assert ids[0] | ids[1] == {id(p) for p in model.parameters()}
    encoder_ids = {id(p) for p in model.net.encoder.parameters()}
    assert encoder_ids in ids
