"""Download and extract the SPIDER lumbar spine MRI dataset.

By default only the tables and masks (~60 MB) are downloaded.
Pass --images to also download the MRI volumes (~3.7 GB).
"""

import argparse
import json
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

RECORD = "https://zenodo.org/api/records/10159290"
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "spider"


def download(name, size, target):
    if target.is_file() and target.stat().st_size == size:
        print(f"Using {target.name}")
        return
    print(f"Downloading {name} ({size / 1e6:.0f} MB)", flush=True)
    with tempfile.TemporaryDirectory(dir=DATA_DIR) as temp_dir:
        partial = Path(temp_dir) / name
        with urlopen(f"{RECORD}/files/{name}/content", timeout=60) as response, partial.open("wb") as output:
            shutil.copyfileobj(response, output)
        if partial.stat().st_size != size:
            raise SystemExit(f"{name}: expected {size} bytes, got {partial.stat().st_size}.")
        partial.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", action="store_true", help="also download images.zip (~3.7 GB)")
    args = parser.parse_args()

    wanted = ["overview.csv", "radiological_gradings.csv", "masks.zip"]
    if args.images:
        wanted.append("images.zip")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with urlopen(RECORD, timeout=60) as response:
        sizes = {f["key"]: f["size"] for f in json.load(response)["files"]}

    for name in wanted:
        target = DATA_DIR / name
        folder = DATA_DIR / name.removesuffix(".zip")
        if name.endswith(".zip") and folder.is_dir() and any(folder.iterdir()):
            print(f"Using extracted {folder.name}/")
            continue
        download(name, sizes[name], target)
        if name.endswith(".zip"):
            with ZipFile(target) as archive:
                archive.extractall(DATA_DIR)
            target.unlink()

    print(f"Dataset ready at {DATA_DIR}")


if __name__ == "__main__":
    main()
