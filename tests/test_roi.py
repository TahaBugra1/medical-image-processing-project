import copy
import pickle
from pathlib import Path

import albumentations as A
import numpy as np
import pytest
import torch
from PIL import Image

from busbra.data.roi import (
    CropToMaskROI,
    ROIDataset,
    build_roi_transforms,
    count_empty_masks,
    read_pred_mask,
    roi_box,
)
from busbra.train import reseed_transform

M4 = (0.2, 0.2, 0.2, 0.2)


def _mask(shape, ys, xs):
    mask = np.zeros(shape, np.uint8)
    mask[ys, xs] = 1
    return mask


def _write_pred(processed: Path, fold: int, image_id: str, mask01: np.ndarray, experiment="segx"):
    folder = processed / "pred_masks" / experiment / f"fold_{fold}"
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mask01.astype(np.uint8) * 255).save(folder / f"{image_id}.png")


def test_roi_box_margin():
    assert roi_box(_mask((100, 100), slice(40, 60), slice(30, 50)), M4) == (36, 26, 64, 54)


def test_roi_box_clips_to_image():
    mask = _mask((100, 100), slice(0, 10), slice(90, 100))
    assert roi_box(mask, (0.5, 0.5, 0.5, 0.5)) == (0, 85, 15, 100)


def test_roi_box_single_pixel_mask():
    mask = _mask((20, 20), slice(5, 6), slice(7, 8))
    assert roi_box(mask, M4) == (4, 6, 7, 9)


def test_roi_box_multiple_components():
    mask = _mask((100, 100), slice(10, 20), slice(10, 20))
    mask[70:80, 60:90] = 1
    assert roi_box(mask, (0, 0, 0, 0)) == (10, 10, 80, 90)


def test_roi_box_empty_mask_is_none():
    assert roi_box(np.zeros((10, 10), np.uint8), M4) is None


def test_crop_empty_mask_keeps_whole_image():
    image = np.arange(30 * 40, dtype=np.uint8).reshape(30, 40)
    out = A.Compose([CropToMaskROI(margin=0.2)])(image=image, mask=np.zeros((30, 40), np.uint8))
    assert np.array_equal(out["image"], image)
    assert out["mask"].shape == (30, 40)


def _crop_shape(transform, image, mask):
    return transform(image=image, mask=mask)["image"].shape


def test_crop_without_jitter_is_deterministic():
    image = np.zeros((100, 100), np.uint8)
    mask = _mask((100, 100), slice(40, 60), slice(30, 50))
    shapes = {
        _crop_shape(A.Compose([CropToMaskROI(0.2, 0.0)], seed=s), image, mask) for s in range(5)
    }
    assert shapes == {(28, 28)}


def test_jitter_changes_box_with_seed():
    image = np.zeros((100, 100), np.uint8)
    mask = _mask((100, 100), slice(40, 60), slice(30, 50))
    t = A.Compose([CropToMaskROI(0.2, 0.15)], seed=1)
    first = [_crop_shape(t, image, mask) for _ in range(8)]
    t.set_random_seed(1)
    again = [_crop_shape(t, image, mask) for _ in range(8)]
    t.set_random_seed(2)
    other = [_crop_shape(t, image, mask) for _ in range(8)]
    assert first == again
    assert first != other
    assert len(set(first)) > 1


def test_crop_applies_same_box_to_image_and_mask():
    image = np.zeros((100, 100), np.uint8)
    mask = _mask((100, 100), slice(40, 60), slice(30, 50))
    out = A.Compose([CropToMaskROI(0.2, 0.1)], seed=3)(image=image, mask=mask)
    assert out["image"].shape == out["mask"].shape
    assert out["mask"].sum() == 400


def test_pred_mask_read_from_non_ascii_path(tmp_path):
    processed = tmp_path / "Masaüstü" / "processed"
    mask = _mask((12, 9), slice(2, 5), slice(3, 6))
    _write_pred(processed, 3, "bus_x", mask)
    out = read_pred_mask(processed, "segx", 3, "bus_x")
    assert out.dtype == np.uint8
    assert np.array_equal(out, mask)


