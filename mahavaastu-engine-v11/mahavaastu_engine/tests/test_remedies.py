import copy
from mahavaastu_engine.core.engine import MahaVastuEngine

def test_immutable_state_a_and_non_structural_remedy():
    eng = MahaVastuEngine()
    prop = {
        "name": "Remedy Test", "plot_width": 40, "plot_length": 60, "north_deviation": 0,
        "rooms": [{"id": "wc1", "name": "NE WC", "room_type": "wc_seat", "anchor": (35, 45)}]
    }
    orig = eng.analyze_property(prop)
    orig_snapshot = copy.deepcopy(orig["room_analysis"])
    non_struct = [r for r in orig["remedies"] if not r["changes_geometry"]]
    assert len(non_struct) >= 1
    proposed = eng.generate_proposed_state(orig, non_struct, prop["rooms"])
    # State A untouched
    assert orig["room_analysis"] == orig_snapshot
    # Non-structural remedy does NOT falsely change mathematical zone/status
    assert proposed["state_c_room_analysis"][0]["primary_zone"] == orig["room_analysis"][0]["primary_zone"]
    assert proposed["state_c_room_analysis"][0]["non_structural_remedy_applied"] is True
