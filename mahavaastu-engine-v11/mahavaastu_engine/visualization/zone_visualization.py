"""Generate zone bar chart PNG bytes directly from canonical zone_analysis."""
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from typing import Dict, Any

def render_zone_chart_png(canonical_result: Dict[str, Any]) -> bytes:
    zones = canonical_result["zone_analysis"]
    labels = [z["zone"] for z in zones]
    vals = [z["area_pct"] for z in zones]
    cols = ["#22c55e" if z["balance_status"] == "BALANCED" else ("#f59e0b" if z["balance_status"] == "EXTENDED" else "#ef4444") for z in zones]
    fig, ax = plt.subplots(figsize=(7.0, 3.2), dpi=130)
    ax.bar(labels, vals, color=cols, edgecolor="#0f172a")
    ax.axhline(6.25, color="#38bdf8", linestyle="--", linewidth=1.2, label="Ideal 6.25%")
    ax.set_ylabel("Area %")
    ax.set_title(f"16-Zone Distribution — {canonical_result['analysis_id']}", fontsize=10, fontweight="bold")
    ax.legend(fontsize=8)
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()
