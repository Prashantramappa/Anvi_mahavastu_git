from mahavaastu_engine.core.engine import MahaVastuEngine
from mahavaastu_engine.geometry.floorplan import calibrate_floorplan
from mahavaastu_engine.geometry.brahmasthan import calculate_brahmasthan

def test_brahmasthan_and_plot_area():
    fp = calibrate_floorplan({"plot_width": 40, "plot_length": 60, "unit": "feet"})
    assert fp["area"] == 2400.0
    b = calculate_brahmasthan(fp["vertices"])
    assert b["x"] == 20.0 and b["y"] == 30.0
    assert b["diagonal_intersection"] == {"x": 20.0, "y": 30.0}
