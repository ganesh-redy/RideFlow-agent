
from src.agents.food_agent import food_agent

state = {
    "latitude": 17.4933,
    "longitude": 78.3965,
    "restaurants": [],
    "food_options": [],
    "recommendations": [],
    "status": "started",
    "error": None
}

print("\n========== STARTING FOOD AGENT ==========\n")

result = food_agent.invoke(state)

# 1. Workflow status
print("\n========== WORKFLOW STATUS ==========")
print("Status:", result.get("status"))
print("Error:", result.get("error"))

# 2. Google Places results
restaurants = result.get("restaurants", [])

print("\n========== GOOGLE PLACES ==========")
print("Total restaurants:", len(restaurants))

for restaurant in restaurants:
    name = restaurant.get("displayName", {}).get("text")
    rating = restaurant.get("rating")
    address = restaurant.get("formattedAddress")
    

    print(f"Name: {name}")
    print(f"Rating: {rating}")
    print(f"Address: {address}")
    print("Maps URL:", restaurant.get("googleMapsUri"))
    

    
    print("-" * 40)

# 3. IndiaRestros menu results
food_options = result.get("food_options", [])

print("\n========== INDIARESTROS MENUS ==========")
print("Total restaurant records:", len(food_options))

total_menu_items = 0
restaurants_with_menu = 0
restaurants_without_menu = 0

for item in food_options:
    restaurant_name = item.get("restaurant_name")
    menu = item.get("menu", [])
    menu_available = item.get("menu_available", False)

    print(f"\nRestaurant: {restaurant_name}")
    print("Menu available:", menu_available)

    if menu_available:
        restaurants_with_menu += 1
        total_menu_items += len(menu)

        print("Menu item count:", len(menu))

        for dish in menu[:3]:
            print("Dish:", dish)
    else:
        restaurants_without_menu += 1
        print("No menu available")
        print("Error:", item.get("error"))

print("\nRestaurants with menus:", restaurants_with_menu)
print("Restaurants without menus:", restaurants_without_menu)
print("Total menu items:", total_menu_items)

# 4. Gemini recommendations
print("\n========== GEMINI RECOMMENDATIONS ==========")

recommendations = result.get("recommendations")

recommendations = result.get("recommendations")

print("Type:", type(recommendations))
print("Recommendations:", recommendations)

print("\n========== TEST COMPLETED ==========")
