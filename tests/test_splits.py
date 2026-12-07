"""Leakage guards for the official BUS-BRA folds (skipped if data is absent)."""

import pytest

from busbra.data.meta import load_metadata
from busbra.paths import data_root

pytestmark = pytest.mark.skipif(not (data_root() / "bus_data.csv").exists(), reason="BUS-BRA not available")


@pytest.fixture(scope="module")
def meta():
    return load_metadata()


@pytest.mark.parametrize("col,k", [("fold5", 5), ("fold10", 10)])
def test_folds_are_patient_level(meta, col, k):
    assert (meta.groupby("patient_id")[col].nunique() == 1).all()
    assert sorted(meta[col].unique()) == list(range(1, k + 1))


def test_every_image_tested_exactly_once(meta):
    assert meta["ID"].is_unique
    assert meta["fold5"].notna().all() and meta["fold10"].notna().all()


def test_one_label_per_patient(meta):
    assert (meta.groupby("patient_id")["label"].nunique() == 1).all()


def test_dataset_size(meta):
    assert len(meta) == 1875
    assert meta["patient_id"].nunique() == 1064
    assert meta["label"].value_counts().to_dict() == {0: 1268, 1: 607}


def test_unsafe_official_valid_columns_dropped(meta):
    # official valid_k inner split is NOT patient-level -> must never be used
    assert not any(c.startswith("valid_") for c in meta.columns)
