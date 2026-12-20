import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

from busbra.analysis import find_runs, load_fold_selected, load_runs, pair, percentile_within_fold


@pytest.fixture
def metadata():
    rows = []
    for i in range(10):
        rows.append(
            {"ID": f"bus_{i:04d}-s", "patient_id": i // 2, "label": i % 2, "fold5": i // 2 % 5 + 1,
             "Device": "GE" if i < 6 else "Toshiba", "BIRADS": 2 + i % 4}
        )
    return pd.DataFrame(rows)


def _write_run(outputs, name, frame, with_checkpoint=False):
    run = outputs / name
    run.mkdir(parents=True)
    (run / "metrics.json").write_text("{}", encoding="utf-8")
    frame.to_csv(run / "predictions.csv", index=False)
    if with_checkpoint:
        (run / "best.pt").write_bytes(b"x")
    return run


def _fold_frame(metadata, fold, score_offset=0.0):
    part = metadata[metadata["fold5"] == fold]
    return pd.DataFrame({"ID": part["ID"], "fold": fold, "label": part["label"],
                         "score": part["label"] * 0.5 + score_offset + np.arange(len(part)) * 0.01})


def _write_experiment(outputs, metadata, experiment, skip=()):
    for fold in range(1, 6):
        if fold not in skip:
            _write_run(outputs, f"2026121{fold}T000000Z_{experiment}_f{fold}", _fold_frame(metadata, fold))


def test_find_runs_needs_metrics_and_predictions_not_checkpoint(tmp_path, metadata):
    _write_experiment(tmp_path, metadata, "cls_x")
    for other in ("cls_x_cos60", "cls_x_trial", "cls_x_predmask"):
        _write_run(tmp_path, f"20261219T000000Z_{other}_f1", _fold_frame(metadata, 1))
    runs = find_runs(tmp_path, "cls_x")
    assert sorted(runs) == [1, 2, 3, 4, 5]
    assert all(path.name.endswith(f"_cls_x_f{fold}") for fold, path in runs.items())


def test_load_runs_attaches_metadata_and_requires_five_folds(tmp_path, metadata):
    _write_experiment(tmp_path, metadata, "cls_x")
    frame = load_runs(tmp_path, "cls_x", metadata)
    assert set(frame["ID"]) == set(metadata["ID"])
    row = frame.set_index("ID").loc["bus_0007-s"]
    assert (row["patient_id"], row["fold"], row["Device"], row["BIRADS"]) == (3, 4, "Toshiba", 5)

    missing = tmp_path / "missing"
    _write_experiment(missing, metadata, "cls_y", skip=(3,))
    with pytest.raises(FileNotFoundError):
        load_runs(missing, "cls_y", metadata)


def test_load_runs_rejects_duplicate_ids(tmp_path, metadata):
    _write_experiment(tmp_path, metadata, "cls_x", skip=(2,))
    twice = pd.concat([_fold_frame(metadata, 2), _fold_frame(metadata, 2).iloc[:1]])
    _write_run(tmp_path, "20261212T000000Z_cls_x_f2", twice)
    with pytest.raises(ValueError):
        load_runs(tmp_path, "cls_x", metadata)


def test_load_runs_rejects_image_from_wrong_fold(tmp_path, metadata):
    _write_experiment(tmp_path, metadata, "cls_x", skip=(2,))
    wrong = _fold_frame(metadata, 2).assign(ID=_fold_frame(metadata, 3)["ID"].to_numpy())
    _write_run(tmp_path, "20261212T000000Z_cls_x_f2", wrong)
    with pytest.raises(ValueError):
        load_runs(tmp_path, "cls_x", metadata)


def test_load_fold_selected_reads_listed_runs(tmp_path, metadata):
    names = []
    for fold in range(1, 6):
        name = f"2026121{fold}T000000Z_r2_expert_anova_k5_svm_f{fold}"
        _write_run(tmp_path, name, _fold_frame(metadata, fold).drop(columns="fold"))
        names.append(name)
    selection = pd.DataFrame({"fold": range(1, 6), "run_dir": names})
    frame = load_fold_selected(tmp_path, selection, metadata)
    assert set(frame["ID"]) == set(metadata["ID"])
    assert (frame.set_index("ID")["fold"] == metadata.set_index("ID")["fold5"]).all()


def test_pair_rejects_mismatched_ids(metadata):
    a = pd.DataFrame({"ID": metadata["ID"], "score": 1.0})
    b = pd.DataFrame({"ID": metadata["ID"], "score": 2.0})
    paired = pair(a, b, ["score"])
    assert (paired["score_a"] == 1.0).all() and (paired["score_b"] == 2.0).all()
    with pytest.raises(ValueError):
        pair(a, b.iloc[1:], ["score"])


def test_percentile_within_fold_keeps_fold_auc():
    frame = pd.DataFrame({
        "fold": [1] * 4 + [2] * 4,
        "label": [1, 0, 1, 0] * 2,
        "score": [0.9, 0.2, 0.6, 0.4, 90.0, 20.0, 10.0, 40.0],
    })
    ranked = percentile_within_fold(frame)
    assert ranked.between(0, 1).all()
    for _, group in frame.assign(r=ranked).groupby("fold"):
        assert roc_auc_score(group["label"], group["r"]) == roc_auc_score(group["label"], group["score"])
