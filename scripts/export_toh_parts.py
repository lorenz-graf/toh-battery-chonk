# Export the cTOH-M frame (no-sanding) and its camera bump in phone coordinates, for the layout model.
# Same transform as ../../toh-devkit/scripts/make_dev_cover.py: Jolla's toh-3d-model frame,
# X = -37 + u, Y = -78.8 + v (u from the right edge, v from the bottom edge, seen from behind),
# inside of the cover = +Z, plate inner surface Z = -1.6, outside Z = -3.0.
# The bump STEP is assumed to share the frame's source coordinates (it is a separate print part of the same design).
# Run from the project folder (toh-battery-chonk): freecadcmd -c "exec(open('scripts/export_toh_parts.py').read())"
import Part, MeshPart, FreeCAD as App
import os
HERE = os.getcwd()
assert os.path.exists(os.path.join(HERE, "STATUS.md")), "run from the project folder (toh-battery-chonk)"
SRC = os.environ.get("TOH_DESIGNS", os.path.join(HERE, "..", "3d", "og jolla stuff"))
M = App.Matrix(-1, 0, 0, -0.23,  0, 0, -1, -78.65,  0, -1, 0, 0,  0, 0, 0, 1)
for name, out in (("Optional_Frame-Final1-no sanding.step", "toh-frame.stl"),
                  ("2-Bump-Final2_with_integrated_supports.step", "toh-bump.stl")):
    s = Part.read(os.path.join(SRC, name)).transformGeometry(M)
    sol = sorted(s.Solids, key=lambda x: -x.Volume)
    if out == "toh-bump.stl":
        sol = sol[:1]           # drop the small built-in print supports
    shape = Part.makeCompound(sol)
    b = shape.BoundBox
    print(out, "solids", len(sol), "u %.1f..%.1f v %.1f..%.1f Z %.2f..%.2f" % (
        b.XMin + 37, b.XMax + 37, b.YMin + 78.8, b.YMax + 78.8, b.ZMin, b.ZMax))
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(HERE, "reference", out))
