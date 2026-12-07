"""Shared plotting style for report figures (light mode, print-friendly).

Palette: validated categorical slots 1-2 of the dataviz reference palette
(benign = blue, malignant = orange); sequential = single blue ramp.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

BENIGN = "#257de0"
MALIGNANT = "#f47230"
CLASS_COLORS = {"benign": BENIGN, "malignant": MALIGNANT, 0: BENIGN, 1: MALIGNANT}
CLASS_NAMES_TR = {"benign": "Benign", "malignant": "Malign", 0: "Benign", 1: "Malign"}
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"
SEQ_CMAP = "Blues"


def apply_style() -> None:
    mpl.rcParams.update(
        {
            "figure.dpi": 110,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.labelsize": 9,
            "axes.edgecolor": TEXT_2,
            "axes.labelcolor": TEXT,
            "axes.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "xtick.color": TEXT_2,
            "ytick.color": TEXT_2,
            "text.color": TEXT,
            "legend.frameon": False,
            "lines.linewidth": 2,
        }
    )


def save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"))
    fig.savefig(path.with_suffix(".pdf"))
