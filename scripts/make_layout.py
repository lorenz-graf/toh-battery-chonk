# Chonk battery: rough layout model (phone, TOH plate, 6 cells 3S2P, BMS, IP2368, Qi board + coil).
# Run from the project folder (toh-battery-chonk):  blender -b --python scripts/make_layout.py
# Writes chonk-layout.blend and renders/layout-*.png.
# NOTE: this only built the FIRST version. Later changes were made live in Blender (MCP), so chonk-layout.blend
# is the source of truth now; running this script again would overwrite it with the old layout.
#
# Coordinates in mm, seen from behind (the side you look at when the phone lies screen down):
#   x = from the phone's LEFT edge (seen from behind) to the right, y = from the bottom edge up,
#   z = up from the phone's back surface (z = 0).
# Measured (caliper, STATUS.md): width 74.2, bottom edge -> camera bump 117.2, right edge -> camera bump 50.3,
# right edge -> flash 42, bump level -> top edge 40. Length 157.0 from Jolla's drawing.
# TOH back cover + camera bump: the cTOH-M frame and bump (reference/toh-frame.stl, reference/toh-bump.stl, exported by
#   scripts/export_toh_parts.py in Jolla's frame: X = -37 + u, Y = -78.8 + v, inside = +Z, outside face Z = -3.0).
#   Here: x = 37 - X (+0.1 to centre on 74.2), y = Y + 78.8, z = -1.6 - Z (= rotate 180 deg about Y, then move).
# GUESSED (not measured): phone thickness, shell walls,
# BMS width, exact board heights. Good enough to see how things sit, not for printing.
import bpy, math, os

OUT = os.getcwd()
assert os.path.exists(os.path.join(OUT, "STATUS.md")), "run from the project folder (toh-battery-chonk)"

W, L = 74.2, 157.0            # phone
PHONE_T = 9.0                 # guessed
BUMP_Y0 = 117.2               # measured
BUMP_X1 = W - 50.3            # bump spans x 0..23.9 (seen from behind: on the left)
FLASH_X1 = W - 42.0           # spot right of the flash: x 32.2..74.2
PLATE_T = 1.4                 # cTOH-M plate: inner surface Z -1.6 (= phone back), outside Z -3.0
WALL = 1.5                    # shell walls, guessed
CELL_D, CELL_L = 18.45, 65.0  # Molicel M35A
NI_T = 0.15                   # nickel strip

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

