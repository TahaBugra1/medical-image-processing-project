"""Extract frozen ImageNet CNN features of lesion ROIs into feature tables.

Usage:
    python scripts/extract_cnn_features.py --config configs/cnn_features_r50.yaml
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import albumentations
import timm
import torch
import yaml

from busbra.data.artifacts import save_feature_table
from busbra.data.meta import load_metadata
from busbra.data.roi import count_empty_masks
from busbra.experiment import _git_state
from busbra.features.cnn import (
    build_feature_extractor,
    configure_exact_inference,
    extract_cnn_features,
    write_feature_provenance,
)
from busbra.paths import PROCESSED_DIR, data_root

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "cnn_features_r50.yaml"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    parser.add_argument("--output-root", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--device", choices=["cpu", "cuda"], help="Overrides extract.device.")
    args = parser.parse_args(argv)

    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    extract_cfg = cfg["extract"]
    device = args.device or extract_cfg["device"]
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("Device 'cuda' was requested but CUDA is not available.")

    root = args.root or data_root()
    metadata = load_metadata(root)
    seed = int(cfg["seed"])
    inference = configure_exact_inference(seed)
    model = build_feature_extractor(cfg["model"])
    commit, dirty = _git_state()
    gpu = torch.cuda.get_device_name(0) if device == "cuda" else None

    for entry in cfg["tables"]:
        name, mask_source = entry["name"], entry["mask_source"]
        empty = count_empty_masks(metadata, mask_source, root, args.output_root)
        table = extract_cnn_features(
            metadata,
            root,
            cfg,
            mask_source=mask_source,
            model=model,
            device=device,
            batch_size=int(extract_cfg["batch_size"]),
            num_workers=int(extract_cfg["num_workers"]),
            processed_root=args.output_root,
        )
        path = save_feature_table(table, name=name, root=args.output_root)
        write_feature_provenance(
            path,
            {
                "model": cfg["model"],
                "mask_source": mask_source,
                "data": cfg["data"],
                "roi": cfg["roi"],
                "extract": extract_cfg,
                "seed": seed,
                "empty_masks": empty,
                "device": device,
                "gpu": gpu,
                "inference": inference,
                "torch": torch.__version__,
                "timm": timm.__version__,
                "albumentations": albumentations.__version__,
                "git_commit": commit,
                "git_dirty": dirty,
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
        )
        print(f"Wrote {len(table)} images and {len(table.columns) - 1} features to {path}", flush=True)
    return 0


if __name__ == "__main__":  # required on Windows for DataLoader workers
    raise SystemExit(main())
