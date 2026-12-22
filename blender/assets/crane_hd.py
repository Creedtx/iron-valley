"""The export terminal's moving things, HD (Level 12, build 0.62; plans/level12_plan.png, approved 22 Dec 2026).

A rail-mounted gantry crane of the 1970s (yellow box girders, a trolley between them, a spreader on four ropes), the
twenty-foot container it lifts, and the flat wagon it lands them on. Everything is modelled round its own origin; the game
places and drives them.

Crane: origin on the ground under the middle of the gantry; its rails run along x at z -4.725 and +4.725 (world z -22.35
and -12.9), its girders along z at x -1.7 and +1.7. Nodes: cr_gantry (the frame), cr_trolley (an empty on the girders: moves
along z), cr_hoist (an empty under it: the spreader, moves down), c1_ c2_ c3_ (container crane upgrade: the bigger hoist
motor, the corner lamps, the driver's cab), cr_lampA, cr_lampB (the beacons), rope_a..rope_d (where the ropes leave the
trolley) and lock_a..lock_d (where they meet the spreader).
Container (6.1 x 2.44 x 2.59, near white: the game tints it in its line's colour): cr_box (floor, frame, north side, end), cr_lid
(the south side's sheets and the roof: they fade while it is being packed), hollow, its doors at the -x end: cr_doorL, cr_doorR
(empties on the hinges, they turn about y). Anchors: box_num_n, box_num_s (its number on each side).
Wagon (6.4 m over the buffers): cr_wagon, its deck at 1.02.
"""
import math

import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
YEL, YEL_D, STEEL, DARK, BLACK = "#e3a61e", "#b9851a", "#9aa0a4", "#2b2e30", "#1d1f22"
WHITE, GREY, WOOD, RED, CREAM = "#dcdcd6", "#b9bab4", "#7d5f3f", "#b3261e", "#e6e2d0"
RZ = 4.725                                       # the rails, either side of the middle
GX = 1.7                                         # the two girders
TOP = 8.75                                       # the girders' underside: a box goes over two on the ground
BL, BW, BH = 6.1, 2.44, 2.59
BOXX, WAGX = 14.0, 26.0                          # where the container and the wagon stand in this file


def hazard(p, x0, z0, x1, z1, y0, y1, n, axis):
    """black and yellow bars along x or z"""
    lo, hi = (x0, x1) if axis == "x" else (z0, z1)
    for i in range(n):
        a, b = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        c = BLACK if i % 2 else YEL
        w.box(p, *((a, z0, b, z1) if axis == "x" else (x0, a, x1, b)), y0, y1, c, PAINT, jitter=0.0)


