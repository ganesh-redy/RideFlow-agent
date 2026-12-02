
from typing import TypedDict, Optional, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import GoogleGenerativeAI
# from langchain.agents import create_agent
from dotenv import load_dotenv
import json

from src.services.places_service import (
    get_filtered_nearby_restaurants,
    get_place_reviews
)
from src.services.menu_service import get_food_recommendations


load_dotenv()

llm = GoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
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
    try:
        result = get_filtered_nearby_restaurants(
            state["latitude"],
            state["longitude"]
        )

        restaurants = result.get("restaurants", [])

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


# Node 2: Fetch menus, reviews and restaurant coordinates
def from_restaurants_fetch_details(state: FoodAgentState):

    food_options = []

    for restaurant in state["restaurants"]:

        restaurant_name = restaurant.get(
            "displayName", {}
        ).get("text", "Unknown Restaurant")

        location = restaurant.get("location", {})

        restaurant_data = {
            "restaurant_name": restaurant_name,
            "restaurant_id": restaurant.get("id"),
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "restaurant_rating": restaurant.get("rating"),
            "restaurant_link": restaurant.get("googleMapsUri"),
            "restaurant_address": restaurant.get("formattedAddress"),
            "menu_available": False,
            "menu": [],
            "customer_reviews": [],
            "review_fetch_error": None,
            "menu_fetch_error": None
        }

        try:
            menu_result = get_food_recommendations(restaurant)

            if menu_result:
                restaurant_data["menu_available"] = True
                restaurant_data["menu"] = menu_result

        except Exception as e:
            restaurant_data["menu_fetch_error"] = str(e)
            print(f"Menu error for {restaurant_name}: {e}")

        try:
            review_result = get_place_reviews(
                restaurant.get("id")
            )

            restaurant_data["customer_reviews"] = (
                review_result.get("reviews", [])
            )

        except Exception as e:
            restaurant_data["review_fetch_error"] = str(e)
            print(f"Review error for {restaurant_name}: {e}")

        food_options.append(restaurant_data)

    return {
        "food_options": food_options,
        "status": "restaurant_details_fetched"
    }


# Node 3: Generate Gemini food recommendations

def food_recommands(state: FoodAgentState):

    food_options = state["food_options"]

    if not food_options:
        return {
            "recommendations": [],
            "status": "no_restaurants_found",
            "error": None
        }

    prompt = f"""
You are the RideFlow AI Food Quality Ranking Agent.

Your task is to identify the BEST 10 food dishes across
all supplied restaurants.

EVALUATION CRITERIA:

1. Dish-specific positive customer feedback.
2. Repeated positive mentions across different reviews.
3. Dish-specific negative feedback and complaints.
4. Restaurant Google rating.
5. Total number of restaurant ratings as a confidence signal.
6. Actual menu verification.

RANKING RULES:

- Give preference to dishes with repeated positive feedback.
- Penalize dishes with repeated negative feedback.
- Consider restaurant rating, but do not treat it as a dish rating.
- Prefer menu-verified dishes when review evidence is comparable.
- Review-mentioned dishes may be included when menu data is
  unavailable, but label them clearly.
- Never invent dish names, prices, ratings or review evidence.
- Do not treat unrelated restaurant reviews as dish-specific evidence.
- Do not recommend a dish solely because its restaurant has a high rating.
- Return at most 10 recommendations.
- Return fewer than 10 if the available evidence is insufficient.
- Order recommendations from strongest evidence to weakest.

RECOMMENDATION LABELS:

- Menu + Review Verified
- Menu Verified
- Review Mentioned - Menu Unverified

Return ONLY a valid JSON array without Markdown.

Each object must contain:

- restaurant_name
- suggested_food
- price
- restaurant_rating
- restaurant_link
- recommendation_type
- review_evidence
- note

SUPPLIED RESTAURANT, MENU AND REVIEW DATA:

{json.dumps(food_options, ensure_ascii=False)}
"""

    restaurant_lookup = {
        item["restaurant_name"]: item
        for item in food_options
    }

    try:
        result = llm.invoke(prompt)
        cleaned_result = result.strip()

        if cleaned_result.startswith("```"):
            cleaned_result = cleaned_result.replace(
                "```json", "", 1
            )
            cleaned_result = cleaned_result.replace(
                "```", "", 1
            )
            cleaned_result = cleaned_result.rsplit(
                "```", 1
            )[0].strip()

        recommendations = json.loads(cleaned_result)

        if not isinstance(recommendations, list):
            raise ValueError("Expected a JSON array.")

        enriched_recommendations = []
        seen_dishes = set()

        for recommendation in recommendations:

            restaurant_name = recommendation.get("restaurant_name")
            dish_name = recommendation.get("suggested_food")

            restaurant = restaurant_lookup.get(restaurant_name)

            if not restaurant or not dish_name:
                continue

            # Avoid duplicate dishes from the same restaurant.
            unique_key = (
                restaurant.get("restaurant_id"),
                dish_name.strip().lower()
            )

            if unique_key in seen_dishes:
                continue

            seen_dishes.add(unique_key)

            enriched_recommendations.append({
                **recommendation,
                "restaurant_id": restaurant.get("restaurant_id"),
                "latitude": restaurant.get("latitude"),
                "longitude": restaurant.get("longitude"),
                "restaurant_address": restaurant.get(
                    "restaurant_address"
                )
            })

        # Gemini returns recommendations in ranking order.
        top_recommendations = enriched_recommendations[:10]

        return {
            "recommendations": top_recommendations,
            "status": "recommendations_generated",
            "error": None
        }

    except Exception as e:

        print("Gemini recommendation error:", e)
        print("Using menu-based fallback.")

        fallback_recommendations = []

        for restaurant in food_options:

            for dish in restaurant.get("menu", []):

                dish_name = dish.get("dish")

                if not dish_name:
                    continue

                fallback_recommendations.append({
                    "restaurant_name": restaurant.get(
                        "restaurant_name"
                    ),
                    "suggested_food": dish_name,
                    "price": dish.get("price"),
                    "restaurant_rating": restaurant.get(
                        "restaurant_rating"
                    ),
                    "restaurant_link": restaurant.get(
                        "restaurant_link"
                    ),
                    "recommendation_type": "Menu Verified",
                    "review_evidence": "",
                    "note": (
                        "Actual menu item. AI ranking unavailable; "
                        "this dish has not been ranked by review quality."
                    ),
                    "restaurant_id": restaurant.get(
                        "restaurant_id"
                    ),
                    "latitude": restaurant.get("latitude"),
                    "longitude": restaurant.get("longitude"),
                    "restaurant_address": restaurant.get(
                        "restaurant_address"
                    )
                })

        return {
            "recommendations": fallback_recommendations[:10],
            "status": (
                "fallback_recommendations_generated"
                if fallback_recommendations
                else "recommendations_unavailable"
            ),
            "error": str(e)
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
