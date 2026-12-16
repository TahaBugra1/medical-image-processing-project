import json

import pandas as pd
import pytest

from busbra.features.handcrafted import default_params
from scripts import extract_handcrafted as script

DICTIONARY = "handcrafted_feature_dictionary.csv"


@pytest.fixture
def patched(fake_busbra, tmp_path, monkeypatch):
    root, metadata = fake_busbra
    monkeypatch.setattr(script, "load_metadata", lambda _root=None: metadata)
    monkeypatch.setattr(script, "TABLES_DIR", tmp_path / "tables")
    monkeypatch.setattr(script, "PROCESSED_DIR", tmp_path / "processed")
    return root, metadata, tmp_path


def test_trial_run_writes_table_sidecar_and_local_dictionary(patched):
    root, metadata, tmp_path = patched
    out = tmp_path / "trial_out"

    assert script.main(["--root", str(root), "--output-root", str(out), "--name", "trial"]) == 0

    features = out / "features"
    table = pd.read_parquet(features / "trial.parquet")
    assert table["ID"].tolist() == metadata["ID"].tolist()
    info = json.loads((features / "trial.json").read_text(encoding="utf-8"))
    assert info["mask_source"] == "expert"
    assert info["params"] == default_params()
    assert {"git_commit", "git_dirty", "sha256", "versions", "created_at"} <= set(info)
    assert info["n_features"] == table.shape[1] - 1
    local = pd.read_csv(features / "trial_dictionary.csv")
    assert local["feature"].tolist() == table.columns[1:].tolist()
    assert not (tmp_path / "tables" / DICTIONARY).exists()


def test_default_run_updates_report_dictionary(patched):
    root, _, tmp_path = patched

    assert script.main(["--root", str(root)]) == 0

    features = tmp_path / "processed" / "features"
    assert (features / "handcrafted_expert.parquet").exists()
    assert (features / "handcrafted_expert.json").exists()
    report = pd.read_csv(tmp_path / "tables" / DICTIONARY)
    assert report["feature"].tolist() == pd.read_parquet(features / "handcrafted_expert.parquet").columns[1:].tolist()


def test_explicit_default_name_still_updates_report_dictionary(patched):
    root, _, tmp_path = patched

    assert script.main(["--root", str(root), "--name", "handcrafted_expert"]) == 0

    assert (tmp_path / "tables" / DICTIONARY).exists()
    assert not list((tmp_path / "processed" / "features").glob("*_dictionary.csv"))


def test_leftover_sidecar_stops_the_run_before_extraction(patched, monkeypatch):
    root, _, tmp_path = patched
    features = tmp_path / "out" / "features"
    features.mkdir(parents=True)
    (features / "trial.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(script, "extract_handcrafted", lambda *a, **k: pytest.fail("extraction ran"))

    with pytest.raises(FileExistsError, match="trial.json"):
        script.main(["--root", str(root), "--output-root", str(tmp_path / "out"), "--name", "trial"])

    assert not (features / "trial.parquet").exists()


def test_existing_table_is_never_overwritten(patched):
    root, _, tmp_path = patched
    argv = ["--root", str(root), "--output-root", str(tmp_path / "out"), "--name", "trial"]
    script.main(argv)

    with pytest.raises(FileExistsError):
        script.main(argv)
