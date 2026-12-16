"""Immutable State A -> State B -> State C generator.
Non-structural remedies NEVER falsely alter mathematical directional classifications.
"""
import copy
import math
from typing import List, Dict, Any
from ..geometry.coordinates import compass_to_math_rad
from ..vastu.room_evaluator import evaluate_rooms

def generate_proposed_state(
    original_evaluation: Dict[str, Any],
    selected_remedies: List[Dict[str, Any]],
    original_rooms: List[Dict[str, Any]],
    plot_vertices: List[Any],
    rules: Dict[str, Any],
) -> Dict[str, Any]:
    proposed_rooms = copy.deepcopy(original_rooms)
    centre = (original_evaluation["geometry"]["brahmasthan"]["x"], original_evaluation["geometry"]["brahmasthan"]["y"])
    north_dev = original_evaluation["property"]["north_deviation"]
    zmap = {z["code"]: z for z in rules["zones_16"]}

    applied_structural = []
    applied_non_structural = []

    for sel in selected_remedies:
        if sel.get("changes_geometry") and sel.get("target_zone") in zmap:
            applied_structural.append(sel)
            z = zmap[sel["target_zone"]]
            mid_deg = (z["start"] + ((z["end"] - z["start"]) % 360.0) / 2.0) % 360.0
            rad = compass_to_math_rad(mid_deg, north_dev)
            for r in proposed_rooms:
                if r["id"] == sel["room_id"]:
                    orig_a = r.get("anchor") or centre
                    dist = max(math.hypot(orig_a[0] - centre[0], orig_a[1] - centre[1]), 5.0)
                    r["anchor"] = (round(centre[0] + dist * math.cos(rad), 4), round(centre[1] + dist * math.sin(rad), 4))
                    r["polygon"] = None
        else:
            applied_non_structural.append(sel)

    proposed_room_eval = evaluate_rooms(proposed_rooms, plot_vertices, centre, north_dev, rules)
    non_struct_ids = {s["room_id"] for s in applied_non_structural}
    for pr in proposed_room_eval:
        pr["non_structural_remedy_applied"] = pr["room_id"] in non_struct_ids

    return {
        "remedy_version": "1.0.0",
        "state_b_selected_remedies": copy.deepcopy(selected_remedies),
        "structural_changes_count": len(applied_structural),
        "non_structural_remedies_count": len(applied_non_structural),
        "state_c_room_analysis": proposed_room_eval,
        "note": "State A (original) is immutable. Non-structural remedies do not alter mathematical directional classifications.",
    }
