"""Static MahaVastu rule repository loader."""
import json
from pathlib import Path
from typing import Dict, Any

RULES_PATH = Path(__file__).resolve().parent / "vastu_rules.json"

def load_vastu_rules(path: Path = RULES_PATH) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data["zones_16"]) == 16, "Exactly 16 zones required"
    assert len(data["padas_32"]) == 32, "Exactly 32 padas required"
    return data
