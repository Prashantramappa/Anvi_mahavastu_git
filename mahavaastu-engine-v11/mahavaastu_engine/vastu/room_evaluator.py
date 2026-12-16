"""Room-to-zone polygon intersection (multi-zone aware) and exact anchor evaluation."""
import math
from typing import List, Dict, Any, Tuple
from shapely.geometry import Polygon
from ..geometry.coordinates import calculate_bearing
from ..geometry.directional_zones import build_sector
from ..geometry.pada_mapping import get_pada_for_bearing
from .classification import PASS, CAUTION, VIOLATION, NOT_EVALUATED, POSITIVE, NEUTRAL, NEGATIVE

def _zone_for_bearing(bearing: float, zones_spec: List[Dict[str, Any]]) -> Dict[str, Any]:
    b = bearing % 360.0
    for z in zones_spec:
        s, e = z["start"], z["end"]
        if s > e:
            if b >= s or b < e:
                return z
        elif s <= b < e:
            return z
    return zones_spec[0]

def evaluate_rooms(
    rooms: List[Dict[str, Any]],
    plot_vertices: List[Tuple[float, float]],
    centre: Tuple[float, float],
    north_deviation: float,
    rules: Dict[str, Any],
) -> List[Dict[str, Any]]:
    plot_poly = Polygon(plot_vertices)
    minx, miny, maxx, maxy = plot_poly.bounds
    radius = max(math.hypot(maxx - minx, maxy - miny) * 3.0, 100.0)
    sectors = {z["code"]: build_sector(centre, z["start"], z["end"], radius, north_deviation) for z in rules["zones_16"]}
    auo_rules = rules.get("auo_rules", {})
    results = []

    for r in rooms:
        rtype = r["room_type"]
        poly_pts = r.get("polygon")
        anchor = r.get("anchor")
        intersected_zones = []

        if poly_pts and len(poly_pts) >= 3:
            rpoly = Polygon(poly_pts)
            rarea = float(rpoly.area)
            if rarea > 0:
                for zcode, sec in sectors.items():
                    inter = rpoly.intersection(sec)
                    if not inter.is_empty and inter.area > 1e-6:
                        intersected_zones.append({
                            "zone": zcode,
                            "overlap_area": round(float(inter.area), 4),
                            "overlap_pct": round((float(inter.area) / rarea) * 100.0, 2),
                        })
                intersected_zones.sort(key=lambda x: x["overlap_pct"], reverse=True)
            if not anchor:
                c = rpoly.centroid
                anchor = (round(float(c.x), 4), round(float(c.y), 4))

        if not anchor:
            anchor = centre

        bearing = calculate_bearing(centre, tuple(anchor), north_deviation)
        primary_zone = _zone_for_bearing(bearing, rules["zones_16"])["code"]
        pada = get_pada_for_bearing(bearing, rules["padas_32"])
        if not intersected_zones:
            intersected_zones = [{"zone": primary_zone, "overlap_area": 0.0, "overlap_pct": 100.0}]

        if rtype == "entrance":
            status = pada["status"]
            polarity = POSITIVE if status == PASS else (NEGATIVE if status == VIOLATION else NEUTRAL)
            reason = f"Entrance at {bearing:.2f} deg falls in {pada['code']} ({pada['devta']}): {pada['effect']}"
        elif rtype == "pooja" and pada["code"] == "W4":
            status, polarity = PASS, POSITIVE
            reason = "Pooja in W4 (PUSHPADANTA) is an ideal MahaVastu placement."
        else:
            rule = auo_rules.get(rtype)
            if not rule:
                status, polarity = NOT_EVALUATED, NEUTRAL
                reason = f"No static Vastu rule configured for '{rtype}'."
            elif primary_zone in rule.get("ideal", []):
                status, polarity = PASS, POSITIVE
                reason = f"{rtype} in {primary_zone} aligns with ideal zones ({', '.join(rule['ideal'])})."
            elif primary_zone in rule.get("avoid", []):
                status, polarity = VIOLATION, NEGATIVE
                reason = f"{rtype} in {primary_zone} is in an avoid zone. Ideal: {', '.join(rule['ideal'])}."
            else:
                status, polarity = CAUTION, NEUTRAL
                reason = f"{rtype} in {primary_zone} is neutral/caution. Ideal: {', '.join(rule['ideal'])}."

        results.append({
            "room_id": r["id"],
            "name": r["name"],
            "room_type": rtype,
            "floor": r.get("floor", "Ground Floor"),
            "unit": r.get("unit", "Main"),
            "anchor": {"x": round(float(anchor[0]), 4), "y": round(float(anchor[1]), 4)},
            "bearing_deg": bearing,
            "primary_zone": primary_zone,
            "zones_intersected": intersected_zones,
            "pada": {"code": pada["code"], "devta": pada["devta"]},
            "status": status,
            "classification": polarity,
            "explanation": reason,
        })
    return results
