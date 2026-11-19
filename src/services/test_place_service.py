
from src.services.places_service import get_route_coordinates,search_nearby_restaurants
import random

pickup = "Madhapur, Hyderabad"
destination = "Gachibowli, Hyderabad"



from src.services.places_service import get_place_reviews

place_id = "ChIJ9w7ow5-RyzsRtavBSb0DnpA"

result = get_place_reviews(place_id)

print("Restaurant:", result["restaurant_name"])
print("Rating:", result["restaurant_rating"])
print("Total reviews:", result["total_reviews"])

print("\n========== CUSTOMER REVIEWS ==========")

for review in result["reviews"]:
    print("Rating:", review["rating"])
    print("Review:", review["review_text"])
    print("-" * 50)











# try:
#     result = get_route_coordinates(
#         from_place=pickup,
#         to_place=destination
#     )
#     result2=search_nearby_restaurants(latitude=17.4933, longitude=78.3965)
#     print("====================== result 2====================== ")
#     print(result2)
#     print("\n========== PICKUP DETAILS ==========")
#     print(result["origin_details"])

#     print("\n========== DESTINATION DETAILS ==========")
#     print(result["dest_details"])
#     print("\n============ DISTANCE KM , DURATION ================== ")
#     print(result["final"])
#     distance_km= result["final"]["distance_km"]
#     origin=result["final"]["origin"]["name"]
#     dest=result["final"]["destination"]["name"]
#     duration_minutes= result["final"]["duration_minutes"]
#     fare = round(30 + distance_km * random.uniform(8, 15), 2)
#     encoded_polyline=result["final"]["encoded_polyline"]
#     print(f"""\n ========== RIDE DETAILS ========== 
#               \n Pickup: {origin}
#               \n Destination: Gachibowli, Hyderabad

#               \n Distance: {distance_km} km
#                \n Duration: {duration_minutes} minutes
#                \n Fare: {fare}

#                 \n========== ROUTE INFORMATION ==========

#                 \nEncoded Polyline: {encoded_polyline}


#         """)

# except Exception as error:
#     print(f"Error: {error}")




