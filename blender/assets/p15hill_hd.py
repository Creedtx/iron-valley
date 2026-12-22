"""The proving ground on Ironhill, HD (Level 15, build 0.66; plans/level15_ironhill.png, approved 22 Dec 2026).

What stands on the hill: the grandstand the town may be given, the test clerk's hut, the end-loading ramp, the flat wagons the
tanks leave on, the level crossing's gates with their hut lamp, and the ditch's timber edges. Rectangles are
plans/act4_layout.json, "ironhill". The game places it at world (-27, -37); the wagon and the gate are clones round their own
origins, further south in the file.

Nodes: gs_stand, hu_base, hu_roof (fades), rp_ramp, dt_edges, cl_cones; fw_wagon (one flat wagon, 8.2 long, along x, on the
rails' top at y 0.18), fw_chain (four chains and their screws, for a tank on it); xg_gate (an empty: one gate, 5.6 long along
+x from its post, turns about y), xg_post. Anchors: gs_rowA..gs_rowD (each row's west end, at the seat), hu_sign, fw_deck, fw_hookW, fw_hookE.
"""
import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(-27.0, -37.0)
STEEL, DARK, BLACK, GREEN, GREEN_D, YEL, RED, WHITE, CREAM, WOOD, WOOD_D, CONC, GREY = "#9aa0a4", "#2b2e30", "#1d1f22", "#4f6e5a", "#33503f", "#e3a61e", "#b3261e", "#e6e6e0", "#ddd5c0", "#a8794a", "#7a5a3a", "#8d8a82", "#87908f"


