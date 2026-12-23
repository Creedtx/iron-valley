"""The town square's own buildings, HD (Level 16, build 0.67; plans/level16_square.png, approved 22 Dec 2026).

The stone town hall with its clock tower, the office of the Valley Courier, the school, the row of shops, the statue of Walter
Ashford and the bandstand. The school's roof and the bandstand are town projects: each comes in two states, as the town has it
and as the works leaves it. Rectangles are plans/act4_layout.json, "square". The game places every model of the square at world
(32, 25) of the square's own scene.

Nodes: th_hall, th_lit (its windows: lit at dusk), vc_base, vc_lit, sc_base, sc_lit, sc_old (the patched roof under a tarpaulin),
sc_new (the new roof), sh_base, sh_lit, sh_roof (the shops' roof: fades when you stand close to them), st_statue,
bs_old (the round of worn grass, four pegs and a rope), bs_new (the bandstand).
Anchors: th_clockE, th_clockS (the tower's faces), th_sign, vc_sign, sc_sign, sh_sign0 .. sh_sign5, st_plate, bs_mid.
"""
import numpy as np

from ivlib import hall as H
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, World, flag_materials, flags, shots

w = World(32.0, 25.0)
STONE, STONE_D, ASHLAR, SLATE, GLASS, FRAME, DARK, BRASS, WOOD, WHITE, GREEN, RED, BRONZE, CREAM = "#c9bfa6", "#a89e86", "#d8cfb8", "#59616a", "#8fa9b2", "#e2ddcc", "#26292b", "#c79a3a", "#7a5a3a", "#e8e4d8", "#33503f", "#a33a2c", "#5b6b52", "#ddd5c0"


def win(p, lit, ax, a, b, y0, y1, at, sg, col=FRAME, bars=2, arch=False):
    """a sash window that lies on a wall: a frame, two sashes, a sill"""
    d0, d1 = sorted((at + sg * 0.005, at + sg * 0.03))
    e0, e1 = sorted((at + sg * 0.005, at + sg * 0.07))

    def bx(q, u0, u1, y, yy, c, lo, hi, mat=PAINT, **kw):
        w.box(q, *((u0, lo, u1, hi) if ax == "x" else (lo, u0, hi, u1)), y, yy, c, mat, **kw)
    bx(lit, a, b, y0, y1, GLASS, d0, d1, METAL, jitter=0.02)
    for u0, u1, y, yy in ((a - 0.06, a + 0.04, y0, y1 + 0.06), (b - 0.04, b + 0.06, y0, y1 + 0.06), (a, b, y1 - 0.02, y1 + 0.06), (a, b, (y0 + y1) / 2 - 0.03, (y0 + y1) / 2 + 0.03)):
        bx(p, u0, u1, y, yy, col, e0, e1, jitter=0.0)
    for k in range(1, bars):
        c = a + (b - a) * k / bars
        bx(p, c - 0.02, c + 0.02, y0, y1, col, e0, e1, jitter=0.0)
    s0, s1 = sorted((at, at + sg * 0.12))
    bx(p, a - 0.12, b + 0.12, y0 - 0.1, y0, STONE, s0, s1)
    bx(p, a - 0.1, b + 0.1, y1 + 0.06, y1 + 0.24, STONE, *sorted((at, at + sg * 0.05)))


def shell(p, box, h, col, mat, y0=0.0):
    x0, z0, x1, z1 = box
    w.box(p, x0, z0, x1, z1, y0, h, col, mat, jitter=0.012)


