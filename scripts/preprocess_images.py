"""Apply one preprocessing method to every BUS-BRA image once and cache the result.

Usage:
    python scripts/preprocess_images.py --method srad+clahe

The filter runs on the full image (cropping comes later), so sizes are unchanged.
Images are written as lossless uint8 PNGs to
``<output-root>/preprocessed/<method>/<ID>.png`` with a ``<method>.json`` provenance
record (settings from ``configs/preprocessing.yaml``, git commit, library versions).
Raw data is only read. An existing method folder or record is never overwritten;
images are first written to ``<method>.partial`` so an interrupted run leaves no
folder that looks complete.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import PIL
from PIL import Image

from busbra.data.meta import load_metadata, read_image
from busbra.experiment import _git_state
from busbra.paths import PROCESSED_DIR, data_root
from busbra.preprocessing import apply
from busbra.preprocessing.cache import method_params, preprocessed_dir, provenance_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", required=True, help="Filter or '+' chain, e.g. srad+clahe.")
    parser.add_argument("--root", type=Path, help="BUS-BRA dataset directory.")
    parser.add_argument("--output-root", type=Path, help=f"Processed-data root. Default: {PROCESSED_DIR}.")
    args = parser.parse_args(argv)
    output_root = args.output_root or PROCESSED_DIR
    params = method_params(args.method)
    target = preprocessed_dir(args.method, output_root)
    sidecar = provenance_path(args.method, output_root)
    partial = target.with_name(f"{target.name}.partial")
    for existing in (target, sidecar, partial):
        if existing.exists():
            raise FileExistsError(f"Refusing to overwrite {existing}; delete the folder and its .json together.")
    root = args.root or data_root()
    commit, dirty = _git_state()

    partial.mkdir(parents=True)
    image_ids = list(load_metadata(root)["ID"])
    for image_id in image_ids:
        image = read_image(root, image_id)
        filtered = apply(image, args.method)
        Image.fromarray(filtered).save(partial / f"{image_id}.png")
    partial.rename(target)

    record = {
        "method": target.name,
        "params": params,
        "n_images": len(image_ids),
        "git_commit": commit,
        "git_dirty": dirty,
        "versions": {"numpy": np.__version__, "opencv": cv2.__version__, "pillow": PIL.__version__},
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    sidecar.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(image_ids)} images to {target}")
    print(f"Wrote provenance to {sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
