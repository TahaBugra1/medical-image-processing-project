import math

import numpy as np
import pytest

from busbra.data.transforms import letterbox
from busbra.segmentation import evaluate_images, postprocess_mask, restore_prediction

SIZE = 256


def _rect_mask(hw, top, left, height, width):
    mask = np.zeros(hw, np.uint8)
    mask[top : top + height, left : left + width] = 1
    return mask


def _letterboxed_prob(mask):
    image = np.zeros(mask.shape, np.uint8)
    return letterbox(SIZE)(image=image, mask=mask)["mask"].astype(np.float32)


def test_postprocess_keeps_largest_component_and_fills_holes():
    mask = np.zeros((30, 30), np.uint8)
    mask[2:12, 2:12] = 1
    mask[6:8, 6:8] = 0  # hole inside the big square
    mask[20:22, 20:22] = 1  # small separate component
    out = postprocess_mask(mask, keep_largest=True)
    assert out.dtype == np.uint8
    assert out[20:22, 20:22].sum() == 0
    assert out[6:8, 6:8].all()
    assert out.sum() == 100


def test_postprocess_empty_stays_empty():
    out = postprocess_mask(np.zeros((10, 12), np.uint8))
    assert out.dtype == np.uint8
    assert out.shape == (10, 12)
    assert out.sum() == 0


@pytest.mark.parametrize("original_hw", [(300, 420), (478, 240), (256, 256)])
def test_probabilities_restored_to_each_original_size(original_hw):
    prob = np.full((SIZE, SIZE), 0.9, np.float32)
    out = restore_prediction(prob, original_hw, SIZE)
    assert out.shape == original_hw
    assert set(np.unique(out)) <= {0, 1}
    assert out.dtype == np.uint8


def test_evaluate_perfect_prediction():
    truths = {
        "a": _rect_mask((300, 420), 50, 60, 120, 200),
        "b": _rect_mask((478, 240), 100, 40, 200, 120),
    }
    probs = {key: _letterboxed_prob(mask) for key, mask in truths.items()}
    rows, summary, masks = evaluate_images(probs, truths, SIZE, threshold=0.5, keep_largest=True)
    assert len(rows) == 2
    assert set(rows["ID"]) == {"a", "b"}
    assert summary["dice"] > 0.97
    assert summary["n_images"] == 2
    assert masks["a"].shape == (300, 420)


def test_evaluate_handles_empty_prediction():
    truths = {"a": _rect_mask((300, 420), 50, 60, 120, 200)}
    probs = {"a": np.zeros((SIZE, SIZE), np.float32)}
    rows, summary, masks = evaluate_images(probs, truths, SIZE, threshold=0.5, keep_largest=True)
    assert rows.loc[0, "dice"] == 0
    assert summary["hd95_undefined"] == 1
    assert masks["a"].sum() == 0


def test_evaluate_without_hd95_matches_dice():
    truths = {
        "a": _rect_mask((300, 420), 50, 60, 120, 200),
        "b": _rect_mask((478, 240), 100, 40, 200, 120),
    }
    probs = {
        "a": _letterboxed_prob(_rect_mask((300, 420), 60, 70, 120, 200)),
        "b": _letterboxed_prob(_rect_mask((478, 240), 90, 40, 180, 120)),
    }
    _, full, _ = evaluate_images(probs, truths, SIZE, 0.5, True, compute_hd95=True)
    _, fast, _ = evaluate_images(probs, truths, SIZE, 0.5, True, compute_hd95=False)
    assert fast["dice"] == pytest.approx(full["dice"])
    assert fast["iou"] == pytest.approx(full["iou"])
    assert math.isnan(fast["hd95"])
