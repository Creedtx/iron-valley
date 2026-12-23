"""The Founder jet, HD (Level 16, build 0.67): the finest machine the works ever builds, named after Walter Ashford, who began it.

Two engines, one seat, a long nose and a swept wing, in the works' dark blue and gold. It is built in an airframe jig, flown
once round the valley by Captain Hale and handed over, and it carries nothing at all: no hardpoints, no openings, no gun.
Along x, its nose to +x, its origin on the ground at its middle.

Nodes, in the order it is built: fo_frame (gone once it is skinned), fo_body, fo_wings, fo_tail, fo_cockpit, fo_canopy (an
empty at its rear hinge: turns about z to open), fo_gear (hidden in the air, when fo_doors shut the bays).
Anchors: fo_seat, fo_jetL, fo_jetR, fo_tow, fo_numL, fo_numR, fo_tipL, fo_tipR, fo_step, fo_plateL, fo_plateR.
8.4 long, 6.0 wide, 2.6 high.
"""
import numpy as np

from ivlib.aero import Body, foil, seam
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
NAVY, NAVY_D, NAVY_L, CREAM, GOLD, DARK, BLACK, STEEL, GLASS, PRIMER, ALU, LEATHER, BURNT = "#23395b", "#1a2b46", "#2f4a73", "#e9e4d6", "#d0a13a", "#34383b", "#1b1d1f", "#9aa0a3", "#3b5361", "#8f9a63", "#b9bfc2", "#6d4a30", "#6d6660"
PI = np.pi
NOSE = Body(w, [(-1.6, 1.42, 0.12, 0.3, 0.3, 2.2), (-0.6, 1.38, 0.24, 0.34, 0.4, 2.3), (0.6, 1.34, 0.32, 0.34, 0.42, 2.3), (1.7, 1.28, 0.33, 0.32, 0.38, 2.1), (2.6, 1.2, 0.26, 0.26, 0.29),
                (3.4, 1.12, 0.16, 0.16, 0.18), (4.0, 1.06, 0.06, 0.06, 0.07), (4.18, 1.045, 0.004, 0.004, 0.004)])
DUCT = [(-3.5, 1.2, 0.25, 0.25, 0.25, 2.0, 0.36), (-2.6, 1.2, 0.29, 0.3, 0.31, 2.3, 0.39), (-1.2, 1.18, 0.32, 0.32, 0.33, 2.8, 0.5), (0.2, 1.15, 0.31, 0.31, 0.27, 3.4, 0.6), (1.0, 1.15, 0.3, 0.32, 0.22, 3.6, 0.64)]
HOOD = Body(w, [(-0.35, 1.6, 0.03, 0.02, 0.1), (0.1, 1.6, 0.24, 0.02, 0.24), (0.7, 1.6, 0.35, 0.02, 0.29), (1.35, 1.57, 0.31, 0.02, 0.28), (1.95, 1.5, 0.12, 0.02, 0.2), (2.15, 1.45, 0.02, 0.02, 0.12)], n=15)
WING = [(1.5, -2.6, 1.3, 0.62, 0.15), (0.98, -2.6, 1.3, 1.0, 0.13), (0.05, -2.5, 1.27, 1.7, 0.1), (-1.5, -2.36, 1.22, 2.86, 0.05), (-1.8, -2.32, 1.215, 3.0, 0.02)]
TAILP = [(-2.55, -3.75, 1.2, 0.55, 0.08), (-3.3, -4.05, 1.18, 1.5, 0.045), (-3.5, -4.06, 1.18, 1.62, 0.02)]


def side(st, s):
    return [(a, b, y, z * s, t) for a, b, y, z, t in st]


def duct(s):
    return Body(w, [(*q[:6], s * q[6]) for q in DUCT], n=24)


def wheel(p, x, z, r, wd):
    w.zcyl(p, x, r, z - wd / 2, z + wd / 2, r, BLACK, PAINT, segs=22)
    w.zcyl(p, x, r, z - wd / 2 - 0.008, z + wd / 2 + 0.008, r * 0.56, ALU, METAL, segs=18)
    w.zcyl(p, x, r, z - wd / 2 - 0.03, z + wd / 2 + 0.03, r * 0.17, DARK, METAL, segs=10)


