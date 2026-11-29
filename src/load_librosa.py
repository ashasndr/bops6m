#!/usr/bin/env python3
"""
    second step, needs ground_truth.csv in data.

    computes onset strength envelopes for all tracks in ground_truth.csv
    caches each one as a .npy file so we don't recompute it every run
"""

import csv
import os

import librosa
import numpy as np

from common_source import (
    GROUND_TRUTH_CSV,
    HOP_LENGTH,
    ONSET_CACHE_DIR,
    SAMPLE_RATE,
)


def onset_envelope(audio_path):
    y, sr = librosa.load(audio_path, sr=SAMPLE_RATE, mono=True)
    # hop_length must be explicit, it sets the frame rate of the envelope and
    # therefore the bpm resolution of every estimator
    return librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP_LENGTH)


def main():
    os.makedirs(ONSET_CACHE_DIR, exist_ok=True)

    with open(GROUND_TRUTH_CSV, newline="") as f:
        rows = list(csv.DictReader(f))

    computed = 0
    cached = 0

    for row in rows:
        cache_path = f"{ONSET_CACHE_DIR}/{row['name']}.npy"

        if os.path.exists(cache_path):
            cached += 1
            continue

        env = onset_envelope(row["audio_path"])
        np.save(cache_path, env)
        computed += 1
        print(f"[{cached},{computed}], computed {row["audio_path"]}")

    print(f"computed {computed} onset envelopes, {cached} already cached")


if __name__ == "__main__":
    main()
