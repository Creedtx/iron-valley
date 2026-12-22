"""The Big Tom, HD (Level 15, build 0.66): the works' own mobile crane, a civil machine for builders, railways and docks.

Four axles, a low cab at the nose, a slewing upper with the driver's cabin, a counterweight and a boom in three sections. Along
x, its nose to +x, its origin on the ground at its middle. The vehicle hall builds it, it lifts a ten-tonne block on the test
pad, and the first two stay with us: one in the tank hall, one on Ironhill.

Nodes: bt_chassis, bt_wheels, bt_engine (seen while it is built), bt_cab, bt_upper (an empty at the slew ring: turns about y),
bt_boom (an empty under it at the boom's foot: turns about z, 0 = flat over the cab), bt_ext1, bt_ext2 (empties under the boom:
slide along its x, 0 to 2.9 and 0 to 2.6), bt_tip (an anchor at the last section's end), bt_hook (an empty of its own: the hook
block, hangs from its top), bt_legs (the four outriggers put down; hidden on the road), bt_block (the ten-tonne test block, a
clone of its own). Anchors: bt_seat, bt_smoke, bt_plateF, bt_plateR, bt_side.
6.6 long, 2.5 wide, 2.75 high on the road.
"""
import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
YEL, YEL_D, YEL_L, STEEL, DARK, BLACK, GLASS, WHITE, RED, TEAL, CREAM, CONC = "#e39a1e", "#b97a13", "#efb440", "#9aa0a4", "#2b2e30", "#1d1f22", "#8fa9b2", "#e6e6e0", "#b3261e", "#3f6f73", "#ddd5c0", "#9a968c"
AX, R = (2.28, 1.12, -1.36, -2.5), 0.5
PIV = (-0.75, 1.22)                                                     # the slew ring: x, y
FOOT = (-1.62, 2.02)                                                    # the boom's foot


def wedge(p, pts, z0, z1, col, mat=PAINT, **kw):
    p.prism([(x, y) for x, y in pts], abs(z1 - z0), col, mat, plane="XZ", offset=-(z0 + z1) / 2, **kw)


def wheel(p, x, z, wd=0.32):
    s = 1 if z > 0 else -1
    w.zcyl(p, x, R, z - wd / 2, z + wd / 2, R, BLACK, PAINT, segs=24)
    for k in range(16):
        a = k * np.pi / 8
        bx, by = w.W(x + np.cos(a) * R, z)
        p.box((bx, by, R + np.sin(a) * R), (0.05, wd * 0.96, 0.09), "#26282a", PAINT, rot=(0, -np.degrees(a), 0), jitter=0.02)
    w.zcyl(p, x, R, z + s * (wd / 2 - 0.03), z + s * (wd / 2 + 0.015), R * 0.6, YEL_D, PAINT, segs=18)
    w.zcyl(p, x, R, z + s * wd / 2, z + s * (wd / 2 + 0.06), R * 0.24, STEEL, METAL, segs=12)
    for k in range(6):
        a = k * np.pi / 3
        w.zcyl(p, x + np.cos(a) * R * 0.42, R + np.sin(a) * R * 0.42, z + s * wd / 2, z + s * (wd / 2 + 0.03), 0.024, STEEL, METAL, segs=6)


def section(p, x0, x1, y, h, b, col, col2):
    """one box section of the boom, its welded ribs, from x0 to x1 about the height y"""
    w.box(p, x0, -b / 2, x1, b / 2, y - h / 2, y + h / 2, col, PAINT, bevel=0.02)
    for s in (-1, 1):
        w.box(p, x0 + 0.03, s * b / 2, x1 - 0.03, s * (b / 2 + 0.012), y - h / 2 + 0.03, y - h / 2 + 0.07, col2, PAINT, jitter=0.0)
        w.box(p, x0 + 0.03, s * b / 2, x1 - 0.03, s * (b / 2 + 0.012), y + h / 2 - 0.07, y + h / 2 - 0.03, col2, PAINT, jitter=0.0)
    w.box(p, x1 - 0.12, -b / 2 - 0.03, x1, b / 2 + 0.03, y - h / 2 - 0.03, y + h / 2 + 0.03, col2, PAINT, bevel=0.012)


