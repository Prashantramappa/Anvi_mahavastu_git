"""Edge lengths and interior angles of a polygon."""
import math
from typing import List, Tuple, Dict, Any
from .units import mm_to_feet, format_feet_inches

Point2D = Tuple[float, float]

def edge_dimensions(points: List[Point2D]) -> List[Dict[str, Any]]:
    verts = list(points[:-1]) if len(points) > 1 and points[0] == points[-1] else list(points)
    n = len(verts)
    edges = []
    for i in range(n):
        p1, p2 = verts[i], verts[(i + 1) % n]
        dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        edges.append({
            "edge_index": i,
            "start_mm": p1,
            "end_mm": p2,
            "length_mm": round(dist, 2),
            "length_ft": round(mm_to_feet(dist), 3),
            "length_ft_in": format_feet_inches(dist),
        })
    return edges

def interior_angles(points: List[Point2D]) -> List[float]:
    verts = list(points[:-1]) if len(points) > 1 and points[0] == points[-1] else list(points)
    n = len(verts)
    angles = []
    for i in range(n):
        p_prev = verts[(i - 1) % n]
        p_curr = verts[i]
        p_next = verts[(i + 1) % n]
        v1 = (p_prev[0] - p_curr[0], p_prev[1] - p_curr[1])
        v2 = (p_next[0] - p_curr[0], p_next[1] - p_curr[1])
        dot = v1[0] * v2[0] + v1[1] * v2[1]
        m1, m2 = math.hypot(*v1), math.hypot(*v2)
        if m1 == 0 or m2 == 0:
            angles.append(0.0)
        else:
            cos_a = max(-1.0, min(1.0, dot / (m1 * m2)))
            angles.append(round(math.degrees(math.acos(cos_a)), 2))
    return angles
