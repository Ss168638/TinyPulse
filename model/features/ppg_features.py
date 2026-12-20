"""Compute 6 lightweight time-domain PPG features matching ESP8266 C++."""

import numpy as np


def extract_ppg_features(window: np.ndarray) -> np.ndarray:
    x = np.asarray(window, dtype=np.float32)
    n = len(x)
    mean_val = float(np.mean(x))
    std_val = float(np.std(x))
    ptp_val = float(np.max(x) - np.min(x))

    centered = x - mean_val
    zero_cross = int(
        np.sum(((centered[:-1] < 0.0) & (centered[1:] >= 0.0)) |
               ((centered[:-1] >= 0.0) & (centered[1:] < 0.0)))
    )
    zero_cross_rate = float(zero_cross) / float(n - 1)

    peak_thresh = mean_val + 0.35 * std_val
    peaks = 0
    last_peak = -15
    for i in range(1, n - 1):
        if x[i] > peak_thresh and x[i] > x[i - 1] and x[i] >= x[i + 1]:
            if i - last_peak >= 15:
                peaks += 1
                last_peak = i

    diff_mean = float(np.mean(np.abs(np.diff(x))))
    energy_diff = diff_mean / (std_val + 1e-4)

    return np.array(
        [mean_val, std_val, ptp_val, zero_cross_rate, float(peaks), energy_diff],
        dtype=np.float32,
    )


def extract_feature_matrix(windows: np.ndarray) -> np.ndarray:
    return np.vstack([extract_ppg_features(w) for w in windows])
