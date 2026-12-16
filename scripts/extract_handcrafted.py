"""Build the expert-mask feature table for classical BUS-BRA experiments."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from busbra.data.artifacts import save_feature_table
from busbra.data.meta import load_metadata, read_image, read_mask
from busbra.features.dictionary import feature_dictionary
from busbra.features.handcrafted import extract_handcrafted
from busbra.paths import PROCESSED_DIR, TABLES_DIR, data_root


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    parser.add_argument("--output-root", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--name", default="handcrafted_expert")
    args = parser.parse_args()
    root = args.root or data_root()
    image_ids = load_metadata(root)["ID"]
    rows = []
    for image_id in image_ids:
        try:
            features = extract_handcrafted(read_image(root, image_id), read_mask(root, image_id))
        except ValueError as error:
            raise ValueError(f"Cannot extract features for {image_id}: {error}") from error
        rows.append({"ID": image_id, **features})
    table = pd.DataFrame(rows)
    path = save_feature_table(table, name=args.name, root=args.output_root)
    print(f"Wrote {len(table)} images and {len(table.columns) - 1} features to {path}")
    dictionary_path = TABLES_DIR / "handcrafted_feature_dictionary.csv"
    feature_dictionary(list(table.columns[1:])).to_csv(dictionary_path, index=False)
    print(f"Wrote feature dictionary to {dictionary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
