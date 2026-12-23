"""The Mallory trainer jet, HD (Level 16, build 0.67): a small two-seater for flying schools, named after Gus.

Built in an airframe jig, towed to the hangar, flown once round the valley by Captain Hale and handed over. It is a school
aircraft: it carries nothing under its wings. Along x, its nose to +x, its origin on the ground at its middle.

Nodes, in the order it is built: ma_frame (ribs and stringers, spars: gone once it is skinned), ma_body, ma_wings, ma_tail,
ma_cockpit (two seats), ma_canopy (an empty at its rear hinge: turns about z to open), ma_gear (legs and wheels: hidden in
the air, when ma_doors shut the bays).
Anchors: ma_seat, ma_jet (the pipe), ma_tow (the nose leg), ma_numL, ma_numR (on the fin), ma_tipL, ma_tipR (wing lamps).
8.0 long, 7.6 wide, 2.65 high.
"""
import numpy as np

from ivlib.aero import Body, foil, seam
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
RED, RED_D, WHITE, GOLD, DARK, BLACK, STEEL, GLASS, PRIMER, ALU, CREAM, LEATHER = "#b3261e", "#8c1d18", "#e9e4d6", "#d0a13a", "#34383b", "#1b1d1f", "#9aa0a3", "#3b5361", "#8f9a63", "#b9bfc2", "#efe6cf", "#6d4a30"
PI = np.pi
BODY = Body(w, [(-3.8, 1.25, 0.22, 0.22, 0.22), (-3.4, 1.24, 0.28, 0.27, 0.28), (-2.4, 1.2, 0.36, 0.35, 0.38), (-1.2, 1.17, 0.43, 0.41, 0.48, 2.3),
                (0.0, 1.16, 0.46, 0.43, 0.5, 2.4), (1.2, 1.15, 0.45, 0.41, 0.44, 2.3), (2.3, 1.11, 0.37, 0.33, 0.36, 2.1), (3.1, 1.06, 0.26, 0.23, 0.26),
                (3.7, 1.02, 0.125, 0.12, 0.13), (3.92, 1.01, 0.045, 0.045, 0.045), (4.0, 1.01, 0.004, 0.004, 0.004)])
HOOD = Body(w, [(-1.0, 1.52, 0.05, 0.02, 0.14), (-0.55, 1.5, 0.33, 0.02, 0.28), (0.1, 1.48, 0.46, 0.02, 0.33), (1.05, 1.46, 0.43, 0.02, 0.34),
                (1.8, 1.42, 0.28, 0.02, 0.29), (2.35, 1.38, 0.06, 0.02, 0.17)], n=15)
WING = [(0.95, -1.3, 0.9, 0.3, 0.19), (0.72, -1.28, 0.92, 0.6, 0.175), (-0.02, -1.24, 1.02, 2.5, 0.11), (-0.42, -1.2, 1.08, 3.62, 0.075), (-0.72, -1.14, 1.09, 3.8, 0.03)]
TAILP = [(-2.72, -3.68, 1.96, 0.03, 0.085), (-3.1, -3.76, 1.97, 1.2, 0.05), (-3.34, -3.76, 1.97, 1.42, 0.02)]
FIN = [(-1.7, -3.62, 1.42, 0, 0.1), (-2.42, -3.7, 1.68, 0, 0.1), (-3.1, -3.86, 2.5, 0, 0.065), (-3.36, -3.86, 2.65, 0, 0.025)]


def side(st, s):
    return [(a, b, y, z * s, t) for a, b, y, z, t in st]


def wheel(p, x, z, r, wd):
    w.zcyl(p, x, r, z - wd / 2, z + wd / 2, r, BLACK, PAINT, segs=22)
    w.zcyl(p, x, r, z - wd / 2 - 0.008, z + wd / 2 + 0.008, r * 0.56, ALU, METAL, segs=18)
    w.zcyl(p, x, r, z - wd / 2 - 0.03, z + wd / 2 + 0.03, r * 0.17, DARK, METAL, segs=10)


