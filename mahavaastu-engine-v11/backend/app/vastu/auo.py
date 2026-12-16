"""AUO (Activities, Utilities, Objects) evaluation engine."""
from typing import Dict, Any, List
from .ruleset_loader import load_ruleset

def evaluate_auo_item(object_type: str, zone_code: str, ruleset: Dict[str, Any] = None) -> Dict[str, Any]:
    rs = ruleset or load_ruleset()
    rules = rs.get("auo_rules", {}).get(object_type)
    if not rules:
        return {"status": "NOT EVALUATED", "explanation": f"No configured AUO rule for '{object_type}'."}
    if zone_code in rules.get("ideal", []):
        return {"status": "PASS", "explanation": f"{object_type} in {zone_code} aligns with MahaVastu ideal zones ({', '.join(rules['ideal'])})."}
    if zone_code in rules.get("avoid", []):
        return {"status": "VIOLATION", "explanation": f"{object_type} in {zone_code} is in an avoid zone. Recommended zones: {', '.join(rules['ideal'])}."}
    return {"status": "CAUTION", "explanation": f"{object_type} in {zone_code} is neutral/caution. Ideal zones: {', '.join(rules['ideal'])}."}

def analyze_auo_list(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    rs = load_ruleset()
    results = []
    for it in items:
        ev = evaluate_auo_item(it["object_type"], it["zone"], rs)
        results.append({**it, **ev})
    return {"items": results}
