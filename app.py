from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Egypt Retail Sales | BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "egypt_retail_sales.csv"


@st.cache_data
def load_sales_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["YearMonth"] = df["Date"].dt.to_period("M").astype(str)
    df["Profit_Margin"] = (df["Profit_EGP"] / df["Revenue_EGP"]) * 100
    return df


df = load_sales_data(DATA_PATH)

# --- Sidebar Filters (OLAP Slice & Dice) ---
st.sidebar.header("Dashboard Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

branches = sorted(df["Branch"].unique())
selected_branches = st.sidebar.multiselect("Branch", branches, default=branches)

categories = sorted(df["Category"].unique())
selected_categories = st.sidebar.multiselect("Category", categories, default=categories)

channels = sorted(df["Channel"].unique())
selected_channels = st.sidebar.multiselect("Sales Channel", channels, default=channels)

# Guard against incomplete date selection or empty filters
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_dt, end_dt = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    st.sidebar.info("Pick both a start and end date to update the charts.")
    st.stop()

filtered = df[
    (df["Date"] >= start_dt)
    & (df["Date"] <= end_dt)
    & (df["Branch"].isin(selected_branches))
    & (df["Category"].isin(selected_categories))
    & (df["Channel"].isin(selected_channels))
]

if filtered.empty:
    st.warning("No records match your current filter selection. Try resetting one of the sidebar filters.")
    st.stop()

# --- Header ---
st.title("Egypt Retail Performance Dashboard")
st.caption(f"Showing {len(filtered):,} transactions from {start_dt.date()} to {end_dt.date()}")

# --- KPI Cards with Context ---
total_rev = filtered["Revenue_EGP"].sum()
total_profit = filtered["Profit_EGP"].sum()
avg_margin = (total_profit / total_rev) * 100
avg_rating = filtered["Customer_Rating"].mean()
roas = total_rev / filtered["Marketing_Spend_EGP"].sum()

TARGET_MARGIN = 24.0
TARGET_RATING = 4.20

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"EGP {total_rev / 1e6:.2f}M", f"{len(filtered):,} orders")
k2.metric("Net Profit", f"EGP {total_profit / 1e6:.2f}M", f"ROAS {roas:.1f}x")
k3.metric(
    "Profit Margin",
    f"{avg_margin:.1f}%",
    f"{avg_margin - TARGET_MARGIN:+.1f} pts vs 24% target",
)
k4.metric(
    "Customer Rating",
    f"{avg_rating:.2f} / 5.0",
    f"{avg_rating - TARGET_RATING:+.2f} vs 4.20 target",
)

# --- Automated Business Insight Callout ---
branch_summary = (
    filtered.groupby("Branch", as_index=False)
    .agg(
        Revenue=("Revenue_EGP", "sum"),
        Profit=("Profit_EGP", "sum"),
        Rating=("Customer_Rating", "mean"),
    )
)
branch_summary["Margin"] = (branch_summary["Profit"] / branch_summary["Revenue"]) * 100

top_branch = branch_summary.sort_values("Revenue", ascending=False).iloc[0]
low_csat_rows = branch_summary[branch_summary["Rating"] < 4.10]

if not low_csat_rows.empty:
    worst = low_csat_rows.sort_values("Rating").iloc[0]
    st.warning(
        f"Attention needed in **{worst['Branch']}**: average rating is **{worst['Rating']:.2f}/5.0** "
        f"with a **{worst['Margin']:.1f}%** profit margin. Top revenue leader is **{top_branch['Branch']}** "
        f"(EGP {top_branch['Revenue'] / 1e6:.2f}M)."
    )
else:
    st.success(
        f"All selected branches meet satisfaction targets. **{top_branch['Branch']}** leads revenue at "
        f"**EGP {top_branch['Revenue'] / 1e6:.2f}M** ({top_branch['Margin']:.1f}% margin)."
    )

st.divider()

# --- Row 1: Dual-Axis Trend + Ranked Category Bar ---
col_left, col_right = st.columns([1.15, 1])

