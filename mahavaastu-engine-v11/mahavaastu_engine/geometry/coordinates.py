"""Coordinate normalization and clockwise-from-North bearing."""
import math
from typing import Tuple
from ..core.validation import normalize_angle

Point2D = Tuple[float, float]

def to_feet(value: float, unit: str) -> float:
    u = unit.lower()
    if u in ("feet", "ft"): return float(value)
    if u in ("meters", "m"): return float(value) * 3.280839895
    if u in ("mm", "millimeters"): return float(value) / 304.8
    if u in ("inches", "in"): return float(value) / 12.0
    return float(value)

def calculate_bearing(centre: Point2D, point: Point2D, north_deviation: float = 0.0) -> float:
    dx = point[0] - centre[0]
    dy = point[1] - centre[1]
    if abs(dx) < 1e-12 and abs(dy) < 1e-12:
        return 0.0
    raw = math.degrees(math.atan2(dx, dy)) % 360.0
    return normalize_angle(raw - north_deviation)

def compass_to_math_rad(compass_deg: float, north_deviation: float = 0.0) -> float:
    eff = (compass_deg + north_deviation) % 360.0
    return math.radians(90.0 - eff)
