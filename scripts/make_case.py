# Chonk case: a printed SHELL (walls + roof, holds pack, boards, Qi coil, XT30, RP2040-Zero, level button) screwed
# onto a modified cTOH-M COVER (clips onto the phone like any TOH). The shell also covers the camera area left of the
# board corner as a flat plate level with the stock bump roof (the stock bump's camera windows and cavity built in, a
# cone over the flash), so no separate bump part is needed.
# Assembly: shell upside down on the table (roof down) = a tray; Qi coil into the roof pocket, pack, boards, XT30,
# RP2040-Zero in; wire up; cover on top, M2 countersunk screws from the phone side into the shell (heads flush,
# hidden by the phone).
# Print: shell roof down (45 deg slope/chamfer; the flat camera plate's top face then hangs ~23 mm above the bed and
# needs supports under it); cover outside face down as usual. ASA/PETG, not PLA.
# Openings are closed shapes: USB-C = rounded plug opening + a port-shaped pocket behind it (the IP2368 goes in
# shifted 0.83 to the left, a recess in the left wall gives the room, then slides right so the port enters its pocket;
# a ledge holds it in the tray until the cover's VHB grabs it). XT30 = male-shell outline with chamfered + corners;
# the female (wires soldered first, threaded in) is pushed in from OUTSIDE until its flange hits the back wall, then
# glued (CA/epoxy). Button = SMD tactile in a pocket behind a flexible tongue in the right wall.
#
# Layout coords (as chonk-layout.blend): x mm from the phone's LEFT edge seen from behind, y from the bottom edge,
# z up from the phone's back (cover outside face z 1.4). Exported in Jolla's model frame like the other projects
# (X = 37.1 - x, Y = y - 78.8, Z = -1.6 - z), so the STLs load into the layout with the TOH frame's transform.
# Measured inputs (STATUS.md, renders/measure-pack.png): stack 110.3, end to end incl. joints 69.0 (cavity 70),
# cells 18.3, BMS top incl. cables 24.5 (calc), IP2368 USB-C 0.83 past the board, Qi coil 50 x 2.3.
# Run from the project folder: freecadcmd -c "exec(open('scripts/make_case.py').read())"
import os, math, Part, MeshPart, Mesh, FreeCAD as App
V = App.Vector
REPO = os.getcwd()
assert os.path.exists(os.path.join(REPO, "STATUS.md")) or os.path.exists(os.path.join(REPO, "README.md")), "run from the project folder"
TOH_DESIGNS = os.environ.get("TOH_DESIGNS", os.path.join(REPO, "..", "3d", "og jolla stuff"))
def src(name):
    for sub in ("", "cTOH-M", "jolla"):
        p = os.path.join(TOH_DESIGNS, sub, name)
        if os.path.exists(p): return p
    raise FileNotFoundError(name + " (set TOH_DESIGNS to a clone of github.com/sailfishos/toh-designs)")
OUT = os.path.join(REPO, "model"); os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
CTOHM = App.Matrix(-1, 0, 0, -0.23,  0, 0, -1, -78.65,  0, -1, 0, 0,  0, 0, 0, 1)   # cTOH-M source -> model frame
M2L = App.Matrix(-1, 0, 0, 37.1,  0, 1, 0, 78.8,  0, 0, -1, -1.6,  0, 0, 0, 1)      # model frame -> layout
L2M = App.Matrix(-1, 0, 0, 37.1,  0, 1, 0, -78.8,  0, 0, -1, -1.6,  0, 0, 0, 1)     # layout -> model frame

# --- sizes ---
PLATE = 1.4                    # cover outside face (layout z)
WALL, ROOF_T = 1.5, 1.2
ROOF_IN = 26.4                 # BMS top incl. cables 24.5 calc (+1.9; under the coil 4.4 free for wires)
ROOF_OUT = ROOF_IN + ROOF_T
CAV_X = (2.1, 72.1)            # 70 inside (pack 69.0 incl. joints)
CAV_Y = (1.3, 112.1)           # 110.8 inside (stack 110.3)
TOP_Y = CAV_Y[1] + 1.4         # outer end of the cell part (camera bump from 114.2)
STACK, R, PLAY = 110.3, 18.3 / 2, 0.3
PITCH = STACK / 6
PACK_Y0 = (CAV_Y[0] + CAV_Y[1] - STACK) / 2
CELL_Z = PLATE + R
def cell_y(i): return PACK_Y0 + (i + 0.5) * PITCH          # axis of cell i (0..5)
ANG = math.radians(47)         # slope toward the camera (<= 45 deg overhang when printed roof down)
CORNER_X = 35.1                # left outer wall of the board corner (flash at x 25.8-30.2)
CHAMFER0 = 20.4                # outer chamfer toward the flash starts at (CORNER_X, CHAMFER0), 45 deg
# boards (corner): IP2368 35 x 35 on 1.1 mm VHB on the cover, its edge against the right wall
IP_X, IP_Y = (CAV_X[1] - 35.0, CAV_X[1]), (118.9, 153.9)
IP_Z0 = PLATE + 1.1            # board underside
USB_ZC = IP_Z0 + 1.6 + 1.6     # port centre (board 1.6, port 3.2 high)
USB_YC = sum(IP_Y) / 2
PLUG_W, PLUG_H, PLUG_R = 12.6, 7.2, 2.5   # plug overmold opening (rounded)
PORT_W, PORT_H, PORT_R = 9.3, 3.6, 1.5    # pocket for the port's front 0.83 (port 8.94 x 3.26 + play)
USB_OUT = 0.83                 # port front past the board edge (measured G)
IP_SLIDE = USB_OUT + 0.2       # sideways room needed to get the port into its pocket
LEDGE_Y = ((121.0, 125.0), (148.0, 152.0))   # ledges over the board's free left strip (parts start at x 40.4)
QI = (36.7, 72.0, 118.8, 154.1)  # Qi board footprint; top face (parts up) at z 16.0, hangs on 4 posts (VHB 1.1)
QI_TOP = 16.0
COIL_C, COIL_R, COIL_POCKET = (37.1, 73.7), 25.3, 0.4
XT_X, XT_Z = 54.9, 21.0        # XT30 female axis (back wall top 23.8 = flange top passes under the RP2040)
XT_OPEN = (10.8, 6.6, 0.6)     # male shell 10.4 x 6.2 + 0.2; + side corners chamfered 0.6 (the female's 10.2 x 5.6
                               # flange still passes: corner sum 7.9 < 8.1)
