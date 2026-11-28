"""Concept model of the knob box: how the parts stack up inside the case.

Each KY-040 is screwed from below into two pillars that hang from the lid; its smooth
collar pokes up through a snug hole in the lid to keep the shaft centred.

All sizes are typical published dimensions for a KY-040 module and a Waveshare
RP2040-Zero, NOT measured parts. This is for seeing the layout, not for printing.

    python hardware/concept.py            # writes hardware/knob-box-concept.glb
    python hardware/concept.py out.json   # also dumps the part list (used by the web viewer)

Coordinates are millimetres, z up. z = 0 is the top surface of the lid.
Needs `pip install trimesh numpy`.
"""
import json
import os
import sys

# --- layout ---------------------------------------------------------------------------
KNOB_X = [-30.0, 0.0, 30.0]      # knob centres along the box
KNOB_Y = -12.0                    # knobs sit toward the front; cables go to the back
BOX_W, BOX_D = 100.0, 64.0        # outside footprint
WALL = 2.0
LID_T = 2.0
BOX_H = 34.0                      # outside height, base to lid top
FLOOR_T = 2.0

# --- typical part sizes ---------------------------------------------------------------
COLLAR_D, COLLAR_ABOVE = 7.0, 2.5       # smooth collar: pokes through a snug lid hole, only for centring
SHAFT_D, SHAFT_TOP = 6.0, 20.0
CAP_D, CAP_H, CAP_GAP = 15.0, 16.0, 1.5  # gap above the collar = room to turn and press
ENC_BODY = (12.0, 12.0, 6.5)             # metal encoder body under the lid
# HW-040 / KY-040 board, in its own coordinates: u = left->right (pins exit the right edge),
# v = bottom->top, origin at the bottom-left corner. Rough measurements from the user's board.
BOARD_W, BOARD_H, BOARD_T = 26.0, 20.0, 1.6
SHAFT_UV = (12.0, 11.5)                  # shaft centre
HOLES_UV = [(5.0, 2.8), (19.0, 2.8)]     # both mounting holes along the bottom edge, 14 mm apart
PIN_V = {"CLK": 16.6, "DT": 14.06, "SW": 11.52, "+": 8.98, "GND": 6.44}
PILLAR_D, SCREW_D, SCREW_HEAD_D = 6.0, 3.0, 5.5    # pillar under the lid, M3 screw
SUPPORT_D, PAD_T = 8.0, 0.8              # floor pillar under each shaft, foam pad on top
PITCH = 2.54
DUPONT_L = 14.0
ZERO = (18.0, 23.5, 1.0)                 # RP2040-Zero board (x, y, thickness)

COLORS = {
    "case": "#3b4150", "lid": "#4a5163", "rib": "#4a5163", "foot": "#1c1c1c",
    "post": "#4a5163", "cap": "#e7e3da", "cap_mark": "#c2410c", "screw": "#b8bcc4", "pad": "#2b2b2b",
    "metal": "#9aa0aa", "shaft": "#cfd3d9", "pcb_ky": "#1f2a44", "pcb_zero": "#1d4ed8",
    "chip": "#111111", "usb": "#c0c4cc", "pin": "#d4af37", "dupont": "#151515",
    "CLK": "#2563eb", "DT": "#16a34a", "SW": "#ea580c", "+": "#dc2626", "GND": "#7c4a1e",
}

parts = []


def box(name, group, color, center, size, opacity=1.0):
    parts.append({"name": name, "group": group, "type": "box", "color": COLORS.get(color, color),
                  "pos": list(center), "size": list(size), "opacity": opacity})


def cyl(name, group, color, center, r, h, sides=32, opacity=1.0):
    parts.append({"name": name, "group": group, "type": "cyl", "color": COLORS.get(color, color),
                  "pos": list(center), "r": r, "h": h, "sides": sides, "opacity": opacity})


def seg(name, group, color, p0, p1, r):
    parts.append({"name": name, "group": group, "type": "seg", "color": COLORS.get(color, color),
                  "p0": list(p0), "p1": list(p1), "r": r})


