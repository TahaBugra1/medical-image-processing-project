import numpy as np
import pandas as pd
import pytest
from PIL import Image

from busbra.data.artifacts import (
    save_feature_table,
    save_prediction_masks,
    save_processed_predictions,
)


def test_save_prediction_masks_writes_thresholded_pngs(tmp_path):
    output_dir = save_prediction_masks(
        {
            "bus_0001-l": np.array([[0.1, 0.9], [0.5, 0.2]], dtype=np.float32),
            "bus_0002-s": np.zeros((2, 2), dtype=np.float32),
        },
        experiment="unet-r34",
        fold=3,
        root=tmp_path,
    )

    mask = np.asarray(Image.open(output_dir / "bus_0001-l.png"))
    assert mask.dtype == np.uint8
    assert mask.tolist() == [[0, 255], [255, 0]]
    assert sorted(path.name for path in output_dir.glob("*.png")) == [
        "bus_0001-l.png",
        "bus_0002-s.png",
    ]


def test_save_feature_table_writes_parquet_without_index(tmp_path):
    features = pd.DataFrame(
        [{"ID": "bus_0001-l", "area": 12}, {"ID": "bus_0002-s", "area": 20}]
    )
    path = save_feature_table(features, name="expert-mask", root=tmp_path)
    restored = pd.read_parquet(path)
    assert restored.equals(features)


def test_save_processed_predictions_writes_csv(tmp_path):
    predictions = pd.DataFrame(
        [{"ID": "bus_0001-l", "label": 1, "score": 0.8}]
    )
    path = save_processed_predictions(
        predictions,
        experiment="cnn-baseline",
        fold=1,
        root=tmp_path,
    )
    restored = pd.read_csv(path)
    assert restored.to_dict("records") == [
        {"ID": "bus_0001-l", "label": 1, "score": 0.8}
    ]


def test_artifact_writers_reject_duplicate_ids_and_overwrites(tmp_path):
    duplicates = pd.DataFrame(
        [{"ID": "bus_0001-l", "area": 2}, {"ID": "bus_0001-l", "area": 3}]
    )
    with pytest.raises(ValueError, match="unique"):
        save_feature_table(duplicates, name="duplicate", root=tmp_path)

    masks = {"bus_0001-l": np.ones((2, 2), dtype=np.uint8)}
    save_prediction_masks(masks, experiment="unet", fold=1, root=tmp_path)
    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        save_prediction_masks(masks, experiment="unet", fold=1, root=tmp_path)


@pytest.mark.parametrize("bad_component", ["../escape", r"..\\escape", ""])
def test_artifact_writers_reject_unsafe_names(tmp_path, bad_component):
    with pytest.raises(ValueError, match="only letters"):
        save_prediction_masks(
            {"bus_0001-l": np.ones((2, 2), dtype=np.uint8)},
            experiment=bad_component,
            fold=1,
            root=tmp_path,
        )
