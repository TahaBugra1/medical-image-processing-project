"""T7 figures: ROC, confusion matrix, T6 preprocessing comparison, per-device sensitivity/specificity.

Usage:
    python scripts/t7_figures.py [--out reports/figures]

Reads existing test predictions and T7/T6 tables only. Writes PNG (dpi 200) and PDF for each
figure; refuses to run if any target file already exists. Colours: the dataviz skill's validated
light-mode categorical slots in fixed order, sequential blue ramp for the confusion matrix.
Design: docs/superpowers/specs/2026-12-20-t7-analiz-design.md
"""

from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve  # noqa: E402

from busbra.analysis import load_fold_selected, load_runs  # noqa: E402
from busbra.data.meta import load_metadata  # noqa: E402
from busbra.experiment import OUTPUTS_DIR  # noqa: E402
from busbra.paths import FIGURES_DIR, TABLES_DIR  # noqa: E402

FIGURE_NAMES = ("t7_roc", "t7_confusion_matrix", "t7_t6_preprocessing", "t7_device")
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # categorical slots 1-4, fixed order
BLUES = ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
TEXT, TEXT_2, GRID, FOLD_LINE = "#191919", "#666666", "#e6e6e6", "#c4c4c4"
ROC_MODELS = {
    "Tüm görüntü (ResNet-50)": "cls_r50_full",
    "ROI, uzman maskesi (ResNet-50)": "cls_r50_roi",
    "Tam otomatik: ROI, DeepLabV3+ maskesi": "cls_r50_roi_predmask",
    "El yapımı öznitelik (uzman maskesi)": "t5_hc_expert",
}
CM_MODELS = {
    "ROI, uzman maskesi": "cls_r50_roi",
    "Tam otomatik: ROI, DeepLabV3+ maskesi": "cls_r50_roi_predmask",
}
SELECTED = {"t5_hc_expert": ("t5_hc_expert", "handcrafted_expert/fold_selection.csv")}
FPR_GRID = np.linspace(0.0, 1.0, 201)

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT, "text.color": TEXT,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "legend.frameon": False,
})


def _save(fig, out_dir: Path, name: str) -> list[Path]:
    paths = [out_dir / f"{name}.png", out_dir / f"{name}.pdf"]
    fig.savefig(paths[0], dpi=200, bbox_inches="tight")
    fig.savefig(paths[1], bbox_inches="tight")
    plt.close(fig)
    return paths


def _roc(frames: dict[str, pd.DataFrame]):
    n = len(frames)
    cols = 2 if n > 1 else 1
    rows = -(-n // cols)
    fig, axes = plt.subplots(rows, cols, figsize=(3.4 * cols, 3.4 * rows), squeeze=False)
    for ax in axes.flat[n:]:
        ax.set_visible(False)
    for i, (ax, (label, frame)) in enumerate(zip(axes.flat, frames.items())):
        tprs, aucs = [], []
        for _, fold in frame.groupby("fold"):
            fpr, tpr, _ = roc_curve(fold["label"], fold["score"])
            ax.plot(fpr, tpr, color=FOLD_LINE, linewidth=0.8)
            interp = np.interp(FPR_GRID, fpr, tpr)
            interp[0] = 0.0
            tprs.append(interp)
            aucs.append(roc_auc_score(fold["label"], fold["score"]))
        mean, std = np.mean(tprs, axis=0), np.std(tprs, axis=0, ddof=1)
        color = SLOTS[i % len(SLOTS)]
        ax.fill_between(FPR_GRID, np.clip(mean - std, 0, 1), np.clip(mean + std, 0, 1), color=color,
                        alpha=0.18, linewidth=0)
        ax.plot(FPR_GRID, mean, color=color, linewidth=2)
        ax.plot([0, 1], [0, 1], color=GRID, linewidth=0.8)
        ax.set_title("\n".join(textwrap.wrap(label, 34)), fontsize=9, loc="left")
        ax.text(0.97, 0.05, f"AUC {np.mean(aucs):.3f} ± {np.std(aucs, ddof=1):.3f}", ha="right",
                transform=ax.transAxes, color=TEXT)
        ax.set(xlim=(0, 1), ylim=(0, 1.01), xlabel="1 − özgüllük", ylabel="Duyarlılık", aspect="equal")
    fig.text(0.01, -0.01, "Gri: 5 foldun her biri. Renkli çizgi: ortalama eğri; bant: ± 1 standart sapma. "
             "AUC görüntü düzeyinde, fold ortalaması ± std.", color=TEXT_2, fontsize=7.5)
    fig.tight_layout()
    return fig


def _confusion(frames: dict[str, pd.DataFrame]):
    cmap = LinearSegmentedColormap.from_list("blues", BLUES)
    fig, axes = plt.subplots(1, len(frames), figsize=(3.3 * len(frames), 3.2), squeeze=False)
    for ax, (label, frame) in zip(axes.flat, frames.items()):
        matrix = sum(confusion_matrix(f["label"], f["prediction"], labels=[0, 1]) for _, f in frame.groupby("fold"))
        ax.imshow(matrix, cmap=cmap, vmin=0, vmax=matrix.max())
        for (r, c), value in np.ndenumerate(matrix):
            share = value / matrix[r].sum()
            ax.text(c, r, f"{value}\n({share:.1%})", ha="center", va="center",
                    color="white" if value > 0.55 * matrix.max() else TEXT, fontsize=9)
        ax.set_xticks([0, 1], ["benign", "malign"])
        ax.set_yticks([0, 1], ["benign", "malign"])
        ax.set(xlabel="Tahmin", ylabel="Gerçek")
        ax.grid(False)
        ax.set_title("\n".join(textwrap.wrap(label, 32)), fontsize=9, loc="left")
    fig.text(0.01, -0.02, "5 test foldunun matrislerinin toplamı; eşik her foldda validation'da seçildi. "
             "Parantez: satır yüzdesi.", color=TEXT_2, fontsize=7.5)
    fig.tight_layout()
    return fig


def _t6(t6: pd.DataFrame):
    panels = [(m, t6[t6["metric"] == m]) for m in ("dice", "auc") if (t6["metric"] == m).any()]
    arms = list(dict.fromkeys(t6["arm"]))
    widths = [max(1, g["task"].nunique()) for _, g in panels]
    fig, axes = plt.subplots(1, len(panels), figsize=(2.2 + 2.2 * sum(widths), 3.4), squeeze=False,
                             gridspec_kw={"width_ratios": widths})
    offsets = np.linspace(-0.22, 0.22, len(arms))
    for ax, (metric, group) in zip(axes.flat, panels):
        tasks = list(dict.fromkeys(group["task"]))
        for j, arm in enumerate(arms):
            rows = group[group["arm"] == arm].set_index("task").reindex(tasks)
            ax.errorbar(np.arange(len(tasks)) + offsets[j], rows["mean"], yerr=rows["std"], fmt="o",
                        color=SLOTS[j], markersize=6, elinewidth=1.5, capsize=0, label=arm,
                        markeredgecolor="white", markeredgewidth=1)
        ax.set_xticks(range(len(tasks)), ["\n".join(textwrap.wrap(t, 22)) for t in tasks], fontsize=8)
        ax.set_xlim(-0.6, len(tasks) - 0.4)
        ax.set_ylabel("Dice" if metric == "dice" else "AUC")
        ax.grid(axis="x", visible=False)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="Ön işlem", loc="upper left", ncol=len(arms), fontsize=8,
               title_fontsize=8, bbox_to_anchor=(0.01, 1.08), alignment="left")
    fig.text(0.01, -0.04, "Nokta: 5 test foldunun ortalaması; çizgi: ± 1 standart sapma. Eksen sıfırdan başlamıyor.",
             color=TEXT_2, fontsize=7.5)
    fig.tight_layout()
    return fig


