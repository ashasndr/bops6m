#!/usr/bin/env python3
"""
    creates & builds data/processed/ground_truth.csv from the giantstep dataset

    keeps files where both human annotations agree, either directly or in halftime/doubletime.
    files where both human bpm values plainly disagree are dropped, since we can't tell which one is right
"""

import csv
import glob
import os


DATASET_DIR = "giantsteps-tempo-dataset"
OUTPUT_THING_IDK = "data/processed/ground_truth.csv"

# mirex standard tolerance for tempo estimation
TOLERANCE = 0.04


def is_close(a, b) -> bool:
    """true if a is within tolerance of b"""
    return abs(a - b) / b <= TOLERANCE


def is_Xtime(a, b) -> bool:
    """true if a is a halftime/doubletime (or third/triple) version of b"""
    for f in (2,3, 1/3, 1/2):
        if (is_close(a, b*f)):
            return True
    return False


def read_value(path) -> str:
    with open(path) as f:
        return f.read().strip()


def main():
    rows = []
    dropped = []

    for path in sorted(glob.glob(f"{DATASET_DIR}/annotations/tempo/*.bpm")):
        name = os.path.basename(path)[: -len(".bpm")]

        bpm_v1 = float(read_value(path))
        bpm_v2 = float(read_value(f"{DATASET_DIR}/annotations_v2/tempo/{name}.bpm"))
        genre = read_value(f"{DATASET_DIR}/annotations/genre/{name}.genre")
        audio_path = f"{DATASET_DIR}/audio/{name}.mp3"

        if bpm_v2 == 0.0 or bpm_v1 == 0.0:
            dropped.append((name, bpm_v1, bpm_v2))
            continue

        if not (is_close(bpm_v1, bpm_v2) or is_Xtime(bpm_v1, bpm_v2)):
            dropped.append((name, bpm_v1, bpm_v2))
            continue

        rows.append({
                "name": name,
                "audio_path": audio_path,
                "bpm_v1": bpm_v1,
                "bpm_v2": bpm_v2,
                "genre": genre,
            }
        )

    os.makedirs(os.path.dirname(OUTPUT_THING_IDK), exist_ok=True)
    with open(OUTPUT_THING_IDK, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["name","audio_path","bpm_v1","bpm_v2","genre"]
        )
        writer.writeheader()
        writer.writerows(rows)

    total_tracks = len(rows) + len(dropped)

    print(f"read {total_tracks} files")
    print(f"dropped {len(dropped)} tracks:")
    for name, v1, v2 in dropped:
        print(f"  {name} v1={v1} v2={v2}")
    print(f"kept {len(rows)} files {OUTPUT_THING_IDK}")


if __name__ == "__main__":
    main()
