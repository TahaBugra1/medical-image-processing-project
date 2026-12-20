import pandas as pd
import pytest

from scripts.t7_main_table import representatives, rule_a, run_main_table

METHODS, COUNTS, MODELS = ["anova"], [5, "all"], ["logistic_regression", "svm"]


def _runs() -> pd.DataFrame:
    rows = []
    for fold in range(1, 6):
        # fold 1 prefers logistic regression; folds 2-5 prefer svm. Mean validation would pick svm
        # everywhere; test AUC is highest for logistic regression and must not influence the choice.
        val = {"logistic_regression": 0.90 if fold == 1 else 0.70, "svm": 0.80 if fold == 1 else 0.85}
        for method, count in (("anova", "5"), ("none", "all")):
            for model in MODELS:
                rows.append({
                    "experiment": f"r2_x_{method}_k{count}_{model}", "fold": fold, "selection_method": method,
                    "feature_count": count, "classifier": model,
                    "validation_auc": val[model] - (0.01 if method == "none" else 0.0),
                    "run_dir": f"run_{method}_{model}_f{fold}",
                    "auc": 0.99 if model == "logistic_regression" else 0.50,
                })
    return pd.DataFrame(rows)


def test_representative_chosen_per_fold_by_own_validation():
    by_method = representatives(_runs(), by="selection_method", methods=METHODS, counts=COUNTS, models=MODELS)
    assert set(by_method) == {"anova", "none"}
    chosen = by_method["anova"].set_index("fold")
    assert chosen.loc[1, "classifier"] == "logistic_regression"
    assert list(chosen.loc[2:5, "classifier"]) == ["svm"] * 4
    assert (chosen["selection_method"] == "anova").all()

    by_model = representatives(_runs(), by="classifier", methods=METHODS, counts=COUNTS, models=MODELS)
    assert set(by_model) == set(MODELS)
    svm = by_model["svm"].set_index("fold")
    assert (svm["classifier"] == "svm").all() and (svm["selection_method"] == "anova").all()


def test_rule_a_uses_our_fold_std():
    assert rule_a(0.898, 0.025, 0.865).startswith("daha yüksek")
    assert rule_a(0.9047, 0.0068, 0.9108).startswith("aynı seviye")
    assert rule_a(0.8970, 0.0056, 0.9037).startswith("daha düşük")


def test_refuses_existing_output(tmp_path):
    out = tmp_path / "main_table.csv"
    out.write_text("x", encoding="utf-8")
    with pytest.raises(FileExistsError):
        run_main_table(tmp_path / "outputs", tmp_path / "tables", out)
    assert out.read_text(encoding="utf-8") == "x"
