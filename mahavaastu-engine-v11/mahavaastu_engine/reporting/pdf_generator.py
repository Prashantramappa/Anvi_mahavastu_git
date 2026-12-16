"""Dynamic Floor-by-Floor, Word-Wrapped, Visual MahaVastu PDF Report Generator.
Uses the user's actual uploaded floor plan images, protractor alignment, marked rooms,
plot dimensions, north deviation, floor schedule, and KP Astrology inputs.
"""
import base64
import io
import math
from typing import Dict, Any, List, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak

from ..visualization.zone_visualization import render_zone_chart_png
from ..visualization.kp_chart import render_kp_chart_png
from ..vastu.staircase_rules import evaluate_staircase
from ..remedies.remedy_engine import recommend_remedies

ZONES_16_SPEC = [
    ("N", 348.75), ("NNE", 11.25), ("NE", 33.75), ("ENE", 56.25),
    ("E", 78.75), ("ESE", 101.25), ("SE", 123.75), ("SSE", 146.25),
    ("S", 168.75), ("SSW", 191.25), ("SW", 213.75), ("WSW", 236.25),
    ("W", 258.75), ("WNW", 281.25), ("NW", 303.75), ("NNW", 326.25),
]

def _render_uploaded_plan_with_protractor(
    data_url: str,
    protractor_cfg: Dict[str, Any],
    floor_rooms: List[Dict[str, Any]],
    plot_width: float,
    plot_length: float,
    title: str,
) -> bytes:
    """Composite the user's uploaded floor plan image with their exact aligned 360° protractor & markers."""
    header, b64data = data_url.split(",", 1) if "," in data_url else ("", data_url)
    img_bytes = base64.b64decode(b64data)
    pil_img = PILImage.open(io.BytesIO(img_bytes)).convert("RGBA")

    fig, ax = plt.subplots(figsize=(7.6, 7.6), dpi=160)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    # Fit uploaded image inside 800x800 canvas preserving aspect ratio (matching CSS object-fit: contain)
    iw, ih = pil_img.size
    scale_fit = min(800.0 / iw, 800.0 / ih)
    dw, dh = iw * scale_fit, ih * scale_fit
    x0, y0 = (800.0 - dw) / 2.0, (800.0 - dh) / 2.0
    # Note: SVG Y goes 0 (top) -> 800 (bottom)
    ax.imshow(pil_img, extent=[x0, x0 + dw, y0 + dh, y0], zorder=1)

    cx = 400.0 + float(protractor_cfg.get("center_offset_x", 0.0))
    cy = 400.0 + float(protractor_cfg.get("center_offset_y", 0.0))
    p_scale = float(protractor_cfg.get("scale", 1.0))
    p_opac = float(protractor_cfg.get("opacity", 0.85))
    ndev = float(protractor_cfg.get("north_deviation", 0.0))

    r_outer = 315.0 * p_scale
    r_pada = 258.0 * p_scale
    r_zone = 195.0 * p_scale

    # Draw rings
    for r, col, lw in [(r_outer, "#0284c7", 1.6), (r_pada, "#64748b", 1.1), (r_zone, "#475569", 0.9)]:
        ax.add_patch(plt.Circle((cx, cy), r, fill=False, edgecolor=col, linewidth=lw, alpha=p_opac, zorder=5))

    # Crosshair
    ax.plot([cx - 18, cx + 18], [cy, cy], color="#f59e0b", linewidth=1.8, zorder=7)
    ax.plot([cx, cx], [cy - 18, cy + 18], color="#f59e0b", linewidth=1.8, zorder=7)
    ax.add_patch(plt.Circle((cx, cy), 5, facecolor="#f59e0b", edgecolor="#0f172a", linewidth=0.8, zorder=8))

    # Helper matching frontend: N 0° = Bottom (+Y), E 90° = Left (-X), S 180° = Top (-Y), W 270° = Right (+X)
    def dvec(deg):
        rad = math.radians((deg + ndev) % 360.0)
        return -math.sin(rad), math.cos(rad)

    # 16 Zones
    for zcode, start_deg in ZONES_16_SPEC:
        dx, dy = dvec(start_deg)
        ax.plot([cx, cx + r_pada * dx], [cy, cy + r_pada * dy], color="#475569", linewidth=0.7, linestyle="--", alpha=p_opac * 0.8, zorder=5)
        mdx, mdy = dvec(start_deg + 11.25)
        ax.text(cx + r_zone * 0.78 * mdx, cy + r_zone * 0.78 * mdy, zcode, fontsize=7.5, fontweight="bold", color="#0369a1", ha="center", va="center", alpha=p_opac, zorder=6)

    # Degree labels every 30° + N 0° / S 180°
    for d in range(0, 360, 30):
        dx, dy = dvec(d)
        lx, ly = cx + (r_outer + 20) * dx, cy + (r_outer + 20) * dy
        col = "#dc2626" if d == 0 else ("#0284c7" if d == 180 else "#334155")
        lbl = "N 0°" if d == 0 else ("S 180°" if d == 180 else f"{d}°")
        ax.text(lx, ly, lbl, fontsize=7.5 if d in (0, 180) else 6.5, fontweight="bold", color=col, ha="center", va="center", zorder=7)

    # Plot user's marked rooms for this floor
    for rm in floor_rooms:
        x_norm = (rm["anchor"]["x"] - plot_width / 2.0) / (plot_width / 2.0)
        y_norm = (rm["anchor"]["y"] - plot_length / 2.0) / (plot_length / 2.0)
        sx = cx - x_norm * (r_zone * 0.9)
        sy = cy + y_norm * (r_zone * 0.9)
        col = "#16a34a" if rm["status"] == "PASS" else ("#dc2626" if rm["status"] == "VIOLATION" else "#ca8a04")
        ax.add_patch(plt.Circle((sx, sy), 9, facecolor=col, edgecolor="#ffffff", linewidth=1.4, zorder=9))
        ax.text(sx, sy - 15, f"{rm['name']} ({rm['primary_zone']})", fontsize=7, fontweight="bold", color="#0f172a",
                ha="center", va="bottom", bbox=dict(boxstyle="round,pad=0.15", facecolor="#ffffff", edgecolor=col, alpha=0.9), zorder=10)

    ax.set_xlim(0, 800)
    ax.set_ylim(800, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10, fontweight="bold", color="#0f172a", pad=8)

    buf = io.BytesIO()
    fig.tight_layout(pad=0.3)
    fig.savefig(buf, format="png", dpi=160)
    plt.close(fig)
    return buf.getvalue()

