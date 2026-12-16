from mahavaastu_engine.core.engine import MahaVastuEngine

def test_32_padas_no_gaps_or_overlaps():
    eng = MahaVastuEngine()
    padas = eng.calculate_padas({"plot_width": 40, "plot_length": 60, "north_deviation": -5})
    assert len(padas) == 32
    total_span = sum((p["end_deg"] - p["start_deg"]) % 360.0 for p in padas)
    assert abs(total_span - 360.0) < 1e-6
    for i in range(31):
        assert padas[i]["end_deg"] == padas[i + 1]["start_deg"]
