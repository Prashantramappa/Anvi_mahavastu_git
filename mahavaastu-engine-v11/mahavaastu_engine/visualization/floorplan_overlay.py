"""Render Floor Plan + Protractor + Rooms SVG from canonical result."""
import math
from typing import Dict, Any, List
from ..geometry.coordinates import compass_to_math_rad

def render_floorplan_overlay_svg(canonical_result: Dict[str, Any], rooms_override: List[Dict[str, Any]] = None) -> str:
    verts = canonical_result["geometry"]["plot_vertices"]
    xs, ys = [v[0] for v in verts], [v[1] for v in verts]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    pad = max(maxx - minx, maxy - miny) * 0.25
    w, h = (maxx - minx) + 2 * pad, (maxy - miny) + 2 * pad
    tx = lambda x: round(x - minx + pad, 2)
    ty = lambda y: round(maxy - y + pad, 2)

    cx = canonical_result["geometry"]["brahmasthan"]["x"]
    cy = canonical_result["geometry"]["brahmasthan"]["y"]
    north_dev = canonical_result["property"]["north_deviation"]
    r = max(maxx - minx, maxy - miny) * 0.65

    poly_pts = " ".join(f"{tx(x)},{ty(y)}" for x, y in verts)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="720" height="720">',
        f'<rect width="100%" height="100%" fill="#0f172a"/>',
        f'<polygon points="{poly_pts}" fill="#1e293b" stroke="#38bdf8" stroke-width="{max(w,h)*0.004:.2f}"/>',
    ]
    for z in canonical_result["directional_analysis"]:
        rad = compass_to_math_rad(z["start_deg"], north_dev)
        x2, y2 = cx + r * math.cos(rad), cy + r * math.sin(rad)
        lines.append(f'<line x1="{tx(cx)}" y1="{ty(cy)}" x2="{tx(x2)}" y2="{ty(y2)}" stroke="#475569" stroke-width="{max(w,h)*0.002:.2f}" stroke-dasharray="1,0.6"/>')
        mrad = compass_to_math_rad((z["start_deg"] + 11.25) % 360.0, north_dev)
        lx, ly = cx + r * 0.9 * math.cos(mrad), cy + r * 0.9 * math.sin(mrad)
        lines.append(f'<text x="{tx(lx)}" y="{ty(ly)}" fill="#38bdf8" font-size="{max(w,h)*0.025:.2f}" font-family="sans-serif" text-anchor="middle">{z["zone"]}</text>')

    lines.append(f'<circle cx="{tx(cx)}" cy="{ty(cy)}" r="{max(w,h)*0.012:.2f}" fill="#f59e0b"/>')
    rooms = rooms_override if rooms_override is not None else canonical_result["room_analysis"]
    for rm in rooms:
        ax, ay = rm["anchor"]["x"], rm["anchor"]["y"]
        col = "#22c55e" if rm["status"] == "PASS" else ("#ef4444" if rm["status"] == "VIOLATION" else "#eab308")
        lines.append(f'<circle cx="{tx(ax)}" cy="{ty(ay)}" r="{max(w,h)*0.016:.2f}" fill="{col}" stroke="#fff" stroke-width="{max(w,h)*0.003:.2f}"/>')
        lines.append(f'<text x="{tx(ax)}" y="{ty(ay) - max(w,h)*0.022:.2f}" fill="#f8fafc" font-size="{max(w,h)*0.02:.2f}" font-family="sans-serif" text-anchor="middle">{rm["name"]} ({rm["primary_zone"]})</text>')
    lines.append("</svg>")
    return "\n".join(lines)
