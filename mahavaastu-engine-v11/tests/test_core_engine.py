import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pypdf import PdfReader
from backend.app.geometry.polygon import build_provisional_quad_from_sides, analyze_polygon
from backend.app.orientation.bearing import calculate_bearing_deg
from backend.app.vastu.zones_16 import get_zone_16, analyze_16_zones
from backend.app.vastu.padas_32 import get_pada_32
from backend.app.vastu.rules import MahaVastuRules
from backend.app.architecture.evaluator import get_bengaluru_sample_project, evaluate_object
from backend.app.corrections.engine import suggest_corrections
from backend.app.reports.generate_report import ReportGenerator

def test_geometry_and_centres():
    q = build_provisional_quad_from_sides("39'-4\"", "39'-5\"", "59'-11\"", "59'-3\"")
    assert q["status"] == "PROVISIONAL"
    res = analyze_polygon(q["points_mm"])
    assert res["validation"]["valid"] is True
    assert 2300 < res["metrics"]["area_sqft"] < 2400
    assert res["centres"]["all_centres_mm"]["diagonal_intersection"] is not None

def test_bearing_zones_and_padas_wraparound():
    assert calculate_bearing_deg((0, 0), (0, 100)) == 0.0
    assert calculate_bearing_deg((0, 0), (100, 0)) == 90.0
    assert get_zone_16(355.0)["code"] == "N"
    assert get_zone_16(5.0)["code"] == "N"
    assert get_pada_32(5.0)["code"] == "N5"
    assert get_pada_32(355.0)["code"] == "N4"

def test_exact_35_page_report(tmp_path):
    proj = get_bengaluru_sample_project()
    pts = [tuple(p) for p in proj["plot_points_mm"]]
    geom = analyze_polygon(pts)
    centre = geom["centres"]["active_centre_mm"]
    vastu = MahaVastuRules().full_plot_analysis(pts, centre, 0.0)
    objs = [evaluate_object(o, centre, 0.0, proj["client_vastu_preferences"]) for o in proj["objects"]]
    bundle = {"geometry": geom, "orientation": {"north_reference": {"effective_north_deg": 0.0, "confidence": "PROVISIONAL"}}, "vastu": vastu, "objects": objs, "corrections": suggest_corrections(objs, centre), "ruleset": MahaVastuRules().ruleset}
    pdf_out = tmp_path / "test_35page.pdf"
    ReportGenerator(str(pdf_out), proj, bundle).create_pdf()
    reader = PdfReader(str(pdf_out))
    assert len(reader.pages) == 35
