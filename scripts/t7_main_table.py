"""T7 main table: one row per stage and method, test mean ± std and 95% CI over the 5 folds.

Usage:
    python scripts/t7_main_table.py [--out reports/tables/t7_analysis/main_table.csv]

Feature-selection and classifier rows: each method's representative is chosen per fold by that
fold's own validation AUC (select_per_fold restricted to the method / classifier); the mean
validation score over folds is never used, since one fold's validation patients are other folds'
test patients. Numbers come from existing records only: training aggregates for single models,
the seg_ensemble run for the proposed segmentation, T6 summary for preprocessing.
The literature column applies rule A (official 5 folds only): d = ours − theirs, s = our fold std.
Design: docs/superpowers/specs/2026-12-20-t7-analiz-design.md
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

import pandas as pd
import yaml

import json

from busbra.analysis import find_runs
from busbra.classical.fold_selection import load_selection_runs, select_per_fold, summarize_selection
from busbra.experiment import OUTPUTS_DIR, aggregate_fold_metrics
from busbra.paths import TABLES_DIR

CLS_METRICS = ("auc", "sensitivity", "specificity", "balanced_accuracy", "f1")
SEG_METRICS = ("dice", "iou", "hd95")
# Rule A comparisons from reports/makale/literaturle_fark.md (official 5 folds only).
LIT_A3 = [("[A3] ResNet-50 tüm görüntü", 0.865)]
LIT_A1 = [("[A1] ResNet50", 0.920), ("[A1] ResNet18", 0.931)]
LIT_A2_ALL = [("[A2] U-Net", 0.9007), ("[A2] DeepLabV3+", 0.8990), ("[A2] U-Net++", 0.9030),
              ("[A2] CMT-BUSNet", 0.9037), ("[A2] nnU-Net v2", 0.9108)]
# (feature set label, outputs subfolder, feature_set name in run configs, selection config)
FEATURE_SETS = [
    ("el yapımı", "t5_hc_expert", "expert", "configs/feature_selection_handcrafted.yaml"),
    ("CNN özniteliği", "t5_cnn_expert", "cnn_r50in1k_expert", "configs/feature_selection_cnn.yaml"),
]
COLUMNS = ["stage", "method", "detail", "metric", "mean", "std", "ci95_low", "ci95_high", "n_folds",
           "value", "literature", "source"]


def rule_a(mean: float, std: float, literature: float) -> str:
    d = mean - literature
    if d >= std:
        verdict = "daha yüksek"
    elif d <= -std:
        verdict = "daha düşük"
    else:
        verdict = "aynı seviye"
    return f"{verdict} (d = {d:+.4f}, s = {std:.4f})"


def run_summary(outputs: Path, experiment: str) -> pd.DataFrame:
    """Fold aggregate of a five-fold experiment's training records (``metrics.json``)."""
    runs = find_runs(outputs, experiment)
    return aggregate_fold_metrics(
        [json.loads((run / "metrics.json").read_text(encoding="utf-8")) for _, run in sorted(runs.items())]
    )


def _counts_for(method: str, counts: Sequence) -> list:
    if method == "none":
        return ["all"]
    return list(counts) if method == "lasso" else [c for c in counts if c != "all"]


def representatives(
    runs: pd.DataFrame, *, by: str, methods: Sequence[str], counts: Sequence, models: Sequence[str]
) -> dict[str, pd.DataFrame]:
    """Per value of ``by`` ("selection_method" or "classifier"): the runs chosen per fold by own validation."""
    if by == "selection_method":
        return {
            method: select_per_fold(runs[runs["selection_method"] == method], methods=[method],
                                    counts=_counts_for(method, counts), models=models)
            for method in [*methods, "none"]
        }
    if by == "classifier":
        return {
            model: select_per_fold(runs[runs["classifier"] == model], methods=methods, counts=counts,
                                   models=[model])
            for model in models
        }
    raise ValueError(f"Unknown grouping: {by}")


def _rows(summary: pd.DataFrame, metrics: Sequence[str], *, stage: str, method: str, detail: str,
          source: str, literature: Sequence[tuple[str, float]] = ()) -> list[dict]:
    rows = []
    indexed = summary.set_index("metric")
    for metric in metrics:
        r = indexed.loc[metric]
        lit = ""
        if literature and metric in ("auc", "dice"):
            lit = "; ".join(f"{name} {value}: {rule_a(r['mean'], r['std'], value)}" for name, value in literature)
        decimals = 2 if metric == "hd95" else 4
        rows.append({
            "stage": stage, "method": method, "detail": detail, "metric": metric,
            "mean": r["mean"], "std": r["std"], "ci95_low": r["ci95_low"], "ci95_high": r["ci95_high"],
            "n_folds": int(r["n_folds"]),
            "value": f"{r['mean']:.{decimals}f} ± {r['std']:.{decimals}f} "
                     f"({r['ci95_low']:.{decimals}f}–{r['ci95_high']:.{decimals}f})",
            "literature": lit, "source": source,
        })
    return rows


def _selected_detail(selected: pd.DataFrame) -> str:
    return "fold başına: " + ", ".join(
        f"f{r.fold} {r.selection_method}/k{r.feature_count}/{r.classifier}" for r in selected.itertuples()
    )


