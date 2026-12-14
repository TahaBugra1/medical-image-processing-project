import json
import math

import pandas as pd
import pytest

from busbra.experiment import aggregate_fold_metrics, create_run, save_run_results
from scripts.aggregate_results import aggregate_runs


def test_aggregate_fold_metrics_uses_valid_fold_values():
    summary = aggregate_fold_metrics(
        [{"dice": 0.5, "auc": 0.7}, {"dice": 0.7, "auc": float("nan")}]
    ).set_index("metric")
    assert summary.loc["dice", "mean"] == pytest.approx(0.6)
    assert summary.loc["dice", "std"] == pytest.approx(0.1414213562)
    assert summary.loc["dice", "n_folds"] == 2
    assert summary.loc["auc", "mean"] == pytest.approx(0.7)
    assert summary.loc["auc", "n_folds"] == 1
    assert math.isnan(summary.loc["auc", "std"])


def test_run_writes_config_metrics_metadata_and_predictions(tmp_path):
    run_dir = create_run(
        "unit test",
        fold=1,
        config={"task": "classification", "size": 256},
        seed=42,
        output_root=tmp_path,
    )
    save_run_results(
        run_dir,
        {"auc": 0.8, "optional": float("nan")},
        pd.DataFrame([{"ID": "bus_0001-l", "label": 1, "score": 0.8}]),
    )

    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    predictions = pd.read_csv(run_dir / "predictions.csv")
    assert run["seed"] == 42
    assert run["fold"] == 1
    assert len(run["git_commit"]) == 40
    assert isinstance(run["git_dirty"], bool)
    assert metrics == {"auc": 0.8, "optional": None}
    assert predictions.loc[0, "ID"] == "bus_0001-l"


def test_save_run_results_rejects_uninitialized_directory(tmp_path):
    with pytest.raises(FileNotFoundError, match="not an initialized"):
        save_run_results(tmp_path, {}, [])


def test_save_run_results_writes_metrics_last(tmp_path, monkeypatch):
    # metrics.json marks a finished fold, so it must only appear after predictions.csv succeeds.
    run_dir = create_run(
        "unit test",
        fold=1,
        config={"task": "classification"},
        seed=42,
        output_root=tmp_path,
    )

    def failing_to_csv(self, *args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(pd.DataFrame, "to_csv", failing_to_csv)
    with pytest.raises(OSError, match="disk full"):
        save_run_results(
            run_dir,
            {"auc": 0.8},
            pd.DataFrame([{"ID": "bus_0001-l", "label": 1, "score": 0.8}]),
        )
    assert not (run_dir / "metrics.json").exists()


def test_aggregate_runs_writes_experiment_summary(tmp_path):
    output_root = tmp_path / "outputs"
    for fold, auc in ((1, 0.7), (2, 0.9)):
        run_dir = output_root / f"run{fold}"
        run_dir.mkdir(parents=True)
        (run_dir / "run.json").write_text(
            json.dumps({"experiment": "baseline", "fold": fold}),
            encoding="utf-8",
        )
        (run_dir / "metrics.json").write_text(
            json.dumps({"auc": auc}),
            encoding="utf-8",
        )

    output_file = tmp_path / "tables" / "summary.csv"
    result = aggregate_runs(output_root, output_file)
    assert result.loc[0, "experiment"] == "baseline"
    assert result.loc[0, "metric"] == "auc"
    assert result.loc[0, "mean"] == pytest.approx(0.8)
    assert result.loc[0, "n_folds"] == 2
    assert output_file.is_file()


def test_aggregate_runs_rejects_duplicate_fold_runs(tmp_path):
    output_root = tmp_path / "outputs"
    for run_name in ("first", "second"):
        run_dir = output_root / run_name
        run_dir.mkdir(parents=True)
        (run_dir / "run.json").write_text(
            json.dumps({"experiment": "baseline", "fold": 1}),
            encoding="utf-8",
        )
        (run_dir / "metrics.json").write_text(
            json.dumps({"auc": 0.8}),
            encoding="utf-8",
        )

    with pytest.raises(ValueError, match="multiple runs"):
        aggregate_runs(output_root, tmp_path / "summary.csv")


def test_aggregate_fold_metrics_adds_t_confidence_interval():
    # CLAUDE.md rule 5: mean ± std and a 95% CI over folds (t distribution, n - 1 dof).
    summary = aggregate_fold_metrics([{"dice": 0.5}, {"dice": 0.7}]).set_index("metric")
    half_width = 12.7062047 * 0.1414213562 / math.sqrt(2)
    assert summary.loc["dice", "ci95_low"] == pytest.approx(0.6 - half_width)
    assert summary.loc["dice", "ci95_high"] == pytest.approx(0.6 + half_width)


def test_aggregate_fold_metrics_skips_text_fields():
    summary = aggregate_fold_metrics(
        [{"dice": 0.5, "gpu": "RTX 4060"}, {"dice": 0.7, "gpu": "RTX 4060"}]
    )
    assert list(summary["metric"]) == ["dice"]


def test_aggregate_runs_skips_trial_runs(tmp_path):
    # Trial runs never see the test fold; they must not reach the results table.
    output_root = tmp_path / "outputs"
    for run_name, experiment in (("final", "baseline"), ("trial_a", "baseline_trial"), ("trial_b", "baseline_trial")):
        run_dir = output_root / run_name
        run_dir.mkdir(parents=True)
        (run_dir / "run.json").write_text(
            json.dumps({"experiment": experiment, "fold": 1}), encoding="utf-8"
        )
        (run_dir / "metrics.json").write_text(json.dumps({"auc": 0.8}), encoding="utf-8")
    result = aggregate_runs(output_root, tmp_path / "summary.csv")
    assert set(result["experiment"]) == {"baseline"}
