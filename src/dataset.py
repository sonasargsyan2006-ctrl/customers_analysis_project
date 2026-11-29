"""Dataset class: load, clean, validate and save the marketing data."""

import json
import logging
from pathlib import Path

import pandas as pd

from src import cleaning
from src.config import (
    FALLBACK_REFERENCE_YEAR,
    MAX_AGE,
    MIN_AGE,
    REQUIRED_COLUMNS,
)
from src.features import add_features

logger = logging.getLogger(__name__)


class Dataset:
    """Load, clean and save the marketing campaign dataset."""

    def __init__(self, filepath, reference_year=None,
                 remove_income_outliers=True):
        """Create a Dataset object.

        Args:
            filepath: Path to the tab-separated CSV file.
            reference_year: Year used to calculate customer age.
                If None, the latest year in Dt_Customer is used.
            remove_income_outliers: Remove Income values outside
                the IQR bounds during cleaning.
        """
        self.filepath = Path(filepath)
        self.reference_year = reference_year
        self.remove_income_outliers = remove_income_outliers
        self.df = None
        self.cleaning_report = {}

    def load_data(self):
        """Load the CSV file into a DataFrame and return it."""
        if not self.filepath.exists():
            raise FileNotFoundError(f"Dataset not found: {self.filepath}")

        self.df = pd.read_csv(self.filepath, sep="\t")
        logger.info("Dataset loaded: %s rows, %s columns", *self.df.shape)

        return self.df

    def validate_columns(self):
        """Raise ValueError if any required column is missing."""
        missing = [c for c in REQUIRED_COLUMNS if c not in self.df.columns]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        return True

    def inspect(self):
        """Print structure, missing values and duplicates."""
        if self.df is None:
            raise ValueError("Load the dataset first.")

        print("\nDATASET INFORMATION")
        self.df.info()
        print("\nMISSING VALUES")
        print(self.df.isnull().sum()[lambda s: s > 0])
        print("\nDUPLICATE ROWS:", self.df.duplicated().sum())
        print("DUPLICATE IDs:", self.df["ID"].duplicated().sum())

    def get_reference_year(self):
        """Return the year used to calculate age."""
        if self.reference_year is not None:
            return self.reference_year

        if self.df["Dt_Customer"].notna().any():
            return int(self.df["Dt_Customer"].max().year)

        return FALLBACK_REFERENCE_YEAR

    def remove_invalid_rows(self):
        """Remove unrealistic ages, invalid incomes and income outliers."""
        invalid_age, invalid_income, income_outliers = (
            cleaning.find_invalid_rows(
                self.df,
                reference_year=self.get_reference_year(),
                min_age=MIN_AGE,
                max_age=MAX_AGE,
                remove_income_outliers=self.remove_income_outliers,
            )
        )
        invalid_rows = invalid_age | invalid_income | income_outliers

        self.cleaning_report.update({
            "invalid_age_rows": int(invalid_age.sum()),
            "invalid_income_rows": int(invalid_income.sum()),
            "income_outlier_rows": int(income_outliers.sum()),
            "invalid_rows_removed": int(invalid_rows.sum()),
        })

        self.df = self.df.loc[~invalid_rows].copy()
        logger.info("Removed %s invalid records.", invalid_rows.sum())

    def validate_clean_data(self):
        """Run final checks, print PASS/FAIL and return the results."""
        checks = {
            "No missing Income values": self.df["Income"].notna().all(),
            "No duplicate rows": not self.df.duplicated().any(),
            "No duplicate IDs": not self.df["ID"].duplicated().any(),
            "Dt_Customer is datetime":
                pd.api.types.is_datetime64_any_dtype(self.df["Dt_Customer"]),
            f"Age is between {MIN_AGE} and {MAX_AGE}":
                self.df["Age"].between(MIN_AGE, MAX_AGE).all(),
        }

        print("\nCLEANING VALIDATION")
        for check, result in checks.items():
            print(f"{check}: {'PASS' if result else 'FAIL'}")

        return checks

    def save_data(self, output_path=None):
        """Save the cleaned data (default: next to the source file)."""
        if output_path is None:
            output_path = (
                self.filepath.parent / "cleaned_marketing_campaign.csv"
            )

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.df.to_csv(output_path, index=False)

        logger.info("Cleaned dataset saved to %s", output_path)

    def save_report(self, output_path=None):
        """Save the cleaning report as JSON (default: next to the source)."""
        if output_path is None:
            output_path = self.filepath.parent / "cleaning_report.json"

        report = {
            "initial_shape": self.cleaning_report.get("initial_shape"),
            "final_shape": list(self.df.shape),
            "cleaning_steps": self.cleaning_report,
            "final_missing_values": int(self.df.isnull().sum().sum()),
            "final_duplicate_rows": int(self.df.duplicated().sum()),
        }

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        logger.info("Cleaning report saved to %s", output_path)

    def clean(self):
        """Run the complete cleaning pipeline and return the clean data."""
        self.load_data()
        self.validate_columns()
        self.cleaning_report["initial_shape"] = list(self.df.shape)

        print("\nINITIAL DATASET")
        self.inspect()

        # Outliers are detected on the raw data, before anything is removed.
        self.cleaning_report["iqr_outliers"] = cleaning.iqr_outlier_report(
            self.df, ["Income", "Year_Birth"]
        )

        self.df = cleaning.fix_dtypes(self.df)

        self.df, exact, duplicate_ids = cleaning.remove_duplicates(self.df)
        self.cleaning_report["exact_duplicates"] = exact
        self.cleaning_report["duplicate_ids"] = duplicate_ids

        missing_before = int(self.df["Income"].isna().sum())
        self.df = cleaning.fill_missing_income(self.df)
        self.cleaning_report["income_missing_before"] = missing_before
        self.cleaning_report["income_missing_after"] = int(
            self.df["Income"].isna().sum()
        )

        self.df = cleaning.clean_categories(self.df)
        self.remove_invalid_rows()
        self.df = add_features(self.df, self.get_reference_year())

        self.validate_clean_data()
        print("\nFINAL SHAPE:", self.df.shape)

        self.save_data()
        self.save_report()

        return self.df
