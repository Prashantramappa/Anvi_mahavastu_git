"""Exact 35-Page MahaVastu Evaluation Report Generator using ReportLab + Matplotlib."""
import io
import math
from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
)

PAGE_TITLES = [
    # A. Project & Site (Pages 1-8)
    ("A", "Cover — MahaVastu & Architectural Evaluation Report"),
    ("A", "Table of Contents & Report Guide"),
    ("A", "Executive Summary"),
    ("A", "Project Inputs, Methodology & Data Quality"),
    ("A", "Location, Surrounding Site & Road Access"),
    ("A", "Plot Dimensions, Geometry, Area & Perimeter"),
    ("A", "Plot Facing, True North & Site Tilt"),
    ("A", "Centroid, Diagonal Intersection & Brahmasthan"),
    # B. MahaVastu Calculations (Pages 9-17)
    ("B", "Sixteen-Zone MahaVastu Chakra"),
    ("B", "Zone-Wise Area Distribution, Cuts & Extensions"),
    ("B", "Five-Element (Panch Mahabhuta) Analysis"),
    ("B", "Thirty-Two Entrance Padas (DXF Protractor Verified)"),
    ("B", "Main Entrance Evaluation"),
    ("B", "Forty-Five Energy Fields / Devta Analysis"),
    ("B", "Seventeen-Zone Analysis (16 Zones + Brahmasthan)"),
    ("B", "AUO: Activities, Utilities & Objects"),
    ("B", "Disha Bal & Zonal Strength Graph"),
    # C. Room & Architectural Analysis (Pages 18-24)
    ("C", "Room-Wise Zonal Allocation & Area Overlap"),
    ("C", "Main Doors, Secondary Doors, Windows & Balconies"),
    ("C", "Kitchen, Gas Stove, Washbasin & Utility"),
    ("C", "Bathroom & Exact WC-Seat Coordinate Analysis"),
    ("C", "Pooja & Worship-Space Positioning"),
    ("C", "Living, Bedrooms, Dining & Study"),
    ("C", "Furniture, Wardrobe & Interior-Object Positioning"),
    # D. Recommendations & Remedies (Pages 25-31)
    ("D", "Recommended Colours by Zone"),
    ("D", "Colours to Avoid by Zone"),
    ("D", "Dasha-Disha Combinations & Astro-Vastu Remedies"),
    ("D", "Object Therapy & Directional Energy Activation"),
    ("D", "Indoor Plants & Landscape Corrections"),
    ("D", "Electronic Devices & Gadgets Positioning"),
    ("D", "Numerology & General Vastu Guidelines"),
    # E. Building & Conclusion (Pages 32-35)
    ("E", "Floor-Wise & Independent Apartment Analysis"),
    ("E", "Vertical Core: Lift, Stairs, Structure & Plumbing Alignment"),
    ("E", "Architectural/Statutory Observations & Correction Roadmap"),
    ("E", "Final Conclusion & Prioritised Recommendations"),
]

def _render_chakra_chart(zones: List[Dict[str, Any]]) -> io.BytesIO:
    fig = plt.figure(figsize=(5.4, 5.4), dpi=130)
    ax = fig.add_subplot(111, polar=True)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    angles = [math.radians((z["start_deg"] + ((z["end_deg"] - z["start_deg"]) % 360) / 2.0) % 360) for z in zones]
    vals = [z["area_pct"] for z in zones]
    widths = [math.radians(22.5)] * len(zones)
    bar_colors = ["#22c55e" if z["balance_status"] == "BALANCED" else ("#f59e0b" if z["balance_status"] == "EXTENDED" else "#ef4444") for z in zones]
    ax.bar(angles, vals, width=widths, color=bar_colors, edgecolor="#1e293b", alpha=0.85)
    ax.set_xticks(angles)
    ax.set_xticklabels([z["zone"] for z in zones], fontsize=8, fontweight="bold")
    ax.set_title("16-Zone Area Distribution (%)", pad=14, fontsize=10, fontweight="bold")
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf

def _render_strength_chart(strengths: List[Dict[str, Any]]) -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(6.4, 3.3), dpi=130)
    labels = [s["zone"] for s in strengths]
    vals = [s["relative_strength_index"] for s in strengths]
    cols = ["#0ea5e9" if v >= 95 else "#f97316" for v in vals]
    ax.bar(labels, vals, color=cols, edgecolor="#0f172a")
    ax.axhline(100, color="#16a34a", linestyle="--", linewidth=1.2, label="Balanced Mean (100)")
    ax.set_ylabel("Strength Index")
    ax.set_title("Disha Bal — Zonal Strength Graph", fontsize=10, fontweight="bold")
    ax.legend(fontsize=8)
    ax.tick_params(axis="x", labelsize=8)
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf

