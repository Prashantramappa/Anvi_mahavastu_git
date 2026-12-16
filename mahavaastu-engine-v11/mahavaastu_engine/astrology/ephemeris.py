"""Offline deterministic astronomical utilities (Julian Day & GMST)."""
def to_julian_day(year: int, month: int, day: int, hour: int = 12, minute: int = 0, second: int = 0, tz_offset_hours: float = 5.5) -> float:
    ut_hours = hour + minute / 60.0 + second / 3600.0 - tz_offset_hours
    y, m = year, month
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + ut_hours / 24.0 + b - 1524.5

def local_sidereal_time_deg(jd: float, longitude_deg: float) -> float:
    t = (jd - 2451545.0) / 36525.0
    gmst = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * t * t - (t ** 3) / 38710000.0
    return (gmst + longitude_deg) % 360.0
