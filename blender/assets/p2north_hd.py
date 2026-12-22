"""Plant 2's reception row, HD (Level 13, build 0.64; plans/level13_plan.png, approved 22 Dec 2026).

The old brickworks on the far bank of the Wend, cleaned and re-roofed: the low bay (where the shuttle unloads; three racks
along its north wall, the beam rack at the east end), the mess and first aid room, Sam Whitaker's drawing office, Len
Barlow's guard hut with its barrier, and the stump of the kiln chimney. Rectangles and doors are plans/act4_layout.json,
"plant2". The game places every plant 2 model at world (-44, 90).

Nodes: lo_south, lo_roof (the low bay's south wall and roof: fade), me_south, me_roof (mess), dr_south, dr_roof (drawing
office), bar_arm (an empty: the barrier's arm, turns up about world z), s1_ (the secure store: the steel cage round the parts
rack and its lock), fl_bag, me_table, me_chair (empties, each with one
of what the game sets out in numbers). Anchors: lo_sign, me_sign, dr_sign, hut_sign, tag_v, tag_t, tag_p, tag_b.
"""
import math

import numpy as np

from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, CORR, World, flag_materials, flags, shots

w = World(-44.0, 90.0)
BR, BR2, STONE, WOOD, WOOD_D, GREEN, GREEN_D, CREAM, DARK, STEEL, YEL, RED, BLUE, WHITE = "#8f4c39", "#7f4333", "#a59f92", "#a8794a", "#6d4c30", "#4f6e5a", "#33503f", "#ddd5c0", "#2b2e30", "#9aa0a4", "#e3a61e", "#b3261e", "#34586f", "#e6e6e0"
LOW, MESS, DRAW = (-43.0, 78.0, -31.0, 86.6), (-28.4, 78.0, -16.4, 86.6), (-15.2, 78.0, -7.6, 86.0)
HUT = (-41.6, 62.5, -38.8, 65.2)
LINO, TILE = "#7d5a45", "#c9c2ad"


def rack(p, box, h=1.6, shelves=2, col=BLUE, deck=WOOD_D):
    """pallet racking: uprights, beams, boards"""
    x0, z0, x1, z1 = box
    long_x = x1 - x0 > z1 - z0
    n = max(1, round((x1 - x0 if long_x else z1 - z0) / 1.45))
    for i in range(n + 1):
        t = i / n
        for s in (0, 1):
            x = x0 + 0.04 + (x1 - x0 - 0.08) * (t if long_x else s)
            z = z0 + 0.04 + (z1 - z0 - 0.08) * (s if long_x else t)
            w.box(p, x - 0.035, z - 0.035, x + 0.035, z + 0.035, 0.03, h, col, PAINT, jitter=0.01)
    for k in range(shelves):
        y = 0.16 + k * (h - 0.35) / max(1, shelves - 1)
        w.box(p, x0, z0 + 0.02, x1, z1 - 0.02, y, y + 0.035, deck, PAINT, jitter=0.04)
        for s in (0, 1):
            if long_x:
                z = z0 + 0.02 if s == 0 else z1 - 0.06
                w.box(p, x0, z, x1, z + 0.04, y - 0.07, y + 0.01, YEL, PAINT, jitter=0.02)
            else:
                x = x0 + 0.02 if s == 0 else x1 - 0.06
                w.box(p, x, z0, x + 0.04, z1, y - 0.07, y + 0.01, YEL, PAINT, jitter=0.02)


def lamp(p, x, z, y, side):
    """a bulkhead lamp over a door in a south wall"""
    w.box(p, x - 0.09, z, x + 0.09, z + side * 0.05, y, y + 0.16, DARK, METAL)
    w.box(p, x - 0.07, z + side * 0.05, x + 0.07, z + side * 0.12, y + 0.02, y + 0.13, "lamp", LAMP)


