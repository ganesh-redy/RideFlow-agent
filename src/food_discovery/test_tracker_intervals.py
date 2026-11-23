
from src.food_discovery.route_utils import FoodDiscoveryTracker

tracker = FoodDiscoveryTracker(interval_km=2.0)

# Initial location
print(tracker.update_location(17.4933, 78.3965, 10))

# Simulate a 2 km movement
print(tracker.update_location(17.5113, 78.3965, 10))

# Simulate another movement crossing multiple intervals
tracker.distance_since_search = 4.5

result = tracker.update_location(17.5114, 78.3965, 10)

print("\nMultiple interval test:")
print(result)
