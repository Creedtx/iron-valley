"""The Ashford Trust's works bus, HD (Level 8, build 0.74; plans/trust_plan.png, approved 26 Dec 2026).

A single-decker of the late 1960s, bought second-hand and painted for the Trust: valley green below the waist, a cream band,
cream window pillars and a cream roof, chrome bumpers, a folding door behind the front bumper on the nearside, as a one-man
bus has it. Modelled round its own middle, along x: the nose points to +x, the nearside (the door's) is -z.
6.9 m long, 2.2 m wide, 2.6 m high; front axle at x +1.55, rear axle at x -1.95 (the game turns it round that one).

Nodes: bu_body, bu_in (the floor, seats and poles seen through the windows), bu_glass (the panes: the game makes them
see-through), bu_doorA and bu_doorB (the door's two leaves, each hung at its own outer edge), wheel_fl, wheel_fr, wheel_rl,
wheel_rr (at their hubs), lamp_head, lamp_brake, lamp_rev, pax_0 .. pax_5 (passengers, a row each).
Anchors: blind_f, blind_n (the destination blinds), name_n, name_s (the Trust's name along the sides), name_r (the back),
driver (the driver's seat).
"""
import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
GREEN, GREEN_D, CREAM, CHROME, BLACK, RUBBER, GLASS, SEAT, FLOOR, STEEL, RED, AMBER = "#2f6a40", "#214c2e", "#e7dcc0", "#c7cacd", "#1c1c1e", "#242426", "#9fb6bc", "#7a3b2c", "#4d4a44", "#8b8f8c", "#a3261c", "#d98a1e"
FA, RA, HL, HW = 1.55, -1.95, 3.45, 1.1                    # the axles, half its length, half its width
WAIST, HEAD = 1.3, 2.08                                   # the bottom and the top of the windows
DOOR = (2.36, 3.16)                                       # the doorway along x
SKINS, COATS, CAPS = ("#e0ac85", "#c98f68", "#8d5a3c", "#f0c39e"), ("#34586f", "#5b4a3a", "#4a4f57", "#6d7357", "#7a3b2c", "#3f5a48"), ("#2b2e30", "#5a3a22", "#4a4f57", "#c9c4ba")


def rounded(p, x0, x1, hw, y0, y1, col, mat=PAINT, r=0.12, **kw):
    """a body panel with its four corners taken off, in steps"""
    n = 4
    for k in range(n):
        a = np.pi / 2 * k / n
        b = np.pi / 2 * (k + 1) / n
        ins = r * (1 - np.sin((a + b) / 2))                                                       # how far the side draws in here
        d0, d1 = r * (1 - np.cos(a)), r * (1 - np.cos(b))
        for s in (0, 1):
            u0, u1 = (x0 + d0, x0 + d1) if s == 0 else (x1 - d1, x1 - d0)
            w.box(p, u0, -hw + ins, u1, hw - ins, y0, y1, col, mat, jitter=0.0, **kw)
    w.box(p, x0 + r, -hw, x1 - r, hw, y0, y1, col, mat, jitter=0.01, **kw)


def side(p, x0, x1, z, y0, y1, col, mat=PAINT, d=0.012, **kw):
    """a flat piece on one flank: z = +1 the offside, -1 the nearside"""
    a, b = sorted((z * HW, z * (HW + d)))
    w.box(p, x0, a, x1, b, y0, y1, col, mat, jitter=0.0, **kw)


def wheel(name, x, z, twin):
    p = HDPart(name, seed=7420 + int((x + 3) * 10) + int(z > 0))
    s = 1 if z > 0 else -1
    a, b = sorted((z, z - s * (0.34 if twin else 0.22)))
    w.zcyl(p, x, 0.43, a, b, 0.43, RUBBER, PAINT, segs=26)
    f = z + s * 0.004
    w.zcyl(p, x, 0.43, *sorted((z - s * 0.02, f)), 0.27, CREAM, PAINT, segs=22)
    w.zcyl(p, x, 0.43, *sorted((f, f + s * 0.012)), 0.17, GREEN_D, PAINT, segs=18)
    w.zcyl(p, x, 0.43, *sorted((f, f + s * 0.045)), 0.075, CHROME, METAL, segs=14)
    for k in range(8):
        t = k * np.pi / 4
        w.zcyl(p, x + np.cos(t) * 0.13, 0.43 + np.sin(t) * 0.13, *sorted((f + s * 0.012, f + s * 0.026)), 0.016, CHROME, METAL, segs=6)
    return p, (x, 0.43, z - s * 0.11)


