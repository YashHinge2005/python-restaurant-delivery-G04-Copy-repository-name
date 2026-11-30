"""
cleaning.py
Turns the messy raw order log into a tidy table.

Regular expressions used (the task asks for at least 3):
  1. PIN_PATTERN        - pulls the 6-digit PIN code out of an address
  2. CLOCK_PATTERN /    - converts '32 mins', '45 min', '0:32' or '45' to minutes
     TEXT_MINUTES
  3. ORDER_ID_PATTERN   - keeps only ids like ORD-00123
  4. date patterns      - read three different timestamp styles
  5. AMOUNT / RATING / ITEM patterns - strip symbols and read quantities
"""
import re
from datetime import datetime

import pandas as pd

# ---------- compiled patterns ----------
PIN_PATTERN = re.compile(r"\b(\d{6})\b")
ORDER_ID_PATTERN = re.compile(r"^ORD-\d{5}$")
TEXT_MINUTES = re.compile(r"^(\d+)\s*(?:mins?|minutes?)?$", re.IGNORECASE)
CLOCK_PATTERN = re.compile(r"^(\d{1,2}):(\d{2})$")
AMOUNT_PATTERN = re.compile(r"(\d[\d,]*(?:\.\d+)?)")
RATING_PATTERN = re.compile(r"^(\d(?:\.\d)?)\s*(?:/\s*5)?$")
ITEM_PATTERN = re.compile(r"^(.*?)\s*(?:x\s*(\d+))?$", re.IGNORECASE)

DATE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})$")
DATE_SLASH = re.compile(r"^(\d{2})/(\d{2})/(\d{4}) (\d{2}):(\d{2})$")
DATE_TEXT = re.compile(r"^(\d{1,2})-([A-Za-z]{3})-(\d{2}) (\d{1,2}):(\d{2}) (AM|PM)$")

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}

MIN_VALID_MINUTES = 5      # anything faster is a typing error
MAX_VALID_MINUTES = 120    # a 2-hour delivery is treated as an outlier


# ---------- small single-value helpers ----------
def parse_timestamp(text):
    """Return a datetime for any of the three known styles, else None."""
    text = str(text).strip()

    match = DATE_ISO.match(text)
    if match:
        y, mo, d, h, mi = map(int, match.groups())
        return datetime(y, mo, d, h, mi)

    match = DATE_SLASH.match(text)          # day/month/year
    if match:
        d, mo, y, h, mi = map(int, match.groups())
        return datetime(y, mo, d, h, mi)

    match = DATE_TEXT.match(text)           # 05-Sep-26 08:21 PM
    if match:
        d, mon, yy, h, mi, ampm = match.groups()
        h = int(h) % 12 + (12 if ampm.upper() == "PM" else 0)
        return datetime(2000 + int(yy), MONTHS[mon.lower()], int(d), h, int(mi))

    return None


def extract_pin(address):
    """First 6-digit number in the address, or None."""
    match = PIN_PATTERN.search(str(address))
    return match.group(1) if match else None


def delivery_to_minutes(text):
    """'32 mins' -> 32, '0:32' -> 32, '1:05' -> 65, '45' -> 45."""
    text = str(text).strip()

    clock = CLOCK_PATTERN.match(text)
    if clock:
        hours, minutes = int(clock.group(1)), int(clock.group(2))
        return hours * 60 + minutes

    plain = TEXT_MINUTES.match(text)
    if plain:
        return int(plain.group(1))

    return None                              # 'NA', '' and anything unknown


def clean_amount(text):
    """'Rs. 1,250' / '₹450' / 'INR 800' / '450.00' -> float."""
    match = AMOUNT_PATTERN.search(str(text))
    if not match:
        return None
    return float(match.group(1).replace(",", ""))


def clean_rating(text):
    """'4', '4/5' and '4.0' all become 4.0; blanks become None."""
    match = RATING_PATTERN.match(str(text).strip())
    return float(match.group(1)) if match else None


def split_items(text):
    """'Paneer Tikka x2; Fries' -> [('Paneer Tikka', 2), ('Fries', 1)]"""
    result = []
    for piece in str(text).split(";"):
        piece = piece.strip()
        if not piece:
            continue
        name, qty = ITEM_PATTERN.match(piece).groups()
        result.append((name.strip().title(), int(qty) if qty else 1))
    return result


# ---------- the main cleaning function ----------
def clean_orders(raw):
    """
    Takes the raw DataFrame and returns (clean_df, report).
    `report` is a dictionary that counts every fix, so the numbers can be
    shown in the presentation.
    """
    df = raw.copy()
    report = {"rows_in": len(df)}

    # 1. tidy text columns
    for col in ["order_id", "restaurant", "zone"]:
        df[col] = df[col].astype(str).str.strip()
    df["restaurant"] = df["restaurant"].str.title()

    # 2. drop exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_removed"] = before - len(df)

    # 3. keep only valid order ids
    valid = df["order_id"].apply(lambda x: bool(ORDER_ID_PATTERN.match(x)))
    report["invalid_ids_removed"] = int((~valid).sum())
    df = df[valid]

    # 4. timestamps
    df["order_time"] = df["order_time"].apply(parse_timestamp)
    report["bad_timestamps_removed"] = int(df["order_time"].isna().sum())
    df = df.dropna(subset=["order_time"])
    df["order_time"] = pd.to_datetime(df["order_time"])

    # 5. regex based columns
    df["pin_code"] = df["address"].apply(extract_pin)
    report["missing_pin"] = int(df["pin_code"].isna().sum())

    df["delivery_min"] = df["delivery_time"].apply(delivery_to_minutes)
    report["missing_delivery_time"] = int(df["delivery_min"].isna().sum())

    outliers = (df["delivery_min"] < MIN_VALID_MINUTES) | (df["delivery_min"] > MAX_VALID_MINUTES)
    report["delivery_outliers_removed"] = int(outliers.sum())
    df.loc[outliers, "delivery_min"] = None

    df["rating_value"] = df["rating"].apply(clean_rating)
    report["missing_rating"] = int(df["rating_value"].isna().sum())

    df["amount_rs"] = df["amount"].apply(clean_amount)

    # 6. items become a list of (name, quantity) tuples
    df["item_list"] = df["items"].apply(split_items)

    # 7. helper columns for the time analysis
    df["hour"] = df["order_time"].dt.hour
    df["weekday"] = df["order_time"].dt.day_name()
    df["date"] = df["order_time"].dt.date

    keep = ["order_id", "order_time", "date", "hour", "weekday", "restaurant", "zone",
            "pin_code", "item_list", "delivery_min", "rating_value", "amount_rs"]
    df = df[keep].reset_index(drop=True)
    report["rows_out"] = len(df)
    return df, report