def _render_polar_chakra_png(zones: List[Dict[str, Any]], title: str) -> bytes:
    fig = plt.figure(figsize=(4.4, 4.4), dpi=135)
    ax = fig.add_subplot(111, polar=True)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    angles = [math.radians((z["start_deg"] + 11.25) % 360) for z in zones]
    vals = [z["area_pct"] for z in zones]
    cols = ["#22c55e" if z["balance_status"] == "BALANCED" else ("#f59e0b" if z["balance_status"] == "EXTENDED" else "#ef4444") for z in zones]
    ax.bar(angles, vals, width=math.radians(22.5), color=cols, edgecolor="#0f172a", alpha=0.88)
    ax.set_xticks(angles)
    ax.set_xticklabels([z["zone"] for z in zones], fontsize=8, fontweight="bold")
    ax.set_title(title, pad=10, fontsize=9.5, fontweight="bold")
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()

def _wrapped_table(rows: List[List[str]], col_widths: List[float], header_bg: str = "#1e293b") -> Table:
    styles = getSampleStyleSheet()
    hdr_style = ParagraphStyle("TblHdr", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.6, leading=9.8, textColor=colors.white)
    cell_style = ParagraphStyle("TblCell", parent=styles["Normal"], fontName="Helvetica", fontSize=7.4, leading=9.8, textColor=colors.HexColor("#0f172a"))
    formatted = []
    for r_idx, row in enumerate(rows):
        st = hdr_style if r_idx == 0 else cell_style
        formatted.append([Paragraph(str(c).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), st) for c in row])
    t = Table(formatted, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.8),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
    ]))
    return t

