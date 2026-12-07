from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import pytest
import torch
from PIL import Image

from busbra.data.dataset import BUSBRADataset
from busbra.data.splits import make_fold_split


def _metadata(patient_count=100):
    rows = []
    for patient_id in range(patient_count):
        label = patient_id % 2
        fold = patient_id % 5 + 1
        for view in ("l", "r") if patient_id % 3 == 0 else ("s",):
            rows.append(
                {
                    "ID": f"bus_{patient_id:04d}-{view}",
                    "patient_id": patient_id,
                    "label": label,
                    "fold5": fold,
                }
            )
    return pd.DataFrame(rows)


def test_make_fold_split_keeps_patients_disjoint_and_test_fold_fixed():
    metadata = _metadata()
    split = make_fold_split(metadata, fold=2, seed=7)

    train_patients = set(split.train["patient_id"])
    validation_patients = set(split.validation["patient_id"])
    test_patients = set(split.test["patient_id"])
    assert not train_patients & validation_patients
    assert not train_patients & test_patients
    assert not validation_patients & test_patients
    assert set(split.test["fold5"]) == {2}
    assert len(split.train) + len(split.validation) + len(split.test) == len(metadata)
    assert split.validation["patient_id"].nunique() / 80 == pytest.approx(1 / 7, abs=0.02)


def test_make_fold_split_is_reproducible():
    metadata = _metadata()
    first = make_fold_split(metadata, fold=1, seed=13)
    second = make_fold_split(metadata, fold=1, seed=13)
    assert first.train["ID"].tolist() == second.train["ID"].tolist()
    assert first.validation["ID"].tolist() == second.validation["ID"].tolist()


@pytest.mark.parametrize(
    "column, value, message",
    [
        ("fold5", 2, "exactly one fold5"),
        ("label", 1, "exactly one label"),
    ],
)
def test_make_fold_split_rejects_patient_inconsistent_metadata(column, value, message):
    metadata = _metadata(30)
    patient_rows = metadata.index[metadata["patient_id"] == 0]
    metadata.loc[patient_rows[0], column] = value
    with pytest.raises(ValueError, match=message):
        make_fold_split(metadata, fold=1)


def test_dataset_loads_grayscale_image_mask_and_patient_label(tmp_path: Path):
    (tmp_path / "Images").mkdir()
    (tmp_path / "Masks").mkdir()
    image = np.arange(20, dtype=np.uint8).reshape(4, 5)
    mask = np.zeros((4, 5), dtype=np.uint8)
    mask[1:3, 2:4] = 1
    Image.fromarray(image).save(tmp_path / "Images" / "bus_0001-l.png")
    Image.fromarray(mask * 255).save(tmp_path / "Masks" / "mask_0001-l.png")
    metadata = pd.DataFrame(
        [{"ID": "bus_0001-l", "patient_id": 1001, "label": 1}]
    )

    item = BUSBRADataset(metadata, root=tmp_path, channels=3)[0]
    assert item["image"].shape == (3, 4, 5)
    assert item["image"].dtype == torch.float32
    assert item["image"].min() == 0
    assert item["image"].max() == pytest.approx(19 / 255)
    assert item["mask"].shape == (1, 4, 5)
    assert item["mask"].sum() == 4
    assert item["label"].item() == 1
    assert item["patient_id"] == 1001
    assert item["ID"] == "bus_0001-l"


def test_dataset_applies_paired_transform_and_can_skip_masks(tmp_path: Path):
    (tmp_path / "Images").mkdir()
    image = np.full((3, 4), 128, dtype=np.uint8)
    Image.fromarray(image).save(tmp_path / "Images" / "bus_0002-s.png")
    metadata = pd.DataFrame(
        [{"ID": "bus_0002-s", "patient_id": 1002, "label": 0}]
    )
    calls = []

    def transform(**items):
        calls.append(set(items))
        image = items["image"].astype(np.float32) / 255
        image.setflags(write=False)
        return {"image": image}

    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        item = BUSBRADataset(metadata, root=tmp_path, load_mask=False, transform=transform)[0]
    assert calls == [{"image"}]
    assert "mask" not in item
    assert item["image"].shape == (1, 3, 4)
    assert item["image"].mean().item() == pytest.approx(128 / 255)
