
import os
import joblib
import random
import pandas as pd


# Configuration
MODEL_PATH = "models/ride_acceptance_model_v2.joblib"
DATA_PATH = "data/driver_ride_history.csv"

AVAILABILITY_RATE = 0.75
MAX_DRIVERS = 5

INDIVIDUAL_DRIVER_THRESHOLD = 0.70
OVERALL_RIDE_THRESHOLD = 0.65

TIMEZONE = "Asia/Kolkata"


# Load model and driver history
model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None

df = pd.read_csv(DATA_PATH)

df["request_datetime"] = pd.to_datetime(
    df["request_datetime"], utc=True
).dt.tz_convert(TIMEZONE)

df = df.sort_values("request_datetime")

# Load drivers dynamically
drivers = df[["driver_id", "vehicle_type"]].drop_duplicates("driver_id")


def simulate_drivers(ride_details):

    if model is None:
        raise RuntimeError("Trained prediction model is unavailable")

    vehicle = ride_details["vehicle_type"]

    # Get prediction and pickup times
    prediction_time = pd.Timestamp.now(tz=TIMEZONE)

    pickup_time = pd.Timestamp(
        ride_details["pickup_datetime"]
    )

    if pickup_time.tzinfo is None:
        pickup_time = pickup_time.tz_localize(TIMEZONE)
    else:
        pickup_time = pickup_time.tz_convert(TIMEZONE)

    # Find matching vehicle drivers
    matching_drivers = drivers[
        drivers["vehicle_type"] == vehicle
    ]

    if matching_drivers.empty:
        raise RuntimeError(f"No {vehicle} drivers found")

    # Consistent random simulation
    rng = random.Random(
        f"{ride_details['from_location']}-"
        f"{ride_details['to_location']}-"
        f"{ride_details['distance_km']}-"
        f"{vehicle}-"
        f"{prediction_time}"
    )

    # Simulate available drivers and pickup distances
    available_drivers = []

    for _, driver in matching_drivers.iterrows():

        if rng.random() < AVAILABILITY_RATE:

            available_drivers.append({
                "driver_id": driver["driver_id"],
                "pickup_distance": round(rng.uniform(0.1, 5), 2)
            })

    if not available_drivers:
        raise RuntimeError("No available drivers found")

    # Select nearest 5 drivers
    selected_drivers = sorted(
        available_drivers,
        key=lambda driver: driver["pickup_distance"]
    )[:MAX_DRIVERS]

    # Historical records before prediction time
    history = df[
        (df["request_datetime"] < prediction_time)
        & (df["driver_id"].isin(matching_drivers["driver_id"]))
    ]
    print ("history ====  ",history)
    driver_results = []

    for driver in selected_drivers:

        driver_id = driver["driver_id"]
        pickup_distance = driver["pickup_distance"]

        # Get driver history
        driver_history = history[
            history["driver_id"] == driver_id
        ]

        offer_count = len(driver_history)
        # Overall acceptance rate (all past rides of this driver)
        acceptance_rate = (
            driver_history["accepted"].mean()
            if offer_count else 0.5
        )
        print("overall aceptance of that driver ", acceptance_rate)

        # Latest 20 acceptance rate (only the last 20 rides of this driver)
        recent_rate = (
            driver_history.tail(20)["accepted"].mean()
            if offer_count else 0.5
        )
        print("latest 20 rides ", recent_rate)
        pickup_duration = round(
            pickup_distance * rng.uniform(2, 4), 1
        )

        # Prepare all 11 model features
        feature = {
            "distance_km": ride_details["distance_km"],
            "fare_amount": ride_details["fare_amount"],
            "pickup_distance_km": pickup_distance,
            "estimated_duration_min": ride_details["estimated_duration_min"],
            "pickup_hour": pickup_time.hour,
            "pickup_minute": pickup_time.minute,
            "pickup_day_of_week": pickup_time.weekday(),
            "historical_offer_count": offer_count,
            "historical_acceptance_rate": acceptance_rate,
            "recent_acceptance_rate": recent_rate,
            "vehicle_bike": int(vehicle == "bike"),
        }

        input_data = pd.DataFrame(
            [feature]
        ).reindex(
            columns=model.feature_names_in_,
            fill_value=0
        )

        # Predict acceptance
        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        driver_results.append({
            "name": driver_id,
            "driver_id": driver_id,
            "id": int(driver_id.split("_")[1]),
            "vehicle": vehicle,
            "pickup_distance_km": pickup_distance,
            "pickup_duration_min": pickup_duration,
            "historical_acceptance_rate_percent": round(
                acceptance_rate * 100, 2
            ),
            "recent_acceptance_rate_percent": round(
                recent_rate * 100, 2
            ),
            "acceptance_probability_percent": round(
                probability * 100, 2
            ),
            "predicted_acceptance": (
                probability >= INDIVIDUAL_DRIVER_THRESHOLD
            ),
        })

    # Find best driver
    best_driver = max(
        driver_results,
        key=lambda driver: driver["acceptance_probability_percent"]
    )

    # Calculate average probability of nearest 5
    final_prediction_percent = round(
        sum(
            driver["acceptance_probability_percent"]
            for driver in driver_results
        ) / len(driver_results),
        2
    )

    # Overall booking decision
    booking_status = (
        "approved"
        if final_prediction_percent >= OVERALL_RIDE_THRESHOLD * 100
        else "rejected"
    )

    # Display results
    print("\n--- NEAREST DRIVER PREDICTIONS ---")

    for driver in driver_results:
        print(
            f"{driver['driver_id']} | "
            f"Pickup: {driver['pickup_distance_km']} km | "
            f"History: {driver['historical_acceptance_rate_percent']}% | "
            f"Prediction: {driver['acceptance_probability_percent']}%"
        )

    print(f"\nOverall probability: {final_prediction_percent}%")
    print(f"Booking status: {booking_status}")

    return {
        "selected_vehicle": vehicle,
        "total_drivers": len(drivers),
        "matching_drivers": len(matching_drivers),
        "available_drivers": len(available_drivers),
        "selected_drivers": len(selected_drivers),
        "final_prediction_percent": final_prediction_percent,
        "best_driver": best_driver,
        "drivers": driver_results,
        "booking_status": booking_status,
    }
