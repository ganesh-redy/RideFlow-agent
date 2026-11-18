
import requests


BASE_URL = "https://indiarestros.com/api/v1"


def get_restaurant_menu(restaurant_id):
    """
    Fetch the menu of a restaurant using IndiaRestros API.
    """

    url = f"{BASE_URL}/restaurants/{restaurant_id}/menu"

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    return response.json()


def extract_menu_items(menu_data):
    """
    Convert nested menu sections into a flat list of dishes.
    """

    extracted_items = []

    for section in menu_data.get("sections", []):

        section_name = section.get("name")

        for item in section.get("items", []):

            extracted_items.append({
                "section": section_name,
                "name": item.get("name"),
                "price": item.get("price"),
                "veg": item.get("veg"),
                "description": item.get("desc"),
                "dish": item.get("dish")
            })

    return extracted_items



def classify_food(item):
    name = (item.get("name") or "").lower()
    section = (item.get("section") or "").lower()

    if "biryani" in name or "biryani" in section:
        return "Biryani"

    if "dessert" in section:
        return "Desserts"

    return None



def find_restaurant_in_indiarestros(restaurant):
    """
    Search IndiaRestros using a Google Places restaurant record.
    """

    name = restaurant.get("displayName", {}).get("text")
    location = restaurant.get("location", {})

    if not name or not location:
        return []

    # params = {
    #     "q": name,
    #     "lat": location.get("latitude"),
    #     "lon": location.get("longitude"),
    #     "radius_m": 1000,
    #     "limit": 5
    # }
    params = {
    "q": name.split("-")[0].strip(),
    "city": "hyderabad",
    "limit": 10
}
    response = requests.get(
        f"{BASE_URL}/restaurants",
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json().get("results", [])


def get_food_recommendations(restaurant):
    # If an IndiaRestros ID is provided, use it directly.
    if isinstance(restaurant, str):
        restaurant_id = restaurant

    else:
        # Search IndiaRestros using the Google Places record.
        results = find_restaurant_in_indiarestros(restaurant)

        if not results:
            return []

        google_name = restaurant.get("displayName", {}).get("text", "")
        search_name = google_name.split("-")[0].strip().lower()

        google_location = restaurant.get("location", {})

        matched = min(
            results,
            key=lambda r: (
                (r.get("lat", 0) - google_location.get("latitude", 0)) ** 2
                + (r.get("lon", 0) - google_location.get("longitude", 0)) ** 2
            )
        )

        if not matched:
            return []

        restaurant_id = matched["id"]

    # Fetch menu using the IndiaRestros ID.
    menu = get_restaurant_menu(restaurant_id)
    items = extract_menu_items(menu)

    recommendations = []

    for item in items:
        category = classify_food(item)

        if category:
            recommendations.append({
                "restaurant": menu.get("name"),
                "dish": item.get("name"),
                "category": category,
                "price": item.get("price"),
                "veg": item.get("veg")
            })

    return recommendations
