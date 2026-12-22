"""The Ironhill tank, HD (Level 15, build 0.66): the one tracked vehicle of the works' army contracts.

Welded in the robot cell, its turret from the turret line, its tracks from the track shop, joined in the tank hall and driven
round the proving ground. It is only ever built, tested and handed over: its gun is a plain closed tube with a canvas muzzle
cover, and nothing in the game can fire it. Along x, its nose to +x, its origin on the ground at its middle.

Nodes: ir_hull (the bare hull, as it leaves the robot cell), ir_wheels (road wheels, sprockets, idlers), ir_track (the pads of
both tracks: slide by a pad's pitch, 0.16 m, as it drives), ir_skirt (side plates, stowage, lamps, hatches of the hull),
ir_engine (the power pack, seen while it is built), ir_turret (an empty at the turret ring: turns about y; hangs from the crane
before it is lowered), tk_roll (one track rolled up, as it comes from the track shop: a clone of its own).
Anchors: ir_seat, ir_smoke, ir_plateF, ir_plateR, ir_side, ir_lift (under ir_turret: where the crane's slings meet).
5.6 long (hull), 2.9 wide, 2.15 high.
"""
import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
GRN, GRN_D, GRN_L, STEEL, DARK, BLACK, GLASS, WHITE, RED, TEAL, CANVAS, WOOD = "#55643a", "#434f2e", "#64744a", "#8f9593", "#2b2e30", "#1d1f22", "#8fa9b2", "#e6e6e0", "#b3261e", "#3f6f73", "#6d6b48", "#8a6a45"
ROAD = (1.62, 0.92, 0.22, -0.48, -1.18, -1.88)
Z = 1.16                                                                 # the middle of each track
RING = (0.05, 1.24)                                                      # the turret ring: x, y


def wedge(p, pts, z0, z1, col, mat=PAINT, **kw):
    p.prism([(x, y) for x, y in pts], abs(z1 - z0), col, mat, plane="XZ", offset=-(z0 + z1) / 2, **kw)


def loop():
    """the run of one track, pad by pad: (x, y, angle), 0.16 m apart"""
    pts = [(-1.98, 0.05)] + [(x, 0.05) for x in np.arange(-1.9, 1.75, 0.1)] + [(2.0, 0.17), (2.2, 0.36)]
    pts += [(2.24 + 0.33 * np.cos(a), 0.62 + 0.33 * np.sin(a)) for a in np.linspace(-0.7, np.pi / 2, 9)]
    pts += [(x, 0.95 - 0.035 * np.sin((x + 2.3) * 1.45) ** 2) for x in np.arange(2.1, -2.2, -0.1)]
    pts += [(-2.3 + 0.35 * np.cos(a), 0.6 + 0.35 * np.sin(a)) for a in np.linspace(np.pi / 2, np.pi * 1.5 - 0.72, 9)]
    P = np.array(pts + [pts[0]])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = round(d[-1] / 0.16)
    s = np.arange(n) * d[-1] / n
    x, y = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
    x2, y2 = np.interp((s + 0.06) % d[-1], d, P[:, 0]), np.interp((s + 0.06) % d[-1], d, P[:, 1])
    return list(zip(x, y, np.arctan2(y2 - y, x2 - x)))


