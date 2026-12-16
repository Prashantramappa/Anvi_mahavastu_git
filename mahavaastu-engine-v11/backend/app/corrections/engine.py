"""Correction suggestion engine with severity classification."""
import math
from typing import List, Dict, Any, Tuple
from ..vastu.ruleset_loader import load_ruleset
from ..geometry.zone_clipping import compass_deg_to_math_rad

SEVERITY_MAP = {
    "pooja": "Interior repositioning",
    "gas_stove": "Minor fixture change",
    "washbasin": "Minor fixture change",
    "entrance": "Door/window change",
    "wc_seat": "Architectural room modification",
    "lift": "Major structural change",
    "staircase": "Major structural change",
}

def suggest_corrections(evaluated_objects: List[Dict[str, Any]], centre: Tuple[float, float], north_offset_deg: float = 0.0) -> List[Dict[str, Any]]:
    rs = load_ruleset()
    zmap = {z["code"]: z for z in rs["zones_16"]}
    suggestions = []
    for obj in evaluated_objects:
        if obj["status"] not in ("VIOLATION", "CAUTION"):
            continue
        otype = obj["object_type"]
        rule = rs.get("auo_rules", {}).get(otype, {})
        ideal_zones = rule.get("ideal", [])
        target_zone = ideal_zones[0] if ideal_zones else None
        suggested_coord = None
        if target_zone and target_zone in zmap:
            z = zmap[target_zone]
            mid_deg = ((z["start"] + ((z["end"] - z["start"]) % 360.0) / 2.0) % 360.0)
            rad = compass_deg_to_math_rad(mid_deg, north_offset_deg)
            dist = math.hypot(obj["anchor_mm"][0] - centre[0], obj["anchor_mm"][1] - centre[1])
            suggested_coord = (round(centre[0] + dist * math.cos(rad), 1), round(centre[1] + dist * math.sin(rad), 1))
        suggestions.append({
            "object_id": obj["object_id"],
            "label": obj["label"],
            "current_zone": obj["zone"],
            "current_bearing_deg": obj["bearing_deg"],
            "current_anchor_mm": obj["anchor_mm"],
            "status": obj["status"],
            "recommended_zones": ideal_zones,
            "suggested_target_zone": target_zone,
            "suggested_anchor_mm": suggested_coord,
            "correction_class": SEVERITY_MAP.get(otype, "Interior repositioning"),
            "requires_professional_review": otype in ("wc_seat", "lift", "staircase", "entrance"),
            "approval_required": True,
        })
    return suggestions
