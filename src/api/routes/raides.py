
from fastapi import APIRouter, HTTPException
from typing import Literal
from pydantic import BaseModel, Field
import uuid, time,random

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from src.agents.future_ride_agent import agent_graph
from src.ml.driver_simulation import simulate_drivers
from src.services.places_service import get_route_coordinates

router = APIRouter(prefix="/rides", tags=["rides"])

prediction_store = {}
booking_store = {}


IST = ZoneInfo("Asia/Kolkata")


class RidePredictionRequest(BaseModel):

    from_location: str = Field(min_length=2)

    to_location: str = Field(min_length=2)

    distance_km: float = Field(gt=0)

    fare_amount: float = Field(gt=0)

    estimated_duration_min: float = Field(gt=0)

    vehicle_type: Literal["bike", "auto"]

    pickup_datetime: datetime

    pickup_latitude: float = Field(ge=-90, le=90)

    pickup_longitude: float = Field(ge=-180, le=180)


#future ride prediction
class RidePredictionRequest_future(BaseModel):

    from_location: str = Field(min_length=2)

    to_location: str = Field(min_length=2)

    distance_km: float = Field(gt=0)

    fare_amount: float = Field(gt=0)
    
    
    pickup_datetime: datetime

    estimated_duration_min: float = Field(gt=0)

    vehicle_type: Literal["bike", "auto"]


    pickup_latitude: float = Field(ge=-90, le=90)

    pickup_longitude: float = Field(ge=-180, le=180)


@router.get("/")
def get_rides():
    return {"message": "Ride API is working"}




@router.post("/future")
def future_time_predict(request: RidePredictionRequest_future):
    # 1. Parse string using datetime to easily get .hour, .minute, and .weekday()
    # Using datetime.now() ensures correct current year/month/day rules
     # 1. Get current time in Indian Standard Time
    current_time = datetime.now(IST)

    # 2. Read selected pickup datetime
    pickup_dt = request.pickup_datetime

    # 3. Validate timezone
    if pickup_dt.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="Pickup datetime must include timezone information."
        )

    # 4. Convert pickup time to IST
    pickup_dt = pickup_dt.astimezone(IST)

    # 5. Validate future pickup time
    time_difference = pickup_dt - current_time

    if time_difference.total_seconds() <= 0:
        raise HTTPException(
            status_code=400,
            detail="Pickup time must be in the future."
        )

    if time_difference > timedelta(hours=24):
        raise HTTPException(
            status_code=400,
            detail="Future ride prediction is available only within the next 24 hours."
        )
    # # 2. Dump Pydantic details to a dictionary 
    # ride_details = request.model_dump()
    
    # # 3. Derive ML features safely using datetime properties
    # ride_details["pickup_datetime"] = pickup_dt.isoformat()  # String format for JSON safety
    # ride_details["pickup_hour"] = pickup_dt.hour
    # ride_details["pickup_minute"] = pickup_dt.minute
    # ride_details["pickup_day_of_week"] = pickup_dt.weekday()
    ride_details = request.model_dump()

    prediction_dt = datetime.now(IST)

    ride_details["pickup_datetime"] = pickup_dt.isoformat()
    ride_details["prediction_datetime"] = prediction_dt.isoformat()
    
    try:
        # 4. Run ML Simulation
        result = simulate_drivers(ride_details)
        prediction_id = str(uuid.uuid4())
        
        # # 5. Store data internally
        # prediction_store[prediction_id] = {
        #     "ride_details": ride_details,
        #     "simulation_result": result,
        #     "time": pickup_dt.isoformat()
        # }
        #send to agent 
    
        agent_initial_state = {
            "from_location": request.from_location,
            "to_location": request.to_location,
            "distance_km": request.distance_km,
            "fare_amount": request.fare_amount,
            "estimated_duration_min": request.estimated_duration_min,
            "vehicle_type": request.vehicle_type,
            "prediction_datetime": prediction_dt.isoformat(),
            "pickup_latitude": request.pickup_latitude,
            "pickup_longitude": request.pickup_longitude,
            "pickup_datetime": pickup_dt.isoformat(),

            "original_probability": float(
                result["final_prediction_percent"],
            
            ),
            "original_drivers": result["drivers"],

            "predictions": [],
            "all_predictions": [],
            "best_prediction": {},
            "comparison_summary": "",
            "final_suggestion": ""
        }

        # 5. Invoke LangGraph with the combined data payload
        final_agent_output = agent_graph.invoke(agent_initial_state)

        # 6. Return the finalized state containing all info to your user
        return {
    "prediction_id": prediction_id,

    # Original requested pickup time
    "original_probability": final_agent_output["original_probability"],

    # All requested and alternative pickup-time predictions
    "predictions": final_agent_output["predictions"],
    "all_predictions": final_agent_output["all_predictions"],

    # Best recommended pickup time
    "best_prediction": final_agent_output["best_prediction"],
    "ride_acceptance_probability": final_agent_output["best_prediction"]["probability"],

    # Gemini comparison and recommendation
    "comparison_summary": final_agent_output["comparison_summary"],
    "agent_summary": final_agent_output["final_suggestion"]

}
    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )
 
    


