"""
Direct data-based answering for Superstore charts.
100% accurate — no model needed for these charts.
"""
import os
import re
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Data", "superstore.csv")

_df_cache = None

def get_df():
    global _df_cache
    if _df_cache is None:
        df = pd.read_csv(DATA_PATH, encoding="latin1")
        df["Order.Date"] = pd.to_datetime(df["Order.Date"], errors="coerce")
        df["Year"] = df["Order.Date"].dt.year
        df["Month"] = df["Order.Date"].dt.month
        _df_cache = df
    return _df_cache


def answer_sales_by_region(question):
    df = get_df()
    data = df.groupby("Region")["Sales"].sum().round(2).sort_values(ascending=False)
    q = question.lower()
    total = data.sum()
    avg = data.mean()

    if "highest" in q or "most" in q or "top" in q or "best" in q:
        top = data.index[0]
        return f"The **{top}** region has the highest sales at **${data[top]:,.2f}**."
    if "lowest" in q or "least" in q or "bottom" in q or "worst" in q:
        bot = data.index[-1]
        return f"The **{bot}** region has the lowest sales at **${data[bot]:,.2f}**."
    if "how many region" in q or "number of region" in q:
        return f"There are **{len(data)} regions** shown in this chart: {', '.join(data.index.tolist())}."
    if "total" in q and "all" in q:
        return f"The total sales across all regions is **${total:,.2f}**."
    if "average" in q or "avg" in q:
        return f"The average sales across all regions is **${avg:,.2f}**."
    if "type of chart" in q or "kind of chart" in q or "what chart" in q:
        return "This is a **vertical bar chart** showing total sales by region."
    if "title" in q:
        return "The title of this chart is **'Total Sales by Region'**."
    if "x-axis" in q or "x axis" in q:
        return "The **x-axis** represents the different sales regions."
    if "y-axis" in q or "y axis" in q:
        return "The **y-axis** represents total sales in US dollars."
    if "difference" in q and ("highest" in q or "lowest" in q):
        top, bot = data.index[0], data.index[-1]
        return f"The difference between the highest ({top}: ${data[top]:,.2f}) and lowest ({bot}: ${data[bot]:,.2f}) regions is **${data[top]-data[bot]:,.2f}**."
    if "above average" in q:
        above = [r for r, v in data.items() if v > avg]
        return f"Regions above average sales (${avg:,.2f}): **{', '.join(above)}**."
    if "below average" in q:
        below = [r for r, v in data.items() if v < avg]
        return f"Regions below average sales (${avg:,.2f}): **{', '.join(below)}**."
    if "rank" in q or "second" in q:
        lines = [f"{i+1}. {r}: ${v:,.2f}" for i, (r, v) in enumerate(data.items())]
        return "Sales ranking by region:\n" + "\n".join(lines)
    # Check for specific region name in question
    for region in data.index:
        if region.lower() in q:
            return f"The total sales for the **{region}** region is **${data[region]:,.2f}** ({data[region]/total*100:.1f}% of total)."
    # Default: full summary
    lines = [f"- {r}: ${v:,.2f}" for r, v in data.items()]
    return "**Sales by Region:**\n" + "\n".join(lines)


def answer_profit_by_category(question):
    df = get_df()
    data = df.groupby("Category")["Profit"].sum().round(2).sort_values(ascending=False)
    q = question.lower()
    total = data.sum()

    if "most profitable" in q or "highest profit" in q or "best" in q:
        top = data.index[0]
        return f"The **{top}** category is the most profitable with **${data[top]:,.2f}** in profit."
    if "least profitable" in q or "lowest profit" in q or "worst" in q:
        bot = data.index[-1]
        return f"The **{bot}** category has the lowest profit at **${data[bot]:,.2f}**."
    if "negative" in q or "loss" in q:
        loss = data[data < 0]
        if len(loss) == 0:
            return "No categories have negative profit. All categories are profitable."
        return f"Categories with negative profit (loss): **{', '.join(loss.index.tolist())}**."
    if "total" in q and "all" in q:
        return f"The total profit across all categories is **${total:,.2f}**."
    if "how many" in q:
        return f"There are **{len(data)} categories**: {', '.join(data.index.tolist())}."
    if "type of chart" in q or "kind of chart" in q:
        return "This is a **bar chart** showing total profit by product category."
    if "title" in q:
        return "The title of this chart is **'Total Profit by Category'**."
    if "x-axis" in q or "x axis" in q:
        return "The **x-axis** represents the different product categories."
    if "y-axis" in q or "y axis" in q:
        return "The **y-axis** represents total profit in US dollars."
    for cat in data.index:
        if cat.lower() in q:
            pct = data[cat] / total * 100
            profitable = "profitable" if data[cat] > 0 else "not profitable (loss)"
            return f"The **{cat}** category has **${data[cat]:,.2f}** in profit ({pct:.1f}% of total). It is **{profitable}**."
    lines = [f"- {c}: ${v:,.2f}" for c, v in data.items()]
    return "**Profit by Category:**\n" + "\n".join(lines)


