"""Five-Element (Panch Mahabhuta) distribution derived from 16-zone clipped areas."""
from typing import Dict, Any, List

ELEMENT_TARGETS = {"Water": 25.0, "Air": 18.75, "Fire": 18.75, "Earth": 12.5, "Space": 25.0}

def analyze_five_elements(zones_16_result: List[Dict[str, Any]]) -> Dict[str, Any]:
    totals = {k: 0.0 for k in ELEMENT_TARGETS}
    for z in zones_16_result:
        el = z.get("element")
        if el in totals:
            totals[el] += float(z.get("area_pct", 0.0))
    breakdown = {}
    for el, target in ELEMENT_TARGETS.items():
        actual = round(totals[el], 2)
        diff = round(actual - target, 2)
        status = "BALANCED" if abs(diff) <= 3.0 else ("EXCESS" if diff > 3.0 else "DEFICIENT")
        breakdown[el] = {"actual_pct": actual, "ideal_pct": target, "diff_pct": diff, "status": status}
    return {"elements": breakdown, "confidence": "VERIFIED_GEOMETRY"}
