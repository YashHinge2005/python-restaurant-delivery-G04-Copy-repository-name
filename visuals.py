"""
visuals.py
Draws the four charts and saves them as PNG files in outputs/.
"""
import os

import matplotlib
matplotlib.use("Agg")           # no window needed; works on any machine
import matplotlib.pyplot as plt

from src.kpi_functions import ON_TIME_LIMIT

ORANGE = "#E8590C"
DARK = "#343A40"
GREY = "#ADB5BD"


def _save(fig, folder, name):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def hourly_orders_chart(hourly, folder):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    busiest = hourly.idxmax()
    colors = [ORANGE if h == busiest else GREY for h in hourly.index]
    ax.bar(hourly.index, hourly.values, color=colors)
    ax.set_title("Orders by hour of the day")
    ax.set_xlabel("Hour (24-hour clock)")
    ax.set_ylabel("Number of orders")
    ax.set_xticks(list(hourly.index))
    return _save(fig, folder, "hourly_orders.png")


def popular_items_chart(items, folder):
    names = [name for name, _ in items][::-1]
    counts = [count for _, count in items][::-1]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(names, counts, color=ORANGE)
    ax.set_title("Top 10 most ordered menu items")
    ax.set_xlabel("Units ordered")
    return _save(fig, folder, "popular_items.png")


def delivery_histogram(minutes, folder):
    values = minutes.dropna()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(values, bins=25, color=GREY, edgecolor="white")
    ax.axvline(ON_TIME_LIMIT, color=ORANGE, linestyle="--", linewidth=2,
               label=f"On-time limit ({ON_TIME_LIMIT} min)")
    ax.axvline(values.mean(), color=DARK, linestyle=":", linewidth=2,
               label=f"Average ({values.mean():.1f} min)")
    ax.set_title("Delivery time distribution")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Number of orders")
    ax.legend()
    return _save(fig, folder, "delivery_histogram.png")


def restaurant_delay_chart(table, folder):
    table = table.sort_values("avg_delivery_min")
    palette = {"DELAYED": "#C92A2A", "WATCH": "#F59F00", "OK": "#2F9E44"}
    colors = [palette[s] for s in table["status"]]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(table["restaurant"], table["avg_delivery_min"], color=colors)
    ax.axvline(ON_TIME_LIMIT, color=DARK, linestyle="--", linewidth=1)
    ax.set_title("Average delivery time by restaurant")
    ax.set_xlabel("Minutes (red = delayed, amber = watch, green = OK)")
    return _save(fig, folder, "restaurant_delays.png")
