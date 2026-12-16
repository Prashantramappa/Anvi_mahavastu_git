"""Site tilt and slope calculations."""
import math

class SiteTilt:
    def __init__(self, elevation_difference: float, distance: float):
        self.elevation_difference = float(elevation_difference)
        self.distance = float(distance)

    def calculate_tilt(self) -> float:
        if self.distance == 0:
            return 0.0
        return round(math.degrees(math.atan(self.elevation_difference / self.distance)), 3)
