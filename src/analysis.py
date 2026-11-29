"""Statistical analysis of the cleaned marketing campaign data."""

import numpy as np
import pandas as pd

from src.config import (
    EXCLUDED_FROM_CORRELATION,
    SPENDING_COLUMNS,
    product_label,
)


class Analyzer:
    """Run grouping, statistical and correlation analysis."""

    def __init__(self, df):
        """Create an Analyzer.

        Args:
            df: Cleaned pandas DataFrame.

        Raises:
            TypeError: If df is not a pandas DataFrame.
        """
        if not isinstance(df, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame.")

        self.df = df.copy()

    def _check_columns(self, required_columns):
        """Raise KeyError if any required column is missing."""
        for column in required_columns:
            if column not in self.df.columns:
                raise KeyError(f"Missing required column: {column}")

    @staticmethod
    def _show(title, result):
        """Print a titled result and return it unchanged."""
        print(f"\n{title}")
        print(result)
        return result

    def statistical_summary(self):
        """Return descriptive statistics for all columns."""
        summary = self.df.describe(include="all").T
        return self._show("STATISTICAL SUMMARY", summary)

    def group_by_education(self):
        """Return customer statistics grouped by Education."""
        self._check_columns(
            ["Education", "ID", "Income", "TotalSpending", "Age",
             "TotalChildren"]
        )

        result = self.df.groupby("Education").agg(
            CustomerCount=("ID", "count"),
            AverageIncome=("Income", "mean"),
            MedianIncome=("Income", "median"),
            AverageSpending=("TotalSpending", "mean"),
            MedianSpending=("TotalSpending", "median"),
            AverageAge=("Age", "mean"),
            AverageChildren=("TotalChildren", "mean"),
        ).reset_index().round(2)

        return self._show("CUSTOMER ANALYSIS BY EDUCATION", result)

    def correlation_analysis(self):
        """Return the Pearson correlation matrix of numeric columns."""
        numeric_df = self.df.select_dtypes(include=np.number).drop(
            columns=EXCLUDED_FROM_CORRELATION,
            errors="ignore",
        )

        correlation = numeric_df.corr(method="pearson")
        self._show("CORRELATION MATRIX", correlation.round(2))

        return correlation

    def campaign_response_analysis(self, group_column="Education"):
        """Return campaign response statistics for each group.

        Args:
            group_column: Column used to group customers.
        """
        self._check_columns(
            [group_column, "ID", "Response", "TotalCampaignsAccepted"]
        )

        result = self.df.groupby(group_column).agg(
            CustomerCount=("ID", "count"),
            ResponseRate=("Response", "mean"),
            AverageCampaignsAccepted=("TotalCampaignsAccepted", "mean"),
        ).reset_index()
        result["ResponseRate"] *= 100

        return self._show(
            f"CAMPAIGN RESPONSE BY {group_column.upper()}", result.round(2)
        )

    def spending_by_marital_status(self):
        """Return spending statistics by Marital_Status."""
        result = self.df.groupby("Marital_Status").agg(
            CustomerCount=("ID", "count"),
            AverageSpending=("TotalSpending", "mean"),
            TotalSpending=("TotalSpending", "sum"),
            AverageIncome=("Income", "mean"),
        ).reset_index()

        result = result.sort_values("AverageSpending", ascending=False)
        return self._show("SPENDING BY MARITAL STATUS", result.round(2))

    def spending_by_product(self):
        """Return total, average and share (%) of spending per product."""
        totals = self.df[SPENDING_COLUMNS].sum()

        result = pd.DataFrame({
            "Product": [product_label(c) for c in SPENDING_COLUMNS],
            "TotalSpending": totals.values,
            "AverageSpending": self.df[SPENDING_COLUMNS].mean().values,
            "SharePercent": (totals / totals.sum() * 100).values,
        })

        result = result.sort_values("TotalSpending", ascending=False)
        return self._show(
            "SPENDING BY PRODUCT", result.round(2).reset_index(drop=True)
        )

    def spending_by_children(self):
        """Return spending, income and response rate by TotalChildren."""
        self._check_columns(
            ["TotalChildren", "ID", "Income", "TotalSpending", "Response"]
        )

        result = self.df.groupby("TotalChildren").agg(
            CustomerCount=("ID", "count"),
            AverageIncome=("Income", "mean"),
            AverageSpending=("TotalSpending", "mean"),
            ResponseRate=("Response", "mean"),
        ).reset_index()
        result["ResponseRate"] *= 100

        return self._show("SPENDING BY NUMBER OF CHILDREN", result.round(2))

    def top_spending_customers(self, n=10):
        """Return the n customers with the highest TotalSpending."""
        columns = ["ID", "Education", "Marital_Status", "Income",
                   "TotalSpending"]
        result = self.df.nlargest(n, "TotalSpending")[columns]

        return self._show(f"TOP {n} SPENDING CUSTOMERS", result)

    def run_all(self):
        """Run every analysis and return the results in a dictionary."""
        return {
            "summary": self.statistical_summary(),
            "education": self.group_by_education(),
            "correlation": self.correlation_analysis(),
            "campaign_response": self.campaign_response_analysis(),
            "marital_status": self.spending_by_marital_status(),
            "products": self.spending_by_product(),
            "children": self.spending_by_children(),
            "top_customers": self.top_spending_customers(),
        }
