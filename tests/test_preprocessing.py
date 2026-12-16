import cv2
import numpy as np
import pandas as pd
import pytest

from busbra.preprocessing import METHODS, apply
from busbra.preprocessing.filters import srad

DENOISERS = ("median", "bilateral", "nlm", "srad")


def _speckled(seed=0, shape=(64, 64), level=120.0, looks=16):
    """Flat region with multiplicative gamma speckle (coefficient of variation 1/sqrt(looks))."""
    rng = np.random.default_rng(seed)
    noise = rng.gamma(looks, 1 / looks, shape)
    return np.clip(level * noise, 0, 255).astype(np.uint8)


def test_none_returns_an_identical_copy():
    image = _speckled()
    out = apply(image, "none")
    assert np.array_equal(out, image)
    assert out is not image


@pytest.mark.parametrize("method", [*METHODS, "srad+clahe"])
def test_every_method_keeps_shape_and_dtype(method):
    image = _speckled(shape=(40, 56))
    out = apply(image, method)
    assert out.shape == image.shape
    assert out.dtype == np.uint8


@pytest.mark.parametrize("image", [np.zeros((8, 8), np.float32), np.zeros((8, 8, 3), np.uint8)])
def test_rejects_non_grayscale_uint8_input(image):
    with pytest.raises(ValueError, match="uint8"):
        apply(image, "median")


def test_rejects_unknown_method():
    with pytest.raises(ValueError, match="Unknown"):
        apply(_speckled(), "median+gauss")


def test_median_removes_isolated_bright_pixel():
    image = np.full((15, 15), 50, np.uint8)
    image[7, 7] = 255
    assert apply(image, "median")[7, 7] == 50


@pytest.mark.parametrize("method", DENOISERS)
def test_denoisers_reduce_speckle_on_flat_region(method):
    image = _speckled()
    assert apply(image, method).std() < 0.9 * image.std()


def test_srad_keeps_a_constant_image_and_a_step_edge():
    flat = np.full((20, 20), 90, np.uint8)
    assert np.array_equal(apply(flat, "srad"), flat)

    step = np.full((20, 20), 40, np.uint8)
    step[:, 10:] = 200
    out = apply(step, "srad")
    assert out[:, :8].max() <= 45 and out[:, 12:].min() >= 195


def test_srad_rejects_unstable_time_step():
    with pytest.raises(ValueError, match="dt"):
        srad(_speckled(), iterations=1, dt=0.5, rho=0.1)


def test_clahe_stretches_low_contrast_image():
    gradient = np.tile(np.linspace(100, 140, 64).astype(np.uint8), (64, 1))
    out = apply(gradient, "clahe")
    assert np.ptp(out) > np.ptp(gradient)


def test_chain_applies_filters_left_to_right():
    image = _speckled()
    assert np.array_equal(apply(image, "median+clahe"), apply(apply(image, "median"), "clahe"))


def test_figure_picks_one_image_per_patient():
    from scripts.preprocessing_figure import pick_rows

    meta = pd.DataFrame(
        {
            "ID": ["bus_0001-l", "bus_0001-r", "bus_0002-l", "bus_0002-r", "bus_0003-l", "bus_0004-r"],
            "patient_id": [1, 1, 2, 2, 3, 4],
            "label": [1, 1, 0, 0, 0, 1],
        }
    )

    rows = pick_rows(meta.sample(frac=1, random_state=0), n=2)

    assert [row.ID for row in rows] == ["bus_0002-l", "bus_0003-l", "bus_0001-l", "bus_0004-r"]


def test_params_override_configured_values():
    image = _speckled()
    out = apply(image, "median", params={"median": {"ksize": 3}})
    assert np.array_equal(out, cv2.medianBlur(image, 3))