def build(mats):
    mats = flag_materials(mats)
    r = root("bigtom_hd")
    # ------------------------------------------------------------------------- chassis: two deep beams, decks, outrigger boxes
    p = HDPart("bt_chassis", seed=7301)
    for s in (-0.42, 0.42):
        w.box(p, -3.2, s - 0.06, 3.1, s + 0.06, 0.62, 0.98, DARK, PAINT, jitter=0.02)
    for x in (-3.0, -1.9, -0.75, 0.5, 1.7, 2.9):
        w.box(p, x - 0.05, -0.42, x + 0.05, 0.42, 0.66, 0.94, DARK, PAINT, jitter=0.02)
    for x in AX:
        w.zcyl(p, x, R, -0.95, 0.95, 0.075, DARK, METAL, segs=12)
        w.zcyl(p, x, R, -0.15, 0.15, 0.18, DARK, METAL, segs=16)
    w.box(p, -3.24, -1.2, 1.62, 1.2, 1.02, 1.1, YEL, PAINT, bevel=0.02)                                   # the deck, chequer plate down its sides
    for s in (-1, 1):
        w.box(p, -3.2, s * 0.86, 1.58, s * 1.18, 1.1, 1.112, STEEL, METAL, jitter=0.02)
        for k in range(24):
            w.box(p, -3.1 + k * 0.195, s * (0.94 + (k % 2) * 0.1), -3.0 + k * 0.195, s * (0.96 + (k % 2) * 0.1), 1.112, 1.118, "#b4b9bb", METAL, jitter=0.0)
        w.box(p, -0.78, s * 0.52, 0.42, s * 1.18, 0.56, 1.02, YEL_D, PAINT, bevel=0.025)                       # lockers and the fuel tank between the axles
        w.box(p, -0.7, s * 1.18, -0.2, s * 1.19, 0.64, 0.96, YEL, PAINT, jitter=0.0)
        w.box(p, -0.12, s * 1.18, 0.34, s * 1.19, 0.64, 0.96, YEL, PAINT, jitter=0.0)
        w.box(p, -3.28, s * 0.9, -3.22, s * 1.06, 0.84, 0.94, RED, PAINT)
        for x in AX[2:]:
            w.box(p, x - 0.56, s * 0.8, x + 0.56, s * 1.2, 1.0, 1.03, DARK, PAINT, jitter=0.0)
    for x in (0.72, -3.12):                                                                            # outrigger boxes across the frame
        w.box(p, x - 0.13, -1.16, x + 0.13, 1.16, 0.7, 0.98, YEL_D, PAINT, bevel=0.015)
    w.box(p, -3.34, -0.12, -3.2, 0.12, 0.6, 0.78, DARK, METAL)
    w.cyl(p, PIV[0], 0, 1.1, 0.68, 0.12, DARK, METAL, segs=36)                                              # the slew ring and its bolts
    for k in range(18):
        a = k * np.pi / 9
        w.cyl(p, PIV[0] + np.cos(a) * 0.62, np.sin(a) * 0.62, 1.2, 0.026, 0.035, STEEL, METAL, segs=6)
    p.to_object(mats, parent=r)
    p = HDPart("bt_wheels", seed=7302)
    for x in AX:
        for s in (-1, 1):
            wheel(p, x, s * 1.04)
    p.to_object(mats, parent=r)
    p = HDPart("bt_engine", seed=7303)
    w.box(p, 0.36, -0.3, 1.36, 0.3, 1.1, 1.42, TEAL, PAINT, bevel=0.02)
    for k in range(6):
        w.box(p, 0.4 + k * 0.155, -0.13, 0.53 + k * 0.155, 0.13, 1.42, 1.5, STEEL, METAL, bevel=0.015)
    w.xcyl(p, 0.42, 1.3, 1.3, 0.37, 0.045, "#8a5a42", METAL, segs=10)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the road cab, low at the nose, and the engine's cowl behind it
    p = HDPart("bt_cab", seed=7304)
    wedge(p, [(1.66, 0.7), (3.24, 0.7), (3.3, 0.96), (3.24, 1.3), (3.04, 1.92), (1.78, 1.94), (1.66, 1.8)], -1.2, 1.2, YEL)
    w.box(p, 3.26, -1.18, 3.34, 1.18, 0.56, 0.74, DARK, PAINT, bevel=0.02)                                    # bumper
    bx, by = w.W(3.16, 0)
    p.box((bx, by, 1.62), (0.02, 2.16, 0.56), GLASS, PAINT, rot=(0, -17.9, 0), jitter=0.0)                         # windscreen in two panes
    p.box((bx, by, 1.62), (0.035, 0.05, 0.6), YEL_D, PAINT, rot=(0, -17.9, 0), jitter=0.0)
    for s in (-1, 1):
        w.box(p, 2.12, s * 1.2, 2.86, s * 1.212, 1.36, 1.82, GLASS, PAINT, jitter=0.0)
        w.box(p, 2.06, s * 1.2, 2.09, s * 1.208, 0.8, 1.86, YEL_D, PAINT, jitter=0.0)
        w.box(p, 2.89, s * 1.2, 2.92, s * 1.208, 0.8, 1.86, YEL_D, PAINT, jitter=0.0)
        w.box(p, 2.2, s * 1.21, 2.32, s * 1.235, 1.18, 1.22, DARK, METAL)
        w.xcyl(p, 3.26, 3.33, 0.98, s * 0.92, 0.1, "#d5d8d6", METAL, segs=16)                                       # lamps
        w.box(p, 3.29, s * 0.6, 3.32, s * 0.74, 0.94, 1.02, "#d98a1e", PAINT)
        w.tube(p, [(3.0, 1.74, s * 1.2), (3.12, 1.78, s * 1.36), (3.12, 1.46, s * 1.36)], 0.016, DARK, METAL, segs=6)   # mirrors
        w.box(p, 3.1, s * 1.3, 3.13, s * 1.42, 1.38, 1.62, DARK, PAINT)
    for k in range(7):
        w.box(p, 3.3, -0.44, 3.315, 0.44, 0.86 + k * 0.05, 0.885 + k * 0.05, DARK, METAL, jitter=0.0)
    w.box(p, 0.3, -0.62, 1.44, 0.62, 1.1, 1.62, YEL, PAINT, bevel=0.035)                                         # the cowl, its louvres
    for s in (-1, 1):
        for k in range(6):
            w.box(p, 0.42 + k * 0.16, s * 0.62, 0.52 + k * 0.16, s * 0.632, 1.2, 1.5, DARK, METAL, jitter=0.0)
    w.tube(p, [(1.5, 1.2, -0.92), (1.5, 2.02, -0.92), (1.42, 2.1, -0.92)], 0.05, "#6a5a4a", METAL, segs=12)
    w.cyl(p, 1.5, -0.92, 1.3, 0.09, 0.42, "#8d9294", METAL, segs=14)
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the upper: turntable, counterweight, winch, cabin
    up = anchor("bt_upper", w.B(PIV[0], PIV[1], 0), r)
    P0 = (PIV[0], PIV[1], 0)
    p = HDPart("bt_upper_m", seed=7305)
    w.box(p, -2.0, -0.72, 0.1, 0.72, 1.23, 1.4, YEL_D, PAINT, bevel=0.03)
    for s in (-1, 1):                                                                                   # the cheeks that carry the boom's foot
        wedge(p, [(-2.02, 1.4), (-0.7, 1.4), (-1.36, 2.14), (-1.86, 2.18)], s * 0.32, s * 0.4, YEL)
        w.zcyl(p, FOOT[0], FOOT[1], s * 0.4, s * 0.46, 0.13, STEEL, METAL, segs=16)
    w.box(p, -2.86, -1.02, -2.02, 1.02, 1.28, 1.98, YEL, PAINT, bevel=0.05)                                       # counterweight, stripes on its back
    for k in range(7):
        w.box(p, -2.872, -0.96 + k * 0.28, -2.858, -0.82 + k * 0.28, 1.34, 1.56, BLACK, PAINT, jitter=0.0)
    w.zcyl(p, -2.0, 1.74, -0.26, 0.26, 0.17, DARK, METAL, segs=20)                                                # the winch
    for s in (-0.27, 0.27):
        w.zcyl(p, -2.0, 1.74, s - 0.02, s + 0.02, 0.24, STEEL, METAL, segs=22)
    wedge(p, [(-1.0, 1.4), (0.18, 1.4), (0.3, 1.86), (0.06, 2.5), (-1.0, 2.5)], -1.16, -0.52, YEL)          # the cabin, on the left
    bx, by = w.W(0.19, -0.84)
    p.box((bx, by, 2.17), (0.02, 0.54, 0.58), GLASS, PAINT, rot=(0, -20.5, 0), jitter=0.0)
    w.box(p, -0.86, -1.172, -0.06, -1.16, 1.84, 2.38, GLASS, PAINT, jitter=0.0)
    w.box(p, -0.86, -0.52, -0.06, -0.508, 1.84, 2.38, GLASS, PAINT, jitter=0.0)
    w.box(p, -0.96, -1.1, -0.04, -0.58, 2.5, 2.54, YEL_D, PAINT, bevel=0.015)
    w.cyl(p, -0.5, -0.84, 2.54, 0.06, 0.1, "#d98a1e", PAINT, segs=12)                                              # the amber lamp
    p2 = p
    w.under(p2, mats, up, P0)
    # ------------------------------------------------------------------------- the boom, flat over the cab as it drives
    bm = anchor("bt_boom", w.rel((FOOT[0], FOOT[1], 0), P0), up)
    F0 = (FOOT[0], FOOT[1], 0)
    p = HDPart("bt_boom_m", seed=7306)
    y = 2.24
    section(p, -1.72, 2.6, y, 0.5, 0.44, YEL, YEL_D)
    w.box(p, -1.78, -0.2, -1.5, 0.2, 1.94, 2.1, YEL_D, PAINT)
    w.zcyl(p, FOOT[0], FOOT[1], -0.32, 0.32, 0.085, STEEL, METAL, segs=14)
    for s in (-1, 1):
        w.box(p, 0.2, s * 0.22, 1.7, s * 0.232, 2.12, 2.36, YEL_L, PAINT, jitter=0.0)                                 # room for the name
    w.box(p, 0.3, -0.13, 0.46, 0.13, 1.9, 2.0, YEL_D, PAINT)
    w.tube(p, [(-1.95, 1.94, 0.0), (-1.4, 2.56, 0.0), (2.6, 2.56, 0.0)], 0.014, DARK, METAL, segs=5)
    w.under(p, mats, bm, F0)
    e1 = anchor("bt_ext1", (0, 0, 0), bm)
    p = HDPart("bt_ext1_m", seed=7307)
    section(p, -1.1, 2.76, y, 0.38, 0.33, YEL_L, YEL_D)
    w.under(p, mats, e1, F0)
    e2 = anchor("bt_ext2", (0, 0, 0), e1)
    p = HDPart("bt_ext2_m", seed=7308)
    section(p, -0.6, 2.92, y, 0.27, 0.23, YEL, YEL_D)
    for s in (-1, 1):                                                                                   # the head and its sheaves
        w.box(p, 2.84, s * 0.12, 3.12, s * 0.16, 2.0, 2.42, YEL_D, PAINT, bevel=0.015)
    for z in (-0.05, 0.05):
        w.zcyl(p, 3.0, 2.12, z - 0.03, z + 0.03, 0.12, STEEL, METAL, segs=18)
        w.zcyl(p, 2.94, 2.36, z - 0.03, z + 0.03, 0.08, STEEL, METAL, segs=14)
    w.under(p, mats, e2, F0)
    anchor("bt_tip", w.rel((3.1, 2.12, 0), F0), e2)
    # ------------------------------------------------------------------------- the hook block (hangs from its top; parked at the nose)
    hk = anchor("bt_hook", w.B(3.1, 1.96, 0), r)
    p = HDPart("bt_hook_m", seed=7309)
    for s in (-1, 1):
        w.box(p, 3.0, s * 0.07, 3.2, s * 0.1, 1.62, 1.92, RED, PAINT, bevel=0.012)
    w.zcyl(p, 3.1, 1.8, -0.06, 0.06, 0.1, STEEL, METAL, segs=16)
    w.box(p, 3.05, -0.05, 3.15, 0.05, 1.5, 1.62, DARK, METAL)
    w.tube(p, [(3.1 + np.cos(a) * 0.09, 1.42 + np.sin(a) * 0.09, 0) for a in np.linspace(np.pi / 2, -np.pi * 0.9, 9)], 0.026, STEEL, METAL, segs=8)
    w.under(p, mats, hk, (3.1, 1.96, 0))
    # ------------------------------------------------------------------------- the outriggers, down
    p = HDPart("bt_legs", seed=7310)
    for x in (0.72, -3.12):
        for s in (-1, 1):
            w.box(p, x - 0.09, s * 1.1, x + 0.09, s * 1.72, 0.75, 0.93, YEL, PAINT, bevel=0.012)
            w.cyl(p, x, s * 1.62, 0.1, 0.06, 0.95, STEEL, METAL, segs=14)
            w.cyl(p, x, s * 1.62, 0.36, 0.085, 0.72, YEL_D, PAINT, segs=14)
            w.cyl(p, x, s * 1.62, 0.04, 0.2, 0.07, DARK, METAL, segs=20)
            w.box(p, x - 0.26, s * 1.62 - 0.26, x + 0.26, s * 1.62 + 0.26, 0.0, 0.045, "#7a5a3a", PAINT)                 # timber pads under the feet
    p.to_object(mats, parent=r)
    # ------------------------------------------------------------------------- the ten-tonne test block (stands beside the crane in the file)
    e = anchor("bt_block", w.B(0, 0, 3.6), r)
    p = HDPart("bt_block_m", seed=7311)
    w.box(p, -0.62, 3.0, 0.62, 4.2, 0.12, 1.24, CONC, PAINT, bevel=0.04)
    for s in (-0.4, 0.4):
        w.box(p, -0.62, 3.6 + s - 0.08, 0.62, 3.6 + s + 0.08, 0.0, 0.12, "#7a5a3a", PAINT)
    for s in (3.0, 4.2):
        for k in range(5):
            w.box(p, -0.56 + k * 0.24, s - 0.006, -0.44 + k * 0.24, s + 0.006, 0.18, 0.3, YEL, PAINT, jitter=0.0)
    w.tube(p, [(np.cos(a) * 0.14, 1.24 + np.sin(a) * 0.16, 3.6) for a in np.linspace(0, np.pi, 9)], 0.035, STEEL, METAL, segs=8)
    w.under(p, mats, e, (0, 0, 3.6))
    for nme, at in (("bt_seat", (2.4, 1.2, 0.5)), ("bt_smoke", (1.42, 2.14, -0.92)), ("bt_plateF", (3.35, 0.65, 0)), ("bt_plateR", (-3.3, 0.9, 0)), ("bt_side", (0.95, 2.24, 0.235))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.2,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("bigtom_hd", mats, meta, [("", ()), ("_road", ("bt_legs", "bt_block_m"))], YEL)
    return r, meta
