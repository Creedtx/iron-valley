"""The Ashford Trust's dispensary and the lamps along its drive, HD (Level 10, build 0.75; plans/trust_plan.png, approved 26 Dec 2026).

The lodge's younger sister: the same red brick, stone and slate, with a white ventilator on the ridge and the doctor's red lamp on
a post by the path. Inside: a waiting room with two benches and a stove, the nurse's room (a desk, the medicine cabinet, a couch, the eye
chart) and a ward with two iron beds. The east wall is plain and free in the middle: the hospital of Level 13 joins it there.
Rectangles are the plan's, in world metres. The game places every piece of this file at world (45, 34), like the lodge.

Nodes: td_plug (the bricks in the doorway to the hospital: they go when it is built, build 0.76), td_base, td_lit (window panes and lamps: lit at dusk), td_south (the wall towards the camera; fades), td_roof (fades), td_red (the
red lamp's glass), tr_lamps (five lamp standards along the drive: they come with the late bus), tr_glow (their glass).
Anchors: td_name (over the door), td_chart (the eye chart), td_notice (the waiting room's notices), td_smoke (the chimney pot).
"""
import numpy as np

from assets.trust_hd import (BR, BRASS, CREAM, DARK, GREEN, GREEN_D, STEEL, STONE, STONE_D, T, WHITE, WOOD, WOOD_D, bx, cabinet, chair, desk, hip, lamp, papers, phone, w)
from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, flag_materials, flags, shots

D = (52.0, 30.4, 59.0, 38.0)
HT, CEIL, PT = 2.72, 2.5, 0.05
LINK = (33.75, 34.85)                                       # the doorway to the hospital, in the east wall between the two beds
PX, PZ = 56.2, 33.6                                         # the ward's wall; the wall between waiting room and nurse's room
WALL, TILE, TILE_D, LINO, SHEET, BLANKET, IRON = "#e6e3d2", "#dfe7df", "#9fb8a6", "#b9c0a8", "#f1efe8", "#8fa9b8", "#e9e7e0"
LAMPS = ((33.0, 20.4), (77.0, 20.4), (45.5, 24.9), (55.0, 24.7), (64.5, 23.2))


def wall(p, axis, at, a, b, door, ceil=CEIL):
    """a partition with a door: plaster above, washable tiles to shoulder height, a dark line between them"""
    d0, d1 = door

    def seg(u0, u1, y0, y1, col, t=PT):
        bx(p, *((u0, at - t, u1, at + t) if axis == "x" else (at - t, u0, at + t, u1)), y0, y1, col, jitter=0.01)
    for u0, u1 in ((a, d0), (d1, b)):
        seg(u0, u1, 0.03, ceil, WALL)
        seg(u0, u1, 0.03, 1.25, TILE, PT + 0.012)
        seg(u0, u1, 1.25, 1.3, TILE_D, PT + 0.018)
        seg(u0, u1, 0.03, 0.13, TILE_D, PT + 0.018)
    seg(d0, d1, 2.05, ceil, WALL)
    for e in (d0, d1):
        seg(e - 0.04, e + 0.04, 0.03, 2.08, WHITE, PT + 0.024)
    seg(d0, d1, 2.02, 2.1, WHITE, PT + 0.024)


