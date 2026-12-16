"""Pydantic models for API and Engine input/output validation."""
from typing import List, Optional, Dict, Any, Tuple
from pydantic import BaseModel, Field

class RoomInput(BaseModel):
    id: str
    name: str
    room_type: str  # kitchen, wc_seat, bedroom, pooja, entrance, living, dining, lift, staircase, etc.
    floor: str = "Ground Floor"
    unit: str = "Main"
    polygon: Optional[List[Tuple[float, float]]] = None
    anchor: Optional[Tuple[float, float]] = None  # Mandatory for WC seat, stove, entrance

class PropertyInput(BaseModel):
    name: str = "Sample Residence"
    owner: str = ""
    location: str = "Bengaluru, India"
    plot_width: float = 40.0
    plot_length: float = 60.0
    unit: str = "feet"
    facing: str = "North"
    north_deviation: float = 0.0
    drawing_rotation: float = 0.0
    plot_polygon: Optional[List[Tuple[float, float]]] = None
    brahmasthan_override: Optional[Tuple[float, float]] = None
    rooms: List[RoomInput] = Field(default_factory=list)
    survey_verified: bool = False

class BirthDetails(BaseModel):
    name: str = "Native"
    year: int
    month: int
    day: int
    hour: int = 12
    minute: int = 0
    second: int = 0
    tz_offset_hours: float = 5.5
    latitude: float = 12.9716
    longitude: float = 77.5946
