"""The works' own power station, HD (Level 15, build 0.66; plans/level15_plan.png number 8, approved 22 Dec 2026).

East of plant 2: a glazed turbine hall with two sets in it, two steel stacks, a white oil tank in its bund, a transformer in its
own cage, the first pylon of the line over the river, and the oil company's tanker. Rectangles are plans/act4_layout.json,
"power". The game places it at world (26, 76); the tanker lies south of it, round its own origin.

Nodes: pw_base, pw_south, pw_roof (the last two fade), pw_sets (two turbines, their generators, condensers and pipes), pw_board
(the switchboard with its big lever's slot), pw_lever (an empty: the turbine switch, turns about z), pw_shaftA, pw_shaftB
(empties: the open couplings, turn about x), pw_lampG, pw_lampR, pw_yard (stacks, tank, bund, transformer, filler), pw_pylon;
tn_body, tn_wheels (the tanker, its nose to +x). Anchors: pw_smokeA, pw_smokeB, pw_line, pw_sign, tn_smoke, tn_side.
"""
import numpy as np

from assets import p14halls_hd as M
from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(26.0, 76.0)
BR, BAND, STEEL, DARK, BLACK, GREEN, GREEN_D, YEL, RED, WHITE, CREAM, CONC, GREY, TEAL = "#8a4a3a", "#34586f", "#9aa0a4", "#2b2e30", "#1d1f22", "#4f6e5a", "#33503f", "#e3a61e", "#b3261e", "#e6e6e0", "#ddd5c0", "#8d8a82", "#87908f", "#3f6f73"
HALL = (18.0, 71.4, 34.0, 80.0)


def turbine(p, z):
    """one set along x: steam turbine, coupling, generator, exciter, on a concrete block"""
    w.box(p, 21.0, z - 1.0, 31.5, z + 1.0, 0.03, 0.62, CONC, PAINT, bevel=0.03)
    for x0, x1, a, b, c in ((21.3, 22.5, 0.52, 0.72, GREEN), (22.5, 24.5, 0.72, 0.86, GREEN), (24.5, 25.1, 0.86, 0.6, GREEN)):   # the turbine's casing swells and narrows
        n = 5
        for i in range(n):
            q = a + (b - a) * (i + 0.5) / n
            w.xcyl(p, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, 1.42, z, q, c, PAINT, segs=26)
    for x in (21.3, 22.5, 24.5):
        w.xcyl(p, x - 0.05, x + 0.05, 1.42, z, 0.95 if x > 22 else 0.62, GREEN_D, PAINT, segs=26)
    w.box(p, 21.3, z - 0.98, 25.1, z + 0.98, 1.36, 1.46, GREEN_D, PAINT, bevel=0.012)                                             # the split line, its bolts
    for k in range(12):
        for s in (-0.93, 0.93):
            w.cyl(p, 21.5 + k * 0.31, z + s, 1.46, 0.03, 0.05, STEEL, METAL, segs=6)
    w.xcyl(p, 26.1, 29.6, 1.36, z, 0.8, TEAL, PAINT, segs=30)                                                                      # the generator, ribs and feet
    for k in range(6):
        w.xcyl(p, 26.3 + k * 0.62, 26.38 + k * 0.62, 1.36, z, 0.86, "#356064", PAINT, segs=30)
    w.box(p, 26.2, z - 0.86, 29.5, z + 0.86, 0.62, 1.0, TEAL, PAINT, bevel=0.03)
    w.box(p, 27.2, z - 0.4, 28.4, z + 0.4, 2.1, 2.42, TEAL, PAINT, bevel=0.03)
    w.xcyl(p, 29.6, 30.7, 1.36, z, 0.44, YEL, PAINT, segs=22)
    w.box(p, 29.8, z - 0.46, 30.6, z + 0.46, 0.62, 1.05, YEL, PAINT, bevel=0.02)
    for x in (25.2, 26.0):
        w.box(p, x - 0.1, z - 0.3, x + 0.1, z + 0.3, 0.62, 1.5, GREY, METAL, bevel=0.02)
    s = -1 if z < 75 else 1                                                                                                         # its steam main, lagged and banded, to the wall behind
    w.tube(p, [(23.4, 2.2, z), (23.4, 3.0, z), (23.4, 3.2, z + s * 0.2), (23.4, 3.2, z + s * 0.7)], 0.2, "#c9c4b4", PAINT, segs=14)
    for q in (0.3, 0.62):
        w.box(p, 23.18, z + s * q - 0.03, 23.62, z + s * q + 0.03, 2.98, 3.42, STEEL, METAL, jitter=0.0)
    w.cyl(p, 22.0, z, 2.1, 0.05, 0.5, STEEL, METAL, segs=10)
    p.ring((w.W(22.0, z)[0], w.W(22.0, z)[1], 2.6), 0.2, 0.16, 0.04, RED, PAINT, axis="Z", segs=22)
    for k in range(3):                                                                                                               # gauges on a little stand
        w.zcyl(p, 21.5 + k * 0.32, 1.32, z - s * 1.02, z - s * 1.06, 0.12, CREAM, PAINT, segs=16)


