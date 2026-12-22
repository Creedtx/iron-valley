"""The night shift's plant, HD (Level 10, build 0.60; plans/level10_plan.png, approved 22 Dec 2026). Four things in one file, each
hung from its own empty (they stand 6 m apart here so that nothing shades its neighbour in the bake); the game takes an
empty, stands it where the plan says and turns it.

nt_tower    a floodlight tower of 1976: a concrete foot 0.7 m square, a galvanised lattice mast 5.6 m tall with a ladder, a
            crossarm and two banks of four lamps looking down to the front (Blender -Y, the game's south). The glasses are
            nt_lens1 and nt_lens2, one object a bank, so the game can switch them bank by bank. Anchors nt_bank1, nt_bank2.
nt_clock    the clocking-in clock by the main gate, 0.5 m square: a post, a tin hood, the oak time recorder with its dial and
            the card racks (IN and OUT); its front looks to Blender +Y (the game's north: the crew stand inside the gate). The
            night shift lamp stands on the hood: nt_lamp (glass). Anchor nt_clock_sign on its back, to the road.
nt_canteen  Ma Pelling's set for the servery top: an urn, the big stew pot on a hot plate, enamel bowls, mugs, a loaf and a
            ladle, 1.0 x 0.4 m; origin on the counter. Anchors nt_steam1 (urn), nt_steam2 (pot).
nt_t3       the makers' tier 3 control cabinet of 1976, 0.42 x 0.24 m and 1.2 m tall on its stand: door, louvres, a meter, push
            buttons and a three-colour lamp stack (nt_t3_green lights when it runs). Front to Blender -Y. Anchor nt_t3_plate.
"""
import math

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import flag_materials, flags, shots

GALV, GALV_D, CONC, STEEL, DARK = "#a3aab0", "#7f868c", "#8c887e", "#8d939a", "#2b2e30"
OAK, OAK_D, CREAM, RED, YEL = "#8a5a30", "#6b4424", "#e6dfca", "#b3261e", "#e3a52a"
ENAMEL, BLUE_E, HAMMER, GLASS = "#e9e4d6", "#2f5d8a", "#5f7f86", "#dfe6e2"


