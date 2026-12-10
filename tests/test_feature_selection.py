import json

import numpy as np
import pandas as pd
import pytest
import yaml
from sklearn.base import clone

from busbra.classical.runner import run_classical_fold
from busbra.classical.selection import build_selector
from scripts.run_selection_matrix import completed_cells, selection_cases
from scripts.summarize_feature_selection import summarize_feature_selection


@pytest.mark.parametrize(
    "method",
    ["anova", "mutual_info", "mrmr", "rfe", "lasso", "rf_importance", "pca"],
)
def test_selector_methods_keep_the_requested_dimension(method):
    rng = np.random.default_rng(42)
    labels = np.tile([0, 1], 40)
    features = rng.normal(size=(80, 8))
    features[:, 0] += labels
    selector = build_selector(
        method,
        3,
        options={"n_estimators": 20},
        seed=17,
    )

    transformed = clone(selector).fit_transform(features, labels)

    assert transformed.shape == (80, 3)


def test_selection_count_accepts_all_and_rejects_invalid_values():
    selector = build_selector("mrmr", "all")
    values = np.arange(60, dtype=float).reshape(10, 6)

    assert selector.fit_transform(values, np.tile([0, 1], 5)).shape == values.shape
    with pytest.raises(ValueError, match="k must be"):
        build_selector("anova", 0)


def test_matrix_all_runs_one_baseline_and_sparse_lasso():
    cases = selection_cases(["anova", "lasso", "pca", "rf_importance"], [5, "all"])
    assert [entry for entry in cases if entry[1] == "all"] == [("none", "all"), ("lasso", "all")]
    labels = np.tile([0, 1], 40)
    values = np.column_stack((labels * 2 - 1, np.zeros((len(labels), 2))))
    selector = build_selector("lasso", "all").fit(values, labels)
    assert selector.get_support().tolist() == [True, False, False]


def test_classification_fold_records_features_selected_inside_pipeline(tmp_path):
    rng = np.random.default_rng(42)
    metadata_rows = []
    feature_rows = []
    for patient_id in range(100):
        label = patient_id % 2
        fold = patient_id % 5 + 1
        image_id = f"bus_{patient_id:04d}-s"
        metadata_rows.append(
            {
                "ID": image_id,
                "patient_id": patient_id,
                "label": label,
                "fold5": fold,
            }
        )
        feature_rows.append(
            {
                "ID": image_id,
                "signal": label + rng.normal(0, 0.3),
                "noise": rng.normal(),
            }
        )

    result = run_classical_fold(
        pd.DataFrame(feature_rows),
        pd.DataFrame(metadata_rows),
        fold=1,
        model_name="logistic_regression",
        estimator_options={"class_weight": "balanced", "max_iter": 1000},
        param_grid={"C": [1.0]},
        selection_method="anova",
        select_k=1,
        val_fraction=0.2,
        inner_splits=2,
        output_root=tmp_path,
    )

    run_config = yaml.safe_load(
        (result["run_dir"] / "config.yaml").read_text(encoding="utf-8")
    )
    assert run_config["selection_method"] == "anova"
    assert len(run_config["selected_features"]) == 1
    assert run_config["selected_features"][0] in {"signal", "noise"}


def _write_feature_selection_run(
    output_root,
    directory,
    *,
    fold,
    auc=0.8,
    validation_auc=0.9,
    selected_features=None,
):
    run_dir = output_root / directory
    run_dir.mkdir(parents=True)
    (run_dir / "run.json").write_text(
        json.dumps({"experiment": "r2_anova_k1_logistic_regression", "fold": fold}),
        encoding="utf-8",
    )
    (run_dir / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "model": "logistic_regression",
                "selection_method": "anova",
                "select_k": 1,
                "selected_features": selected_features or ["signal"],
                "feature_columns": ["signal", "noise"],
                "validation_auc": validation_auc,
            }
        ),
        encoding="utf-8",
    )
    (run_dir / "metrics.json").write_text(
        json.dumps({"auc": auc}),
        encoding="utf-8",
    )
    (run_dir / "predictions.csv").write_text("ID,prediction\nexample,1\n", encoding="utf-8")


def test_feature_selection_summary_deduplicates_identical_reruns(tmp_path):
    output_root = tmp_path / "outputs"
    _write_feature_selection_run(output_root, "first", fold=1)
    _write_feature_selection_run(output_root, "repeat", fold=1)
    for fold in range(2, 6):
        _write_feature_selection_run(output_root, str(fold), fold=fold, auc=0.9, validation_auc=0.8)

    comparison, stability = summarize_feature_selection(
        output_root,
        tmp_path / "tables",
    )

    auc = comparison.set_index("metric").loc["auc"]
    signal = stability.set_index("feature").loc["signal"]
    assert auc["n_folds"] == 5
    assert auc["mean"] == pytest.approx(0.88)
    assert signal["selected_folds"] == 5
    assert signal["selection_rate"] == pytest.approx(1.0)
    ranking = pd.read_csv(tmp_path / "tables" / "feature_selection_validation_ranking.csv")
    assert ranking.loc[0, "validation_auc_mean"] == pytest.approx(0.82)
    assert ranking.loc[0, "validation_auc_std"] == pytest.approx(np.std([0.9, *([0.8] * 4)], ddof=1))


def test_feature_selection_summary_rejects_conflicting_duplicate_runs(tmp_path):
    output_root = tmp_path / "outputs"
    _write_feature_selection_run(output_root, "first", fold=1, auc=0.8)
    _write_feature_selection_run(output_root, "repeat", fold=1, auc=0.9)

    with pytest.raises(ValueError, match="Conflicting duplicate R2 runs"):
        summarize_feature_selection(output_root, tmp_path / "tables")


def test_feature_selection_summary_rejects_missing_folds(tmp_path):
    _write_feature_selection_run(tmp_path, "only", fold=1)
    with pytest.raises(ValueError, match="requires completed folds 1-5"):
        summarize_feature_selection(tmp_path, tmp_path / "tables")


def test_matrix_resumes_matching_completed_cells_only(tmp_path):
    _write_feature_selection_run(tmp_path, "complete", fold=1)
    _write_feature_selection_run(tmp_path, "interrupted", fold=2)
    (tmp_path / "interrupted" / "predictions.csv").unlink()
    model = "r2_anova_k1_logistic_regression"
    assert completed_cells(tmp_path, {model: {"validation_auc": 0.9}}, [1, 2]) == {(model, 1)}
    with pytest.raises(ValueError, match="different --output-root"):
        completed_cells(tmp_path, {model: {"feature_sha256": "changed"}}, [1, 2])
