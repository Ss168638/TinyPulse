"""Run the full TinyPulse PPG signal quality training and C++ export pipeline."""

from pathlib import Path
from model.data.csv_loader import load_csv_dataset
from model.data.synthetic_ppg import generate_synthetic_dataset
from model.features.ppg_features import extract_feature_matrix
from model.training.train_classifier import train_and_evaluate
from model.export.export_cpp import export_forest_to_header

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "datasets" / "raw" / "ppg_dataset.csv"
DEFAULT_HEADER = ROOT / "firmware" / "include" / "model_weights.h"


def main() -> None:
    if CSV_PATH.exists():
        print(f"Loading recorded sensor dataset: {CSV_PATH}")
        windows, labels = load_csv_dataset(CSV_PATH)
    else:
        print("No datasets/raw/ppg_dataset.csv found; training on synthetic starter data.")
        windows, labels = generate_synthetic_dataset(samples_per_class=250, seed=42)

    features = extract_feature_matrix(windows)
    trees, accuracy = train_and_evaluate(features, labels)
    export_forest_to_header(trees, n_classes=3, out_path=DEFAULT_HEADER)
    print(f"Validation accuracy: {accuracy:.2%}")
    print(f"Exported C++ model header to: {DEFAULT_HEADER}")


if __name__ == "__main__":
    main()
