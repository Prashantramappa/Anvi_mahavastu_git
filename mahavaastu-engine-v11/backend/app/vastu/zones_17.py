"""17-Zone analysis (16 directional zones + Brahmasthan centre)."""
from typing import Dict, Any, List, Tuple
from .zones_16 import analyze_16_zones

def analyze_17_zones(plot_points: List[Tuple[float, float]], centre: Tuple[float, float], north_offset_deg: float = 0.0) -> Dict[str, Any]:
    z16 = analyze_16_zones(plot_points, centre, north_offset_deg)
    zones = list(z16["zones"])
    zones.append({
        "zone": "BRAHMASTHAN",
        "name": "Brahmasthan (Central Space)",
        "element": "Space",
        "start_deg": None,
        "end_deg": None,
        "clipped_area_sqmm": None,
        "area_pct": None,
        "balance_status": "EVALUATE_OBSTRUCTIONS",
        "threshold_status": "PROVISIONAL",
        "note": "Keep central Brahmasthan free from columns, lifts, staircases, toilets, and heavy loads.",
    })
    return {"ruleset_id": z16["ruleset_id"], "zone_count": 17, "zones": zones}