def tower(at, r):
    """the mast, its two lamp banks and their glasses"""
    e = anchor("nt_tower", at, r)
    ax, ay, _ = at
    p = HDPart("nt_mast", seed=6101)

    def P(x, y, z):
        return (ax + x, ay + y, z)
    p.box(P(0, 0, 0.09), (0.7, 0.7, 0.18), CONC, PAINT, bevel=0.02, jitter=0.02)
    p.box(P(0, 0, 0.195), (0.56, 0.56, 0.03), GALV_D, METAL)
    H, B, T = 5.25, 0.24, 0.11                                                   # the height of the mast, its half width at the foot and at the head

    def leg(sx, sy, z):
        k = B + (T - B) * (z - 0.2) / (H - 0.2)
        return P(sx * k, sy * k, z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.angle(leg(sx, sy, 0.2), leg(sx, sy, H), 0.05, 0.008, GALV, METAL, flip=(-sx, -sy))
            p.bolt(P(sx * 0.24, sy * 0.24, 0.225), axis="Z", size=0.03)
    n = 8                                                                        # the bays: a ring of four ties and one diagonal a face, turned about every bay
    zs = [0.2 + (H - 0.2) * k / n for k in range(n + 1)]
    faces = (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))
    for k in range(n):
        for (a, b) in faces:
            p.beam(leg(*a, zs[k + 1]), leg(*b, zs[k + 1]), 0.022, GALV, METAL)
            u, v = (a, b) if k % 2 else (b, a)
            p.beam(leg(*u, zs[k]), leg(*v, zs[k + 1]), 0.02, GALV, METAL)
    # the ladder up the back, and its two stiles
    for s in (-1, 1):
        p.beam(P(s * 0.13, 0.31, 0.25), P(s * 0.13, 0.2, H - 0.1), 0.022, GALV_D, METAL)
    for k in range(17):
        z = 0.45 + k * 0.28
        y = 0.31 + (0.2 - 0.31) * (z - 0.25) / (H - 0.35)
        p.beam(P(-0.13, y, z), P(0.13, y, z), 0.016, GALV_D, METAL)
    # the switch box and the armoured cable up one leg
    p.box(P(0.0, -0.3, 0.95), (0.26, 0.12, 0.36), HAMMER, PAINT, bevel=0.012)
    p.box(P(0.06, -0.366, 0.95), (0.03, 0.02, 0.12), RED, PAINT)
    p.box(P(-0.06, -0.364, 1.05), (0.1, 0.008, 0.06), YEL, PAINT, jitter=0.0)
    p.tube([P(0.1, -0.28, 1.12), P(0.16, -0.2, 1.4), P(0.1, -0.13, H - 0.2)], 0.016, DARK, PAINT, segs=6)
    # the crossarm, a small deck, and a handrail
    p.box(P(0, 0, H + 0.02), (0.62, 0.5, 0.04), GALV_D, METAL)
    p.channel(P(-1.0, -0.16, H + 0.1), P(1.0, -0.16, H + 0.1), 0.1, 0.05, 0.01, GALV, METAL)
    p.channel(P(-1.0, -0.16, H + 0.52), P(1.0, -0.16, H + 0.52), 0.08, 0.05, 0.01, GALV, METAL)
    for x in (-0.98, -0.12, 0.12, 0.98):
        p.beam(P(x, -0.16, H + 0.05), P(x, -0.16, H + 0.56), 0.04, GALV, METAL)
    for s in (-1, 1):
        p.beam(P(s * 0.1, 0.1, H), P(s * 0.8, -0.14, H + 0.1), 0.03, GALV, METAL)
        p.beam(P(s * 0.28, 0.22, H + 0.04), P(s * 0.28, 0.22, H + 0.6), 0.024, GALV_D, METAL)
    p.beam(P(-0.28, 0.22, H + 0.6), P(0.28, 0.22, H + 0.6), 0.024, GALV_D, METAL)
    # the lamps: two banks of four, drums tilted down to the front, each with a hood
    tilt = math.radians(38)
    fy, fz = -math.cos(tilt), -math.sin(tilt)                                    # which way they look
    for b, s in ((1, -1), (2, 1)):
        g = HDPart(f"nt_glass{b}", seed=6110 + b)
        for i in (0, 1):
            for j in (0, 1):
                x, z = s * (0.34 + i * 0.4), H + 0.1 + j * 0.42
                c = P(x, -0.3, z)
                rot = (38, 0, 0)
                p.box(c, (0.32, 0.17, 0.3), HAMMER, PAINT, rot=rot, bevel=0.015, jitter=0.01)
                p.box((c[0], c[1] - fy * 0.12, c[2] - fz * 0.12), (0.2, 0.1, 0.2), GALV_D, METAL, rot=rot, jitter=0.01)
                f = (c[0], c[1] + fy * 0.092, c[2] + fz * 0.092)
                p.box(f, (0.35, 0.02, 0.33), GALV, METAL, rot=rot)
                g.box((c[0], c[1] + fy * 0.106, c[2] + fz * 0.106), (0.29, 0.012, 0.27), GLASS, PAINT, rot=rot, jitter=0.0)
                p.beam(P(x - 0.17, -0.3, z), P(x - 0.17, -0.17, z), 0.024, DARK, METAL)
                p.beam(P(x + 0.17, -0.3, z), P(x + 0.17, -0.17, z), 0.024, DARK, METAL)
        el = anchor(f"nt_lens{b}", (0, 0, 0), e)
        o = g.to_object(MATS, pivot=at, parent=el)
        o.location = (0, 0, 0)
        anchor(f"nt_bank{b}", (s * 0.54, -0.42, H + 0.28), e)
    o = p.to_object(MATS, pivot=at, parent=e)
    o.location = (0, 0, 0)


