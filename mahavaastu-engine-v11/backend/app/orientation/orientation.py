"""Unified OrientationModule facade."""
from typing import Optional, Tuple, Dict, Any
from .north import resolve_north_reference
from .bearing import calculate_bearing_deg, Orientation
from .frontage import frontage_outward_normal_deg
from .classification import classify_8_directions

class OrientationModule:
    def __init__(self, true_north_angle: float = 0.0, site_tilt: float = 0.0, source: str = "unverified_provisional"):
        self.true_north_angle = float(true_north_angle)
        self.site_tilt = float(site_tilt)
        self.source = source

    def analyze(self, frontage_edge: Optional[Tuple[Tuple[float, float], Tuple[float, float]]] = None,
                centre: Optional[Tuple[float, float]] = None) -> Dict[str, Any]:
        north_info = resolve_north_reference(self.true_north_angle, site_tilt_deg=self.site_tilt, source=self.source)
        facing = None
        if frontage_edge and centre:
            facing = frontage_outward_normal_deg(frontage_edge[0], frontage_edge[1], centre, north_info["effective_north_deg"])
        return {
            "north_reference": north_info,
            "frontage": facing,
            "cardinal_classification": facing["facing_classification"] if facing else classify_8_directions(north_info["effective_north_deg"]),
        }
