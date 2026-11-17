from fastapi import APIRouter, HTTPException
from typing import Literal
from pydantic import BaseModel, Field

from src.services.maps_service import compute_route

router = APIRouter(prefix="/maps", tags=["Google map"])
class Location(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
class RouteRequest(BaseModel):
    origin: Location
    destination: Location
    travel_mode: Literal["DRIVE", "TWO_WHEELER"] = "DRIVE"

@router.post("/route")
def get_route(request: RouteRequest):

    try:
        result = compute_route(
            origin=request.origin.model_dump(),
            destination=request.destination.model_dump(),
            travel_mode=request.travel_mode
        )

        return {
            "success": True,
            "route": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )
