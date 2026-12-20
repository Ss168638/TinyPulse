# Firmware Sources (`src/`)

C++ implementation files built by PlatformIO.

## Files

- `main.cpp`: PlatformIO entry point (`setup()` / `loop()`); dispatches to collector or inference mode via build flags.
- `sensor_reader.cpp`: Hardware driver for Analog `A0` pulse sensor or MAX30102 over I2C (`D1`/`D2`).
- `collector_mode.cpp`: Non-blocking 50 Hz USB Serial CSV streamer for dataset capture.
- `inference_mode.cpp`: 150-sample window buffer, feature extraction, Random Forest prediction, LED indicator, and telemetry.
