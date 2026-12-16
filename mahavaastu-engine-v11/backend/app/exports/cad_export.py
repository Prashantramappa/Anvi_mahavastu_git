"""SVG and DXF export generators (authoritative Python geometry)."""
import math
from typing import List, Tuple, Dict, Any
from ..vastu.ruleset_loader import load_ruleset
from ..geometry.zone_clipping import compass_deg_to_math_rad

def export_svg(plot_points: List[Tuple[float, float]], centre: Tuple[float, float], objects: List[Dict[str, Any]], north_offset_deg: float = 0.0) -> str:
    xs = [p[0] for p in plot_points]
    ys = [p[1] for p in plot_points]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    pad = max(maxx - minx, maxy - miny) * 0.18
    w, h = (maxx - minx) + 2 * pad, (maxy - miny) + 2 * pad

    def tx(x): return round(x - minx + pad, 1)
    def ty(y): return round(maxy - y + pad, 1)

    poly_str = " ".join(f"{tx(x)},{ty(y)}" for x, y in plot_points)
    rs = load_ruleset()
    r = max(maxx - minx, maxy - miny) * 0.65
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {round(w,1)} {round(h,1)}" width="900" height="900">',
        f'<rect width="100%" height="100%" fill="#0f172a"/>',
        f'<polygon points="{poly_str}" fill="#1e293b" stroke="#38bdf8" stroke-width="60"/>',
    ]
    for z in rs["zones_16"]:
        rad = compass_deg_to_math_rad(z["start"], north_offset_deg)
        x2, y2 = centre[0] + r * math.cos(rad), centre[1] + r * math.sin(rad)
        lines.append(f'<line x1="{tx(centre[0])}" y1="{ty(centre[1])}" x2="{tx(x2)}" y2="{ty(y2)}" stroke="#475569" stroke-width="25" stroke-dasharray="120,80"/>')
        mid_deg = (z["start"] + ((z["end"] - z["start"]) % 360.0) / 2.0) % 360.0
        mrad = compass_deg_to_math_rad(mid_deg, north_offset_deg)
        lx, ly = centre[0] + r * 0.88 * math.cos(mrad), centre[1] + r * 0.88 * math.sin(mrad)
        lines.append(f'<text x="{tx(lx)}" y="{ty(ly)}" fill="#f8fafc" font-size="380" font-family="sans-serif" text-anchor="middle">{z["code"]}</text>')
    lines.append(f'<circle cx="{tx(centre[0])}" cy="{ty(centre[1])}" r="180" fill="#f59e0b"/>')
    for obj in objects:
        ax, ay = obj["anchor_mm"]
        color = "#22c55e" if obj.get("status") == "PASS" else ("#ef4444" if obj.get("status") == "VIOLATION" else "#eab308")
        lines.append(f'<circle cx="{tx(ax)}" cy="{ty(ay)}" r="220" fill="{color}" stroke="#ffffff" stroke-width="40"/>')
        lines.append(f'<text x="{tx(ax)}" y="{ty(ay) - 280}" fill="#e2e8f0" font-size="300" font-family="sans-serif" text-anchor="middle">{obj.get("label", obj.get("object_type", ""))}</text>')
    lines.append("</svg>")
    return "\n".join(lines)

def export_dxf(plot_points: List[Tuple[float, float]], centre: Tuple[float, float], north_offset_deg: float = 0.0) -> str:
    """Minimal valid ASCII R12 DXF with plot boundary and 16-zone rays (no external dependency required)."""
    rs = load_ruleset()
    r = 15000.0
    out = ["0", "SECTION", "2", "ENTITIES"]
    n = len(plot_points)
    for i in range(n):
        p1, p2 = plot_points[i], plot_points[(i + 1) % n]
        out += ["0", "LINE", "8", "PLOT_BOUNDARY", "10", str(p1[0]), "20", str(p1[1]), "11", str(p2[0]), "21", str(p2[1])]
    for z in rs["zones_16"]:
        rad = compass_deg_to_math_rad(z["start"], north_offset_deg)
        x2, y2 = round(centre[0] + r * math.cos(rad), 2), round(centre[1] + r * math.sin(rad), 2)
        out += ["0", "LINE", "8", "MV_16_ZONES", "10", str(centre[0]), "20", str(centre[1]), "11", str(x2), "21", str(y2)]
    out += ["0", "ENDSEC", "0", "EOF"]
    return "\n".join(out) + "\n"
