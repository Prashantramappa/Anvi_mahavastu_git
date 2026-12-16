"""Brahmasthan and reference centre calculations (no silent substitution)."""
from typing import List, Tuple, Optional, Dict, Any
from shapely.geometry import Polygon, LineString

Point2D = Tuple[float, float]

def calculate_brahmasthan(vertices: List[Point2D], override: Optional[Point2D] = None) -> Dict[str, Any]:
    poly = Polygon(vertices)
    c = poly.centroid
    centroid = {"x": round(float(c.x), 4), "y": round(float(c.y), 4)}
    minx, miny, maxx, maxy = poly.bounds
    bbox = {"x": round((minx + maxx) / 2.0, 4), "y": round((miny + maxy) / 2.0, 4)}

    verts = list(vertices[:-1]) if len(vertices) > 1 and vertices[0] == vertices[-1] else list(vertices)
    diag = None
    if len(verts) == 4:
        inter = LineString([verts[0], verts[2]]).intersection(LineString([verts[1], verts[3]]))
        if not inter.is_empty and inter.geom_type == "Point":
            diag = {"x": round(float(inter.x), 4), "y": round(float(inter.y), 4)}

    active = {"x": round(float(override[0]), 4), "y": round(float(override[1]), 4)} if override else centroid
    return {
        "x": active["x"],
        "y": active["y"],
        "method": "override" if override else "area_centroid",
        "area_centroid": centroid,
        "diagonal_intersection": diag,
        "bounding_box_centre": bbox,
    }
