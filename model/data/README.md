# Data Module

Acquires labeled 3-second PPG windows from live NodeMCU serial streams, saved CSV
files, or a synthetic 50 Hz waveform generator.

## Files

- `serial_logger.py`: Records labeled windows from USB Serial into `datasets/raw/ppg_dataset.csv`.
- `csv_loader.py`: Reads recorded labeled PPG windows from CSV into NumPy arrays.
- `synthetic_ppg.py`: Generates realistic `NO_FINGER`, `VALID_PULSE`, and `MOTION_NOISE` starter windows.
