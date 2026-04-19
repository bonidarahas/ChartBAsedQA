"""
OCR-based answerer for external/uploaded charts.
Uses spatial bounding box positions to match values to labels accurately.
"""
import re
import numpy as np


def parse_number(text):
    text = text.strip().replace(",", "")
    multiplier = 1
    if text.upper().endswith("M"):
        multiplier = 1_000_000; text = text[:-1]
    elif text.upper().endswith("K"):
        multiplier = 1_000; text = text[:-1]
    elif text.upper().endswith("B"):
        multiplier = 1_000_000_000; text = text[:-1]
    text = text.replace("$", "").replace("%", "").replace("+", "").strip()
    try:
        return float(text) * multiplier
    except ValueError:
        return None


def bbox_center(bbox):
    xs = [p[0] for p in bbox]
    ys = [p[1] for p in bbox]
    return (sum(xs) / len(xs), sum(ys) / len(ys))


def build_spatial_index(ocr_results):
    items = []
    for r in ocr_results:
        if not (isinstance(r, (list, tuple)) and len(r) >= 2):
            continue
        bbox, text = r[0], r[1].strip()
        if not text:
            continue
        cx, cy = bbox_center(bbox)
        num = parse_number(text)
        items.append({
            "text": text,
            "num": num,
            "cx": cx,
            "cy": cy,
            "bbox": bbox,
            "is_number": num is not None,
            "is_year": bool(re.match(r'^(19|20)\d{2}$', text.strip()))
        })
    items.sort(key=lambda x: (x["cy"], x["cx"]))
    return items


def get_image_dims(items):
    if not items:
        return 800, 600
    w = max(i["cx"] for i in items) + 1
    h = max(i["cy"] for i in items) + 1
    return w, h


def find_title(items, img_h):
    top_zone = img_h * 0.18
    candidates = [i for i in items if i["cy"] < top_zone and not i["is_number"] and len(i["text"]) > 4]
    if candidates:
        return max(candidates, key=lambda x: len(x["text"]))["text"]
    non_nums = [i for i in items if not i["is_number"] and len(i["text"]) > 6]
    return max(non_nums, key=lambda x: len(x["text"]))["text"] if non_nums else None


def find_yaxis_numbers(items, img_w):
    """Y-axis tick numbers are in the left ~15% of image width."""
    return [i for i in items if i["is_number"] and i["cx"] < img_w * 0.15]


def find_bar_value_labels(items, img_w, img_h, yaxis_nums):
    """
    Bar value labels: numbers NOT on y-axis, NOT at very bottom,
    and NOT matching y-axis tick values exactly.
    """
    yaxis_vals = set(i["num"] for i in yaxis_nums if i["num"] is not None)
    bottom_zone = img_h * 0.88
    left_zone = img_w * 0.15

    return [i for i in items
            if i["is_number"]
            and i["cx"] > left_zone
            and i["cy"] < bottom_zone
            and i["num"] not in yaxis_vals]


def find_xaxis_and_legend(items, img_h, img_w):
    """
    At the bottom of the chart we have:
      - x-axis labels (years/category names, just above legend)
      - legend labels (very bottom, text like 'Product A')
    Strategy: cluster bottom items by row (cy),
    lowest row(s) = legend, row above = x-axis.
    """
    bottom_zone = img_h * 0.80
    bottom_items = [i for i in items if i["cy"] > bottom_zone]

    if not bottom_items:
        return [], []

    # Cluster by cy into rows (within 15px = same row)
    rows = []
    current_row = [bottom_items[0]]
    for item in bottom_items[1:]:
        if abs(item["cy"] - current_row[-1]["cy"]) < 20:
            current_row.append(item)
        else:
            rows.append(sorted(current_row, key=lambda x: x["cx"]))
            current_row = [item]
    rows.append(sorted(current_row, key=lambda x: x["cx"]))

    # Sort rows top to bottom
    rows.sort(key=lambda r: r[0]["cy"])

    if len(rows) == 1:
        # Only one row - check if they look like years or labels
        row = rows[0]
        if all(i["is_year"] or i["is_number"] for i in row):
            return row, []  # x-axis only
        else:
            return [], row  # legend only

    # Multiple rows: last row(s) with non-year text = legend, others = x-axis
    xaxis_rows = []
    legend_rows = []
    for i, row in enumerate(rows):
        has_year = any(it["is_year"] for it in row)
        has_text = any(not it["is_number"] and len(it["text"]) > 1 for it in row)
        if has_year:
            xaxis_rows.extend(row)
        elif has_text and not has_year:
            legend_rows.extend(row)
        else:
            xaxis_rows.extend(row)

    return xaxis_rows, legend_rows


