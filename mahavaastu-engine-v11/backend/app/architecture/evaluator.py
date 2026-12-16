"""Architectural object marking, room overlap, and Bengaluru sample project."""
from typing import List, Dict, Any, Tuple
from shapely.geometry import Polygon
from ..orientation.bearing import calculate_bearing_deg
from ..vastu.zones_16 import get_zone_16
from ..vastu.padas_32 import get_pada_32
from ..vastu.auo import evaluate_auo_item
from ..vastu.ruleset_loader import load_ruleset
from ..geometry.units import feet_inches_to_mm, sqmm_to_sqft

def evaluate_object(obj: Dict[str, Any], centre: Tuple[float, float], north_offset_deg: float = 0.0, client_prefs: Dict[str, Any] = None) -> Dict[str, Any]:
    rs = load_ruleset()
    anchor = tuple(obj["anchor_mm"])
    bearing = calculate_bearing_deg(centre, anchor, north_offset_deg)
    zone = get_zone_16(bearing, rs)
    pada = get_pada_32(bearing, rs)
    auo = evaluate_auo_item(obj["object_type"], zone["code"], rs)

    # Client-specific rules kept independent of universal ruleset
    client_status = None
    if client_prefs and obj["object_type"] == "wc_seat":
        allowed = client_prefs.get("wc_allowed_zones", ["SSW", "WNW"])
        forbidden = client_prefs.get("wc_forbidden_zones", ["N", "NE", "E", "ESE", "SE", "SW"])
        if zone["code"] in allowed:
            client_status = "PASS"
        elif zone["code"] in forbidden:
            client_status = "VIOLATION"
        else:
            client_status = "CAUTION"

    return {
        "object_id": obj["id"],
        "label": obj.get("label", obj["object_type"]),
        "object_type": obj["object_type"],
        "floor": obj.get("floor", "First Floor"),
        "unit": obj.get("unit", "Unit A"),
        "anchor_mm": anchor,
        "anchor_basis": "Exact commode seat centre" if obj["object_type"] == "wc_seat" else obj.get("anchor_basis", "Configured object anchor"),
        "bearing_deg": bearing,
        "zone": zone["code"],
        "pada": f"{pada['code']} ({pada['devta']})",
        "status": client_status or auo["status"],
        "universal_status": auo["status"],
        "client_rule_status": client_status,
        "explanation": auo["explanation"],
        "rule_source": rs["source"],
    }

def validate_building_verticals(floors: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "stilt_parking": {
            "required_independent_spaces": 6,
            "tandem_or_mechanical_allowed": False,
            "status": "CAUTION",
            "note": "Verify real vehicle turning radius and column grid with structural engineer & architect.",
        },
        "lift_core": {
            "proposed_shaft": "4'-6\" x 4'-6\" (or 5'-3\" x 5'-2\" per Vista drawing)",
            "preferred_zone": "ESE",
            "status": "CAUTION",
            "note": "Pending lift manufacturer & structural engineer confirmation.",
        },
        "staircase": {
            "preference": "19-riser clockwise wraparound",
            "status": "CAUTION",
            "note": "Architect must verify headroom, tread/riser compliance under BBMP bye-laws.",
        },
        "floors_evaluated": len(floors),
    }

def get_bengaluru_sample_project() -> Dict[str, Any]:
    """First sample project: Vishveshwaraiah Layout 3rd Block, Bengaluru West."""
    w_n = feet_inches_to_mm(39, 4)
    w_s = feet_inches_to_mm(39, 5)
    l_e = feet_inches_to_mm(59, 11)
    l_w = feet_inches_to_mm(59, 3)
    pts = [(0.0, 0.0), (round(w_s, 1), 0.0), (round(w_n, 1), round(l_e, 1)), (0.0, round(l_w, 1))]
    cx, cy = w_s / 2.0, l_e / 2.0
    return {
        "id": "bengaluru-west-sample-01",
        "name": "Smith Residence — Sample Property",
        "owner": "Smith",
        "location": "Vishveshwaraiah Layout, 3rd Block, Bengaluru West, Karnataka, India",
        "geometry_status": "PROVISIONAL",
        "boundary_dimensions": {"north": "39'-4\"", "south": "39'-5\"", "east": "59'-11\"", "west": "59'-3\"", "north_road_ft": 40},
        "plot_points_mm": pts,
        "orientation": {"true_north_azimuth_deg": 0.0, "site_tilt_deg": 0.0, "source": "unverified_provisional", "display_note": "North road at 40 ft; provisional 0° until site survey"},
        "frontage_edge_index": 2,
        "client_vastu_preferences": {
            "main_entrance_deg": [70, 90],
            "owner_north_sitout_deg": [345, 360],
            "wc_allowed_zones": ["SSW", "WNW"],
            "wc_forbidden_zones": ["N", "NE", "E", "ESE", "SE", "SW"],
            "stove_zone": "SE",
            "pooja_zones": ["E", "NE", "W"],
        },
        "floors": [
            {"name": "Stilt Floor", "units": ["Parking & Core"]},
            {"name": "First Floor", "units": ["Unit A (2BHK Rental)", "Unit B (2BHK Rental)"]},
            {"name": "Second Floor", "units": ["Unit A (2BHK Rental)", "Unit B (2BHK Rental)"]},
            {"name": "Third Floor", "units": ["Owner 3BHK Residence (Independent)"]},
            {"name": "Fourth Floor", "units": ["Owner 3BHK Residence (Independent)"]},
        ],
        "objects": [
            {"id": "ent-main", "label": "Main Entrance (E4)", "object_type": "entrance", "floor": "First Floor", "unit": "Unit A (2BHK Rental)", "anchor_mm": [round(w_s - 600, 1), round(cy + 1500, 1)]},
            {"id": "stove-1", "label": "Kitchen Gas Stove", "object_type": "gas_stove", "floor": "Third Floor", "unit": "Owner 3BHK Residence", "anchor_mm": [round(w_s - 1800, 1), round(2200.0, 1)]},
            {"id": "wc-ssw", "label": "Master WC Seat (SSW)", "object_type": "wc_seat", "floor": "Third Floor", "unit": "Owner 3BHK Residence", "anchor_mm": [round(cx - 2200, 1), round(1800.0, 1)]},
            {"id": "wc-wnw", "label": "Common WC Seat (WNW)", "object_type": "wc_seat", "floor": "Third Floor", "unit": "Owner 3BHK Residence", "anchor_mm": [round(1500.0, 1), round(cy + 2600, 1)]},
            {"id": "pooja-1", "label": "Pooja Unit (East)", "object_type": "pooja", "floor": "Third Floor", "unit": "Owner 3BHK Residence", "anchor_mm": [round(w_s - 1600, 1), round(cy + 400, 1)]},
            {"id": "lift-1", "label": "Common Lift Core (ESE)", "object_type": "lift", "floor": "Stilt Floor", "unit": "Parking & Core", "anchor_mm": [round(w_s - 1800, 1), round(cy - 1900, 1)]},
            {"id": "bed-sw", "label": "Master Bedroom (SW)", "object_type": "bedroom", "floor": "Third Floor", "unit": "Owner 3BHK Residence", "anchor_mm": [round(2400.0, 1), round(2600.0, 1)]},
        ],
        "optional_modules": {"astro_vastu_requested": False, "numerology_requested": False},
    }
