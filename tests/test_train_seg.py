import copy
import json
import math

import numpy as np
import pandas as pd
import pytest
import torch
from PIL import Image

from busbra.data.dataset import BUSBRADataset
from busbra.data.transforms import build_transforms
from busbra.train import build_scheduler, reseed_transform, run_fold

EXPERIMENT = "seg_test"


def _cfg():
    return {
        "experiment": EXPERIMENT,
        "seed": 0,
        "data": {"image_size": 64, "val_fraction": 0.15},
        "augment": {},
        "model": {"arch": "Unet", "encoder": "resnet18", "encoder_weights": None},
        "loss": {"name": "dice_bce"},
        "train": {
            "epochs": 2,
            "batch_size": 4,
            "lr_encoder": 1.0e-4,
            "lr_decoder": 1.0e-3,
            "weight_decay": 1.0e-4,
            "warmup_epochs": 1,
            "early_stopping_patience": 5,
            "amp": True,  # must silently fall back on CPU
            "num_workers": 0,
        },
        "eval": {"threshold": 0.5, "keep_largest_component": True},
    }


def test_scheduler_warmup_then_cosine():
    optimizer = torch.optim.SGD([torch.nn.Parameter(torch.zeros(1))], lr=1.0)
    scheduler = build_scheduler(optimizer, warmup_epochs=1, epochs=4, steps_per_epoch=10)
    factor = scheduler.lr_lambdas[0]
    assert factor(0) == pytest.approx(0.0)
    assert factor(10) == pytest.approx(1.0)
    assert factor(40) == pytest.approx(0.0, abs=1e-9)
    decay = [factor(step) for step in range(10, 41)]
    assert all(a > b for a, b in zip(decay, decay[1:]))


def test_reseed_transform_changes_augmentation(fake_busbra):
    root, metadata = fake_busbra
    dataset = BUSBRADataset(
        metadata, root, transform=build_transforms(_cfg(), train=True, seed=42), channels=3
    )
    first, second, same = (copy.deepcopy(dataset) for _ in range(3))
    reseed_transform(first, 1)
    reseed_transform(second, 2)
    reseed_transform(same, 1)
    a = [first[0]["image"] for _ in range(5)]
    b = [second[0]["image"] for _ in range(5)]
    c = [same[0]["image"] for _ in range(5)]
    assert any(not torch.equal(x, y) for x, y in zip(a, b))
    assert all(torch.equal(x, y) for x, y in zip(a, c))


def test_run_fold_end_to_end_writes_artifacts(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    run_dir = run_fold(
        _cfg(), 2, root=root, metadata=metadata,
        output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
    )
    for name in ("config.yaml", "run.json", "metrics.json", "predictions.csv", "history.csv", "best.pt"):
        assert (run_dir / name).is_file(), name

    test_ids = set(metadata.loc[metadata["fold5"] == 2, "ID"])
    predictions = pd.read_csv(run_dir / "predictions.csv")
    assert list(predictions.columns) == ["ID", "fold", "label", "dice", "iou", "hd95"]
    assert set(predictions["ID"]) == test_ids
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    assert 0.0 <= metrics["dice"] <= 1.0
    assert metrics["n_test"] == 8
    assert metrics["data_root"] == str(root)

    mask_dir = tmp_path / "proc" / "pred_masks" / EXPERIMENT / "fold_2"
    pngs = sorted(mask_dir.glob("*.png"))
    assert {p.stem for p in pngs} == test_ids
    for png in pngs:
        mask = np.array(Image.open(png))
        source = np.array(Image.open(root / "Images" / f"{png.stem}.png"))
        assert mask.shape == source.shape
        assert set(np.unique(mask)) <= {0, 255}


def test_run_fold_fails_fast_if_masks_exist(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    (tmp_path / "proc" / "pred_masks" / EXPERIMENT / "fold_2").mkdir(parents=True)
    with pytest.raises(FileExistsError):
        run_fold(
            _cfg(), 2, root=root, metadata=metadata,
            output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
        )
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())


def test_trial_run_does_not_touch_test_fold(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    run_dir = run_fold(
        _cfg(), 2, trial=True, root=root, metadata=metadata,
        output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
    )
    assert not (tmp_path / "proc" / "pred_masks").exists()
    assert not (run_dir / "predictions.csv").exists()
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    assert "dice" not in metrics
    assert math.isfinite(metrics["best_val_dice"])
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert run["experiment"].endswith("_trial")


def test_run_fold_writes_metrics_only_after_masks(fake_busbra, tmp_path, monkeypatch):
    # metrics.json is what aggregation reads as "fold finished": it must not exist
    # if writing the out-of-fold masks fails.
    root, metadata = fake_busbra

    def fail(*args, **kwargs):
        raise OSError("simulated mask write failure")

    monkeypatch.setattr("busbra.train.save_prediction_masks", fail)
    with pytest.raises(OSError, match="simulated"):
        run_fold(
            _cfg(), 2, root=root, metadata=metadata,
            output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
        )
    (run_dir,) = list((tmp_path / "out").iterdir())
    assert not (run_dir / "metrics.json").exists()


@pytest.mark.parametrize(
    ("section", "key", "value"),
    [("eval", "tta_hflip", True)],
)
def test_run_fold_rejects_unwired_options(fake_busbra, tmp_path, section, key, value):
    # Options the code does not implement must fail loudly, not run silently as "none".
    root, metadata = fake_busbra
    cfg = _cfg()
    cfg[section][key] = value
    with pytest.raises(ValueError, match=key):
        run_fold(
            cfg, 2, root=root, metadata=metadata,
            output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
        )
    assert not (tmp_path / "out").exists()


def test_unknown_preprocessing_fails_before_run(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    cfg = _cfg()
    cfg["data"]["preprocessing"] = "gauss"
    with pytest.raises(ValueError, match="Unknown"):
        run_fold(
            cfg, 2, root=root, metadata=metadata,
            output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
        )
    assert not (tmp_path / "out").exists()


def test_missing_cache_fails_before_run(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    cfg = _cfg()
    cfg["data"]["preprocessing"] = "clahe"
    with pytest.raises(FileNotFoundError, match="preprocess_images.py"):
        run_fold(
            cfg, 2, root=root, metadata=metadata,
            output_root=tmp_path / "out", processed_root=tmp_path / "proc", device="cpu",
        )
    assert not (tmp_path / "out").exists()


def test_run_fold_reads_cache_for_all_splits(fake_busbra, tmp_path, write_cache, monkeypatch):
    import busbra.data.dataset as dataset_module
    from busbra.data.splits import make_fold_split

    root, metadata = fake_busbra
    proc = tmp_path / "proc"
    write_cache(root, metadata, "clahe", proc)
    calls = []
    original = dataset_module.read_preprocessed

    def spy(method, image_id, processed_root=None):
        calls.append((method, image_id))
        return original(method, image_id, processed_root)

    monkeypatch.setattr(dataset_module, "read_preprocessed", spy)
    cfg = _cfg()
    cfg["data"]["preprocessing"] = "clahe"
    run_fold(cfg, 2, root=root, metadata=metadata, output_root=tmp_path / "out", processed_root=proc, device="cpu")

    split = make_fold_split(metadata, 2, val_fraction=0.15, seed=0)
    seen = {image_id for method, image_id in calls}
    assert {method for method, _ in calls} == {"clahe"}
    assert set(split.validation["ID"]) <= seen
    assert set(split.test["ID"]) <= seen
    train_ids = set(split.train["ID"])
    assert seen & train_ids
    assert seen <= train_ids | set(split.validation["ID"]) | set(split.test["ID"])
