"""MahaVastu Planner — FastAPI Backend Application."""
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .geometry.validation import validate_polygon
from .geometry.polygon import analyze_polygon, build_provisional_quad_from_sides
from .geometry.centroid import calculate_all_centres
from .orientation.orientation import OrientationModule
from .orientation.bearing import calculate_bearing_deg
from .vastu.ruleset_loader import load_ruleset
from .vastu.zones_16 import analyze_16_zones, get_zone_16
from .vastu.padas_32 import analyze_entrance_pada, get_pada_32
from .vastu.zones_17 import analyze_17_zones
from .vastu.energy_fields_45 import analyze_45_energy_fields
from .vastu.elements import analyze_five_elements
from .vastu.auo import analyze_auo_list
from .vastu.disha_bal import analyze_disha_bal
from .vastu.rules import MahaVastuRules
from .architecture.evaluator import evaluate_object, validate_building_verticals, get_bengaluru_sample_project
from .corrections.engine import suggest_corrections
from .exports.cad_export import export_svg, export_dxf
from .reports.generate_report import ReportGenerator

app = FastAPI(title="MahaVastu Planner API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory project store preloaded with the Bengaluru West sample project
PROJECTS: Dict[str, Dict[str, Any]] = {}
_sample = get_bengaluru_sample_project()
PROJECTS[_sample["id"]] = _sample

# ---- Pydantic Schemas ----
class PolygonRequest(BaseModel):
    points_mm: List[Tuple[float, float]]

class QuadSidesRequest(BaseModel):
    north: str = "39'-4\""
    south: str = "39'-5\""
    east: str = "59'-11\""
    west: str = "59'-3\""

class CentreRequest(BaseModel):
    plot_points_mm: List[Tuple[float, float]]
    building_points_mm: Optional[List[Tuple[float, float]]] = None
    floor_points_mm: Optional[List[Tuple[float, float]]] = None
    unit_points_mm: Optional[List[Tuple[float, float]]] = None
    selected_method: str = "plot_area_centroid"

class OrientationRequest(BaseModel):
    true_north_angle: float = 0.0
    site_tilt: float = 0.0
    source: str = "unverified_provisional"
    frontage_edge: Optional[Tuple[Tuple[float, float], Tuple[float, float]]] = None
    centre_mm: Optional[Tuple[float, float]] = None

class ZoneAnalysisRequest(BaseModel):
    plot_points_mm: List[Tuple[float, float]]
    centre_mm: Tuple[float, float]
    north_offset_deg: float = 0.0

class CursorQueryRequest(BaseModel):
    centre_mm: Tuple[float, float]
    cursor_mm: Tuple[float, float]
    north_offset_deg: float = 0.0

class EntranceRequest(BaseModel):
    centre_mm: Tuple[float, float]
    opening_start_mm: Tuple[float, float]
    opening_end_mm: Tuple[float, float]
    north_offset_deg: float = 0.0
    custom_allowed_range: Optional[Tuple[float, float]] = None

class ObjectsEvalRequest(BaseModel):
    centre_mm: Tuple[float, float]
    north_offset_deg: float = 0.0
    objects: List[Dict[str, Any]]
    client_vastu_preferences: Optional[Dict[str, Any]] = None

class ProjectPayload(BaseModel):
    id: str = Field(..., min_length=1)
    name: str
    owner: str = ""
    location: str = ""
    geometry_status: str = "PROVISIONAL"
    boundary_dimensions: Dict[str, Any] = {}
    plot_points_mm: List[Tuple[float, float]]
    orientation: Dict[str, Any] = {"true_north_azimuth_deg": 0.0, "site_tilt_deg": 0.0, "source": "unverified_provisional"}
    client_vastu_preferences: Dict[str, Any] = {}
    floors: List[Dict[str, Any]] = []
    objects: List[Dict[str, Any]] = []
    optional_modules: Dict[str, Any] = {"astro_vastu_requested": False, "numerology_requested": False}

def _run_full_bundle(proj: Dict[str, Any]) -> Dict[str, Any]:
    pts = [tuple(p) for p in proj["plot_points_mm"]]
    geom = analyze_polygon(pts)
    centre = geom["centres"]["active_centre_mm"]
    orient_cfg = proj.get("orientation", {})
    om = OrientationModule(orient_cfg.get("true_north_azimuth_deg", 0.0), orient_cfg.get("site_tilt_deg", 0.0), orient_cfg.get("source", "unverified_provisional"))
    north_off = orient_cfg.get("true_north_azimuth_deg", 0.0) + orient_cfg.get("site_tilt_deg", 0.0)
    orient = om.analyze((pts[2], pts[3]) if len(pts) >= 4 else None, centre)
    vastu = MahaVastuRules().full_plot_analysis(pts, centre, north_off)
    eval_objs = [evaluate_object(o, centre, north_off, proj.get("client_vastu_preferences")) for o in proj.get("objects", [])]
    corrs = suggest_corrections(eval_objs, centre, north_off)
    building = validate_building_verticals(proj.get("floors", []))
    return {
        "geometry": geom,
        "orientation": orient,
        "vastu": vastu,
        "objects": eval_objs,
        "corrections": corrs,
        "building": building,
        "ruleset": load_ruleset(),
    }

# ---- API v1 Routes ----
@app.get("/api/v1/health")
def health():
    return {"status": "ok", "engine": "MahaVastu Python Calculation Engine", "version": "1.0.0"}

@app.get("/api/v1/rulesets")
def get_rulesets():
    return load_ruleset()

@app.get("/api/v1/projects")
def list_projects():
    return list(PROJECTS.values())

@app.post("/api/v1/projects")
def create_project(payload: ProjectPayload):
    PROJECTS[payload.id] = payload.model_dump()
    return PROJECTS[payload.id]

@app.get("/api/v1/projects/{project_id}")
def get_project(project_id: str):
    if project_id not in PROJECTS:
        raise HTTPException(status_code=404, detail="Project not found")
    return PROJECTS[project_id]

@app.put("/api/v1/projects/{project_id}")
def update_project(project_id: str, payload: ProjectPayload):
    PROJECTS[project_id] = payload.model_dump()
    return PROJECTS[project_id]

@app.post("/api/v1/geometry/validate")
def api_validate_geometry(req: PolygonRequest):
    return validate_polygon(req.points_mm)

@app.post("/api/v1/geometry/provisional-quad")
def api_provisional_quad(req: QuadSidesRequest):
    return build_provisional_quad_from_sides(req.north, req.south, req.east, req.west)

@app.post("/api/v1/geometry/analyze")
def api_analyze_geometry(req: PolygonRequest):
    return analyze_polygon(req.points_mm)

@app.post("/api/v1/centres/calculate")
def api_centres(req: CentreRequest):
    return calculate_all_centres(req.plot_points_mm, req.building_points_mm, req.floor_points_mm, req.unit_points_mm, selected_method=req.selected_method)

@app.post("/api/v1/orientation/analyze")
def api_orientation(req: OrientationRequest):
    return OrientationModule(req.true_north_angle, req.site_tilt, req.source).analyze(req.frontage_edge, req.centre_mm)

@app.post("/api/v1/cursor/inspect")
def api_cursor(req: CursorQueryRequest):
    b = calculate_bearing_deg(req.centre_mm, req.cursor_mm, req.north_offset_deg)
    z = get_zone_16(b)
    p = get_pada_32(b)
    dx = req.cursor_mm[0] - req.centre_mm[0]
    dy = req.cursor_mm[1] - req.centre_mm[1]
    return {"bearing_deg": b, "zone": z["code"], "element": z["element"], "pada": p["code"], "devta": p["devta"], "distance_mm": round((dx*dx + dy*dy) ** 0.5, 1)}

@app.post("/api/v1/zones/16/analyze")
def api_zones_16(req: ZoneAnalysisRequest):
    return analyze_16_zones(req.plot_points_mm, req.centre_mm, req.north_offset_deg)

@app.post("/api/v1/padas/32/analyze")
def api_padas_32(req: EntranceRequest):
    return analyze_entrance_pada(req.centre_mm, req.opening_start_mm, req.opening_end_mm, req.north_offset_deg, req.custom_allowed_range)

@app.post("/api/v1/zones/17/analyze")
def api_zones_17(req: ZoneAnalysisRequest):
    return analyze_17_zones(req.plot_points_mm, req.centre_mm, req.north_offset_deg)

@app.post("/api/v1/energy-fields/45/analyze")
def api_energy_45():
    return analyze_45_energy_fields()

@app.post("/api/v1/elements/analyze")
def api_elements(req: ZoneAnalysisRequest):
    z16 = analyze_16_zones(req.plot_points_mm, req.centre_mm, req.north_offset_deg)
    return analyze_five_elements(z16["zones"])

@app.post("/api/v1/auo/analyze")
def api_auo(items: List[Dict[str, Any]]):
    return analyze_auo_list(items)

@app.post("/api/v1/disha-bal/analyze")
def api_disha_bal(req: ZoneAnalysisRequest):
    z16 = analyze_16_zones(req.plot_points_mm, req.centre_mm, req.north_offset_deg)
    return analyze_disha_bal(z16["zones"])

@app.post("/api/v1/objects/evaluate")
def api_eval_objects(req: ObjectsEvalRequest):
    return [evaluate_object(o, req.centre_mm, req.north_offset_deg, req.client_vastu_preferences) for o in req.objects]

@app.post("/api/v1/corrections/suggest")
def api_corrections(req: ObjectsEvalRequest):
    ev = [evaluate_object(o, req.centre_mm, req.north_offset_deg, req.client_vastu_preferences) for o in req.objects]
    return suggest_corrections(ev, req.centre_mm, req.north_offset_deg)

@app.post("/api/v1/building/analyze")
def api_building(payload: ProjectPayload):
    return _run_full_bundle(payload.model_dump())

@app.post("/api/v1/reports/generate")
def api_generate_report_v1(payload: ProjectPayload):
    proj = payload.model_dump()
    bundle = _run_full_bundle(proj)
    out_dir = Path("generated-private-reports")
    out_dir.mkdir(exist_ok=True)
    pdf_path = out_dir / f"{proj['id']}_35page_report.pdf"
    ReportGenerator(str(pdf_path), proj, bundle).create_pdf()
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=pdf_path.name)

