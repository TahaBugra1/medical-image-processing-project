import json
import math
import re

import albumentations
import numpy as np
import pandas as pd
import pytest
import torch
import yaml
from PIL import Image

import busbra.data.dataset as dataset_module
import busbra.data.roi as roi_module
from busbra.data.dataset import BUSBRADataset
from busbra.data.roi import ROIDataset, build_roi_transforms
from busbra.data.splits import make_fold_split
from busbra.paths import PROJECT_ROOT
import busbra.train_cls as train_cls
from busbra.train_cls import make_loader, run_fold

FOLD = 1
SEED = 0
SEG_EXPERIMENT = "seg_fake"
PROC = "Masaüstü/proc"  # non-ASCII like the real project path
COLUMNS = ["ID", "patient_id", "fold", "label", "score", "prediction", "threshold"]
ARTIFACTS = ("config.yaml", "run.json", "history.csv", "best.pt", "predictions.csv", "metrics.json")
TRIAL_KEYS = {
    "best_epoch", "best_val_auc", "n_train", "n_val", "train_seconds", "timm_version",
    "albumentations_version", "gpu", "data_root",
}
TEST_KEYS = TRIAL_KEYS | {
    "accuracy", "precision", "recall", "sensitivity", "specificity", "balanced_accuracy", "f1", "auc",
    "tn", "fp", "fn", "tp", "val_auc", "n_test",
}


def _cfg(input_type="full"):
    return {
        "experiment": f"cls_test_{input_type}",
        "task": "classification",
        "seed": SEED,
        "data": {"val_fraction": 0.15, "image_size": 64, "preprocessing": "none", "input": input_type},
        "roi": {"margin": 0.2, "train_jitter": 0.1, "pred_masks": SEG_EXPERIMENT},
        "augment": {},
        "model": {"name": "resnet18", "pretrained": False},
        "train": {
            "epochs": 2,
            "batch_size": 4,
            "lr_backbone": 1.0e-4,
            "lr_head": 1.0e-3,
            "weight_decay": 1.0e-4,
            "warmup_epochs": 1,
            "early_stopping_patience": 5,
            "amp": True,  # must silently fall back on CPU
            "num_workers": 0,
        },
        "eval": {"tta_hflip": False},
    }


def _pred_mask_path(tmp_path, fold5, image_id):
    return tmp_path / PROC / "pred_masks" / SEG_EXPERIMENT / f"fold_{fold5}" / f"{image_id}.png"


def _write_pred_masks(tmp_path, root, metadata, *, skip_fold=None, empty_ids=()):
    """Out-of-fold predicted masks (0/255) under each image's own fold5, like T3 writes them."""
    for _, row in metadata.iterrows():
        if row["fold5"] == skip_fold:
            continue
        mask = np.array(Image.open(root / "Masks" / f"mask_{row['ID'].split('_', 1)[1]}.png"))
        if row["ID"] in empty_ids:
            mask = np.zeros_like(mask)
        path = _pred_mask_path(tmp_path, row["fold5"], row["ID"])
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(mask).save(path)


def _run(cfg, root, metadata, tmp_path, **kwargs):
    return run_fold(
        cfg, FOLD, root=root, metadata=metadata,
        output_root=tmp_path / "out", processed_root=tmp_path / PROC, device="cpu", **kwargs,
    )


def _split(metadata):
    return make_fold_split(metadata, FOLD, val_fraction=0.15, seed=SEED)


def _metrics(run_dir):
    return json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))


