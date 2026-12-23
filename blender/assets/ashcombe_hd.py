"""The Ashcombe helicopter, HD (Level 16, build 0.67): a rescue and liaison machine for hill and coast.

Built in the second airframe jig, flown once in a hover beside the helipad, then handed over. It carries nothing but a winch,
a stretcher and four seats. Along x, its nose to +x, its origin on the ground under its mast.

Nodes, in the order it is built: as_frame (gone once it is skinned), as_body, as_tail (boom, fin, tailplane), as_cockpit,
as_glass, as_rotor (an empty on the mast: turns about y), as_blades and as_disc (the blades, and the blur that stands in for
them at full speed), as_trotor (an empty at the tail rotor: turns about z), as_door (the sliding side door, shut; it slides
back 0.95 m), as_skids.
Anchors: as_seat, as_seat2, as_smoke, as_numL, as_numR, as_winch, as_step, as_tow.
7.7 long over the body and tail, rotor 7.2 across, 2.65 high.
"""
import numpy as np

from ivlib.aero import Body, foil, seam
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
TEAL, TEAL_D, CREAM, GOLD, DARK, BLACK, STEEL, GLASS, PRIMER, ALU, LEATHER, RED = "#1f5f63", "#174a4d", "#e9e4d6", "#d0a13a", "#34383b", "#1b1d1f", "#9aa0a3", "#3b5361", "#8f9a63", "#b9bfc2", "#6d4a30", "#b3261e"
PI = np.pi
BODY = Body(w, [(-1.75, 1.36, 0.24, 0.22, 0.24), (-1.45, 1.3, 0.36, 0.42, 0.42, 2.4), (-0.9, 1.2, 0.5, 0.58, 0.66, 2.9), (0.0, 1.16, 0.56, 0.62, 0.75, 3.1),
                (0.9, 1.14, 0.57, 0.6, 0.75, 3.0), (1.5, 1.06, 0.55, 0.5, 0.68, 2.6), (1.95, 0.95, 0.4, 0.36, 0.52, 2.2), (2.25, 0.86, 0.22, 0.22, 0.32), (2.42, 0.82, 0.02, 0.02, 0.03)])
BOOM = Body(w, [(-1.7, 1.38, 0.23, 0.21, 0.23), (-3.0, 1.48, 0.16, 0.15, 0.15), (-4.2, 1.56, 0.12, 0.11, 0.1), (-4.9, 1.6, 0.09, 0.08, 0.06)], n=18)
TOP = Body(w, [(-1.3, 1.68, 0.03, 0.1, 0.2), (-0.85, 1.68, 0.26, 0.1, 0.36, 2.5), (-0.1, 1.7, 0.33, 0.1, 0.4, 2.7), (0.45, 1.7, 0.27, 0.1, 0.35, 2.5), (0.85, 1.68, 0.05, 0.1, 0.24)], n=22)
MAST = (0.0, 2.52, 0.0)
TROT = (-4.86, 2.02, -0.16)


