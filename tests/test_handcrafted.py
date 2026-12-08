import numpy as np
import pytest

from busbra.features.handcrafted import extract_handcrafted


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
    assert features["glcm_contrast"] == 0
    assert features["posterior_lateral_ratio"] == pytest.approx(0.5)
    for prefix in ("lbp_p8_r1_", "lbp_p16_r2_"):
        assert sum(value for key, value in features.items() if key.startswith(prefix)) == pytest.approx(1)


def test_handcrafted_features_require_nonempty_expert_mask():
    image = np.zeros((4, 4), dtype=np.uint8)
    with pytest.raises(ValueError, match="empty"):
        extract_handcrafted(image, image)
