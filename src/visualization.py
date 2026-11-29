"""Plots for the cleaned marketing campaign data."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import (
    EXCLUDED_FROM_CORRELATION,
    SPENDING_COLUMNS,
    product_label,
)


class Visualizer:
    """Create and save plots using Matplotlib and Seaborn."""

    def __init__(self, df, output_dir="outputs/plots"):
        """Create a Visualizer.

        Args:
            df: Cleaned pandas DataFrame.
            output_dir: Folder where plots are saved.

        Raises:
            TypeError: If df is not a pandas DataFrame.
        """
        if not isinstance(df, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame.")

        self.df = df.copy()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        sns.set_theme(style="whitegrid")

    def _save_plot(self, filename, title, xlabel=None, ylabel=None):
        """Add title and labels, save the current figure and close it."""
        plt.title(title, fontsize=15)
        if xlabel:
            plt.xlabel(xlabel)
        if ylabel:
            plt.ylabel(ylabel)

        filepath = self.output_dir / filename
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches="tight")
        plt.close()

        print(f"Plot saved: {filepath}")

    def plot_income_distribution(self):
        """Histogram with KDE of customer income."""
        plt.figure(figsize=(10, 6))
        sns.histplot(data=self.df, x="Income", kde=True, bins=30)

        self._save_plot("income_distribution.png",
                        "Customer Income Distribution",
                        "Income", "Number of Customers")

    def plot_spending_by_marital_status(self):
        """Bar plot of average total spending per marital status."""
        spending = (
            self.df.groupby("Marital_Status")["TotalSpending"].mean()
            .sort_values(ascending=False).reset_index()
        )

        plt.figure(figsize=(10, 6))
        sns.barplot(data=spending, x="Marital_Status", y="TotalSpending")
        plt.xticks(rotation=30)

        self._save_plot("spending_by_marital_status.png",
                        "Average Customer Spending by Marital Status",
                        "Marital Status", "Average Total Spending")

    def plot_income_vs_spending(self):
        """Scatter plot of income against total spending."""
        plt.figure(figsize=(10, 6))
        sns.scatterplot(data=self.df, x="Income", y="TotalSpending",
                        hue="Education", alpha=0.7)

        self._save_plot("income_vs_spending.png",
                        "Relationship Between Income and Spending",
                        "Income", "Total Spending")

    def plot_correlation_heatmap(self):
        """Heatmap of correlations between numeric columns."""
        correlation = (
            self.df.select_dtypes(include="number")
            .drop(columns=EXCLUDED_FROM_CORRELATION, errors="ignore")
            .corr()
        )

        plt.figure(figsize=(16, 12))
        sns.heatmap(correlation, annot=True, fmt=".2f", cmap="coolwarm",
                    center=0, linewidths=0.5)

        self._save_plot("correlation_heatmap.png",
                        "Correlation Matrix of Customer Variables")

    def plot_campaign_response_by_education(self):
        """Bar plot of campaign response rate (%) per education level."""
        response = self.df.groupby("Education")["Response"].mean() * 100

        plt.figure(figsize=(10, 6))
        sns.barplot(x=response.index, y=response.values)
        plt.xticks(rotation=30)

        self._save_plot("campaign_response_by_education.png",
                        "Campaign Response Rate by Education",
                        "Education", "Response Rate (%)")

    def plot_spending_by_product(self):
        """Bar plot of each product's share (%) of total spending."""
        totals = self.df[SPENDING_COLUMNS].sum()
        share = (totals / totals.sum() * 100).sort_values(ascending=False)
        labels = [product_label(column) for column in share.index]

        plt.figure(figsize=(10, 6))
        sns.barplot(x=labels, y=share.values)

        for index, value in enumerate(share.values):
            plt.text(index, value + 0.5, f"{value:.1f}%", ha="center")

        self._save_plot("spending_by_product.png",
                        "Share of Total Spending by Product",
                        "Product", "Share of Total Spending (%)")

    def plot_spending_by_children(self):
        """Box plot of total spending by number of children."""
        plt.figure(figsize=(10, 6))
        sns.boxplot(data=self.df, x="TotalChildren", y="TotalSpending")

        self._save_plot("spending_by_children.png",
                        "Total Spending by Number of Children",
                        "Number of Children at Home", "Total Spending")

    def create_all_plots(self):
        """Create every plot of the project."""
        self.plot_income_distribution()
        self.plot_spending_by_marital_status()
        self.plot_income_vs_spending()
        self.plot_correlation_heatmap()
        self.plot_campaign_response_by_education()
        self.plot_spending_by_product()
        self.plot_spending_by_children()