with col_left:
    st.subheader("Monthly Revenue & Profit Margin Trend")
    monthly = (
        filtered.groupby("YearMonth", as_index=False)
        .agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
        .sort_values("YearMonth")
    )
    monthly["Margin"] = (monthly["Profit"] / monthly["Revenue"]) * 100

    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    fig_trend.add_trace(
        go.Bar(
            x=monthly["YearMonth"],
            y=monthly["Revenue"],
            name="Revenue (EGP)",
            marker_color="#2563eb",
        ),
        secondary_y=False,
    )
    fig_trend.add_trace(
        go.Scatter(
            x=monthly["YearMonth"],
            y=monthly["Margin"],
            name="Margin %",
            mode="lines+markers",
            line=dict(color="#10b981", width=2.5),
        ),
        secondary_y=True,
    )
    fig_trend.update_layout(
        hovermode="x unified",
        margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", y=1.12),
        height=360,
    )
    fig_trend.update_yaxes(title_text="Revenue (EGP)", secondary_y=False)
    fig_trend.update_yaxes(title_text="Margin (%)", secondary_y=True)
    st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    st.subheader("Category Revenue & Margin")
    cat_df = (
        filtered.groupby("Category", as_index=False)
        .agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
        .sort_values("Revenue")
    )
    cat_df["Margin"] = (cat_df["Profit"] / cat_df["Revenue"]) * 100

    fig_bar = px.bar(
        cat_df,
        x="Revenue",
        y="Category",
        orientation="h",
        color="Margin",
        color_continuous_scale="Tealgrn",
        text_auto=".3s",
    )
    fig_bar.update_layout(
        margin=dict(l=10, r=10, t=20, b=10),
        height=360,
        coloraxis_colorbar_title="Margin %",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# --- Row 2: Marketing Spend vs Revenue Bubble Scatter + Channel Donut ---
col_b1, col_b2 = st.columns([1.25, 0.9])

with col_b1:
    st.subheader("Marketing Spend vs. Revenue by Segment")
    seg_df = (
        filtered.groupby(["Branch", "Category"], as_index=False)
        .agg(
            Spend=("Marketing_Spend_EGP", "sum"),
            Revenue=("Revenue_EGP", "sum"),
            Profit=("Profit_EGP", "sum"),
        )
    )
    fig_scatter = px.scatter(
        seg_df,
        x="Spend",
        y="Revenue",
        size="Profit",
        color="Category",
        hover_name="Branch",
        trendline="ols",
    )
    fig_scatter.update_layout(
        xaxis_title="Marketing Spend (EGP)",
        yaxis_title="Revenue (EGP)",
        margin=dict(l=10, r=10, t=20, b=10),
        height=360,
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with col_b2:
    st.subheader("Revenue Share by Channel")
    ch_df = filtered.groupby("Channel", as_index=False)["Revenue_EGP"].sum()
    fig_donut = px.pie(
        ch_df,
        names="Channel",
        values="Revenue_EGP",
        hole=0.52,
    )
    fig_donut.update_layout(
        margin=dict(l=10, r=10, t=20, b=10),
        height=360,
    )
    st.plotly_chart(fig_donut, use_container_width=True)

# --- Executive Branch Scorecard & CSV Export ---
st.subheader("Branch Scorecard")
monthly_series = (
    filtered.groupby(["Branch", "YearMonth"], as_index=False)["Revenue_EGP"]
    .sum()
    .sort_values("YearMonth")
    .groupby("Branch")["Revenue_EGP"]
    .apply(list)
    .reset_index(name="Monthly_Trend")
)

scorecard = branch_summary.merge(monthly_series, on="Branch").sort_values("Revenue", ascending=False)
scorecard["Revenue_M"] = scorecard["Revenue"] / 1e6

st.dataframe(
    scorecard[["Branch", "Revenue_M", "Margin", "Rating", "Monthly_Trend"]],
    use_container_width=True,
    hide_index=True,
    column_config={
        "Revenue_M": st.column_config.ProgressColumn(
            "Revenue (EGP M)",
            format="EGP %.2fM",
            min_value=0,
            max_value=float(scorecard["Revenue_M"].max() * 1.1),
        ),
        "Margin": st.column_config.NumberColumn("Profit Margin", format="%.1f%%"),
        "Rating": st.column_config.NumberColumn("CSAT", format="%.2f / 5"),
        "Monthly_Trend": st.column_config.LineChartColumn("Monthly Trend"),
    },
)

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Filtered Data (CSV)",
    data=csv_bytes,
    file_name="filtered_retail_sales.csv",
    mime="text/csv",
)
