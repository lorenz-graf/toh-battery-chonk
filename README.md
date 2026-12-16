# Chonk battery

An 18650 battery pack for the back of the Jolla Phone (2026): 6 cells as 3S2P (~75 Wh), USB-C PD in/out (IP2368 board), 3S BMS with balancing, a Qi wireless-charging pad on its back, and a solar input (XT30) from a separate MPPT box in the panel cable.

Built and tested on the phone: the pack charges over USB-C (a full charge stops at 12.54 V with all three cell groups at 4.18 V), it charges the phone over USB-C PD, and with the case closed it charges the phone through the TOH's power input pin (pin 1), with no cable. The phone recognises it as **TOH Battery Chonk**, can read the pack voltage over I²C, and a button on the side shows the pack level on an RGB LED. Its Qi pad charges a phone wearing the [Qi Charging TOH](https://github.com/lorenz-graf/toh-qi-charging) when you set it on top. Not tested yet: the solar box in the sun, and the phone app.

> [!WARNING]
> **Don't build this yet.** The 9 V on the TOH power input pin (pin 1) might not be as safe or as consistent as the Jolla docs state (5–9 V). Please wait until the 9 V input on that pin is cleared up. The chonk's step-down for pin 1 is set to 8.9 V, close to the top of that range. It also took me weeks to build and get right, so it takes a bit of a masochist to replicate it anyway.

![The chonk with a USB-C cable](media/chonk-usb-c.jpg)

![Inside: the cells and the electronics](media/chonk-open.jpg)

![The solar box](media/solar-box.jpg)

## Charging the phone through pin 1

A step-down turns the pack's 9–12.6 V into 8.9 V for pin 1. The phone takes only about 0.5 A there (it treats TOH input like a plain USB port and uses its 500 mA USB limit), so it charges at about 4.4 W, not the 9 W the docs' 1 A limit would allow. The cover can't change that. For full speed, use a USB-C cable from the chonk's USB-C port.

## Layout

![Layout, top view](renders/layout-top.png)

![Layout, 3D view](renders/layout-3d.png)

![Circuit](renders/wiring.png)

- **Cells:** 6 lying crosswise below the camera bump, 3S2P; BMS flat on the bottom cells; Qi coil on top of the upper cells
- **Board corner** (right of the flash): IP2368 with the Qi transmitter board stacked above it; the IP2368's USB-C in the right edge; XT30 solar input on top, opening in the top edge
- **Camera and flash:** the case slopes down toward the camera; around the cameras it is a flat plate level with the usual camera bump (camera windows and a flash opening built in). The main camera should stay clear; the ultra-wide will probably still see the case edge, and the board corner next to the flash may shade part of the flash (expectations, not tested)
- **Phone switch:** a lever microswitch set into the cover, pressed by the phone's back while the chonk is clipped on. Only then does the step-down for TOH pin 1 get power, so nothing should drain the pack while it is off the phone
- **Level button:** a button behind a flexible tongue in the side wall powers an RP2040-Zero through its own step-down; it is meant to show the pack level on its RGB LED through a window in the top (purple > 75 %, green, orange, red < 25 %, blinking red < 10 %). The phone powers the same RP2040-Zero through TOH pin 7 to read the pack voltage over I²C; two Schottky diodes keep the two 5 V sources apart. Circuit: `renders/wiring.png`
- **Solar fuse:** a bare 5 A glass fuse standing between the cells and the board corner
- **Solar box** (separate, in the panel cable): MPPT board with its cooling fins out through the floor, barrel jack input, short output cable with an XT30 plug

## Charging: one port at a time

**⚠ Charge from only one port at a time: USB-C *or* solar (XT30), never both at once.**

The cells (Molicel INR18650-M35A) take at most 1.7 A of charge current each, so 3.4 A for the 2P pack. USB-C charging is limited to ~26 W (~2.2–2.8 A) and the solar box to ~3 A; both at once would push up to ~6 A into the cells, and the BMS doesn't stop that (it only cuts off at its 20 A limit). Powering a device from the USB-C port while solar charges the pack is fine.

