"""Ashcombe Flats airfield, the flying side, HD (Level 16, build 0.67; plans/level16_airfield.png, approved 22 Dec 2026).

The hangar with its arched roof and its folding doors, the thick-walled jet test cell with its silencer stack, the hangar crew
room, the control tower with its glass cab, the fire tender's shed with the tender in it, and the air-show stand. Rectangles and
doors are plans/act4_layout.json, "airfield". The game places every airfield model at world (160, 0).

Nodes: hg_base, hg_south, hg_roof; hg_leaf0 .. hg_leaf5 (empties: six door leaves on three rails, slide along x; built shut);
jt_, hc_ (test cell, crew room), each _base, _south, _roof; ct_base (the tower), ct_cab (its glass top), ft_base, ft_roof (the
shed), ft_tender (an empty: the fire tender, nose to +x); as_stand (the air-show stand), bw_wall (the blast wall).
Anchors: hg_sign, hc_sign, ct_lamp, ct_stand (the controller's floor), jt_stack, jt_window, st_rowA .. st_rowC.
"""
import numpy as np

from assets import p14halls_hd as M
from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import CORR, World, flag_materials, flags, shots

w = World(160.0, 0.0)
BAND, DARK, STEEL, YEL, CREAM, CONC, GREEN, RED = M.BAND, M.DARK, M.STEEL, M.YEL, M.CREAM, M.CONC, M.GREEN, M.RED
GREY, WHITE, BLACK, WOOD, GLASS = "#87908f", "#e6e6e0", "#1d1f22", "#a8794a", "#a9c0c6"
HANG, CELL, CREW, TOWER, SHED, STAND, WALL = (171.0, -14.0, 199.0, 6.0), (214.4, -17.0, 223.4, -9.6), (204.0, -17.0, 210.4, -10.2), (204.0, 0.4, 209.0, 5.4), (204.0, -8.0, 210.4, -2.4), (104.4, 22.4, 119.4, 26.6), (212.6, -17.4, 213.2, -9.2)
DOOR = (175.6, 194.4)


def rail(p, x0, z0, x1, z1, y0, y1, col=YEL, step=1.2):
    n = max(1, round((abs(x1 - x0) + abs(z1 - z0)) / step))
    for i in range(n + 1):
        x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
        w.box(p, x - 0.022, z - 0.022, x + 0.022, z + 0.022, y0, y1, col, PAINT, jitter=0.0)
    for y in (y1, (y0 + y1) / 2):
        w.box(p, min(x0, x1) - 0.022, min(z0, z1) - 0.022, max(x0, x1) + 0.022, max(z0, z1) + 0.022, y - 0.02, y + 0.02, col, PAINT, jitter=0.0)


