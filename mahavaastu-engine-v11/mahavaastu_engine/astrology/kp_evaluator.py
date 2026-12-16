"""Deterministic KP Astrology evaluation pipeline."""
from typing import Dict, Any
from .ephemeris import to_julian_day
from .kp_ayanamsa import kp_ayanamsa_deg
from .planetary_positions import calculate_sidereal_planets
from .house_cusps import calculate_house_cusps
from .sub_lord import get_kp_lords

def evaluate_kp_chart(birth_details: Dict[str, Any]) -> Dict[str, Any]:
    jd = to_julian_day(
        birth_details["year"], birth_details["month"], birth_details["day"],
        birth_details.get("hour", 12), birth_details.get("minute", 0), birth_details.get("second", 0),
        birth_details.get("tz_offset_hours", 5.5),
    )
    planets_raw = calculate_sidereal_planets(jd)
    cusps_raw = calculate_house_cusps(jd, birth_details.get("latitude", 12.9716), birth_details.get("longitude", 77.5946))
    return {
        "native": birth_details.get("name", "Native"),
        "julian_day": round(jd, 6),
        "kp_ayanamsa_deg": kp_ayanamsa_deg(jd),
        "planets": {p: get_kp_lords(lon) for p, lon in planets_raw.items()},
        "house_cusps": {str(h): get_kp_lords(lon) for h, lon in cusps_raw.items()},
        "engine_mode": "offline_deterministic_kp",
    }
