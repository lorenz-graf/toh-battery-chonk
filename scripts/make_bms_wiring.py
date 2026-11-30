#!/usr/bin/env python3
"""BMS wiring plan: pack from above with the HW-288 3S 40A BMS on cells 1-3.

Positions are in the phone coordinates of chonk-layout.blend (mm). BMS pad
positions are read off a photo of the board (components up), so +-1 mm.
Writes renders/bms-wiring.png. Run from the project folder:
    python3 scripts/make_bms_wiring.py
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch

D = 18.3
CELL_X0, CELL_X1 = 5.2, 69.0
CELL_Y0 = 2.0
yc = [CELL_Y0 + D * i + D / 2 for i in range(6)]
plus_side = ["R", "R", "L", "L", "R", "R"]
X_STRIP_L, X_STRIP_R = 4.3, 69.9
STRIP_W = 10.0
strips = [("L", 0, 1), ("L", 2, 5), ("R", 0, 3), ("R", 4, 5)]

BMS = (6.6, 2.5, 61.0, 41.0)        # x, y, w, h (layout model)
# pad centres (x, y), from the board photo, mapped onto the layout
pads = {
    "0V": (11.2, 5.2),
    "8.4V": (9.8, 38.8),
    "4.2V": (64.1, 7.9),
    "⊖": (63.4, 21.2),
    "⊕": (63.4, 28.4),
    "12.6V": (62.5, 40.9),
}
Z_UP = 12.4   # strip spot (cell centre height) up over the cell end to the BMS top

# wires: name, strip spot, route (top view), colour, line width, gauge text
wires = [
    ("B−", (X_STRIP_L, CELL_Y0 + D * 1), [pads["0V"]], "#111111", 5.0, "14 AWG (XT30 wire)"),
    ("8.4 V tap", (X_STRIP_L, CELL_Y0 + D * 3), [pads["8.4V"]], "#2a6fdb", 2.0, "28 AWG"),
    ("4.2 V tap", (X_STRIP_R, CELL_Y0 + D * 2), [pads["4.2V"]], "#e3b505", 2.0, "28 AWG"),
    ("B+", (X_STRIP_R, CELL_Y0 + D * 5), [(67.3, CELL_Y0 + D * 5), (67.3, 44.5), pads["12.6V"]],
     "#d62828", 5.0, "14 AWG (XT30 wire)"),
]
pad_of = {"B−": "0V", "8.4 V tap": "8.4V", "4.2 V tap": "4.2V", "B+": "12.6V"}


def route_len(start, pts):
    total, p = 0.0, start
    for q in pts:
        total += math.dist(p, q)
        p = q
    return total + Z_UP


fig, ax = plt.subplots(figsize=(13, 15), dpi=150)
ax.set_aspect("equal")
ax.axis("off")

# Qi coil and fuse (keep clear)
ax.add_patch(Circle((37.1, 73.7), 25, fc="none", ec="#999", lw=1.2, ls="--", zorder=6))
ax.text(37.1, 73.7 + 12, "Qi coil (goes on later)", ha="center", fontsize=9, color="#777", zorder=6)
ax.add_patch(Rectangle((42, 91.0), 20, 5, fc="#f4e3b0", ec="#a07d20", lw=1, zorder=6))
ax.text(52, 97.2, "solar fuse (later)", ha="center", va="bottom", fontsize=8.5, color="#7a5a10", zorder=6)

# cells
for i, y in enumerate(yc):
    ax.add_patch(FancyBboxPatch((CELL_X0, y - D / 2 + 0.4), CELL_X1 - CELL_X0, D - 0.8,
                                boxstyle="round,pad=0,rounding_size=2", fc="#3a8fd0", ec="#1f5f8f",
                                lw=1, zorder=1))
    pl = plus_side[i] == "L"
    rx = CELL_X0 if pl else CELL_X1 - 2
    ax.add_patch(Rectangle((rx, y - D / 2 + 0.4), 2, D - 0.8, fc="#e2574c", ec="none", zorder=2))
    ax.text(CELL_X0 - 9, y, f"cell {i + 1}", ha="right", va="center", fontsize=10, color="#333")
    if y > 45:
        ax.text((CELL_X0 + CELL_X1) / 2, y, "", ha="center")

# strips on the ends (edge-on)
for s, a, b in strips:
    x = X_STRIP_L if s == "L" else X_STRIP_R
    ax.plot([x, x], [yc[a] - STRIP_W / 2, yc[b] + STRIP_W / 2], color="#666", lw=6,
            solid_capstyle="butt", zorder=3)

# BMS
bx, by, bw, bh = BMS
ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0,rounding_size=1",
                            fc="#1f8a3a", ec="#0d4d1e", lw=1.5, zorder=4, alpha=0.95))
ax.text(bx + 9, by + bh / 2, "3S 40A", rotation=90, ha="center", va="center", fontsize=13,
        weight="bold", color="white", zorder=5)
ax.add_patch(Rectangle((bx + 16, by + 1.5), 35, 21, fc="#2f2f2f", ec="none", alpha=0.55, zorder=5))
ax.text(bx + 33.5, by + 12, "10 MOSFETs\n(components up)", ha="center", va="center", fontsize=9,
        color="white", zorder=6)
for name, (px, py) in pads.items():
    ax.add_patch(Rectangle((px - 2.2, py - 2.2), 4.4, 4.4, fc="#d9d9d9", ec="#555", lw=1, zorder=7))
    ax.add_patch(Circle((px, py), 0.8, fc="#333", zorder=8))
    off = {"0V": (5, 1.5), "8.4V": (5, -1.5), "4.2V": (-5, 1.5), "⊖": (-5, 0), "⊕": (-5, 0),
           "12.6V": (-5, -1.5)}[name]
    ax.text(px + off[0], py + off[1], name, ha="left" if off[0] > 0 else "right", va="center",
            fontsize=11, weight="bold", color="white", zorder=8)

# wires
rows = []
for name, start, pts, col, lw, gauge in wires:
    xs = [start[0]] + [p[0] for p in pts]
    ys = [start[1]] + [p[1] for p in pts]
    ax.plot(xs, ys, color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=9)
    ax.add_patch(Circle(start, 1.6, fc="#f07c00", ec="#7a3d00", lw=1, zorder=10))
    length = route_len(start, pts)
    cut = math.ceil((length + 10) / 10)   # +1 cm slack, rounded up to whole cm
    rows.append((name, pad_of[name], gauge, length, cut))
    side = -1 if start[0] < 30 else 1
    ax.annotate(f"{name}\n{cut} cm", xy=start, xytext=(start[0] + side * 13, start[1]),
                ha="center", va="center", fontsize=10.5, weight="bold", color=col if col != "#e3b505" else "#8a6d00",
                arrowprops=dict(arrowstyle="-", color="#999", lw=0.8), zorder=10)

# ⊕ / ⊖ note
ax.annotate("⊕ / ⊖: IP2368, step-down, solar\n(everything else, later)",
            xy=(63.4, 24.8), xytext=(96, 16), ha="left", va="center", fontsize=9.5, color="#333",
            arrowprops=dict(arrowstyle="-", color="#999", lw=0.8), zorder=10)

ax.text((CELL_X0 + CELL_X1) / 2, yc[5] + D / 2 + 4, "↑ camera side", ha="center", fontsize=10, color="#555")
ax.text((CELL_X0 + CELL_X1) / 2, -3, "phone bottom edge ↓", ha="center", va="top", fontsize=10, color="#555")
ax.text(X_STRIP_L - 2, yc[5] + D / 2 + 4, "LEFT ends\n(B− side)", ha="center", fontsize=10, weight="bold")
ax.text(X_STRIP_R + 2, yc[5] + D / 2 + 4, "RIGHT ends\n(B+ side)", ha="center", fontsize=10, weight="bold")
ax.text((CELL_X0 + CELL_X1) / 2, yc[5] + D / 2 + 16, "BMS wiring: pack from above",
        ha="center", fontsize=17, weight="bold")

table = "\n".join(
    f"{n:<10} strip spot → {p:<6} {g:<20} route ≈ {l / 10:.1f} cm → cut {c} cm"
    for n, p, g, l, c in rows)
notes = (
    "Orange dots = the bare spots on the strips (between two cells). Wires go up over the cell end onto the top.\n"
    "Solder: tin the wire first, flux on the strip, hot iron (~380 °C), max 3 s per joint, never over a cell cap.\n"
    "1) Solder all 4 wires to the strips; tape each loose wire end until it goes on the BMS (they are live).\n"
    "2) Then onto the BMS in this order: 0V, 4.2V, 8.4V, 12.6V. 3) Kapton over every strip joint.\n"
    "Wire lengths include ~1 cm slack; trim when the BMS is in place."
)
ax.text((CELL_X0 + CELL_X1) / 2, -10, table, ha="center", va="top", fontsize=10.5, family="monospace",
        linespacing=1.6, bbox=dict(boxstyle="round,pad=0.7", fc="#f6f6f6", ec="#bbb"))
ax.text((CELL_X0 + CELL_X1) / 2, -32, notes, ha="center", va="top", fontsize=10.5, linespacing=1.7)

ax.set_xlim(-30, 140)
ax.set_ylim(-52, yc[5] + D / 2 + 22)
fig.savefig("renders/bms-wiring.png", bbox_inches="tight", facecolor="white", metadata={"Software": None})
for r in rows:
    print(r)
