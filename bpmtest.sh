#!/usr/bin/env bash
set -euo pipefail
# quit on any error ^

DOWNLOAD_DIR="./data/raw"

if [[ $# -eq 0 ]]; then
    echo "[err] please provide at least one url"
    exit 1
fi

for link in "$@"; do
    if [[ ! "$link" =~ ^https?:// ]]; then
        echo "[err] please provide a valid url: $link"
        exit 1
    fi
done

files=()
for link in "$@"; do
    yt-dlp --progress --no-warnings -qxP "$DOWNLOAD_DIR" "$link"
    filename=$(ls -A1t "$DOWNLOAD_DIR" | head -n 1)
    files+=("$DOWNLOAD_DIR/$filename")
done

python3 ./src/estimate.py "${files[@]}"
rm "${files[@]}"