def group_bars_by_xaxis(bar_labels, xaxis_items):
    """
    For each x-axis label, find bar value labels above it (nearest x).
    Returns: {xaxis_text: [bar_item sorted left-to-right]}
    """
    if not xaxis_items or not bar_labels:
        return {}

    groups = {x["text"]: [] for x in xaxis_items}
    x_map = [(x["text"], x["cx"]) for x in xaxis_items]

    for bar in bar_labels:
        nearest = min(x_map, key=lambda t: abs(t[1] - bar["cx"]))
        groups[nearest[0]].append(bar)

    for key in groups:
        groups[key].sort(key=lambda x: x["cx"])

    return groups


def get_series_order(legend_items):
    """
    Legend items sorted left-to-right = series order.
    Returns list of series names in order [series0, series1, ...]
    """
    if not legend_items:
        return []
    sorted_legend = sorted([i for i in legend_items if not i["is_number"] and len(i["text"]) > 1],
                           key=lambda x: x["cx"])
    return [i["text"] for i in sorted_legend]


def find_series_index_in_question(q, series_names):
    """
    Given question text and ordered series names,
    return index of matched series (0-based), or None.
    """
    q_lower = q.lower()

    # Direct name match
    for idx, name in enumerate(series_names):
        if name.lower() in q_lower:
            return idx, name

    # Positional hints
    if any(w in q_lower for w in ["first", "product a", "series a", "series 1", "category a", "group a"]):
        if series_names:
            return 0, series_names[0]
    if any(w in q_lower for w in ["second", "product b", "series b", "series 2", "category b", "group b"]):
        if len(series_names) > 1:
            return 1, series_names[1]
    if any(w in q_lower for w in ["third", "product c", "series c", "series 3"]):
        if len(series_names) > 2:
            return 2, series_names[2]

    return None, None


