"""Ascendant and 12 KP House Cusps (sidereal)."""
import math
from typing import Dict
from .ephemeris import local_sidereal_time_deg
from .kp_ayanamsa import kp_ayanamsa_deg

def calculate_house_cusps(jd: float, latitude_deg: float, longitude_deg: float) -> Dict[int, float]:
    lst = math.radians(local_sidereal_time_deg(jd, longitude_deg))
    eps = math.radians(23.4392911)
    lat = math.radians(latitude_deg)
    y = -math.cos(lst)
    x = math.sin(lst) * math.cos(eps) + math.tan(lat) * math.sin(eps)
    asc_sid = (math.degrees(math.atan2(y, x)) % 360.0 - kp_ayanamsa_deg(jd)) % 360.0
    return {h: round((asc_sid + (h - 1) * 30.0) % 360.0, 4) for h in range(1, 13)}
