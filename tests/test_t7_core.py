import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

from busbra.statistical_tests import holm
from scripts.t7_core import run_core


@pytest.fixture
def setup(tmp_path):
    rng = np.random.default_rng(0)
    rows = []
    for i in range(80):
        patient = i // 2
        rows.append({"ID": f"bus_{i:04d}-s", "patient_id": patient, "label": patient % 2,
                     "fold5": patient % 5 + 1, "Device": "GE" if i < 60 else "Toshiba", "BIRADS": 2 + patient % 4})
    metadata = pd.DataFrame(rows)
    outputs = tmp_path / "outputs"
    noise = {"a": 0.6, "b": 1.5, "c": 0.9}
    for name, sigma in noise.items():
        scores = metadata["label"] + rng.normal(0, sigma, len(metadata))
        for fold in range(1, 6):
            part = metadata[metadata["fold5"] == fold]
            run = outputs / f"2026121{fold}T000000Z_{name}_f{fold}"
            run.mkdir(parents=True)
            (run / "metrics.json").write_text("{}", encoding="utf-8")
            s = scores[part.index] * fold  # each fold on its own scale
            pd.DataFrame({"ID": part["ID"], "patient_id": part["patient_id"], "fold": fold, "label": part["label"],
                          "score": s, "prediction": (s > 0.5 * fold).astype(int),
                          "dice": np.clip(0.8 + 0.1 / sigma + rng.normal(0, 0.03, len(part)), 0, 1)}
                         ).to_csv(run / "predictions.csv", index=False)
    comparisons = [
        ("classification", "X1", "auc", "a", "b", "holm"),
        ("classification", "X2", "auc", "c", "b", "holm"),
        ("classification", "T1", "auc", "c", "a", "t6_raw_p"),
        ("segmentation", "D1", "dice", "a", "b", "holm"),
    ]
    kwargs = dict(comparisons=comparisons, mcnemar=[("M1", "a", "b")],
                  device_models={"model a": "a"}, seg_device="a", selected={})
    return outputs, tmp_path / "tables", tmp_path / "out", metadata, kwargs


def test_t6_rows_use_raw_p_rule_others_use_holm(setup):
    outputs, tables, out, metadata, kwargs = setup
    stats = run_core(outputs, tables, out, metadata, **kwargs)["stat_tests"].set_index("id")
    assert stats.loc["T1", "rule"] == "t6_raw_p" and stats.loc["X1", "rule"] == "holm"
    expected = holm(stats.loc[["X1", "X2"], "p_value"])
    assert list(stats.loc[["X1", "X2"], "p_holm"]) == pytest.approx(list(expected))
    t1 = stats.loc["T1"]
    assert t1["verdict"].startswith("fark var") == (t1["p_value"] < 0.05)
    x1 = stats.loc["X1"]
    assert x1["verdict"].startswith("fark var") == (x1["p_holm"] < 0.05)
    assert {"M1", "D1"} <= set(stats.index)
    assert (out / "stat_tests.csv").is_file()


def test_stat_values_are_patient_level_fold_means(setup):
    outputs, tables, out, metadata, kwargs = setup
    row = run_core(outputs, tables, out, metadata, **kwargs)["stat_tests"].set_index("id").loc["X1"]
    aucs = []
    for fold in range(1, 6):
        frame = pd.read_csv(next(outputs.glob(f"*_a_f{fold}")) / "predictions.csv")
        patients = frame.groupby("patient_id").agg(label=("label", "first"), score=("score", "mean"))
        aucs.append(roc_auc_score(patients["label"], patients["score"]))
    assert row["value_a"] == pytest.approx(np.mean(aucs))
    assert row["level"] == "hasta"


def test_device_table_counts_and_rank_auc(setup):
    outputs, tables, out, metadata, kwargs = setup
    result = run_core(outputs, tables, out, metadata, **kwargs)
    device = result["device_metrics"].set_index("Device")
    assert device.loc["GE", "n_images"] == 60 and device.loc["Toshiba", "n_images"] == 20
    assert (device["model"] == "model a").all()
    frame = pd.concat(pd.read_csv(p / "predictions.csv") for p in outputs.glob("*_a_f?"))
    frame["rank"] = frame.groupby("fold")["score"].rank(pct=True)
    ge = frame[frame["ID"].isin(metadata.loc[metadata["Device"] == "GE", "ID"])]
    assert device.loc["GE", "auc"] == pytest.approx(roc_auc_score(ge["label"], ge["rank"]))
    assert set(result["birads_metrics"]["BIRADS"]) == {2, 3, 4, 5}
    seg = result["seg_device"].set_index("Device")
    assert seg.loc["Toshiba", "n_images"] == 20


def test_refuses_existing_output(setup):
    outputs, tables, out, metadata, kwargs = setup
    out.mkdir()
    (out / "device_metrics.csv").write_text("x", encoding="utf-8")
    with pytest.raises(FileExistsError):
        run_core(outputs, tables, out, metadata, **kwargs)
    assert not (out / "stat_tests.csv").exists()


def test_tables_open_in_excel_with_turkish_text(setup):
    outputs, tables, out, metadata, kwargs = setup
    run_core(outputs, tables, out, metadata, **kwargs)
    assert all((out / name).read_bytes().startswith(b"\xef\xbb\xbf") for name in
               ("stat_tests.csv", "device_metrics.csv", "birads_metrics.csv", "seg_device.csv"))