def fin(s):
    """a fin each side, leaning out a little: its stations, root to tip"""
    return [(-1.95, -3.62, 1.44, s * 0.6, 0.08), (-2.85, -3.86, 2.3, s * 0.78, 0.055), (-3.2, -3.92, 2.58, s * 0.84, 0.02)]


def build(mats):
    mats = flag_materials(mats)
    r = root("founder_hd")
    # ------------------------------------------------------------------------- the skeleton in the jig
    p = HDPart("fo_frame", seed=8301)
    for x in (-1.3, -0.7, -0.1, 0.5, 1.1, 1.7, 2.3, 2.9, 3.5):
        NOSE.skin(p, x - 0.018, x + 0.018, PRIMER, PAINT, m=1, grow=-0.02)
        NOSE.skin(p, x + 0.018, x - 0.018, PRIMER, PAINT, m=1, grow=-0.055)
    for a in np.arange(0, 2 * PI, PI / 4):
        w.tube(p, NOSE.line(-1.5, 3.7, a, -0.03, 14), 0.013, PRIMER, PAINT, segs=5)
    for s in (-1, 1):
        d = duct(s)
        for x in (-3.2, -2.6, -2.0, -1.4, -0.8, -0.2, 0.4, 0.95):
            d.skin(p, x - 0.016, x + 0.016, PRIMER, PAINT, m=1, grow=-0.015)
            d.skin(p, x + 0.016, x - 0.016, PRIMER, PAINT, m=1, grow=-0.05)
        for k in (0.22, 0.5, 0.74):
            a, b = WING[0], WING[3]
            w.beam(p, (a[0] + (a[1] - a[0]) * k, 1.29, s * 0.6), (b[0] + (b[1] - b[0]) * k, 1.22, s * 2.84), 0.045, PRIMER, PAINT)
        for z in (1.0, 1.4, 1.8, 2.2, 2.6):
            q = [float(np.interp(z, [v[3] for v in WING], [v[i] for v in WING])) for i in range(3)]
            w.box(p, q[1] + 0.1, s * z - 0.012, q[0] - 0.05, s * z + 0.012, q[2] - 0.035, q[2] + 0.04, PRIMER, PAINT)
        f = fin(s)
        for k in (0.25, 0.7):
            w.beam(p, tuple([f[0][0] + (f[0][1] - f[0][0]) * k, *f[0][2:4]]), tuple([f[1][0] + (f[1][1] - f[1][0]) * k, *f[1][2:4]]), 0.035, PRIMER, PAINT)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the body between its two engines
    p = HDPart("fo_body", seed=8302)
    NOSE.skin(p, -1.6, 3.3, NAVY, PAINT, arc=(-0.1, PI + 0.1), m=20)
    NOSE.skin(p, -1.6, 3.3, CREAM, PAINT, arc=(PI + 0.1, 2 * PI - 0.1), m=20)
    NOSE.skin(p, 3.3, 4.18, BLACK, PAINT, m=8)
    NOSE.band(p, 3.3, 0.03, GOLD, PAINT)
    for a in (-0.1, PI + 0.1):
        w.tube(p, NOSE.line(0.9, 3.28, a, 0.0, 14), 0.012, GOLD, PAINT, segs=6)
    for x in (2.75, 2.2, -0.75):
        NOSE.band(p, x, 0.012, NAVY_D, PAINT, grow=0.0025, arc=(-0.05, PI + 0.05))
    w.xcyl(p, 4.15, 4.5, 1.045, 0, 0.009, STEEL, METAL, segs=6)                                                      # the air-speed probe
    w.box(p, -3.0, -0.18, -1.2, 0.18, 1.12, 1.47, NAVY, PAINT, bevel=0.05)                                           # the back, between the pipes
    w.box(p, -3.42, -0.13, -2.9, 0.13, 1.14, 1.34, DARK, PAINT, bevel=0.05)
    for s in (-1, 1):
        d = duct(s)
        lo, hi = ((-0.35, PI + 0.35))
        d.skin(p, -3.1, 0.94, NAVY, PAINT, arc=(lo, hi), m=14)
        d.skin(p, -3.1, 0.94, CREAM, PAINT, arc=(PI + 0.35, 2 * PI - 0.35), m=14)
        d.skin(p, 0.94, 1.0, ALU, METAL, m=1)
        d.skin(p, 0.985, 0.975, BLACK, PAINT, m=1, grow=-0.02, caps=(True, False))
        d.skin(p, -3.5, -3.1, BURNT, METAL, m=3)                                                                  # the hot end, in petals
        for a in np.arange(0, 2 * PI, PI / 8):
            w.tube(p, d.line(-3.49, -3.12, a, 0.002, 3), 0.007, "#4b4642", METAL, segs=4)
        w.xcyl(p, -3.47, -3.45, 1.2, s * 0.36, 0.2, BLACK, PAINT, segs=20)
        for x in (0.3, -0.6, -1.6, -2.4):
            d.band(p, x, 0.012, NAVY_D, PAINT, grow=0.0025, arc=(-0.3, PI + 0.3))
        w.box(p, -0.15, s * 0.872, 0.55, s * 0.886, 1.2, 1.34, GOLD, PAINT, bevel=0.005)                               # the works' flash
        for x0 in (-2.0, -1.55):                                                                               # cooling grilles on the back
            for k in range(4):
                w.box(p, x0 + k * 0.07, s * 0.4, x0 + 0.035 + k * 0.07, s * 0.62, 1.485, 1.497, BLACK, PAINT, jitter=0.0)
    w.cyl(p, -1.0, 0, 1.52, 0.035, 0.05, "#c4422f", PAINT, segs=12)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the wings
    p = HDPart("fo_wings", seed=8303)
    for s in (-1, 1):
        st = side(WING, s)
        foil(w, p, st[:4], NAVY, PAINT, m=2)
        foil(w, p, st[3:], GOLD, PAINT)
        for k in (0.8, 0.12):
            for q in (1, -1):
                seam(w, p, st, k, NAVY_D, side=q, a=1, b=4)
        for z in (1.05, 1.85, 2.72):
            q = [float(np.interp(z, [v[3] for v in WING], [v[i] for v in WING])) for i in range(3)]
            w.box(p, q[1] + 0.02, s * z - 0.007, q[1] + 0.5, s * z + 0.007, q[2] - 0.01, q[2] + 0.036, NAVY_D, PAINT, jitter=0.0)
        foil(w, p, [(1.72, 0.6, 1.33, s * 0.4, 0.05), (1.35, 0.5, 1.32, s * 0.9, 0.03)], NAVY, PAINT)                   # the strake ahead of the wing
        w.xcyl(p, -1.86, -1.7, 1.225, s * 2.96, 0.024, "#c4322a" if s < 0 else "#2f8f4a", PAINT, segs=8)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- two fins and the tailplane
    p = HDPart("fo_tail", seed=8304)
    for s in (-1, 1):
        f = fin(s)
        foil(w, p, f[:2], NAVY, PAINT, up="z", m=2)
        foil(w, p, f[1:], GOLD, PAINT, up="z")
        for q in (1, -1):
            seam(w, p, f, 0.72, NAVY_D, up="z", side=q, r=0.005, b=2)
        foil(w, p, side(TAILP, s), NAVY, PAINT, m=2)
        seam(w, p, side(TAILP, s), 0.3, NAVY_D, r=0.005)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the one seat and its panel
    p = HDPart("fo_cockpit", seed=8305)
    w.box(p, -0.2, -0.23, 1.8, 0.23, 1.5, 1.61, DARK, PAINT, bevel=0.02)
    w.box(p, 0.5, -0.16, 0.86, 0.16, 1.58, 1.66, LEATHER, PAINT, bevel=0.03)
    w.box(p, 0.4, -0.15, 0.53, 0.15, 1.6, 1.86, LEATHER, PAINT, bevel=0.03)
    w.box(p, 0.4, -0.09, 0.5, 0.09, 1.84, 1.9, BLACK, PAINT, bevel=0.02)
    w.box(p, 1.2, -0.21, 1.34, 0.21, 1.58, 1.76, BLACK, PAINT, bevel=0.03)
    for k in (-0.13, 0.0, 0.13):
        w.xcyl(p, 1.185, 1.202, 1.69, k, 0.04, CREAM, PAINT, segs=12)
    w.tube(p, [(1.0, 1.6, 0), (0.97, 1.74, 0)], 0.014, STEEL, METAL, segs=6)
    w.cyl(p, 0.97, 0, 1.72, 0.022, 0.06, BLACK, PAINT, segs=8)
    p.to_object(mats, parent=r)
    H = (-0.33, 1.6, 0)
    e = anchor("fo_canopy", w.B(*H), r)
    p = HDPart("fo_canopy_m", seed=8306)
    HOOD.skin(p, -0.35, 2.15, GLASS, METAL, arc=(0.0, PI), m=18)
    for x, wd in ((1.5, 0.045), (0.12, 0.04)):
        HOOD.band(p, x, wd, NAVY_D, PAINT, arc=(0.0, PI), grow=0.007)
    for a in (0.02, PI - 0.02):
        w.tube(p, HOOD.line(-0.32, 2.12, a, 0.005, 16), 0.016, NAVY_D, PAINT, segs=6)
    w.under(p, mats, e, H)
    # ------------------------------------------------------------------------- the undercarriage; the doors that shut over it in the air
    p = HDPart("fo_gear", seed=8307)
    w.tube(p, [(2.3, 1.05, 0), (2.3, 0.44, 0)], 0.038, STEEL, METAL, segs=10)
    w.tube(p, [(2.3, 0.5, 0), (2.24, 0.32, 0.08), (2.2, 0.2, 0.08)], 0.02, STEEL, METAL, segs=6)
    w.tube(p, [(2.3, 0.76, 0), (1.85, 1.0, 0)], 0.018, STEEL, METAL, segs=6)
    wheel(p, 2.2, 0, 0.2, 0.11)
    for s in (-1, 1):
        w.box(p, 1.95, s * 0.15, 2.5, s * 0.165, 0.58, 0.98, CREAM, PAINT, bevel=0.004)
    w.cyl(p, 2.38, 0, 0.56, 0.04, 0.05, "#e8e2c8", PAINT, segs=12)
    for s in (-1, 1):
        w.tube(p, [(-0.75, 1.0, s * 0.72), (-0.82, 0.55, s * 0.86), (-0.85, 0.29, s * 0.88)], 0.046, STEEL, METAL, segs=10)
        w.tube(p, [(-0.8, 0.66, s * 0.84), (-0.35, 0.92, s * 0.7)], 0.022, STEEL, METAL, segs=6)
        wheel(p, -0.85, s * 0.97, 0.29, 0.16)
        w.box(p, -1.1, s * 0.77, -0.6, s * 0.785, 0.5, 0.9, CREAM, PAINT, bevel=0.004)
    p.to_object(mats, parent=r)
    p = HDPart("fo_doors", seed=8308)
    NOSE.skin(p, 1.95, 2.5, "#d6d0bf", PAINT, arc=(PI * 1.5 - 0.42, PI * 1.5 + 0.42), m=3, grow=0.004)
    for s in (-1, 1):
        duct(s).skin(p, -1.15, -0.4, "#d6d0bf", PAINT, arc=(PI * 1.5 - 0.6, PI * 1.5 + 0.6), m=3, grow=0.004)
    p.to_object(mats, parent=r)
    for nme, at in (("fo_seat", (0.68, 1.67, 0)), ("fo_jetL", (-3.5, 1.2, -0.36)), ("fo_jetR", (-3.5, 1.2, 0.36)), ("fo_tow", (2.5, 0.26, 0)), ("fo_numL", (-3.1, 1.86, -0.76)), ("fo_numR", (-3.1, 1.86, 0.76)),
                    ("fo_tipL", (-1.78, 1.225, -3.0)), ("fo_tipR", (-1.78, 1.225, 3.0)), ("fo_step", (0.9, 0, -1.3)), ("fo_plateL", (0.2, 1.27, -0.89)), ("fo_plateR", (0.2, 1.27, 0.89))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#23395b", "#1a2b46", "#2f4a73"), "ao_dist": 0.35, "normal_radius": 0.01, "grain": 0.1,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("founder_hd", mats, meta, [("", ("fo_frame", "fo_doors")), ("_frame", ("fo_body", "fo_wings", "fo_tail", "fo_canopy_m", "fo_gear", "fo_doors"))], NAVY)
    return r, meta