@app.get("/api/generate-report")
def api_generate_report_compat():
    """Backwards-compatible route that generates and downloads the 35-page PDF for the default sample project."""
    proj = PROJECTS[_sample["id"]]
    bundle = _run_full_bundle(proj)
    out_dir = Path("generated-private-reports")
    out_dir.mkdir(exist_ok=True)
    pdf_path = out_dir / "mahavaastu_35page_report.pdf"
    ReportGenerator(str(pdf_path), proj, bundle).create_pdf()
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=pdf_path.name)

@app.post("/api/v1/exports/svg")
def api_export_svg(payload: ProjectPayload):
    proj = payload.model_dump()
    bundle = _run_full_bundle(proj)
    svg = export_svg([tuple(p) for p in proj["plot_points_mm"]], bundle["geometry"]["centres"]["active_centre_mm"], bundle["objects"], proj["orientation"].get("true_north_azimuth_deg", 0.0))
    return Response(content=svg, media_type="image/svg+xml")

@app.post("/api/v1/exports/dxf")
def api_export_dxf(payload: ProjectPayload):
    proj = payload.model_dump()
    bundle = _run_full_bundle(proj)
    dxf = export_dxf([tuple(p) for p in proj["plot_points_mm"]], bundle["geometry"]["centres"]["active_centre_mm"], proj["orientation"].get("true_north_azimuth_deg", 0.0))
    return Response(content=dxf, media_type="application/dxf")

