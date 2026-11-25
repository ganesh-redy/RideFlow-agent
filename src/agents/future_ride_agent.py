
from typing import TypedDict, Any
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import time

from langgraph.graph import StateGraph, START, END
from langchain_google_genai import GoogleGenerativeAI
from dotenv import load_dotenv

from src.ml.driver_simulation import simulate_drivers


IST = ZoneInfo("Asia/Kolkata")

load_dotenv()

# Gemini initialization
llm = GoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
    
)


# 1. Agent state
class FutureRideState(TypedDict):
    from_location: str
    to_location: str
    distance_km: float
    fare_amount: float
    estimated_duration_min: float
    vehicle_type: str
    pickup_datetime: str
    pickup_latitude: float
    pickup_longitude: float

    original_probability: float
    predictions: list[dict[str, Any]]
    all_predictions: list[dict[str, Any]]
    best_prediction: dict[str, Any]
    comparison_summary: str
    final_suggestion: str
   
# 2. Receive passenger request
def receive_ride_request(state: FutureRideState):

    pickup_dt = datetime.fromisoformat(
        state["pickup_datetime"]
    )

    if pickup_dt.tzinfo is None:
        pickup_dt = pickup_dt.replace(tzinfo=IST)
    else:
        pickup_dt = pickup_dt.astimezone(IST)

    return {
        "pickup_datetime": pickup_dt.isoformat()
    }


# 3. Generate five predictions
def generate_predictions(state: FutureRideState):
    
    pickup_dt = datetime.fromisoformat(
        state["pickup_datetime"]
    )

    offsets = [-60, -30, 30, 45]

    predictions = []

    for offset in offsets:

        slot = pickup_dt + timedelta(minutes=offset)

        # Skip past pickup times
        if slot < datetime.now(IST):
            continue
        

        ride_details = {
            "from_location": state["from_location"],
            "to_location": state["to_location"],
            "distance_km": state["distance_km"],
            "fare_amount": state["fare_amount"],
            "estimated_duration_min": state["estimated_duration_min"],
            "vehicle_type": state["vehicle_type"],
            "pickup_hour": slot.hour,
            "pickup_minute": slot.minute,
            "pickup_day_of_week": slot.weekday(),
            "pickup_latitude": state["pickup_latitude"],
            "pickup_longitude": state["pickup_longitude"]
        }
        start_time = time.perf_counter()
        result = simulate_drivers(ride_details)
        execution_time = time.perf_counter() - start_time
        predictions.append({
            "time": slot.isoformat(),
            "probability": float(
                result["final_prediction_percent"]
            ),
           "execution_seconds": round(execution_time, 3)
        })
        
    if not predictions:
        raise ValueError("No future pickup times available.")
    print("prediction list", predictions)
    return {"predictions": predictions}


# 4. Compare predictions
def compare_predictions(state: FutureRideState):

    original = {
        "time": state["pickup_datetime"],
        "probability": float(state["original_probability"])
    }

    all_predictions = [original] + state["predictions"]

    prompt = f"""
    You are a ride prediction comparison assistant.

    Compare the original pickup time and all alternative pickup times.

    Prediction results:
    {all_predictions}

    Identify the highest acceptance probability.
    Explain which time is best.

    If two options have equal probabilities, prefer the original
    requested pickup time.

    Do not modify any probability or pickup time.
    """

    response = llm.invoke(prompt)

    # Python ensures the correct maximum is selected.
    # Original option wins when probabilities are equal.
    best = max(
        all_predictions,
        key=lambda item: item["probability"]
    )

    print("All predictions:", all_predictions)
    print("Comparison result:", response)
    print("Best prediction:", best)

    return {
        "all_predictions": all_predictions,
        "best_prediction": best,
        "comparison_summary": str(response).strip()
    }
    
 

# 5. Generate recommendation using Gemini
def generate_recommendation(state: FutureRideState):

    best = state["best_prediction"]

    best_time = datetime.fromisoformat(
        best["time"]
    ).strftime("%I:%M %p")

    probability = best["probability"]

    prompt = f"""
    You are a friendly ride planning assistant.

    Passenger journey:
    {state['from_location']} to {state['to_location']}

    Original requested time:
    {state['pickup_datetime']}

    All prediction results:
    {state['all_predictions']}

    Comparison:
    {state['comparison_summary']}

    Best pickup time:
    {best_time}

    Acceptance probability:
    {probability}%

    Explain the recommendation in one short,
    friendly sentence.

    Keep the time and probability unchanged.
    Do not guarantee captain acceptance.
    Do not suggest booking automatically.
    """

    print("RECOMMENDATION NODE STARTED")

    response = llm.invoke(prompt)

    print("GEMINI RESPONSE:", response)

    return {
        "final_suggestion": str(response).strip()
    }


# 6. Build LangGraph
workflow = StateGraph(FutureRideState)

workflow.add_node("receive_request",receive_ride_request)

workflow.add_node("generate_predictions",generate_predictions)

workflow.add_node("compare_predictions",compare_predictions)

workflow.add_node(
    "generate_recommendation",
    generate_recommendation
)

workflow.add_edge(START, "receive_request")

workflow.add_edge("receive_request","generate_predictions")

workflow.add_edge("generate_predictions","compare_predictions")

workflow.add_edge("compare_predictions","generate_recommendation")

workflow.add_edge("generate_recommendation",END)

agent_graph = workflow.compile()



