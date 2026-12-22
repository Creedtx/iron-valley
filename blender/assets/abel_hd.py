"""The Abel bulldozer and the heavy low-loader, HD (Level 13, build 0.64).

The Abel: the works' first machine that drives away by itself, a yellow crawler for the County Roads Department. The low-loader:
the haulier's tractor and its flat trailer, which brings the press and takes the bulldozers. Each round its own origin, along x,
its nose to +x. The game clones, places and drives them.

Nodes: ab_base (tracks and frame), ab_track (the track pads: slide by a pad's pitch, 0.16 m, as it drives), ab_body (bonnet,
engine cowl, exhaust), ab_cab (seat, levers, canopy), ab_blade (an empty: the blade on its arms, turns about z at the pivot);
ll_cab (the tractor, 3.2 m; origin under its fifth wheel), ll_trail (the trailer, 6.2 m; origin under its king pin, runs to -x),
ll_wheels. Anchors: ab_seat, ab_smoke, ll_deck (the middle of the trailer's bed), ll_seat, ll_exhaust.
Abel: 3.9 long, 2.6 wide (blade), 2.2 high. In this file the low-loader stands 8 m south (z 8).
"""
import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
YEL, YEL_D, STEEL, DARK, BLACK, GLASS, RED, WHITE, WOOD, MAROON, MAROON_D, CREAM = "#e3a61e", "#b98312", "#9aa0a4", "#2b2e30", "#1d1f22", "#8fa9b2", "#b3261e", "#e6e6e0", "#7a5a3a", "#7a2a2c", "#5c1f22", "#ddd5c0"


def wedge(p, pts, z0, z1, col, mat=PAINT, **kw):
    """a plate or block whose side view is pts [(x, y)...], from z0 to z1"""
    p.prism([(x, y) for x, y in pts], abs(z1 - z0), col, mat, plane="XZ", offset=-(z0 + z1) / 2, **kw)


def wheel(p, x, z, r, wd, hub=STEEL, segs=22):
    w.zcyl(p, x, r, z - wd / 2, z + wd / 2, r, BLACK, PAINT, segs=segs)
    w.zcyl(p, x, r, z - wd / 2 - 0.012, z + wd / 2 + 0.012, r * 0.56, hub, METAL, segs=16)
    w.zcyl(p, x, r, z - wd / 2 - 0.03, z + wd / 2 + 0.03, r * 0.2, DARK, METAL, segs=10)


