"""The Dunmore 6x6 lorry, HD (Level 13, build 0.64): the works' first army contract.

A bonneted six-wheel-drive cargo lorry in bronze green, canvas over hoops on its bed. Along x, its nose to +x, its origin on the
ground at its middle. It is built up in the build bay from a bare frame, tested on the track, parked for the handover, and
driven away in the army's convoy. No weapon and no fitting for one.

Nodes: du_frame (chassis, axles, springs), du_wheels, du_front (bonnet, engine bay, wings, bumper), du_cab, du_body (the cargo
bed), du_tilt (its canvas), du_engine (the engine under the bonnet, seen while it is built). Anchors: du_seat, du_smoke,
du_plateF, du_plateR, du_star (the door, for the works' plate).
5.6 long, 2.4 wide, 2.7 high.
"""
import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
GRN, GRN_D, GRN_L, CANVAS, CANVAS_D, STEEL, DARK, BLACK, GLASS, WHITE, RED, WOOD, TEAL = "#55643a", "#434f2e", "#64744a", "#6d6b48", "#5a583a", "#8f9593", "#2b2e30", "#1d1f22", "#8fa9b2", "#e6e6e0", "#b3261e", "#5f5a3c", "#3f6f73"


def wedge(p, pts, z0, z1, col, mat=PAINT, **kw):
    p.prism([(x, y) for x, y in pts], abs(z1 - z0), col, mat, plane="XZ", offset=-(z0 + z1) / 2, **kw)


def wheel(p, x, z, r=0.47, wd=0.3):
    w.zcyl(p, x, r, z - wd / 2, z + wd / 2, r, BLACK, PAINT, segs=26)
    for k in range(16):                                                                      # tread blocks
        a = k * np.pi / 8
        bx, by = w.W(x + np.cos(a) * r, z)
        p.box((bx, by, r + np.sin(a) * r), (0.05, wd * 0.96, 0.09), "#26282a", PAINT, rot=(0, -np.degrees(a), 0), jitter=0.02)
    s = 1 if z > 0 else -1
    w.zcyl(p, x, r, z - wd / 2 - 0.01, z + wd / 2 + 0.01, r * 0.58, GRN_D, PAINT, segs=18)
    w.zcyl(p, x, r, z + s * wd / 2 - 0.02, z + s * wd / 2 + 0.05, r * 0.24, GRN, PAINT, segs=12)
    for k in range(6):
        a = k * np.pi / 3
        w.zcyl(p, x + np.cos(a) * r * 0.4, r + np.sin(a) * r * 0.4, z + s * wd / 2, z + s * wd / 2 + 0.03, 0.022, STEEL, METAL, segs=6)


