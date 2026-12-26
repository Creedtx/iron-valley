"""The Ashford Trust's lodge and its bus stand, HD (Level 8, build 0.74; plans/trust_plan.png, approved 26 Dec 2026).

An estate lodge on the green land east of the offices: warm red brick with stone corners and lintels, a low hipped slate roof,
a chimney over the chairman's fire and a small clock turret. Inside, four rooms: the hall with the Trust Secretary's desk, the
chairman's room (Gus Mallory's: a desk, a coal fire, a portrait of the founder), the transport office with a counter window on
the bus stand, and the Trust's meeting room with its tea corner and a WC. The stand is its own piece, because it comes with the
bus: a glazed iron canopy on four posts, a bench, a timetable board, a bus flag.
Rectangles are the plan's, in world metres. The game places every piece of this file at world (45, 34).

Nodes: tl_base, tl_lit (the window panes: lit at dusk), tl_south (the wall towards the camera; fades), tl_roof (fades), tl_stand (the bus stand: posts, bench, boards), tl_canopy
(its glass roof; fades), tr_sign (the Trust's board by the road).
Anchors: tl_name (over the door), tl_desk (the transport window's board), tl_clock (the turret's south face), tl_board (the
timetable), tl_flag (the bus flag), tl_portrait, tl_map (the valley's map in the transport office), tl_fire (the grate), tl_smoke
(the chimney pot), tr_name (the board by the road).
"""
import numpy as np

from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, World, flag_materials, flags, shots

w = World(45.0, 34.0)
BR, STONE, STONE_D, SLATE, GREEN, GREEN_D, CREAM, DARK, BRASS, WOOD, WOOD_D, WHITE = "#9a5340", "#c9bfa6", "#a89e86", "#59616a", "#33503f", "#24392c", "#e7dcc0", "#26292b", "#c79a3a", "#8a5a32", "#5a3a22", "#e8e4d8"
PLASTER, CARPET, LEATHER, OLIVE, STEEL, GLASS, RED, COPPER = "#e2d8bd", "#6e2f2a", "#4a2a1a", "#6d7357", "#8b8f8c", "#a9c0c6", "#a33a2c", "#6f9a86"
L = (40.4, 30.4, 49.6, 38.0)
T, HT, CEIL = H.T, 2.72, 2.5
PX, PZ, PT = 45.2, 34.2, 0.05                              # the two partitions, and half their thickness


def bx(p, x0, z0, x1, z1, y0, y1, col, mat=PAINT, **kw):
    kw.setdefault("jitter", 0.02)
    w.box(p, x0, z0, x1, z1, y0, y1, col, mat, **kw)


def partition(p, axis, at, a, b, door):
    d0, d1 = door

    def seg(u0, u1, y0, y1, col=PLASTER, t=PT):
        bx(p, *((u0, at - t, u1, at + t) if axis == "x" else (at - t, u0, at + t, u1)), y0, y1, col)
    seg(a, d0, 0.03, CEIL)
    seg(d1, b, 0.03, CEIL)
    seg(d0, d1, 2.05, CEIL)
    for e in (d0, d1):
        seg(e - 0.04, e + 0.04, 0.03, 2.08, WOOD_D, PT + 0.02)
    seg(d0, d1, 2.02, 2.1, WOOD_D, PT + 0.02)
    for u0, u1 in ((a, d0), (d1, b)):                                                             # skirting and a picture rail
        seg(u0, u1, 0.03, 0.15, WOOD_D, PT + 0.012)
        seg(u0, u1, 1.95, 1.99, WOOD_D, PT + 0.012)


def chair(p, x, z, face, col=LEATHER):
    """a wooden chair with a padded seat; face: where its sitter looks (n s e w)"""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
    for a in (-0.18, 0.18):
        for b in (-0.18, 0.18):
            bx(p, x + a - 0.018, z + b - 0.018, x + a + 0.018, z + b + 0.018, 0.03, 0.42, WOOD_D)
    bx(p, x - 0.21, z - 0.21, x + 0.21, z + 0.21, 0.42, 0.48, col, bevel=0.015)
    cx, cz = x - dx * 0.2, z - dz * 0.2
    hx, hz = (0.2, 0.02) if dz else (0.02, 0.2)
    bx(p, cx - hx, cz - hz, cx + hx, cz + hz, 0.62, 0.9, col, bevel=0.012)
    for s in (-1, 1):
        q = (cx + s * 0.18, cz) if dz else (cx, cz + s * 0.18)
        bx(p, q[0] - 0.018, q[1] - 0.018, q[0] + 0.018, q[1] + 0.018, 0.42, 0.92, WOOD_D)


