import hashlib
import json
from datetime import datetime

import numpy as np
import pytest

from busbra.data.meta import read_image
from busbra.preprocessing import apply
from busbra.preprocessing.cache import (
    method_params,
    preprocessed_dir,
    provenance_path,
    read_preprocessed,
)
from busbra.preprocessing.filters import default_params
from scripts import preprocess_images as script

METHOD = "srad+clahe"


@pytest.fixture
def patched(fake_busbra, tmp_path, monkeypatch):
    root, metadata = fake_busbra
    monkeypatch.setattr(script, "load_metadata", lambda _root=None: metadata)
    monkeypatch.setattr(script, "_git_state", lambda: ("abc123", True))
    return root, metadata, tmp_path / "processed"


def _run(root, out, method=METHOD):
    return script.main(["--method", method, "--root", str(root), "--output-root", str(out)])


def _digest(folder):
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(folder.rglob("*.png"))}


def test_cached_images_equal_apply_output(patched):
    root, metadata, out = patched
    assert _run(root, out) == 0

    for image_id in metadata["ID"]:
        raw = read_image(root, image_id)
        cached = read_preprocessed(METHOD, image_id, out)
        assert cached.dtype == np.uint8 and cached.shape == raw.shape
        np.testing.assert_array_equal(cached, apply(raw, METHOD))
    assert len(list(preprocessed_dir(METHOD, out).iterdir())) == len(metadata)


def test_provenance_record(patched):
    root, metadata, out = patched
    _run(root, out)

    record = json.loads(provenance_path(METHOD, out).read_text(encoding="utf-8"))

    assert record["method"] == METHOD
    assert record["params"] == {"srad": default_params("srad"), "clahe": default_params("clahe")}
    assert record["n_images"] == len(metadata)
    assert (record["git_commit"], record["git_dirty"]) == ("abc123", True)
    assert set(record["versions"]) == {"numpy", "opencv", "pillow"}
    datetime.fromisoformat(record["created_at"])


def test_second_run_refuses_and_keeps_files(patched):
    root, _, out = patched
    _run(root, out)
    before = _digest(out)

    with pytest.raises(FileExistsError):
        _run(root, out)
    assert _digest(out) == before


def test_raw_data_is_not_modified(patched):
    root, _, out = patched
    before = _digest(root)

    _run(root, out)

    assert _digest(root) == before


def test_interrupted_run_leaves_no_complete_looking_folder(patched, monkeypatch):
    root, _, out = patched
    calls = []

    def failing_apply(image, method):
        calls.append(method)
        if len(calls) == 3:
            raise RuntimeError("interrupted")
        return apply(image, method)

    monkeypatch.setattr(script, "apply", failing_apply)
    with pytest.raises(RuntimeError):
        _run(root, out)

    assert not preprocessed_dir(METHOD, out).exists()
    assert not provenance_path(METHOD, out).exists()
    with pytest.raises(FileExistsError, match="partial"):
        _run(root, out)


def test_method_names_are_validated(tmp_path):
    assert method_params("median") == {"median": default_params("median")}
    with pytest.raises(ValueError, match="Unknown"):
        preprocessed_dir("gauss", tmp_path)
    with pytest.raises(ValueError, match="raw image"):
        preprocessed_dir("none", tmp_path)
    with pytest.raises(FileNotFoundError, match="preprocess_images.py"):
        read_preprocessed("median", "bus_0000-s", tmp_path)