def build(mats):
    mats = flag_materials(mats)
    r = root("mallory_hd")
    # ------------------------------------------------------------------------- the skeleton in the jig: ribs, stringers, spars, in green primer
    p = HDPart("ma_frame", seed=8101)
    for x in (-3.3, -2.8, -2.3, -1.8, -1.3, -0.8, -0.3, 0.2, 0.7, 1.2, 1.7, 2.2, 2.7, 3.2):
        BODY.skin(p, x - 0.018, x + 0.018, PRIMER, PAINT, m=1, grow=-0.02)
        BODY.skin(p, x + 0.018, x - 0.018, PRIMER, PAINT, m=1, grow=-0.055)
    for a in np.arange(0, 2 * PI, PI / 6):
        w.tube(p, BODY.line(-3.6, 3.5, a, -0.03, 16), 0.012, PRIMER, PAINT, segs=5)
    for s in (-1, 1):
        for k in (0.24, 0.66):                                                                             # two spars and the ribs of each wing
            w.beam(p, (WING[0][0] + (WING[0][1] - WING[0][0]) * k, 0.93, s * 0.2), (WING[3][0] + (WING[3][1] - WING[3][0]) * k, 1.08, s * 3.6), 0.05, PRIMER, PAINT)
        for z in (0.7, 1.2, 1.7, 2.2, 2.7, 3.2):
            q = [float(np.interp(z, [v[3] for v in WING], [v[i] for v in WING])) for i in range(3)]
            w.box(p, q[1] + 0.1, s * z - 0.012, q[0] - 0.05, s * z + 0.012, q[2] - 0.04, q[2] + 0.05, PRIMER, PAINT)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the body: white above, red below, a gold line between
    p = HDPart("ma_body", seed=8102)
    for a, b, m in ((-3.8, 0.0, 16), (0.0, 3.25, 14)):
        BODY.skin(p, a, b, WHITE, PAINT, arc=(0.0, PI), m=m)
        BODY.skin(p, a, b, RED, PAINT, arc=(PI, 2 * PI), m=m)
    BODY.skin(p, 3.25, 4.0, BLACK, PAINT, m=7)                                                                  # a black nose cone
    BODY.band(p, 3.25, 0.03, GOLD, PAINT)
    for s in (0.0, PI):
        w.tube(p, BODY.line(-3.75, 3.23, s, 0.0, 26), 0.013, GOLD, PAINT, segs=6)
    for x in (2.55, 1.75, 0.4, -0.7, -1.9, -2.9):                                                               # the seams between the panels
        BODY.band(p, x, 0.012, "#c9c4b6", PAINT, grow=0.0025, arc=(0.0, PI))
        BODY.band(p, x, 0.012, RED_D, PAINT, grow=0.0025, arc=(PI, 2 * PI))
    for x0, x1, a in ((-1.55, -1.2, 0.75), (-1.55, -1.2, PI - 0.75), (2.62, 2.95, 0.75), (2.62, 2.95, PI - 0.75)):         # hatches, lying on the skin
        BODY.skin(p, x0, x1, "#d6d0bf", PAINT, arc=(a - 0.24, a + 0.24), m=2, grow=0.005)
    pipe = Body(w, [(-3.98, 1.25, 0.19, 0.19, 0.19), (-3.7, 1.25, 0.225, 0.225, 0.225)], n=22)                    # the jet pipe
    pipe.skin(p, -3.98, -3.74, "#6d6660", METAL, m=2)
    w.xcyl(p, -3.955, -3.94, 1.25, 0, 0.165, BLACK, PAINT, segs=20)
    for s in (-1, 1):                                                                                        # an intake each side, its lip in bare metal
        q = Body(w, [(-1.25, 1.2, 0.06, 0.06, 0.03, 2.4, s * 0.46), (-0.5, 1.21, 0.2, 0.2, 0.11, 2.6, s * 0.5), (0.35, 1.22, 0.25, 0.25, 0.155, 2.8, s * 0.56), (1.0, 1.22, 0.24, 0.24, 0.15, 2.8, s * 0.6)], n=20)
        q.skin(p, -1.25, 0.94, WHITE, PAINT, m=10)
        q.skin(p, 0.94, 1.0, ALU, METAL, m=1)
        q.skin(p, 0.985, 0.975, BLACK, PAINT, m=1, grow=-0.02, caps=(True, False))
        w.box(p, 0.3, s * 0.42, 0.96, s * 0.47, 1.02, 1.42, WHITE, PAINT, bevel=0.01)                                 # the splitter
        w.box(p, -0.1, s * 0.705, 0.42, s * 0.722, 1.1, 1.34, RED, PAINT, bevel=0.006)                               # the works' flash
    w.box(p, -2.55, -0.03, -1.9, 0.03, 1.5, 1.62, WHITE, PAINT, bevel=0.02)                                          # the fairing before the fin
    w.cyl(p, -0.1, 0, 0.66, 0.012, 0.09, DARK, METAL, segs=6)                                                       # an aerial, a beacon
    w.cyl(p, -1.5, 0, 1.58, 0.04, 0.05, "#c4422f", PAINT, segs=12)
    w.xcyl(p, 3.96, 4.0, 1.01, 0, 0.012, STEEL, METAL, segs=6)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the wings
    p = HDPart("ma_wings", seed=8103)
    for s in (-1, 1):
        st = side(WING, s)
        foil(w, p, st[:3], RED, PAINT, m=2)
        foil(w, p, st[2:], WHITE, PAINT, m=2)                                                                   # white tips
        z = s * 2.5
        w.box(p, -1.25, z - 0.02, 0.0, z + 0.02, 1.0, 1.0755, GOLD, PAINT)
        for k, col in ((0.72, RED_D), (0.26, RED_D)):
            for q in (1, -1):
                seam(w, p, st, k, col, side=q, a=1, b=4)
        for z in (1.1, 1.75, 2.42):                                                                          # flap and aileron ends, hinge fairings below
            q = [float(np.interp(z, [v[3] for v in WING], [v[i] for v in WING])) for i in range(3)]
            w.box(p, q[1] + 0.02, s * z - 0.008, q[1] + 0.52, s * z + 0.008, q[2] - 0.012, q[2] + 0.05, RED_D, PAINT, jitter=0.0)
            w.box(p, q[1] - 0.06, s * (z - 0.25) - 0.02, q[1] + 0.4, s * (z - 0.25) + 0.02, q[2] - 0.1, q[2] - 0.03, RED, PAINT, bevel=0.012)
        w.xcyl(p, -0.62, -0.46, 1.09, s * 3.76, 0.028, "#c4322a" if s < 0 else "#2f8f4a", PAINT, segs=8)
        w.box(p, 0.6, s * 0.36, -1.2, s * 0.52, 0.86, 1.0, RED, PAINT, bevel=0.05)                                    # the root
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- fin and tailplane
    p = HDPart("ma_tail", seed=8104)
    foil(w, p, FIN[:3], RED, PAINT, up="z", m=2)
    foil(w, p, FIN[2:], WHITE, PAINT, up="z", m=2)
    for s in (-1, 1):
        foil(w, p, side(TAILP, s), RED, PAINT, m=2)
        for q in (1, -1):
            seam(w, p, side(TAILP, s), 0.68, RED_D, side=q, r=0.005)
        seam(w, p, FIN[:3], 0.72, RED_D, up="z", side=s, a=1, r=0.005)
        for x0, y0, x1, y1 in ((-2.9, 2.16, -3.62, 2.2), (-2.96, 2.24, -3.66, 2.28)):                                    # two gold bars across the fin
            w.box(p, x1, s * 0.044, x0 - 0.02, s * 0.056, y0, y1, GOLD, PAINT)
    w.xcyl(p, -3.92, -3.84, 2.56, 0, 0.02, WHITE, PAINT, segs=8)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the cockpit: two seats, one behind the other, two panels
    p = HDPart("ma_cockpit", seed=8105)
    w.box(p, -0.72, -0.25, 2.05, 0.25, 1.4, 1.505, DARK, PAINT, bevel=0.02)
    for x, y in ((0.98, 1.47), (-0.08, 1.5)):
        w.box(p, x - 0.16, -0.17, x + 0.2, 0.17, y, y + 0.09, LEATHER, PAINT, bevel=0.03)
        w.box(p, x - 0.24, -0.16, x - 0.13, 0.16, y + 0.02, y + 0.33, LEATHER, PAINT, bevel=0.03)
        w.box(p, x - 0.25, -0.09, x - 0.15, 0.09, y + 0.3, y + 0.36, BLACK, PAINT, bevel=0.02)
        w.box(p, x + 0.52, -0.23, x + 0.6, 0.23, 1.48, y + 0.17, BLACK, PAINT, bevel=0.02)
        for k in (-0.14, 0.0, 0.14):
            w.xcyl(p, x + 0.505, x + 0.522, y + 0.09, k, 0.04, CREAM, PAINT, segs=12)
        w.tube(p, [(x + 0.3, 1.5, 0), (x + 0.27, y + 0.12, 0)], 0.014, STEEL, METAL, segs=6)
        w.cyl(p, x + 0.27, 0, y + 0.12, 0.024, 0.05, BLACK, PAINT, segs=8)
    p.to_object(mats, parent=r)
    H = (-0.98, 1.52, 0)
    e = anchor("ma_canopy", w.B(*H), r)
    p = HDPart("ma_canopy_m", seed=8106)
    HOOD.skin(p, -1.0, 2.35, GLASS, METAL, arc=(0.0, PI), m=20)
    for x, wd in ((1.62, 0.05), (0.42, 0.045), (-0.55, 0.05)):
        HOOD.band(p, x, wd, WHITE, PAINT, arc=(0.0, PI), grow=0.007)
    for a in (0.02, PI - 0.02):
        w.tube(p, HOOD.line(-0.96, 2.3, a, 0.005, 16), 0.018, WHITE, PAINT, segs=6)
    w.under(p, mats, e, H)
    # ------------------------------------------------------------------------- the undercarriage, and the doors that shut over it in the air
    p = HDPart("ma_gear", seed=8107)
    w.tube(p, [(2.55, 0.92, 0), (2.55, 0.42, 0)], 0.036, STEEL, METAL, segs=10)
    w.tube(p, [(2.55, 0.46, 0), (2.48, 0.3, 0.075), (2.45, 0.19, 0.075)], 0.02, STEEL, METAL, segs=6)
    w.tube(p, [(2.55, 0.7, 0), (2.15, 0.9, 0)], 0.018, STEEL, METAL, segs=6)
    wheel(p, 2.45, 0, 0.19, 0.11)
    w.box(p, 2.2, 0.13, 2.75, 0.145, 0.52, 0.84, RED, PAINT, bevel=0.004)
    w.box(p, 2.2, -0.145, 2.75, -0.13, 0.52, 0.84, RED, PAINT, bevel=0.004)
    w.cyl(p, 2.62, 0, 0.5, 0.04, 0.05, "#e8e2c8", PAINT, segs=12)
    for s in (-1, 1):
        w.tube(p, [(-0.35, 0.95, s * 1.12), (-0.38, 0.5, s * 1.16), (-0.4, 0.26, s * 1.16)], 0.042, STEEL, METAL, segs=10)
        w.tube(p, [(-0.37, 0.62, s * 1.14), (-0.36, 0.92, s * 0.72)], 0.022, STEEL, METAL, segs=6)
        wheel(p, -0.4, s * 1.24, 0.26, 0.14)
        w.box(p, -0.58, s * 1.06, -0.18, s * 1.075, 0.44, 0.9, RED, PAINT, bevel=0.004)
    p.to_object(mats, parent=r)
    p = HDPart("ma_doors", seed=8108)
    BODY.skin(p, 2.2, 2.75, RED_D, PAINT, arc=(PI * 1.5 - 0.42, PI * 1.5 + 0.42), m=3, grow=0.004)
    for s in (-1, 1):
        w.box(p, -0.62, s * 0.7, -0.14, s * 1.36, 0.862, 0.874, RED_D, PAINT, bevel=0.004)
    p.to_object(mats, parent=r)
    for nme, at in (("ma_seat", (0.98, 1.56, 0)), ("ma_seat2", (-0.08, 1.59, 0)), ("ma_jet", (-4.0, 1.25, 0)), ("ma_tow", (2.75, 0.24, 0)), ("ma_numL", (-3.2, 1.8, -0.06)), ("ma_numR", (-3.2, 1.8, 0.06)),
                    ("ma_tipL", (-0.54, 1.09, -3.8)), ("ma_tipR", (-0.54, 1.09, 3.8)), ("ma_step", (0.9, 0, -1.2)), ("ma_plateL", (0.16, 1.22, -0.725)), ("ma_plateR", (0.16, 1.22, 0.725))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#b3261e", "#8c1d18"), "ao_dist": 0.35, "normal_radius": 0.01, "grain": 0.1,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("mallory_hd", mats, meta, [("", ("ma_frame", "ma_doors")), ("_frame", ("ma_body", "ma_wings", "ma_tail", "ma_canopy_m", "ma_gear", "ma_doors"))], WHITE)
    return r, meta
