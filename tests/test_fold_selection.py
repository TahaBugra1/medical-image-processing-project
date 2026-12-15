import json
from itertools import product

import pandas as pd
import pytest
import yaml

from busbra.classical.fold_selection import (
    apply_selection,
    load_selection_runs,
    matrix_cells,
    select_per_fold,
    summarize_selection,
)
from scripts.run_selection_matrix import selection_cases
from scripts.select_per_fold import main

FOLDS = range(1, 6)


def _write_run(root, name, *, fold, method, k, model, feature_set="fs", validation_auc, auc,
               experiment=None):
    run_dir = root / name
    run_dir.mkdir(parents=True)
    count = "none" if method == "none" else k
    experiment = experiment or f"r2_{feature_set}_{method}_k{'all' if method == 'none' else count}_{model}"
    (run_dir / "run.json").write_text(json.dumps({"experiment": experiment, "fold": fold}), encoding="utf-8")
    config = {
        "model": model,
        "selection_method": None if method == "none" else method,
        "select_k": None if method == "none" else k,
        "feature_set": feature_set,
        "feature_sha256": "abc",
        "validation_auc": validation_auc,
    }
    (run_dir / "config.yaml").write_text(yaml.safe_dump(config), encoding="utf-8")
    (run_dir / "metrics.json").write_text(json.dumps({"auc": auc, "gpu": "cpu"}), encoding="utf-8")
    (run_dir / "predictions.csv").write_text("ID,prediction\nx,1\n", encoding="utf-8")


def _write_matrix(root, cells, *, feature_set="fs", val=None, test=None):
    """cells: (method, k, model); val/test: callables (fold, cell) -> float."""
    for fold, (method, k, model) in product(FOLDS, cells):
        cell = (method, k, model)
        _write_run(
            root, f"{feature_set}-{fold}-{method}-{k}-{model}", fold=fold, method=method, k=k,
            model=model, feature_set=feature_set,
            validation_auc=val(fold, cell) if val else 0.8,
            auc=test(fold, cell) if test else 0.7,
        )


def _frame(rows):
    return pd.DataFrame(
        [
            {"experiment": f"e{i}", "fold": fold, "selection_method": m, "feature_count": k,
             "classifier": c, "validation_auc": v, "run_dir": f"d{i}", "auc": a}
            for i, (fold, m, k, c, v, a) in enumerate(rows)
        ]
    )


def test_load_runs_reads_identity_and_metrics(tmp_path):
    _write_run(tmp_path, "a", fold=1, method="anova", k=5, model="svm", validation_auc=0.8, auc=0.7)
    _write_run(tmp_path, "b", fold=1, method="none", k=None, model="knn", validation_auc=0.6, auc=0.5)
    runs = load_selection_runs(tmp_path, "fs")
    cells = set(runs[["selection_method", "feature_count", "classifier"]].itertuples(index=False, name=None))
    assert cells == {("anova", "5", "svm"), ("none", "all", "knn")}
    assert set(runs["auc"]) == {0.7, 0.5}
    assert set(runs["run_dir"]) == {"a", "b"}


def test_load_runs_filters_feature_set_and_skips_incomplete(tmp_path):
    _write_run(tmp_path, "ok", fold=1, method="anova", k=5, model="svm", validation_auc=0.8, auc=0.7)
    _write_run(tmp_path, "other", fold=1, method="anova", k=10, model="svm", feature_set="zz",
               validation_auc=0.8, auc=0.7)
    _write_run(tmp_path, "nopred", fold=1, method="anova", k=10, model="knn", validation_auc=0.8, auc=0.7)
    (tmp_path / "nopred" / "predictions.csv").unlink()
    staged = tmp_path / ".classical-x"
    staged.mkdir()
    _write_run(staged, "staged", fold=1, method="anova", k=10, model="rf", validation_auc=0.8, auc=0.7)
    runs = load_selection_runs(tmp_path, "fs")
    assert list(runs["run_dir"]) == ["ok"]


