"""Krishnamurti Paddhati (KP) New Ayanamsa deterministic calculation."""
def kp_ayanamsa_deg(jd: float) -> float:
    years_since_j2000 = (jd - 2451545.0) / 365.25
    return round(23.8530556 + years_since_j2000 * (50.2388475 / 3600.0), 6)
