#!/usr/bin/env bash
set -euo pipefail
# quit on any error ^

DOWNLOAD_DIR="./data/raw"

if [[ -z "$1" ]]; then
    echo "[err] please provide a url"
    exit 1
fi

link="$1"

if [[ ! "$link" =~ ^https?:// ]]; then
  echo "[err] please provide a valid url"
  exit 1
fi

yt-dlp --progress --no-warnings -qxP "$DOWNLOAD_DIR" "$link"
filename=$(ls -A1t "$DOWNLOAD_DIR" | head -n 1)
python3 ./src/estimate.py "$DOWNLOAD_DIR/$filename"
rm "$DOWNLOAD_DIR/$filename"
