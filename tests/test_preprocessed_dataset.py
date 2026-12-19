import numpy as np
import pytest
import torch

from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import read_image, read_mask
from busbra.data.roi import ROIDataset
from busbra.preprocessing import apply
from busbra.preprocessing.cache import require_preprocessed


def _expected(array: np.ndarray) -> torch.Tensor:
    return torch.from_numpy(array.astype(np.float32) / 255.0).unsqueeze(0)


def test_none_reads_raw_image(fake_busbra):
    root, metadata = fake_busbra
    dataset = BUSBRADataset(metadata, root, preprocessing="none")
    image_id = metadata["ID"].iloc[0]
    assert torch.equal(dataset[0]["image"], _expected(read_image(root, image_id)))


@pytest.mark.parametrize("method", ["clahe", "srad+clahe"])
def test_method_reads_cached_image(fake_busbra, tmp_path, write_cache, method):
    root, metadata = fake_busbra
    proc = tmp_path / "proc"
    write_cache(root, metadata, method, proc)
    dataset = BUSBRADataset(metadata, root, preprocessing=method, processed_root=proc)
    raw = read_image(root, metadata["ID"].iloc[0])
    image = dataset[0]["image"]
    assert torch.equal(image, _expected(apply(raw, method)))
    assert not torch.equal(image, _expected(raw))


def test_mask_stays_raw_and_aligned(fake_busbra, tmp_path, write_cache):
    root, metadata = fake_busbra
    proc = tmp_path / "proc"
    write_cache(root, metadata, "clahe", proc)
    item = BUSBRADataset(metadata, root, preprocessing="clahe", processed_root=proc)[1]
    raw_mask = read_mask(root, metadata["ID"].iloc[1])
    assert torch.equal(item["mask"][0], torch.from_numpy(raw_mask.astype(np.float32)))
    assert item["mask"].shape[-2:] == item["image"].shape[-2:]


def test_missing_cached_image_raises(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    dataset = BUSBRADataset(metadata, root, preprocessing="clahe", processed_root=tmp_path / "proc")
    with pytest.raises(FileNotFoundError, match="preprocess_images.py"):
        dataset[0]


def test_unknown_method_rejected_at_construction(fake_busbra):
    root, metadata = fake_busbra
    with pytest.raises(ValueError, match="Unknown"):
        BUSBRADataset(metadata, root, preprocessing="gauss")


@pytest.mark.parametrize("mask_source", ["expert", "pred:segx"])
def test_roi_dataset_reads_filtered_image(fake_busbra, tmp_path, write_cache, mask_source):
    root, metadata = fake_busbra
    proc = tmp_path / "proc"
    write_cache(root, metadata, "clahe", proc)
    row = metadata.iloc[0]
    if mask_source.startswith("pred:"):
        from PIL import Image

        folder = proc / "pred_masks" / "segx" / f"fold_{int(row['fold5'])}"
        folder.mkdir(parents=True)
        Image.fromarray(read_mask(root, row["ID"]) * 255).save(folder / f"{row['ID']}.png")
    dataset = ROIDataset(
        metadata.iloc[[0]], root, mask_source=mask_source, processed_root=proc, preprocessing="clahe"
    )
    item = dataset[0]
    assert torch.equal(item["image"], _expected(apply(read_image(root, row["ID"]), "clahe")))
    assert dataset.processed_root == proc


def test_require_preprocessed(fake_busbra, tmp_path, write_cache):
    root, metadata = fake_busbra
    proc = tmp_path / "proc"
    assert require_preprocessed("none", proc) is None
    with pytest.raises(ValueError, match="Unknown"):
        require_preprocessed("gauss", proc)
    with pytest.raises(FileNotFoundError, match="preprocess_images.py"):
        require_preprocessed("clahe", proc)
    write_cache(root, metadata, "clahe", proc)
    assert require_preprocessed("clahe", proc) is None
