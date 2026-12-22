"""The quality lab, HD (Level 11, build 0.61; plans/level11_plan.png, approved 22 Dec 2026).

On the strip of Abel Thorne's field west of the forklift yard: a small brick laboratory of 1976, red facing brick with a
concrete band, steel windows and a flat felted roof with three dome lights. White tiles to the ceiling inside. Footprint
x -37.6..-28.6, z 0.9..8.1 (plans/act3_layout.json "11"). The game places the origin at world (-33.1, 4.5) and every
coordinate below is in world metres (ivlib/world.py).

Inside, as drawn: the precision lathe and the test rig along the north wall, the calibration bench in the north-west
corner, the visitors' gallery's place on the west wall, the three grade trays (A, B, reject) under the south windows. The
crew's door and the parts' way out are in the east wall. Outside the north wall the rack the beam truck fills, and the hatch
the beams go in by.

Nodes the game drives: lb_south (the south wall) and lb_roof fade as the owner comes in; lb_chuck (an empty: it spins, about
world x) with lb_part under it (the blank in the jaws); lb_slide (an empty: the carriage and its tool, travels along x);
lb_ram (an empty: the rig's gauge head comes down), lb_n1, lb_n2 (empties: the two dial needles, about world z), lb_job (the
part on the rig's anvil), lb_lampL, lb_lampR (status lamps), lb_stamp (an empty: the grade stamp on its arm); p1_/p2_/p3_ (lathe
precision: coolant, the dial readouts, the chip guard), k1_/k2_/k3_ (calibration kit: gauge blocks, the surface plate, the
master ring set), t1_/t2_/t3_ (test rig speed: the loading arm, the second dial stand, the powered head), g1_ (Grade A
steel: the stamped bars on the rack), x_gallery (the visitors' gallery), lb_mark (its place painted on the floor before
that). Anchors: sign_spot, tag_a, tag_b, tag_r, tag_beam, swarf_spot, lab_a, lab_b, lab_r, seat_whitlow.
"""
import math

import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, World, flag_materials, flags, shots

OX, OZ = -33.1, 4.5
w = World(OX, OZ)
X0, X1, Z0, Z1 = -37.6, -28.6, 0.9, 8.1
T = 0.2
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
CEIL, TOP = 3.0, 3.5                             # the ceiling, the parapet's top
FLOOR = 0.03
DOOR = (5.0, 6.4, 2.3)                           # the east door: z0, z1, height
LATHE = (-35.3, 2.0, -31.9, 3.1)
RIG = (-31.1, 2.0, -29.5, 2.8)
CAL = (-37.35, 1.6, -36.6, 3.4)
TRAYS = (-33.8, 7.2, -30.4, 7.85)
GALLERY = (-37.35, 4.4, -36.0, 7.85)
RACK = (-35.4, -0.1, -31.4, 0.75)
AXIS_Y, AXIS_Z = 1.12, 2.5                       # the lathe's centre line
CHUCK_X = -34.42

BRICK_C, BAND, WIN, GLASS = "#9a4f3a", "#b9b2a2", "#e6e2d6", "#a9c0c6"
TILE, GROUT, FLOOR_C, FLOOR_D = "#eceee9", "#c9cec9", "#dfe2dc", "#b9c3c0"
GREEN, GREEN_D, STEEL, DARK, BRASS = "#5f7f74", "#3d574f", "#9aa0a4", "#2b2e30", "#b8913a"
CREAM, WOOD_C, BLUE, RED, FELT = "#ddd5c0", "#a8794a", "#34586f", "#b3261e", "#4c4e4d"


def tiles(p, x0, z0, x1, z1, axis, y1, holes=()):
    """white wall tiles on an inside face: one sheet and its grout lines (every other course: the eye fills in the rest)"""
    def seg(a0, a1, b0, b1):
        if axis == "x":
            w.box(p, a0, z0, a1, z1, b0, b1, TILE, PAINT, jitter=0.01)
        else:
            w.box(p, x0, a0, x1, a1, b0, b1, TILE, PAINT, jitter=0.01)
    lo, hi = (x0, x1) if axis == "x" else (z0, z1)
    cur = lo
    for a0, a1, y0h, y1h in sorted(holes) + [(hi, hi, 0, 0)]:
        if a0 - cur > 0.01:
            seg(cur, a0, FLOOR, y1)
        if a1 > a0:
            if y0h > FLOOR:
                seg(a0, a1, FLOOR, y0h)
            seg(a0, a1, y1h, y1)
        cur = a1
    zf, d = (z1, 0.004) if axis == "x" else (x1, 0.004)
    if axis == "x" and z0 > OZ:
        zf, d = z0, -0.004
    if axis == "z" and x0 > OX:
        zf, d = x0, -0.004
    for y in np.arange(0.45, y1 - 0.1, 0.42):
        spans, cur = [], lo
        for a0, a1, y0h, y1h in sorted(holes) + [(hi, hi, -9, -9)]:
            if a0 > cur + 0.01:
                spans.append((cur, a0))
            if a1 > a0 and not (y0h - 0.02 < y < y1h + 0.02):
                spans.append((a0, a1))
            cur = a1
        for a, b in spans:
            if axis == "x":
                w.box(p, a, min(zf, zf + d), b, max(zf, zf + d), y - 0.006, y + 0.006, GROUT, PAINT, jitter=0.0)
            else:
                w.box(p, min(zf, zf + d), a, max(zf, zf + d), b, y - 0.006, y + 0.006, GROUT, PAINT, jitter=0.0)


def window(p, x0, x1, y0, y1, z, face, panes=4):
    """a steel window in a wall that runs along x; face +1 looks south, -1 north"""
    a, b = (z - 0.05, z + 0.05)
    for q0, q1, r0, r1 in ((x0, x1, y0, y0 + 0.05), (x0, x1, y1 - 0.05, y1), (x0, x0 + 0.05, y0, y1), (x1 - 0.05, x1, y0, y1)):
        w.box(p, q0, a, q1, b, r0, r1, WIN, METAL, jitter=0.0)
    w.box(p, x0 + 0.04, z - 0.01, x1 - 0.04, z + 0.01, y0 + 0.04, y1 - 0.04, GLASS, PAINT, jitter=0.0)
    for x in np.linspace(x0, x1, panes + 1)[1:-1]:
        w.box(p, x - 0.018, z - 0.03, x + 0.018, z + 0.03, y0, y1, WIN, METAL, jitter=0.0)
    w.box(p, x0, z - 0.03, x1, z + 0.03, y1 - 0.42, y1 - 0.385, WIN, METAL, jitter=0.0)
    w.box(p, x0 - 0.08, z + face * 0.06, x1 + 0.08, z + face * 0.2, y0 - 0.07, y0, BAND, PAINT)