def bed(p, x0, z0, head):
    """an iron bedstead, 0.92 x 2.0; head: 'n' or 's'"""
    x1, z1 = x0 + 0.92, z0 + 2.0
    zh, zf = (z0, z1) if head == "n" else (z1, z0)
    s = 1 if head == "n" else -1
    for z, h in ((zh, 1.12), (zf, 0.82)):
        for x in (x0 + 0.03, x1 - 0.03):
            w.cyl(p, x, z, 0.03, 0.022, h - 0.03, IRON, METAL, segs=8)
            p.sphere(w.B(x, h + 0.02, z), 0.034, BRASS, METAL, segs=(8, 6))
        for y in (h - 0.05, h - 0.42):
            w.beam(p, (x0 + 0.03, y, z), (x1 - 0.03, y, z), 0.022, IRON, METAL)
        for k in range(1, 6):
            x = x0 + 0.03 + (x1 - x0 - 0.06) * k / 6
            w.beam(p, (x, h - 0.42, z), (x, h - 0.05, z), 0.014, IRON, METAL)
    for x in (x0 + 0.03, x1 - 0.03):
        w.beam(p, (x, 0.4, z0), (x, 0.4, z1), 0.035, IRON, METAL)
    bx(p, x0 + 0.02, z0 + 0.04, x1 - 0.02, z1 - 0.04, 0.4, 0.56, SHEET, bevel=0.03)
    a, b = zh + s * 0.62, zf - s * 0.05
    bx(p, x0 - 0.005, min(a, b), x1 + 0.005, max(a, b), 0.36, 0.585, BLANKET, bevel=0.03)                                 # the blanket, tucked in; the sheet turned down over it
    c = a + s * 0.2
    bx(p, x0 - 0.01, min(a, c), x1 + 0.01, max(a, c), 0.4, 0.6, SHEET, bevel=0.025)
    a, b = zh + s * 0.08, zh + s * 0.48
    bx(p, x0 + 0.13, min(a, b), x1 - 0.13, max(a, b), 0.56, 0.68, WHITE, bevel=0.05)


def bench(p, x0, z0, x1, z1, back):
    """a waiting-room bench; back: the side its back is on (e w)"""
    bx(p, x0, z0, x1, z1, 0.4, 0.45, WOOD, bevel=0.01)
    for z in (z0 + 0.12, z1 - 0.12):
        bx(p, x0 + 0.03, z - 0.03, x1 - 0.03, z + 0.03, 0.03, 0.4, WOOD_D)
    x = x0 if back == "w" else x1 - 0.03
    for y in (0.6, 0.78):
        bx(p, x, z0 + 0.03, x + 0.03, z1 - 0.03, y, y + 0.12, WOOD, bevel=0.008)
    for z in (z0 + 0.12, z1 - 0.12):
        bx(p, x, z - 0.03, x + 0.03, z + 0.03, 0.45, 0.9, WOOD_D)


def bicycle(p, x, z):
    """the nurse's bicycle, leaning by the wall, with a basket and her bag; along x, its front wheel to the east"""
    B = "#23262a"
    for a in (-0.52, 0.52):
        w.zcyl(p, x + a, 0.33, z - 0.012, z + 0.012, 0.33, B, PAINT, segs=22)
        w.zcyl(p, x + a, 0.33, z - 0.0125, z + 0.0125, 0.295, "#7f867a", PAINT, segs=22)                                    # (the grass seen through the spokes)
        w.zcyl(p, x + a, 0.33, z - 0.03, z + 0.03, 0.035, STEEL, METAL, segs=8)
    for a, b in (((-0.52, 0.33), (-0.14, 0.3)), ((-0.52, 0.33), (-0.2, 0.78)), ((-0.14, 0.3), (-0.2, 0.88)), ((-0.14, 0.3), (0.36, 0.72)), ((-0.18, 0.55), (0.35, 0.8)), ((0.52, 0.33), (0.34, 0.98))):
        w.beam(p, (x + a[0], a[1], z), (x + b[0], b[1], z), 0.03, GREEN_D, METAL)
    bx(p, x - 0.33, z - 0.07, x - 0.08, z + 0.07, 0.88, 0.94, "#4a2a1a", bevel=0.025)
    w.beam(p, (x + 0.33, 0.99, z - 0.25), (x + 0.33, 0.99, z + 0.25), 0.024, STEEL, METAL)
    for s in (-1, 1):
        w.beam(p, (x + 0.33, 0.99, z + s * 0.25), (x + 0.18, 0.97, z + s * 0.27), 0.03, B, PAINT)
    bx(p, x + 0.4, z - 0.17, x + 0.68, z + 0.17, 0.72, 0.95, "#b08d5c", bevel=0.02)
    bx(p, x + 0.44, z - 0.13, x + 0.64, z + 0.13, 0.9, 1.05, "#2e2a28", bevel=0.03)
    bx(p, x - 0.72, z - 0.08, x - 0.32, z + 0.08, 0.68, 0.7, STEEL, METAL)


