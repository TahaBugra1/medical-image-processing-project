import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import torch
import yaml
from PIL import Image

from busbra.classical.runner import feature_columns
from busbra.data.meta import read_mask
from busbra.features.cnn import (
    build_feature_extractor,
    configure_exact_inference,
    extract_cnn_features,
    write_feature_provenance,
)
from scripts import extract_cnn_features as script

CONFIGS = Path(__file__).resolve().parents[1] / "configs"
CFG = {"seed": 42, "data": {"image_size": 64}, "roi": {"margin": 0.2, "train_jitter": 0.0}}
MODEL_CFG = {"name": "resnet18", "pretrained": False}


def _write_pred(processed: Path, fold: int, image_id: str, mask01: np.ndarray, experiment="segx"):
    folder = processed / "pred_masks" / experiment / f"fold_{fold}"
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mask01.astype(np.uint8) * 255).save(folder / f"{image_id}.png")


def _model():
    torch.manual_seed(0)
    return build_feature_extractor(MODEL_CFG)


def test_extract_returns_one_float32_row_per_image(fake_busbra):
    root, metadata = fake_busbra
    table = extract_cnn_features(metadata, root, CFG, mask_source="expert", model=_model())
    assert len(table) == 40
    assert list(table.columns) == ["ID", *[f"f{i}" for i in range(512)]]
    assert (table.drop(columns="ID").dtypes == np.float32).all()
    assert table["ID"].tolist() == metadata["ID"].tolist()
    assert not {"label", "fold5", "patient_id"} & set(table.columns)


def test_extract_is_repeatable_and_batch_size_invariant(fake_busbra):
    root, metadata = fake_busbra
    model = _model()
    run = lambda bs: extract_cnn_features(  # noqa: E731
        metadata, root, CFG, mask_source="expert", model=model, batch_size=bs
    ).drop(columns="ID").to_numpy()
    first, second = run(40), run(40)
    np.testing.assert_array_equal(first, second)
    np.testing.assert_allclose(run(7), first, rtol=1e-5, atol=1e-6)


def test_extract_rejects_unwired_preprocessing(fake_busbra):
    root, metadata = fake_busbra
    cfg = {**CFG, "data": {**CFG["data"], "preprocessing": "clahe"}}
    with pytest.raises(ValueError, match="preprocessing"):
        extract_cnn_features(metadata, root, cfg, mask_source="expert", model=_model())


def test_pred_source_crops_with_predicted_mask(fake_busbra, tmp_path):
    root, metadata = fake_busbra
    processed = tmp_path / "Masaüstü" / "processed"
    subset = metadata[metadata["ID"].isin(["bus_0000-s", "bus_0001-s"])]
    _write_pred(processed, 1, "bus_0000-s", read_mask(root, "bus_0000-s"))
    small = np.zeros((64, 40), np.uint8)
    small[:8, :8] = 1
    _write_pred(processed, 2, "bus_0001-s", small)
    model = _model()
    expert = extract_cnn_features(subset, root, CFG, mask_source="expert", model=model)
    pred = extract_cnn_features(
        subset, root, CFG, mask_source="pred:segx", model=model, processed_root=processed
    )
    cols = [f"f{i}" for i in range(512)]
    np.testing.assert_allclose(pred.loc[0, cols].to_numpy(float), expert.loc[0, cols].to_numpy(float))
    assert not np.allclose(pred.loc[1, cols].to_numpy(float), expert.loc[1, cols].to_numpy(float))


def test_configure_exact_inference_disables_tf32(monkeypatch):
    # cuBLASModule has no real class attribute, so replace the whole object instead.
    monkeypatch.setattr(torch.backends.cuda, "matmul", SimpleNamespace(allow_tf32=True))
    for flag in ("allow_tf32", "deterministic", "benchmark"):
        monkeypatch.setattr(torch.backends.cudnn, flag, getattr(torch.backends.cudnn, flag))
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.benchmark = True
    result = configure_exact_inference(42)
    assert torch.backends.cudnn.allow_tf32 is False
    assert torch.backends.cuda.matmul.allow_tf32 is False
    assert torch.backends.cudnn.deterministic is True
    assert torch.backends.cudnn.benchmark is False
    assert result == {
        "cudnn_allow_tf32": False,
        "matmul_allow_tf32": False,
        "cudnn_deterministic": True,
        "cudnn_benchmark": False,
    }