XT_FL = (10.5, 5.9)            # flange pocket (10.2 x 5.6 + play), 4 long, back wall behind it
XT_CUPS = (9.0, 4.4)           # back-wall slot for the solder cups with heat shrink
# level button: SMD tactile 4.6 x 3.4 x 3.11 (user), plunger toward the right wall, pressed through a tongue in the wall
BTN_Y, BTN_Z = USB_YC, 19.5    # above the USB-C, clear of the Qi board (top 16.0)
BTN = (4.6, 3.4, 3.11)
TONGUE = (6.0, 6.5, 0.5)       # tongue width (y), length (z, hinge at the top), slot width
# flat camera plate (part of the shell): level with the stock bump roof
CAM_TOP = 4.6
FLASH_C, FLASH_R, FLASH_CONE = (29.5, 134.0), 3.0, math.radians(25)   # flash hole of the cTOH-M frame (sliced)
# RP2040-Zero (USB-C and buttons desoldered, user) lies flat under the roof in the corner, parts up, 23.5 along x,
# 18 along y. Its WS2812 (2 x 2 mm, centred across the board, centre 9 mm in from the short edge opposite the USB-C,
# user; that edge points +x) sits in a snug square sleeve that continues as a square window through the roof. The
# window is centred on the flat top beside the cameras (x from the chamfer top to the outer edge, y from the slope's
# end to the top edge). No feet: the board sits in an INDENT in the roof's underside: its top edge strip (RP_RIM wide,
# all round) lies flat against the shell, the parts area is a pocket cut up into the roof (0.6 roof left over it), and
# a 0.5 deep recess around the outline locates it. The XT30's back wall and solder cups pass under the board.
RP_PARTS = 1.4                 # tallest part on top once USB-C and buttons are off (LDO SOT-23 ~1.1-1.45; not measured)
RP_RIM = 1.0                   # edge strip of the board's top face that touches the shell (castellated pads; wire from below)
RP_POCKET_TOP = ROOF_OUT - 0.6 # parts pocket ceiling (roof 0.6 thick over it)
RP_PCB_TOP = RP_POCKET_TOP - RP_PARTS
LED_W, LED_H = 2.0, 0.85       # WS2812 2020 (user: ~2 x 2)
LED_SQ = LED_W + 0.2           # sleeve / window inside
SLEEVE_Z0 = 0.5                # sleeve ends 0.5 above the PCB: grips the LED's top 0.35, clears small parts (0402/0603) next to it
FLAT_X = (CORNER_X + (ROOF_OUT - CHAMFER0), 73.61)
FLAT_Y = (TOP_Y, 157.05)
LED_XY = (sum(FLAT_X) / 2, sum(FLAT_Y) / 2)
RP_X = (LED_XY[0] + 9.0 - 23.5, LED_XY[0] + 9.0)
RP_Y = (LED_XY[1] - 9.0, LED_XY[1] + 9.0)
# screws: M2 x 5 countersunk from the phone side into heat-set inserts (user has M2 x 5 and inserts "M2*2*3.5",
# read as 2 long, 3.5 OD). M2 x 5: 1.2 head in the 1.4 plate, tip at z 5.0. Too long for bosses next to the end cells
# (the tip would reach into cell 1/6), so only the 2 pillars in the bridge zone hold screws. The 2 screw ribs that
# used to sit in the V-groove between cells 1/2 and 5/6 are gone (2026-12-16): the welded, wired pack can't pass them
# when it goes in from the open side (on the first print they had to be cut off).
INSERT_D, INSERT_L = 3.3, 2.0  # hole for the 3.5 OD insert, pressed in from the shell's open (cover) side
SCREW_TIP = 5.0                # layout z of the M2 x 5 tip
RIB_GROOVES = ()               # no screw ribs (they blocked the pack)
RIB_TOP_H = 5.0                # rib height above the plate (between the strips)
STRIP_Z = 5.3                  # nickel strips start at ~z 5.55: rib ends stay below this
SCREWS = [(39.0, 115.0, "pillar"), (70.0, 115.0, "pillar")]   # pillars merge into the side walls (tangent = non-manifold mesh)
PILLAR_R = 2.6
def screw_xy(sc): return (sc[0], (cell_y(sc[1]) + cell_y(sc[1] + 1)) / 2) if sc[2] == "rib" else (sc[0], sc[1])

def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def prism_yz(pts, x0=-10, x1=90):
    return Part.Face(Part.makePolygon([V(x0, y, z) for y, z in pts] + [V(x0, pts[0][0], pts[0][1])])).extrude(V(x1 - x0, 0, 0))
def prism_xz(pts, y0=-10, y1=200):
    return Part.Face(Part.makePolygon([V(x, y0, z) for x, z in pts] + [V(pts[0][0], y0, pts[0][1])])).extrude(V(0, y1 - y0, 0))
def one(s):
    if len(s.Solids) > 1:
        f = s.Solids[0].fuse(s.Solids[1:]).removeSplitter()
        if f.isValid(): s = f
    return s

