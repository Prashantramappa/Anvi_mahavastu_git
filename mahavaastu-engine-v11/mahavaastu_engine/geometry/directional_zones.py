"""16-Direction MahaVastu sector generation and polygon clipping."""
import math
from typing import List, Tuple, Dict, Any
from shapely.geometry import Polygon
from .coordinates import compass_to_math_rad

Point2D = Tuple[float, float]

def build_sector(centre: Point2D, start_deg: float, end_deg: float, radius: float, north_deviation: float = 0.0, steps: int = 12) -> Polygon:
    cx, cy = centre
    span = (end_deg - start_deg) % 360.0
    if span == 0:
        span = 360.0
    pts = [(cx, cy)]
    for i in range(steps + 1):
        deg = (start_deg + span * (i / steps)) % 360.0
        rad = compass_to_math_rad(deg, north_deviation)
        pts.append((cx + radius * math.cos(rad), cy + radius * math.sin(rad)))
    pts.append((cx, cy))
    return Polygon(pts)

def compute_16_directional_zones(vertices: List[Point2D], centre: Point2D, zones_spec: List[Dict[str, Any]], north_deviation: float = 0.0) -> List[Dict[str, Any]]:
    plot_poly = Polygon(vertices)
    total_area = float(plot_poly.area)
    minx, miny, maxx, maxy = plot_poly.bounds
    radius = max(math.hypot(maxx - minx, maxy - miny) * 3.0, 100.0)
    out = []
    for z in zones_spec:
        sec = build_sector(centre, z["start"], z["end"], radius, north_deviation)
        clipped = plot_poly.intersection(sec)
        area = float(clipped.area)
        pct = round((area / total_area) * 100.0, 3) if total_area > 0 else 0.0
        out.append({
            "zone": z["code"],
            "name": z["name"],
            "element": z["element"],
            "attribute": z.get("attribute", ""),
            "start_deg": z["start"],
            "end_deg": z["end"],
            "clipped_area": round(area, 4),
            "area_pct": pct,
        })
    return out
