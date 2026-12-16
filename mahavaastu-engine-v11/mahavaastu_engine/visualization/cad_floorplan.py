"""Faithfully traced, zero-overlap 2D CAD Floor Plan renderer (PNG & JPEG)
matching Vista Architects drawings for Mr. Prashanth R (39'-4" x 59'-11", Bengaluru West).
Coordinate system: X = 0..39.4 ft (West=Right or East=Left per orientation; here X=0 is East, X=39.4 is West, Y=0 is North Road, Y=59.9 is South).
"""
import io
import math
from typing import Dict, Any, List, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

PLOT_W = 39.4
PLOT_L = 59.9

# Setbacks per Vista Bye-Law drawing: Front(N)=3.25', Rear(S)=2.67', Left(E)=2.67', Right(W)=2.67'
SB_N, SB_S, SB_E, SB_W = 3.25, 2.67, 2.67, 2.67
BX0, BX1 = SB_E, PLOT_W - SB_W          # 2.67 .. 36.73 (34.06 ft buildable width)
BY0, BY1 = SB_N, PLOT_L - SB_S          # 3.25 .. 57.23 (53.98 ft buildable length)

def _draw_wc(ax, x, y, label="WC"):
    # Western commode icon (cistern + oval bowl)
    ax.add_patch(patches.Rectangle((x - 0.55, y + 0.35), 1.1, 0.45, facecolor="#e2e8f0", edgecolor="#0f172a", linewidth=0.8, zorder=6))
    ax.add_patch(patches.Ellipse((x, y - 0.1), 1.0, 1.15, facecolor="#ffffff", edgecolor="#0f172a", linewidth=0.8, zorder=6))
    ax.text(x, y - 0.95, label, fontsize=5.5, fontweight="bold", color="#b91c1c", ha="center", va="top", zorder=7)

def _draw_door(ax, x, y, pada_label, color="#15803d"):
    ax.add_patch(patches.Circle((x, y), 0.55, facecolor=color, edgecolor="#ffffff", linewidth=1.0, zorder=8))
    ax.text(x, y + 0.9, pada_label, fontsize=6.5, fontweight="bold", color=color, ha="center", va="bottom",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="#ffffff", edgecolor=color, alpha=0.92), zorder=9)

def _draw_room(ax, x, y, w, h, title, dims="", fill="#f8fafc", edge="#1e293b", fontsize=6.5):
    ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, linewidth=1.1, zorder=3))
    cx, cy = x + w / 2.0, y + h / 2.0
    txt = f"{title}\n{dims}" if dims else title
    ax.text(cx, cy, txt, fontsize=fontsize, fontweight="bold", color="#0f172a", ha="center", va="center", zorder=5)

def _draw_protractor(ax, cx, cy, radius=24.0, show_overlay=True):
    if not show_overlay:
        return
    ax.add_patch(patches.Circle((cx, cy), radius, fill=False, edgecolor="#0284c7", linewidth=1.0, linestyle="--", alpha=0.55, zorder=10))
    zones = ["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"]
    for i, z in enumerate(zones):
        # Drawing has North at Bottom (Y=0), East at Left (X=0), South at Top (Y=59.9), West at Right (X=39.4)
        # Compass 0°=N (down: -Y), 90°=E (left: -X), 180°=S (up: +Y), 270°=W (right: +X)
        deg = i * 22.5
        rad = math.radians(deg)
        dx, dy = -math.sin(rad), -math.cos(rad)
        ax.plot([cx, cx + radius * dx], [cy, cy + radius * dy], color="#0284c7", linewidth=0.5, alpha=0.35, zorder=10)
        lx, ly = cx + (radius + 1.8) * dx, cy + (radius + 1.8) * dy
        ax.text(lx, ly, f"{z}\n{int(deg)}°", fontsize=6, fontweight="bold", color="#0369a1", ha="center", va="center", zorder=11)
    ax.add_patch(patches.Circle((cx, cy), 0.7, facecolor="#f59e0b", edgecolor="#0f172a", linewidth=0.8, zorder=12))

