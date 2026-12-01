"""
    not to be run on its own
    its just shit thats shared between files
"""

DATASET_DIR = "giantsteps-tempo-dataset"
HOP_LENGTH = 512
GROUND_TRUTH_CSV = "data/processed/ground_truth.csv"
ONSET_CACHE_DIR = "data/processed/librosa_bins"

# mirex standard tolerance for tempo estimation
TOLERANCE = 0.04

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