def _device(device: pd.DataFrame):
    devices = list(dict.fromkeys(device.sort_values("n_images", ascending=False)["Device"]))
    models = list(dict.fromkeys(device["model"]))
    offsets = np.linspace(-0.2, 0.2, len(models)) if len(models) > 1 else [0.0]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), sharey=True)
    for ax, metric, title in zip(axes, ("sensitivity", "specificity"), ("Duyarlılık", "Özgüllük")):
        for j, model in enumerate(models):
            rows = device[device["model"] == model].set_index("Device").reindex(devices)
            err = [rows[metric] - rows[f"{metric}_ci_low"], rows[f"{metric}_ci_high"] - rows[metric]]
            ax.errorbar(np.arange(len(devices)) + offsets[j], rows[metric], yerr=err, fmt="o",
                        color=SLOTS[j], markersize=6, elinewidth=1.5, capsize=0, label=model,
                        markeredgecolor="white", markeredgewidth=1)
        n_images = device.drop_duplicates("Device").set_index("Device")["n_images"]
        ax.set_xticks(range(len(devices)),
                      [f"{textwrap.shorten(d.split('@')[0].strip(), 18)}\n(n = {n_images[d]})" for d in devices],
                      fontsize=8)
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_ylim(0, 1.02)
        ax.grid(axis="x", visible=False)
    axes[0].legend(loc="lower left", fontsize=7.5)
    fig.text(0.01, -0.04, "Nokta: görüntü düzeyinde oran; çizgi: Wilson %95 aralığı (aynı hastanın görüntüleri "
             "bağımsız olmadığı için biraz dar). n: görüntü sayısı.", color=TEXT_2, fontsize=7.5)
    fig.tight_layout()
    return fig


def make_figures(
    outputs: Path,
    t6: pd.DataFrame,
    device: pd.DataFrame,
    out_dir: Path,
    metadata: pd.DataFrame,
    *,
    roc_models=ROC_MODELS,
    cm_models=CM_MODELS,
    selected=SELECTED,
    tables_root: Path = TABLES_DIR,
) -> list[Path]:
    out_dir = Path(out_dir)
    existing = [out_dir / f"{n}.{e}" for n in FIGURE_NAMES for e in ("png", "pdf") if (out_dir / f"{n}.{e}").exists()]
    if existing:
        raise FileExistsError(f"Refusing to overwrite: {', '.join(map(str, existing))}")

    def load(name: str) -> pd.DataFrame:
        if name in selected:
            subdir, selection = selected[name]
            return load_fold_selected(Path(outputs) / subdir, pd.read_csv(Path(tables_root) / selection), metadata)
        return load_runs(outputs, name, metadata)

    figures = {
        "t7_roc": _roc({label: load(name) for label, name in roc_models.items()}),
        "t7_confusion_matrix": _confusion({label: load(name) for label, name in cm_models.items()}),
        "t7_t6_preprocessing": _t6(t6),
        "t7_device": _device(device),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    return [path for name, fig in figures.items() for path in _save(fig, out_dir, name)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outputs", type=Path, default=OUTPUTS_DIR)
    parser.add_argument("--tables-root", type=Path, default=TABLES_DIR)
    parser.add_argument("--out", type=Path, default=FIGURES_DIR)
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    args = parser.parse_args(argv)
    t6 = pd.read_csv(args.tables_root / "t6_preprocessing" / "t6_summary.csv")
    device = pd.read_csv(args.tables_root / "t7_analysis" / "device_metrics.csv")
    written = make_figures(args.outputs, t6, device, args.out, load_metadata(args.root), tables_root=args.tables_root)
    print("\n".join(map(str, written)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