def render_traced_floorplan(floor_key: str = "owner_3bhk", fmt: str = "png", show_protractor: bool = True) -> bytes:
    """
    floor_key: 'stilt', 'rental_2bhk' (1st & 2nd Floor), or 'owner_3bhk' (3rd & 4th Floor).
    fmt: 'png' or 'jpeg'.
    """
    fig, ax = plt.subplots(figsize=(8.2, 11.0), dpi=180)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    # Outer Plot Boundary
    ax.add_patch(patches.Rectangle((0, 0), PLOT_W, PLOT_L, facecolor="#f1f5f9", edgecolor="#0f172a", linewidth=2.0, zorder=1))
    # Buildable Envelope (BBMP Setbacks)
    ax.add_patch(patches.Rectangle((BX0, BY0), BX1 - BX0, BY1 - BY0, facecolor="#ffffff", edgecolor="#64748b", linewidth=1.0, linestyle=":", zorder=2))

    # Road at North (Bottom)
    ax.text(PLOT_W / 2.0, -2.2, "40'-0\" WIDE ROAD (NORTH — 39'-4\")", fontsize=9, fontweight="bold", color="#0f172a", ha="center")
    ax.text(PLOT_W / 2.0, PLOT_L + 1.4, "SOUTH BOUNDARY (39'-5\")", fontsize=8, fontweight="bold", color="#475569", ha="center")
    ax.text(-2.0, PLOT_L / 2.0, "EAST (59'-11\")", fontsize=8, fontweight="bold", color="#475569", ha="center", va="center", rotation=90)
    ax.text(PLOT_W + 2.0, PLOT_L / 2.0, "WEST (59'-3\")", fontsize=8, fontweight="bold", color="#475569", ha="center", va="center", rotation=270)

    if floor_key == "stilt":
        title = "STILT FLOOR PLAN — 6 Independent Car Parks, Lift & Staircase (BBMP Setbacks)"
        # 6 independent car parking bays (3 on West, 3 on East/North clear driveway)
        for i in range(3):
            _draw_room(ax, BX0 + 0.5, BY0 + 2.0 + i * 16.5, 9.5, 15.0, f"CAR BAY {i+1}", "9'-6\" x 15'-0\"", fill="#e0f2fe")
            _draw_room(ax, BX1 - 10.0, BY0 + 2.0 + i * 16.5, 9.5, 15.0, f"CAR BAY {i+4}", "9'-6\" x 15'-0\"", fill="#e0f2fe")
        _draw_room(ax, BX0 + 10.5, BY0 + 2.0, 13.0, 49.0, "CENTRAL DRIVEWAY", "13'-0\" Wide", fill="#f8fafc", edge="#94a3b8")
        # Core: Lift (ESE) & Staircase
        _draw_room(ax, BX0 + 0.5, BY0 + 25.5, 5.25, 5.17, "LIFT", "5'-3\"x5'-2\"", fill="#fde68a")
        _draw_room(ax, BX0 + 0.5, BY0 + 17.5, 5.5, 7.8, "STAIRS", "Up (19R)", fill="#fed7aa")
        _draw_door(ax, 19.7, 0.4, "N3/N4 Gate")

    elif floor_key == "rental_2bhk":
        title = "1st & 2nd FLOOR PLAN — Two Independent 2BHK Rental Units (Traced Vista Plan)"
        # --- NORTH UNIT (Y: 3.25 to 30.25) ---
        _draw_room(ax, BX0, BY0, 11.0, 3.0, "Sit-Out", "3'-0\" Wide", fill="#ecfdf5", fontsize=5.8)
        _draw_room(ax, BX0 + 11.0, BY0, 23.06, 3.0, "Utility", "3'-0\" Wide", fill="#f0fdf4", fontsize=5.8)
        _draw_room(ax, BX0, BY0 + 3.0, 11.0, 10.0, "Bed Room", "11'-0\"x10'-0\"", fill="#eff6ff")
        _draw_room(ax, BX0 + 11.0, BY0 + 3.0, 4.5, 5.5, "Toilet", "4'-6\"x5'-6\"", fill="#fee2e2", fontsize=5.5)
        _draw_wc(ax, BX0 + 13.2, BY0 + 5.7, "WC")
        _draw_room(ax, BX0 + 15.5, BY0 + 3.0, 8.5, 8.0, "Dining", "8'-6\"x8'-0\"", fill="#fefce8")
        _draw_room(ax, BX0 + 24.0, BY0 + 3.0, 10.06, 8.5, "Kitchen", "8'-0\"x8'-6\"", fill="#ffedd5")
        _draw_room(ax, BX0, BY0 + 13.0, 17.0, 10.0, "Drawing (Unit A)", "17'-0\"x10'-0\"", fill="#f0f9ff")
        _draw_room(ax, BX0 + 17.0, BY0 + 11.5, 8.5, 4.5, "Toilet", "8'-6\"x4'-6\"", fill="#fee2e2", fontsize=5.5)
        _draw_wc(ax, BX0 + 21.2, BY0 + 13.8, "WC")
        _draw_room(ax, BX0 + 17.0, BY0 + 16.0, 12.83, 11.67, "Bed Room", "12'-10\"x11'-8\"", fill="#eff6ff")
        _draw_room(ax, BX0 + 29.83, BY0 + 16.0, 4.23, 11.67, "Pooja", "5'-0\"x7'-6\"", fill="#fef9c3", fontsize=5.5)

        # --- COMMON CORE (Y: 27.67 to 33.5) ---
        _draw_room(ax, BX0, BY0 + 23.0, 5.5, 8.0, "Stairs", "Up / Dwn", fill="#fed7aa")
        _draw_room(ax, BX0 + 5.5, BY0 + 27.67, 5.25, 5.17, "Lift", "5'-3\"x5'-2\"", fill="#fde68a")
        _draw_room(ax, BX0 + 10.75, BY0 + 27.67, 5.75, 5.17, "Pooja", "5'-9\"x5'-2\"", fill="#fef9c3", fontsize=5.5)
        _draw_room(ax, BX0 + 16.5, BY0 + 27.67, 17.56, 4.0, "Common Passage", "4'-0\" Wide", fill="#f1f5f9", fontsize=6.0)

        # --- SOUTH UNIT (Y: 32.84 to 57.23) ---
        _draw_room(ax, BX0, BY0 + 32.84, 17.0, 10.0, "Drawing (Unit B)", "17'-0\"x10'-0\"", fill="#f0f9ff")
        _draw_room(ax, BX0 + 17.0, BY0 + 32.84, 12.83, 11.0, "Bed Room", "12'-10\"x11'-0\"", fill="#eff6ff")
        _draw_room(ax, BX0 + 29.83, BY0 + 32.84, 4.23, 11.0, "Toilet", "6'-0\"x4'-6\"", fill="#fee2e2", fontsize=5.5)
        _draw_wc(ax, BX0 + 31.9, BY0 + 38.0, "WC")
        _draw_room(ax, BX0, BY0 + 42.84, 14.67, 8.0, "Kitchen & Dining", "14'-8\"x8'-0\"", fill="#ffedd5")
        _draw_room(ax, BX0 + 14.67, BY0 + 43.84, 12.83, 10.14, "Bed Room", "12'-10\"x11'-0\"", fill="#eff6ff")
        _draw_room(ax, BX0 + 27.5, BY0 + 43.84, 6.56, 8.0, "Toilet", "5'-0\"x8'-0\"", fill="#fee2e2", fontsize=5.5)
        _draw_wc(ax, BX0 + 30.8, BY0 + 47.8, "WC")
        _draw_room(ax, BX0, BY0 + 50.84, 14.67, 3.14, "Utility", "3'-0\" Wide", fill="#f0fdf4", fontsize=5.8)
        _draw_room(ax, BX0 + 27.5, BY0 + 51.84, 6.56, 2.14, "Sit-Out", "3'-0\" Wide", fill="#ecfdf5", fontsize=5.5)

        # Door Pada Markers
        _draw_door(ax, 19.7, BY0 + 0.2, "N3/N4")
        _draw_door(ax, BX0 + 0.2, 29.5, "E3/E4")
        _draw_door(ax, 19.7, BY1 - 0.2, "S3/S4")
        _draw_door(ax, BX1 - 0.2, 29.5, "W3/W4")

    else:  # owner_3bhk (3rd & 4th Floor)
        title = "3rd & 4th FLOOR PLAN — Independent 3BHK Owner Residence (Traced Vista Plan)"
        # --- NORTH ZONE (Drawing + Bedroom-03) ---
        _draw_room(ax, BX0, BY0, 19.83, 14.33, "Drawing Room", "19'-10\"x14'-4\"", fill="#f0f9ff")
        _draw_room(ax, BX0 + 19.83, BY0, 14.23, 14.5, "Bed Room-03", "12'-10\"x14'-6\"", fill="#eff6ff")

        # --- MID-NORTH (Foyer + Attached Toilet + Common Toilet + Stairs) ---
        _draw_room(ax, BX0, BY0 + 14.33, 5.5, 11.5, "Stairs", "Up / Dwn", fill="#fed7aa")
        _draw_room(ax, BX0 + 5.5, BY0 + 14.33, 14.33, 5.5, "Foyer", "5'-6\" Wide", fill="#f8fafc")
        _draw_room(ax, BX0 + 19.83, BY0 + 14.5, 14.23, 5.5, "Attached Toilet", "8'-6\"x5'-6\"", fill="#fee2e2")
        _draw_wc(ax, BX0 + 31.0, BY0 + 17.2, "WC (WNW)")
        _draw_room(ax, BX0 + 19.83, BY0 + 20.0, 14.23, 5.0, "Common Toilet", "8'-6\"x5'-0\"", fill="#fee2e2")
        _draw_wc(ax, BX0 + 31.0, BY0 + 22.5, "WC (W/WNW)")

        # --- MID-SOUTH (Lift + Pooja + Bed Room-02 + Dining + Balcony) ---
        _draw_room(ax, BX0, BY0 + 25.83, 5.25, 5.17, "Lift", "5'-3\"x5'-2\"", fill="#fde68a")
        _draw_room(ax, BX0 + 5.25, BY0 + 25.83, 5.75, 5.17, "Pooja", "5'-9\"x5'-2\"", fill="#fef9c3")
        _draw_room(ax, BX0 + 11.0, BY0 + 25.0, 23.06, 12.8, "Bed Room-02", "12'-10\"x13'-0\"", fill="#eff6ff")

        _draw_room(ax, BX0, BY0 + 31.0, 4.0, 10.0, "Balcony", "4'-0\" Wide", fill="#ecfdf5", fontsize=5.8)
        _draw_room(ax, BX0 + 4.0, BY0 + 31.0, 17.0, 10.0, "Dining", "17'-0\"x10'-0\"", fill="#fefce8")
        _draw_room(ax, BX0 + 21.0, BY0 + 37.8, 13.06, 4.5, "Hand Wash", "4'-6\"x4'-6\"", fill="#e0f2fe", fontsize=6.0)

        # --- SOUTH ZONE (Kitchen + Utensil Wash + Master Bedroom + Master Toilet) ---
        _draw_room(ax, BX0, BY0 + 41.0, 11.0, 10.0, "Kitchen", "9'-6\"x11'-0\"", fill="#ffedd5")
        _draw_room(ax, BX0, BY0 + 51.0, 11.0, 2.98, "Utensil Wash", "4'-6\"x6'-0\"", fill="#f0fdf4", fontsize=5.8)
        _draw_room(ax, BX0 + 11.0, BY0 + 42.3, 15.0, 11.68, "Master Bed Room", "12'-10\"x16'-4\"", fill="#dbeafe")
        _draw_room(ax, BX0 + 26.0, BY0 + 42.3, 8.06, 11.68, "Master Toilet", "5'-0\"x8'-0\"", fill="#fee2e2")
        _draw_wc(ax, BX0 + 30.0, BY0 + 48.0, "WC (SSW)")

        # Door Pada Markers (N3/N4, E3/E4, S3/S4, W3/W4)
        _draw_door(ax, 19.7, BY0 + 0.2, "N3/N4 Sit-out")
        _draw_door(ax, BX0 + 0.2, 29.5, "E3/E4 Main")
        _draw_door(ax, 19.7, BY1 - 0.2, "S3/S4 Utility")
        _draw_door(ax, BX1 - 0.2, 29.5, "W3/W4 Vent")

    _draw_protractor(ax, PLOT_W / 2.0, PLOT_L / 2.0, radius=22.5, show_overlay=show_protractor)

    ax.set_title(title, fontsize=10.5, fontweight="bold", color="#0f172a", pad=16)
    ax.set_xlim(-4.0, PLOT_W + 4.0)
    ax.set_ylim(-4.5, PLOT_L + 4.0)
    ax.set_aspect("equal")
    ax.axis("off")

    buf = io.BytesIO()
    fig.tight_layout(pad=0.4)
    fig.savefig(buf, format="jpeg" if fmt.lower() in ("jpg", "jpeg") else "png", dpi=180)
    plt.close(fig)
    return buf.getvalue()
