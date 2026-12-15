#!/usr/bin/env bash
set -eEuo pipefail
# quit on any error ^

yt-dlp --version >/dev/null

DOWNLOAD_DIR="./data/raw"

echo "DISCLAIMER: Any file downloaded must only be used for personal usage and must not be shared in any way unless you have the legal rights to do so."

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
    yt-dlp --progress --no-warnings -o "%(title)s.%(ext)s" -qxP "$DOWNLOAD_DIR" "$link"
    filename=$(ls -A1t "$DOWNLOAD_DIR" | head -n 1)
    files+=("$DOWNLOAD_DIR/$filename")
done

python3 ./src/estimate.py "${files[@]}"
rm "${files[@]}"
