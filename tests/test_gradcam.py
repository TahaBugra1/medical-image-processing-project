import json

import numpy as np
import pandas as pd
import pytest
import torch

from busbra.models.classification import build_classification_model
from scripts.gradcam_figures import find_run, gradcam_map, select_examples


def _table() -> pd.DataFrame:
    # (ID, label, score); threshold 0.5 -> prediction = score >= 0.5
    rows = [
        ("tp1", 1, 0.95), ("tp2", 1, 0.80), ("tp3", 1, 0.60),
        ("tn1", 0, 0.05), ("tn2", 0, 0.20), ("tn3", 0, 0.45),
        ("fp1", 0, 0.99), ("fp2", 0, 0.70), ("fp3", 0, 0.55),
        ("fn1", 1, 0.02), ("fn2", 1, 0.30), ("fn3", 1, 0.40),
    ]
    frame = pd.DataFrame(rows, columns=["ID", "label", "score"])
    frame["patient_id"] = range(len(frame))
    frame["fold"] = 1
    frame["threshold"] = 0.5
    frame["prediction"] = (frame["score"] >= frame["threshold"]).astype(int)
    return frame


def test_select_examples_groups_and_confidence():
    chosen = select_examples(_table(), per_group=2)
    by_group = {g: chosen.loc[chosen["group"] == g, "ID"].tolist() for g in ("TP", "TN", "FP", "FN")}
    assert by_group == {
        "TP": ["tp1", "tp2"],
        "TN": ["tn1", "tn2"],
        "FP": ["fp1", "fp2"],
        "FN": ["fn1", "fn2"],
    }


def test_select_examples_one_image_per_patient():
    table = _table()
    pid = dict(zip(table["ID"], table["patient_id"]))
    table.loc[table["ID"] == "tp2", "patient_id"] = pid["tp1"]  # same patient inside a group
    table.loc[table["ID"] == "fn1", "patient_id"] = pid["tp1"]  # same patient across groups
    chosen = select_examples(table, per_group=2)
    by_group = {g: chosen.loc[chosen["group"] == g, "ID"].tolist() for g in ("TP", "FN")}
    assert by_group == {"TP": ["tp1", "tp3"], "FN": ["fn2", "fn3"]}
    assert not chosen["patient_id"].duplicated().any()


def test_select_examples_short_group():
    table = _table()
    table = table[~table["ID"].str.startswith("fn")]
    chosen = select_examples(table, per_group=2)
    assert (chosen["group"] == "FN").sum() == 0
    assert (chosen["group"] == "TP").sum() == 2


def test_gradcam_map_shape_and_range():
    model = build_classification_model({"name": "resnet18", "pretrained": False}).eval()
    cam = gradcam_map(model, torch.rand(3, 64, 64), predicted=1)
    assert cam.shape == (64, 64)
    assert isinstance(cam, np.ndarray)
    assert cam.min() >= 0.0
    assert cam.max() <= 1.0


def _make_run(root, name, experiment, fold, *, finished):
    run_dir = root / name
    run_dir.mkdir(parents=True)
    (run_dir / "run.json").write_text(json.dumps({"experiment": experiment, "fold": fold}), encoding="utf-8")
    if finished:
        (run_dir / "metrics.json").write_text("{}", encoding="utf-8")
    return run_dir


def test_find_run_ignores_crashed_runs(tmp_path):
    _make_run(tmp_path, "crashed", "exp", 1, finished=False)
    done = _make_run(tmp_path, "done", "exp", 1, finished=True)
    assert find_run("exp", 1, tmp_path) == done


def test_find_run_rejects_two_finished_runs(tmp_path):
    _make_run(tmp_path, "a", "exp", 1, finished=True)
    _make_run(tmp_path, "b", "exp", 1, finished=True)
    with pytest.raises(FileNotFoundError, match="found 2"):
        find_run("exp", 1, tmp_path)
