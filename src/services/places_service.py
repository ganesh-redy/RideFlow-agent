
import os
import requests

from dotenv import load_dotenv
from pathlib import Path
from src.services.maps_service import compute_route 



# Load .env from project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

MAPS_API_KEY = os.getenv("MAPS_API_KEY")


ROUTES_API_URL_placeid ="https://places.googleapis.com/v1/places:autocomplete"

def autocomplete_place(place: str):
    """ fetch the place id by user given place """

    
    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    # HTTP headers
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": MAPS_API_KEY,
    }
    payload = {
            "input": place ,
            "includedRegionCodes": ["in"],
            "languageCode": "en"
        }

    # Send request to Google Routes API
    response = requests.post(
        ROUTES_API_URL_placeid,
        headers=headers,
        json=payload,
        timeout=30.0
    )
    data = response.json()


    suggestions = data.get("suggestions", [])

    if not suggestions:
        raise ValueError(f"No matching place found: {place}")

    prediction = suggestions[0].get("placePrediction")
    print(data)
       

        
    return data["suggestions"][0]["placePrediction"]["placeId"]



def get_place_details(placeid: str):
    """ It will take the place id and get the output put """


    if not MAPS_API_KEY:
            raise ValueError("MAPS_API_KEY is missing from .env")
    
    if not placeid:
        raise ValueError("Place ID cannot be empty")

    places_details_url = (
        f"https://places.googleapis.com/v1/places/{placeid}"
    )

    headers = {
        "X-Goog-Api-Key": MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "id,displayName,formattedAddress,location"
        )
    }

    response = requests.get(
        places_details_url,
        headers=headers,
        timeout=30.0
    )

    response.raise_for_status()

    data = response.json()

    location = data.get("location", {})

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if latitude is None or longitude is None:
        raise ValueError(
            f"Coordinates not found for Place ID: {placeid}"
        )

    return {
        "place_id": data.get("id"),
        "name": data.get("displayName", {}).get("text"),
        "address": data.get("formattedAddress"),
        "latitude": latitude,
        "longitude": longitude
    }



def get_place_reviews(place_id: str):
    """Fetch customer reviews for a restaurant using Google Places API."""

    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    if not place_id:
        raise ValueError("Place ID cannot be empty")

    url = f"https://places.googleapis.com/v1/places/{place_id}"

    headers = {
        "X-Goog-Api-Key": MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "id,"
            "displayName,"
            "rating,"
            "userRatingCount,"
            "reviews"
        )
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    reviews = []

    for review in data.get("reviews", []):

        text_data = review.get("text", {})

        reviews.append({
            "rating": review.get("rating"),
            "review_text": text_data.get("text"),
            "author": review.get("authorAttribution", {}).get(
                "displayName"
            ),
            "publish_time": review.get("publishTime")
        })

    return {
        "place_id": data.get("id"),
        "restaurant_name": data.get("displayName", {}).get("text"),
        "restaurant_rating": data.get("rating"),
        "total_reviews": data.get("userRatingCount"),
        "reviews": reviews
    }


def get_route_coordinates(from_place: str, to_place: str):
    """Main function to process both origin and destination."""
    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")
    from_place_id= autocomplete_place(from_place)
    to_place_id= autocomplete_place(to_place)
    # Step 2: Get Coordinates
    origin_details = get_place_details(from_place_id)
    dest_details = get_place_details(to_place_id)
    result= compute_route(origin=origin_details,destination=dest_details)
    return {
        "origin_details" : origin_details,
        "dest_details" : dest_details,
        "final": result,
        "distance_km": result["distance_km"],
        "duration_minutes": result["duration_minutes"],
        "encoded_polyline": result["encoded_polyline"]
    }