# --- cover (model frame) and its layout copy ---
import sys; sys.path.insert(0, os.path.join(REPO, "..", "toh-devkit", "scripts")); import ctohm_base as B
cover_m = B.frame()   # the TOH DevKit's cleaned-up cTOH-M frame: ring recess and clip slots filled, side-wall ribs removed
cover_l = cover_m.copy(); cover_l.transformShape(M2L)
wires = cover_l.slice(V(0, 0, 1), 0.05)
outline = max(wires, key=lambda w: Part.Face(w).Area)
ob = outline.BoundBox
print("cover outline at z 0.05: x %.2f-%.2f y %.2f-%.2f" % (ob.XMin, ob.XMax, ob.YMin, ob.YMax))
Y_TOP = ob.YMax

# --- slope toward the camera: a line at ANG tangent to cell 6 grown by play (+ wall) ---
C6 = (cell_y(5), CELL_Z)
n = (math.sin(ANG), math.cos(ANG)); t = math.tan(ANG)
def slope_line(r):
    T = (C6[0] + r * n[0], C6[1] + r * n[1])
    return lambda y: T[1] - (y - T[0]) * t, T
z_out, T_out = slope_line(R + PLAY + WALL)
z_in, T_in = slope_line(R + PLAY)
ys_out = T_out[0] - (ROOF_OUT - T_out[1]) / t
ys_in = T_in[0] - (ROOF_IN - T_in[1]) / t
print("slope: outer from y %.1f (z %.1f) to y %.1f (z %.1f); inner roof ends at y %.1f" % (ys_out, ROOF_OUT, TOP_Y, z_out(TOP_Y), ys_in))
coil_ymax_at_corner = COIL_C[1] + math.sqrt(COIL_R ** 2 - (CORNER_X - COIL_C[0]) ** 2)
print("CHECK coil pocket edge at x %.1f reaches y %.1f, inner roof flat until y %.1f" % (CORNER_X, coil_ymax_at_corner, ys_in))

def relief(z_line, ys, y_end, chamfer0):
    py = prism_yz([(ys, 60), (ys, z_line(ys)), (y_end, z_line(y_end)), (y_end, -5), (250, -5), (250, 60)])
    px = prism_xz([(-10, chamfer0 - (CORNER_X + 10)), (CORNER_X + 60, chamfer0 + 60), (-10, chamfer0 + 60)])
    return py.common(px)

A = box(-5, 80, -5, TOP_Y, -2, 40); B = box(CORNER_X, 80, 100, 250, -2, 40)
outer = Part.Face(outline).extrude(V(0, 0, ROOF_OUT - 0.05)).common(A.fuse(B))
outer = outer.cut(relief(z_out, ys_out, TOP_Y, CHAMFER0))
# flat camera plate: fills the camera area left of the board corner up to the bump roof; the stock bump's cavity and
# windows are cut/fused in (as in toh-devkit make_wide_bump.py), its flange in the cover opening is left out
stock = max(Part.read(src("2-Bump-Final2_with_integrated_supports.step")).Solids, key=lambda x: x.Volume).transformGeometry(CTOHM)
stock.transformShape(M2L)
cam = Part.Face(outline).extrude(V(0, 0, CAM_TOP - 0.05)).common(box(-5, CORNER_X, CAV_Y[1], 250, -2, 40))
cav_w = min(stock.slice(V(0, 0, 1), 1.45), key=lambda w: w.BoundBox.DiagonalLength)
cav_w.translate(V(0, 0, 1.0 - 1.45))
cam = cam.cut(Part.Face(cav_w).extrude(V(0, 0, CAM_TOP + 1)))
cam = cam.fuse(stock.common(box(-5, 80, 100, 250, PLATE, 40)))
def flash_cone(z0=PLATE - 0.6):
    h = CAM_TOP - z0 + 0.5
    return Part.makeCone(FLASH_R, FLASH_R + h * math.tan(FLASH_CONE), h, V(FLASH_C[0], FLASH_C[1], z0))
outer = outer.fuse(cam.cut(flash_cone()))
inner_face = Part.Face(outline).makeOffset2D(-WALL)
inner_face.translate(V(0, 0, -1.05))
Ai = box(CAV_X[0], CAV_X[1], CAV_Y[0], CAV_Y[1], -2, 40); Bi = box(CORNER_X + WALL, CAV_X[1], 100, 250, -2, 40)
inner = inner_face.extrude(V(0, 0, ROOF_IN + 1)).common(Ai.fuse(Bi))
inner = inner.cut(relief(z_in, ys_in, CAV_Y[1], CHAMFER0 - WALL * math.sqrt(2)))
shell = outer.cut(inner)
ib = inner.BoundBox
print("cavity x %.2f-%.2f y %.2f-%.2f, roof inside z %.1f, outside z %.1f" % (ib.XMin, ib.XMax, ib.YMin, ib.YMax, ROOF_IN, ROOF_OUT))

# --- added parts (clipped to the outer body so nothing pokes out) ---
adds = []
for x, y in [(QI[0] + 1.6, QI[2] + 1.6), (QI[1] - 1.6, QI[2] + 1.6), (QI[0] + 1.6, QI[3] - 1.6), (QI[1] - 1.6, QI[3] - 1.6)]:
    adds.append(Part.makeCylinder(1.5, ROOF_OUT, V(x, y, QI_TOP + 1.1)))                  # Qi board posts (VHB on the ends)
# XT30 holder block: floor 0.1 above the Qi board's parts (top 17.6, estimate, up to y 148.4), deeper beyond them;
# cut away under the RP2040 down to 0.2 below its PCB
xb = box(XT_X - 7.3, XT_X + 7.3, Y_TOP - 14.2, 148.6, 17.7, ROOF_IN + 0.5).fuse(box(XT_X - 7.3, XT_X + 7.3, 148.6, Y_TOP - 1.0, XT_Z - 3.9, ROOF_IN + 0.5))
xb = xb.cut(box(RP_X[0] - 0.3, RP_X[1] + 0.3, RP_Y[0] - 0.3, RP_Y[1] + 0.3, RP_PCB_TOP - 1.0 - 0.2, 40))
adds.append(xb)
# IP2368 ledges (hold the board in the tray until the cover's VHB grabs it)
for y0, y1 in LEDGE_Y:
    adds.append(box(CORNER_X + WALL - 0.1, IP_X[0] + 0.5, y0, y1, IP_Z0 + 1.65, IP_Z0 + 2.6))