def dial(p, x, y, z, r, face=CREAM):
    """a dial gauge that looks south: its case, face, ticks (the needle is the game's)"""
    w.zcyl(p, x, y, z - 0.05, z, r, DARK, METAL, segs=20)
    w.zcyl(p, x, y, z, z + 0.006, r * 0.88, face, PAINT, segs=20)
    for k in range(9):
        t = math.radians(-120 + k * 30)
        a, b = x + math.sin(t) * r * 0.72, y + math.cos(t) * r * 0.72
        col = RED if k in (0, 1, 7, 8) else DARK
        w.box(p, a - r * 0.05, z + 0.006, a + r * 0.05, z + 0.009, b - r * 0.05, b + r * 0.05, col, PAINT, jitter=0.0)


def build(mats):
    mats = flag_materials(mats)
    r = root("lab_hd")
    shell, south, roof, kit = (HDPart(n, seed=6111 + i) for i, n in enumerate(("lb_shell", "lb_south", "lb_roof", "lb_kit")))

    # ================================================================================= the slab, the floor: white tiles, a grey check
    w.box(shell, X0 - 0.12, Z0 - 0.12, X1 + 0.12, Z1 + 0.12, -0.12, FLOOR - 0.012, BAND, PAINT, jitter=0.02)
    w.box(shell, XI0, ZI0, XI1, ZI1, FLOOR - 0.012, FLOOR, FLOOR_C, PAINT, jitter=0.01)
    n, m = 14, 11
    dx, dz = (XI1 - XI0) / n, (ZI1 - ZI0) / m
    for i in range(1, n):
        w.box(shell, XI0 + i * dx - 0.007, ZI0, XI0 + i * dx + 0.007, ZI1, FLOOR, FLOOR + 0.002, FLOOR_D, PAINT, jitter=0.0)
    for j in range(1, m):
        w.box(shell, XI0, ZI0 + j * dz - 0.007, XI1, ZI0 + j * dz + 0.007, FLOOR, FLOOR + 0.002, FLOOR_D, PAINT, jitter=0.0)
    for i in range(n):                                                                                                 # small grey insets where the tiles meet, every other one
        for j in range(m):
            if (i + j) % 2 == 0 and i and j:
                x, z = XI0 + i * dx, ZI0 + j * dz
                w.box(shell, x - 0.07, z - 0.07, x + 0.07, z + 0.07, FLOOR, FLOOR + 0.003, "#8fa09c", PAINT, jitter=0.02)
    w.box(shell, X1 + 0.12, DOOR[0] - 0.2, X1 + 0.9, DOOR[1] + 0.2, -0.1, 0.02, BAND, PAINT, jitter=0.02)          # the step at the door
    w.box(shell, XI1 - 0.75, DOOR[0] + 0.1, XI1 - 0.05, DOOR[1] - 0.1, FLOOR, FLOOR + 0.012, "#5a4632", PAINT, jitter=0.04)   # the mat

    # ================================================================================= the walls: brick outside, a concrete band, tiles inside
    NW = ((-36.6, -33.9), (-32.4, -29.7))                                                                              # the north windows, high over the machines
    SW = ((-36.9, -34.5), (-33.9, -31.5), (-31.0, -29.2))
    WY = (1.75, 2.65)
    SY = (1.05, 2.45)

    def wall_x(p, z0, z1, wins, wy, inner):
        cur = X0
        for a0, a1 in wins + ((X1, X1),):
            w.box(p, cur, z0, a0, z1, 0.0, TOP - 0.12, BRICK_C, BRICK, jitter=0.02)
            if a1 > a0:
                w.box(p, a0, z0, a1, z1, 0.0, wy[0], BRICK_C, BRICK, jitter=0.02)
                w.box(p, a0, z0, a1, z1, wy[1], TOP - 0.12, BRICK_C, BRICK, jitter=0.02)
            cur = a1
        w.box(p, X0 - 0.04, z0 - 0.04, X1 + 0.04, z1 + 0.04, TOP - 0.12, TOP, BAND, PAINT)
        out = z0 - 0.02 if inner > 0 else z1
        for a0, a1 in wins:                                                                                            # concrete lintels
            w.box(p, a0 - 0.12, out, a1 + 0.12, out + 0.02, wy[1], wy[1] + 0.18, BAND, PAINT)
    wall_x(shell, Z0, ZI0, NW, WY, 1)
    wall_x(south, ZI1, Z1, SW, SY, -1)
    for a0, a1 in NW:
        window(shell, a0, a1, *WY, Z0 + 0.1, -1)
    for a0, a1 in SW:
        window(south, a0, a1, *SY, Z1 - 0.1, 1)
    w.box(shell, X0, ZI0, XI0, ZI1, 0.0, TOP - 0.12, BRICK_C, BRICK, jitter=0.02)                                    # west
    w.box(shell, X0 - 0.04, ZI0, XI0 + 0.04, ZI1, TOP - 0.12, TOP, BAND, PAINT)
    w.box(shell, XI1, ZI0, X1, DOOR[0], 0.0, TOP - 0.12, BRICK_C, BRICK, jitter=0.02)                                # east, with the door
    w.box(shell, XI1, DOOR[1], X1, ZI1, 0.0, TOP - 0.12, BRICK_C, BRICK, jitter=0.02)
    w.box(shell, XI1, DOOR[0], X1, DOOR[1], DOOR[2], TOP - 0.12, BRICK_C, BRICK, jitter=0.02)
    w.box(shell, XI1 - 0.04, ZI0, X1 + 0.04, ZI1, TOP - 0.12, TOP, BAND, PAINT)
    w.box(shell, X1, DOOR[0] - 0.12, X1 + 0.02, DOOR[1] + 0.12, DOOR[2], DOOR[2] + 0.18, BAND, PAINT)
    tiles(shell, XI0, ZI0, XI1, ZI0 + 0.012, "x", CEIL, [(a, b, *WY) for a, b in NW])
    tiles(shell, XI0, ZI0, XI0 + 0.012, ZI1, "z", CEIL)
    tiles(shell, XI1 - 0.012, ZI0, XI1, ZI1, "z", CEIL, [(DOOR[0], DOOR[1], 0.0, DOOR[2])])
    tiles(south, XI0, ZI1 - 0.012, XI1, ZI1, "x", CEIL, [(a, b, *SY) for a, b in SW])
    for z in DOOR[:2]:                                                                                                 # the door's frame; its two leaves hooked back outside
        w.box(shell, XI1 - 0.02, z - 0.04, X1 + 0.02, z + 0.04, FLOOR, DOOR[2], WIN, METAL)
    w.box(shell, XI1 - 0.02, DOOR[0], X1 + 0.02, DOOR[1], DOOR[2] - 0.06, DOOR[2], WIN, METAL)
    for a, b in ((DOOR[0] - 0.72, DOOR[0] - 0.04), (DOOR[1] + 0.04, DOOR[1] + 0.72)):
        w.box(shell, X1 + 0.02, a, X1 + 0.06, b, 0.06, DOOR[2] - 0.06, BLUE, PAINT)
        w.box(shell, X1 + 0.06, a + 0.12, X1 + 0.066, b - 0.12, 1.25, 1.95, GLASS, PAINT, jitter=0.0)
        w.box(shell, X1 + 0.06, a + 0.06, X1 + 0.068, b - 0.06, 0.12, 0.32, STEEL, METAL)                            # kick plates
    w.box(shell, XI0, ZI0, XI1, ZI0 + 0.03, FLOOR, FLOOR + 0.1, "#6c7b78", PAINT)                                    # a coved grey skirting
    w.box(shell, XI0, ZI0, XI0 + 0.03, ZI1, FLOOR, FLOOR + 0.1, "#6c7b78", PAINT)
    w.box(shell, XI0, ZI0 + 0.012, XI1, ZI0 + 0.018, 1.42, 1.5, "#4d8078", PAINT, jitter=0.0)                       # a green tile band round the room
    w.box(shell, XI0 + 0.012, ZI0, XI0 + 0.018, ZI1, 1.42, 1.5, "#4d8078", PAINT, jitter=0.0)
    anchor("sign_spot", w.B(-33.1, 2.92, Z1 + 0.03), r)
    w.cyl(south, -28.95, Z1 + 0.06, 0.1, 0.05, TOP - 0.3, DARK, METAL, segs=10)                                      # a downpipe
    w.box(south, -29.05, Z1, -28.85, Z1 + 0.12, TOP - 0.3, TOP - 0.12, DARK, METAL)

    # ================================================================================= the roof (it fades): felt, dome lights, the extract
    w.box(roof, XI0, ZI0, XI1, ZI1, CEIL, CEIL + 0.18, FELT, PAINT, jitter=0.03)
    w.box(roof, XI0 + 0.01, ZI0 + 0.01, XI1 - 0.01, ZI1 - 0.01, CEIL - 0.02, CEIL, "#f1f0ea", PAINT, jitter=0.0)
    for x in np.arange(XI0 + 1.0, XI1 - 0.3, 1.0):
        w.box(roof, x - 0.03, ZI0, x + 0.03, ZI1, CEIL + 0.18, CEIL + 0.188, "#3f4140", PAINT, jitter=0.0)
    for x in (-35.6, -33.1, -30.6):
        w.box(roof, x - 0.55, 4.0, x + 0.55, 5.1, CEIL + 0.18, CEIL + 0.34, STEEL, METAL)
        a, b = w.W(x, 4.55)
        roof.dome((a, b, CEIL + 0.34), 0.52, "#d5e0e2", PAINT, segs=(14, 4), scale=(1, 1, 0.45))
    w.box(roof, -34.3, 1.5, -33.5, 2.2, CEIL + 0.18, CEIL + 0.62, STEEL, METAL)                                      # the lathe's oil-mist extract
    w.cyl(roof, -33.9, 1.85, CEIL + 0.62, 0.14, 0.5, STEEL, METAL, segs=12)
    w.cyl(roof, -33.9, 1.85, CEIL + 1.16, 0.24, 0.05, STEEL, METAL, segs=12)
    for z in (2.6, 6.2):                                                                                               # strip lights on the ceiling
        for x in (-35.7, -32.9, -30.1):
            w.box(roof, x - 0.62, z - 0.08, x + 0.62, z + 0.08, CEIL - 0.1, CEIL - 0.02, CREAM, PAINT)
            w.box(roof, x - 0.6, z - 0.05, x + 0.6, z + 0.05, CEIL - 0.13, CEIL - 0.1, "#f7f5e6", PAINT, jitter=0.0)

    # ================================================================================= the precision lathe (a toolroom centre lathe, grey-green)
    x0, z0, x1, z1 = LATHE
    zc = AXIS_Z
    for a, b in ((x0, x0 + 1.0), (x1 - 0.75, x1)):                                                                    # the two cast pedestals
        w.box(kit, a + 0.03, zc - 0.32, b - 0.03, zc + 0.32, FLOOR, 0.72, GREEN, PAINT, jitter=0.01, bevel=0.015)
        w.box(kit, a, zc - 0.36, b, zc + 0.36, FLOOR, FLOOR + 0.09, GREEN_D, PAINT, bevel=0.01)
    w.box(kit, x0 + 0.12, zc + 0.32, x0 + 0.88, zc + 0.335, 0.2, 0.62, GREEN_D, PAINT, jitter=0.0)                   # the motor's louvred door
    for k in range(6):
        w.box(kit, x0 + 0.24, zc + 0.335, x0 + 0.76, zc + 0.345, 0.26 + k * 0.055, 0.28 + k * 0.055, DARK, METAL, jitter=0.0)
    w.box(kit, x0 + 1.0, zc - 0.3, x1 - 0.75, zc + 0.3, 0.42, 0.5, STEEL, METAL)                                     # the swarf tray
    for a, b in ((zc - 0.3, zc - 0.28), (zc + 0.28, zc + 0.3)):
        w.box(kit, x0 + 1.0, a, x1 - 0.75, b, 0.5, 0.58, STEEL, METAL)
    w.box(kit, x0 + 0.95, zc - 0.2, x1, zc + 0.2, 0.72, 0.88, GREEN, PAINT, jitter=0.01)                             # the bed and its ground ways
    for z in (zc - 0.17, zc - 0.07, zc + 0.07, zc + 0.17):
        w.box(kit, x0 + 0.95, z - 0.022, x1, z + 0.022, 0.88, 0.91, "#c3c8ca", METAL, jitter=0.0)
    w.box(kit, x0 + 0.02, zc - 0.3, x0 + 0.78, zc + 0.3, 0.72, 1.42, GREEN, PAINT, jitter=0.01, bevel=0.025)         # the headstock
    w.box(kit, x0 + 0.06, zc - 0.26, x0 + 0.74, zc + 0.26, 1.42, 1.46, GREEN_D, PAINT)
    w.box(kit, x0 + 0.1, zc + 0.3, x0 + 0.7, zc + 0.315, 0.8, 1.34, "#cfd4cf", PAINT, jitter=0.0)                    # its speed plate, levers and dials
    for k, (a, b) in enumerate(((0.2, 1.2), (0.4, 1.2), (0.6, 1.2), (0.3, 0.95), (0.52, 0.95))):
        w.zcyl(kit, x0 + a, b, zc + 0.315, zc + 0.35, 0.05, DARK if k % 2 else STEEL, METAL, segs=12)
        w.beam(kit, (x0 + a, b, zc + 0.35), (x0 + a + 0.07, b + 0.1, zc + 0.4), 0.018, STEEL)
        w.zcyl(kit, x0 + a + 0.07, b + 0.1, zc + 0.385, zc + 0.42, 0.022, RED if k == 3 else DARK, PAINT, segs=8)
    w.xcyl(kit, x0 + 0.78, x0 + 0.8, AXIS_Y, zc, 0.13, STEEL, METAL, segs=20)
    w.box(kit, x1 - 0.55, zc - 0.13, x1 - 0.2, zc + 0.13, 0.91, 1.02, GREEN, PAINT)                                   # the tailstock, its barrel, centre and wheel
    w.xcyl(kit, x1 - 0.62, x1 - 0.16, AXIS_Y, zc, 0.1, GREEN, PAINT, segs=16)
    w.xcyl(kit, x1 - 0.78, x1 - 0.62, AXIS_Y, zc, 0.045, STEEL, METAL, segs=12)
    w.xcyl(kit, x1 - 0.86, x1 - 0.78, AXIS_Y, zc, 0.02, STEEL, METAL, segs=8)
    w.xcyl(kit, x1 - 0.16, x1 - 0.12, AXIS_Y, zc, 0.12, STEEL, METAL, segs=16)
    w.xcyl(kit, x0 + 1.0, x1 - 0.1, 0.66, zc + 0.24, 0.02, STEEL, METAL, segs=8)                                      # the lead screw and the feed shaft
    w.xcyl(kit, x0 + 1.0, x1 - 0.1, 0.6, zc + 0.24, 0.014, STEEL, METAL, segs=8)
    w.box(kit, x0 + 0.95, zc - 0.36, x1 - 0.1, zc - 0.34, 0.9, 1.6, GREEN_D, PAINT)                                  # the splash back, a lamp on its arm
    w.tube(kit, [(-33.6, 1.55, zc - 0.33), (-33.6, 1.85, zc - 0.28), (-33.75, 1.95, zc - 0.05)], 0.016, DARK, METAL, segs=6)
    w.cyl(kit, -33.75, zc - 0.03, 1.86, 0.08, 0.1, GREEN_D, METAL, segs=12)
    for k in range(5):                                                                                                 # tool bits in a rack on top of the headstock
        w.box(kit, x0 + 0.14 + k * 0.12, zc - 0.05, x0 + 0.18 + k * 0.12, zc + 0.08, 1.46, 1.5, STEEL, METAL)
    w.box(kit, x0 + 0.9, zc + 0.44, x1 - 0.4, zc + 1.0, FLOOR, FLOOR + 0.03, "#8a6238", PAINT)                       # the operator's duckboard
    for k in range(17):
        w.box(kit, x0 + 0.92 + k * 0.121, zc + 0.44, x0 + 1.0 + k * 0.121, zc + 1.0, FLOOR + 0.03, FLOOR + 0.05, WOOD_C, PAINT)
    w.box(kit, -35.24, 3.2, -34.84, 3.6, FLOOR, 0.42, "#6b7075", METAL)                                               # the swarf bin, full of curls
    for k in range(9):
        t = k * 2.4
        x, z = -35.04 + 0.1 * math.cos(t), 3.4 + 0.1 * math.sin(t)
        w.ring(kit, x, 0.42 + 0.02 * (k % 3), z, 0.055, 0.035, 0.02, ("#c9ccd0", "#b8a86a", "#8fa3c4")[k % 3], METAL, segs=8)

    # ================================================================================= the test rig: a granite table, two dials that look at the operator
    x0, z0, x1, z1 = RIG
    w.box(kit, x0 + 0.06, z0 + 0.06, x1 - 0.06, z1 - 0.06, FLOOR, 0.72, BLUE, PAINT, jitter=0.01, bevel=0.015)
    w.box(kit, x0, z0, x1, z1, 0.72, 0.84, "#3a3f41", PAINT, jitter=0.02, bevel=0.01)
    for k in range(2):
        a = x0 + 0.14 + k * 0.68
        w.box(kit, a, z1 - 0.06, a + 0.6, z1 - 0.045, 0.14, 0.64, "#2b4a5e", PAINT, jitter=0.0)
        w.box(kit, a + 0.22, z1 - 0.045, a + 0.38, z1 - 0.02, 0.55, 0.58, STEEL, METAL)
    xm = x0 + 0.55
    w.box(kit, xm - 0.22, z0 + 0.08, xm + 0.22, z0 + 0.24, 0.84, 1.95, "#cfd4cf", PAINT, bevel=0.012)               # the column with the head's slide
    w.box(kit, xm - 0.05, z0 + 0.24, xm + 0.05, z0 + 0.27, 0.95, 1.9, STEEL, METAL)
    w.cyl(kit, xm, 2.45, 0.84, 0.15, 0.05, STEEL, METAL, segs=20)                                                     # the anvil
    w.box(kit, x0 + 0.02, z0 + 0.06, x1 - 0.06, z0 + 0.14, 1.5, 2.05, "#cfd4cf", PAINT, bevel=0.01)                  # the panel with the dials
    dial(kit, x1 - 0.62, 1.78, z0 + 0.2, 0.2)
    dial(kit, x1 - 0.22, 1.78, z0 + 0.2, 0.13)
    w.box(kit, x1 - 0.44, 2.2, x1 - 0.06, 2.66, 0.84, 0.88, "#4d8078", PAINT)                                         # the stamp's pad, the tags in their box
    w.box(kit, x1 - 0.38, 2.26, x1 - 0.12, 2.44, 0.88, 0.95, CREAM, PAINT)
    w.box(kit, x1 - 0.36, 2.5, x1 - 0.14, 2.6, 0.88, 0.9, "#7d2a22", PAINT, jitter=0.0)

    # ================================================================================= the calibration bench in the corner
    x0, z0, x1, z1 = CAL
    w.box(kit, x0, z0, x1, z1, 0.8, 0.86, WOOD_C, PAINT, jitter=0.02)
    for z in (z0 + 0.06, z1 - 0.06):
        for x in (x0 + 0.06, x1 - 0.06):
            w.box(kit, x - 0.04, z - 0.04, x + 0.04, z + 0.04, FLOOR, 0.8, GREEN_D, METAL)
    w.box(kit, x0 + 0.04, z0 + 0.1, x1 - 0.04, z0 + 0.75, 0.3, 0.76, "#7d8f88", PAINT, jitter=0.01)
    for k in range(3):
        w.box(kit, x1 - 0.045, z0 + 0.13, x1 - 0.03, z0 + 0.72, 0.33 + k * 0.145, 0.45 + k * 0.145, "#8fa09a", PAINT, jitter=0.02)
        w.box(kit, x1 - 0.03, z0 + 0.37, x1 - 0.012, z0 + 0.49, 0.38 + k * 0.145, 0.4 + k * 0.145, STEEL, METAL)
    w.box(kit, x0 + 0.1, z0 + 0.12, x0 + 0.3, z0 + 0.4, 0.86, 0.9, GREEN_D, METAL)                                   # a height gauge on its foot
    w.box(kit, x0 + 0.17, z0 + 0.24, x0 + 0.2, z0 + 0.28, 0.9, 1.5, STEEL, METAL)
    w.box(kit, x0 + 0.16, z0 + 0.22, x0 + 0.34, z0 + 0.3, 1.15, 1.23, DARK, METAL)
    w.box(kit, x0 + 0.02, z0 + 0.95, x0 + 0.05, z1 - 0.1, 1.05, 1.75, CREAM, PAINT, jitter=0.0)                       # the calibration chart
    for k in range(6):
        w.box(kit, x0 + 0.05, z0 + 1.02, x0 + 0.054, z1 - 0.17 - (k % 3) * 0.1, 1.15 + k * 0.09, 1.165 + k * 0.09, DARK if k else RED, PAINT, jitter=0.0)
    w.cyl(kit, x0 + 0.5, z0 + 1.45, FLOOR + 0.52, 0.16, 0.04, "#7d5530", PAINT, segs=12)

    # ================================================================================= the grade trays under the south windows
    x0, z0, x1, z1 = TRAYS
    span = (x1 - x0) / 3
    for k, col in enumerate(("#5f7a3a", "#d3a52e", "#b9552f")):
        a, b = x0 + k * span + 0.04, x0 + (k + 1) * span - 0.04
        for x in (a + 0.04, b - 0.04):
            for z in (z0 + 0.04, z1 - 0.04):
                w.box(kit, x - 0.03, z - 0.03, x + 0.03, z + 0.03, FLOOR, 0.6, DARK, METAL)
        w.box(kit, a, z0, b, z1, 0.6, 0.63, col, METAL, jitter=0.01)
        for q0, r0, q1, r1 in ((a, z0, b, z0 + 0.025), (a, z1 - 0.025, b, z1), (a, z0, a + 0.025, z1), (b - 0.025, z0, b, z1)):
            w.box(kit, q0, r0, q1, r1, 0.63, 0.76, col, METAL, jitter=0.01)
        anchor(("tag_a", "tag_b", "tag_r")[k], w.B((a + b) / 2, 1.35, (z0 + z1) / 2), r)
        anchor(("lab_a", "lab_b", "lab_r")[k], w.B((a + b) / 2, 0.69, z0 - 0.006), r)

    # ================================================================================= the beam rack on the north wall outside
    x0, z0, x1, z1 = RACK
    for x in (x0 + 0.2, (x0 + x1) / 2, x1 - 0.2):
        w.box(kit, x - 0.06, z1 - 0.12, x + 0.06, z1, 0.0, 1.5, "#c46a28", METAL, jitter=0.01)
        w.box(kit, x - 0.06, z0, x + 0.06, z1, 0.0, 0.1, "#c46a28", METAL, jitter=0.01)
        for y in (0.36, 0.86):
            w.box(kit, x - 0.04, z0 + 0.03, x + 0.04, z1 - 0.05, y - 0.07, y, "#c46a28", METAL, jitter=0.01)
            w.box(kit, x - 0.04, z0 + 0.03, x + 0.04, z0 + 0.07, y, y + 0.09, "#c46a28", METAL, jitter=0.01)
    w.box(kit, x0 + 0.1, z1 - 0.08, x1 - 0.1, z1 - 0.03, 1.36, 1.46, "#c46a28", METAL)
    anchor("tag_beam", w.B((x0 + x1) / 2, 1.8, z0 + 0.2), r)
    # the hatch the beams go in by, one at a time, straight onto the lathe: a steel frame round a dark mouth hung with rubber strips
    hx0, hx1, hy0, hy1 = -35.3, -31.5, 0.5, 1.12
    for z, d in ((Z0, -1), (ZI0 + 0.012, 1)):
        w.box(kit, hx0, min(z, z + d * 0.012), hx1, max(z, z + d * 0.012), hy0, hy1, "#17191a", PAINT, jitter=0.0)
        for a, b, c0, c1 in ((hx0 - 0.07, hx1 + 0.07, hy1, hy1 + 0.07), (hx0 - 0.07, hx1 + 0.07, hy0 - 0.07, hy0), (hx0 - 0.07, hx0, hy0, hy1), (hx1, hx1 + 0.07, hy0, hy1)):
            w.box(kit, a, min(z, z + d * 0.04), b, max(z, z + d * 0.04), c0, c1, "#c46a28", METAL, jitter=0.01)
        for k in range(12):
            a = hx0 + 0.02 + k * (hx1 - hx0) / 12
            w.box(kit, a, min(z + d * 0.012, z + d * 0.02), a + 0.27, max(z + d * 0.012, z + d * 0.02), hy0 + 0.1 + 0.03 * (k % 2), hy1, "#2a2d2f" if k % 2 else "#34383a", PAINT, jitter=0.02)

    # ================================================================================= the rest of the room: a sink, a hat stand for white coats, a clock, the fire point
    w.box(kit, -29.35, 1.12, -28.85, 1.6, 0.72, 0.9, "#f2f3ef", PAINT, bevel=0.02)                                    # a white sink in the corner by the rig
    w.box(kit, -29.29, 1.2, -28.91, 1.54, 0.895, 0.905, "#b7bdbb", PAINT, jitter=0.0)
    w.tube(kit, [(-29.1, 0.95, 1.13), (-29.1, 1.2, 1.15), (-29.1, 1.22, 1.32), (-29.1, 1.12, 1.35)], 0.014, STEEL, METAL, segs=6)
    w.cyl(kit, -29.1, 1.36, FLOOR, 0.03, 0.7, STEEL, METAL, segs=8)
    for k in range(3):                                                                                                 # white coats on pegs by the door
        z = 3.2 + k * 0.42
        w.box(kit, XI1 - 0.05, z - 0.03, XI1 - 0.012, z + 0.03, 1.72, 1.78, BRASS, METAL)
        w.box(kit, XI1 - 0.13, z - 0.17, XI1 - 0.03, z + 0.17, 0.85, 1.72, "#f0f0ea", PAINT, jitter=0.02, bevel=0.03)
        w.box(kit, XI1 - 0.14, z - 0.012, XI1 - 0.128, z + 0.012, 0.9, 1.6, "#c5c8c2", PAINT, jitter=0.0)
    w.box(kit, XI1 - 0.03, 2.95, XI1 - 0.012, 4.35, 1.7, 1.8, WOOD_C, PAINT)
    w.zcyl(kit, -33.15, 2.35, ZI0 + 0.012, ZI0 + 0.06, 0.2, DARK, METAL, segs=20)                                      # the lab clock between the windows
    w.zcyl(kit, -33.15, 2.35, ZI0 + 0.06, ZI0 + 0.064, 0.175, "#f3f1e6", PAINT, segs=20)
    w.box(kit, -33.158, ZI0 + 0.064, -33.142, ZI0 + 0.068, 2.35, 2.48, DARK, PAINT, jitter=0.0)
    w.box(kit, -33.15, ZI0 + 0.064, -33.05, ZI0 + 0.068, 2.342, 2.358, DARK, PAINT, jitter=0.0)
    w.cyl(kit, -28.98, 7.6, 0.3, 0.075, 0.46, RED, METAL, segs=12)
    w.cyl(kit, -28.98, 7.6, 0.76, 0.03, 0.07, DARK, METAL, segs=8)
    w.box(kit, -30.05, 7.35, -29.35, 7.82, FLOOR, 1.3, "#7d8f88", PAINT, jitter=0.01)                                 # filing cabinets: every part's certificate
    for k in range(3):
        w.box(kit, -30.03, 7.335, -29.37, 7.35, 0.1 + k * 0.4, 0.46 + k * 0.4, "#8fa09a", PAINT, jitter=0.02)
        w.box(kit, -29.78, 7.31, -29.62, 7.335, 0.36 + k * 0.4, 0.39 + k * 0.4, STEEL, METAL)

    # ================================================================================= the visitors' gallery (a yard purchase), its painted place before that
    x0, z0, x1, z1 = GALLERY
    mark = HDPart("lb_mark", seed=6130)
    for a, b, c, d in ((x0, z0, x1, z0 + 0.06), (x0, z1 - 0.06, x1, z1), (x0, z0, x0 + 0.06, z1), (x1 - 0.06, z0, x1, z1)):
        w.box(mark, a, b, c, d, FLOOR, FLOOR + 0.004, "#d3a52e", PAINT, jitter=0.0)
    gal = HDPart("x_gallery", seed=6131)
    w.box(gal, x0, z0, x1, z1, 0.3, 0.36, WOOD_C, PAINT, jitter=0.02)
    for z in np.arange(z0 + 0.12, z1, 0.24):
        w.box(gal, x0, z - 0.004, x1, z + 0.004, 0.36, 0.363, "#7d5530", PAINT, jitter=0.0)
    w.box(gal, x1 - 0.05, z0, x1, z1, FLOOR, 0.3, "#5a3d28", PAINT)
    w.box(gal, x0, z0, x1, z0 + 0.05, FLOOR, 0.3, "#5a3d28", PAINT)
    w.box(gal, x0 + 0.35, z0 - 0.3, x1 - 0.15, z0, FLOOR, 0.17, "#7d5530", PAINT)                                     # one step up at the north end
    for z in np.linspace(z0 + 0.06, z1 - 0.06, 5):                                                                     # a brass rail with glass under it
        w.cyl(gal, x1 - 0.05, z, 0.36, 0.022, 0.95, BRASS, METAL, segs=10)
        w.cyl(gal, x1 - 0.05, z, 1.31, 0.035, 0.03, BRASS, METAL, segs=10)
    w.zcyl(gal, x1 - 0.05, 1.3, z0 + 0.04, z1 - 0.04, 0.026, BRASS, METAL, segs=10)
    for a, b in zip(np.linspace(z0 + 0.06, z1 - 0.06, 5)[:-1], np.linspace(z0 + 0.06, z1 - 0.06, 5)[1:]):
        w.box(gal, x1 - 0.056, a + 0.06, x1 - 0.044, b - 0.06, 0.5, 1.2, "#bcd0d2", PAINT, jitter=0.0)
    for k in range(4):                                                                                                 # four chairs in green leathercloth
        z = 4.95 + k * 0.75
        w.box(gal, x0 + 0.22, z - 0.21, x0 + 0.64, z + 0.21, 0.76, 0.83, "#2f5a48", PAINT, bevel=0.02)
        w.box(gal, x0 + 0.17, z - 0.2, x0 + 0.23, z + 0.2, 0.95, 1.32, "#2f5a48", PAINT, bevel=0.02)
        for a in (x0 + 0.24, x0 + 0.62):
            for b in (z - 0.18, z + 0.18):
                w.box(gal, a - 0.014, b - 0.014, a + 0.014, b + 0.014, 0.36, 0.76, STEEL, METAL)
        for b in (z - 0.18, z + 0.18):
            w.box(gal, x0 + 0.19, b - 0.014, x0 + 0.22, b + 0.014, 0.76, 1.0, STEEL, METAL)
    for k, (a, b) in enumerate(((4.7, 5.5), (5.75, 6.55), (6.8, 7.6))):                                               # framed photographs of the works on the wall behind
        w.box(gal, XI0 + 0.012, a, XI0 + 0.04, b, 1.7, 2.3, "#3a2a1c", PAINT)
        w.box(gal, XI0 + 0.04, a + 0.05, XI0 + 0.044, b - 0.05, 1.75, 2.25, ("#b9b39e", "#a59f8c", "#c2bca8")[k], PAINT, jitter=0.0)
        w.box(gal, XI0 + 0.044, a + 0.12, XI0 + 0.047, b - 0.2 - 0.08 * k, 1.8, 1.98, "#5d584c", PAINT, jitter=0.0)
        w.box(gal, XI0 + 0.044, a + 0.2 + 0.08 * k, XI0 + 0.047, a + 0.27 + 0.08 * k, 1.98, 2.15, "#5d584c", PAINT, jitter=0.0)
    anchor("seat_whitlow", w.B(x0 + 0.75, 0.36, 6.1), r)

    # ================================================================================= upgrades: what each step adds
    ups = {n: HDPart(n, seed=6140 + i) for i, n in enumerate(("p1_coolant", "p2_readout", "p3_guard", "k1_blocks", "k2_plate", "k3_rings", "t1_arm", "t2_stand", "t3_head", "g1_bars"))}
    zc = AXIS_Z
    p = ups["p1_coolant"]                                                                                              # a coolant pump and its bent pipe over the cut
    w.box(p, -32.75, zc - 0.66, -32.35, zc - 0.38, FLOOR, 0.5, BLUE, PAINT, jitter=0.01)
    w.cyl(p, -32.55, zc - 0.52, 0.5, 0.09, 0.26, "#c46a28", METAL, segs=12)
    w.tube(p, [(-32.55, 0.7, zc - 0.44), (-32.55, 1.72, zc - 0.4), (-33.1, 1.78, zc - 0.3), (-33.7, 1.6, zc - 0.1), (-33.95, 1.34, zc - 0.02)], 0.016, BRASS, METAL, segs=6)
    p = ups["p2_readout"]                                                                                              # two dial readouts on the splash back
    for x in (-33.05, -32.72):
        dial(p, x, 1.42, zc - 0.27, 0.12)
        w.box(p, x - 0.03, zc - 0.34, x + 0.03, zc - 0.31, 1.2, 1.5, DARK, METAL)
    p = ups["p3_guard"]                                                                                                # a hinged glass chip guard over the chuck
    w.box(p, -34.72, zc + 0.02, -34.14, zc + 0.3, 1.44, 1.46, BRASS, METAL)
    w.box(p, -34.72, zc + 0.3, -34.14, zc + 0.315, 1.16, 1.46, "#c7d8d8", PAINT, jitter=0.0)
    for x in (-34.72, -34.14):
        w.box(p, x - 0.012, zc + 0.02, x + 0.012, zc + 0.32, 1.16, 1.46, BRASS, METAL)
    x0, z0, x1, z1 = CAL
    p = ups["k1_blocks"]                                                                                               # gauge blocks in their mahogany case
    w.box(p, x0 + 0.38, z0 + 0.12, x0 + 0.66, z0 + 0.5, 0.86, 0.91, "#5a2f1e", PAINT)
    w.box(p, x0 + 0.35, z0 + 0.12, x0 + 0.38, z0 + 0.5, 0.86, 1.14, "#5a2f1e", PAINT)
    for k in range(8):
        w.box(p, x0 + 0.42, z0 + 0.15 + k * 0.042, x0 + 0.5 + 0.015 * (k % 4), z0 + 0.175 + k * 0.042, 0.91, 0.94, "#d5dadc", METAL, jitter=0.0)
    p = ups["k2_plate"]                                                                                                # a granite surface plate with its dial stand
    w.box(p, x0 + 0.1, z0 + 0.72, x0 + 0.68, z0 + 1.3, 0.86, 0.98, "#3a3f41", PAINT, jitter=0.02, bevel=0.008)
    w.cyl(p, x0 + 0.28, z0 + 0.9, 0.98, 0.07, 0.04, DARK, METAL, segs=14)
    w.cyl(p, x0 + 0.28, z0 + 0.9, 1.02, 0.013, 0.36, STEEL, METAL, segs=8)
    w.beam(p, (x0 + 0.28, 1.3, z0 + 0.9), (x0 + 0.46, 1.22, z0 + 1.06), 0.02, STEEL)
    dial(p, x0 + 0.47, 1.2, z0 + 1.1, 0.055)
    p = ups["k3_rings"]                                                                                                # the master ring set on a stepped stand
    w.box(p, x0 + 0.12, z0 + 1.42, x0 + 0.62, z0 + 1.74, 0.86, 0.9, "#5a2f1e", PAINT)
    for k in range(4):
        w.ring(p, x0 + 0.2 + k * 0.12, 0.93, z0 + 1.58, 0.05 + 0.008 * k, 0.028 + 0.006 * k, 0.05, BRASS if k % 2 else "#d5dadc", METAL, segs=14)
    x0, z0, x1, z1 = RIG
    p = ups["t1_arm"]                                                                                                  # a loading arm on a post
    w.cyl(p, x0 + 0.1, 2.55, 0.84, 0.035, 0.75, "#c46a28", METAL, segs=12)
    w.beam(p, (x0 + 0.1, 1.55, 2.55), (x0 + 0.48, 1.42, 2.58), 0.045, "#c46a28")
    w.cyl(p, x0 + 0.48, 2.58, 1.26, 0.03, 0.16, STEEL, METAL, segs=8)
    p = ups["t2_stand"]                                                                                                # a second dial stand by the anvil
    w.cyl(p, x0 + 0.92, 2.36, 0.84, 0.07, 0.035, DARK, METAL, segs=14)
    w.cyl(p, x0 + 0.92, 2.36, 0.87, 0.013, 0.42, STEEL, METAL, segs=8)
    w.beam(p, (x0 + 0.92, 1.18, 2.36), (x0 + 0.76, 1.08, 2.44), 0.02, STEEL)
    dial(p, x0 + 0.92, 1.32, 2.42, 0.075)
    p = ups["t3_head"]                                                                                                 # a motor on the column that drives the head
    w.box(p, x0 + 0.37, z0 + 0.06, x0 + 0.73, z0 + 0.36, 1.95, 2.12, GREEN_D, PAINT)
    w.cyl(p, x0 + 0.55, z0 + 0.2, 2.12, 0.1, 0.26, BLUE, METAL, segs=14)
    p = ups["g1_bars"]                                                                                                 # Grade A steel: chalk-marked ends and a stamped plate on the rack
    x0, z0, x1, z1 = RACK
    w.box(p, (x0 + x1) / 2 - 0.34, z0 + 0.0, (x0 + x1) / 2 + 0.34, z0 + 0.02, 0.42, 0.72, "#5f7a3a", PAINT, jitter=0.0)
    for k in range(3):
        w.box(p, x0 + 0.05 + k * 0.02, z0 + 0.12 + k * 0.16, x0 + 0.09, z0 + 0.22 + k * 0.16, 0.86, 0.96, "#f0f0ea", PAINT, jitter=0.0)

    for part in (shell, south, roof, kit, mark, gal, *ups.values()):
        part.to_object(mats, parent=r)

    # ================================================================================= what moves
    ch = HDPart("lb_chuck_m", seed=6160)
    w.xcyl(ch, CHUCK_X - 0.1, CHUCK_X + 0.06, AXIS_Y, zc, 0.19, "#7f868b", METAL, segs=24)
    w.xcyl(ch, CHUCK_X + 0.06, CHUCK_X + 0.075, AXIS_Y, zc, 0.17, "#9aa0a4", METAL, segs=24)
    for k in range(3):
        t = k * 2 * math.pi / 3
        y, z = AXIS_Y + math.sin(t) * 0.12, zc + math.cos(t) * 0.12
        w.box(ch, CHUCK_X + 0.07, z - 0.03, CHUCK_X + 0.16, z + 0.03, y - 0.03, y + 0.03, DARK, METAL)
    pt = HDPart("lb_part_m", seed=6161)
    w.xcyl(pt, CHUCK_X + 0.08, CHUCK_X + 0.5, AXIS_Y, zc, 0.075, "#b4babd", METAL, segs=20)
    w.xcyl(pt, CHUCK_X + 0.5, CHUCK_X + 0.62, AXIS_Y, zc, 0.115, "#c3c8ca", METAL, segs=20)
    w.xcyl(pt, CHUCK_X + 0.62, CHUCK_X + 1.0, AXIS_Y, zc, 0.055, "#d5dadc", METAL, segs=20)
    e_ch = anchor("lb_chuck", w.B(CHUCK_X, AXIS_Y, zc), r)
    w.under(ch, mats, e_ch, (CHUCK_X, AXIS_Y, zc))
    e_pt = anchor("lb_part", w.rel((CHUCK_X, AXIS_Y, zc), (CHUCK_X, AXIS_Y, zc)), e_ch)
    w.under(pt, mats, e_pt, (CHUCK_X, AXIS_Y, zc))
    sl, sx = HDPart("lb_slide_m", seed=6162), -33.45
    w.box(sl, sx - 0.24, zc - 0.22, sx + 0.24, zc + 0.24, 0.91, 0.98, GREEN_D, PAINT)                                 # the carriage: saddle, apron, cross slide, tool post, hand wheels
    w.box(sl, sx - 0.22, zc + 0.2, sx + 0.22, zc + 0.31, 0.62, 0.98, GREEN, PAINT, bevel=0.012)
    w.box(sl, sx - 0.08, zc + 0.02, sx + 0.08, zc + 0.4, 0.98, 1.03, STEEL, METAL)
    w.box(sl, sx - 0.07, zc + 0.1, sx + 0.07, zc + 0.24, 1.03, 1.15, DARK, METAL)
    w.box(sl, sx - 0.02, zc + 0.05, sx + 0.02, zc + 0.24, 1.1, 1.13, "#d5dadc", METAL)
    w.zcyl(sl, sx - 0.1, 0.8, zc + 0.31, zc + 0.35, 0.09, STEEL, METAL, segs=16)
    w.zcyl(sl, sx - 0.04, 0.84, zc + 0.35, zc + 0.41, 0.014, DARK, METAL, segs=6)
    w.zcyl(sl, sx, 1.0, zc + 0.4, zc + 0.43, 0.05, STEEL, METAL, segs=12)
    e_sl = anchor("lb_slide", w.B(sx, 0.95, zc), r)
    w.under(sl, mats, e_sl, (sx, 0.95, zc))
    x0, z0, x1, z1 = RIG
    xm = x0 + 0.55
    rm = HDPart("lb_ram_m", seed=6163)
    w.box(rm, xm - 0.14, z0 + 0.26, xm + 0.14, 2.5, 1.5, 1.68, BLUE, PAINT, bevel=0.012)
    w.cyl(rm, xm, 2.45, 1.3, 0.045, 0.2, STEEL, METAL, segs=12)
    w.cyl(rm, xm, 2.45, 1.26, 0.014, 0.05, "#d5dadc", METAL, segs=8)
    e_rm = anchor("lb_ram", w.B(xm, 1.5, 2.45), r)
    w.under(rm, mats, e_rm, (xm, 1.5, 2.45))
    jb = HDPart("lb_job", seed=6164)
    w.cyl(jb, xm, 2.45, 0.89, 0.09, 0.05, "#c3c8ca", METAL, segs=18)
    w.cyl(jb, xm, 2.45, 0.94, 0.055, 0.2, "#d5dadc", METAL, segs=18)
    jb.to_object(mats, parent=r)
    for i, (x, rr) in enumerate(((x1 - 0.62, 0.2), (x1 - 0.22, 0.13))):
        q = HDPart(f"lb_n{i + 1}_m", seed=6165 + i)
        w.box(q, x - 0.008, z0 + 0.21, x + 0.008, z0 + 0.216, 1.78 - rr * 0.2, 1.78 + rr * 0.72, RED if i else DARK, PAINT, jitter=0.0)
        w.zcyl(q, x, 1.78, z0 + 0.21, z0 + 0.222, rr * 0.1, DARK, METAL, segs=8)
        e = anchor(f"lb_n{i + 1}", w.B(x, 1.78, z0 + 0.21), r)
        w.under(q, mats, e, (x, 1.78, z0 + 0.21))
    st = HDPart("lb_stamp_m", seed=6167)
    xs = x1 - 0.25
    w.cyl(st, xs, 2.35, 1.0, 0.045, 0.05, DARK, METAL, segs=12)
    w.cyl(st, xs, 2.35, 1.05, 0.016, 0.1, STEEL, METAL, segs=8)
    w.cyl(st, xs, 2.35, 1.15, 0.035, 0.05, "#7d2a22", PAINT, segs=12)
    e = anchor("lb_stamp", w.B(xs, 1.0, 2.35), r)
    w.under(st, mats, e, (xs, 1.0, 2.35))
    for nme, x, y, z in (("lb_lampL", LATHE[0] + 0.4, 1.46, zc - 0.2), ("lb_lampR", RIG[0] + 0.12, 2.05, RIG[1] + 0.1)):
        q = HDPart(nme, seed=6170)
        w.cyl(q, x, z, y, 0.045, 0.1, "lamp", LAMP, segs=12)
        q.to_object(mats, parent=r)
    anchor("swarf_spot", w.B(CHUCK_X + 0.55, AXIS_Y, zc + 0.08), r)

    meta = {
        "kind": "building", "budget_kib": 390,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.02, "grain": 0.35,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    meta["renders"] = shots("lab_hd", mats, meta, [("", ()), ("_inside", ("lb_roof", "lb_south"))], BRICK_C)
    return r, meta
