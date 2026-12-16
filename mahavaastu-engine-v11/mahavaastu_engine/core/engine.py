"""Single Source of Truth: MahaVastuEngine."""
from typing import Dict, Any, List, Optional
from .validation import validate_property_input
from .calculation_context import build_context
from ..geometry.floorplan import calibrate_floorplan
from ..geometry.north_rotation import effective_north_deviation
from ..geometry.brahmasthan import calculate_brahmasthan
from ..geometry.directional_zones import compute_16_directional_zones
from ..geometry.pada_mapping import compute_32_padas
from ..vastu.rule_engine import load_vastu_rules
from ..vastu.zone_evaluator import evaluate_directional_zones
from ..vastu.room_evaluator import evaluate_rooms as _eval_rooms
from ..remedies.remedy_engine import recommend_remedies as _rec_remedies
from ..remedies.remedy_evaluator import generate_proposed_state as _gen_proposed
from ..astrology.kp_evaluator import evaluate_kp_chart
from ..integration.vastu_astrology import correlate_vastu_and_kp
from ..visualization.protractor_svg import render_protractor_svg
from ..visualization.floorplan_overlay import render_floorplan_overlay_svg
from ..visualization.comparison_visualization import render_before_after_svgs
from ..reporting.report_data import build_report_data


class MahaVastuEngine:
    """
    One Calculation Engine -> Multiple Interfaces -> One Consistent Result.
    Deterministic, offline-first, no LLM dependency.
    """

    def __init__(self, rules: Optional[Dict[str, Any]] = None):
        self.rules = rules or load_vastu_rules()

    def calculate_directions(self, property_input: Dict[str, Any]) -> List[Dict[str, Any]]:
        fp = calibrate_floorplan(property_input)
        brahma = calculate_brahmasthan(fp["vertices"], property_input.get("brahmasthan_override"))
        ndev = effective_north_deviation(property_input.get("north_deviation", 0.0), property_input.get("drawing_rotation", 0.0))
        return compute_16_directional_zones(fp["vertices"], (brahma["x"], brahma["y"]), self.rules["zones_16"], ndev)

    def calculate_padas(self, property_input: Dict[str, Any]) -> List[Dict[str, Any]]:
        ndev = effective_north_deviation(property_input.get("north_deviation", 0.0), property_input.get("drawing_rotation", 0.0))
        return compute_32_padas(self.rules["padas_32"], ndev)

    def evaluate_zones(self, property_input: Dict[str, Any]) -> List[Dict[str, Any]]:
        dirs = self.calculate_directions(property_input)
        return evaluate_directional_zones(dirs, self.rules)

    def evaluate_rooms(self, property_input: Dict[str, Any]) -> List[Dict[str, Any]]:
        fp = calibrate_floorplan(property_input)
        brahma = calculate_brahmasthan(fp["vertices"], property_input.get("brahmasthan_override"))
        ndev = effective_north_deviation(property_input.get("north_deviation", 0.0), property_input.get("drawing_rotation", 0.0))
        return _eval_rooms(property_input.get("rooms", []), fp["vertices"], (brahma["x"], brahma["y"]), ndev, self.rules)

    def recommend_remedies(self, evaluation: Dict[str, Any]) -> List[Dict[str, Any]]:
        return _rec_remedies(evaluation.get("room_analysis", []))

    def generate_proposed_state(self, evaluation: Dict[str, Any], selected_remedies: List[Dict[str, Any]], original_rooms: List[Dict[str, Any]]) -> Dict[str, Any]:
        return _gen_proposed(evaluation, selected_remedies, original_rooms, evaluation["geometry"]["plot_vertices"], self.rules)

    def analyze_astrology(self, birth_details: Dict[str, Any]) -> Dict[str, Any]:
        return evaluate_kp_chart(birth_details)

    def correlate_vastu_astrology(self, vastu_result: Dict[str, Any], kp_result: Dict[str, Any]) -> Dict[str, Any]:
        return correlate_vastu_and_kp(vastu_result, kp_result)

    def generate_report_data(self, evaluation: Dict[str, Any]) -> Dict[str, Any]:
        return build_report_data(evaluation)

    def analyze_property(self, property_input: Dict[str, Any], selected_remedies: Optional[List[Dict[str, Any]]] = None, birth_details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        ctx = build_context(property_input)
        val = validate_property_input(property_input)
        if not val["is_valid"]:
            return {**ctx, "validation": val}

        fp = calibrate_floorplan(property_input)
        ndev = effective_north_deviation(property_input.get("north_deviation", 0.0), property_input.get("drawing_rotation", 0.0))
        brahma = calculate_brahmasthan(fp["vertices"], property_input.get("brahmasthan_override"))
        dirs = compute_16_directional_zones(fp["vertices"], (brahma["x"], brahma["y"]), self.rules["zones_16"], ndev)
        padas = compute_32_padas(self.rules["padas_32"], ndev)
        zone_eval = evaluate_directional_zones(dirs, self.rules)
        rooms_in = property_input.get("rooms", [])
        room_eval = _eval_rooms(rooms_in, fp["vertices"], (brahma["x"], brahma["y"]), ndev, self.rules)

        result: Dict[str, Any] = {
            **ctx,
            "property": {
                "name": property_input.get("name", "Sample Residence"),
                "owner": property_input.get("owner", ""),
                "location": property_input.get("location", ""),
                "plot_width": property_input.get("plot_width"),
                "plot_length": property_input.get("plot_length"),
                "unit": fp["unit"],
                "facing": property_input.get("facing", "North"),
                "north_deviation": ndev,
            },
            "geometry": {
                "plot_vertices": fp["vertices"],
                "area": fp["area"],
                "perimeter": fp["perimeter"],
                "brahmasthan": brahma,
                "direction_count": 16,
                "pada_count": 32,
            },
            "directional_analysis": dirs,
            "pada_analysis": padas,
            "zone_analysis": zone_eval,
            "room_analysis": room_eval,
            "remedies": _rec_remedies(room_eval),
            "proposed_state": {},
            "astrology_analysis": {},
            "correlation_analysis": {},
            "visualizations": {},
            "validation": val,
        }

        if selected_remedies:
            result["proposed_state"] = self.generate_proposed_state(result, selected_remedies, rooms_in)

        if birth_details:
            kp = self.analyze_astrology(birth_details)
            result["astrology_analysis"] = kp
            result["correlation_analysis"] = self.correlate_vastu_astrology(result, kp)

        result["visualizations"] = {
            "protractor_svg": render_protractor_svg(result),
            "floorplan_overlay_svg": render_floorplan_overlay_svg(result),
            **render_before_after_svgs(result),
        }
        return result