def test_full_run_writes_artifacts(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    runs = _run(_cfg("full"), root, metadata, tmp_path)
    assert list(runs) == ["cls_test_full"]
    run_dir = runs["cls_test_full"]
    for name in ARTIFACTS:
        assert (run_dir / name).is_file(), name

    test = metadata[metadata["fold5"] == FOLD]
    predictions = pd.read_csv(run_dir / "predictions.csv")
    assert list(predictions.columns) == COLUMNS
    assert len(predictions) == len(test)
    assert set(predictions["ID"]) == set(test["ID"])
    assert predictions["score"].between(0, 1).all()
    assert (predictions["prediction"] == (predictions["score"] >= predictions["threshold"])).all()
    assert predictions["threshold"].nunique() == 1
    assert (predictions["fold"] == FOLD).all()
    assert (predictions["label"] == predictions["ID"].map(metadata.set_index("ID")["label"])).all()

    processed = tmp_path / PROC / "predictions" / "cls_test_full" / f"fold_{FOLD}.csv"
    pd.testing.assert_frame_equal(pd.read_csv(processed), predictions)

    metrics = _metrics(run_dir)
    assert set(metrics) == TEST_KEYS
    assert metrics["n_test"] == len(test)
    assert metrics["gpu"] == "cpu"
    assert metrics["albumentations_version"] == albumentations.__version__
    assert metrics["data_root"] == str(root)
    assert 0.0 <= metrics["auc"] <= 1.0

    best = torch.load(run_dir / "best.pt", weights_only=True)
    assert set(best) == {"state_dict", "epoch", "val_auc"}
    assert best["epoch"] == metrics["best_epoch"]
    history = pd.read_csv(run_dir / "history.csv")
    assert {"epoch", "train_loss", "val_auc"} <= set(history.columns)
    assert len(history) <= 2


def test_roi_run_also_writes_predmask_run(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    empty_id = metadata.loc[metadata["fold5"] == FOLD, "ID"].iloc[0]
    _write_pred_masks(tmp_path, root, metadata, empty_ids={empty_id})
    runs = _run(_cfg("roi"), root, metadata, tmp_path)
    assert set(runs) == {"cls_test_roi", "cls_test_roi_predmask"}
    main, predmask = runs["cls_test_roi"], runs["cls_test_roi_predmask"]
    assert main != predmask
    for name in ARTIFACTS:
        assert (main / name).is_file(), name
    for name in ("config.yaml", "run.json", "predictions.csv", "metrics.json"):
        assert (predmask / name).is_file(), name

    config = yaml.safe_load((predmask / "config.yaml").read_text(encoding="utf-8"))
    assert config["eval"]["source_run"] == str(main)
    assert config["eval"]["checkpoint"] == str(main / "best.pt")
    run = json.loads((predmask / "run.json").read_text(encoding="utf-8"))
    assert (run["experiment"], run["fold"], run["seed"]) == ("cls_test_roi_predmask", FOLD, SEED)

    test_ids = set(metadata.loc[metadata["fold5"] == FOLD, "ID"])
    for name, run_dir in runs.items():
        predictions = pd.read_csv(run_dir / "predictions.csv")
        assert list(predictions.columns) == COLUMNS
        assert set(predictions["ID"]) == test_ids
        assert (tmp_path / PROC / "predictions" / name / f"fold_{FOLD}.csv").is_file()
        assert set(_metrics(run_dir)) == TEST_KEYS | {"n_empty_masks_val", "n_empty_masks_test"}

    # Each run counts empty masks of its own mask source.
    assert (_metrics(main)["n_empty_masks_val"], _metrics(main)["n_empty_masks_test"]) == (0, 0)
    assert (_metrics(predmask)["n_empty_masks_val"], _metrics(predmask)["n_empty_masks_test"]) == (0, 1)
    # Same trained model, no retraining.
    assert _metrics(predmask)["best_epoch"] == _metrics(main)["best_epoch"]
    assert not (predmask / "best.pt").exists()


@pytest.mark.parametrize("input_type", ["full", "roi"])
def test_trial_does_not_touch_test_fold(fake_busbra, tmp_path, monkeypatch, input_type):
    root, metadata = fake_busbra
    # No predicted masks for the test fold at all: a trial must not need them.
    _write_pred_masks(tmp_path, root, metadata, skip_fold=FOLD)
    seen = []
    original = BUSBRADataset.__getitem__

    def spy_getitem(self, index):
        seen.append(str(self.metadata.iloc[index]["ID"]))
        return original(self, index)

    def spy_read(target):
        def wrapper(*args):
            seen.append(str(args[-1]))  # image_id is the last argument of every reader
            return target(*args)
        return wrapper

    monkeypatch.setattr(BUSBRADataset, "__getitem__", spy_getitem)
    for module, attr in (
        (dataset_module, "read_image"),
        (dataset_module, "read_mask"),
        (roi_module, "read_mask"),
        (roi_module, "read_pred_mask"),
    ):
        monkeypatch.setattr(module, attr, spy_read(getattr(module, attr)))

    runs = _run(_cfg(input_type), root, metadata, tmp_path, trial=True)
    assert list(runs) == [f"cls_test_{input_type}_trial"]
    (run_dir,) = runs.values()

    test_ids = set(metadata.loc[metadata["fold5"] == FOLD, "ID"])
    assert seen
    assert not set(seen) & test_ids
    assert not (run_dir / "predictions.csv").exists()
    assert not (tmp_path / PROC / "predictions").exists()
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert run["experiment"].endswith("_trial")

    metrics = _metrics(run_dir)
    expected = TRIAL_KEYS | ({"val_auc_predmask"} if input_type == "roi" else set())
    assert set(metrics) == expected
    assert math.isfinite(metrics["best_val_auc"])
    if input_type == "roi":
        assert math.isfinite(metrics["val_auc_predmask"])


def test_threshold_uses_validation_only(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    _write_pred_masks(tmp_path / "a", root, metadata)
    _write_pred_masks(tmp_path / "b", root, metadata)
    flipped = metadata.copy()
    is_test = flipped["fold5"] == FOLD
    flipped.loc[is_test, "label"] = 1 - flipped.loc[is_test, "label"]

    runs_a = _run(_cfg("roi"), root, metadata, tmp_path / "a")
    runs_b = _run(_cfg("roi"), root, flipped, tmp_path / "b")
    for name in ("cls_test_roi", "cls_test_roi_predmask"):
        a = pd.read_csv(runs_a[name] / "predictions.csv")
        b = pd.read_csv(runs_b[name] / "predictions.csv")
        assert (a["label"] != b["label"]).all()
        np.testing.assert_array_equal(a["score"], b["score"])  # identical training
        assert a["threshold"].iloc[0] == b["threshold"].iloc[0]


def test_predmask_threshold_uses_predicted_mask_validation(fake_busbra, tmp_path, monkeypatch):
    # The predmask scenario must take its threshold from validation ROIs cut from the
    # predicted masks, not from the expert-ROI validation frame.
    root, metadata = fake_busbra
    _write_pred_masks(tmp_path, root, metadata)
    built = []  # (mask_source, IDs) of every ROIDataset
    predicted = []  # (mask_source, IDs, scores) of every _predict call
    youden_scores = []
    original_dataset = train_cls.ROIDataset
    original_predict = train_cls._predict
    original_youden = train_cls.youden_threshold

    class SpyDataset(original_dataset):
        def __init__(self, frame, *args, **kwargs):
            super().__init__(frame, *args, **kwargs)
            built.append((self.mask_source, tuple(self.metadata["ID"])))

    def spy_predict(model, loader, device, use_amp):
        frame = original_predict(model, loader, device, use_amp)
        predicted.append((loader.dataset.mask_source, tuple(loader.dataset.metadata["ID"]), frame["score"].tolist()))
        return frame

    def spy_youden(labels, scores):
        youden_scores.append(list(scores))
        return original_youden(labels, scores)

    monkeypatch.setattr(train_cls, "ROIDataset", SpyDataset)
    monkeypatch.setattr(train_cls, "_predict", spy_predict)
    monkeypatch.setattr(train_cls, "youden_threshold", spy_youden)
    _run(_cfg("roi"), root, metadata, tmp_path)

    split = _split(metadata)
    pred_source = f"pred:{SEG_EXPERIMENT}"
    val_ids, test_ids = tuple(split.validation["ID"]), tuple(split.test["ID"])
    assert (pred_source, val_ids) in built
    assert (pred_source, test_ids) in built
    pred_val_scores = [s for source, ids, s in predicted if (source, ids) == (pred_source, val_ids)]
    assert len(pred_val_scores) == 1
    assert pred_val_scores[0] in youden_scores  # one threshold was fit on exactly these scores
    assert len(youden_scores) == 2  # expert and predmask scenario


def test_predict_scores_do_not_saturate():
    # fp32 inference + float64 sigmoid: confident images must not tie at exactly 1.0 / 0.0.
    class Stub(torch.nn.Module):
        def forward(self, images):
            return torch.tensor([[17.0], [18.0], [-17.0]])

    batch = {"image": torch.zeros(3, 3, 4, 4), "ID": ["a", "b", "c"], "patient_id": [1, 2, 3], "label": [1, 1, 0]}
    frame = train_cls._predict(Stub(), [batch], "cpu", False)
    a, b, c = frame["score"]
    assert 0.0 < c < 1.0 and a < b < 1.0


def test_predict_runs_without_autocast(monkeypatch):
    calls = []
    real = torch.autocast

    def spy(*args, **kwargs):
        calls.append(kwargs)
        return real(*args, **kwargs)

    monkeypatch.setattr(train_cls.torch, "autocast", spy)

    class Stub(torch.nn.Module):
        def forward(self, images):
            return torch.zeros(1, 1)

    batch = {"image": torch.zeros(1, 3, 4, 4), "ID": ["a"], "patient_id": [1], "label": [1]}
    train_cls._predict(Stub(), [batch], "cpu", True)
    assert calls == []


def test_cuda_requested_without_cuda_raises(fake_busbra, tmp_path, monkeypatch):
    root, metadata = fake_busbra
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    with pytest.raises(RuntimeError, match="cuda"):
        run_fold(
            _cfg("full"), FOLD, root=root, metadata=metadata,
            output_root=tmp_path / "out", processed_root=tmp_path / PROC, device="cuda",
        )
    assert not (tmp_path / "out").exists()


def test_pos_weight_from_training_fold_only(fake_busbra, tmp_path, monkeypatch):
    root, metadata = fake_busbra
    calls = []
    original = train_cls.positive_weight

    def spy(labels):
        calls.append([int(y) for y in labels])
        return original(labels)

    monkeypatch.setattr("busbra.train_cls.positive_weight", spy)
    _run(_cfg("full"), root, metadata, tmp_path, trial=True)
    assert calls == [_split(metadata).train["label"].astype(int).tolist()]


@pytest.mark.parametrize(
    ("input_type", "experiment"),
    [("full", "cls_test_full"), ("roi", "cls_test_roi"), ("roi", "cls_test_roi_predmask")],
)
def test_fails_fast_if_processed_predictions_exist(fake_busbra, tmp_path, input_type, experiment):
    root, metadata = fake_busbra
    _write_pred_masks(tmp_path, root, metadata)
    target = tmp_path / PROC / "predictions" / experiment / f"fold_{FOLD}.csv"
    target.parent.mkdir(parents=True)
    target.write_text("ID\n", encoding="utf-8")
    with pytest.raises(FileExistsError, match=experiment):
        _run(_cfg(input_type), root, metadata, tmp_path)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    ("trial", "frame"),
    [(True, "validation"), (False, "validation"), (False, "test")],
)
def test_roi_fails_fast_if_pred_masks_missing(fake_busbra, tmp_path, trial, frame):
    root, metadata = fake_busbra
    _write_pred_masks(tmp_path, root, metadata)
    row = getattr(_split(metadata), frame).iloc[0]
    missing = _pred_mask_path(tmp_path, row["fold5"], row["ID"])
    missing.unlink()
    with pytest.raises(FileNotFoundError, match=re.escape(row["ID"])):
        _run(_cfg("roi"), root, metadata, tmp_path, trial=trial)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("task",), "segmentation"),
        (("eval", "tta_hflip"), True),
        (("data", "input"), "crop"),
    ],
)
def test_rejects_unsupported_config(fake_busbra, tmp_path, path, value):
    # Options the code does not implement must fail loudly, not run silently.
    root, metadata = fake_busbra
    cfg = _cfg("full")
    section = cfg
    for key in path[:-1]:
        section = section[key]
    section[path[-1]] = value
    with pytest.raises(ValueError, match=path[-1]):
        _run(cfg, root, metadata, tmp_path)
    assert not (tmp_path / "out").exists()