def abel(r, mats):
    p = HDPart("ab_base", seed=7001)
    for s in (-1, 1):
        z = s * 0.82
        w.box(p, -1.1, z - 0.11, 1.0, z + 0.11, 0.3, 0.56, YEL_D, PAINT, bevel=0.02)                          # track frames, rollers, sprocket and idler
        for x in np.arange(-0.85, 0.95, 0.3):
            w.zcyl(p, x, 0.2, z - 0.15, z + 0.15, 0.1, DARK, METAL, segs=14)
        w.zcyl(p, -1.18, 0.43, z - 0.13, z + 0.13, 0.32, YEL_D, METAL, segs=22)
        w.zcyl(p, 1.08, 0.38, z - 0.13, z + 0.13, 0.28, YEL_D, METAL, segs=22)
        w.zcyl(p, -1.18, 0.43, z - 0.16, z + 0.16, 0.12, DARK, METAL, segs=12)
        w.box(p, -1.0, z - 0.2, 0.7, z + 0.2, 0.86, 0.92, YEL, PAINT, bevel=0.015)                            # fenders
    w.box(p, -1.3, -0.62, 1.1, 0.62, 0.4, 0.8, YEL_D, PAINT, bevel=0.03)
    w.box(p, -1.62, -0.28, -1.3, 0.28, 0.5, 0.72, DARK, METAL)                                                # the drawbar
    w.zcyl(p, -1.56, 0.62, -0.05, 0.05, 0.12, STEEL, METAL, segs=12)
    p.to_object(mats, parent=r)
    p = HDPart("ab_track", seed=7002)                                                                          # the pads round both tracks
    path = []
    for x in np.arange(-1.18, 1.1, 0.16):
        path.append((x, 0.05, 0.0))
    for a in np.linspace(-1.2, 1.2, 6):
        path.append((1.08 + 0.34 * np.cos(a), 0.38 + 0.34 * np.sin(a), a + np.pi / 2))
    for x in np.arange(1.04, -1.2, -0.16):
        path.append((x, 0.74 + (0.05 if x < -0.4 else 0), np.pi))
    for a in np.linspace(np.pi / 2 + 0.3, np.pi * 1.5 - 0.3, 6):
        path.append((-1.18 + 0.38 * np.cos(a), 0.43 + 0.38 * np.sin(a), a + np.pi / 2))
    for s in (-1, 1):
        for x, y, a in path:
            bx, by = w.W(x, s * 0.82)
            p.box((bx, by, y), (0.145, 0.42, 0.045), "#4a4c4e", METAL, rot=(0, -np.degrees(a), 0), jitter=0.05)
            p.box((bx + 0.03 * np.sin(a), by, y - 0.035 * np.cos(a) if abs(y - 0.05) < 1e-6 else y + 0.0), (0.025, 0.42, 0.075), "#3c3e40", METAL, rot=(0, -np.degrees(a), 0), jitter=0.05)
    p.to_object(mats, parent=r)
    p = HDPart("ab_body", seed=7003)
    wedge(p, [(-0.1, 0.8), (1.32, 0.8), (1.36, 1.38), (-0.1, 1.5)], -0.44, 0.44, YEL)                             # bonnet, sloping to the nose
    w.box(p, 1.32, -0.42, 1.38, 0.42, 0.82, 1.36, DARK, METAL)                                                   # radiator grille
    for k in range(8):
        w.box(p, 1.38, -0.38, 1.392, 0.38, 0.86 + k * 0.062, 0.885 + k * 0.062, STEEL, METAL, jitter=0.0)
    for s in (-1, 1):
        for k in range(6):
            w.box(p, 0.1 + k * 0.17, s * 0.44, 0.2 + k * 0.17, s * 0.452, 0.92, 1.28, DARK, METAL, jitter=0.0)
        w.box(p, 0.2, s * 0.452, 0.95, s * 0.46, 1.3, 1.36, YEL_D, PAINT, jitter=0.0)
        w.xcyl(p, 1.34, 1.42, 1.18, s * 0.5, 0.075, "#d5d8d6", METAL, segs=16)                                     # headlamps
    w.cyl(p, 0.85, 0.16, 1.4, 0.045, 0.62, "#6a5a4a", METAL, segs=12)                                            # exhaust with its rain cap
    w.cyl(p, 0.85, 0.16, 1.55, 0.075, 0.28, "#6a5a4a", METAL, segs=14)
    w.cyl(p, 0.45, -0.18, 1.44, 0.09, 0.2, DARK, METAL, segs=14)                                                  # air cleaner
    w.box(p, -0.12, -0.5, -0.04, 0.5, 0.8, 1.56, YEL_D, PAINT, bevel=0.02)                                         # the dash
    p.to_object(mats, parent=r)
    p = HDPart("ab_cab", seed=7004)
    w.box(p, -1.24, -0.6, -0.1, 0.6, 0.8, 0.9, DARK, METAL)                                                       # the floor
    w.box(p, -1.24, -0.62, -0.92, 0.62, 0.9, 1.3, YEL, PAINT, bevel=0.03)                                          # the tank behind the seat
    w.box(p, -0.92, -0.28, -0.46, 0.28, 0.9, 1.2, BLACK, PAINT, bevel=0.04)                                        # the seat
    w.box(p, -0.96, -0.28, -0.84, 0.28, 1.2, 1.62, BLACK, PAINT, bevel=0.04)
    for s in (-1, 1):
        w.box(p, -0.92, s * 0.3, -0.42, s * 0.42, 0.9, 1.34, YEL_D, PAINT, bevel=0.02)
        for x in (-1.16, -0.12):
            w.box(p, x - 0.035, s * 0.58 - 0.035, x + 0.035, s * 0.58 + 0.035, 0.9, 2.14, DARK, METAL)               # canopy posts
        w.beam(p, (-0.22, 0.9, s * 0.12), (-0.3, 1.3, s * 0.12), 0.026, STEEL, METAL)                                 # steering levers
        w.cyl(p, -0.3, s * 0.12, 1.28, 0.032, 0.05, RED if s > 0 else BLACK, PAINT, segs=10)
    w.box(p, -1.3, -0.72, 0.02, 0.72, 2.14, 2.2, YEL, PAINT, bevel=0.02)
    w.box(p, -1.16, -0.56, -0.12, 0.56, 2.1, 2.14, CREAM, PAINT)
    p.to_object(mats, parent=r)
    e = anchor("ab_blade", w.B(-0.05, 0.46, 0), r)                                                                  # the arms turn at the track frames
    p = HDPart("ab_blade_m", seed=7005)
    for s in (-1, 1):
        w.beam(p, (-0.05, 0.46, s * 1.13), (1.72, 0.34, s * 1.13), 0.12, YEL_D, PAINT)
        w.beam(p, (0.9, 0.42, s * 1.13), (1.74, 0.82, s * 1.0), 0.07, YEL_D, PAINT)
        w.box(p, -0.14, s * 1.05, 0.04, s * 1.2, 0.37, 0.55, DARK, METAL, bevel=0.02)
        w.beam(p, (1.0, 1.0, s * 0.56), (1.76, 0.6, s * 0.62), 0.05, STEEL, METAL)                                    # rams
    prof = [(1.86, 0.04), (1.95, 0.04), (1.8, 0.3), (1.76, 0.55), (1.84, 0.88), (1.76, 0.9), (1.68, 0.55), (1.72, 0.28)]   # the curved mouldboard
    wedge(p, prof, -1.3, 1.3, YEL)
    w.box(p, 1.86, -1.3, 1.97, 1.3, 0.02, 0.1, STEEL, METAL)                                                        # its cutting edge
    for s in (-1, 1):
        w.box(p, 1.68, s * 1.3, 1.95, s * 1.26, 0.06, 0.9, YEL_D, PAINT)
    for k in range(5):
        z = -1.0 + k * 0.5
        w.box(p, 1.62, z - 0.03, 1.72, z + 0.03, 0.2, 0.84, YEL_D, PAINT)
    w.under(p, mats, e, (-0.05, 0.46, 0))
    anchor("ab_seat", w.B(-0.68, 0.9, 0), r)
    anchor("ab_smoke", w.B(0.85, 2.05, 0.16), r)


