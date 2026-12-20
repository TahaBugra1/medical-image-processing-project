"""Write subgroup metrics for one model's combined or per-fold prediction CSVs."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from busbra.data.meta import load_metadata
from busbra.subgroup_analysis import subgroup_metrics


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, nargs="+", required=True)
    parser.add_argument("--group", choices=("Device", "BIRADS"), default="Device")
    parser.add_argument("--data-root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve() in {path.resolve() for path in args.predictions}:
        parser.error("The output path must differ from every input predictions path.")

    predictions = pd.concat([pd.read_csv(path) for path in args.predictions], ignore_index=True)
    metadata = load_metadata(args.data_root)
    result = subgroup_metrics(predictions, metadata, group_column=args.group)
    if set(predictions["ID"]) != set(metadata["ID"]):
        raise ValueError("Provide one prediction per dataset image across the five test folds.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)
    print(f"Wrote {len(result)} {args.group} groups to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