# =========================================================
# MAHAVASTU COMPUTATIONAL ENGINE API (Single Source of Truth)
# =========================================================
from mahavaastu_engine.core.engine import MahaVastuEngine
from mahavaastu_engine.core.models import PropertyInput, BirthDetails
from mahavaastu_engine.reporting.pdf_generator import generate_canonical_pdf

ENGINE = MahaVastuEngine()
ANALYSIS_STORE: Dict[str, Dict[str, Any]] = {}

class ProposedStateRequest(BaseModel):
    property_input: PropertyInput
    selected_remedies: List[Dict[str, Any]]

class CorrelateRequest(BaseModel):
    property_input: PropertyInput
    birth_details: BirthDetails

@app.post("/api/v1/property/analyze")
def engine_analyze_property(payload: PropertyInput):
    res = ENGINE.analyze_property(payload.model_dump())
    ANALYSIS_STORE[res["analysis_id"]] = res
    return res

@app.post("/api/v1/property/directions")
def engine_directions(payload: PropertyInput):
    return ENGINE.calculate_directions(payload.model_dump())

@app.post("/api/v1/property/padas")
def engine_padas(payload: PropertyInput):
    return ENGINE.calculate_padas(payload.model_dump())

@app.post("/api/v1/property/rooms")
def engine_rooms(payload: PropertyInput):
    return ENGINE.evaluate_rooms(payload.model_dump())

