from mahavaastu_engine.core.engine import MahaVastuEngine

def test_multi_zone_room_and_determinism():
    eng = MahaVastuEngine()
    prop = {
        "name": "Test Residence",
        "plot_width": 40, "plot_length": 60, "north_deviation": 0,
        "rooms": [
            {"id": "r1", "name": "Spanning Living", "room_type": "living", "polygon": [(15, 45), (25, 45), (25, 58), (15, 58)]},
            {"id": "r2", "name": "WC NE Violation", "room_type": "wc_seat", "anchor": (35, 45)},
        ]
    }
    r1 = eng.analyze_property(prop)
    r2 = eng.analyze_property(prop)
    assert r1["analysis_id"] == r2["analysis_id"]
    assert r1["room_analysis"] == r2["room_analysis"]
    # Spanning room intersects multiple zones (NNW, N, NNE)
    assert len(r1["room_analysis"][0]["zones_intersected"]) >= 2
    # WC in NE is a VIOLATION
    assert r1["room_analysis"][1]["status"] == "VIOLATION"
