"""Nakshatra & Sign Lord lookup (27 Nakshatras of 13 deg 20 min each)."""
from typing import Dict, Any
from ..core.constants import ZODIAC_SIGNS, NAKSHATRAS

NAKSHATRA_SPAN = 360.0 / 27.0

def get_sign_and_nakshatra(sidereal_deg: float) -> Dict[str, Any]:
    lon = float(sidereal_deg) % 360.0
    sign_idx = int(lon // 30.0) % 12
    nak_idx = int(lon // NAKSHATRA_SPAN) % 27
    sign_name, sign_lord = ZODIAC_SIGNS[sign_idx]
    nak_name, star_lord = NAKSHATRAS[nak_idx]
    return {
        "longitude_deg": round(lon, 4),
        "sign": sign_name,
        "sign_lord": sign_lord,
        "nakshatra": nak_name,
        "star_lord": star_lord,
        "nakshatra_offset_deg": round(lon - nak_idx * NAKSHATRA_SPAN, 6),
    }
