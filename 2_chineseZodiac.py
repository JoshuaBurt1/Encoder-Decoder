import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

# 12 cycle entries: each slot is a list of stacked (multiply, add) pairs
CYCLE_12 = [
    [("1×79", "1+79")],
    [("2×79", "2+79")],
    [("3×79", "3+79")],
    [("4×1", "4+1"), ("4×2", "4+2")],
    [("5×1", "5+1"), ("5×2", "5+2")],
    [("6×1", "6+1"), ("6×2", "6+2")],
    [("7×24", "7+24"), ("7×45", "7+45")],
    [("8×24", "8+24"), ("8×45", "8+45")],
    [("9×24", "9+24"), ("9×45", "9+45")],
    [("10×92", "10+92"), ("10×235", "10+235")],
    [("11×92", "11+92"), ("11×235", "11+235")],
    [("12×1", "12+1")],
]

# Configuration
START_ANGLE_DEG = 90.0       # Angle of vertex 0 (90 = top, 75 = offset by half a step)
CLOCKWISE = True             # True for 1 -> 12 clockwise, False for counter-clockwise
ORIENTATION_MODE = "raw"     # "raw" (parallel to edge, can be upside-down), "upright", or "radial"
EDGE_OFFSET = 1.05           # Outward distance from each edge midpoint
FONT_SIZE = 14.5
PINK_SLOT_INDICES = {11}     # Standalone 1 entry (12×1 / 12+1)
DIVIDER_POINTS = (1, 7)      # 1-based vertex numbers for the dashed split line
OUTPUT_FILE = "cycle_12.png"

PALETTE = {
    "gold": "#D4AF37",
    "silver": "#9CA3AF",
    "black": "#111827",
    "green": "#15803D",
    "pink": "#EC4899",
}


def entry_color(slot_idx, groups):
    """Color each slot according to operand rules, with pink for the standalone 1 entry."""
    if slot_idx in PINK_SLOT_INDICES:
        return PALETTE["pink"]

    tokens = {
        expr.split("×")[1] if "×" in expr else expr.split("+")[1]
        for mul_expr, add_expr in groups
        for expr in (mul_expr, add_expr)
    }

    if "79" in tokens:
        return PALETTE["gold"]
    if "24" in tokens or "45" in tokens:
        return PALETTE["black"]
    if "92" in tokens or "235" in tokens:
        return PALETTE["green"]
    if "1" in tokens or "2" in tokens:
        return PALETTE["silver"]
    return PALETTE["black"]


def format_slot_text(groups):
    """Build stacked lines for a single cycle slot."""
    lines = []
    for idx, (mul_expr, add_expr) in enumerate(groups):
        if idx > 0:
            lines.append("───")  # Visual separator between stacked pairs
        lines.append(mul_expr)
        lines.append(add_expr)
    return "\n".join(lines)


def compute_rotation_deg(edge_deg, mode):
    if mode == "raw":
        return edge_deg
    if mode == "radial":
        return edge_deg + 90.0
    if mode == "upright":
        rot = edge_deg % 360.0
        if 90.0 < rot < 270.0:
            rot = (rot + 180.0) % 360.0
        return rot
    raise ValueError(f"Unknown ORIENTATION_MODE: {mode}")


def render_cycle_image():
    poly_radius = 3.2

    # 12 vertices of the dodecagon
    vertex_angles = [
        math.radians(START_ANGLE_DEG + i * (-30.0 if CLOCKWISE else 30.0))
        for i in range(12)
    ]
    vertices = np.array([
        [poly_radius * math.cos(a), poly_radius * math.sin(a)]
        for a in vertex_angles
    ])

    fig, ax = plt.subplots(figsize=(13, 13), dpi=220)
    ax.set_facecolor("#FAF9F6")
    fig.patch.set_facecolor("#FAF9F6")

    # Dodecagon outline & subtle guide circle
    dodecagon = Polygon(
        vertices,
        closed=True,
        fill=False,
        edgecolor="#1F2937",
        linewidth=2.2,
        zorder=2,
    )
    ax.add_patch(dodecagon)

    guide_circle = plt.Circle(
        (0, 0), poly_radius, fill=False, linestyle="--",
        linewidth=0.8, color="#9CA3AF", zorder=1
    )
    ax.add_patch(guide_circle)

    # Dashed divider line between two vertices (default: point 1 to point 7)
    pt_a, pt_b = (DIVIDER_POINTS[0] - 1) % 12, (DIVIDER_POINTS[1] - 1) % 12
    ax.plot(
        [vertices[pt_a, 0], vertices[pt_b, 0]],
        [vertices[pt_a, 1], vertices[pt_b, 1]],
        linestyle="--",
        linewidth=1.8,
        color="#374151",
        zorder=2,
    )

    # Vertex markers
    ax.scatter(vertices[:, 0], vertices[:, 1], s=42, color="#111827", zorder=3)

    # Place stacked expressions above each edge midpoint
    max_extent = poly_radius + EDGE_OFFSET
    for i, groups in enumerate(CYCLE_12):
        p1 = vertices[i]
        p2 = vertices[(i + 1) % 12]
        edge_vec = p2 - p1
        edge_len = float(np.linalg.norm(edge_vec))
        tangent = edge_vec / edge_len

        midpoint = 0.5 * (p1 + p2)
        normal = np.array([tangent[1], -tangent[0]])
        if np.dot(normal, midpoint) < 0:
            normal = -normal

        pos = midpoint + EDGE_OFFSET * normal
        max_extent = max(max_extent, float(np.max(np.abs(pos))))

        edge_deg = math.degrees(math.atan2(tangent[1], tangent[0]))
        rot = compute_rotation_deg(edge_deg, ORIENTATION_MODE)

        color = entry_color(i, groups)
        text = format_slot_text(groups)
        ax.text(
            pos[0],
            pos[1],
            text,
            ha="center",
            va="center",
            rotation=rot,
            rotation_mode="anchor",
            fontsize=FONT_SIZE,
            family="monospace",
            fontweight="bold",
            color=color,
            bbox=dict(
                boxstyle="round,pad=0.35",
                facecolor="#FFFFFF",
                edgecolor=color,
                linewidth=1.1,
            ),
            zorder=4,
        )

    ax.set_title(
        f"12-Cycle Dodecagon (start={START_ANGLE_DEG}°, mode={ORIENTATION_MODE})",
        fontsize=15,
        pad=20,
        color="#111827",
    )
    limit = max_extent + 1.8
    ax.set_xlim(-limit, limit)
    ax.set_ylim(-limit, limit)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(OUTPUT_FILE, dpi=220, bbox_inches="tight")
    print(f"Saved {OUTPUT_FILE}")


if __name__ == "__main__":
    render_cycle_image()