def desk(p, x0, z0, x1, z1, front, top=LEATHER):
    """a pedestal desk; front: the side its sitter does not see ('n' or 's')"""
    bx(p, x0, z0, x1, z1, 0.72, 0.77, WOOD, bevel=0.01)
    bx(p, x0 + 0.1, z0 + 0.1, x1 - 0.1, z1 - 0.1, 0.77, 0.776, top, jitter=0.0)
    for a, b in ((x0 + 0.03, x0 + 0.45), (x1 - 0.45, x1 - 0.03)):
        bx(p, a, z0 + 0.04, b, z1 - 0.04, 0.03, 0.72, WOOD_D)
        for k in range(3):
            q = z1 - 0.04 if front == "n" else z0 + 0.04
            s = 1 if front == "n" else -1
            bx(p, a + 0.03, q, b - 0.03, q + s * 0.012, 0.08 + k * 0.21, 0.26 + k * 0.21, WOOD)
            bx(p, (a + b) / 2 - 0.04, q, (a + b) / 2 + 0.04, q + s * 0.03, 0.17 + k * 0.21, 0.185 + k * 0.21, BRASS, METAL)
    q = z0 + 0.05 if front == "n" else z1 - 0.05
    bx(p, x0 + 0.45, q - 0.012, x1 - 0.45, q + 0.012, 0.16, 0.72, WOOD_D)


def phone(p, x, z, y=0.776):
    bx(p, x - 0.09, z - 0.1, x + 0.09, z + 0.1, y, y + 0.075, DARK, bevel=0.02)
    bx(p, x - 0.11, z - 0.028, x + 0.11, z + 0.028, y + 0.075, y + 0.115, DARK, bevel=0.012)


def papers(p, x, z, n=3, y=0.776, col="#efe9da"):
    for k in range(n):
        bx(p, x - 0.14 + k * 0.018, z - 0.1, x + 0.14 + k * 0.018, z + 0.1, y + k * 0.006, y + 0.006 + k * 0.006, col, jitter=0.03)


def lamp(p, lit, x, z, y=0.776, col=GREEN):
    w.cyl(p, x, z, y, 0.07, 0.02, BRASS, METAL, segs=14)
    w.cyl(p, x, z, y, 0.012, 0.26, BRASS, METAL, segs=8)
    w.cyl(p, x, z, y + 0.24, 0.13, 0.09, col, PAINT, segs=16, radius2=0.07)
    w.cyl(lit, x, z, y + 0.232, 0.1, 0.012, "lamp", LAMP, segs=14)


def cabinet(p, x, z, face, col=OLIVE, h=1.3):
    hx, hz = (0.235, 0.3) if face in "ns" else (0.3, 0.235)
    bx(p, x - hx, z - hz, x + hx, z + hz, 0.03, h, col, METAL)
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
    for k in range(4):
        y = 0.2 + k * (h - 0.1) / 4
        cx, cz = x + dx * hx, z + dz * hz
        u, v = (0.2, 0.012) if dz else (0.012, 0.2)
        bx(p, cx - u, cz - v, cx + u, cz + v, y - 0.115, y + 0.115, col, METAL, jitter=0.05)
        u, v = (0.07, 0.03) if dz else (0.03, 0.07)
        bx(p, cx - u, cz - v, cx + u, cz + v, y - 0.012, y + 0.012, "#c9c9c4", METAL)