def build(mats):
    mats = flag_materials(mats)
    r = root("dunmore_hd")
    p = HDPart("du_frame", seed=7101)
    for s in (-0.4, 0.4):
        w.box(p, -2.7, s - 0.04, 2.55, s + 0.04, 0.68, 0.88, DARK, PAINT, jitter=0.02)
    for x in (-2.6, -1.9, -1.0, 0.0, 0.9, 1.9, 2.45):
        w.box(p, x - 0.045, -0.4, x + 0.045, 0.4, 0.72, 0.84, DARK, PAINT, jitter=0.02)
    for x in (1.72, -0.95, -2.02):                                                             # three driven axles, their diffs and springs
        w.zcyl(p, x, 0.47, -0.92, 0.92, 0.07, DARK, METAL, segs=12)
        w.zcyl(p, x, 0.47, -0.15, 0.15, 0.17, DARK, METAL, segs=16)
        for s in (-0.52, 0.52):
            w.box(p, x - 0.46, s - 0.04, x + 0.46, s + 0.04, 0.58, 0.65, STEEL, METAL)
    w.xcyl(p, -0.85, 1.5, 0.62, 0.0, 0.05, STEEL, METAL, segs=10)
    w.box(p, 0.2, -0.24, 0.55, 0.24, 0.45, 0.72, DARK, METAL, bevel=0.03)
    for s in (-1, 1):
        w.box(p, -0.3, s * 0.5, 0.36, s * 0.98, 0.5, 0.86, GRN_D, PAINT, bevel=0.03)                # tanks and lockers under the cab
    w.box(p, -2.84, -0.14, -2.7, 0.14, 0.62, 0.8, DARK, METAL)                                      # tow hook
    p.to_object(mats, parent=r)
    p = HDPart("du_wheels", seed=7102)
    for x in (1.72, -0.95, -2.02):
        for s in (-1, 1):
            wheel(p, x, s * 0.99)
    p.to_object(mats, parent=r)
    p = HDPart("du_engine", seed=7103)
    w.box(p, 1.2, -0.24, 2.2, 0.24, 0.9, 1.22, TEAL, PAINT, bevel=0.02)
    w.box(p, 1.22, -0.18, 2.18, 0.18, 1.22, 1.36, TEAL, PAINT, bevel=0.015)
    for k in range(6):
        w.box(p, 1.26 + k * 0.155, -0.12, 1.39 + k * 0.155, 0.12, 1.36, 1.43, STEEL, METAL, bevel=0.015)
    w.xcyl(p, 1.26, 2.12, 1.24, 0.31, 0.045, "#8a5a42", METAL, segs=10)
    w.xcyl(p, 2.22, 2.28, 1.2, 0.0, 0.24, RED, PAINT, segs=20)
    p.to_object(mats, parent=r)
    p = HDPart("du_front", seed=7104)
    wedge(p, [(1.02, 1.0), (2.5, 1.0), (2.54, 1.5), (1.02, 1.62)], -0.52, 0.52, GRN)                   # the bonnet
    w.box(p, 2.5, -0.5, 2.58, 0.5, 0.86, 1.48, GRN_D, PAINT)                                           # grille of upright bars
    for k in range(9):
        w.box(p, 2.58, -0.42 + k * 0.105 - 0.022, 2.6, -0.42 + k * 0.105 + 0.022, 0.92, 1.42, GRN_L, PAINT, jitter=0.0)
    for s in (-1, 1):
        for k in range(5):
            w.box(p, 1.2 + k * 0.24, s * 0.52, 1.36 + k * 0.24, s * 0.53, 1.12, 1.42, GRN_D, PAINT, jitter=0.0)
        wedge(p, [(1.05, 0.88), (1.1, 1.1), (1.32, 1.22), (2.12, 1.22), (2.42, 1.08), (2.5, 0.8), (2.44, 0.78), (2.34, 1.02), (2.08, 1.14), (1.36, 1.14), (1.18, 1.05), (1.12, 0.88)], s * 0.54, s * 1.17, GRN)   # square wings
        w.box(p, 2.42, s * 0.62, 2.56, s * 0.96, 0.84, 1.12, GRN, PAINT, bevel=0.02)
        w.xcyl(p, 2.56, 2.6, 0.99, s * 0.79, 0.1, "#d5d8d6", METAL, segs=16)
        for k in (-0.09, 0.09):
            w.box(p, 2.6, s * 0.79 + k - 0.008, 2.615, s * 0.79 + k + 0.008, 0.86, 1.12, DARK, METAL, jitter=0.0)
    w.box(p, 2.58, -1.12, 2.74, 1.12, 0.6, 0.8, GRN_D, PAINT, bevel=0.02)                                  # the bumper; a tow eye each side
    for s in (-0.5, 0.5):
        w.box(p, 2.74, s - 0.05, 2.8, s + 0.05, 0.62, 0.78, DARK, METAL, bevel=0.015)
    p.to_object(mats, parent=r)
    p = HDPart("du_cab", seed=7105)
    w.box(p, -0.12, -1.02, 1.04, 1.02, 0.9, 1.62, GRN, PAINT, bevel=0.03)
    for x0, x1 in ((-0.12, -0.02), (0.92, 1.02)):
        for s in (-1, 1):
            w.box(p, x0, s * 1.0, x1, s * 0.92, 1.62, 2.22, GRN, PAINT)
    w.box(p, -0.12, -1.0, -0.06, 1.0, 1.62, 2.22, GRN, PAINT)
    w.box(p, 0.95, -0.92, 0.98, 0.92, 1.68, 2.16, GLASS, PAINT, jitter=0.0)
    w.box(p, 0.92, -0.035, 1.0, 0.035, 1.62, 2.22, GRN, PAINT)
    w.box(p, -0.2, -1.05, 1.1, 1.05, 2.22, 2.3, CANVAS, PAINT, bevel=0.03)                                 # the cab's canvas roof
    for s in (-1, 1):
        w.box(p, 0.02, s * 1.02, 0.9, s * 1.03, 0.98, 1.58, GRN_L, PAINT, jitter=0.0)                          # doors, steps, mirrors
        w.box(p, 0.1, s * 1.03, 0.24, s * 1.05, 1.42, 1.46, STEEL, METAL)
        w.box(p, 0.2, s * 0.98, 0.8, s * 1.16, 0.62, 0.68, DARK, METAL)
        w.box(p, 1.04, s * 1.05, 1.08, s * 1.26, 1.7, 2.02, DARK, METAL)
    w.box(p, 0.1, -0.86, 0.5, 0.86, 1.2, 1.3, CANVAS_D, PAINT, bevel=0.03)                                   # the bench
    w.box(p, 0.02, -0.86, 0.12, 0.86, 1.3, 1.75, CANVAS_D, PAINT, bevel=0.03)
    p.ring((0.72, -0.45, 1.62), 0.2, 0.175, 0.025, BLACK, PAINT, axis="X", segs=20)
    p.to_object(mats, parent=r)
    p = HDPart("du_body", seed=7106)
    w.box(p, -2.78, -1.16, -0.24, 1.16, 1.0, 1.12, WOOD, PAINT, jitter=0.03)
    for x in np.arange(-2.6, -0.3, 0.24):
        w.box(p, x - 0.006, -1.1, x + 0.006, 1.1, 1.12, 1.124, "#4a452c", PAINT, jitter=0.0)
    for s in (-1, 1):
        w.box(p, -2.78, s * 1.16, -0.24, s * 1.1, 1.12, 1.62, GRN, PAINT)
        for k in range(5):
            w.box(p, -2.72 + k * 0.6, s * 1.16, -2.64 + k * 0.6, s * 1.195, 0.94, 1.66, GRN_D, PAINT)
        w.box(p, -2.6, s * 1.08, -0.4, s * 0.74, 1.42, 1.47, WOOD, PAINT)                                       # the slatted seats
        w.box(p, -2.86, s * 0.84, -2.79, s * 1.02, 0.7, 0.82, RED, PAINT)
        w.box(p, -2.84, s * 1.02, -2.76, s * 1.12, 0.36, 0.82, BLACK, PAINT)                                      # mud flaps
    w.box(p, -0.3, -1.16, -0.24, 1.16, 1.12, 2.0, GRN, PAINT)
    w.box(p, -2.82, -1.12, -2.76, 1.12, 1.0, 1.58, GRN, PAINT)
    p.to_object(mats, parent=r)
    p = HDPart("du_tilt", seed=7107)                                                                          # canvas over hoops: a rounded tilt, laced at the ends
    prof = [(1.17, 1.58), (1.17, 2.22), (1.05, 2.48), (0.8, 2.62), (0.4, 2.7), (0.0, 2.72)]
    ring = prof + [(-a, b) for a, b in reversed(prof[:-1])]
    for k in range(4):
        x0, x1 = -2.8 + k * 0.64, -2.8 + (k + 1) * 0.64
        for i in range(len(ring) - 1):
            (a, b), (c, d) = ring[i], ring[i + 1]
            m = ((a + c) / 2, (b + d) / 2)
            L = float(np.hypot(c - a, d - b))
            ang = float(np.arctan2(d - b, -(c - a)))
            bx, by = w.W((x0 + x1) / 2, m[0])
            p.box((bx, by, m[1]), (0.64, L + 0.03, 0.04), CANVAS if k % 2 else CANVAS_D, PAINT, rot=(np.degrees(ang), 0, 0), jitter=0.02)
        for i in range(len(ring) - 1):
            (a, b), (c, d) = ring[i], ring[i + 1]
            w.beam(p, (x0 + 0.01, b + 0.02, a), (x0 + 0.01, d + 0.02, c), 0.05, CANVAS_D, PAINT)
    w.box(p, -0.26, -1.12, -0.22, 1.12, 1.6, 2.5, CANVAS_D, PAINT)
    w.box(p, -2.82, -1.12, -2.79, 1.12, 1.58, 2.44, CANVAS_D, PAINT)
    w.box(p, -2.835, -0.5, -2.82, 0.5, 1.62, 2.3, "#3b3a28", PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    anchor("du_seat", w.B(0.34, 0.92, 0.45), r)
    anchor("du_smoke", w.B(-0.2, 0.7, -1.15), r)
    anchor("du_plateF", w.B(2.745, 0.7, 0), r)
    anchor("du_plateR", w.B(-2.83, 0.92, 0.0), r)
    anchor("du_star", w.B(0.46, 1.3, 1.035), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.2,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("dunmore_hd", mats, meta, [("", ()), ("_built", ("du_tilt", "du_body", "du_front", "du_cab"))], GRN)
    return r, meta
