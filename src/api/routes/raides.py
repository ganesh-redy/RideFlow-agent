
from fastapi import APIRouter, HTTPException
from typing import Literal
from pydantic import BaseModel, Field
import uuid, time

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from src.agents.future_ride_agent import agent_graph
from src.ml.driver_simulation import simulate_drivers

router = APIRouter(prefix="/rides", tags=["rides"])

prediction_store = {}
booking_store = {}
prediction_store_future = {}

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
    
    # Matches valid 24-hour formats from 00:00 to 23:59
    book_time: str = Field(pattern=r"^(0?[0-9]|1[0-9]|2[0-3]):[0-5][0-9]$")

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
    today = datetime.now()
    try:
        parsed_time = datetime.strptime(request.book_time, "%H:%M")
        pickup_dt = parsed_time.replace(year=today.year, month=today.month, day=today.day)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use HH:MM")

    # 2. Dump Pydantic details to a dictionary 
    ride_details = request.model_dump()
    
    # 3. Derive ML features safely using datetime properties
    ride_details["pickup_datetime"] = pickup_dt.isoformat()  # String format for JSON safety
    ride_details["pickup_hour"] = pickup_dt.hour
    ride_details["pickup_minute"] = pickup_dt.minute
    ride_details["pickup_day_of_week"] = pickup_dt.weekday()
    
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
            "pickup_latitude": request.pickup_latitude,
            "pickup_longitude": request.pickup_longitude,
            "pickup_datetime": pickup_dt.isoformat(),

            "original_probability": float(
                result["final_prediction_percent"]
            ),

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
            "ride_acceptance_probability": final_agent_output["best_prediction"]["probability"],
            "agent_summary": final_agent_output["final_suggestion"],  # Any extra state modified by agent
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

        prediction_store_future[prediction_id] = {
            "ride_details": ride_details,
            "simulation_result": result,
            "time": datetime.now(IST)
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