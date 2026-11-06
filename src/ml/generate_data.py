
import csv
import os
import random

path = "data/rides.csv"

FIELDS = [
    "distance_km",
    "fare_amount",
    "pickup_distance_km",
    "estimated_duration_min",
    "vehicle_type",
    "accepted",
    "pickup_hour",
    "pickup_day_of_week",
    "pickup_latitude",
    "pickup_longitude",
]

os.makedirs("data", exist_ok=True)

if not os.path.exists(path):
    try:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()

            for _ in range(2000):
                # Generate ride details
                distance = round(random.uniform(1, 20), 2)
                fare = round(30 + distance * random.uniform(8, 15), 2)
                pickup_distance = round(random.uniform(0.1, 5), 2)
                duration = round(distance * random.uniform(2, 4), 1)
                vehicle = random.choice(["bike", "auto"])

                # Generate pickup time
                pickup_hour = random.randint(0, 23)
                pickup_day_of_week = random.randint(0, 6)

                # Generate synthetic pickup location around Hyderabad
                pickup_latitude = round(random.uniform(17.30, 17.55), 6)
                pickup_longitude = round(random.uniform(78.30, 78.60), 6)

                # Synthetic time-based effects
                time_bonus = (
                    0.10
                    if 7 <= pickup_hour <= 10 or 17 <= pickup_hour <= 20
                    else 0
                )
                weekend_bonus = (
                    0.05 if pickup_day_of_week >= 5 else 0
                )

                # Synthetic location-based effect
                location_bonus = (
                    0.05 if pickup_latitude >= 17.45 else 0
                )

                # Calculate acceptance score
                acceptance_score = (
                    0.75
                    - pickup_distance * 0.12
                    + min(fare / 200, 0.2)
                    - distance * 0.01
                    + (0.1 if vehicle == "bike" else 0)
                    + time_bonus
                    + weekend_bonus
                    + location_bonus
                )

                # Keep probability within 5%–95%
                acceptance_score = max(
                    0.05,
                    min(0.95, acceptance_score),
                )

                # Generate binary acceptance label
                accepted = int(
                    random.random() < acceptance_score
                )

                # Save ride record
                writer.writerow({
                    "distance_km": distance,
                    "fare_amount": fare,
                    "pickup_distance_km": pickup_distance,
                    "estimated_duration_min": duration,
                    "vehicle_type": vehicle,
                    "accepted": accepted,
                    "pickup_hour": pickup_hour,
                    "pickup_day_of_week": pickup_day_of_week,
                    "pickup_latitude": pickup_latitude,
                    "pickup_longitude": pickup_longitude,
                })

        print(f"Generated 2000 rides in {path}")

    except Exception as e:
        print(f"Error generating data: {e}")
else:
    print(f"{path} already exists. Delete it to regenerate the dataset.")
