# Restaurant Order & Delivery Analytics System (P14 - Group G04)

Python PG Group Project | Roll numbers: FM1105, FM1128

## Problem statement
Food delivery platforms collect thousands of orders but rarely look at them
closely. This project reads a raw order log, cleans it, and answers four
questions: *When do people order? What do they order? How fast do we deliver?
Which restaurants or zones are consistently late?*

## Dataset
`data/generate_data.py` creates `data/orders_raw.csv` (about 3,090 rows,
10 restaurants, 5 zones, 60 days). The file is deliberately messy:

| Problem | Example |
|---|---|
| 3 date styles | `2026-09-23 19:19`, `06/10/2026 21:57`, `05-Sep-26 08:21 PM` |
| Delivery time styles | `32 mins`, `0:32`, `45` , `NA` |
| Price styles | `Rs. 1,250`, `INR 800`, `450.00` |
| Duplicates, invalid ids, missing PIN codes and ratings | `ORDER#88` |

## How to run
```bash
pip install -r requirements.txt
python main.py
```
`main.py` creates the dataset on first run, cleans it, prints the analysis and
saves the charts in `outputs/`.

## Project structure
```
data/        generate_data.py, orders_raw.csv
src/         cleaning.py  kpi_functions.py  analysis.py  visuals.py
outputs/     charts (PNG) and cleaned CSV files
screenshots/ execution screenshots
main.py      runs everything
```

## Regular expressions used
PIN code from address, delivery time to minutes, order-id validation, three
timestamp formats, price cleaning, rating cleaning, item and quantity split.

## Charts
![Hourly orders](outputs/hourly_orders.png)
![Popular items](outputs/popular_items.png)
![Delivery histogram](outputs/delivery_histogram.png)
![Restaurant delays](outputs/restaurant_delays.png)

## Screenshots
![Run 1](screenshots/run_part1.png)
![Run 2](screenshots/run_part2.png)

## Group members
- FM1105 - data creation, regex cleaning, data structures
- FM1128 - NumPy/Pandas analysis, visualisations
- Both - README, slides, testing

## Resume bullet
Built a food-delivery analytics system that cleans 3,000+ messy order records
with regular expressions and Pandas, computes on-time rate and 90th-percentile
delivery time with NumPy, and flags consistently delayed restaurants and zones
through Matplotlib dashboards.
