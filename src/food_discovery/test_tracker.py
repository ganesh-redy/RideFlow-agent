from src.food_discovery.route_utils import FoodDiscoveryTracker

tracker = FoodDiscoveryTracker(interval_km=2.0)

# Initial GPS location
print(tracker.update_location(17.4933, 78.3965, 10))

# Move approximately 2 km north
print(tracker.update_location(17.5113, 78.3965, 10))