def tender(p):
    """the airfield's fire tender, nose to +x round (0, 0): a short red lorry with a hose reel, two ladders and a foam monitor"""
    ox, oz = 207.2, -5.2
    q = World(w.ox - ox, w.oz - oz)

    def bx(x0, z0, x1, z1, y0, y1, col, mat=PAINT, **kw):
        q.box(p, x0, z0, x1, z1, y0, y1, col, mat, **kw)
    bx(-2.0, -0.8, 2.0, 0.8, 0.42, 0.62, BLACK, METAL)
    bx(0.75, -0.92, 2.1, 0.92, 0.6, 1.3, RED, bevel=0.05)
    bx(0.75, -0.88, 1.85, 0.88, 1.3, 1.95, RED, bevel=0.06)
    bx(1.82, -0.78, 1.9, 0.78, 1.36, 1.86, GLASS, METAL, bevel=0.01)
    for s in (-1, 1):
        a, b = sorted((s * 0.875, s * 0.895))
        bx(1.0, a, 1.7, b, 1.36, 1.84, GLASS, METAL)
        for k in range(3):
            bx(-1.95 + k * 0.88, a + s * 0.03, -1.15 + k * 0.88, b + s * 0.03, 0.75, 1.45, "#a4231c", PAINT, bevel=0.01)
        bx(-2.0, *sorted((s * 0.9, s * 0.915)), 0.7, 1.56, 1.66, WHITE)
        q.box(p, 2.06, s * 0.62 - 0.12, 2.12, s * 0.62 + 0.12, 0.8, 0.98, "#e8e2c8", PAINT)
        for x in (-1.25, 1.3):
            q.zcyl(p, x, 0.42, s * 0.62, s * 0.92, 0.42, BLACK, PAINT, segs=22)
            q.zcyl(p, x, 0.42, s * 0.7, s * 0.93, 0.22, RED, PAINT, segs=16)
    bx(-2.05, -0.9, 0.72, 0.9, 0.6, 1.75, RED, bevel=0.05)
    bx(-2.0, -0.85, 0.68, 0.85, 1.75, 1.8, STEEL, METAL)
    for s in (-0.55, 0.55):                                                                                   # two ladders on the roof
        for z in (s - 0.17, s + 0.17):
            bx(-2.1, z - 0.02, 1.2, z + 0.02, 2.0, 2.06, WOOD)
        for k in range(11):
            bx(-2.0 + k * 0.3, s - 0.17, -1.97 + k * 0.3, s + 0.17, 2.01, 2.05, WOOD)
        for x in (-1.8, 0.4):
            bx(x, s - 0.2, x + 0.06, s + 0.2, 1.8, 2.0, DARK, METAL)
    q.cyl(p, -0.6, 0, 1.8, 0.13, 0.22, DARK, METAL, segs=14)                                                      # the foam monitor
    q.tube(p, [(-0.6, 2.05, 0), (-0.3, 2.2, 0), (0.35, 2.32, 0)], 0.05, STEEL, METAL, segs=10)
    q.zcyl(p, -2.12, 1.1, -0.3, 0.3, 0.26, DARK, METAL, segs=18)                                                 # the hose reel
    bx(1.2, -0.3, 1.45, 0.3, 1.95, 2.05, "#34586f", PAINT, bevel=0.02)
    q.box(p, 2.1, -0.7, 2.2, 0.7, 0.48, 0.64, STEEL, METAL, bevel=0.02)
    return ox, oz


