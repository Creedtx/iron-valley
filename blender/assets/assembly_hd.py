"""The assembly shed, HD (Level 9, build 0.59; plans/level9_shed.png, approved 22 Dec 2026).

On the old dairy plot: a light steel portal shed of 1975, buff blockwork to 1.2 m, pale green corrugated sheet above, a
duo-pitch roof with rooflights. Footprint x 26.8..37.4, z -2.3..6.3 (plans/act3_layout.json "9"). The game places the origin at world
(32.1, 2.0) and every coordinate below is in world metres (ivlib/world.py).

Inside, as drawn: the labelled pipe rack and tool rack either side of the trolleys' aisle, the assembly bench across the
east end with its operator behind it, three roller conveyors (racks to bench, bench to the valve pallet by the goods
door) and the pallet. The goods door is in the west wall, the crew's side door in the south wall.

Nodes the game drives: as_south (the south wall) and as_roof fade as the owner comes in; as_cv1, as_cv2, as_cv3 (the
three conveyors, shown once laid; as_base1..3 their anchor plates on the floor before that); as_nut (an empty: the nut
runner comes down) with as_chuck under it (an empty: it spins); as_table (an empty: the jig turntable); as_work (the
valve on the jig); as_lamp (the status lamp); s1_/s2_/s3_ (assembly speed: the air balancer, the second nut runner, the
powered jig), c1_/c2_/c3_ (conveyor speed: the drive, its guard and the stop gates), r1_/r2_/r3_ (intermediate racks: a
taller top bay each step), x_shutters (the storm shutters, on the south wall). Anchors: sign_spot, tag_pipe, tag_tool, tag_valve (the count tags), spark_spot.
"""
import math

import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, CORR, World, flag_materials, flags, shots

OX, OZ = 32.1, 2.0
w = World(OX, OZ)
X0, X1, Z0, Z1 = 26.8, 37.4, -2.3, 6.3
T = 0.2
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
DADO, EAVE, RIDGE = 1.2, 3.9, 4.9
FLOOR = 0.02
GOODS = (-1.2, 1.4, 2.9)                         # the goods door in the west wall: z0, z1, height
SIDE = (35.0, 36.2, 2.2)                         # the side door in the south wall: x0, x1, height
PIPE = (28.4, -2.0, 30.6, -1.2)
TOOL = (28.4, 1.2, 30.6, 2.0)
BENCH = (33.7, -2.0, 34.9, 2.1)
CV1 = (30.7, -1.85, 33.6, -1.35)
CV2 = (30.7, 1.35, 33.6, 1.85)
CV3A = (34.05, 2.2, 34.55, 4.25)
CV3B = (29.7, 3.75, 34.05, 4.25)
PALLET = (28.4, 3.5, 29.6, 4.5)
RUN_Y = 0.8                                      # the conveyors' roller tops and the bench top
JIG = (34.3, 0.0)

BLOCK, CLAD, CLAD_IN, ROOF_C, LIGHT = "#b7a37c", "#8fa08a", "#c4c8bb", "#6f7672", "#d9dccf"
FRAME, CONC, FLOOR_C, LINE = "#3f6a5a", "#9a958a", "#8b8d86", "#e0b020"
BLUE, ORANGE, STEEL, DARK = "#34586f", "#c46a28", "#8a8f94", "#2b2e30"
CREAM, RED, WOOD_C = "#ddd5c0", "#b3261e", "#a8794a"


def rollers(p, x0, z0, x1, z1, along, motor=False):
    """a gravity roller conveyor: two channel sides, steel rollers across, splayed legs"""
    top = RUN_Y - 0.03
    if along == "x":
        for z in (z0 + 0.03, z1 - 0.03):
            w.box(p, x0, z - 0.025, x1, z + 0.025, top - 0.09, top + 0.05, BLUE, METAL, jitter=0.01)
        for x in np.arange(x0 + 0.09, x1 - 0.03, 0.145):
            w.zcyl(p, x, top - 0.005, z0 + 0.05, z1 - 0.05, 0.035, STEEL, METAL, segs=8)
        n = max(2, round((x1 - x0) / 1.3) + 1)
        for k in range(n):
            x = x0 + 0.12 + (x1 - x0 - 0.24) * k / (n - 1)
            for z in (z0 + 0.03, z1 - 0.03):
                w.box(p, x - 0.025, z - 0.025, x + 0.025, z + 0.025, FLOOR, top - 0.05, BLUE, METAL)
                w.box(p, x - 0.06, z - 0.05, x + 0.06, z + 0.05, FLOOR, FLOOR + 0.015, STEEL, METAL)
            w.box(p, x - 0.015, z0 + 0.03, x + 0.015, z1 - 0.03, 0.22, 0.26, BLUE, METAL)
    else:
        for x in (x0 + 0.03, x1 - 0.03):
            w.box(p, x - 0.025, z0, x + 0.025, z1, top - 0.09, top + 0.05, BLUE, METAL, jitter=0.01)
        for z in np.arange(z0 + 0.09, z1 - 0.03, 0.145):
            w.xcyl(p, x0 + 0.05, x1 - 0.05, top - 0.005, z, 0.035, STEEL, METAL, segs=8)
        for z in (z0 + 0.15, z1 - 0.15):
            for x in (x0 + 0.03, x1 - 0.03):
                w.box(p, x - 0.025, z - 0.025, x + 0.025, z + 0.025, FLOOR, top - 0.05, BLUE, METAL)
                w.box(p, x - 0.05, z - 0.06, x + 0.05, z + 0.06, FLOOR, FLOOR + 0.015, STEEL, METAL)


def base(p, x0, z0, x1, z1):
    """the anchor marks a conveyor is laid on: a painted outline and its bolt plates"""
    for a, b, c, d in ((x0, z0, x1, z0 + 0.05), (x0, z1 - 0.05, x1, z1), (x0, z0, x0 + 0.05, z1), (x1 - 0.05, z0, x1, z1)):
        w.box(p, a, b, c, d, FLOOR, FLOOR + 0.004, LINE, PAINT, jitter=0.0)
    for x in (x0 + 0.12, x1 - 0.12):
        for z in (z0 + 0.12, z1 - 0.12):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, FLOOR, FLOOR + 0.012, STEEL, METAL)


def build(mats):
    mats = flag_materials(mats)
    r = root("assembly_hd")
    shell = HDPart("as_shell", seed=5911)
    south = HDPart("as_south", seed=5912)
    roof = HDPart("as_roof", seed=5913)
    kit = HDPart("as_kit", seed=5914)

    # ================================================================================= the slab, the floor and its paint
    w.box(shell, X0 - 0.1, Z0 - 0.1, X1 + 0.1, Z1 + 0.1, -0.12, FLOOR - 0.006, CONC, PAINT, jitter=0.02)
    w.box(shell, XI0, ZI0, XI1, ZI1, FLOOR - 0.006, FLOOR, FLOOR_C, PAINT, jitter=0.01)
    w.box(shell, X0 - 0.7, GOODS[0] - 0.15, X0 - 0.1, GOODS[1] + 0.15, -0.1, 0.012, CONC, PAINT, jitter=0.02)        # the apron at the goods door
    w.box(shell, SIDE[0] - 0.1, Z1 + 0.1, SIDE[1] + 0.1, Z1 + 0.6, -0.1, 0.012, CONC, PAINT, jitter=0.02)
    for z in (-1.0, 1.0):                                                                                              # the trolleys' aisle, yellow lines
        w.box(shell, XI0 + 0.05, z - 0.03, 33.0, z + 0.03, FLOOR, FLOOR + 0.004, LINE, PAINT, jitter=0.0)
    for z in np.arange(2.5, 6.0, 0.62):                                                                                # the way to the side door, dashes
        w.box(shell, 35.12, z, 35.18, z + 0.34, FLOOR, FLOOR + 0.004, "#e8e4d8", PAINT, jitter=0.0)
    for k in range(7):                                                                                                 # hazard stripes round the pallet's place
        x = PALLET[0] - 0.1 + k * 0.2
        w.box(shell, x, PALLET[1] - 0.14, x + 0.1, PALLET[1] - 0.06, FLOOR, FLOOR + 0.004, LINE if k % 2 else DARK, PAINT, jitter=0.0)

    # ================================================================================= the walls
    def wall(p, side, holes=()):
        if side in "ns":
            band = (Z0, ZI0) if side == "n" else (ZI1, Z1)
            out = (Z0, Z0 + 0.06) if side == "n" else (Z1 - 0.06, Z1)
            inn = (Z0 + 0.06, Z0 + 0.07) if side == "n" else (Z1 - 0.07, Z1 - 0.06)
            lo, hi = X0, X1
        else:
            band = (X0, XI0) if side == "w" else (XI1, X1)
            out = (X0, X0 + 0.06) if side == "w" else (X1 - 0.06, X1)
            inn = (X0 + 0.06, X0 + 0.07) if side == "w" else (X1 - 0.07, X1 - 0.06)
            lo, hi = Z0, Z1

        def seg(a0, a1, y0, y1, col, mat, b=band):
            if side in "ns":
                w.box(p, a0, b[0], a1, b[1], y0, y1, col, mat, jitter=0.02)
            else:
                w.box(p, b[0], a0, b[1], a1, y0, y1, col, mat, jitter=0.02)
        fl = (band[0] - 0.02, band[1] + 0.02)
        cur = lo
        for a0, a1, top in sorted(holes) + [(hi, hi, EAVE)]:
            if a0 - cur > 0.005:
                seg(cur, a0, 0.0, DADO, BLOCK, BRICK)
                seg(cur, a0, DADO, DADO + 0.04, CLAD, METAL, fl)
                seg(cur, a0, DADO + 0.04, EAVE, CLAD, CORR, out)
                seg(cur, a0, DADO + 0.04, EAVE - 0.04, CLAD_IN, PAINT, inn)
            if a1 > a0:
                seg(a0, a1, top, EAVE, CLAD, CORR, out)
                seg(a0, a1, top, EAVE - 0.04, CLAD_IN, PAINT, inn)
            cur = a1
        if side in "we":
            x = X0 if side == "w" else X1
            a = w.W(x, 0)[0] + (0.03 if side == "w" else -0.03)
            p.prism([(w.W(0, Z1)[1], EAVE), (w.W(0, Z0)[1], EAVE), (0.0, RIDGE)], 0.06, CLAD, CORR, plane="YZ", offset=a)
    wall(shell, "n")
    wall(shell, "e")
    wall(shell, "w", [GOODS])
    wall(south, "s", [SIDE])
    # the frame: green portal legs in the walls' line, the goods door's posts and lintel
    for x in (X0 + 0.32, OX, X1 - 0.32):
        for z, p in ((ZI0 - 0.02, shell), (ZI1 + 0.02, south)):
            w.box(p, x - 0.08, z - 0.09, x + 0.08, z + 0.09, FLOOR, EAVE, FRAME, METAL)
    for z in GOODS[:2]:
        w.box(shell, X0 - 0.03, z - 0.06, XI0 + 0.03, z + 0.06, FLOOR, GOODS[2], FRAME, METAL)
        for k in range(5):                                                                                             # black and yellow to waist height
            w.box(shell, X0 - 0.045, z - 0.062, X0 - 0.03, z + 0.062, FLOOR + k * 0.2, FLOOR + k * 0.2 + 0.1, LINE, PAINT, jitter=0.0)
    w.box(shell, X0 - 0.03, GOODS[0] - 0.06, XI0 + 0.03, GOODS[1] + 0.06, GOODS[2], GOODS[2] + 0.14, FRAME, METAL)
    w.box(shell, X0 - 0.3, GOODS[0] - 0.1, X0, GOODS[1] + 0.1, GOODS[2] + 0.16, GOODS[2] + 0.42, "#5a6a62", METAL)   # the roller shutter's box, the shutter up in it
    w.box(shell, X0 - 0.09, GOODS[0], X0 - 0.03, GOODS[1], GOODS[2] - 0.12, GOODS[2], STEEL, CORR)
    # storm shutters' housings on the north wall windows: a strip of windows high in the north and east walls
    for x0, x1 in ((28.0, 31.2), (32.8, 36.4)):
        w.box(shell, x0, ZI0 - 0.005, x1, ZI0 + 0.02, 1.75, 2.75, DARK, METAL)
        w.box(shell, x0 + 0.05, ZI0 + 0.02, x1 - 0.05, ZI0 + 0.025, 1.8, 2.7, "#9fb4b8", PAINT, jitter=0.0)
        for x in np.linspace(x0, x1, 5)[1:-1]:
            w.box(shell, x - 0.02, ZI0 + 0.02, x + 0.02, ZI0 + 0.04, 1.8, 2.7, DARK, METAL)
        w.box(shell, x0 - 0.05, Z0 - 0.05, x1 + 0.05, Z0 + 0.0, 1.7, 2.8, "#5a6a62", METAL)
    anchor("sign_spot", w.B(31.0, 3.15, Z1 + 0.05), r)

    # ================================================================================= the south wall's dressing (it fades with it)
    w.box(south, SIDE[0] - 0.05, ZI1 - 0.02, SIDE[0], Z1 + 0.02, FLOOR, SIDE[2], FRAME, METAL)
    w.box(south, SIDE[1], ZI1 - 0.02, SIDE[1] + 0.05, Z1 + 0.02, FLOOR, SIDE[2], FRAME, METAL)
    w.box(south, SIDE[0] - 0.05, ZI1 - 0.02, SIDE[1] + 0.05, Z1 + 0.02, SIDE[2], SIDE[2] + 0.1, FRAME, METAL)
    w.box(south, SIDE[1] + 0.02, Z1 + 0.02, SIDE[1] + 1.1, Z1 + 0.07, FLOOR + 0.02, SIDE[2] - 0.02, "#34586f", PAINT)   # its leaf, hooked back against the wall
    w.box(south, SIDE[1] + 0.2, Z1 + 0.07, SIDE[1] + 0.9, Z1 + 0.075, 1.35, 1.95, "#9fb4b8", PAINT, jitter=0.0)
    w.box(south, SIDE[0] - 0.2, Z1, SIDE[1] + 0.2, Z1 + 0.6, SIDE[2] + 0.2, SIDE[2] + 0.25, ROOF_C, METAL)              # a little canopy over it
    for x0, x1 in ((27.8, 30.6), (31.6, 34.4)):
        w.box(south, x0, Z1 - 0.01, x1, Z1 + 0.03, 1.55, 2.45, DARK, METAL)
        w.box(south, x0 + 0.05, Z1 + 0.03, x1 - 0.05, Z1 + 0.035, 1.6, 2.4, "#9fb4b8", PAINT, jitter=0.0)
        for x in np.linspace(x0, x1, 4)[1:-1]:
            w.box(south, x - 0.02, Z1 + 0.03, x + 0.02, Z1 + 0.05, 1.6, 2.4, DARK, METAL)
    w.cyl(south, 34.72, Z1 + 0.09, 0.62, 0.075, 0.46, RED, METAL, segs=10)                                          # the fire point by the side door
    w.box(south, 34.58, Z1, 34.86, Z1 + 0.02, 0.5, 1.25, RED, PAINT)

    # ================================================================================= the roof (it fades)
    ang = math.degrees(math.atan2(RIDGE - EAVE, (Z1 - Z0) / 2))
    half = (Z1 - Z0) / 2
    L = math.hypot(half + 0.3, (RIDGE - EAVE) * (1 + 0.3 / half))
    for s in (1, -1):
        yc = s * L / 2 * math.cos(math.radians(ang))
        zc = RIDGE - (RIDGE - EAVE) * (abs(yc) / half) + 0.03
        roof.box((0.0, yc, zc), (X1 - X0 + 0.5, L, 0.05), ROOF_C, CORR, rot=(-s * ang, 0, 0), jitter=0.02)
        for x in (-3.4, 0.0, 3.4):                                                                                     # translucent rooflights, one a bay
            roof.box((x, yc, zc + 0.02), (0.9, L * 0.72, 0.05), LIGHT, CORR, rot=(-s * ang, 0, 0), jitter=0.0)
        roof.box((0.0, s * (half + 0.33), EAVE - 0.08), (X1 - X0 + 0.5, 0.12, 0.1), DARK, METAL)
    roof.box((0.0, 0.0, RIDGE + 0.05), (X1 - X0 + 0.5, 0.3, 0.05), "#5b625e", METAL)
    for x in (-3.4, 3.4):                                                                                              # two spinning ridge vents
        roof.cyl((x, 0.0, RIDGE + 0.2), 0.2, 0.3, STEEL, METAL, segs=12)
        roof.dome((x, 0.0, RIDGE + 0.35), 0.24, STEEL, METAL, segs=(12, 3), scale=(1, 1, 0.5))
    for x in (0.0,):                                                                                                   # the mid portal
        for zs in (ZI0, ZI1):
            w.beam(roof, (OX + x, EAVE - 0.05, zs), (OX + x, RIDGE - 0.12, OZ), 0.16, FRAME)
    for z in (-0.2, 3.6):                                                                                              # strip lights hung from the roof
        w.box(roof, 28.6, z - 0.09, 35.6, z + 0.09, 3.32, 3.4, CREAM, PAINT)
        w.box(roof, 28.65, z - 0.05, 35.55, z + 0.05, 3.28, 3.32, "#f4f0dc", PAINT, jitter=0.0)
        for x in (29.0, 32.1, 35.2):
            w.box(roof, x - 0.01, z - 0.01, x + 0.01, z + 0.01, 3.4, 4.2, DARK, METAL)

    # ================================================================================= the racks: pipes north, tools south of the aisle
    x0, z0, x1, z1 = PIPE                                                                                              # a cantilever rack: pipes lie along x on arms
    for x in (x0 + 0.12, (x0 + x1) / 2, x1 - 0.12):
        w.box(kit, x - 0.05, z0, x + 0.05, z0 + 0.1, FLOOR, 1.5, ORANGE, METAL, jitter=0.01)
        w.box(kit, x - 0.05, z0, x + 0.05, z1, FLOOR, FLOOR + 0.09, ORANGE, METAL, jitter=0.01)
        for y in (0.34, 0.78, 1.22):
            w.box(kit, x - 0.03, z0 + 0.05, x + 0.03, z1 - 0.03, y - 0.05, y, ORANGE, METAL, jitter=0.01)
            w.box(kit, x - 0.03, z1 - 0.05, x + 0.03, z1 - 0.02, y, y + 0.07, ORANGE, METAL, jitter=0.01)
    w.box(kit, x0 + 0.05, z0 + 0.02, x1 - 0.05, z0 + 0.06, 1.36, 1.46, ORANGE, METAL)
    w.box(kit, x0 + 0.55, z1 - 0.02, x1 - 0.55, z1 + 0.01, FLOOR + 0.02, 0.24, "#1f3a4a", PAINT, jitter=0.0)          # the plate the PIPES label goes on
    anchor("tag_pipe", w.B((x0 + x1) / 2, 1.78, z0 + 0.1), r)
    anchor("lab_pipe", w.B((x0 + x1) / 2, 0.13, z1 + 0.015), r)
    x0, z0, x1, z1 = TOOL                                                                                              # sloping shelves: tool boxes slide to the aisle side (north)
    for x in (x0 + 0.03, x1 - 0.03):
        for z in (z0 + 0.03, z1 - 0.03):
            w.box(kit, x - 0.03, z - 0.03, x + 0.03, z + 0.03, FLOOR, 1.45, ORANGE, METAL, jitter=0.01)
    for y in (0.28, 0.7, 1.12):
        w.box(kit, x0, z0, x1, z1, y - 0.04, y, WOOD_C, PAINT, jitter=0.02)
        w.box(kit, x0, z0 - 0.0, x1, z0 + 0.03, y - 0.05, y + 0.05, ORANGE, METAL, jitter=0.01)
        w.box(kit, x0, z1 - 0.03, x1, z1, y - 0.05, y + 0.1, ORANGE, METAL, jitter=0.01)
    w.box(kit, x0 + 0.55, z1 - 0.0, x1 - 0.55, z1 + 0.02, FLOOR + 0.03, 0.22, "#1f3a4a", PAINT, jitter=0.0)
    anchor("tag_tool", w.B((x0 + x1) / 2, 1.78, (z0 + z1) / 2), r)
    anchor("lab_tool", w.B((x0 + x1) / 2, 0.125, z1 + 0.025), r)

    # ================================================================================= the pallet by the goods door
    x0, z0, x1, z1 = PALLET
    for z in np.linspace(z0 + 0.06, z1 - 0.06, 6):
        w.box(kit, x0, z - 0.06, x1, z + 0.06, 0.12, 0.145, WOOD_C, PAINT)
    for x in (x0 + 0.06, (x0 + x1) / 2, x1 - 0.06):
        w.box(kit, x - 0.05, z0, x + 0.05, z1, FLOOR, 0.12, "#8a6238", PAINT)
    anchor("tag_valve", w.B((x0 + x1) / 2, 1.5, z1 + 0.05), r)

    # ================================================================================= the bench: a steel-topped fitting bench across the east end
    x0, z0, x1, z1 = BENCH
    w.box(kit, x0, z0, x1, z1, RUN_Y - 0.07, RUN_Y - 0.01, "#6d4f33", PAINT, jitter=0.02)                           # timber under a steel plate
    w.box(kit, x0, z0, x1, z1, RUN_Y - 0.01, RUN_Y, "#7f868b", METAL, jitter=0.02)
    for z in (z0 + 0.08, (z0 + z1) / 2, z1 - 0.08):
        for x in (x0 + 0.07, x1 - 0.07):
            w.box(kit, x - 0.05, z - 0.05, x + 0.05, z + 0.05, FLOOR, RUN_Y - 0.07, BLUE, METAL)
        w.box(kit, x0 + 0.07, z - 0.03, x1 - 0.07, z + 0.03, 0.2, 0.27, BLUE, METAL)
    w.box(kit, x0 + 0.1, z0 + 0.1, x1 - 0.1, z1 - 0.1, 0.27, 0.3, "#4a5a62", METAL)                                 # the undershelf
    for k in range(4):                                                                                                 # drawers on the operator's side (east)
        zc = -1.55 + k * 0.42
        w.box(kit, x1 - 0.02, zc - 0.19, x1 + 0.015, zc + 0.19, 0.42, 0.7, "#3f6c94", PAINT, jitter=0.02)
        w.box(kit, x1 + 0.015, zc - 0.06, x1 + 0.035, zc + 0.06, 0.58, 0.61, STEEL, METAL)
    for k, col in enumerate(("#b3261e", "#e0b020", "#34586f", "#3f6a5a", "#b3261e")):                               # bins of nuts, glands, bonnets and hand wheels
        zc = -1.8 + k * 0.26
        w.box(kit, x0 + 0.1, zc - 0.11, x0 + 0.38, zc + 0.11, RUN_Y, RUN_Y + 0.13, col, PAINT, jitter=0.02)
        w.box(kit, x0 + 0.125, zc - 0.085, x0 + 0.355, zc + 0.085, RUN_Y + 0.1, RUN_Y + 0.135, ("#8a8f94", "#b8913a")[k % 2], METAL, jitter=0.12)
    # the vice, a hand press for the gland packing, the test plug
    w.box(kit, 34.62, 1.15, 34.86, 1.45, RUN_Y, RUN_Y + 0.17, "#4a5a62", METAL)
    w.box(kit, 34.62, 1.2, 34.86, 1.4, RUN_Y + 0.17, RUN_Y + 0.2, STEEL, METAL)
    w.xcyl(kit, 34.86, 35.02, RUN_Y + 0.09, 1.3, 0.02, STEEL, METAL, segs=8)
    w.zcyl(kit, 35.02, RUN_Y + 0.09, 1.16, 1.44, 0.012, STEEL, METAL, segs=6)
    w.box(kit, 33.85, 1.5, 34.15, 1.9, RUN_Y, RUN_Y + 0.05, "#3f6a5a", METAL)
    w.box(kit, 33.86, 1.62, 33.96, 1.78, RUN_Y + 0.05, RUN_Y + 0.5, "#3f6a5a", METAL)
    w.box(kit, 33.86, 1.6, 34.12, 1.8, RUN_Y + 0.42, RUN_Y + 0.52, "#3f6a5a", METAL)
    w.cyl(kit, 34.06, 1.7, RUN_Y + 0.18, 0.025, 0.26, STEEL, METAL, segs=8)
    w.beam(kit, (34.06, RUN_Y + 0.5, 1.8), (34.2, RUN_Y + 0.66, 1.98), 0.025, STEEL)
    # the gantry over the jig that carries the nut runner on its slide, the air line down to it
    jx, jz = JIG
    for z in (jz - 0.5, jz + 0.5):
        w.box(kit, x0 + 0.06, z - 0.04, x0 + 0.14, z + 0.04, RUN_Y, 2.02, FRAME, METAL)
        w.beam(kit, (x0 + 0.1, 1.72, z), (x0 + 0.42, 1.98, z), 0.045, FRAME)
    w.box(kit, x0 + 0.05, jz - 0.54, x0 + 0.15, jz + 0.54, 1.96, 2.06, FRAME, METAL)
    w.box(kit, x0 + 0.1, jz - 0.07, jx + 0.12, jz + 0.07, 1.98, 2.08, FRAME, METAL)
    w.box(kit, jx - 0.09, jz - 0.1, jx + 0.09, jz + 0.1, 1.86, 2.0, DARK, METAL)
    kit.hose(w.B(x0 + 0.1, 2.05, jz + 0.45), w.B(jx - 0.05, 1.95, jz + 0.1), 0.22, 0.016, RED, METAL, n=10, segs=6)
    for x in (jx - 0.055, jx + 0.055):                                                                                 # the runner's two guide rods
        w.cyl(kit, x, jz, 1.3, 0.01, 0.6, STEEL, METAL, segs=6)
    # the wrench board and a clean drawing over the back of the bench (west side, facing the operator)
    for z in (-1.35, 1.05):
        w.box(kit, x0 + 0.03, z - 0.5, x0 + 0.06, z + 0.5, 1.12, 1.78, "#5d6b3a" if z < 0 else CREAM, PAINT, jitter=0.01)
        for dz in (-0.46, 0.46):
            w.box(kit, x0 + 0.02, z + dz - 0.02, x0 + 0.06, z + dz + 0.02, RUN_Y, 1.8, FRAME, METAL)
    for k in range(7):
        zc = -1.72 + k * 0.125
        h = 0.18 + 0.035 * k
        w.box(kit, x0 + 0.06, zc - 0.012, x0 + 0.075, zc + 0.012, 1.68 - h, 1.68, STEEL, METAL)
        w.box(kit, x0 + 0.06, zc - 0.028, x0 + 0.075, zc + 0.028, 1.66, 1.71, STEEL, METAL)
        w.box(kit, x0 + 0.06, zc - 0.025, x0 + 0.075, zc + 0.025, 1.66 - h, 1.7 - h, STEEL, METAL)
    w.box(kit, x0 + 0.06, 0.68, x0 + 0.066, 1.42, 1.2, 1.7, "#dfe7ea", PAINT, jitter=0.0)                            # the valve's drawing: a few lines
    for a, b, c, d in ((0.8, 1.36, 1.3, 1.375), (0.95, 1.28, 0.965, 1.62), (1.14, 1.28, 1.155, 1.62), (0.88, 1.6, 1.22, 1.62), (1.04, 1.25, 1.055, 1.66)):
        w.box(kit, x0 + 0.066, a, x0 + 0.068, c, b, d, "#34586f", PAINT, jitter=0.0)
    # the operator's side: a duckboard to stand on, a stool pushed under, the paraffin wash in the corner
    w.box(kit, 35.12, -0.75, 35.82, 0.75, FLOOR, FLOOR + 0.03, "#8a6238", PAINT)
    for k in range(6):
        w.box(kit, 35.14 + k * 0.115, -0.74, 35.22 + k * 0.115, 0.74, FLOOR + 0.03, FLOOR + 0.05, WOOD_C, PAINT)
    w.cyl(kit, 35.2, -1.75, FLOOR + 0.5, 0.16, 0.04, "#7d5530", PAINT, segs=12)
    for a in range(4):
        t = a * math.pi / 2 + 0.6
        w.beam(kit, (35.2, 0.52, -1.75), (35.2 + 0.19 * math.cos(t), FLOOR, -1.75 + 0.19 * math.sin(t)), 0.025, STEEL)
    w.box(kit, 36.55, -1.95, 37.15, -1.35, 0.55, 0.8, "#6b7075", METAL)                                             # the parts washer
    for x in (36.6, 37.1):
        for z in (-1.9, -1.4):
            w.box(kit, x - 0.02, z - 0.02, x + 0.02, z + 0.02, FLOOR, 0.55, "#6b7075", METAL)
    w.box(kit, 36.6, -1.9, 37.1, -1.4, 0.78, 0.805, "#2f3a3a", PAINT, jitter=0.0)
    w.cyl(kit, 36.85, -1.0, FLOOR, 0.27, 0.82, "#34586f", METAL, segs=16)                                           # the cutting-oil drum
    for y in (0.28, 0.56):
        w.ring(kit, 36.85, y, -1.0, 0.285, 0.26, 0.03, "#2b4a5e", METAL, segs=16)
    w.box(kit, 36.72, 3.0, 37.18, 4.3, FLOOR, 1.75, "#6f7a72", PAINT, jitter=0.01)                                  # a bank of lockers on the east wall
    for k in range(3):
        z = 3.03 + k * 0.43
        w.box(kit, 36.705, z, 36.72, z + 0.39, FLOOR + 0.06, 1.7, "#7f8a82", PAINT, jitter=0.02)
        w.box(kit, 36.69, z + 0.3, 36.705, z + 0.33, 0.85, 0.98, DARK, METAL)
        for q in range(3):
            w.box(kit, 36.7, z + 0.1, 36.704, z + 0.29, 1.42 + q * 0.06, 1.44 + q * 0.06, DARK, METAL, jitter=0.0)
    w.box(kit, 27.05, 5.25, 28.0, 5.95, FLOOR, 0.8, WOOD_C, PAINT)                                                  # packing cases in the south-west corner
    w.box(kit, 27.1, 5.3, 27.75, 5.9, 0.8, 1.35, "#9a6d40", PAINT)
    for y in (0.2, 0.62):
        w.box(kit, 27.03, 5.23, 28.02, 5.97, y, y + 0.06, "#7d5530", PAINT)
    # the status lamp on its post at the bench's north-east corner
    w.cyl(kit, 34.8, -1.9, RUN_Y, 0.02, 0.85, STEEL, METAL, segs=8)
    w.cyl(kit, 34.8, -1.9, RUN_Y + 0.85, 0.05, 0.03, DARK, METAL, segs=12)

    # ================================================================================= upgrades: what each step adds
    ups = {n: HDPart(n, seed=5930 + i) for i, n in enumerate(("s1_balancer", "s2_runner", "s3_jig", "c1_drive", "c2_guard", "c3_stops", "r1_racks", "r2_racks", "r3_racks"))}
    p = ups["s1_balancer"]                                                                                             # a spring balancer and a hanging air ratchet by the operator's hand
    w.box(p, 34.0, 0.58, 34.7, 0.64, 2.0, 2.06, FRAME, METAL)
    w.box(p, 33.8, 0.56, 34.05, 0.66, 1.98, 2.08, FRAME, METAL)
    w.cyl(p, 34.62, 0.61, 1.78, 0.09, 0.16, "#e0b020", METAL, segs=14)
    w.cyl(p, 34.62, 0.61, 1.3, 0.005, 0.48, STEEL, METAL, segs=5)
    w.cyl(p, 34.62, 0.61, 1.06, 0.035, 0.25, "#b3261e", METAL, segs=10)
    p.hose(w.B(34.62, 1.3, 0.61), w.B(33.85, 2.0, 0.6), 0.2, 0.012, "#1d1d1d", METAL, n=9, segs=6)
    p = ups["s2_runner"]                                                                                               # a second nut runner on its own post
    w.cyl(p, 34.12, -0.86, RUN_Y, 0.045, 1.15, FRAME, METAL, segs=12)
    w.box(p, 34.06, -0.92, 34.62, -0.8, 1.82, 1.94, FRAME, METAL)
    w.cyl(p, 34.55, -0.86, 1.3, 0.07, 0.52, "#c46a28", METAL, segs=14)
    w.cyl(p, 34.55, -0.86, 1.14, 0.03, 0.17, STEEL, METAL, segs=8)
    w.cyl(p, 34.55, -0.86, RUN_Y, 0.14, 0.05, DARK, METAL, segs=14)
    p = ups["s3_jig"]                                                                                                  # the powered jig: a drive box and an air receiver under the bench
    w.box(p, 34.0, -0.42, 34.62, 0.42, 0.3, 0.66, "#3f6a5a", PAINT, jitter=0.01)
    w.box(p, 34.62, -0.2, 34.64, 0.2, 0.38, 0.6, "#1d2a22", PAINT, jitter=0.0)
    for k in range(3):
        w.xcyl(p, 34.64, 34.66, 0.5, -0.12 + k * 0.12, 0.025, ("#b3261e", "#e0b020", "#3f8a4a")[k], PAINT, segs=8)
    w.zcyl(p, 34.3, 0.48, 0.6, 1.7, 0.16, "#34586f", METAL, segs=14)
    p = ups["c1_drive"]                                                                                                # the drives: a motor and a chain case under each conveyor
    for x, z in ((33.2, -1.6), (33.2, 1.6), (33.4, 4.0)):
        w.xcyl(p, x - 0.22, x + 0.12, 0.42, z, 0.1, "#3f6a5a", METAL, segs=12)
        w.box(p, x + 0.12, z - 0.12, x + 0.2, z + 0.12, 0.3, RUN_Y - 0.05, DARK, METAL)
        w.box(p, x - 0.25, z - 0.13, x + 0.2, z + 0.13, 0.28, 0.32, BLUE, METAL)
    p = ups["c2_guard"]                                                                                                # side guards so a pipe can run faster
    for x0, z0, x1, z1 in (CV1, CV2, CV3B):
        for z in (z0 + 0.015, z1 - 0.015):
            for x in (x0 + 0.2, (x0 + x1) / 2, x1 - 0.2):
                w.box(p, x - 0.012, z - 0.012, x + 0.012, z + 0.012, RUN_Y - 0.05, RUN_Y + 0.16, LINE, METAL)
            w.xcyl(p, x0 + 0.05, x1 - 0.05, RUN_Y + 0.15, z, 0.013, LINE, METAL, segs=6)
    p = ups["c3_stops"]                                                                                                # pneumatic stops with their lamps
    for x, z in ((31.2, -1.6), (31.2, 1.6), (33.9, 4.0)):
        w.box(p, x - 0.05, z - 0.36, x + 0.05, z - 0.27, FLOOR, RUN_Y + 0.22, DARK, METAL)
        w.box(p, x - 0.04, z - 0.3, x + 0.04, z + 0.2, RUN_Y + 0.18, RUN_Y + 0.22, STEEL, METAL)
        w.box(p, x - 0.035, z - 0.375, x + 0.035, z - 0.36, RUN_Y + 0.05, RUN_Y + 0.17, "#3f8a4a", PAINT)
    for i, n in enumerate(("r1_racks", "r2_racks", "r3_racks")):                                                       # each step: the uprights 0.32 m higher and one more level
        p, y = ups[n], 1.5 + i * 0.32
        x0, z0, x1, z1 = PIPE
        for x in (x0 + 0.12, (x0 + x1) / 2, x1 - 0.12):
            w.box(p, x - 0.05, z0, x + 0.05, z0 + 0.1, y, y + 0.32, ORANGE, METAL, jitter=0.01)
            w.box(p, x - 0.03, z0 + 0.05, x + 0.03, z1 - 0.03, y + 0.11, y + 0.16, ORANGE, METAL, jitter=0.01)
            w.box(p, x - 0.03, z1 - 0.05, x + 0.03, z1 - 0.02, y + 0.16, y + 0.23, ORANGE, METAL, jitter=0.01)
        x0, z0, x1, z1 = TOOL
        y0 = 1.45 + i * 0.32
        for x in (x0 + 0.03, x1 - 0.03):
            for z in (z0 + 0.03, z1 - 0.03):
                w.box(p, x - 0.03, z - 0.03, x + 0.03, z + 0.03, y0, y0 + 0.32, ORANGE, METAL, jitter=0.01)
        w.box(p, x0, z0, x1, z1, y0 + 0.05, y0 + 0.09, WOOD_C, PAINT, jitter=0.02)
        w.box(p, x0, z1 - 0.03, x1, z1, y0 + 0.04, y0 + 0.19, ORANGE, METAL, jitter=0.01)

    # the storm shutters (a yard purchase): galvanised roller boxes over the windows, their guides and half-drawn slats
    sh = HDPart("x_shutters", seed=5950)
    for x0, x1, zf in ((27.8, 30.6, Z1 + 0.03), (31.6, 34.4, Z1 + 0.03)):
        w.box(sh, x0 - 0.08, zf, x1 + 0.08, zf + 0.2, 2.45, 2.68, "#9aa3a6", METAL, jitter=0.01)
        w.box(sh, x0, zf + 0.05, x1, zf + 0.08, 2.05, 2.46, "#b4bcbe", CORR, jitter=0.0)
        w.box(sh, x0, zf + 0.03, x1, zf + 0.1, 2.0, 2.06, "#5a6a62", METAL)
        for x in (x0 - 0.04, x1 + 0.04):
            w.box(sh, x - 0.03, zf, x + 0.03, zf + 0.12, 1.5, 2.46, "#9aa3a6", METAL)

    # ================================================================================= conveyors, their anchor marks
    cvs, bases = [], []
    for i, runs in enumerate((((CV1, "x"),), ((CV2, "x"),), ((CV3A, "z"), (CV3B, "x")))):
        c, b = HDPart(f"as_cv{i + 1}", seed=5920 + i), HDPart(f"as_base{i + 1}", seed=5925 + i)
        for rect, along in runs:
            rollers(c, *rect, along)
            base(b, *rect)
        cvs.append(c)
        bases.append(b)
    c = cvs[2]                                                                                                         # the corner plate and its guide where the valves turn west; the stop at the pallet
    w.box(c, 34.02, 3.72, 34.58, 4.28, RUN_Y - 0.07, RUN_Y - 0.035, STEEL, METAL)
    w.tube(c, [(34.53, RUN_Y + 0.05, 3.2), (34.53, RUN_Y + 0.05, 3.9), (34.4, RUN_Y + 0.05, 4.14), (34.15, RUN_Y + 0.05, 4.23), (33.6, RUN_Y + 0.05, 4.23)], 0.018, LINE, METAL, segs=6)
    w.box(c, 29.68, 3.78, 29.72, 4.22, RUN_Y - 0.1, RUN_Y + 0.05, LINE, METAL)

    # ================================================================================= objects
    for part in (shell, south, roof, kit, sh, *cvs, *bases, *ups.values()):
        part.to_object(mats, parent=r)
    nut, chuck, table, work = (HDPart(n, seed=5940 + i) for i, n in enumerate(("as_nut_m", "as_chuck_m", "as_table_m", "as_work_m")))
    w.cyl(nut, jx, jz, 1.52, 0.075, 0.32, "#c46a28", METAL, segs=16)
    w.cyl(nut, jx, jz, 1.84, 0.055, 0.04, DARK, METAL, segs=12)
    w.box(nut, jx - 0.09, jz - 0.03, jx + 0.09, jz + 0.03, 1.6, 1.66, STEEL, METAL)
    w.box(nut, jx + 0.07, jz - 0.02, jx + 0.17, jz + 0.02, 1.56, 1.59, "#1d1d1d", METAL)
    w.cyl(chuck, jx, jz, 1.38, 0.035, 0.15, STEEL, METAL, segs=6)
    w.cyl(chuck, jx, jz, 1.46, 0.05, 0.04, DARK, METAL, segs=8)
    w.box(chuck, jx - 0.012, jz - 0.06, jx + 0.012, jz + 0.06, 1.42, 1.44, LINE, PAINT)
    w.cyl(table, jx, jz, RUN_Y, 0.24, 0.05, "#5a5f63", METAL, segs=20)
    w.cyl(table, jx, jz, RUN_Y + 0.05, 0.2, 0.012, STEEL, METAL, segs=20)
    for k in range(4):
        t = k * math.pi / 2 + math.pi / 4
        x, z = jx + math.cos(t) * 0.17, jz + math.sin(t) * 0.17
        w.box(table, x - 0.022, z - 0.022, x + 0.022, z + 0.022, RUN_Y + 0.05, RUN_Y + 0.12, DARK, METAL)
    # the valve on the jig (the l9_valve prop's shape, a little larger: the job in hand)
    by = RUN_Y + 0.17
    w.zcyl(work, jx, by, jz - 0.15, jz + 0.15, 0.055, "#34586f", METAL, segs=12)
    for z in (jz - 0.15, jz + 0.15):
        w.zcyl(work, jx, by, z - 0.015, z + 0.015, 0.09, "#34586f", METAL, segs=14)
    w.cyl(work, jx, jz, by, 0.06, 0.12, "#34586f", METAL, segs=12)
    w.cyl(work, jx, jz, by + 0.12, 0.08, 0.02, STEEL, METAL, segs=12)
    w.cyl(work, jx, jz, by + 0.14, 0.014, 0.1, "#b8913a", METAL, segs=8)
    e_nut = anchor("as_nut", w.B(jx, 1.7, jz), r)
    w.under(nut, mats, e_nut, (jx, 1.7, jz))
    e_ch = anchor("as_chuck", w.rel((jx, 1.45, jz), (jx, 1.7, jz)), e_nut)
    w.under(chuck, mats, e_ch, (jx, 1.45, jz))
    e_tab = anchor("as_table", w.B(jx, RUN_Y, jz), r)
    w.under(table, mats, e_tab, (jx, RUN_Y, jz))
    e_wk = anchor("as_work", w.rel((jx, RUN_Y, jz), (jx, RUN_Y, jz)), e_tab)
    w.under(work, mats, e_wk, (jx, RUN_Y, jz))
    lamp = HDPart("as_lamp", seed=5949)
    w.cyl(lamp, 34.8, -1.9, RUN_Y + 0.88, 0.045, 0.11, "lamp", LAMP, segs=12)
    lamp.to_object(mats, parent=r)
    anchor("spark_spot", w.B(jx, RUN_Y + 0.42, jz), r)

    meta = {
        "kind": "building", "budget_kib": 390,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.02, "grain": 0.4,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    meta["renders"] = shots("assembly_hd", mats, meta, [("", ()), ("_inside", ("as_roof", "as_south"))], BLOCK)
    return r, meta
