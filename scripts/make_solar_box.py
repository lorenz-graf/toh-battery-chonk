# Solar box: printed BASE (floor + walls) and LID for the BONKZEBU MPPT board in the panel cable.
# Inputs from chonk-layout.blend, collection "Solar box" (measured, STATUS.md "Solar input"): board 58.1 x 37.5 x 1.6,
# heatsink 40 x 35 x 11.1 under it (fins stick out through a window in the floor), screw terminals 20 wide x 10.2 high
# overhanging the board edge by 7, trimmers at the far end (screws to z 24.4, set before closing: no lid holes),
# capacitors to z 23.2; female barrel jack (panel input) lying crosswise in a chamber past the trimmers, its front
# flush with the -y wall; male XT30 on a short cable straight out of the terminal-end wall (box output).
# Assembly: board in (heatsink through the floor window, board rests on the floor); barrel jack wired (screws on its
# top), dropped into its cradle; its two wires run along the +y wall (4 mm channel beside the board) to the terminal
# end, where 6 mm in front of the terminals leaves room to bend them into the input terminals; output wires out
# through two holes in the end wall (dab of hot glue inside as strain relief); lid on, 3 x M2 x 5 countersunk screws
# into heat-set inserts (same as the chonk case).
# Coordinates = chonk-layout.blend (mm). Print: base floor down, lid top face down. ASA (UV, heat).
# Run from the project folder: freecadcmd -c "exec(open('scripts/make_solar_box.py').read())"
import os, Part, MeshPart, Mesh, FreeCAD as App
V = App.Vector
OUT = os.path.join(os.getcwd(), "model"); os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

# --- parts (layout coords) ---
BOARD = (130.0, 188.1, 20.0, 57.5, 11.1, 12.7)
HEAT = (138.4, 178.4, 21.25, 56.25, 0.0, 11.1)
TERM = (123.0, 138.0, 28.75, 48.75, 12.7, 22.9)
PARTS_TOP = 24.4                       # trimmer screws (caps 23.2)
J_DY, J_DZ = 0.2, 0.2                  # barrel jack moved so its front is flush with the outer wall and it sits on the floor
JACK = [  # (x0, x1, y0, y1, z0, z1) as in the layout, before the shift
    (192.1, 200.1, 17.3, 18.8, 13.9, 21.9),   # metal tip (front)
    (191.1, 201.1, 18.8, 28.9, 12.9, 22.9),   # socket section 10 wide
    (189.1, 203.1, 28.9, 38.9, 10.9, 24.9),   # taper 14 -> 10 (modelled as its bounding box here; pocket below is tapered)
    (189.1, 203.1, 38.9, 47.9, 10.9, 24.9),   # square 14 x 14
    (191.05, 201.15, 47.9, 51.9, 10.9, 24.9), # cable end with the two screws on top
]
JACK = [(a, b, c + J_DY, d + J_DY, e + J_DZ, f + J_DZ) for a, b, c, d, e, f in JACK]
JX = (JACK[0][0] + JACK[0][1]) / 2 + 0.6; JZ = (JACK[1][4] + JACK[1][5]) / 2   # +0.6 x: room for a ~1 mm cradle wall after the board end
OUT_WIRES = [(35.55, 15.64), (41.95, 15.64)]   # output wire centres (y, z), 14 AWG silicone ~3.2 OD (XT30 pigtail)

# --- box ---
WALL, FLOOR, LID = 1.5, 1.5, 1.5
FLOOR_TOP = BOARD[4]                   # board rests on the floor, heatsink through the window
IN_X = (117.0, 208.9)                  # 6 mm in front of the terminals (input wire bends, output strain relief); far end
                                       # past the jack for the two far screw pillars
IN_Y = (BOARD[2] - 0.15, 61.5)         # -y wall snug on the board (0.15); +y: 4 mm wire channel behind locating blocks
LID_IN = 25.6                          # lid underside: 1.2 over the trimmer screws, 0.3 over the jack (z 25.1)
O = (IN_X[0] - WALL, IN_X[1] + WALL, IN_Y[0] - WALL, IN_Y[1] + WALL, FLOOR_TOP - FLOOR, LID_IN)
WIN = (HEAT[0] - 0.3, HEAT[1] + 0.3, HEAT[2] - 0.3, HEAT[3] + 0.3)
PILLARS = [(119.3, 21.3), (206.6, 21.3), (206.6, 59.2)]   # merged 0.3 into the walls; no pillar in the +y terminal-end corner: input wires bend there
PILLAR_R, INSERT_D, INSERT_L = 2.6, 3.3, 2.0
SCREW_L = 5.0

base = box(*O).cut(box(IN_X[0], IN_X[1], IN_Y[0], IN_Y[1], FLOOR_TOP, 40))
base = base.cut(box(WIN[0], WIN[1], WIN[2], WIN[3], -1, FLOOR_TOP + 1))
for x, y in PILLARS:
    base = base.fuse(Part.makeCylinder(PILLAR_R, LID_IN - FLOOR_TOP + 0.01, V(x, y, FLOOR_TOP - 0.01)).common(box(*O)))
