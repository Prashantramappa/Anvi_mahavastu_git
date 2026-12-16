"""Floor plan calibration and polygon construction."""
from typing import Dict, Any, List, Tuple
from shapely.geometry import Polygon

Point2D = Tuple[float, float]

def calibrate_floorplan(prop: Dict[str, Any]) -> Dict[str, Any]:
    pts = prop.get("plot_polygon")
    if pts and len(pts) >= 3:
        vertices = [(float(x), float(y)) for x, y in pts]
    else:
        w = float(prop.get("plot_width", 40.0))
        l = float(prop.get("plot_length", 60.0))
        vertices = [(0.0, 0.0), (w, 0.0), (w, l), (0.0, l)]
    poly = Polygon(vertices)
    return {
        "vertices": vertices,
        "area": round(float(poly.area), 4),
        "perimeter": round(float(poly.length), 4),
        "bounds": [round(b, 4) for b in poly.bounds],
        "unit": prop.get("unit", "feet"),
    }
