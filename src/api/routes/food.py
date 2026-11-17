
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from src.food_discovery.route_utils import FoodDiscoveryTracker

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

    return {
        "success": True,
        "session_id": tracker.session_id,
        "result": result
    }