# barrel jack cradle, snug (0.15 per side) to the user's measurements (STATUS.md, 2026-11-20): 34.6 long; from the
# front: 11.6 round dia 10 (incl. the metal tip), 10 square taper 10 -> 14, 9 square 14 x 14, 4 at 10.1 wide (screws
# on top, flush; height taken as 14). The jack's outline is cut into a block that fills the chamber up to the lid,
# open to the top (screws reachable, jack drops in); the round front goes through the -y wall in a U-slot that a tab
# on the lid closes again. The taper takes the pull-out force, the step behind the square section the plug-in force;
# a rib under the lid holds the square section down.
JC = 0.15
JY = (O[2], O[2] + 11.6, O[2] + 21.6, O[2] + 30.6, O[2] + 34.6)    # front (flush with the outer wall) .. cable end
JZ = FLOOR_TOP + 7.0                                                  # axis: the 14 x 14 section sits on the floor
JR = 5.0
cr = box(BOARD[1] + 0.15, IN_X[1], IN_Y[0], JY[4] - 1.5, FLOOR_TOP, LID_IN)   # its wall is snug on the board end (0.15)       # out to the far wall (joins the pillars)
def up(w, y0, y1): return box(JX - w / 2, JX + w / 2, y0, y1, JZ, 40)
pocket = [Part.makeCylinder(JR + JC, JY[1] - JY[0] + 2, V(JX, JY[0] - 2, JZ), V(0, 1, 0)), up(2 * (JR + JC), JY[0] - 2, JY[1])]
pocket.append(Part.makeLoft([Part.Wire(Part.makePolygon([V(JX + sx * w / 2, y, JZ + sz * w / 2) for sx, sz in ((-1, -1), (1, -1), (1, 3), (-1, 3), (-1, -1))]))
                             for w, y in ((10.0 + 2 * JC, JY[1]), (14.0 + 2 * JC, JY[2]))], True))
pocket.append(box(JX - 7.0 - JC, JX + 7.0 + JC, JY[2], JY[3], FLOOR_TOP, 40))
pocket.append(box(JX - 10.1 / 2 - JC, JX + 10.1 / 2 + JC, JY[3], JY[4] + 3.0, FLOOR_TOP, 40))   # cable end + wire exit
base = base.fuse(cr).cut(pocket)
# board snug on all four sides (0.15): -y wall and the jack cradle (above); on +y and at the terminal end small blocks up to
# just under the board's top face (the jack wires pass over them in the channel; the terminals overhang above them)
SNUG = 0.15
blocks = [box(x0, x1, BOARD[3] + SNUG, IN_Y[1] + 0.01, FLOOR_TOP - 0.01, BOARD[5] - 0.1) for x0, x1 in ((133.0, 137.0), (157.0, 161.0), (181.0, 185.0))]
blocks += [box(IN_X[0] - 0.01 + 10.0, BOARD[0] - SNUG, y0, y1, FLOOR_TOP - 0.01, BOARD[5] - 0.1) for y0, y1 in ((21.0, 27.5), (50.0, 56.5))]
base = base.fuse(blocks)
for x, y in PILLARS:   # insert holes last, so the jack cradle and the blocks can't fill them
    base = base.cut(Part.makeCylinder(INSERT_D / 2, INSERT_L + (SCREW_L - LID) - INSERT_L + 1.0, V(x, y, LID_IN - (SCREW_L - LID) - 0.6)))
JACK_TOP = FLOOR_TOP + 14.0
for y, z in OUT_WIRES:
    base = base.cut(Part.makeCylinder(1.7, WALL + 2, V(O[0] - 1, y, z), V(1, 0, 0)))
base = base.removeSplitter()

lid = box(O[0], O[1], O[2], O[3], LID_IN, LID_IN + LID)
lip = box(IN_X[0] + 0.2, IN_X[1] - 0.2, IN_Y[0] + 0.2, IN_Y[1] - 0.2, LID_IN - 1.0, LID_IN + 0.01).cut(
      box(IN_X[0] + 1.2, IN_X[1] - 1.2, IN_Y[0] + 1.2, IN_Y[1] - 1.2, LID_IN - 2, LID_IN + 1))
for x, y in PILLARS:
    lip = lip.cut(Part.makeCylinder(PILLAR_R + 0.3, 3, V(x, y, LID_IN - 2)))
lid = lid.fuse(lip.cut(box(BOARD[1] + 0.05, IN_X[1] + 1, IN_Y[0] - 1, JY[4] - 1.4, LID_IN - 2, LID_IN + 0.02)))   # no lip over the jack cradle (it fills up to the lid)
tab = box(JX - JR - JC + 0.05, JX + JR + JC - 0.05, O[2], IN_Y[0], JZ, LID_IN + 0.01).cut(Part.makeCylinder(JR + JC, 10, V(JX, O[2] - 2, JZ), V(0, 1, 0)))
rib = box(JX - 5.0, JX + 5.0, JY[2] + 1.0, JY[3] - 1.0, JACK_TOP + 0.1, LID_IN + 0.01)   # 0.1 over the square section
lid = lid.fuse([tab, rib])
for x, y in PILLARS:   # M2 countersunk, head flush with the lid top
    lid = lid.cut(Part.makeCone(1.1, 1.95, 0.85, V(x, y, LID_IN + LID - 0.85)).fuse(Part.makeCylinder(1.1, 3, V(x, y, LID_IN - 1))))
