"""Deterministic offline sidereal planetary longitudes."""
import math
from typing import Dict
from .kp_ayanamsa import kp_ayanamsa_deg

PLANET_ELEMENTS = {
    "Sun":     (280.46646, 0.98564736, 1.9146),
    "Moon":    (218.3165,  13.1763965, 6.2886),
    "Mars":    (355.433,   0.52403295, 10.691),
    "Mercury": (252.2509,  4.09233445, 23.440),
    "Jupiter": (34.3515,   0.08309121, 5.555),
    "Venus":   (181.9798,  1.60213034, 0.775),
    "Saturn":  (50.0774,   0.03345965, 6.406),
}

def calculate_sidereal_planets(jd: float) -> Dict[str, float]:
    d = jd - 2451545.0
    ayan = kp_ayanamsa_deg(jd)
    positions: Dict[str, float] = {}
    for name, (l0, rate, eq_c) in PLANET_ELEMENTS.items():
        mean_lon = (l0 + rate * d) % 360.0
        trop = (mean_lon + eq_c * math.sin(math.radians(mean_lon))) % 360.0
        positions[name] = round((trop - ayan) % 360.0, 4)
    rahu_sid = ((125.04452 - 0.05295377 * d) % 360.0 - ayan) % 360.0
    positions["Rahu"] = round(rahu_sid, 4)
    positions["Ketu"] = round((rahu_sid + 180.0) % 360.0, 4)
    return positions
