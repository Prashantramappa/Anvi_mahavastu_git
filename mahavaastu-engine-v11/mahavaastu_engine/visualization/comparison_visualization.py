"""Before (State A) vs After (State C) comparison visualization."""
from typing import Dict, Any
from .floorplan_overlay import render_floorplan_overlay_svg

def render_before_after_svgs(canonical_result: Dict[str, Any]) -> Dict[str, str]:
    before_svg = render_floorplan_overlay_svg(canonical_result, canonical_result["room_analysis"])
    proposed = canonical_result.get("proposed_state", {})
    after_rooms = proposed.get("state_c_room_analysis", canonical_result["room_analysis"])
    after_svg = render_floorplan_overlay_svg(canonical_result, after_rooms)
    return {"before_state_a_svg": before_svg, "after_state_c_svg": after_svg}
