
from fastapi import APIRouter, HTTPException
from typing import Literal
from pydantic import BaseModel, Field
import uuid
from datetime import datetime, timedelta

from src.ml.driver_simulation import simulate_drivers

router = APIRouter(prefix="/rides", tags=["rides"])

prediction_store = {}
booking_store = {}


class RidePredictionRequest(BaseModel):

    from_location: str = Field(min_length=2)
    
    to_location: str = Field(min_length=2)

    distance_km: float = Field(gt=0)

    fare_amount: float = Field(gt=0)

    estimated_duration_min: float = Field(gt=0)

    vehicle_type: Literal["bike", "auto"]

    pickup_hour: int = Field(ge=0, le=23)

    pickup_day_of_week: int = Field(ge=0, le=6)

    pickup_latitude: float = Field(ge=-90, le=90)

    pickup_longitude: float = Field(ge=-180, le=180)


@router.get("/")
def get_rides():
    return {"message": "Ride API is working"}


@router.post("/predict")
def predict_ride(request: RidePredictionRequest):
    cleanup_expired_predictions()

    ride_details = request.model_dump()

    try:
        result = simulate_drivers(ride_details)

        # Generate unique prediction ID
        prediction_id = str(uuid.uuid4())
        time = datetime.now()


        # Store complete simulation results
        prediction_store[prediction_id] = {
                "ride_details": ride_details,
                "simulation_result": result,
                "time" : time
            }
        


        return {
            "prediction_id": prediction_id,
            "ride_acceptance_probability": result[
                "final_prediction_percent"
            ]
        }

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e),
        )

class RideBookingRequest(BaseModel):
    prediction_id: str
@router.post("/book")
def book_ride(request: RideBookingRequest):
    cleanup_expired_predictions()

    prediction_id = request.prediction_id

    # Check whether prediction exists
    stored_data = prediction_store.get(prediction_id)

    if stored_data is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found or expired"
        )

    # Prevent duplicate booking
    if prediction_id in booking_store:
        raise HTTPException(
            status_code=409,
            detail="This prediction has already been booked"
        )

    ride_details = stored_data["ride_details"]
    result = stored_data["simulation_result"]
    # TEMPORARY: Force rejection for testing


    # Check booking approval status
    if result["booking_status"] != "approved":
        raise HTTPException(
            status_code=400,
            detail="Ride booking rejected. No suitable driver available."
        )

    best_driver = result["best_driver"]

    # Generate unique booking ID
    booking_id = str(uuid.uuid4())

    # Prepare booking details
    booking_details = {
        "booking_id": booking_id,
        "booking_status": result["booking_status"],
        "driver_name": best_driver["name"],
        "driver_id": best_driver["id"],
        "vehicle_type": best_driver["vehicle"],
        "pickup_distance_km": best_driver["pickup_distance_km"],
        "pickup_duration_min": best_driver["pickup_duration_min"],
        "from_location": ride_details["from_location"],
        "to_location": ride_details["to_location"]
    }

    # Store booking using prediction ID
    booking_store[prediction_id] = booking_details

    return booking_details



@router.get("/booking/{booking_id}")
def get_booking(booking_id: str):

    for booking in booking_store.values():
        if booking["booking_id"] == booking_id:
            return booking

    raise HTTPException(
        status_code=404,
        detail="Booking not found"
    )

def cleanup_expired_predictions():

    now = datetime.now()

    for prediction_id, data in list(prediction_store.items()):

        expiry_time = data["time"] + timedelta(minutes=10)

        if now > expiry_time:
            prediction_store.pop(prediction_id)



# here this for single predection so i remove 
# from fastapi import APIRouter, HTTPException
# import pandas as pd
# from typing import Literal
# from pydantic import BaseModel, Field
# import os
# import joblib
# from src.ml.driver_simulation import simulate_drivers

# router = APIRouter(prefix="/rides", tags=["rides"])

# # Load the trained model if it exists
# path = "models/ride_acceptance_model.joblib"

# if os.path.exists(path):
#     model = joblib.load(path)
# else:
#     model = None
#     print("No trained model was found")


# class RideSimulationRequest(BaseModel):
#     distance_km: float = Field(gt=0)
#     fare_amount: float = Field(gt=0)
#     estimated_duration_min: float = Field(gt=0)

#     pickup_hour: int = Field(ge=0, le=23)
#     pickup_day_of_week: int = Field(ge=0, le=6)

#     pickup_latitude: float = Field(ge=-90, le=90)
#     pickup_longitude: float = Field(ge=-180, le=180)


# @router.post("/simulate")
# def simulate_ride(request: RideSimulationRequest):

#     ride_details = request.model_dump()

#     result = simulate_drivers(ride_details)

#     return result


# class RidePredictionRequest(BaseModel):
#     distance_km: float = Field(gt=0)
#     fare_amount: float = Field(gt=0)
#     pickup_distance_km: float = Field(ge=0)
#     estimated_duration_min: float = Field(gt=0)
#     vehicle_type: Literal["bike", "auto"]

#     pickup_hour: int = Field(ge=0, le=23)
#     pickup_day_of_week: int = Field(ge=0, le=6)
#     pickup_latitude: float = Field(ge=-90, le=90)
#     pickup_longitude: float = Field(ge=-180, le=180)


# @router.get("/")
# def get_rides():
#     return {"message": "List of rides"}


# @router.post("/predict")
# def predict_ride(request: RidePredictionRequest):
#     if model is None:
#         raise HTTPException(
#             status_code=503,
#             detail="Trained prediction model is unavailable",
#         )

#     feature = {
#         "distance_km": request.distance_km,
#         "fare_amount": request.fare_amount,
#         "pickup_distance_km": request.pickup_distance_km,
#         "estimated_duration_min": request.estimated_duration_min,
#         "pickup_hour": request.pickup_hour,
#         "pickup_day_of_week": request.pickup_day_of_week,
#         "pickup_latitude": request.pickup_latitude,
#         "pickup_longitude": request.pickup_longitude,
#         "vehicle_type_bike": int(request.vehicle_type == "bike"),
#     }
#     print("input from rider")
#     print(feature)
#     input_data = pd.DataFrame([feature])

#     # Match the exact feature order used during training
#     input_data = input_data.reindex(
#         columns=model.feature_names_in_,
#         fill_value=0,
#     )

#     probability = float(model.predict_proba(input_data)[0][1])

#     return {
#         "acceptance_probability_percent": round(probability * 100, 2),
#         "predicted_acceptance": probability >= 0.5,
#     }


# python -m compileall src/api/routes/raides.py
# uvicorn main:app --reload