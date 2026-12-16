"""16-zone wedge clipping against arbitrary plot polygons using Shapely."""
import math
from typing import List, Tuple, Dict, Any
from shapely.geometry import Polygon, Point

Point2D = Tuple[float, float]

def compass_deg_to_math_rad(compass_deg: float, north_offset_deg: float = 0.0) -> float:
    """
    Convert compass bearing (0°=North/+Y, 90°=East/+X, clockwise positive)
    into standard mathematical angle (0°=+X, counter-clockwise positive).
    """
    effective = (compass_deg + north_offset_deg) % 360.0
    return math.radians(90.0 - effective)

def build_sector_polygon(centre: Point2D, start_deg: float, end_deg: float, radius: float, north_offset_deg: float = 0.0, steps: int = 12) -> Polygon:
    cx, cy = centre
    span = (end_deg - start_deg) % 360.0
    if span == 0:
        span = 360.0
    pts = [(cx, cy)]
    for i in range(steps + 1):
        deg = (start_deg + span * (i / steps)) % 360.0
        rad = compass_deg_to_math_rad(deg, north_offset_deg)
        pts.append((cx + radius * math.cos(rad), cy + radius * math.sin(rad)))
    pts.append((cx, cy))
    return Polygon(pts)

def clip_zones(
    plot_points: List[Point2D],
    centre: Point2D,
    zones_spec: List[Dict[str, Any]],
    north_offset_deg: float = 0.0,
    cut_threshold_pct: float = 4.75,
    extended_threshold_pct: float = 7.75,
) -> List[Dict[str, Any]]:
    plot_poly = Polygon(plot_points)
    total_area = float(plot_poly.area)
    if total_area <= 0:
        return []
    minx, miny, maxx, maxy = plot_poly.bounds
    radius = max(math.hypot(maxx - minx, maxy - miny) * 3.0, 1000.0)
    c_pt = Point(centre)
    results = []
    for z in zones_spec:
        sector = build_sector_polygon(centre, z["start"], z["end"], radius, north_offset_deg)
        clipped = plot_poly.intersection(sector)
        area = float(clipped.area)
        pct = (area / total_area) * 100.0
        # Radial reach along clipped vertices
        max_r, min_r = 0.0, float("inf")
        if not clipped.is_empty:
            geoms = list(clipped.geoms) if hasattr(clipped, "geoms") else [clipped]
            for g in geoms:
                if hasattr(g, "exterior"):
                    for vx, vy in g.exterior.coords:
                        d = math.hypot(vx - centre[0], vy - centre[1])
                        if d > 1e-3:
                            max_r = max(max_r, d)
                            min_r = min(min_r, d)
        if min_r == float("inf"):
            min_r = 0.0
        if pct < cut_threshold_pct:
            balance = "CUT"
        elif pct > extended_threshold_pct:
            balance = "EXTENDED"
        else:
            balance = "BALANCED"
        results.append({
            "zone": z["code"],
            "name": z["name"],
            "element": z.get("element", "Unknown"),
            "start_deg": z["start"],
            "end_deg": z["end"],
            "clipped_area_sqmm": round(area, 2),
            "area_pct": round(pct, 2),
            "max_radial_reach_mm": round(max_r, 2),
            "min_radial_reach_mm": round(min_r, 2),
            "perimeter_contribution_mm": round(float(clipped.length), 2),
            "balance_status": balance,
            "threshold_status": "PROVISIONAL",
        })
    return results
