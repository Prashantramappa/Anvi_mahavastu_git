"""True North & compass reference utilities (0°=N, 90°=E, 180°=S, 270°=W, clockwise)."""
from typing import Optional, Dict, Any

def resolve_north_reference(
    true_north_azimuth_deg: Optional[float] = None,
    magnetic_north_deg: Optional[float] = None,
    site_tilt_deg: float = 0.0,
    source: str = "unverified_provisional",
) -> Dict[str, Any]:
    if true_north_azimuth_deg is not None:
        base = float(true_north_azimuth_deg) % 360.0
        confidence = "VERIFIED" if source != "unverified_provisional" else "PROVISIONAL"
    else:
        base = 0.0
        confidence = "PROVISIONAL"
    effective_north = (base + float(site_tilt_deg)) % 360.0
    return {
        "true_north_input_deg": true_north_azimuth_deg,
        "magnetic_north_input_deg": magnetic_north_deg,
        "site_tilt_deg": round(float(site_tilt_deg), 3),
        "effective_north_deg": round(effective_north, 3),
        "input_source": source,
        "confidence": confidence,
        "declination_note": "Magnetic declination is never invented; supply verified True North azimuth from site survey.",
    }