def hip(p, box, h, rise, over):
    """a hipped slate roof, its ridge along x, in courses"""
    import bmesh
    x0, z0, x1, z1 = box[0] - over, box[1] - over, box[2] + over, box[3] + over
    k = (z1 - z0) / 2
    a, b = (x0 + k, (z0 + z1) / 2), (x1 - k, (z0 + z1) / 2)
    lo = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    n = 11
    for f in ((lo[0], lo[1], b, a), (lo[1], lo[2], b), (lo[2], lo[3], a, b), (lo[3], lo[0], a)):
        e0, e1, t1, t0 = f[0], f[1], f[2], f[-1]
        for i in range(n):
            u, v = i / n, (i + 1) / n
            tmp = bmesh.new()

            def pt(q, t, y, d=0.0):
                return w.B(q[0] + (t[0] - q[0]) * y, h + rise * y + d, q[1] + (t[1] - q[1]) * y)
            vs = [tmp.verts.new(c) for c in (pt(e0, t0, u, 0.03), pt(e1, t1, u, 0.03), pt(e1, t1, v), pt(e0, t0, v))]
            if i == n - 1 and len(f) == 3:
                tmp.faces.new(vs[:3])
                tmp.verts.remove(vs[3])
            else:
                tmp.faces.new(vs)
            for q in tmp.faces:
                q.normal_update()
                if q.normal.z < 0:
                    q.normal_flip()
            p._merge(tmp, (SLATE, "#525a63", "#616a72")[i % 3], PAINT, jitter=0.04)
    bx(p, x0 + 0.04, z0 + 0.04, x1 - 0.04, z1 - 0.04, h - 0.04, h, STONE_D)                                    # the soffit closes it from below
    for q in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)):                         # gutters
        w.beam(p, (q[0], h - 0.02, q[1]), (q[2], h - 0.02, q[3]), 0.09, GREEN_D, METAL)
    w.beam(p, (a[0], h + rise + 0.03, a[1]), (b[0], h + rise + 0.03, b[1]), 0.14, "#474e55", PAINT)
    for c, t in ((lo[0], a), (lo[1], b), (lo[2], b), (lo[3], a)):
        w.beam(p, (c[0], h + 0.05, c[1]), (t[0], h + rise + 0.03, t[1]), 0.1, "#474e55", PAINT)
    for x in (x0 + 0.12, x1 - 0.12):                                                                             # down pipes at the camera's side
        w.cyl(p, x, z1 - 0.28, 0.0, 0.045, h - 0.02, GREEN_D, METAL, segs=8)