def build(mats):
    mats = flag_materials(mats)
    r = root("p2north_hd")
    P = {n: HDPart(n, seed=6700 + i) for i, n in enumerate(("lo_base", "lo_south", "lo_roof", "me_base", "me_south", "me_roof", "dr_base", "dr_south", "dr_roof", "hut", "chimney"))}

    # ============================================================================ the low bay
    x0, z0, x1, z1 = LOW
    H.hall(w, P["lo_base"], P["lo_south"], P["lo_roof"], LOW, 3.5, BR, doors=[("W", 79.6, 84.0, 3.05), ("S", -41.0, -36.6, 3.05)],
           windows=[("N", -41.9, -40.1, 1.75, 2.85, 4), ("N", -38.6, -36.8, 1.75, 2.85, 4), ("N", -35.3, -33.5, 1.75, 2.85, 4), ("S", -35.4, -33.7, 1.2, 2.7, 3), ("S", -33.2, -31.5, 1.2, 2.7, 3), ("E", 80.4, 82.2, 1.2, 2.7, 3)],
           rise=1.55, lights=((-41.5, -39.4), (-37.6, -35.6), (-33.8, -31.9)))
    H.sliding_door(w, P["lo_base"], "z", 79.6, 84.0, 3.05, x0, -1, GREEN, slid=0.92)
    H.sliding_door(w, P["lo_south"], "x", -41.0, -36.6, 3.05, z1, 1, GREEN, slid=1.0)
    p = P["lo_base"]
    for b in ((-42.6, 78.25, -39.9, 79.0), (-39.5, 78.25, -36.8, 79.0), (-36.4, 78.25, -33.2, 79.0)):
        rack(p, b)
    x, z, X, Z = -32.5, 79.7, -31.3, 83.9                                                  # the beam rack: three steel trestles
    for k in range(4):
        zz = z + 0.15 + k * (Z - z - 0.3) / 3
        w.box(p, x, zz - 0.06, X, zz + 0.06, 0.03, 0.16, DARK, METAL)
        for q in (x + 0.05, X - 0.05):
            w.box(p, q - 0.05, zz - 0.05, q + 0.05, zz + 0.05, 0.03, 1.15, BLUE, PAINT)
        w.box(p, x, zz - 0.05, X, zz + 0.05, 0.42, 0.5, BLUE, PAINT)
    for z in (81.0, 82.65):                                                                # the forklift's lane painted across the bay
        w.box(p, -42.7, z - 0.05, -33.0, z + 0.05, 0.031, 0.034, YEL, PAINT, jitter=0.02)
    for x in (-40.0, -37.6):
        w.box(p, x - 0.05, 82.7, x + 0.05, 86.3, 0.031, 0.034, YEL, PAINT, jitter=0.02)
    for i, x in enumerate(np.arange(-41.6, -31.6, 2.4)):                                   # the roof's trusses, seen when it fades
        w.beam(P["lo_roof"], (x, 3.52, z0 + 0.15), (x, 3.52, z1 - 0.15), 0.09, GREEN_D, PAINT)
        w.beam(P["lo_roof"], (x, 3.52, (z0 + z1) / 2), (x, 4.95, (z0 + z1) / 2), 0.07, GREEN_D, PAINT)
    lamp(P["lo_south"], -38.8, z1, 3.12, 1)
    w.box(p, -33.4, 86.0, -32.6, 86.32, 0.03, 0.95, RED, PAINT)                            # fire point: bucket stand
    for k in range(2):
        w.cyl(p, -33.2 + k * 0.4, 86.16, 0.95, 0.12, 0.2, RED, METAL, segs=12)
    # the secure store (upgrade): a steel cage round the parts rack
    q = HDPart("s1_cage", seed=6720)
    a, b, c, d = -39.62, 78.24, -36.7, 79.1
    for x in np.linspace(a, c, 5):
        w.box(q, x - 0.025, d - 0.025, x + 0.025, d + 0.025, 0.03, 2.3, GREEN_D, METAL)
    for y in (0.08, 0.8, 1.55, 2.26):
        w.box(q, a, d - 0.015, c, d + 0.015, y, y + 0.03, GREEN_D, METAL)
    for x in np.arange(a + 0.12, c, 0.146):
        w.box(q, x - 0.006, d - 0.006, x + 0.006, d + 0.006, 0.1, 2.26, STEEL, METAL, jitter=0.0)
    w.box(q, -38.3, d + 0.0, -38.1, d + 0.06, 0.95, 1.2, YEL, METAL, bevel=0.01)
    q.to_object(mats, parent=r)
    # one sandbag: the game lays the store and the wall with copies of it
    e = anchor("fl_bag", w.B(-20, 0, 92), r)
    q = HDPart("fl_bag_m", seed=6721)
    w.box(q, -20.23, 91.88, -19.77, 92.12, 0.0, 0.13, "#a8946a", PAINT, bevel=0.045, jitter=0.02)
    w.box(q, -19.8, 91.93, -19.76, 92.07, 0.05, 0.09, "#7d6c4a", PAINT)
    w.under(q, mats, e, (-20, 0, 92))

    # ============================================================================ the mess and first aid
    x0, z0, x1, z1 = MESS
    H.hall(w, P["me_base"], P["me_south"], P["me_roof"], MESS, 2.9, BR2, doors=[("S", -27.2, -25.6, 2.2), ("S", -19.2, -17.6, 2.2)],
           windows=[("N", -27.4, -25.8, 1.2, 2.4, 3), ("N", -24.0, -22.4, 1.2, 2.4, 3), ("N", -20.6, -19.0, 1.2, 2.4, 3), ("S", -24.6, -23.0, 1.05, 2.35, 3), ("S", -22.0, -20.4, 1.05, 2.35, 3), ("E", 80.6, 82.2, 1.2, 2.4, 3)],
           rise=1.35, lights=((-25.2, -23.2), (-21.4, -19.4)))
    p = P["me_base"]
    w.box(p, x0 + 0.24, z0 + 0.24, x1 - 0.24, z1 - 0.24, 0.03, 0.036, LINO, PAINT, jitter=0.02)
    for x in np.arange(x0 + 0.8, x1, 0.8):
        w.box(p, x - 0.006, z0 + 0.24, x + 0.006, z1 - 0.24, 0.036, 0.038, "#664835", PAINT, jitter=0.0)
    # one table with its teapot and cups, one chair (facing -z): the game sets out six tables of four
    tx, tz = -17.0, 92.0
    e = anchor("me_table", w.B(tx, 0, tz), r)
    q = HDPart("me_table_m", seed=6723)
    w.box(q, tx - 0.68, tz - 0.36, tx + 0.68, tz + 0.36, 0.7, 0.74, "#c8d0c4", PAINT, jitter=0.01, bevel=0.01)
    for sx in (-0.58, 0.58):
        for sz in (-0.28, 0.28):
            w.box(q, tx + sx - 0.02, tz + sz - 0.02, tx + sx + 0.02, tz + sz + 0.02, 0.0, 0.7, STEEL, METAL)
    w.cyl(q, tx, tz, 0.74, 0.09, 0.15, "#8a5a3a", PAINT, segs=12)
    w.box(q, tx + 0.09, tz - 0.015, tx + 0.16, tz + 0.015, 0.8, 0.83, "#8a5a3a", PAINT)
    for a, b in ((-0.42, -0.18), (-0.36, 0.2), (0.4, -0.2), (0.44, 0.16)):
        w.cyl(q, tx + a, tz + b, 0.74, 0.035, 0.08, WHITE, PAINT, segs=8)
    w.under(q, mats, e, (tx, 0, tz))
    tx, tz = -14.0, 92.0
    e = anchor("me_chair", w.B(tx, 0, tz), r)
    q = HDPart("me_chair_m", seed=6724)
    w.box(q, tx - 0.2, tz - 0.19, tx + 0.2, tz + 0.19, 0.43, 0.47, "#b5623a", PAINT, bevel=0.012)
    w.box(q, tx - 0.2, tz + 0.17, tx + 0.2, tz + 0.2, 0.55, 0.86, "#b5623a", PAINT, bevel=0.01)
    for a in (-0.17, 0.17):
        w.box(q, tx + a - 0.011, tz + 0.15, tx + a + 0.011, tz + 0.172, 0.0, 0.8, DARK, METAL, jitter=0.0)
        w.box(q, tx + a - 0.011, tz - 0.171, tx + a + 0.011, tz - 0.149, 0.0, 0.43, DARK, METAL, jitter=0.0)
    w.under(q, mats, e, (tx, 0, tz))
    w.box(p, x0 + 0.26, 79.0, x0 + 0.86, 82.4, 0.03, 0.9, CREAM, PAINT)                      # the counter, the urn, the sink
    w.box(p, x0 + 0.24, 78.96, x0 + 0.9, 82.44, 0.9, 0.95, "#8d9a92", PAINT, bevel=0.01)
    w.cyl(p, x0 + 0.55, 79.5, 0.95, 0.17, 0.42, STEEL, METAL, segs=16)
    w.cyl(p, x0 + 0.55, 79.5, 1.37, 0.12, 0.05, DARK, METAL, segs=12)
    w.box(p, x0 + 0.36, 81.2, x0 + 0.76, 81.9, 0.95, 0.97, "#d9dcdb", METAL)
    w.box(p, x1 - 0.5, 84.4, x1 - 0.26, 85.9, 0.9, 1.7, WHITE, PAINT)                        # the first-aid cabinet and couch
    w.box(p, x1 - 0.52, 84.98, x1 - 0.5, 85.32, 1.25, 1.36, "#2f7a4a", PAINT, jitter=0.0)
    w.box(p, x1 - 0.52, 85.09, x1 - 0.5, 85.21, 1.13, 1.48, "#2f7a4a", PAINT, jitter=0.0)
    lamp(P["me_south"], -26.4, z1, 2.42, 1)
    lamp(P["me_south"], -18.4, z1, 2.42, 1)
    w.cyl(P["me_roof"], x0 + 1.0, 80.0, 3.4, 0.11, 1.5, DARK, METAL, segs=12)
    w.cyl(P["me_roof"], x0 + 1.0, 80.0, 4.9, 0.17, 0.05, DARK, METAL, segs=12)

    # ============================================================================ the drawing office
    x0, z0, x1, z1 = DRAW
    H.hall(w, P["dr_base"], P["dr_south"], P["dr_roof"], DRAW, 2.95, BR, doors=[("S", -12.4, -11.2, 2.15)],
           windows=[("N", -10.2, -8.2, 1.0, 2.5, 4), ("S", -14.6, -12.9, 1.0, 2.5, 3), ("S", -10.6, -8.2, 1.0, 2.5, 4), ("E", 79.0, 81.4, 1.0, 2.5, 4), ("E", 82.6, 85.0, 1.0, 2.5, 4)],
           roof_kind="flat", domes=((-13.2, 80.2), (-9.8, 80.2), (-13.2, 83.8), (-9.8, 83.8)))
    p = P["dr_base"]
    w.box(p, x0 + 0.24, z0 + 0.24, x1 - 0.24, z1 - 0.24, 0.03, 0.036, "#5f6b57", PAINT, jitter=0.02)
    for i in range(3):                                                                         # the plan chests along the north wall
        a = -14.9 + i * 1.44
        w.box(p, a, 78.3, a + 1.38, 79.0, 0.03, 0.96, WOOD, PAINT, jitter=0.02)
        for k in range(6):
            w.box(p, a + 0.05, 79.0, a + 1.33, 79.015, 0.1 + k * 0.14, 0.215 + k * 0.14, WOOD_D, PAINT, jitter=0.03)
            for q in (0.35, 1.03):
                w.box(p, a + q - 0.06, 79.015, a + q + 0.06, 79.03, 0.15 + k * 0.14, 0.17 + k * 0.14, "#b8913a", METAL, jitter=0.0)
    for tx, tz in ((-13.4, 81.2), (-13.4, 83.6)):                                              # two drawing boards, raked, with their sheets
        for s in (-0.6, 0.6):
            w.beam(p, (tx + s, 0.03, tz + 0.3), (tx + s, 0.95, tz - 0.05), 0.06, WOOD_D, PAINT)
            w.beam(p, (tx + s, 0.03, tz - 0.3), (tx + s, 0.95, tz + 0.05), 0.06, WOOD_D, PAINT)
        for k in range(4):
            y = 0.86 + k * 0.1
            w.box(p, tx - 0.8, tz + 0.42 - k * 0.22, tx + 0.8, tz + 0.2 - k * 0.22, y, y + 0.06, WOOD, PAINT, jitter=0.01)
            w.box(p, tx - 0.62, tz + 0.4 - k * 0.22, tx + 0.62, tz + 0.21 - k * 0.22, y + 0.06, y + 0.065, "#b9cddb" if tz < 82 else WHITE, PAINT, jitter=0.01)
    w.box(p, -9.7, 81.0, -8.3, 81.75, 0.7, 0.75, WOOD_D, PAINT, bevel=0.012)                  # Sam's desk under the east window
    for a, c in ((-9.66, -9.26), (-8.74, -8.34)):
        w.box(p, a, 81.04, c, 81.71, 0.03, 0.7, WOOD_D, PAINT, jitter=0.02)
    w.box(p, -9.3, 81.2, -8.8, 81.5, 0.75, 0.765, WHITE, PAINT, jitter=0.02)
    w.box(p, -8.72, 81.1, -8.5, 81.32, 0.75, 0.84, DARK, PAINT, bevel=0.02)                    # the telephone
    w.box(p, -8.14, 84.2, -7.84, 85.6, 0.03, 1.3, GREEN, METAL)                                # filing cabinets
    w.box(P["dr_south"], -12.42, z1 - 0.12, -11.18, z1 - 0.06, 0.05, 2.15, GREEN_D, PAINT)     # the locked door, its brass lock and passes only
    w.box(P["dr_south"], -11.42, z1 - 0.06, -11.3, z1 - 0.02, 0.98, 1.14, "#b8913a", METAL, bevel=0.01)
    lamp(P["dr_south"], -11.8, z1, 2.42, 1)

    # ============================================================================ Len Barlow's guard hut, the barrier
    x0, z0, x1, z1 = HUT
    q = P["hut"]
    w.box(q, x0, z0, x1, z1, 0.0, 0.9, BR, BRICK, jitter=0.02)
    for a, b, c, d in ((x0, z0, x1, z0 + 0.1), (x0, z1 - 0.1, x1, z1), (x0, z0, x0 + 0.1, z1), (x1 - 0.1, z0, x1, z1)):
        w.box(q, a, b, c, d, 0.9, 1.02, CREAM, PAINT)
        w.box(q, a, b, c, d, 2.0, 2.3, CREAM, PAINT)
    for x in (x0, x1 - 0.12):
        for z in (z0, (z0 + z1) / 2 - 0.05, z1 - 0.12):
            w.box(q, x, z, x + 0.12, z + 0.12, 1.02, 2.0, CREAM, PAINT)
    for a, b, c, d in ((x0 + 0.1, z0 + 0.04, x1 - 0.1, z0 + 0.06), (x0 + 0.1, z1 - 0.06, x1 - 0.1, z1 - 0.04), (x0 + 0.04, z0 + 0.1, x0 + 0.06, z1 - 0.1), (x1 - 0.06, z0 + 0.1, x1 - 0.04, z1 - 0.1)):
        w.box(q, a, b, c, d, 1.02, 2.0, "#a9c0c6", PAINT, jitter=0.0)
    w.box(q, x0 - 0.28, z0 - 0.28, x1 + 0.28, z1 + 0.5, 2.3, 2.42, "#4c4e4d", PAINT, bevel=0.02)
    w.box(q, x0 - 0.3, z1 + 0.48, x1 + 0.3, z1 + 0.52, 2.2, 2.46, GREEN_D, PAINT)
    w.box(q, x0 + 0.3, z1 - 0.01, x1 - 0.3, z1 + 0.3, 0.92, 0.97, WOOD, PAINT, bevel=0.01)      # the counter with the visitors' book
    w.box(q, x0 + 0.9, z1 + 0.04, x0 + 1.4, z1 + 0.27, 0.97, 1.0, "#7d2a22", PAINT)
    w.box(q, x0 + 0.92, z1 + 0.05, x0 + 1.38, z1 + 0.26, 1.0, 1.006, WHITE, PAINT, jitter=0.0)
    w.box(q, x0 - 0.02, 63.2, x0 + 0.02, 64.1, 0.1, 2.0, GREEN, PAINT)                          # its door, to the lane
    for px, pz in ((-44.4, 62.0), (-53.4, 62.0)):                                              # the barrier's post and its rest
        w.box(q, px - 0.14, pz - 0.14, px + 0.14, pz + 0.14, 0.0, 1.05, WHITE if px > -50 else GREEN_D, PAINT)
        w.box(q, px - 0.18, pz - 0.18, px + 0.18, pz + 0.18, 0.0, 0.1, STONE, PAINT)
    w.box(q, -44.62, 61.8, -44.18, 62.2, 1.05, 1.13, RED, PAINT)
    arm = HDPart("bar_arm_m", seed=6730)
    n = 12
    for i in range(n):
        a, b = -44.4 - i * 0.755, -44.4 - (i + 1) * 0.755
        w.box(arm, a, 61.95, b, 62.05, 0.92, 1.04, RED if i % 2 == 0 else WHITE, PAINT, jitter=0.02)
    w.box(arm, -44.28, 61.88, -43.8, 62.12, 0.86, 1.12, DARK, METAL, bevel=0.02)
    w.cyl(arm, -48.9, 62.07, 0.84, 0.13, 0.02, RED, PAINT, segs=16)
    e = anchor("bar_arm", w.B(-44.4, 0.98, 62.0), r)
    w.under(arm, mats, e, (-44.4, 0.98, 62.0))

    # ============================================================================ the kiln chimney: what is left of it, banded in iron, a young birch in its crown
    q = P["chimney"]
    cx, cz = -51.0, 80.6
    w.box(q, cx - 1.0, cz - 1.0, cx + 1.0, cz + 1.0, 0.0, 1.1, BR2, BRICK, jitter=0.02)
    w.box(q, cx - 1.06, cz - 1.06, cx + 1.06, cz + 1.06, 1.1, 1.24, STONE, PAINT)
    from ivlib.world import BRICK as B_
    for k in range(9):
        y0, y1 = 1.24 + k * 0.66, 1.24 + (k + 1) * 0.66
        rr = 0.86 - k * 0.028
        w.cyl(q, cx, cz, y0, rr, y1 - y0, BR if k % 2 else "#96523d", B_, segs=20, radius2=rr - 0.028)
        if k % 2 == 1:
            w.ring(q, cx, y0 + 0.05, cz, rr + 0.025, rr - 0.06, 0.09, "#3a3a38", METAL, segs=20)
    w.ring(q, cx, 7.2, cz, 0.74, 0.5, 0.16, STONE, PAINT, segs=20)
    w.cyl(q, cx, cz, 7.18, 0.5, 0.02, "#151515", PAINT, segs=20)
    for i, (n_, p_) in enumerate(P.items()):
        p_.to_object(mats, parent=r)
    for n_, a in (("lo_sign", (-38.8, 3.62, 86.64)), ("me_sign", (-22.4, 2.62, 86.64)), ("dr_sign", (-9.4, 2.78, 86.04)), ("hut_sign", (-40.2, 2.33, 65.73)), ("tag_v", (-41.25, 1.72, 79.03)), ("tag_t", (-38.15, 1.72, 79.03)), ("tag_p", (-34.8, 1.72, 79.03)), ("tag_b", (-31.9, 1.32, 83.95))):
        anchor(n_, w.B(*a), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 66, "px-normal": 512, "q-normal": 66}},
            "before_export": flags}
    meta["renders"] = shots("p2north_hd", mats, meta, [("", ("s1_cage",)), ("_inside", ("lo_roof", "lo_south", "me_roof", "me_south", "dr_roof", "dr_south"))], BR)
    return r, meta
