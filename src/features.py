"""Feature engineering for the marketing campaign data."""

from src.config import CAMPAIGN_COLUMNS, SPENDING_COLUMNS


def add_features(df, reference_year):
    """Add Age, TotalSpending, TotalChildren and TotalCampaignsAccepted.

    Args:
        df: Cleaned DataFrame.
        reference_year: Year used to calculate customer age.

    Returns:
        A new DataFrame with the extra columns.
    """
    df = df.copy()

    df["Age"] = reference_year - df["Year_Birth"]
    df["TotalSpending"] = df[SPENDING_COLUMNS].sum(axis=1)
    df["TotalChildren"] = df["Kidhome"] + df["Teenhome"]
    df["TotalCampaignsAccepted"] = df[CAMPAIGN_COLUMNS].sum(axis=1)

    return df