def lowloader(r, mats):
    Z = 8.0
    e = anchor("ll_cab", w.B(0, 0, Z), r)
    p = HDPart("ll_cab_m", seed=7006)
    for s in (-0.36, 0.36):
        w.box(p, -0.75, Z + s - 0.05, 2.35, Z + s + 0.05, 0.56, 0.74, DARK, METAL)
    w.box(p, 0.98, Z - 1.18, 2.42, Z + 1.18, 0.62, 1.42, MAROON, PAINT, bevel=0.05)                                      # the cab: a forward-control tractor
    wedge(p, [(0.98, 1.42), (2.42, 1.42), (2.26, 2.24), (0.98, 2.3)], Z - 1.12, Z + 1.12, MAROON)
    wedge(p, [(2.425, 1.48), (2.44, 1.48), (2.3, 2.16), (2.285, 2.16)], Z - 1.0, Z + 1.0, GLASS)
    w.box(p, 1.0, Z - 1.06, 2.2, Z + 1.06, 2.28, 2.4, CREAM, PAINT, bevel=0.04)
    for s in (-1, 1):
        w.box(p, 1.3, Z + s * 1.12, 2.14, Z + s * 1.135, 1.5, 2.12, GLASS, PAINT, jitter=0.0)
        w.box(p, 1.24, Z + s * 1.18, 1.27, Z + s * 1.19, 0.7, 2.1, MAROON_D, PAINT, jitter=0.0)
        w.box(p, 1.4, Z + s * 1.18, 1.56, Z + s * 1.21, 1.28, 1.32, STEEL, METAL)
        w.box(p, 2.3, Z + s * 1.2, 2.34, Z + s * 1.42, 1.55, 1.95, DARK, METAL)                                        # mirrors
        w.xcyl(p, 2.42, 2.46, 0.98, Z + s * 0.86, 0.11, "#d5d8d6", METAL, segs=16)
        wheel(p, 1.72, Z + s * 0.98, 0.46, 0.27)
        wheel(p, 0.05, Z + s * 0.93, 0.46, 0.4)
        w.box(p, 1.2, Z + s * 0.84, 2.24, Z + s * 1.19, 0.9, 1.0, MAROON_D, PAINT)
        w.box(p, 0.42, Z + s * 0.62, 1.0, Z + s * 1.02, 0.42, 0.8, STEEL, METAL, bevel=0.04)                              # tanks
    w.box(p, 2.4, Z - 0.6, 2.45, Z + 0.6, 0.86, 1.34, DARK, METAL)
    for k in range(6):
        w.box(p, 2.45, Z - 0.56, 2.46, Z + 0.56, 0.9 + k * 0.07, 0.93 + k * 0.07, STEEL, METAL, jitter=0.0)
    w.box(p, 2.38, Z - 1.2, 2.52, Z + 1.2, 0.5, 0.68, WHITE, PAINT, bevel=0.02)
    w.cyl(p, 0.0, Z, 0.74, 0.42, 0.08, DARK, METAL, segs=22)                                                             # the fifth wheel
    w.cyl(p, 0.84, Z + 0.86, 0.8, 0.06, 1.65, STEEL, METAL, segs=12)
    w.under(p, mats, e, (0, 0, Z))
    anchor("ll_seat", (1.55, 0.55, 0.95), e)
    anchor("ll_exhaust", (0.84, -0.86, 2.5), e)
    e = anchor("ll_trail", w.B(0, 0, Z + 4), r)
    p = HDPart("ll_trail_m", seed=7007)
    Z += 4
    wedge(p, [(0.5, 0.86), (0.5, 1.06), (-0.75, 1.06), (-1.15, 0.7), (-1.15, 0.5), (-0.72, 0.86)], Z - 0.62, Z + 0.62, MAROON)     # the swan neck
    w.box(p, -5.72, Z - 1.3, -1.05, Z + 1.3, 0.5, 0.62, WOOD, PAINT, jitter=0.03)                                            # the low bed: timber on steel
    for s in (-1, 1):
        w.box(p, -5.72, Z + s * 1.3, -1.05, Z + s * 1.24, 0.4, 0.66, MAROON, PAINT)
        w.box(p, -5.6, Z + s * 0.5, -1.1, Z + s * 0.38, 0.28, 0.5, DARK, METAL)
    for x in np.arange(-5.5, -1.2, 0.46):
        w.box(p, x - 0.01, Z - 1.24, x + 0.01, Z + 1.24, 0.62, 0.624, "#4a3826", PAINT, jitter=0.0)
    for x in (-5.3, -4.55):
        for s in (-1, 1):
            wheel(p, x, Z + s * 0.86, 0.29, 0.5, segs=18)
    for s in (-0.8, 0.8):                                                                                                    # the ramps, folded up at the tail
        w.box(p, -5.86, Z + s - 0.3, -5.74, Z + s + 0.3, 0.55, 1.35, YEL, PAINT)
        for k in range(4):
            w.box(p, -5.88, Z + s - 0.28, -5.86, Z + s + 0.28, 0.66 + k * 0.18, 0.7 + k * 0.18, DARK, METAL, jitter=0.0)
    w.box(p, -5.9, Z - 1.28, -5.72, Z + 1.28, 0.42, 0.56, WHITE, PAINT)
    for k in range(6):
        w.box(p, -5.905, Z - 1.2 + k * 0.42, -5.9, Z - 0.99 + k * 0.42, 0.43, 0.55, RED, PAINT, jitter=0.0)
    w.under(p, mats, e, (0, 0, Z))
    anchor("ll_deck", (-3.35, 0, 0.62), e)


def build(mats):
    mats = flag_materials(mats)
    r = root("abel_hd")
    abel(r, mats)
    lowloader(r, mats)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.3, "normal_radius": 0.012, "grain": 0.2,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("abel_hd", mats, meta, [("", ())], YEL)
    return r, meta