# button holder: hangs from the roof, pocket open toward the wall and downward (button pushed up into it, dab of glue);
# joined to the wall only beside the tongue so the tongue stays free
bx_back = CAV_X[1] - 0.6 - 0.1 - BTN[2]                 # 0.6 nub, 0.1 gap to the plunger
hy = TONGUE[0] / 2 + TONGUE[2]
adds.append(box(bx_back - 1.0, CAV_X[1] - 0.7, BTN_Y - hy - 1.5, BTN_Y + hy + 1.5, BTN_Z - BTN[1] / 2 - 0.8, ROOF_IN + 0.5))
for y0 in (BTN_Y - hy - 1.5, BTN_Y + hy + 0.5):
    adds.append(box(CAV_X[1] - 0.8, CAV_X[1] + 0.1, y0, y0 + 1.0, BTN_Z - BTN[1] / 2 - 0.8, ROOF_IN + 0.5))
t_z0 = BTN_Z - 1.5                                       # tongue's free end (nub at BTN_Z)
adds.append(Part.makeCylinder(0.9, 0.6 + 0.05, V(CAV_X[1] + 0.05, BTN_Y, BTN_Z), V(-1, 0, 0)))   # nub on the tongue
# indent: solid from the roof down to the board's top face over its whole outline (pocket cut below), plus a 0.5 lip
# around the outline (0.15 play)
adds.append(box(RP_X[0] - 0.95, RP_X[1] + 0.95, RP_Y[0] - 0.95, RP_Y[1] + 0.95, RP_PCB_TOP - 0.5, ROOF_IN + 0.5)
            .cut(box(RP_X[0] - 0.15, RP_X[1] + 0.15, RP_Y[0] - 0.15, RP_Y[1] + 0.15, RP_PCB_TOP - 1, RP_PCB_TOP)))
sleeve = box(LED_XY[0] - LED_SQ / 2 - 0.6, LED_XY[0] + LED_SQ / 2 + 0.6, LED_XY[1] - LED_SQ / 2 - 0.6, LED_XY[1] + LED_SQ / 2 + 0.6,
             RP_PCB_TOP + SLEEVE_Z0, RP_POCKET_TOP + 0.1)   # square sleeve around the LED, hangs from the pocket ceiling
holes = []
for g in RIB_GROOVES:   # rib in the groove between cells g and g+1, from wall to wall
    y0, y1 = cell_y(g), cell_y(g + 1)
    rib = box(CAV_X[0] - 0.5, CAV_X[1] + 0.5, y0, y1, 0, PLATE + RIB_TOP_H)
    for yc in (y0, y1):
        rib = rib.cut(Part.makeCylinder(R + PLAY, 100, V(-10, yc, CELL_Z), V(1, 0, 0)))
    for xa, xb_ in ((CAV_X[0] - 1, 5.2), (69.0, CAV_X[1] + 1)):          # under the nickel strips at the pack ends
        rib = rib.cut(box(xa, xb_, y0, y1, STRIP_Z, 20))
    adds.append(rib)
for sc in SCREWS:
    x, y = screw_xy(sc)
    if sc[2] == "pillar":
        adds.append(Part.makeCylinder(PILLAR_R, ROOF_OUT, V(x, y, 0)))
    holes.append(Part.makeCylinder(INSERT_D / 2, PLATE + INSERT_L + 0.4 + 1, V(x, y, -1)))   # insert
    holes.append(Part.makeCylinder(1.05, SCREW_TIP + 0.4 + 1, V(x, y, -1)))                   # screw beyond the insert
    if sc[2] == "rib":
        hw = lambda h: ((cell_y(sc[1] + 1) - cell_y(sc[1])) - 2 * math.sqrt(2 * (R + PLAY) * h - h * h)) / 2
        print("rib screw (%.1f, %.2f): rib half-width %.2f at the insert top, %.2f at the screw tip (insert r %.2f, screw hole r 1.05)" %
              (x, y, hw(INSERT_L), hw(SCREW_TIP + 0.4 - PLATE), INSERT_D / 2))
shell = shell.fuse([a.common(outer) for a in adds])

# --- cuts ---
cuts = []
cuts.append(Part.makeCylinder(COIL_R, COIL_POCKET + 0.01, V(COIL_C[0], COIL_C[1], ROOF_IN - 0.01)))          # coil pocket
def rrect_x(x0, x1, yc, zc, w, h, r):   # rounded rectangle in the yz plane, extruded along x
    b = Part.makeBox(x1 - x0, w, h, V(x0, yc - w / 2, zc - h / 2))
    return b.makeFillet(r, [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).x) > 0.99])
port_front = IP_X[1] + USB_OUT
cuts.append(rrect_x(port_front - 0.05, 80, USB_YC, USB_ZC, PLUG_W, PLUG_H, PLUG_R))                         # plug overmold
cuts.append(rrect_x(CAV_X[1] - 1, port_front + 0.1, USB_YC, USB_ZC, PORT_W, PORT_H, PORT_R))               # port pocket
cuts.append(box(CORNER_X + WALL - (IP_SLIDE - (IP_X[0] - CORNER_X - WALL)), CORNER_X + WALL + 0.1,
                IP_Y[0] - 0.5, IP_Y[1] + 0.5, PLATE - 0.1, IP_Z0 + 1.6 + 0.3))                              # slide-in recess, left wall
