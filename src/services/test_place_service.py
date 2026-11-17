
from src.services.places_service import get_route_coordinates
import random

pickup = "Madhapur, Hyderabad"
destination = "Gachibowli, Hyderabad"

try:
    result = get_route_coordinates(
        from_place=pickup,
        to_place=destination
    )

    print("\n========== PICKUP DETAILS ==========")
    print(result["origin_details"])

    print("\n========== DESTINATION DETAILS ==========")
    print(result["dest_details"])
    print("\n============ DISTANCE KM , DURATION ================== ")
    print(result["final"])
    distance_km= result["final"]["distance_km"]
    origin=result["final"]["origin"]["name"]
    dest=result["final"]["destination"]["name"]
    duration_minutes= result["final"]["duration_minutes"]
    fare = round(30 + distance_km * random.uniform(8, 15), 2)
    encoded_polyline=result["final"]["encoded_polyline"]
    print(f"""\n ========== RIDE DETAILS ========== 
              \n Pickup: {origin}
              \n Destination: Gachibowli, Hyderabad

              \n Distance: {distance_km} km
               \n Duration: {duration_minutes} minutes
               \n Fare: {fare}

                \n========== ROUTE INFORMATION ==========

                \nEncoded Polyline: {encoded_polyline}


        """)

except Exception as error:
    print(f"Error: {error}")




