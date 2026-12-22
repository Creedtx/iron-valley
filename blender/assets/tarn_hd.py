"""The Tarn, HD (Level 14, build 0.65): an unarmed amphibious carrier for people and stores.

A boat-shaped welded hull on eight wheels, bronze green. Along x, its nose to +x, its origin on the ground at its middle. The
robot cell welds the bare hull (ta_hull on its own), the vehicle hall gives it wheels, engine and hatches, it swims the ford
(two screws at the stern) and drives home. No weapon and no fitting for one.

Nodes: ta_hull (the hull with its wheel arches), ta_wheels (eight wheels, hubs, steps), ta_engine (seen while it is built),
ta_deck (engine louvres, exhaust, hatches, rails, boathooks, lamps), ta_vane (an empty: the bow board that is raised for the
water, turns about z), ta_screwL, ta_screwR (empties: the screws, turn about x). Clone: pl_plate (one armour plate, flat, 1.1 by
0.8). Anchors: ta_seat, ta_smoke, ta_plateF, ta_plateR, ta_side, ta_wake.
4.6 long, 2.5 wide, 1.95 high; floats with 0.75 m of its side dry.
"""
import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
GRN, GRN_D, GRN_L, STEEL, DARK, BLACK, GLASS, WHITE, RED, WOOD, TEAL, YEL = "#55643a", "#434f2e", "#64744a", "#8f9593", "#2b2e30", "#1d1f22", "#8fa9b2", "#e6e6e0", "#b3261e", "#8a6a45", "#3f6f73", "#e3a61e"
AX = (1.5, 0.52, -0.5, -1.48)                                          # four axles, all driven
R = 0.44


def wedge(p, pts, z0, z1, col, mat=PAINT, **kw):
    p.prism([(x, y) for x, y in pts], abs(z1 - z0), col, mat, plane="XZ", offset=-(z0 + z1) / 2, **kw)


def wheel(p, x, z, wd=0.28):
    s = 1 if z > 0 else -1
    w.zcyl(p, x, R, z - wd / 2, z + wd / 2, R, BLACK, PAINT, segs=24)
    for k in range(14):                                                                     # deep blocks for mud and river gravel
        a = k * np.pi / 7
        bx, by = w.W(x + np.cos(a) * R, z)
        p.box((bx, by, R + np.sin(a) * R), (0.05, wd * 0.96, 0.1), "#26282a", PAINT, rot=(0, -np.degrees(a), 0), jitter=0.02)
    w.zcyl(p, x, R, z + s * (wd / 2 - 0.02), z + s * (wd / 2 + 0.015), R * 0.6, GRN_D, PAINT, segs=18)
    w.zcyl(p, x, R, z + s * wd / 2, z + s * (wd / 2 + 0.07), R * 0.26, GRN, PAINT, segs=12)
    for k in range(5):
        a = k * np.pi * 0.4
        w.zcyl(p, x + np.cos(a) * R * 0.42, R + np.sin(a) * R * 0.42, z + s * wd / 2, z + s * (wd / 2 + 0.03), 0.024, STEEL, METAL, segs=6)


