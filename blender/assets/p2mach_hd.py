"""Plant 2's machines, HD (Level 13, build 0.64; plans/level13_plan.png, approved 22 Dec 2026).

The engine line (a roller track with three stations under a gantry), the Ashford Six on its cradle, the test stand behind the
blast wall, the heavy press that makes chassis frames from four beams, the build bay's stands and tool trolleys, the racks and
benches of the vehicle hall. The game places every plant 2 model at world (-44, 90).

Nodes: ln_base, ln_hoist (an empty: the chain hoist, runs along x), ln_lamp; ts_base, ts_fan (an empty: the brake's fan, turns
about x), ts_dials; pr_base, pr_ram (an empty: up and down), pr_lampG, pr_lampR; bb_kit (the hall's stands, trolleys, benches);
rk_beam (trestles for beams at the press and frames), rk_hall (the hall's racks). Clones: en_block, en_top (the engine, bottom
half and top half, round their own empties: x along the crank, y 0 at the cradle's foot), fr_full (a chassis frame, x along it).
Anchors: ln_a, ln_b, ln_c (the engine's three places on the line), ts_eng, pr_work, pr_spark.
"""
import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(-44.0, 90.0)
STEEL, DARK, BLACK, GREEN, GREEN_D, YEL, RED, WHITE, BLUE, CREAM, WOOD, WOOD_D, GREY = "#9aa0a4", "#2b2e30", "#1d1f22", "#4f6e5a", "#33503f", "#e3a61e", "#b3261e", "#e6e6e0", "#34586f", "#ddd5c0", "#a8794a", "#6d4c30", "#7b8080"
TEAL, TEAL_D = "#3f6f73", "#2f5558"                                # Ashford green-blue: the works' engine colour


