from pathlib import Path

import yaml

CONFIGS = Path(__file__).resolve().parents[1] / "configs"


def _load(name):
    return yaml.safe_load((CONFIGS / name).read_text(encoding="utf-8"))


def test_handcrafted_selection_config_matches_cnn_except_features():
    handcrafted, cnn = _load("feature_selection_handcrafted.yaml"), _load("feature_selection_cnn.yaml")
    assert handcrafted["features"] == "data/processed/features/handcrafted_expert.parquet"
    assert {k: v for k, v in handcrafted.items() if k != "features"} == {k: v for k, v in cnn.items() if k != "features"}
