"""Explicitly configured Vastu <-> KP Astrology Impact & Action Guide."""
import json
from pathlib import Path
from typing import Dict, Any

CORR_PATH = Path(__file__).resolve().parent / "correlation_rules.json"

PLANET_ACTIONS = {
    "Sun":     "Keep East/ENE bright, clutter-free, and well-ventilated; avoid toilets or heavy dark storage in East.",
    "Moon":    "Maintain clean, calm NW/NNW zones with white/silver tones; avoid fire/red elements in NW.",
    "Mars":    "Balance South/SSE fire energy; keep kitchen/stove aligned in SE/SSE and avoid water tanks in South.",
    "Mercury": "Keep North/NNE open and blue/green balanced to unlock career, business, and cash-flow opportunities.",
    "Jupiter": "Keep North-East (NE) sacred, spotless, and free of heavy loads, staircases, or WC seats.",
    "Venus":   "Strengthen South-East (SE) cash/liquidity zone; use warm pastel/pink/copper accents and avoid blue/black.",
    "Saturn":  "Stabilise West/WSW gains & savings zones with white/grey/metallic tones; avoid green or red in West.",
    "Rahu":    "Protect South-West (SW) stability & skills; avoid toilets or cuts in SW and keep heavy furniture grounded.",
    "Ketu":    "Keep WNW (detox) and ESE (churning) clean and balanced; ideal zones for disposal/utility rather than bedrooms.",
}

def correlate_vastu_and_kp(vastu_result: Dict[str, Any], kp_result: Dict[str, Any]) -> Dict[str, Any]:
    with open(CORR_PATH, "r", encoding="utf-8") as f:
        rules = json.load(f)
    p2z = rules["planet_to_zones"]
    asc_sub = kp_result["house_cusps"]["1"]["sub_lord"]
    fourth_sub = kp_result["house_cusps"]["4"]["sub_lord"]
    eleventh_sub = kp_result["house_cusps"]["11"]["sub_lord"]

    key_planets = list(dict.fromkeys([asc_sub, fourth_sub, eleventh_sub]))
    focus_zones = []
    for pl in key_planets:
        for z in p2z.get(pl, []):
            if z not in focus_zones:
                focus_zones.append(z)

    zone_map = {z["zone"]: z for z in vastu_result.get("zone_analysis", [])}
    findings = []
    for pl in key_planets:
        for zc in p2z.get(pl, []):
            zinfo = zone_map.get(zc)
            if zinfo:
                findings.append({
                    "planet": pl,
                    "zone": zc,
                    "vastu_balance": zinfo["balance_status"],
                    "vastu_classification": zinfo["classification"],
                    "impact": f"KP Significator {pl} activates {zc} ({zinfo['balance_status']}).",
                    "what_to_do": PLANET_ACTIONS.get(pl, "Maintain elemental balance in this zone."),
                })

    return {
        "correlation_rule_version": rules["version"],
        "ascendant_sub_lord": asc_sub,
        "fourth_cusp_sub_lord": fourth_sub,
        "eleventh_cusp_sub_lord": eleventh_sub,
        "highlighted_zones": focus_zones,
        "findings": findings,
    }
