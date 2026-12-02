"""

    the 3 tempo estimators that we compare in this project

    they all work in the same way:
        - build a score for a candidate tempo
        - take the highest one
        - refine it between the positions of the grid

    the peaks method has no librosa equivalent, and it's the one we implementing here

    what stays ours in all three cases is the scoring layer on top of the curve:
    the search range, the harmonic weighting, the argmax and the parabolic
    refinement. that is what makes the comparison fair, since the only thing that
    changes between the three is where the curve comes from.
"""

import numpy as np
import librosa
import scipy.signal

from common_source import (
    HARMONIC_WEIGHTS,
    MAX_BPM,
    MIN_BPM,
    env_lo_hi,
    parabolic_offset,
    weigh_with_harmonics
)

# for librosa if we pass sr=frame_rate with hop_length=1 it makes it work directly in envelope frames
LIBROSA_HOP = 1

# autocorrelation window, in frames
ACF_WIN_LENGTH = 192

# fourier window, in frames. the bpm resolution of the spectrum is: 60 * frame_rate / win_length,
FOURIER_WIN_LENGTH = 2048

# bpm step of the candidate grid used by the spectrum method
BPM_STEP = 0.25


def estimate_autocorrelation(envelope, frame_rate, bpm_min=MIN_BPM, bpm_max=MAX_BPM) -> float:
    """
        librosa already implements it in tempogram, so we just average the result over
        the whole track to get a curve
    """
    _, lo, hi = env_lo_hi(envelope, frame_rate, bpm_max, bpm_min)

    # the raw envelope (not centered)
    tempogram = librosa.feature.tempogram(
        onset_envelope=envelope,
        sr=frame_rate,
        hop_length=LIBROSA_HOP,
        win_length=ACF_WIN_LENGTH,
    )

    curve = tempogram.mean(axis=1)

    lags = np.arange(lo, hi + 1)
    score = weigh_with_harmonics(curve, lags)

    best_index = int(np.argmax(score))
    best_lag = lags[best_index] + parabolic_offset(score, best_index)
    return 60 * frame_rate / best_lag
    # 60 = seconds per minute


def estimate_envelope_spectrum(envelope, frame_rate, bpm_min=MIN_BPM, bpm_max=MAX_BPM) -> float:
    """
        already implemented in librosa

        the fft tells us how strongly the envelope pulses at each frequency, and a frequency in hz times 60 is a tempo in bpm.
        librosa gives the magnitude on its own frequency grid, we read it back on a regular bpm grid so the step is the same everywhere
    """
    fourier = librosa.feature.fourier_tempogram(
        onset_envelope=envelope,
        sr=frame_rate,
        hop_length=LIBROSA_HOP,
        win_length=FOURIER_WIN_LENGTH,
    )
    bpms = librosa.fourier_tempo_frequencies(
        sr=frame_rate,
        hop_length=LIBROSA_HOP,
        win_length=FOURIER_WIN_LENGTH,
    )
    mag = np.abs(fourier).mean(axis=1)

    candidates = np.arange(bpm_min, bpm_max + BPM_STEP, BPM_STEP)

    score = np.zeros(len(candidates))
    for weight, mult in HARMONIC_WEIGHTS:
        score += weight * np.interp(
            candidates * mult, bpms, mag, left=0.0, right=0.0
        )

    best_index = int(np.argmax(score))
    return candidates[best_index] + BPM_STEP * parabolic_offset(score, best_index)


def estimate_peaks(envelope, frame_rate, bpm_min=MIN_BPM, bpm_max=MAX_BPM) -> float:
    """
        peaks: find the onsets (the local maximums of the envelope) then look at the
        distances between them. the beat period is the distance that comes back the most.
    """
    e, lo, hi = env_lo_hi(envelope, frame_rate, bpm_max, bpm_min)

    # we only keep the peaks that clearly stand out, otherwise every little bump gets flagged.
    peaks, _ = scipy.signal.find_peaks(
        e, prominence=0.5 * e.std(), distance=max(1, lo // 2)
    )
    if len(peaks) < 2:
        return float("nan")

    counts = np.zeros(hi + 1)
    for k in range(len(peaks)):
        gaps = peaks[k + 1:] - peaks[k]
        gaps = gaps[gaps <= hi]
        np.add.at(counts, gaps, 1)

    window = np.hanning(7)
    counts = np.convolve(counts, window / window.sum(), mode="same")

    lags = np.arange(lo, hi + 1)
    score = weigh_with_harmonics(counts, lags)

    best_index = int(np.argmax(score))
    best_lag = lags[best_index] + parabolic_offset(score, best_index)
    return 60 * frame_rate / best_lag
