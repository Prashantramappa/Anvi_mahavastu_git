"""Generate 16-Direction & 32-Pada SVG protractor directly from canonical engine result."""
import math
from typing import Dict, Any
from ..geometry.coordinates import compass_to_math_rad

def render_protractor_svg(canonical_result: Dict[str, Any], size: int = 600) -> str:
    cx = cy = size / 2.0
    r_outer = size * 0.44
    r_mid = size * 0.34
    north_dev = canonical_result["property"]["north_deviation"]
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">',
        f'<rect width="100%" height="100%" fill="#0f172a"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r_outer}" fill="none" stroke="#38bdf8" stroke-width="2"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r_mid}" fill="none" stroke="#475569" stroke-width="1.5"/>',
    ]
    for z in canonical_result["directional_analysis"]:
        rad = compass_to_math_rad(z["start_deg"], north_dev)
        x2, y2 = cx + r_mid * math.cos(rad), cy - r_mid * math.sin(rad)
        lines.append(f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#475569" stroke-width="1"/>')
        mid_deg = (z["start_deg"] + 11.25) % 360.0
        mrad = compass_to_math_rad(mid_deg, north_dev)
        lx, ly = cx + (r_mid * 0.78) * math.cos(mrad), cy - (r_mid * 0.78) * math.sin(mrad)
        lines.append(f'<text x="{lx:.1f}" y="{ly:.1f}" fill="#38bdf8" font-size="11" font-family="sans-serif" text-anchor="middle" dominant-baseline="middle">{z["zone"]}</text>')

    for p in canonical_result["pada_analysis"]:
        rad = compass_to_math_rad(p["start_deg"], north_dev)
        x1, y1 = cx + r_mid * math.cos(rad), cy - r_mid * math.sin(rad)
        x2, y2 = cx + r_outer * math.cos(rad), cy - r_outer * math.sin(rad)
        lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="0.8"/>')
        mid_deg = (p["start_deg"] + 5.625) % 360.0
        mrad = compass_to_math_rad(mid_deg, north_dev)
        lx, ly = cx + ((r_mid + r_outer) / 2.0) * math.cos(mrad), cy - ((r_mid + r_outer) / 2.0) * math.sin(mrad)
        col = "#22c55e" if p["status"] == "PASS" else ("#ef4444" if p["status"] == "VIOLATION" else "#eab308")
        lines.append(f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{col}" font-size="8" font-family="sans-serif" text-anchor="middle" dominant-baseline="middle">{p["code"]}</text>')

    lines.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#f59e0b"/>')
    lines.append("</svg>")
    return "\n".join(lines)
