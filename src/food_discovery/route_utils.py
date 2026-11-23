
import math
import uuid


def decode_polyline(encoded_polyline: str):
    """
    Decode Google's encoded polyline into latitude/longitude coordinates.
    """

    if not encoded_polyline:
        raise ValueError("Encoded polyline cannot be empty")

    coordinates = []

    index = 0
    latitude = 0
    longitude = 0

    while index < len(encoded_polyline):

        # Decode latitude
        shift = 0
        result = 0

        while True:
            byte = ord(encoded_polyline[index]) - 63
            index += 1

            result |= (byte & 0x1f) << shift
            shift += 5

            if byte < 0x20:
                break

        delta_lat = (
            ~(result >> 1) if result & 1 else result >> 1
        )

        latitude += delta_lat

        # Decode longitude
        shift = 0
        result = 0

        while True:
            byte = ord(encoded_polyline[index]) - 63
            index += 1

            result |= (byte & 0x1f) << shift
            shift += 5

            if byte < 0x20:
                break

        delta_lng = (
            ~(result >> 1) if result & 1 else result >> 1
        )

        longitude += delta_lng

        coordinates.append((
            latitude / 1e5,
            longitude / 1e5
        ))

    return coordinates


def calculate_distance_km(point1, point2):
    """
    Calculate the distance between two coordinates
    using the Haversine formula.

    point1 and point2 are (latitude, longitude) tuples.
    """

    lat1, lon1 = point1
    lat2, lon2 = point2

    earth_radius = 6371  # kilometres

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


class FoodDiscoveryTracker:

    def __init__(self, interval_km=2.0):
        self.interval_km = interval_km
        self.last_location = None
        self.distance_since_search = 0.0

        # Unique ID for this tracker
        self.session_id = str(uuid.uuid4())

    def update_location(self, latitude, longitude, accuracy):

        # Reject inaccurate GPS readings
        if accuracy > 100:
            return {
                "search_due": False,
                "message": "GPS accuracy is too low. Location ignored.",
                "session_id": self.session_id
            }

        current_location = (latitude, longitude)

        # Record initial location
        if self.last_location is None:

            self.last_location = current_location

            return {
                "search_due": False,
                "remaining_distance_km": 0.0,
                "message": "Initial location recorded.",
                "session_id": self.session_id
            }

        # Calculate distance from previous location
        travelled = calculate_distance_km(
            self.last_location,
            current_location
        )

        # Update location and accumulated distance
        self.last_location = current_location
        self.distance_since_search += travelled

        # Check whether 2 km or more has been travelled
        if self.distance_since_search >= self.interval_km:

            # Calculate complete intervals crossed
            intervals_due = int(
                self.distance_since_search // self.interval_km
            )

            # Preserve remaining distance
            self.distance_since_search -= (
                intervals_due * self.interval_km
            )

            return {
                "search_due": True,
                "intervals_due": intervals_due,
                "current_location": current_location,
                "travelled_km": round(travelled, 3),
                "remaining_distance_km": round(
                    self.distance_since_search, 3
                ),
                "session_id": self.session_id
            }

        # Continue tracking when threshold is not reached
        return {
            "search_due": False,
            "travelled_km": round(travelled, 3),
            "remaining_distance_km": round(
                self.distance_since_search, 3
            ),
            "session_id": self.session_id
        }
