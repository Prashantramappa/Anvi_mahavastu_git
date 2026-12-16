"""Disha Bal & Zonal Strength calculation from clipped 16-zone areas."""
from typing import Dict, Any, List

def analyze_disha_bal(zones_16_result: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not zones_16_result:
        return {"strengths": [], "average_pct": 0.0}
    avg = sum(z["area_pct"] for z in zones_16_result) / len(zones_16_result)
    strengths = []
    for z in zones_16_result:
        ratio = (z["area_pct"] / avg) if avg > 0 else 1.0
        strengths.append({
            "zone": z["zone"],
            "area_pct": z["area_pct"],
            "relative_strength_index": round(ratio * 100.0, 1),
            "status": z["balance_status"],
        })
    return {"average_pct": round(avg, 2), "strengths": strengths, "method": "Area-ratio zonal strength index (100 = balanced mean)"}
