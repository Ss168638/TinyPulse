# TinyPulse

An end-to-end TinyML photoplethysmography (PPG) signal quality classifier and gated heart-rate monitor running on an **ESP8266 NodeMCU v2**, paired with a **GM009605 0.96" I2C OLED display** and a local **TinyPulse Visualizer** web dashboard streamed over USB serial.


https://github.com/user-attachments/assets/c0375471-6f72-411e-9f39-e9e9f3c5f9de



<img width="1877" height="4160" alt="WhatsApp Image 2026-12-21 at 20 17 06" src="https://github.com/user-attachments/assets/02838661-3963-43b5-89eb-4fbebcf32f77" />
<img width="1877" height="4160" alt="WhatsApp Image 2026-12-21 at 20 17 07" src="https://github.com/user-attachments/assets/30d616c5-637f-4f7a-bfca-f39ed5c352c5" />



## What It Does

- **On-Device TinyML Classification:** Evaluates every 150-sample (3-second at 50 Hz) PPG window directly on the ESP8266 using an exported 7-tree, depth-5 Random Forest (`model_weights.h`) with zero dynamic heap allocation.
  - `0` — `NO_FINGER`
  - `1` — `VALID_PULSE`
  - `2` — `MOTION_NOISE`
- **Gated Heart Rate (BPM):** Computes a detrended, median inter-beat-interval (IBI) heart rate with a 400 ms refractory gap and slew-limited smoothing, displayed only when the window is classified as `VALID_PULSE` (`-- BPM` otherwise).
- **OLED Readout:** Displays signal quality status, live BPM, inference latency, and free heap on a 128×64 SSD1306 OLED.
- **TinyPulse Visualizer:** Local Python HTTP + Server-Sent Events (`pyserial` + stdlib `http.server`) dashboard showing live ESP8266 PPG waveforms, BPM/verdict telemetry, the 6 extracted features, and the live 7-tree decision path—driven strictly by hardware data.

## Hardware & Wiring

| Component | Pin | ESP8266 NodeMCU Pin | Notes 
| --- | --- | --- | --- |
| **MAX30102 PPG Sensor** (`USE_MAX30102 1`) | `SDA` | `D2` (`GPIO4`) | Default hardware I2C bus |
| | `SCL` | `D1` (`GPIO5`) | Configured at `200 Hz / 4 avg = 50 Hz` |
| | `VIN` / `GND` | `3V3` / `GND` | 3.3 V logic |
| **Analog Pulse Sensor** (`USE_MAX30102 0`) | `Signal` | `A0` | Optional alternative in `config.h` |
| **GM009605 0.96" OLED (SSD1306)** | `SDA` | `D4` (`GPIO2`) | Fixed I2C address `0x3C` |
| | `SCK` | `D3` (`GPIO0`) | Shared `LED_BUILTIN` (`D4`) disabled when OLED is enabled |
| | `VDD` / `GND` | `3V3` / `GND` | Check board silkscreen for pin order |

## Project Structure

```text
tinypulse/
├── firmware/           # PlatformIO ESP8266 project (inference + collector modes)
│   ├── include/        # config.h, feature_extractor.h, model_weights.h, oled_display.h, sensor_reader.h
│   └── src/            # main.cpp, inference_mode.cpp, collector_mode.cpp, oled_display.cpp, sensor_reader.cpp
├── model/              # Pure-NumPy ML training, feature extraction, serial logger & C++ exporter
│   ├── data/           # csv_loader.py, serial_logger.py, synthetic_ppg.py
│   ├── features/       # ppg_features.py (mirrors firmware/include/feature_extractor.h)
│   ├── training/       # train_classifier.py (7-tree depth-5 CART Random Forest)
│   └── export/         # export_cpp.py (generates firmware/include/model_weights.h)
├── visualiser/         # Local Python serial bridge & TinyPulse Visualizer web UI
│   └── ui/index.html   # Side-by-side live PPG, BPM/verdict, 7-tree path & feature dashboard
├── datasets/           # Recorded raw PPG CSV windows
└── requirements.txt    # numpy, pyserial
```

## On-Device Features & Performance

Every 150-sample window extracts 6 time-domain features (`float features[6]`):
1. `mean` — DC baseline
2. `std` — AC standard deviation
3. `ptp` — Peak-to-peak amplitude (`max - min`)
4. `zero_cross_rate` — Mean-crossing rate
5. `peaks` — Systolic peak count (`> mean + 0.35 * std`, 15-sample separation)
6. `energy_diff` — Normalized mean absolute first difference

**Observed ESP8266 NodeMCU Telemetry:**
- **Inference + feature extraction:** ~1.3 ms (`~1300 µs`)
- **Free heap:** ~48–50 KB steady across windows

## Quick Start

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Flash the ESP8266 (PlatformIO)
From the `firmware/` directory:
```bash
pio run -e nodemcuv2_inference -t upload
```

### 3. Launch TinyPulse Visualizer
Close any open PlatformIO Serial Monitor so the serial port is free, then run from the `tinypulse/` root folder:
```bash
# macOS / Linux (replace with your device path, e.g. /dev/cu.usbserial-0001)
python -m visualiser.app --port /dev/cu.usbserial-0001

# Windows (replace with your COM port)
python -m visualiser.app --port COM3
```
Open `http://127.0.0.1:8765` in your browser.

## Retraining on Your Own Sensor Data

1. Flash the collector firmware:
   ```bash
   cd firmware
   pio run -e nodemcuv2_collector -t upload
   ```
2. Record labeled windows (`0` = no finger, `1` = valid pulse, `2` = motion noise) from the `tinypulse/` root folder:
   ```bash
   python -m model.data.serial_logger <PORT> 0 30
   python -m model.data.serial_logger <PORT> 1 30
   python -m model.data.serial_logger <PORT> 2 30
   ```
3. Train and export updated C++ weights to `firmware/include/model_weights.h`:
   ```bash
   python -m model.main
   ```
4. Re-flash `nodemcuv2_inference`.

## Serial Protocol (`115200 baud`)

- **Live PPG sample (50 Hz):** `S,<value>`
- **Window telemetry (every 150 samples):** `Q,<class_id>,<infer_us>,<free_heap_bytes>,<bpm>`

## Disclaimer

TinyPulse is built for embedded ML prototyping and educational use. Heart-rate estimates are not medical-grade measurements and should not be used for clinical or diagnostic decisions.
