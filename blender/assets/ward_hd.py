"""The beds of the Ashford Hospital and the people in them, HD (Level 13, build 0.76; plans/trust13_spec.md).

A file of its own because the game moves every piece of it about: which bed is taken, and by whom, changes from day to day.
Places are the plan's, in world metres; the game sets this file at world (45, 34), like the house (hosp_hd.py).

Nodes: th_bedn and th_beds (ONE bed with its locker for each row, standing in the row's second place: the game repeats it six times),
th_p0..th_p7 (eight people of the valley in bed, heads to the north; home places in HOME), th_baby (in the first cot of the nursery).
"""
from assets.disp_hd import BLANKET, SHEET, bed
from assets.hosp_hd import BED0, NZ, STEP, SZ, ball
from assets.trust_hd import BRASS, CREAM, STEEL, WHITE, WOOD, WOOD_D, bx, w
from ivlib import hall as H
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import root
from ivlib.world import flag_materials, flags, shots

HOME = [(k + 2, 0.0) for k in range(8)]  # where each of the eight people lies in this file: place in the row, metres south of it (not in the bed itself, which stands at 1: its
                                        # baked shadow of a sleeper was seen in every empty bed)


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


def build(mats):
    mats = flag_materials(mats)
    r = root("ward_hd")
    names = ("th_bedn", "th_beds", *(f"th_p{i}" for i in range(8)), "th_baby")
    P = {n: HDPart(n, seed=8704 + i) for i, n in enumerate(names)}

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

    for n_ in names:
        P[n_].to_object(mats, parent=r)
    meta = {"kind": "building", "budget_kib": 300,
            "hd": {"size": 1024, "final": 512, "livery": ("#010203",), "ao_dist": 0.5, "normal_radius": 0.02, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("ward_hd", mats, meta, [("", ())], WHITE)
    return r, meta
