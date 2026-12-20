"""T7 flow diagram of the whole method (article figure).

Usage:
    python scripts/t7_flow_diagram.py [--out reports/figures]

Writes t7_akis_semasi.png (dpi 200) and .pdf; refuses to overwrite. Content follows PLAN.md and
the configs (image size 256, 144 handcrafted / 2048 CNN features, 7 selection methods, 5 classifiers).
"""

from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from busbra.paths import FIGURES_DIR  # noqa: E402

NAME = "t7_akis_semasi"
TEXT, TEXT_2, NEUTRAL = "#191919", "#666666", "#9c9c9c"
DEEP, CLASSICAL = "#257de0", "#f47230"  # categorical slots 1 and 2


def _box(ax, x, y, w, h, title, body="", edge=NEUTRAL):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", linewidth=1.6,
                                edgecolor=edge, facecolor="white"))
    chars = max(16, int(w * 1.2))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=8.6, fontweight="bold", color=TEXT)
    if body:
        ax.text(x + w / 2, y + h - 5.2, "\n".join(textwrap.wrap(body, chars)), ha="center", va="top",
                fontsize=7.6, color=TEXT, linespacing=1.4)


def _arrow(ax, start, end):
    ax.annotate("", xy=end, xytext=start,
                arrowprops={"arrowstyle": "-|>", "color": NEUTRAL, "linewidth": 1.2, "shrinkA": 0, "shrinkB": 0})


def draw_flow_diagram(out_dir: Path) -> list[Path]:
    out_dir = Path(out_dir)
    paths = [out_dir / f"{NAME}.png", out_dir / f"{NAME}.pdf"]
    existing = [p for p in paths if p.exists()]
    if existing:
        raise FileExistsError(f"Refusing to overwrite: {', '.join(map(str, existing))}")

    fig, ax = plt.subplots(figsize=(10, 11))
    ax.set(xlim=(0, 100), ylim=(0, 118))
    ax.axis("off")

    for i, (color, label) in enumerate(((DEEP, "Uçtan uca derin öğrenme"), (CLASSICAL, "Klasik hat"))):
        ax.add_patch(FancyBboxPatch((2 + i * 28, 114.4), 3, 2.2, boxstyle="round,pad=0,rounding_size=0.5",
                                    linewidth=1.6, edgecolor=color, facecolor="white"))
        ax.text(6 + i * 28, 115.5, label, va="center", fontsize=7.6, color=TEXT)
    ax.text(98, 115.5, "1–4: notlanan aşamalar", ha="right", va="center", fontsize=7.6, color=TEXT_2)

    _box(ax, 10, 100, 80, 11, "Veri: BUS-BRA",
         "1.875 görüntü, 1.064 hasta; histopatoloji ile doğrulanmış benign / malign etiket. "
         "Resmi hasta düzeyi 5 fold; validation yalnızca eğitim foldlarından")
    _arrow(ax, (50, 100), (50, 96))
    _box(ax, 10, 85, 80, 11, "1. Ön işlem",
         "Ham, CLAHE ve SRAD + CLAHE segmentasyonda ve sınıflandırmada karşılaştırıldı; filtreler kazanç "
         "getirmedi, sonraki adımlar ham görüntüyle")
    _arrow(ax, (15, 85), (15, 64))
    _arrow(ax, (50, 85), (50, 81))

    _box(ax, 30, 67, 68, 14, "Segmentasyon: U-Net, DeepLabV3+ (ResNet-34, 256 × 256)",
         "Önerilen: 4 modelin olasılık ortalaması + yatay çevirmeli test zamanı artırımı (Dice). "
         "Sınıflandırma için maske: uzman maskesi ya da DeepLabV3+ tahmin maskesi (tam otomatik hat)")
    _arrow(ax, (50, 67), (50, 64))
    _arrow(ax, (84, 67), (84, 64))

    _box(ax, 2, 50, 26, 14, "Tüm görüntü",
         "Oran korunarak 256 × 256 (dolgu ile)", edge=DEEP)
    _box(ax, 36, 50, 28, 14, "ROI kırpma",
         "Lezyon çevresi maskeyle kırpılır", edge=DEEP)
    _box(ax, 70, 50, 28, 14, "2. Öznitelik çıkarma",
         "El yapımı: 144 (şekil + doku). CNN özniteliği: 2.048 (dondurulmuş ResNet-50)", edge=CLASSICAL)
    _arrow(ax, (15, 50), (15, 46))
    _arrow(ax, (50, 50), (50, 46))
    _arrow(ax, (84, 50), (84, 46))

    _box(ax, 2, 32, 62, 14, "4. Sınıflandırma: ResNet-50 (ImageNet ön eğitimli, ince ayar)",
         "Çıktı malign olasılığı; erken durdurma ve en iyi model validation AUC'siyle", edge=DEEP)
    _box(ax, 70, 32, 28, 14, "3. Öznitelik seçimi",
         "ANOVA, karşılıklı bilgi, mRMR, RFE, LASSO, RF önemi, PCA; k = 5, 10, tümü; seçimsiz",
         edge=CLASSICAL)
    _arrow(ax, (84, 32), (84, 28))
    _box(ax, 70, 14, 28, 14, "4. Sınıflandırıcı",
         "LR, SVM, RF, kNN, XGBoost; yapılandırma her foldda kendi validation AUC'siyle", edge=CLASSICAL)

    _arrow(ax, (33, 32), (33, 13))
    _arrow(ax, (70, 21), (64, 13))
    _box(ax, 2, 0, 62, 13, "Değerlendirme (test foldu yalnızca bir kez)",
         "Eşik validation'da (Youden). AUC, duyarlılık, özgüllük, F1, Dice; 5 fold ortalaması ± std, %95 GA; "
         "hasta düzeyi DeLong / Wilcoxon; cihaz ve BI-RADS alt grupları")

    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(paths[0], dpi=200, bbox_inches="tight")
    fig.savefig(paths[1], bbox_inches="tight")
    plt.close(fig)
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=FIGURES_DIR)
    args = parser.parse_args(argv)
    print("\n".join(map(str, draw_flow_diagram(args.out))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
