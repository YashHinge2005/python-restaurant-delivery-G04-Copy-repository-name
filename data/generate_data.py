"""
generate_data.py
Creates a messy, realistic restaurant-order log: data/orders_raw.csv

The file is deliberately untidy (mixed date styles, delivery times written
in different ways, rupee symbols, duplicate rows, missing values) so that
the cleaning step in src/cleaning.py has real work to do.

Run:  python data/generate_data.py
"""
import csv
import os
import random
from datetime import datetime, timedelta

random.seed(14)  # fixed seed -> same file every run

NUM_ORDERS = 3000
START_DAY = datetime(2026, 9, 1)
DAYS = 60

# restaurant -> (zone, usual delivery minutes)
RESTAURANTS = {
    "Spice Garden":   ("Pimpri", 28),
    "Pizza Point":    ("Akurdi", 31),
    "Biryani House":  ("Nigdi", 44),      # slow on purpose
    "Green Bowl":     ("Wakad", 27),
    "Tandoor Tales":  ("Chinchwad", 33),
    "Wrap Studio":    ("Pimpri", 26),
    "South Express":  ("Nigdi", 46),      # slow on purpose
    "Burger Barn":    ("Wakad", 30),
    "Sweet Tooth":    ("Akurdi", 25),
    "Dosa Corner":    ("Chinchwad", 29),
}

PIN_CODES = {
    "Pimpri": "411018", "Akurdi": "411035", "Nigdi": "411044",
    "Wakad": "411057", "Chinchwad": "411033",
}

MENU = [
    "Paneer Tikka", "Veg Biryani", "Butter Naan", "Masala Dosa",
    "Margherita Pizza", "Veg Burger", "Cold Coffee", "Gulab Jamun",
    "Dal Tadka", "Veg Wrap", "Pav Bhaji", "Fries",
]

STREETS = ["MG Road", "Station Road", "Park Lane", "Temple Street", "Lake View Road"]

# lunch and dinner are busier than other hours
HOUR_WEIGHTS = {
    9: 1, 10: 2, 11: 4, 12: 9, 13: 10, 14: 6, 15: 3, 16: 3,
    17: 4, 18: 6, 19: 10, 20: 12, 21: 9, 22: 4, 23: 1,
}


def messy_time(moment):
    """Write the same timestamp in one of three styles."""
    style = random.choice([1, 2, 3])
    if style == 1:
        return moment.strftime("%Y-%m-%d %H:%M")
    if style == 2:
        return moment.strftime("%d/%m/%Y %H:%M")
    return moment.strftime("%d-%b-%y %I:%M %p")


def messy_delivery(minutes):
    roll = random.random()
    if roll < 0.04:
        return random.choice(["", "NA"])
    if roll < 0.40:
        return f"{minutes} mins"
    if roll < 0.60:
        return f"{minutes // 60}:{minutes % 60:02d}"
    if roll < 0.75:
        return f"{minutes} min"
    return str(minutes)


def messy_rating(minutes):
    if random.random() < 0.06:
        return ""
    # slow deliveries tend to get lower ratings
    base = 4.7 - (minutes - 25) * 0.05
    value = max(1, min(5, round(random.gauss(base, 0.7))))
    return random.choice([str(value), f"{value}/5", f"{value}.0"])


def messy_amount(value):
    return random.choice([f"₹{value}", f"Rs. {value:,}", f"{value}.00", f"INR {value}"])


def messy_address(zone):
    pin = PIN_CODES[zone]
    house = random.randint(1, 250)
    street = random.choice(STREETS)
    roll = random.random()
    if roll < 0.07:
        return f"{house}, {street}, {zone}, Pune"          # PIN missing
    if roll < 0.30:
        return f"Flat {house}, {street}, {zone}, PIN: {pin}"
    return f"{house}, {street}, {zone}, Pune - {pin}"


def messy_name(name):
    return random.choice([name, name.upper(), f" {name} ", name.lower()])


def build_rows():
    hours = list(HOUR_WEIGHTS.keys())
    weights = list(HOUR_WEIGHTS.values())
    rows = []
    for number in range(1, NUM_ORDERS + 1):
        restaurant = random.choice(list(RESTAURANTS))
        zone, usual = RESTAURANTS[restaurant]

        day = START_DAY + timedelta(days=random.randrange(DAYS))
        hour = random.choices(hours, weights)[0]
        moment = day.replace(hour=hour, minute=random.randrange(60))

        # rush hours run a little slower
        rush = 5 if hour in (13, 20) else 0
        minutes = max(12, int(random.gauss(usual + rush, 7)))
        if random.random() < 0.01:
            minutes += random.randint(60, 120)   # a few extreme delays

        picked = random.sample(MENU, random.randint(1, 3))
        items = "; ".join(
            f"{m} x{random.randint(1, 3)}" if random.random() < 0.4 else m
            for m in picked
        )
        bill = random.randint(180, 1800)

        order_id = f"ORD-{number:05d}"
        if random.random() < 0.01:
            order_id = f"ORDER#{number}"         # invalid id

        rows.append([
            order_id, messy_time(moment), messy_name(restaurant), zone,
            items, messy_address(zone), messy_delivery(minutes),
            messy_rating(minutes), messy_amount(bill),
        ])

    # about 3% exact duplicates
    for row in random.sample(rows, int(NUM_ORDERS * 0.03)):
        rows.append(list(row))
    random.shuffle(rows)
    return rows


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(folder, "orders_raw.csv")
    header = ["order_id", "order_time", "restaurant", "zone", "items",
              "address", "delivery_time", "rating", "amount"]
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(build_rows())
    print(f"Created {path}")


if __name__ == "__main__":
    main()
