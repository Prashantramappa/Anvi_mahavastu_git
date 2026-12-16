"""32-Pada entrance radial analysis (verified from DXF protractor)."""
import math
from typing import Dict, Any, List, Tuple
from .ruleset_loader import load_ruleset
from ..orientation.bearing import calculate_bearing_deg

def get_pada_32(bearing_deg: float, ruleset: Dict[str, Any] = None) -> Dict[str, Any]:
    rs = ruleset or load_ruleset()
    b = float(bearing_deg) % 360.0
    for p in rs["padas_32"]:
        if p["start"] <= b < p["end"]:
            return p
    return rs["padas_32"][-1]

def analyze_entrance_pada(
    centre: Tuple[float, float],
    opening_start: Tuple[float, float],
    opening_end: Tuple[float, float],
    north_offset_deg: float = 0.0,
    custom_allowed_range: Tuple[float, float] = None,
) -> Dict[str, Any]:
    rs = load_ruleset()
    mid = ((opening_start[0] + opening_end[0]) / 2.0, (opening_start[1] + opening_end[1]) / 2.0)
    width_mm = round(math.hypot(opening_end[0] - opening_start[0], opening_end[1] - opening_start[1]), 2)
    b_mid = calculate_bearing_deg(centre, mid, north_offset_deg)
    b1 = calculate_bearing_deg(centre, opening_start, north_offset_deg)
    b2 = calculate_bearing_deg(centre, opening_end, north_offset_deg)
    p_mid = get_pada_32(b_mid, rs)
    p1 = get_pada_32(b1, rs)
    p2 = get_pada_32(b2, rs)
    intersected = list(dict.fromkeys([p1["code"], p_mid["code"], p2["code"]]))

    custom_check = None
    if custom_allowed_range:
        lo, hi = custom_allowed_range
        in_range = (lo <= b_mid <= hi) if lo <= hi else (b_mid >= lo or b_mid <= hi)
        custom_check = {"allowed_range_deg": [lo, hi], "status": "PASS" if in_range else "VIOLATION"}

    return {
        "opening_midpoint_mm": (round(mid[0], 2), round(mid[1], 2)),
        "opening_width_mm": width_mm,
        "bearing_deg": b_mid,
        "start_bearing_deg": b1,
        "end_bearing_deg": b2,
        "primary_pada": p_mid["code"],
        "devta": p_mid["devta"],
        "padas_intersected": intersected,
        "status": p_mid["status"],
        "effect": p_mid["effect"],
        "custom_preference_check": custom_check,
        "rule_source": rs["source"],
    }