def build(mats):
    mats = flag_materials(mats)
    r = root("p15hill_hd")
    # ============================================================================ the grandstand: four rows facing north, a boarded back, a striped canopy
    p = HDPart("gs_stand", seed=7701)
    x0, z0, x1, z1 = -37.0, -39.6, -17.0, -34.6
    rows = [(-39.1, 0.42), (-38.0, 0.82), (-36.9, 1.22), (-35.8, 1.62)]
    for i, (z, y) in enumerate(rows):
        for k in range(10):                                                                               # boards: a floor and a seat to each row, in lengths
            a, b = x0 + 0.1 + k * 1.98, x0 + 0.1 + (k + 1) * 1.98 - 0.012
            w.box(p, a, z - 0.42, b, z + 0.68, y - 0.43, y - 0.38, WOOD, PAINT, jitter=0.05)
            w.box(p, a, z + 0.0, b, z + 0.36, y, y + 0.05, WOOD, PAINT, jitter=0.05)
        for x in np.linspace(x0 + 0.3, x1 - 0.3, 11):
            w.box(p, x - 0.03, z + 0.06, x + 0.03, z + 0.3, y - 0.38, y, GREEN_D, METAL, jitter=0.0)
    for x in np.linspace(x0 + 0.1, x1 - 0.1, 9):                                                              # the frame below, its slopes and braces
        w.beam(p, (x, 0.02, -39.4), (x, 1.12, -35.2), 0.09, GREEN_D, PAINT)
        w.box(p, x - 0.05, -35.0, x + 0.05, -34.9, 0.0, 4.1, GREEN_D, PAINT)
        w.box(p, x - 0.04, -37.4, x + 0.04, -37.32, 0.0, 0.62, GREEN_D, PAINT)
        w.beam(p, (x, 4.05, -34.95), (x, 4.55, -39.0), 0.08, GREEN_D, PAINT)
        w.beam(p, (x, 3.0, -34.95), (x, 4.36, -37.2), 0.05, GREEN_D, PAINT)
    for k in range(20):                                                                                      # the back, boarded; the canopy in stripes
        a, b = x0 + 0.05 + k * 0.995, x0 + 0.05 + (k + 1) * 0.995 - 0.01
        w.box(p, a, -34.9, b, -34.85, 0.1, 2.9, GREEN if k % 2 else "#48664f", PAINT, jitter=0.03)
        bx, by = w.W((a + b) / 2, -36.97)
        p.box((bx, by, 4.4), (b - a + 0.01, 4.35, 0.04), "#c8433a" if k % 2 else "#efe9da", PAINT, rot=(-7.0, 0, 0), jitter=0.02)
    for s, x in ((-1, x0), (1, x1)):                                                                             # its ends: rails, and the steps up from the west and the east
        w.box(p, x - 0.03, -39.5, x + 0.03, -35.0, 2.3, 2.36, YEL, PAINT, jitter=0.0)
        for z, h in ((-39.4, 1.4), (-38.3, 1.8), (-37.2, 2.2), (-36.1, 2.36)):
            w.box(p, x - 0.03, z - 0.03, x + 0.03, z + 0.03, 0.0, h, YEL, PAINT, jitter=0.0)
    w.box(p, x0, -39.62, x1, -39.56, 0.86, 0.92, YEL, PAINT, jitter=0.0)
    for x in np.linspace(x0, x1, 11):
        w.box(p, x - 0.025, -39.615, x + 0.025, -39.565, 0.0, 0.9, YEL, PAINT, jitter=0.0)
    for k in range(5):                                                                                         # bunting's poles, a board for the works' name
        w.cyl(p, x0 + 0.4 + k * 4.8, -39.1, 4.55, 0.02, 0.75, WHITE, PAINT, segs=6)
    w.box(p, -30.5, -39.16, -23.5, -39.1, 4.52, 5.02, GREEN_D, PAINT, bevel=0.015)
    p.to_object(mats, parent=r)
    # ============================================================================ the test clerk's hut
    p = HDPart("hu_base", seed=7710)
    x0, z0, x1, z1 = -14.4, -36.4, -10.4, -32.6
    w.box(p, x0, z0, x1, z1, 0.0, 0.14, CONC, PAINT)
    for a, b, c, d, holes in ((x0, z0, x1, z0 + 0.1, "N"), (x0, z1 - 0.1, x1, z1, "S"), (x0, z0, x0 + 0.1, z1, "W"), (x1 - 0.1, z0, x1, z1, "E")):
        if holes == "N":                                                                                       # a long window and a counter to the course, the door beside it
            w.box(p, a, b, -13.9, d, 0.14, 2.5, WOOD, PAINT, jitter=0.03)
            w.box(p, -13.9, b, -11.9, d, 0.14, 1.05, WOOD, PAINT, jitter=0.03)
            w.box(p, -13.9, b, -11.9, d, 2.1, 2.5, WOOD, PAINT, jitter=0.03)
            w.box(p, -11.9, b, -11.6, d, 0.14, 2.5, WOOD, PAINT, jitter=0.03)
            w.box(p, -11.6, b, -10.7, d, 2.15, 2.5, WOOD, PAINT, jitter=0.03)
            w.box(p, -10.7, b, c, d, 0.14, 2.5, WOOD, PAINT, jitter=0.03)
            w.box(p, -13.86, b + 0.03, -11.94, b + 0.05, 1.05, 2.1, "#8fa9b2", PAINT, jitter=0.0)
            w.box(p, -14.0, b - 0.32, -11.8, b, 1.0, 1.05, WOOD_D, PAINT)
            w.box(p, -11.58, b - 0.02, -10.72, b + 0.04, 0.14, 2.13, GREEN, PAINT)
        else:
            for k in range(8):
                w.box(p, a - 0.012, b - 0.012, c + 0.012, d + 0.012, 0.14 + k * 0.295, 0.14 + k * 0.295 + 0.28, WOOD if k % 2 else "#9f7142", PAINT, jitter=0.03)
    w.box(p, x0 + 0.4, z1, x0 + 1.6, z1 + 0.02, 1.2, 2.0, "#8fa9b2", PAINT, jitter=0.0)
    w.box(p, -12.9, z0 - 0.06, -12.0, z0 - 0.02, 2.16, 2.44, "#f1efe6", PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    p = HDPart("hu_roof", seed=7711)
    bx, by = w.W(-12.4, -34.5)
    p.box((bx, by, 2.66), (4.5, 4.4, 0.1), "#5a5a56", PAINT, rot=(3.0, 0, 0))
    w.cyl(p, -10.9, -33.2, 2.6, 0.07, 0.7, DARK, METAL, segs=12)
    for x in (-14.2, -12.4):                                                                                    # the starter's flags on the roof: red, green
        w.cyl(p, x, -36.4, 2.6, 0.018, 1.5, WHITE, PAINT, segs=6)
    p.to_object(mats, parent=r)
    # ============================================================================ the end-loading ramp: sleepers and earth, up to a wagon's deck
    p = HDPart("rp_ramp", seed=7720)
    x0, z0, x1, z1 = -44.0, -29.6, -38.0, -26.8
    top = 1.02
    p.prism([(x0 + 0.0, 0.0), (x1, 0.0), (x1, top), (x1 - 1.2, top)], z1 - z0 - 0.3, "#8a8474", PAINT, plane="XZ", offset=(-28.2 + 37.0) * -1.0, center=(27.0, 0, 0))
    n = 24
    for k in range(n):                                                                                          # sleepers laid across the slope
        a = x0 + 0.1 + k * (x1 - x0 - 0.1) / n
        y = min(top, max(0.02, (a + 0.12 - x0) / (x1 - 1.2 - x0) * top))
        bx, by = w.W(a + 0.12, -28.2)
        ang = np.degrees(np.arctan2(top, x1 - 1.2 - x0)) if a < x1 - 1.3 else 0.0
        p.box((bx, by, y + 0.03), (0.235, 2.7, 0.07), WOOD_D if k % 2 else "#6c4f33", PAINT, rot=(0, -ang, 0), jitter=0.06)
    for s in (z0, z1):                                                                                           # side walls of old rail and board
        for k in range(7):
            x = x0 + 0.5 + k * 0.88
            hh = min(top, max(0.08, (x - x0) / (x1 - 1.2 - x0) * top)) + 0.16
            w.box(p, x - 0.05, s - 0.06, x + 0.05, s + 0.06, 0.0, hh, DARK, METAL, jitter=0.02)
        p.prism([(x0, 0.0), (x1, 0.0), (x1, top + 0.1), (x1 - 1.2, top + 0.1), (x0, 0.08)], 0.07, WOOD_D, PAINT, plane="XZ", offset=-(s + 37.0), center=(27.0, 0, 0))
    w.box(p, x1 - 0.04, z0, x1 + 0.08, z1, 0.1, 0.9, WOOD_D, PAINT, jitter=0.03)
    w.box(p, x1 - 0.3, -29.3, x1 + 0.5, -27.1, top + 0.035, top + 0.075, STEEL, METAL)                                # the bridge plate to the first wagon
    p.to_object(mats, parent=r)
    # ============================================================================ the ditch's edges, cones by the course
    p = HDPart("dt_edges", seed=7730)
    for x in (-3.0, 1.4):
        for k in range(3):
            w.box(p, x - 0.14, -75.2 + k * 2.13, x + 0.14, -75.2 + k * 2.13 + 2.1, -0.16, 0.05, WOOD_D, PAINT, jitter=0.05, bevel=0.02)
        for z in (-75.3, -68.7):
            w.box(p, x - 0.07, z - 0.07, x + 0.07, z + 0.07, 0.0, 1.25, WHITE, PAINT, jitter=0.0)
            w.box(p, x - 0.075, z - 0.075, x + 0.075, z + 0.075, 0.8, 1.05, RED, PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    # ============================================================================ one flat wagon, 8.2 long, its chains (its own origin)
    ox, oz = -27.0, -20.0
    p = HDPart("fw_wagon", seed=7740)

    def bx2(a0, za, a1, zb, y0, y1, c, m=PAINT, **kw):
        w.box(p, ox + a0, oz + za, ox + a1, oz + zb, y0, y1, c, m, **kw)
    bx2(-4.0, -1.18, 4.0, -1.02, 0.74, 0.96, "#4a4c4d", METAL)
    bx2(-4.0, 1.02, 4.0, 1.18, 0.74, 0.96, "#4a4c4d", METAL)
    bx2(-4.0, -0.35, 4.0, 0.35, 0.7, 0.94, DARK, METAL)
    for s in (-1, 1):
        bx2(s * 4.0 - 0.08, -1.18, s * 4.0 + 0.08, 1.18, 0.66, 0.98, "#4a4c4d", METAL)
        for z in (-0.75, 0.75):                                                                                    # buffers
            w.xcyl(p, ox + s * 4.02, ox + s * 4.26, 0.84, oz + z, 0.07, STEEL, METAL, segs=12)
            w.xcyl(p, ox + s * 4.24, ox + s * 4.3, 0.84, oz + z, 0.17, DARK, METAL, segs=18)
        w.box(p, ox + s * 4.08 - 0.04, oz - 0.05, ox + s * 4.08 + 0.12, oz + 0.05, 0.66, 0.78, DARK, METAL)
        for a in (-0.62, 0.62):                                                                                      # a bogie each end
            x = s * 2.75 + a
            w.zcyl(p, ox + x, 0.5, oz - 0.86, oz + 0.86, 0.05, DARK, METAL, segs=10)
            for z in (-0.72, 0.72):
                w.zcyl(p, ox + x, 0.5, oz + z - 0.05, oz + z + 0.05, 0.32, "#6b6f70", METAL, segs=24)
                w.zcyl(p, ox + x, 0.5, oz + z + (0.06 if z < 0 else -0.09), oz + z + (0.09 if z < 0 else -0.06), 0.36, STEEL, METAL, segs=24)
                w.box(p, ox + x - 0.1, oz + z * 1.26 - 0.06, ox + x + 0.1, oz + z * 1.26 + 0.06, 0.4, 0.62, DARK, METAL, bevel=0.015)
        for z in (-0.9, 0.9):
            bx2(s * 2.75 - 1.0, z - 0.05, s * 2.75 + 1.0, z + 0.05, 0.5, 0.66, "#3c3f41", METAL, bevel=0.015)
        bx2(s * 2.75 - 0.18, -0.9, s * 2.75 + 0.18, 0.9, 0.56, 0.72, "#3c3f41", METAL)
    for k in range(26):                                                                                              # planks
        bx2(-4.02 + k * 0.309, -1.2, -4.02 + (k + 1) * 0.309 - 0.012, 1.2, 0.96, 1.04, WOOD_D if k % 3 else "#8a6a48", PAINT, jitter=0.06)
    for s in (-1, 1):
        for k in range(5):
            x = -3.4 + k * 1.7
            bx2(x - 0.06, s * 1.2 - 0.03, x + 0.06, s * 1.2 + 0.03, 0.8, 1.02, YEL if k % 2 else GREY, METAL)
        bx2(-0.6, s * 1.18, 0.6, s * 1.2, 0.76, 0.93, "#efe9da", PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    p = HDPart("fw_chain", seed=7741)
    for sx in (-1, 1):
        for sz in (-1, 1):
            a, b = (ox + sx * 2.62, 1.72, oz + sz * 0.5), (ox + sx * 3.5, 1.06, oz + sz * 1.08)
            nn = 13
            for k in range(nn):
                u0, u1 = k / nn, (k + 1.25) / nn
                w.beam(p, tuple(a[i] + (b[i] - a[i]) * u0 for i in range(3)), tuple(a[i] + (b[i] - a[i]) * min(1, u1) for i in range(3)), 0.035 if k % 2 else 0.05, STEEL, METAL)
            w.box(p, ox + sx * 3.5 - 0.07, oz + sz * 1.08 - 0.07, ox + sx * 3.5 + 0.07, oz + sz * 1.08 + 0.07, 1.04, 1.12, DARK, METAL)
        for sz in (-1, 1):
            w.box(p, ox + sx * 2.95 - 0.16, oz + sz * 1.16 - 0.22, ox + sx * 2.95 + 0.16, oz + sz * 1.16 + 0.02, 1.04, 1.2, WOOD, PAINT, bevel=0.03)   # wedges at the tracks
    p.to_object(mats, parent=r)
    # ============================================================================ one crossing gate, 5.6 long, and its post (its own origin)
    gx, gz = -36.0, -17.0
    e = anchor("xg_gate", w.B(gx, 0, gz), r)
    p = HDPart("xg_gate_m", seed=7750)
    for y in (0.5, 0.85, 1.2):
        w.box(p, gx + 0.1, gz - 0.03, gx + 5.6, gz + 0.03, y - 0.04, y + 0.04, WHITE, PAINT, jitter=0.0)
    for k in range(8):
        w.box(p, gx + 0.16 + k * 0.77, gz - 0.026, gx + 0.22 + k * 0.77, gz + 0.026, 0.46, 1.24, WHITE, PAINT, jitter=0.0)
    w.cyl(p, gx, gz, 0.4, 0.05, 0.95, STEEL, METAL, segs=12)
    w.beam(p, (gx, 2.1, gz), (gx + 4.6, 1.24, gz), 0.03, STEEL, METAL)
    w.zcyl(p, gx + 2.8, 0.85, gz - 0.045, gz + 0.045, 0.42, RED, PAINT, segs=32)
    w.box(p, gx + 5.5, gz - 0.04, gx + 5.6, gz + 0.04, 0.08, 1.24, WHITE, PAINT, jitter=0.0)
    w.under(p, mats, e, (gx, 0, gz))
    p = HDPart("xg_post", seed=7751)
    w.box(p, gx - 0.13, gz - 0.13, gx + 0.13, gz + 0.13, 0.0, 2.25, WHITE, PAINT, bevel=0.02)
    w.cyl(p, gx, gz, 2.25, 0.15, 0.12, WHITE, PAINT, segs=4, radius2=0.02)
    p.to_object(mats, parent=r)
    g = HDPart("xg_lamp", seed=7752)
    w.cyl(g, gx + 0.0, gz + 0.2, 1.85, 0.07, 0.17, "lamp", LAMP, segs=12)
    g.to_object(mats, parent=r)
    for i, (z, y) in enumerate(rows):
        anchor(f"gs_row{'ABCD'[i]}", w.B(-36.6, y + 0.05, z + 0.18), r)
    for nme, at in (("hu_sign", (-12.4, 2.3, -36.5)), ("gs_sign", (-27.0, 4.77, -39.18)), ("fw_deck", (ox, 1.04, oz)), ("fw_hookW", (ox - 4.3, 0.8, oz)), ("fw_hookE", (ox + 4.3, 0.8, oz))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.6, "normal_radius": 0.02, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("p15hill_hd", mats, meta, [("", ())], GREEN)
    return r, meta