def test_load_runs_ignores_non_matrix_runs(tmp_path):
    _write_run(tmp_path, "matrix", fold=1, method="none", k=None, model="svm", validation_auc=0.8, auc=0.7)
    _write_run(tmp_path, "r1", fold=1, method="none", k=None, model="svm", validation_auc=0.9, auc=0.6,
               experiment="classical_fs_svm")
    runs = load_selection_runs(tmp_path, "fs")
    assert list(runs["experiment"]) == ["r2_fs_none_kall_svm"]
    assert list(runs["run_dir"]) == ["matrix"]

    only_r1 = tmp_path / "only_r1"
    _write_run(only_r1, "r1", fold=1, method="none", k=None, model="svm", validation_auc=0.9, auc=0.6,
               experiment="classical_fs_svm")
    assert load_selection_runs(only_r1, "fs").empty


def test_load_runs_rejects_conflicting_duplicates(tmp_path):
    _write_run(tmp_path, "a", fold=1, method="anova", k=5, model="svm", validation_auc=0.8, auc=0.7)
    _write_run(tmp_path, "b", fold=1, method="anova", k=5, model="svm", validation_auc=0.8, auc=0.7)
    assert len(load_selection_runs(tmp_path, "fs")) == 1
    _write_run(tmp_path, "c", fold=1, method="anova", k=5, model="svm", validation_auc=0.8, auc=0.6)
    with pytest.raises(ValueError, match="Conflicting"):
        load_selection_runs(tmp_path, "fs")


def test_matrix_cells_matches_run_selection_matrix():
    methods = ["anova", "mutual_info", "mrmr", "rfe", "lasso", "rf_importance", "pca"]
    counts = [5, 10, "all"]
    models = ["logistic_regression", "svm", "random_forest", "knn", "xgboost"]
    expected = {(m, str(k), c) for m, k in selection_cases(methods, counts) for c in models}
    cells = matrix_cells(methods, counts, models)
    assert cells == expected
    assert len(cells) == 80


KW = {"methods": ["anova"], "counts": [5, 10], "models": ["svm"]}
CELLS = [("anova", 5, "svm"), ("anova", 10, "svm")]


def test_select_per_fold_uses_only_own_fold_validation(tmp_path):
    def val(fold, cell):
        five_wins = fold % 2 == 1
        return 0.9 if (cell[1] == 5) == five_wins else 0.7

    def test(fold, cell):
        five_wins = fold % 2 == 1
        return 0.5 if (cell[1] == 5) == five_wins else 0.95

    _write_matrix(tmp_path, CELLS, val=val, test=test)
    selected = select_per_fold(load_selection_runs(tmp_path, "fs"), **KW)
    assert list(selected["fold"]) == [1, 2, 3, 4, 5]
    assert list(selected["feature_count"]) == ["5", "10", "5", "10", "5"]
    assert list(selected["auc"]) == [0.5] * 5


def test_select_per_fold_tie_breaks_by_k_then_method_then_model():
    def one(rows, **kw):
        runs = _frame([(f, *r) for f in FOLDS for r in rows])
        return select_per_fold(runs, **kw).iloc[0]

    # equal AUC up to 1e-13 -> smaller k wins, even if the larger k is nominally higher
    row = one([("anova", "10", "svm", 0.8 + 1e-13, 0.1), ("anova", "5", "svm", 0.8, 0.2)], **KW)
    assert row["feature_count"] == "5"
    # "all" ranks after every numeric k
    kw = {"methods": ["anova"], "counts": [5, "all"], "models": ["svm"]}
    row = one([("none", "all", "svm", 0.8, 0.1), ("anova", "5", "svm", 0.8, 0.2)], **kw)
    assert row["feature_count"] == "5"
    # same k -> earlier method
    kw = {"methods": ["anova", "mrmr"], "counts": [5], "models": ["svm"]}
    row = one([("mrmr", "5", "svm", 0.8, 0.1), ("anova", "5", "svm", 0.8, 0.2)], **kw)
    assert row["selection_method"] == "anova"
    # same method -> earlier model
    kw = {"methods": ["anova"], "counts": [5], "models": ["svm", "knn"]}
    row = one([("anova", "5", "knn", 0.8, 0.1), ("anova", "5", "svm", 0.8, 0.2)], **kw)
    assert row["classifier"] == "svm"


