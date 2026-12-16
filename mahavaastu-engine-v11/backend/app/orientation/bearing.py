"""Bearing calculations: 0°=North (+Y), 90°=East (+X), clockwise positive."""
import math
from typing import Tuple

Point2D = Tuple[float, float]

def calculate_bearing_deg(centre: Point2D, target: Point2D, north_offset_deg: float = 0.0) -> float:
    dx = target[0] - centre[0]
    dy = target[1] - centre[1]
    if dx == 0 and dy == 0:
        return 0.0
    # atan2(dx, dy) gives 0 at +Y (North), 90 at +X (East), clockwise positive
    raw = math.degrees(math.atan2(dx, dy)) % 360.0
    return round((raw - north_offset_deg) % 360.0, 3)

class Orientation:
    def __init__(self, true_north_angle: float = 0.0, site_tilt: float = 0.0):
        self.true_north_angle = float(true_north_angle)
        self.site_tilt = float(site_tilt)

    def calculate_geographic_north(self) -> float:
        return round((self.true_north_angle + self.site_tilt) % 360.0, 3)

    def classify_orientation(self) -> str:
        from .classification import classify_8_directions
        return classify_8_directions(self.calculate_geographic_north())
