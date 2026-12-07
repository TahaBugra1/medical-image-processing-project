"""BUS-BRA data integrity checks.

Usage:
    python scripts/check_data.py                 # root from configs/paths.yaml
    python scripts/check_data.py --root C:/data/BUSBRA/BUSBRA

Prints PASS / WARN / FAIL per check and writes reports/tables/data_check.json.
Exit code 1 if any check FAILs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

from busbra.data.meta import image_path, load_metadata, mask_path, read_mask
from busbra.paths import TABLES_DIR, data_root

NEAR_DUP_HAMMING = 4  # dHash bits (of 64) for "near duplicate"


def dhash(img: np.ndarray, size: int = 8) -> int:
    small = np.array(Image.fromarray(img).resize((size + 1, size), Image.BILINEAR), dtype=np.int16)
    bits = (small[:, 1:] > small[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


class Report:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def add(self, name: str, status: str, detail: str, examples: list | None = None) -> None:
        self.rows.append({"check": name, "status": status, "detail": detail, "examples": (examples or [])[:10]})
        print(f"[{status:4}] {name}: {detail}")
        for ex in (examples or [])[:5]:
            print(f"         - {ex}")

    @property
    def failed(self) -> bool:
        return any(r["status"] == "FAIL" for r in self.rows)


def run(root: Path) -> Report:
    rep = Report()
    df = load_metadata(root)
    ids = set(df["ID"])

    # 1) CSV consistency -------------------------------------------------------
    f5 = pd.read_csv(root / "5-fold-cv.csv")
    f10 = pd.read_csv(root / "10-fold-cv.csv")
    same_ids = set(f5["ID"]) == ids and set(f10["ID"]) == ids
    rep.add("CSV ID sets identical", "PASS" if same_ids else "FAIL",
            f"bus_data={len(ids)}, 5-fold={f5['ID'].nunique()}, 10-fold={f10['ID'].nunique()}")
    dup_ids = df["ID"][df["ID"].duplicated()].tolist()
    rep.add("No duplicate IDs", "FAIL" if dup_ids else "PASS", f"{len(dup_ids)} duplicate IDs", dup_ids)

    path_mismatch = []
    for other, name in ((f5, "5-fold"), (f10, "10-fold")):
        m = df[["ID", "Pathology"]].merge(other[["ID", "Pathology"]], on="ID", suffixes=("", "_o"))
        path_mismatch += [f"{r.ID} ({name})" for r in m[m.Pathology != m.Pathology_o].itertuples()]
    rep.add("Pathology consistent across CSVs", "FAIL" if path_mismatch else "PASS",
            f"{len(path_mismatch)} mismatches", path_mismatch)

    mixed = df.groupby("patient_id")["label"].nunique()
    mixed = mixed[mixed > 1].index.tolist()
    rep.add("One pathology per patient", "FAIL" if mixed else "PASS", f"{len(mixed)} patients with mixed labels", mixed)

    nan_fold = df[df[["fold5", "fold10"]].isna().any(axis=1)]["ID"].tolist()
    rep.add("Every image has a fold", "FAIL" if nan_fold else "PASS", f"{len(nan_fold)} without fold", nan_fold)

    # 2) Patient-level folds ----------------------------------------------------
    for col in ("fold5", "fold10"):
        leak = df.groupby("patient_id")[col].nunique()
        leak = leak[leak > 1].index.tolist()
        rep.add(f"{col}: patient-level (no patient in 2 folds)", "FAIL" if leak else "PASS",
                f"{len(leak)} leaking patients", leak)

    # 3) Files ----------------------------------------------------------------
    img_files = {p.stem for p in (root / "Images").glob("*.png")}
    mask_files = {p.stem for p in (root / "Masks").glob("*.png")}
    missing_img = sorted(i for i in ids if not image_path(root, i).exists())
    missing_mask = sorted(i for i in ids if not mask_path(root, i).exists())
    extra_img = sorted(img_files - ids)
    extra_mask = sorted(mask_files - {mask_path(root, i).stem for i in ids})
    rep.add("Every CSV row has an image", "FAIL" if missing_img else "PASS", f"{len(missing_img)} missing", missing_img)
    rep.add("Every CSV row has a mask", "FAIL" if missing_mask else "PASS", f"{len(missing_mask)} missing", missing_mask)
    rep.add("No extra files outside CSV", "WARN" if (extra_img or extra_mask) else "PASS",
            f"{len(extra_img)} extra images, {len(extra_mask)} extra masks", extra_img + extra_mask)
    if missing_img or missing_mask:
        return rep

    # 4) Per-image pixel checks -------------------------------------------------
    size_mismatch, csv_size_mismatch, nonbinary, empty, multi_comp = [], [], [], [], []
    bbox_mismatch, color_imgs = [], []
    md5s, hashes = {}, {}
    for r in df.itertuples():
        im_pil = Image.open(image_path(root, r.ID))
        if im_pil.mode not in ("L", "I;16"):
            color_imgs.append(f"{r.ID} mode={im_pil.mode}")
        img = np.array(im_pil.convert("L"))
        raw_mask = np.array(Image.open(mask_path(root, r.ID)))
        mask = read_mask(root, r.ID)

        if img.shape != mask.shape:
            size_mismatch.append(f"{r.ID} img={img.shape} mask={mask.shape}")
        if img.shape != (r.Height, r.Width):
            csv_size_mismatch.append(f"{r.ID} img={img.shape} csv=({r.Height},{r.Width})")
        if len(np.unique(raw_mask)) > 2:
            nonbinary.append(f"{r.ID} values={np.unique(raw_mask)[:6].tolist()}")
        if mask.sum() == 0:
            empty.append(r.ID)
            continue
        n_comp = ndimage.label(mask)[1]
        if n_comp > 1:
            multi_comp.append(f"{r.ID} components={n_comp}")
        ys, xs = np.nonzero(mask)
        mb = (int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
        csv_b = (r.bbox_x, r.bbox_y, r.bbox_w, r.bbox_h)
        if max(abs(a - b) for a, b in zip(mb, csv_b)) > 2:
            bbox_mismatch.append(f"{r.ID} mask={mb} csv={csv_b}")

        md5s.setdefault(hashlib.md5(img.tobytes()).hexdigest(), []).append(r.ID)
        hashes[r.ID] = dhash(img)

    rep.add("Images are grayscale", "WARN" if color_imgs else "PASS", f"{len(color_imgs)} non-grayscale", color_imgs)
    rep.add("Image/mask sizes match", "FAIL" if size_mismatch else "PASS", f"{len(size_mismatch)} mismatches", size_mismatch)
    rep.add("Image size matches CSV Width/Height", "WARN" if csv_size_mismatch else "PASS",
            f"{len(csv_size_mismatch)} mismatches", csv_size_mismatch)
    rep.add("Masks are binary", "FAIL" if nonbinary else "PASS", f"{len(nonbinary)} non-binary", nonbinary)
    rep.add("Masks are non-empty", "FAIL" if empty else "PASS", f"{len(empty)} empty", empty)
    rep.add("Masks have one connected component", "WARN" if multi_comp else "PASS",
            f"{len(multi_comp)} masks with >1 component", multi_comp)
    rep.add("CSV BBOX matches mask bbox (+-2 px)", "WARN" if bbox_mismatch else "PASS",
            f"{len(bbox_mismatch)} mismatches", bbox_mismatch)

    # 5) Duplicates (leakage) ----------------------------------------------------
    pid = df.set_index("ID")["patient_id"]
    exact = [g for g in md5s.values() if len(g) > 1]
    exact_cross = [g for g in exact if pid[g].nunique() > 1]
    rep.add("No exact duplicate images", "FAIL" if exact_cross else ("WARN" if exact else "PASS"),
            f"{len(exact)} duplicate groups ({len(exact_cross)} across different patients)",
            [", ".join(g) for g in exact])

    keys = list(hashes)
    h = np.array([hashes[k] for k in keys], dtype=np.uint64)
    near = []
    for i in range(len(keys)):
        x = np.bitwise_xor(h[i], h[i + 1:])
        dist = np.array([bin(int(v)).count("1") for v in x])
        for j in np.nonzero(dist <= NEAR_DUP_HAMMING)[0]:
            a, b = keys[i], keys[i + 1 + j]
            if pid[a] != pid[b]:
                near.append(f"{a} (patient {pid[a]}) ~ {b} (patient {pid[b]}), hamming={dist[j]}")
    rep.add(f"No near-duplicates across patients (dHash <= {NEAR_DUP_HAMMING})", "WARN" if near else "PASS",
            f"{len(near)} suspicious pairs (inspect visually)", near)
    return rep


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=None)
    args = parser.parse_args()
    root = args.root or data_root()
    print(f"Data root: {root}\n")

    rep = run(root)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    out = TABLES_DIR / "data_check.json"
    out.write_text(json.dumps(rep.rows, indent=2, ensure_ascii=False, default=str), encoding="utf-8")

    counts = pd.Series([r["status"] for r in rep.rows]).value_counts().to_dict()
    print(f"\nSummary: {counts}  ->  {out}")
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main())
