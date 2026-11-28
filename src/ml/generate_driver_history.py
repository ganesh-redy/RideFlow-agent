
import csv
import os
import random

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


# Configuration
PATH = "data/driver_ride_history.csv"
TOTAL_RIDES = 10000
TOTAL_DRIVERS = 25
TIMEZONE = ZoneInfo("Asia/Kolkata")

FIELDS = [
    "request_datetime",
    "driver_id",
    "distance_km",
    "fare_amount",
    "pickup_distance_km",
    "estimated_duration_min",
    "vehicle_type",
    "accepted",
    "pickup_hour",
    "pickup_minute",
    "pickup_day_of_week",
]

os.makedirs("data", exist_ok=True)


if not os.path.exists(PATH):

    random.seed(42)

    # Create 25 driver profiles
    drivers = []

    for i in range(TOTAL_DRIVERS):

        drivers.append({
            "driver_id": f"ID_{i + 1:03d}",
            "vehicle_type": "bike" if i < 13 else "auto",
            "acceptance_tendency": random.uniform(0.50, 0.85),
        })

    # Generate ride records
    records = []

    start_time = (
        datetime.now(TIMEZONE) - timedelta(days=90)
    )

    for _ in range(TOTAL_RIDES):

        driver = random.choice(drivers)

        # Ride details
        distance = round(random.uniform(1, 20), 2)
        pickup_distance = round(random.uniform(0.1, 5), 2)

        if driver["vehicle_type"] == "bike":
            fare = round(20 + distance * 10, 2)
        else:
            fare = round(30 + distance * 13, 2)

        duration = round(
            distance * random.uniform(2, 4), 1
        )

        # Request time
        request_time = start_time + timedelta(
            seconds=random.randint(0, 90 * 24 * 60 * 60)
        )

        pickup_hour = request_time.hour
        pickup_minute = request_time.minute
        pickup_day = request_time.weekday()

        minute_of_day = pickup_hour * 60 + pickup_minute

        # Time bonus
        morning_peak = 8 * 60 + 30
        evening_peak = 18 * 60 + 30

        morning_bonus = max(
            0,
            0.10 * (
                1 - abs(minute_of_day - morning_peak) / 150
            )
        )

        evening_bonus = max(
            0,
            0.10 * (
                1 - abs(minute_of_day - evening_peak) / 180
            )
        )

        time_bonus = max(morning_bonus, evening_bonus)

        # Weekend bonus
        weekend_bonus = (
            0.05 if pickup_day >= 5 else 0
        )

        # Fare score
        fare_per_km = fare / distance

        fare_score = min(
            max((fare_per_km - 8) / 25, 0),
            1
        ) * 0.15

        # Acceptance score
        acceptance_score = (
            driver["acceptance_tendency"]
            + 0.08
            + fare_score
            - pickup_distance * 0.055
            - distance * 0.003
            + (0.02 if driver["vehicle_type"] == "bike" else 0)
            + time_bonus
            + weekend_bonus
        )

        acceptance_score = max(
            0.05,
            min(0.95, acceptance_score)
        )

        accepted = int(
            random.random() < acceptance_score
        )

        records.append({
            "request_datetime": request_time.isoformat(),
            "driver_id": driver["driver_id"],
            "distance_km": distance,
            "fare_amount": fare,
            "pickup_distance_km": pickup_distance,
            "estimated_duration_min": duration,
            "vehicle_type": driver["vehicle_type"],
            "accepted": accepted,
            "pickup_hour": pickup_hour,
            "pickup_minute": pickup_minute,
            "pickup_day_of_week": pickup_day,
        })

    # Sort chronologically
    records.sort(
        key=lambda record: record["request_datetime"]
    )

    # Save CSV
    with open(PATH, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDS
        )

        writer.writeheader()
        writer.writerows(records)

    accepted_count = sum(
        record["accepted"] for record in records
    )

    print("Dataset generated successfully!")
    print("Total rides:", len(records))
    print("Total drivers:", TOTAL_DRIVERS)
    print("Accepted:", accepted_count)
    print("Rejected:", TOTAL_RIDES - accepted_count)

    print(
        "Acceptance rate:",
        round(accepted_count / TOTAL_RIDES * 100, 2),
        "%"
    )

else:
    print(
        f"{PATH} already exists. "
        "Delete it before regenerating."
    )
