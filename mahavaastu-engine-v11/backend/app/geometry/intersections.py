"""Line, diagonal, and polygon intersection utilities."""
from typing import List, Tuple, Optional
from shapely.geometry import LineString, Polygon

Point2D = Tuple[float, float]

def line_intersection(p1: Point2D, p2: Point2D, p3: Point2D, p4: Point2D) -> Optional[Point2D]:
    l1 = LineString([p1, p2])
    l2 = LineString([p3, p4])
    inter = l1.intersection(l2)
    if inter.is_empty:
        return None
    if inter.geom_type == "Point":
        return (round(float(inter.x), 3), round(float(inter.y), 3))
    c = inter.centroid
    return (round(float(c.x), 3), round(float(c.y), 3))

def polygon_overlap_metrics(poly_a_pts: List[Point2D], poly_b_pts: List[Point2D]) -> dict:
    pa = Polygon(poly_a_pts)
    pb = Polygon(poly_b_pts)
    if not pa.is_valid or not pb.is_valid or pa.area <= 0:
        return {"overlap_sqmm": 0.0, "overlap_pct_of_a": 0.0}
    inter = pa.intersection(pb)
    area = float(inter.area)
    return {
        "overlap_sqmm": round(area, 2),
        "overlap_pct_of_a": round((area / pa.area) * 100.0, 2),
    }
