"""Deterministic calculation context for auditable, reproducible runs."""
import hashlib
import json
from datetime import datetime, timezone
from typing import Dict, Any
from .constants import ENGINE_VERSION, RULE_REPOSITORY_VERSION

def build_context(property_input: Dict[str, Any]) -> Dict[str, Any]:
    canonical_str = json.dumps(property_input, sort_keys=True, default=str)
    digest = hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()[:8].upper()
    return {
        "analysis_id": f"MV-2026-{digest}",
        "engine_version": ENGINE_VERSION,
        "rule_repository_version": RULE_REPOSITORY_VERSION,
        "calculated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
