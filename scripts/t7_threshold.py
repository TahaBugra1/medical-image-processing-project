"""T7 threshold analysis: fixed 0.5 vs the validation-chosen (Youden) threshold, per test fold.

Usage:
    python scripts/t7_threshold.py [--experiment cls_r50_full] [--out reports/tables/t7_analysis/threshold_analysis.csv]

Uses the existing test predictions only; the validation threshold is the one each run stored
(chosen on validation, never on test). Refuses to overwrite an existing output.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from busbra.analysis import load_runs
from busbra.data.meta import load_metadata
from busbra.experiment import OUTPUTS_DIR
from busbra.paths import TABLES_DIR

METRICS = ("sensitivity", "specificity", "balanced_accuracy")


def _rates(label: pd.Series, predicted: pd.Series) -> dict:
    sensitivity = float((predicted[label == 1] == 1).mean())
    specificity = float((predicted[label == 0] == 0).mean())
    return {"sensitivity": sensitivity, "specificity": specificity,
            "balanced_accuracy": (sensitivity + specificity) / 2}


def threshold_analysis(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for fold, group in frame.groupby("fold", sort=True):
        if group["threshold"].nunique() != 1:
            raise ValueError(f"Fold {fold} has more than one stored threshold.")
        for rule, threshold in (("sabit 0.5", 0.5), ("validation Youden", float(group["threshold"].iloc[0]))):
            predicted = (group["score"] >= threshold).astype(int)
            rows.append({"fold": fold, "rule": rule, "threshold": threshold, **_rates(group["label"], predicted)})
    table = pd.DataFrame(rows)
    summary = table.groupby("rule", sort=False)[list(METRICS)].agg(["mean", "std"])
    for rule, values in summary.iterrows():
        rows.append({"fold": "ortalama", "rule": rule, "threshold": float("nan"),
                     **{m: values[(m, "mean")] for m in METRICS},
                     **{f"{m}_std": values[(m, "std")] for m in METRICS}})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--experiment", default="cls_r50_full")
    parser.add_argument("--out", type=Path, default=TABLES_DIR / "t7_analysis" / "threshold_analysis.csv")
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    args = parser.parse_args(argv)
    if args.out.exists():
        raise FileExistsError(f"Refusing to overwrite: {args.out}")
    metadata = load_metadata(args.root)
    table = threshold_analysis(load_runs(args.outputs, args.experiment, metadata))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out, index=False, encoding="utf-8-sig")
    print(table.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
