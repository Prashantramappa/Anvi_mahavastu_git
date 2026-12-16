"""Canonical report data builder — zero independent recalculation."""
from typing import Dict, Any

def build_report_data(evaluation: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "metadata": {
            "analysis_id": evaluation["analysis_id"],
            "engine_version": evaluation["engine_version"],
            "rule_repository_version": evaluation["rule_repository_version"],
            "calculated_at_utc": evaluation["calculated_at_utc"],
            "remedy_version": evaluation.get("proposed_state", {}).get("remedy_version", "none"),
        },
        "property": evaluation["property"],
        "geometry": evaluation["geometry"],
        "directional_analysis": evaluation["directional_analysis"],
        "pada_analysis": evaluation["pada_analysis"],
        "zone_analysis": evaluation["zone_analysis"],
        "room_analysis": evaluation["room_analysis"],
        "remedies": evaluation["remedies"],
        "proposed_state": evaluation.get("proposed_state", {}),
        "astrology_analysis": evaluation.get("astrology_analysis", {}),
        "correlation_analysis": evaluation.get("correlation_analysis", {}),
        "validation": evaluation["validation"],
    }