def build(mats):
    mats = flag_materials(mats)
    r = root("ironhill_hd")
    # ------------------------------------------------------------------------- the hull: a low tub, a sloped nose, sponsons over the tracks
    p = HDPart("ir_hull", seed=7401)
    wedge(p, [(-2.62, 0.72), (-2.4, 0.42), (2.1, 0.42), (2.72, 0.84), (1.72, 1.2), (-2.62, 1.2)], -0.86, 0.86, GRN)
    for s in (-1, 1):
        wedge(p, [(-2.66, 1.0), (2.36, 1.0), (1.72, 1.2), (-2.66, 1.2)], s * 0.86, s * 1.42, GRN)
        for x in (-2.0, -1.0, 0.0, 1.0):                                                                 # weld seams between the plates
            w.box(p, x - 0.012, s * 0.86, x + 0.012, s * 1.42, 1.2, 1.207, GRN_D, PAINT, jitter=0.0)
        w.box(p, 2.4, s * 0.42 - 0.06, 2.72, s * 0.42 + 0.06, 0.62, 0.76, DARK, METAL, bevel=0.015)                # tow eyes
        w.box(p, -2.78, s * 0.5 - 0.06, -2.6, s * 0.5 + 0.06, 0.62, 0.76, DARK, METAL, bevel=0.015)
    w.cyl(p, RING[0], 0, 1.2, 0.82, 0.045, STEEL, METAL, segs=40)                                                # the ring, waiting for its turret
    w.cyl(p, RING[0], 0, 1.245, 0.72, 0.004, BLACK, PAINT, segs=36)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- wheels
    p = HDPart("ir_wheels", seed=7402)
    for s in (-1, 1):
        for x in ROAD:
            w.zcyl(p, x, 0.4, s * Z - 0.17, s * Z + 0.17, 0.32, BLACK, PAINT, segs=24)
            w.zcyl(p, x, 0.4, s * Z - 0.18, s * Z + 0.18, 0.24, GRN_D, PAINT, segs=20)
            w.zcyl(p, x, 0.4, s * (Z + 0.17), s * (Z + 0.23), 0.085, GRN, PAINT, segs=12)
            for k in range(6):
                a = k * np.pi / 3
                w.zcyl(p, x + np.cos(a) * 0.16, 0.4 + np.sin(a) * 0.16, s * (Z + 0.17), s * (Z + 0.195), 0.02, STEEL, METAL, segs=6)
        w.zcyl(p, -2.3, 0.6, s * Z - 0.14, s * Z + 0.14, 0.28, GRN_D, METAL, segs=22)                                # the sprocket and its teeth
        for k in range(12):
            a = k * np.pi / 6
            for q in (-0.12, 0.12):
                w.zcyl(p, -2.3 + np.cos(a) * 0.3, 0.6 + np.sin(a) * 0.3, s * Z + q - 0.015, s * Z + q + 0.015, 0.045, STEEL, METAL, segs=6)
        w.zcyl(p, -2.3, 0.6, s * (Z + 0.14), s * (Z + 0.2), 0.11, GRN, PAINT, segs=12)
        w.zcyl(p, 2.24, 0.62, s * Z - 0.15, s * Z + 0.15, 0.28, GRN_D, PAINT, segs=22)                                # the idler
        w.zcyl(p, 2.24, 0.62, s * (Z + 0.15), s * (Z + 0.19), 0.09, STEEL, METAL, segs=12)
    p.to_object(mats, parent=r)
    p = HDPart("ir_track", seed=7403)
    for s in (-1, 1):
        for x, y, a in loop():
            bx, by = w.W(x, s * Z)
            p.box((bx, by, y), (0.142, 0.44, 0.045), "#4a4c4e", METAL, rot=(0, -np.degrees(a), 0), jitter=0.05)
            p.box((bx + 0.03 * np.sin(a), by, y - 0.03 * np.cos(a)), (0.026, 0.44, 0.05), "#3c3e40", METAL, rot=(0, -np.degrees(a), 0), jitter=0.05)
            p.box((bx - 0.05 * np.sin(a), by, y + 0.05 * np.cos(a)), (0.05, 0.05, 0.07), "#5a5c5e", METAL, rot=(0, -np.degrees(a), 0), jitter=0.05)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the power pack, in its open bay
    p = HDPart("ir_engine", seed=7404)
    w.box(p, -2.3, -0.62, -1.1, 0.62, 1.2, 1.36, TEAL, PAINT, bevel=0.02)
    for s in (-0.3, 0.3):
        for k in range(6):
            w.box(p, -2.26 + k * 0.19, s - 0.13, -2.12 + k * 0.19, s + 0.13, 1.36, 1.44, STEEL, METAL, bevel=0.015)
    w.xcyl(p, -2.26, -1.14, 1.4, 0.0, 0.05, "#8a5a42", METAL, segs=10)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- what makes it whole: engine deck, skirts, stowage, lamps, hatch
    p = HDPart("ir_skirt", seed=7405)
    w.box(p, -2.56, -0.84, -1.0, 0.84, 1.2, 1.46, GRN, PAINT, bevel=0.03)
    for k in range(9):
        w.box(p, -2.46 + k * 0.15, -0.72, -2.38 + k * 0.15, 0.72, 1.46, 1.478, GRN_D, PAINT, jitter=0.0)
    for s in (-1, 1):
        for k in range(6):                                                                                 # skirts in six plates, scalloped below
            x0 = -2.5 + k * 0.8
            wedge(p, [(x0, 0.62), (x0 + 0.09, 0.54), (x0 + 0.68, 0.54), (x0 + 0.77, 0.62), (x0 + 0.77, 1.06), (x0, 1.06)], s * 1.42, s * 1.45, GRN_L if k % 2 else GRN)
            for x in (x0 + 0.12, x0 + 0.65):
                w.zcyl(p, x, 0.98, s * 1.45, s * 1.465, 0.022, STEEL, METAL, segs=6)
        w.box(p, 0.95, s * 0.98, 1.62, s * 1.38, 1.2, 1.4, GRN, PAINT, bevel=0.025)                              # lockers on the sponsons
        w.box(p, -0.95, s * 1.04, -0.2, s * 1.4, 1.2, 1.42, GRN, PAINT, bevel=0.025)
        w.xcyl(p, 2.28, 2.4, 1.13, s * 0.98, 0.085, "#d5d8d6", METAL, segs=16)
        w.box(p, 2.16, s * 0.86, 2.3, s * 1.1, 1.04, 1.24, GRN_D, PAINT, bevel=0.012)
        w.box(p, -2.7, s * 1.2, -2.65, s * 1.34, 1.06, 1.16, RED, PAINT)
        w.box(p, -2.72, s * 0.96, -2.0, s * 1.4, 1.2, 1.215, GRN_D, PAINT, jitter=0.0)
    w.cyl(p, 1.36, 0.0, 1.2, 0.25, 0.05, GRN_L, PAINT, segs=22)                                                    # the driver's hatch, three periscopes
    for k in (-0.24, 0, 0.24):
        w.box(p, 1.66, k - 0.07, 1.74, k + 0.07, 1.18, 1.27, GLASS, PAINT)
    w.tube(p, [(-1.9, 1.24, 1.24), (-0.4, 1.46, 1.24), (0.6, 1.24, 1.24)], 0.024, "#5b5d5c", METAL, segs=6)              # the tow cable
    w.box(p, -2.05, -1.38, -1.1, -1.02, 1.2, 1.24, WOOD, PAINT)                                                       # an unditching beam
    w.box(p, -2.0, -1.32, -1.15, -1.1, 1.24, 1.36, WOOD, PAINT)
    for s in (-0.5, 0.5):
        w.xcyl(p, -2.78, -2.52, 1.34, s, 0.07, "#6a5a4a", METAL, segs=12)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the turret
    T0 = (RING[0], RING[1], 0)
    e = anchor("ir_turret", w.B(*T0), r)
    p = HDPart("ir_turret_m", seed=7406)
    x0 = RING[0]
    w.cyl(p, x0, 0, 1.25, 0.8, 0.06, DARK, METAL, segs=36)
    top = [(x0 + 1.02, 0.42), (x0 + 0.62, 0.86), (x0 - 0.9, 0.86), (x0 - 1.3, 0.62), (x0 - 1.3, -0.62), (x0 - 0.9, -0.86), (x0 + 0.62, -0.86), (x0 + 1.02, -0.42)]
    p.prism([(x, -z) for x, z in top], 0.42, GRN, PAINT, plane="XY", offset=1.52)
    inner = [(x0 + 0.72, 0.34), (x0 + 0.46, 0.66), (x0 - 0.8, 0.66), (x0 - 1.1, 0.48), (x0 - 1.1, -0.48), (x0 - 0.8, -0.66), (x0 + 0.46, -0.66), (x0 + 0.72, -0.34)]
    p.prism([(x, -z) for x, z in inner], 0.1, GRN_L, PAINT, plane="XY", offset=1.78)
    w.box(p, x0 + 0.9, -0.3, x0 + 1.2, 0.3, 1.34, 1.7, GRN_D, PAINT, bevel=0.05)                                       # the mantlet; a plain closed tube, its end under canvas
    w.xcyl(p, x0 + 1.2, x0 + 3.0, 1.52, 0, 0.075, GRN, PAINT, segs=18)
    w.xcyl(p, x0 + 1.9, x0 + 2.2, 1.52, 0, 0.105, GRN_D, PAINT, segs=18)
    w.xcyl(p, x0 + 2.9, x0 + 3.06, 1.52, 0, 0.1, CANVAS, PAINT, segs=16)
    for z, rr in ((-0.32, 0.24), (0.32, 0.22)):                                                                       # commander's and loader's hatches
        w.cyl(p, x0 - 0.2, z, 1.83, rr, 0.07, GRN, PAINT, segs=24)
        w.cyl(p, x0 - 0.2, z, 1.9, rr * 0.86, 0.025, GRN_L, PAINT, segs=22)
        w.box(p, x0 - 0.2 - rr, z - 0.05, x0 - 0.1 - rr, z + 0.05, 1.86, 1.95, DARK, METAL)
    for k in range(5):
        a = k * np.pi / 5 - 0.6
        bx, by = w.W(x0 - 0.2 + np.cos(a) * 0.26, -0.32 + np.sin(a) * 0.26)
        p.box((bx, by, 1.87), (0.05, 0.1, 0.07), GLASS, PAINT, rot=(0, 0, -np.degrees(a)), jitter=0.0)
    w.box(p, x0 - 1.62, -0.6, x0 - 1.3, 0.6, 1.36, 1.68, GRN_D, PAINT, bevel=0.03)                                     # the bustle rack, rolled canvas on it
    w.zcyl(p, x0 - 1.46, 1.76, -0.52, 0.52, 0.09, CANVAS, PAINT, segs=12)
    w.cyl(p, x0 - 0.98, 0.5, 1.8, 0.012, 0.9, DARK, METAL, segs=6)                                                     # the wireless aerial
    for x, z in ((x0 + 0.5, 0.56), (x0 + 0.5, -0.56), (x0 - 0.94, 0.5), (x0 - 0.94, -0.5)):                                    # lifting eyes for the crane
        w.tube(p, [(x + np.cos(a) * 0.06, 1.82 + np.sin(a) * 0.07, z) for a in np.linspace(0, np.pi, 6)], 0.016, STEEL, METAL, segs=6)
    w.under(p, mats, e, T0)
    anchor("ir_lift", w.rel((x0 - 0.2, 2.9, 0), T0), e)
    # ------------------------------------------------------------------------- one track rolled up (stands beside the tank in the file)
    e = anchor("tk_roll", w.B(0, 0, 3.2), r)
    p = HDPart("tk_roll_m", seed=7407)
    a, rr = 0.0, 0.2
    while rr < 0.52:
        bx, by = w.W(np.cos(a) * rr, 3.2)
        p.box((bx, by, 0.54 + np.sin(a) * rr), (0.045, 0.44, 0.138), "#5a5c5e", METAL, rot=(0, -np.degrees(a), 0), jitter=0.05)
        da = 0.155 / rr
        a += da
        rr += 0.085 * da / (2 * np.pi)
    w.under(p, mats, e, (0, 0, 3.2))
    for nme, at in (("ir_seat", (1.36, 1.2, 0)), ("ir_smoke", (-2.8, 1.4, 0.5)), ("ir_plateF", (2.6, 0.72, 0)), ("ir_plateR", (-2.68, 0.95, 0)), ("ir_side", (0.3, 0.85, 1.46))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.2,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("ironhill_hd", mats, meta, [("", ()), ("_hull", ("ir_skirt", "ir_track", "ir_wheels", "ir_turret_m", "ir_engine", "tk_roll_m"))], GRN)
    return r, meta
