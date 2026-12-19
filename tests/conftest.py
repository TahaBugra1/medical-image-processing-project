from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import pytest
from PIL import Image


@pytest.fixture
def fake_busbra(tmp_path: Path):
    """40 patients, one image each, two image shapes; bright ellipse = lesion."""
    root = tmp_path / "busbra"
    (root / "Images").mkdir(parents=True)
    (root / "Masks").mkdir()
    rng = np.random.default_rng(0)
    rows = []
    for patient_id in range(40):
        h, w = (48, 64) if patient_id % 2 == 0 else (64, 40)
        mask = np.zeros((h, w), np.uint8)
        cv2.ellipse(mask, (w // 2, h // 2), (w // 4, h // 5), 0, 0, 360, 1, -1)
        image = rng.integers(0, 80, (h, w), dtype=np.uint8)
        image[mask == 1] = 200
        image_id = f"bus_{patient_id:04d}-s"
        Image.fromarray(image).save(root / "Images" / f"{image_id}.png")
        Image.fromarray(mask * 255).save(root / "Masks" / f"mask_{patient_id:04d}-s.png")
        rows.append(
            {"ID": image_id, "patient_id": patient_id, "label": patient_id % 2, "fold5": patient_id % 5 + 1}
        )
    return root, pd.DataFrame(rows)


@pytest.fixture
def write_cache():
    """Write the filtered image of every metadata row where ``read_preprocessed`` looks for it."""
    from busbra.data.meta import read_image
    from busbra.preprocessing import apply
    from busbra.preprocessing.cache import preprocessed_dir

    def _write(root: Path, metadata: pd.DataFrame, method: str, processed_root: Path) -> Path:
        folder = preprocessed_dir(method, processed_root)
        folder.mkdir(parents=True, exist_ok=True)
        for image_id in metadata["ID"]:
            Image.fromarray(apply(read_image(root, image_id), method)).save(folder / f"{image_id}.png")
        return folder

    return _write
