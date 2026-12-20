import numpy as np
import pytest
import torch
import yaml

from busbra.models.segmentation import build_segmentation_model
from busbra.seg_ensemble import (
    ENSEMBLE_MODELS,
    FALLBACK_MODEL,
    apply_empty_fallback,
    find_run,
    load_model,
    mean_probs,
    predict_probs,
)


class _Ramp(torch.nn.Module):
    """Logit = image * column ramp: left-right asymmetric, so a flip changes the output."""

    def forward(self, x):
        ramp = torch.linspace(-2.0, 2.0, x.shape[-1]).view(1, 1, 1, -1)
        return x[:, :1] * ramp


def _batch():
    torch.manual_seed(0)
    return [{"image": torch.rand(2, 3, 4, 6), "ID": ["a", "b"]}]


def test_model_list_is_fixed():
    assert ENSEMBLE_MODELS == (
        "seg_unet_r34",
        "seg_deeplabv3plus_r34",
        "seg_unet_r34_cos60",
        "seg_deeplabv3plus_r34_cos60",
    )
    assert FALLBACK_MODEL == "seg_deeplabv3plus_r34"


def test_tta_averages_plain_and_flipped_back():
    model, loader = _Ramp(), _batch()
    x = loader[0]["image"]
    plain = torch.sigmoid(model(x))[:, 0].numpy()
    flipped_back = torch.flip(torch.sigmoid(model(torch.flip(x, dims=[-1]))), dims=[-1])[:, 0].numpy()

    no_tta = predict_probs(model, loader, "cpu", use_amp=False, tta_hflip=False)
    tta = predict_probs(model, loader, "cpu", use_amp=False, tta_hflip=True)

    np.testing.assert_allclose(no_tta["a"], plain[0], rtol=1e-6)
    np.testing.assert_allclose(tta["b"], (plain[1] + flipped_back[1]) / 2, rtol=1e-6)
    assert not np.allclose(tta["a"], no_tta["a"])


def test_mean_probs_averages_and_rejects_mismatch():
    first = {"a": np.zeros((2, 2), np.float32), "b": np.ones((2, 2), np.float32)}
    second = {"a": np.ones((2, 2), np.float32), "b": np.ones((2, 2), np.float32)}
    averaged = mean_probs([first, second])
    np.testing.assert_allclose(averaged["a"], 0.5)
    np.testing.assert_allclose(averaged["b"], 1.0)
    with pytest.raises(ValueError):
        mean_probs([first, {"a": first["a"]}])


def test_empty_fallback_replaces_only_empty():
    size = 8
    full = np.full((size, size), 0.9, np.float32)
    probs = {"a": np.full((size, size), 0.3, np.float32), "b": full}
    fallback = {"a": full * 0.99, "b": np.zeros((size, size), np.float32)}
    hw = {"a": (8, 8), "b": (8, 8)}
    out, replaced = apply_empty_fallback(probs, fallback, hw, size, threshold=0.5, keep_largest=True)
    assert replaced == ["a"]
    np.testing.assert_array_equal(out["a"], fallback["a"])
    np.testing.assert_array_equal(out["b"], probs["b"])


def test_empty_fallback_also_empty_raises():
    size = 8
    empty = np.full((size, size), 0.1, np.float32)
    with pytest.raises(ValueError, match="bus_0007"):
        apply_empty_fallback({"bus_0007": empty}, {"bus_0007": empty}, {"bus_0007": (8, 8)}, size, 0.5, True)


def _fake_run(outputs, name, complete=True):
    run = outputs / name
    run.mkdir(parents=True)
    if complete:
        (run / "metrics.json").write_text("{}", encoding="utf-8")
        (run / "best.pt").write_bytes(b"x")
    return run


def test_find_run_exact_name(tmp_path):
    wanted = _fake_run(tmp_path, "20261208T191759Z_seg_unet_r34_f1")
    _fake_run(tmp_path, "20261219T071548Z_seg_unet_r34_cos60_f1")
    _fake_run(tmp_path, "20261208T183942Z_seg_unet_r34_trial_f1")
    _fake_run(tmp_path, "20261209T000000Z_seg_unet_r34_f1", complete=False)
    assert find_run(tmp_path, "seg_unet_r34", 1) == wanted
    with pytest.raises(FileNotFoundError):
        find_run(tmp_path, "seg_unet_r34", 2)
    _fake_run(tmp_path, "20261210T000000Z_seg_unet_r34_f1")
    with pytest.raises(ValueError):
        find_run(tmp_path, "seg_unet_r34", 1)


def test_load_model_roundtrip(tmp_path):
    cfg = {"experiment": "seg_x", "model": {"arch": "Unet", "encoder": "resnet18", "encoder_weights": None}}
    torch.manual_seed(0)
    model = build_segmentation_model(cfg["model"]).eval()
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    torch.save({"state_dict": model.state_dict(), "epoch": 1, "val_dice": 0.5}, tmp_path / "best.pt")

    loaded, loaded_cfg = load_model(tmp_path, "cpu")
    x = torch.rand(1, 3, 64, 64)
    with torch.no_grad():
        torch.testing.assert_close(loaded(x), model(x))
    assert loaded_cfg == cfg
    assert not loaded.training