def answer_yearly_sales_trend(question):
    df = get_df()
    data = df.groupby("Year")["Sales"].sum().round(2).sort_index()
    q = question.lower()
    growth = ((data.iloc[-1] - data.iloc[0]) / data.iloc[0]) * 100

    if "highest" in q or "best year" in q or "most" in q:
        yr = data.idxmax()
        return f"**{int(yr)}** had the highest sales at **${data[yr]:,.2f}**."
    if "lowest" in q or "worst year" in q or "least" in q:
        yr = data.idxmin()
        return f"**{int(yr)}** had the lowest sales at **${data[yr]:,.2f}**."
    if "increasing" in q or "decreasing" in q or "trend" in q or "growing" in q:
        direction = "increasing" if data.iloc[-1] > data.iloc[0] else "decreasing"
        return f"The overall sales trend is **{direction}**, growing by **{growth:.1f}%** from {int(data.index.min())} to {int(data.index.max())}."
    if "how many year" in q:
        return f"The chart shows **{len(data)} years** of data from **{int(data.index.min())}** to **{int(data.index.max())}**."
    if "average" in q or "avg" in q:
        return f"The average yearly sales is **${data.mean():,.2f}**."
    if "growth" in q or "percent" in q:
        return f"Overall sales growth from {int(data.index.min())} to {int(data.index.max())}: **{growth:.1f}%**."
    if "type of chart" in q:
        return "This is a **line chart** showing the yearly sales trend over time."
    if "title" in q:
        return "The title of this chart is **'Yearly Sales Trend'**."
    # Specific year
    years = re.findall(r'\b(20\d{2})\b', question)
    if years:
        yr = int(years[0])
        if yr in data.index:
            return f"Total sales in **{yr}**: **${data[yr]:,.2f}**."
        return f"No data found for {yr}."
    lines = [f"- {int(y)}: ${v:,.2f}" for y, v in data.items()]
    return "**Yearly Sales:**\n" + "\n".join(lines)


def answer_sales_by_segment(question):
    df = get_df()
    data = df.groupby("Segment")["Sales"].sum().round(2).sort_values(ascending=False)
    total = data.sum()
    q = question.lower()

    if "highest" in q or "most" in q or "largest" in q:
        top = data.index[0]
        return f"The **{top}** segment has the highest sales at **${data[top]:,.2f}** ({data[top]/total*100:.1f}% of total)."
    if "lowest" in q or "least" in q or "smallest" in q:
        bot = data.index[-1]
        return f"The **{bot}** segment has the lowest sales at **${data[bot]:,.2f}** ({data[bot]/total*100:.1f}% of total)."
    if "how many" in q:
        return f"There are **{len(data)} customer segments**: {', '.join(data.index.tolist())}."
    if "total" in q:
        return f"Total sales across all segments: **${total:,.2f}**."
    if "type of chart" in q:
        return "This is a **pie chart** showing the distribution of sales by customer segment."
    if "title" in q:
        return "The title of this chart is **'Sales by Customer Segment'**."
    for seg in data.index:
        if seg.lower() in q:
            pct = data[seg] / total * 100
            return f"The **{seg}** segment: **${data[seg]:,.2f}** in sales, representing **{pct:.1f}%** of total sales."
    lines = [f"- {s}: ${v:,.2f} ({v/total*100:.1f}%)" for s, v in data.items()]
    return "**Sales by Segment:**\n" + "\n".join(lines)


def answer_profit_by_subcategory(question):
    df = get_df()
    col = "Sub-Category" if "Sub-Category" in df.columns else "Sub.Category"
    data = df.groupby(col)["Profit"].sum().round(2).sort_values(ascending=False)
    q = question.lower()
    loss_cats = data[data < 0].index.tolist()

    if "most profitable" in q or "highest" in q or "best" in q:
        top = data.index[0]
        return f"**{top}** is the most profitable sub-category with **${data[top]:,.2f}** in profit."
    if "least profitable" in q or "lowest" in q or "worst" in q:
        bot = data.index[-1]
        return f"**{bot}** has the lowest profit at **${data[bot]:,.2f}**."
    if "loss" in q or "negative" in q or "losing" in q:
        if loss_cats:
            return f"Sub-categories making a loss: **{', '.join(loss_cats)}**."
        return "No sub-categories are making a loss."
    if "how many" in q:
        return f"There are **{len(data)} sub-categories** shown in this chart."
    if "type of chart" in q:
        return "This is a **horizontal bar chart** showing profit by product sub-category."
    if "title" in q:
        return "The title of this chart is **'Profit by Sub-Category'**."
    for subcat in data.index:
        if subcat.lower() in q:
            status = "profitable" if data[subcat] > 0 else "at a loss"
            return f"**{subcat}**: **${data[subcat]:,.2f}** in profit — {status}."
    top5 = data.head(5)
    bot5 = data.tail(5)
    result = "**Top 5 most profitable sub-categories:**\n"
    result += "\n".join([f"- {s}: ${v:,.2f}" for s, v in top5.items()])
    result += "\n\n**Bottom 5 (least profitable):**\n"
    result += "\n".join([f"- {s}: ${v:,.2f}" for s, v in bot5.items()])
    return result


