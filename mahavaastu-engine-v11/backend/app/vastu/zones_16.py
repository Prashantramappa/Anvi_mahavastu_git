"""16-Zone lookup & full plot zone clipping analysis."""
from typing import Dict, Any, List, Tuple
from .ruleset_loader import load_ruleset
from ..geometry.zone_clipping import clip_zones

def _in_sector(angle: float, start: float, end: float) -> bool:
    a = angle % 360.0
    if start > end:  # Wraparound (e.g. N: 348.75 -> 11.25)
        return a >= start or a < end
    return start <= a < end

def get_zone_16(bearing_deg: float, ruleset: Dict[str, Any] = None) -> Dict[str, Any]:
    rs = ruleset or load_ruleset()
    b = float(bearing_deg) % 360.0
    for z in rs["zones_16"]:
        if _in_sector(b, z["start"], z["end"]):
            return z
    return rs["zones_16"][0]

def analyze_16_zones(plot_points: List[Tuple[float, float]], centre: Tuple[float, float], north_offset_deg: float = 0.0) -> Dict[str, Any]:
    rs = load_ruleset()
    th = rs["thresholds"]
    clipped = clip_zones(
        plot_points, centre, rs["zones_16"], north_offset_deg,
        cut_threshold_pct=th["cut_threshold_pct"],
        extended_threshold_pct=th["extended_threshold_pct"],
    )
    return {
        "ruleset_id": rs["ruleset_id"],
        "rule_source": rs["source"],
        "zones": clipped,
        "total_pct": round(sum(z["area_pct"] for z in clipped), 2),
    }