def generate_canonical_pdf(
    canonical_result: Dict[str, Any],
    output_path: str,
    floor_schedule: Optional[List[Dict[str, Any]]] = None,
    uploaded_pages: Optional[List[Dict[str, Any]]] = None,
    protractor_config: Optional[Dict[str, Any]] = None,
) -> str:
    doc = SimpleDocTemplate(output_path, pagesize=A4, leftMargin=14*mm, rightMargin=14*mm, topMargin=16*mm, bottomMargin=14*mm)
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=13, textColor=colors.HexColor("#0f172a"), spaceAfter=5)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=10, textColor=colors.HexColor("#1e40af"), spaceBefore=5, spaceAfter=3)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=8.3, leading=11.5, spaceAfter=4)

    prop = canonical_result["property"]
    geom = canonical_result["geometry"]
    zones = canonical_result["zone_analysis"]
    all_rooms = canonical_result.get("room_analysis", [])
    kp = canonical_result.get("astrology_analysis") or {}
    corr = canonical_result.get("correlation_analysis") or {}
    centre = (geom["brahmasthan"]["x"], geom["brahmasthan"]["y"])
    ndev = prop.get("north_deviation", 0.0)
    pw = float(prop.get("plot_width") or 40.0)
    pl = float(prop.get("plot_length") or 60.0)
    p_cfg = protractor_config or {"center_offset_x": 0, "center_offset_y": 0, "scale": 1.0, "opacity": 0.85, "north_deviation": ndev}
    p_cfg["north_deviation"] = ndev

    def _hf(canvas, d):
        canvas.saveState()
        w, h = A4
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(colors.HexColor("#334155"))
        canvas.drawString(14*mm, h - 10*mm, f"MahaVastu Floor-by-Floor Report | {prop['name']}")
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(w - 14*mm, h - 10*mm, f"ID: {canonical_result['analysis_id']} | v{canonical_result['engine_version']}")
        canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
        canvas.line(14*mm, h - 11.5*mm, w - 14*mm, h - 11.5*mm)
        canvas.line(14*mm, 10.5*mm, w - 14*mm, 10.5*mm)
        canvas.drawString(14*mm, 7*mm, f"Deterministic Python Engine (DXF-Verified Protractor) | {canonical_result['calculated_at_utc']}")
        canvas.drawRightString(w - 14*mm, 7*mm, f"Page {d.page}")
        canvas.restoreState()

    story = []

    # --- PAGE 1: Executive Summary & Stilt + G+3 Floor Schedule ---
    story.append(Paragraph(f"MahaVastu Evaluation Report — {prop['name']}", h1))
    story.append(Paragraph(f"<b>Owner:</b> {prop.get('owner') or 'N/A'} | <b>Location:</b> {prop.get('location') or 'N/A'}", body))
    pass_c = sum(1 for r in all_rooms if r["status"] == "PASS")
    caut_c = sum(1 for r in all_rooms if r["status"] == "CAUTION")
    viol_c = sum(1 for r in all_rooms if r["status"] == "VIOLATION")
    story.append(_wrapped_table([
        ["Parameter", "Calculated Value (From Your Inputs)", "Audit / Notes"],
        ["Plot Dimensions", f"{pw} x {pl} {prop.get('unit', 'feet')}", f"Area: {geom['area']} sq.{prop.get('unit', 'ft')}"],
        ["Facing & North Tilt", f"{prop.get('facing')} | North Deviation: {ndev}°", "Clockwise from True North = 0°"],
        ["Brahmasthan (Area Centroid)", f"({centre[0]}, {centre[1]})", f"Diagonal Inter: {geom['brahmasthan'].get('diagonal_intersection')}"],
        ["Marked Rooms / Objects", f"{len(all_rooms)} total ({pass_c} PASS, {caut_c} CAUTION, {viol_c} VIOLATION)", f"Uploaded Floor Pages: {len(uploaded_pages or [])}"],
    ], [46*mm, 64*mm, 72*mm]))

    story.append(Spacer(1, 8))
    story.append(Paragraph("Building Configuration (Restricted to Stilt + G+3)", h2))
    sched = floor_schedule or [
        {"floor": "Stilt Floor",  "houses": 0, "description": "Parking + Lift + Stairs"},
        {"floor": "First Floor",  "houses": 2, "description": "Independent houses (Stilt + G+3)"},
        {"floor": "Second Floor", "houses": 2, "description": "Independent houses (Stilt + G+3)"},
        {"floor": "Third Floor",  "houses": 1, "description": "Independent houses (Stilt + G+3)"},
        {"floor": "Fourth Floor", "houses": 1, "description": "Independent houses (Stilt + G+3)"},
    ]
    story.append(_wrapped_table(
        [["Floor Level", "Houses", "Configuration & Notes"]] + [[fl["floor"], str(fl["houses"]), fl["description"]] for fl in sched[:5]],
        [36*mm, 20*mm, 126*mm]
    ))
    story.append(PageBreak())

    # --- FLOOR-BY-FLOOR SECTIONS FROM USER'S ACTUAL UPLOADED PLANS ---
    pages_to_render = uploaded_pages if (uploaded_pages and len(uploaded_pages) > 0) else [{"label": "Uploaded Floor Plan", "data_url": None}]

    for idx, page_item in enumerate(pages_to_render[:5], start=1):
        flabel = page_item.get("label") or f"Floor {idx}"
        # Filter rooms marked on this floor (or show all if single page / untagged)
        fl_rooms = [r for r in all_rooms if r.get("floor") == flabel]
        if not fl_rooms and len(pages_to_render) == 1:
            fl_rooms = all_rooms

        # Sub-page A: Actual Uploaded Floor Plan + Aligned Protractor + Markers
        if page_item.get("data_url"):
            story.append(Paragraph(f"{flabel} — Aligned 360° Protractor & Marked Objects", h1))
            comp_png = _render_uploaded_plan_with_protractor(page_item["data_url"], p_cfg, fl_rooms, pw, pl, f"{flabel} (North Tilt: {ndev}°)")
            story.append(Image(io.BytesIO(comp_png), width=172*mm, height=172*mm))
            story.append(Paragraph(f"Protractor Center Offset: ({p_cfg.get('center_offset_x',0)} px, {p_cfg.get('center_offset_y',0)} px) | Scale: {round(float(p_cfg.get('scale',1))*100)}% | North Tilt: {ndev}°.", body))
            story.append(PageBreak())

        # Sub-page B: 16-Zone Chakra & Strength Distribution for this floor
        story.append(Paragraph(f"{flabel} — 16-Zone MahaVastu Chakra & Strength Distribution", h1))
        story.append(Image(io.BytesIO(_render_polar_chakra_png(zones, f"{flabel} — 16-Zone Chakra (%)")), width=104*mm, height=104*mm))
        story.append(Spacer(1, 4))
        story.append(Image(io.BytesIO(render_zone_chart_png(canonical_result)), width=176*mm, height=74*mm))
        story.append(Paragraph(f"Calculated dynamically for {pw} x {pl} {prop.get('unit','feet')} plot with {ndev}° North deviation.", body))
        story.append(PageBreak())

        # Sub-page C: Problem Analysis, Staircase Vastu & Floor-Specific Fixes
        story.append(Paragraph(f"{flabel} — Problem Analysis, Staircase Vastu & Fixes", h1))
        if fl_rooms:
            r_rows = [["Object / Room", "Type", "Zone", "Pada (Devta)", "Status", "Finding & Explanation"]]
            for rm in fl_rooms:
                r_rows.append([rm["name"], rm["room_type"], rm["primary_zone"], f"{rm['pada']['code']} ({rm['pada']['devta']})", rm["status"], rm["explanation"]])
            story.append(_wrapped_table(r_rows, [32*mm, 18*mm, 14*mm, 30*mm, 18*mm, 70*mm]))
        else:
            story.append(Paragraph(f"No objects were marked on {flabel}. Lock the protractor in the UI, click on this floor plan to mark Entrances, Kitchen Stove, WC Seats, Pooja, and Staircase, then re-run analysis.", body))

        story.append(Spacer(1, 6))
        story.append(Paragraph(f"{flabel} — Staircase Vastu Analysis & Zone-Wise Remedies", h2))
        st_zones = [rm["primary_zone"] for rm in fl_rooms if rm["room_type"] == "staircase"]
        if st_zones:
            st_rows = [["Zone", "Status", "Vastu Effect", "Recommended MahaVastu Fix"]]
            for zc in st_zones:
                ev = evaluate_staircase(zc)
                st_rows.append([ev["zone"], ev["status"], ev["effect"], ev["recommended_fix"]])
            story.append(_wrapped_table(st_rows, [14*mm, 20*mm, 54*mm, 94*mm]))
        else:
            story.append(Paragraph("No staircase marked on this floor. Mark the staircase location on the plan to get its exact zone-wise MahaVastu fix.", body))

        story.append(Spacer(1, 6))
        story.append(Paragraph(f"{flabel} — Floor-Specific Fixes & Corrections", h2))
        fl_remedies = recommend_remedies(fl_rooms)
        if fl_remedies:
            rem_rows = [["ID", "Room", "Zone", "Type", "Actionable Fix"]]
            for r in fl_remedies:
                rem_rows.append([r["remedy_id"], r["room_name"], r["original_zone"], r["remedy_type"], f"{r['title']}: {r['description']}"])
            story.append(_wrapped_table(rem_rows, [22*mm, 28*mm, 14*mm, 24*mm, 94*mm]))
        else:
            story.append(Paragraph("No Vastu violations flagged for the marked objects on this floor.", body))

        if idx < len(pages_to_render[:5]) or (kp and kp.get("planets")):
            story.append(PageBreak())

    # --- FINAL PAGE: KP ASTROLOGY CHART & IMPACT (ONLY IF USER ENTERED DOB/TIME/LAT/LON) ---
    if kp and kp.get("planets"):
        story.append(Paragraph(f"KP Astrology Impact on Vastu & Action Plan — {kp.get('native', 'Native')}", h1))
        story.append(Image(io.BytesIO(render_kp_chart_png(kp)), width=92*mm, height=92*mm))
        story.append(Spacer(1, 5))
        kp_rows = [["Planet", "Longitude", "Sign (Lord)", "Nakshatra (Star Lord)", "KP Sub-Lord"]]
        for pname, pinfo in kp["planets"].items():
            kp_rows.append([pname, f"{pinfo['longitude_deg']}°", f"{pinfo['sign']} ({pinfo['sign_lord']})", f"{pinfo['nakshatra']} ({pinfo['star_lord']})", pinfo["sub_lord"]])
        story.append(_wrapped_table(kp_rows, [22*mm, 24*mm, 42*mm, 62*mm, 32*mm]))

        if corr and corr.get("findings"):
            story.append(Spacer(1, 6))
            story.append(Paragraph("How KP Astrology Impacts Your Vastu & What You Should Do", h2))
            c_rows = [["KP Planet", "Vastu Zone", "Zone Status", "Impact & Actionable Vastu Remedy"]]
            for f in corr["findings"]:
                c_rows.append([f["planet"], f["zone"], f"{f['vastu_balance']} ({f['vastu_classification']})", f"{f['impact']} Action: {f['what_to_do']}"])
            story.append(_wrapped_table(c_rows, [22*mm, 18*mm, 34*mm, 108*mm]))

    doc.build(story, onFirstPage=_hf, onLaterPages=_hf)
    return output_path
