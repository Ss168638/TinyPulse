# Features Module

Time-domain PPG feature extraction that mirrors `firmware/include/feature_extractor.h`
so training and on-device ESP8266 inference stay mathematically aligned.

## Files

- `ppg_features.py`: Computes 6 features per window (mean, std, peak-to-peak, zero-crossing rate, peak count, normalized first-difference energy).
