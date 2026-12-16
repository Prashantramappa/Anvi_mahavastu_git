"""Deterministic Staircase MahaVastu evaluation & zone-wise remedies for all 16 zones."""
from typing import Dict, Any

STAIRCASE_ZONE_RULES: Dict[str, Dict[str, Any]] = {
    "S":   {"status": "PASS",      "effect": "Ideal stability and fame.", "fix": "No correction needed. Keep staircase clockwise while ascending."},
    "SSW": {"status": "PASS",      "effect": "Good heavy-load zone; controls excess expenditure.", "fix": "No correction needed. Use earthy/yellow tones."},
    "SW":  {"status": "PASS",      "effect": "Strongest structural stability zone.", "fix": "Ideal placement. Ensure clockwise ascent and solid risers."},
    "W":   {"status": "PASS",      "effect": "Supports steady gains and fulfilment.", "fix": "Favourable. Use white/grey/metallic finishes."},
    "WNW": {"status": "PASS",      "effect": "Acceptable heavy utility zone.", "fix": "Keep well-lit; avoid red or green paint."},
    "WSW": {"status": "CAUTION",   "effect": "May slow down savings or education focus.", "fix": "Keep under-stair space clutter-free; paint off-white/yellow; avoid dark red."},
    "NW":  {"status": "CAUTION",   "effect": "Can create instability in banking/support if overly heavy.", "fix": "Use light-weight steel/open-riser look if possible; paint white/light grey; place a brass/white metal strip at the base."},
    "SSE": {"status": "CAUTION",   "effect": "Heavy load can dampen confidence if dark/cluttered.", "fix": "Use warm beige/light copper tones; avoid blue/black; keep brightly lit."},
    "SE":  {"status": "VIOLATION", "effect": "Heavy mass in Fire zone can disturb cash flow and liquidity.", "fix": "Structural: shift to S/SW/W if in design stage. Non-structural: paint light pink/peach/red accents, place copper strip at the bottom step, avoid blue/black or water storage under stairs."},
    "ESE": {"status": "CAUTION",   "effect": "Can amplify churning/anxiety if cramped.", "fix": "Use light green/wood tones; keep under-stair open and ventilated; avoid red."},
    "E":   {"status": "VIOLATION", "effect": "Blocks morning social energy and growth.", "fix": "Structural: relocate to S/SW/W. Non-structural: use light green/brown palette, keep risers light/open, install stainless-steel/wood accents, avoid heavy storage underneath."},
    "ENE": {"status": "VIOLATION", "effect": "Suppresses recreation, joy, and fresh opportunities.", "fix": "Structural: relocate out of ENE. Non-structural: keep maximum daylight, paint pale green/cream, avoid heavy dark stone."},
    "NE":  {"status": "VIOLATION", "effect": "Severe Vastu defect: heavy load in Water/Clarity zone causes mental stress and health/financial blocks.", "fix": "Strongly recommend structural relocation to S/SW/W. If already built: remove all storage under stairs, keep extremely light colours (off-white/cream), avoid red/yellow, and consult an expert for elemental balancing."},
    "NNE": {"status": "VIOLATION", "effect": "Affects immunity and recovery.", "fix": "Relocate if possible. Non-structural: keep under-stair completely empty, use light blue/white tones, avoid red/orange."},
    "N":   {"status": "VIOLATION", "effect": "Blocks new opportunities and career/money flow.", "fix": "Relocate to W/SW/S during planning. Non-structural: paint light blue/off-white, place an aluminium/blue strip at the first riser, keep area bright and clutter-free."},
    "NNW": {"status": "CAUTION",   "effect": "Can dampen attraction/harmony if dark.", "fix": "Use white/silver/light blue tones; keep well-lit; avoid yellow/red."},
}

def evaluate_staircase(zone_code: str, clockwise_ascent: bool = True, internal: bool = True) -> Dict[str, Any]:
    rule = STAIRCASE_ZONE_RULES.get(zone_code, {"status": "UNKNOWN", "effect": "Unknown zone.", "fix": "Verify zone."})
    notes = []
    if not clockwise_ascent:
        notes.append("Anti-clockwise ascent detected: prefer clockwise rotation while climbing up.")
    if zone_code == "NE":
        notes.append("External or internal staircase in NE is strictly discouraged under MahaVastu.")
    return {
        "zone": zone_code,
        "placement": "Internal" if internal else "External",
        "clockwise_ascent": clockwise_ascent,
        "status": rule["status"],
        "effect": rule["effect"],
        "recommended_fix": rule["fix"],
        "additional_notes": notes,
    }
