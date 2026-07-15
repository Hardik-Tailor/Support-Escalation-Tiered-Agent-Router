import csv
import os
from datetime import datetime

from config import LOG_FILE


def _ensure_log_file():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "query", "tier", "confidence"])


def log_resolution(query: str, tier: str, confidence: int):
    """Append one row every time a query is resolved by a tier."""
    _ensure_log_file()
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(timespec="seconds"), query, tier, confidence])


def get_stats() -> dict:
    """Return how many queries each tier has resolved so far."""
    _ensure_log_file()
    stats = {"tier1": 0, "tier2": 0}
    with open(LOG_FILE, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["tier"] in stats:
                stats[row["tier"]] += 1
    return stats
