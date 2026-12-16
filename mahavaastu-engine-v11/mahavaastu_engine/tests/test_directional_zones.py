from mahavaastu_engine.core.engine import MahaVastuEngine

def test_16_directions_and_north_deviation():
    eng = MahaVastuEngine()
    z0 = eng.calculate_directions({"plot_width": 40, "plot_length": 60, "north_deviation": 0})
    z_rot = eng.calculate_directions({"plot_width": 40, "plot_length": 60, "north_deviation": -15})
    assert len(z0) == 16
    assert abs(sum(z["area_pct"] for z in z0) - 100.0) < 0.05
    assert abs(sum(z["area_pct"] for z in z_rot) - 100.0) < 0.05
    assert z0[0]["area_pct"] != z_rot[0]["area_pct"]
