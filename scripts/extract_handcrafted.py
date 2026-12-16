"""Build the expert-mask feature table for classical BUS-BRA experiments.

The table gets a ``<name>.json`` provenance sidecar (parameters, git commit, library
versions, file hash). The feature dictionary in ``reports/tables`` describes the
canonical table (``data/processed/features/handcrafted_expert.parquet``) only, so
other output roots or names write ``<name>_dictionary.csv`` next to their table.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import scipy
import skimage

from busbra.data.artifacts import save_feature_table, write_feature_provenance
from busbra.data.meta import load_metadata, read_image, read_mask
from busbra.experiment import _git_state
from busbra.features.dictionary import feature_dictionary
from busbra.features.handcrafted import default_params, extract_handcrafted
from busbra.paths import PROCESSED_DIR, TABLES_DIR, data_root

DEFAULT_NAME = "handcrafted_expert"
REPORT_DICTIONARY = "handcrafted_feature_dictionary.csv"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    parser.add_argument("--output-root", type=Path, help=f"Default: {PROCESSED_DIR}.")
    parser.add_argument("--name", help=f"Default: {DEFAULT_NAME}.")
    args = parser.parse_args(argv)
    output_root = args.output_root or PROCESSED_DIR
    name = args.name or DEFAULT_NAME
    canonical = Path(output_root).resolve() == Path(PROCESSED_DIR).resolve() and name == DEFAULT_NAME
    planned = Path(output_root) / "features" / f"{name}.parquet"
    for existing in (planned, planned.with_suffix(".json")):
        if existing.exists():  # fail before the slow extraction, and never pair a new table with an old sidecar
            raise FileExistsError(f"Refusing to overwrite {existing}; delete the table and its .json together.")
    root = args.root or data_root()
    params = default_params()
    commit, dirty = _git_state()

    rows = []
    for image_id in load_metadata(root)["ID"]:
        try:
            features = extract_handcrafted(read_image(root, image_id), read_mask(root, image_id), params)
        except ValueError as error:
            raise ValueError(f"Cannot extract features for {image_id}: {error}") from error
        rows.append({"ID": image_id, **features})
    table = pd.DataFrame(rows)
    path = save_feature_table(table, name=name, root=output_root)
    write_feature_provenance(
        path,
        {
            "mask_source": "expert",
            "params": params,
            "git_commit": commit,
            "git_dirty": dirty,
            "versions": {
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "scikit-image": skimage.__version__,
                "opencv": cv2.__version__,
            },
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
    )
    print(f"Wrote {len(table)} images and {len(table.columns) - 1} features to {path}")

    dictionary_path = TABLES_DIR / REPORT_DICTIONARY if canonical else path.with_name(f"{name}_dictionary.csv")
    dictionary_path.parent.mkdir(parents=True, exist_ok=True)
    feature_dictionary(list(table.columns[1:])).to_csv(dictionary_path, index=False)
    print(f"Wrote feature dictionary to {dictionary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