def bust(p, x, z, k):
    """a passenger from the waist up, looking ahead"""
    skin, coat, cap = SKINS[k % 4], COATS[k % 6], CAPS[(k * 3) % 4]
    w.box(p, x - 0.13, z - 0.19, x + 0.11, z + 0.19, 0.98, 1.5, coat, PAINT, bevel=0.07, seg=2, jitter=0.02)
    w.cyl(p, x, z, 1.46, 0.055, 0.1, skin, PAINT, segs=10)
    p.sphere(w.B(x + 0.01, 1.64, z), 0.125, skin, PAINT, segs=(14, 9), scale=(1.0, 0.92, 1.12))
    if k % 3 == 1:                                                                                # a headscarf or bare hair instead of a cap
        p.sphere(w.B(x - 0.03, 1.675, z), 0.135, cap if k % 2 else COATS[(k + 2) % 6], PAINT, segs=(14, 9), scale=(0.96, 1.0, 1.05))
    else:
        w.cyl(p, x - 0.01, z, 1.7, 0.135, 0.07, cap, PAINT, segs=16, radius2=0.11)
        w.box(p, x + 0.07, z - 0.09, x + 0.21, z + 0.09, 1.695, 1.715, cap, PAINT, bevel=0.008, jitter=0.0)


def build(mats):
    mats = flag_materials(mats)
    r = root("bus_hd")
    b, inn, gl = HDPart("bu_body", seed=7401), HDPart("bu_in", seed=7402), HDPart("bu_glass", seed=7403)

    # ============================================================================ under the floor
    w.box(b, -HL + 0.25, -0.42, HL - 0.3, 0.42, 0.34, 0.5, BLACK, METAL)
    for x in (FA, RA):
        w.zcyl(b, x, 0.43, -0.9, 0.9, 0.06, BLACK, METAL, segs=8)
        w.box(b, x - 0.62, -0.86, x + 0.62, 0.86, 0.5, 0.6, BLACK, METAL)
    w.box(b, -0.9, 0.5, 0.3, 0.98, 0.24, 0.5, BLACK, METAL, bevel=0.03)                             # the tank, the battery box
    w.box(b, -0.7, -0.98, -0.1, -0.56, 0.26, 0.5, BLACK, METAL, bevel=0.02)
    w.tube(b, [(RA - 0.4, 0.34, 0.5), (-HL + 0.1, 0.32, 0.5), (-HL - 0.03, 0.32, 0.52)], 0.035, STEEL, METAL, segs=8)

    # ============================================================================ the lower body: skirts between the arches, the panels above them
    def arches(y0, y1, col, hw=HW, x0=-HL, x1=HL):
        """a course of the body below the top of the wheel arches: open where the wheels are"""
        cur = x0
        for c, q in ((RA, 0.56), (FA, 0.56)):
            half = np.sqrt(max(0.0, q * q - max(0.0, (y0 + y1) / 2 - 0.43) ** 2))
            if c - half > cur:
                w.box(b, cur, -hw, c - half, hw, y0, y1, col, PAINT, jitter=0.0)
            cur = c + half
        w.box(b, cur, -hw, x1, hw, y0, y1, col, PAINT, jitter=0.0)
    ys = [0.34, 0.44, 0.54, 0.64, 0.74, 0.82, 0.89, 0.95, 0.99]
    for y0, y1 in zip(ys, ys[1:]):
        arches(y0, y1, GREEN_D if y0 < 0.4 else GREEN, HW, -HL + 0.14, DOOR[0] - 0.04)
        w.box(b, DOOR[1] + 0.04, -HW + 0.03, HL - 0.14, HW, y0, y1, GREEN_D if y0 < 0.4 else GREEN, PAINT, jitter=0.0)
        w.box(b, DOOR[0] - 0.04, -HW + 0.42, DOOR[1] + 0.04, HW, y0, y1, GREEN_D if y0 < 0.4 else GREEN, PAINT, jitter=0.0)
    for s0, s1 in ((-HL, -HL + 0.14), (HL - 0.14, HL)):                                           # the ends, their corners rounded
        out = s0 if s0 < 0 else s1
        for k in range(4):
            t0, t1 = k / 4, (k + 1) / 4
            ins = 0.16 * (1 - np.sin(np.arccos(1 - (t0 + t1) / 2)))
            u0, u1 = sorted((out + (0.14 * t0 if out < 0 else -0.14 * t0), out + (0.14 * t1 if out < 0 else -0.14 * t1)))
            w.box(b, u0, -HW + ins, u1, HW - ins, 0.36, WAIST - 0.06, GREEN, PAINT, jitter=0.0)
            w.box(b, u0, -HW + ins, u1, HW - ins, WAIST - 0.06, WAIST + 0.02, CREAM, PAINT, jitter=0.0)
    w.box(b, -HL + 0.14, -HW, DOOR[0] - 0.04, HW, 0.99, WAIST - 0.06, GREEN, PAINT, jitter=0.01)
    w.box(b, DOOR[1] + 0.04, -HW, HL - 0.14, HW, 0.99, WAIST - 0.06, GREEN, PAINT, jitter=0.01)
    w.box(b, DOOR[0] - 0.04, -HW + 0.42, DOOR[1] + 0.04, HW, 0.99, WAIST - 0.06, GREEN, PAINT, jitter=0.01)
    for x0, x1, z0 in ((-HL + 0.14, DOOR[0] - 0.04, -HW - 0.012), (DOOR[1] + 0.04, HL - 0.14, -HW - 0.012), (DOOR[0] - 0.04, DOOR[1] + 0.04, -HW + 0.42)):
        w.box(b, x0, z0, x1, HW + 0.012, WAIST - 0.06, WAIST + 0.02, CREAM, PAINT, jitter=0.0)      # the cream band at the waist
    for z in (-1, 1):                                                                             # a chrome strip under it, the arches' black lips, flaps and fillers
        for x0, x1 in (((-HL + 0.16, DOOR[0] - 0.05), (DOOR[1] + 0.05, HL - 0.16)) if z < 0 else ((-HL + 0.16, HL - 0.16),)):
            side(b, x0, x1, z, WAIST - 0.105, WAIST - 0.075, CHROME, METAL, d=0.016)
        for c in (RA, FA):
            for k in range(12):
                t0, t1 = np.pi * k / 12, np.pi * (k + 1) / 12
                w.beam(b, (c + np.cos(t0) * 0.575, 0.43 + np.sin(t0) * 0.575, z * (HW + 0.004)), (c + np.cos(t1) * 0.575, 0.43 + np.sin(t1) * 0.575, z * (HW + 0.004)), 0.03, BLACK, PAINT)
            w.zcyl(b, c, 0.43, *sorted((z * 0.76, z * 0.78)), 0.55, BLACK, PAINT, segs=22)
        for x0 in (-1.1, -0.35):
            side(b, x0, x0 + 0.62, z, 0.5, 0.86, GREEN_D, d=0.006)
            side(b, x0 + 0.27, x0 + 0.35, z, 0.55, 0.58, CHROME, METAL, d=0.02)
        side(b, 0.5, 0.68, z, 0.8, 0.98, GREEN_D, d=0.008)

    # ============================================================================ the windows: pillars, the band over them, the roof
    pill = [-3.31, -2.42, -1.53, -0.64, 0.25, 1.14, 2.03]
    for z in (-1, 1):
        zz = sorted((z * (HW - 0.05), z * HW))
        for x in pill + ([2.29] if z < 0 else [2.62]):
            w.box(b, x - 0.04, zz[0], x + 0.04, zz[1], WAIST, HEAD, CREAM, PAINT, jitter=0.0)
        w.box(b, DOOR[1] + 0.01, zz[0], DOOR[1] + 0.07, zz[1], 0.4 if z < 0 else WAIST, HEAD, CREAM if z > 0 else GREEN, PAINT, jitter=0.0)
        spans = list(zip(pill, pill[1:])) + ([] if z < 0 else [(2.03, 2.62), (2.62, 3.2)])
        for a, c in spans:
            g = sorted((z * (HW - 0.034), z * (HW - 0.022)))
            w.box(gl, a + 0.035, g[0], c - 0.035, g[1], WAIST + 0.015, HEAD, GLASS, PAINT, jitter=0.0)
            w.box(b, a + 0.04, zz[0], c - 0.04, zz[1], HEAD - 0.24, HEAD - 0.215, CHROME, METAL, jitter=0.0)   # the sliding lights
    for out in (-1, 1):                                                                           # corner posts, the windscreen and the back window
        x = out * HL
        for z in (-1, 1):
            w.box(b, x - out * 0.17, z * (HW - 0.09), x - out * 0.08, z * (HW - 0.02), WAIST, HEAD, CREAM, PAINT, jitter=0.0)
        w.box(b, x - out * 0.1, -0.03, x - out * 0.04, 0.03, WAIST, HEAD, CREAM if out < 0 else CHROME, PAINT if out < 0 else METAL, jitter=0.0)
        for z0, z1 in ((-HW + 0.1, -0.03), (0.03, HW - 0.1)):
            w.box(gl, x - out * 0.075, z0, x - out * 0.063, z1, WAIST + 0.015, HEAD, GLASS, PAINT, jitter=0.0)
        w.box(b, x - out * 0.12, -HW + 0.08, x - out * 0.02, HW - 0.08, WAIST, WAIST + 0.03, BLACK, PAINT, jitter=0.0)
    for (a0, a1, hw, y0, y1, col) in ((-HL + 0.02, HL - 0.02, HW, HEAD, HEAD + 0.1, GREEN), (-HL + 0.05, HL - 0.05, HW - 0.02, HEAD + 0.1, HEAD + 0.2, CREAM), (-HL + 0.1, HL - 0.1, HW - 0.09, HEAD + 0.2, HEAD + 0.29, CREAM), (-HL + 0.2, HL - 0.2, HW - 0.22, HEAD + 0.29, HEAD + 0.36, CREAM), (-HL + 0.38, HL - 0.38, HW - 0.45, HEAD + 0.36, HEAD + 0.405, CREAM)):
        rounded(b, a0, a1, hw, y0, y1, col, r=0.16)
    for x in np.arange(-2.9, 3.0, 0.89):                                                           # the roof's ribs, two ventilators, a hatch
        w.box(b, x - 0.02, -HW + 0.46, x + 0.02, HW - 0.46, HEAD + 0.4, HEAD + 0.418, "#d8ccae", PAINT, jitter=0.0)
    for x in (-1.6, 1.3):
        w.cyl(b, x, 0.0, HEAD + 0.4, 0.17, 0.07, STEEL, METAL, segs=18)
        w.cyl(b, x, 0.0, HEAD + 0.47, 0.22, 0.05, "#d8ccae", PAINT, segs=18, radius2=0.12)
    w.box(b, -0.45, -0.32, 0.25, 0.32, HEAD + 0.405, HEAD + 0.44, "#d8ccae", PAINT, bevel=0.012, jitter=0.0)
    for z in (-1, 1):
        w.box(b, -HL + 0.2, z * (HW - 0.01), HL - 0.2, z * (HW + 0.02), HEAD + 0.09, HEAD + 0.115, CREAM, PAINT, jitter=0.0)   # the gutter

    # ============================================================================ the front
    x = HL
    w.box(b, x - 0.05, -0.62, x + 0.045, 0.62, HEAD + 0.015, HEAD + 0.265, GREEN_D, PAINT, bevel=0.02)         # the box of the destination blind
    w.box(b, x + 0.045, -0.54, x + 0.05, 0.54, HEAD + 0.05, HEAD + 0.23, BLACK, PAINT, jitter=0.0)
    w.box(b, x - 0.02, -0.56, x + 0.012, 0.56, 0.72, 1.06, CHROME, METAL, bevel=0.015)                         # the grille
    for k in range(6):
        w.box(b, x + 0.012, -0.52, x + 0.018, 0.52, 0.745 + k * 0.052, 0.775 + k * 0.052, BLACK, PAINT, jitter=0.0)
    w.box(b, x - 0.02, -0.17, x + 0.02, 0.17, 1.1, 1.15, CHROME, METAL, bevel=0.01)                            # the maker's bar, wings of chrome beside it
    head, brake, rev = HDPart("lamp_head", seed=7404), HDPart("lamp_brake", seed=7405), HDPart("lamp_rev", seed=7406)
    for z in (-1, 1):
        w.xcyl(b, x - 0.05, x + 0.025, 0.86, z * 0.77, 0.135, CHROME, METAL, segs=22)
        w.xcyl(head, x + 0.025, x + 0.035, 0.86, z * 0.77, 0.112, "lamp", LAMP, segs=20)
        w.box(b, x - 0.04, z * 0.86 - 0.05, x + 0.02, z * 0.86 + 0.05, 1.05, 1.13, AMBER, PAINT, bevel=0.012)
        w.box(b, x - 0.012, z * 0.45 - 0.004, x + 0.02, z * 0.45 + 0.004, 0.42, 0.56, STEEL, METAL)
        w.beam(b, (x - 0.02, WAIST + 0.03, z * 0.42), (x - 0.045, WAIST + 0.46, z * 0.62), 0.016, BLACK, METAL)   # wipers, resting
        w.tube(b, [(x - 0.1, HEAD - 0.02, z * (HW - 0.03)), (x + 0.12, HEAD - 0.06, z * (HW + 0.1)), (x + 0.14, HEAD - 0.12, z * (HW + 0.12))], 0.012, BLACK, METAL, segs=6)
        w.box(b, x + 0.125, z * (HW + 0.12) - 0.07, x + 0.15, z * (HW + 0.12) + 0.07, HEAD - 0.42, HEAD - 0.12, BLACK, PAINT, bevel=0.01)
        w.box(b, x + 0.12, z * (HW + 0.12) - 0.055, x + 0.126, z * (HW + 0.12) + 0.055, HEAD - 0.4, HEAD - 0.14, STEEL, METAL, jitter=0.0)
    for y0, y1, d, col, mat in ((0.36, 0.52, 0.07, CHROME, METAL), (0.41, 0.47, 0.085, BLACK, PAINT)):
        w.box(b, x - 0.06, -HW + 0.07, x + d, HW - 0.07, y0, y1, col, mat, bevel=0.025)
        w.box(b, -x - d, -HW + 0.07, -x + 0.06, HW - 0.07, y0, y1, col, mat, bevel=0.025)
    w.box(b, x + 0.02, -0.28, x + 0.032, 0.28, 0.565, 0.675, "#e9e6da", PAINT, jitter=0.0)                       # the number plate's ground (its letters are the game's)

    # ============================================================================ the back: the engine's door, lamps, a step
    x = -HL
    w.box(b, x - 0.012, -0.62, x + 0.02, 0.62, 0.62, 1.12, GREEN_D, PAINT, bevel=0.012)
    for k in range(5):
        w.box(b, x - 0.02, -0.5, x - 0.012, 0.5, 0.68 + k * 0.055, 0.7 + k * 0.055, BLACK, PAINT, jitter=0.0)
    for z in (-0.62, 0.62):
        w.box(b, x - 0.016, z - 0.02, x, z + 0.02, 0.7, 1.05, CHROME, METAL, jitter=0.0)
    for z in (-1, 1):
        w.box(b, x - 0.02, z * 0.86 - 0.07, x + 0.02, z * 0.86 + 0.07, 0.66, 1.12, CHROME, METAL, bevel=0.012)
        w.box(brake, x - 0.032, z * 0.86 - 0.05, x - 0.02, z * 0.86 + 0.05, 0.86, 1.0, "lamp", LAMP, jitter=0.0)
        w.box(b, x - 0.03, z * 0.86 - 0.05, x - 0.02, z * 0.86 + 0.05, 1.02, 1.09, AMBER, PAINT, jitter=0.0)
        w.box(rev, x - 0.03, z * 0.86 - 0.045, x - 0.02, z * 0.86 + 0.045, 0.7, 0.8, "lamp", LAMP, jitter=0.0)
    w.box(b, x - 0.03, -0.24, x - 0.012, 0.24, 1.14, 1.24, "#e9d24a", PAINT, jitter=0.0)

    # ============================================================================ the doorway: two steps, the leaves
    a, c = DOOR
    w.box(b, a - 0.04, -HW + 0.02, c + 0.04, -HW + 0.44, 0.34, 0.42, BLACK, METAL)
    w.box(b, a, -HW + 0.2, c, -HW + 0.44, 0.42, 0.66, FLOOR, PAINT, jitter=0.0)
    w.box(b, a, -HW + 0.4, c, -HW + 0.44, 0.66, 0.92, FLOOR, PAINT, jitter=0.0)
    for x in (a - 0.02, c + 0.02):
        w.box(b, x - 0.02, -HW, x + 0.02, -HW + 0.42, 0.4, HEAD, BLACK, PAINT, jitter=0.0)
    w.box(b, a, -HW + 0.02, c, -HW + 0.05, 0.42, 0.44, CHROME, METAL, jitter=0.0)
    w.tube(b, [(c - 0.06, 0.75, -HW + 0.4), (c - 0.06, 1.9, -HW + 0.42)], 0.016, CHROME, METAL, segs=8)
    leaves = {}
    mid = (a + c) / 2
    for nm, h0, h1, hinge in (("bu_doorA", a + 0.005, mid - 0.005, a + 0.005), ("bu_doorB", mid + 0.005, c - 0.005, c - 0.005)):
        q = HDPart(nm, seed=7410 + int(nm[-1] == "B"))
        w.box(q, h0, -HW + 0.005, h1, -HW + 0.035, 0.42, 1.02, GREEN, PAINT, jitter=0.0)
        for u0, u1, y0, y1 in ((h0, h0 + 0.05, 1.02, HEAD - 0.01), (h1 - 0.05, h1, 1.02, HEAD - 0.01), (h0 + 0.05, h1 - 0.05, HEAD - 0.07, HEAD - 0.01)):
            w.box(q, u0, -HW + 0.005, u1, -HW + 0.035, y0, y1, GREEN, PAINT, jitter=0.0)
        w.box(q, h0 + 0.05, -HW + 0.016, h1 - 0.05, -HW + 0.024, 1.02, HEAD - 0.07, GLASS, PAINT, jitter=0.0)
        w.box(q, h0 + 0.09, -HW - 0.012, h1 - 0.09, -HW + 0.004, 0.96, 0.985, CHROME, METAL, jitter=0.0)
        leaves[nm] = (q, (hinge, 0.42, -HW + 0.02))

    # ============================================================================ inside, as far as the windows show it
    w.box(inn, -HL + 0.16, -HW + 0.05, a - 0.05, HW - 0.05, 0.94, 0.98, FLOOR, PAINT, jitter=0.0)
    w.box(inn, a - 0.05, -HW + 0.44, HL - 0.16, HW - 0.05, 0.94, 0.98, FLOOR, PAINT, jitter=0.0)
    rows = [-2.72, -2.0, -1.28, -0.56, 0.16, 0.88]
    for x in rows:
        for z in (-0.62, 0.62):
            w.box(inn, x - 0.24, z - 0.4, x + 0.16, z + 0.4, 0.98, 1.12, SEAT, PAINT, bevel=0.03)
            w.box(inn, x - 0.3, z - 0.4, x - 0.22, z + 0.4, 1.0, 1.52, SEAT, PAINT, bevel=0.03)
            w.tube(inn, [(x - 0.26, 1.5, z - 0.38), (x - 0.26, 1.56, z - 0.34), (x - 0.26, 1.56, z + 0.34), (x - 0.26, 1.5, z + 0.38)], 0.014, CHROME, METAL, segs=6)
    for x in (1.42, -0.92):
        w.cyl(inn, x, -0.22, 0.98, 0.016, HEAD - 0.98, CHROME, METAL, segs=8)
    w.box(inn, 1.62, 0.1, 1.68, HW - 0.06, 0.98, 1.72, GREEN_D, PAINT)                                          # the screen behind the driver
    w.box(inn, 2.08, 0.4, 2.44, 0.86, 0.98, 1.14, BLACK, PAINT, bevel=0.04)                                     # the driver's seat, the dash and the wheel
    w.box(inn, 2.02, 0.4, 2.1, 0.86, 1.1, 1.58, BLACK, PAINT, bevel=0.03)
    w.box(inn, 2.98, 0.06, HL - 0.15, HW - 0.08, 0.98, 1.3, BLACK, PAINT, bevel=0.03)
    w.beam(inn, (3.02, 1.15, 0.63), (2.82, 1.38, 0.63), 0.03, BLACK, METAL)
    for k in range(18):
        t0, t1 = 2 * np.pi * k / 18, 2 * np.pi * (k + 1) / 18
        pt = lambda t: (2.81 + np.sin(t) * 0.09, 1.39 + np.sin(t) * 0.16, 0.63 + np.cos(t) * 0.21)                # noqa: E731
        w.beam(inn, pt(t0), pt(t1), 0.022, BLACK, PAINT)
    w.box(inn, 2.5, -0.06, 2.72, 0.14, 0.98, 1.36, "#5b6e5e", METAL, bevel=0.02)                                 # the ticket machine that nobody pays at

    for q in (b, inn, gl, head, brake, rev):
        q.to_object(mats, parent=r)
    for nm, (q, piv) in leaves.items():
        q.to_object(mats, pivot=w.B(*piv), parent=r)
    for nm, x, z, twin in (("wheel_fl", FA, -HW + 0.03, False), ("wheel_fr", FA, HW - 0.03, False), ("wheel_rl", RA, -HW + 0.03, True), ("wheel_rr", RA, HW - 0.03, True)):
        q, piv = wheel(nm, x, z, twin)
        q.to_object(mats, pivot=w.B(*piv), parent=r)
    n = 0
    for i, x in enumerate(rows):
        q = HDPart(f"pax_{i}", seed=7430 + i)
        for z in (-0.82, -0.42, 0.42, 0.82):
            if (i + n) % 7 != 6:
                bust(q, x + 0.0, z, n * 5 + i)
            n += 1
        q.to_object(mats, parent=r)
    for nme, at in (("blind_f", (HL + 0.056, HEAD + 0.14, 0.0)), ("name_n", (-0.6, HEAD + 0.15, -HW)), ("name_s", (-0.6, HEAD + 0.15, HW)), ("crest_n", (-0.05, 1.12, -HW - 0.016)), ("crest_s", (-0.05, 1.12, HW + 0.016)), ("name_r", (-HL - 0.02, HEAD + 0.13, 0.0)), ("plate_f", (HL + 0.036, 0.62, 0.0)), ("plate_r", (-HL - 0.034, 1.19, 0.0)), ("driver", (2.3, 0.98, 0.63))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "vehicle", "budget_kib": 370,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.5, "normal_radius": 0.02, "grain": 0.2,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("bus_hd", mats, meta, [("", ()), ("_open", ("bu_glass", "bu_doorA", "bu_doorB"))], GREEN)
    return r, meta
