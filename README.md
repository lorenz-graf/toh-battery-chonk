# Chonk battery

An 18650 battery pack for the back of the Jolla Phone (2026): 6 cells as 3S2P (~75 Wh), USB-C PD in/out (IP2368 board), 3S BMS with balancing, a Qi wireless-charging pad on its back, and a solar input (XT30) from a separate MPPT box in the panel cable.

Early design stage: only a rough layout model so far, nothing printed or built.

## Layout

![Layout, top view](renders/layout-top.png)

![Layout, 3D view](renders/layout-3d.png)

- **Cells:** 6 lying crosswise below the camera bump, 3S2P; BMS flat on the bottom cells; Qi coil on top of the upper cells
- **Board corner** (right of the flash): IP2368 with the Qi transmitter board stacked above it; the IP2368's USB-C in the right edge; XT30 solar input on top, opening in the top edge
- **Camera and flash:** the case slopes down toward the camera and keeps ~5 mm from the flash. The main camera should stay clear; the ultra-wide will probably still see the case edge (expectation, not tested)
- **Solar box** (separate, in the panel cable): MPPT board with its cooling fins out through the floor, barrel jack input, short output cable with an XT30 plug

## Files

- `chonk-layout.blend`: the layout model (Blender). This is the current version
- `scripts/make_layout.py`: built the first version of the model headless; later changes were made in Blender directly
- `scripts/export_toh_parts.py` + `model/`: the cTOH-M back cover and camera bump (from Jolla's toh-designs repo, github.com/sailfishos/toh-designs, BSD-3-Clause) exported in phone coordinates
- `renders/`: pictures of the model

Sizes of the boards, cells and connectors are measured by caliper; phone thickness, wall thickness and some heights are still guesses.

## License and credits

BSD-3-Clause, see [LICENSE](LICENSE): use, modify and redistribute freely (also commercially), keep the copyright notice, and don't use the authors' names to promote derived products. The back cover and camera bump in `model/` are derived from Jolla's toh-designs (github.com/sailfishos/toh-designs, BSD-3-Clause). Designed with the help of Claude.

**Untested design: use at your own risk.** Lithium cells can catch fire if they are overcharged, shorted or damaged.
