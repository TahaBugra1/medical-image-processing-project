"""Read the exact Parquet bytes used for a classical experiment."""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from io import BytesIO
from pathlib import Path

import pandas as pd

from busbra.eda import compute_lesion_stats
from busbra.paths import PROJECT_ROOT


@dataclass(frozen=True)
class FeatureSource:
    feature_set: str
    feature_path: str
    feature_sha256: str

    def run_config(self) -> dict[str, str]:
        return asdict(self)


def load_classical_features(
    configured_path: str, explicit_path: Path | None, root: Path, metadata: pd.DataFrame
) -> tuple[pd.DataFrame, FeatureSource]:
    path = (explicit_path if explicit_path is not None else PROJECT_ROOT / configured_path).resolve()
    if explicit_path is None and path.name == "lesion_stats.parquet" and not path.exists():
        compute_lesion_stats(root, metadata, cache=path)
    contents = path.read_bytes()
    name = {"lesion_stats": "eda", "handcrafted_expert": "expert",
            "handcrafted_expert_rua": "expert_rua"}.get(path.stem, path.stem)
    name = re.sub(r"[^a-z0-9_-]+", "_", name.lower()).strip("_-")
    if not name:
        raise ValueError(f"Cannot derive a feature set name from {path.name!r}.")
    source = FeatureSource(
        name,
        (path.relative_to(PROJECT_ROOT) if path.is_relative_to(PROJECT_ROOT) else path).as_posix(),
        hashlib.sha256(contents).hexdigest(),
    )
    return pd.read_parquet(BytesIO(contents)), source