def build(mats):
    mats = flag_materials(mats)
    r = root("ashcombe_hd")
    # ------------------------------------------------------------------------- the skeleton in the jig
    p = HDPart("as_frame", seed=8201)
    for x in (-1.45, -1.0, -0.5, 0.0, 0.5, 1.0, 1.45, 1.9):
        BODY.skin(p, x - 0.02, x + 0.02, PRIMER, PAINT, m=1, grow=-0.02)
        BODY.skin(p, x + 0.02, x - 0.02, PRIMER, PAINT, m=1, grow=-0.07)
    for a in np.arange(0, 2 * PI, PI / 6):
        w.tube(p, BODY.line(-1.7, 2.1, a, -0.03, 12), 0.014, PRIMER, PAINT, segs=5)
    for x in np.arange(-4.7, -1.7, 0.42):
        BOOM.skin(p, x - 0.014, x + 0.014, PRIMER, PAINT, m=1, grow=-0.012)
        BOOM.skin(p, x + 0.014, x - 0.014, PRIMER, PAINT, m=1, grow=-0.04)
    for a in np.arange(PI / 4, 2 * PI, PI / 2):
        w.tube(p, BOOM.line(-4.85, -1.75, a, -0.02, 6), 0.012, PRIMER, PAINT, segs=5)
    w.box(p, -1.2, -0.5, 1.6, 0.5, 0.62, 0.68, PRIMER, PAINT)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the cabin: teal below, cream above, the engine housing on its roof
    p = HDPart("as_body", seed=8202)
    BODY.skin(p, -1.75, 1.1, CREAM, PAINT, arc=(0.0, PI), m=16)
    BODY.skin(p, -1.75, 1.1, TEAL, PAINT, arc=(PI, 2 * PI), m=16)
    BODY.skin(p, 1.1, 2.42, TEAL, PAINT, arc=(PI - 0.12, 2 * PI + 0.12), m=10)
    for s in (0.0, PI):
        w.tube(p, BODY.line(-1.72, 1.1, s, 0.0, 18), 0.014, GOLD, PAINT, segs=6)
    BODY.band(p, 1.1, 0.06, TEAL_D, PAINT, grow=0.012)
    TOP.skin(p, -1.3, 0.85, TEAL, PAINT, arc=(-0.35, PI + 0.35), m=14)
    for x in (-0.9, -0.3, 0.35):
        TOP.band(p, x, 0.014, TEAL_D, PAINT, grow=0.004, arc=(-0.3, PI + 0.3))
    for s in (-1, 1):
        w.box(p, -0.02, s * 0.36, 0.4, s * 0.43, 1.74, 1.9, BLACK, PAINT, bevel=0.012)                             # the engine's intakes, its grille, its pipe
        for k in range(5):
            w.box(p, 0.0 + k * 0.085, s * 0.425, 0.03 + k * 0.085, s * 0.44, 1.75, 1.89, STEEL, METAL)
        w.tube(p, [(-0.75, 1.82, s * 0.3), (-0.98, 1.84, s * 0.42), (-1.15, 1.85, s * 0.52)], 0.075, "#6d6660", METAL, segs=14)
        w.box(p, 1.12, s * 0.70, 1.2, s * 0.77, 0.7, 1.5, TEAL_D, PAINT, bevel=0.012)                               # the front door post
        w.box(p, -1.05, s * 0.755, 0.98, s * 0.775, 1.605, 1.63, STEEL, METAL)                                       # the door's rail
    w.cyl(p, 0, 0, 1.95, 0.13, 0.2, DARK, METAL, segs=18)                                                          # the mast's collar
    w.cyl(p, 0, 0, 2.1, 0.055, 0.36, STEEL, METAL, segs=14)
    for a in np.arange(0, 2 * PI, 2 * PI / 3):
        w.tube(p, [(np.cos(a) * 0.17, 2.0, np.sin(a) * 0.17), (np.cos(a) * 0.1, 2.36, np.sin(a) * 0.1)], 0.014, STEEL, METAL, segs=6)
    w.box(p, 0.32, 0.5, 0.62, 0.95, 1.72, 1.86, DARK, PAINT, bevel=0.03)                                             # the winch arm over the right door
    w.zcyl(p, 0.47, 1.68, 0.8, 0.94, 0.07, GOLD, PAINT, segs=14)
    w.cyl(p, 0.47, 0.9, 1.44, 0.008, 0.2, STEEL, METAL, segs=5)
    w.cyl(p, -1.2, 0, 1.73, 0.045, 0.06, RED, PAINT, segs=12)
    w.xcyl(p, 2.2, 2.34, 0.7, 0, 0.09, "#e8e2c8", PAINT, segs=16)                                                   # the landing lamp under the nose
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the boom, the fin, the tailplane
    p = HDPart("as_tail", seed=8203)
    BOOM.skin(p, -4.9, -1.66, CREAM, PAINT, arc=(0.0, PI), m=8)
    BOOM.skin(p, -4.9, -1.66, TEAL, PAINT, arc=(PI, 2 * PI), m=8)
    for s in (0.0, PI):
        w.tube(p, BOOM.line(-4.86, -1.7, s, 0.0, 10), 0.011, GOLD, PAINT, segs=6)
    BOOM.band(p, -3.9, 0.22, GOLD, PAINT, grow=0.004)
    fin = [(-4.3, -5.0, 1.5, 0, 0.09), (-4.72, -5.2, 2.2, 0, 0.075), (-4.88, -5.24, 2.4, 0, 0.03)]
    foil(w, p, fin, TEAL, PAINT, up="z", m=2)
    foil(w, p, [(-4.45, -4.95, 1.52, 0, 0.07), (-4.72, -5.02, 1.12, 0, 0.03)], TEAL, PAINT, up="z")
    w.tube(p, [(-4.85, 1.14, 0), (-5.05, 1.02, 0)], 0.014, STEEL, METAL, segs=6)                                     # the tail skid
    for s in (-1, 1):
        foil(w, p, [(-3.45, -3.95, 1.52, s * 0.08, 0.06), (-3.55, -3.95, 1.52, s * 0.98, 0.04)], TEAL, PAINT)
        foil(w, p, [(-3.42, -4.02, 1.36, s * 0.99, 0.03), (-3.6, -4.04, 1.78, s * 0.99, 0.02)], CREAM, PAINT, up="z")
        seam(w, p, [(-3.45, -3.95, 1.52, s * 0.08, 0.06), (-3.55, -3.95, 1.52, s * 0.98, 0.04)], 0.66, TEAL_D, r=0.005)
    w.box(p, -4.95, -0.14, -4.77, 0.05, 1.95, 2.09, DARK, METAL, bevel=0.02)                                         # the tail gearbox and its shaft along the boom
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the seats, the panel; glass over it all
    p = HDPart("as_cockpit", seed=8204)
    w.box(p, -1.0, -0.5, 1.6, 0.5, 0.66, 0.72, DARK, PAINT, bevel=0.01)
    for x, z in ((1.12, -0.34), (1.12, 0.34), (-0.55, -0.34), (-0.55, 0.34)):
        w.box(p, x - 0.2, z - 0.2, x + 0.22, z + 0.2, 0.72, 0.92, LEATHER, PAINT, bevel=0.04)
        w.box(p, x - 0.28, z - 0.19, x - 0.15, z + 0.19, 0.86, 1.4, LEATHER, PAINT, bevel=0.04)
    w.box(p, 1.62, -0.42, 1.76, 0.42, 0.9, 1.16, BLACK, PAINT, bevel=0.03)
    for k in range(5):
        w.xcyl(p, 1.605, 1.622, 1.05, -0.32 + k * 0.16, 0.05, CREAM, PAINT, segs=12)
    for z in (-0.34, 0.34):
        w.tube(p, [(1.42, 0.68, z), (1.46, 0.95, z), (1.4, 1.06, z)], 0.014, STEEL, METAL, segs=6)
        w.cyl(p, 1.4, z, 1.05, 0.024, 0.08, BLACK, PAINT, segs=8)
    p.to_object(mats, parent=r)
    p = HDPart("as_glass", seed=8205)
    BODY.skin(p, 1.12, 2.4, GLASS, METAL, arc=(0.12, PI - 0.12), m=12, grow=0.004)
    for a in (0.12, PI / 2, PI - 0.12):
        w.tube(p, BODY.line(1.12, 2.36, a, 0.006, 12), 0.02, TEAL_D, PAINT, segs=6)
    BODY.band(p, 1.72, 0.045, TEAL_D, PAINT, grow=0.012, arc=(0.12, PI - 0.12))
    for s in (-1, 1):                                                                                          # the cabin's rear windows
        BODY.skin(p, -1.12, -0.86, GLASS, METAL, arc=((0.18, 0.62) if s > 0 else (PI - 0.62, PI - 0.18)), m=3, grow=0.005)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the main rotor: a hub, three blades; at full speed a blurred disc instead
    e = anchor("as_rotor", w.B(*MAST), r)
    p = HDPart("as_hub", seed=8206)
    w.cyl(p, 0, 0, 2.42, 0.12, 0.13, DARK, METAL, segs=18)
    w.cyl(p, 0, 0, 2.55, 0.06, 0.07, STEEL, METAL, segs=14)
    for k in range(3):
        a = k * 2 * PI / 3
        w.beam(p, (0, 2.49, 0), (np.cos(a) * 0.52, 2.5, np.sin(a) * 0.52), 0.075, STEEL, METAL)
        w.tube(p, [(np.cos(a + 0.35) * 0.16, 2.4, np.sin(a + 0.35) * 0.16), (np.cos(a + 0.2) * 0.42, 2.46, np.sin(a + 0.2) * 0.42)], 0.012, STEEL, METAL, segs=5)
    w.under(p, mats, e, MAST)
    p = HDPart("as_blades", seed=8207)
    for k in range(3):
        a = k * 2 * PI / 3
        bx, by = w.W(np.cos(a) * 2.0, np.sin(a) * 2.0)
        p.box((bx, by, 2.5), (3.1, 0.2, 0.026), "#3c4144", PAINT, rot=(4, 1.0, -np.degrees(a)), bevel=0.008, jitter=0.0)
        bx, by = w.W(np.cos(a) * 3.44, np.sin(a) * 3.44)
        p.box((bx, by, 2.475), (0.24, 0.2, 0.028), GOLD, PAINT, rot=(4, 1.0, -np.degrees(a)), bevel=0.008, jitter=0.0)
    w.under(p, mats, e, MAST)
    # ------------------------------------------------------------------------- the tail rotor, on the left side of the fin
    e = anchor("as_trotor", w.B(*TROT), r)
    p = HDPart("as_trotor_m", seed=8208)
    w.zcyl(p, TROT[0], TROT[1], TROT[2] - 0.05, TROT[2] + 0.05, 0.05, STEEL, METAL, segs=12)
    p.box(w.B(*TROT), (0.09, 0.016, 1.24), "#3c4144", PAINT, bevel=0.005, jitter=0.0)
    for s in (-1, 1):
        p.box(w.B(TROT[0], TROT[1] + s * 0.56, TROT[2]), (0.092, 0.018, 0.12), GOLD, PAINT, bevel=0.005, jitter=0.0)
    w.under(p, mats, e, TROT)
    # ------------------------------------------------------------------------- the sliding doors, both sides; the skids
    p = HDPart("as_door", seed=8209)
    for s in (-1, 1):
        lo, hi = (0.0, 0.92) if s > 0 else (PI - 0.92, PI)
        BODY.skin(p, -0.78, 0.92, CREAM, PAINT, arc=(lo, hi), m=6, grow=0.012)
        lo, hi = (-1.0, 0.0) if s > 0 else (PI, PI + 1.0)
        BODY.skin(p, -0.78, 0.92, TEAL, PAINT, arc=(lo, hi), m=6, grow=0.012)
        lo, hi = (0.16, 0.66) if s > 0 else (PI - 0.66, PI - 0.16)
        BODY.skin(p, -0.6, 0.74, GLASS, METAL, arc=(lo, hi), m=5, grow=0.018)
        w.box(p, 0.66, s * 0.76, 0.84, s * 0.79, 1.1, 1.14, STEEL, METAL, bevel=0.006)
        w.box(p, -0.74, s * 0.755, 0.88, s * 0.775, 1.15, 1.18, GOLD, PAINT)
    p.to_object(mats, parent=r)
    p = HDPart("as_skids", seed=8210)
    for s in (-1, 1):
        w.tube(p, [(-1.35, 0.06, s * 0.95), (1.3, 0.05, s * 0.95), (1.62, 0.1, s * 0.95), (1.82, 0.26, s * 0.95)], 0.045, DARK, METAL, segs=10)
        w.box(p, 0.2, s * 0.86, 0.75, s * 1.04, 0.34, 0.37, STEEL, METAL, bevel=0.006)                                  # the step
        w.box(p, 0.44, s * 0.925, 0.5, s * 0.975, 0.08, 0.35, DARK, METAL)
    for x in (-0.85, 0.95):
        w.tube(p, [(x, 0.08, -0.95), (x, 0.4, -0.72), (x, 0.6, -0.35), (x, 0.6, 0.35), (x, 0.4, 0.72), (x, 0.08, 0.95)], 0.036, DARK, METAL, segs=8)
    p.to_object(mats, parent=r)
    for nme, at in (("as_seat", (1.12, 0.94, -0.34)), ("as_seat2", (1.12, 0.94, 0.34)), ("as_smoke", (-1.2, 1.88, 0.5)), ("as_numL", (-2.9, 1.5, -0.17)), ("as_numR", (-2.9, 1.5, 0.17)),
                    ("as_winch", (0.47, 1.44, 0.9)), ("as_step", (0.5, 0, -1.35)), ("as_tow", (1.85, 0.12, 0)), ("as_disc", (0, 2.5, 0)), ("as_plateL", (0.1, 1.0, -0.79)), ("as_plateR", (0.1, 1.0, 0.79))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#1f5f63", "#174a4d"), "ao_dist": 0.35, "normal_radius": 0.01, "grain": 0.1,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("ashcombe_hd", mats, meta, [("", ("as_frame",)), ("_frame", ("as_body", "as_tail", "as_glass", "as_door", "as_blades", "as_hub", "as_trotor_m", "as_skids"))], TEAL)
    return r, meta
