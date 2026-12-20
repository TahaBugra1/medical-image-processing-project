import pandas as pd
import pytest

from scripts.t7_error_analysis import FIGURE_NAME, make_error_figure, select_errors, select_worst_segmentations


def test_worst_segmentations_one_image_per_patient():
    frame = pd.DataFrame({
        "ID": ["a-l", "a-r", "b", "c", "d"], "patient_id": [1, 1, 2, 3, 4],
        "dice": [0.10, 0.05, 0.30, 0.90, 0.20],
    })
    assert select_worst_segmentations(frame, 3) == ["a-r", "d", "b"]


def test_errors_ranked_within_fold_not_by_raw_score():
    # fold 2 scores are on a much smaller scale; ranking must use the within-fold position
    frame = pd.DataFrame({
        "ID": list("abcdefgh"), "patient_id": range(8), "fold": [1, 1, 1, 1, 2, 2, 2, 2],
        "label": [1, 1, 0, 0, 1, 1, 0, 0],
        "score": [0.5, 0.9, 0.6, 0.95, 0.001, 0.004, 0.003, 0.0005],
        "prediction": [0, 1, 0, 1, 0, 1, 1, 0],
    })
    missed, false_alarms = select_errors(frame, 2)
    assert missed == ["a", "e"]  # a is lowest in fold 1, e second in fold 2; raw score would put e first
    assert false_alarms == ["d", "g"]


def test_refuses_existing_output(tmp_path):
    (tmp_path / f"{FIGURE_NAME}.png").write_text("x", encoding="utf-8")
    with pytest.raises(FileExistsError):
        make_error_figure(tmp_path / "outputs", tmp_path / "processed", tmp_path, pd.DataFrame(), tmp_path)
