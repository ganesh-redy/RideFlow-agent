
from typing import TypedDict, Optional, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import GoogleGenerativeAI
from dotenv import load_dotenv

from src.services.places_service import get_filtered_nearby_restaurants
from src.services.menu_service import get_food_recommendations
from src.services.places_service import (
    get_filtered_nearby_restaurants,
    get_place_reviews
)


load_dotenv()

# Gemini initialization
llm = GoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)


class FoodAgentState(TypedDict):
    latitude: float
    longitude: float

    restaurants: List[Dict[str, Any]]
    food_options: List[Dict[str, Any]]

    recommendations: List[Dict[str, Any]]

    status: str
    error: Optional[str]


# Node 1: Fetch nearby restaurants
def fetch_restaurants(state: FoodAgentState):
    """Fetch nearby restaurants using Google Places."""

    try:
        latitude = state["latitude"]
        longitude = state["longitude"]

        result = get_filtered_nearby_restaurants(
            latitude,
            longitude
        )

        restaurants = result.get("restaurants", [])
        print("restaurant details", restaurants)

        return {
            "restaurants": restaurants,
            "status": "restaurants_fetched",
            "error": None
        }

    except Exception as e:
        return {
            "restaurants": [],
            "status": "restaurant_fetch_failed",
            "error": str(e)
        }


# Node 2: Fetch menus from IndiaRestros

def from_restaurants_fetch_details(state: FoodAgentState):
    """Fetch menus and customer reviews for every restaurant."""

    restaurants_list = state["restaurants"]
    food_options = []

    for restaurant in restaurants_list:

        restaurant_name = restaurant.get(
            "displayName", {}
        ).get("text", "Unknown Restaurant")

        print(f"\nFetching details for: {restaurant_name}")

        # Restaurant metadata from Google Places
        restaurant_data = {
            "restaurant_name": restaurant_name,
            "restaurant_rating": restaurant.get("rating"),
            "restaurant_link": restaurant.get("googleMapsUri"),
            "restaurant_address": restaurant.get("formattedAddress"),
            "menu_available": False,
            "menu": [],
            "customer_reviews": [],
            "review_fetch_error": None,
            "menu_fetch_error": None
        }

        # Fetch menu
        try:
            menu_result = get_food_recommendations(restaurant)

            if menu_result:
                restaurant_data["menu_available"] = True
                restaurant_data["menu"] = menu_result

        except Exception as e:
            restaurant_data["menu_fetch_error"] = str(e)
            print(f"Menu error: {e}")

        # Fetch customer reviews for every restaurant
        try:
            review_result = get_place_reviews(
                restaurant.get("id")
            )

            restaurant_data["customer_reviews"] = (
                review_result.get("reviews", [])
            )

            print(
                f"Reviews fetched: "
                f"{len(restaurant_data['customer_reviews'])}"
            )

        except Exception as e:
            restaurant_data["review_fetch_error"] = str(e)
            print(f"Review error: {e}")

        food_options.append(restaurant_data)

    return {
        "food_options": food_options,
        "status": "restaurant_details_fetched"
    }


# Node 3: Gemini food recommendations

def food_recommands(state: FoodAgentState):

    food_options = state["food_options"]

    prompt = f"""
    You are the RideFlow AI Food Recommendation Agent.

    Your task is to identify the best food items at each restaurant
    using available menu information and actual customer reviews.

    Analyze every restaurant independently.

    RULES:

    1. MENU ANALYSIS
       - If a menu is available, recommend dishes only from that menu.
       - Use the exact menu price.
       - Do not invent menu items or prices.

    2. CUSTOMER REVIEW ANALYSIS
       - Identify food items mentioned in customer reviews.
       - Give higher priority to dishes with positive feedback.
       - Consider repeated positive mentions as stronger evidence.
       - Consider negative reviews and reduce the priority of
         dishes receiving negative feedback.
       - Do not treat a single negative delivery complaint as
         evidence that the food itself is poor.

    3. COMBINE MENU AND REVIEWS
       - Prioritize dishes appearing in both the menu and
         positive customer reviews.
       - If a dish appears in reviews but not in the available
         menu, label it as review-mentioned and menu-unverified.
       - If no menu is available, use actual review-mentioned
         dishes where possible.
       - If reviews contain no useful food information, provide
         clearly labelled AI suggestions based on restaurant type.

    4. PRICE
       - Use prices only from the supplied menu.
       - If a price is unavailable, return null.

    5. RESTAURANT INFORMATION
       - Use the supplied actual restaurant rating.
       - Use the supplied Google Maps URL.
       - Never invent ratings or links.

    6. RECOMMENDATION LABELS
       Use one of:
       - Menu + Review Verified
       - Menu Verified
       - Review Mentioned - Menu Unverified
       - AI Suggested - Not Verified

    OUTPUT:
    Return a valid JSON array.
    Do not include Markdown code fences.

    Each object must contain:
    - restaurant_name
    - suggested_food
    - price
    - restaurant_rating
    - restaurant_link
    - recommendation_type
    - review_evidence
    - note

    Food information:
    {food_options}
    """

    result = llm.invoke(prompt)

    print("Gemini recommendations:", result)

    return {
        "recommendations": result,
        "status": "recommendations_generated"
    }



# Build LangGraph workflow
graph = StateGraph(FoodAgentState)

graph.add_node("fetch", fetch_restaurants)
graph.add_node("food_details", from_restaurants_fetch_details)
graph.add_node("recommand", food_recommands)

graph.add_edge(START, "fetch")
graph.add_edge("fetch", "food_details")
graph.add_edge("food_details", "recommand")
graph.add_edge("recommand", END)

food_agent = graph.compile()
