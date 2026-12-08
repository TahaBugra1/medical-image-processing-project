import math

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from scripts.seg_overlays import read_pred_mask, select_extremes


def test_select_extremes_orders_by_dice():
    predictions = pd.DataFrame(
        {"ID": ["a", "b", "c", "d", "e"], "dice": [0.9, 0.1, 0.5, math.nan, 0.95]}
    )
    best, worst = select_extremes(predictions, 2)
    assert best == ["e", "a"]
    assert worst == ["b", "c"]


def test_read_pred_mask_handles_non_ascii_path(tmp_path):
    # The project lives under "Masaüstü": OpenCV's imread cannot open such paths on Windows.
    folder = tmp_path / "Masaüstü"
    folder.mkdir()
    mask = np.zeros((20, 30), np.uint8)
    mask[5:10, 5:15] = 255
    Image.fromarray(mask).save(folder / "bus_0001-l.png")
    out = read_pred_mask(folder / "bus_0001-l.png")
    assert out.dtype == np.uint8
    assert out.shape == (20, 30)
    assert set(np.unique(out)) == {0, 1}
    assert out.sum() == 50


def test_read_pred_mask_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_pred_mask(tmp_path / "missing.png")
