"""32-Pada radial mapping (360 / 32 = 11.25 deg per Pada, zero gaps/overlaps)."""
from typing import List, Dict, Any
from ..core.validation import normalize_angle

def get_pada_for_bearing(bearing_deg: float, padas_spec: List[Dict[str, Any]]) -> Dict[str, Any]:
    b = normalize_angle(bearing_deg)
    for p in padas_spec:
        if p["start"] <= b < p["end"]:
            return p
    return padas_spec[-1]

def compute_32_padas(padas_spec: List[Dict[str, Any]], north_deviation: float = 0.0) -> List[Dict[str, Any]]:
    out = []
    for idx, p in enumerate(padas_spec, start=1):
        out.append({
            "index": idx,
            "code": p["code"],
            "devta": p["devta"],
            "start_deg": p["start"],
            "end_deg": p["end"],
            "rotated_start_deg": normalize_angle(p["start"] + north_deviation),
            "rotated_end_deg": normalize_angle(p["end"] + north_deviation),
            "status": p["status"],
            "effect": p["effect"],
        })
    return out
