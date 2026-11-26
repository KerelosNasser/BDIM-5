# Egypt Retail Performance BI Dashboard

Interactive Business Intelligence dashboard built with **Streamlit**, **Plotly**, and **Pandas** for BIDM Assignment 3.

**Live App:** `https://your-app-name.streamlit.app` *(replace after deploying on Streamlit Community Cloud)*

## What It Does
- **OLAP Filtering:** Slice and dice transactions by date range, branch, product category, and sales channel.
- **Executive KPIs:** Tracks total revenue, net profit, profit margin vs. the 24% target, and customer satisfaction ratings.
- **Interactive Visuals:**
  - Dual-axis monthly revenue and profit margin trend chart
  - Ranked product category bar chart colored by margin %
  - Marketing spend vs. revenue bubble scatter with OLS trendline
  - Channel revenue share donut chart and branch scorecard with inline sparklines
- **Data Export:** Download any filtered slice directly as a CSV file.

## Key Findings from the Dataset
1. **Cairo drives top-line volume**, generating the highest overall revenue across both Online and In-Store channels.
2. **Beauty & Care and Fashion deliver the strongest margins** (36%–42%), outperforming high-volume Electronics in profitability per EGP sold.
3. **Giza Electronics dipped in Q1 2026**, showing lower ratings (3.62/5) and compressed margins (~14.5%), pointing to a clear need for supplier and warranty review.

## Run Locally
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Project Structure
```text
├── app.py                     # Main Streamlit BI dashboard
├── data/
│   └── egypt_retail_sales.csv # Retail sales dataset (2025–2026)
├── .streamlit/
│   └── config.toml            # Custom dark theme
├── requirements.txt           # Python dependencies
├── .gitignore                 # Excludes .venv, cache, and secrets
└── README.md
```