def engine(r, mats, ox, oz):
    """the Ashford Six, 1.5 m long, its cradle's foot at y 0; modelled at (ox, oz)"""
    e = anchor("en_block", w.B(ox, 0, oz), r)
    p = HDPart("en_block_m", seed=6901)
    for s in (-0.52, 0.52):                                                                            # the cradle: two skids and saddles
        w.box(p, ox + s - 0.05, oz - 0.36, ox + s + 0.05, oz + 0.36, 0.0, 0.09, YEL, PAINT)
        for q in (-0.28, 0.28):
            w.box(p, ox + s - 0.04, oz + q - 0.04, ox + s + 0.04, oz + q + 0.04, 0.09, 0.36, YEL, PAINT)
    for q in (-0.3, 0.3):
        w.box(p, ox - 0.62, oz + q - 0.04, ox + 0.62, oz + q + 0.04, 0.02, 0.08, YEL, PAINT)
    w.box(p, ox - 0.5, oz - 0.17, ox + 0.46, oz + 0.17, 0.16, 0.36, DARK, METAL, bevel=0.03)             # sump
    w.box(p, ox - 0.62, oz - 0.24, ox + 0.56, oz + 0.24, 0.34, 0.66, TEAL, PAINT, bevel=0.02)             # crankcase
    for k in range(7):
        x = ox - 0.56 + k * 0.175
        for s in (-1, 1):
            w.box(p, x - 0.02, oz + s * 0.24, x + 0.02, oz + s * 0.265, 0.36, 0.64, TEAL_D, PAINT, jitter=0.01)
    w.xcyl(p, ox + 0.56, ox + 0.74, 0.5, oz, 0.27, TEAL, PAINT, segs=24)                                  # flywheel housing
    w.xcyl(p, ox + 0.74, ox + 0.78, 0.5, oz, 0.2, STEEL, METAL, segs=24)
    w.xcyl(p, ox - 0.7, ox - 0.62, 0.44, oz, 0.13, STEEL, METAL, segs=20)                                 # crank pulley
    w.xcyl(p, ox - 0.1, ox + 0.16, 0.46, oz + 0.33, 0.065, "#c8842c", PAINT, segs=14)                       # oil filter, starter
    w.xcyl(p, ox + 0.2, ox + 0.52, 0.4, oz - 0.33, 0.075, DARK, METAL, segs=14)
    w.under(p, mats, e, (ox, 0, oz))
    e = anchor("en_top", w.B(ox, 0, oz), r)
    p = HDPart("en_top_m", seed=6902)
    w.box(p, ox - 0.6, oz - 0.2, ox + 0.54, oz + 0.2, 0.66, 0.84, TEAL, PAINT, bevel=0.015)                 # head
    for k in range(6):                                                                                  # six rocker covers
        x = ox - 0.5 + k * 0.186
        w.box(p, x - 0.075, oz - 0.13, x + 0.075, oz + 0.13, 0.84, 0.93, STEEL if k % 6 else "#aeb4b7", METAL, bevel=0.02, jitter=0.02)
        w.cyl(p, x, oz, 0.93, 0.018, 0.02, "#c8a24a", METAL, segs=8)
        w.tube(p, [(x, 0.76, oz + 0.2), (x, 0.79, oz + 0.29), (x, 0.7, oz + 0.33)], 0.032, "#8a5a42", METAL, segs=8)    # exhaust stubs
        w.tube(p, [(x, 0.8, oz - 0.2), (x - 0.02, 0.86, oz - 0.26), (ox - 0.1, 0.72, oz - 0.31)], 0.009, "#c8a24a", METAL, segs=5)   # injector pipes
    w.xcyl(p, ox - 0.56, ox + 0.5, 0.69, oz + 0.34, 0.052, "#8a5a42", METAL, segs=12)                       # exhaust manifold
    w.box(p, ox - 0.2, oz - 0.4, ox + 0.16, oz - 0.26, 0.6, 0.8, "#b9bdbd", METAL, bevel=0.015)                # injection pump
    w.xcyl(p, ox - 0.5, ox - 0.24, 0.68, oz - 0.35, 0.085, "#b9bdbd", METAL, segs=16)                         # dynamo
    w.box(p, ox - 0.5, oz - 0.36, ox + 0.36, oz - 0.2, 0.86, 0.95, TEAL_D, PAINT, bevel=0.02)                    # inlet manifold
    w.xcyl(p, ox - 0.76, ox - 0.68, 0.72, oz, 0.07, DARK, METAL, segs=14)                                     # fan hub, six red blades
    from math import cos, pi, sin
    for k in range(6):
        a = k * pi / 3
        w.beam(p, (ox - 0.74, 0.72, oz), (ox - 0.74, 0.72 + sin(a) * 0.27, oz + cos(a) * 0.27), 0.055, RED, PAINT)
    w.box(p, ox - 0.68, oz - 0.09, ox - 0.655, oz - 0.06, 0.44, 0.74, BLACK, PAINT, jitter=0.0)
    w.box(p, ox - 0.68, oz + 0.06, ox - 0.655, oz + 0.09, 0.44, 0.74, BLACK, PAINT, jitter=0.0)
    w.cyl(p, ox + 0.38, oz - 0.02, 0.93, 0.07, 0.16, DARK, METAL, segs=14)                                      # air cleaner
    w.under(p, mats, e, (ox, 0, oz))


def frame_(r, mats, ox, oz):
    """a chassis frame: two rails, five cross members; 3.4 m along x, 0.9 wide, its underside at y 0"""
    e = anchor("fr_full", w.B(ox, 0, oz), r)
    p = HDPart("fr_full_m", seed=6903)
    for s in (-0.42, 0.42):
        w.box(p, ox - 1.7, oz + s - 0.035, ox + 1.7, oz + s + 0.035, 0.0, 0.17, "#6b3b2c", PAINT, jitter=0.02)
        for y in (0.0, 0.15):
            w.box(p, ox - 1.7, oz + s - 0.07, ox + 1.7, oz + s + 0.07, y, y + 0.022, "#74412f", PAINT, jitter=0.02)
    for x in (-1.62, -0.85, 0.0, 0.85, 1.62):
        w.box(p, ox + x - 0.05, oz - 0.42, ox + x + 0.05, oz + 0.42, 0.03, 0.14, "#6b3b2c", PAINT, jitter=0.02)
    w.under(p, mats, e, (ox, 0, oz))


