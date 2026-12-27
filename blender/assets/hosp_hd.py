"""The Ashford Hospital, HD (Level 13, build 0.76; plans/trust_plan.png, approved 26 Dec 2026; plans/trust13_spec.md).

The biggest of the Trust's houses: red brick, stone corners and slate like the lodge and the dispensary, taller, with a gable and a
round window towards the garden, a white cupola with a copper cap, roses along the south wall. It stands wall to wall with the
dispensary, which is its west wing; the doorway between them is in both walls. Inside: one long ward with twelve beds, Matron's table
in the middle, the entrance hall and the nursery at the east end.
Rectangles are the plan's, in world metres. The game places every piece of this file at world (45, 34), like the lodge.

Nodes: th_base, th_lit (lamps: lit at dusk and all night), th_south (the wall towards the camera; fades), th_roof (fades), th_bedn and
th_beds (ONE bed with its locker for each row, standing in the row's second place: the game repeats it six times), th_p0..th_p7 (eight
people of the valley in bed, heads to the north; home places in HOME), th_baby (in the first cot).
Anchors: th_name (over the front door), th_given (the board in the hall), th_frieze (the nursery's animals), th_smoke, th_clock.
"""
import numpy as np

from assets.disp_hd import BLANKET, IRON, LINK, SHEET, TILE, TILE_D, bed, bench, wall
from assets.trust_hd import (BR, BRASS, COPPER, CREAM, DARK, GREEN, GREEN_D, SLATE, STEEL, STONE, STONE_D, T, WHITE, WOOD, WOOD_D, bx, chair, desk, hip, lamp, papers, phone, w)
from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, flag_materials, flags, shots

HO = (59.0, 30.4, 72.6, 38.0)
HT, CEIL, PT = 3.3, 3.05, 0.05
EX, EZ = 69.5, 34.0                                         # the wall between the ward and the east rooms; the one between hall and nursery
BED0, STEP, NZ, SZ = 59.45, 1.66, 30.72, 35.68              # the west edge of the first bed, from bed to bed, the rows
OAK = ("#a9794a", "#a07043", "#b28252", "#a67648")
HOME = [(k, 0.0) for k in range(6)] + [(0, 3.0), (1, 3.0)]  # where each of the eight people lies in this file: place in the row, metres south of it


def ball(p, x, y, z, r, col, segs=(10, 7), **kw):
    p.sphere(w.B(x, y, z), r, col, PAINT, segs=segs, **kw)


def arm(p, a, b, r, col, skin):
    """an arm as a beam with a hand at its end"""
    w.beam(p, a, b, r * 1.8, col, PAINT)
    ball(p, *b, r * 1.15, skin, segs=(7, 5))


def hair(p, x, y, z, r, col, kind, up=False):
    """kind: short | bun | long | bald. up: the head is upright (sitting), else it lies on the pillow, its crown to the north"""
    if up:
        ball(p, x, y + r * 0.36, z - r * 0.26, r * 1.04, col, segs=(16, 11), scale=(1.0, 0.98, 1.0))
        if kind == "bun":
            ball(p, x, y + r * 0.95, z - r * 0.5, r * 0.5, col, segs=(8, 6))
        if kind == "long":
            bx(p, x - r * 1.05, z - r * 1.05, x + r * 1.05, z - r * 0.1, y - r * 1.5, y + r * 0.3, col, bevel=r * 0.35)
        return
    ball(p, x, y - r * 0.12, z - r * 0.36, r * 1.03, col, segs=(16, 11), scale=(1.01, 1.0, 0.96))
    if kind == "bun":
        ball(p, x, y + r * 0.1, z - r * 1.15, r * 0.5, col, segs=(8, 6))
    if kind == "long":
        bx(p, x - r * 1.5, z - r * 0.7, x + r * 1.5, z + r * 0.7, y - r * 1.0, y - r * 0.35, col, bevel=r * 0.3)


def face(p, x, y, z, r, up, asleep, extra=None, col=None):
    """eyes (a line when asleep), a nose; extra: stache | beard | glasses"""
    def q(a, b, c, sx, sy, sz, colr):                                                                 # a across, b towards the chin, c out of the face
        cx, cy, cz = (x + a * r, y - b * r, z + c * r) if up else (x + a * r, y + c * r, z + b * r)
        hx, hy, hz = (sx * r, sy * r, sz * r) if up else (sx * r, sz * r, sy * r)
        bx(p, cx - hx, cz - hz, cx + hx, cz + hz, cy - hy, cy + hy, colr, jitter=0.0)
    for s in (-1, 1):
        q(s * 0.36, 0.02, 0.92, 0.16 if asleep else 0.1, 0.035 if asleep else 0.11, 0.05, "#2a201a")
    q(0, 0.24, 1.0, 0.1, 0.16, 0.1, "#c98f6c" if col is None else col)
    if extra == "stache":
        q(0, 0.5, 0.95, 0.4, 0.1, 0.12, "#c9c3b6")
    if extra == "beard":
        ball(p, x, y + r * 0.2, z + r * 0.5, r * 0.8, "#1a1a1a", segs=(14, 9), scale=(1.02, 0.86, 0.95))
    if extra == "glasses":
        for s in (-1, 1):
            q(s * 0.38, 0.02, 1.02, 0.27, 0.21, 0.03, "#2b2b2b")
            q(s * 0.38, 0.02, 1.05, 0.2, 0.14, 0.03, "#cfe0e2")


