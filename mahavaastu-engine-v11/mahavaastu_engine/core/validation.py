"""Deterministic input validation and angular normalization."""
from typing import Dict, Any, List, Tuple
from shapely.geometry import Polygon

def normalize_angle(deg: float) -> float:
    val = float(deg) % 360.0
    if abs(val - 360.0) < 1e-9 or abs(val) < 1e-9:
        return 0.0
    return round(val, 6)

def validate_property_input(prop: Dict[str, Any]) -> Dict[str, Any]:
    warnings: List[str] = []
    errors: List[str] = []

    pts = prop.get("plot_polygon")
    if pts:
        if len(pts) < 3:
            errors.append("plot_polygon must have at least 3 vertices.")
        else:
            poly = Polygon(pts)
            if not poly.is_valid or poly.area <= 0:
                errors.append("plot_polygon is self-intersecting or has zero area.")
    else:
        w = float(prop.get("plot_width", 0))
        l = float(prop.get("plot_length", 0))
        if w <= 0 or l <= 0:
            errors.append("plot_width and plot_length must be positive numbers.")

    dev = float(prop.get("north_deviation", 0.0))
    if abs(dev) > 180.0:
        warnings.append("north_deviation exceeds +/-180 deg; it will be normalized mod 360.")

    if not prop.get("survey_verified", False):
        warnings.append("Geometry/orientation marked PROVISIONAL pending site survey.")

    return {"is_valid": len(errors) == 0, "errors": errors, "warnings": warnings}
