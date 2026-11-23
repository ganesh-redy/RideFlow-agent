
from fastapi import APIRouter, HTTPException, Query
from typing import Literal
from pydantic import BaseModel, Field

from src.services.maps_service import (
    compute_route,
    compute_explore_route,
)

from src.services.places_service import (
    reverse_geocode,
    search_place_suggestions,
    get_place_details,
)


router = APIRouter(
    prefix="/maps",
    tags=["Google map"]
)


# -----------------------------------
# Request Models
# -----------------------------------

class Location(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class RouteRequest(BaseModel):
    origin: Location
    destination: Location
    travel_mode: Literal[
        "DRIVE",
        "TWO_WHEELER",
        "WALK"
    ] = "DRIVE"


# -----------------------------------
# Route Calculation
# -----------------------------------

@router.post("/route")
def get_route(request: RouteRequest):
    try:
        origin = request.origin.model_dump()
        destination = request.destination.model_dump()

        if request.travel_mode == "DRIVE":
            result = compute_route(
                origin=origin,
                destination=destination,
                travel_mode="DRIVE"
            )

        else:
            result = compute_explore_route(
                origin=origin,
                destination=destination,
                travel_mode=request.travel_mode
            )

        return {
            "success": True,
            "route": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


# -----------------------------------
# Reverse Geocoding
# -----------------------------------

@router.get("/reverse-geocode")
def get_current_address(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180)
):
    try:
        result = reverse_geocode(
            latitude=latitude,
            longitude=longitude
        )

        return {
            "success": True,
            "location": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


# -----------------------------------
# Places Autocomplete
# -----------------------------------

@router.get("/autocomplete")
def autocomplete_location(
    query: str = Query(..., min_length=2)
):
    try:
        suggestions = search_place_suggestions(query)

        return {
            "success": True,
            "suggestions": suggestions
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

@router.get("/place-details")
def get_location_details(
    place_id: str = Query(..., min_length=1)
):
    try:
        result = get_place_details(place_id)

        return {
            "success": True,
            "location": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )