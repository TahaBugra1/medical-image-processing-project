import copy

import cv2
import numpy as np
import pytest
from scipy import ndimage

from busbra.features.dictionary import feature_dictionary
from busbra.features.handcrafted import default_params, extract_handcrafted


def test_handcrafted_features_measure_lesion_and_posterior_regions():
    image = np.full((24, 24), 40, dtype=np.uint8)
    mask = np.zeros_like(image)
    mask[4:12, 8:16] = 1
    image[mask != 0] = 120
    image[12:16, 8:16] = 20

    features = extract_handcrafted(image, mask)

    assert features["shape_area_px"] == 64
    assert features["shape_depth_width_ratio"] == 1
    assert features["intensity_mean"] == pytest.approx(120 / 255)
    contrast = [value for key, value in features.items() if key.startswith("glcm_") and key.endswith("_contrast")]
    assert len(contrast) == 8 and all(value == 0 for value in contrast)
    assert features["posterior_lateral_ratio"] == pytest.approx(0.5)
    for prefix in ("lbp_p8_r1_", "lbp_p16_r2_"):
        assert sum(value for key, value in features.items() if key.startswith(prefix)) == pytest.approx(1)


def test_glcm_keeps_directions_separate():
    image = np.zeros((32, 32), dtype=np.uint8)
    image[::2] = 200
    mask = np.ones_like(image)

    features = extract_handcrafted(image, mask)

    assert features["glcm_d1_a0_contrast"] == 0
    assert features["glcm_d1_a90_contrast"] > 0
    assert features["glcm_d2_a90_contrast"] == 0
    assert sum(key.startswith("glcm_") for key in features) == 48


def _shape_mask(spikes: int = 0, scale: float = 1.0, angle: float = 0.0, size: int = 200):
    mask = np.zeros((size, size), dtype=np.uint8)
    theta = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    radius = 40 * scale * (1 + 0.3 * np.sin(spikes * theta) if spikes else np.ones_like(theta))
    x = size / 2 + radius * np.cos(theta + angle)
    y = size / 2 + radius * np.sin(theta + angle)
    cv2.fillPoly(mask, [np.round(np.column_stack((x, y))).astype(np.int32)], 1)
    return mask


def test_contour_features_separate_smooth_and_spiculated_lesions():
    image = np.full((200, 200), 80, dtype=np.uint8)
    circle = extract_handcrafted(image, _shape_mask())
    star = extract_handcrafted(image, _shape_mask(spikes=8))

    for name in ("shape_radial_std", "shape_radial_roughness", "shape_radial_area_ratio"):
        assert star[name] > circle[name]
    assert circle["shape_radial_std"] < 0.02
    assert star["shape_fourier_9"] > 10 * circle["shape_fourier_9"]


def test_fourier_descriptors_ignore_scale_and_rotation():
    image = np.full((200, 200), 80, dtype=np.uint8)
    base = extract_handcrafted(image, _shape_mask(spikes=5))
    moved = extract_handcrafted(image, _shape_mask(spikes=5, scale=1.5, angle=0.7))

    for index in range(2, 12):
        assert moved[f"shape_fourier_{index}"] == pytest.approx(base[f"shape_fourier_{index}"], abs=0.02)


def test_orientation_follows_major_axis():
    image = np.full((100, 100), 80, dtype=np.uint8)
    wide = np.zeros_like(image)
    wide[40:60, 20:80] = 1
    tall = wide.T.copy()

    assert extract_handcrafted(image, wide)["shape_orientation_deg"] == pytest.approx(90)
    assert extract_handcrafted(image, tall)["shape_orientation_deg"] == pytest.approx(0)


def test_ring_band_scales_with_lesion_and_measures_surroundings():
    image = np.full((200, 200), 60, dtype=np.uint8)
    mask = _shape_mask()
    distance = ndimage.distance_transform_edt(mask == 0)
    image[(distance > 0) & (distance <= 8)] = 180

    features = extract_handcrafted(image, mask)

    assert features["ring_mean"] == pytest.approx(180 / 255)
    assert features["ring_std"] == pytest.approx(0)
    assert features["ring_lesion_contrast"] == pytest.approx(0.5)
    assert sum(key.startswith("ring_glcm_") for key in features) == 24
    assert features["ring_minus_lesion_mean"] == pytest.approx(120 / 255)


def test_ring_group_can_be_disabled():
    image = np.full((200, 200), 60, dtype=np.uint8)
    params = copy.deepcopy(default_params())
    params["ring"]["enabled"] = False

    features = extract_handcrafted(image, _shape_mask(), params)

    assert not any(key.startswith(("ring_mean", "ring_glcm_")) for key in features)


def test_feature_dictionary_covers_every_column():
    image = np.full((200, 200), 60, dtype=np.uint8)
    names = list(extract_handcrafted(image, _shape_mask()))

    dictionary = feature_dictionary(names)

    assert dictionary["feature"].tolist() == names
    assert dictionary["formula"].str.len().gt(0).all()
    assert set(dictionary["group"]) == {"shape", "intensity", "glcm", "lbp", "ring", "acoustic"}


def test_glcm_diagonals_follow_haralick_convention():
    rows, cols = np.indices((32, 32))
    image = ((rows + cols) % 3 * 100).astype(np.uint8)  # constant along up-right diagonals

    features = extract_handcrafted(image, np.ones_like(image))

    assert features["glcm_d1_a45_contrast"] == 0
    assert features["glcm_d1_a135_contrast"] > 0


@pytest.mark.parametrize("levels", [10, 12, 24, 256])
def test_glcm_accepts_levels_that_do_not_divide_256(levels):
    image = np.arange(256, dtype=np.uint8).reshape(16, 16)
    params = copy.deepcopy(default_params())
    params["glcm"]["levels"] = levels
    params["ring"]["glcm_levels"] = levels

    features = extract_handcrafted(np.pad(image, 20), np.pad(np.ones_like(image), 20), params)

    assert np.isfinite(features["glcm_d1_a0_contrast"])
    assert np.isfinite(features["ring_glcm_d1_a0_contrast"])


@pytest.mark.parametrize("override", [{"rings": {"enabled": False}}, {"ring": {"enable": False}}])
def test_unknown_override_keys_are_rejected(override):
    with pytest.raises(ValueError, match="Unknown"):
        extract_handcrafted(np.full((200, 200), 60, np.uint8), _shape_mask(), override)


@pytest.mark.parametrize("levels", [1, 257, 16.0, True])
def test_glcm_rejects_invalid_levels(levels):
    params = copy.deepcopy(default_params())
    params["glcm"]["levels"] = levels
    with pytest.raises(ValueError, match="levels"):
        extract_handcrafted(np.full((40, 40), 80, np.uint8), _shape_mask(size=40, scale=0.3), params)


def test_partial_params_override_keeps_other_defaults():
    image = np.full((200, 200), 60, dtype=np.uint8)
    mask = _shape_mask(spikes=5)
    full = extract_handcrafted(image, mask)

    partial = extract_handcrafted(image, mask, {"ring": {"enabled": False}})

    assert not any(key.startswith(("ring_mean", "ring_glcm_")) for key in partial)
    assert partial == {key: value for key, value in full.items() if key in partial}


def test_default_params_returns_an_independent_copy():
    params = default_params()
    params["glcm"]["levels"] = 8
    params["lbp"].clear()

    assert default_params()["glcm"]["levels"] == 16
    assert len(default_params()["lbp"]) == 2


def test_handcrafted_features_require_nonempty_expert_mask():
    image = np.zeros((4, 4), dtype=np.uint8)
    with pytest.raises(ValueError, match="empty"):
        extract_handcrafted(image, image)
