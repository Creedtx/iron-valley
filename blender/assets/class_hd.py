"""What stands in the Trust School's classrooms and in its yard, HD (Level 14, build 0.77; plans/trust14_spec.md).

Places are the plan's, in world metres; the game sets this file at world (45, 34), like the house (school_hd.py).

Nodes: tc_desk (ONE desk with its chair, at the first place of the western classroom: the game repeats it eighteen times),
tc_yard (railings towards the drive, benches, the climbing frame, the drinking fountain, a basket, the white wicket in the east hedge).
"""
import numpy as np

from assets.hosp_hd import ball
from assets.trust_hd import BRASS, DARK, GREEN, GREEN_D, STEEL, STONE, STONE_D, WHITE, WOOD, WOOD_D, bx, w
from ivlib import hall as H
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import root
from ivlib.world import flag_materials, flags, shots

DESK = (79.5, 33.3)                                                                          # the middle of the first desk, its north edge
IRON = "#2f4a3f"
YARD = (77.6, 20.6, 91.8, 28.95)


def seat(p, x0, z0, L):
    """a yard bench along x, its back to the north, children's height"""
    for x in (x0 + 0.15, x0 + L - 0.15):
        bx(p, x - 0.03, z0 + 0.02, x + 0.03, z0 + 0.4, 0.0, 0.38, IRON, METAL)
        bx(p, x - 0.025, z0, x + 0.025, z0 + 0.04, 0.0, 0.76, IRON, METAL)
    for k in range(3):
        bx(p, x0, z0 + 0.06 + k * 0.12, x0 + L, z0 + 0.165 + k * 0.12, 0.38, 0.42, WOOD, bevel=0.008)
    for k in range(2):
        bx(p, x0, z0 + 0.03, x0 + L, z0 + 0.06, 0.52 + k * 0.13, 0.62 + k * 0.13, WOOD, bevel=0.008)


