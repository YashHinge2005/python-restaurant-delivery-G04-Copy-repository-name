"""
main.py  -  runs the whole Restaurant Order & Delivery Analytics project.

    python main.py

Steps: generate data (if missing) -> clean -> analyse -> draw charts -> save files.
"""
import os
import subprocess
import sys

import pandas as pd

from src import analysis, cleaning, visuals


BASE = os.path.dirname(os.path.abspath(__file__))
RAW_FILE = os.path.join(BASE, "data", "orders_raw.csv")
OUT_DIR = os.path.join(BASE, "outputs")

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)


def heading(text):
    print("\n" + "=" * 62)
    print(text)
    print("=" * 62)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # Step 0 - make sure data exists
    if not os.path.exists(RAW_FILE):
        print("Raw data not found, generating it first...")
        subprocess.run([sys.executable, os.path.join(BASE, "data", "generate_data.py")], check=True)

    # Step 1 - load and clean
    heading("STEP 1: DATA CLEANING")
    raw = pd.read_csv(RAW_FILE)
    clean, report = cleaning.clean_orders(raw)
    for key, value in report.items():
        print(f"  {key.replace('_', ' ').capitalize():<30} {value}")
    clean.drop(columns=["item_list"]).to_csv(os.path.join(OUT_DIR, "orders_clean.csv"), index=False)

    # Step 2 - peak times and popular items
    heading("STEP 2: DEMAND INSIGHTS")
    peak = analysis.peak_summary(clean)
    print(f"  Busiest hour : {peak['busiest_hour']}:00  ({peak['busiest_hour_orders']} orders)")
    print(f"  Quietest hour: {peak['quietest_hour']}:00")
    print(f"  Busiest day  : {peak['busiest_day']}  ({peak['busiest_day_orders']} orders)")
    print("\n  Top 5 menu items:")
    for rank, (name, count) in enumerate(analysis.popular_items(clean, 5), start=1):
        print(f"    {rank}. {name:<20} {count} units")

    # Step 3 - delivery KPIs
    heading("STEP 3: DELIVERY PERFORMANCE")
    summary = analysis.delivery_summary(clean)
    for label, value in summary.as_dict().items():
        print(f"  {label:<34} {value}")
    fast, slow = analysis.rating_vs_speed(clean)
    print(f"  Avg rating, fast deliveries        {fast}")
    print(f"  Avg rating, slow deliveries        {slow}")

    # Step 4 - flag restaurants and zones
    heading("STEP 4: RESTAURANT AND ZONE FLAGS")
    restaurants = analysis.performance_by(clean, "restaurant")
    zones = analysis.performance_by(clean, "zone")
    print(restaurants.to_string(index=False))
    print()
    print(zones.to_string(index=False))
    priority = analysis.delayed_in_delayed_zone(clean, restaurants, zones)
    print("\n  Fix first (delayed restaurant in a delayed zone):", sorted(priority))
    restaurants.to_csv(os.path.join(OUT_DIR, "restaurant_performance.csv"), index=False)
    zones.to_csv(os.path.join(OUT_DIR, "zone_performance.csv"), index=False)

    # Step 5 - charts
    heading("STEP 5: CHARTS")
    files = [
        visuals.hourly_orders_chart(analysis.orders_per_hour(clean), OUT_DIR),
        visuals.popular_items_chart(analysis.popular_items(clean, 10), OUT_DIR),
        visuals.delivery_histogram(clean["delivery_min"], OUT_DIR),
        visuals.restaurant_delay_chart(restaurants, OUT_DIR),
    ]
    for path in files:
        print("  saved:", os.path.relpath(path, BASE))

    print("\nDone. All results are in the outputs/ folder.")


if __name__ == "__main__":
    main()
