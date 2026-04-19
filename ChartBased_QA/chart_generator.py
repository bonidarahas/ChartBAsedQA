import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(BASE_DIR, "charts")


def setup_charts_dir():
    os.makedirs(CHARTS_DIR, exist_ok=True)


def sales_by_region(df):
    data = df.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(data.index, data.values, color="#4C72B0")
    ax.set_title("Total Sales by Region", fontsize=14, fontweight="bold")
    ax.set_xlabel("Region")
    ax.set_ylabel("Sales ($)")
    for bar, val in zip(bars, data.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5000,
                f"${val:,.0f}", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "sales_by_region.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def profit_by_category(df):
    data = df.groupby("Category")["Profit"].sum().sort_values(ascending=False)
    colors = ["#2ca02c" if v > 0 else "#d62728" for v in data.values]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(data.index, data.values, color=colors)
    ax.set_title("Total Profit by Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("Category")
    ax.set_ylabel("Profit ($)")
    for bar, val in zip(bars, data.values):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + (2000 if val > 0 else -8000),
                f"${val:,.0f}", ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "profit_by_category.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def yearly_sales_trend(df):
    df["Year"] = df["Order.Date"].dt.year
    data = df.groupby("Year")["Sales"].sum()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(data.index, data.values, marker="o", color="#4C72B0", linewidth=2, markersize=7)
    ax.fill_between(data.index, data.values, alpha=0.1, color="#4C72B0")
    ax.set_title("Yearly Sales Trend", fontsize=14, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Sales ($)")
    ax.set_xticks(data.index)
    for x, y in zip(data.index, data.values):
        ax.text(x, y + 5000, f"${y:,.0f}", ha="center", fontsize=8)
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "yearly_sales_trend.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def sales_by_segment(df):
    data = df.groupby("Segment")["Sales"].sum()
    colors = ["#4C72B0", "#DD8452", "#55A868"]
    fig, ax = plt.subplots(figsize=(7, 6))
    wedges, texts, autotexts = ax.pie(
        data.values, labels=data.index, autopct="%1.1f%%",
        colors=colors, startangle=140
    )
    ax.set_title("Sales by Customer Segment", fontsize=14, fontweight="bold")
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "sales_by_segment.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def top_subcategories_profit(df):
    data = df.groupby("Sub.Category")["Profit"].sum().sort_values(ascending=True)
    colors = ["#d62728" if v < 0 else "#2ca02c" for v in data.values]
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(data.index, data.values, color=colors)
    ax.set_title("Profit by Sub-Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("Profit ($)")
    ax.axvline(0, color="black", linewidth=0.8)
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "profit_by_subcategory.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def monthly_sales_trend(df):
    df["YearMonth"] = df["Order.Date"].dt.to_period("M")
    data = df.groupby("YearMonth")["Sales"].sum()
    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(range(len(data)), data.values, color="#4C72B0", linewidth=1.5)
    ax.set_title("Monthly Sales Trend", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales ($)")
    tick_positions = list(range(0, len(data), 6))
    ax.set_xticks(tick_positions)
    ax.set_xticklabels([str(data.index[i]) for i in tick_positions], rotation=45, ha="right")
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "monthly_sales_trend.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def sales_by_market(df):
    data = df.groupby("Market")["Sales"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(data.index, data.values, color="#9467bd")
    ax.set_title("Total Sales by Market", fontsize=14, fontweight="bold")
    ax.set_xlabel("Market")
    ax.set_ylabel("Sales ($)")
    for bar, val in zip(bars, data.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5000,
                f"${val:,.0f}", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, "sales_by_market.png")
    plt.savefig(path)
    plt.close()
    print(f"Saved: {path}")
    return path


def generate_all_charts(df):
    setup_charts_dir()
    print("\nGenerating charts...")
    charts = {
        "sales_by_region": sales_by_region(df),
        "profit_by_category": profit_by_category(df),
        "yearly_sales_trend": yearly_sales_trend(df),
        "sales_by_segment": sales_by_segment(df),
        "profit_by_subcategory": top_subcategories_profit(df),
        "monthly_sales_trend": monthly_sales_trend(df),
        "sales_by_market": sales_by_market(df),
    }
    print(f"\nAll {len(charts)} charts saved to: {CHARTS_DIR}\n")
    return charts
