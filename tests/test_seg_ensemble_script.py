import json

import pandas as pd
import pytest
import torch
import yaml

from busbra.data.splits import make_fold_split
from busbra.models.segmentation import build_segmentation_model
from busbra.seg_ensemble import ENSEMBLE_MODELS
from scripts.seg_ensemble import run_split

SEED, VAL_FRACTION = 0, 0.15


def _make_runs(outputs, size=64, sizes=None):
    for index, experiment in enumerate(ENSEMBLE_MODELS):
        arch = "Unet" if "unet" in experiment else "DeepLabV3Plus"
        cfg = {
            "experiment": experiment,
            "seed": SEED,
            "data": {"image_size": (sizes or {}).get(experiment, size), "val_fraction": VAL_FRACTION, "preprocessing": "none"},
            "model": {"arch": arch, "encoder": "resnet18", "encoder_weights": None},
            "train": {"amp": False},
            "eval": {"threshold": 0.5, "keep_largest_component": True},
        }
        torch.manual_seed(index)
        model = build_segmentation_model(cfg["model"])
        torch.nn.init.constant_(list(model.parameters())[-1], 0.5)  # positive bias: masks are never empty
        run = outputs / f"20261219T00000{index}Z_{experiment}_f1"
        run.mkdir(parents=True)
        (run / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
        torch.save({"state_dict": model.state_dict()}, run / "best.pt")
        (run / "metrics.json").write_text("{}", encoding="utf-8")


def _paths(tmp_path):
    return tmp_path / "outputs", tmp_path / "processed", tmp_path / "tables"


def test_validation_writes_rows_for_all_methods(tmp_path, fake_busbra):
    root, metadata = fake_busbra
    outputs, processed, tables = _paths(tmp_path)
    _make_runs(outputs)
    run_split("validation", [1], "cpu", outputs, processed, tables, root=root, metadata=metadata)

    frame = pd.read_csv(tables / "validation_per_fold.csv")
    expected_methods = {*ENSEMBLE_MODELS, *(f"{m}+tta" for m in ENSEMBLE_MODELS), "ensemble"}
    assert set(frame["method"]) == expected_methods and len(frame) == 9
    n_val = len(make_fold_split(metadata, 1, val_fraction=VAL_FRACTION, seed=SEED).validation)
    assert (frame["fold"] == 1).all() and (frame["n_images"] == n_val).all()
    assert {"dice", "iou", "hd95", "dice_below_0_5", "n_fallback"} <= set(frame.columns)
    assert not (processed / "pred_masks").exists()


def test_test_split_writes_run_and_masks(tmp_path, fake_busbra):
    root, metadata = fake_busbra
    outputs, processed, tables = _paths(tmp_path)
    _make_runs(outputs)
    run_split("test", [1], "cpu", outputs, processed, tables, root=root, metadata=metadata)

    runs = list(outputs.glob("*_seg_ensemble_f1"))
    assert len(runs) == 1
    run = runs[0]
    assert json.loads((run / "run.json").read_text(encoding="utf-8"))["experiment"] == "seg_ensemble"
    metrics = json.loads((run / "metrics.json").read_text(encoding="utf-8"))
    assert {"dice", "iou", "hd95", "n_fallback", "fallback_ids", "n_test"} <= set(metrics)
    test_ids = set(make_fold_split(metadata, 1, val_fraction=VAL_FRACTION, seed=SEED).test["ID"])
    masks = {p.stem for p in (processed / "pred_masks" / "seg_ensemble" / "fold_1").glob("*.png")}
    assert masks == test_ids
    predictions = pd.read_csv(run / "predictions.csv")
    assert set(predictions["ID"]) == test_ids and {"fold", "label", "dice"} <= set(predictions.columns)
    per_model = pd.read_csv(tables / "test_per_fold.csv")
    assert len(per_model) == 9


def test_refuses_to_overwrite(tmp_path, fake_busbra):
    root, metadata = fake_busbra
    outputs, processed, tables = _paths(tmp_path)
    _make_runs(outputs)
    run_split("validation", [1], "cpu", outputs, processed, tables, root=root, metadata=metadata)
    before = (tables / "validation_per_fold.csv").read_bytes()
    with pytest.raises(FileExistsError):
        run_split("validation", [1], "cpu", outputs, processed, tables, root=root, metadata=metadata)
    assert (tables / "validation_per_fold.csv").read_bytes() == before


def test_mixed_image_sizes_rejected(tmp_path, fake_busbra):
    root, metadata = fake_busbra
    outputs, processed, tables = _paths(tmp_path)
    _make_runs(outputs, sizes={"seg_unet_r34_cos60": 128})
    with pytest.raises(ValueError, match="image_size"):
        run_split("validation", [1], "cpu", outputs, processed, tables, root=root, metadata=metadata)