def build():
    z_floor_top = -BOX_H + FLOOR_T
    hx, hy = BOX_W / 2, BOX_D / 2

    # --- case: base with walls, back wall has a USB-C opening ------------------------
    box("floor", "case", "case", (0, 0, -BOX_H + FLOOR_T / 2), (BOX_W, BOX_D, FLOOR_T), 0.35)
    wall_h = BOX_H - FLOOR_T - LID_T
    wz = z_floor_top + wall_h / 2
    box("wall front", "case", "case", (0, -hy + WALL / 2, wz), (BOX_W, WALL, wall_h), 0.35)
    box("wall left", "case", "case", (-hx + WALL / 2, 0, wz), (WALL, BOX_D, wall_h), 0.35)
    box("wall right", "case", "case", (hx - WALL / 2, 0, wz), (WALL, BOX_D, wall_h), 0.35)
    # back wall in four pieces around a 12 x 7 mm USB-C opening
    usb_x, usb_w, usb_z0, usb_h = 0.0, 12.0, z_floor_top + 1.0, 7.0
    by = hy - WALL / 2
    left_w = (usb_x - usb_w / 2) + hx
    box("wall back L", "case", "case", (-hx + left_w / 2, by, wz), (left_w, WALL, wall_h), 0.35)
    box("wall back R", "case", "case", (hx - left_w / 2, by, wz), (left_w, WALL, wall_h), 0.35)
    box("wall back low", "case", "case", (usb_x, by, z_floor_top + (usb_z0 - z_floor_top) / 2),
        (usb_w, WALL, usb_z0 - z_floor_top), 0.35)
    top_h = (-LID_T) - (usb_z0 + usb_h)
    box("wall back high", "case", "case", (usb_x, by, usb_z0 + usb_h + top_h / 2), (usb_w, WALL, top_h), 0.35)
    for i, (fx, fy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        cyl(f"rubber foot {i + 1}", "case", "foot", (fx * (hx - 8), fy * (hy - 8), -BOX_H - 1), 4, 2)
        cyl(f"screw post {i + 1}", "case", "post", (fx * (hx - 5), fy * (hy - 5), z_floor_top + wall_h / 2),
            2.75, wall_h, opacity=0.6)

    # --- lid, with stiffening ribs between the encoders ------------------------------
    box("lid", "lid", "lid", (0, 0, -LID_T / 2), (BOX_W, BOX_D, LID_T), 0.55)
    for x in (-15, 15):
        box(f"lid rib x{x:+.0f}", "lid", "rib", (x, -6, -LID_T - 2), (1.6, BOX_D - 2 * WALL - 20, 4), 0.55)

    # --- RP2040-Zero lying flat at the back, USB-C into the back wall ----------------
    zx, zy = 0.0, hy - WALL - ZERO[1] / 2 - 0.5
    zz = z_floor_top + 1.5 + ZERO[2] / 2          # on a 1.5 mm ledge in a pocket
    box("pocket rail L", "case", "post", (zx - ZERO[0] / 2 - 1.2, zy, z_floor_top + 1.5), (1.6, ZERO[1], 3), 0.6)
    box("pocket rail R", "case", "post", (zx + ZERO[0] / 2 + 1.2, zy, z_floor_top + 1.5), (1.6, ZERO[1], 3), 0.6)
    box("RP2040-Zero", "board", "pcb_zero", (zx, zy, zz), ZERO)
    box("RP2040 chip", "board", "chip", (zx, zy - 2, zz + 0.9), (7, 7, 0.8))
    box("USB-C port", "board", "usb", (zx, hy - WALL - 3.2, zz + ZERO[2] / 2 + 1.6), (9, 7.4, 3.2))
    # pads: GP0..GP8 down one long edge, GND/3V3 at the USB end of the other edge
    pad_z = zz + ZERO[2] / 2
    gp_pads = [(zx + ZERO[0] / 2 - 1.2, zy + ZERO[1] / 2 - 3 - i * PITCH, pad_z) for i in range(9)]
    gnd_pad = (zx - ZERO[0] / 2 + 1.2, zy + ZERO[1] / 2 - 3 - PITCH, pad_z)
    v33_pad = (zx - ZERO[0] / 2 + 1.2, zy + ZERO[1] / 2 - 3 - 2 * PITCH, pad_z)

    # --- encoders: board screwed up into two pillars that hang from the lid -----------
    for e, kx in enumerate(KNOB_X):
        n = e + 1
        ky = KNOB_Y
        g_enc, g_cap = "encoder", "cap"
        cyl(f"knob {n} collar", g_enc, "metal", (kx, ky, (-LID_T + COLLAR_ABOVE) / 2 - 0.0),
            COLLAR_D / 2, COLLAR_ABOVE + LID_T)
        cyl(f"knob {n} shaft", g_enc, "shaft", (kx, ky, (COLLAR_ABOVE + SHAFT_TOP) / 2), SHAFT_D / 2,
            SHAFT_TOP - COLLAR_ABOVE)
        cap_z0 = COLLAR_ABOVE + CAP_GAP
        cyl(f"knob {n} cap", g_cap, "cap", (kx, ky, cap_z0 + CAP_H / 2), CAP_D / 2, CAP_H, sides=48)
        box(f"knob {n} cap pointer", g_cap, "cap_mark", (kx, ky - CAP_D / 2 + 2.2, cap_z0 + CAP_H + 0.2),
            (1.4, 4, 0.4))
        body_z = -LID_T - ENC_BODY[2] / 2
        box(f"knob {n} encoder body", g_enc, "metal", (kx, ky, body_z), ENC_BODY)
        pcb_z = -LID_T - ENC_BODY[2] - BOARD_T / 2
        pcb_bottom = pcb_z - BOARD_T / 2

        # board lies with its pins pointing to the back of the box (+y)
        def at(u, v):
            return kx - (v - SHAFT_UV[1]), ky + (u - SHAFT_UV[0])
        cx, cy = at(BOARD_W / 2, BOARD_H / 2)
        box(f"knob {n} KY-040 board", g_enc, "pcb_ky", (cx, cy, pcb_z), (BOARD_H, BOARD_W, BOARD_T))
        hx0, hy0 = at(24.25, 11.5)
        box(f"knob {n} pin header", g_enc, "dupont", (hx0, hy0, pcb_z + BOARD_T / 2 + 1.25), (13, 2.5, 2.5))

        # two pillars hang from the lid; M3 screws come up through the board's holes into them
        pillar_h = ENC_BODY[2]                       # board sits right under the encoder body
        for h, (u, v) in enumerate(HOLES_UV):
            hx_, hy_ = at(u, v)
            cyl(f"knob {n} pillar {h + 1}", "pillar", "post", (hx_, hy_, -LID_T - pillar_h / 2), PILLAR_D / 2, pillar_h)
            cyl(f"knob {n} screw {h + 1}", "screw", "screw", (hx_, hy_, pcb_bottom + 3), SCREW_D / 2, 6, sides=16)
            cyl(f"knob {n} screw head {h + 1}", "screw", "screw", (hx_, hy_, pcb_bottom - 0.9), SCREW_HEAD_D / 2, 1.8)

        # floor pillar right under the shaft takes the press; foam pad closes the gap
        sup_top = pcb_bottom - PAD_T
        cyl(f"knob {n} floor support", "support", "post", (kx, ky, (z_floor_top + sup_top) / 2),
            SUPPORT_D / 2, sup_top - z_floor_top)
        cyl(f"knob {n} foam pad", "support", "pad", (kx, ky, sup_top + PAD_T / 2), SUPPORT_D / 2, PAD_T)

        # right-angle header pins out the board's right edge (= back of the box), Dupont plugs, wires
        for pin, v in PIN_V.items():
            px, py = at(28.5, v)
            box(f"knob {n} pin {pin}", g_enc, "pin", (px, py, pcb_z + 1.25), (0.64, 9, 0.64))
            _, plug_y0 = at(31.0, v)
            box(f"knob {n} plug {pin}", "wire", "dupont", (px, plug_y0 + DUPONT_L / 2, pcb_z + 1.25), (2.4, DUPONT_L, 2.4))
            pcb_y_end = plug_y0 + DUPONT_L
            start = (px, pcb_y_end, pcb_z + 1.25)
            if pin in ("CLK", "DT", "SW"):
                end = gp_pads[3 * e + {"CLK": 0, "DT": 1, "SW": 2}[pin]]
            else:
                end = gnd_pad if pin == "GND" else v33_pad
            end = (end[0] + (e - 1) * 0.35, end[1], end[2])   # three wires share the GND/3V3 hole
            path = [start, (start[0], start[1] + 2, start[2] - 3),
                    ((start[0] + end[0]) / 2, min(start[1] + 2, hy - WALL - 1.5), (start[2] + end[2]) / 2 + 2),
                    (end[0], end[1], end[2] + 5), end]
            for a, b in zip(path, path[1:]):
                seg(f"knob {n} wire {pin}", "wire", pin, a, b, 0.55)


def export_glb(path):
    import numpy as np
    import trimesh

    scene = trimesh.Scene()
    for i, p in enumerate(parts):
        if p["type"] == "box":
            m = trimesh.creation.box(extents=p["size"])
            m.apply_translation(p["pos"])
        elif p["type"] == "cyl":
            m = trimesh.creation.cylinder(radius=p["r"], height=p["h"], sections=p["sides"])
            m.apply_translation(p["pos"])
        else:
            m = trimesh.creation.cylinder(radius=p["r"], segment=[p["p0"], p["p1"]], sections=10)
        rgb = [int(p["color"][j:j + 2], 16) for j in (1, 3, 5)]
        alpha = int(255 * p.get("opacity", 1.0))
        mat = trimesh.visual.material.PBRMaterial(
            name=p["name"], baseColorFactor=rgb + [alpha], metallicFactor=0.0, roughnessFactor=0.7,
            alphaMode="BLEND" if alpha < 255 else "OPAQUE", doubleSided=True)
        m.visual = trimesh.visual.TextureVisuals(material=mat)
        m.apply_scale(0.001)                       # glTF is in metres
        scene.add_geometry(m, node_name=f"{p['name']} #{i}", geom_name=f"{p['name']} #{i}")
    # glTF is y-up; rotate so the box sits upright in Blender
    scene.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    scene.export(path)


if __name__ == "__main__":
    build()
    here = os.path.dirname(os.path.abspath(__file__))
    export_glb(os.path.join(here, "knob-box-concept.glb"))
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w") as f:
            json.dump(parts, f, separators=(",", ":"))
    print(f"{len(parts)} parts written")