def test_write_feature_provenance_hash_and_shape(tmp_path):
    path = tmp_path / "t.parquet"
    pd.DataFrame({"ID": ["a", "b", "c"], "f0": [1.0, 2.0, 3.0], "f1": [4.0, 5.0, 6.0]}).to_parquet(
        path, index=False
    )
    sidecar = write_feature_provenance(path, {"seed": 42, "mask_source": "expert"})
    assert sidecar == path.with_suffix(".json")
    info = json.loads(sidecar.read_text(encoding="utf-8"))
    assert info["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert info["n_rows"] == 3
    assert info["n_features"] == 2
    assert info["table"] == "t.parquet"
    assert info["seed"] == 42 and info["mask_source"] == "expert"
    with pytest.raises(FileExistsError):
        write_feature_provenance(path, {})


def test_cnn_config_matches_t4_roi_eval():
    load = lambda name: yaml.safe_load((CONFIGS / name).read_text(encoding="utf-8"))  # noqa: E731
    cnn, t4 = load("cnn_features_r50.yaml"), load("cls_r50_roi.yaml")
    assert cnn["data"]["image_size"] == t4["data"]["image_size"]
    assert cnn["data"]["preprocessing"] == t4["data"]["preprocessing"]
    assert cnn["roi"]["margin"] == t4["roi"]["margin"]
    assert cnn["model"]["name"] == t4["model"]["name"]
    assert cnn["tables"] == [
        {"name": "cnn_r50in1k_expert", "mask_source": "expert"},
        {
            "name": "cnn_r50in1k_pred_seg_deeplabv3plus_r34",
            "mask_source": "pred:seg_deeplabv3plus_r34",
        },
    ]


def _script_config(tmp_path: Path) -> Path:
    cfg = {
        "seed": 42,
        "data": {"image_size": 64, "preprocessing": "none"},
        "roi": {"margin": 0.2, "train_jitter": 0.0},
        "model": {"name": "resnet18", "pretrained": False},
        "extract": {"device": "cpu", "batch_size": 16, "num_workers": 0},
        "tables": [
            {"name": "t_expert", "mask_source": "expert"},
            {"name": "t_pred", "mask_source": "pred:segx"},
        ],
    }
    path = tmp_path / "cfg.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    return path


def test_extract_script_requires_cuda_when_requested(fake_busbra, tmp_path, monkeypatch):
    root, metadata = fake_busbra
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    monkeypatch.setattr(script, "load_metadata", lambda _root=None: metadata)
    out = tmp_path / "out"
    argv = ["--config", str(_script_config(tmp_path)), "--root", str(root),
            "--output-root", str(out), "--device", "cuda"]
    with pytest.raises(RuntimeError, match="cuda"):
        script.main(argv)
    assert not list(out.glob("features/*"))


def test_extract_script_writes_tables_and_sidecars(fake_busbra, tmp_path, monkeypatch):
    root, metadata = fake_busbra
    monkeypatch.setattr(script, "load_metadata", lambda _root=None: metadata)
    out = tmp_path / "Masaüstü" / "processed"
    for _, row in metadata.iterrows():
        _write_pred(out, int(row["fold5"]), row["ID"], read_mask(root, row["ID"]))
    argv = ["--config", str(_script_config(tmp_path)), "--root", str(root),
            "--output-root", str(out), "--device", "cpu"]
    assert script.main(argv) == 0
    features = out / "features"
    assert sorted(p.name for p in features.glob("*.parquet")) == ["t_expert.parquet", "t_pred.parquet"]
    for name, source in [("t_expert", "expert"), ("t_pred", "pred:segx")]:
        info = json.loads((features / f"{name}.json").read_text(encoding="utf-8"))
        assert info["empty_masks"] == 0
        assert info["mask_source"] == source
        assert info["inference"]["cudnn_allow_tf32"] is False
        assert info["gpu"] is None
    with pytest.raises(FileExistsError):
        script.main(argv)


def test_classical_runner_uses_every_cnn_column():
    names = [f"f{i}" for i in range(2048)]
    frame = pd.DataFrame({"ID": ["a", "b"], **{n: [0.0, 1.0] for n in names}})
    assert feature_columns(frame) == names
