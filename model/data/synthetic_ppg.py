"""Synthetic 50 Hz PPG waveform generator for starter TinyPulse training."""

import numpy as np

SAMPLE_RATE = 50.0
WINDOW_SIZE = 150


def _make_no_finger(rng: np.random.Generator) -> np.ndarray:
    base = rng.uniform(5.0, 60.0)
    return base + rng.normal(0.0, rng.uniform(0.3, 2.5), WINDOW_SIZE)


def _make_valid_pulse(rng: np.random.Generator) -> np.ndarray:
    t = np.arange(WINDOW_SIZE) / SAMPLE_RATE
    freq = rng.uniform(0.85, 2.4)  # 51 to 144 BPM
    phase = rng.uniform(0.0, 2.0 * np.pi)
    dc = rng.uniform(420.0, 620.0)
    amp = rng.uniform(25.0, 75.0)
    pulse = np.sin(2.0 * np.pi * freq * t + phase)
    notch = 0.35 * np.sin(4.0 * np.pi * freq * t + phase - 0.8)
    noise = rng.normal(0.0, rng.uniform(1.0, 4.0), WINDOW_SIZE)
    return dc + amp * (pulse + notch) + noise


def _make_motion_noise(rng: np.random.Generator) -> np.ndarray:
    t = np.arange(WINDOW_SIZE) / SAMPLE_RATE
    dc = rng.uniform(250.0, 750.0)
    drift = rng.uniform(80.0, 220.0) * np.sin(2.0 * np.pi * rng.uniform(0.15, 0.5) * t)
    jitter = rng.normal(0.0, rng.uniform(35.0, 110.0), WINDOW_SIZE)
    spikes = np.zeros(WINDOW_SIZE)
    spike_idx = rng.choice(WINDOW_SIZE, size=rng.integers(3, 12), replace=False)
    spikes[spike_idx] = rng.uniform(-250.0, 250.0, size=len(spike_idx))
    return np.clip(dc + drift + jitter + spikes, 0.0, 1023.0)


def generate_synthetic_dataset(samples_per_class: int = 250, seed: int = 42):
    rng = np.random.default_rng(seed)
    windows, labels = [], []
    generators = [_make_no_finger, _make_valid_pulse, _make_motion_noise]
    for cls_idx, gen in enumerate(generators):
        for _ in range(samples_per_class):
            windows.append(gen(rng).astype(np.float32))
            labels.append(cls_idx)
    return np.asarray(windows, dtype=np.float32), np.asarray(labels, dtype=np.int32)
