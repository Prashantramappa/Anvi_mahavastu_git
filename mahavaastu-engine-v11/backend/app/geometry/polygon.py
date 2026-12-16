"""High-level polygon construction and full geometry analysis."""
from typing import List, Tuple, Dict, Any
from .validation import validate_polygon
from .area import compute_area_metrics
from .centroid import calculate_all_centres
from .dimensions import edge_dimensions, interior_angles
from .units import parse_dimension_to_mm

Point2D = Tuple[float, float]

def build_provisional_quad_from_sides(north_dim, south_dim, east_dim, west_dim) -> Dict[str, Any]:
    """
    Build a PROVISIONAL approximate polygon when only 4 side lengths are supplied
    (without surveyed corner coordinates, corner angles, or diagonal length).
    Coordinate convention: +X = East, +Y = North (standard Cartesian before view rotation).
    """
    n_mm = parse_dimension_to_mm(north_dim)
    s_mm = parse_dimension_to_mm(south_dim)
    e_mm = parse_dimension_to_mm(east_dim)
    w_mm = parse_dimension_to_mm(west_dim)
    # Place SW at (0,0), SE at (s_mm, 0), NE at (n_mm, e_mm), NW at (0, w_mm)
    pts = [
        (0.0, 0.0),
        (round(s_mm, 2), 0.0),
        (round(n_mm, 2), round(e_mm, 2)),
        (0.0, round(w_mm, 2)),
    ]
    return {
        "points_mm": pts,
        "status": "PROVISIONAL",
        "warning": "Constructed from 4 side lengths without surveyed corner angles or diagonal. Do not treat as surveyed geometry.",
    }

def analyze_polygon(points: List[Point2D]) -> Dict[str, Any]:
    val = validate_polygon(points)
    if not val["valid"]:
        return {"validation": val, "metrics": None}
    return {
        "validation": val,
        "metrics": compute_area_metrics(points),
        "centres": calculate_all_centres(points),
        "edges": edge_dimensions(points),
        "interior_angles_deg": interior_angles(points),
    }
