"""Record labeled 3-second PPG windows from ESP8266 USB Serial."""

import csv
import sys
from pathlib import Path

WINDOW_SIZE = 150
DEFAULT_OUT = Path(__file__).resolve().parents[2] / "datasets" / "raw" / "ppg_dataset.csv"


def record_windows(port: str, label: int, count: int, out_csv: Path) -> None:
    import serial  # Installed via requirements.txt (pyserial)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    write_header = not out_csv.exists()
    with serial.Serial(port, 115200, timeout=2) as ser, out_csv.open("a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["label"] + [f"s{i}" for i in range(WINDOW_SIZE)])
        for w in range(count):
            buf = []
            while len(buf) < WINDOW_SIZE:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                parts = line.split(",")
                if len(parts) == 2:
                    try:
                        buf.append(float(parts[1]))
                    except ValueError:
                        continue
            writer.writerow([label] + buf)
            print(f"Saved window {w + 1}/{count} (label={label})")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 -m model.data.serial_logger <PORT> <LABEL:0|1|2> <NUM_WINDOWS>")
        sys.exit(1)
    record_windows(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), DEFAULT_OUT)