yt = Y_TOP
w, h, c = XT_OPEN
xs = [(-w / 2, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2, h / 2)]
dprof = Part.Face(Part.makePolygon([V(XT_X + x, yt + 1, XT_Z + z) for x, z in xs] + [V(XT_X + xs[0][0], yt + 1, XT_Z + xs[0][1])]))
cuts.append(dprof.extrude(V(0, -(1 + 8.0 + 4.0), 0)))                                                      # male shell 8 deep + flange 4
cuts.append(box(XT_X - XT_FL[0] / 2, XT_X + XT_FL[0] / 2, yt - 12.0, yt - 7.9, XT_Z - XT_FL[1] / 2, XT_Z + XT_FL[1] / 2))   # flange pocket
cuts.append(box(XT_X - XT_CUPS[0] / 2, XT_X + XT_CUPS[0] / 2, yt - 16, yt - 11.9, XT_Z - XT_CUPS[1] / 2, XT_Z + XT_CUPS[1] / 2))  # cups / wires
# button: pocket (open toward the wall and downward; side slots for leads, back window for wires) + U-slot tongue
cuts.append(box(bx_back, CAV_X[1] - 0.5, BTN_Y - BTN[0] / 2 - 0.1, BTN_Y + BTN[0] / 2 + 0.1, BTN_Z - BTN[1] / 2 - 2, BTN_Z + BTN[1] / 2 + 0.05))
cuts.append(box(bx_back + 0.3, CAV_X[1] - 0.5, BTN_Y - BTN[0] / 2 - 1.1, BTN_Y + BTN[0] / 2 + 1.1, BTN_Z - BTN[1] / 2 - 2, BTN_Z + 0.75))
cuts.append(box(bx_back - 2, bx_back + 0.1, BTN_Y - 1.5, BTN_Y + 1.5, BTN_Z - BTN[1] / 2 - 2, BTN_Z + 1.0))
tw, tl, ts = TONGUE
for y0 in (BTN_Y - tw / 2 - ts, BTN_Y + tw / 2):
    cuts.append(box(CAV_X[1] - 0.5, 80, y0, y0 + ts, t_z0 - ts, t_z0 + tl))
cuts.append(box(CAV_X[1] - 0.5, 80, BTN_Y - tw / 2 - ts, BTN_Y + tw / 2 + ts, t_z0 - ts, t_z0))
cuts.append(box(RP_X[0] + RP_RIM, RP_X[1] - RP_RIM, RP_Y[0] + RP_RIM, RP_Y[1] - RP_RIM, RP_PCB_TOP - 0.1, RP_POCKET_TOP).cut(sleeve))   # parts pocket
cuts.append(box(LED_XY[0] - LED_SQ / 2, LED_XY[0] + LED_SQ / 2, LED_XY[1] - LED_SQ / 2, LED_XY[1] + LED_SQ / 2, RP_PCB_TOP - 0.1, 40))  # LED sleeve + square window
cuts += holes
shell = shell.cut(cuts)
shell = shell.cut(cover_l)
# nothing of the shell below the cover's outside face where the face is flat (else it plugs the cover's flash hole,
# the bump opening and other holes): only the walls reach down over the rounded edges
face_w = max(cover_l.slice(V(0, 0, 1), PLATE - 0.1), key=lambda w: Part.Face(w).Area)
below = Part.Face(face_w).makeOffset2D(-0.2)
below.translate(V(0, 0, -5 - (PLATE - 0.1)))
shell = one(shell.cut(below.extrude(V(0, 0, 5 + PLATE))))
shell = max(shell.Solids, key=lambda x: x.Volume)   # drop slivers that filled recesses in the cover's outside face
for so in shell.Solids:
    b = so.BoundBox; print("  shell solid %.1f mm3: x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f" % (so.Volume, b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax))
print("shell: solids %d, valid %s, volume %.0f mm3 (~%.0f g ASA)" % (len(shell.Solids), shell.isValid(), shell.Volume, shell.Volume * 1.07e-3))

