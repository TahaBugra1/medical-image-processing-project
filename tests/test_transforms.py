import albumentations as A
import numpy as np
import pytest

from busbra.data.transforms import build_transforms, letterbox, unletterbox

SHAPES = [(300, 479), (579, 268)]  # BUS-BRA sizes range 240-579 x 268-478


def _sample(shape, seed=0):
    rng = np.random.default_rng(seed)
    image = rng.integers(0, 256, size=shape, dtype=np.uint8)
    mask = np.zeros(shape, dtype=np.uint8)
    h, w = shape
    mask[h // 4 : h // 2, w // 3 : 2 * w // 3] = 1
    return image, mask


def _dice(a, b):
    a, b = a > 0, b > 0
    return 2 * np.logical_and(a, b).sum() / (a.sum() + b.sum())


def _walk(transform):
    yield transform
    for child in getattr(transform, "transforms", []) or []:
        yield from _walk(child)


@pytest.mark.parametrize("shape", SHAPES)
def test_letterbox_outputs_square_and_binary_mask(shape):
    image, mask = _sample(shape)
    out = letterbox(256)(image=image, mask=mask)
    assert out["image"].shape == (256, 256)
    assert out["mask"].shape == (256, 256)
    assert set(np.unique(out["mask"])) <= {0, 1}
    assert out["mask"].sum() > 0


@pytest.mark.parametrize("shape", SHAPES)
def test_unletterbox_restores_original_size_and_mask(shape):
    image, mask = _sample(shape)
    boxed = letterbox(256)(image=image, mask=mask)["mask"]
    restored = unletterbox(boxed, shape, 256)
    assert restored.shape == shape
    assert set(np.unique(restored)) <= {0, 1}
    assert _dice(restored, mask) >= 0.95


def test_unletterbox_float_probability_map_keeps_range():
    prob = np.full((256, 256), 0.7, dtype=np.float32)
    restored = unletterbox(prob, (300, 479), 256)
    assert restored.shape == (300, 479)
    assert restored.dtype == np.float32
    assert np.allclose(restored, 0.7, atol=1e-5)


def test_train_transforms_have_no_vertical_flip():
    transform = build_transforms({"data": {"image_size": 256}}, train=True)
    forbidden = (A.VerticalFlip, A.Transpose, A.RandomRotate90)
    assert not any(isinstance(t, forbidden) for t in _walk(transform))
    assert any(isinstance(t, A.HorizontalFlip) for t in _walk(transform))


def test_train_transform_keeps_mask_binary_and_size():
    transform = build_transforms({"data": {"image_size": 256}}, train=True, seed=0)
    image, mask = _sample((300, 479))
    for _ in range(20):
        out = transform(image=image, mask=mask)
        assert out["image"].shape == (256, 256)
        assert out["mask"].shape == (256, 256)
        assert set(np.unique(out["mask"])) <= {0, 1}


def test_eval_transform_is_deterministic():
    transform = build_transforms({"data": {"image_size": 256}}, train=False)
    image, mask = _sample((300, 479))
    first = transform(image=image, mask=mask)
    second = transform(image=image, mask=mask)
    assert np.array_equal(first["image"], second["image"])
    assert np.array_equal(first["mask"], second["mask"])


def test_build_transforms_without_augment_section_uses_defaults():
    transform = build_transforms({}, train=True)
    image, mask = _sample((300, 479))
    assert transform(image=image, mask=mask)["image"].shape == (256, 256)


def test_augment_values_come_from_config():
    cfg = {
        "data": {"image_size": 256},
        "augment": {"hflip_p": 0.0, "affine_p": 0.0, "brightness_contrast_p": 0.0, "noise_p": 0.0},
    }
    image, mask = _sample((300, 479))
    train = build_transforms(cfg, train=True)(image=image, mask=mask)
    evaluation = build_transforms(cfg, train=False)(image=image, mask=mask)
    assert np.array_equal(train["image"], evaluation["image"])
    assert np.array_equal(train["mask"], evaluation["mask"])


def _intensity_only_cfg(**augment):
    base = {"hflip_p": 0.0, "affine_p": 0.0, "brightness_contrast_p": 0.0, "noise_p": 0.0}
    return {"data": {"image_size": 256}, "augment": {**base, **augment}}


def test_train_transform_is_reproducible_with_seed():
    cfg = {"data": {"image_size": 256}}
    image, mask = _sample((300, 479))
    first = build_transforms(cfg, train=True, seed=42)(image=image, mask=mask)
    second = build_transforms(cfg, train=True, seed=42)(image=image, mask=mask)
    assert np.array_equal(first["image"], second["image"])
    assert np.array_equal(first["mask"], second["mask"])


def test_affine_keeps_lesion_aspect_ratio():
    # Scale-only affine on a square lesion: x and y must scale together.
    cfg = _intensity_only_cfg(affine_p=1.0, scale=[0.8, 1.2], rotate=[0, 0], translate=[0, 0])
    image = np.full((256, 256), 128, dtype=np.uint8)
    mask = np.zeros((256, 256), dtype=np.uint8)
    mask[78:178, 78:178] = 1
    transform = build_transforms(cfg, train=True, seed=0)
    for _ in range(10):
        out = transform(image=image, mask=mask)["mask"]
        rows, cols = np.nonzero(out)
        height = rows.max() - rows.min() + 1
        width = cols.max() - cols.min() + 1
        assert abs(height - width) <= 2


@pytest.mark.parametrize("shape", SHAPES)
def test_train_transform_keeps_padding_zero(shape):
    # Letterbox pad area must stay 0 in training as in evaluation.
    cfg = _intensity_only_cfg(brightness_contrast_p=1.0, noise_p=1.0)
    image = np.full(shape, 128, dtype=np.uint8)
    mask = np.zeros(shape, dtype=np.uint8)
    out = build_transforms(cfg, train=True, seed=0)(image=image, mask=mask)
    pad = letterbox(256)(image=np.ones(shape, dtype=np.uint8), mask=mask)["image"] == 0
    assert pad.any()
    assert (out["image"][pad] == 0).all()


def test_build_transforms_accepts_empty_data_section():
    image, mask = _sample((300, 479))
    out = build_transforms({"data": None}, train=False)(image=image, mask=mask)
    assert out["image"].shape == (256, 256)


def test_noise_strength_comes_from_config():
    cfg = _intensity_only_cfg(noise_p=1.0, noise_std=[0.0, 0.0])
    image, mask = _sample((300, 479))
    train = build_transforms(cfg, train=True, seed=0)(image=image, mask=mask)
    evaluation = build_transforms(cfg, train=False)(image=image, mask=mask)
    assert np.array_equal(train["image"], evaluation["image"])