def lying(p, x, z, skin, hcol, kind, night, extra=None, nose=None, small=False, arms=True):
    """somebody asleep: head on the pillow, the blanket over a body on its back, arms on top of it. x: the bed's middle, z: its head end"""
    k = 0.72 if small else 1.0
    r = 0.125 if not small else 0.115
    y, hz = 0.76, z + 0.34
    ball(p, x, y, hz, r, skin, segs=(12, 9), scale=(0.94, 1.1, 0.95))
    hair(p, x, y, hz, r, hcol, kind)
    face(p, x, y, hz, r, False, True, extra, nose)
    bx(p, x - 0.2 * k, z + 0.47, x + 0.2 * k, z + 0.74, 0.56, 0.755, night, bevel=0.07)                                      # the shoulders in a nightshirt
    bx(p, x - 0.235 * k, z + 0.68, x + 0.235 * k, z + 0.68 + 0.52 * k, 0.55, 0.8, BLANKET, bevel=0.1)                           # chest and belly, legs, feet under the blanket
    bx(p, x - 0.2 * k, z + 0.68 + 0.42 * k, x + 0.2 * k, z + 0.68 + 1.12 * k, 0.55, 0.73, BLANKET, bevel=0.08)
    bx(p, x - 0.17 * k, z + 0.68 + 1.02 * k, x + 0.17 * k, z + 0.68 + 1.24 * k, 0.55, 0.82, BLANKET, bevel=0.07)
    bx(p, x - 0.245 * k, z + 0.66, x + 0.245 * k, z + 0.84, 0.6, 0.812, SHEET, bevel=0.05)                                      # the sheet turned down
    if arms:
        for s in (-1, 1):
            arm(p, (x + s * 0.18 * k, 0.72, z + 0.52), (x + s * 0.23 * k, 0.8, z + 0.78), 0.042, night, night)
            arm(p, (x + s * 0.23 * k, 0.8, z + 0.78), (x + s * 0.07, 0.84, z + 0.7 + 0.36 * k), 0.036, night, skin)


def sitting(p, x, z, skin, hcol, kind, night, what, extra=None, nose=None):
    """somebody awake, propped up on two pillows; what: book | paper | knit | soup"""
    r, y, hz = 0.125, 1.33, z + 0.46
    bx(p, x - 0.31, z + 0.05, x + 0.31, z + 0.27, 0.6, 1.2, WHITE, bevel=0.07)                                                 # the pillows, standing
    bx(p, x - 0.27, z + 0.17, x + 0.27, z + 0.35, 0.58, 1.06, SHEET, bevel=0.06)
    bx(p, x - 0.2, z + 0.32, x + 0.2, z + 0.56, 0.56, 1.17, night, bevel=0.08)
    w.cyl(p, x, z + 0.45, 1.13, 0.05, 0.12, skin, PAINT, segs=10)
    ball(p, x, y, hz, r, skin, segs=(12, 9), scale=(0.94, 0.95, 1.1))
    hair(p, x, y, hz, r, hcol, kind, True)
    face(p, x, y, hz, r, True, False, extra, nose)
    bx(p, x - 0.23, z + 0.52, x + 0.23, z + 1.28, 0.55, 0.76, BLANKET, bevel=0.09)
    bx(p, x - 0.18, z + 1.2, x + 0.18, z + 1.84, 0.55, 0.72, BLANKET, bevel=0.07)
    bx(p, x - 0.15, z + 1.7, x + 0.15, z + 1.9, 0.55, 0.81, BLANKET, bevel=0.06)
    bx(p, x - 0.24, z + 0.5, x + 0.24, z + 0.66, 0.58, 0.785, SHEET, bevel=0.04)
    hy, zz, hw = 0.98, z + 0.84, 0.13
    if what == "soup":
        hy, hw = 0.9, 0.17
    for s in (-1, 1):
        arm(p, (x + s * 0.23, 1.08, z + 0.47), (x + s * 0.26, 0.86, z + 0.62), 0.042, night, night)
        arm(p, (x + s * 0.26, 0.86, z + 0.62), (x + s * hw, hy, zz), 0.036, night, skin)
    if what == "book":
        for s in (-1, 1):
            H.slab(w, p, (x + s * 0.004, 0.94, zz + 0.02), (x + s * 0.17, 1.0, zz + 0.02), 0.24, 0.02, "#efe9da", PAINT, "z")
        bx(p, x - 0.02, zz - 0.1, x + 0.02, zz + 0.14, 0.9, 0.93, "#7d2a22")
    if what == "paper":
        for s in (-1, 1):
            bx(p, x + (0.004 if s > 0 else -0.25), zz + 0.02 + 0.02 * (s > 0), x + (0.25 if s > 0 else -0.004), zz + 0.035 + 0.02 * (s > 0), 0.86, 1.2, "#e6e2d4", jitter=0.0)
            for i in range(5):
                bx(p, x + (0.03 if s > 0 else -0.22), zz + 0.036 + 0.02 * (s > 0), x + (0.22 if s > 0 else -0.03), zz + 0.038 + 0.02 * (s > 0), 0.9 + i * 0.055, 0.915 + i * 0.055 + (0.03 if i == 4 else 0), "#5a5852", jitter=0.0)
    if what == "knit":
        bx(p, x - 0.12, zz - 0.03, x + 0.12, zz + 0.2, 0.8, 0.93, "#c4493a", bevel=0.03)
        for s in (-1, 1):
            w.beam(p, (x + s * 0.17, 1.02, zz + 0.04), (x - s * 0.06, 0.96, zz + 0.1), 0.012, STEEL, METAL)
        ball(p, x + 0.3, 0.68, zz + 0.12, 0.075, "#c4493a", segs=(9, 7))
    if what == "soup":
        bx(p, x - 0.24, zz - 0.13, x + 0.24, zz + 0.17, 0.86, 0.885, WOOD, bevel=0.008)
        for a in (-0.2, 0.2):
            for b in (-0.1, 0.14):
                bx(p, x + a - 0.015, zz + b - 0.015, x + a + 0.015, zz + b + 0.015, 0.74, 0.86, WOOD_D, jitter=0.0)
        w.cyl(p, x - 0.03, zz + 0.02, 0.885, 0.06, 0.05, WHITE, PAINT, segs=14, radius2=0.095)
        w.cyl(p, x - 0.03, zz + 0.02, 0.925, 0.08, 0.008, "#c9822e", PAINT, segs=14)
        bx(p, x + 0.12, zz - 0.02, x + 0.2, zz + 0.08, 0.885, 0.94, "#c08a4a", bevel=0.02)


