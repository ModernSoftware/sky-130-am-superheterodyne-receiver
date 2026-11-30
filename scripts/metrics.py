"""Response measurements; do not bridge separate -3 dB passbands."""
import numpy as np


def measure_response(freq, response, reference=455000.0):
    freq = np.asarray(freq, dtype=float)
    response = np.asarray(response, dtype=complex)
    if len(freq) < 3 or len(response) != len(freq) or not np.all(np.diff(freq) > 0):
        raise ValueError("Expected equal-length response and strictly increasing frequencies")
    if not np.all(np.isfinite(response)) or np.any(np.abs(response) <= 0):
        raise ValueError("Non-finite or zero response")
    db = 20 * np.log10(np.abs(response))
    peak = int(np.argmax(db))
    level = db[peak] - 3.01029995664
    lo = peak
    hi = peak
    while lo > 0 and db[lo - 1] >= level:
        lo -= 1
    while hi < len(db) - 1 and db[hi + 1] >= level:
        hi += 1
    if lo == 0 or hi == len(db) - 1:
        raise ValueError("Sweep does not bracket the peak's -3 dB passband")
    flow = float(np.interp(level, db[lo-1:lo+1], freq[lo-1:lo+1]))
    fhigh = float(np.interp(level, db[hi:hi+2][::-1], freq[hi:hi+2][::-1]))
    gain_reference = float(np.interp(reference, freq, db))
    rejection = {}
    for offset in (-50000, -20000, -10000, -9000, -5000, 5000, 9000, 10000, 20000, 50000):
        if not freq[0] <= reference + offset <= freq[-1]:
            raise ValueError("Sweep does not cover all rejection offsets")
        rejection[str(offset)] = float(gain_reference - np.interp(reference + offset, freq, db))
    maxima = np.flatnonzero((db[1:-1] > db[:-2]) & (db[1:-1] >= db[2:])) + 1
    maxima = maxima[db[maxima] >= level]
    return {"peak_hz": float(freq[peak]), "gain_peak_db": float(db[peak]),
            "gain_455k_db": gain_reference, "low_3db_hz": flow, "high_3db_hz": fhigh,
            "bandwidth_hz": fhigh-flow, "peaks_within_3db": int(len(maxima)),
            "rejection_db_relative_455k": rejection}


def fit_tones(time, signal, frequencies):
    """Least-squares sine/cosine amplitudes on actual (possibly adaptive) time points."""
    time = np.asarray(time)
    matrix = [np.ones_like(time)]
    for frequency in frequencies:
        matrix += [np.cos(2*np.pi*frequency*time), np.sin(2*np.pi*frequency*time)]
    coef, *_ = np.linalg.lstsq(np.array(matrix).T, signal, rcond=None)
    amplitude = np.hypot(coef[1::2], coef[2::2])
    residual = signal - np.array(matrix).T @ coef
    return amplitude, float(np.sqrt(np.mean(residual**2))), float(coef[0])
