"""Polygon validation using Shapely."""
from typing import List, Tuple, Dict, Any
from shapely.geometry import Polygon

Point2D = Tuple[float, float]

def ensure_closed(points: List[Point2D]) -> List[Point2D]:
    if not points:
        return []
    pts = [(float(x), float(y)) for x, y in points]
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    return pts

def validate_polygon(points: List[Point2D]) -> Dict[str, Any]:
    if len(points) < 3:
        return {"valid": False, "is_closed": False, "self_intersecting": False, "reason": "At least 3 vertices required."}
    closed = ensure_closed(points)
    poly = Polygon(closed)
    is_valid = bool(poly.is_valid and poly.area > 0)
    reason = "OK" if is_valid else ("Zero area polygon" if poly.area <= 0 else "Self-intersecting or invalid geometry")
    return {
        "valid": is_valid,
        "is_closed": points[0] == points[-1],
        "self_intersecting": not poly.is_simple,
        "vertex_count": len(closed) - 1,
        "reason": reason,
    }