def hip(p, box, h, rise, col, over=0.35, ridge="x"):
    """a hipped slate roof as four slopes"""
    import bmesh
    x0, z0, x1, z1 = box[0] - over, box[1] - over, box[2] + over, box[3] + over
    if ridge == "x":
        k = (z1 - z0) / 2
        a, b = (x0 + k, (z0 + z1) / 2), (x1 - k, (z0 + z1) / 2)
    else:
        k = (x1 - x0) / 2
        a, b = ((x0 + x1) / 2, z0 + k), ((x0 + x1) / 2, z1 - k)
    lo = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    faces = [(lo[0], lo[1], b, a), (lo[1], lo[2], b), (lo[2], lo[3], a, b), (lo[3], lo[0], a)] if ridge == "x" else [(lo[0], lo[1], a), (lo[1], lo[2], b, a), (lo[2], lo[3], b), (lo[3], lo[0], a, b)]
    n = 7
    for f in faces:                                                                                           # each slope in courses of slates, every course a little proud of the one above
        e0, e1, top = f[0], f[1], f[2:]
        t1, t0 = (top[0], top[-1])
        for i in range(n):
            u, v = i / n, (i + 1) / n
            tmp = bmesh.new()

            def pt(q, t, y, d=0.0):
                return w.B(q[0] + (t[0] - q[0]) * y, h + rise * y + d, q[1] + (t[1] - q[1]) * y)
            vs = [tmp.verts.new(c) for c in (pt(e0, t0, u, 0.03), pt(e1, t1, u, 0.03), pt(e1, t1, v, 0.0), pt(e0, t0, v, 0.0))]
            if i == n - 1 and len(top) == 1:
                tmp.faces.new(vs[:3])
                tmp.verts.remove(vs[3])
            else:
                tmp.faces.new(vs)
            for q in tmp.faces:
                q.normal_update()
                if q.normal.z < 0:
                    q.normal_flip()
            p._merge(tmp, col if i % 2 else "#525a63", PAINT, jitter=0.03)
    w.box(p, x0, z0, x1, z1, h - 0.1, h, STONE_D, PAINT)
    w.beam(p, (a[0], h + rise + 0.03, a[1]), (b[0], h + rise + 0.03, b[1]), 0.16, "#474e55", PAINT)