def build(mats):
    mats = flag_materials(mats)
    r = root("disp_hd")
    names = ("td_base", "td_lit", "td_south", "td_roof", "td_red", "tr_lamps", "tr_glow", "td_plug")
    P = {n: HDPart(n, seed=8600 + i) for i, n in enumerate(names)}
    p, lit, south, roof, red, lam, glow, plug = (P[n] for n in names)
    x0, z0, x1, z1 = D

    # ============================================================================ the shell: brick, stone corners, a door with a stone surround
    doors = [("N", 52.75, 53.75, 2.1), ("E", LINK[0], LINK[1], 2.1)]
    wins = [("N", 54.4, 55.8, 0.9, 2.1, 2), ("N", 57.0, 58.3, 1.0, 2.1, 2), ("W", 31.4, 32.7, 0.9, 2.1, 2), ("W", 34.9, 36.3, 1.0, 2.1, 2),
            ("S", 52.9, 55.1, 0.9, 2.1, 3), ("S", 56.7, 58.4, 1.0, 2.1, 2)]
    H.hall(w, p, south, roof, D, HT, BR, doors=doors, windows=wins, roof_kind="none", y_floor=0.03)
    for q, zc in ((p, z0), (south, z1)):
        s = -1 if zc == z0 else 1
        for xc, e in ((x0, -1), (x1, 1)):
            for k in range(8):
                a = 0.36 if k % 2 else 0.22
                bx(q, xc - (0 if e < 0 else a) - (0.03 if e < 0 else 0.0), zc - (0.02 if s > 0 else 0.03), xc + (a if e < 0 else 0.03), zc + (0.03 if s > 0 else 0.02), 0.34 + k * 0.295, 0.6 + k * 0.295, STONE, bevel=0.008)
    a, b, z = 52.75, 53.75, z0
    for e0, e1 in ((a - 0.18, a), (b, b + 0.18)):
        bx(p, e0, z - 0.05, e1, z + 0.02, 0.0, 2.1, STONE, bevel=0.01)
    bx(p, a - 0.26, z - 0.1, b + 0.26, z + 0.02, 2.1, 2.34, STONE, bevel=0.015)
    H.slab(w, p, ((a + b) / 2, 0.012, z - 1.25), ((a + b) / 2, 0.07, z), 1.3, 0.05, STONE_D, PAINT, "x")                       # a ramp, not a step: prams and chairs come here
    for x in (a - 0.13, b + 0.13):
        w.beam(p, (x, 0.85, z - 1.2), (x, 0.92, z - 0.06), 0.035, GREEN_D, METAL)
        for q in (z - 1.2, z - 0.1):
            w.cyl(p, x, q, 0.0, 0.018, 0.88, GREEN_D, METAL, segs=8)
    bx(p, b - 0.03, z + T, b + 0.02, z + T + 0.92, 0.06, 2.05, WHITE, bevel=0.01)                                             # the leaf stands open, white, with a glass pane
    bx(p, b - 0.045, z + T + 0.14, b - 0.028, z + T + 0.78, 1.1, 1.9, "#b9cdd0", jitter=0.0)
    w.box(p, b - 0.09, z + T + 0.8, b - 0.03, z + T + 0.86, 1.0, 1.04, BRASS, METAL)

    # ============================================================================ the rooms
    ix0, iz0, ix1, iz1 = x0 + T, z0 + T, x1 - T, z1 - T
    wall(p, "z", PX, iz0, iz1, (34.2, 35.0))
    wall(p, "x", PZ, ix0, PX - PT, (54.9, 55.7))
    for q0, q1, q2, q3 in ((ix0, iz0, PX - PT, PZ - PT), (ix0, PZ + PT, PX - PT, iz1), (PX + PT, iz0, ix1, iz1)):                 # linoleum, in squares
        bx(p, q0, q1, q2, q3, 0.03, 0.036, LINO, jitter=0.0)
        nx, nz = int(round((q2 - q0) / 0.5)), int(round((q3 - q1) / 0.5))
        for i in range(nx):
            for j in range(nz):
                if (i + j) % 2:
                    bx(p, q0 + (q2 - q0) * i / nx, q1 + (q3 - q1) * j / nz, q0 + (q2 - q0) * (i + 1) / nx, q1 + (q3 - q1) * (j + 1) / nz, 0.036, 0.038, "#cfd3c0", jitter=0.0)
    for q0, q1 in ((iz0, PZ - PT), (PZ + PT, iz1)):                                                                             # the outer walls' tiles
        bx(p, ix0, q0, ix0 + 0.012, q1, 0.03, 0.9, TILE, jitter=0.0)
    for q, a, b in ((p, iz0, LINK[0]), (p, LINK[1], iz1), (plug, *LINK)):
        bx(q, ix1 - 0.012, a, ix1, b, 0.03, 1.25, TILE, jitter=0.0)
        bx(q, ix1 - 0.018, a, ix1, b, 1.25, 1.3, TILE_D, jitter=0.0)
    bx(plug, ix1, LINK[0], x1, LINK[1], 0.03, 2.1, BR, BRICK)
    for e in LINK:                                                                                                             # its white frame, seen once the bricks are out
        bx(p, ix1 - 0.03, e - 0.05, x1, e + 0.05, 0.03, 2.12, WHITE)
    bx(p, ix1 - 0.03, LINK[0], x1, LINK[1], 2.06, 2.14, WHITE)
    # ---- the waiting room: two benches, a stove, a table of old papers, the scales
    bench(p, 52.23, 31.25, 52.63, 32.65, "w")
    bench(p, 55.72, 31.15, 56.12, 33.25, "e")
    w.cyl(p, 52.6, 33.15, 0.03, 0.19, 0.06, DARK, METAL, segs=16)                                                               # the stove, its pipe up through the roof
    w.cyl(p, 52.6, 33.15, 0.12, 0.15, 0.62, "#2d3133", METAL, segs=18, radius2=0.13)
    w.cyl(p, 52.6, 33.15, 0.74, 0.16, 0.04, DARK, METAL, segs=18)
    w.cyl(p, 52.6, 33.15, 0.78, 0.055, CEIL - 0.78, "#2d3133", METAL, segs=12)
    bx(lit, 52.55, 33.0, 52.65, 33.012, 0.28, 0.4, "lamp", LAMP)
    bx(p, 54.5, 30.66, 55.5, 31.06, 0.5, 0.54, WOOD, bevel=0.01)
    for x in (54.56, 55.44):
        for z in (30.72, 31.0):
            bx(p, x - 0.022, z - 0.022, x + 0.022, z + 0.022, 0.03, 0.5, WOOD_D)
    for k, c in enumerate(("#a33a2c", "#34586f", "#c79a3a", "#6d7357")):
        bx(p, 54.6 + k * 0.21, 30.74 + (k % 2) * 0.05, 54.79 + k * 0.21, 30.98 + (k % 2) * 0.04, 0.54, 0.552, c, jitter=0.02)
    bx(p, 53.95, 33.1, 54.4, 33.5, 0.03, 0.13, IRON, METAL, bevel=0.02)                                                          # the scales, with the height rule
    bx(p, 54.0, 33.13, 54.35, 33.38, 0.13, 0.145, DARK, jitter=0.0)
    w.beam(p, (54.17, 0.1, 33.45), (54.17, 1.95, 33.45), 0.04, IRON, METAL)
    w.beam(p, (53.95, 1.42, 33.42), (54.4, 1.42, 33.42), 0.03, BRASS, METAL)
    bx(p, 54.24, 33.39, 54.32, 33.45, 1.36, 1.48, DARK, METAL)
    bx(p, 56.12, 31.3, 56.15, 33.1, 1.4, 1.95, WOOD_D)                                                                            # the notices, above the bench
    # ---- the nurse's room: her desk faces the garden, the medicine cabinet, the eye chart, a basin, the couch
    desk(p, 53.1, 35.6, 54.6, 36.3, "s", GREEN)
    papers(p, 53.6, 35.95, 4)
    phone(p, 54.4, 35.9)
    lamp(p, lit, 53.3, 35.85)
    w.cyl(p, 54.0, 36.12, 0.776, 0.035, 0.12, "#7fa8c0", PAINT, segs=10)                                                          # flowers in a glass
    for k in range(5):
        p.sphere(w.B(54.0 + np.cos(k * 1.3) * 0.05, 0.96 + (k % 2) * 0.04, 36.12 + np.sin(k * 1.3) * 0.05), 0.035, ("#d24a3a", "#f0ead8", "#e3b23c")[k % 3], PAINT, segs=(6, 4))
    chair(p, 53.85, 35.2, "s", GREEN_D)
    chair(p, 53.5, 36.95, "n", GREEN_D)
    bx(p, 52.35, PZ + PT + 0.02, 53.45, 34.0, 0.03, 1.95, WHITE, METAL, bevel=0.012)                                              # the medicine cabinet: glass doors, shelves of bottles
    bx(p, 52.4, 33.995, 53.4, 34.003, 0.8, 1.88, "#5d7480", jitter=0.0)
    cols = ("#7a4a24", "#3f6b52", "#35618a", "#e8e4d8", "#a33a2c", "#c79a3a", "#7a4a24")
    for k in range(4):
        y = 0.82 + k * 0.265
        bx(p, 52.4, 33.99, 53.4, 34.03, y - 0.02, y, STEEL, METAL, jitter=0.0)
        for i in range(10):
            h = 0.11 + ((i * 3 + k * 5) % 4) * 0.025
            x = 52.455 + i * 0.099
            w.cyl(p, x, 34.018, y, 0.026, h, cols[(i * 2 + k * 3) % 7], PAINT, segs=8)
            w.cyl(p, x, 34.018, y + h, 0.013, 0.03, WHITE, PAINT, segs=6)
    for x in (52.4, 52.9):
        bx(p, x, 34.0, x + 0.5, 34.012, 0.1, 0.74, "#d9d6cb", bevel=0.008)
        w.box(p, x + (0.42 if x < 52.6 else 0.04), 34.012, x + (0.46 if x < 52.6 else 0.08), 34.03, 0.4, 0.5, BRASS, METAL)
    for x in (52.395, 52.9, 53.385):
        bx(p, x, 34.03, x + 0.02, 34.045, 0.78, 1.9, WHITE, METAL, jitter=0.0)
    bx(p, 54.05, PZ + PT + 0.012, 54.6, PZ + PT + 0.03, 1.3, 2.1, WOOD_D)                                                          # the eye chart's frame
    bx(p, ix0, 34.45, 52.66, 35.0, 0.74, 0.9, WHITE, bevel=0.03)                                                                   # the basin, its taps, a towel
    bx(p, 52.28, 34.52, 52.6, 34.93, 0.88, 0.905, "#c9d2d2", jitter=0.0)
    w.cyl(p, 52.36, 34.72, 0.1, 0.03, 0.66, STEEL, METAL, segs=8)
    for z in (34.62, 34.83):
        w.beam(p, (52.24, 1.04, z), (52.38, 1.0, z), 0.022, BRASS, METAL)
    w.beam(p, (52.24, 1.25, 35.12), (52.24, 1.25, 35.5), 0.018, STEEL, METAL)
    bx(p, 52.24, 35.16, 52.265, 35.46, 0.86, 1.26, "#9db4c0", bevel=0.008)
    bx(p, 54.3, 37.14, 56.1, 37.74, 0.58, 0.68, "#3f5a4a", bevel=0.03)                                                              # the couch: green leather, a paper sheet, a drawer under it
    bx(p, 54.3, 37.16, 54.85, 37.72, 0.68, 0.76, "#3f5a4a", bevel=0.03)
    bx(p, 54.86, 37.24, 55.95, 37.64, 0.68, 0.688, SHEET, jitter=0.0)
    for x in (54.4, 56.0):
        for z in (37.22, 37.66):
            bx(p, x - 0.025, z - 0.025, x + 0.025, z + 0.025, 0.03, 0.58, IRON, METAL)
    bx(p, 55.62, 35.45, 56.1, 36.15, 0.78, 0.8, STEEL, METAL)                                                                       # the dressing trolley
    bx(p, 55.62, 35.45, 56.1, 36.15, 0.36, 0.38, STEEL, METAL)
    for x in (55.65, 56.07):
        for z in (35.48, 36.12):
            w.cyl(p, x, z, 0.07, 0.012, 0.76, IRON, METAL, segs=6)
            p.sphere(w.B(x, 0.06, z), 0.03, DARK, PAINT, segs=(6, 4))
    for k in range(3):
        w.cyl(p, 55.75 + (k % 2) * 0.17, 35.62 + k * 0.17, 0.8, 0.06, 0.1, (WHITE, "#7fa8c0", STEEL)[k], PAINT, segs=12)
    bx(p, 55.7, 35.55, 56.02, 35.95, 0.38, 0.5, SHEET, bevel=0.02)
    # ---- the ward: two beds, a locker by each, a folding screen, a visitor's chair, a chart on each bed's foot
    bed(p, 57.8, 30.72, "n")
    bed(p, 57.8, 35.68, "s")
    for z, q in ((30.72, 33.0), (37.32, 35.4)):
        bx(p, 57.32, z, 57.7, z + 0.38, 0.03, 0.72, CREAM, bevel=0.012)
        bx(p, 57.36, z + 0.38, 57.66, z + 0.392, 0.42, 0.66, "#d5c9a8", bevel=0.006)
        w.cyl(p, 57.5, z + 0.16, 0.72, 0.035, 0.11, "#b9cdd0", PAINT, segs=10)
        lamp(p, lit, 57.62, z + 0.26, 0.72, CREAM)
    for z, s in ((32.76, 1), (35.64, -1)):
        bx(p, 58.12, z - 0.012, 58.42, z + 0.012, 0.46, 0.8, WOOD, jitter=0.0)
        bx(p, 58.15, z + 0.013, 58.39, z + 0.016, 0.49, 0.75, WHITE, jitter=0.0)
    for k in range(3):                                                                                                              # the screen, folded a little, on small feet
        xa, xb, za, zb = 57.3 + k * 0.48, 57.76 + k * 0.48, 33.22 + (k % 2) * 0.12, 33.34 - (k % 2) * 0.12
        for x, z in ((xa, za), (xb, zb)):
            w.cyl(p, x, z, 0.03, 0.016, 1.55, IRON, METAL, segs=8)
        for y in (0.2, 1.56):
            w.beam(p, (xa, y, za), (xb, y, zb), 0.022, IRON, METAL)
        for i in range(6):                                                                                                           # its cloth, in soft folds
            t0, t1 = i / 6, (i + 1) / 6
            bx(p, xa + (xb - xa) * t0, za + (zb - za) * (t0 + t1) / 2 - 0.008 - (i % 2) * 0.008, xa + (xb - xa) * t1, za + (zb - za) * (t0 + t1) / 2 + 0.008 - (i % 2) * 0.008, 0.24, 1.53, "#8fb09a" if i % 2 else "#9abba5", jitter=0.0)
    chair(p, 57.2, 32.1, "e", GREEN_D)
    cabinet(p, 56.52, 37.45, "n", IRON, 1.05)

    # ============================================================================ outside: the red lamp on its post, a bench in the sun, the nurse's bicycle
    w.cyl(p, 54.45, 29.5, 0.0, 0.1, 0.22, GREEN_D, METAL, segs=12, radius2=0.07)
    w.cyl(p, 54.45, 29.5, 0.2, 0.045, 2.2, GREEN_D, METAL, segs=12)
    w.cyl(p, 54.45, 29.5, 2.4, 0.1, 0.05, BRASS, METAL, segs=14)
    w.cyl(red, 54.45, 29.5, 2.45, 0.1, 0.3, "lamp", LAMP, segs=8, radius2=0.145)
    w.cyl(p, 54.45, 29.5, 2.75, 0.17, 0.13, GREEN_D, METAL, segs=8, radius2=0.03)
    p.sphere(w.B(54.45, 2.91, 29.5), 0.035, BRASS, METAL, segs=(8, 6))
    bicycle(p, 53.4, 38.3)
    for x in (56.6, 58.3):
        for z in (38.35, 38.6):
            bx(p, x - 0.025, z - 0.025, x + 0.025, z + 0.025, 0.0, 0.4 if z > 38.5 else 0.82, GREEN_D, METAL)
    for k in range(3):
        bx(p, 56.5, 38.36 + k * 0.095, 58.4, 38.44 + k * 0.095, 0.4, 0.435, WOOD)
    for k in range(2):
        bx(p, 56.5, 38.31, 58.4, 38.335, 0.56 + k * 0.14, 0.66 + k * 0.14, WOOD)

    # ============================================================================ the roof: slate, a chimney, a white ventilator on the ridge
    hip(roof, D, HT + 0.09, 1.55, 0.36)
    hy = HT + 0.09
    bx(roof, 52.3, 32.85, 52.92, 33.45, hy + 0.05, hy + 1.75, BR, BRICK)
    for y in (hy + 1.42, hy + 1.68):
        bx(roof, 52.24, 32.79, 52.98, 33.51, y, y + 0.1, STONE, bevel=0.015)
    w.cyl(roof, 52.61, 33.15, hy + 1.78, 0.12, 0.3, "#a8603f", PAINT, segs=14, radius2=0.1)
    tx, tz, ty = 55.5, 34.2, hy + 1.2
    bx(roof, tx - 0.42, tz - 0.42, tx + 0.42, tz + 0.42, ty, ty + 0.85, WHITE, bevel=0.015)
    for k in range(5):
        for s in (-1, 1):
            bx(roof, tx - 0.33, tz + s * 0.42 - 0.02, tx + 0.33, tz + s * 0.42 + 0.02, ty + 0.27 + k * 0.1, ty + 0.32 + k * 0.1, "#8b8f8c", jitter=0.0)
            bx(roof, tx + s * 0.42 - 0.02, tz - 0.33, tx + s * 0.42 + 0.02, tz + 0.33, ty + 0.27 + k * 0.1, ty + 0.32 + k * 0.1, "#8b8f8c", jitter=0.0)
    w.cyl(roof, tx, tz, ty + 0.85, 0.62, 0.5, "#59616a", PAINT, segs=8, radius2=0.04)
    p_ = ty + 1.34
    w.cyl(roof, tx, tz, p_, 0.016, 0.4, BRASS, METAL, segs=8)
    w.beam(roof, (tx - 0.2, p_ + 0.28, tz), (tx + 0.2, p_ + 0.28, tz), 0.022, BRASS, METAL)

    # ============================================================================ the lamps along the drive: cast iron, a ladder bar, a four-sided lantern
    for x, z in LAMPS:
        w.cyl(lam, x, z, 0.0, 0.16, 0.1, GREEN_D, METAL, segs=12)
        w.cyl(lam, x, z, 0.1, 0.12, 0.55, GREEN_D, METAL, segs=12, radius2=0.075)
        w.cyl(lam, x, z, 0.65, 0.09, 0.06, CREAM, METAL, segs=12)
        w.cyl(lam, x, z, 0.7, 0.055, 2.2, GREEN_D, METAL, segs=12, radius2=0.04)
        w.beam(lam, (x - 0.27, 2.72, z), (x + 0.27, 2.72, z), 0.028, GREEN_D, METAL)
        for s in (-1, 1):
            lam.sphere(w.B(x + s * 0.28, 2.72, z), 0.032, BRASS, METAL, segs=(8, 5))
        w.cyl(lam, x, z, 2.9, 0.13, 0.05, GREEN_D, METAL, segs=8)
        w.cyl(glow, x, z, 2.95, 0.12, 0.38, "lamp", LAMP, segs=8, radius2=0.19)
        for k in range(4):
            c, s = np.cos(k * np.pi / 2 + 0.39), np.sin(k * np.pi / 2 + 0.39)
            w.beam(lam, (x + c * 0.125, 2.95, z + s * 0.125), (x + c * 0.195, 3.33, z + s * 0.195), 0.018, GREEN_D, METAL)
        w.cyl(lam, x, z, 3.33, 0.24, 0.2, GREEN_D, METAL, segs=8, radius2=0.06)
        lam.sphere(w.B(x, 3.57, z), 0.045, BRASS, METAL, segs=(8, 6))

    for n in names:
        w.seen(P[n])
        P[n].to_object(mats, parent=r)
    for nme, at in (("td_name", (53.25, 2.22, 30.28)), ("td_chart", (54.325, 1.7, PZ + PT + 0.032)), ("td_notice", (56.118, 1.675, 32.2)), ("td_smoke", (52.61, hy + 2.15, 33.15))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 390,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("disp_hd", mats, meta, [("", ()), ("_open", ("td_roof", "td_south"))], GREEN)
    return r, meta