def build(mats):
    mats = flag_materials(mats)
    r = root("crane_hd")
    # ================================================================================= the gantry
    g = HDPart("cr_gantry", seed=6301)
    for z in (-RZ, RZ):
        s = 1 if z > 0 else -1
        w.box(g, -2.35, z - 0.2, 2.35, z + 0.2, 0.42, 0.82, YEL, PAINT, bevel=0.02)                                    # the sill beam and its bogies
        hazard(g, -2.35, z + s * 0.2, -1.35, z + s * 0.206, 0.44, 0.8, 5, "x") if s > 0 else None
        hazard(g, 1.35, z + s * 0.2, 2.35, z + s * 0.206, 0.44, 0.8, 5, "x") if s > 0 else None
        for x in (-1.9, 1.9):
            w.box(g, x - 0.42, z - 0.15, x + 0.42, z + 0.15, 0.2, 0.46, DARK, PAINT)
            for k in (-0.24, 0.24):
                w.zcyl(g, x + k, 0.24, z - 0.07, z + 0.07, 0.17, STEEL, METAL, segs=16)
                w.zcyl(g, x + k, 0.24, z + 0.15, z + 0.18, 0.08, DARK, METAL, segs=10)
            w.box(g, x - 0.52, z - 0.11, x - 0.42, z + 0.11, 0.1, 0.36, RED, PAINT)                                     # rail sweeps
            w.box(g, x + 0.42, z - 0.11, x + 0.52, z + 0.11, 0.1, 0.36, RED, PAINT)
        for x in (-GX, GX):                                                                                             # the legs lean in a little to the girders
            for k in range(4):
                y0, y1 = 0.82 + k * 2.0, 0.82 + (k + 1) * 2.0
                w.box(g, x - 0.19, z - 0.17, x + 0.19, z + 0.17, y0, min(y1, TOP), YEL, PAINT, jitter=0.01)
                w.box(g, x - 0.215, z - 0.195, x + 0.215, z + 0.195, y0 - 0.03, y0 + 0.03, YEL_D, PAINT, jitter=0.0)
        w.box(g, -GX, z - 0.13, GX, z + 0.13, 5.0, 5.26, YEL, PAINT)                                                    # a tie between the legs and its braces, clear of a box on the ground beside it
        w.beam(g, (-GX, 5.2, z), (0, 7.9, z), 0.12, YEL_D, PAINT)
        w.beam(g, (GX, 5.2, z), (0, 7.9, z), 0.12, YEL_D, PAINT)
        w.box(g, -GX - 0.2, z - 0.2, GX + 0.2, z + 0.2, TOP - 0.02, TOP + 0.5, YEL, PAINT)                              # the end carriage
    for x in (-GX, GX):
        w.box(g, x - 0.2, -RZ - 0.75, x + 0.2, RZ + 0.75, TOP, TOP + 0.62, YEL, PAINT, jitter=0.01, bevel=0.02)         # the girder, its rail, its stiffeners
        w.box(g, x - 0.05, -RZ - 0.6, x + 0.05, RZ + 0.6, TOP + 0.62, TOP + 0.69, STEEL, METAL, jitter=0.0)
        s = 1 if x > 0 else -1
        for z in np.linspace(-RZ, RZ, 9):
            w.box(g, x + s * 0.2, z - 0.02, x + s * 0.23, z + 0.02, TOP + 0.04, TOP + 0.58, YEL_D, PAINT, jitter=0.0)
        w.box(g, x + s * 0.24, -RZ - 0.7, x + s * 0.78, RZ + 0.7, TOP + 0.5, TOP + 0.54, DARK, METAL)                   # the walkway and its hand rail
        for y in (1.05, 1.5):
            w.box(g, x + s * 0.76, -RZ - 0.7, x + s * 0.79, RZ + 0.7, TOP + y, TOP + y + 0.03, YEL, METAL, jitter=0.0)
        for z in np.linspace(-RZ - 0.68, RZ + 0.68, 8):
            w.box(g, x + s * 0.76, z - 0.015, x + s * 0.79, z + 0.015, TOP + 0.54, TOP + 1.52, YEL, METAL, jitter=0.0)
        for z in (-RZ - 0.72, RZ + 0.72):
            w.box(g, x - 0.12, z - 0.05, x + 0.12, z + 0.05, TOP + 0.62, TOP + 0.9, RED, PAINT)                         # the trolley's end stops
    lx, lz = GX + 0.32, RZ                                                                                              # the ladder up the south-east leg, hooped from the second rung on
    for dz in (-0.18, 0.18):
        w.box(g, lx, lz + dz - 0.015, lx + 0.03, lz + dz + 0.015, 0.9, TOP + 0.6, STEEL, METAL, jitter=0.0)
    for y in np.arange(1.1, TOP + 0.5, 0.34):
        w.box(g, lx, lz - 0.18, lx + 0.025, lz + 0.18, y, y + 0.022, STEEL, METAL, jitter=0.0)
    for y in np.arange(2.7, TOP + 0.3, 0.95):
        w.tube(g, [(lx, y, lz - 0.2), (lx + 0.34, y, lz - 0.16), (lx + 0.42, y, lz), (lx + 0.34, y, lz + 0.16), (lx, y, lz + 0.2)], 0.012, YEL, METAL, segs=5)
    w.box(g, -GX - 0.42, RZ - 0.3, -GX - 0.19, RZ + 0.3, 1.0, 1.9, "#8b8f86", PAINT, bevel=0.01)                        # the control cabinet on the other leg, its cable drum
    w.box(g, -GX - 0.425, RZ - 0.2, -GX - 0.42, RZ + 0.2, 1.5, 1.75, CREAM, PAINT, jitter=0.0)
    w.zcyl(g, 0.0, 1.2, RZ + 0.24, RZ + 0.5, 0.5, DARK, PAINT, segs=24)
    w.zcyl(g, 0.0, 1.2, RZ + 0.2, RZ + 0.24, 0.62, YEL_D, PAINT, segs=24)
    w.zcyl(g, 0.0, 1.2, RZ + 0.5, RZ + 0.54, 0.62, YEL_D, PAINT, segs=24)
    w.box(g, -0.1, RZ + 0.16, 0.1, RZ + 0.24, 0.8, 1.3, DARK, PAINT)
    g.to_object(mats, parent=r)
    for nme, x, z in (("cr_lampA", -GX, RZ + 0.6), ("cr_lampB", GX, -RZ - 0.6)):
        q = HDPart(nme, seed=6305)
        w.cyl(q, x, z, TOP + 0.95, 0.09, 0.16, "lamp", LAMP, segs=12)
        q.to_object(mats, parent=r)

    # ================================================================================= the trolley, and the spreader it lets down
    ty = TOP + 0.69
    t = HDPart("cr_trolley_m", seed=6311)
    w.box(t, -GX - 0.1, -1.0, GX + 0.1, 1.0, ty + 0.14, ty + 0.34, YEL_D, PAINT, bevel=0.015)
    for x in (-GX, GX):
        for z in (-0.8, 0.8):
            w.xcyl(t, x - 0.06, x + 0.06, ty + 0.1, z, 0.12, STEEL, METAL, segs=14)
    w.xcyl(t, -0.95, 0.95, ty + 0.62, 0.0, 0.24, DARK, METAL, segs=20)                                                  # the rope drum in its bearings, motor, gearbox
    for x in np.linspace(-0.9, 0.9, 13):
        w.xcyl(t, x - 0.012, x + 0.012, ty + 0.62, 0.0, 0.252, STEEL, METAL, segs=16)
    for x in (-1.05, 1.05):
        w.box(t, x - 0.09, -0.3, x + 0.09, 0.3, ty + 0.34, ty + 0.9, YEL, PAINT, bevel=0.015)
    w.box(t, 1.14, -0.24, 1.62, 0.24, ty + 0.34, ty + 0.86, "#4a6a7a", PAINT, bevel=0.02)
    w.box(t, -1.7, -0.7, -1.2, 0.7, ty + 0.34, ty + 0.46, DARK, METAL)
    for x in (-1.0, 1.0):                                                                                               # the sheaves
        for z in (-0.72, 0.72):
            w.xcyl(t, x - 0.05, x + 0.05, ty + 0.3, z, 0.17, STEEL, METAL, segs=16)
    e_t = anchor("cr_trolley", w.B(0, ty, 0), r)
    w.under(t, mats, e_t, (0, ty, 0))
    for n, x, z in (("a", -1.0, -0.72), ("b", 1.0, -0.72), ("c", -1.0, 0.72), ("d", 1.0, 0.72)):
        anchor("rope_" + n, w.rel((x, ty + 0.14, z), (0, ty, 0)), e_t)
    hy = 8.0                                                                                                            # the spreader's own origin: the underside of its frame, on the container's roof
    s = HDPart("cr_hoist_m", seed=6312)
    w.box(s, -BL / 2, -0.16, BL / 2, 0.16, hy + 0.1, hy + 0.36, YEL, PAINT, bevel=0.015)
    for x in (-BL / 2 + 0.09, BL / 2 - 0.09):
        w.box(s, x - 0.11, -BW / 2, x + 0.11, BW / 2, hy + 0.06, hy + 0.3, YEL, PAINT, bevel=0.012)
        for z in (-BW / 2 + 0.09, BW / 2 - 0.09):
            w.box(s, x - 0.12, z - 0.1, x + 0.12, z + 0.1, hy + 0.0, hy + 0.34, DARK, METAL)
            w.cyl(s, x, z, hy - 0.09, 0.045, 0.1, STEEL, METAL, segs=10)
        for z in (-1, 1):
            w.beam(s, (x, hy + 0.2, z * (BW / 2 - 0.2)), (x * 0.45, hy + 0.24, 0), 0.08, YEL_D, PAINT)
    w.box(s, -1.25, -0.85, 1.25, 0.85, hy + 0.3, hy + 0.4, YEL_D, PAINT)
    for x in (-1.0, 1.0):
        for z in (-0.72, 0.72):
            w.xcyl(s, x - 0.05, x + 0.05, hy + 0.56, z, 0.15, STEEL, METAL, segs=14)
            w.box(s, x - 0.08, z - 0.1, x + 0.08, z + 0.1, hy + 0.38, hy + 0.56, DARK, METAL)
    e_h = anchor("cr_hoist", w.rel((0, hy, 0), (0, ty, 0)), e_t)
    w.under(s, mats, e_h, (0, hy, 0))
    for n, x, z in (("a", -1.0, -0.72), ("b", 1.0, -0.72), ("c", -1.0, 0.72), ("d", 1.0, 0.72)):
        anchor("lock_" + n, w.rel((x, hy + 0.7, z), (0, hy, 0)), e_h)

    # ================================================================================= what the container crane upgrade adds
    u = HDPart("c1_hoist_m", seed=6321)                                                                                 # on the trolley: the bigger motor with its fan cowl
    w.xcyl(u, -1.75, -1.2, ty + 0.66, 0.0, 0.27, "#4a6a7a", PAINT, segs=20)
    w.xcyl(u, -1.85, -1.75, ty + 0.66, 0.0, 0.3, DARK, METAL, segs=20)
    e = anchor("c1_hoist", w.rel((0, ty, 0), (0, ty, 0)), e_t)
    w.under(u, mats, e, (0, ty, 0))
    u = HDPart("c2_lamps", seed=6322)
    for z in (-RZ, RZ):
        s2 = 1 if z > 0 else -1
        for x in (-GX, GX):
            w.box(u, x - 0.16, z - s2 * 0.42 - 0.09, x + 0.16, z - s2 * 0.42 + 0.09, 7.6, 7.86, DARK, METAL)
            w.box(u, x - 0.13, z - s2 * 0.42 - 0.07, x + 0.13, z - s2 * 0.42 + 0.07, 7.585, 7.6, "#fff2cf", PAINT, jitter=0.0)
            w.box(u, x - 0.02, z - s2 * 0.4, x + 0.02, z - s2 * 0.1, 7.72, 7.76, DARK, METAL) if s2 > 0 else w.box(u, x - 0.02, z + 0.1, x + 0.02, z + 0.4, 7.72, 7.76, DARK, METAL)
    u.to_object(mats, parent=r)
    u = HDPart("c3_cab", seed=6323)                                                                                     # the driver's cab under the south end of the west girder
    cx, cz = -GX, RZ - 1.35
    w.box(u, cx - 0.75, cz - 0.7, cx + 0.75, cz + 0.7, TOP - 1.95, TOP - 1.87, DARK, PAINT)
    w.box(u, cx - 0.72, cz + 0.62, cx + 0.72, cz + 0.68, TOP - 1.87, TOP - 0.12, YEL, PAINT)
    w.box(u, cx - 0.72, cz - 0.68, cx + 0.72, cz - 0.62, TOP - 1.87, TOP - 1.3, YEL, PAINT)
    for x in (cx - 0.72, cx + 0.66):
        w.box(u, x, cz - 0.68, x + 0.06, cz + 0.68, TOP - 1.87, TOP - 1.3, YEL, PAINT)
        w.box(u, x + 0.02, cz - 0.6, x + 0.04, cz + 0.6, TOP - 1.3, TOP - 0.3, "#9fb9c0", PAINT, jitter=0.0)
    w.box(u, cx - 0.66, cz - 0.66, cx + 0.66, cz - 0.64, TOP - 1.3, TOP - 0.3, "#9fb9c0", PAINT, jitter=0.0)
    w.box(u, cx - 0.78, cz - 0.74, cx + 0.78, cz + 0.72, TOP - 0.3, TOP - 0.04, YEL, PAINT, bevel=0.02)
    for x in (cx - 0.7, cx + 0.7):
        w.box(u, x - 0.03, cz - 0.68, x + 0.03, cz - 0.62, TOP - 1.3, TOP - 0.3, YEL_D, PAINT)
    u.to_object(mats, parent=r)

    # ================================================================================= the container, hollow, its doors at the -x end
    x0, x1, z0, z1 = BOXX - BL / 2, BOXX + BL / 2, -BW / 2, BW / 2
    b, lid = HDPart("cr_box", seed=6331), HDPart("cr_lid", seed=6332)
    w.box(b, x0 + 0.02, z0 + 0.02, x1 - 0.02, z1 - 0.02, 0.06, 0.16, GREY, PAINT)                                       # the floor frame, plywood floor
    w.box(b, x0 + 0.05, z0 + 0.06, x1 - 0.05, z1 - 0.06, 0.16, 0.175, WOOD, PAINT, jitter=0.03)
    for z in (z0, z1 - 0.08):
        w.box(b, x0, z, x1, z + 0.08, 0.0, 0.17, WHITE, PAINT)                                                         # side rails, bottom and top
        w.box(b, x0, z, x1, z + 0.08, BH - 0.12, BH, WHITE, PAINT)
    for x in (x0, x1 - 0.12):
        for z in (z0, z1 - 0.12):
            w.box(b, x, z, x + 0.12, z + 0.12, 0.0, BH, WHITE, PAINT)                                                  # corner posts and castings
            for y in (0.0, BH - 0.12):
                w.box(b, x - 0.004, z - 0.004, x + 0.164, z + 0.124, y, y + 0.12, "#8d918f", METAL, jitter=0.0)
        w.box(b, x, z0, x + 0.12, z1, BH - 0.12, BH, WHITE, PAINT)
        w.box(b, x, z0, x + 0.12, z1, 0.0, 0.14, WHITE, PAINT)
    n = 20
    for i in range(n):                                                                                                 # corrugated sides: out, in, out
        a, c = x0 + 0.12 + (BL - 0.24) * i / n, x0 + 0.12 + (BL - 0.24) * (i + 1) / n
        d = 0.0 if i % 2 else 0.032
        w.box(b, a, z0 + 0.012 + d, c, z0 + 0.052 + d, 0.16, BH - 0.12, WHITE, PAINT, jitter=0.0)
        w.box(lid, a, z1 - 0.052 - d, c, z1 - 0.012 - d, 0.16, BH - 0.12, WHITE, PAINT, jitter=0.0)
    m = 8
    for i in range(m):
        a, c = z0 + 0.12 + (BW - 0.24) * i / m, z0 + 0.12 + (BW - 0.24) * (i + 1) / m
        d = 0.0 if i % 2 else 0.032
        w.box(b, x1 - 0.052 - d, a, x1 - 0.012 - d, c, 0.14, BH - 0.12, WHITE, PAINT, jitter=0.0)
    for i in range(12):                                                                                                # the roof, ribbed across
        a, c = x0 + 0.12 + (BL - 0.24) * i / 12, x0 + 0.12 + (BL - 0.24) * (i + 1) / 12
        d = 0.0 if i % 2 else 0.018
        w.box(lid, a, z0 + 0.06, c, z1 - 0.06, BH - 0.075 - d, BH - 0.03 - d, WHITE, PAINT, jitter=0.0)
    for x in (BOXX - 1.0, BOXX + 1.0):                                                                                 # forklift pockets
        for z in (z0 - 0.002, z1 - 0.004):
            w.box(b, x - 0.18, z, x + 0.18, z + 0.006, 0.03, 0.14, BLACK, PAINT, jitter=0.0)
    b.to_object(mats, parent=r)
    lid.to_object(mats, parent=r)
    anchor("box_num_n", w.B(BOXX + 1.6, 2.1, z0), r)
    anchor("box_num_s", w.B(BOXX + 1.6, 2.1, z1), r)
    for nme, hz, s in (("cr_doorL", z0 + 0.1, 1), ("cr_doorR", z1 - 0.1, -1)):
        q = HDPart(nme + "_m", seed=6341)
        a, c = sorted((hz, s * -0.006))
        w.box(q, x0 - 0.05, a, x0 - 0.005, c, 0.15, BH - 0.13, WHITE, PAINT)
        for k in range(4):
            za, zb = hz + s * (0.12 + k * 0.25), hz + s * (0.24 + k * 0.25)
            w.box(q, x0 - 0.068, min(za, zb), x0 - 0.05, max(za, zb), 0.3, BH - 0.28, WHITE, PAINT, jitter=0.0)
        for zz in (0.45, 0.9):                                                                                         # locking bars, keepers, handles
            z = hz + s * zz
            w.cyl(q, x0 - 0.1, z, 0.12, 0.02, BH - 0.22, STEEL, METAL, segs=8)
            for y in (0.4, 1.2, 2.0):
                w.box(q, x0 - 0.13, z - 0.05, x0 - 0.05, z + 0.05, y, y + 0.05, STEEL, METAL)
            w.box(q, x0 - 0.13, min(z, z + s * 0.26), x0 - 0.105, max(z, z + s * 0.26), 0.98, 1.02, STEEL, METAL)
        for y in (0.35, 0.95, 1.6, 2.2):
            w.box(q, x0 - 0.075, min(hz - s * 0.05, hz + s * 0.1), x0 - 0.002, max(hz - s * 0.05, hz + s * 0.1), y, y + 0.09, STEEL, METAL)
        e = anchor(nme, w.B(x0 - 0.03, 0.0, hz), r)
        w.under(q, mats, e, (x0 - 0.03, 0.0, hz))

    # ================================================================================= the flat wagon
    f = HDPart("cr_wagon", seed=6351)
    a, c = WAGX - 3.2, WAGX + 3.2
    w.box(f, a + 0.1, -1.12, c - 0.1, 1.12, 0.9, 1.0, DARK, PAINT)
    w.box(f, a + 0.14, -1.06, c - 0.14, 1.06, 1.0, 1.02, WOOD, PAINT, jitter=0.05)
    for z in (-1.12, 1.02):
        w.box(f, a + 0.05, z, c - 0.05, z + 0.1, 0.7, 1.02, "#5b3a2c", PAINT)
        for x in np.linspace(a + 0.5, c - 0.5, 6):
            w.box(f, x - 0.03, z - 0.012 if z < 0 else z + 0.1, x + 0.03, z if z < 0 else z + 0.112, 0.74, 0.98, "#44291f", PAINT, jitter=0.0)
    for x in (a + 0.02, c - 0.14):
        w.box(f, x, -1.12, x + 0.12, 1.12, 0.66, 1.0, "#5b3a2c", PAINT)
    for s in (-1, 1):
        e = WAGX + s * 3.2
        for z in (-0.85, 0.85):                                                                                        # buffers
            w.xcyl(f, min(e, e + s * 0.18), max(e, e + s * 0.18), 0.86, z, 0.07, STEEL, METAL, segs=10)
            w.xcyl(f, min(e + s * 0.18, e + s * 0.21), max(e + s * 0.18, e + s * 0.21), 0.86, z, 0.17, DARK, METAL, segs=16)
        w.box(f, min(e, e + s * 0.16), -0.05, max(e, e + s * 0.16), 0.05, 0.76, 0.86, DARK, METAL)
        bx = WAGX + s * 2.05                                                                                           # a bogie: frame, wheels, springs
        for z in (-0.82, 0.76):
            w.box(f, bx - 0.85, z, bx + 0.85, z + 0.06, 0.38, 0.56, DARK, METAL)
            w.box(f, bx - 0.2, z, bx + 0.2, z + 0.06, 0.56, 0.72, DARK, METAL)
        for k in (-0.6, 0.6):
            w.zcyl(f, bx + k, 0.36, -0.74, -0.64, 0.36, STEEL, METAL, segs=20)
            w.zcyl(f, bx + k, 0.36, 0.64, 0.74, 0.36, STEEL, METAL, segs=20)
            w.zcyl(f, bx + k, 0.36, -0.64, 0.64, 0.06, DARK, METAL, segs=8)
        for z in (-1.0, 1.0):
            w.box(f, WAGX + s * 2.92 - 0.09, z - 0.09, WAGX + s * 2.92 + 0.09, z + 0.09, 1.02, 1.05, STEEL, METAL)      # twist locks
    w.box(f, WAGX - 0.9, -0.55, WAGX + 0.7, 0.55, 0.5, 0.66, DARK, METAL)
    f.to_object(mats, parent=r)

    meta = {
        "kind": "building", "budget_kib": 390,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.02, "grain": 0.35,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    meta["renders"] = shots("crane_hd", mats, meta, [("", ())], YEL)
    return r, meta
