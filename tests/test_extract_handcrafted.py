import json

import numpy as np
import pandas as pd
import pytest
from PIL import Image
from scipy import ndimage

from busbra.data.meta import read_mask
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


def _write_pred(processed, fold, image_id, mask01, experiment="segx"):
    folder = processed / "pred_masks" / experiment / f"fold_{fold}"
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mask01.astype(np.uint8) * 255).save(folder / f"{image_id}.png")


def _write_expert_as_pred(root, metadata, processed):
    for row in metadata.itertuples():
        _write_pred(processed, row.fold5, row.ID, read_mask(root, row.ID))


def _pred_argv(root, out, *extra):
    return ["--root", str(root), "--output-root", str(out), "--mask-source", "pred:segx", *extra]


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


def test_pred_source_reads_each_image_from_its_test_fold(patched):
    root, metadata, tmp_path = patched
    processed, areas = tmp_path / "processed", {}  # the patched PROCESSED_DIR: the default root
    for row in metadata.itertuples():
        pred = ndimage.binary_erosion(read_mask(root, row.ID), iterations=2)
        areas[row.ID] = int(pred.sum())
        _write_pred(processed, row.fold5, row.ID, pred)
        _write_pred(processed, row.fold5 % 5 + 1, row.ID, np.ones_like(pred))  # decoy in a wrong fold

    assert script.main(["--root", str(root), "--mask-source", "pred:segx"]) == 0

    features = processed / "features"
    table = pd.read_parquet(features / "handcrafted_pred_segx.parquet")
    assert dict(zip(table["ID"], table["shape_area_px"])) == areas
    info = json.loads((features / "handcrafted_pred_segx.json").read_text(encoding="utf-8"))
    assert info["mask_source"] == "pred:segx"
    assert (features / "handcrafted_pred_segx_dictionary.csv").exists()
    assert not (tmp_path / "tables" / DICTIONARY).exists()


def test_empty_predicted_mask_error_names_the_image(patched):
    root, metadata, tmp_path = patched
    out = tmp_path / "out"
    _write_expert_as_pred(root, metadata, out)
    victim = metadata.iloc[3]
    _write_pred(out, victim.fold5, victim.ID, np.zeros_like(read_mask(root, victim.ID)))

    with pytest.raises(ValueError, match=rf"{victim.ID}.*lesion mask is empty") as excinfo:
        script.main(_pred_argv(root, out))

    assert "expert" not in str(excinfo.value).lower()  # the mask here is a prediction, not the expert's
    assert not list((out / "features").glob("*.parquet"))


def test_missing_predicted_mask_stops_without_writing(patched):
    root, metadata, tmp_path = patched
    out = tmp_path / "out"
    _write_expert_as_pred(root, metadata, out)
    victim = metadata.iloc[5]
    (out / "pred_masks" / "segx" / f"fold_{victim.fold5}" / f"{victim.ID}.png").unlink()

    with pytest.raises(FileNotFoundError, match=victim.ID):
        script.main(_pred_argv(root, out))

    assert not list((out / "features").glob("*.parquet"))


def test_pred_table_cannot_take_the_expert_name(patched):
    root, _, tmp_path = patched  # no predicted masks exist: the error must come before reading any
    with pytest.raises(ValueError, match="handcrafted_expert"):
        script.main(_pred_argv(root, tmp_path / "out", "--name", "handcrafted_expert"))


def test_invalid_mask_source_is_rejected(patched):
    root, _, tmp_path = patched
    with pytest.raises(ValueError, match="mask_source"):
        script.main(["--root", str(root), "--output-root", str(tmp_path / "out"), "--mask-source", "unet"])
    assert not (tmp_path / "out").exists()
