#!/usr/bin/env bash
set -eEuo pipefail
# quit on any error ^

yt-dlp --version >/dev/null

DOWNLOAD_DIR="./data/raw"

if [[ $# -eq 0 ]]; then
    echo "[err] please provide at least one url"
    exit 1
fi

links=()
for link in "$@"; do
    if [[ "$link" == yt:* ]]; then
        query="${link#yt:}"
        query="${query# }"
        links+=("ytsearch1:$query")
    elif [[ "$link" =~ ^https?:// ]]; then
        links+=("$link")
    else
        echo "[err] please provide a valid url or \"yt: query\": $link"
        exit 1
    fi
done

files=()
for link in "${links[@]}"; do
    yt-dlp --progress --no-warnings -qxP "$DOWNLOAD_DIR" "$link"
    filename=$(ls -A1t "$DOWNLOAD_DIR" | head -n 1)
    files+=("$DOWNLOAD_DIR/$filename")
done

python3 ./src/estimate.py "${files[@]}"
rm "${files[@]}"