def build(mats):
    mats = flag_materials(mats)
    r = root("trust_hd")
    names = ("tl_base", "tl_lit", "tl_south", "tl_roof", "tl_stand", "tl_canopy", "tr_sign")
    P = {n: HDPart(n, seed=7500 + i) for i, n in enumerate(names)}
    p, lit, south, roof, stand, can, sgn = (P[n] for n in names)

    # ============================================================================ the shell
    doors = [("N", 47.7, 48.7, 2.1)]
    wins = [("N", 43.0, 44.8, 1.0, 2.0, 2), ("N", 45.75, 47.15, 0.9, 2.1, 2), ("N", 41.0, 42.0, 1.2, 2.1, 1),
            ("S", 45.9, 48.9, 0.8, 2.1, 4), ("S", 42.4, 44.6, 0.9, 2.1, 3), ("S", 41.0, 41.5, 1.45, 2.1, 1),
            ("E", 31.5, 33.3, 0.9, 2.1, 2), ("W", 31.5, 33.3, 0.9, 2.1, 2), ("W", 34.9, 36.0, 0.9, 2.1, 2)]
    H.hall(w, p, south, roof, L, HT, BR, doors=doors, windows=wins, roof_kind="none", y_floor=0.03)
    x0, z0, x1, z1 = L
    for q, zc in ((p, z0), (south, z1)):                                                                          # stone corners, long and short
        s = -1 if zc == z0 else 1
        for xc, e in ((x0, -1), (x1, 1)):
            for k in range(8):
                a = 0.36 if k % 2 else 0.22
                bx(q, xc - (0 if e < 0 else a) - (0.03 if e < 0 else -0.0), zc - (0.02 if s > 0 else 0.03), xc + (a if e < 0 else 0.03), zc + (0.03 if s > 0 else 0.02), 0.34 + k * 0.295, 0.6 + k * 0.295, STONE, bevel=0.008)
    for q, a, b, z, s in ((p, 47.7, 48.7, z0, -1),):                                                               # the front door: a stone surround, a hood, a lamp, the leaf standing open
        for e0, e1 in ((a - 0.18, a), (b, b + 0.18)):
            bx(q, e0, z + s * 0.05, e1, z - s * 0.02, 0.0, 2.1, STONE, bevel=0.01)
        bx(q, a - 0.26, z + s * 0.1, b + 0.26, z - s * 0.02, 2.1, 2.34, STONE, bevel=0.015)
        bx(q, a - 0.1, z + s * 0.32, b + 0.1, z, 0.0, 0.1, STONE_D, bevel=0.015)
        bx(q, b - 0.03, z + T, b + 0.02, z + T + 0.92, 0.06, 2.05, GREEN, bevel=0.01)
        for y0, y1 in ((0.25, 0.95), (1.1, 1.9)):
            bx(q, b - 0.045, z + T + 0.12, b - 0.028, z + T + 0.8, y0, y1, GREEN_D, bevel=0.008)
        w.box(q, b - 0.09, z + T + 0.8, b - 0.03, z + T + 0.86, 1.0, 1.04, BRASS, METAL)

    # ============================================================================ the rooms
    partition(p, "z", PX, z0 + T, z1 - T, (32.9, 33.7))
    # the wall between north and south rooms has two doors
    for a, b, d in ((x0 + T, PX - PT, (43.7, 44.5)), (PX + PT, x1 - T, (46.3, 47.1))):
        partition(p, "x", PZ, a, b, d)
    partition(p, "z", 41.9, 36.5, z1 - T, (36.85, 37.5))                                                              # the WC
    bx(p, x0 + T, 36.45, 41.95, 36.55, 0.03, CEIL, PLASTER)
    # ---- the hall: linoleum, the Trust Secretary's desk, two cabinets, a bench under the window
    bx(p, PX + PT, z0 + T, x1 - T, PZ - PT, 0.03, 0.036, "#7d6a4f", jitter=0.0)
    for k in range(6):
        for m in range(5):
            if (k + m) % 2:
                bx(p, 45.3 + k * 0.68, 30.65 + m * 0.7, 45.98 + k * 0.68, 31.35 + m * 0.7 - (0.05 if m == 4 else 0), 0.036, 0.038, "#8f7b5d", jitter=0.0)
    bx(p, 47.75, z0 + T + 0.02, 48.65, z0 + 0.95, 0.038, 0.05, "#6b4d33", jitter=0.0)
    desk(p, 47.75, 32.45, 49.25, 33.15, "n", GREEN)
    papers(p, 48.2, 32.8, 4)
    phone(p, 49.0, 32.7)
    bx(p, 48.45, 32.6, 48.85, 32.95, 0.776, 0.9, "#5b6e5e", METAL, bevel=0.03)                                     # the typewriter
    w.xcyl(p, 48.42, 48.88, 0.92, 32.92, 0.035, DARK, METAL, segs=10)
    bx(p, 48.52, 32.9, 48.78, 32.915, 0.92, 1.08, WHITE, jitter=0.0)
    chair(p, 48.5, 33.62, "n", GREEN_D)
    for z in (30.95, 31.45):
        cabinet(p, 45.56, z, "e")
    w.cyl(p, 45.55, 30.92, 1.3, 0.09, 0.14, "#8a4a2a", PAINT, segs=12, radius2=0.11)
    for k in range(7):
        a = k * 2.4
        p.sphere(w.B(45.55 + np.cos(a) * 0.1, 1.5 + (k % 3) * 0.06, 30.92 + np.sin(a) * 0.1), 0.09, "#3c6a35", PAINT, segs=(8, 5), scale=(1.2, 0.8, 0.5))
    bx(p, 45.95, 30.66, 47.0, 31.0, 0.4, 0.45, WOOD, bevel=0.01)
    for x in (46.05, 46.9):
        bx(p, x - 0.03, 30.7, x + 0.03, 30.97, 0.03, 0.4, WOOD_D)
    bx(p, PX + PT, 31.95, PX + PT + 0.03, 32.75, 1.0, 1.85, WOOD_D)                                                   # the notice board
    bx(p, PX + PT + 0.03, 32.0, PX + PT + 0.034, 32.7, 1.05, 1.8, "#b08d5c", jitter=0.0)
    for a, b, y in ((32.05, 32.28, 1.45), (32.36, 32.62, 1.38), (32.08, 32.3, 1.1), (32.4, 32.6, 1.12)):
        bx(p, PX + PT + 0.034, a, PX + PT + 0.037, b, y, y + 0.27, WHITE, jitter=0.03)
    # ---- the chairman's room: a carpet, the big desk, the fire, the founder's portrait, books, an easel with the Trust's plans
    bx(p, PX + PT, PZ + PT, x1 - T, z1 - T, 0.03, 0.036, "#6b4d33", jitter=0.0)
    bx(p, 46.0, 34.9, 48.85, 37.5, 0.036, 0.046, CARPET, jitter=0.0)
    for a, b, c, d in ((46.1, 35.0, 48.75, 35.05), (46.1, 37.35, 48.75, 37.4), (46.1, 35.0, 46.15, 37.4), (48.7, 35.0, 48.75, 37.4)):
        bx(p, a, b, c, d, 0.046, 0.048, BRASS, jitter=0.0)
    desk(p, 46.8, 35.85, 48.4, 36.55, "s", GREEN_D)
    papers(p, 47.55, 36.25, 5)
    phone(p, 48.15, 36.1)
    lamp(p, lit, 47.0, 36.05)
    bx(p, 47.86, 36.32, 47.98, 36.46, 0.776, 0.86, WOOD_D, bevel=0.01)                                               # his pipe rack
    bx(p, 47.28, 35.13, 47.92, 35.69, 0.4, 0.52, LEATHER, bevel=0.04)                                                # the chairman's chair
    bx(p, 47.28, 35.08, 47.92, 35.2, 0.5, 1.12, LEATHER, bevel=0.05)
    for x in (47.26, 47.88):
        bx(p, x, 35.18, x + 0.07, 35.62, 0.52, 0.72, LEATHER, bevel=0.02)
    for x in (47.35, 47.85):
        for z in (35.18, 35.64):
            bx(p, x - 0.025, z - 0.025, x + 0.025, z + 0.025, 0.03, 0.4, WOOD_D)
    chair(p, 46.95, 37.2, "n")
    chair(p, 48.3, 37.2, "n")
    fx = x1 - T
    bx(p, fx - 0.34, 35.25, fx, 35.6, 0.03, 1.12, STONE, bevel=0.015)                                                 # the fireplace
    bx(p, fx - 0.34, 36.45, fx, 36.8, 0.03, 1.12, STONE, bevel=0.015)
    bx(p, fx - 0.34, 35.6, fx, 36.45, 0.86, 1.12, STONE, bevel=0.015)
    bx(p, fx - 0.42, 35.15, fx, 36.9, 1.12, 1.2, WOOD_D, bevel=0.012)
    bx(p, fx - 0.06, 35.6, fx, 36.45, 0.03, 0.86, "#1b1917", jitter=0.0)
    bx(p, fx - 0.55, 35.35, fx - 0.3, 36.7, 0.036, 0.07, STONE_D)
    for k in range(6):
        w.beam(p, (fx - 0.27, 0.12, 35.68 + k * 0.135), (fx - 0.27, 0.36, 35.68 + k * 0.135), 0.02, DARK, METAL)
    w.beam(p, (fx - 0.27, 0.36, 35.62), (fx - 0.27, 0.36, 36.43), 0.025, DARK, METAL)
    for k in range(9):
        p.sphere(w.B(fx - 0.17 + (k % 3) * 0.045, 0.2 + (k % 2) * 0.05, 35.74 + k * 0.072), 0.055, "#2a2624", PAINT, segs=(7, 5))
        if k % 2:
            lit.sphere(w.B(fx - 0.2 + (k % 3) * 0.04, 0.27, 35.74 + k * 0.072), 0.04, "lamp", LAMP, segs=(7, 5))
    for z in (35.35, 36.7):
        w.cyl(p, fx - 0.2, z, 1.2, 0.035, 0.17, BRASS, METAL, segs=10, radius2=0.02)
    bx(p, fx - 0.03, 35.6, fx, 36.45, 1.35, 2.2, BRASS, METAL, bevel=0.01)                                              # the portrait's frame (its picture is the game's)
    bx(p, PX + PT, 34.95, PX + PT + 0.32, 36.65, 0.03, 1.9, WOOD_D)                                                     # the bookcase
    cols = ("#7a3b2c", "#34586f", "#6d7357", "#8a5a32", "#4a4f57", "#a33a2c", "#33503f")
    for k in range(4):
        bx(p, PX + PT + 0.05, 35.0, PX + PT + 0.325, 36.6, 0.12 + k * 0.44, 0.5 + k * 0.44, "#2e1d12", jitter=0.0)
        z = 35.03
        i = 0
        while z < 36.5:
            t = 0.05 + ((k * 7 + i * 5) % 4) * 0.012
            bx(p, PX + PT + 0.1, z, PX + PT + 0.34, z + t, 0.12 + k * 0.44, 0.38 + k * 0.44 + ((i * 3 + k) % 3) * 0.03, cols[(i * 2 + k * 3) % 7], jitter=0.03)
            z += t + 0.008
            i += 1
    for a, b in (((45.62, 0.036, 37.55), (45.82, 1.75, 37.25)), ((46.2, 0.036, 37.55), (45.98, 1.75, 37.25)), ((45.9, 0.036, 37.0), (45.9, 1.7, 37.22))):   # the easel
        w.beam(p, a, b, 0.04, WOOD, PAINT)
    w.beam(p, (45.6, 0.72, 37.45), (46.2, 0.72, 37.45), 0.045, WOOD, PAINT)
    # ---- the transport office: a counter under the window on the stand, a desk with the wireless, the keys, the valley's map
    bx(p, x0 + T, z0 + T, PX - PT, PZ - PT, 0.03, 0.036, "#6f6a5e", jitter=0.0)
    bx(p, 42.8, 30.64, 45.0, 31.08, 0.92, 0.98, WOOD, bevel=0.01)
    bx(p, 42.85, 30.64, 44.95, 31.0, 0.03, 0.92, GREEN_D)
    for k in range(4):
        bx(p, 42.93 + k * 0.51, 31.0, 43.36 + k * 0.51, 31.015, 0.12, 0.84, GREEN, bevel=0.008)
    papers(p, 43.4, 30.86, 3, 0.98)
    bx(p, 44.4, 30.72, 44.75, 30.98, 0.98, 1.16, "#5b6e5e", METAL, bevel=0.02)
    phone(p, 44.05, 30.86, 0.98)
    desk(p, 40.72, 32.3, 41.42, 33.7, "n", GREEN)
    bx(p, 40.78, 32.5, 41.02, 32.98, 0.776, 1.08, WOOD_D, bevel=0.03)                                                 # the wireless
    bx(p, 41.02, 32.56, 41.026, 32.76, 0.84, 1.02, "#b08d5c", jitter=0.0)
    w.xcyl(p, 41.02, 41.05, 0.9, 32.88, 0.03, BRASS, METAL, segs=12)
    papers(p, 41.15, 33.3, 4)
    chair(p, 41.85, 33.0, "w", GREEN_D)
    bx(p, 42.2, 33.78, 43.4, 34.12, 0.4, 0.45, WOOD, bevel=0.01)                                                        # the drivers' bench
    for x in (42.3, 43.3):
        bx(p, x - 0.03, 33.82, x + 0.03, 34.1, 0.03, 0.4, WOOD_D)
    bx(p, PX - PT - 0.03, 31.3, PX - PT, 32.7, 0.95, 1.9, WOOD_D)                                                        # the map's frame
    bx(p, PX - PT - 0.05, 31.12, PX - PT, 31.26, 1.2, 1.7, GREEN_D, METAL)                                              # the key board
    # ---- the meeting room: a table for four, the tea corner, the WC
    bx(p, x0 + T, PZ + PT, PX - PT, z1 - T, 0.03, 0.036, "#7d6a4f", jitter=0.0)
    bx(p, 42.65, 35.55, 44.25, 36.55, 0.7, 0.75, WOOD, bevel=0.015)
    for x in (42.78, 44.12):
        for z in (35.68, 36.42):
            bx(p, x - 0.035, z - 0.035, x + 0.035, z + 0.035, 0.03, 0.7, WOOD_D)
    for x, z, f in ((43.05, 35.25, "s"), (43.85, 35.25, "s"), (43.05, 36.85, "n"), (43.85, 36.85, "n")):
        chair(p, x, z, f, RED)
    bx(p, 40.64, 34.27, 42.5, 34.72, 0.03, 0.88, CREAM)
    bx(p, 40.62, 34.25, 42.54, 34.75, 0.88, 0.93, STEEL, METAL)
    w.cyl(p, 41.0, 34.48, 0.93, 0.13, 0.36, STEEL, METAL, segs=18)
    w.cyl(p, 41.0, 34.48, 1.29, 0.135, 0.05, STEEL, METAL, segs=18, radius2=0.04)
    for k in range(5):
        w.cyl(p, 41.4 + (k % 3) * 0.13, 34.42 + (k // 3) * 0.13, 0.93, 0.045, 0.08, WHITE if k % 2 else "#9db4c0", PAINT, segs=10)
    w.cyl(p, 42.1, 34.5, 0.93, 0.1, 0.12, "#4f6a80", PAINT, segs=14, radius2=0.08)
    for k in range(3):
        bx(p, 40.72 + k * 0.6, 34.72, 41.26 + k * 0.6, 34.735, 0.1, 0.82, "#d5c9a8", bevel=0.008)
    w.cyl(p, 41.0, 37.2, 0.03, 0.15, 0.36, WHITE, PAINT, segs=16, radius2=0.18)                                          # the WC's pan, its cistern and a basin
    bx(p, 40.64, 36.98, 40.84, 37.42, 0.75, 1.1, WHITE, bevel=0.02)
    bx(p, 41.3, 36.57, 41.7, 36.85, 0.72, 0.86, WHITE, bevel=0.03)
    # bracket lamps under the ceiling, seen when the roof is off
    for x, z in ((47.3, 31.6), (47.6, 36.0), (43.6, 32.2), (43.4, 36.0)):
        w.cyl(lit, x, z, 2.3, 0.11, 0.09, "lamp", LAMP, segs=14)

    # ============================================================================ the roof, the chimney, the clock turret
    hip(roof, L, HT + 0.09, 1.55, 0.36)
    hy = HT + 0.09
    bx(roof, 48.72, 35.55, 49.42, 36.5, hy + 0.1, hy + 1.95, BR, BRICK)
    for y in (hy + 1.6, hy + 1.88):
        bx(roof, 48.66, 35.49, 49.48, 36.56, y, y + 0.1, STONE, bevel=0.015)
    for z in (35.82, 36.24):
        w.cyl(roof, 49.07, z, hy + 1.98, 0.12, 0.32, "#a8603f", PAINT, segs=14, radius2=0.1)
    tx, tz, ty = 45.0, 34.2, hy + 1.1
    bx(roof, tx - 0.55, tz - 0.55, tx + 0.55, tz + 0.55, ty, ty + 1.25, CREAM, bevel=0.02)
    for q in (ty + 0.42, ty + 1.2):
        bx(roof, tx - 0.62, tz - 0.62, tx + 0.62, tz + 0.62, q, q + 0.09, STONE, bevel=0.015)
    w.zcyl(roof, tx, ty + 0.85, tz + 0.55, tz + 0.585, 0.31, DARK, PAINT, segs=30)
    w.zcyl(roof, tx, ty + 0.85, tz + 0.585, tz + 0.6, 0.275, WHITE, PAINT, segs=30)
    for k in range(5):                                                                                                    # a little copper cap, bell-shaped
        a, b = 0.72 * (1 - k / 5) ** 0.75 + 0.03, 0.72 * (1 - (k + 1) / 5) ** 0.75 + 0.03
        w.cyl(roof, tx, tz, ty + 1.29 + k * 0.16, a, 0.16, COPPER, METAL, segs=20, radius2=b)
    w.cyl(roof, tx, tz, ty + 2.06, 0.018, 0.5, BRASS, METAL, segs=8)
    w.beam(roof, (tx - 0.24, ty + 2.36, tz), (tx + 0.24, ty + 2.36, tz), 0.025, BRASS, METAL)                                 # the vane: an arrow
    bx(roof, tx + 0.2, tz - 0.01, tx + 0.34, tz + 0.01, ty + 2.3, ty + 2.42, BRASS, METAL)

    # ============================================================================ the bus stand: four iron posts, a glazed roof with a cream valance, a bench, the boards, the flag
    x0, x1, zf, zb, hf, hb = 40.0, 50.0, 28.95, 30.36, 2.42, 2.6
    n = 10
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        w.beam(can, (x, hb, zb), (x, hf, zf), 0.05, GREEN_D, METAL)
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n + 0.03, x0 + (x1 - x0) * (k + 1) / n - 0.03
        H.slab(w, can, ((a + b) / 2, hf + 0.035, zf), ((a + b) / 2, hb + 0.035, zb), b - a, 0.014, "#b9cdd0" if k % 2 else "#c6d6d6", PAINT, "x")
    bx(can, x0 - 0.05, zf - 0.06, x1 + 0.05, zf + 0.0, hf - 0.02, hf + 0.09, GREEN, METAL, bevel=0.012)
    for k in range(40):                                                                                                    # the valance, scalloped
        a = x0 + (x1 - x0) * k / 40
        d = 0.16 if k % 2 else 0.11
        bx(can, a + 0.008, zf - 0.045, a + (x1 - x0) / 40 - 0.008, zf - 0.02, hf - d, hf, CREAM if k % 2 else GREEN, jitter=0.0)
    for x in (40.35, 43.2, 46.6, 49.65):
        w.cyl(stand, x, 29.2, 0.0, 0.05, hf, GREEN_D, METAL, segs=12)
        w.cyl(stand, x, 29.2, 0.0, 0.1, 0.16, GREEN_D, METAL, segs=12, radius2=0.07)
        for y in (0.9, 2.0):
            w.cyl(stand, x, 29.2, y, 0.075, 0.05, CREAM, METAL, segs=12)
        for s in (-1, 1):
            w.beam(can, (x, 2.05, 29.2), (x + s * 0.42, 2.44, 29.2), 0.035, GREEN_D, METAL)
        w.beam(can, (x, 2.05, 29.2), (x, 2.5, 29.75), 0.035, GREEN_D, METAL)
        w.beam(can, (x, 2.46, 29.2), (min(x + 3.0, x1), 2.46, 29.2), 0.05, GREEN_D, METAL)
    for x in (45.3, 46.9):                                                                                                 # a cast-iron bench
        for z in (30.0, 30.26):
            bx(stand, x - 0.025, z - 0.025, x + 0.025, z + 0.025, 0.0, 0.4 if z < 30.1 else 0.85, GREEN_D, METAL)
    for k in range(3):
        bx(stand, 45.2, 29.96 + k * 0.1, 47.0, 30.04 + k * 0.1, 0.4, 0.435, WOOD)
    for k in range(2):
        bx(stand, 45.2, 30.275, 47.0, 30.3, 0.58 + k * 0.14, 0.68 + k * 0.14, WOOD)
    bx(stand, 41.0 - 0.35, 30.33, 41.35, 30.372, 1.05, 1.18, GREEN_D)                                                         # (the shelf under the west window)
    bx(stand, 42.14, 30.33, 42.86, 30.372, 1.0, 1.95, WOOD_D)                                                                 # the timetable's frame
    w.cyl(stand, 39.45, 29.35, 0.0, 0.035, 2.6, GREEN_D, METAL, segs=10)                                                       # the flag
    w.cyl(stand, 39.45, 29.35, 2.6, 0.055, 0.07, BRASS, METAL, segs=10, radius2=0.02)
    bx(stand, 39.48, 29.33, 40.08, 29.37, 2.1, 2.5, CREAM, METAL, bevel=0.01)
    w.cyl(stand, 47.25, 30.15, 0.0, 0.14, 0.5, GREEN, METAL, segs=14, radius2=0.17)                                             # a litter basket

    # ============================================================================ the Trust's board by the road
    for x in (54.6, 57.6):
        bx(sgn, x - 0.08, 20.57, x + 0.08, 20.73, 0.0, 2.05, WOOD_D, bevel=0.012)
        w.cyl(sgn, x, 20.65, 2.05, 0.13, 0.06, WOOD_D, PAINT, segs=4, radius2=0.02)
    bx(sgn, 54.55, 20.6, 57.65, 20.7, 0.8, 1.9, GREEN_D, bevel=0.012)
    for a, b, c, d in ((54.6, 57.6, 0.84, 0.87), (54.6, 57.6, 1.83, 1.86), (54.6, 54.63, 0.84, 1.86), (57.57, 57.6, 0.84, 1.86)):
        bx(sgn, a, 20.7, b, 20.708, c, d, BRASS, METAL, jitter=0.0)
    bx(sgn, 54.4, 20.4, 57.8, 21.05, 0.0, 0.14, "#4c3a28")                                                                      # the flower bed in front of it
    for z0_, z1_ in ((20.32, 20.42), (21.03, 21.13)):
        bx(sgn, 54.3, z0_, 57.9, z1_, 0.0, 0.17, STONE)
    for x_ in (54.3, 57.8):
        bx(sgn, x_, 20.42, x_ + 0.1, 21.03, 0.0, 0.168, STONE)
    cols = ("#d24a3a", "#e3b23c", "#f0ead8", "#b5538a", "#e8803a")
    for k in range(46):
        x_ = 54.5 + (k % 23) * 0.142 + (k * 7 % 5) * 0.012
        z_ = 20.88 + (k // 23) * -0.16 + (k * 3 % 4) * 0.018
        if 20.55 < z_ < 20.76:
            z_ = 20.79
        sgn.sphere(w.B(x_, 0.2, z_), 0.07, "#3f6b35", PAINT, segs=(6, 4), scale=(1, 1, 0.8))
        sgn.sphere(w.B(x_, 0.275 + (k % 3) * 0.02, z_ + 0.012), 0.045, cols[(k * 3 + k // 5) % 5], PAINT, segs=(6, 4), scale=(1, 1, 0.7))

    for n in names:
        w.seen(P[n])
        P[n].to_object(mats, parent=r)
    for nme, at in (("tl_name", (48.2, 2.22, 30.28)), ("tl_desk", (43.9, 2.14, 30.33)), ("tl_clock", (tx, ty + 0.85, tz + 0.612)), ("tl_board", (42.5, 1.475, 30.325)), ("tl_flag", (39.78, 2.3, 29.38)),
                    ("tl_portrait", (fx - 0.036, 1.775, 36.025)), ("tl_map", (PX - PT - 0.036, 1.425, 32.0)), ("tl_plans", (45.9, 1.12, 37.4)), ("tl_fire", (fx - 0.2, 0.3, 36.02)), ("tl_smoke", (49.07, hy + 2.35, 36.03)), ("tr_name", (56.1, 1.35, 20.715))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 390,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("trust_hd", mats, meta, [("", ()), ("_open", ("tl_roof", "tl_south", "tl_canopy"))], GREEN)
    return r, meta