def build(mats):
    mats = flag_materials(mats)
    r = root("p16hangar_hd")
    keep, M.w = M.w, w
    try:
        P = {n: HDPart(n, seed=8500 + i) for i, n in enumerate([f"{a}_{b}" for a in ("hg", "jt", "hc") for b in ("base", "south", "roof")] + ["ct_base", "ct_cab", "ft_base", "ft_roof", "as_stand", "bw_wall"])}
        # ============================================================================ the hangar
        h, x0, z0, x1, z1 = 4.4, *HANG
        p, q = P["hg_base"], P["hg_south"]
        H.floor(w, p, HANG)
        w.box(p, x0 + 0.3, z0 + 0.3, x1 - 0.3, z1 - 0.3, 0.03, 0.034, "#8d9691", PAINT, jitter=0.015)
        wins = {"W": [(z, z + 2.4, 1.7, 3.6) for z in (-12.4, -8.4, -4.4, -0.4)], "E": [(z, z + 2.4, 1.7, 3.6) for z in (-12.4, -8.4, -4.4, -0.4)], "N": [(a, a + 2.6, 1.7, 3.6) for a in np.arange(172.6, 196.0, 4.05)]}
        for side, at, sg, ax, a, b in (("N", z0, -1, "x", x0, x1), ("W", x0, -1, "z", z0 + H.T, z1 - H.T), ("E", x1, 1, "z", z0 + H.T, z1 - H.T)):
            H.wall(w, p, ax, a, b, at, sg, h, M.BR, wins[side])
            for u in wins[side]:
                H.window(w, p, ax, *u, at, sg, 4)
            M.clad(p, HANG, side, h, wins[side])
        H.wall(w, q, "x", x0, DOOR[0], z1, 1, h, M.BR, [(172.2, 174.4, 1.4, 3.6)])
        H.wall(w, q, "x", DOOR[1], x1, z1, 1, h, M.BR, [(195.8, 198.0, 1.4, 3.6)])
        for a in (172.2, 195.8):
            H.window(w, q, "x", a, a + 2.2, 1.4, 3.6, z1, 1, 3)
        for a, b, o in ((x0 - 0.06, DOOR[0], (172.2, 174.4)), (DOOR[1], x1 + 0.06, (195.8, 198.0))):                      # cladding beside the doors, round the windows
            for c, d, e, f in ((a, o[0] - 0.1, 1.05, h), (o[1] + 0.1, b, 1.05, h), (o[0] - 0.1, o[1] + 0.1, 1.05, 1.3), (o[0] - 0.1, o[1] + 0.1, 3.8, h)):
                w.box(q, c, z1 + 0.03, d, z1 + 0.075, e, f, M.SHEET, CORR, jitter=0.015)
        w.box(q, DOOR[0] - 0.1, z1 - 0.35, DOOR[1] + 0.1, z1 + 0.02, 3.8, h, DARK, METAL)                                # the beam over the doors, three rails under it
        for k in range(3):
            for y0, y1 in ((3.7, 3.8), (0.0, 0.035)):
                w.box(q, x0 + 0.3, z1 + 0.09 + k * 0.13, x1 - 0.3, z1 + 0.14 + k * 0.13, y0, y1, STEEL, METAL)
        w.box(q, x0 - 0.1, z1 + 0.02, x1 + 0.1, z1 + 0.5, 3.8, 4.35, BAND, PAINT, bevel=0.02)
        H.arch_wall(w, q, x0, x1, z1, 1, h, 3.0, CREAM, n=16)                                                            # the arch over the doors, a row of glass in it
        H.arch_wall(w, p, x0, x1, z0, -1, h, 3.0, CREAM, n=16)
        for k in range(8):
            a = 176.4 + k * 2.2
            top = h + 3.0 * (1 - (max(abs(a - 185.0), abs(a + 1.8 - 185.0)) / 14) ** 2)
            w.box(q, a, z1 + 0.005, a + 1.8, z1 + 0.03, h + 0.5, min(top - 0.35, h + 1.75), GLASS, PAINT, jitter=0.0)
            for c in (a, a + 0.6, a + 1.2, a + 1.8):
                w.box(q, c - 0.025, z1 + 0.02, c + 0.025, z1 + 0.05, h + 0.5, min(top - 0.35, h + 1.75), "#39483f", METAL, jitter=0.0)
        H.barrel_roof(w, P["hg_roof"], HANG, h + 0.02, 3.0, "#7f8f95", lights=(3, 10))
        for a in np.arange(173.5, 198.0, 3.6):                                                                       # steel arches inside, resting on wall posts, seen when the roof is off
            for z in (z0 + 0.4, z1 - 0.5):
                w.box(p, a - 0.08, z - 0.08, a + 0.08, z + 0.08, 0.03, h if z < 0 else 0.04, GREEN, PAINT)
        for z in (-13.6, -7.2, -0.8, 5.6):
            for x in (x0 + 0.36, x1 - 0.36):
                w.box(p, x - 0.1, z - 0.1, x + 0.1, z + 0.1, 0.03, h, GREEN, PAINT)
        for x in (180.4,):                                                                                         # two places for aircraft, in white and yellow
            w.box(p, x - 0.06, -10.0, x + 0.06, z1, 0.034, 0.037, YEL, PAINT, jitter=0.02)
        w.box(p, 189.6, -10.0, 189.72, z1, 0.034, 0.037, YEL, PAINT, jitter=0.02)
        for x in (180.4, 189.66):
            w.box(p, x - 1.4, -9.96, x + 1.4, -9.84, 0.034, 0.037, YEL, PAINT, jitter=0.02)
        for i, x in enumerate((172.6, 174.4, 194.6, 196.4)):                                                            # tool chests and a bench along the back wall
            w.box(p, x, z0 + 0.4, x + 1.2, z0 + 1.0, 0.1, 1.0, RED if i % 2 else BAND, PAINT, bevel=0.02)
            for k in range(4):
                w.box(p, x + 0.05, z0 + 1.0, x + 1.15, z0 + 1.012, 0.18 + k * 0.2, 0.34 + k * 0.2, GREY, METAL, jitter=0.0)
        w.box(p, 183.0, z0 + 0.4, 187.6, z0 + 1.1, 0.82, 0.9, WOOD, PAINT, bevel=0.01)
        for x in (183.2, 185.3, 187.4):
            w.box(p, x - 0.05, z0 + 0.5, x + 0.05, z0 + 1.0, 0.03, 0.82, GREEN, PAINT)
        for n in range(6):                                                                                          # the leaves, shut: the outer pair on the front rail
            wd = (DOOR[1] - DOOR[0]) / 6
            a = DOOR[0] + n * wd
            rk = (0, 1, 2, 2, 1, 0)[n]
            z = z1 + 0.115 + rk * 0.13
            lf = HDPart(f"hg_leaf{n}_m", seed=8560 + n)
            w.box(lf, a - 0.02, z - 0.04, a + wd + 0.02, z + 0.04, 0.05, 3.72, CREAM if n % 2 else "#cfc8b2", CORR, jitter=0.0)
            for y in (0.05, 1.2, 3.6):
                w.box(lf, a - 0.02, z + 0.04, a + wd + 0.02, z + 0.052, y, y + 0.12, BAND, PAINT, jitter=0.0)
            for x in (a - 0.02, a + wd - 0.1):
                w.box(lf, x, z + 0.04, x + 0.12, z + 0.052, 0.05, 3.72, BAND, PAINT, jitter=0.0)
            w.box(lf, a + 0.55, z - 0.045, a + wd - 0.55, z + 0.045, 1.75, 2.9, GLASS, PAINT, jitter=0.0)
            w.box(lf, a + wd / 2 - 0.02, z - 0.05, a + wd / 2 + 0.02, z + 0.05, 1.75, 2.9, "#39483f", METAL, jitter=0.0)
            e = anchor(f"hg_leaf{n}", w.B(a + wd / 2, 0, z), r)
            w.under(lf, mats, e, (a + wd / 2, 0, z))
        # ============================================================================ the jet test cell: thick concrete, small doors, a silencer that swallows the roar
        h, x0, z0, x1, z1 = 3.6, *CELL
        p, q = P["jt_base"], P["jt_south"]
        H.floor(w, p, CELL)
        for part, a, b, c, d in ((p, x0, z0, x1, z0 + 0.35), (q, x0, z1 - 0.35, x1, z1), (p, x1 - 0.35, z0 + 0.35, x1, z1 - 0.35), (p, x0, z0 + 0.35, x0 + 0.35, -14.8), (p, x0, -11.8, x0 + 0.35, z1 - 0.35)):
            w.box(part, a, b, c, d, 0, h, "#a19d93", PAINT, jitter=0.02)
        w.box(p, x0, -14.8, x0 + 0.35, -11.8, 2.6, h, "#a19d93", PAINT, jitter=0.02)
        for k in range(1, 4):                                                                                       # the shutter boards' marks in the concrete
            for part, a, b, c, d in ((q, x0, z1, x1, z1 + 0.004), (p, x0 - 0.004, z0, x0, z1), (p, x1, z0, x1 + 0.004, z1)):
                w.box(part, a, b, c, d, k * 0.9 - 0.012, k * 0.9 + 0.012, "#858177", PAINT, jitter=0.0)
        for k in range(8):
            w.box(q, x0 + 0.3 + k * 1.1, z1, x0 + 0.85 + k * 1.1, z1 + 0.006, 0.25, 0.65, YEL if k % 2 else BLACK, PAINT, jitter=0.0)
        w.box(P["jt_roof"], x0 - 0.15, z0 - 0.15, x1 + 0.15, z1 + 0.15, h, h + 0.35, "#8f8b81", PAINT, jitter=0.02, bevel=0.03)
        w.box(p, x0 - 0.12, -11.75, x0 - 0.02, -8.95 - 0.7, 0.06, 2.62, BAND, PAINT, bevel=0.02)                              # its steel door, slid aside
        w.box(p, x0 - 0.16, -14.9, x0 - 0.02, -9.6, 2.62, 2.74, DARK, METAL)
        w.zcyl(p, 217.2, 1.25, -16.55, -15.9, 0.62, DARK, METAL, segs=24)                                               # the stack: into the back wall, and up
        s = P["jt_roof"]
        w.box(s, 221.0, -16.2, 223.0, -14.2, h + 0.35, h + 3.6, "#9c988e", PAINT, bevel=0.05)
        for k in range(4):
            w.box(s, 220.95, -16.25, 223.05, -14.15, h + 0.9 + k * 0.7, h + 0.98 + k * 0.7, DARK, METAL)
        w.box(s, 221.15, -16.05, 222.85, -14.35, h + 3.6, h + 3.62, BLACK, PAINT)
        for k in range(5):
            w.box(s, 221.2, -16.0 + k * 0.36, 222.8, -15.94 + k * 0.36, h + 3.5, h + 3.72, STEEL, METAL)
        w.cyl(s, 215.2, -10.4, h + 0.35, 0.06, 0.22, RED, PAINT, segs=12)                                               # a red lamp: running
        b = P["bw_wall"]
        a, c, d, e = WALL
        w.box(b, a, c, d, e, 0, 2.3, "#a19d93", PAINT, jitter=0.02)
        w.box(b, a - 0.05, c - 0.05, d + 0.05, e + 0.05, 2.3, 2.42, "#8f8b81", PAINT)
        w.box(b, a - 0.02, -13.8, d + 0.02, -12.6, 1.35, 1.85, DARK, METAL)                                              # the thick window, with the gauges beside it
        w.box(b, a - 0.03, -13.7, d + 0.03, -12.7, 1.42, 1.78, GLASS, METAL)
        w.box(b, a - 0.24, -14.7, a, -13.95, 1.0, 1.6, GREY, PAINT, bevel=0.02)
        for k in range(3):
            w.xcyl(b, a - 0.255, a - 0.24, 1.38, -14.52 + k * 0.22, 0.08, WHITE, PAINT, segs=14)
        # ============================================================================ the hangar crew room
        h = 3.0
        M.modern(P, "hc", CREW, h, [("S", 206.4, 207.8, 2.25)],
                 [("S", 204.5, 205.9, 1.0, 2.3, 2), ("S", 208.4, 209.9, 1.0, 2.3, 2), ("N", 205.0, 206.8, 1.2, 2.3, 3), ("N", 207.8, 209.6, 1.2, 2.3, 3), ("W", -15.0, -13.2, 1.2, 2.3, 3)], ((207.2, -13.6),))
        w.box(P["hc_base"], 204.3, -16.7, 210.1, -10.5, 0.03, 0.036, "#5f7f6a", PAINT, jitter=0.04)
        w.box(P["hc_south"], 206.0, CREW[3] + 0.02, 208.2, CREW[3] + 0.8, 2.42, 2.5, BAND, PAINT, bevel=0.02)
        w.box(P["hc_south"], 206.42, CREW[3] + 0.08, 206.48, CREW[3] + 1.35, 0.08, 2.2, BAND, PAINT, jitter=0.02)
        M.lamp(P["hc_south"], 208.2, CREW[3], 2.4)
        w.cyl(P["hc_roof"], 209.4, -16.2, h + 0.25, 0.11, 0.9, GREY, METAL, segs=12)
        # ============================================================================ the control tower: two storeys and a glass cab, its stair round the outside
        x0, z0, x1, z1 = TOWER
        p, cab, c = P["ct_base"], P["ct_cab"], M.BR
        T2 = 6.2
        holes = {"S": [(206.0, 207.2, 0.0, 2.2), (207.8, 208.6, 1.1, 2.2), (204.6, 206.0, 3.9, 5.2), (207.0, 208.4, 3.9, 5.2)], "N": [(204.8, 206.2, 3.9, 5.2), (207.0, 208.4, 3.9, 5.2)], "W": [(1.6, 3.0, 3.9, 5.2), (1.6, 3.0, 1.1, 2.2)], "E": [(1.4, 2.8, 3.9, 5.2)]}
        for side, at, sg, ax, a, b in (("N", z0, -1, "x", x0, x1), ("S", z1, 1, "x", x0, x1), ("W", x0, -1, "z", z0 + H.T, z1 - H.T), ("E", x1, 1, "z", z0 + H.T, z1 - H.T)):
            lo = [o for o in holes[side] if o[2] < 3]
            up = [o for o in holes[side] if o[2] > 3]
            H.wall(w, p, ax, a, b, at, sg, 3.2, c, lo, wash=False)
            H.wall(w, p, ax, a, b, at, sg, T2, "#ddd5c0", up, y0=3.29, wash=False, mat=PAINT, band=False)
            for o in holes[side]:
                if o[2] > 0:
                    H.window(w, p, ax, *o, at, sg, 2)
        w.box(p, x0, z0, x1, z1, -0.05, 0.03, H.SLAB, PAINT)
        w.box(p, 206.0, z1 - 0.14, 207.2, z1 - 0.08, 0.05, 2.18, BAND, PAINT, bevel=0.01)                                   # the door, shut: up there only the controller goes
        w.cyl(p, 207.05, z1 - 0.05, 1.05, 0.03, 0.05, STEEL, METAL, segs=8)
        w.box(p, 205.7, z1 + 0.02, 207.5, z1 + 0.7, 2.32, 2.4, BAND, PAINT, bevel=0.02)
        w.box(p, x0 - 0.9, z0 - 0.9, x1 + 0.9, z1 + 0.9, T2, T2 + 0.18, "#8f8b81", PAINT, bevel=0.03)                        # the balcony round the cab
        for a, b, d, e in ((x0 - 0.82, z0 - 0.82, x1 + 0.82, z0 - 0.82), (x0 - 0.82, z1 + 0.82, x1 + 0.82, z1 + 0.82), (x0 - 0.82, z0 - 0.82, x0 - 0.82, z1 + 0.82), (x1 + 0.82, z0 - 0.82, x1 + 0.82, z1 + 0.82)):
            rail(p, a, b, d, e, T2 + 0.18, T2 + 1.2, WHITE)
        for side in range(8):                                                                                       # numbers of the runway and a black and yellow chequer round the first floor
            w.box(p, x0 + side * 0.625, z1, x0 + (side + 1) * 0.625, z1 + 0.02, 5.55, 5.85, YEL if side % 2 else BLACK, PAINT, jitter=0.0)
            w.box(p, x1, z0 + side * 0.625, x1 + 0.02, z0 + (side + 1) * 0.625, 5.55, 5.85, YEL if side % 2 else BLACK, PAINT, jitter=0.0)
            w.box(p, x0 - 0.02, z0 + side * 0.625, x0, z0 + (side + 1) * 0.625, 5.55, 5.85, YEL if side % 2 else BLACK, PAINT, jitter=0.0)
        y = T2 + 0.18
        w.box(cab, x0 + 0.35, z0 + 0.35, x1 - 0.35, z1 - 0.35, y, y + 0.75, CREAM, PAINT)
        w.box(cab, x0 + 0.5, z0 + 0.5, x1 - 0.5, z1 - 0.5, y + 0.75, y + 0.8, DARK, PAINT)
        cx, cz, hw = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2 - 0.35
        for s in (-1, 1):                                                                                          # the glass leans outwards, as in every tower
            for t in np.linspace(-hw, hw, 5):
                w.beam(cab, (cx + t, y + 0.72, cz + s * hw), (cx + t * 1.12, y + 2.2, cz + s * (hw + 0.28)), 0.07, WHITE, PAINT)
                w.beam(cab, (cx + s * hw, y + 0.72, cz + t), (cx + s * (hw + 0.28), y + 2.2, cz + t * 1.12), 0.07, WHITE, PAINT)
            bx, by = w.W(cx, cz + s * (hw + 0.13))
            cab.box((bx, by, y + 1.47), (hw * 2.12, 0.02, 1.46), GLASS, METAL, rot=(s * 10.7, 0, 0), jitter=0.0)
            bx, by = w.W(cx + s * (hw + 0.13), cz)
            cab.box((bx, by, y + 1.47), (0.02, hw * 2.12, 1.46), GLASS, METAL, rot=(0, s * 10.7, 0), jitter=0.0)
        w.box(cab, x0 - 0.15, z0 - 0.15, x1 + 0.15, z1 + 0.15, y + 2.2, y + 2.42, WHITE, PAINT, bevel=0.04)
        w.box(cab, cx - 0.9, cz - 0.9, cx + 0.9, cz + 0.9, y + 2.42, y + 2.6, "#4c4e4d", PAINT)
        w.cyl(cab, cx, cz, y + 2.6, 0.03, 2.4, STEEL, METAL, segs=8)
        for k in range(3):
            w.cyl(cab, cx - 1.6 + k * 1.6, z0 + 0.5, y + 2.42, 0.015, 1.1 + 0.3 * (k % 2), STEEL, METAL, segs=6)
        w.cyl(cab, cx, cz, y + 4.95, 0.11, 0.16, RED, PAINT, segs=14)
        w.box(cab, cx - 1.5, cz - 0.4, cx + 1.5, cz + 0.4, y + 0.8, y + 1.05, GREEN, PAINT, bevel=0.03)                       # the controller's desk
        for k in range(4):
            w.box(cab, cx - 1.3 + k * 0.7, cz + 0.05, cx - 0.9 + k * 0.7, cz + 0.3, y + 1.05, y + 1.25, BLACK, PAINT, bevel=0.02)
        # ============================================================================ the fire tender's shed, open to the east
        x0, z0, x1, z1 = SHED
        p, h = P["ft_base"], 3.1
        H.floor(w, p, SHED)
        H.wall(w, p, "x", x0, x1, z0, -1, h, M.BR)
        H.wall(w, p, "x", x0, x1, z1, 1, h, M.BR, [(205.4, 207.2, 1.2, 2.3)])
        H.window(w, p, "x", 205.4, 207.2, 1.2, 2.3, z1, 1, 3)
        H.wall(w, p, "z", z0 + H.T, z1 - H.T, x0, -1, h, M.BR)
        H.wall(w, p, "z", z0 + H.T, z1 - H.T, x1, 1, h, M.BR, [(-7.2, -3.2, 0.0, 2.75)])
        for z in (-7.2, -3.2):                                                                                      # two red doors, folded back
            a, b = sorted((z, z + (-0.75 if z < -5 else 0.75)))
            w.box(p, x1 + 0.03, a, x1 + 0.1, b, 0.06, 2.72, RED, PAINT, bevel=0.01)
            w.box(p, x1 + 0.1, a + 0.12, x1 + 0.11, b - 0.12, 1.5, 2.4, GLASS, PAINT)
        q = P["ft_roof"]
        H.gable_roof(w, q, SHED, h + 0.08, 1.0, "#9a5a48", "x")
        for at, sg in ((x1, 1), (x0, -1)):
            H.gable_end(w, q, SHED, h + 0.08, 0.89, at, sg, M.BR, "x")
        w.box(q, x1 + 0.0, -5.5, x1 + 0.12, -4.9, 3.25, 3.75, RED, PAINT, bevel=0.03)                                       # the bell's board and the bell
        w.cyl(q, x1 + 0.22, -5.2, 3.3, 0.1, 0.16, "#c79a3a", METAL, segs=12, radius2=0.05)
        ft = HDPart("ft_tender_m", seed=8590)
        ox, oz = tender(ft)
        e = anchor("ft_tender", w.B(ox, 0, oz), r)
        w.under(ft, mats, e, (ox, 0, oz))
        # ============================================================================ the air-show stand: three rows under a striped canopy, facing the runway
        p = P["as_stand"]
        x0, z0, x1, z1 = STAND
        rows = [(z1 - 0.7, 0.42), (z1 - 1.75, 0.82), (z1 - 2.8, 1.22)]
        for z, y in rows:
            for k in range(8):
                a, b = x0 + 0.1 + k * 1.85, x0 + 0.1 + (k + 1) * 1.85 - 0.012
                w.box(p, a, z - 0.62, b, z + 0.46, y - 0.43, y - 0.38, WOOD, PAINT, jitter=0.05)
                w.box(p, a, z - 0.34, b, z + 0.02, y, y + 0.05, WOOD, PAINT, jitter=0.05)
            for x in np.linspace(x0 + 0.3, x1 - 0.3, 9):
                w.box(p, x - 0.03, z - 0.28, x + 0.03, z - 0.04, y - 0.38, y, GREEN, METAL, jitter=0.0)
        for x in np.linspace(x0 + 0.1, x1 - 0.1, 8):
            w.beam(p, (x, 0.02, z1 - 0.3), (x, 0.82, z0 + 0.5), 0.09, GREEN, PAINT)
            w.box(p, x - 0.05, z0 + 0.2, x + 0.05, z0 + 0.3, 0.0, 3.9, GREEN, PAINT)
            w.beam(p, (x, 3.85, z0 + 0.25), (x, 4.35, z1 - 0.5), 0.07, GREEN, PAINT)
            w.beam(p, (x, 2.8, z0 + 0.25), (x, 4.1, z0 + 1.9), 0.05, GREEN, PAINT)
        for k in range(15):
            a, b = x0 + k * 1.0, x0 + (k + 1) * 1.0 - 0.01
            w.box(p, a, z0 + 0.12, b, z0 + 0.17, 0.1, 2.7, BAND if k % 2 else "#2c4c61", PAINT, jitter=0.03)
            bx, by = w.W((a + b) / 2, (z0 + z1) / 2 - 0.15)
            p.box((bx, by, 4.16), (b - a + 0.01, 3.95, 0.04), "#d0a13a" if k % 2 else "#efe9da", PAINT, rot=(7.0, 0, 0), jitter=0.02)
        for x in (x0, x1):
            rail(p, x, z0 + 0.3, x, z1 - 0.2, 0.0, 2.0)
        rail(p, x0, z1 - 0.02, x1, z1 - 0.02, 0.0, 0.92)
        for k in range(4):
            w.cyl(p, x0 + 0.5 + k * 4.65, z1 - 0.5, 4.3, 0.02, 0.8, WHITE, PAINT, segs=6)
        for n in P:
            w.seen(P[n])
            P[n].to_object(mats, parent=r)
    finally:
        M.w, M.SIDES = keep, "NSEW"
    y = 6.2 + 0.18
    for nme, at in [("hg_sign", (185.0, 4.1, HANG[3] + 0.52)), ("hc_sign", (208.9, 2.62, CREW[3] + 0.1)), ("ct_lamp", (206.5, y + 5.05, 2.9)), ("ct_stand", (206.5, y + 0.02, 2.1)), ("jt_stack", (222.0, 7.4, -15.2)), ("jt_window", (212.9, 1.6, -13.2))] + [(f"st_row{c}", (STAND[0] + 0.6, yy + 0.05, z - 0.16)) for c, (z, yy) in zip("ABC", rows)]:
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.03, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("p16hangar_hd", mats, meta, [("", ()), ("_inside", ("hg_roof", "hg_south", "jt_roof", "jt_south", "hc_roof", "hc_south", "ft_roof") + tuple(f"hg_leaf{n}_m" for n in range(6)))], BAND)
    return r, meta
