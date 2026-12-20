# Firmware Headers (`include/`)

Shared C++ headers compiled into both collector and inference PlatformIO builds.

## Files

- `config.h`: Sensor toggle (`USE_MAX30102`), 50 Hz sample rate, window size (150), and pin mapping.
- `sensor_reader.h`: Function declarations for initializing and reading the PPG sensor.
- `modes.h`: Function declarations for collector and inference mode setup/loop hooks.
- `feature_extractor.h`: Computes 6 time-domain PPG features matching `model/features/ppg_features.py`.
- `model_weights.h`: Auto-generated pure C++ Random Forest exported by `model/export/export_cpp.py`.