def answer_external_chart(question, ocr_results):
    if not ocr_results:
        return None

    items = build_spatial_index(ocr_results)
    if not items:
        return None

    img_w, img_h = get_image_dims(items)
    q = question.lower().strip()
    all_texts = [i["text"] for i in items]

    title = find_title(items, img_h)
    yaxis_nums = find_yaxis_numbers(items, img_w)
    bar_labels = find_bar_value_labels(items, img_w, img_h, yaxis_nums)
    xaxis_items, legend_items = find_xaxis_and_legend(items, img_h, img_w)
    grouped = group_bars_by_xaxis(bar_labels, xaxis_items)
    series_names = get_series_order(legend_items)
    bar_values = [b["num"] for b in bar_labels if b["num"] is not None]

    # ── Chart type ──────────────────────────────────────────────────────────
    if any(w in q for w in ["type of chart", "kind of chart", "what chart", "what type"]):
        text_joined = " ".join(all_texts).lower()
        if "pie" in text_joined:
            return "This appears to be a **pie chart**."
        if any(w in text_joined for w in ["trend", "month", "date"]):
            return "This appears to be a **line chart** showing trends over time."
        return "This appears to be a **bar chart** comparing values across categories."

    # ── Title ───────────────────────────────────────────────────────────────
    if "title" in q:
        return f"The title is: **\"{title}\"**" if title else "Could not identify the chart title."

    # ── Series + Year/Category lookup (most common question type) ──────────
    years_in_q = re.findall(r'\b(20\d{2}|19\d{2})\b', question)
    series_idx, series_name = find_series_index_in_question(q, series_names)

    # Also check for x-axis category names mentioned in question
    xaxis_match = None
    for x in xaxis_items:
        if x["text"].lower() in q:
            xaxis_match = x["text"]
            break
    if not xaxis_match and years_in_q and years_in_q[0] in grouped:
        xaxis_match = years_in_q[0]

    if xaxis_match and xaxis_match in grouped:
        group_bars = grouped[xaxis_match]
        group_vals = [b["num"] for b in group_bars if b["num"] is not None]

        if series_idx is not None and series_idx < len(group_vals):
            label = series_name or f"Series {series_idx+1}"
            return f"The value for **{label}** in **{xaxis_match}** is **{group_vals[series_idx]:,.0f}**."
        elif len(group_vals) == 1:
            return f"The value in **{xaxis_match}** is **{group_vals[0]:,.0f}**."
        elif group_vals:
            if series_names:
                lines = [f"  {series_names[i] if i < len(series_names) else f'Series {i+1}'}: {v:,.0f}"
                         for i, v in enumerate(group_vals)]
            else:
                lines = [f"  Series {i+1}: {v:,.0f}" for i, v in enumerate(group_vals)]
            return f"Values in **{xaxis_match}**:\n" + "\n".join(lines)

    # ── Series only (no year) ────────────────────────────────────────────────
    if series_idx is not None and not xaxis_match:
        results = []
        for cat, bars in grouped.items():
            vals = [b["num"] for b in bars if b["num"] is not None]
            if series_idx < len(vals):
                results.append(f"  {cat}: {vals[series_idx]:,.0f}")
        if results:
            label = series_name or f"Series {series_idx+1}"
            return f"**{label}** values by category:\n" + "\n".join(results)

    # ── Highest ─────────────────────────────────────────────────────────────
    if any(w in q for w in ["highest", "maximum", "most", "largest", "greatest", "top", "best", "max"]):
        if bar_values:
            max_val = max(bar_values)
            max_item = max([b for b in bar_labels if b["num"] is not None], key=lambda x: x["num"])
            if xaxis_items:
                nearest_x = min(xaxis_items, key=lambda x: abs(x["cx"] - max_item["cx"]))
                # Find series
                group = grouped.get(nearest_x["text"], [])
                group_sorted = sorted(group, key=lambda x: x["cx"])
                try:
                    sidx = next(i for i, b in enumerate(group_sorted) if b["num"] == max_val)
                    sname = series_names[sidx] if sidx < len(series_names) else f"Series {sidx+1}"
                    return f"The highest value is **{max_val:,.0f}** — **{sname}** in **{nearest_x['text']}**."
                except StopIteration:
                    pass
                return f"The highest value is **{max_val:,.0f}** (at **{nearest_x['text']}**)."
            return f"The highest value is **{max_val:,.0f}**."

    # ── Lowest ──────────────────────────────────────────────────────────────
    if any(w in q for w in ["lowest", "minimum", "least", "smallest", "worst", "min", "bottom"]):
        if bar_values:
            min_val = min(bar_values)
            min_item = min([b for b in bar_labels if b["num"] is not None], key=lambda x: x["num"])
            if xaxis_items:
                nearest_x = min(xaxis_items, key=lambda x: abs(x["cx"] - min_item["cx"]))
                return f"The lowest value is **{min_val:,.0f}** (at **{nearest_x['text']}**)."
            return f"The lowest value is **{min_val:,.0f}**."

    # ── Total ────────────────────────────────────────────────────────────────
    if any(w in q for w in ["total", "sum", "combined", "overall", "add"]):
        if bar_values:
            return f"The total of all values is **{sum(bar_values):,.0f}**."

    # ── Average ──────────────────────────────────────────────────────────────
    if any(w in q for w in ["average", "mean", "avg"]):
        if bar_values:
            return f"The average value is **{sum(bar_values)/len(bar_values):,.0f}**."

    # ── Trend ────────────────────────────────────────────────────────────────
    if any(w in q for w in ["trend", "increasing", "decreasing", "growing", "falling"]):
        if series_idx is not None and grouped:
            cats = sorted(grouped.keys())
            vals = []
            for cat in cats:
                bars = grouped[cat]
                if series_idx < len(bars) and bars[series_idx]["num"]:
                    vals.append(bars[series_idx]["num"])
            if len(vals) >= 2:
                direction = "increasing" if vals[-1] > vals[0] else "decreasing"
                label = series_name or f"Series {series_idx+1}"
                return f"**{label}** trend is **{direction}** ({', '.join([f'{v:,.0f}' for v in vals])})."
        if bar_values and len(bar_values) >= 2:
            direction = "increasing" if bar_values[-1] > bar_values[0] else "decreasing"
            return f"The overall trend appears **{direction}**."

    # ── How many ─────────────────────────────────────────────────────────────
    if any(w in q for w in ["how many", "number of", "count"]):
        if xaxis_items:
            return f"There are **{len(xaxis_items)} categories**: {', '.join([x['text'] for x in xaxis_items])}."

    # ── Axis questions ───────────────────────────────────────────────────────
    if "x-axis" in q or "x axis" in q:
        if xaxis_items:
            return f"The x-axis shows: **{', '.join([x['text'] for x in xaxis_items])}**."
    if "y-axis" in q or "y axis" in q:
        if yaxis_nums:
            mn = min(i["num"] for i in yaxis_nums if i["num"] is not None)
            mx = max(i["num"] for i in yaxis_nums if i["num"] is not None)
            return f"The y-axis ranges from **{mn:,.0f}** to **{mx:,.0f}**."

    # ── Legend / series names ────────────────────────────────────────────────
    if any(w in q for w in ["legend", "series", "category", "categories", "product", "group"]):
        if series_names:
            return f"The series shown are: **{', '.join(series_names)}**."

    # ── Full summary fallback ─────────────────────────────────────────────────
    summary = []
    if title:
        summary.append(f"**Title:** {title}")
    if series_names:
        summary.append(f"**Series:** {', '.join(series_names)}")
    if grouped:
        for cat, bars in sorted(grouped.items()):
            vals = [b["num"] for b in bars if b["num"] is not None]
            if vals:
                if series_names:
                    parts = [f"{series_names[i] if i < len(series_names) else f'S{i+1}'}: {v:,.0f}" for i, v in enumerate(vals)]
                else:
                    parts = [f"{v:,.0f}" for v in vals]
                summary.append(f"**{cat}:** {', '.join(parts)}")
    if bar_values:
        summary.append(f"**Highest:** {max(bar_values):,.0f} | **Lowest:** {min(bar_values):,.0f}")

    return "**Chart analysis:**\n" + "\n".join(summary) if summary else None