def clock(at, r):
    """the time recorder and the card racks under their hood"""
    e = anchor("nt_clock", at, r)
    ax, ay, _ = at
    p = HDPart("nt_clock_m", seed=6121)

    def P(x, y, z):
        return (ax + x, ay + y, z)
    p.box(P(0, 0, 0.04), (0.5, 0.5, 0.08), CONC, PAINT, bevel=0.015)
    for s in (-1, 1):
        p.box(P(s * 0.2, -0.1, 1.05), (0.06, 0.06, 1.98), OAK_D, PAINT, jitter=0.01)
    p.box(P(0, -0.1, 1.18), (0.46, 0.03, 1.3), OAK, PAINT, jitter=0.01)                            # the back board
    for k in range(4):
        p.box(P(-0.17 + k * 0.113, -0.117, 1.18), (0.006, 0.006, 1.3), OAK_D, PAINT, jitter=0.0)
    # the recorder: an oak case, a brass-ringed dial, the slot and the lever
    p.box(P(0, 0.03, 1.52), (0.34, 0.24, 0.46), OAK, PAINT, bevel=0.018, jitter=0.01)
    p.box(P(0, 0.03, 1.765), (0.38, 0.27, 0.03), OAK_D, PAINT, bevel=0.01)
    p.box(P(0, 0.03, 1.28), (0.38, 0.27, 0.03), OAK_D, PAINT, bevel=0.01)
    p.cyl(P(0, 0.158, 1.6), 0.118, 0.02, "brass", METAL, axis="Y", segs=24)
    p.cyl(P(0, 0.17, 1.6), 0.1, 0.008, CREAM, PAINT, axis="Y", segs=24, jitter=0.0)
    for k in range(12):
        a = k * math.pi / 6
        L = 0.02 if k % 3 == 0 else 0.012
        p.box(P(math.sin(a) * 0.085, 0.176, 1.6 + math.cos(a) * 0.085), (0.008, 0.004, L), DARK, PAINT, rot=(0, math.degrees(a), 0), jitter=0.0)
    p.box(P(0.022, 0.178, 1.578), (0.052, 0.004, 0.012), DARK, PAINT, rot=(0, 40, 0), jitter=0.0)     # five o'clock: the hour hand
    p.box(P(0, 0.18, 1.635), (0.008, 0.004, 0.08), DARK, PAINT, jitter=0.0)                          # and the minute hand at twelve
    p.box(P(0, 0.155, 1.39), (0.16, 0.02, 0.05), "brass", METAL)
    p.box(P(0, 0.167, 1.395), (0.1, 0.006, 0.012), DARK, PAINT, jitter=0.0)
    p.beam(P(0.17, 0.06, 1.45), P(0.225, 0.14, 1.4), 0.018, "brass", METAL)
    p.sphere(P(0.23, 0.148, 1.396), 0.02, RED, PAINT, segs=(8, 6))
    # the racks: IN to the left, OUT to the right, cards standing in their slots
    for s, lab in ((-1, "#8fb0b8"), (1, "#c9a24a")):
        cx = s * 0.112
        p.box(P(cx, -0.055, 0.88), (0.2, 0.06, 0.6), DARK, PAINT, jitter=0.01)
        p.box(P(cx, -0.02, 1.205), (0.2, 0.012, 0.045), lab, PAINT, jitter=0.0)
        for k in range(6):
            z = 0.63 + k * 0.095
            p.box(P(cx, -0.018, z - 0.026), (0.19, 0.016, 0.012), STEEL, METAL)
            for j in (-1, 0, 1):
                if (k * 3 + j + (0 if s < 0 else 1)) % 4 == 1:
                    continue
                p.box(P(cx + j * 0.06, -0.022, z + 0.012), (0.048, 0.004, 0.07), CREAM if (k + j) % 3 else "#d8c89a", PAINT, jitter=0.0)
    # the hood, and the lamp on it
    p.box(P(0, 0.03, 2.08), (0.56, 0.52, 0.02), "#565c5a", METAL, rot=(-9, 0, 0))
    for s in (-1, 1):
        p.beam(P(s * 0.2, -0.1, 1.86), P(s * 0.2, 0.2, 2.04), 0.025, OAK_D, PAINT)
    p.cyl(P(0, -0.02, 2.12), 0.075, 0.05, DARK, METAL, segs=14)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.beam(P(math.cos(a) * 0.074, -0.02 + math.sin(a) * 0.074, 2.14), P(math.cos(a) * 0.05, -0.02 + math.sin(a) * 0.05, 2.32), 0.01, DARK, METAL)
    p.cyl(P(0, -0.02, 2.325), 0.055, 0.016, DARK, METAL, segs=14)
    g = HDPart("nt_lamp_m", seed=6122)
    g.cyl(P(0, -0.02, 2.215), 0.056, 0.14, GLASS, PAINT, segs=14, radius2=0.044, jitter=0.0)
    g.dome(P(0, -0.02, 2.285), 0.044, GLASS, PAINT, segs=(14, 5), jitter=0.0)
    o = p.to_object(MATS, pivot=at, parent=e)
    o.location = (0, 0, 0)
    el = anchor("nt_lamp", (0, 0, 0), e)
    o = g.to_object(MATS, pivot=at, parent=el)
    o.location = (0, 0, 0)
    anchor("nt_clock_sign", (0, -0.135, 1.5), e)
    anchor("nt_lamp_spot", (0, -0.02, 2.22), e)


