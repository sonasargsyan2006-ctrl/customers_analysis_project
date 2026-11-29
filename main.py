"""Entry point of the customer analysis pipeline."""

import json
import logging
from pathlib import Path

from src.analysis import Analyzer
from src.dataset import Dataset
from src.visualization import Visualizer

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "marketing_campaign.csv"
PLOTS_DIR = BASE_DIR / "outputs" / "plots"


def main():
    """Run cleaning, analysis and visualization."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    # 1. Load and clean the data
    dataset = Dataset(filepath=DATA_PATH)
    df = dataset.clean()

    print("\nCLEANED DATASET")
    print(df.head())
    print("\nCLEANING REPORT")
    print(json.dumps(dataset.cleaning_report, indent=4))

    # 2. Analysis
    Analyzer(df).run_all()

    # 3. Visualization
    Visualizer(df, output_dir=PLOTS_DIR).create_all_plots()


if __name__ == "__main__":
    main()
