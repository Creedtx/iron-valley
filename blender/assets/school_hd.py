"""The Trust School, HD (Level 14, build 0.77; plans/trust_plan.png, approved 26 Dec 2026; plans/trust14_spec.md).

A village school of the same family as the Trust's other houses: red brick with cream bands, stone corners, slate, two gables towards
the garden (one for each classroom) and an open bell turret between them. Inside: a cloakroom behind the front door with pegs and small
coats, two classrooms whose blackboards hang on the north wall, so that the camera can read them, an upright piano, a nature table.
Rectangles are the plan's, in world metres. The game places every piece of this file at world (45, 34), like the lodge.

Nodes: ts_base, ts_lit (lamps), ts_south (the wall towards the camera; fades), ts_roof (fades), ts_bell (the bell: the game swings it
about ts_pivot). The desks and what stands in the yard are in class_hd.py.
Anchors: ts_boardw, ts_boarde (the blackboards), ts_picture (a child's drawing), ts_name (over the front door), ts_smoke, ts_pivot, ts_clock.
"""
import numpy as np

from assets.hosp_hd import ball
from assets.trust_hd import (BR, BRASS, CREAM, DARK, GREEN, GREEN_D, SLATE, STEEL, STONE, STONE_D, T, WHITE, WOOD, WOOD_D, bx, chair, desk, hip, papers, w)
from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, flag_materials, flags, shots

SC = (78.0, 30.4, 91.4, 38.0)
HT, CEIL, PT = 3.3, 3.05, 0.05
LX0, LX1, LZ, MX = 83.4, 86.0, 32.9, 84.7                    # the cloakroom's walls, and the wall between the classrooms
DOOR, DZ = (84.1, 85.3), (31.6, 32.4)                        # the front door; the doors from the cloakroom into the classrooms
BOARDW, BOARDE = (79.75, 82.65), (86.55, 89.45)
PLASTER, DADO, DADO_L, SLATEB = "#efe6cd", "#8fae93", "#5f7f69", "#25382f"
OAK = ("#b58a55", "#ab7f4a", "#bd935f", "#b0854f")
BAND = "#d9c59a"


def wallp(p, axis, at, a, b, door=None):
    """an inner wall: cream plaster, green to a child's shoulder, a dark line between; door: a gap with a white frame"""
    def seg(u0, u1, y0, y1, col, t=PT):
        bx(p, *((u0, at - t, u1, at + t) if axis == "x" else (at - t, u0, at + t, u1)), y0, y1, col, jitter=0.01)
    for u0, u1 in (((a, door[0]), (door[1], b)) if door else ((a, b),)):
        seg(u0, u1, 0.03, CEIL, PLASTER)
        seg(u0, u1, 0.03, 1.05, DADO, PT + 0.012)
        seg(u0, u1, 1.05, 1.1, DADO_L, PT + 0.018)
        seg(u0, u1, 0.03, 0.14, WOOD_D, PT + 0.02)
    if door:
        seg(door[0], door[1], 2.05, CEIL, PLASTER)
        for e in door:
            seg(e - 0.04, e + 0.04, 0.03, 2.08, WHITE, PT + 0.024)
        seg(door[0], door[1], 2.02, 2.1, WHITE, PT + 0.024)


def coat(p, x, z, y, col):
    """a child's coat on its peg, against the north wall"""
    w.beam(p, (x, y + 0.02, z), (x, y + 0.05, z + 0.09), 0.02, BRASS, METAL)
    bx(p, x - 0.075, z + 0.02, x + 0.075, z + 0.1, y - 0.42, y, col, bevel=0.03)
    for s in (-1, 1):
        w.beam(p, (x + s * 0.07, y - 0.03, z + 0.06), (x + s * 0.095, y - 0.32, z + 0.07), 0.05, col, PAINT)


