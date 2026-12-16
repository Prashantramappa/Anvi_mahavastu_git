"""Unit conversion utilities. Internal canonical unit is millimetres (mm)."""
import re

MM_PER_INCH = 25.4
MM_PER_FOOT = 304.8
MM_PER_METER = 1000.0
SQMM_PER_SQFT = MM_PER_FOOT ** 2
SQMM_PER_SQM = MM_PER_METER ** 2

def feet_to_mm(feet: float) -> float:
    return float(feet) * MM_PER_FOOT

def inches_to_mm(inches: float) -> float:
    return float(inches) * MM_PER_INCH

def feet_inches_to_mm(feet: float, inches: float = 0.0) -> float:
    return feet_to_mm(feet) + inches_to_mm(inches)

def mm_to_feet(mm: float) -> float:
    return float(mm) / MM_PER_FOOT

def mm_to_meters(mm: float) -> float:
    return float(mm) / MM_PER_METER

def sqmm_to_sqft(sqmm: float) -> float:
    return float(sqmm) / SQMM_PER_SQFT

def sqmm_to_sqm(sqmm: float) -> float:
    return float(sqmm) / SQMM_PER_SQM

def format_feet_inches(mm: float) -> str:
    total_inches = mm / MM_PER_INCH
    ft = int(total_inches // 12)
    inch = round(total_inches - ft * 12, 2)
    if inch >= 12.0:
        ft += 1
        inch = 0.0
    return f"{ft}'-{inch:g}\""

def parse_dimension_to_mm(val) -> float:
    """Parse numeric mm or string like 39'-4", 59.5 ft, 12000 mm, 12 m."""
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    m = re.match(r"^(\d+(?:\.\d+)?)\s*'\s*-?\s*(\d+(?:\.\d+)?)?\s*\"?$", s)
    if m:
        ft = float(m.group(1))
        inch = float(m.group(2)) if m.group(2) else 0.0
        return feet_inches_to_mm(ft, inch)
    if s.lower().endswith("mm"):
        return float(s[:-2].strip())
    if s.lower().endswith("m") and not s.lower().endswith("mm"):
        return float(s[:-1].strip()) * MM_PER_METER
    if s.lower().endswith("ft"):
        return feet_to_mm(float(s[:-2].strip()))
    return float(s)
