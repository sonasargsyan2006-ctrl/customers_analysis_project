"""Reusable data cleaning steps used by the Dataset class.

Every function works on a copy and returns a new DataFrame, so the
steps can be tested and combined independently.
"""

import pandas as pd

from src.config import MARITAL_STATUS_MAPPING, NUMERIC_COLUMNS


def fix_dtypes(df):
    """Convert Dt_Customer to datetime and numeric columns to numbers."""
    df = df.copy()

    df["Dt_Customer"] = pd.to_datetime(
        df["Dt_Customer"],
        dayfirst=True,
        errors="coerce",
    )

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    return df


def remove_duplicates(df):
    """Remove exact duplicate rows and duplicate IDs.

    Returns:
        Tuple (clean DataFrame, exact duplicates, duplicate IDs).
    """
    exact_duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates()

    duplicate_ids = int(df["ID"].duplicated().sum())
    df = df.drop_duplicates(subset="ID", keep="first")

    return df, exact_duplicates, duplicate_ids


def fill_missing_income(df, group_column="Education"):
    """Fill missing Income with the median of each group.

    The overall median is used if a whole group has no Income values.
    """
    df = df.copy()
    global_median = df["Income"].median()

    df["Income"] = df.groupby(group_column)["Income"].transform(
        lambda group: group.fillna(group.median())
    )
    df["Income"] = df["Income"].fillna(global_median)

    return df


def clean_categories(df):
    """Strip spaces and standardize Marital_Status values."""
    df = df.copy()

    for column in ["Education", "Marital_Status"]:
        df[column] = df[column].astype("string").str.strip()

    df["Marital_Status"] = df["Marital_Status"].replace(
        MARITAL_STATUS_MAPPING
    )

    return df


def iqr_bounds(series, factor=1.5):
    """Return (lower, upper) IQR bounds of a numeric Series."""
    values = series.dropna()
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    return q1 - factor * iqr, q3 + factor * iqr


def iqr_outlier_report(df, columns):
    """Return the IQR bounds and outlier count for each column."""
    report = {}

    for column in columns:
        lower, upper = iqr_bounds(df[column])
        values = df[column].dropna()
        outliers = (values < lower) | (values > upper)

        report[column] = {
            "lower_bound": float(lower),
            "upper_bound": float(upper),
            "outlier_count": int(outliers.sum()),
        }

    return report


def find_invalid_rows(
    df,
    reference_year,
    min_age,
    max_age,
    min_income=0,
    remove_income_outliers=True,
):
    """Return boolean masks for rows that should be removed.

    Returns:
        Tuple (invalid_age, invalid_income, income_outliers).
    """
    age = reference_year - df["Year_Birth"]
    invalid_age = age.isna() | (age < min_age) | (age > max_age)

    invalid_income = df["Income"].isna() | (df["Income"] < min_income)

    income_outliers = pd.Series(False, index=df.index)

    if remove_income_outliers:
        lower, upper = iqr_bounds(df["Income"])
        income_outliers = (df["Income"] < lower) | (df["Income"] > upper)

    return invalid_age, invalid_income, income_outliers
