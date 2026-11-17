from src.food_discovery.route_utils import decode_polyline
from src.food_discovery.route_utils import calculate_distance_km
from src.food_discovery.route_utils import FoodDiscoveryTracker


encoded_polyline = "o|niBoum}MOuFiSjAcA`U{Ah]ExBGl@lAhAvCbCh@b@vAdCzApCPX^PdARnBTpB^`A`@h@ZnCrBlCxA~Av@~@TnAFz@LdAH|ALdB?pKIv@A`FDfBAjADt@NVHz@n@tDnE~AdBv@`At@r@XPj@Rt@HfADjI]vDYhFm@hBUnBQpE[p@@PBrChATXBLEXYv@mBxA}@v@iBpB{@nAsEnGuC~D]^yApAoApAqCjCeBvAiDjDyEtF}FvH{EnHmEvHe@|@i@fA`DrDb@d@rAlAnHpHhCnDcB|@GPBZNb@^j@NT?Z_@j@Wd@IXiAzIGdBUdBSl@o@hAWx@sDvPCXkCaA"

coordinates = decode_polyline(encoded_polyline)

print("Total coordinates:", len(coordinates))
print("First coordinate:", coordinates[0])
print("Last coordinate:", coordinates[-1])
point1 = coordinates[0]
point2 = coordinates[-1]

distance = calculate_distance_km(point1, point2)

print("First coordinate:", point1)
print("Second coordinate:", point2)
print("Distance:", round(distance, 3), "km")



tracker = FoodDiscoveryTracker()

# print(tracker.update_location(17.44856, 78.39080))
# print("Last location:", tracker.last_location)

# print(tracker.update_location(17.44864, 78.39203))
# print("Last location:", tracker.last_location)

locations = [
    (17.44856, 78.39080),
    (17.45000, 78.39500),
    (17.45200, 78.40000),
    (17.45500, 78.40500),
    (17.46000, 78.41500),
    (17.46000, 78.42500)
]

for location in locations:
    result = tracker.update_location(
    location[0],
    location[1],
    accuracy=50
)
    #result = tracker.update_location(*location)

    print("GPS:", location)
    print("Result:", result)
    print("Accumulated distance:", tracker.distance_since_search)
    print("Last location:", tracker.last_location)
    print("----------------------")