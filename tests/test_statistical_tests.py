from math import erfc

import pandas as pd
import pytest
from scipy.stats import wilcoxon
from sklearn.metrics import roc_auc_score

from busbra.statistical_tests import (
    aggregate_patient_scores,
    delong_test,
    mcnemar_test,
    paired_wilcoxon,
)


def test_delong_matches_hand_calculation_and_sklearn_auc():
    labels = [1, 1, 0, 0]
    a, b = [0.9, 0.4, 0.8, 0.1], [0.9, 0.4, 0.8, 0.5]
    result = delong_test(labels, a, b)
    assert result.auc_a == roc_auc_score(labels, a) == 0.75
    assert result.auc_b == roc_auc_score(labels, b) == 0.5
    assert result.auc_difference == 0.25
    # Both positive and negative placement differences are [0, 0.5].
    # Each contributes 0.0625 to the variance of the difference.
    assert result.p_value == pytest.approx(erfc(0.5))
    assert delong_test(labels, b, a).p_value == pytest.approx(result.p_value)


def test_delong_handles_ties_and_identical_models():
    labels, scores = [1, 1, 0, 0], [0.8, 0.5, 0.5, 0.2]
    result = delong_test(labels, scores, scores)
    assert result.auc_a == result.auc_b == roc_auc_score(labels, scores)
    assert result.p_value == 1
    with pytest.raises(ValueError, match="each class"):
        delong_test([1, 0, 0], scores[:3], scores[:3])


def test_exact_mcnemar_uses_discordant_correctness():
    labels = [1, 1, 1, 1, 0, 0]
    assert mcnemar_test(labels, labels, [0, 0, 0, 1, 0, 0]) == 0.25
    assert mcnemar_test(labels, labels, labels) == 1


def test_wilcoxon_requires_verified_image_order():
    first = pd.Series([0.7, 0.8, 0.9], index=["a", "b", "c"])
    second = pd.Series([0.6, 0.7, 0.6], index=first.index)
    assert paired_wilcoxon(first, second) == pytest.approx(wilcoxon(first - second).pvalue)
    assert paired_wilcoxon(first, first) == 1
    with pytest.raises(ValueError, match="same order"):
        paired_wilcoxon(first, second.iloc[::-1])
    with pytest.raises(ValueError, match="image ID index"):
        paired_wilcoxon(first.reset_index(drop=True), second.reset_index(drop=True))


def test_patient_scores_average_views_and_reject_conflicting_labels():
    frame = pd.DataFrame({"patient_id": [2, 1, 2], "label": [1, 0, 1], "score": [0.9, 0.2, 0.7]})
    result = aggregate_patient_scores(frame)
    assert result["patient_id"].tolist() == [1, 2]
    assert result["label"].tolist() == [0, 1]
    assert result["score"].tolist() == pytest.approx([0.2, 0.8])
    with pytest.raises(ValueError, match="conflicting"):
        aggregate_patient_scores(frame.assign(label=[1, 0, 0]))


def _two_folds():
    import numpy as np

    rng = np.random.default_rng(0)
    rows = []
    for fold, n in ((1, 4), (2, 8)):
        labels = [1, 0] * (n // 2)
        for i, label in enumerate(labels):
            rows.append({"fold": fold, "label": label, "a": label + rng.normal(0, 0.8), "b": label + rng.normal(0, 1.2)})
    return pd.DataFrame(rows)


def test_delong_reports_variance():
    result = delong_test([1, 1, 0, 0], [0.9, 0.4, 0.8, 0.1], [0.9, 0.4, 0.8, 0.5])
    assert result.variance == pytest.approx(0.125)


def test_stratified_delong_single_stratum_equals_delong():
    from busbra.statistical_tests import stratified_delong

    frame = _two_folds().query("fold == 2")
    plain = delong_test(frame["label"], frame["a"], frame["b"])
    result = stratified_delong(frame, "a", "b")
    assert result.auc_difference == pytest.approx(plain.auc_difference)
    assert result.p_value == pytest.approx(plain.p_value)
    assert result.n_strata == 1


def test_stratified_delong_equal_weights():
    import numpy as np
    from scipy.stats import norm

    from busbra.statistical_tests import stratified_delong

    frame = _two_folds()
    parts = [delong_test(g["label"], g["a"], g["b"]) for _, g in frame.groupby("fold")]
    d = (parts[0].auc_difference + parts[1].auc_difference) / 2
    var = (parts[0].variance + parts[1].variance) / 4
    result = stratified_delong(frame, "a", "b")
    assert result.auc_difference == pytest.approx(d)
    assert result.auc_a == pytest.approx((parts[0].auc_a + parts[1].auc_a) / 2)
    assert result.p_value == pytest.approx(2 * norm.sf(abs(d) / np.sqrt(var)))
    assert result.n_strata == 2


def test_stratified_delong_rejects_degenerate_stratum():
    from busbra.statistical_tests import stratified_delong

    frame = _two_folds()
    frame.loc[frame["fold"] == 1, "label"] = 1
    with pytest.raises(ValueError):
        stratified_delong(frame, "a", "b")


def test_holm_matches_hand_values():
    from busbra.statistical_tests import holm

    adjusted = holm([0.01, 0.04, 0.03])
    assert list(adjusted) == pytest.approx([0.03, 0.06, 0.06])
    assert (holm([0.5, 0.6, 0.9]) <= 1).all()