@app.post("/api/v1/property/remedies")
def engine_remedies(payload: PropertyInput):
    ev = ENGINE.analyze_property(payload.model_dump())
    return ENGINE.recommend_remedies(ev)

@app.post("/api/v1/property/proposed-state")
def engine_proposed_state(req: ProposedStateRequest):
    pdict = req.property_input.model_dump()
    ev = ENGINE.analyze_property(pdict, selected_remedies=req.selected_remedies)
    ANALYSIS_STORE[ev["analysis_id"]] = ev
    return ev

@app.post("/api/v1/astrology/calculate")
def engine_astrology(birth: BirthDetails):
    return ENGINE.analyze_astrology(birth.model_dump())

@app.post("/api/v1/astrology/correlate")
def engine_correlate(req: CorrelateRequest):
    ev = ENGINE.analyze_property(req.property_input.model_dump(), birth_details=req.birth_details.model_dump())
    ANALYSIS_STORE[ev["analysis_id"]] = ev
    return {"analysis_id": ev["analysis_id"], "astrology_analysis": ev["astrology_analysis"], "correlation_analysis": ev["correlation_analysis"]}

@app.get("/api/v1/analysis/{analysis_id}")
def engine_get_analysis(analysis_id: str):
    if analysis_id not in ANALYSIS_STORE:
        raise HTTPException(status_code=404, detail="Analysis ID not found")
    return ANALYSIS_STORE[analysis_id]

@app.get("/api/v1/analysis/{analysis_id}/visualization")
def engine_get_visualization(analysis_id: str):
    if analysis_id not in ANALYSIS_STORE:
        raise HTTPException(status_code=404, detail="Analysis ID not found")
    return ANALYSIS_STORE[analysis_id]["visualizations"]

@app.get("/api/v1/analysis/{analysis_id}/report")
def engine_get_report(analysis_id: str):
    if analysis_id not in ANALYSIS_STORE:
        raise HTTPException(status_code=404, detail="Analysis ID not found")
    out_dir = Path("generated-private-reports")
    out_dir.mkdir(exist_ok=True)
    pdf_path = out_dir / f"{analysis_id}_canonical_report.pdf"
    generate_canonical_pdf(ANALYSIS_STORE[analysis_id], str(pdf_path))
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=pdf_path.name)


# =========================================================
# V2 ENHANCEMENTS: MULTI-PAGE FLOORPLAN UPLOAD, KP CHART SVG,
# STAIRCASE VASTU FIXES & COMPACT VISUAL PDF REPORT
# =========================================================
import base64
import io
from fastapi import UploadFile, File
from mahavaastu_engine.vastu.staircase_rules import evaluate_staircase, STAIRCASE_ZONE_RULES
from mahavaastu_engine.visualization.kp_chart import render_kp_chart_svg

