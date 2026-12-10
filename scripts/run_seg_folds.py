"""Run the final segmentation experiment on several folds, one after another.

Usage:
    python scripts/run_seg_folds.py --config configs/seg_unet.yaml
    python scripts/run_seg_folds.py --config configs/seg_unet.yaml --folds 3 4 5   # resume
"""

from __future__ import annotations

import argparse
import copy
from pathlib import Path

import yaml

from busbra.train import run_fold


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--folds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    for fold in args.folds:
        run_dir = run_fold(copy.deepcopy(cfg), fold)
        print(f"Fold {fold} finished: {run_dir}", flush=True)
    return 0


if __name__ == "__main__":  # required on Windows for DataLoader workers
    raise SystemExit(main())