def test_pred_mask_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="fold_3"):
        read_pred_mask(tmp_path, "segx", 3, "nope")


def _cfg(**roi):
    return {
        "data": {"image_size": 64},
        "roi": {"margin": 0.2, "train_jitter": roi.get("train_jitter", 0.0)},
        "augment": {"hflip_p": 0, "affine_p": 0, "brightness_contrast_p": 0, "noise_p": 0},
    }


def test_roi_dataset_pred_source_uses_own_fold(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    processed = tmp_path / "Masaüstü" / "processed"
    # patient 1 -> fold 2 (64x40 image); patient 0 -> fold 1 (48x64 image)
    _write_pred(processed, 2, "bus_0001-s", _mask((64, 40), slice(10, 20), slice(5, 15)))
    _write_pred(processed, 1, "bus_0001-s", _mask((64, 40), slice(10, 40), slice(5, 35)))
    _write_pred(processed, 1, "bus_0000-s", _mask((48, 64), slice(0, 12), slice(0, 24)))
    subset = metadata[metadata["ID"].isin(["bus_0001-s", "bus_0000-s"])]
    ds = ROIDataset(
        subset,
        root,
        mask_source="pred:segx",
        processed_root=processed,
        transform=A.Compose([CropToMaskROI(0.0)]),
    )
    by_id = {ds[i]["ID"]: ds[i] for i in range(len(ds))}
    assert by_id["bus_0001-s"]["image"].shape == (1, 10, 10)
    assert by_id["bus_0000-s"]["image"].shape == (1, 12, 24)


def test_roi_dataset_pred_source_requires_fold5(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    with pytest.raises(ValueError, match="fold5"):
        ROIDataset(
            metadata.drop(columns=["fold5"]), root, mask_source="pred:segx", processed_root=tmp_path
        )


def test_roi_dataset_rejects_unknown_mask_source(fake_busbra):
    root, metadata = fake_busbra
    with pytest.raises(ValueError, match="mask_source"):
        ROIDataset(metadata, root, mask_source="oracle")


def test_roi_dataset_pickles_and_reseeds_jitter(fake_busbra):
    root, metadata = fake_busbra
    transform = build_roi_transforms(_cfg(train_jitter=0.1), train=True, seed=0)
    ds = ROIDataset(metadata, root, transform=transform, channels=3)
    clone = pickle.loads(pickle.dumps(ds))
    first, second, same = (copy.deepcopy(clone) for _ in range(3))
    reseed_transform(first, 1)
    reseed_transform(second, 2)
    reseed_transform(same, 1)
    a = [first[0]["image"] for _ in range(5)]
    b = [second[0]["image"] for _ in range(5)]
    c = [same[0]["image"] for _ in range(5)]
    assert any(not torch.equal(x, y) for x, y in zip(a, b))
    assert all(torch.equal(x, y) for x, y in zip(a, c))


def test_build_roi_transforms_eval_has_no_jitter():
    t = build_roi_transforms(_cfg(train_jitter=0.3), train=False, seed=0)
    assert t.transforms[0].jitter == 0.0


def test_count_empty_masks(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    processed = tmp_path / "Masaüstü" / "processed"
    subset = metadata.head(4)
    for _, row in subset.iterrows():
        shape = (48, 64) if row["patient_id"] % 2 == 0 else (64, 40)
        empty = row["patient_id"] in (1, 2)
        mask = np.zeros(shape, np.uint8) if empty else _mask(shape, slice(1, 5), slice(1, 5))
        _write_pred(processed, int(row["fold5"]), row["ID"], mask)
    assert count_empty_masks(subset, "expert", root, None) == 0
    assert count_empty_masks(subset, "pred:segx", root, processed) == 2
