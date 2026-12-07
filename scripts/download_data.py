"""Download the BUS-BRA dataset from Zenodo (record 8231412).

Usage:
    python scripts/download_data.py                      # -> data/raw/BUSBRA
    python scripts/download_data.py --out D:/data/BUSBRA # outside OneDrive

- Lists files via the Zenodo REST API, downloads them with resume support,
  verifies MD5 checksums and extracts zip archives.
- If the API is unreachable, download manually from
  https://zenodo.org/records/8231412 and extract into the output folder.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

RECORD_ID = "8231412"
API_URL = f"https://zenodo.org/api/records/{RECORD_ID}"
CHUNK = 1 << 20  # 1 MiB


def fetch_file_list(timeout: int) -> list[dict]:
    with urllib.request.urlopen(API_URL, timeout=timeout) as resp:
        record = json.load(resp)
    files = []
    for f in record["files"]:
        checksum = f.get("checksum", "")
        files.append(
            {
                "name": f["key"],
                "size": int(f["size"]),
                "md5": checksum.split(":", 1)[1] if checksum.startswith("md5:") else None,
                "url": f["links"]["self"],
            }
        )
    return files


def md5sum(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, dest: Path, size: int, timeout: int) -> None:
    done = dest.stat().st_size if dest.exists() else 0
    if done >= size:
        return
    req = urllib.request.Request(url, headers={"Range": f"bytes={done}-"} if done else {})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if done and resp.status != 206:  # server ignored Range -> restart
            done = 0
        mode = "ab" if done else "wb"
        with dest.open(mode) as fh:
            while True:
                block = resp.read(CHUNK)
                if not block:
                    break
                fh.write(block)
                done += len(block)
                print(f"\r  {dest.name}: {done / 1e6:8.1f} / {size / 1e6:.1f} MB", end="", flush=True)
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("data/raw/BUSBRA"))
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--no-extract", action="store_true")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    downloads = args.out / "_downloads"
    downloads.mkdir(exist_ok=True)

    try:
        files = fetch_file_list(args.timeout)
    except Exception as exc:  # noqa: BLE001
        print(f"Zenodo API unreachable ({exc}).\nDownload manually: https://zenodo.org/records/{RECORD_ID}")
        return 1

    print(f"{len(files)} file(s) in record {RECORD_ID}:")
    for f in files:
        print(f"  {f['name']}  ({f['size'] / 1e6:.1f} MB)")

    for f in files:
        dest = downloads / f["name"]
        download(f["url"], dest, f["size"], args.timeout)
        if f["md5"]:
            actual = md5sum(dest)
            if actual != f["md5"]:
                print(f"MD5 mismatch for {dest.name}: expected {f['md5']}, got {actual}. Delete it and rerun.")
                return 1
            print(f"  {dest.name}: MD5 OK")

        if not args.no_extract and zipfile.is_zipfile(dest):
            with zipfile.ZipFile(dest) as zf:
                root = args.out.resolve()
                for member in zf.namelist():  # guard against path traversal
                    if not (args.out / member).resolve().is_relative_to(root):
                        print(f"Unsafe path in archive: {member}")
                        return 1
                zf.extractall(args.out)
            print(f"  extracted {dest.name} -> {args.out}")

    print("\nDone. Next: python scripts/check_data.py --root", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
