#!/usr/bin/env python3
"""Measuring sheet for the case: the real pack (cells, nickel, BMS, wires) and the two boards.

Every value the user measured is written on its dimension line; open ones show "?".
Edit MEASURED and rerun. Writes renders/measure-pack.png. Run from the project folder:
    python3 scripts/measure_pack.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

# letter -> value in mm (None = not measured yet)
MEASURED = {
    "A": 110.3,   # stack length across the 6 cells (user, 2026-11-27)
    "B": 69.0,    # end to end at the thickest spot: over the fat cables' solder joints on the strips (user, 2026-11-27)
    "D": 18.3,    # pack height, cells only (user, 2026-11-27)
    "E": 22.8,    # table -> top of the BMS, calculated: D + 1.1 (3M VHB 5952) + 0.1 Kapton + 3.3 BMS (measured 2026-11-20)
    "F": 5.0,     # BMS at its thickest incl. the cables soldered to it, from its underside (user, 2026-11-27)
    "G": 0.83,    # IP2368: board edge -> front of its USB-C port (user, 2026-11-27)
    "H": 2.3,     # Qi coil thickness incl. ferrite, approx. (user, 2026-11-27)
}
TEXT = {
    "A": "stack length, 6 cells",
    "B": "end to end incl. the fat cables' joints",
    "D": "height, cells only",
    "E": "top of the BMS (calc: D + 1.1 VHB 5952\n     + 0.1 Kapton + 3.3 BMS)",
    "F": "BMS thickest, incl. its soldered\n     cables (highest point: 24.5 calc)",
    "G": "USB-C past the IP2368 edge",
    "H": "Qi coil thickness (with ferrite)",
}
def lab(k):
    v = MEASURED[k]
    return "%s = %s" % (k, ("%g" % v) if v is not None else "?")

BLUE, RED, GREY = "#1f5fbf", "#c0392b", "#888"
fig = plt.figure(figsize=(13, 9.5), dpi=110)

def dim(ax, p0, p1, k, off=(0, 0), rot=0, side="c"):
    col = BLUE if MEASURED[k] is not None else RED
    ax.annotate("", p0, p1, arrowprops=dict(arrowstyle="<->", color=col, lw=1.6, shrinkA=0, shrinkB=0))
    mx, my = (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1]
    ax.text(mx, my, lab(k), color=col, fontsize=12, fontweight="bold", ha="center", va="center", rotation=rot,
            bbox=dict(fc="white", ec="none", pad=1.5))

# --- top view: pack from above (seen from behind the phone, like the layout) ---
ax = fig.add_axes([0.03, 0.06, 0.52, 0.88]); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Pack from above (BMS on cells 1–3)", fontsize=13)
D, X0, X1 = 18.38, 5.2, 69.0
for i in range(6):
    y = D * i
    ax.add_patch(FancyBboxPatch((X0, y + 0.3), X1 - X0, D - 0.6, boxstyle="round,pad=0,rounding_size=2",
                                fc="#e8f0e0", ec="#4a7a3a"))
    ax.text(37, y + D / 2, "cell %d" % (i + 1), ha="center", va="center", color="#4a7a3a", fontsize=9)
for (x, y0, y1) in [(4.3, 0.5, 2 * D - 0.5), (4.3, 2 * D + 0.5, 6 * D - 0.5), (69.9, 0.5, 4 * D - 0.5), (69.9, 4 * D + 0.5, 6 * D - 0.5)]:
    ax.add_patch(Rectangle((x - 0.6, y0), 1.2, y1 - y0, fc="#bbb", ec="#555"))
ax.add_patch(Rectangle((6.6, 0.5), 61, 41, fc="#3b6fb4", ec="#1d3c66", alpha=0.35))
ax.text(37, 21, "BMS", ha="center", va="center", fontsize=11, color="#1d3c66")
ax.plot([70.5, 74.5, 74.5], [96, 96, 60], color="#c33", lw=2.5)          # example wire past the strip
ax.text(75.2, 78, "wires,\njoints", fontsize=8, color="#c33", va="center")
dim(ax, (-4, 0), (-4, 6 * D), "A", off=(0, 0), rot=90)
dim(ax, (2.0, 6 * D + 5), (74.5, 6 * D + 5), "B")
ax.plot([2.0, 2.0], [80, 6 * D + 6], color=GREY, lw=0.8, ls=":"); ax.plot([74.5, 74.5], [96, 6 * D + 6], color=GREY, lw=0.8, ls=":")
ax.plot([3.7, 2.0, 2.0], [70, 70, 90], color="#c33", lw=2.5)                # fat cable joint on the left strip
ax.set_xlim(-12, 90); ax.set_ylim(-4, 6 * D + 14)

# --- side view: looking at the cell ends, pack on the table ---
bx = fig.add_axes([0.57, 0.62, 0.41, 0.32]); bx.set_aspect("equal"); bx.axis("off")
bx.set_title("Side view: pack on the table, looking at the cell ends", fontsize=13)
bx.plot([-6, 6 * D + 6], [0, 0], color="k", lw=1.5); bx.text(6 * D + 6, -2.5, "table", ha="right", fontsize=9)
for i in range(6):
    bx.add_patch(Circle((D * i + D / 2, D / 2), D / 2 - 0.2, fc="#e8f0e0", ec="#4a7a3a"))
bx.add_patch(Rectangle((0.5, D + 0.2), 41, 3.3, fc="#3b6fb4", ec="#1d3c66", alpha=0.5))
bx.text(21, D + 1.9, "BMS", ha="center", va="center", fontsize=8, color="white")
bx.plot([30, 34, 40], [D + 3.5, D + 6.5, D + 3.5], color="#c33", lw=2.5)
dim(bx, (D * 4 + D / 2, 0), (D * 4 + D / 2, D), "D", off=(9, 0))
dim(bx, (-3, 0), (-3, D + 3.5), "E", off=(-8, 0))
dim(bx, (45, D + 0.2), (45, D + 6.5), "F", off=(9, 0))
bx.plot([40, 46], [D + 0.2, D + 0.2], color=GREY, lw=0.8, ls=":")
bx.plot([34, 46], [D + 6.5, D + 6.5], color=GREY, lw=0.8, ls=":")
bx.plot([-4, 1], [D + 3.5, D + 3.5], color=GREY, lw=0.8, ls=":")
bx.set_xlim(-20, 6 * D + 8); bx.set_ylim(-5, D + 12)

# --- boards ---
cx = fig.add_axes([0.58, 0.07, 0.19, 0.36]); cx.set_aspect("equal"); cx.axis("off")
cx.set_title("IP2368 from above", fontsize=12)
cx.add_patch(Rectangle((0, 0), 35, 35, fc="#2a6a3a", ec="k"))
cx.add_patch(Rectangle((35 - 7.5 + 2, 13), 7.5, 9, fc="#ccc", ec="k"))
cx.text(17, 17.5, "IP2368", color="white", ha="center", fontsize=10)
cx.plot([35, 35], [24, 33], color=GREY, lw=0.8, ls=":"); cx.plot([37, 37], [22, 33], color=GREY, lw=0.8, ls=":")
dim(cx, (35, 31), (37, 31), "G", off=(0, 4))
cx.set_xlim(-3, 42); cx.set_ylim(-3, 42)

ex = fig.add_axes([0.79, 0.07, 0.19, 0.36]); ex.set_aspect("equal"); ex.axis("off")
ex.set_title("Qi coil from the side", fontsize=12)
ex.add_patch(Rectangle((0, 0), 50, 0.6, fc="#333", ec="k"))
ex.add_patch(Rectangle((0, 0.6), 50, 2.4, fc="#c87533", ec="k"))
ex.text(25, -3, "ferrite (black) + copper winding", ha="center", fontsize=8)
dim(ex, (53, 0), (53, 3), "H", off=(0, 7))
ex.set_xlim(-3, 60); ex.set_ylim(-8, 16)

leg = "\n".join("%s  %s" % (k, TEXT[k]) for k in MEASURED)
ks = list(MEASURED)
fig.text(0.58, 0.60, "\n".join("%s  %s" % (k, TEXT[k]) for k in ks[:4]), fontsize=10, va="top")
fig.text(0.81, 0.60, "\n".join("%s  %s" % (k, TEXT[k]) for k in ks[4:]), fontsize=10, va="top")
fig.text(0.58, 0.47, "red = still to measure, blue = measured (mm)", fontsize=10, color="#444")
fig.savefig("renders/measure-pack.png", metadata={"Software": None})
print(leg)
