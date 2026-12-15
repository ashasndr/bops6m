#!/usr/bin/env python3
"""
    third step, runs the three estimators and writes their answers to a csv

    if no argument it does all the tracks in ground_truth.csv, otherwise it does the file(s) imported
"""

import csv
import os
import sys

import numpy as np

from common_source import (
    FRAME_RATE,
    GROUND_TRUTH_CSV,
    MAX_BPM,
    MIN_BPM,
    ONSET_CACHE_DIR
)
from estimators import (
    estimate_autocorrelation,
    estimate_envelope_spectrum,
    estimate_peaks,
    estimate_confidence
)
from load_librosa import onset_envelope


ESTIMATORS = (
    ("autocorrelation", estimate_autocorrelation),
    ("envelope_spectrum", estimate_envelope_spectrum),
    ("peaks", estimate_peaks),
)

DATASET_CSV = "results/estimations.csv"
CUSTOM_CSV = "results/estimations_custom.csv"

BPM_MAX_CUSTOM = 220
BPM_MIN_CUSTOM = 60

# for display, crop past this much chars:
NAME_WIDTH = 67


def estimate_all(envelope, bpm_max, bpm_min) -> dict:
    """
        runs the three estimators on one envelope and returns a bpm per method plus confidence
    """
    results = {
        name: round(
            float(
                function_name(envelope, FRAME_RATE, bpm_max=bpm_max, bpm_min=bpm_min)
            ),
            2,
        )
        for name, function_name in ESTIMATORS
    }

    # Add confidence score (peaks is the final result, confidence shows how much methods agree)
    confidence = estimate_confidence(
        results["autocorrelation"],
        results["envelope_spectrum"],
        results["peaks"]
    )
    results["confidence"] = confidence

    return results


def dataset_rows():
    """
        every track of ground_truth.csv, read from the cache so nothing is decoded
    """
    with open(GROUND_TRUTH_CSV, newline="") as f:
        tracks = list(csv.DictReader(f))

    for track in tracks:
        cache_path = f"{ONSET_CACHE_DIR}/{track['name']}.npy"
        if not os.path.exists(cache_path):
            print(f"skipped {track['name']}, no cache")
            continue
        row = {
            "name": track["name"],
            "bpm_v1": track["bpm_v1"],
            "bpm_v2": track["bpm_v2"]
        }
        row.update(estimate_all(np.load(cache_path), MAX_BPM, MIN_BPM))
        yield row


def custom_rows(paths):
    """
        audio files given on the command line, with no ground truth to compare to
    """
    for path in paths:
        if not os.path.exists(path):
            print(f"skipped {path}, file not found")
            continue
        row = {"name": os.path.basename(path), "bpm_v1": "", "bpm_v2": ""}
        row.update(estimate_all(onset_envelope(path), BPM_MAX_CUSTOM, BPM_MIN_CUSTOM))
        yield row


def main():
    args = sys.argv[1:]

    if args:
        rows, out_path = custom_rows(args), CUSTOM_CSV
    else:
        rows, out_path = dataset_rows(), DATASET_CSV

    methods = [name for name, _ in ESTIMATORS]
    fieldnames = ["name", "bpm_v1", "bpm_v2"] + methods + ["confidence"]

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    written = 0

    header = f"{'name':{NAME_WIDTH}s}" + "".join(f"{m:>19s}" for m in methods) + f"{'confidence':>12s}"
    print(header)
    print("-=" * (len(header)//2 + 5) + "-")

    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for row in rows:
            writer.writerow(row)
            written += 1
            name = row["name"][:NAME_WIDTH]
            print(f"{name:{NAME_WIDTH}s}" + "".join(f"{row[m]:19.2f}" for m in methods) + f"{row['confidence']:12d}%")

    print(f"\nwrote {written} estimations to {out_path}")


if __name__ == "__main__":
    main()
