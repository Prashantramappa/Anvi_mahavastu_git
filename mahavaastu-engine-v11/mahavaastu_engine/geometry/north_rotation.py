"""North deviation and drawing rotation normalization."""
from ..core.validation import normalize_angle

def effective_north_deviation(north_deviation: float = 0.0, drawing_rotation: float = 0.0) -> float:
    return normalize_angle(float(north_deviation) + float(drawing_rotation))
