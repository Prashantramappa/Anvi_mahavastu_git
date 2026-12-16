"""Master MahaVastu rules coordinator."""
from typing import Dict, Any, List, Tuple
from .zones_16 import analyze_16_zones, get_zone_16
from .padas_32 import get_pada_32, analyze_entrance_pada
from .zones_17 import analyze_17_zones
from .energy_fields_45 import analyze_45_energy_fields
from .elements import analyze_five_elements
from .disha_bal import analyze_disha_bal
from .auo import evaluate_auo_item
from .ruleset_loader import load_ruleset

class MahaVastuRules:
    def __init__(self, ruleset: Dict[str, Any] = None):
        self.ruleset = ruleset or load_ruleset()

    def full_plot_analysis(self, plot_points: List[Tuple[float, float]], centre: Tuple[float, float], north_offset_deg: float = 0.0) -> Dict[str, Any]:
        z16 = analyze_16_zones(plot_points, centre, north_offset_deg)
        return {
            "zones_16": z16,
            "zones_17": analyze_17_zones(plot_points, centre, north_offset_deg),
            "elements": analyze_five_elements(z16["zones"]),
            "disha_bal": analyze_disha_bal(z16["zones"]),
            "energy_fields_45": analyze_45_energy_fields(),
        }
