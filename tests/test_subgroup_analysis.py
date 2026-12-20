import numpy as np
import pandas as pd
import pytest
from scipy.stats import binomtest

from busbra.subgroup_analysis import subgroup_metrics


@pytest.fixture
def examples():
    predictions = pd.DataFrame({
        "ID": list("abcdef"),
        "patient_id": [1, 1, 2, 3, 4, 5],
        "label": [1, 1, 0, 0, 0, 0],
        "score": [0.9, 0.4, 0.2, 0.6, 0.2, 0.3],
        "prediction": [1, 0, 0, 1, 0, 0],
    })
    metadata = predictions[["ID", "patient_id", "label"]].assign(
        Device=["A", "A", "A", "A", "B", "B"], BIRADS=[4, 4, 4, 2, 2, 2]
    ).iloc[::-1]
    return predictions, metadata


def test_subgroups_report_counts_rates_auc_and_wilson_intervals(examples):
    predictions, metadata = examples
    results = subgroup_metrics(predictions, metadata).set_index("Device")
    row = results.loc["A"]
    assert (row["n_images"], row["n_patients"], row["n_malignant"]) == (4, 3, 2)
    assert row["auc"] == pytest.approx(0.75)
    interval = binomtest(1, 2).proportion_ci(method="wilson")
    for metric in ("sensitivity", "specificity", "malignant_miss_rate"):
        assert row[metric] == pytest.approx(0.5)
        assert row[f"{metric}_ci_low"] == pytest.approx(interval.low)
        assert row[f"{metric}_ci_high"] == pytest.approx(interval.high)
    assert np.isnan(results.loc["B", "auc"])
    assert np.isnan(results.loc["B", "sensitivity"])
    assert np.isnan(results.loc["B", "malignant_miss_rate_ci_low"])
    assert results.loc["B", "specificity"] == 1.0


def test_birads_grouping_and_prediction_alignment(examples):
    predictions, metadata = examples
    results = subgroup_metrics(predictions, metadata, group_column="BIRADS").set_index("BIRADS")
    assert results.loc[4, "n_images"] == 3
    assert results.loc[4, "n_patients"] == 2
    with pytest.raises(ValueError, match="unique"):
        subgroup_metrics(pd.concat([predictions, predictions.iloc[:1]]), metadata)
    with pytest.raises(ValueError, match="metadata label"):
        subgroup_metrics(predictions.assign(label=1), metadata)
    with pytest.raises(ValueError, match="absent"):
        subgroup_metrics(predictions.assign(ID=list("qbcdef")), metadata)
