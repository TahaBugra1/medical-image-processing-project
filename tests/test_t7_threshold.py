import pandas as pd
import pytest

from scripts.t7_threshold import threshold_analysis


def _frame():
    # fold 1: validation threshold 0.3; fold 2: 0.7
    return pd.DataFrame({
        "fold": [1] * 4 + [2] * 4,
        "label": [1, 1, 0, 0, 1, 1, 0, 0],
        "score": [0.4, 0.9, 0.2, 0.6, 0.8, 0.6, 0.65, 0.1],
        "threshold": [0.3] * 4 + [0.7] * 4,
    })


def test_compares_fixed_half_with_validation_threshold():
    table = threshold_analysis(_frame()).set_index(["fold", "rule"])
    assert table.loc[(1, "sabit 0.5"), "sensitivity"] == 0.5
    assert table.loc[(1, "validation Youden"), "sensitivity"] == 1.0
    assert table.loc[(1, "validation Youden"), "specificity"] == 0.5
    assert table.loc[(2, "sabit 0.5"), "specificity"] == 0.5
    assert table.loc[(2, "validation Youden"), "threshold"] == 0.7
    assert table.loc[(2, "validation Youden"), "sensitivity"] == 0.5
    mean = table.loc[("ortalama", "validation Youden")]
    assert mean["sensitivity"] == pytest.approx(0.75)
    assert mean["sensitivity_std"] == pytest.approx(pd.Series([1.0, 0.5]).std())


def test_rejects_thresholds_varying_within_fold():
    frame = _frame()
    frame.loc[0, "threshold"] = 0.31
    with pytest.raises(ValueError):
        threshold_analysis(frame)
