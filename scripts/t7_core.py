"""T7 first deliverable: device / BI-RADS tables and the pre-registered statistical tests.

Usage:
    python scripts/t7_core.py [--out reports/tables/t7_analysis]

Reads existing out-of-fold test predictions only (no training, no inference).
Tests are patient level (images of one patient averaged; a patient sits in one fold):
AUC by DeLong within each fold, folds combined with equal weights; Dice by paired
Wilcoxon over all patients; decisions by exact McNemar at image level (supporting
only). T6 comparisons keep T6's pre-registered rule (raw p < 0.05, no correction);
the others are Holm-corrected within their family. Nothing existing is overwritten.
Design: docs/superpowers/specs/2026-12-20-t7-analiz-design.md
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from busbra.analysis import load_fold_selected, load_runs, pair, percentile_within_fold
from busbra.data.meta import load_metadata
from busbra.experiment import OUTPUTS_DIR
from busbra.paths import TABLES_DIR
from busbra.statistical_tests import (
    aggregate_patient_scores,
    holm,
    mcnemar_test,
    paired_wilcoxon,
    stratified_delong,
)
from busbra.subgroup_analysis import subgroup_metrics

# (family, id, metric, method A, method B, rule) — fixed before any p-value was seen.
COMPARISONS = [
    ("segmentation", "S1", "dice", "seg_unet_r34", "seg_deeplabv3plus_r34", "holm"),
    ("segmentation", "S2a", "dice", "seg_ensemble", "seg_unet_r34", "holm"),
    ("segmentation", "S2b", "dice", "seg_ensemble", "seg_deeplabv3plus_r34", "holm"),
    ("segmentation", "S3a", "dice", "seg_unet_r34_cos60_clahe", "seg_unet_r34_cos60", "t6_raw_p"),
    ("segmentation", "S3b", "dice", "seg_unet_r34_cos60_sradclahe", "seg_unet_r34_cos60", "t6_raw_p"),
    ("classification", "C1a", "auc", "cls_r50_roi_clahe", "cls_r50_roi", "t6_raw_p"),
    ("classification", "C1b", "auc", "cls_r50_roi_sradclahe", "cls_r50_roi", "t6_raw_p"),
    ("classification", "C1c", "auc", "cls_r50_roi_clahe_predmask", "cls_r50_roi_predmask", "t6_raw_p"),
    ("classification", "C1d", "auc", "cls_r50_roi_sradclahe_predmask", "cls_r50_roi_predmask", "t6_raw_p"),
    ("classification", "C2", "auc", "cls_r50_roi", "cls_r50_full", "holm"),
    ("classification", "C3", "auc", "cls_r50_roi", "cls_r50_roi_predmask", "holm"),
    ("classification", "C4", "auc", "t5_hc_expert", "t5_cnn_expert", "holm"),
    ("classification", "C5", "auc", "t5_hc_expert", "cls_r50_roi", "holm"),
]
MCNEMAR = [("M2", "cls_r50_roi", "cls_r50_full"), ("M3", "cls_r50_roi", "cls_r50_roi_predmask"),
           ("M5", "t5_hc_expert", "cls_r50_roi")]
DEVICE_MODELS = {
    "tam otomatik (ROI, DeepLabV3+ maskesi)": "cls_r50_roi_predmask",
    "ROI, uzman maskesi": "cls_r50_roi",
    "tüm görüntü": "cls_r50_full",
}
# T5 fold-selected configurations: outputs subfolder and fold_selection.csv under the tables root.
SELECTED = {
    "t5_hc_expert": ("t5_hc_expert", "handcrafted_expert/fold_selection.csv"),
    "t5_cnn_expert": ("t5_cnn_expert", "cnn_r50in1k_expert/fold_selection.csv"),
}
OUTPUT_FILES = ("stat_tests.csv", "device_metrics.csv", "birads_metrics.csv", "seg_device.csv")
INTERVAL_NOTE = "Wilson %95 aralıkları görüntü düzeyinde; aynı hastanın görüntüleri bağımsız olmadığı için biraz dar"
AUC_NOTE = "AUC, skorlar her foldun içinde yüzdelik sıraya çevrilerek (betimsel)"


def _verdict(p: float, difference: float, rule: str) -> str:
    if p < 0.05:
        return f"fark var ({'A > B' if difference > 0 else 'A < B'})"
    return "bu düzende fark gösterilemedi" if rule == "t6_raw_p" else "fark gösterilemedi"


def _patients(paired: pd.DataFrame, columns: tuple[str, str]) -> pd.DataFrame:
    patients = aggregate_patient_scores(paired, score_columns=columns)
    fold_of = paired.groupby("patient_id")["fold"].agg(["first", "nunique"])
    if (fold_of["nunique"] > 1).any():
        raise ValueError("A patient appears in more than one fold.")
    return patients.assign(fold=patients["patient_id"].map(fold_of["first"]))


def _auc_row(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    patients = _patients(pair(a, b, ["score"]), ("score_a", "score_b"))
    result = stratified_delong(patients, "score_a", "score_b")
    return {"level": "hasta", "value_a": result.auc_a, "value_b": result.auc_b,
            "difference": result.auc_difference, "p_value": result.p_value}


def _dice_row(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    patients = _patients(pair(a, b, ["dice"]), ("dice_a", "dice_b"))
    # Wilcoxon wrapper needs a labelled (non-range) index; patient IDs as strings.
    patients.index = pd.Index("patient_" + patients["patient_id"].astype(str), name="patient")
    means = patients.groupby("fold")[["dice_a", "dice_b"]].mean().mean()
    return {"level": "hasta", "value_a": means["dice_a"], "value_b": means["dice_b"],
            "difference": means["dice_a"] - means["dice_b"],
            "p_value": paired_wilcoxon(patients["dice_a"], patients["dice_b"])}


def _mcnemar_row(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    paired = pair(a, b, ["prediction"])
    acc_a = float((paired["prediction_a"] == paired["label"]).mean())
    acc_b = float((paired["prediction_b"] == paired["label"]).mean())
    return {"level": "görüntü", "value_a": acc_a, "value_b": acc_b, "difference": acc_a - acc_b,
            "p_value": mcnemar_test(paired["label"], paired["prediction_a"], paired["prediction_b"])}


def run_core(
    outputs: Path,
    tables_root: Path,
    out_dir: Path,
    metadata: pd.DataFrame,
    *,
    comparisons=COMPARISONS,
    mcnemar=MCNEMAR,
    device_models=DEVICE_MODELS,
    seg_device: str = "seg_ensemble",
    selected=SELECTED,
) -> dict[str, pd.DataFrame]:
    out_dir = Path(out_dir)
    existing = [out_dir / name for name in OUTPUT_FILES if (out_dir / name).exists()]
    if existing:
        raise FileExistsError(f"Refusing to overwrite: {', '.join(map(str, existing))}")

    cache: dict[str, pd.DataFrame] = {}

    def load(name: str) -> pd.DataFrame:
        if name not in cache:
            if name in selected:
                subdir, selection = selected[name]
                cache[name] = load_fold_selected(
                    Path(outputs) / subdir, pd.read_csv(Path(tables_root) / selection), metadata
                )
            else:
                cache[name] = load_runs(outputs, name, metadata)
        return cache[name]

    rows = []
    for family, cid, metric, a, b, rule in comparisons:
        compute = _auc_row if metric == "auc" else _dice_row
        rows.append({"family": family, "id": cid, "comparison": f"{a} ↔ {b}", "metric": metric,
                     "rule": rule, **compute(load(a), load(b))})
    for cid, a, b in mcnemar:
        rows.append({"family": "mcnemar", "id": cid, "comparison": f"{a} ↔ {b}", "metric": "accuracy",
                     "rule": "holm", **_mcnemar_row(load(a), load(b))})
    stats = pd.DataFrame(rows)
    stats["p_holm"] = np.nan
    for _, index in stats.groupby(["family", "rule"]).groups.items():
        stats.loc[index, "p_holm"] = holm(stats.loc[index, "p_value"])
    stats["verdict"] = [
        _verdict(r.p_value if r.rule == "t6_raw_p" else r.p_holm, r.difference, r.rule) for r in stats.itertuples()
    ]
    stats = stats[["family", "id", "comparison", "metric", "level", "value_a", "value_b", "difference",
                   "p_value", "p_holm", "rule", "verdict"]]

    group_tables = {}
    for group in ("Device", "BIRADS"):
        parts = []
        for label, experiment in device_models.items():
            frame = load(experiment)
            ranked = frame.assign(score=percentile_within_fold(frame))
            table = subgroup_metrics(ranked[["ID", "patient_id", "label", "score", "prediction"]], metadata,
                                     group_column=group)
            parts.append(table.assign(model=label, note=f"{INTERVAL_NOTE}; {AUC_NOTE}"))
        group_tables[group] = pd.concat(parts, ignore_index=True)

    seg = load(seg_device)
    seg_table = (
        seg.groupby("Device")
        .agg(n_images=("ID", "size"), n_patients=("patient_id", "nunique"), dice_mean=("dice", "mean"),
             dice_std=("dice", "std"), dice_below_0_5=("dice", lambda d: float((d < 0.5).mean())))
        .reset_index()
        .assign(experiment=seg_device)
    )

    result = {"stat_tests": stats, "device_metrics": group_tables["Device"],
              "birads_metrics": group_tables["BIRADS"], "seg_device": seg_table}
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in result.items():
        table.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8-sig")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--tables-root", type=Path, default=TABLES_DIR)
    parser.add_argument("--out", type=Path, default=TABLES_DIR / "t7_analysis")
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    args = parser.parse_args(argv)
    result = run_core(args.outputs, args.tables_root, args.out, load_metadata(args.root))
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(result["stat_tests"][["id", "value_a", "value_b", "difference", "p_value", "p_holm", "verdict"]]
              .round(4).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