mats = {}
def mat(name, rgba):
    if name in mats:
        return mats[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    try:
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = rgba
        if rgba[3] < 1:
            bsdf.inputs["Alpha"].default_value = rgba[3]
            m.blend_method = 'BLEND'
    except Exception:
        pass
    mats[name] = m
    return m

coll = {}
def collection(name):
    if name not in coll:
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
        coll[name] = c
    return coll[name]

def place(ob, col, m, bevel=0.0):
    for c in ob.users_collection:
        c.objects.unlink(ob)
    collection(col).objects.link(ob)
    ob.data.materials.append(m)
    if bevel:
        b = ob.modifiers.new("bevel", 'BEVEL')
        b.width = bevel
        b.segments = 4
    return ob

def box(name, x0, y0, z0, x1, y1, z1, col, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    ob = bpy.context.object
    ob.name = name
    ob.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    return place(ob, col, m, bevel)

def label(text, x, y, z, size=3.5, col="Labels"):
    bpy.ops.object.text_add(location=(x, y, z))
    ob = bpy.context.object
    ob.data.body = text
    ob.data.size = size
    ob.data.align_x = 'CENTER'
    ob.data.align_y = 'CENTER'
    ob.name = "label " + text.split("\n")[0]
    ob.visible_shadow = False
    return place(ob, col, mat("label", (1, 1, 1, 1)))

# --- phone ---
box("phone", 0, 0, -PHONE_T, W, L, 0, "Phone", mat("phone", (0.12, 0.12, 0.13, 1)), bevel=6)
bpy.ops.mesh.primitive_cylinder_add(radius=2.2, depth=0.6, location=((BUMP_X1 + FLASH_X1) / 2, L - 14, 0.3))
place(bpy.context.object, "Phone", mat("flash", (0.95, 0.85, 0.4, 1))).name = "flash"
# TOH pins (pin 1: 19.8 from the right edge, 8.45 from the bottom; rows at 2.9 pitch) for orientation
for i, (u, v) in enumerate([(19.80, 8.45), (19.80 - 1.45, 5.55), (19.80 - 2.9, 8.45), (19.80 - 4.35, 5.55),
                            (19.80 - 5.8, 8.45), (19.80 - 7.25, 5.55), (11.10, 8.45)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.5, location=(W - u, v, 0.25))
    place(bpy.context.object, "Phone", mat("pins", (0.85, 0.65, 0.2, 1))).name = f"TOH pin {i + 1}"

# --- TOH back cover (cTOH-M frame) + its camera bump, from the dev TOH's source models ---
def import_toh(fname, name, m):
    bpy.ops.wm.stl_import(filepath=os.path.join(OUT, "reference", fname))
    ob = bpy.context.selected_objects[0]
    ob.name = name
    ob.rotation_euler = (0, math.pi, 0)
    ob.location = (37.1, 78.8, -1.6)
    return place(ob, "Shell", m)
frame = import_toh("toh-frame.stl", "TOH back cover (cTOH-M frame)", mat("toh plate", (0.85, 0.85, 0.82, 1)))
bump = import_toh("toh-bump.stl", "TOH camera bump (cTOH-M)", mat("bump", (0.35, 0.35, 0.38, 1)))

# --- cells: 6 crosswise, 3S2P ---
cy0 = WALL + 0.5
cx0 = (W - CELL_L) / 2
cz = PLATE_T + CELL_D / 2
# groups of 2 in parallel; + side alternates between groups so the strips form the series chain
plus_right = [True, True, False, False, True, True]
for i in range(6):
    y = cy0 + CELL_D / 2 + i * CELL_D
    bpy.ops.mesh.primitive_cylinder_add(radius=CELL_D / 2, depth=CELL_L - 1.2, vertices=48,
                                        location=(W / 2, y, cz), rotation=(0, math.pi / 2, 0))
    place(bpy.context.object, "Cells", mat("cell", (0.15, 0.45, 0.25, 1))).name = f"cell {i + 1}"
    px = cx0 + CELL_L - 0.3 if plus_right[i] else cx0 + 0.3
    bpy.ops.mesh.primitive_cylinder_add(radius=3, depth=0.6, location=(px, y, cz), rotation=(0, math.pi / 2, 0))
    place(bpy.context.object, "Cells", mat("plus", (0.8, 0.15, 0.1, 1))).name = f"cell {i + 1} +"
# nickel strips at the cell ends (left: B-, G2+G3; right: G1+G2, B+)
nm = mat("nickel", (0.75, 0.75, 0.78, 1))
def strip(name, x, i0, i1):
    ya = cy0 + i0 * CELL_D + 1
    yb = cy0 + (i1 + 1) * CELL_D - 1
    box(name, x - NI_T * 3, ya, cz - 5, x + NI_T * 3, yb, cz + 5, "Cells", nm)
strip("nickel B- (G1 -)", cx0 - 0.3, 0, 1)
strip("nickel G2+ / G3-", cx0 - 0.3, 2, 5)
strip("nickel G1+ / G2-", cx0 + CELL_L + 0.3, 0, 3)
strip("nickel B+ (G3 +)", cx0 + CELL_L + 0.3, 4, 5)
cells_top = PLATE_T + CELL_D

# --- BMS: flat on top of the cells (55 mm long; width not measured, 20 guessed) ---
box("BMS 3S (Youmile, width guessed)", W / 2 - 27.5, 12, cells_top, W / 2 + 27.5, 32, cells_top + 3,
    "Electronics", mat("bms", (0.1, 0.25, 0.7, 1)), bevel=0.3)

# --- spot right of the flash: IP2368 (bottom) + Qi transmitter board (top), heat gap between ---
sx0, sx1 = FLASH_X1 + 1.5, W - WALL - 0.3
sy0, sy1 = BUMP_Y0 + 0.5, L - WALL - 0.3
ipx, ipy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
# IP2368 measured 2026-11-20: 35 x 35 mm, 10 mm high in total (lying capacitors), USB-C centred on one edge.
# Board pushed against the right wall so the USB-C reaches the case edge (USB overhang not measured: flush assumed).
IP, IP_H = 35.0, 10.0
ib0 = PLATE_T + 0.5
ix1 = W - WALL - 0.3
ix0 = ix1 - IP
box("IP2368 board (35 x 35, measured)", ix0, ipy - IP / 2, ib0, ix1, ipy + IP / 2, ib0 + 1.6,
    "Electronics", mat("ip2368", (0.1, 0.55, 0.15, 1)), bevel=0.3)
box("IP2368 parts (lying caps; 10 mm total, measured)", ix0 + 3, ipy - 13, ib0 + 1.6, ix1 - 9, ipy + 13, ib0 + IP_H,
    "Electronics", mat("parts", (0.2, 0.2, 0.2, 1)), bevel=0.5)
box("USB-C port (centred on the right edge)", ix1 - 7.5, ipy - 4.5, ib0 + 1.6, ix1, ipy + 4.5, ib0 + 1.6 + 3.2,
    "Electronics", mat("usbc", (0.8, 0.8, 0.82, 1)), bevel=0.8)
qz = ib0 + IP_H + 2.5   # heat gap 2.5 mm (guessed)
# Qi transmitter board measured 2026-11-20: 35.3 x 35.3 mm, 4.2 mm high in total (its USB-C is the tallest part);
# the USB-C sits 6 mm from one side and sticks out 2 mm past the board edge (here: facing the right wall, unused:
# the board runs from the pack). Coil leads reach at most 35 mm from the board.
QI, QI_H = 35.3, 4.2
qx1 = W - WALL - 0.3
qx0 = qx1 - QI
box("Qi transmitter board (35.3 x 35.3, measured)", qx0, ipy - QI / 2, qz, qx1, ipy + QI / 2, qz + 1.6,
    "Electronics", mat("qi board", (0.55, 0.1, 0.55, 1)), bevel=0.3)
box("Qi board parts", qx0 + 3, ipy - 12, qz + 1.6, qx1 - 8, ipy + 12, qz + 3.2,
    "Electronics", mat("parts", (0.2, 0.2, 0.2, 1)), bevel=0.3)
# its USB-C gets desoldered (no USB-C sticking out of the case); coil leads leave the board on the side opposite
# the old USB-C: that side faces the cells (-y), leads ~20 mm to the coil (max 35)
QI_BOARD_Y0 = ipy - QI / 2
# --- Qi coil on the outside back, over the cells ---
coil_z = cells_top + 3.5
# coil size from the listing (50 x 50 x 3, not measured); its leads reach only 35 mm from the Qi board,
# so the coil sits as high as the cells allow (top edge at the last cell), next to the board
COIL_Y = cy0 + 6 * CELL_D - 25
print("coil top edge -> Qi board edge: %.1f mm in the plane" % (QI_BOARD_Y0 - (COIL_Y + 25)))
bpy.ops.mesh.primitive_torus_add(major_radius=19, minor_radius=4, location=(W / 2, COIL_Y, coil_z + 1.5))
ob = bpy.context.object
ob.scale = (1, 1, 1.5 / 4)
bpy.ops.object.transform_apply(scale=True)
place(ob, "Electronics", mat("coil", (0.75, 0.4, 0.1, 1))).name = "Qi coil (50 x 50 x 3)"
box("Qi coil ferrite", W / 2 - 25, COIL_Y - 25, coil_z, W / 2 + 25, COIL_Y + 25, coil_z + 0.4, "Electronics", mat("ferrite", (0.05, 0.05, 0.05, 1)))

# --- XT30 (solar in) + fuse at the bottom edge, between the cell ends and the wall ---
box("XT30 (solar in)", 1.5, WALL + 0.3, PLATE_T + 2, 4.6, WALL + 10.5, PLATE_T + 10, "Electronics",
    mat("xt30", (0.95, 0.8, 0.1, 1)), bevel=0.4)

# --- shell outline: walls up to just above the coil (shown as a see-through frame) ---
top = coil_z + 3 + WALL
sm = mat("shell", (0.6, 0.75, 0.9, 0.18))
bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2, BUMP_Y0 / 2, (PLATE_T + top) / 2))
ob = bpy.context.object
ob.scale = (W, BUMP_Y0, top - PLATE_T)
bpy.ops.object.transform_apply(scale=True)
place(ob, "Shell", sm).name = f"shell (cells), top at {top:.1f} mm"
bpy.ops.mesh.primitive_cube_add(size=1, location=((FLASH_X1 + 1 + W) / 2, (BUMP_Y0 + L) / 2, (PLATE_T + qz + QI_H + WALL) / 2))
ob = bpy.context.object
ob.scale = (W - FLASH_X1 - 1, L - BUMP_Y0, qz + QI_H + WALL - PLATE_T)
bpy.ops.object.transform_apply(scale=True)
place(ob, "Shell", sm).name = "shell (electronics)"
for o in list(collection("Shell").objects):
    if o.name.startswith("shell"):
        o.data.materials[0] = mat("shell edge", (0.2, 0.45, 0.85, 1))
        wf = o.modifiers.new("edges only", 'WIREFRAME')
        wf.thickness = 0.8

# --- labels (top view) ---
lz = top + 1
label("cells 1-2 (G1)", W / 2, cy0 + CELL_D - 12, lz)
label("cells 3-4 (G2)", W / 2, cy0 + 2 * CELL_D, lz)
label("cells 5-6 (G3)", W / 2, cy0 + 5 * CELL_D + 8, lz)
label("IP2368 +\nQi board", ipx, ipy, qz + QI_H + WALL + 1, size=3)
label("camera", BUMP_X1 / 2, (BUMP_Y0 + L) / 2, 3, size=3)
label("flash", (BUMP_X1 + FLASH_X1) / 2, L - 20, 3, size=2.2)
label("BMS", W / 2, 22, lz, size=3)
label("XT30", 3, 16, lz, size=2.2)
label("Qi coil", W / 2, COIL_Y, lz, size=3)
label("USB-C", W - 6, ipy - 8, lz, size=2.5)

# --- camera + light + render settings ---
print("cells top", cells_top, "coil top", coil_z + 3, "shell top", top, "electronics top", qz + QI_H + WALL)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 200), rotation=(math.radians(35), math.radians(-25), 0))
bpy.context.object.data.energy = 3
world = bpy.data.worlds.new("w")
sc.world = world
world.color = (0.9, 0.9, 0.92)
try:
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.85, 0.86, 0.88, 1)
    bg.inputs[1].default_value = 1.0
except Exception as e:
    print("world bg", e)
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'BLENDER_WORKBENCH'):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = 1400, 1400
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = 'Standard'
except TypeError:
    pass

bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.type = 'ORTHO'
cam.data.clip_end = 2000

def shot(name, loc, target, ortho, labels=True):
    import mathutils
    cam.location = loc
    d = mathutils.Vector(target) - mathutils.Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = ortho
    collection("Labels").hide_render = not labels
    sc.render.filepath = os.path.join(OUT, "renders", f"layout-{name}.png")
    bpy.ops.render.render(write_still=True)

os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
shot("top", (W / 2, L / 2, 300), (W / 2, L / 2, 0), 175)
shot("3d", (W / 2 + 160, -150, 170), (W / 2, L / 2, 0), 210, labels=False)
shot("side", (W + 300, L / 2, 5), (W / 2, L / 2, 5), 175, labels=False)
collection("Labels").hide_render = False

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "chonk-layout.blend"))