def build(mats):
    mats = flag_materials(mats)
    r = root("p16town_hd")
    names = ("th_hall", "th_lit", "vc_base", "vc_lit", "sc_base", "sc_lit", "sc_old", "sc_new", "sh_base", "sh_lit", "sh_roof", "st_statue", "bs_old", "bs_new")
    P = {n: HDPart(n, seed=8800 + i) for i, n in enumerate(names)}
    # ============================================================================ the town hall: it looks east over the square, its tower in the middle of the front
    p, lit = P["th_hall"], P["th_lit"]
    x0, z0, x1, z1 = 1.0, 6.0, 11.6, 26.0
    shell(p, (x0, z0, x1, z1), 7.6, ASHLAR, PAINT)
    w.box(p, x0 - 0.1, z0 - 0.1, x1 + 0.1, z1 + 0.1, 0.0, 0.75, STONE_D, PAINT, bevel=0.04)
    for y in (3.9, 7.3):
        w.box(p, x0 - 0.12, z0 - 0.12, x1 + 0.12, z1 + 0.12, y, y + 0.28, STONE, PAINT, bevel=0.03)
    hip(p, (x0, z0, x1, z1), 7.6, 2.6, SLATE, ridge="z")
    for z in (7.0, 9.4, 11.8, 18.6, 21.0, 23.4):
        win(p, lit, "z", z, z + 1.3, 1.3, 3.2, x1, 1)
        win(p, lit, "z", z, z + 1.3, 4.7, 6.8, x1, 1)
    for x in (2.2, 4.9, 7.6):
        for y0, y1 in ((1.3, 3.2), (4.7, 6.8)):
            win(p, lit, "x", x, x + 1.4, y0, y1, z1, 1)
    for z in np.arange(6.6, 25.6, 2.38):                                                                          # pilasters
        if not 13.4 < z < 18.3:
            w.box(p, x1, z - 0.16, x1 + 0.12, z + 0.16, 0.75, 7.3, STONE, PAINT)
    tx0, tz0, tx1, tz1 = 9.0, 13.9, 13.0, 18.1                                                                    # the tower
    w.box(p, tx0, tz0, tx1, tz1, 0.0, 11.4, ASHLAR, PAINT, jitter=0.01)
    for z in (tz0, tz1):
        for x in (tx0, tx1):
            for k in range(10):
                w.box(p, x - 0.2, z - 0.2, x + 0.2, z + 0.2, 0.1 + k * 1.12, 1.12 + k * 1.12, STONE if k % 2 else STONE_D, PAINT, jitter=0.02)
    for y in (3.9, 7.6, 11.3):
        w.box(p, tx0 - 0.25, tz0 - 0.25, tx1 + 0.25, tz1 + 0.25, y, y + 0.3, STONE, PAINT, bevel=0.04)
    w.box(p, tx1 - 0.02, 14.9, tx1 + 0.06, 17.1, 0.36, 3.0, WOOD, PAINT)                                               # the great door, its steps, two lamps
    for z in (14.95, 16.02):
        w.box(p, tx1 + 0.06, z + 0.08, tx1 + 0.09, z + 0.95, 0.5, 1.5, "#5f452c", PAINT, bevel=0.02)
        w.box(p, tx1 + 0.06, z + 0.08, tx1 + 0.09, z + 0.95, 1.65, 2.85, "#5f452c", PAINT, bevel=0.02)
    w.box(p, tx1, 14.6, tx1 + 0.16, 14.9, 0.0, 3.3, STONE, PAINT)
    w.box(p, tx1, 17.1, tx1 + 0.16, 17.4, 0.0, 3.3, STONE, PAINT)
    w.box(p, tx1, 14.5, tx1 + 0.3, 17.5, 3.0, 3.35, STONE, PAINT, bevel=0.03)
    for k in range(3):
        w.box(p, tx1, 14.3 + k * 0.12, tx1 + 1.2 - k * 0.38, 17.7 - k * 0.12, 0.12 * k, 0.12 * (k + 1), STONE, PAINT, bevel=0.015)
    win(p, lit, "z", 15.3, 16.7, 4.8, 6.9, tx1, 1)
    for z in (14.65, 17.35):
        w.box(p, tx1 + 0.05, z - 0.1, tx1 + 0.3, z + 0.1, 2.3, 2.65, DARK, METAL, bevel=0.02)
    for ax, at, sg, c in (("z", tx1, 1, 16.0), ("x", tz1, 1, 11.0), ("x", tz0, -1, 11.0)):                                 # the clock's stone rounds; faces and hands are the game's
        if ax == "z":
            w.xcyl(p, at, at + 0.1, 9.5, c, 1.15, STONE, PAINT, segs=36)
            w.xcyl(p, at + 0.1, at + 0.12, 9.5, c, 0.98, WHITE, PAINT, segs=36)
        else:
            w.zcyl(p, c, 9.5, at, at + sg * 0.1, 1.15, STONE, PAINT, segs=36)
            w.zcyl(p, c, 9.5, at + sg * 0.1, at + sg * 0.12, 0.98, WHITE, PAINT, segs=36)
    for x in (tx0 + 0.35, tx1 - 0.35):                                                                              # the belfry and its copper cap
        for z in (tz0 + 0.35, tz1 - 0.35):
            w.box(p, x - 0.28, z - 0.28, x + 0.28, z + 0.28, 11.6, 13.6, STONE, PAINT, bevel=0.03)
    w.cyl(p, 11.0, 16.0, 12.1, 0.6, 0.75, BRASS, METAL, segs=24, radius2=0.28)
    w.box(p, tx0 - 0.1, tz0 - 0.1, tx1 + 0.1, tz1 + 0.1, 13.6, 13.9, STONE, PAINT, bevel=0.04)
    for k in range(6):
        q = 1.95 * (1 - k / 6) ** 0.8 + 0.12
        w.box(p, 11.0 - q, 16.0 - q, 11.0 + q, 16.0 + q, 13.9 + k * 0.38, 13.9 + (k + 1) * 0.38, "#6f9a86" if k % 2 else "#67917e", PAINT, bevel=0.03)
    w.cyl(p, 11.0, 16.0, 16.1, 0.04, 1.3, BRASS, METAL, segs=8)
    w.box(p, 11.0, 15.98, 11.55, 16.02, 17.0, 17.24, BRASS, METAL)
    # ============================================================================ the Valley Courier: brick, a big window with the presses behind it
    p, lit = P["vc_base"], P["vc_lit"]
    x0, z0, x1, z1 = 51.0, 4.0, 63.0, 14.0
    shell(p, (x0, z0, x1, z1), 7.0, "#8f5140", BRICK)
    w.box(p, x0 - 0.06, z0 - 0.06, x1 + 0.06, z1 + 0.06, 0.0, 0.5, STONE_D, PAINT)
    w.box(p, x0 - 0.1, z0 - 0.1, x1 + 0.1, z1 + 0.1, 6.7, 7.25, STONE, PAINT, bevel=0.03)
    w.box(p, x0 + 0.25, z0 + 0.25, x1 - 0.25, z1 - 0.25, 7.25, 7.27, "#4c4e4d", PAINT)
    w.box(p, x0 - 0.1, z0 - 0.1, x1 + 0.1, z0 + 0.12, 7.25, 7.7, STONE, PAINT)
    w.box(p, x0 - 0.1, z0 - 0.1, x0 + 0.12, z1 + 0.1, 7.25, 7.7, STONE, PAINT)
    w.box(p, x1 - 0.12, z0 - 0.1, x1 + 0.1, z1 + 0.1, 7.25, 7.7, STONE, PAINT)
    w.box(p, x0 - 0.1, z1 - 0.12, x1 + 0.1, z1 + 0.1, 7.25, 7.7, STONE, PAINT)
    for z in (5.2, 11.0):                                                                                         # the front looks west over the square
        win(p, lit, "z", z, z + 1.7, 4.2, 6.1, x0, -1)
        win(p, lit, "z", z, z + 1.7, 0.9, 2.9, x0, -1, bars=3)
    win(p, lit, "z", 8.0, 9.8, 4.2, 6.1, x0, -1)
    for x in (52.0, 54.8, 57.6, 60.4):
        win(p, lit, "x", x, x + 1.6, 4.2, 6.1, z1, 1)
    w.box(lit, 52.0, z1 + 0.005, 57.8, z1 + 0.03, 0.8, 3.0, GLASS, METAL)
    for x in np.linspace(52.0, 57.8, 6):
        w.box(p, x - 0.04, z1 + 0.005, x + 0.04, z1 + 0.08, 0.75, 3.05, DARK, METAL)
    w.box(p, 51.9, z1, 57.9, z1 + 0.16, 0.65, 0.78, STONE, PAINT)
    w.box(p, 59.6, z1 - 0.02, 61.0, z1 + 0.06, 0.05, 2.5, GREEN, PAINT, bevel=0.02)
    w.box(p, 59.4, z1, 61.2, z1 + 0.6, 2.6, 2.75, STONE, PAINT, bevel=0.02)
    w.box(p, x0 - 0.06, 8.2, x0 + 0.02, 9.6, 0.05, 2.5, GREEN, PAINT, bevel=0.02)
    w.box(p, x0 - 0.7, 8.0, x0, 9.8, 2.6, 2.75, STONE, PAINT, bevel=0.02)
    w.box(p, x0 - 0.14, 5.0, x0 - 0.02, 12.8, 3.2, 3.95, DARK, PAINT, bevel=0.02)                                           # the sign's board
    for z, n in ((12.4, 5), (13.0, 3)):                                                                              # bundles of tomorrow's paper by the door
        for k in range(n):
            w.box(p, 58.4, z1 + 0.15, 58.9, z1 + 0.5, 0.02 + k * 0.13, 0.13 + k * 0.13, WHITE, PAINT, jitter=0.04) if z < 13 else w.box(p, 57.98, z1 + 0.18, 58.3, z1 + 0.5, 0.02 + k * 0.13, 0.13 + k * 0.13, WHITE, PAINT, jitter=0.04)
    # ============================================================================ the school: one long room, tall windows, a bell; its roof is a project
    p, lit = P["sc_base"], P["sc_lit"]
    x0, z0, x1, z1 = 51.0, 17.0, 63.0, 28.0
    shell(p, (x0, z0, x1, z1), 4.6, "#9a6248", BRICK)
    w.box(p, x0 - 0.06, z0 - 0.06, x1 + 0.06, z1 + 0.06, 0.0, 0.45, STONE_D, PAINT)
    for z in (17.8, 20.2, 24.0, 26.0):
        win(p, lit, "z", z, z + 1.4, 1.1, 3.8, x0, -1, bars=3)
    for x in (52.2, 54.8, 57.4, 60.0):
        win(p, lit, "x", x, x + 1.6, 1.1, 3.8, z1, 1, bars=3)
    w.box(p, x0 - 0.9, 21.9, x0 + 0.02, 23.7, 0.0, 3.1, "#9a6248", BRICK)                                               # the porch
    w.box(p, x0 - 0.94, 22.25, x0 - 0.88, 23.35, 0.05, 2.4, RED, PAINT, bevel=0.02)
    H.gable_roof(w, p, (x0 - 0.9, 21.9, x0 + 0.2, 23.7), 3.1, 0.8, "#59616a", "x", over=0.12)
    for z in (17.3, 27.2):
        w.box(p, x0 - 0.5, z, x0 - 0.44, z + 0.06, 0, 0.9, DARK, METAL)
    H.gable_end(w, p, (x0, z0, x1, z1), 4.6, 2.9, x0, -1, "#9a6248", "x")
    H.gable_end(w, p, (x0, z0, x1, z1), 4.6, 2.9, x1, 1, "#9a6248", "x")
    w.xcyl(p, x0 - 0.05, x0, 6.1, 22.5, 0.5, STONE, PAINT, segs=24)                                                      # a round window in the gable
    w.xcyl(lit, x0 - 0.07, x0 - 0.05, 6.1, 22.5, 0.38, GLASS, METAL, segs=24)

    def roof(q, col, mat, patch):
        H.gable_roof(w, q, (x0, z0, x1, z1), 4.66, 3.05, col, "x", over=0.35, lights=() if patch else ((54.0, 55.6), (58.4, 60.0)))
        if patch:                                                                                             # holes under planks, a tarpaulin held by ropes and stones
            n = np.array([0, 0.875, 0.485])
            for a, z, l, d, c in ((53.4, 25.6, 1.1, 0.8, WOOD), (59.2, 24.4, 1.5, 0.7, WOOD), (57.4, 26.6, 0.9, 0.6, "#6f5a42")):
                y = 4.66 + 3.05 * (28.35 - z) / 5.85
                bx, by = w.W(a, z)
                q.box((bx, by, y + 0.09), (l, d, 0.05), c, PAINT, rot=(27.5, 0, 0), jitter=0.05)
            for k in range(6):
                z = 23.2 + k * 0.72
                y = 4.66 + 3.05 * (28.35 - z) / 5.85
                bx, by = w.W(56.2, z)
                q.box((bx, by, y + 0.1 + 0.02 * (k % 2)), (3.3, 0.84, 0.03), "#3f6f8f" if k % 2 else "#44779a", PAINT, rot=(27.5 - 2 * (k % 2), 0, 0), jitter=0.03)
            for a in (54.6, 57.8):
                w.beam(q, (a, 7.75, 22.6), (a, 4.75, 28.4), 0.03, "#c9b48a", PAINT)
            del n
        else:
            w.box(q, 56.4, 21.9, 57.6, 23.1, 7.6, 8.3, WHITE, PAINT, bevel=0.03)                                         # a new bell turret with the new roof
            for a in (56.5, 57.5):
                for b in (22.0, 23.0):
                    w.box(q, a - 0.07, b - 0.07, a + 0.07, b + 0.07, 8.3, 9.2, WHITE, PAINT)
            w.cyl(q, 57.0, 22.5, 8.5, 0.26, 0.36, BRASS, METAL, segs=18, radius2=0.12)
            for k in range(4):
                s = 0.85 - k * 0.2
                w.box(q, 57.0 - s, 22.5 - s, 57.0 + s, 22.5 + s, 9.2 + k * 0.2, 9.4 + k * 0.2, "#6f9a86", PAINT, bevel=0.02)
            w.cyl(q, 57.0, 22.5, 10.0, 0.025, 0.7, BRASS, METAL, segs=6)
    roof(P["sc_old"], "#6d6a63", PAINT, True)
    roof(P["sc_new"], "#59616a", PAINT, False)
    # ============================================================================ the shops: six fronts under one roof, looking north at the square
    p, lit = P["sh_base"], P["sh_lit"]
    x0, z0, x1, z1 = 10.0, 40.0, 54.0, 48.0
    cols = ("#8f5140", "#c9b48a", "#7f8f95", "#a86a4a", "#d8cfb8", "#8a6a5a")
    awn = (GREEN, RED, "#34586f", "#7a4a8a", "#c98a2a", "#3f6f6a")
    d = (x1 - x0) / 6
    for i in range(6):
        a, b = x0 + i * d, x0 + (i + 1) * d
        w.box(p, a, z0, b, z1, 0.0, 5.6, cols[i], BRICK if i in (0, 3) else PAINT, jitter=0.01)
        w.box(p, a - 0.1, z0 - 0.12, a + 0.1, z0 + 0.02, 0.0, 5.6, STONE, PAINT)
        w.box(lit, a + 0.5, z0 - 0.03, b - 2.1, z0 - 0.005, 0.6, 2.5, GLASS, METAL)                                      # the window with its goods, the door, the board over them
        for q in (a + 0.45, (a + b) / 2 - 0.85, b - 2.12):
            w.box(p, q, z0 - 0.08, q + 0.07, z0, 0.55, 2.55, WHITE, PAINT, jitter=0.0)
        w.box(p, a + 0.4, z0 - 0.12, b - 2.0, z0, 0.0, 0.58, awn[i], PAINT, bevel=0.02)
        w.box(p, b - 1.6, z0 - 0.06, b - 0.6, z0 + 0.0, 0.05, 2.4, awn[i], PAINT, bevel=0.02)
        w.box(p, b - 1.45, z0 - 0.075, b - 0.75, z0 - 0.06, 1.2, 2.2, GLASS, METAL)
        w.box(p, a + 0.2, z0 - 0.14, b - 0.2, z0 - 0.02, 2.7, 3.2, awn[i], PAINT, bevel=0.02)
        for k in range(9):                                                                                     # a striped blind
            c = a + 0.35 + k * (b - a - 2.35) / 9
            bx, by = w.W(c + (b - a - 2.35) / 18, z0 - 0.62)
            p.box((bx, by, 2.4), ((b - a - 2.35) / 9 - 0.005, 1.1, 0.03), awn[i] if k % 2 else WHITE, PAINT, rot=(-24, 0, 0), jitter=0.0)
        for q in (a + 1.2, b - 2.6):
            win(p, lit, "x", q, q + 1.3, 3.7, 5.1, z0, -1)
            win(p, lit, "x", q, q + 1.3, 3.5, 5.0, z1, 1)
        w.box(p, a + 2.2, z1, a + 3.2, z1 + 0.05, 0.05, 2.3, awn[(i + 2) % 6], PAINT, bevel=0.02)
        anchor(f"sh_sign{i}", w.B((a + b) / 2, 2.95, z0 - 0.15), r)
    for i, (z, y, x, c) in enumerate(((z0 - 0.5, 0.5, 18.4, "#c98a2a"), (z0 - 0.5, 0.5, 19.2, "#7f9a3e"), (z0 - 0.5, 0.5, 20.0, RED))):               # the greengrocer's boxes on the pavement
        w.box(p, x, z - 0.25, x + 0.7, z + 0.25, 0.0, y, WOOD, PAINT, bevel=0.01)
        for k in range(8):
            w.cyl(p, x + 0.12 + (k % 4) * 0.15, z - 0.1 + (k // 4) * 0.2, y, 0.07, 0.07, c, PAINT, segs=8, radius2=0.03)
    q = P["sh_roof"]
    H.gable_roof(w, q, (x0, z0, x1, z1), 5.6, 2.2, "#6d5a50", "x", over=0.3)
    H.gable_end(w, q, (x0, z0, x1, z1), 5.6, 2.05, x0, -1, cols[0], "x")
    H.gable_end(w, q, (x0, z0, x1, z1), 5.6, 2.05, x1, 1, cols[5], "x", mat=PAINT)
    for i in range(1, 6):
        a = x0 + i * d
        w.box(q, a - 0.35, 43.4, a + 0.35, 44.6, 6.6, 8.7, "#8f5140", BRICK)
        w.box(q, a - 0.42, 43.33, a + 0.42, 44.67, 8.7, 8.82, STONE, PAINT)
        for k in (-0.35, 0.05, 0.42):
            w.cyl(q, a, 44.0 + k * 0.9, 8.82, 0.12, 0.4, "#a86a4a", PAINT, segs=12, radius2=0.1)
    # ============================================================================ Walter Ashford in bronze on a stone plinth, one hand on his first crate
    p = P["st_statue"]
    cx, cz = 32.0, 22.5
    for k, (s, h0, h1) in enumerate(((1.1, 0.0, 0.18), (0.95, 0.18, 0.34), (0.72, 0.34, 1.9), (0.82, 1.9, 2.06))):
        w.box(p, cx - s, cz - s, cx + s, cz + s, h0, h1, STONE if k != 2 else ASHLAR, PAINT, bevel=0.03)
    w.box(p, cx - 0.5, cz + 0.72, cx + 0.5, cz + 0.74, 0.8, 1.45, BRONZE, METAL, bevel=0.01)
    y = 2.06
    w.box(p, cx + 0.12, cz - 0.3, cx + 0.62, cz + 0.2, y, y + 0.5, BRONZE, METAL, bevel=0.03)
    for k in range(4):
        w.box(p, cx + 0.1, cz + 0.2, cx + 0.64, cz + 0.22, y + 0.03 + k * 0.12, y + 0.11 + k * 0.12, "#66785c", METAL)
    for s in (-0.13, 0.09):
        w.cyl(p, cx - 0.16 + s, cz, y, 0.095, 0.86, BRONZE, METAL, segs=12, radius2=0.11)
        w.box(p, cx - 0.16 + s - 0.09, cz - 0.1, cx - 0.16 + s + 0.09, cz + 0.2, y, y + 0.1, BRONZE, METAL, bevel=0.03)
    w.cyl(p, cx - 0.18, cz, y + 0.8, 0.27, 0.72, BRONZE, METAL, segs=18, radius2=0.22)
    w.cyl(p, cx - 0.18, cz, y + 0.62, 0.3, 0.24, BRONZE, METAL, segs=18, radius2=0.27)
    w.tube(p, [(cx - 0.42, y + 1.44, cz), (cx - 0.52, y + 1.12, cz + 0.05), (cx - 0.4, y + 0.9, cz + 0.2)], 0.075, BRONZE, METAL, segs=9)
    w.tube(p, [(cx + 0.06, y + 1.44, cz), (cx + 0.22, y + 1.08, cz + 0.02), (cx + 0.32, y + 0.56, cz - 0.02)], 0.075, BRONZE, METAL, segs=9)
    p.sphere(w.B(cx - 0.18, y + 1.74, cz + 0.02), 0.16, BRONZE, METAL, segs=(16, 11), scale=(1, 1.05, 1.2))
    w.cyl(p, cx - 0.18, cz, y + 1.82, 0.24, 0.03, BRONZE, METAL, segs=18)
    w.cyl(p, cx - 0.18, cz, y + 1.84, 0.16, 0.13, BRONZE, METAL, segs=16, radius2=0.14)
    # ============================================================================ the bandstand: first only a round of trodden grass with pegs and a rope
    cx, cz = 43.5, 24.0
    p = P["bs_old"]
    w.cyl(p, cx, cz, 0.0, 2.3, 0.02, "#8a7d58", PAINT, segs=32)
    for k in range(8):
        a, b = k * np.pi / 4, (k + 1) * np.pi / 4
        w.cyl(p, cx + np.cos(a) * 2.35, cz + np.sin(a) * 2.35, 0.0, 0.03, 0.75, WOOD, PAINT, segs=7)
        p.hose(w.B(cx + np.cos(a) * 2.35, 0.68, cz + np.sin(a) * 2.35), w.B(cx + np.cos(b) * 2.35, 0.68, cz + np.sin(b) * 2.35), 0.1, 0.014, "#c9b48a", PAINT, n=6, segs=5)
    p = P["bs_new"]
    ang = [k * np.pi / 4 + np.pi / 8 for k in range(8)]
    for rr, h0, h1, c in ((2.6, 0.0, 0.18, STONE_D), (2.4, 0.18, 0.62, "#8f5140"), (2.48, 0.62, 0.74, STONE)):
        p.prism([(cx - w.ox + np.cos(a) * rr, -(cz - w.oz + np.sin(a) * rr)) for a in ang], h1 - h0, c, PAINT, plane="XY", offset=(h0 + h1) / 2)
    for k in range(4):
        w.box(p, cx - 0.7, cz + 2.2 + 0.24 * k, cx + 0.7, cz + 2.45 + 0.24 * k, 0.0, 0.62 - 0.155 * k, STONE, PAINT, bevel=0.015)
    for i, a in enumerate(ang):                                                                                    # eight iron columns with brackets, a rail between them, not at the steps
        x, z = cx + np.cos(a) * 2.2, cz + np.sin(a) * 2.2
        w.cyl(p, x, z, 0.74, 0.055, 2.5, GREEN, METAL, segs=12)
        for h0 in (0.74, 1.6, 3.05):
            w.cyl(p, x, z, h0, 0.09, 0.1, BRASS, METAL, segs=12)
        b = ang[(i + 1) % 8]
        X, Z = cx + np.cos(b) * 2.2, cz + np.sin(b) * 2.2
        if i != 1:
            for h0 in (0.95, 1.55):
                w.beam(p, (x, h0, z), (X, h0, Z), 0.045, WHITE, PAINT)
            for t in np.linspace(0.12, 0.88, 7):
                w.cyl(p, x + (X - x) * t, z + (Z - z) * t, 0.95, 0.014, 0.6, WHITE, PAINT, segs=5)
        w.beam(p, (x, 3.2, z), (X, 3.2, Z), 0.12, WHITE, PAINT)
        for s in (0.25, 0.75):
            w.beam(p, (x + (X - x) * (0.02 if s < 0.5 else 0.98), 2.7, z + (Z - z) * (0.02 if s < 0.5 else 0.98)), (x + (X - x) * s, 3.15, z + (Z - z) * s), 0.04, WHITE, PAINT)
        w.beam(p, (x, 3.2, z), (cx, 3.2, cz), 0.07, GREEN, METAL)
    import bmesh
    for lo, hi, h0, h1 in ((2.75, 1.5, 3.25, 4.15), (1.5, 0.5, 4.15, 4.6), (0.5, 0.02, 4.6, 5.3)):                         # a roof like an opened umbrella, green and cream
        for i, a in enumerate(ang):
            b = ang[(i + 1) % 8]
            tmp = bmesh.new()
            f = tmp.faces.new([tmp.verts.new(w.B(cx + np.cos(t) * q, h, cz + np.sin(t) * q)) for t, q, h in ((a, lo, h0), (b, lo, h0), (b, hi, h1), (a, hi, h1))])
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
            p._merge(tmp, GREEN if i % 2 else CREAM, PAINT, jitter=0.02)
    p.prism([(cx - w.ox + np.cos(a) * 2.72, -(cz - w.oz + np.sin(a) * 2.72)) for a in ang], 0.02, CREAM, PAINT, plane="XY", offset=3.24)
    w.cyl(p, cx, cz, 5.25, 0.1, 0.16, BRASS, METAL, segs=14)
    w.cyl(p, cx, cz, 5.4, 0.02, 0.6, BRASS, METAL, segs=6)
    for n in P:
        w.seen(P[n])
        P[n].to_object(mats, parent=r)
    for nme, at in (("th_clockE", (13.13, 9.5, 16.0)), ("th_clockS", (11.0, 9.5, 18.23)), ("th_sign", (13.32, 3.55, 16.0)), ("vc_sign", (50.85, 3.57, 8.9)), ("sc_sign", (50.04, 3.5, 22.8)), ("st_plate", (32.0, 1.12, 23.25)), ("bs_mid", (43.5, 0.74, 24.0))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.03, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("p16town_hd", mats, meta, [("", ("sc_old", "bs_old")), ("_before", ("sc_new", "bs_new"))], GREEN)
    return r, meta
