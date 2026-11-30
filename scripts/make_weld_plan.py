#!/usr/bin/env python3
"""Weld plan for the 3S2P pack: end views of both sides + top view.

Writes renders/weld-plan.png. Run from the project folder:
    python3 scripts/make_weld_plan.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch

D = 18.3            # measured cell diameter (mm)
L = 65.0            # cell length
R = D / 2
CAP = 4.3           # + cap radius (approx.)
STRIP_W = 10.0      # QUARKZMAN 0.15 x 10 mm
yc = [D * i + R for i in range(6)]          # cell centres, cell 1 at the bottom

# + end of each cell: "L" or "R" (from the 3S2P wiring in STATUS.md)
plus_side = ["R", "R", "L", "L", "R", "R"]

# strips: (side, first cell, last cell, label)
strips = [
    ("L", 0, 1, "B−  (pack −)\n0 V"),
    ("L", 2, 5, "7.02 V"),
    ("R", 0, 3, "3.51 V"),
    ("R", 4, 5, "B+  (pack +)\n10.53 V"),
]
# wire spots: (side, y, label) – between two cells of a strip
wires = [
    ("L", D * 1, "BMS B−\n(thick)"),
    ("L", D * 3, "BMS 8.4 V tap"),
    ("R", D * 2, "BMS 4.2 V tap"),
    ("R", D * 5, "BMS B+\n(thick)"),
]

X_LEFT, X_TOP0, X_RIGHT = 0.0, 45.0, 45.0 + L + 45.0

C_CELL = "#3a8fd0"
C_RING = "#e2574c"
C_CAP = "#e6e6e6"
C_CAN = "#a9adb3"
C_STRIP = "#c4c4c4"
C_KAPTON = "#f2a93b"
C_WIRE = "#f07c00"

fig, ax = plt.subplots(figsize=(16, 10.5), dpi=150)
ax.set_aspect("equal")
ax.axis("off")


def end_view(x0, side):
    for i, y in enumerate(yc):
        if plus_side[i] == side:
            ax.add_patch(Circle((x0, y), R - 0.15, fc=C_RING, ec="#8a2b24", lw=1.2, zorder=1))
            ax.add_patch(Circle((x0, y), CAP, fc=C_CAP, ec="#777", lw=1, zorder=2))
            sign = "+"
        else:
            ax.add_patch(Circle((x0, y), R - 0.15, fc=C_CAN, ec="#555", lw=1.2, zorder=1))
            ax.add_patch(Circle((x0, y), R - 1.6, fc="none", ec="#7d8187", lw=0.8, zorder=2))
            sign = "−"
        sx = x0 - 7.2 if side == "L" else x0 + 7.2
        ax.text(sx, y, sign, ha="center", va="center", fontsize=15, weight="bold", zorder=5)
        ax.text(x0 + (-14 if side == "L" else 14), y + 6.5, f"cell {i + 1}", ha="center",
                va="center", fontsize=9, color="#444")

    for s, a, b, label in strips:
        if s != side:
            continue
        y0, y1 = yc[a] - STRIP_W / 2, yc[b] + STRIP_W / 2
        ax.add_patch(Rectangle((x0 - STRIP_W / 2, y0), STRIP_W, y1 - y0, fc=C_STRIP, ec="#444",
                               lw=1.4, alpha=0.88, zorder=3))
        for i in range(a, b + 1):
            for dx in (-2.2, 2.2):
                for dy in (-1.8, 1.8):
                    ax.add_patch(Circle((x0 + dx, yc[i] + dy), 0.55, fc="#222", ec="none", zorder=4))
        tx = x0 - 23 if side == "L" else x0 + 23
        ax.text(tx, (yc[a] + yc[b]) / 2, f"{label}\n{y1 - y0:.0f} mm strip", ha="center", va="center", fontsize=12,
                weight="bold", color="#1b1b1b",
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#888", lw=0.8))

    for s, y, label in wires:
        if s != side:
            continue
        ax.add_patch(Circle((x0, y), 1.3, fc=C_WIRE, ec="#7a3d00", lw=0.8, zorder=6))
        ax.annotate(label, xy=(x0 + (1.3 if side == "L" else -1.3), y),
                    xytext=(x0 + (27 if side == "L" else -27), y),
                    ha="center", va="center", fontsize=8.5, color="#7a3d00",
                    arrowprops=dict(arrowstyle="-", color=C_WIRE, lw=1.2), zorder=6)

    if side == "R":  # Kapton over the gap between the 1-4 strip and the 5-6 strip
        g0, g1 = yc[3] + STRIP_W / 2 - 1, yc[4] - STRIP_W / 2 + 1
        ax.add_patch(Rectangle((x0 - 6.5, g0), 13, g1 - g0, fc=C_KAPTON, ec="#a86a00",
                               lw=1, alpha=0.75, hatch="///", zorder=5))
        ax.annotate("Kapton over\nthis gap", xy=(x0 + 6.5, (g0 + g1) / 2), xytext=(x0 + 23, (g0 + g1) / 2 - 9),
                    ha="center", va="center", fontsize=9, color="#7a4c00",
                    arrowprops=dict(arrowstyle="-", color="#a86a00", lw=1), zorder=6)


def top_view(x0):
    for i, y in enumerate(yc):
        ax.add_patch(FancyBboxPatch((x0, y - R + 0.4), L, D - 0.8, boxstyle="round,pad=0,rounding_size=2",
                                    fc=C_CELL, ec="#1f5f8f", lw=1, zorder=1))
        plus_left = plus_side[i] == "L"
        rx = x0 if plus_left else x0 + L - 2
        ax.add_patch(Rectangle((rx, y - R + 0.4), 2, D - 0.8, fc=C_RING, ec="none", zorder=2))
        ax.text(x0 + 6, y, "+" if plus_left else "−", ha="center", va="center", fontsize=15,
                weight="bold", color="white", zorder=3)
        ax.text(x0 + L - 6, y, "−" if plus_left else "+", ha="center", va="center", fontsize=15,
                weight="bold", color="white", zorder=3)
        ax.text(x0 + L / 2, y, f"cell {i + 1}", ha="center", va="center", fontsize=11,
                color="white", zorder=3)
    for s, a, b, _ in strips:
        x = x0 - 0.9 if s == "L" else x0 + L + 0.9
        ax.plot([x, x], [yc[a] - STRIP_W / 2, yc[b] + STRIP_W / 2], color="#555", lw=5,
                solid_capstyle="butt", zorder=4)
    ax.text(x0 + L / 2, yc[5] + R + 3, "↑ camera side", ha="center", va="bottom", fontsize=10, color="#555")
    ax.text(x0 + L / 2, -3, "phone bottom edge ↓", ha="center", va="top", fontsize=10, color="#555")


end_view(X_LEFT, "L")
top_view(X_TOP0)
end_view(X_RIGHT, "R")

top = yc[5] + R + 12
ax.text(X_LEFT, top, "LEFT ends", ha="center", fontsize=15, weight="bold")
ax.text(X_LEFT, top - 4, "(looking straight at them)", ha="center", fontsize=9, color="#555")
ax.text(X_TOP0 + L / 2, top, "Pack from above", ha="center", fontsize=15, weight="bold")
ax.text(X_RIGHT, top, "RIGHT ends", ha="center", fontsize=15, weight="bold")
ax.text(X_RIGHT, top - 4, "(looking straight at them)", ha="center", fontsize=9, color="#555")

steps = (
    "1  Left side: 28 mm strip on cells 1–2, 65 mm strip on cells 3–6\n"
    "2  Right side: 65 mm strip on cells 1–4, 28 mm strip on cells 5–6, then Kapton over the gap between them\n"
    "3  Every cell end: 2 welds (= 4 dots) on the centre cap; the strip must not reach past the red ring\n"
    "4  Check, black probe on B−:  right 1–4 strip 3.51 V,  left 3–6 strip 7.02 V,  B+ 10.53 V\n"
    "Orange dots: where the wires to the BMS go (on the strip between two cells; leave them long)"
)
ax.text(X_TOP0 + L / 2, -12, steps, ha="center", va="top", fontsize=11, linespacing=1.7,
        bbox=dict(boxstyle="round,pad=0.8", fc="#f6f6f6", ec="#bbb"))

legend = [
    (C_RING, "+ end with red insulator ring"),
    (C_CAN, "− end (bare can)"),
    (C_STRIP, "nickel 0.15 × 10 mm, one layer"),
    ("#222", "weld dot"),
]
lx, ly = X_LEFT - 20, -60
for (c, t), off in zip(legend, (0, 64, 108, 172)):
    ax.add_patch(Rectangle((lx + off, ly), 4, 4, fc=c, ec="#555", lw=0.6))
    ax.text(lx + off + 6, ly + 2, t, va="center", fontsize=9.5)

ax.set_xlim(X_LEFT - 38, X_RIGHT + 38)
ax.set_ylim(-62, top + 6)
fig.savefig("renders/weld-plan.png", bbox_inches="tight", facecolor="white", metadata={"Software": None})
print("renders/weld-plan.png")