def build(mats):
    mats = flag_materials(mats)
    r = root("p15power_hd")
    save, M.w = M.w, w                                                                    # the same cladding and lamps as plant 2's halls, in this file's own axes
    P = {n: HDPart(n, seed=7600 + i) for i, n in enumerate(("pw_base", "pw_south", "pw_roof"))}
    h = 6.4
    M.modern(P, "pw", HALL, h, [("W", 74.6, 77.4, 3.4)],
             [("S", a, a + 2.6, 0.9, 5.3, 4) for a in (18.8, 22.0, 25.2, 28.4)] + [("S", 31.5, 33.2, 0.9, 5.3, 3)] + [("N", a, a + 2.6, 2.6, 5.3, 4) for a in (18.8, 22.0, 25.2, 28.4)] + [("E", z, z + 2.2, 1.7, 5.3, 3) for z in (72.6, 76.6)],
             tuple((x, 75.7) for x in (20.0, 24.0, 28.0, 32.0)))
    p = P["pw_base"]
    H.sliding_door(w, p, "z", 74.6, 77.4, 3.4, HALL[0] - 0.08, -1, BAND, slid=1.0, way=1)
    for z in (72.6, 76.8):
        M.guard_lines(p, (20.6, z - 0.2 if z < 75 else z - 0.2, 31.9, z + 2.2))
    q = P["pw_roof"]
    for x in (21.0, 26.0, 31.0):                                                                          # three big cowls
        w.cyl(q, x, 78.6, h + 0.25, 0.36, 0.7, GREY, METAL, segs=18)
        w.cyl(q, x, 78.6, h + 0.95, 0.56, 0.16, GREY, METAL, segs=18, radius2=0.3)
    M.lamp(P["pw_south"], 31.0, HALL[3], 5.6)
    for n in P:
        P[n].to_object(mats, parent=r)
    p = HDPart("pw_sets", seed=7610)
    turbine(p, 73.6)
    turbine(p, 77.8)
    for x in (20.75, 31.75):                                                                              # rails round the sets, open on the walk between them
        for z0, z1 in ((72.5, 74.7), (76.7, 78.9)):
            for z in np.linspace(z0, z1, 3):
                w.box(p, x - 0.02, z - 0.02, x + 0.02, z + 0.02, 0.03, 1.0, YEL, PAINT, jitter=0.0)
            w.box(p, x - 0.02, z0, x + 0.02, z1, 0.96, 1.0, YEL, PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    for nme, z in (("pw_shaftA", 73.6), ("pw_shaftB", 77.8)):
        e = anchor(nme, w.B(25.6, 1.36, z), r)
        p = HDPart(nme + "_m", seed=7611)
        w.xcyl(p, 25.1, 26.1, 1.36, z, 0.13, STEEL, METAL, segs=18)
        w.xcyl(p, 25.5, 25.7, 1.36, z, 0.3, STEEL, METAL, segs=24)
        for k in range(6):
            a = k * np.pi / 3
            w.xcyl(p, 25.44, 25.76, 1.36 + np.sin(a) * 0.22, z + np.cos(a) * 0.22, 0.035, RED if k == 0 else DARK, METAL, segs=8)
        w.under(p, mats, e, (25.6, 1.36, z))
    p = HDPart("pw_board", seed=7612)                                                                      # the switchboard on the west wall, north of the door
    w.box(p, 18.3, 71.75, 18.9, 74.3, 0.03, 2.3, "#5b6f68", PAINT, bevel=0.02)
    for k in range(5):
        w.xcyl(p, 18.9, 18.93, 1.85, 72.0 + k * 0.5, 0.15, CREAM, PAINT, segs=18)
        w.box(p, 18.93, 71.99 + k * 0.5, 18.935, 72.01 + k * 0.5, 1.85, 1.97, BLACK, PAINT, jitter=0.0)
        w.xcyl(p, 18.9, 18.94, 1.5, 72.0 + k * 0.5, 0.04, (RED, "#3f8f4a", YEL)[k % 3], PAINT, segs=10)
    w.box(p, 18.9, 72.9, 18.96, 73.2, 0.75, 1.35, DARK, METAL, bevel=0.012)
    p.to_object(mats, parent=r)
    e = anchor("pw_lever", w.B(18.96, 1.05, 73.05), r)
    p = HDPart("pw_lever_m", seed=7613)
    w.beam(p, (18.96, 1.05, 73.05), (19.2, 1.45, 73.05), 0.045, STEEL, METAL)
    w.zcyl(p, 19.2, 1.45, 72.93, 73.17, 0.035, RED, PAINT, segs=12)
    w.under(p, mats, e, (18.96, 1.05, 73.05))
    for nme, z in (("pw_lampG", 74.05), ("pw_lampR", 71.95)):
        g = HDPart(nme, seed=7614)
        w.cyl(g, 18.6, z, 2.3, 0.07, 0.15, "lamp", LAMP, segs=12)
        g.to_object(mats, parent=r)
    # ============================================================================ the yard
    p = HDPart("pw_yard", seed=7620)
    for z in (73.2, 77.6):                                                                                # two steel stacks, guyed collar, red bands
        w.box(p, 34.65, z - 0.75, 36.15, z + 0.75, 0.0, 0.5, CONC, PAINT, bevel=0.03)
        w.cyl(p, 35.4, z, 0.5, 0.46, 9.2, "#b9beba", METAL, segs=26, radius2=0.38)
        for y, c in ((8.9, RED), (7.7, RED), (4.6, STEEL), (0.6, STEEL)):
            w.cyl(p, 35.4, z, y, 0.475 - y * 0.0082, 0.5 if c == RED else 0.1, c, PAINT, segs=26)
        w.cyl(p, 35.4, z, 9.7, 0.44, 0.12, DARK, METAL, segs=26)
        w.xcyl(p, 33.9, 35.1, 3.4, z, 0.3, GREY, METAL, segs=18)                                             # the duct from the hall
        for k in range(22):                                                                               # a ladder up each
            w.box(p, 35.82 - k * 0.004, z - 0.16, 35.85 - k * 0.004, z + 0.16, 0.8 + k * 0.4, 0.82 + k * 0.4, STEEL, METAL, jitter=0.0)
        for s in (-0.17, 0.17):
            w.beam(p, (35.88, 0.7, z + s), (35.8, 9.5, z + s), 0.025, STEEL, METAL)
    x0, z0, x1, z1 = 29.4, 81.6, 36.8, 87.0                                                                 # the bund: a brick wall that would hold all of it
    for a, b, c, d in ((x0, z0, x1, z0 + 0.25), (x0, z1 - 0.25, x1, z1), (x0, z0, x0 + 0.25, z1), (x1 - 0.25, z0, x1, z1)):
        w.box(p, a, b, c, d, 0.0, 0.85, BR, 3)
        w.box(p, a - 0.03, b - 0.03, c + 0.03, d + 0.03, 0.85, 0.93, CONC, PAINT)
    w.box(p, x0 + 0.2, z0 + 0.2, x1 - 0.2, z1 - 0.2, 0.0, 0.05, "#7c7970", PAINT)
    cx, cz = 33.1, 84.3
    w.cyl(p, cx, cz, 0.05, 2.15, 3.1, WHITE, PAINT, segs=44)
    for y in (0.1, 1.1, 2.1, 3.0):
        w.cyl(p, cx, cz, y, 2.18, 0.06, "#cfcfc8", PAINT, segs=44)
    w.cyl(p, cx, cz, 3.15, 2.2, 0.42, WHITE, PAINT, segs=44, radius2=0.35)
    w.cyl(p, cx, cz, 3.5, 0.3, 0.2, GREY, METAL, segs=18)
    for k in range(14):                                                                                     # its stair winds round
        a = np.pi * 0.9 + k * 0.11
        bx, by = w.W(cx + np.cos(a) * 2.42, cz + np.sin(a) * 2.42)
        p.box((bx, by, 0.35 + k * 0.21), (0.5, 0.26, 0.03), YEL, METAL, rot=(0, 0, -np.degrees(a)), jitter=0.0)
    w.tube(p, [(x0 - 0.3, 0.7, 84.2), (x0 + 0.5, 0.95, 84.2), (cx - 2.1, 0.6, 84.2)], 0.07, RED, METAL, segs=10)              # the filler, its cap and drip tray
    w.xcyl(p, x0 - 0.42, x0 - 0.28, 0.7, 84.2, 0.11, STEEL, METAL, segs=14)
    w.box(p, x0 - 0.6, 83.9, x0 - 0.1, 84.5, 0.0, 0.1, DARK, METAL)
    x0, z0, x1, z1 = 16.2, 82.2, 21.4, 86.4                                                                  # the transformer behind its mesh
    w.box(p, x0, z0, x1, z1, 0.0, 0.1, CONC, PAINT)
    w.box(p, 17.7, 83.3, 19.9, 85.3, 0.1, 1.9, "#7d8b86", PAINT, bevel=0.04)
    for k in range(9):
        for z in (83.12, 85.48):
            w.box(p, 17.84 + k * 0.24, z - 0.16, 17.9 + k * 0.24, z + 0.16, 0.35, 1.7, "#6d7a76", METAL, jitter=0.0)
    w.xcyl(p, 18.0, 19.6, 2.25, 84.7, 0.24, "#7d8b86", PAINT, segs=18)
    for x in (18.2, 18.8, 19.4):
        for y in range(4):
            w.cyl(p, x, 83.9, 1.9 + y * 0.14, 0.09 - y * 0.008, 0.08, "#6b3a2a", PAINT, segs=14)
        w.cyl(p, x, 83.9, 2.46, 0.03, 0.14, STEEL, METAL, segs=8)
    for x in np.linspace(x0, x1, 5):
        for z in (z0, z1):
            w.box(p, x - 0.03, z - 0.03, x + 0.03, z + 0.03, 0.1, 2.1, GREEN_D, PAINT, jitter=0.0)
    for y in (0.3, 1.2, 2.06):
        for a, b, c, d in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)):
            w.box(p, min(a, c) - 0.015, min(b, d) - 0.015, max(a, c) + 0.015, max(b, d) + 0.015, y - 0.015, y + 0.015, GREEN_D, METAL, jitter=0.0)
    for k in range(1, 26):
        x = x0 + (x1 - x0) * k / 26
        for z in (z0, z1):
            w.box(p, x - 0.006, z - 0.006, x + 0.006, z + 0.006, 0.3, 2.06, STEEL, METAL, jitter=0.0)
    for k in range(1, 21):
        z = z0 + (z1 - z0) * k / 21
        for x in (x0, x1):
            w.box(p, x - 0.006, z - 0.006, x + 0.006, z + 0.006, 0.3, 2.06, STEEL, METAL, jitter=0.0)
    w.box(p, 18.5, z1 + 0.02, 19.1, z1 + 0.04, 1.3, 1.75, YEL, PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    p = HDPart("pw_pylon", seed=7630)                                                                          # a lattice tower, three arms
    cx, cz, hh = 35.2, 65.4, 11.0
    f = lambda y: 1.1 - 0.85 * min(1.0, y / 8.0)
    legs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ys = [0, 1.7, 3.3, 4.8, 6.1, 7.2, 8.1, 9.0, 9.9, hh]
    for sx, sz in legs:
        for a, b in zip(ys[:-1], ys[1:]):
            w.beam(p, (cx + sx * f(a), a, cz + sz * f(a)), (cx + sx * f(b), b, cz + sz * f(b)), 0.075, STEEL, METAL)
        w.box(p, cx + sx * 1.1 - 0.2, cz + sz * 1.1 - 0.2, cx + sx * 1.1 + 0.2, cz + sz * 1.1 + 0.2, 0.0, 0.22, CONC, PAINT)
    for i, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
        for k in range(4):
            (ax, az), (bx, bz) = legs[k], legs[(k + 1) % 4]
            if i % 2:
                (ax, az), (bx, bz) = (bx, bz), (ax, az)
            w.beam(p, (cx + ax * f(a), a, cz + az * f(a)), (cx + bx * f(b), b, cz + bz * f(b)), 0.04, STEEL, METAL)
            w.beam(p, (cx + ax * f(b), b, cz + az * f(b)), (cx + bx * f(b), b, cz + bz * f(b)), 0.035, STEEL, METAL)
    for y in (7.6, 8.8, 10.0):
        for s in (-1, 1):
            w.beam(p, (cx + s * 0.25, y, cz), (cx + s * 1.7, y + 0.1, cz), 0.055, STEEL, METAL)
            w.beam(p, (cx + s * 0.25, y + 0.5, cz), (cx + s * 1.7, y + 0.1, cz), 0.04, STEEL, METAL)
            for q in range(4):
                w.cyl(p, cx + s * 1.66, cz, y - 0.12 - q * 0.11, 0.07, 0.07, "#6b3a2a", PAINT, segs=10)
    p.to_object(mats, parent=r)
    # ============================================================================ the oil company's tanker, 6.4 long (stands south of the station in the file)
    ox, oz = 26.0, 93.0
    p = HDPart("tn_body", seed=7640)

    def bx(a0, z0, a1, z1, y0, y1, c, m=PAINT, **kw):
        w.box(p, ox + a0, oz + z0, ox + a1, oz + z1, y0, y1, c, m, **kw)
    for s in (-0.42, 0.42):
        bx(-3.1, s - 0.05, 3.0, s + 0.05, 0.62, 0.82, DARK)
    bx(1.5, -1.14, 3.1, 1.14, 0.62, 1.5, "#a3392f", bevel=0.05)
    bx(1.54, -1.1, 2.94, 1.1, 1.5, 2.36, "#a3392f", bevel=0.08)
    bx(2.94, -0.98, 2.965, 0.98, 1.56, 2.22, "#8fa9b2", jitter=0.0)
    for s in (-1, 1):
        bx(1.9, s * 1.1, 2.7, s * 1.112, 1.56, 2.2, "#8fa9b2", jitter=0.0)
        w.xcyl(p, ox + 3.08, ox + 3.14, 0.92, oz + s * 0.85, 0.11, "#d5d8d6", METAL, segs=16)
        bx(-3.22, s * 0.9 - 0.08, -3.18, s * 0.9 + 0.08, 0.86, 1.0, RED)
    bx(3.06, -1.1, 3.2, 1.1, 0.5, 0.7, DARK, bevel=0.02)
    for k in range(6):
        bx(3.1, -0.6, 3.112, 0.6, 1.02 + k * 0.07, 1.055 + k * 0.07, DARK, jitter=0.0)
    w.xcyl(p, ox - 3.1, ox + 1.32, 1.62, oz, 0.92, WHITE, PAINT, segs=34)                                          # the tank: white, one red band, three lids and a walkway
    w.xcyl(p, ox - 3.16, ox - 3.08, 1.62, oz, 0.8, "#cfcfc8", PAINT, segs=34)
    w.xcyl(p, ox + 1.3, ox + 1.38, 1.62, oz, 0.8, "#cfcfc8", PAINT, segs=34)
    w.xcyl(p, ox - 3.0, ox + 1.22, 1.62, oz, 0.926, WHITE, PAINT, segs=34)
    for x in (-1.6, -0.1):
        w.xcyl(p, ox + x - 0.03, ox + x + 0.03, 1.62, oz, 0.94, "#a3392f", PAINT, segs=34)
    for x in (-2.3, -0.85, 0.6):
        w.cyl(p, ox + x, oz, 2.5, 0.22, 0.12, STEEL, METAL, segs=18)
    bx(-2.9, 0.3, 1.1, 0.62, 2.44, 2.48, STEEL, METAL)
    bx(-3.0, -1.0, 1.2, 1.0, 0.72, 0.84, DARK)
    for s in (-1, 1):
        bx(-0.7, s * 0.62, 0.9, s * 1.08, 0.5, 0.78, DARK, bevel=0.02)
    w.tube(p, [(ox - 3.1, 0.9, oz + 0.3), (ox - 3.35, 0.8, oz + 0.3), (ox - 3.35, 0.7, oz - 0.2)], 0.06, BLACK, PAINT, segs=8)
    p.to_object(mats, parent=r)
    p = HDPart("tn_wheels", seed=7641)
    for x in (2.2, -1.5, -2.5):
        w.zcyl(p, ox + x, 0.46, oz - 0.95, oz + 0.95, 0.07, DARK, METAL, segs=10)
        for s in (-1, 1):
            w.zcyl(p, ox + x, 0.46, oz + s * 0.98 - 0.15, oz + s * 0.98 + 0.15, 0.46, BLACK, PAINT, segs=24)
            w.zcyl(p, ox + x, 0.46, oz + s * 1.0, oz + s * 1.14, 0.26, "#a3392f", PAINT, segs=18)
            w.zcyl(p, ox + x, 0.46, oz + s * 1.0, oz + s * 1.18, 0.1, STEEL, METAL, segs=12)
    p.to_object(mats, parent=r)
    M.w = save
    for nme, at in (("pw_smokeA", (35.4, 9.95, 73.2)), ("pw_smokeB", (35.4, 9.95, 77.6)), ("pw_line", (35.2, 10.0, 65.4)), ("pw_sign", (24.9, 5.75, HALL[3] + 0.1)), ("tn_smoke", (ox + 1.4, 0.6, oz - 1.0)), ("tn_side", (ox - 0.85, 1.62, oz + 0.95))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("p15power_hd", mats, meta, [("", ()), ("_inside", ("pw_roof", "pw_south"))], BAND)
    return r, meta
