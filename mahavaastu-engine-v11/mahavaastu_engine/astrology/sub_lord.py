"""KP 249 Sub-Lord calculation using Vimshottari 120-year proportions."""
from ..core.constants import VIMSHOTTARI_ORDER, VIMSHOTTARI_TOTAL
from .nakshatra import get_sign_and_nakshatra, NAKSHATRA_SPAN

def get_kp_lords(sidereal_deg: float) -> dict:
    info = get_sign_and_nakshatra(sidereal_deg)
    lords = [p for p, _ in VIMSHOTTARI_ORDER]
    start_i = lords.index(info["star_lord"])
    rotated = VIMSHOTTARI_ORDER[start_i:] + VIMSHOTTARI_ORDER[:start_i]
    acc, sub_lord = 0.0, rotated[-1][0]
    for p_name, years in rotated:
        span = NAKSHATRA_SPAN * (years / VIMSHOTTARI_TOTAL)
        if info["nakshatra_offset_deg"] < acc + span + 1e-9:
            sub_lord = p_name
            break
        acc += span
    return {**info, "sub_lord": sub_lord}
