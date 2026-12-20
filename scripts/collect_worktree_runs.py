"""Copy run outputs from a training worktree back into the main project, never overwriting.

Usage:
    python scripts/collect_worktree_runs.py --src C:/busbra_run_t6 \
        --pattern "outputs/*_seg_unet_r34_cos60_clahe_f?" \
        --pattern "data/processed/pred_masks/seg_unet_r34_cos60_clahe"

Each glob pattern is resolved relative to ``--src``; every matching top-level path is
copied to the same relative path under ``--dst`` (folders whole, files with metadata).
All targets are checked first: if any already exists, nothing is copied. A pattern
that matches nothing is an error, so a mistyped pattern cannot silently drop runs.
"""

from __future__ import annotations

import argparse
import shutil
from collections.abc import Sequence
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def collect(src_root: Path, dst_root: Path, patterns: Sequence[str]) -> list[Path]:
    src_root, dst_root = Path(src_root), Path(dst_root)
    sources: list[Path] = []
    for pattern in patterns:
        matches = sorted(src_root.glob(pattern))
        if not matches:
            raise FileNotFoundError(f"No match for {pattern!r} under {src_root}")
        sources.extend(matches)
    pairs = [(source, dst_root / source.relative_to(src_root)) for source in sources]
    existing = [target for _, target in pairs if target.exists()]
    if existing:
        raise FileExistsError(f"Refusing to overwrite: {', '.join(map(str, existing))}")
    for source, target in pairs:
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)
    return [target for _, target in pairs]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--src", type=Path, required=True, help="Worktree root the runs were written to.")
    parser.add_argument("--dst", type=Path, default=PROJECT_ROOT, help=f"Destination root. Default: {PROJECT_ROOT}.")
    parser.add_argument("--pattern", action="append", required=True, help="Glob relative to --src; repeatable.")
    args = parser.parse_args(argv)
    for target in collect(args.src, args.dst, args.pattern):
        print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
