from geopy.distance import geodesic
from decimal import Decimal


class GeoService:

    @staticmethod
    def is_within_range(user_coords, session_coords, radius_meters):
        """
        Determines if the user's coordinates are within the specified radius of the session's coordinates.

        :param user_coords: A tuple of (latitude, longitude) for the user's location.
        :param session_coords: A tuple of (latitude, longitude) for the session's location.
        :param radius_meters: The radius in meters within which the user is considered present.
        :return: True if the user is within the radius, False otherwise.
        """
        try:
            # Calculate the distance between the user and session coordinates
            distance = geodesic(user_coords, session_coords).meters
            return distance <= radius_meters
        except Exception as e:
            # Log the exception if needed
            print(f"Error calculating geofencing: {e}")
            return False
