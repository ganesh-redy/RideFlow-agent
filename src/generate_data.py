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
]

os.makedirs("data", exist_ok=True)

if not os.path.exists(path):
    try:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()

            for _ in range(2000):
                distance = round(random.uniform(1, 20), 2)
                fare = round(30 + distance * random.uniform(8, 15), 2)
                pickup_distance = round(random.uniform(0.1, 5), 2)
                duration = round(distance * random.uniform(2, 4), 1)
                vehicle = random.choice(["bike", "auto"])

                # acceptance_score = (
                #     0.8
                #     - pickup_distance * 0.12
                #     + min(fare / 200, 0.2)
                #     - distance * 0.01
                # )

                # accepted = int(random.random() < acceptance_score)
                acceptance_score = (
                    0.9
                    - pickup_distance * 0.12
                    + min(fare / 200, 0.2)
                    - distance * 0.01
                    + (0.1 if vehicle == "bike" else 0)
                )

                acceptance_score = max(0.05, min(0.95, acceptance_score))
                accepted = int(random.random() < acceptance_score)

                writer.writerow({
                    "distance_km": distance,
                    "fare_amount": fare,
                    "pickup_distance_km": pickup_distance,
                    "estimated_duration_min": duration,
                    "vehicle_type": vehicle,
                    "accepted": accepted,
                })

        print(f"Generated 2000 rides in {path}")

    except Exception as e:
        print(f"Error generating data: {e}")