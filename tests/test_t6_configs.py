"""T6 preprocessing arms must equal their raw-arm config except for the name and the filter."""

from pathlib import Path

import pytest
import yaml

CONFIGS = Path(__file__).resolve().parents[1] / "configs"


def _load(name: str) -> dict:
    return yaml.safe_load((CONFIGS / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("arm", "raw", "experiment", "preprocessing"),
    [
        ("seg_unet_cos60_clahe.yaml", "seg_unet_cos60.yaml", "seg_unet_r34_cos60_clahe", "clahe"),
        ("seg_unet_cos60_sradclahe.yaml", "seg_unet_cos60.yaml", "seg_unet_r34_cos60_sradclahe", "srad+clahe"),
        ("cls_r50_roi_clahe.yaml", "cls_r50_roi.yaml", "cls_r50_roi_clahe", "clahe"),
        ("cls_r50_roi_sradclahe.yaml", "cls_r50_roi.yaml", "cls_r50_roi_sradclahe", "srad+clahe"),
    ],
)
def test_t6_configs_differ_only_in_experiment_and_preprocessing(arm, raw, experiment, preprocessing):
    arm_cfg, raw_cfg = _load(arm), _load(raw)
    assert arm_cfg.pop("experiment") == experiment
    assert arm_cfg["data"].pop("preprocessing") == preprocessing
    raw_cfg.pop("experiment")
    assert raw_cfg["data"].pop("preprocessing") == "none"
    assert arm_cfg == raw_cfg