# --- cover: countersinks, pocket under the contact board's wire pads, wire channel (on the DevKit's base frame) ---
P = lambda u, v, Z: V(-37.0 + u, -78.8 + v, Z)
INNER = -1.6
cover = cover_m.copy()
pocket = Part.makeBox(9.0, 5.0, 2.0, P(25.0, 9.5, -2.7))                                  # as the Qi cover: u 25-34, v 9.5-14.5
cover = cover.cut(pocket)
# wire channel copied from the TOH DevKit cover (../toh-devkit/scripts/make_wide_bump.py: u 25.25-31.75, 1.0 deep in
# the inner face, from the pocket straight up), one wire wider for the chonk's 5 wires (pins 1, 2, 5, 6, 7), ending in
# a slot through the plate into the shell's bridge zone (between the pillars at x 39 / 70)
CHANNEL_U, CHANNEL_D, CHANNEL_V1 = (25.25, 33.25), 1.0, 117.5
EXIT_V0 = 113.0
ch = Part.makeBox(CHANNEL_U[1] - CHANNEL_U[0], CHANNEL_V1 - 13.5, CHANNEL_D + 1.0, P(CHANNEL_U[0], 13.5, INNER - CHANNEL_D))
ch = ch.makeFillet(0.5, [e for e in ch.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99])
# the standing solar fuse (layout x 41.9-47.9) stands over the channel's end, so the wires turn right in a widened end of
# the channel (2026-12-06) and leave through an exit between fuse and presence switch, layout x 48.2-54.0, reaching under
# cell 6's curve (y 110); the 16 AWG feeds pass over the switch (z > 7) into the IP2368 / Qi board layer, not here
EXIT_X, EXIT_Y = (48.2, 51.95), (107.0, 118.5)   # 0.8 wall to the lever slot (printable; the lever tip at x 53.1 must not lie over the wires); y from under cell 6's curve to just before the IP2368
WIDEN_V0 = 100.0
wide = Part.makeBox(CHANNEL_U[0] - (74.1 - EXIT_X[1]) + 0.5, CHANNEL_V1 - WIDEN_V0, CHANNEL_D + 1.0, P(74.1 - EXIT_X[1], WIDEN_V0, INNER - CHANNEL_D))
cover = cover.cut(ch).cut(wide).cut(Part.makeBox(EXIT_X[1] - EXIT_X[0], EXIT_Y[1] - EXIT_Y[0], 3.0, P(74.1 - EXIT_X[1], EXIT_Y[0], -3.0 - 1.0)))
# phone-presence switch (endstop microswitch 12.8 x 6.9 x 6.5, lever toward the phone; measured, user 2026-12-06): in the
# gap cell 6 / IP2368 against the right pillar, set into the plate nearly flush: body top 0.6 from the phone's back (= the
# lever wire's thickness, assumed <= 0.6), so the phone presses the lever flat into its slot (closes below ~1.6, 4.5 out
# released). Hinge at the right end, lever tip toward -x (the countersink of the pillar screw is at x 68.05+)
SW_X, SW_Y, SW_TOP = (54.2, 67.2), (111.5, 118.6), 0.3   # body top = lever thickness 0.3 (user, 2026-12-06)          # layout, incl. 0.1 play
LEVER_X, LEVER_Y = (52.75, 66.45), (112.85, 117.25)   # lever 13.0 long from its hinge 1.0 in from the body's right end (user, 2026-12-06): x 53.1-66.1, + 0.35 play   # lever 3.7 wide (user, 2026-12-06), centred on the body (assumed), + 0.35 play each side
cover = cover.cut(Part.makeBox(SW_X[1] - SW_X[0], SW_Y[1] - SW_Y[0], 2.0, P(74.1 - SW_X[1], SW_Y[0], -(SW_TOP + 2.0) - 1.6)))   # layout z = -model z - 1.6: recess layout z 1.0-3.0
cover = cover.cut(Part.makeBox(LEVER_X[1] - LEVER_X[0], LEVER_Y[1] - LEVER_Y[0], 4.0, P(74.1 - LEVER_X[1], LEVER_Y[0], -5.0)))
for sc in SCREWS:
    x, y = screw_xy(sc)
    u = 74.1 - x
    cs = Part.makeCone(1.95, 1.1, 0.85, P(u, y, INNER + 0.001), V(0, 0, -1))              # 90 deg, head 3.8 flush
    cs = cs.fuse([Part.makeCylinder(1.1, 2.0, P(u, y, INNER - 1.9)), Part.makeCylinder(1.95, 0.5, P(u, y, INNER))])
    cover = cover.cut(cs)
cover = one(cover)
print("cover: solids %d, valid %s" % (len(cover.Solids), cover.isValid()))

# --- checks (layout coords) ---
# solar fuse (bare 5 x 20 glass, soldered leads + heat shrink, ~6 dia x 23 incl. joints) STANDS in the gap cell 6 /
# IP2368 (user, 2026-12-06), left of the presence switch, clear of the left bridge pillar; bottom lead to the IP2368's
# BAT+, top lead at XT30 height
FUSE_C, FUSE_R, FUSE_Z = (44.9, 115.3), 3.0, (PLATE, PLATE + 23.0)
fuse = Part.makeCylinder(FUSE_R, FUSE_Z[1] - FUSE_Z[0], V(FUSE_C[0], FUSE_C[1], FUSE_Z[0]))
cell6 = Part.makeCylinder(R + PLAY, 64, V(5.0, cell_y(5), CELL_Z), V(1, 0, 0))
swb = box(SW_X[0] + 0.1, SW_X[1] - 0.1, SW_Y[0] + 0.1, SW_Y[1] - 0.1, SW_TOP, SW_TOP + 6.5)
ipb0 = box(IP_X[0], IP_X[1], IP_Y[0], IP_Y[1], IP_Z0, IP_Z0 + 1.6)
qib0 = box(QI[0], QI[1], QI[2], QI[3], QI_TOP - 1.6, QI_TOP)
print("CHECK fuse standing at (%.1f, %.1f) dia %.0f z %.1f-%.1f vs shell %.3f, cell 6 (+play) %.3f, IP2368 %.3f, Qi board %.3f, switch %.3f mm3; "
      "gap to the left pillar %.2f, to the switch %.2f, to the IP2368 board %.2f, roof inside %.1f" %
      (FUSE_C[0], FUSE_C[1], 2 * FUSE_R, FUSE_Z[0], FUSE_Z[1], fuse.common(shell).Volume, fuse.common(cell6).Volume, fuse.common(ipb0).Volume,
       fuse.common(qib0).Volume, fuse.common(swb).Volume, math.hypot(FUSE_C[0] - 39.0, FUSE_C[1] - 115.0) - PILLAR_R - FUSE_R,
       SW_X[0] + 0.1 - FUSE_C[0] - FUSE_R, IP_Y[0] - FUSE_C[1] - FUSE_R, ROOF_IN))
print("CHECK presence switch body x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f vs shell %.3f, cell 6 (+play) %.3f, IP2368 %.3f mm3" %
      (SW_X[0] + 0.1, SW_X[1] - 0.1, SW_Y[0] + 0.1, SW_Y[1] - 0.1, SW_TOP, SW_TOP + 6.5, swb.common(shell).Volume, swb.common(cell6).Volume, swb.common(ipb0).Volume))
ex2 = [V(x, y, z) for x in (EXIT_X[0] + 0.3, EXIT_X[1] - 0.3) for y in (113.0, EXIT_Y[1] - 0.5) for z in (1.6, 5.0, 10.0)]
print("CHECK new wire exit x %.1f-%.1f y %.1f-%.1f: %d of %d points above it inside the shell, %d inside the fuse, %d inside the switch, %d inside cell 6 (want 0)" %
      (EXIT_X[0], EXIT_X[1], EXIT_Y[0], EXIT_Y[1], sum(shell.isInside(p, 0.01, False) for p in ex2), len(ex2), sum(fuse.isInside(p, 0.01, False) for p in ex2),
       sum(swb.isInside(p, 0.01, False) for p in ex2), sum(cell6.isInside(p, 0.01, False) for p in ex2)))
