import numpy as np
import pandas as pd
import pytest

from scripts.t7_figures import FIGURE_NAMES, make_figures


@pytest.fixture
def setup(tmp_path):
    rng = np.random.default_rng(1)
    metadata = pd.DataFrame([
        {"ID": f"bus_{i:04d}-s", "patient_id": i // 2, "label": (i // 2) % 2, "fold5": (i // 2) % 5 + 1,
         "Device": "GE" if i < 60 else "Toshiba", "BIRADS": 2 + (i // 2) % 4}
        for i in range(80)
    ])
    outputs = tmp_path / "outputs"
    for name in ("a", "b"):
        for fold in range(1, 6):
            part = metadata[metadata["fold5"] == fold]
            run = outputs / f"20261220T00000{fold}Z_{name}_f{fold}"
            run.mkdir(parents=True)
            (run / "metrics.json").write_text("{}", encoding="utf-8")
            score = part["label"] + rng.normal(0, 0.8, len(part))
            pd.DataFrame({"ID": part["ID"], "fold": fold, "label": part["label"], "score": score,
                          "prediction": (score > 0.5).astype(int)}).to_csv(run / "predictions.csv", index=False)
    device = pd.DataFrame([
        {"Device": d, "n_images": n, "model": m, "sensitivity": 0.8, "sensitivity_ci_low": 0.7,
         "sensitivity_ci_high": 0.9, "specificity": 0.85, "specificity_ci_low": 0.75, "specificity_ci_high": 0.92}
        for d, n in (("GE", 60), ("Toshiba", 20)) for m in ("model a", "model b")
    ])
    t6 = pd.DataFrame([
        {"task": task, "arm": arm, "metric": metric, "mean": 0.9 - 0.01 * i, "std": 0.01}
        for task, metric in (("seg", "dice"), ("cls uzman", "auc"), ("cls tahmin", "auc"))
        for i, arm in enumerate(("ham", "clahe", "srad+clahe"))
    ])
    kwargs = dict(roc_models={"model a": "a", "model b": "b"}, cm_models={"model a": "a"}, selected={})
    return outputs, t6, device, tmp_path / "figures", metadata, kwargs


def test_figures_written_and_not_overwritten(setup):
    outputs, t6, device, figures, metadata, kwargs = setup
    written = make_figures(outputs, t6, device, figures, metadata, **kwargs)
    expected = {figures / f"{name}.{ext}" for name in FIGURE_NAMES for ext in ("png", "pdf")}
    assert set(written) == expected
    assert all(path.stat().st_size > 1000 for path in expected)
    before = {path: path.stat().st_mtime_ns for path in expected}
    with pytest.raises(FileExistsError):
        make_figures(outputs, t6, device, figures, metadata, **kwargs)
    assert {path: path.stat().st_mtime_ns for path in expected} == before