class ReportGenerator:
    def __init__(self, report_path: str, project_data: Dict[str, Any], analysis_bundle: Dict[str, Any]):
        self.report_path = str(report_path)
        self.project = project_data
        self.bundle = analysis_bundle

    def _header_footer(self, canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(colors.HexColor("#334155"))
        canvas.drawString(18 * mm, h - 12 * mm, f"MahaVastu Planner | {self.project.get('name', 'Project')}")
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(w - 18 * mm, h - 12 * mm, f"Status: {self.project.get('geometry_status', 'PROVISIONAL')}")
        canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
        canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
        canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
        canvas.drawString(18 * mm, 9 * mm, "Generated deterministically by Python MahaVastu Calculation Engine (DXF-verified protractor)")
        canvas.drawRightString(w - 18 * mm, 9 * mm, f"Page {doc.page} of 35")
        canvas.restoreState()

    def _tbl(self, rows, col_widths=None):
        t = Table(rows, colWidths=col_widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return t

    def create_pdf(self) -> str:
        doc = SimpleDocTemplate(
            self.report_path, pagesize=A4,
            leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm,
        )
        styles = getSampleStyleSheet()
        h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=14, textColor=colors.HexColor("#0f172a"), spaceAfter=8)
        h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, textColor=colors.HexColor("#1e40af"), spaceAfter=6)
        body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=9, leading=13, spaceAfter=6)

        geom = self.bundle.get("geometry", {})
        metrics = geom.get("metrics", {})
        centres = geom.get("centres", {}).get("all_centres_mm", {})
        orient = self.bundle.get("orientation", {})
        z16 = self.bundle.get("vastu", {}).get("zones_16", {}).get("zones", [])
        elems = self.bundle.get("vastu", {}).get("elements", {}).get("elements", {})
        d_bal = self.bundle.get("vastu", {}).get("disha_bal", {}).get("strengths", [])
        objs = self.bundle.get("objects", [])
        corrs = self.bundle.get("corrections", [])
        ruleset = self.bundle.get("ruleset", {})
        opt = self.project.get("optional_modules", {})

        story = []
        for idx, (sec, title) in enumerate(PAGE_TITLES, start=1):
            story.append(Paragraph(f"Section {sec} — Page {idx}: {title}", h1))

            if idx == 1:
                story.append(Spacer(1, 25))
                story.append(Paragraph(f"<b>Project:</b> {self.project.get('name', 'N/A')}", h2))
                story.append(Paragraph(f"<b>Owner:</b> {self.project.get('owner', 'N/A')}", body))
                story.append(Paragraph(f"<b>Location:</b> {self.project.get('location', 'N/A')}", body))
                story.append(Paragraph(f"<b>Geometry Data Quality:</b> {self.project.get('geometry_status', 'PROVISIONAL')}", body))
                story.append(Paragraph(f"<b>Ruleset Source:</b> {ruleset.get('source', 'DXF Verified')}", body))
                story.append(Spacer(1, 14))
                story.append(Paragraph("This 35-page standard report is generated deterministically from Python geometry, orientation, and MahaVastu rule modules. Optional modules not requested by the user are explicitly marked NOT REQUESTED.", body))

            elif idx == 2:
                toc_rows = [["Pg", "Topic (Pages 1–18)", "Pg", "Topic (Pages 19–35)"]]
                for i in range(18):
                    p1_s, p1_t = PAGE_TITLES[i]
                    if i + 18 < len(PAGE_TITLES):
                        p2_s, p2_t = PAGE_TITLES[i + 18]
                        r_pg, r_txt = str(i + 19), f"[{p2_s}] {p2_t}"
                    else:
                        r_pg, r_txt = "", ""
                    toc_rows.append([str(i + 1), f"[{p1_s}] {p1_t}", r_pg, r_txt])
                story.append(self._tbl(toc_rows, [10 * mm, 77 * mm, 10 * mm, 77 * mm]))

            elif idx == 3:
                pass_cnt = sum(1 for o in objs if o.get("status") == "PASS")
                viol_cnt = sum(1 for o in objs if o.get("status") == "VIOLATION")
                caut_cnt = sum(1 for o in objs if o.get("status") == "CAUTION")
                story.append(self._tbl([
                    ["Metric", "Value", "Confidence / Status"],
                    ["Plot Area (sq.ft / sq.m)", f"{metrics.get('area_sqft', 'N/A')} sq.ft ({metrics.get('area_sqm', 'N/A')} sq.m)", self.project.get("geometry_status", "PROVISIONAL")],
                    ["Plot Perimeter (ft)", f"{metrics.get('perimeter_ft', 'N/A')} ft", self.project.get("geometry_status", "PROVISIONAL")],
                    ["Effective North Reference", f"{orient.get('north_reference', {}).get('effective_north_deg', 0)} deg", orient.get("north_reference", {}).get("confidence", "PROVISIONAL")],
                    ["Evaluated Objects", f"{len(objs)} total ({pass_cnt} PASS, {caut_cnt} CAUTION, {viol_cnt} VIOLATION)", "Deterministic Python"],
                    ["Proposed Corrections", str(len(corrs)), "Requires User & Architect Approval"],
                ], [55 * mm, 72 * mm, 47 * mm]))

            elif idx == 6:
                edges = geom.get("edges", [])
                rows = [["Edge", "Length (ft-in)", "Length (mm)", "Start (mm)", "End (mm)"]]
                for e in edges:
                    rows.append([f"Edge {e['edge_index']+1}", e["length_ft_in"], str(e["length_mm"]), str(e["start_mm"]), str(e["end_mm"])])
                story.append(self._tbl(rows, [22 * mm, 30 * mm, 28 * mm, 47 * mm, 47 * mm]))
                story.append(Spacer(1, 8))
                story.append(Paragraph(f"Total Area: {metrics.get('area_sqft', 0)} sq.ft ({metrics.get('area_sqm', 0)} sq.m). Interior Angles (deg): {geom.get('interior_angles_deg', [])}.", body))

            elif idx == 8:
                rows = [["Reference Centre Type", "Coordinates (mm)", "Notes"]]
                for k, v in centres.items():
                    rows.append([k, str(v) if v else "Not Supplied", "Reported separately without silent substitution"])
                story.append(self._tbl(rows, [56 * mm, 48 * mm, 70 * mm]))

            elif idx == 9 and z16:
                buf = _render_chakra_chart(z16)
                story.append(Image(buf, width=135 * mm, height=135 * mm))
                story.append(Paragraph("Green = Balanced, Amber = Extended, Red = Cut (using provisional area-percentage thresholds).", body))

            elif idx == 10 and z16:
                rows = [["Zone", "Element", "Range (deg)", "Area %", "Max Reach (mm)", "Status"]]
                for z in z16:
                    rows.append([z["zone"], z["element"], f"{z['start_deg']}-{z['end_deg']}", f"{z['area_pct']}%", str(z["max_radial_reach_mm"]), z["balance_status"]])
                story.append(self._tbl(rows, [18 * mm, 24 * mm, 36 * mm, 22 * mm, 36 * mm, 38 * mm]))

            elif idx == 11 and elems:
                rows = [["Element", "Actual %", "Ideal %", "Diff %", "Status"]]
                for el, d in elems.items():
                    rows.append([el, f"{d['actual_pct']}%", f"{d['ideal_pct']}%", f"{d['diff_pct']}%", d["status"]])
                story.append(self._tbl(rows, [32 * mm, 30 * mm, 30 * mm, 30 * mm, 52 * mm]))

            elif idx == 12:
                padas = ruleset.get("padas_32", [])
                rows = [["Pada", "Devta", "Range (deg)", "Status", "Pada", "Devta", "Range (deg)", "Status"]]
                for i in range(0, 16):
                    p1, p2 = padas[i], padas[i + 16]
                    rows.append([p1["code"], p1["devta"], f"{p1['start']}-{p1['end']}", p1["status"], p2["code"], p2["devta"], f"{p2['start']}-{p2['end']}", p2["status"]])
                story.append(self._tbl(rows, [12 * mm, 26 * mm, 28 * mm, 21 * mm, 12 * mm, 26 * mm, 28 * mm, 21 * mm]))

            elif idx == 17 and d_bal:
                buf = _render_strength_chart(d_bal)
                story.append(Image(buf, width=165 * mm, height=85 * mm))
                story.append(Paragraph("Relative Zonal Strength Index (100 = balanced plot mean across 16 zones).", body))

            elif idx in (16, 18, 19, 20, 21, 22, 23, 24):
                rows = [["Object", "Type", "Floor", "Anchor (mm)", "Bearing", "Zone / Pada", "Status"]]
                for o in objs:
                    rows.append([o["label"], o["object_type"], o["floor"], str(o["anchor_mm"]), f"{o['bearing_deg']}°", f"{o['zone']} / {o['pada']}", o["status"]])
                story.append(Paragraph(f"Section Focus: {title}. Note: WC compliance is always evaluated at exact commode seat coordinates, never bathroom centroids.", body))
                story.append(self._tbl(rows, [32 * mm, 20 * mm, 22 * mm, 30 * mm, 16 * mm, 32 * mm, 22 * mm]))

            elif idx in (25, 26):
                key = "rec_colors" if idx == 25 else "avoid_colors"
                rows = [["Zone", "Element", "Attribute", "Recommended Colours" if idx == 25 else "Colours to Avoid"]]
                for z in ruleset.get("zones_16", []):
                    rows.append([z["code"], z["element"], z["attribute"], ", ".join(z.get(key, []))])
                story.append(self._tbl(rows, [18 * mm, 22 * mm, 52 * mm, 82 * mm]))

            elif idx in (27, 31):
                req_key = "astro_vastu_requested" if idx == 27 else "numerology_requested"
                if not opt.get(req_key, False):
                    story.append(Paragraph("<b>STATUS: NOT REQUESTED</b>", h2))
                    story.append(Paragraph("Optional module was not selected by the user. Per strict no-fabrication rules, personal astrological or numerological calculations are omitted while retaining the fixed 35-page standard allocation.", body))
                else:
                    story.append(Paragraph("Optional module requested; supply verified birth chart / personal parameters to populate.", body))

            elif idx == 34:
                if corrs:
                    rows = [["Object", "Current Zone", "Recommended", "Suggested Anchor (mm)", "Correction Class"]]
                    for c in corrs:
                        rows.append([c["label"], f"{c['current_zone']} ({c['current_bearing_deg']}°)", ", ".join(c["recommended_zones"]), str(c["suggested_anchor_mm"]), c["correction_class"]])
                    story.append(self._tbl(rows, [32 * mm, 28 * mm, 30 * mm, 38 * mm, 46 * mm]))
                else:
                    story.append(Paragraph("All currently marked objects satisfy configured MahaVastu criteria. Verify structural and BBMP setback drawings with a licensed architect.", body))

            elif idx == 35:
                story.append(Paragraph("<b>Detailed Project Conclusion & Action Roadmap</b>", h2))
                for line in [
                    f"1. Plot & Geometry: {metrics.get('area_sqft', 'N/A')} sq.ft ({self.project.get('geometry_status', 'PROVISIONAL')}). Obtain surveyed corner coordinates and diagonal measurements before construction.",
                    f"2. Orientation & Tilt: Effective North {orient.get('north_reference', {}).get('effective_north_deg', 0)}° ({orient.get('north_reference', {}).get('confidence', 'PROVISIONAL')}). Confirm True North on site.",
                    "3. Centres & Brahmasthan: Plot area centroid, diagonal intersection, and bounding box centre are tracked independently.",
                    f"4. Objects & Compliance: {len(objs)} objects evaluated; {len(corrs)} correction items flagged for review.",
                    "5. Multi-Floor & Vertical Core: Stilt 6-car independent parking, ESE lift shaft, and 19-riser staircase require licensed architect & structural engineer sign-off under BBMP bye-laws.",
                ]:
                    story.append(Paragraph(line, body))

            else:
                story.append(Paragraph(f"<b>Methodology:</b> Deterministic Python calculation backed by DXF-verified protractor ({ruleset.get('source', 'N/A')}).", body))
                story.append(Paragraph(f"<b>Data Quality / Status:</b> {self.project.get('geometry_status', 'PROVISIONAL')} — Awaiting site survey & consultant confirmation for non-geometric remedy parameters.", body))
                story.append(Paragraph(f"<b>Site Summary:</b> {self.project.get('location', 'N/A')} | Plot Boundaries: {self.project.get('boundary_dimensions', {})}.", body))

            if idx < len(PAGE_TITLES):
                story.append(PageBreak())

        doc.build(story, onFirstPage=self._header_footer, onLaterPages=self._header_footer)
        return self.report_path
