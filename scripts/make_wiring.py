#!/usr/bin/env python3
"""Chonk circuit: pack, chargers, both 5 V / 9 V step-downs, RP2040-Zero level display and the TOH contacts.

Writes renders/wiring.png. Run from the project folder:
    python3 scripts/make_wiring.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch, Circle

RED, BLK, ORA, PUR, BLU, GRN = "#d62828", "#111111", "#e07b00", "#7b2cbf", "#1d6fd1", "#2a9d3a"
fig, ax = plt.subplots(figsize=(19, 11), dpi=130)
ax.set_xlim(-2, 188); ax.set_ylim(-4, 100); ax.set_aspect("equal"); ax.axis("off")


def wire(pts, c=BLK, lw=2.2):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round", zorder=2)


def dot(x, y, c=BLK): ax.add_patch(Circle((x, y), 0.7, color=c, zorder=5))


def text(x, y, s, size=10, **kw): ax.text(x, y, s, fontsize=size, zorder=6, **kw)


def plus(x, y, c=RED):   # local pack + (BMS P+): short stub with a label
    text(x, y, "⊕", 17, color=c, ha="center", va="center", fontweight="bold")


def gnd(x, y):          # local pack − (BMS P−): ground symbol hanging below (x, y)
    wire([(x, y), (x, y - 2.2)])
    for i, w in enumerate((2.6, 1.7, 0.8)):
        ax.plot([x - w, x + w], [y - 2.2 - i * 0.9] * 2, color=BLK, lw=2.2, zorder=2)


def block(x0, y0, x1, y1, label, fc="#f3f3f3", size=11):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.3", fc=fc, ec=BLK, lw=1.6, zorder=3))
    text((x0 + x1) / 2, (y0 + y1) / 2, label, size, ha="center", va="center", fontweight="bold")


def pin(x, y, s, side):   # pin label inside a block edge
    ha = {"l": "left", "r": "right", "t": "center", "b": "center"}[side]
    dx = {"l": 0.8, "r": -0.8, "t": 0, "b": 0}[side]; dy = {"l": 0, "r": 0, "t": -1.6, "b": 1.6}[side]
    text(x + dx, y + dy, s, 8.5, ha=ha, va="center", color="#333", bbox=dict(fc="none", ec="none", pad=0))


def res(x, y0, y1, label, c=BLK, vertical=True):   # resistor between two points on one axis
    if vertical:
        m = (y0 + y1) / 2; wire([(x, y0), (x, m + 2.5)], c); wire([(x, m - 2.5), (x, y1)], c)
        ax.add_patch(Rectangle((x - 1.1, m - 2.5), 2.2, 5, fc="white", ec=c, lw=2, zorder=4))
        text(x + 1.8, m, label, 9.5, va="center")
    else:
        m = (y0 + y1) / 2; wire([(y0, x), (m - 2.5, x)], c); wire([(m + 2.5, x), (y1, x)], c)
        ax.add_patch(Rectangle((m - 2.5, x - 1.1), 5, 2.2, fc="white", ec=c, lw=2, zorder=4))
        text(m, x + 1.9, label, 9.5, ha="center")


def cap(x, y0, y1, label):
    m = (y0 + y1) / 2; wire([(x, y0), (x, m + 0.5)]); wire([(x, m - 0.5), (x, y1)])
    for yy in (m + 0.5, m - 0.5): ax.plot([x - 1.6, x + 1.6], [yy, yy], color=BLK, lw=2.6, zorder=4)
    text(x + 2.1, m, label, 9.5, va="center")


def diode(xa, xk, y, c, name):   # horizontal diode, anode at xa, cathode at xk (current flows xa -> xk)
    s = 1 if xk > xa else -1
    m = (xa + xk) / 2
    wire([(xa, y), (m - 1.4 * s, y)], c); wire([(m + 1.4 * s, y), (xk, y)], c)
    ax.add_patch(Polygon([(m - 1.4 * s, y + 1.4), (m - 1.4 * s, y - 1.4), (m + 1.4 * s, y)], fc=BLK, ec=BLK, zorder=4))
    ax.plot([m + 1.4 * s] * 2, [y - 1.5, y + 1.5], color=BLK, lw=2.6, zorder=4)
    text(m, y + 2.4, name, 9.5, ha="center", fontweight="bold")
    # the real part below the symbol: black body, grey stripe at the cathode end
    by = y - 5.2
    ax.add_patch(FancyBboxPatch((m - 2.6, by - 0.9), 5.2, 1.8, boxstyle="round,pad=0.15", fc="#222", ec="#222", zorder=4))
    ax.add_patch(Rectangle((m + 1.5 * s - 0.45, by - 0.95), 0.9, 1.9, fc="#bbb", ec="#bbb", zorder=5))
    ax.plot([m - 4.2, m - 2.7], [by, by], color="#777", lw=1.5, zorder=3); ax.plot([m + 2.7, m + 4.2], [by, by], color="#777", lw=1.5, zorder=3)
    text(m, by - 2.4, "stripe → RP 5V" if s > 0 else "RP 5V ← stripe", 8.5, ha="center", color="#555")


def switch(x0, x1, y, label, c=RED, push=True):   # horizontal switch: lever (push = pushbutton cap)
    wire([(x0, y), (x0 + 1.5, y)], c); wire([(x1 - 1.5, y), (x1, y)], c)
    ax.add_patch(Circle((x0 + 1.5, y), 0.45, fc="white", ec=c, lw=1.6, zorder=4))
    ax.add_patch(Circle((x1 - 1.5, y), 0.45, fc="white", ec=c, lw=1.6, zorder=4))
    if push:
        ax.plot([x0 + 1.2, x1 - 1.2], [y + 1.4, y + 1.4], color=BLK, lw=2, zorder=4)
        ax.plot([(x0 + x1) / 2] * 2, [y + 1.4, y + 3.0], color=BLK, lw=2, zorder=4)
    else:
        ax.plot([x0 + 1.5, x1 - 1.3], [y + 0.3, y + 2.4], color=BLK, lw=2, zorder=4)
    text((x0 + x1) / 2, y - 2.6, label, 9, ha="center", va="top")


# --- title / key ---
text(0, 97, "Chonk circuit", 18, fontweight="bold")
text(0, 93.2, "⊕ = BMS P+ (pack +)     ⊖ (ground symbol) = BMS P− (never the cells' 0 V / B−)     "
     "every ⊕ is the same point, every ⊖ is the same point", 10.5, color="#333")

# --- pack and the big loads (16 AWG) ---
block(2, 70, 18, 86, "Pack 3S2P\n+ BMS", fc="#fde2e2", size=10)
wire([(18, 81), (24, 81)], RED, 3.5); plus(26, 81); pin(18, 81, "P+", "r")
wire([(18, 74), (24, 74)], BLK, 3.5); gnd(24, 74); pin(18, 74, "P−", "r")
for y, name in ((58, "IP2368\n(USB-C)"), (44, "Qi board")):
    plus(3, y); wire([(5, y), (9, y)], RED, 3.5); block(9, y - 4.5, 21, y + 4.5, name, size=9.5)
    wire([(21, y), (25, y)], BLK, 3.5); gnd(25, y)
plus(3, 28); wire([(5, 28), (6, 28)], RED, 3.5)
ax.add_patch(Rectangle((6, 27.0), 5, 2, fc="white", ec=RED, lw=2, zorder=4)); text(8.5, 30.2, "fuse 5 A", 9, ha="center")
wire([(11, 28), (13, 28)], RED, 3.5); block(13, 23.5, 21, 32.5, "XT30\nsolar", size=9.5)
wire([(21, 28), (25, 28)], BLK, 3.5); gnd(25, 28)
text(2, 14, "16 AWG: pack → IP2368,\nQi board, fuse → XT30", 9, color="#555")

# --- pack voltage divider -> GP27 ---
plus(40, 90); wire([(40, 88), (40, 82)], RED)
res(40, 82, 60, "1 MΩ", RED); wire([(40, 60), (40, 34)], BLU); dot(40, 34, BLU)
res(40, 34, 14, "330 kΩ"); gnd(40, 14)
wire([(40, 34), (52, 34)], BLU); dot(52, 34, BLU); cap(52, 34, 14, "100 nF"); gnd(52, 14)
wire([(52, 34), (100, 34)], BLU)
text(55, 35.3, "pack voltage", 9, color=BLU)

# --- step-down B (5 V, level button) ---
plus(54, 77); switch(56, 66, 77, "level button\n(RP RESET button,\none leg per long side)")
wire([(66, 77), (70, 77)], RED)
block(70, 64, 82, 80, "Mini-360\nB  5.06 V", fc="#fff1dc", size=10)
pin(70, 77, "IN+", "l"); pin(70, 67, "IN−", "l"); pin(82, 77, "OUT+", "r"); pin(82, 67, "OUT−", "r")
wire([(70, 67), (66, 67)]); gnd(66, 67)
text(76, 61.5, "OUT− = IN−\n(joined on board)", 8, color="#777", va="top", ha="center")
wire([(82, 77), (88, 77)], ORA); dot(88, 77, ORA)
diode(91, 103, 77, ORA, "D1  1N5817")
wire([(103, 77), (112, 77)], ORA); dot(112, 77, ORA)
# button sense divider (before D1) -> GP14
res(88, 77, 54, "10 kΩ", ORA); dot(88, 54, BLU)
wire([(88, 54), (100, 54)], BLU); text(89.5, 55.3, "button sense", 9, color=BLU)
res(88, 54, 42, "20 kΩ"); gnd(88, 42)

# --- RP2040-Zero ---
block(100, 26, 124, 62, "", fc="#e4efff"); text(113, 42, "RP2040-Zero\n(WS2812\non GP16)", 11, ha="center", va="center", fontweight="bold")
pin(112, 62, "5V", "t"); pin(100, 54, "GP14", "l"); pin(100, 34, "GP27", "l"); pin(112, 26, "GND", "b")
pin(124, 39, "GP15", "r"); pin(124, 31, "GP26", "r"); pin(124, 45, "GP29", "r"); pin(124, 27, "GP28", "r")
wire([(124, 45), (128, 45), (128, 39)], BLU); dot(128, 39, BLU)   # GP29 bridged to GP15 (I2C0: 0x50 memory chip)
wire([(124, 27), (131, 27), (131, 31)], BLU); dot(131, 31, BLU)   # GP28 bridged to GP26
text(126, 23.5, "GP28/29 bridged to GP26/15:\nanswers 0x50 (memory chip)", 8.5, color=BLU, va="top")
wire([(112, 62), (112, 88)], ORA)
text(111, 84, "5V node", 9, color=ORA, ha="right")
wire([(112, 26), (112, 22)]); gnd(112, 22)

# --- TOH pin 7 -> D2 -> 5V node ---
wire([(112, 88), (118, 88)], ORA)
diode(130, 118, 88, ORA, "D2  1N5817")
wire([(130, 88), (160, 88), (160, 86)], ORA)

# --- step-down A (9 V, phone) ---
plus(116, 73); switch(118, 128, 73, "presence switch\n(C → NO, pressed\nby the phone)", push=False)
wire([(128, 73), (132, 73)], RED)
block(132, 62, 146, 78, "Mini-360\nA  8.9 V", fc="#efe4ff", size=10)
pin(132, 73, "IN+", "l"); pin(132, 65, "IN−", "l"); pin(146, 73, "OUT+", "r"); pin(146, 65, "OUT−", "r")
wire([(132, 65), (130, 65)]); gnd(130, 65)
wire([(146, 73), (154, 73)], PUR, 2.6); wire([(146, 65), (154, 65)], BLK, 2.6)

# --- TOH contact board ---
block(154, 16, 168, 86, "", fc="#eaf6ea")
text(161, 95.5, "TOH contact\nboard", 11, ha="center", va="top", fontweight="bold")
for y, s in ((84, "7  5V out"), (73, "1  VIN"), (65, "2  GND"), (39, "5  SCL"), (31, "6  SDA")):
    text(154.8, y, s, 9.5, va="center")
for y, s in ((55, "3  ID"), (47, "4  INT")):
    text(167.2, y, s, 9.5, va="center", ha="right")
wire([(160, 86), (160, 84.8)], ORA)
wire([(124, 39), (154, 39)], BLU); wire([(124, 31), (154, 31)], BLU)
wire([(168, 55), (172, 55)]); res(55, 172, 180, "10 kΩ (CHIP ID)", vertical=False); wire([(180, 55), (182, 55)]); gnd(182, 55)
wire([(168, 47), (174, 47)]); gnd(174, 47)
text(154, 12, "ID resistor and INT → ⊖ sit on the\ncontact board; 5 wires go down the\ncover's channel: 7, 1, 2, 5, 6", 8.5, color="#555", va="top")

# --- note on the diodes ---
text(60, 6, "Diodes: current flows from the triangle to the bar. Bar = stripe on the part = cathode, always toward "
     "the RP's 5V pin.\nD1 keeps the phone's 5 V out of step-down B (else GP14 reads 'button' whenever the phone powers "
     "the RP).\nD2 keeps step-down B's 5 V off the exposed pin 7 contact and out of the phone.", 10, va="top",
     bbox=dict(boxstyle="round,pad=0.5", fc="#fffbe6", ec="#e0c060"))

fig.savefig("renders/wiring.png", bbox_inches="tight", facecolor="white")
print("wrote renders/wiring.png")
