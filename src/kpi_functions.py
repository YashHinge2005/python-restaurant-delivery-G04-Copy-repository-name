"""
kpi_functions.py
Small, reusable KPI functions built on NumPy, plus one tiny class (bonus).
"""
import numpy as np

# business rules (change here and everything updates)
ON_TIME_LIMIT = 35          # minutes; delivery within this is "on time"
SLOW_AVERAGE = 38           # average minutes above this is a warning sign
LATE_SHARE_LIMIT = 35.0     # percent of late orders above this is a warning sign


def average_minutes(minutes):
    """Mean of an array of delivery times (NaN values are ignored)."""
    return float(np.nanmean(minutes))


def on_time_rate(minutes, limit=ON_TIME_LIMIT):
    """Percentage of deliveries that finished within `limit` minutes."""
    values = np.asarray(minutes, dtype=float)
    values = values[~np.isnan(values)]
    if values.size == 0:
        return 0.0
    return float(np.mean(values <= limit) * 100)


def percentile_90(minutes):
    """Delivery time that 90% of orders beat."""
    values = np.asarray(minutes, dtype=float)
    return float(np.nanpercentile(values, 90))


def delay_status(avg_minutes, on_time_pct):
    """Rule-based label used to flag restaurants and zones."""
    late_pct = 100 - on_time_pct
    if avg_minutes > SLOW_AVERAGE and late_pct > LATE_SHARE_LIMIT:
        return "DELAYED"
    if avg_minutes > SLOW_AVERAGE or late_pct > LATE_SHARE_LIMIT:
        return "WATCH"
    return "OK"


class DeliverySummary:
    """Holds the headline numbers so they are easy to print and save."""

    def __init__(self, minutes):
        values = np.asarray(minutes, dtype=float)
        values = values[~np.isnan(values)]
        self.count = int(values.size)
        self.mean = float(values.mean())
        self.median = float(np.median(values))
        self.p90 = float(np.percentile(values, 90))
        self.std = float(values.std())
        self.on_time = on_time_rate(values)

    def as_dict(self):
        return {
            "Orders with delivery time": self.count,
            "Average delivery (min)": round(self.mean, 1),
            "Median delivery (min)": round(self.median, 1),
            "90th percentile (min)": round(self.p90, 1),
            "Std deviation (min)": round(self.std, 1),
            f"On-time rate (<= {ON_TIME_LIMIT} min) %": round(self.on_time, 1),
        }