class CompactReportRequest(BaseModel):
    property_input: PropertyInput
    birth_details: Optional[BirthDetails] = None
    floor_schedule: Optional[List[Dict[str, Any]]] = None
    uploaded_pages: Optional[List[Dict[str, Any]]] = None
    protractor_config: Optional[Dict[str, Any]] = None

@app.post("/api/v1/floorplans/upload")
async def upload_floorplans(files: List[UploadFile] = File(...)):
    """Accept single or multiple PNG/JPEG images or multi-page PDFs (up to 5 floors: Stilt + G+3)."""
    pages_out = []
    for f in files:
        data = await f.read()
        fname = (f.filename or "").lower()
        if fname.endswith(".pdf") or f.content_type == "application/pdf":
            try:
                import pypdfium2 as pdfium
                pdf = pdfium.PdfDocument(data)
                for idx in range(min(len(pdf), 5)):
                    bmp = pdf[idx].render(scale=1.6)
                    pil_img = bmp.to_pil()
                    buf = io.BytesIO()
                    pil_img.save(buf, format="PNG")
                    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                    pages_out.append({"label": f"{f.filename} — Page {idx + 1}", "data_url": f"data:image/png;base64,{b64}"})
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"PDF render failed: {e}")
        else:
            mime = f.content_type or ("image/jpeg" if fname.endswith((".jpg", ".jpeg")) else "image/png")
            b64 = base64.b64encode(data).decode("ascii")
            pages_out.append({"label": f.filename or "Floor Plan", "data_url": f"data:{mime};base64,{b64}"})
    if len(pages_out) > 5:
        pages_out = pages_out[:5]  # Restrict to Stilt + G+3 (max 5 levels)
    return {"page_count": len(pages_out), "pages": pages_out}

@app.get("/api/v1/staircase/{zone_code}")
def api_staircase_fix(zone_code: str, clockwise: bool = True, internal: bool = True):
    return evaluate_staircase(zone_code.upper(), clockwise_ascent=clockwise, internal=internal)

@app.get("/api/v1/staircase-all")
def api_staircase_all():
    return STAIRCASE_ZONE_RULES

@app.post("/api/v1/astrology/chart-svg")
def api_kp_chart_svg(birth: BirthDetails):
    kp = ENGINE.analyze_astrology(birth.model_dump())
    return {"kp_data": kp, "chart_svg": render_kp_chart_svg(kp)}

@app.post("/api/v1/reports/compact")
def api_compact_report(req: CompactReportRequest):
    b_dict = req.birth_details.model_dump() if req.birth_details else None
    ev = ENGINE.analyze_property(req.property_input.model_dump(), birth_details=b_dict)
    ANALYSIS_STORE[ev["analysis_id"]] = ev
    out_dir = Path("generated-private-reports")
    out_dir.mkdir(exist_ok=True)
    pdf_path = out_dir / f"{ev['analysis_id']}_compact_report.pdf"
    generate_canonical_pdf(ev, str(pdf_path), floor_schedule=req.floor_schedule, uploaded_pages=req.uploaded_pages, protractor_config=req.protractor_config)
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=pdf_path.name)


# =========================================================
# V3: TRACED 2D CAD FLOOR PLAN DOWNLOADS (PNG & JPEG)
# =========================================================
from mahavaastu_engine.visualization.cad_floorplan import render_traced_floorplan

@app.get("/api/v1/cad/{floor_key}.{fmt}")
def api_download_cad(floor_key: str, fmt: str = "png", protractor: bool = True):
    if floor_key not in ("stilt", "rental_2bhk", "owner_3bhk"):
        raise HTTPException(status_code=400, detail="floor_key must be stilt, rental_2bhk, or owner_3bhk")
    data = render_traced_floorplan(floor_key, fmt=fmt, show_protractor=protractor)
    mime = "image/jpeg" if fmt.lower() in ("jpg", "jpeg") else "image/png"
    return Response(content=data, media_type=mime, headers={"Content-Disposition": f"inline; filename={floor_key}_plan.{fmt}"})


# Serve Static Frontend at "/"
FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