def build(mats):
    mats = flag_materials(mats)
    r = root("tarn_hd")
    # ------------------------------------------------------------------------- the hull: a boat with arches cut for the wheels
    p = HDPart("ta_hull", seed=7201)
    keel = [(-2.12, 0.62), (-1.95, 0.4), (1.45, 0.4), (2.22, 0.98), (2.24, 1.08), (1.5, 1.52), (-2.2, 1.52), (-2.26, 1.42)]
    wedge(p, keel, -0.78, 0.78, GRN)
    side = [(-2.24, 0.94), (2.12, 0.94), (2.24, 1.04), (1.5, 1.5), (-2.2, 1.5), (-2.28, 1.4)]                     # the sponsons over the wheels
    for s in (-1, 1):
        wedge(p, side, s * 0.78, s * 1.1, GRN)
        for x0, x1, t0, t1, b0, b1 in ((-2.2, 1.5, 1.1, 0.98, 1.5, 1.56),):
            a, b = sorted((s * t0, s * t1))
            w.box(p, x0, a, x1, b, b0, b1, GRN_L, PAINT, jitter=0.0)
        for x in (1.01, 0.01, -0.99):                                                          # webs between the arches
            wedge(p, [(x - 0.05, 0.42), (x + 0.05, 0.42), (x + 0.07, 0.95), (x - 0.07, 0.95)], s * 0.78, s * 1.05, GRN_D)
        for x in AX:                                                                          # the arch's lip
            pts = [(x + np.cos(a) * 0.53, 0.44 + np.sin(a) * 0.53, s * 1.105) for a in np.linspace(0.35 * np.pi - 0.62, np.pi - 0.48, 7)]
            w.tube(p, [q for q in pts if q[1] > 0.9] or pts[2:5], 0.018, GRN_D, METAL, segs=5)
        w.box(p, -2.0, s * 1.1, 1.38, s * 1.112, 1.17, 1.21, GRN_D, PAINT, jitter=0.0)               # the long weld seam, and the plates' joints
        for x in (-1.3, -0.35, 0.6):
            w.box(p, x - 0.014, s * 1.1, x + 0.014, s * 1.11, 0.98, 1.48, GRN_D, PAINT, jitter=0.0)
    for x in (-1.3, -0.35, 0.6):
        w.box(p, x - 0.014, -1.08, x + 0.014, 1.08, 1.52, 1.53, GRN_D, PAINT, jitter=0.0)
    for s in (-0.62, 0.62):                                                                     # tow eyes, bow and stern
        w.box(p, 2.12, s - 0.05, 2.3, s + 0.05, 0.92, 1.04, DARK, METAL, bevel=0.015)
        w.box(p, -2.36, s - 0.05, -2.2, s + 0.05, 0.72, 0.84, DARK, METAL, bevel=0.015)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- wheels
    p = HDPart("ta_wheels", seed=7202)
    for x in AX:
        w.zcyl(p, x, R, -0.86, 0.86, 0.06, DARK, METAL, segs=10)
        for s in (-1, 1):
            wheel(p, x, s * 0.96)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the engine, forward of the stern
    p = HDPart("ta_engine", seed=7203)
    w.box(p, -1.92, -0.3, -0.9, 0.3, 1.5, 1.72, TEAL, PAINT, bevel=0.02)
    for k in range(6):
        w.box(p, -1.88 + k * 0.165, -0.13, -1.74 + k * 0.165, 0.13, 1.72, 1.79, STEEL, METAL, bevel=0.015)
    w.xcyl(p, -1.86, -0.95, 1.6, 0.36, 0.045, "#8a5a42", METAL, segs=10)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the deck
    p = HDPart("ta_deck", seed=7204)
    w.box(p, -2.05, -0.72, -0.72, 0.72, 1.52, 1.84, GRN, PAINT, bevel=0.04)                          # the engine's cover, its louvres
    for k in range(8):
        w.box(p, -1.96 + k * 0.145, -0.6, -1.88 + k * 0.145, 0.6, 1.84, 1.86, GRN_D, PAINT, jitter=0.0)
    for s in (-1, 1):
        for k in range(5):
            w.box(p, -1.9 + k * 0.23, s * 0.72, -1.76 + k * 0.23, s * 0.73, 1.6, 1.78, GRN_D, PAINT, jitter=0.0)
    w.box(p, -0.62, -0.86, 1.42, 0.86, 1.52, 1.6, GRN, PAINT, bevel=0.02)                              # the crew deck
    wedge(p, [(1.42, 1.52), (1.72, 1.4), (1.62, 1.72), (1.3, 1.86), (0.62, 1.86), (0.62, 1.52)], -0.8, 0.8, GRN)   # a low wheelhouse with two windows
    for s in (-0.4, 0.4):
        bx, by = w.W(1.485, s)
        p.box((bx, by, 1.79), (0.34, 0.5, 0.02), GLASS, PAINT, rot=(0, 23.6, 0), jitter=0.0)
        w.cyl(p, 0.93, s, 1.86, 0.25, 0.05, GRN_L, PAINT, segs=20)                                       # two round hatches
        w.cyl(p, 0.93, s, 1.91, 0.06, 0.03, DARK, METAL, segs=10)
        w.box(p, 0.64, s - 0.07, 0.74, s + 0.07, 1.86, 1.93, DARK, METAL)
    for s in (-1, 1):
        w.box(p, 0.8, s * 0.8, 1.26, s * 0.81, 1.62, 1.78, GLASS, PAINT, jitter=0.0)
    w.box(p, -0.52, -0.66, 0.44, 0.66, 1.6, 1.68, "#6d6b48", PAINT, bevel=0.03)                          # the stores hold under its canvas
    for x in (-0.42, -0.02, 0.36):
        w.box(p, x - 0.02, -0.68, x + 0.02, 0.68, 1.68, 1.7, "#4a452c", PAINT, jitter=0.0)
    for s in (-1, 1):                                                                              # hand rails, a boathook, a lifebelt
        for x in (-1.9, -0.8, 0.4):
            w.cyl(p, x, s * 0.98, 1.5, 0.016, 0.26, STEEL, METAL, segs=6)
        w.tube(p, [(-1.9, 1.76, s * 0.98), (-0.8, 1.76, s * 0.98), (0.4, 1.76, s * 0.98)], 0.016, STEEL, METAL, segs=6)
        w.xcyl(p, 1.84, 1.9, 1.5, s * 0.72, 0.09, "#d5d8d6", METAL, segs=14)                               # headlamps, their guards
        w.box(p, 1.68, s * 0.65, 1.86, s * 0.79, 1.36, 1.56, GRN_D, PAINT)
        w.box(p, -2.3, s * 0.92, -2.24, s * 1.04, 1.28, 1.4, RED, PAINT)
    w.tube(p, [(-1.6, 1.58, -1.02), (0.3, 1.58, -1.02)], 0.022, WOOD, PAINT, segs=6)
    p.ring((-0.14, 0.93, 1.72), 0.25, 0.14, 0.07, WHITE, PAINT, axis="Y", segs=22)
    for k in range(4):
        a = k * np.pi / 2 + 0.78
        bx, by = w.W(-0.14 + np.cos(a) * 0.195, -0.93)
        p.box((bx, by, 1.72 + np.sin(a) * 0.195), (0.1, 0.08, 0.1), RED, PAINT, rot=(0, -np.degrees(a), 0), jitter=0.0)
    w.tube(p, [(-1.95, 1.6, 0.86), (-1.95, 1.95, 0.86), (-2.2, 2.0, 0.86)], 0.055, DARK, METAL, segs=10)      # the exhaust stands clear of the water
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the bow board and the screws
    e = anchor("ta_vane", w.B(1.98, 1.3, 0), r)
    p = HDPart("ta_vane_m", seed=7205)
    bx, by = w.W(1.78, 0)
    p.box((bx, by, 1.46), (0.5, 1.7, 0.035), GRN_L, PAINT, rot=(0, 31.5, 0), jitter=0.02)
    for s in (-0.6, 0, 0.6):
        bx, by = w.W(1.78, s)
        p.box((bx, by, 1.49), (0.5, 0.05, 0.03), GRN_D, PAINT, rot=(0, 31.5, 0), jitter=0.0)
    w.under(p, mats, e, (1.98, 1.3, 0))
    for nme, s in (("ta_screwL", -0.5), ("ta_screwR", 0.5)):
        e = anchor(nme, w.B(-2.32, 0.66, s), r)
        p = HDPart(nme + "_m", seed=7206)
        w.xcyl(p, -2.38, -2.12, 0.66, s, 0.045, "#c8a24a", METAL, segs=10)
        for k in range(3):
            a = k * 2 * np.pi / 3
            w.beam(p, (-2.33, 0.66, s), (-2.33, 0.66 + np.sin(a) * 0.17, s + np.cos(a) * 0.17), 0.07, "#c8a24a", METAL)
        w.under(p, mats, e, (-2.32, 0.66, s))
    p = HDPart("ta_guard", seed=7207)
    for s in (-0.5, 0.5):
        p.ring((-2.32, -s, 0.66), 0.23, 0.2, 0.14, GRN_D, PAINT, axis="X", segs=20)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- one armour plate, 1.1 by 0.8, its corners cropped (stands beside the carrier in the file)
    e = anchor("pl_plate", w.B(0, 0, 2.6), r)
    p = HDPart("pl_plate_m", seed=7208)
    pts = [(-0.55, 0.32), (-0.47, 0.4), (0.47, 0.4), (0.55, 0.32), (0.55, -0.32), (0.47, -0.4), (-0.47, -0.4), (-0.55, -0.32)]
    p.prism([(x, -2.6 - z) for x, z in pts], 0.045, "#74797a", METAL, plane="XY", offset=0.0225)
    w.box(p, -0.3, 2.42, 0.3, 2.45, 0.045, 0.047, "#c9ccc8", PAINT, jitter=0.0)
    w.under(p, mats, e, (0, 0, 2.6))
    for nme, at in (("ta_seat", (1.05, 1.35, 0.4)), ("ta_smoke", (-2.2, 2.02, 0.86)), ("ta_plateF", (2.2, 1.0, 0)), ("ta_plateR", (-2.3, 1.2, 0)), ("ta_side", (-0.9, 1.34, 1.115)), ("ta_wake", (-2.4, 0.7, 0))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.2,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("tarn_hd", mats, meta, [("", ()), ("_hull", ("ta_deck", "ta_wheels", "ta_vane_m", "ta_engine"))], GRN)
    return r, meta