def test_metrics_written_last(fake_busbra, tmp_path, monkeypatch):
    # metrics.json is what aggregation reads as "fold finished": it must not exist
    # if writing the processed predictions fails.
    root, metadata = fake_busbra

    def fail(*args, **kwargs):
        raise OSError("simulated processed write failure")

    monkeypatch.setattr("busbra.train_cls.save_processed_predictions", fail)
    with pytest.raises(OSError, match="simulated"):
        _run(_cfg("full"), root, metadata, tmp_path)
    (run_dir,) = list((tmp_path / "out").iterdir())
    assert not (run_dir / "metrics.json").exists()


def test_workers_get_different_augmentation(tmp_path):
    # Two identical image+mask pairs, one per worker: without per-worker reseeding both
    # workers carry the same pickled Compose RNG state and return identical tensors.
    root = tmp_path / "w"
    (root / "Images").mkdir(parents=True)
    (root / "Masks").mkdir()
    image = np.random.default_rng(0).integers(0, 256, (48, 64), dtype=np.uint8)
    mask = np.zeros((48, 64), np.uint8)
    mask[12:36, 16:48] = 255
    rows = []
    for i in range(2):
        image_id = f"bus_{i:04d}-s"
        Image.fromarray(image).save(root / "Images" / f"{image_id}.png")
        Image.fromarray(mask).save(root / "Masks" / f"mask_{i:04d}-s.png")
        rows.append({"ID": image_id, "patient_id": i, "label": i, "fold5": 1})
    cfg = {"data": {"image_size": 64}, "roi": {"margin": 0.2, "train_jitter": 0.1}}
    dataset = ROIDataset(
        pd.DataFrame(rows), root, transform=build_roi_transforms(cfg, train=True, seed=0), channels=3
    )
    loader = make_loader(dataset, batch_size=1, shuffle=False, drop_last=False, num_workers=2, seed=0)
    first, second = (batch["image"][0] for batch in loader)
    assert not torch.equal(first, second)


