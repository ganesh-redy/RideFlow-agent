
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from src.food_discovery.route_utils import FoodDiscoveryTracker
from src.agents.food_agent import food_agent


router = APIRouter(prefix="/food", tags=["food"])

# Stores independent trackers for each session
food_store_with_session_id = {}


class CurrentLocationLatLong(BaseModel):
    longitude: float
    latitude: float
    accuracy: float
    session_id: Optional[str] = None


@router.post("/track-location")
def track_location(response: CurrentLocationLatLong):

    # First request: create a new tracker
    if response.session_id is None:

        tracker = FoodDiscoveryTracker()

        food_store_with_session_id[tracker.session_id] = tracker

    else:
        # Subsequent requests: retrieve existing tracker
        tracker = food_store_with_session_id.get(response.session_id)

        if tracker is None:
            raise HTTPException(
                status_code=404,
                detail="Invalid or expired session ID."
            )

    result = tracker.update_location(
        latitude=response.latitude,
        longitude=response.longitude,
        accuracy=response.accuracy
    )
    
    recommendations = None

    if result.get("search_due") is True:

        state = {
            "latitude": response.latitude,
            "longitude": response.longitude,
            "restaurants": [],
            "food_options": [],
            "recommendations": [],
            "status": "started",
            "error": None
        }

        agent_result = food_agent.invoke(state)

        recommendations = agent_result.get("recommendations")

    return {
        "success": True,
        "session_id": tracker.session_id,
        "tracking": result,
        "recommendations": recommendations
    }
