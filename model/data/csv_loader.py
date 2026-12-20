"""Load recorded labeled PPG windows from a CSV file."""

import csv
from pathlib import Path
import numpy as np


def load_csv_dataset(csv_path: Path):
    windows, labels = [], []
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 2:
                continue
            labels.append(int(row[0]))
            windows.append([float(v) for v in row[1:]])
    return np.asarray(windows, dtype=np.float32), np.asarray(labels, dtype=np.int32)