print("CHECK switch vs right pillar: gap %.2f; lever slot end x %.2f vs pillar countersink x %.2f; wire exit / channel widening end x %.2f vs lever slot start x %.2f, switch recess x %.2f" % (70.0 - PILLAR_R - SW_X[1], LEVER_X[1], 70.0 - 1.95, EXIT_X[1], LEVER_X[0], SW_X[0]))
ex = [V(74.1 - u, v, z) for u in (CHANNEL_U[0] + 0.5, sum(CHANNEL_U) / 2, CHANNEL_U[1] - 0.5) for v in (EXIT_V0 + 0.5, CHANNEL_V1 - 0.5) for z in (1.6, 5.0, 10.0)]
print("CHECK channel end (old exit, now closed under the fuse) -> shell interior: %d of %d points inside the shell (want 0); channel x %.2f-%.2f" %
      (sum(shell.isInside(p, 0.01, False) for p in ex), len(ex), 74.1 - CHANNEL_U[1], 74.1 - CHANNEL_U[0]))
# step-downs (Hailege, 2: 9 V for pin 1, 5 V for the RP2040 via the button): 20 x 11 x 4 (measured, user); they lie on
# the cells beside the Qi coil (VHB on Kapton), one each side, clear of the BMS (y <= 43.5)
SD = [(2.3, 13.3, 44.0, 64.0), (61.0, 72.0, 44.0, 64.0)]
for i, (x0, x1, y0, y1) in enumerate(SD):
    sd = box(x0, x1, y0, y1, PLATE + 2 * R + 1.1, PLATE + 2 * R + 1.1 + 4.0)
    coil_c = Part.makeCylinder(25.0, 2.3, V(COIL_C[0], COIL_C[1], ROOF_IN + COIL_POCKET - 2.3))
    print("CHECK step-down %d x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f vs shell %.3f, coil %.3f mm3" %
          (i + 1, x0, x1, y0, y1, sd.BoundBox.ZMin, sd.BoundBox.ZMax, sd.common(shell).Volume, sd.common(coil_c).Volume))
cov_chk = cover.copy(); cov_chk.transformShape(M2L)
print("CHECK presence switch body vs cover %.3f mm3, fuse vs cover %.3f mm3; plate left under the switch's lever side: %s, lever slot open: %s" %
      (swb.common(cov_chk).Volume, fuse.common(cov_chk).Volume, cov_chk.isInside(V(sum(SW_X) / 2, SW_Y[0] + 1.0, SW_TOP / 2), 0.01, False),
       not cov_chk.isInside(V(sum(LEVER_X) / 2, sum(LEVER_Y) / 2, 0.5), 0.01, False)))
print("CHECK overlap shell/cover %.3f mm3" % shell.common(cov_chk).Volume)
pack = box(CAV_X[0] + 0.5, CAV_X[1] - 0.5, PACK_Y0, PACK_Y0 + STACK, PLATE, PLATE + 2 * R)
cells = Part.makeCompound([Part.makeCylinder(R, 64, V(5.0, cell_y(i), CELL_Z), V(1, 0, 0)) for i in range(6)])
print("CHECK cells vs shell %.3f mm3" % cells.common(shell).Volume)
# each cell swept in from the open side (its circle extruded down to below the shell) plus the BMS block above cells 1-3
sweep = Part.makeCompound([Part.makeCylinder(R, 64, V(5.0, cell_y(i), CELL_Z), V(1, 0, 0)).fuse(box(5.0, 69.0, cell_y(i) - R, cell_y(i) + R, -20, CELL_Z))
                           for i in range(6)] + [box(6.6, 67.6, 2.5, 43.5, -20, PLATE + 2 * R + 1.2 + 5.0)])
hit = sweep.common(shell)
print("CHECK pack + BMS swept in from the open side vs shell %.3f mm3 (want 0)" % hit.Volume)
for so in hit.Solids:
    b = so.BoundBox; print("  sweep hit %.2f mm3: x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f" % (so.Volume, b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax))
bms = box(6.6, 67.6, 2.5, 43.5, PLATE + 2 * R + 1.2, PLATE + 2 * R + 1.2 + 5.0)
print("CHECK BMS (incl. cables) vs shell %.3f mm3" % bms.common(shell).Volume)
coil = Part.makeCylinder(25.0, 2.3, V(COIL_C[0], COIL_C[1], ROOF_IN + COIL_POCKET - 2.3))
print("CHECK coil vs shell %.3f mm3" % coil.common(shell).Volume)
ipb = box(IP_X[0], IP_X[1], IP_Y[0], IP_Y[1], IP_Z0, IP_Z0 + 1.6)
print("CHECK IP2368 board vs shell %.3f mm3; USB-C front at x %.2f, outer wall %.2f" % (ipb.common(shell).Volume, IP_X[1] + 0.83, CAV_X[1] + WALL))
print("CHECK IP2368 slide-in: board shifted %.2f left vs shell %.3f mm3" % (IP_SLIDE, box(IP_X[0] - IP_SLIDE, IP_X[1] - IP_SLIDE, IP_Y[0], IP_Y[1], IP_Z0, IP_Z0 + 1.6).common(shell).Volume))
port = rrect_x(IP_X[1] - 7.0, port_front, USB_YC, USB_ZC, 8.94, 3.26, 1.6)
print("CHECK USB-C port (8.94 x 3.26) vs shell %.3f mm3; port front %.2f mm inside the outer face" % (port.common(shell).Volume, CAV_X[1] + WALL - port_front))
xtf = box(XT_X - 5.0, XT_X + 5.0, yt - 8.0, yt, XT_Z - 2.5, XT_Z + 2.5).fuse(box(XT_X - 5.1, XT_X + 5.1, yt - 12.0, yt - 8.0, XT_Z - 2.8, XT_Z + 2.8))
print("CHECK XT30 female (body + flange) vs shell %.3f mm3" % xtf.common(shell).Volume)
flange_path = box(XT_X - 5.1, XT_X + 5.1, yt - 12.0, yt + 2, XT_Z - 2.8, XT_Z + 2.8)
print("CHECK flange passes the opening from outside: vs shell %.3f mm3" % flange_path.common(shell).Volume)
btn = box(bx_back + 0.05, bx_back + BTN[2], BTN_Y - BTN[0] / 2, BTN_Y + BTN[0] / 2, BTN_Z - BTN[1] / 2, BTN_Z + BTN[1] / 2)
print("CHECK button vs shell %.3f mm3; nub tip x %.2f, plunger x %.2f" % (btn.common(shell).Volume, CAV_X[1] - 0.6, bx_back + BTN[2]))
# point tests (a boolean common with the stock bump's surfaces gives false volumes here)
wins = [w.BoundBox for w in stock.slice(V(0, 0, 1), 4.0) if w.BoundBox.XLength < 16]   # the two camera windows
pts = [V(b.Center.x + fx * b.XLength / 2, b.Center.y + fy * b.YLength / 2, z) for b in wins
       for fx, fy in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6)) for z in (1.6, 3.0, 4.4)]