def test_select_per_fold_rejects_missing_cell_or_fold(tmp_path):
    _write_matrix(tmp_path, CELLS)
    runs = load_selection_runs(tmp_path, "fs")
    gap = runs[~((runs["fold"] == 3) & (runs["feature_count"] == "10"))]
    with pytest.raises(ValueError, match="3"):
        select_per_fold(gap, **KW)
    with pytest.raises(ValueError, match="5"):
        select_per_fold(runs[runs["fold"] != 5], **KW)


def test_select_per_fold_rejects_non_finite_validation_auc(tmp_path):
    _write_matrix(tmp_path, CELLS)
    runs = load_selection_runs(tmp_path, "fs")
    runs.loc[runs.index[0], "validation_auc"] = float("nan")
    with pytest.raises(ValueError, match="validation_auc"):
        select_per_fold(runs, **KW)


def test_apply_selection_matches_cells_per_fold(tmp_path):
    _write_matrix(tmp_path, CELLS, val=lambda f, c: 0.9 if c[1] == 5 else 0.7)
    _write_matrix(tmp_path, CELLS, feature_set="cnn", test=lambda f, c: 0.55)
    selection = select_per_fold(load_selection_runs(tmp_path, "fs"), **KW)
    applied = apply_selection(selection, load_selection_runs(tmp_path, "cnn"))
    assert list(applied["fold"]) == [1, 2, 3, 4, 5]
    assert set(applied["feature_count"]) == {"5"}
    assert set(applied["auc"]) == {0.55}
    runs = load_selection_runs(tmp_path, "cnn")
    with pytest.raises(ValueError, match="fold 2"):
        apply_selection(selection, runs[runs["fold"] != 2])


def _config(tmp_path):
    path = tmp_path / "sel.yaml"
    path.write_text(
        yaml.safe_dump({"methods": ["anova"], "feature_counts": [5, 10], "models": ["svm"], "folds": [1, 2, 3, 4, 5]}),
        encoding="utf-8",
    )
    return path


def test_select_script_writes_tables(tmp_path):
    outputs, tables = tmp_path / "out", tmp_path / "tables"
    _write_matrix(outputs, CELLS, val=lambda f, c: 0.9 if c[1] == 5 else 0.7)
    assert main(["--outputs", str(outputs), "--feature-set", "fs", "--tables", str(tables),
                 "--config", str(_config(tmp_path))]) == 0
    assert len(pd.read_csv(tables / "fold_selection.csv")) == 5
    summary = pd.read_csv(tables / "fold_selection_summary.csv")
    auc = summary[summary["metric"] == "auc"].iloc[0]
    assert auc["n_folds"] == 5
    assert "gpu" not in set(summary["metric"])


def test_select_script_apply_mode_reads_counts_as_text(tmp_path):
    outputs, tables = tmp_path / "out", tmp_path / "tables"
    _write_matrix(outputs, CELLS, feature_set="cnn", test=lambda f, c: 0.6)
    selection = _frame([(f, "anova", "5" if f % 2 else "10", "svm", 0.8, 0.7) for f in FOLDS])
    csv = tmp_path / "fold_selection.csv"
    selection.to_csv(csv, index=False)
    assert main(["--outputs", str(outputs), "--feature-set", "cnn", "--tables", str(tables),
                 "--selection", str(csv)]) == 0
    assert len(pd.read_csv(tables / "fold_selection.csv")) == 5


def test_summarize_selection_excludes_identity_columns():
    selected = _frame([(f, "anova", "5", "svm", 0.8, 0.7) for f in FOLDS])
    assert list(summarize_selection(selected)["metric"]) == ["auc"]