def canteen(at, r):
    """what Ma Pelling sets out on the servery at ten to midnight"""
    e = anchor("nt_canteen", at, r)
    ax, ay, _ = at
    p = HDPart("nt_canteen_m", seed=6131)

    def P(x, y, z):
        return (ax + x, ay + y, z)
    # the urn
    p.cyl(P(-0.36, 0.0, 0.03), 0.13, 0.06, DARK, METAL, segs=20)
    p.cyl(P(-0.36, 0.0, 0.24), 0.125, 0.36, STEEL, METAL, segs=24)
    for z in (0.09, 0.39):
        p.cyl(P(-0.36, 0.0, z), 0.13, 0.016, "brass", METAL, segs=24)
    p.dome(P(-0.36, 0.0, 0.42), 0.122, STEEL, METAL, segs=(24, 5), scale=(1, 1, 0.45))
    p.sphere(P(-0.36, 0.0, 0.49), 0.02, DARK, PAINT, segs=(8, 6))
    p.cyl(P(-0.36, -0.15, 0.12), 0.013, 0.07, "brass", METAL, axis="Y", segs=8)
    p.box(P(-0.36, -0.175, 0.145), (0.012, 0.012, 0.05), RED, PAINT)
    # the hot plate and the stew pot, its lid tipped on the rim, the ladle in it
    p.box(P(0.05, 0.02, 0.035), (0.42, 0.36, 0.07), ENAMEL, PAINT, bevel=0.012, jitter=0.0)
    p.cyl(P(0.05, 0.02, 0.078), 0.15, 0.016, DARK, METAL, segs=20)
    p.box(P(-0.1, -0.165, 0.035), (0.04, 0.012, 0.04), RED, PAINT, jitter=0.0)
    p.cyl(P(0.05, 0.02, 0.19), 0.165, 0.21, BLUE_E, PAINT, segs=28, jitter=0.01)
    p.ring(P(0.05, 0.02, 0.296), 0.176, 0.155, 0.014, ENAMEL, PAINT, axis="Z", segs=28)
    p.cyl(P(0.05, 0.02, 0.272), 0.152, 0.01, "#7a4424", PAINT, segs=24, jitter=0.02)
    for k in range(9):                                                                              # carrots and dumplings on the gravy
        a, q = k * 2.4, 0.03 + 0.012 * k
        p.sphere(P(0.05 + math.cos(a) * q, 0.02 + math.sin(a) * q, 0.277), 0.018 if k % 3 else 0.03, "#d9772b" if k % 3 else "#e4d3a8", PAINT, segs=(7, 4), scale=(1, 1, 0.5))
    for s in (-1, 1):
        p.tube([P(0.05 + s * 0.165, 0.0, 0.24), P(0.05 + s * 0.215, 0.0, 0.25), P(0.05 + s * 0.215, 0.05, 0.25), P(0.05 + s * 0.165, 0.05, 0.24)], 0.009, DARK, METAL, segs=6)
    p.tube([P(0.1, 0.06, 0.275), P(0.17, 0.12, 0.42), P(0.2, 0.15, 0.46)], 0.008, STEEL, METAL, segs=6)
    # enamel bowls in two stacks, a tray of mugs, the loaf on its board
    for cx, cy, n in ((0.36, 0.1, 5), (0.36, -0.08, 4)):
        for k in range(n):
            p.cyl(P(cx, cy, 0.022 + k * 0.02), 0.05, 0.036, ENAMEL, PAINT, segs=16, radius2=0.078, jitter=0.0)
        p.ring(P(cx, cy, 0.04 + (n - 1) * 0.02), 0.08, 0.07, 0.006, BLUE_E, PAINT, axis="Z", segs=16)
    p.box(P(-0.12, -0.15, 0.008), (0.24, 0.12, 0.014), OAK, PAINT)
    p.box(P(-0.14, -0.15, 0.05), (0.17, 0.085, 0.075), "#b97a3c", PAINT, bevel=0.03, jitter=0.02)
    for k in range(3):
        p.cyl(P(0.12 + k * 0.095, -0.16, 0.045), 0.036, 0.08, (ENAMEL, "#8fb0b8", ENAMEL)[k], PAINT, segs=14, jitter=0.0)
        p.cyl(P(0.12 + k * 0.095, -0.16, 0.08), 0.03, 0.012, "#6b3f22", PAINT, segs=12, jitter=0.0)
    o = p.to_object(MATS, pivot=at, parent=e)
    o.location = (0, 0, 0)
    anchor("nt_steam1", (-0.36, 0, 0.5), e)
    anchor("nt_steam2", (0.05, 0.02, 0.32), e)


