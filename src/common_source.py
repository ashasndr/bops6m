"""
    not to be run on its own
    its just shit thats shared between files
"""

import math

import numpy as np

DATASET_DIR = "giantsteps-tempo-dataset"
HOP_LENGTH = 512
GROUND_TRUTH_CSV = "data/processed/ground_truth.csv"

# audio settings. the cache dir has them in the name so we can always know what envelope is what and never
# read envelopes that were computed with different params without knowing it
SAMPLE_RATE = 22050
FRAME_RATE = SAMPLE_RATE / HOP_LENGTH
ONSET_CACHE_DIR = f"data/processed/librosa_bins_sr{SAMPLE_RATE}_hop{HOP_LENGTH}"

# how much weight each harmonic gets when scoring a candidate tempo.
HARMONIC_WEIGHTS = (
    (1.0, 1),
    (0.5, 2),
    (0.33, 3)
)

# mirex standard tolerance for tempo estimation
TOLERANCE = 0.04
MINIMUM_PEAK_NON_SUS = 0.5

MIN_BPM = 60
MAX_BPM = 230
# completely arbitrary values that more or less represent
# the music i listen to

def is_close(a, b) -> bool:
    """
        true if a is within tolerance of b
    """
    return abs(a - b) / b <= TOLERANCE


def is_Xtime(a, b) -> bool:
    """
        true if a is a halftime/doubletime (or third/triple) version of b
    """
    for f in (2,3, 1/3, 1/2):
        if (is_close(a, b*f)):
            return True
    return False


def read_value(path) -> str:
    with open(path) as f:
        return f.read().strip()


def env_lo_hi(env, frame_rate, bpm_max, bpm_min):
    """
        returns all shared values for all 3 estimators
    """
    lo = math.ceil(60 * frame_rate / bpm_max)
    hi = math.floor(60 * frame_rate / bpm_min)
    # hi -> largest lag = slowest tempo, lo vice versa
    e = env - env.mean()
    return e, lo, hi #alohaii reference


# taken almost shamelessly from https://gist.github.com/endolith/255291?permalink_comment_id=2676641
# i do not understand a single thing going on here but inshallah it works
def parabolic_offset(f, x) -> float:
    """
        returns an offset position of a peak of a parabola
    """
    if x <= 0 or x >= len(f) - 1:
        return 0.0
    if f[x - 1] - 2 * f[x] + f[x + 1] == 0:
        return 0.0
    xv = 1/2. * (f[x-1] - f[x+1]) / (f[x-1] - 2 * f[x] + f[x+1])
    return xv


def peak_is_suspicious(score, i, margin=None) -> bool:
    """
        returns true when either the peak sits at the edge of the search range or if it barely stands out
    """
    if margin is None:
        margin = math.floor(HOP_LENGTH/200)
    if i < margin or i >= len(score) - margin:
        return True
    baseline = np.median(score)
    peak = np.max(score) - baseline
    reaches_high_peak = (score[i] - baseline) / peak < MINIMUM_PEAK_NON_SUS
    return (reaches_high_peak or peak <= 0)


def weigh_with_harmonics(curve, lags):
    """
        scores every candidate latency( or lag) with its own value plus a fraction of its
        harmonics, so a real tempo beats its own half tempo
    """
    score = np.zeros(len(lags))
    for weight, mult in HARMONIC_WEIGHTS:
        harmonic_lags = lags * mult
        inside = harmonic_lags < len(curve)
        score[inside] += weight * curve[harmonic_lags[inside]]
    return score
