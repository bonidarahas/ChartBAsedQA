import os
import json
import pandas as pd
from chart_generator import generate_all_charts

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(BASE_DIR, "charts")


def qa_for_sales_by_region(df):
    data = df.groupby("Region")["Sales"].sum().round(2).sort_values(ascending=False)
    top = data.index[0]
    bottom = data.index[-1]
    avg = data.mean()
    above_avg = [r for r, v in data.items() if v > avg]
    below_avg = [r for r, v in data.items() if v < avg]

    pairs = [
        {"question": "Which region has the highest sales?",
         "answer": f"The {top} region has the highest sales at ${data[top]:,.2f}."},
        {"question": "Which region has the lowest sales?",
         "answer": f"The {bottom} region has the lowest sales at ${data[bottom]:,.2f}."},
        {"question": "What type of chart is this?",
         "answer": "This is a bar chart showing total sales by region."},
        {"question": "How many regions are shown in this chart?",
         "answer": f"There are {len(data)} regions shown in this chart."},
        {"question": "What does the x-axis represent?",
         "answer": "The x-axis represents the different sales regions."},
        {"question": "What does the y-axis represent?",
         "answer": "The y-axis represents total sales in US dollars."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Total Sales by Region'."},
        {"question": "What is the average sales across all regions?",
         "answer": f"The average sales across all regions is ${avg:,.2f}."},
        {"question": "Which regions are above average in sales?",
         "answer": f"The regions above average sales are: {', '.join(above_avg)}."},
        {"question": "Which regions are below average in sales?",
         "answer": f"The regions below average sales are: {', '.join(below_avg)}."},
        {"question": "What is the difference in sales between the highest and lowest regions?",
         "answer": f"The difference in sales between the highest ({top}) and lowest ({bottom}) regions is ${data[top] - data[bottom]:,.2f}."},
        {"question": "What is the total sales across all regions?",
         "answer": f"The total sales across all regions is ${data.sum():,.2f}."},
        {"question": "Is this a horizontal or vertical bar chart?",
         "answer": "This is a vertical bar chart."},
        {"question": "What color are the bars in this chart?",
         "answer": "The bars in this chart are blue."},
        {"question": "Which two regions have the highest sales?",
         "answer": f"The two regions with the highest sales are {data.index[0]} (${data.iloc[0]:,.2f}) and {data.index[1]} (${data.iloc[1]:,.2f})."},
    ]
    for region, sales in data.items():
        pairs.append({
            "question": f"What is the total sales for the {region} region?",
            "answer": f"The total sales for the {region} region is ${sales:,.2f}."
        })
        pairs.append({
            "question": f"How does the {region} region compare to the average?",
            "answer": f"The {region} region has ${sales:,.2f} in sales, which is {'above' if sales > avg else 'below'} the average of ${avg:,.2f}."
        })
    return pairs


def qa_for_profit_by_category(df):
    data = df.groupby("Category")["Profit"].sum().round(2).sort_values(ascending=False)
    top = data.index[0]
    bottom = data.index[-1]
    loss_cats = data[data < 0].index.tolist()
    total_profit = data.sum()

    pairs = [
        {"question": "Which category is the most profitable?",
         "answer": f"The {top} category is the most profitable with ${data[top]:,.2f} in profit."},
        {"question": "Which category has the lowest profit?",
         "answer": f"The {bottom} category has the lowest profit at ${data[bottom]:,.2f}."},
        {"question": "What type of chart is this?",
         "answer": "This is a bar chart showing total profit by product category."},
        {"question": "Are there any categories with negative profit?",
         "answer": f"{'Yes' if loss_cats else 'No'}, " +
                   (f"{', '.join(loss_cats)} {'has' if len(loss_cats) == 1 else 'have'} negative profit."
                    if loss_cats else "all categories have positive profit.")},
        {"question": "How many categories are shown?",
         "answer": f"There are {len(data)} categories shown in this chart."},
        {"question": "What is the total profit across all categories?",
         "answer": f"The total profit across all categories is ${total_profit:,.2f}."},
        {"question": "What does this chart show?",
         "answer": "This chart shows the total profit earned by each product category."},
        {"question": "What does the y-axis represent?",
         "answer": "The y-axis represents total profit in US dollars."},
        {"question": "What does the x-axis represent?",
         "answer": "The x-axis represents the different product categories."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Total Profit by Category'."},
        {"question": "Which category contributes the most to overall profit?",
         "answer": f"The {top} category contributes the most to overall profit at ${data[top]:,.2f}, which is {data[top]/total_profit*100:.1f}% of total profit."},
    ]
    for cat, profit in data.items():
        pairs.append({
            "question": f"What is the total profit for the {cat} category?",
            "answer": f"The total profit for the {cat} category is ${profit:,.2f}."
        })
        pairs.append({
            "question": f"What percentage of total profit does {cat} represent?",
            "answer": f"The {cat} category represents {profit/total_profit*100:.1f}% of total profit."
        })
        pairs.append({
            "question": f"Is the {cat} category profitable?",
            "answer": f"{'Yes' if profit > 0 else 'No'}, the {cat} category {'is profitable' if profit > 0 else 'is not profitable'} with ${profit:,.2f} in {'profit' if profit > 0 else 'loss'}."
        })
    return pairs


def qa_for_yearly_sales_trend(df):
    df["Year"] = df["Order.Date"].dt.year
    data = df.groupby("Year")["Sales"].sum().round(2)
    best_year = data.idxmax()
    worst_year = data.idxmin()
    growth = ((data.iloc[-1] - data.iloc[0]) / data.iloc[0]) * 100

    pairs = [
        {"question": "What type of chart is this?",
         "answer": "This is a line chart showing the yearly sales trend over time."},
        {"question": "Which year had the highest sales?",
         "answer": f"{best_year} had the highest sales at ${data[best_year]:,.2f}."},
        {"question": "Which year had the lowest sales?",
         "answer": f"{worst_year} had the lowest sales at ${data[worst_year]:,.2f}."},
        {"question": "Is the overall sales trend increasing or decreasing?",
         "answer": f"The overall sales trend is {'increasing' if data.iloc[-1] > data.iloc[0] else 'decreasing'} over the years."},
        {"question": "How many years of data are shown?",
         "answer": f"The chart shows {len(data)} years of sales data from {data.index.min()} to {data.index.max()}."},
        {"question": "What does the x-axis represent?",
         "answer": "The x-axis represents the year."},
        {"question": "What does the y-axis represent?",
         "answer": "The y-axis represents total sales in US dollars."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Yearly Sales Trend'."},
        {"question": "What is the overall sales growth from first to last year?",
         "answer": f"The overall sales growth from {data.index.min()} to {data.index.max()} is {growth:.1f}%."},
        {"question": "What was the first year in the dataset?",
         "answer": f"The first year in the dataset is {data.index.min()} with ${data.iloc[0]:,.2f} in sales."},
        {"question": "What was the most recent year in the dataset?",
         "answer": f"The most recent year in the dataset is {data.index.max()} with ${data.iloc[-1]:,.2f} in sales."},
        {"question": "What is the average yearly sales?",
         "answer": f"The average yearly sales is ${data.mean():,.2f}."},
        {"question": "Does the chart show consistent growth every year?",
         "answer": f"{'Yes' if all(data.diff().dropna() > 0) else 'No'}, the chart {'shows' if all(data.diff().dropna() > 0) else 'does not show'} consistent growth every year."},
    ]
    for year, sales in data.items():
        pairs.append({
            "question": f"What were the total sales in {year}?",
            "answer": f"The total sales in {year} were ${sales:,.2f}."
        })
    return pairs


def qa_for_sales_by_segment(df):
    data = df.groupby("Segment")["Sales"].sum().round(2)
    total = data.sum()
    top = data.idxmax()
    bottom = data.idxmin()

    pairs = [
        {"question": "What type of chart is this?",
         "answer": "This is a pie chart showing the distribution of sales by customer segment."},
        {"question": "Which segment has the highest sales?",
         "answer": f"The {top} segment has the highest sales at ${data[top]:,.2f}."},
        {"question": "Which segment has the lowest sales?",
         "answer": f"The {bottom} segment has the lowest sales at ${data[bottom]:,.2f}."},
        {"question": "How many segments are shown in this chart?",
         "answer": f"There are {len(data)} customer segments shown in this chart."},
        {"question": "What is the total sales across all segments?",
         "answer": f"The total sales across all segments is ${total:,.2f}."},
        {"question": "What does this chart show?",
         "answer": "This pie chart shows how total sales are distributed across different customer segments."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Sales by Customer Segment'."},
        {"question": "What are the names of the customer segments?",
         "answer": f"The customer segments are: {', '.join(data.index.tolist())}."},
        {"question": "Which segment represents the smallest share of sales?",
         "answer": f"The {bottom} segment represents the smallest share of sales at {data[bottom]/total*100:.1f}%."},
    ]
    for seg, sales in data.items():
        pct = sales / total * 100
        pairs.append({
            "question": f"What percentage of total sales does the {seg} segment represent?",
            "answer": f"The {seg} segment represents {pct:.1f}% of total sales."
        })
        pairs.append({
            "question": f"What is the total sales for the {seg} segment?",
            "answer": f"The total sales for the {seg} segment is ${sales:,.2f}."
        })
        pairs.append({
            "question": f"Is the {seg} segment the largest segment?",
            "answer": f"{'Yes' if seg == top else 'No'}, the {seg} segment is {'the largest' if seg == top else 'not the largest'} segment."
        })
    return pairs


def qa_for_profit_by_subcategory(df):
    col = "Sub-Category" if "Sub-Category" in df.columns else "Sub.Category"
    data = df.groupby(col)["Profit"].sum().round(2).sort_values()
    top = data.idxmax()
    bottom = data.idxmin()
    loss_cats = data[data < 0].index.tolist()
    profit_cats = data[data > 0].index.tolist()

    pairs = [
        {"question": "What type of chart is this?",
         "answer": "This is a horizontal bar chart showing profit by product sub-category."},
        {"question": "Which sub-category is the most profitable?",
         "answer": f"{top} is the most profitable sub-category with ${data[top]:,.2f} in profit."},
        {"question": "Which sub-category has the lowest profit?",
         "answer": f"{bottom} has the lowest profit at ${data[bottom]:,.2f}."},
        {"question": "Which sub-categories are making a loss?",
         "answer": f"The sub-categories making a loss are: {', '.join(loss_cats)}." if loss_cats else "No sub-categories are making a loss."},
        {"question": "How many sub-categories are shown?",
         "answer": f"There are {len(data)} sub-categories shown in this chart."},
        {"question": "How many sub-categories are profitable?",
         "answer": f"{len(profit_cats)} out of {len(data)} sub-categories are profitable."},
        {"question": "How many sub-categories are making a loss?",
         "answer": f"{len(loss_cats)} sub-categories are making a loss." if loss_cats else "No sub-categories are making a loss."},
        {"question": "What does the x-axis represent?",
         "answer": "The x-axis represents the total profit in US dollars."},
        {"question": "What does the y-axis represent?",
         "answer": "The y-axis represents the different product sub-categories."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Profit by Sub-Category'."},
        {"question": "What is the total profit across all sub-categories?",
         "answer": f"The total profit across all sub-categories is ${data.sum():,.2f}."},
        {"question": "Is this a vertical or horizontal bar chart?",
         "answer": "This is a horizontal bar chart."},
    ]
    for subcat, profit in data.items():
        pairs.append({
            "question": f"What is the profit for the {subcat} sub-category?",
            "answer": f"The profit for the {subcat} sub-category is ${profit:,.2f}."
        })
        pairs.append({
            "question": f"Is {subcat} profitable?",
            "answer": f"{'Yes' if profit > 0 else 'No'}, {subcat} is {'profitable' if profit > 0 else 'not profitable'} with ${abs(profit):,.2f} in {'profit' if profit > 0 else 'loss'}."
        })
    return pairs


def qa_for_monthly_sales_trend(df):
    df["YearMonth"] = df["Order.Date"].dt.to_period("M")
    data = df.groupby("YearMonth")["Sales"].sum()
    df["Month"] = df["Order.Date"].dt.month
    monthly_avg = df.groupby("Month")["Sales"].sum() / df["Order.Date"].dt.year.nunique()
    peak_month = monthly_avg.idxmax()
    month_names = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
                   7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}

    pairs = [
        {"question": "What type of chart is this?",
         "answer": "This is a line chart showing the monthly sales trend over time."},
        {"question": "What does this chart show?",
         "answer": "This chart shows the total sales for each month across all years in the dataset."},
        {"question": "Is there a seasonal pattern in the sales?",
         "answer": "Yes, the chart shows seasonal fluctuations with peaks typically occurring towards the end of each year (Q4)."},
        {"question": "What is the overall trend in monthly sales?",
         "answer": "The overall monthly sales trend shows growth over the years with periodic seasonal variations."},
        {"question": "Which month typically has the highest sales?",
         "answer": f"{month_names[peak_month]} typically has the highest average monthly sales."},
        {"question": "What does the x-axis represent?",
         "answer": "The x-axis represents the months over time."},
        {"question": "What does the y-axis represent?",
         "answer": "The y-axis represents total sales in US dollars."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Monthly Sales Trend'."},
        {"question": "How many months of data are shown?",
         "answer": f"The chart shows {len(data)} months of sales data."},
        {"question": "What is the highest monthly sales value shown?",
         "answer": f"The highest monthly sales value is ${data.max():,.2f}."},
        {"question": "What is the lowest monthly sales value shown?",
         "answer": f"The lowest monthly sales value is ${data.min():,.2f}."},
        {"question": "What is the average monthly sales?",
         "answer": f"The average monthly sales is ${data.mean():,.2f}."},
        {"question": "Does the chart show year-over-year growth?",
         "answer": "Yes, the chart shows a general upward trend year-over-year in addition to seasonal fluctuations."},
        {"question": "Are there any sharp drops in sales visible?",
         "answer": "Yes, there are occasional dips in sales visible in the chart, which are typical of seasonal patterns."},
    ]
    return pairs


def qa_for_sales_by_market(df):
    data = df.groupby("Market")["Sales"].sum().round(2).sort_values(ascending=False)
    top = data.index[0]
    bottom = data.index[-1]
    total = data.sum()
    avg = data.mean()

    pairs = [
        {"question": "What type of chart is this?",
         "answer": "This is a bar chart showing total sales by market."},
        {"question": "Which market has the highest sales?",
         "answer": f"The {top} market has the highest sales at ${data[top]:,.2f}."},
        {"question": "Which market has the lowest sales?",
         "answer": f"The {bottom} market has the lowest sales at ${data[bottom]:,.2f}."},
        {"question": "How many markets are shown?",
         "answer": f"There are {len(data)} markets shown in this chart."},
        {"question": "What is the total sales across all markets?",
         "answer": f"The total sales across all markets is ${total:,.2f}."},
        {"question": "What is the average sales per market?",
         "answer": f"The average sales per market is ${avg:,.2f}."},
        {"question": "What does the x-axis represent?",
         "answer": "The x-axis represents the different markets."},
        {"question": "What does the y-axis represent?",
         "answer": "The y-axis represents total sales in US dollars."},
        {"question": "What is the title of this chart?",
         "answer": "The title of this chart is 'Total Sales by Market'."},
        {"question": "What are the names of the markets shown?",
         "answer": f"The markets shown are: {', '.join(data.index.tolist())}."},
        {"question": "Which two markets have the highest sales?",
         "answer": f"The two markets with the highest sales are {data.index[0]} (${data.iloc[0]:,.2f}) and {data.index[1]} (${data.iloc[1]:,.2f})."},
        {"question": "What is the difference between the highest and lowest markets?",
         "answer": f"The difference in sales between the highest ({top}) and lowest ({bottom}) markets is ${data[top] - data[bottom]:,.2f}."},
        {"question": "Which markets are above average in sales?",
         "answer": f"The markets above average sales are: {', '.join([m for m, v in data.items() if v > avg])}."},
    ]
    for market, sales in data.items():
        pairs.append({
            "question": f"What is the total sales for the {market} market?",
            "answer": f"The total sales for the {market} market is ${sales:,.2f}."
        })
        pairs.append({
            "question": f"What percentage of total sales does the {market} market represent?",
            "answer": f"The {market} market represents {sales/total*100:.1f}% of total sales."
        })
        pairs.append({
            "question": f"Is the {market} market above or below average?",
            "answer": f"The {market} market is {'above' if sales > avg else 'below'} average with ${sales:,.2f} in sales (average is ${avg:,.2f})."
        })
    return pairs


def build_vqa_dataset(df, chart_qa_map):
    dataset = []
    for chart_file, qa_pairs in chart_qa_map.items():
        image_path = os.path.join(CHARTS_DIR, chart_file)
        for qa in qa_pairs:
            dataset.append({
                "image": image_path,
                "question": qa["question"],
                "answer": qa["answer"]
            })
    return dataset


def main():
    df = pd.read_csv(os.path.join(BASE_DIR, "Data", "superstore.csv"), encoding="latin1")
    df["Order.Date"] = pd.to_datetime(df["Order.Date"])
    print(f"Loaded {len(df)} rows")

    generate_all_charts(df)

    chart_qa_map = {
        "sales_by_region.png": qa_for_sales_by_region(df),
        "profit_by_category.png": qa_for_profit_by_category(df),
        "yearly_sales_trend.png": qa_for_yearly_sales_trend(df),
        "sales_by_segment.png": qa_for_sales_by_segment(df),
        "profit_by_subcategory.png": qa_for_profit_by_subcategory(df),
        "monthly_sales_trend.png": qa_for_monthly_sales_trend(df),
        "sales_by_market.png": qa_for_sales_by_market(df),
    }

    dataset = build_vqa_dataset(df, chart_qa_map)

    out_path = os.path.join(BASE_DIR, "training_data.json")
    with open(out_path, "w") as f:
        json.dump(dataset, f, indent=2)

    print(f"Generated {len(dataset)} VQA training pairs")
    print(f"Saved to {out_path}")
    for chart, pairs in chart_qa_map.items():
        print(f"  {chart}: {len(pairs)} pairs")


if __name__ == "__main__":
    main()
