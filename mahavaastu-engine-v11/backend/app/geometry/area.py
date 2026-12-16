"""Area and perimeter calculations (internal mm / sq.mm)."""
import math
from typing import List, Tuple, Dict
from shapely.geometry import Polygon
from .units import sqmm_to_sqft, sqmm_to_sqm, mm_to_feet, mm_to_meters

Point2D = Tuple[float, float]

def shoelace_area(points: List[Point2D]) -> float:
    n = len(points)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5

def polygon_perimeter(points: List[Point2D]) -> float:
    n = len(points)
    if n < 2:
        return 0.0
    p = 0.0
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        p += math.hypot(x2 - x1, y2 - y1)
    return p

def compute_area_metrics(points: List[Point2D]) -> Dict[str, float]:
    poly = Polygon(points)
    area_sqmm = float(poly.area)
    perim_mm = float(poly.length)
    return {
        "area_sqmm": round(area_sqmm, 2),
        "area_sqft": round(sqmm_to_sqft(area_sqmm), 2),
        "area_sqm": round(sqmm_to_sqm(area_sqmm), 2),
        "shoelace_sqmm": round(shoelace_area(points), 2),
        "perimeter_mm": round(perim_mm, 2),
        "perimeter_ft": round(mm_to_feet(perim_mm), 2),
        "perimeter_m": round(mm_to_meters(perim_mm), 2),
    }