def run_main_table(outputs: Path, tables_root: Path, out_path: Path, root: Path = Path(".")) -> pd.DataFrame:
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(f"Refusing to overwrite: {out_path}")
    tables_root = Path(tables_root)
    aggregated = pd.read_csv(tables_root / "aggregated_metrics.csv")

    def training(experiment: str) -> pd.DataFrame:
        return aggregated[aggregated["experiment"] == experiment]

    def fold_summary(name: str) -> pd.DataFrame:
        return pd.read_csv(tables_root / name / "fold_selection_summary.csv")

    rows: list[dict] = []

    t6 = pd.read_csv(tables_root / "t6_preprocessing" / "t6_summary.csv")
    for (task, arm), group in t6.groupby(["task", "arm"], sort=False):
        metrics = [m for m in ("dice", "auc", "sensitivity", "specificity") if m in set(group["metric"])]
        rows += _rows(group, metrics, stage="ön işlem", method=arm, detail=task,
                      source="t6_preprocessing/t6_summary.csv")

    rows += _rows(fold_summary("handcrafted_expert"), CLS_METRICS, stage="öznitelik çıkarma",
                  method="el yapımı (uzman maskesi)", detail="T5 fold başına seçilmiş yapılandırma",
                  source="handcrafted_expert/fold_selection_summary.csv", literature=LIT_A1)
    rows += _rows(fold_summary("cnn_r50in1k_expert"), CLS_METRICS, stage="öznitelik çıkarma",
                  method="CNN özniteliği (uzman maskesi)", detail="T5 fold başına seçilmiş yapılandırma",
                  source="cnn_r50in1k_expert/fold_selection_summary.csv")
    rows += _rows(training("cls_r50_roi"), CLS_METRICS, stage="öznitelik çıkarma",
                  method="uçtan uca CNN, ROI (uzman maskesi)", detail="ResNet-50",
                  source="aggregated_metrics.csv: cls_r50_roi", literature=LIT_A1)
    rows += _rows(training("cls_r50_full"), CLS_METRICS, stage="öznitelik çıkarma",
                  method="uçtan uca CNN, tüm görüntü", detail="ResNet-50",
                  source="aggregated_metrics.csv: cls_r50_full", literature=LIT_A3)

    for label, subdir, feature_set, config_path in FEATURE_SETS:
        config = yaml.safe_load((Path(root) / config_path).read_text(encoding="utf-8"))
        runs = load_selection_runs(Path(outputs) / subdir, feature_set)
        grid = dict(methods=config["methods"], counts=config["feature_counts"], models=config["models"])
        for stage, by in (("öznitelik seçimi", "selection_method"), ("sınıflandırıcı", "classifier")):
            for name, selected in representatives(runs, by=by, **grid).items():
                rows += _rows(summarize_selection(selected), CLS_METRICS, stage=stage,
                              method=f"{name} ({label})", detail=_selected_detail(selected),
                              source=f"outputs/{subdir}, fold içi validation seçimi")

    for name, experiment, lit in (("U-Net (ResNet-34)", "seg_unet_r34", LIT_A2_ALL[:1]),
                                  ("DeepLabV3+ (ResNet-34)", "seg_deeplabv3plus_r34", LIT_A2_ALL[1:2])):
        rows += _rows(run_summary(outputs, f"{experiment}_cos60"), SEG_METRICS, stage="segmentasyon", method=name,
                      detail="tek model, ana sonuç (60 epoch, önceden sabit)",
                      source=f"outputs: {experiment}_cos60 metrics.json", literature=lit)
        rows += _rows(training(experiment), SEG_METRICS, stage="segmentasyon", method=name,
                      detail="tek model, ilk eğitim (T3: 100 epoch, erken durdurma)",
                      source=f"aggregated_metrics.csv: {experiment}", literature=lit)
    ensemble = pd.read_csv(tables_root / "seg_ensemble" / "summary.csv")
    ensemble = ensemble[(ensemble["split"] == "test") & (ensemble["method"] == "ensemble")].iloc[0]
    ensemble_summary = pd.DataFrame([
        {"metric": m, "mean": ensemble[f"{m}_mean"], "std": ensemble[f"{m}_std"],
         "ci95_low": ensemble[f"{m}_ci_low"], "ci95_high": ensemble[f"{m}_ci_high"],
         "n_folds": ensemble["n_folds"]}
        for m in SEG_METRICS
    ])
    rows += _rows(ensemble_summary, SEG_METRICS, stage="segmentasyon", method="önerilen segmentasyon",
                  detail="4 model ortalaması + yatay çevirmeli TTA", source="seg_ensemble/summary.csv",
                  literature=LIT_A2_ALL)

    rows += _rows(training("cls_r50_roi_predmask"), CLS_METRICS, stage="tam otomatik hat",
                  method="ROI CNN, DeepLabV3+ maskesi", detail="ResNet-50; testte elle maske yok",
                  source="aggregated_metrics.csv: cls_r50_roi_predmask", literature=LIT_A3)
    rows += _rows(fold_summary("handcrafted_pred_seg_deeplabv3plus_r34"), CLS_METRICS, stage="tam otomatik hat",
                  method="el yapımı, DeepLabV3+ maskesi", detail="uzman maskesindeki fold seçimi uygulandı",
                  source="handcrafted_pred_seg_deeplabv3plus_r34/fold_selection_summary.csv")
    rows += _rows(fold_summary("cnn_r50in1k_pred_seg_deeplabv3plus_r34"), CLS_METRICS, stage="tam otomatik hat",
                  method="CNN özniteliği, DeepLabV3+ maskesi", detail="uzman maskesindeki fold seçimi uygulandı",
                  source="cnn_r50in1k_pred_seg_deeplabv3plus_r34/fold_selection_summary.csv")

    table = pd.DataFrame(rows, columns=COLUMNS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, index=False, encoding="utf-8-sig")
    return table


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--tables-root", type=Path, default=TABLES_DIR)
    parser.add_argument("--out", type=Path, default=TABLES_DIR / "t7_analysis" / "main_table.csv")
    args = parser.parse_args(argv)
    table = run_main_table(args.outputs, args.tables_root, args.out)
    print(f"{len(table)} rows -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
