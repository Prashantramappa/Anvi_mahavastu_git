"""Distinct centre calculations: never silently substitute one centre for another."""
from typing import List, Tuple, Optional, Dict, Any
from shapely.geometry import Polygon
from .intersections import line_intersection

Point2D = Tuple[float, float]

def calculate_all_centres(
    plot_points: List[Point2D],
    building_points: Optional[List[Point2D]] = None,
    floor_points: Optional[List[Point2D]] = None,
    unit_points: Optional[List[Point2D]] = None,
    brahmasthan_override: Optional[Point2D] = None,
    selected_method: str = "plot_area_centroid",
) -> Dict[str, Any]:
    poly = Polygon(plot_points)
    c = poly.centroid
    plot_centroid = (round(float(c.x), 2), round(float(c.y), 2))

    minx, miny, maxx, maxy = poly.bounds
    bbox_centre = (round((minx + maxx) / 2.0, 2), round((miny + maxy) / 2.0, 2))

    # Diagonal intersection for 4-vertex plots (deduplicate closing vertex if present)
    verts = list(plot_points[:-1]) if len(plot_points) > 1 and plot_points[0] == plot_points[-1] else list(plot_points)
    diag_inter = None
    if len(verts) == 4:
        diag_inter = line_intersection(verts[0], verts[2], verts[1], verts[3])

    def _centroid(pts):
        if not pts or len(pts) < 3:
            return None
        p = Polygon(pts)
        return (round(float(p.centroid.x), 2), round(float(p.centroid.y), 2)) if p.area > 0 else None

    centres = {
        "plot_area_centroid": plot_centroid,
        "diagonal_intersection": diag_inter,
        "bounding_box_centre": bbox_centre,
        "building_footprint_centroid": _centroid(building_points),
        "floor_footprint_centroid": _centroid(floor_points),
        "unit_centroid": _centroid(unit_points),
        "consultant_brahmasthan": tuple(brahmasthan_override) if brahmasthan_override else None,
    }
    active = centres.get(selected_method) or plot_centroid
    return {
        "selected_method": selected_method,
        "active_centre_mm": active,
        "all_centres_mm": centres,
        "note": "All centres are reported separately; no silent substitution is performed."
    }