def cot(p, x0, z0):
    """a child's cot on small wheels, 0.62 x 0.95, its head to the north"""
    x1, z1 = x0 + 0.62, z0 + 0.95
    for x in (x0, x1):
        for z in (z0, z1):
            w.cyl(p, x, z, 0.05, 0.018, 0.95, WHITE, METAL, segs=8)
            ball(p, x, 0.05, z, 0.03, DARK, segs=(6, 4))
    for z in (z0, z1):
        for y in (0.55, 0.98):
            w.beam(p, (x0, y, z), (x1, y, z), 0.026, WHITE, METAL)
        for k in range(1, 6):
            x = x0 + (x1 - x0) * k / 6
            w.beam(p, (x, 0.55, z), (x, 0.98, z), 0.014, WHITE, METAL)
    for x in (x0, x1):
        for y in (0.55, 0.92):
            w.beam(p, (x, y, z0), (x, y, z1), 0.024, WHITE, METAL)
        for k in range(1, 8):
            z = z0 + (z1 - z0) * k / 8
            w.beam(p, (x, 0.55, z), (x, 0.92, z), 0.012, WHITE, METAL)
    bx(p, x0 + 0.03, z0 + 0.03, x1 - 0.03, z1 - 0.03, 0.5, 0.62, SHEET, bevel=0.03)
    bx(p, x0 + 0.13, z0 + 0.07, x1 - 0.13, z0 + 0.27, 0.62, 0.67, WHITE, bevel=0.025)


