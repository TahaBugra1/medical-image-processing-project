"""Run the final classification experiment on several folds, one after another.

Usage:
    python scripts/run_cls_folds.py --config configs/cls_r50_full.yaml
    python scripts/run_cls_folds.py --config configs/cls_r50_roi.yaml --folds 3 4 5   # resume
"""

from __future__ import annotations

import argparse
import copy
from pathlib import Path

import yaml

from busbra.train_cls import run_fold


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--folds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cuda")
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    for fold in args.folds:
        runs = run_fold(copy.deepcopy(cfg), fold, device=args.device)
        for name, run_dir in runs.items():
            print(f"Fold {fold} finished: {name} -> {run_dir}", flush=True)
    return 0


if __name__ == "__main__":  # required on Windows for DataLoader workers
    raise SystemExit(main())