def test_configs_differ_only_in_experiment_and_input():
    def load(name):
        return yaml.safe_load((PROJECT_ROOT / "configs" / name).read_text(encoding="utf-8"))

    full, roi, seg = load("cls_r50_full.yaml"), load("cls_r50_roi.yaml"), load("seg_unet.yaml")
    assert (full["experiment"], full["data"]["input"]) == ("cls_r50_full", "full")
    assert (roi["experiment"], roi["data"]["input"]) == ("cls_r50_roi", "roi")
    for cfg in (full, roi):
        cfg.pop("experiment")
        cfg["data"].pop("input")
    assert full == roi
    assert full["task"] == "classification"
    assert full["augment"] == seg["augment"]  # no vertical flip (CLAUDE.md rule 6)


@pytest.mark.parametrize(("method", "error", "match"), [("gauss", ValueError, "Unknown"), ("clahe", FileNotFoundError, "preprocess_images.py")])
def test_cls_unknown_preprocessing_and_missing_cache_fail_early(fake_busbra, tmp_path, method, error, match):
    root, metadata = fake_busbra
    cfg = _cfg("full")
    cfg["data"]["preprocessing"] = method
    with pytest.raises(error, match=match):
        _run(cfg, root, metadata, tmp_path)
    assert not (tmp_path / "out").exists()


def test_roi_run_with_cache_writes_both_runs(fake_busbra, tmp_path, write_cache, monkeypatch):
    from collections import Counter

    root, metadata = fake_busbra
    _write_pred_masks(tmp_path, root, metadata)
    write_cache(root, metadata, "clahe", tmp_path / PROC)
    calls = Counter()
    original = dataset_module.read_preprocessed

    def spy(method, image_id, processed_root=None):
        assert method == "clahe"
        calls[image_id] += 1
        return original(method, image_id, processed_root)

    monkeypatch.setattr(dataset_module, "read_preprocessed", spy)
    cfg = _cfg("roi")
    cfg["data"]["preprocessing"] = "clahe"
    runs = _run(cfg, root, metadata, tmp_path)

    assert set(runs) == {cfg["experiment"], cfg["experiment"] + "_predmask"}
    split = _split(metadata)
    # Expert and predicted-mask scenarios read the same test images once each (num_workers=0).
    assert all(calls[image_id] == 2 for image_id in split.test["ID"])
    assert all(calls[image_id] >= 2 for image_id in split.validation["ID"])
