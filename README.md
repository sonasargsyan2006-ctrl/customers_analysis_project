# Customer Personality Analysis

A Python data analysis pipeline that loads, cleans, analyzes and visualizes
real-world marketing campaign data, built with an object-oriented design.

**Course:** Machine Learning Engineer — Group Project (ACA)
**Team:** Siranush Arakelyan, Sona Sargsyan, Tatev Terteryan

## Problem and Goal

A retail company runs the same marketing campaigns for all customers, but
only about 15% of them respond. The goal of this project is to understand
who the customers are, what drives their spending and who responds to
campaigns, so that marketing can be targeted better.

## Dataset

- **Source:** [Customer Personality Analysis (Kaggle)](https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis)
- **File:** `data/marketing_campaign.csv` (tab-separated)
- **Size:** 2,240 customers, 29 columns (categorical and numerical)
- **Column groups:** customer profile (age, education, marital status,
  income, children), product spending (wine, fruits, meat, fish, sweets,
  gold), campaign responses and purchase channels (web, catalog, store).

## Project Structure

```
Customer_Analysis_Project/
├── data/
│   └── marketing_campaign.csv   # raw dataset
├── src/
│   ├── __init__.py
│   ├── config.py                # column groups, limits, mappings
│   ├── cleaning.py              # reusable cleaning functions
│   ├── features.py              # feature engineering
│   ├── dataset.py               # Dataset class (load -> clean -> save)
│   ├── analysis.py              # Analyzer class (8 analyses)
│   └── visualization.py         # Visualizer class (7 plots)
├── main.py                      # entry point of the pipeline
├── requirements.txt
├── .gitignore
└── README.md
```

Files created by running the pipeline (ignored by git):

- `data/cleaned_marketing_campaign.csv` – cleaned dataset
- `data/cleaning_report.json` – what was changed during cleaning
- `outputs/plots/*.png` – the 7 plots

## Installation and Usage

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Pipeline

### 1. Preprocessing (`Dataset`)

1. Load the tab-separated CSV and check that all required columns exist.
2. Convert `Dt_Customer` to datetime and numeric columns to numbers.
3. Remove exact duplicate rows and duplicate IDs.
4. Fill 24 missing `Income` values with the median of each education group.
5. Standardize categories (`Alone` → `Single`, `Absurd`/`YOLO` → `Unknown`).
6. Remove 3 customers older than 100 and 8 income outliers (IQR method).
7. Create new features: `Age`, `TotalSpending`, `TotalChildren`,
   `TotalCampaignsAccepted`.
8. Validate the result (PASS/FAIL checks) and save a JSON report.

Result: **2,240 → 2,229 rows**, 29 → 33 columns, 0 missing values.

### 2. Analysis (`Analyzer`)

| Technique | Method |
|---|---|
| Statistical summary | `statistical_summary()` |
| Grouping and aggregation | `group_by_education()`, `spending_by_marital_status()`, `spending_by_product()`, `spending_by_children()` |
| Correlation analysis | `correlation_analysis()` (Pearson) |
| Campaign response | `campaign_response_analysis()` |
| Ranking | `top_spending_customers()` |

### 3. Visualization (`Visualizer`)

| Plot | Type |
|---|---|
| Income distribution | Distribution (histogram + KDE) |
| Spending by marital status | Categorical (bar) |
| Income vs spending | Relationship (scatter) |
| Correlation heatmap | Relationship (heatmap) |
| Campaign response by education | Categorical (bar) |
| Spending share by product | Categorical (bar) |
| Spending by number of children | Distribution by category (box plot) |

## Key Results

- Income is strongly related to spending (r = 0.82; only 0.66 before
  removing outliers).
- Wines (50.4%) and meat (27.3%) make up about 78% of all spending.
- Customers without children spend 2.3× more than customers with one child
  and respond best to campaigns (26.7%).
- Response rate grows with education: PhD 21.0% vs Basic 3.7%.
- Catalog and store buyers spend more than frequent website visitors.



