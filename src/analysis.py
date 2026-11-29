"""
analysis.py
Pandas / NumPy analysis of the cleaned order data.
"""
from collections import Counter

import pandas as pd

from src.kpi_functions import (DeliverySummary, delay_status, on_time_rate,
                               average_minutes)

WEEK_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
              "Friday", "Saturday", "Sunday"]


def orders_per_hour(df):
    """Number of orders in each hour of the day."""
    return df.groupby("hour").size().sort_index()


def orders_per_weekday(df):
    counts = df.groupby("weekday").size()
    return counts.reindex(WEEK_ORDER)


def hour_weekday_table(df):
    """Pivot table: rows = weekday, columns = hour."""
    table = pd.pivot_table(df, index="weekday", columns="hour",
                           values="order_id", aggfunc="count", fill_value=0)
    return table.reindex(WEEK_ORDER)


def popular_items(df, top_n=10):
    """Counts every item (respecting the quantity) with a Counter."""
    counter = Counter()
    for items in df["item_list"]:
        for name, qty in items:
            counter[name] += qty
    return counter.most_common(top_n)


def delivery_summary(df):
    return DeliverySummary(df["delivery_min"].to_numpy(dtype=float))


def performance_by(df, column):
    """
    Delivery performance grouped by `column` (restaurant or zone).
    Adds a rule-based status flag: OK / WATCH / DELAYED.
    """
    rows = []
    for name, group in df.groupby(column):
        minutes = group["delivery_min"].to_numpy(dtype=float)
        avg = average_minutes(minutes)
        on_time = on_time_rate(minutes)
        rows.append({
            column: name,
            "orders": len(group),
            "avg_delivery_min": round(avg, 1),
            "on_time_pct": round(on_time, 1),
            "avg_rating": round(group["rating_value"].mean(), 2),
            "status": delay_status(avg, on_time),
        })
    table = pd.DataFrame(rows).sort_values("avg_delivery_min", ascending=False)
    return table.reset_index(drop=True)


def peak_summary(df):
    """Busiest hour, busiest day and quietest hour in one dictionary."""
    hourly = orders_per_hour(df)
    daily = orders_per_weekday(df)
    return {
        "busiest_hour": int(hourly.idxmax()),
        "busiest_hour_orders": int(hourly.max()),
        "quietest_hour": int(hourly.idxmin()),
        "busiest_day": daily.idxmax(),
        "busiest_day_orders": int(daily.max()),
    }


def rating_vs_speed(df):
    """Average rating for fast and slow deliveries (shows why speed matters)."""
    fast = df[df["delivery_min"] <= 35]["rating_value"].mean()
    slow = df[df["delivery_min"] > 35]["rating_value"].mean()
    return round(float(fast), 2), round(float(slow), 2)


def delayed_in_delayed_zone(df, restaurants, zones):
    """
    Uses a dictionary and sets: which DELAYED restaurants also sit in a
    DELAYED zone? These are the first ones to fix.
    """
    zone_of = dict(zip(df["restaurant"], df["zone"]))
    bad_restaurants = set(restaurants.loc[restaurants["status"] == "DELAYED", "restaurant"])
    bad_zones = set(zones.loc[zones["status"] == "DELAYED", "zone"])
    return {name for name in bad_restaurants if zone_of[name] in bad_zones}
