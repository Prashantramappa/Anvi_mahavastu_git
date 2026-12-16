"""Authentic Zone- & Element-Specific MahaVastu Remedy Engine (zero generic/useless remedies)."""
from typing import List, Dict, Any

# MahaVastu Elemental Strip / Tape Protocol by Zone
ZONE_ELEMENT_PROTOCOL = {
    "N":   {"element": "Water", "strip": "Blue tape or Aluminium strip", "color": "Light Blue / Off-White"},
    "NNE": {"element": "Water", "strip": "Blue tape or Aluminium strip", "color": "Light Blue / Pastel Green"},
    "NE":  {"element": "Water", "strip": "Relocation strongly advised; if built, keep spotless with Cream/Off-White (no red/yellow)", "color": "Cream / Light Blue"},
    "NNW": {"element": "Water", "strip": "Blue/Silver tape or Aluminium strip", "color": "White / Silver / Light Blue"},
    "ENE": {"element": "Air",   "strip": "Green tape or Stainless Steel strip", "color": "Pastel Green"},
    "E":   {"element": "Air",   "strip": "Green tape or Stainless Steel strip", "color": "Light Green / Wood"},
    "ESE": {"element": "Air",   "strip": "Green tape or Stainless Steel strip", "color": "Light Green / Wood"},
    "SE":  {"element": "Fire",  "strip": "Red tape or Copper strip", "color": "Light Pink / Peach / Red accent"},
    "SSE": {"element": "Fire",  "strip": "Red tape or Copper strip", "color": "Warm Beige / Copper"},
    "S":   {"element": "Fire",  "strip": "Red tape or Copper strip", "color": "Beige / Warm Peach"},
    "SSW": {"element": "Earth", "strip": "Yellow tape or Brass strip", "color": "Yellow / Earthy Beige"},
    "SW":  {"element": "Earth", "strip": "Yellow tape or Brass strip", "color": "Yellow / Cream / Earthy"},
    "WSW": {"element": "Space", "strip": "White tape or Iron strip", "color": "White / Light Grey"},
    "W":   {"element": "Space", "strip": "White tape or Iron strip", "color": "White / Silver / Grey"},
    "WNW": {"element": "Space", "strip": "White tape or Iron strip", "color": "White / Off-White"},
    "NW":  {"element": "Space", "strip": "White tape or Iron strip", "color": "White / Light Grey"},
}

def _entrance_metal_by_pada(pada_code: str) -> str:
    d = pada_code[0].upper()
    if d == "N": return "Aluminium strip (Water element)"
    if d == "E": return "Stainless Steel strip (Air element)"
    if d == "S": return "Copper strip (Fire element)"
    return "Iron strip (Space element)"

def recommend_remedies(room_analysis: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    recs = []
    for room in room_analysis:
        if room["status"] not in ("VIOLATION", "CAUTION"):
            continue
        rtype = room["room_type"]
        zone = room["primary_zone"]
        pada = room["pada"]["code"]
        proto = ZONE_ELEMENT_PROTOCOL.get(zone, {"element": "Neutral", "strip": "Elemental strip", "color": "Neutral"})

        if rtype == "wc_seat":
            if zone == "NE":
                title = f"CRITICAL: Relocate WC Seat out of NE"
                desc = "WC in North-East (Water/Clarity) is a major MahaVastu defect. Best fix: shift WC seat to SSW or WNW. Never use red/yellow here."
                rtype_cls, changes_geom, target = "structural", True, "SSW"
            else:
                title = f"WC Seat in {zone} ({proto['element']}) — Block Disposal Energy"
                desc = f"Ideal WC zones are SSW or WNW. For {zone} ({proto['element']} element): seal around the commode base with {proto['strip']} (non-structural), or relocate WC seat to SSW/WNW during planning."
                rtype_cls, changes_geom, target = "non_structural", False, "SSW"

        elif rtype == "entrance":
            metal = _entrance_metal_by_pada(pada)
            title = f"Entrance in {pada} ({zone}) — Threshold Balancing"
            desc = f"Best entrances are N3/N4, E3/E4, S3/S4, or W3/W4. For {pada}, shift door opening into the nearest 3/4 pada if in design stage, or install a {metal} embedded in the threshold."
            rtype_cls, changes_geom, target = "non_structural", False, None

        elif rtype == "gas_stove":
            title = f"Kitchen Stove in {zone} ({proto['element']}) — Fire Balancing"
            desc = f"Best stove zone is SE/SSE. In {zone} ({proto['element']}), place a zone-compatible stone slab beneath the burner (Green Baroda stone in N/NE/E, Yellow Jaisalmer stone in SW/SSW, or White marble in W/NW) or shift stove to SE."
            rtype_cls, changes_geom, target = "non_structural", False, "SE"

        elif rtype in ("bedroom", "bed"):
            if zone == "SSW":
                title = "CRITICAL: Shift Bed out of SSW (Disposal Zone)"
                desc = "Even in a SW bedroom, the bed must NOT fall in SSW (causes health/effort drain). Reposition the bed strictly into SW, South, or West."
                rtype_cls, changes_geom, target = "structural", True, "SW"
            else:
                title = f"Bed / Bedroom in {zone} — Repositioning"
                desc = f"Sleeping in {zone} ({proto['element']}) is not ideal. Shift bed to SW, S, W, or NW; use {proto['color']} tones in {zone}."
                rtype_cls, changes_geom, target = "structural", True, "SW"

        elif rtype == "pooja":
            title = f"Pooja Room in {zone} — Relocate to East, NE, or W4"
            desc = f"Pooja in {zone} is unfavourable. Relocate Pooja unit to East (E), North-East (NE), or West (W4 — Pushpadanta)."
            rtype_cls, changes_geom, target = "structural", True, "E"

        elif rtype == "staircase":
            title = f"Staircase in {zone} ({proto['element']}) — Load Balancing"
            desc = f"Ideal staircase zones are ESE, S, SW, W, SSW, or WNW. In {zone}: keep under-stair completely clutter-free, use {proto['color']} palette, and install {proto['strip']} at the first riser."
            rtype_cls, changes_geom, target = "non_structural", False, "SW"

        elif rtype == "lift":
            title = f"Lift Core in {zone} — Structural Review"
            desc = f"Ideal lift zones are ESE, SE, S, W, or NW. Avoid heavy lift pit in {zone} ({proto['element']}); shift shaft to ESE if in planning stage."
            rtype_cls, changes_geom, target = "structural", True, "ESE"

        else:
            continue

        recs.append({
            "remedy_id": f"REM-{rtype.upper()}-{zone}",
            "room_id": room["room_id"],
            "room_name": room["name"],
            "room_type": rtype,
            "original_zone": zone,
            "original_status": room["status"],
            "remedy_type": rtype_cls,
            "title": title,
            "description": desc,
            "changes_geometry": changes_geom,
            "target_zone": target,
        })
    return recs