def books(p, x0, x1, z, y, n, seed):
    c = ("#a33a2c", "#3f6b52", "#c79a3a", "#34586f", "#7d5a8a", "#8a5a32", "#d2b48a")
    s = (x1 - x0) / n
    for k in range(n):
        h = 0.17 + 0.05 * ((k * 5 + seed) % 4) / 3
        bx(p, x0 + k * s + 0.004, z, x0 + (k + 1) * s - 0.004, z + 0.15, y, y + h, c[(k * 3 + seed) % 7], jitter=0.04)


def build(mats):
    mats = flag_materials(mats)
    r = root("school_hd")
    names = ("ts_base", "ts_lit", "ts_south", "ts_roof", "ts_bell")
    P = {n: HDPart(n, seed=9100 + i) for i, n in enumerate(names)}
    p, lit, south, roof, bell = (P[n] for n in names)
    x0, z0, x1, z1 = SC

    # ============================================================================ the shell: brick with two cream bands, stone corners, three tall windows to each classroom
    tall = [(79.3, 80.4), (80.85, 81.95), (82.4, 83.5), (85.9, 87.0), (87.45, 88.55), (89.0, 90.1)]
    wins = [("S", a, b, 0.95, 2.8, 2) for a, b in tall]
    wins += [("W", 32.6, 33.9, 0.95, 2.7, 2), ("W", 35.0, 36.3, 0.95, 2.7, 2), ("E", 32.9, 34.2, 0.95, 2.7, 2), ("E", 35.3, 36.6, 0.95, 2.7, 2)]
    H.hall(w, p, south, roof, SC, HT, BR, doors=[("N", *DOOR, 2.3)], windows=wins, roof_kind="none", y_floor=0.03)
    for q, zc in ((p, z0), (south, z1)):
        s = -1 if zc == z0 else 1
        for xc, e in ((x0, -1), (x1, 1)):
            for k in range(10):
                a = 0.4 if k % 2 else 0.25
                bx(q, xc - (0 if e < 0 else a), zc - (0.02 if s > 0 else 0.035), xc + (a if e < 0 else 0.03), zc + (0.035 if s > 0 else 0.02), 0.34 + k * 0.295, 0.6 + k * 0.295, STONE, bevel=0.01, jitter=0.05)
    edges = [x0] + [v for ab in tall for v in ab] + [x1]
    for y0, y1 in ((0.78, 0.9), (2.86, 2.98)):
        bx(south, x0, z1, x1, z1 + 0.03, y0, y1, BAND, bevel=0.006)
    for a, b in zip(edges[0::2], edges[1::2]):
        bx(south, a + 0.02, z1, b - 0.02, z1 + 0.022, 1.86, 1.96, BAND, bevel=0.004)
    for e0, e1 in ((DOOR[0] - 0.18, DOOR[0]), (DOOR[1], DOOR[1] + 0.18)):
        bx(p, e0, z0 - 0.05, e1, z0 + 0.02, 0.0, 2.3, STONE, bevel=0.01)
    bx(p, DOOR[0] - 0.28, z0 - 0.1, DOOR[1] + 0.28, z0 + 0.02, 2.3, 2.56, STONE, bevel=0.015)
    for x, s in ((DOOR[0], 1), (DOOR[1], -1)):                                                                                     # two green leaves, folded back
        bx(p, min(x, x + s * 0.045), z0 + T, max(x, x + s * 0.045), z0 + T + 0.56, 0.06, 2.24, GREEN, bevel=0.01)
        w.box(p, min(x + s * 0.045, x + s * 0.09), z0 + T + 0.47, max(x + s * 0.045, x + s * 0.09), z0 + T + 0.51, 0.8, 1.05, BRASS, METAL)

    # ============================================================================ the rooms
    ix0, iz0, ix1, iz1 = x0 + T, z0 + T, x1 - T, z1 - T
    wallp(p, "z", LX0, iz0, LZ, DZ)
    wallp(p, "z", LX1, iz0, LZ, DZ)
    wallp(p, "x", LZ, LX0, LX1)
    wallp(p, "z", MX, LZ, iz1)
    for y0, y1, c, t in ((0.03, 1.05, DADO, 0.014), (1.05, 1.1, DADO_L, 0.02), (0.03, 0.14, WOOD_D, 0.022)):                          # the outer walls inside: green below, a line, skirting
        for q0, q1 in ((ix0, LX0 - PT), (LX1 + PT, ix1)):
            bx(p, q0, iz0, q1, iz0 + t, y0, y1, c, jitter=0.0)
        for q0, q1 in ((ix0, MX - PT), (MX + PT, ix1)):
            bx(south, q0, iz1 - t, q1, iz1, y0, min(y1, 0.94), c, jitter=0.0) if y0 < 0.94 else None
        for zz in ((iz0, 32.55), (33.95, 34.95), (36.35, iz1)):
            bx(p, ix0, zz[0], ix0 + t, zz[1], y0, y1, c, jitter=0.0)
        for zz in ((iz0, 32.85), (34.25, 35.25), (36.65, iz1)):
            bx(p, ix1 - t, zz[0], ix1, zz[1], y0, y1, c, jitter=0.0)
    for z_0, z_1 in ((iz0, 32.55), (33.95, 34.95), (36.35, iz1)):                                                                        # the west wall is plastered like the others, round its two windows
        bx(p, ix0, z_0, ix0 + 0.01, z_1, 1.1, HT - 0.02, PLASTER, jitter=0.0)
    for z_0, z_1 in ((32.55, 33.95), (34.95, 36.35)):
        bx(p, ix0, z_0, ix0 + 0.01, z_1, 2.78, HT - 0.02, PLASTER, jitter=0.0)
        bx(p, ix0, z_0, ix0 + 0.014, z_1, 0.03, 0.88, DADO, jitter=0.0)
    for q0, q1, off in ((ix0, MX - PT, 0), (MX + PT, ix1, 2)):                                                                          # oak boards, waxed
        n = 16
        for i in range(n):
            a = iz0 + (iz1 - iz0) * i / n
            cut = q0 + (q1 - q0) * (0.3 + 0.4 * ((i * 5 + off) % 7) / 6)
            for u0, u1, c in ((q0, cut, i), (cut, q1, i + 2)):
                bx(p, u0, a, u1, a + (iz1 - iz0) / n, 0.03, 0.036, OAK[(c + off) % 4], jitter=0.03)
    nx, nz = 6, 5                                                                                                                      # the cloakroom: red and cream tiles
    for i in range(nx):
        for j in range(nz):
            a, b = LX0 + PT + (LX1 - LX0 - 2 * PT) * i / nx, iz0 + (LZ - PT - iz0) * j / nz
            bx(p, a, b, a + (LX1 - LX0 - 2 * PT) / nx, b + (LZ - PT - iz0) / nz, 0.036, 0.042, "#a4583f" if (i + j) % 2 else "#e2d3ae", jitter=0.02)

    # ---- the blackboards: green slate in an oak frame, a ledge with chalk and a duster; the game draws the lesson on them
    for a, b in (BOARDW, BOARDE):
        bx(p, a, iz0 + 0.014, b, iz0 + 0.05, 1.0, 2.3, WOOD, bevel=0.012)
        bx(p, a + 0.07, iz0 + 0.05, b - 0.07, iz0 + 0.056, 1.07, 2.23, SLATEB, jitter=0.0)
        bx(p, a, iz0 + 0.05, b, iz0 + 0.15, 0.97, 1.0, WOOD_D)
        for k, c in enumerate((WHITE, "#e8c95a", "#e39a9a", WHITE)):
            bx(p, a + 0.5 + k * 0.11, iz0 + 0.09, a + 0.57 + k * 0.11, iz0 + 0.105, 1.0, 1.015, c, jitter=0.0)
        bx(p, b - 0.62, iz0 + 0.07, b - 0.46, iz0 + 0.125, 1.0, 1.045, WOOD, bevel=0.008)

    # ---- the older ones (west): Mr. Alder's desk with a globe, a bookcase, the board for drawings
    desk(p, 80.6, 31.78, 81.8, 32.36, "s", GREEN)
    papers(p, 81.15, 32.06, 5)
    papers(p, 81.5, 32.1, 3, col="#dfe9e2")
    w.cyl(p, 80.8, 32.02, 0.776, 0.075, 0.02, WOOD_D, PAINT, segs=14)
    w.cyl(p, 80.8, 32.02, 0.79, 0.012, 0.09, BRASS, METAL, segs=8)
    ball(p, 80.8, 0.985, 32.02, 0.125, "#4f86a6", segs=(16, 11))
    for u, v, q, s in ((0.05, 1.03, 0.085, 0.07), (-0.06, 0.97, 0.09, 0.055), (0.02, 0.92, 0.1, 0.045), (-0.03, 1.06, 0.06, 0.05)):
        ball(p, 80.8 + u, v, 32.02 + q, s, "#8fa65a", segs=(8, 6), scale=(1, 0.9, 0.55))
    ball(p, 81.68, 0.815, 32.22, 0.04, "#b8342a", segs=(8, 6))                                                                         # somebody brought him an apple
    bx(p, 78.3, iz0 + 0.02, 79.55, iz0 + 0.3, 0.03, 1.5, WOOD_D, bevel=0.012)
    for k in range(3):
        y = 0.12 + k * 0.45
        bx(p, 78.36, iz0 + 0.28, 79.49, iz0 + 0.302, y, y + 0.38, "#3a2516", jitter=0.0)
        books(p, 78.4, 79.45, iz0 + 0.17, y + 0.01, 13, k * 3 + 1)
    w.cyl(p, 78.55, iz0 + 0.16, 1.5, 0.07, 0.14, "#a8603f", PAINT, segs=12, radius2=0.09)
    for k in range(7):
        t = k * 0.9
        H.slab(w, p, (78.55, 1.62, iz0 + 0.18), (78.55 + np.cos(t) * 0.2, 1.84 + (k % 3) * 0.05, iz0 + 0.18 + abs(np.sin(t)) * 0.14), 0.07, 0.01, ("#3f6a30", "#4a7638", "#35592a")[k % 3], PAINT, "x")
    bx(p, 79.0, iz0 + 0.06, 79.42, iz0 + 0.26, 1.5, 1.62, "#d9c59a", bevel=0.01)
    bx(p, 82.72, iz0 + 0.014, 83.32, iz0 + 0.04, 1.28, 2.1, WOOD, bevel=0.01)
    bx(p, 82.76, iz0 + 0.04, 83.28, iz0 + 0.046, 1.32, 2.06, "#b08d5c", jitter=0.03)
    w.cyl(p, 79.95, 32.3, 0.03, 0.13, 0.3, "#8b8f8c", METAL, segs=12, radius2=0.16)                                                       # the paper basket

    # ---- the younger ones (east): Miss Penhale's table, the piano, the nature table, an abacus
    desk(p, 87.4, 31.78, 88.6, 32.36, "s", "#8a4a5e")
    papers(p, 87.75, 32.06, 4)
    w.cyl(p, 88.35, 32.05, 0.776, 0.045, 0.13, "#7fa8c0", PAINT, segs=10)
    for k in range(6):
        ball(p, 88.35 + np.cos(k * 1.1) * 0.06, 0.97 + (k % 2) * 0.045, 32.05 + np.sin(k * 1.1) * 0.06, 0.038, ("#e3b23c", "#f0ead8", "#7d5a8a")[k % 3], segs=(6, 4))
    a, b, q = 89.75, 91.08, iz0 + 0.02
    bx(p, a, q, b, q + 0.3, 0.05, 1.2, "#4a2c1c", bevel=0.015)
    bx(p, a - 0.02, q - 0.0, b + 0.02, q + 0.33, 1.2, 1.235, "#5a3622", bevel=0.01)
    bx(p, a, q + 0.3, b, q + 0.56, 0.62, 0.72, "#4a2c1c", bevel=0.012)
    bx(p, a + 0.05, q + 0.36, b - 0.05, q + 0.54, 0.72, 0.735, WHITE, jitter=0.0)
    for k in range(24):
        if k % 7 not in (2, 6):
            u = a + 0.08 + k * (b - a - 0.14) / 24
            bx(p, u, q + 0.36, u + 0.026, q + 0.47, 0.735, 0.75, DARK, jitter=0.0)
    for x in (a + 0.04, b - 0.04):
        bx(p, x - 0.035, q + 0.46, x + 0.035, q + 0.54, 0.03, 0.62, "#4a2c1c")
    for x in (a + 0.3, b - 0.3):
        w.beam(p, (x, 0.95, q + 0.3), (x, 1.0, q + 0.4), 0.02, BRASS, METAL)
    for s in (-1, 1):                                                                                                                      # music on its stand
        bx(p, (a + b) / 2 + (0.005 if s > 0 else -0.19), q + 0.3, (a + b) / 2 + (0.19 if s > 0 else -0.005), q + 0.315, 0.86, 1.12, "#efe9da", jitter=0.0)
    w.cyl(p, (a + b) / 2, q + 0.9, 0.03, 0.03, 0.42, WOOD_D, PAINT, segs=8)
    w.cyl(p, (a + b) / 2, q + 0.9, 0.42, 0.18, 0.06, "#8a4a5e", PAINT, segs=16)
    bx(p, ix1 - 0.5, 34.35, ix1 - 0.03, 35.95, 0.6, 0.64, WOOD, bevel=0.01)                                                              # the nature table: a jar of tadpoles, shells, a nest, a plant
    for x in (ix1 - 0.45, ix1 - 0.08):
        for zz in (34.42, 35.88):
            bx(p, x - 0.025, zz - 0.025, x + 0.025, zz + 0.025, 0.03, 0.6, WOOD_D)
    w.cyl(p, ix1 - 0.24, 34.6, 0.64, 0.085, 0.2, "#9cc3c0", PAINT, segs=14)
    w.cyl(p, ix1 - 0.24, 34.6, 0.835, 0.08, 0.012, "#5f8f8a", PAINT, segs=14)
    for k in range(5):
        ball(p, ix1 - 0.38 + (k % 3) * 0.1, 0.665, 34.88 + (k // 3) * 0.1, 0.035, ("#e9d9bf", "#d8b49a", "#f1ead8")[k % 3], segs=(7, 5), scale=(1.2, 0.7, 0.9))
    w.cyl(p, ix1 - 0.26, 35.25, 0.64, 0.09, 0.06, "#7a5a36", PAINT, segs=12, radius2=0.12)
    for k in range(3):
        ball(p, ix1 - 0.26 + np.cos(k * 2.1) * 0.035, 0.71, 35.25 + np.sin(k * 2.1) * 0.035, 0.03, "#a9cfd0", segs=(7, 5))
    w.cyl(p, ix1 - 0.25, 35.66, 0.64, 0.09, 0.14, "#a8603f", PAINT, segs=12, radius2=0.115)
    for k in range(9):
        t = k * 0.7
        H.slab(w, p, (ix1 - 0.25, 0.78, 35.66), (ix1 - 0.25 + np.cos(t) * 0.17, 1.02 + (k % 3) * 0.08, 35.66 + np.sin(t) * 0.17), 0.07, 0.01, ("#3f6a30", "#4a7638", "#35592a")[k % 3], PAINT, "x")
    # ---- the cloakroom: small coats on their pegs, each side of the front door, boots under them
    for q0, cols in ((83.52, ("#a33a2c", "#34586f", "#c79a3a")), (85.44, ("#3f6b52", "#8a4a5e", "#c0592a"))):
        bx(p, q0 - 0.04, iz0 + 0.012, q0 + 0.46, iz0 + 0.035, 1.24, 1.34, WOOD, jitter=0.02)
        for k, c in enumerate(cols):
            coat(p, q0 + 0.05 + k * 0.17, iz0 + 0.03, 1.27, c)
            for s in (-0.03, 0.035):
                bx(p, q0 + 0.05 + k * 0.17 + s - 0.022, iz0 + 0.06, q0 + 0.05 + k * 0.17 + s + 0.022, iz0 + 0.2, 0.042, 0.15, DARK if k % 2 else "#3f5a46", bevel=0.01)
    # ---- white glass globes on brass rods over the desks, radiators under the side windows
    for x in (80.45, 82.35, 86.7, 88.6):
        for zz in (33.6, 36.0):
            w.cyl(roof, x, zz, 2.72, 0.012, 0.4, BRASS, METAL, segs=6)
            w.cyl(lit, x, zz, 2.6, 0.13, 0.15, "lamp", LAMP, segs=14, radius2=0.09)
    for xx, s, zz in ((ix0, 1, (32.75, 33.75)), (ix0, 1, (35.15, 36.15)), (ix1, -1, (33.05, 34.05))):
        for k in range(9):
            q = zz[0] + (zz[1] - zz[0]) * k / 8
            bx(p, min(xx + s * 0.03, xx + s * 0.11), q - 0.045, max(xx + s * 0.03, xx + s * 0.11), q + 0.045, 0.14, 0.74, CREAM, METAL, bevel=0.015)

    # ============================================================================ the roof: slate, a gable over each classroom's windows, a chimney, the bell turret
    hy, rise = HT + 0.09, 2.0
    hip(roof, SC, hy, rise, 0.36)
    for gx in (81.4, 88.0):
        gw, gr = 1.95, 1.7
        H.gable_end(w, roof, (gx - gw, z0, gx + gw, z1), hy, gr, z1 + 0.34, 1, BR, axis="z")
        for s in (-1, 1):
            for i in range(8):
                u, v = i / 8, (i + 1) / 8
                H.slab(w, roof, (gx + s * (gw + 0.16) * (1 - u), hy - 0.02 + (gr + 0.12) * u + 0.03, 36.62), (gx + s * (gw + 0.16) * (1 - v), hy - 0.02 + (gr + 0.12) * v, 36.62), 3.6, 0.05, (SLATE, "#525a63", "#616a72")[i % 3], PAINT, "z")
            w.beam(roof, (gx + s * (gw + 0.12), hy + 0.04, z1 + 0.38), (gx, hy + gr + 0.14, z1 + 0.38), 0.15, WHITE, PAINT)
        w.beam(roof, (gx, hy + gr + 0.17, z1 + 0.44), (gx, hy + gr + 0.17, 34.9), 0.12, "#474e55", PAINT)
        bx(roof, gx - 0.48, z1 + 0.33, gx + 0.48, z1 + 0.4, hy + 0.28, hy + 0.98, STONE, bevel=0.012)                                         # a little window with a white cross in each
        bx(roof, gx - 0.38, z1 + 0.4, gx + 0.38, z1 + 0.41, hy + 0.36, hy + 0.9, "#8fb0b8", jitter=0.0)
        w.beam(roof, (gx, hy + 0.36, z1 + 0.415), (gx, hy + 0.9, z1 + 0.415), 0.035, WHITE, PAINT)
        w.beam(roof, (gx - 0.38, hy + 0.63, z1 + 0.415), (gx + 0.38, hy + 0.63, z1 + 0.415), 0.035, WHITE, PAINT)
    cx, cz = 79.6, 33.2
    bx(roof, cx - 0.34, cz - 0.3, cx + 0.34, cz + 0.3, hy + 0.05, hy + 2.3, BR, BRICK)
    for y in (hy + 1.95, hy + 2.23):
        bx(roof, cx - 0.4, cz - 0.36, cx + 0.4, cz + 0.36, y, y + 0.1, STONE, bevel=0.015)
    w.cyl(roof, cx, cz, hy + 2.33, 0.11, 0.3, "#a8603f", PAINT, segs=12, radius2=0.09)
    tx, tz, ty = 84.7, 34.6, hy + rise - 0.42                                                                                                # the turret: open on four posts, a copper hat, a weathercock
    bx(roof, tx - 0.55, tz - 0.55, tx + 0.55, tz + 0.55, ty - 0.1, ty + 0.42, WHITE, bevel=0.015)
    bx(roof, tx - 0.62, tz - 0.62, tx + 0.62, tz + 0.62, ty + 0.42, ty + 0.5, STONE, bevel=0.012)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(roof, tx + sx * 0.44 - 0.06, tz + sz * 0.44 - 0.06, tx + sx * 0.44 + 0.06, tz + sz * 0.44 + 0.06, ty + 0.5, ty + 1.55, WHITE, bevel=0.01)
    for a0, a1 in (((-0.44, -0.44), (0.44, -0.44)), ((-0.44, 0.44), (0.44, 0.44)), ((-0.44, -0.44), (-0.44, 0.44)), ((0.44, -0.44), (0.44, 0.44))):
        w.beam(roof, (tx + a0[0], ty + 1.5, tz + a0[1]), (tx + a1[0], ty + 1.5, tz + a1[1]), 0.12, WHITE, PAINT)
        w.beam(roof, (tx + a0[0], ty + 0.72, tz + a0[1]), (tx + a1[0], ty + 0.72, tz + a1[1]), 0.05, WHITE, PAINT)
    bx(roof, tx - 0.66, tz - 0.66, tx + 0.66, tz + 0.66, ty + 1.56, ty + 1.65, STONE, bevel=0.012)
    w.cyl(roof, tx, tz, ty + 1.65, 0.86, 0.62, "#6f9a86", PAINT, segs=4, radius2=0.1, rot=(0, 0, np.pi / 4), smooth=False)
    vy = ty + 2.24
    w.cyl(roof, tx, tz, vy, 0.018, 0.62, BRASS, METAL, segs=8)
    w.beam(roof, (tx - 0.32, vy + 0.36, tz), (tx + 0.32, vy + 0.36, tz), 0.024, BRASS, METAL)
    ball(roof, tx, vy + 0.7, tz, 0.1, BRASS, segs=(9, 6), scale=(1.4, 0.8, 0.5))                                                                # a cock, naturally: first up in the morning
    ball(roof, tx + 0.14, vy + 0.8, tz, 0.055, BRASS, segs=(8, 5))
    for k in range(3):
        w.beam(roof, (tx - 0.1, vy + 0.72, tz), (tx - 0.26, vy + 0.78 + k * 0.07, tz), 0.028, BRASS, METAL)
    by = ty + 1.4                                                                                                                                # the bell, on its own: the game swings it
    w.beam(bell, (tx - 0.4, by, tz), (tx + 0.4, by, tz), 0.05, WOOD_D, PAINT)
    w.cyl(bell, tx, tz, by - 0.14, 0.05, 0.12, BRASS, METAL, segs=10)
    w.cyl(bell, tx, tz, by - 0.3, 0.17, 0.17, BRASS, METAL, segs=18, radius2=0.09)
    w.cyl(bell, tx, tz, by - 0.46, 0.26, 0.16, BRASS, METAL, segs=18, radius2=0.17)
    ball(bell, tx, by - 0.49, tz, 0.045, DARK, segs=(8, 6))

    for n_ in names:
        if n_ != "ts_bell":
            w.seen(P[n_])
        P[n_].to_object(mats, parent=r)
    for nme, at in (("ts_boardw", ((BOARDW[0] + BOARDW[1]) / 2, 1.65, iz0 + 0.06)), ("ts_boarde", ((BOARDE[0] + BOARDE[1]) / 2, 1.65, iz0 + 0.06)), ("ts_picture", (83.02, 1.72, iz0 + 0.05)),
                    ("ts_name", ((DOOR[0] + DOOR[1]) / 2, 2.43, z0 - 0.11)), ("ts_smoke", (cx, hy + 2.7, cz)), ("ts_pivot", (tx, by, tz))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 398,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("school_hd", mats, meta, [("", ()), ("_open", ("ts_roof", "ts_south", "ts_bell"))], GREEN)
    return r, meta
