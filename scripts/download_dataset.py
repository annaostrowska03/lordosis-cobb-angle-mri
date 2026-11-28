"""Download and extract version 2 of the Mendeley lumbar spine dataset."""

import hashlib
import shutil
import tempfile
import zlib
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

# Mendeley Data's version-specific Download All endpoint issues a signed redirect.
URL = "https://data.mendeley.com/public-api/zip/k3b363f3vz/download/2"
# Published by Mendeley's version 2 archive metadata endpoint.
SHA256 = "5c6eb18f62ffa6812ad4f2d1ca3656ff6fb5d35fd9511194f3687b78d5f8206c"
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "k3b363f3vz-2"


def file_chunks(path):
    with path.open("rb") as source:
        yield from iter(lambda: source.read(1024 * 1024), b"")


def archive_is_valid(path):
    if not path.is_file():
        return False
    digest = hashlib.sha256()
    for chunk in file_chunks(path):
        digest.update(chunk)
    return digest.hexdigest() == SHA256


def extracted_file_is_valid(path, member):
    if not path.is_file() or path.stat().st_size != member.file_size:
        return False
    crc = 0
    for chunk in file_chunks(path):
        crc = zlib.crc32(chunk, crc)
    return crc == member.CRC


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    archive = DATA_DIR / "k3b363f3vz-2.zip"
    extracted = DATA_DIR / "extracted"

    if not archive_is_valid(archive):
        print(f"Downloading {archive.name}", flush=True)
        with tempfile.TemporaryDirectory(dir=DATA_DIR) as temp_dir:
            partial = Path(temp_dir) / archive.name
            request = Request(
                URL,
                headers={
                    "User-Agent": "Lumbar-Spine-Dataset-Downloader/1.0",
                    "Accept": "application/zip, application/octet-stream",
                },
            )
            with urlopen(request, timeout=60) as response, partial.open("wb") as output:
                shutil.copyfileobj(response, output)
            if not archive_is_valid(partial):
                raise SystemExit("Downloaded archive failed SHA-256 verification.")
            partial.replace(archive)
    else:
        print(f"Using verified archive {archive.name}")

    with ZipFile(archive) as dataset:
        for member in dataset.infolist():
            if not extracted_file_is_valid(extracted / member.filename, member):
                dataset.extract(member, extracted)

    print(f"Dataset ready at {extracted}")


if __name__ == "__main__":
    main()