def search_nearby_restaurants(latitude, longitude, radius=2000):
    """Search for nearby restaurants using Google Places API (New)."""

    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    url = "https://places.googleapis.com/v1/places:searchNearby"

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "places.id,"
            "places.displayName,"
            "places.formattedAddress,"
            "places.location,"
            "places.rating,"
            "places.userRatingCount,"
            "places.types,"
            "places.googleMapsUri"
        )
    }

    payload = {
        "includedTypes": ["restaurant"],
        "maxResultCount": 10,
        "locationRestriction": {
            "circle": {
                "center": {
                    "latitude": latitude,
                    "longitude": longitude
                },
                "radius": radius
            }
        }
    }

    response = requests.post(
        url=url,
        headers=headers,
        json=payload,
        timeout=30.0
    )

    # Check whether the API request succeeded
    response.raise_for_status()

    # Extract Google's JSON response
    data = response.json()

    # Extract the restaurant list
    restaurants = data.get("places", [])

    return {
        "total_restaurants": len(restaurants),
        "restaurants": restaurants
    }
# def filter_restaurants_by_rating(latitude, longitude):
#     result = search_nearby_restaurants(latitude, longitude)

#     filtered = []

#     for restaurant in result["restaurants"]:
#         rating = restaurant.get("rating")

#         if rating is not None and rating >= 3.5:
#             filtered.append(restaurant)

#     return {
#         "total_restaurants": len(filtered),
#         "restaurants": filtered
#     }


def filter_restaurants_by_rating(restaurants):
    """Keep restaurants with a rating of 3.5 or higher."""

    filtered_restaurants = []

    for restaurant in restaurants:
        rating = restaurant.get("rating")

        if rating is not None and rating >= 3.5:
            filtered_restaurants.append(restaurant)

    return {
        "total_restaurants": len(filtered_restaurants),
        "restaurants": filtered_restaurants
    }


def get_filtered_nearby_restaurants(latitude, longitude, radius=2000):
    """Search nearby restaurants and apply rating filtering."""

    # Step 1: Search nearby restaurants
    search_result = search_nearby_restaurants(
        latitude=latitude,
        longitude=longitude,
        radius=radius
    )

    # Step 2: Extract restaurant list
    restaurants = search_result["restaurants"]

    # Step 3: Filter restaurants by rating
    filtered_result = filter_restaurants_by_rating(restaurants)

    return filtered_result



def reverse_geocode(latitude: float, longitude: float):
    """Convert GPS coordinates into a readable address."""

    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    url = "https://maps.googleapis.com/maps/api/geocode/json"

    params = {
        "latlng": f"{latitude},{longitude}",
        "key": MAPS_API_KEY,
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    if data.get("status") != "OK":
        raise ValueError(
            data.get("error_message", data.get("status", "Geocoding failed"))
        )

    return {
        "formatted_address": data["results"][0]["formatted_address"],
        "latitude": latitude,
        "longitude": longitude,
    }



def search_place_suggestions(query: str):
    """Return Google Places autocomplete suggestions."""

    if not MAPS_API_KEY:
        raise ValueError("MAPS_API_KEY is missing from .env")

    if not query or len(query.strip()) < 2:
        return []

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "suggestions.placePrediction.placeId,"
            "suggestions.placePrediction.text.text,"
            "suggestions.placePrediction.structuredFormat.mainText.text,"
            "suggestions.placePrediction.structuredFormat.secondaryText.text"
        ),
    }

    payload = {
        "input": query.strip(),
        "includedRegionCodes": ["in"],
        "languageCode": "en",
    }

    response = requests.post(
        "https://places.googleapis.com/v1/places:autocomplete",
        headers=headers,
        json=payload,
        timeout=15,
    )

    response.raise_for_status()
    data = response.json()

    suggestions = []

    for item in data.get("suggestions", []):
        prediction = item.get("placePrediction")

        if not prediction:
            continue

        suggestions.append({
            "place_id": prediction.get("placeId"),
            "description": prediction.get("text", {}).get("text", ""),
            "main_text": prediction.get(
                "structuredFormat", {}
            ).get("mainText", {}).get("text", ""),
            "secondary_text": prediction.get(
                "structuredFormat", {}
            ).get("secondaryText", {}).get("text", ""),
        })

    return suggestions