def build(mats):
    mats = flag_materials(mats)
    r = root("p2mach_hd")
    # ============================================================================ the engine line: x -53.4..-47.2, z 97.4..99.6
    p = HDPart("ln_base", seed=6904)
    x0, z0, x1, z1 = -53.4, 97.4, -47.2, 99.6
    zc = 98.5
    for s in (-0.42, 0.42):                                                                              # the roller track, knee high
        w.box(p, x0, zc + s - 0.05, x1, zc + s + 0.05, 0.42, 0.56, GREEN, PAINT)
        w.box(p, x0, zc + s - 0.055, x1, zc + s + 0.055, 0.56, 0.585, STEEL, METAL)
        for x in np.arange(x0 + 0.2, x1, 1.16):
            w.box(p, x - 0.05, zc + s - 0.05, x + 0.05, zc + s + 0.05, 0.03, 0.42, GREEN_D, PAINT)
            w.box(p, x - 0.1, zc + s - 0.09, x + 0.1, zc + s + 0.09, 0.03, 0.05, DARK, METAL)
    for x in np.arange(x0 + 0.12, x1, 0.2):
        w.zcyl(p, x, 0.53, zc - 0.37, zc + 0.37, 0.042, "#b4babd", METAL, segs=10)
    w.box(p, x1 - 0.04, zc - 0.47, x1 + 0.0, zc + 0.47, 0.5, 0.72, YEL, PAINT)                             # the end stop
    for x in (x0 + 0.06, x1 - 0.06):                                                                      # the gantry over the track
        for z in (z0 + 0.06, z1 - 0.06):
            w.box(p, x - 0.06, z - 0.06, x + 0.06, z + 0.06, 0.03, 2.62, YEL, PAINT)
            w.box(p, x - 0.13, z - 0.13, x + 0.13, z + 0.13, 0.03, 0.06, DARK, METAL)
        w.box(p, x - 0.06, z0, x + 0.06, z1, 2.62, 2.76, YEL, PAINT)
    w.box(p, x0, zc - 0.05, x1, zc + 0.05, 2.7, 2.9, YEL, PAINT)
    w.box(p, x0, zc - 0.1, x1, zc + 0.1, 2.68, 2.71, YEL, PAINT)
    w.box(p, x0, z0 + 0.02, x1, z0 + 0.1, 2.24, 2.32, GREEN, PAINT)
    w.box(p, x0, z1 - 0.1, x1, z1 - 0.02, 2.24, 2.32, GREEN, PAINT)
    for k in range(5):
        x = x0 + 0.9 + k * 1.1
        w.tube(p, [(x, 2.24, z1 - 0.06), (x + 0.03, 1.95, z1 - 0.06), (x - 0.03, 1.75, z1 - 0.06), (x, 1.55, z1 - 0.06)], 0.014, RED if k % 2 else BLUE, PAINT, segs=6)
        w.box(p, x - 0.035, z1 - 0.12, x + 0.035, z1 - 0.0, 1.38, 1.56, STEEL, METAL, bevel=0.01)
    for x in (-52.9, -50.3, -47.9):                                                                        # lamps under the rail
        w.box(p, x - 0.42, zc - 0.5, x + 0.42, zc - 0.36, 2.5, 2.56, DARK, METAL)
    w.box(p, x0 + 1.6, z0 + 0.0, x0 + 4.4, z0 + 0.46, 0.03, 0.72, BLUE, PAINT)                                # the parts bin the helper fills: valves left, parts right
    for k in range(4):
        a = x0 + 1.68 + k * 0.68
        w.box(p, a, z0 + 0.04, a + 0.62, z0 + 0.42, 0.72, 0.75, DARK, METAL, jitter=0.0)
        w.box(p, a - 0.04, z0 + 0.0, a, z0 + 0.46, 0.72, 0.9, BLUE, PAINT)
    w.box(p, x0 + 4.36, z0, x0 + 4.4, z0 + 0.46, 0.72, 0.9, BLUE, PAINT)
    w.box(p, x0 + 1.6, z0, x0 + 4.4, z0 + 0.03, 0.72, 0.9, BLUE, PAINT)
    w.box(p, x1 - 0.95, z1 - 0.42, x1 - 0.55, z1 - 0.12, 0.03, 1.2, GREEN_D, PAINT)                            # the control post
    w.box(p, x1 - 0.93, z1 - 0.13, x1 - 0.57, z1 - 0.1, 0.85, 1.15, CREAM, PAINT, jitter=0.0)
    for k, c in enumerate((RED, YEL, "#3f8f4a")):
        w.zcyl(p, x1 - 0.86 + k * 0.11, 1.05, z1 - 0.1, z1 - 0.07, 0.034, c, PAINT, segs=12)
    p.to_object(mats, parent=r)
    g = HDPart("ln_lamp", seed=6905)
    for x in (-52.9, -50.3, -47.9):
        w.box(g, x - 0.38, zc - 0.48, x + 0.38, zc - 0.38, 2.47, 2.5, "lamp", LAMP)
    g.to_object(mats, parent=r)
    e = anchor("ln_hoist", w.B(-50.3, 2.68, zc), r)
    g = HDPart("ln_hoist_m", seed=6906)
    w.box(g, -50.52, zc - 0.13, -50.08, zc + 0.13, 2.4, 2.66, RED, PAINT, bevel=0.03)
    for dx in (-0.08, 0.08):
        w.box(g, -50.3 + dx - 0.012, zc - 0.012, -50.3 + dx + 0.012, zc + 0.012, 1.98, 2.4, DARK, METAL, jitter=0.0)
    w.box(g, -50.42, zc - 0.05, -50.18, zc + 0.05, 1.86, 1.98, YEL, PAINT, bevel=0.02)
    w.tube(g, [(-50.3, 1.86, zc), (-50.3, 1.78, zc), (-50.24, 1.73, zc), (-50.34, 1.72, zc)], 0.018, STEEL, METAL, segs=6)
    w.under(g, mats, e, (-50.3, 2.68, zc))
    for n_, x in (("ln_a", -52.4), ("ln_b", -50.3), ("ln_c", -48.2)):
        anchor(n_, w.B(x, 0.585, zc), r)

    # ============================================================================ the test stand: x -62.6..-59.8, z 97.2..99.6
    p = HDPart("ts_base", seed=6907)
    x0, z0, x1, z1 = -62.6, 97.2, -59.8, 99.6
    zc = 98.4
    w.box(p, x0, z0, x1, z1, 0.03, 0.2, "#8d8a82", PAINT, jitter=0.03, bevel=0.02)                              # the bed, bolted to the floor
    for x in np.arange(x0 + 0.2, x1, 0.6):
        for z in (z0 + 0.12, z1 - 0.12):
            w.cyl(p, x, z, 0.2, 0.035, 0.03, STEEL, METAL, segs=6)
    for s in (-0.36, 0.36):
        w.box(p, x0 + 0.15, zc + s - 0.07, x0 + 1.75, zc + s + 0.07, 0.2, 0.34, YEL, PAINT)                       # rails for the engine's cradle
    w.box(p, x0 + 1.95, zc - 0.34, x0 + 2.55, zc + 0.34, 0.2, 0.42, DARK, METAL)                                # the water brake that loads the engine
    w.xcyl(p, x0 + 1.98, x0 + 2.52, 0.84, zc, 0.36, RED, PAINT, segs=28)
    w.xcyl(p, x0 + 2.05, x0 + 2.12, 0.84, zc, 0.4, DARK, METAL, segs=28)
    w.xcyl(p, x0 + 2.38, x0 + 2.45, 0.84, zc, 0.4, DARK, METAL, segs=28)
    w.xcyl(p, x0 + 1.72, x0 + 1.98, 0.84, zc, 0.06, STEEL, METAL, segs=12)
    w.tube(p, [(x0 + 2.25, 1.2, zc), (x0 + 2.25, 1.6, zc), (x0 + 2.25, 1.7, zc - 0.3), (x0 + 2.25, 1.7, z0 + 0.1), (x0 + 2.25, 0.2, z0 + 0.1)], 0.045, BLUE, PAINT, segs=10)
    w.box(p, x0 + 0.1, z0 + 0.05, x0 + 0.7, z0 + 0.4, 0.2, 1.05, GREEN, PAINT, bevel=0.01)                       # fuel measuring cabinet with its glass
    w.cyl(p, x0 + 0.4, z0 + 0.22, 1.05, 0.09, 0.45, "#c9b266", PAINT, segs=16)
    w.cyl(p, x0 + 0.4, z0 + 0.22, 1.5, 0.11, 0.05, STEEL, METAL, segs=16)
    w.tube(p, [(x0 + 0.4, 1.05, z0 + 0.3), (x0 + 0.55, 0.9, z0 + 0.6), (x0 + 0.8, 0.8, zc - 0.3)], 0.018, "#c8a24a", METAL, segs=6)
    w.tube(p, [(x0 + 1.2, 0.95, zc + 0.36), (x0 + 1.2, 1.3, zc + 0.6), (x0 + 1.2, 2.6, zc + 0.6), (x0 + 1.4, 3.05, zc - 0.2), (x0 + 1.4, 3.25, z0 - 0.6)], 0.085, "#7a6a58", METAL, segs=14)   # the exhaust up to the silencer
    w.box(p, x1 - 0.42, z1 - 0.62, x1 - 0.06, z1 - 0.08, 0.2, 1.5, GREY, PAINT, bevel=0.01)
    p.to_object(mats, parent=r)
    g = HDPart("ts_dials", seed=6908)
    for k in range(4):
        w.zcyl(g, x1 - 0.33 + (k % 2) * 0.18, 1.32 - (k // 2) * 0.2, z1 - 0.08, z1 - 0.06, 0.075, WHITE, PAINT, segs=16)
        w.box(g, x1 - 0.336 + (k % 2) * 0.18, z1 - 0.06, x1 - 0.324 + (k % 2) * 0.18, z1 - 0.055, 1.32 - (k // 2) * 0.2, 1.38 - (k // 2) * 0.2, RED, PAINT, jitter=0.0)
    g.to_object(mats, parent=r)
    anchor("ts_eng", w.B(-61.65, 0.34, zc), r)
    # ============================================================================ the heavy press: x -33.4..-29.8, z 99.6..102.4
    p = HDPart("pr_base", seed=6909)
    x0, z0, x1, z1 = -33.4, 99.6, -29.8, 102.4
    xc, zc = -31.6, 101.0
    w.box(p, x0, z0, x1, z1, 0.03, 0.42, BLUE, PAINT, bevel=0.03)                                              # the bed
    w.box(p, x0 + 0.1, z0 + 0.35, x1 - 0.1, z1 - 0.35, 0.42, 0.56, "#6e7478", METAL, jitter=0.02)
    for x in np.arange(x0 + 0.4, x1 - 0.2, 0.44):
        w.box(p, x - 0.025, z0 + 0.36, x + 0.025, z1 - 0.36, 0.56, 0.565, DARK, METAL, jitter=0.0)
    for x in (x0 + 0.22, x1 - 0.22):                                                                         # four columns, nuts, the crown
        for z in (z0 + 0.26, z1 - 0.26):
            w.cyl(p, x, z, 0.42, 0.13, 2.95, "#b9bfc3", METAL, segs=20)
            w.cyl(p, x, z, 0.42, 0.21, 0.16, DARK, METAL, segs=6)
            w.cyl(p, x, z, 2.62, 0.21, 0.14, DARK, METAL, segs=6)
            w.cyl(p, x, z, 3.32, 0.2, 0.2, DARK, METAL, segs=6)
    w.box(p, x0, z0 + 0.06, x1, z1 - 0.06, 2.76, 3.32, BLUE, PAINT, bevel=0.05)
    w.box(p, x0 + 0.4, z1 - 0.07, x1 - 0.4, z1 - 0.03, 2.9, 3.18, YEL, PAINT, jitter=0.0)
    w.cyl(p, xc, zc, 3.32, 0.46, 0.46, BLUE, PAINT, segs=28)
    w.cyl(p, xc, zc, 3.78, 0.5, 0.09, DARK, METAL, segs=28)
    w.box(p, x0 - 0.02, zc - 0.7, x0 + 0.4, zc + 0.7, 3.32, 3.75, GREEN, PAINT, bevel=0.03)                      # the pump set on top
    w.zcyl(p, x0 + 0.2, 3.9, zc - 0.5, zc + 0.1, 0.17, GREY, METAL, segs=18)
    w.tube(p, [(x0 + 0.3, 3.75, zc + 0.4), (x0 + 0.5, 4.05, zc + 0.4), (xc - 0.2, 4.05, zc + 0.1), (xc, 3.88, zc)], 0.05, DARK, METAL, segs=8)
    for x in (x0 - 0.62, x1 + 0.3):                                                                          # the two-hand buttons either side
        w.box(p, x + 0.1, z1 - 0.24, x + 0.22, z1 - 0.12, 0.03, 0.92, GREEN_D, PAINT)
        w.box(p, x, z1 - 0.3, x + 0.32, z1 - 0.06, 0.92, 1.06, GREEN_D, PAINT, bevel=0.02)
        for k in (0.08, 0.24):
            w.cyl(p, x + k, z1 - 0.18, 1.06, 0.038, 0.03, RED if k > 0.1 else "#3f8f4a", PAINT, segs=12)
    p.to_object(mats, parent=r)
    e = anchor("pr_ram", w.B(xc, 2.2, zc), r)
    g = HDPart("pr_ram_m", seed=6910)
    w.box(g, x0 + 0.06, z0 + 0.12, x1 - 0.06, z1 - 0.12, 1.98, 2.36, YEL, PAINT, bevel=0.04)
    w.box(g, x0 + 0.42, z0 + 0.5, x1 - 0.42, z1 - 0.5, 1.78, 1.98, "#5c6266", METAL, jitter=0.02)
    for x in (x0 + 0.22, x1 - 0.22):
        for z in (z0 + 0.26, z1 - 0.26):
            w.cyl(g, x, z, 1.92, 0.2, 0.5, "#c58f18", PAINT, segs=20)
    w.cyl(g, xc, zc, 2.36, 0.26, 1.35, "#c7ccd0", METAL, segs=24)
    w.under(g, mats, e, (xc, 2.2, zc))
    for nme, x in (("pr_lampG", x1 - 0.5), ("pr_lampR", x1 - 0.25)):
        g = HDPart(nme, seed=6911)
        w.cyl(g, x, z1 - 0.2, 3.32, 0.07, 0.15, "lamp", LAMP, segs=14)
        g.to_object(mats, parent=r)
    anchor("pr_work", w.B(xc, 0.58, zc), r)
    # ============================================================================ trestles for beams at the press (-32.8, 97, -29, 97.8), frames (-27.4, 98.2, -25.7, 101.2)
    p = HDPart("rk_beam", seed=6912)
    for x in (-32.6, -30.9, -29.2):
        w.box(p, x - 0.07, 97.0, x + 0.07, 97.8, 0.34, 0.46, BLUE, PAINT)
        for z in (97.06, 97.74):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 0.34, BLUE, PAINT)
            w.box(p, x - 0.03, z - 0.03, x + 0.03, z + 0.03, 0.46, 0.92, BLUE, PAINT)
    for z in (98.4, 99.7, 101.0):
        w.box(p, -27.4, z - 0.06, -25.7, z + 0.06, 0.28, 0.4, BLUE, PAINT)
        for x in (-27.3, -25.8):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 1.5, BLUE, PAINT)
    p.to_object(mats, parent=r)
    # ============================================================================ the vehicle hall's kit
    p = HDPart("rk_hall", seed=6913)
    for x in (-57.3, -55.7, -54.1):                                                                          # beams and frames (-57.6, 114, -53.8, 115)
        w.box(p, x - 0.07, 114.0, x + 0.07, 115.0, 0.3, 0.42, BLUE, PAINT)
        for z in (114.06, 114.94):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 1.15, BLUE, PAINT)
    for k in range(5):                                                                                       # pipes (-61.8, 111.4, -58.4, 112.3): a stanchion rack
        x = -61.7 + k * 0.8
        for z in (111.45, 112.25):
            w.box(p, x - 0.04, z - 0.04, x + 0.04, z + 0.04, 0.03, 1.15, GREEN, PAINT)
        w.box(p, x - 0.04, 111.4, x + 0.04, 112.3, 0.24, 0.32, GREEN, PAINT)
    for z in (111.42, 113.02):                                                                               # tested engines (-49.3, 111.3, -46.8, 113.1): a two-high steel rack of four
        for x in (-49.24, -48.05, -46.86):
            w.box(p, x - 0.04, z - 0.04, x + 0.04, z + 0.04, 0.03, 2.3, YEL, PAINT)
        for y in (0.2, 1.36):
            w.box(p, -49.28, z - 0.03, -46.82, z + 0.03, y - 0.08, y, YEL, PAINT)
    for y in (0.2, 1.36):
        for x in (-48.95, -48.4, -47.75, -47.15):
            w.box(p, x - 0.05, 111.4, x + 0.05, 113.05, y, y + 0.05, DARK, METAL)
    p.to_object(mats, parent=r)
    p = HDPart("bb_kit", seed=6914)
    for k in range(3):                                                                                       # benches along the west wall (-62.2, 114.6, -61.3, 119.6)
        z = 114.6 + k * 1.7
        w.box(p, -62.2, z, -61.3, z + 1.6, 0.82, 0.9, WOOD, PAINT, jitter=0.03)
        for q in (z + 0.1, z + 1.5):
            w.box(p, -62.12, q - 0.05, -61.38, q + 0.05, 0.03, 0.82, GREEN_D, PAINT)
        w.box(p, -62.1, z + 0.15, -61.45, z + 1.45, 0.2, 0.24, WOOD_D, PAINT)
        w.box(p, -61.9, z + 0.25, -61.62, z + 0.5, 0.9, 1.08, (RED, BLUE, STEEL)[k], METAL, bevel=0.02)
        w.zcyl(p, -61.72, 0.98, z + 0.8, z + 1.2, 0.06, STEEL, METAL, segs=12)
    for (x, z, c) in ((-53.55, 116.2, RED), (-48.45, 115.3, BLUE)):                                             # two tool trolleys by the bay
        w.box(p, x - 0.22, z - 0.36, x + 0.22, z + 0.36, 0.14, 0.82, c, PAINT, bevel=0.015)
        for q in range(3):
            s = 0.224 if x < -51 else -0.224
            w.box(p, min(x + s, x + s * 1.05), z - 0.32, max(x + s, x + s * 1.05), z + 0.32, 0.22 + q * 0.2, 0.38 + q * 0.2, "#d8d8d2", METAL, jitter=0.01)
        w.box(p, x - 0.2, z - 0.33, x + 0.2, z + 0.33, 0.82, 0.84, DARK, METAL)
        for q in range(4):
            w.box(p, x - 0.12 + (q % 2) * 0.14, z - 0.25 + q * 0.14, x + (q % 2) * 0.1, z - 0.18 + q * 0.14, 0.84, 0.88, STEEL, METAL)
        for a in (-0.16, 0.16):
            for b in (-0.3, 0.3):
                w.zcyl(p, x + a, 0.08, z + b - 0.025, z + b + 0.025, 0.055, BLACK, PAINT, segs=10)
    w.cyl(p, -54.7, 121.6, 0.03, 0.12, 1.35, "#5a6f8f", METAL, segs=14)                                         # gas bottles by the south wall
    w.cyl(p, -54.4, 121.6, 0.03, 0.12, 1.35, "#7a2f2a", METAL, segs=14)
    w.box(p, -54.86, 121.44, -54.24, 121.76, 0.5, 0.56, DARK, METAL)
    p.to_object(mats, parent=r)
    engine(r, mats, -50.3, 92.0)
    frame_(r, mats, -31.6, 92.0)
    meta = {"kind": "machine", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.25,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 68, "px-normal": 512, "q-normal": 68}},
            "before_export": flags}
    meta["renders"] = shots("p2mach_hd", mats, meta, [("", ())], BLUE)
    return r, meta
