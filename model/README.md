# TinyPulse Model Pipeline

Pure-NumPy Python package for PPG data ingestion, feature extraction, Random Forest
training, and standalone C++ header generation for PlatformIO ESP8266 builds.

## Contents

- `main.py`: Root entry point; loads `datasets/raw/ppg_dataset.csv` (or synthetic starter data), trains, evaluates, and writes `firmware/include/model_weights.h`.
- `data/`: Serial CSV logger, CSV loader, and synthetic PPG waveform generator.
- `features/`: Time-domain PPG feature extractor matching `firmware/include/feature_extractor.h`.
- `training/`: Pure-NumPy CART Random Forest trainer and validation evaluator.
- `export/`: Converts trained trees into zero-dependency C++ code (`model_weights.h`).