def build(mats):
    mats = flag_materials(mats)
    r = root("class_hd")
    names = ("tc_desk", "tc_yard")
    P = {n: HDPart(n, seed=9200 + i) for i, n in enumerate(names)}
    d, y = P["tc_desk"], P["tc_yard"]

    # ============================================================================ a school desk: a sloping lid on an iron frame, an inkwell, a book; a chair behind it
    x, z = DESK
    bx(d, x - 0.5, z, x + 0.5, z + 0.12, 0.64, 0.68, WOOD, bevel=0.008)
    bx(d, x - 0.5, z + 0.12, x + 0.5, z + 0.5, 0.52, 0.655, WOOD, bevel=0.012)
    bx(d, x - 0.485, z + 0.13, x + 0.485, z + 0.49, 0.655, 0.664, "#9a6a3c", jitter=0.03)
    bx(d, x - 0.004, z + 0.13, x + 0.004, z + 0.49, 0.664, 0.667, WOOD_D, jitter=0.0)
    w.cyl(d, x + 0.4, z + 0.06, 0.68, 0.028, 0.014, WHITE, PAINT, segs=10)
    w.cyl(d, x + 0.4, z + 0.06, 0.685, 0.019, 0.014, "#1d2740", PAINT, segs=8)
    bx(d, x - 0.36, z + 0.045, x + 0.2, z + 0.075, 0.681, 0.685, WOOD_D, jitter=0.0)
    for s in (-1, 1):
        for q in (z + 0.06, z + 0.44):
            bx(d, x + s * 0.44 - 0.018, q - 0.018, x + s * 0.44 + 0.018, q + 0.018, 0.03, 0.54, IRON, METAL)
        w.beam(d, (x + s * 0.44, 0.12, z + 0.06), (x + s * 0.44, 0.12, z + 0.44), 0.03, IRON, METAL)
    w.beam(d, (x - 0.44, 0.12, z + 0.25), (x + 0.44, 0.12, z + 0.25), 0.03, IRON, METAL)
    for s in (-1, 1):                                                                                                         # an exercise book, open
        bx(d, x + (0.004 if s > 0 else -0.17) - 0.05, z + 0.2, x + (0.17 if s > 0 else -0.004) - 0.05, z + 0.43, 0.665, 0.676, "#f1ecdd", jitter=0.02)
        for k in range(4):
            bx(d, x + (0.03 if s > 0 else -0.15) - 0.05, z + 0.235 + k * 0.045, x + (0.15 if s > 0 else -0.03) - 0.05 - (0.05 if k == 3 else 0), z + 0.241 + k * 0.045, 0.676, 0.678, "#5a6a8a", jitter=0.0)
    w.beam(d, (x + 0.2, 0.672, z + 0.24), (x + 0.3, 0.672, z + 0.4), 0.014, "#e3b23c", PAINT)
    cz = z + 0.76
    for a in (-0.17, 0.17):
        for b in (-0.17, 0.17):
            bx(d, x + a - 0.016, cz + b - 0.016, x + a + 0.016, cz + b + 0.016, 0.03, 0.38, WOOD_D)
    bx(d, x - 0.2, cz - 0.2, x + 0.2, cz + 0.2, 0.38, 0.42, WOOD, bevel=0.012)
    bx(d, x - 0.19, cz + 0.17, x + 0.19, cz + 0.2, 0.58, 0.78, WOOD, bevel=0.01)
    for s in (-1, 1):
        bx(d, x + s * 0.17 - 0.016, cz + 0.17, x + s * 0.17 + 0.016, cz + 0.2, 0.38, 0.8, WOOD_D)

    # ============================================================================ the yard
    x0, z0, x1, z1 = YARD
    zr = 28.2                                                                                                                  # railings towards the drive: low, green, a rounded top; the front path passes south of them
    n = 52
    for k in range(n + 1):
        q = z0 + 0.1 + (zr - z0 - 0.1) * k / n
        big = k % 13 == 0
        bx(y, x0 - (0.035 if big else 0.012), q - (0.035 if big else 0.012), x0 + (0.035 if big else 0.012), q + (0.035 if big else 0.012), 0.0, 1.0 if big else 0.84, IRON, METAL, jitter=0.0)
        if big:
            ball(y, x0, 1.04, q, 0.055, IRON, segs=(8, 6))
    for yy in (0.16, 0.84):
        w.beam(y, (x0, yy, z0 + 0.1), (x0, yy, zr), 0.035, IRON, METAL)
    seat(y, 78.5, 20.72, 1.7)
    seat(y, 87.0, 20.72, 1.7)
    # the climbing frame: tubes painted red, yellow and blue, a ladder, a bar to hang from
    a, b, c, e, h = 83.4, 21.3, 85.4, 22.7, 1.55
    for xx, col in ((a, "#b8412f"), ((a + c) / 2, "#d9a92f"), (c, "#35618a")):
        for q in (b, e):
            w.cyl(y, xx, q, 0.0, 0.028, h, col, METAL, segs=8)
        for yy in (0.4, 0.8, 1.2, h):
            w.beam(y, (xx, yy, b), (xx, yy, e), 0.045, col, METAL)
    for q in (b, e):
        for yy in (0.8, h):
            w.beam(y, (a, yy, q), (c, yy, q), 0.045, "#4f8a5a", METAL)
    w.beam(y, (a, h, (b + e) / 2), (c, h, (b + e) / 2), 0.045, "#4f8a5a", METAL)
    # a drinking fountain of stone, a wire basket
    w.cyl(y, 82.2, 20.95, 0.0, 0.19, 0.08, STONE_D, PAINT, segs=14)
    w.cyl(y, 82.2, 20.95, 0.08, 0.11, 0.5, STONE, PAINT, segs=14, radius2=0.09)
    w.cyl(y, 82.2, 20.95, 0.58, 0.12, 0.09, STONE, PAINT, segs=16, radius2=0.22)
    w.cyl(y, 82.2, 20.95, 0.668, 0.17, 0.008, "#8fc0cc", PAINT, segs=16)
    w.cyl(y, 82.2, 20.85, 0.66, 0.015, 0.13, BRASS, METAL, segs=8)
    w.cyl(y, 86.4, 20.92, 0.0, 0.16, 0.5, GREEN_D, METAL, segs=12, radius2=0.19)
    w.cyl(y, 86.4, 20.92, 0.49, 0.165, 0.015, DARK, PAINT, segs=12)
    # the wicket in the east hedge: two white posts, the gate folded back against the hedge, a latch
    for q in (28.86, 30.54):
        bx(y, 92.55, q - 0.07, 92.69, q + 0.07, 0.0, 1.25, WHITE, bevel=0.012)
        bx(y, 92.51, q - 0.11, 92.73, q + 0.11, 1.25, 1.31, WHITE, bevel=0.015)
    for k in range(9):
        xx = 92.8 + k * 0.145
        bx(y, xx - 0.035, 30.5, xx + 0.035, 30.525, 0.1, 0.92 + 0.1 * np.sin(np.pi * k / 8), WHITE, bevel=0.006, jitter=0.01)
    for yy in (0.25, 0.78):
        w.beam(y, (92.72, yy, 30.54), (94.0, yy, 30.54), 0.045, WHITE, PAINT)
    w.beam(y, (92.76, 0.27, 30.545), (93.96, 0.76, 30.545), 0.035, WHITE, PAINT)
    w.beam(y, (93.9, 0.8, 30.5), (93.99, 0.8, 30.5), 0.03, STEEL, METAL)

    for n_ in names:
        w.seen(P[n_])
        P[n_].to_object(mats, parent=r)
    meta = {"kind": "building", "budget_kib": 200,
            "hd": {"size": 1024, "final": 512, "livery": ("#010203",), "ao_dist": 0.5, "normal_radius": 0.02, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("class_hd", mats, meta, [("", ())], GREEN)
    return r, meta
