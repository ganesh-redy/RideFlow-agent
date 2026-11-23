
import os
import requests

from dotenv import load_dotenv
from pathlib import Path


# Load .env from project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

MAPS_API_KEY = os.getenv("MAPS_API_KEY")

ROUTES_API_URL = (
    "https://routes.googleapis.com/directions/v2:computeRoutes"
)


def compute_route(
    origin: dict,
    destination: dict,
    travel_mode: str = "DRIVE"
):
    """Calculate a route using Google Routes API."""

    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    # Validate coordinates
    for name, location in [
        ("origin", origin),
        ("destination", destination)
    ]:
        if not isinstance(location, dict):
            raise ValueError(f"{name} must be a dictionary")

        if "latitude" not in location or "longitude" not in location:
            raise ValueError(
                f"{name} must contain latitude and longitude"
            )

        if not -90 <= location["latitude"] <= 90:
            raise ValueError(f"Invalid {name} latitude")

        if not -180 <= location["longitude"] <= 180:
            raise ValueError(f"Invalid {name} longitude")

    # HTTP headers
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "routes.duration,"
            "routes.distanceMeters,"
            "routes.polyline.encodedPolyline"
        )
    }

    # Request payload
    payload = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": origin["latitude"],
                    "longitude": origin["longitude"]
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": destination["latitude"],
                    "longitude": destination["longitude"]
                }
            }
        },
        "travelMode": travel_mode,
        "routingPreference": "TRAFFIC_AWARE"
    }

    # Send request to Google Routes API
    response = requests.post(
        ROUTES_API_URL,
        headers=headers,
        json=payload,
        timeout=30.0
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("routes"):
        raise RuntimeError("Google Routes API returned no routes")

    route = data["routes"][0]

    # Extract route information
    distance_meters = route["distanceMeters"]
    duration_seconds = int(route["duration"].removesuffix("s"))

    return {
        "origin": origin,
        "destination": destination,
        "distance_km": round(distance_meters / 1000, 2),
        "duration_minutes": round(duration_seconds / 60, 2),
        "encoded_polyline": route["polyline"]["encodedPolyline"]
    }





def compute_explore_route(
    origin: dict,
    destination: dict,
    travel_mode: str = "TWO_WHEELER"
):
    """Calculate an independent Maps route without ride prediction."""

    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    allowed_modes = {"TWO_WHEELER", "WALK"}

    if travel_mode not in allowed_modes:
        raise ValueError(
            "Travel mode must be TWO_WHEELER or WALK"
        )

    for name, location in [
        ("origin", origin),
        ("destination", destination)
    ]:
        if not isinstance(location, dict):
            raise ValueError(f"{name} must be a dictionary")

        latitude = location.get("latitude")
        longitude = location.get("longitude")

        if latitude is None or longitude is None:
            raise ValueError(
                f"{name} must contain latitude and longitude"
            )

        if not -90 <= latitude <= 90:
            raise ValueError(f"Invalid {name} latitude")

        if not -180 <= longitude <= 180:
            raise ValueError(f"Invalid {name} longitude")

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "routes.duration,"
            "routes.distanceMeters,"
            "routes.polyline.encodedPolyline"
        )
    }

    payload = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": origin["latitude"],
                    "longitude": origin["longitude"]
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": destination["latitude"],
                    "longitude": destination["longitude"]
                }
            }
        },
        "travelMode": travel_mode
    }

    # Traffic-aware routing preference is only used for driving.
    response = requests.post(
        ROUTES_API_URL,
        headers=headers,
        json=payload,
        timeout=30.0
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("routes"):
        raise RuntimeError(
            "Google Routes API returned no routes"
        )

    route = data["routes"][0]

    distance_meters = route["distanceMeters"]
    duration_seconds = int(
        route["duration"].removesuffix("s")
    )

    return {
        "origin": origin,
        "destination": destination,
        "travel_mode": travel_mode,
        "distance_km": round(distance_meters / 1000, 2),
        "duration_minutes": round(duration_seconds / 60, 2),
        "encoded_polyline": route["polyline"]["encodedPolyline"]
    }






# origin = {
#     "latitude": 17.4933,
#     "longitude": 78.3996
# }

# destination = {
#     "latitude": 17.4435,
#     "longitude": 78.3772
# }


