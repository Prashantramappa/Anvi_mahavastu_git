"""Load and validate JSON MahaVastu rulesets."""
import json
from pathlib import Path
from typing import Dict, Any

DEFAULT_RULESET_PATH = Path(__file__).resolve().parent.parent / "rulesets" / "mahavaastu_dxf_verified.json"

def load_ruleset(path: Path = DEFAULT_RULESET_PATH) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if len(data.get("zones_16", [])) != 16:
        raise ValueError("Ruleset must contain exactly 16 zones.")
    if len(data.get("padas_32", [])) != 32:
        raise ValueError("Ruleset must contain exactly 32 padas.")
    return data
