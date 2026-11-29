"""Project-wide constants: column groups, limits and category mappings."""

SPENDING_COLUMNS = [
    "MntWines",
    "MntFruits",
    "MntMeatProducts",
    "MntFishProducts",
    "MntSweetProducts",
    "MntGoldProds",
]

CAMPAIGN_COLUMNS = [
    "AcceptedCmp1",
    "AcceptedCmp2",
    "AcceptedCmp3",
    "AcceptedCmp4",
    "AcceptedCmp5",
]

PURCHASE_COLUMNS = [
    "NumDealsPurchases",
    "NumWebPurchases",
    "NumCatalogPurchases",
    "NumStorePurchases",
    "NumWebVisitsMonth",
]

NUMERIC_COLUMNS = [
    "ID",
    "Year_Birth",
    "Income",
    "Kidhome",
    "Teenhome",
    "Recency",
    *SPENDING_COLUMNS,
    *PURCHASE_COLUMNS,
    *CAMPAIGN_COLUMNS,
    "Complain",
    "Z_CostContact",
    "Z_Revenue",
    "Response",
]

REQUIRED_COLUMNS = [
    *NUMERIC_COLUMNS,
    "Education",
    "Marital_Status",
    "Dt_Customer",
]

# Rare or meaningless marital status values found in the raw data.
MARITAL_STATUS_MAPPING = {
    "Alone": "Single",
    "Absurd": "Unknown",
    "YOLO": "Unknown",
}

# ID is an identifier and Z_* columns are constant, so they carry no signal.
EXCLUDED_FROM_CORRELATION = ["ID", "Z_CostContact", "Z_Revenue"]

MIN_AGE = 18
MAX_AGE = 100
FALLBACK_REFERENCE_YEAR = 2014


def product_label(column):
    """Turn a spending column into a short label (MntWines -> Wines)."""
    return (
        column.replace("Mnt", "")
        .replace("Products", "")
        .replace("Prods", "")
    )
