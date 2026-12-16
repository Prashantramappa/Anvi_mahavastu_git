"""Evaluate 16 directional zones for Cut/Balanced/Extended and Positive/Negative status."""
from typing import List, Dict, Any
from .classification import POSITIVE, NEUTRAL, NEGATIVE

def evaluate_directional_zones(directional_zones: List[Dict[str, Any]], rules: Dict[str, Any]) -> List[Dict[str, Any]]:
    th = rules["thresholds"]
    cut_th = th["cut_threshold_pct"]
    ext_th = th["extended_threshold_pct"]
    out = []
    for z in directional_zones:
        pct = z["area_pct"]
        if pct < cut_th:
            balance = "CUT"
            polarity = NEGATIVE
        elif pct > ext_th:
            balance = "EXTENDED"
            polarity = POSITIVE if z["zone"] in ("N", "NE", "E", "NNE") else NEGATIVE
        else:
            balance = "BALANCED"
            polarity = POSITIVE
        out.append({
            **z,
            "balance_status": balance,
            "classification": polarity,
            "ideal_pct": th["zone_area_ideal_pct"],
        })
    return out
