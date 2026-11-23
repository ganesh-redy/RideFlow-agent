
import os
import joblib
import random
import pandas as pd

# Load trained model
MODEL_PATH = "models/ride_acceptance_model.joblib"

if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
else:
    model = None


def simulate_drivers(ride_details):

    if model is None:
        raise RuntimeError("Trained prediction model is unavailable")

    # Five simulated drivers
    driver_details = [
        {"name": "ram", "id": 55},
        {"name": "joy", "id": 75},
        {"name": "olive", "id": 25},
        {"name": "alma", "id": 12},
        {"name": "yash", "id": 63},
    ]

    driver_results = []
    total_acceptance_probability = 0

    # Passenger-selected vehicle
    selected_vehicle = ride_details["vehicle_type"]

    # Create a consistent seed for the same ride
    # Exclude pickup time so driver details remain unchanged
    seed_data = (
        f"{ride_details['from_location']}-"
        f"{ride_details['to_location']}-"
        f"{ride_details['distance_km']}-"
        f"{selected_vehicle}-"
        f"{ride_details['pickup_latitude']}-"
        f"{ride_details['pickup_longitude']}"
    )

    rng = random.Random(seed_data)

    for driver in driver_details:

        # Generate consistent driver-specific details
        pickup_distance = round(
            rng.uniform(0.1, 3), 2
        )

        pickup_duration = round(
            pickup_distance * rng.uniform(2, 4), 1
        )

        # Assign a consistent vehicle
        vehicle = rng.choice(["bike", "auto"])

        # Skip drivers whose vehicle does not match
        if vehicle != selected_vehicle:
            continue

        # Prepare prediction features
        feature = {
            "distance_km": ride_details["distance_km"],
            "fare_amount": ride_details["fare_amount"],
            "pickup_distance_km": pickup_distance,
            "estimated_duration_min": ride_details["estimated_duration_min"],
            "pickup_hour": ride_details["pickup_hour"],
            "pickup_minute": ride_details.get("pickup_minute", 0),
            "pickup_day_of_week": ride_details["pickup_day_of_week"],
            "pickup_latitude": ride_details["pickup_latitude"],
            "pickup_longitude": ride_details["pickup_longitude"],
            "bike": int(vehicle == "bike"),
        }

        input_data = pd.DataFrame([feature])

        # Match exact training feature order
        input_data = input_data.reindex(
            columns=model.feature_names_in_,
            fill_value=0,
        )

        # Predict acceptance probability
        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        probability_percent = round(
            probability * 100, 2
        )

        driver_results.append({
            "name": driver["name"],
            "id": driver["id"],
            "vehicle": vehicle,
            "pickup_distance_km": pickup_distance,
            "pickup_duration_min": pickup_duration,
            "acceptance_probability_percent": probability_percent,
            "predicted_acceptance": probability >= 0.5,
        })

        total_acceptance_probability += probability_percent

    # Check whether matching drivers exist
    if not driver_results:
        raise RuntimeError(
            f"No simulated {selected_vehicle} drivers found"
        )

    # Calculate average acceptance probability
    final_prediction_percent = round(
        total_acceptance_probability / len(driver_results),
        2,
    )

    # Find the best matching driver
    best_driver = max(
        driver_results,
        key=lambda driver: driver["acceptance_probability_percent"],
    )

    # Booking approval threshold
    APPROVAL_THRESHOLD = 70

    if best_driver["acceptance_probability_percent"] >= APPROVAL_THRESHOLD:
        booking_status = "approved"
    else:
        booking_status = "rejected"

    return {
        "selected_vehicle": selected_vehicle,
        "matching_drivers": len(driver_results),
        "final_prediction_percent": final_prediction_percent,
        "best_driver": best_driver,
        "drivers": driver_results,
        "booking_status": booking_status,
    }

