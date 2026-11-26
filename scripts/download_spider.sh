#!/usr/bin/env bash
# Download the SPIDER dataset (Zenodo record 10159290, CC-BY-4.0) into data/spider
#   masks.zip ~58 MB, images.zip ~3.7 GB
set -euo pipefail
DEST="${1:-data/spider}"
mkdir -p "$DEST" && cd "$DEST"
BASE=https://zenodo.org/api/records/10159290/files
for f in overview.csv radiological_gradings.csv masks.zip images.zip; do
  [ -e "$f" ] || [ -d "${f%.zip}" ] || curl -L --retry 4 -o "$f" "$BASE/$f/content"
done
for z in masks.zip images.zip; do [ -f "$z" ] && unzip -q -o "$z" && rm "$z"; done
ls masks | wc -l