def build(mats):
    mats = flag_materials(mats)
    r = root("hosp_hd")
    people = tuple(f"th_p{i}" for i in range(8))
    names = ("th_base", "th_lit", "th_south", "th_roof", "th_bedn", "th_beds", *people, "th_baby")
    P = {n: HDPart(n, seed=8700 + i) for i, n in enumerate(names)}
    p, lit, south, roof = (P[n] for n in names[:4])
    x0, z0, x1, z1 = HO

    # ============================================================================ the shell: brick, stone corners, tall windows over the beds
    mid = [BED0 + 0.46 + STEP * k for k in range(6)]
    doors = [("N", 70.35, 71.55, 2.3), ("W", LINK[0], LINK[1], 2.1)]
    wins = [("N", m - 0.43, m + 0.43, 1.3, 2.75, 2) for m in mid] + [("S", m - 0.43, m + 0.43, 1.3, 2.75, 2) for m in mid]
    wins += [("E", 31.2, 32.4, 1.0, 2.4, 2), ("E", 35.0, 36.6, 1.0, 2.4, 2), ("S", 70.2, 71.8, 1.0, 2.4, 3)]
    H.hall(w, p, south, roof, HO, HT, BR, doors=doors, windows=wins, roof_kind="none", y_floor=0.03)
    for q, zc in ((p, z0), (south, z1)):
        s = -1 if zc == z0 else 1
        for xc, e in ((x0, -1), (x1, 1)):
            for k in range(10):
                a = 0.4 if k % 2 else 0.25
                bx(q, xc - (0 if e < 0 else a) - (0.0 if e < 0 else 0.0), zc - (0.02 if s > 0 else 0.035), xc + (a if e < 0 else 0.03), zc + (0.035 if s > 0 else 0.02), 0.34 + k * 0.295, 0.6 + k * 0.295, STONE, bevel=0.008)
    bx(south, x0, z1, x1, z1 + 0.035, 0.98, 1.08, STONE, bevel=0.008)                                                          # a string course under the windows
    # the front door: two white leaves folded back, a ramp with rails, a porch on two columns
    a, b, z = 70.35, 71.55, z0
    for e0, e1 in ((a - 0.18, a), (b, b + 0.18)):
        bx(p, e0, z - 0.05, e1, z + 0.02, 0.0, 2.3, STONE, bevel=0.01)
    bx(p, a - 0.28, z - 0.1, b + 0.28, z + 0.02, 2.3, 2.56, STONE, bevel=0.015)
    H.slab(w, p, ((a + b) / 2, 0.012, z - 1.2), ((a + b) / 2, 0.07, z), 1.5, 0.05, STONE_D, PAINT, "x")
    for x in (a - 0.18, b + 0.18):
        w.beam(p, (x, 0.85, z - 1.15), (x, 0.92, z - 0.62), 0.035, GREEN_D, METAL)
        w.cyl(p, x, z - 1.15, 0.0, 0.018, 0.88, GREEN_D, METAL, segs=8)
        bx(p, x - 0.14, z - 0.66, x + 0.14, z - 0.38, 0.0, 0.22, STONE, bevel=0.015)
        w.cyl(p, x, z - 0.52, 0.22, 0.085, 2.2, CREAM, PAINT, segs=16, radius2=0.075)
        bx(p, x - 0.13, z - 0.65, x + 0.13, z - 0.39, 2.42, 2.52, STONE, bevel=0.015)
    for x, s in ((a, 1), (b, -1)):
        bx(p, min(x, x + s * 0.045), z + T, max(x, x + s * 0.045), z + T + 0.56, 0.06, 2.24, WHITE, bevel=0.01)
        bx(p, min(x + s * 0.045, x + s * 0.052), z + T + 0.1, max(x + s * 0.045, x + s * 0.052), z + T + 0.46, 1.1, 2.05, "#b9cdd0", jitter=0.0)
        w.box(p, min(x + s * 0.045, x + s * 0.09), z + T + 0.47, max(x + s * 0.045, x + s * 0.09), z + T + 0.51, 0.95, 1.2, BRASS, METAL)

    # ============================================================================ the rooms
    ix0, iz0, ix1, iz1 = x0 + T, z0 + T, x1 - T, z1 - T
    wall(p, "z", EX, iz0, EZ, (32.9, 33.7), CEIL)
    wall(p, "z", EX, EZ, iz1, (34.35, 35.15), CEIL)
    for y0, y1, c, t in ((0.03, CEIL, "#e6e3d2", PT), (0.03, 1.25, TILE, PT + 0.012), (1.25, 1.3, TILE_D, PT + 0.018), (0.03, 0.13, TILE_D, PT + 0.018)):
        bx(p, EX, EZ - t, ix1, EZ + t, y0, y1, c, jitter=0.01)
    n = 16                                                                                                                         # the ward: oak boards, waxed, running its whole length
    for i in range(n):
        q0 = iz0 + (iz1 - iz0) * i / n
        cut = ix0 + (EX - ix0) * (0.32 + 0.37 * ((i * 5) % 7) / 6)
        for u0, u1, c in ((ix0, cut, i), (cut, EX - PT, i + 2)):
            bx(p, u0, q0, u1, q0 + (iz1 - iz0) / n, 0.03, 0.036, OAK[c % 4], jitter=0.03)
    for q0, q1, c0, c1 in ((iz0, EZ - PT, "#cfd3c0", "#7f9a86"), (EZ + PT, iz1, "#e9ddb8", "#c9b58a")):                             # hall and nursery: linoleum in squares
        bx(p, EX + PT, q0, ix1, q1, 0.03, 0.036, c0, jitter=0.0)
        nx, nz = int(round((ix1 - EX) / 0.48)), int(round((q1 - q0) / 0.48))
        for i in range(nx):
            for j in range(nz):
                if (i + j) % 2:
                    bx(p, EX + PT + (ix1 - EX - PT) * i / nx, q0 + (q1 - q0) * j / nz, EX + PT + (ix1 - EX - PT) * (i + 1) / nx, q0 + (q1 - q0) * (j + 1) / nz, 0.036, 0.038, c1, jitter=0.0)
    for y0, y1, c, t in ((0.03, 1.15, TILE, 0.014), (1.15, 1.2, TILE_D, 0.02)):                                                       # tiles to the window sills
        bx(p, ix0, iz0, EX - PT, iz0 + t, y0, y1, c, jitter=0.0)
        for q0, q1 in ((iz0, LINK[0]), (LINK[1], iz1)):
            bx(p, ix0, q0, ix0 + t, q1, y0, y1, c, jitter=0.0)
        bx(south, ix0, iz1 - t, EX - PT, iz1, y0, y1, c, jitter=0.0)
    for e in LINK:
        bx(p, x0, e - 0.05, ix0 + 0.03, e + 0.05, 0.03, 2.12, WHITE)
    bx(p, x0, LINK[0], ix0 + 0.03, LINK[1], 2.06, 2.14, WHITE)
    for m in mid:                                                                                                       # a number over every bed, a rail for the lamp
        bx(p, m - 0.09, iz0 + 0.012, m + 0.09, iz0 + 0.03, 2.82, 2.98, CREAM, jitter=0.0)
        xl = m + 0.68                                                                                                                 # a bracket lamp beside each window, over the locker
        w.beam(p, (xl, 1.72, iz0 + 0.01), (xl, 1.8, iz0 + 0.17), 0.025, BRASS, METAL)
        w.cyl(p, xl, iz0 + 0.19, 1.74, 0.11, 0.1, CREAM, PAINT, segs=14, radius2=0.05)
        w.cyl(lit, xl, iz0 + 0.19, 1.725, 0.1, 0.02, "lamp", LAMP, segs=14)

    # ---- Matron's table in the middle of the ward, her lamp, the charts; a trolley; the day table
    desk(p, 63.9, 34.14, 65.3, 34.82, "s", GREEN)
    papers(p, 64.75, 34.48, 4)
    papers(p, 65.05, 34.52, 2, col="#dfe9e2")
    phone(p, 65.12, 34.29)
    lamp(p, lit, 64.08, 34.36)
    w.cyl(p, 64.3, 34.66, 0.776, 0.04, 0.13, "#7fa8c0", PAINT, segs=10)
    for k in range(6):
        ball(p, 64.3 + np.cos(k * 1.1) * 0.06, 0.97 + (k % 2) * 0.045, 34.66 + np.sin(k * 1.1) * 0.06, 0.038, ("#d24a3a", "#f0ead8", "#e3a0ac")[k % 3], segs=(6, 4))
    chair(p, 64.6, 33.78, "s", GREEN_D)
    for y in (0.36, 0.8):                                                                                                               # the medicine trolley
        bx(p, 61.7, 33.98, 62.4, 34.42, y, y + 0.02, STEEL, METAL)
    for x in (61.73, 62.37):
        for q in (34.01, 34.39):
            w.cyl(p, x, q, 0.07, 0.012, 0.86, IRON, METAL, segs=6)
            ball(p, x, 0.06, q, 0.03, DARK, segs=(6, 4))
    for k in range(7):
        w.cyl(p, 61.8 + (k % 4) * 0.16, 34.09 + (k // 4) * 0.19, 0.82, 0.03, 0.1 + (k % 3) * 0.03, ("#7a4a24", "#3f6b52", WHITE, "#35618a")[k % 4], PAINT, segs=8)
    bx(p, 61.78, 34.04, 62.32, 34.36, 0.38, 0.52, SHEET, bevel=0.02)
    w.cyl(p, 67.1, 34.2, 0.03, 0.2, 0.05, WOOD_D, PAINT, segs=14)
    w.cyl(p, 67.1, 34.2, 0.08, 0.04, 0.6, WOOD_D, PAINT, segs=10)
    w.cyl(p, 67.1, 34.2, 0.68, 0.42, 0.04, WOOD, PAINT, segs=24)
    bx(p, 66.86, 33.98, 67.26, 34.38, 0.72, 0.732, WOOD_D, jitter=0.0)                                                                     # a draughts board, a game half done
    for i in range(4):
        for j in range(4):
            if (i + j) % 2:
                bx(p, 66.88 + i * 0.09, 34. + j * 0.09, 66.97 + i * 0.09, 34.09 + j * 0.09, 0.732, 0.735, CREAM, jitter=0.0)
    for k, (u, v) in enumerate(((0, 0), (2, 0), (1, 1), (3, 2), (0, 3), (2, 3))):
        w.cyl(p, 66.925 + u * 0.09, 34.045 + v * 0.09, 0.735, 0.032, 0.016, DARK if k < 3 else "#a33a2c", PAINT, segs=10)
    w.cyl(p, 67.36, 34.38, 0.72, 0.045, 0.08, WHITE, PAINT, segs=12)
    chair(p, 66.42, 34.2, "e", GREEN_D)
    chair(p, 67.78, 34.2, "w", GREEN_D)
    # ---- the entrance hall: a bench, a wheelchair, a plant, the board that says who gave the house
    bench(p, 71.96, 30.95, 72.36, 32.55, "e")
    w.cyl(p, 69.86, 30.95, 0.03, 0.16, 0.34, "#a8603f", PAINT, segs=14, radius2=0.2)
    for k in range(9):
        t = k * 0.7
        H.slab(w, p, (69.86, 0.36, 30.95), (69.86 + np.cos(t) * 0.3, 0.86 + (k % 3) * 0.1, 30.95 + np.sin(t) * 0.24), 0.09, 0.01, ("#3f6a30", "#4a7638", "#35592a")[k % 3], PAINT, "x")
    bx(p, 71.66, iz0 + 0.012, 72.34, iz0 + 0.04, 1.5, 2.2, WOOD_D, bevel=0.01)
    cx, cz = 72.02, 33.42                                                                                                                 # the wheelchair: cane seat, big wheels
    bx(p, cx - 0.22, cz - 0.22, cx + 0.22, cz + 0.2, 0.46, 0.5, "#b08d5c", bevel=0.01)
    bx(p, cx - 0.22, cz + 0.18, cx + 0.22, cz + 0.22, 0.5, 1.02, "#b08d5c", bevel=0.01)
    for s in (-1, 1):
        w.beam(p, (cx + s * 0.25, 0.7, cz - 0.24), (cx + s * 0.25, 0.7, cz + 0.2), 0.035, WOOD_D, PAINT)
        w.xcyl(p, cx + s * 0.27 - 0.014, cx + s * 0.27 + 0.014, 0.3, cz + 0.06, 0.3, DARK, PAINT, segs=22)
        w.xcyl(p, cx + s * 0.27 - 0.016, cx + s * 0.27 + 0.016, 0.3, cz + 0.06, 0.26, "#9aa09a", PAINT, segs=22)
        w.beam(p, (cx + s * 0.18, 0.46, cz - 0.2), (cx + s * 0.18, 0.12, cz - 0.42), 0.03, STEEL, METAL)
    bx(p, cx - 0.2, cz - 0.52, cx + 0.2, cz - 0.36, 0.1, 0.12, WOOD_D)
    # ---- the nursery: two cots, the scales, a low chair, a shelf with a bear
    cot(p, 70.52, 34.2)
    cot(p, 71.56, 34.2)
    bx(p, 71.72, 36.2, 72.36, 36.95, 0.72, 0.76, WHITE, bevel=0.01)
    for x in (71.76, 72.32):
        for q in (36.24, 36.91):
            bx(p, x - 0.02, q - 0.02, x + 0.02, q + 0.02, 0.03, 0.72, WHITE)
    bx(p, 71.86, 36.34, 72.22, 36.66, 0.76, 0.86, CREAM, METAL, bevel=0.02)
    H.slab(w, p, (71.82, 0.99, 36.5), (72.04, 0.92, 36.5), 0.3, 0.02, "#dfe7df", PAINT, "z")
    H.slab(w, p, (72.26, 0.99, 36.5), (72.04, 0.92, 36.5), 0.3, 0.02, "#dfe7df", PAINT, "z")
    w.zcyl(p, 72.04, 0.81, 36.655, 36.675, 0.045, WHITE, PAINT, segs=14)
    bx(p, 71.8, 36.74, 72.1, 36.9, 0.76, 0.82, "#e3a0ac", bevel=0.015)
    chair(p, 70.35, 36.5, "e", "#8a4a5e")
    bx(p, 69.62, 37.38, 70.9, 37.74, 0.03, 0.62, WHITE, bevel=0.012)                                                                          # a low press for linen, a bear and bricks on it
    for x in (69.66, 70.28):
        bx(p, x, 37.37, x + 0.58, 37.384, 0.08, 0.57, "#cfe0dc", bevel=0.006)
    for (u, y, q, rr) in ((0.0, 0.73, 0.0, 0.11), (0.0, 0.9, 0.0, 0.085), (-0.07, 0.97, 0.0, 0.032), (0.07, 0.97, 0.0, 0.032), (-0.1, 0.68, -0.09, 0.045), (0.1, 0.68, -0.09, 0.045)):
        ball(p, 70.0 + u, y, 37.56 + q, rr, "#a9703c", segs=(9, 7))
    for k, c in enumerate(("#c4493a", "#3f6b52", "#e3b23c", "#34586f")):
        bx(p, 70.36 + (k % 3) * 0.13, 37.5, 70.46 + (k % 3) * 0.13, 37.6, 0.62 + (k // 3) * 0.1, 0.72 + (k // 3) * 0.1, c, bevel=0.008)

    # ============================================================================ one bed for each row, and the people in them
    for n_, zz, head in (("th_bedn", NZ, "n"), ("th_beds", SZ, "s")):
        q, xb = P[n_], BED0 + STEP
        bed(q, xb, zz, head)
        za = zz if head == "n" else zz + 2.0 - 0.38                                                                                          # the locker stands by the head, a glass and something of one's own on it
        bx(q, xb + 0.98, za, xb + 1.34, za + 0.38, 0.03, 0.72, CREAM, bevel=0.012)
        bx(q, xb + 1.02, za + 0.38, xb + 1.3, za + 0.392, 0.42, 0.66, "#d5c9a8", bevel=0.006)
        w.box(q, xb + 1.14, za + 0.39, xb + 1.18, za + 0.41, 0.52, 0.56, BRASS, METAL)
        w.cyl(q, xb + 1.08, za + 0.12, 0.72, 0.035, 0.14, "#b9cdd0", PAINT, segs=10)
        bx(q, xb + 1.16, za + 0.16, xb + 1.29, za + 0.32, 0.72, 0.75, "#7d2a22", bevel=0.006)
        zf, s = (zz + 2.0, 1) if head == "n" else (zz, -1)                                                                                    # the chart hangs on the bed's foot
        bx(q, xb + 0.31, zf + s * 0.02, xb + 0.61, zf + s * 0.04, 0.42, 0.78, WOOD, jitter=0.0)
        bx(q, xb + 0.34, zf + s * 0.04, xb + 0.58, zf + s * 0.045, 0.45, 0.73, WHITE, jitter=0.0)
    X = [BED0 + 0.46 + STEP * k for k, _ in HOME]
    Z = [NZ + d for _, d in HOME]
    # the same eight faces as the callers of the game (LOOKS in trust.js), in the same order
    lying(P["th_p0"], X[0], Z[0], "#e0ac85", "#c9c3b6", "short", "#c9d3dc", "stache")
    sitting(P["th_p1"], X[1], Z[1], "#c68c5f", "#2a1f19", "long", "#d9b9c2", "book", nose="#a86f48")
    sitting(P["th_p2"], X[2], Z[2], "#f1c9a5", "#d6d1c6", "bun", "#dfe5d0", "knit", "glasses", nose="#dba684")
    lying(P["th_p3"], X[3], Z[3], "#9b6a43", "#1a1a1a", "short", "#d8d2b8", "beard", nose="#7d5231")
    sitting(P["th_p4"], X[4], Z[4], "#e0ac85", "#7a4a2a", "short", "#b9c9d8", "paper")
    lying(P["th_p5"], X[5], Z[5], "#f1c9a5", "#a8522a", "long", "#e6d6da", nose="#dba684")
    sitting(P["th_p6"], X[6], Z[6], "#6b4429", "#1c1512", "bun", "#e3d3a8", "soup", nose="#54331d")
    lying(P["th_p7"], X[7], Z[7], "#c68c5f", "#3a2a1c", "short", "#cfd8c0", nose="#a86f48")
    q, bxm, bz = P["th_baby"], 70.83, 34.2                                                                                                    # the first child of the house, in the first cot
    ball(q, bxm, 0.735, bz + 0.2, 0.075, "#f0c3a4", segs=(10, 8))
    ball(q, bxm, 0.73, bz + 0.175, 0.078, "#6d4a30", segs=(10, 7), scale=(1.0, 0.85, 0.95))
    for s in (-1, 1):
        bx(q, bxm + s * 0.028 - 0.012, bz + 0.2, bxm + s * 0.028 + 0.012, bz + 0.206, 0.806, 0.81, "#2a201a", jitter=0.0)
    bx(q, bxm - 0.13, bz + 0.26, bxm + 0.13, bz + 0.72, 0.6, 0.74, "#e9dca8", bevel=0.055)
    bx(q, bxm - 0.15, bz + 0.26, bxm + 0.15, bz + 0.36, 0.62, 0.755, WHITE, bevel=0.035)

    # ============================================================================ outside, towards the garden: roses along the wall, two benches
    for q0, q1 in ((59.25, 62.35), (64.35, 67.25), (69.25, 72.4)):
        bx(p, q0, z1 + 0.05, q1, z1 + 0.34, 0.0, 0.07, "#4a3727", jitter=0.03)
        w.beam(p, (q0, 0.05, z1 + 0.36), (q1, 0.05, z1 + 0.36), 0.05, STONE, PAINT)
        for k in range(int((q1 - q0) / 0.31)):
            x, y = q0 + 0.17 + k * 0.31, 0.24 + 0.05 * ((k * 7) % 3)
            ball(p, x, y, z1 + 0.2, 0.16, ("#3f6a30", "#35592a", "#4a7638")[k % 3], segs=(8, 6), scale=(1, 0.85, 1.05))
            for j in range(3):
                t = j * 2.1 + k
                ball(p, x + np.cos(t) * 0.09, y + 0.12, z1 + 0.2 + np.sin(t) * 0.07, 0.042, ("#d24a3a", "#f0ead8", "#e3a0ac")[(k + j) % 3], segs=(6, 4))
    for bx0 in (62.5, 67.4):
        for x in (bx0 + 0.1, bx0 + 1.6):
            for q in (z1 + 0.35, z1 + 0.6):
                bx(p, x - 0.025, q - 0.025, x + 0.025, q + 0.025, 0.0, 0.4 if q > z1 + 0.5 else 0.82, GREEN_D, METAL)
        for k in range(3):
            bx(p, bx0, z1 + 0.36 + k * 0.095, bx0 + 1.7, z1 + 0.44 + k * 0.095, 0.4, 0.435, WOOD)
        for k in range(2):
            bx(p, bx0, z1 + 0.31, bx0 + 1.7, z1 + 0.335, 0.56 + k * 0.14, 0.66 + k * 0.14, WOOD)

    # ============================================================================ the roof: slate, two chimneys, the garden gable, the cupola
    hy, rise = HT + 0.09, 1.95
    hip(roof, HO, hy, rise, 0.36)
    for cx, cz in ((61.4, 32.9), (70.4, 32.9)):
        bx(roof, cx - 0.36, cz - 0.3, cx + 0.36, cz + 0.3, hy + 0.05, hy + 2.35, BR, BRICK)
        for y in (hy + 2.0, hy + 2.28):
            bx(roof, cx - 0.42, cz - 0.36, cx + 0.42, cz + 0.36, y, y + 0.1, STONE, bevel=0.015)
        for s in (-0.16, 0.16):
            w.cyl(roof, cx + s, cz, hy + 2.38, 0.1, 0.28, "#a8603f", PAINT, segs=12, radius2=0.085)
    gx, gw, gr = 65.8, 1.8, 1.5                                                                                                                  # the gable: brick, stone along its slopes, a round window
    H.gable_end(w, roof, (gx - gw, z0, gx + gw, z1), hy, gr, z1 + 0.34, 1, BR, axis="z")
    for s in (-1, 1):
        for i in range(8):                                                                                                                         # its slate, in courses like the big roof's
            u, v = i / 8, (i + 1) / 8
            H.slab(w, roof, (gx + s * (gw + 0.16) * (1 - u), hy - 0.02 + (gr + 0.12) * u + 0.03, 36.62), (gx + s * (gw + 0.16) * (1 - v), hy - 0.02 + (gr + 0.12) * v, 36.62), 3.6, 0.05, (SLATE, "#525a63", "#616a72")[i % 3], PAINT, "z")
        w.beam(roof, (gx + s * (gw + 0.12), hy + 0.04, z1 + 0.38), (gx, hy + gr + 0.14, z1 + 0.38), 0.15, STONE, PAINT)
    w.beam(roof, (gx, hy + gr + 0.17, z1 + 0.44), (gx, hy + gr + 0.17, 34.9), 0.12, "#474e55", PAINT)
    ball(roof, gx, hy + gr + 0.36, z1 + 0.36, 0.12, STONE, segs=(10, 8))
    w.zcyl(roof, gx, hy + 0.62, z1 + 0.3, z1 + 0.4, 0.42, STONE, PAINT, segs=24)
    w.zcyl(roof, gx, hy + 0.62, z1 + 0.35, z1 + 0.41, 0.31, "#8fb0b8", PAINT, segs=24)
    for a0, a1 in (((gx - 0.31, hy + 0.62), (gx + 0.31, hy + 0.62)), ((gx, hy + 0.31), (gx, hy + 0.93))):
        w.beam(roof, (a0[0], a0[1], z1 + 0.415), (a1[0], a1[1], z1 + 0.415), 0.03, WHITE, PAINT)
    tx, tz, ty = 65.8, 34.2, hy + rise - 0.35                                                                                                      # the cupola: louvres, a copper cap, a weathervane with a stork
    bx(roof, tx - 0.55, tz - 0.55, tx + 0.55, tz + 0.55, ty, ty + 0.5, WHITE, bevel=0.015)
    w.cyl(roof, tx, tz, ty + 0.5, 0.5, 0.85, WHITE, PAINT, segs=8)
    for k in range(8):
        t = (k + 0.5) * np.pi / 4
        c, s = np.cos(t), np.sin(t)
        for j in range(4):
            y = ty + 0.66 + j * 0.15
            w.beam(roof, (tx + c * 0.47 - s * 0.13, y, tz + s * 0.47 + c * 0.13), (tx + c * 0.47 + s * 0.13, y, tz + s * 0.47 - c * 0.13), 0.05, "#7f8a88", PAINT, jitter=0.0)
    w.cyl(roof, tx, tz, ty + 1.35, 0.64, 0.09, STONE, PAINT, segs=8)
    w.cyl(roof, tx, tz, ty + 1.44, 0.58, 0.3, COPPER, PAINT, segs=16, radius2=0.42)
    w.cyl(roof, tx, tz, ty + 1.74, 0.42, 0.24, COPPER, PAINT, segs=16, radius2=0.08)
    vy = ty + 1.96
    w.cyl(roof, tx, tz, vy, 0.018, 0.6, BRASS, METAL, segs=8)
    w.beam(roof, (tx - 0.3, vy + 0.36, tz), (tx + 0.3, vy + 0.36, tz), 0.024, BRASS, METAL)
    ball(roof, tx + 0.02, vy + 0.7, tz, 0.1, BRASS, segs=(9, 6), scale=(1.5, 0.5, 0.8))
    w.beam(roof, (tx + 0.12, vy + 0.72, tz), (tx + 0.22, vy + 0.95, tz), 0.035, BRASS, METAL)
    w.beam(roof, (tx + 0.21, vy + 0.95, tz), (tx + 0.42, vy + 0.9, tz), 0.028, BRASS, METAL)
    pa, pb, pz = 69.95, 71.95, z0 - 0.36                                                                                                             # the porch's own little roof
    for s, xa in ((-1, pa), (1, pb)):
        H.slab(w, roof, (xa + s * 0.1, 2.56, pz - 0.1), ((pa + pb) / 2, 3.2, pz - 0.1), 1.0, 0.05, SLATE, PAINT, "z")
    w.beam(roof, ((pa + pb) / 2, 3.22, pz - 0.62), ((pa + pb) / 2, 3.22, z0), 0.1, "#474e55", PAINT)

    for n_ in ("th_base", "th_lit", "th_south", "th_roof"):
        w.seen(P[n_])
    for n_ in names:
        P[n_].to_object(mats, parent=r)
    for nme, at in (("th_name", (70.95, 2.43, z0 - 0.11)), ("th_given", (72.0, 1.85, iz0 + 0.045)), ("th_frieze", ((EX + ix1) / 2, 2.05, EZ + PT + 0.004)), ("th_smoke", (61.24, hy + 2.75, 32.9))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 398,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("hosp_hd", mats, meta, [("", ()), ("_open", ("th_roof", "th_south"))], GREEN)
    return r, meta