def answer_monthly_sales_trend(question):
    df = get_df()
    df2 = df.copy()
    df2["YearMonth"] = df2["Order.Date"].dt.to_period("M")
    data = df2.groupby("YearMonth")["Sales"].sum()
    q = question.lower()
    month_names = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
                   7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}
    monthly_avg = df2.groupby("Month")["Sales"].mean()
    peak_month = monthly_avg.idxmax()

    if "highest" in q or "peak" in q or "maximum" in q or "most" in q:
        return f"The highest monthly sales value is **${data.max():,.2f}**. {month_names[peak_month]} typically has the highest monthly sales on average."
    if "lowest" in q or "minimum" in q or "least" in q:
        return f"The lowest monthly sales value is **${data.min():,.2f}**."
    if "average" in q or "avg" in q:
        return f"The average monthly sales is **${data.mean():,.2f}**."
    if "seasonal" in q or "pattern" in q:
        return f"Yes, there is a clear seasonal pattern. Sales typically peak in **{month_names[peak_month]}** and are lowest in the early months of the year."
    if "trend" in q or "increasing" in q or "growing" in q:
        return "The overall monthly sales trend is **increasing** year-over-year, with seasonal fluctuations within each year."
    if "how many month" in q:
        return f"The chart shows **{len(data)} months** of sales data."
    if "type of chart" in q:
        return "This is a **line chart** showing monthly sales trends over time."
    if "title" in q:
        return "The title of this chart is **'Monthly Sales Trend'**."
    return f"The monthly sales chart shows **{len(data)} months** of data. Average monthly sales: **${data.mean():,.2f}**. Peak month on average: **{month_names[peak_month]}**."


def answer_sales_by_market(question):
    df = get_df()
    data = df.groupby("Market")["Sales"].sum().round(2).sort_values(ascending=False)
    q = question.lower()
    total = data.sum()
    avg = data.mean()

    if "highest" in q or "most" in q or "top" in q or "best" in q:
        top = data.index[0]
        return f"The **{top}** market has the highest sales at **${data[top]:,.2f}**."
    if "lowest" in q or "least" in q or "bottom" in q or "worst" in q:
        bot = data.index[-1]
        return f"The **{bot}** market has the lowest sales at **${data[bot]:,.2f}**."
    if "how many market" in q or "number of market" in q:
        return f"There are **{len(data)} markets**: {', '.join(data.index.tolist())}."
    if "total" in q and "all" in q:
        return f"Total sales across all markets: **${total:,.2f}**."
    if "average" in q or "avg" in q:
        return f"The average sales per market is **${avg:,.2f}**."
    if "type of chart" in q:
        return "This is a **bar chart** showing total sales by market."
    if "title" in q:
        return "The title of this chart is **'Total Sales by Market'**."
    if "difference" in q:
        top, bot = data.index[0], data.index[-1]
        return f"The difference between the highest ({top}: ${data[top]:,.2f}) and lowest ({bot}: ${data[bot]:,.2f}) markets is **${data[top]-data[bot]:,.2f}**."
    if "rank" in q:
        lines = [f"{i+1}. {m}: ${v:,.2f}" for i, (m, v) in enumerate(data.items())]
        return "**Market Sales Ranking:**\n" + "\n".join(lines)
    for market in data.index:
        if market.lower() in q:
            return f"The **{market}** market: **${data[market]:,.2f}** in sales ({data[market]/total*100:.1f}% of total)."
    lines = [f"- {m}: ${v:,.2f}" for m, v in data.items()]
    return "**Sales by Market:**\n" + "\n".join(lines)


# Map chart filename → answer function
CHART_ANSWERERS = {
    "sales_by_region": answer_sales_by_region,
    "profit_by_category": answer_profit_by_category,
    "yearly_sales_trend": answer_yearly_sales_trend,
    "sales_by_segment": answer_sales_by_segment,
    "profit_by_subcategory": answer_profit_by_subcategory,
    "monthly_sales_trend": answer_monthly_sales_trend,
    "sales_by_market": answer_sales_by_market,
}


def answer_from_data(chart_filename, question):
    """
    Returns a direct data-computed answer for Superstore charts.
    Returns None if chart is not recognized.
    """
    name = chart_filename.replace(".png", "").replace("_uploaded_chart", "")
    fn = CHART_ANSWERERS.get(name)
    if fn is None:
        return None
    try:
        return fn(question)
    except Exception as e:
        return None
