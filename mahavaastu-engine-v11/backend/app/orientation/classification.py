"""Eight-direction facing classification with configurable 45° sectors."""

DIRECTIONS_8 = [
    ("North",      337.5, 22.5),
    ("North-East",  22.5, 67.5),
    ("East",        67.5, 112.5),
    ("South-East", 112.5, 157.5),
    ("South",      157.5, 202.5),
    ("South-West", 202.5, 247.5),
    ("West",       247.5, 292.5),
    ("North-West", 292.5, 337.5),
]

def classify_8_directions(bearing_deg: float) -> str:
    b = float(bearing_deg) % 360.0
    if b >= 337.5 or b < 22.5:
        return "North"
    for name, s, e in DIRECTIONS_8[1:]:
        if s <= b < e:
            return name
    return "North"

class Classification:
    def __init__(self, true_north_angle: float):
        self.true_north_angle = float(true_north_angle)

    def classify(self) -> str:
        return classify_8_directions(self.true_north_angle)