pts += [V(FLASH_C[0] + dx, FLASH_C[1] + dy, z) for dx, dy in ((0, 0), (2.6, 0), (-2.6, 0), (0, 2.6), (0, -2.6)) for z in (1.6, 3.0, 4.5)]
print("CHECK camera windows + flash cone: %d of %d sample points inside the shell (want 0)" % (sum(shell.isInside(p, 0.01, False) for p in pts), len(pts)))
qib = box(QI[0], QI[1], QI[2], QI[3], QI_TOP - 1.6, QI_TOP)
print("CHECK Qi board vs shell %.3f mm3" % qib.common(shell).Volume)
col = box(LED_XY[0] - LED_SQ / 2 - 0.6, LED_XY[0] + LED_SQ / 2 + 0.6, LED_XY[1] - LED_SQ / 2 - 0.6, LED_XY[1] + LED_SQ / 2 + 0.6, RP_PCB_TOP, 40)
parts = box(RP_X[0] + RP_RIM + 0.1, RP_X[1] - RP_RIM - 0.1, RP_Y[0] + RP_RIM + 0.1, RP_Y[1] - RP_RIM - 0.1, RP_PCB_TOP, RP_PCB_TOP + RP_PARTS - 0.05)
rp = box(RP_X[0], RP_X[1], RP_Y[0], RP_Y[1], RP_PCB_TOP - 1.0, RP_PCB_TOP).fuse([parts.cut(col), parts.common(col).common(box(0, 80, 0, 200, 0, RP_PCB_TOP + SLEEVE_Z0 - 0.05))])
led = box(LED_XY[0] - LED_W / 2, LED_XY[0] + LED_W / 2, LED_XY[1] - LED_W / 2, LED_XY[1] + LED_W / 2, RP_PCB_TOP, RP_PCB_TOP + LED_H)
print("CHECK RP2040-Zero flat (PCB + parts inside the 1 mm rim; <= 0.45 tall right around the LED) vs shell %.3f mm3, LED vs shell %.3f mm3; PCB z %.1f-%.1f; LED/window centre (%.2f, %.2f) = flat top centre x %.2f-%.2f, y %.2f-%.2f" %
      (rp.common(shell).Volume, led.common(shell).Volume, RP_PCB_TOP - 1.0, RP_PCB_TOP, LED_XY[0], LED_XY[1], FLAT_X[0], FLAT_X[1], FLAT_Y[0], FLAT_Y[1]))
rim_pts = [V(x, y, RP_PCB_TOP + 0.05) for x in (RP_X[0] + 0.5, sum(RP_X) / 2, RP_X[1] - 0.5) for y in (RP_Y[0] + 0.5, RP_Y[1] - 0.5)]
rim_pts += [V(x, sum(RP_Y) / 2, RP_PCB_TOP + 0.05) for x in (RP_X[0] + 0.5, RP_X[1] - 0.5)]
print("CHECK board's top rim against the shell (no feet): %d of %d rim points just above the PCB are inside the shell (want all)" %
      (sum(shell.isInside(p, 0.01, False) for p in rim_pts), len(rim_pts)))
print("CHECK RP2040 x %.2f-%.2f y %.2f-%.2f vs button holder x >= %.2f, Qi posts (%.1f / %.1f, y %.1f / %.1f)" %
      (RP_X[0], RP_X[1], RP_Y[0], RP_Y[1], bx_back - 1.0, QI[0] + 1.6, QI[1] - 1.6, QI[2] + 1.6, QI[3] - 1.6))
xt_back = box(XT_X - XT_FL[0] / 2 - 0.8, XT_X + XT_FL[0] / 2 + 0.8, Y_TOP - 14.2, Y_TOP - 12.0, XT_Z - 3, XT_Z + XT_FL[1] / 2 + 0.01)
print("CHECK XT30 back wall reaches flange top: %s; XT30 holder vs RP2040 %.3f mm3" % (xt_back.common(shell).Volume > 0, xb.common(rp).Volume))

def write(shape_l, name, ld=0.02):
    s = shape_l.copy()
    s.exportStep(os.path.join(OUT, "step", name + ".step"))
    f = os.path.join(OUT, name + ".stl")
    MeshPart.meshFromShape(Shape=s, LinearDeflection=ld, AngularDeflection=0.1 if ld < 0.02 else 0.15).write(f)
    m = Mesh.Mesh(f); print(name + ".stl", "solid", m.isSolid(), "nonmanifold", m.hasNonManifolds(), "components", m.countComponents())
shell_m = shell.copy(); shell_m.transformShape(L2M)
write(shell_m, "chonk-shell")
write(cover, "chonk-cover", ld=0.01)