@router.post("/predict")
def predict_ride(request: RidePredictionRequest):

    cleanup_expired_predictions()

    # Convert pickup datetime to Indian Standard Time
    pickup_dt = request.pickup_datetime

    if pickup_dt.tzinfo is None:
        pickup_dt = pickup_dt.replace(tzinfo=IST)
    else:
        pickup_dt = pickup_dt.astimezone(IST)

    # Prepare ride details
    ride_details = request.model_dump(exclude={"pickup_datetime"})

    # Derive ML time features automatically
    ride_details["pickup_datetime"] = pickup_dt
    ride_details["pickup_hour"] = pickup_dt.hour
    ride_details["pickup_minute"] = pickup_dt.minute
    ride_details["pickup_day_of_week"] = pickup_dt.weekday()
    print(ride_details)

    try:
        result = simulate_drivers(ride_details)

        prediction_id = str(uuid.uuid4())

        prediction_store[prediction_id] = {
            "ride_details": ride_details,
            "simulation_result": result,
            "time": datetime.now(IST)
        }
        
        return {
            "prediction_id": prediction_id,
            "ride_acceptance_probability": result[
                "final_prediction_percent"
            ],
            "booking_status": result["booking_status"]
        }
   
    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )






class RideBookingRequest(BaseModel):
    prediction_id: str


@router.post("/book")
def book_ride(request: RideBookingRequest):

    cleanup_expired_predictions()

    prediction_id = request.prediction_id

    stored_data = prediction_store.get(prediction_id)

    if stored_data is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found"
        )

    if prediction_id in booking_store:
        raise HTTPException(
            status_code=409,
            detail="This prediction has already been booked"
        )

    ride_details = stored_data["ride_details"]
    result = stored_data["simulation_result"]

    if result["booking_status"] != "approved":
        raise HTTPException(
            status_code=400,
            detail="Ride booking rejected due to low acceptance probability"
        )

    selected_driver = result["best_driver"]

    booking_id = str(uuid.uuid4())

    booking_store[prediction_id] = {
        "booking_id": booking_id,
        "prediction_id": prediction_id,
        "ride_details": ride_details,
        "driver_details": selected_driver,
        "booking_status": "confirmed",
        "booking_time": datetime.now(IST)
    }

    return {
        "message": "Ride booked successfully",
        "booking_id": booking_id,
        "prediction_id": prediction_id,
        "booking_status": "confirmed",
        "driver_details": selected_driver
    }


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

    now = datetime.now(IST)

    for prediction_id, data in list(prediction_store.items()):

        expiry_time = data["time"] + timedelta(minutes=10)

        if now > expiry_time:
            prediction_store.pop(prediction_id)



# fare calution, take the from amnd to details then pass the Places API → Coordinates

# Routes API → Distance and duration

# Fare calculation → Estimated fare and 

class Estimation(BaseModel):
    origin: str
    destination: str
    vehicle_type: Literal["bike", "auto"]
    pickup_datetime: datetime
    ride_type: Literal["normal", "future"] = "normal"



@router.post("/estimate")
def estimate(request: Estimation):

    try:
        # 1. Calculate route using Google APIs
        result = get_route_coordinates(
            from_place=request.origin,
            to_place=request.destination
        )

        origin_details = result["origin_details"]
        destination_details = result["dest_details"]

        origin = origin_details["name"]
        dest = destination_details["name"]

        distance_km = result["distance_km"]
        duration_minutes = result["duration_minutes"]
        encoded_polyline = result["encoded_polyline"]

        # 2. Deterministic vehicle-based fare calculation
        fare_rates = {
            "bike": {
                "base_fare": 20,
                "per_km": 10
            },
            "auto": {
                "base_fare": 30,
                "per_km": 13
            }
        }

        selected_rate = fare_rates[request.vehicle_type]

        fare = round(
            selected_rate["base_fare"]
            + distance_km * selected_rate["per_km"],
            2
        )

        # 3. Prepare common ride details
        ride_details = {
            "from_location": origin,
            "to_location": dest,
            "distance_km": distance_km,
            "fare_amount": fare,
            "estimated_duration_min": duration_minutes,
            "vehicle_type": request.vehicle_type,
            "pickup_latitude": origin_details["latitude"],
            "pickup_longitude": origin_details["longitude"]
        }

        # 4. Select prediction flow
        if request.ride_type == "normal":

            prediction_request = RidePredictionRequest(
                **ride_details,
                pickup_datetime=request.pickup_datetime
            )

            prediction_result = predict_ride(prediction_request)

        else:

            future_request = RidePredictionRequest_future(
                **ride_details,
                pickup_datetime=request.pickup_datetime
            )

            prediction_result = future_time_predict(future_request)

        # 5. Return estimation response
        return {
            "success": True,
            "ride_type": request.ride_type,
            "ride_details": {
                "pickup": origin,
                "destination": dest,
                "pickup_address": origin_details["address"],
                "destination_address": destination_details["address"],
                "pickup_latitude": origin_details["latitude"],
                "pickup_longitude": origin_details["longitude"],
                "destination_latitude": destination_details["latitude"],
                "destination_longitude": destination_details["longitude"],
                "distance_km": distance_km,
                "duration_minutes": duration_minutes,
                "fare_amount": fare,
                "encoded_polyline": encoded_polyline
            },
            "prediction": prediction_result
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))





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