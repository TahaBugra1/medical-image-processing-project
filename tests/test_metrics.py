import math

import numpy as np
import pytest

from busbra.metrics import classification_metrics, segmentation_metrics, youden_threshold


def test_classification_metrics_include_clinical_binary_metrics():
    result = classification_metrics(
        [0, 0, 1, 1],
        [0, 1, 0, 1],
        y_score=[0.1, 0.8, 0.2, 0.9],
    )
    assert result["accuracy"] == pytest.approx(0.5)
    assert result["precision"] == pytest.approx(0.5)
    assert result["sensitivity"] == pytest.approx(0.5)
    assert result["specificity"] == pytest.approx(0.5)
    assert result["balanced_accuracy"] == pytest.approx(0.5)
    assert result["f1"] == pytest.approx(0.5)
    assert result["auc"] == pytest.approx(0.75)
    assert (result["tn"], result["fp"], result["fn"], result["tp"]) == (1, 1, 1, 1)


def test_classification_metrics_auc_is_undefined_without_both_classes():
    result = classification_metrics([1, 1], [1, 0], y_score=[0.8, 0.2])
    assert math.isnan(result["auc"])


def test_segmentation_metrics_perfect_and_missed_masks():
    truth = np.zeros((2, 8, 8), dtype=np.uint8)
    truth[0, 2:5, 2:5] = 1
    truth[1, 1:4, 1:4] = 1
    prediction = truth.copy()
    prediction[1] = 0

    result = segmentation_metrics(truth, prediction)
    assert result["dice"] == pytest.approx(0.5)
    assert result["iou"] == pytest.approx(0.5)
    assert result["pixel_precision"] == pytest.approx(0.5)
    assert result["pixel_recall"] == pytest.approx(0.5)
    assert result["dice_below_0_5"] == pytest.approx(0.5)
    # Image 1 has no prediction: HD95 undefined there, mean over the defined image only.
    assert result["hd95"] == 0
    assert result["hd95_undefined"] == 1


def test_segmentation_metrics_all_empty_predictions_hd95_nan():
    truth = np.zeros((2, 8, 8), dtype=np.uint8)
    truth[:, 2:5, 2:5] = 1
    prediction = np.zeros_like(truth)

    result = segmentation_metrics(truth, prediction)
    assert math.isnan(result["hd95"])
    assert result["hd95_undefined"] == 2
    assert result["dice"] == 0


def test_segmentation_metrics_empty_empty_masks_are_perfect():
    empty = np.zeros((5, 5), dtype=np.uint8)
    result = segmentation_metrics(empty, empty)
    assert result["dice"] == 1
    assert result["iou"] == 1
    assert result["hd95"] == 0
    assert result["pixel_precision"] == 1
    assert result["pixel_recall"] == 1
    assert result["hd95_undefined"] == 0


def test_youden_threshold_picks_max_tpr_minus_fpr():
    y_true = [0, 0, 0, 1, 1, 1, 1]
    y_score = [0.1, 0.5, 0.2, 0.4, 0.6, 0.7, 0.9]
    # At 0.6: TPR = 3/4, FPR = 0 -> J = 0.75 (unique maximum; at 0.4 J = 0.667).
    threshold = youden_threshold(y_true, y_score)
    assert threshold == pytest.approx(0.6)
    prediction = (np.asarray(y_score) >= threshold).astype(int)
    assert classification_metrics(y_true, prediction)["specificity"] == 1


def test_youden_threshold_is_finite_on_perfect_separation():
    threshold = youden_threshold([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9])
    assert math.isfinite(threshold)
    assert 0.2 < threshold <= 0.8


def test_youden_threshold_requires_both_classes():
    with pytest.raises(ValueError):
        youden_threshold([1, 1], [0.3, 0.7])
