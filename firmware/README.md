# TinyPulse Firmware (PlatformIO)

PlatformIO project targeting the **ESP8266 NodeMCU v2 (`nodemcuv2`)**.

## Contents

- `platformio.ini`: Configures two build environments: `nodemcuv2_inference` (default) and `nodemcuv2_collector`.
- `include/`: Shared headers (`config.h`, `sensor_reader.h`, `feature_extractor.h`, `modes.h`, `model_weights.h`).
- `src/`: Entry point (`main.cpp`), sensor driver (`sensor_reader.cpp`), and mode implementations (`collector_mode.cpp`, `inference_mode.cpp`).
