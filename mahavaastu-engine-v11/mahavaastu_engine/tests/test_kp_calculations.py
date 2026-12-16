from mahavaastu_engine.core.engine import MahaVastuEngine

def test_kp_deterministic_and_correlation():
    eng = MahaVastuEngine()
    birth = {"name": "Native", "year": 1988, "month": 9, "day": 7, "hour": 6, "minute": 22, "tz_offset_hours": 5.5, "latitude": 12.9716, "longitude": 77.5946}
    kp1 = eng.analyze_astrology(birth)
    kp2 = eng.analyze_astrology(birth)
    assert kp1 == kp2
    assert len(kp1["planets"]) == 9
    assert len(kp1["house_cusps"]) == 12
    assert "sub_lord" in kp1["planets"]["Sun"]
    prop = {"name": "KP Vastu Test", "plot_width": 40, "plot_length": 60, "north_deviation": 0}
    full = eng.analyze_property(prop, birth_details=birth)
    assert "ascendant_sub_lord" in full["correlation_analysis"]
