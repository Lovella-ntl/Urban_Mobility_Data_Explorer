"""Clean the raw taxi trips and work out the extra columns.

Put the raw file at data/train/train.csv, then from the project root:
    python backend/data_processing/clean.py

Writes data/processed/trips_clean.csv (rows kept) and
data/processed/excluded_log.csv (rows rejected, with the reason).
"""
import csv
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = ROOT / "data" / "train" / "train.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
CLEAN_FILE = OUTPUT_DIR / "trips_clean.csv"
EXCLUDED_FILE = OUTPUT_DIR / "excluded_log.csv"

# Limits for a believable trip
MIN_DURATION, MAX_DURATION = 60, 3 * 60 * 60  # seconds
MIN_DISTANCE_KM = 0.1
MAX_SPEED_KMH = 120
LATITUDES = (40.5, 40.95)     # New York City
LONGITUDES = (-74.27, -73.65)

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

CLEAN_COLUMNS = [
    "id", "vendor_id", "pickup_hour", "time_of_day", "pickup_datetime",
    "dropoff_datetime", "day_of_week", "passenger_count", "pickup_latitude",
    "pickup_longitude", "dropoff_latitude", "dropoff_longitude",
    "store_and_fwd_flag", "trip_duration", "distance_km", "speed_kmh",
]
EXCLUDED_COLUMNS = [
    "id", "vendor_id", "pickup_datetime", "dropoff_datetime",
    "passenger_count", "trip_duration", "reason",
]


def time_of_day(hour):
    if 5 <= hour < 12:
        return "Morning"
    if 12 <= hour < 17:
        return "Afternoon"
    if 17 <= hour < 21:
        return "Evening"
    return "Night"


def haversine_km(lat1, lon1, lat2, lon2):
    """Straight-line distance between two points on the Earth."""
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(a))


def in_city(latitude, longitude):
    return (LATITUDES[0] <= latitude <= LATITUDES[1]
            and LONGITUDES[0] <= longitude <= LONGITUDES[1])


def clean_row(row):
    """Return (cleaned row, None) if the trip is kept, otherwise (None, reason)."""
    if any(value in (None, "") for value in row.values()):
        return None, "missing value"
    try:
        vendor = int(row["vendor_id"])
        passengers = int(row["passenger_count"])
        duration = int(row["trip_duration"])
        pickup = datetime.fromisoformat(row["pickup_datetime"])
        dropoff = datetime.fromisoformat(row["dropoff_datetime"])
        start = float(row["pickup_latitude"]), float(row["pickup_longitude"])
        end = float(row["dropoff_latitude"]), float(row["dropoff_longitude"])
    except ValueError:
        return None, "invalid value"

    if row["store_and_fwd_flag"] not in ("Y", "N"):
        return None, "invalid value"
    if dropoff <= pickup:
        return None, "dropoff not after pickup"
    if not 1 <= passengers <= 6:
        return None, "invalid passenger count"
    if duration < MIN_DURATION:
        return None, "duration too short"
    if duration > MAX_DURATION:
        return None, "duration too long"
    if not (in_city(*start) and in_city(*end)):
        return None, "outside New York City"

    distance = haversine_km(*start, *end)
    if distance < MIN_DISTANCE_KM:
        return None, "distance too short"
    speed = distance / (duration / 3600)
    if speed > MAX_SPEED_KMH:
        return None, "speed too high"

    return {
        **row,
        "vendor_id": vendor,
        "passenger_count": passengers,
        "trip_duration": duration,
        "pickup_hour": pickup.hour,
        "time_of_day": time_of_day(pickup.hour),
        "day_of_week": DAYS[pickup.weekday()],
        "distance_km": round(distance, 3),
        "speed_kmh": round(speed, 2),
    }, None


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    seen, reasons, kept = set(), Counter(), 0

    with open(RAW_FILE, newline="", encoding="utf-8") as raw, \
         open(CLEAN_FILE, "w", newline="", encoding="utf-8") as clean, \
         open(EXCLUDED_FILE, "w", newline="", encoding="utf-8") as excluded:
        clean_writer = csv.DictWriter(clean, CLEAN_COLUMNS, extrasaction="ignore")
        excluded_writer = csv.DictWriter(excluded, EXCLUDED_COLUMNS, extrasaction="ignore")
        clean_writer.writeheader()
        excluded_writer.writeheader()

        for row in csv.DictReader(raw):
            if row["id"] in seen:
                trip, reason = None, "duplicate id"
            else:
                seen.add(row["id"])
                trip, reason = clean_row(row)

            if trip:
                clean_writer.writerow(trip)
                kept += 1
            else:
                excluded_writer.writerow({**row, "reason": reason})
                reasons[reason] += 1

    print(f"kept: {kept:,}")
    print(f"excluded: {sum(reasons.values()):,}")
    for reason, total in reasons.most_common():
        print(f"  {reason}: {total:,}")


if __name__ == "__main__":
    main()
