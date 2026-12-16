"""Road frontage outward normal & plot-facing classification."""
import math
from typing import Tuple, Dict, Any
from .classification import classify_8_directions

Point2D = Tuple[float, float]

def frontage_outward_normal_deg(p1: Point2D, p2: Point2D, interior_centre: Point2D, north_offset_deg: float = 0.0) -> Dict[str, Any]:
    mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    # Two perpendicular candidates
    n1 = (-dy, dx)
    n2 = (dy, -dx)
    # Outward normal points away from interior_centre
    to_mid = (mx - interior_centre[0], my - interior_centre[1])
    out = n1 if (n1[0] * to_mid[0] + n1[1] * to_mid[1]) >= 0 else n2
    bearing = (math.degrees(math.atan2(out[0], out[1])) - north_offset_deg) % 360.0
    return {
        "frontage_midpoint_mm": (round(mx, 2), round(my, 2)),
        "outward_normal_bearing_deg": round(bearing, 3),
        "facing_classification": classify_8_directions(bearing),
    }

class Frontage:
    def __init__(self, plot_orientation: str):
        self.plot_orientation = plot_orientation

    def display_frontage_info(self) -> str:
        return f"This plot faces {self.plot_orientation}."