lid = lid.removeSplitter()
print("base: solids %d valid %s volume %.0f mm3; lid: solids %d valid %s volume %.0f mm3" %
      (len(base.Solids), base.isValid(), base.Volume, len(lid.Solids), lid.isValid(), lid.Volume))
print("outer box x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f (%.1f x %.1f x %.1f, fins %.1f below)" %
      (O[0], O[1], O[2], O[3], O[4], LID_IN + LID, O[1] - O[0], O[3] - O[2], LID_IN + LID - O[4], O[4] - HEAT[4]))

# --- checks ---
board = box(*BOARD); heat = box(*HEAT); term = box(*TERM)
parts = box(BOARD[0] + 0.5, BOARD[1] - 0.5, BOARD[2] + 0.5, BOARD[3] - 0.5, BOARD[5], PARTS_TOP)   # every part on the board, as one block
taper = Part.makeLoft([Part.Wire(Part.makePolygon([V(JX + sx * w / 2, y, JZ + sz * w / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])) for w, y in ((10.0, JY[1]), (14.0, JY[2]))], True)
jack = Part.makeCompound([Part.makeCylinder(JR, JY[1] - JY[0], V(JX, JY[0], JZ), V(0, 1, 0)), taper, box(JX - 7, JX + 7, JY[2], JY[3], JZ - 7, JZ + 7),
                          box(JX - 10.1 / 2, JX + 10.1 / 2, JY[3], JY[4], JZ - 7, JZ + 7)])   # the user's measured jack
for n, s in (("board", board), ("heatsink", heat), ("terminals", term), ("board parts (block to z 24.4)", parts), ("barrel jack", jack)):
    print("CHECK %-30s vs base %.3f mm3, vs lid %.3f mm3" % (n, s.common(base).Volume, s.common(lid).Volume))
print("CHECK base vs lid %.3f mm3" % base.common(lid).Volume)
for n, g in (("-y", box(BOARD[0], BOARD[1], BOARD[2] - 0.2, BOARD[2], BOARD[4], BOARD[5])), ("+y", box(BOARD[0], BOARD[1], BOARD[3], BOARD[3] + 0.2, BOARD[4], BOARD[5])),
             ("terminal end", box(BOARD[0] - 0.2, BOARD[0], BOARD[2], BOARD[3], BOARD[4], BOARD[5])), ("far end", box(BOARD[1], BOARD[1] + 0.2, BOARD[2], BOARD[3], BOARD[4], BOARD[5]))):
    print("CHECK board snug on %-12s: base within 0.2 of the edge: %.3f mm3 (> 0 = touches within 0.2)" % (n, g.common(base).Volume))
grown = Part.makeCompound([Part.makeCylinder(JR + 0.2, JY[1] - JY[0], V(JX, JY[0], JZ), V(0, 1, 0)), box(JX - 7.2, JX + 7.2, JY[2], JY[3], JZ - 7.2, JZ + 7.2),
                           box(JX - 10.1 / 2 - 0.2, JX + 10.1 / 2 + 0.2, JY[3], JY[4], JZ - 7.2, JZ + 7.2)])
print("CHECK jack grown by 0.2 vs base %.2f mm3, vs lid %.2f mm3 (> 0 = parts within 0.2 all round: snug); jack front y %.2f = outer wall %.2f; jack z %.2f-%.2f, floor %.2f, lid rib %.2f" %
      (grown.common(base).Volume, grown.common(lid).Volume, JY[0], O[2], JZ - 7, JZ + 7, FLOOR_TOP, JACK_TOP + 0.1))
print("CHECK wire channel +y: board edge y %.1f, wall y %.1f (%.1f free); in front of the terminals x %.1f-%.1f (%.1f free)" %
      (BOARD[3], IN_Y[1], IN_Y[1] - BOARD[3], IN_X[0], TERM[0], TERM[0] - IN_X[0]))
print("CHECK fins below the floor %.1f; window %.1f x %.1f" % (O[4] - HEAT[4], WIN[1] - WIN[0], WIN[3] - WIN[2]))

def write(s, name):
    s.exportStep(os.path.join(OUT, "step", name + ".step"))
    f = os.path.join(OUT, name + ".stl")
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.15).write(f)
    m = Mesh.Mesh(f); print(name + ".stl", "solid", m.isSolid(), "nonmanifold", m.hasNonManifolds(), "components", m.countComponents())
write(base, "solar-box-base")
write(lid, "solar-box-lid")