## Files

- `chonk-layout.blend`: the layout model (Blender). This is the current version
- `scripts/make_layout.py`: built the first version of the model headless; later changes were made in Blender directly
- `scripts/export_toh_parts.py` + `reference/`: the cTOH-M back cover and camera bump (layout references, not print parts) (from Jolla's toh-designs repo, github.com/sailfishos/toh-designs, BSD-3-Clause) exported in phone coordinates
- `scripts/make_case.py` + `model/chonk-shell.stl`, `model/chonk-cover.stl` (STEP files in `model/step/`): the case, a shell printed roof down and screwed onto a cTOH-M cover with 2 × M2 × 5 countersunk screws into heat-set inserts at the top end (one rib on each long side's inner wall is removed, as it didn't fit the phone). The shell includes the flat camera plate (the stock camera bump is not needed), closed USB-C and XT30 openings and a button behind a flexible tongue in the side wall; the cover holds the phone switch and the wire exit from the contact board. The script checks that every part fits and that the wired pack can go in from the shell's open side
- `scripts/make_solar_box.py` + `model/solar-box-base.stl`, `model/solar-box-lid.stl` (STEP files in `model/step/`): the solar box, a base and a lid closed with 3 × M2 × 5 countersunk screws into heat-set inserts (print in ASA for UV and heat). The MPPT board's cooling fins stick out through a window in the floor, the barrel jack sits flush in the side wall, and the XT30 cable leaves through the end wall. The trimmers are set before the lid goes on (no holes in the lid). Built; not tested in the sun yet
- `firmware/chonk-fw/`: RP2040-Zero firmware (Arduino, `rp2040:rp2040` core, Adafruit NeoPixel). Shows the pack level on the RGB LED while the level button is held, and answers the phone on I²C: 0x42 with the pack voltage and level, 0x50 with the TOH memory-chip image (CHIP mode, 10 kΩ ID; vendor 0x0002, product 0x0004). The image is generated by `scripts/make_toh_image.py`. Build: `arduino-cli compile --fqbn rp2040:rp2040:waveshare_rp2040_zero --output-dir ../build/fw chonk-fw` in `firmware/`. Tested on the phone: it is detected, and the pack voltage reads correctly about 200 ms after the phone powers the RP2040
- `phone/`: the phone package (`./build-rpm.sh` → `build/toh-chonk-<version>-<release>.aarch64.rpm`, needs Go, Python 3 + Pillow, `rpmbuild`). **Untested: it has never run on a phone.** `toh-chonkd` (Go) is started by symbiosis while the chonk is attached, reads the pack every minute and publishes it on the session D-Bus (`io.github.lorenz_graf.TohChonk`); the **Chonk** app and its cover show the pack level; an optional Patchmanager patch, **Chonk in status bar**, shows it next to the battery. The package also installs the symbiosis config `phone/toh-chonk.yaml` (`/usr/share/tohd-1/tohs/0002/0004/`). Uninstall: `devel-su pkcon remove toh-chonk`
- `renders/`: pictures of the model, the full circuit (`wiring.png`, `scripts/make_wiring.py`), plus the weld plan (`weld-plan.png`) and BMS wiring plan (`bms-wiring.png`), drawn by `scripts/make_weld_plan.py` and `scripts/make_bms_wiring.py`, and the phone switch's measuring sheet (`measure-switch.png`, `scripts/measure_switch.py`)

Sizes of the boards, cells and connectors are measured by caliper; phone thickness, wall thickness and some heights are still guesses.

## License and credits

BSD-3-Clause, see [LICENSE](LICENSE): use, modify and redistribute freely (also commercially), keep the copyright notice, and don't use the authors' names to promote derived products. The back cover and camera bump in `model/` and `reference/` are derived from Jolla's toh-designs (github.com/sailfishos/toh-designs, BSD-3-Clause).

**Use at your own risk.** Lithium cells can catch fire if they are overcharged, shorted or damaged.

Made with the help of Claude.
