#!/usr/bin/env python3
"""Measuring sheet: lever microswitch from the 3D-printer endstop boards (phone-presence switch).

Side view (pins down, lever on top) and end view. Every value the user gave is written on its
dimension line; open ones show "?" in red. Edit MEASURED and rerun. Writes renders/measure-switch.png.
Run from the project folder:
    python3 scripts/measure_switch.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

# letter -> value in mm (None = not measured yet)
MEASURED = {
    "L": 12.8,   # body length (user, 2026-12-06)
    "H": 6.5,    # body height, pin side -> top, without lever/plunger (user gave 6.5 x 6.9 x 12.8: which is H, which W = to confirm)
    "W": 6.9,    # body thickness (see H)
    "P": 4.5,    # lever tip above the body top, lever released (user, 2026-12-06)
    "S": 1.6,    # lever tip above the body top at the click (user, about; lever can go flat)
    "T": 13.0,   # lever (metal part) length (user, 2026-12-06; first given as 13.2)
    "K": 1.0,    # lever hinge in from the body end (user, 2026-12-06)
    "U": 3.7,    # lever (metal part) width (user, 2026-12-06)
    "V": 0.3,    # lever thickness (user, 2026-12-06)
    "Q": 2.5,    # pin length below the body, then bent sideways (user)
}
L, H, W = MEASURED["L"], MEASURED["H"], MEASURED["W"]
P = MEASURED["P"] or 3.0; S = MEASURED["S"] or 1.5; T = 2.5; Q = MEASURED["Q"] or 3.5   # drawing only
BLUE, RED = "#1f5fbf", "#c0392b"

def lab(k):
    v = MEASURED[k]
    return "%s = %s" % (k, ("%g" % v) if v is not None else "?")

def dim(ax, p0, p1, k, off=(0, 0)):
    col = BLUE if MEASURED[k] is not None else RED
    ax.annotate("", p0, p1, arrowprops=dict(arrowstyle="<->", color=col, lw=1.6, shrinkA=0, shrinkB=0))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], lab(k), color=col, fontsize=12,
            fontweight="bold", ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5))

fig = plt.figure(figsize=(12, 6.4), dpi=110)
ax = fig.add_axes([0.03, 0.10, 0.94, 0.80]); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Endstop microswitch (bare, off its board): side view and end view", fontsize=13)

# side view: body, 3 pins (C / NO / NC), plunger, wire lever hinged at the left end
ax.add_patch(Rectangle((0, 0), L, H, fc="#333", ec="#111", lw=2))
ax.text(L / 2, H / 2, "1A 125V AC\nC    NO    NC", color="white", fontsize=9, ha="center", va="center")
for x in (1.6, L / 2, L - 1.6):
    ax.add_patch(Rectangle((x - 0.25, -Q), 0.5, Q, fc="#bbb", ec="#777"))
for x in (L / 2 - 3.25, L / 2 + 3.25):
    ax.add_patch(Circle((x, H * 0.72), 0.55, fc="white", ec="#888"))
ax.add_patch(Rectangle((L / 2 + 1.5, H), 1.2, 0.6, fc="#c0392b", ec="#7a1f16"))         # plunger
ax.plot([MEASURED["K"], L + T], [H + 0.3, H + P], color="#999", lw=2.2)                            # lever, released
ax.plot([0.6, L + T], [H + 0.3, H + S], color="#999", lw=1.2, ls="--")                   # lever at the click
ax.text(L + T + 0.4, H + P, "released", fontsize=9, va="center", color="#555")
ax.text(L + T + 0.4, H + S, "clicks", fontsize=9, va="center", color="#555")

dim(ax, (0, -Q - 1.5), (L, -Q - 1.5), "L", (0, -1.2))
dim(ax, (-1.5, 0), (-1.5, H), "H", (-2.4, 0))
dim(ax, (L + T + 6.5, H), (L + T + 6.5, H + P), "P", (2.6, 0))
dim(ax, (L + T + 3.8, H), (L + T + 3.8, H + S), "S", (-2.4, 0))
ax.plot([L, L + T + 7.5], [H, H], color="#aaa", lw=0.6, ls=":")
dim(ax, (MEASURED["K"], H + P + 1.2), (MEASURED["K"] + MEASURED["T"], H + P + 1.2), "T", (0, 1.0))
dim(ax, (0, H - 0.8), (MEASURED["K"], H - 0.8), "K", (0, -1.0))
dim(ax, (L - 1.6 + 1.2, 0), (L - 1.6 + 1.2, -Q), "Q", (1.8, 0))

# end view: W x H
ex = L + T + 13
ax.add_patch(Rectangle((ex, 0), W, H, fc="#333", ec="#111", lw=2))
ax.add_patch(Rectangle((ex + W / 2 - 0.6, H), 1.2, 0.6, fc="#c0392b", ec="#7a1f16"))
ax.text(ex + W / 2, -4.5, "end view", fontsize=9, ha="center", color="#555")
dim(ax, (ex, -1.5), (ex + W, -1.5), "W", (0, -1.2))
U = MEASURED["U"]
ax.add_patch(Rectangle((ex + W / 2 - U / 2, H + 0.6), U, 0.5, fc="#999", ec="#666"))        # lever seen end-on (position across the body: ?)
dim(ax, (ex + W / 2 - U / 2, H + 3.6), (ex + W / 2 + U / 2, H + 3.6), "U", (0, 1.0))
dim(ax, (ex + W + 1.2, H + 0.6), (ex + W + 1.2, H + 1.1), "V", (2.4, 0))

ax.text((ex + W) / 2, -Q - 5.2, "User gave 6.5 x 6.9 x 12.8: read here as H 6.5 (height without lever) and W 6.9 (thickness): confirm.\n"
        "T = lever length (metal part). S is about; the lever can be pressed flat onto the body.", fontsize=9, ha="center", color="#555")
ax.set_xlim(-6, ex + W + 4); ax.set_ylim(-Q - 7, H + P + 4)
fig.savefig("renders/measure-switch.png", metadata={"Software": None})
print("renders/measure-switch.png")