def cabinet(at, r):
    """the makers' control cabinet that comes with a tier 3 refit"""
    e = anchor("nt_t3", at, r)
    ax, ay, _ = at
    p = HDPart("nt_t3_m", seed=6141)

    def P(x, y, z):
        return (ax + x, ay + y, z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.angle(P(sx * 0.19, sy * 0.1, 0.0), P(sx * 0.19, sy * 0.1, 0.36), 0.035, 0.006, DARK, METAL, flip=(-sx, -sy))
    p.box(P(0, 0, 0.2), (0.36, 0.18, 0.012), DARK, METAL)
    p.box(P(0, 0, 0.72), (0.42, 0.22, 0.74), HAMMER, PAINT, bevel=0.014, jitter=0.01)
    p.box(P(0, -0.114, 0.72), (0.37, 0.012, 0.68), "#6b8d94", PAINT, bevel=0.006, jitter=0.0)
    p.box(P(0.165, -0.126, 0.72), (0.02, 0.016, 0.1), "chrome", METAL)
    for k in range(6):
        p.box(P(0, -0.121, 0.44 + k * 0.026), (0.26, 0.008, 0.012), DARK, METAL, rot=(25, 0, 0), jitter=0.0)
    p.box(P(-0.07, -0.123, 0.95), (0.15, 0.008, 0.12), DARK, PAINT, jitter=0.0)                       # the meter
    p.box(P(-0.07, -0.128, 0.955), (0.13, 0.004, 0.09), CREAM, PAINT, jitter=0.0)
    p.box(P(-0.055, -0.131, 0.955), (0.005, 0.003, 0.07), RED, PAINT, rot=(0, 28, 0), jitter=0.0)
    for k, c in enumerate(("#2f8a4a", YEL, RED)):
        p.cyl(P(0.07 + k * 0.042, -0.128, 0.985), 0.014, 0.018, c, PAINT, axis="Y", segs=12, jitter=0.0)
    p.cyl(P(0.112, -0.128, 0.9), 0.032, 0.014, YEL, PAINT, axis="Y", segs=16, jitter=0.0)
    p.cyl(P(0.112, -0.142, 0.9), 0.024, 0.022, RED, PAINT, axis="Y", segs=16, jitter=0.0)
    # the lamp stack on a short stem
    p.cyl(P(0.12, 0, 1.13), 0.012, 0.1, STEEL, METAL, segs=8)
    p.cyl(P(0.12, 0, 1.185), 0.036, 0.014, DARK, METAL, segs=14)
    p.cyl(P(0.12, 0, 1.262), 0.031, 0.045, "#c9862a", PAINT, segs=14, jitter=0.0)
    p.cyl(P(0.12, 0, 1.31), 0.031, 0.045, "#8f2a22", PAINT, segs=14, jitter=0.0)
    p.cyl(P(0.12, 0, 1.342), 0.034, 0.014, DARK, METAL, segs=14)
    g = HDPart("nt_t3_green_m", seed=6142)
    g.cyl(P(0.12, 0, 1.215), 0.031, 0.045, "#3f9a5a", PAINT, segs=14, jitter=0.0)
    # the armoured cables out of the bottom
    for s in (-1, 1):
        p.tube([P(s * 0.08, 0.02, 0.36), P(s * 0.08, 0.04, 0.12), P(s * 0.1, 0.12, 0.03)], 0.015, DARK, PAINT, segs=6)
    o = p.to_object(MATS, pivot=at, parent=e)
    o.location = (0, 0, 0)
    el = anchor("nt_t3_green", (0, 0, 0), e)
    o = g.to_object(MATS, pivot=at, parent=el)
    o.location = (0, 0, 0)
    anchor("nt_t3_plate", (-0.02, -0.122, 0.66), e)


MATS = None


def build(mats):
    global MATS
    MATS = flag_materials(mats)
    r = root("night_hd")
    tower((0.0, 0.0, 0.0), r)
    clock((6.0, 0.0, 0.0), r)
    canteen((10.0, 0.0, 0.0), r)
    cabinet((13.0, 0.0, 0.0), r)
    meta = {
        "kind": "building", "budget_kib": 260,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.008, "grain": 0.4,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    sets = {"_tower": ("nt_mast", "nt_glass1", "nt_glass2"), "_clock": ("nt_clock_m", "nt_lamp_m"), "_canteen": ("nt_canteen_m",), "_t3": ("nt_t3_m", "nt_t3_green_m")}
    every = [n for s in sets.values() for n in s]
    meta["renders"] = shots("night_hd", MATS, meta, [(k, [n for n in every if n not in s]) for k, s in sets.items()], HAMMER)
    return r, meta
