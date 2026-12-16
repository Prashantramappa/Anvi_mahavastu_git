"""Static-coded KP Astrology South Indian Rashi / Bhava Chart (PNG & SVG)."""
import io
from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# South Indian Chart fixed sign positions: (col, row) where col 0..3 left-to-right, row 0..3 bottom-to-top
SIGN_GRID = {
    "Pisces":      (0, 3), "Aries":       (1, 3), "Taurus":      (2, 3), "Gemini":      (3, 3),
    "Aquarius":    (0, 2),                                                "Cancer":      (3, 2),
    "Capricorn":   (0, 1),                                                "Leo":         (3, 1),
    "Sagittarius": (0, 0), "Scorpio":     (1, 0), "Libra":       (2, 0), "Virgo":       (3, 0),
}
SIGN_ABBR = {
    "Aries": "Ar", "Taurus": "Ta", "Gemini": "Ge", "Cancer": "Cn",
    "Leo": "Le", "Virgo": "Vi", "Libra": "Li", "Scorpio": "Sc",
    "Sagittarius": "Sg", "Capricorn": "Cp", "Aquarius": "Aq", "Pisces": "Pi",
}
PLANET_ABBR = {
    "Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me",
    "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra", "Ketu": "Ke",
}

def _group_by_sign(kp_result: Dict[str, Any]) -> Dict[str, List[str]]:
    boxes: Dict[str, List[str]] = {s: [] for s in SIGN_GRID}
    asc_sign = kp_result["house_cusps"]["1"]["sign"]
    asc_deg = kp_result["house_cusps"]["1"]["longitude_deg"] % 30.0
    boxes[asc_sign].append(f"Asc {asc_deg:.1f}°")
    for p, info in kp_result["planets"].items():
        deg_in_sign = info["longitude_deg"] % 30.0
        boxes[info["sign"]].append(f"{PLANET_ABBR.get(p, p[:2])} {deg_in_sign:.1f}°")
    return boxes

def render_kp_chart_png(kp_result: Dict[str, Any]) -> bytes:
    boxes = _group_by_sign(kp_result)
    fig, ax = plt.subplots(figsize=(5.2, 5.2), dpi=140)
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 4)
    ax.axis("off")

    for sign, (c, r) in SIGN_GRID.items():
        rect = patches.Rectangle((c, r), 1, 1, linewidth=1.4, edgecolor="#1e293b", facecolor="#f8fafc")
        ax.add_patch(rect)
        ax.text(c + 0.06, r + 0.88, SIGN_ABBR[sign], fontsize=8, fontweight="bold", color="#64748b", va="top")
        items = boxes[sign]
        if items:
            ax.text(c + 0.5, r + 0.45, "\n".join(items), fontsize=8.5, fontweight="bold", color="#0f172a", ha="center", va="center")

    # Center box
    center = patches.Rectangle((1, 1), 2, 2, linewidth=1.6, edgecolor="#1e293b", facecolor="#e0f2fe")
    ax.add_patch(center)
    ax.text(2.0, 2.35, "KP ASTROLOGY CHART", fontsize=10, fontweight="bold", color="#0369a1", ha="center")
    ax.text(2.0, 2.05, f"Native: {kp_result.get('native', 'N/A')}", fontsize=9, color="#0f172a", ha="center")
    ax.text(2.0, 1.78, f"KP Ayanamsa: {kp_result.get('kp_ayanamsa_deg', 0):.4f}°", fontsize=8, color="#334155", ha="center")
    ax.text(2.0, 1.52, f"Asc Sub-Lord: {kp_result['house_cusps']['1']['sub_lord']}", fontsize=8.5, fontweight="bold", color="#1e40af", ha="center")
    ax.text(2.0, 1.28, f"4th Cusp Sub-Lord: {kp_result['house_cusps']['4']['sub_lord']}", fontsize=8.5, fontweight="bold", color="#1e40af", ha="center")

    buf = io.BytesIO()
    fig.tight_layout(pad=0.3)
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()

def render_kp_chart_svg(kp_result: Dict[str, Any], size: int = 440) -> str:
    boxes = _group_by_sign(kp_result)
    cell = size / 4.0
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">',
        f'<rect width="100%" height="100%" fill="#0f172a"/>',
    ]
    for sign, (c, r) in SIGN_GRID.items():
        x = c * cell
        y = (3 - r) * cell
        lines.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>')
        lines.append(f'<text x="{x+6}" y="{y+15}" fill="#94a3b8" font-size="10" font-family="sans-serif">{SIGN_ABBR[sign]}</text>')
        for i, item in enumerate(boxes[sign]):
            col = "#f59e0b" if item.startswith("Asc") else "#f8fafc"
            lines.append(f'<text x="{x+cell/2}" y="{y+32+i*15}" fill="{col}" font-size="11" font-weight="bold" font-family="sans-serif" text-anchor="middle">{item}</text>')

    cx, cy = cell, cell
    lines.append(f'<rect x="{cx}" y="{cy}" width="{cell*2}" height="{cell*2}" fill="#0c4a6e" stroke="#38bdf8" stroke-width="2"/>')
    lines.append(f'<text x="{size/2}" y="{cy+45}" fill="#38bdf8" font-size="13" font-weight="bold" font-family="sans-serif" text-anchor="middle">KP ASTROLOGY CHART</text>')
    lines.append(f'<text x="{size/2}" y="{cy+72}" fill="#f8fafc" font-size="11" font-family="sans-serif" text-anchor="middle">{kp_result.get("native", "")}</text>')
    lines.append(f'<text x="{size/2}" y="{cy+98}" fill="#cbd5e1" font-size="10" font-family="sans-serif" text-anchor="middle">Ayanamsa: {kp_result.get("kp_ayanamsa_deg", 0):.4f}°</text>')
    lines.append(f'<text x="{size/2}" y="{cy+128}" fill="#fde047" font-size="11" font-weight="bold" font-family="sans-serif" text-anchor="middle">Asc Sub-Lord: {kp_result["house_cusps"]["1"]["sub_lord"]}</text>')
    lines.append(f'<text x="{size/2}" y="{cy+150}" fill="#fde047" font-size="11" font-weight="bold" font-family="sans-serif" text-anchor="middle">4th Sub-Lord: {kp_result["house_cusps"]["4"]["sub_lord"]}</text>')
    lines.append("</svg>")
    return "\n".join(lines)
