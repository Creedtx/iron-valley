"""The export terminal, HD (Level 12, build 0.62; plans/level12_plan.png, approved 22 Dec 2026).

On Ashcombe Meadow, between the assembly shed and the railway: an open packing canopy (steel posts, a corrugated roof) over
the goods rack and the packing machine, Hank Odell's dispatch hut with the hooks board on its south wall, the second
substation behind its fence, the crane's two rails in their concrete beams and the export siding's buffer stop. The crane, the
containers and the wagons are crane_hd. The game places the origin at world (45, -14) and every coordinate below is in world
metres (ivlib/world.py). Footprints: plans/act3_layout.json "12".

Nodes: dp_roof (the canopy's roof: fades as the owner comes under it), dp_ram (an empty: the packer's pusher, moves along +x),
dp_lamp (the packer's status lamp), dp_sub (the substation's plant: shown once it is bought; its plinth and fence always
stand), k1_ k2_ k3_ (packer speed: the second motor, the strapping head, the roller lift), r1_ r2_ r3_ (dispatcher radio: the
aerial, the loudspeakers, the second set in the window), s1_ (second substation's cooling fans).
Anchors: sign_spot (over the canopy's front), hut_sign, board_spot (the hooks board), tag_goods, tag_pack, hum_spot.
"""
import math

import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import CORR, World, flag_materials, flags, shots

w = World(45.0, -14.0)
CONC, CONC_D, YEL, YEL_D, STEEL, DARK, BLACK = "#aaa59b", "#8f8a80", "#e3a61e", "#b9851a", "#9aa0a4", "#2b2e30", "#1d1f22"
CREAM, WHITE, WOOD, WOOD_D, GREEN, GREEN_D, BLUE, RED = "#ddd5c0", "#e6e6e0", "#a8794a", "#6d4c30", "#5f7f74", "#33503f", "#34586f", "#b3261e"
SHEET, SHEET_D, BROWN = "#7f8f95", "#5d6c72", "#5b4030"
CAN = (29.7, -18.7, 37.5, -13.0)                 # the packing canopy's slab
RACK = (30.4, -17.9, 32.6, -15.0)
PACK = (33.4, -17.3, 37.2, -16.1)
HUT = (33.6, -11.4, 36.6, -8.8)
SUB = (47.0, -11.0, 54.0, -7.6)
POSTS = ((29.8, -18.6), (37.4, -18.6), (29.8, -13.1), (37.4, -13.8))


def build(mats):
    mats = flag_materials(mats)
    r = root("depot_hd")
    base, roof, kit, hut, sub = (HDPart(n, seed=6401 + i) for i, n in enumerate(("dp_base", "dp_roof", "dp_kit", "dp_hut", "dp_sub")))

    # ================================================================================= the ground works: slab, crane beams, buffer stop
    x0, z0, x1, z1 = CAN
    w.box(base, x0, z0, x1, z1, -0.08, 0.03, CONC, PAINT, jitter=0.02)
    for x in np.arange(x0 + 2.6, x1 - 0.5, 2.6):
        w.box(base, x - 0.012, z0, x + 0.012, z1, 0.03, 0.032, CONC_D, PAINT, jitter=0.0)
    w.box(base, x0, -15.92, x1, -15.9, 0.03, 0.032, CONC_D, PAINT, jitter=0.0)
    for a, b, c, d in ((33.0, -15.98, 37.4, -15.9), (33.0, -15.0, 37.4, -14.92), (33.0, -15.98, 33.08, -14.92)):              # the packer's standing place, painted
        w.box(base, a, b, c, d, 0.031, 0.034, YEL, PAINT, jitter=0.02)
    for z in (-22.35, -12.9):                                                                                                  # the crane's beams and rails
        w.box(base, 37.6, z - 0.32, 60.4, z + 0.32, -0.1, 0.045, CONC, PAINT, jitter=0.02)
        w.box(base, 37.6, z - 0.06, 60.4, z + 0.06, 0.045, 0.06, DARK, METAL, jitter=0.0)
        w.box(base, 37.6, z - 0.03, 60.4, z + 0.03, 0.06, 0.1, STEEL, METAL, jitter=0.0)
        for x in (37.75, 60.25):
            w.box(base, x - 0.12, z - 0.16, x + 0.12, z + 0.16, 0.045, 0.5, RED, PAINT, bevel=0.015)
    for z in (-19.1, -12.3):                                                                                                   # keep-clear lines beside the crane's way
        for k in range(23):
            w.box(base, 37.9 + k, z - 0.05, 38.5 + k, z + 0.05, 0.004, 0.012, YEL if k % 2 == 0 else WHITE, PAINT, jitter=0.03)
    for x, z in ((40.65, -16.7), (48.35, -16.7), (55.25, -16.7)):                                                              # the three places for a container: a concrete pad and its corner marks
        w.box(base, x - 3.2, z - 1.35, x + 3.2, z + 1.35, -0.06, 0.02, CONC_D, PAINT, jitter=0.03)
        for sx in (-1, 1):
            for sz in (-1, 1):
                w.box(base, x + sx * 3.12 - 0.02 if sx < 0 else x + 2.6, z + sz * 1.3 - 0.03, x - 2.6 if sx < 0 else x + 3.14, z + sz * 1.3 + 0.03, 0.02, 0.024, WHITE, PAINT, jitter=0.0)
    for s in (-0.72, 0.72):                                                                                                    # the buffer stop at the siding's west end
        w.beam(base, (28.9, 0.12, -20.6 + s), (28.55, 0.98, -20.6 + s), 0.14, RED, PAINT)
        w.beam(base, (27.9, 0.12, -20.6 + s), (28.5, 0.95, -20.6 + s), 0.12, RED, PAINT)
        w.xcyl(base, 28.72, 28.95, 0.86, -20.6 + s * 1.15, 0.17, DARK, METAL, segs=16)
    w.box(base, 28.42, -21.7, 28.72, -19.5, 0.7, 1.04, RED, PAINT, bevel=0.015)
    for k in range(5):
        w.box(base, 28.72, -21.6 + k * 0.42, 28.73, -21.4 + k * 0.42, 0.74, 1.0, WHITE, PAINT, jitter=0.0)
    w.box(base, 27.6, -21.7, 28.42, -19.5, -0.05, 0.42, CONC_D, PAINT, jitter=0.03)
    # ================================================================================= the canopy: posts, trusses, corrugated roof
    for x, z in POSTS:
        w.box(base, x - 0.16, z - 0.16, x + 0.16, z + 0.16, 0.02, 0.24, CONC, PAINT)
        w.box(base, x - 0.075, z - 0.075, x + 0.075, z + 0.075, 0.24, 3.42, GREEN_D, PAINT, jitter=0.01)
        for y in range(4):                                                                                                     # hazard bands on the posts
            w.box(base, x - 0.08, z - 0.08, x + 0.08, z + 0.08, 0.3 + y * 0.2, 0.4 + y * 0.2, YEL if y % 2 == 0 else BLACK, PAINT, jitter=0.0)
    for z in (-18.6, -13.45):
        w.box(roof, x0 - 0.2, z - 0.07, x1 + 0.2, z + 0.07, 3.42, 3.62, GREEN_D, PAINT)
    for x in np.linspace(x0 + 0.1, x1 - 0.1, 5):
        w.beam(roof, (x, 3.62, -18.95), (x, 3.98, -12.75), 0.1, GREEN_D, PAINT)
        w.beam(roof, (x, 3.45, -18.4), (x, 3.45, -13.4), 0.06, GREEN_D, PAINT)
        for k in range(5):
            a = -18.4 + k * 1.0
            w.beam(roof, (x, 3.45, a), (x, 3.66 + (a + 0.5 + 18.95) * 0.058, a + 0.5), 0.045, GREEN_D, PAINT)
    n = 16
    for i in range(n):                                                                                                         # the sheets, falling to the back
        a, b = -19.0 + (19.0 - 12.6) * i / n, -19.0 + (19.0 - 12.6) * (i + 1) / n
        y = 3.7 + (a + b + 38.0) / 2 * 0.058
        w.box(roof, x0 - 0.35, a, x1 + 0.35, b, y, y + 0.05, SHEET, CORR, jitter=0.02)
    w.box(roof, x0 - 0.36, -12.62, x1 + 0.36, -12.54, 3.8, 4.24, GREEN_D, PAINT)                                               # the fascia that carries the sign
    w.box(roof, x0 - 0.36, -19.06, x1 + 0.36, -18.96, 3.58, 3.72, STEEL, METAL)                                                # the gutter
    w.cyl(base, x0 + 0.02, -18.78, 0.04, 0.05, 3.55, STEEL, METAL, segs=10)
    for x in (31.6, 35.4):
        w.box(roof, x - 0.62, -16.6, x + 0.62, -16.44, 3.3, 3.38, CREAM, PAINT)
        w.box(roof, x - 0.6, -16.58, x + 0.6, -16.46, 3.27, 3.3, "#f7f5e6", PAINT, jitter=0.0)
    anchor("sign_spot", w.B((x0 + x1) / 2, 4.02, -12.54), r)

    # ================================================================================= the goods rack: two decks on blue uprights, open to the south and east
    x0, z0, x1, z1 = RACK
    for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
        for z in (z0 + 0.05, z1 - 0.05):
            w.box(kit, x - 0.045, z - 0.045, x + 0.045, z + 0.045, 0.03, 2.05, BLUE, PAINT)
            w.box(kit, x - 0.09, z - 0.09, x + 0.09, z + 0.09, 0.03, 0.045, DARK, METAL)
        w.beam(kit, (x, 0.3, z0 + 0.05), (x, 1.2, z1 - 0.05), 0.03, BLUE, PAINT)
        w.beam(kit, (x, 1.2, z0 + 0.05), (x, 0.3, z1 - 0.05), 0.03, BLUE, PAINT)
    for y in (0.28, 1.3):
        for z in (z0 + 0.05, z1 - 0.05):
            w.box(kit, x0, z - 0.03, x1, z + 0.03, y - 0.1, y, "#c8632a", PAINT)
        for k in range(9):
            a = z0 + 0.06 + k * (z1 - z0 - 0.12) / 9
            w.box(kit, x0 + 0.02, a, x1 - 0.02, a + 0.26, y, y + 0.03, WOOD, PAINT, jitter=0.05)
    anchor("tag_goods", w.B((x0 + x1) / 2, 2.2, z1), r)

    # ================================================================================= the packing machine: a roller table, a strapping arch, the pusher
    x0, z0, x1, z1 = PACK
    zc = (z0 + z1) / 2
    for z in (z0 + 0.04, z1 - 0.12):
        w.box(kit, x0, z, x1, z + 0.08, 0.62, 0.8, GREEN, PAINT, bevel=0.01)
    for x in np.arange(x0 + 0.12, x1 - 0.05, 0.155):
        w.zcyl(kit, x, 0.76, z0 + 0.12, z1 - 0.12, 0.052, STEEL, METAL, segs=10)
    for x in (x0 + 0.25, x0 + 1.9, x1 - 0.25):
        for z in (z0 + 0.08, z1 - 0.08):
            w.box(kit, x - 0.05, z - 0.04, x + 0.05, z + 0.04, 0.03, 0.62, GREEN_D, PAINT)
        w.box(kit, x - 0.03, z0 + 0.1, x + 0.03, z1 - 0.1, 0.2, 0.26, GREEN_D, PAINT)
    w.box(kit, x0 + 0.5, z0 + 0.2, x0 + 1.25, z1 - 0.2, 0.12, 0.55, BLUE, PAINT, bevel=0.02)                                    # the drive, its chain guard
    w.zcyl(kit, x0 + 0.88, 0.34, z1 - 0.2, z1 - 0.1, 0.2, DARK, METAL, segs=18)
    w.box(kit, x0 + 0.78, z1 - 0.1, x0 + 0.98, z1 - 0.03, 0.3, 0.72, YEL, PAINT)
    ax = x0 + 2.35                                                                                                              # the strapping arch
    for z in (z0 - 0.02, z1 - 0.08):
        w.box(kit, ax - 0.13, z, ax + 0.13, z + 0.1, 0.03, 1.98, GREEN, PAINT, bevel=0.012)
    w.box(kit, ax - 0.13, z0 - 0.02, ax + 0.13, z1 + 0.02, 1.9, 2.1, GREEN, PAINT, bevel=0.012)
    w.zcyl(kit, ax, 2.3, zc - 0.3, zc - 0.22, 0.24, "#c9a24a", PAINT, segs=20)
    w.zcyl(kit, ax, 2.3, zc - 0.34, zc - 0.18, 0.06, DARK, METAL, segs=10)
    w.box(kit, ax - 0.05, zc - 0.4, ax + 0.05, zc - 0.34, 2.1, 2.36, DARK, METAL)
    w.box(kit, x0 + 1.55, z1 - 0.02, x0 + 1.95, z1 + 0.14, 0.95, 1.35, CREAM, PAINT, bevel=0.012)                               # the operator's panel on its post
    w.box(kit, x0 + 1.71, z1 + 0.02, x0 + 1.79, z1 + 0.08, 0.6, 0.95, DARK, METAL)
    for k, c in enumerate((RED, "#3f8f4a", YEL)):
        w.zcyl(kit, x0 + 1.65 + k * 0.1, 1.08, z1 + 0.14, z1 + 0.165, 0.028, c, PAINT, segs=10)
    w.box(kit, x0 + 1.62, z1 + 0.14, x0 + 1.88, z1 + 0.145, 1.17, 1.29, "#cfd4cf", PAINT, jitter=0.0)
    w.box(kit, x1 - 0.02, z0 + 0.12, x1 + 0.38, z1 - 0.12, 0.66, 0.7, STEEL, METAL)                                             # the lip that reaches into the box
    q = HDPart("dp_lamp", seed=6410)
    w.cyl(q, ax, zc + 0.3, 2.1, 0.05, 0.12, "lamp", LAMP, segs=12)
    q.to_object(mats, parent=r)
    rm = HDPart("dp_ram_m", seed=6411)
    w.box(rm, x0 + 0.06, z0 + 0.22, x0 + 0.12, z1 - 0.22, 0.86, 1.36, YEL, PAINT, bevel=0.01)
    w.xcyl(rm, x0 - 0.5, x0 + 0.06, 1.05, zc, 0.035, STEEL, METAL, segs=10)
    e = anchor("dp_ram", w.B(x0 + 0.09, 1.0, zc), r)
    w.under(rm, mats, e, (x0 + 0.09, 1.0, zc))
    w.xcyl(kit, x0 - 0.62, x0 - 0.06, 1.05, zc, 0.075, DARK, METAL, segs=14)
    w.box(kit, x0 - 0.6, zc - 0.06, x0 - 0.5, zc + 0.06, 0.03, 1.0, GREEN_D, PAINT)
    anchor("tag_pack", w.B(ax, 1.72, z1 + 0.03), r)

    # ================================================================================= Hank Odell's hut: weatherboard on a brick plinth, a felt roof, the hooks board
    x0, z0, x1, z1 = HUT
    w.box(hut, x0, z0, x1, z1, 0.0, 0.32, "#8f5140", 3, jitter=0.02)
    for i in range(12):
        y = 0.32 + i * 0.175
        col = GREEN_D if i % 2 else "#3a5a48"
        for a, b, c, d in ((x0 + 0.02, z1 - 0.1, x1 - 0.02, z1 - 0.02 + (i % 2) * 0.008), (x0 + 0.02, z0 + 0.02, x1 - 0.02, z0 + 0.1), (x0 + 0.02 - (i % 2) * 0.008, z0 + 0.02, x0 + 0.1, z1 - 0.02), (x1 - 0.1, z0 + 0.02, x1 - 0.02, z1 - 0.02)):
            w.box(hut, a, b, c, d, y, y + 0.175, col, PAINT, jitter=0.02)
    for x in (x0, x1 - 0.1):
        for z in (z0, z1 - 0.1):
            w.box(hut, x, z, x + 0.1, z + 0.1, 0.32, 2.42, CREAM, PAINT)
    w.box(hut, x0 - 0.2, z0 - 0.2, x1 + 0.06, z1 + 0.35, 2.42, 2.54, "#4c4e4d", PAINT, jitter=0.03)
    w.box(hut, x0 - 0.22, z1 + 0.33, x1 + 0.08, z1 + 0.37, 2.36, 2.56, CREAM, PAINT)
    dx = x0 + 0.38                                                                                                              # the door in the south wall, its step and glass
    w.box(hut, dx - 0.06, z1 - 0.01, dx + 0.86, z1 + 0.025, 0.14, 2.12, CREAM, PAINT)
    w.box(hut, dx, z1 + 0.0, dx + 0.8, z1 + 0.04, 0.16, 2.06, BLUE, PAINT)
    w.box(hut, dx + 0.12, z1 + 0.04, dx + 0.68, z1 + 0.046, 1.2, 1.86, "#a9c0c6", PAINT, jitter=0.0)
    w.zcyl(hut, dx + 0.7, 1.05, z1 + 0.04, z1 + 0.1, 0.03, "#b8913a", METAL, segs=10)
    w.box(hut, dx - 0.1, z1 + 0.0, dx + 0.9, z1 + 0.42, 0.0, 0.14, CONC, PAINT)
    w.box(hut, x0 + 1.42, z1 - 0.02, x1 - 0.14, z1 + 0.05, 0.92, 2.2, WOOD_D, PAINT)                                             # the hooks board: a varnished back, six brass hooks
    w.box(hut, x0 + 1.48, z1 + 0.05, x1 - 0.2, z1 + 0.055, 0.98, 2.14, WOOD, PAINT, jitter=0.02)
    for i in range(3):
        for j in range(2):
            hx, hy = x0 + 1.7 + i * 0.46, 1.96 - j * 0.56
            w.zcyl(hut, hx, hy, z1 + 0.055, z1 + 0.1, 0.012, "#b8913a", METAL, segs=8)
            w.cyl(hut, hx, z1 + 0.1, hy - 0.004, 0.012, 0.045, "#b8913a", METAL, segs=8)
    w.box(hut, x0 - 0.03, -10.7, x0 + 0.02, -9.5, 1.1, 1.95, CREAM, PAINT)                                                       # a window to the west, over the forklift's way
    w.box(hut, x0 - 0.04, -10.63, x0 - 0.02, -9.57, 1.17, 1.88, "#a9c0c6", PAINT, jitter=0.0)
    w.box(hut, x0 - 0.045, -10.12, x0 - 0.02, -10.08, 1.15, 1.9, CREAM, PAINT, jitter=0.0)
    w.cyl(hut, x1 - 0.5, z0 + 0.45, 2.5, 0.07, 0.75, DARK, METAL, segs=12)                                                       # the stove pipe
    w.cyl(hut, x1 - 0.5, z0 + 0.45, 3.28, 0.12, 0.04, DARK, METAL, segs=12)
    anchor("board_spot", w.B(x0 + 2.14, 1.58, z1 + 0.11), r)
    anchor("hut_sign", w.B(x0 + 1.5, 2.46, z1 + 0.37), r)
    # ================================================================================= the second substation: plinth and palisade; the plant itself shows when it is bought
    x0, z0, x1, z1 = SUB
    w.box(base, x0 + 0.1, z0 + 0.1, x1 - 0.1, z1 - 0.1, -0.05, 0.16, CONC, PAINT, jitter=0.02)
    gate = (x0 + 0.6, x0 + 1.9)
    for a, b, c, d in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)):                                 # a palisade of pressed steel, spikes up
        L = math.hypot(c - a, d - b)
        k = int(L / 0.155)
        for i in range(k + 1):
            px, pz = a + (c - a) * i / k, b + (d - b) * i / k
            w.box(base, px - 0.032 if a != c else px - 0.008, pz - 0.008 if a != c else pz - 0.032, px + 0.032 if a != c else px + 0.008, pz + 0.008 if a != c else pz + 0.032, 0.08, 1.86 + (0.05 if i % 2 else 0), GREEN, METAL, jitter=0.0)
        for y in (0.42, 1.5):
            w.box(base, min(a, c) - 0.02, min(b, d) - 0.02, max(a, c) + 0.02, max(b, d) + 0.02, y, y + 0.05, GREEN_D, METAL, jitter=0.0)
        for i in range(int(L / 2.3) + 1):
            f = i / max(1, int(L / 2.3))
            w.box(base, a + (c - a) * f - 0.045, b + (d - b) * f - 0.045, a + (c - a) * f + 0.045, b + (d - b) * f + 0.045, 0.0, 1.95, GREEN_D, METAL)
    for x in gate:
        w.box(base, x - 0.05, z1 - 0.05, x + 0.05, z1 + 0.05, 0.0, 2.02, GREEN_D, METAL)
    w.box(base, x0 + 1.0, z1 + 0.012, x0 + 1.5, z1 + 0.024, 0.95, 1.35, YEL, PAINT, jitter=0.0)                                  # the danger plate on its gate
    w.box(base, x0 + 1.17, z1 + 0.024, x0 + 1.33, z1 + 0.028, 1.03, 1.27, BLACK, PAINT, jitter=0.0)
    for i, x in enumerate((48.6, 51.4)):                                                                                       # two transformers with their radiators, conservators, bushings
        zc = -9.55
        w.box(sub, x - 0.72, zc - 0.55, x + 0.72, zc + 0.55, 0.16, 0.26, DARK, METAL)
        w.box(sub, x - 0.66, zc - 0.48, x + 0.66, zc + 0.48, 0.26, 1.62, "#6f7f78", PAINT, bevel=0.02)
        w.box(sub, x - 0.7, zc - 0.52, x + 0.7, zc + 0.52, 1.62, 1.7, "#5c6b65", PAINT)
        for s in (-1, 1):
            for k in range(8):
                a = x - 0.56 + k * 0.16
                w.box(sub, a - 0.025, min(zc + s * 0.5, zc + s * 0.82), a + 0.025, max(zc + s * 0.5, zc + s * 0.82), 0.42, 1.5, "#7f8f88", PAINT, jitter=0.0)
            w.xcyl(sub, x - 0.62, x + 0.62, 1.46, zc + s * 0.66, 0.045, "#5c6b65", PAINT, segs=10)
        w.xcyl(sub, x - 0.5, x + 0.5, 2.12, zc - 0.25, 0.17, "#6f7f78", PAINT, segs=18)
        w.box(sub, x - 0.04, zc - 0.3, x + 0.04, zc - 0.2, 1.7, 1.98, DARK, METAL)
        for k in (-0.36, 0.0, 0.36):                                                                                            # 11 kV bushings: brown sheds on a stem
            for q2 in range(5):
                w.cyl(sub, x + k, zc + 0.22, 1.7 + q2 * 0.085, 0.075 - q2 * 0.006, 0.045, "#6b3a22", PAINT, segs=12)
            w.cyl(sub, x + k, zc + 0.22, 1.7, 0.025, 0.55, STEEL, METAL, segs=8)
    for z in (-10.4, -8.3):                                                                                                    # the busbar gantry
        w.box(sub, 53.1, z - 0.06, 53.22, z + 0.06, 0.16, 3.0, STEEL, METAL)
    w.box(sub, 53.06, -10.55, 53.26, -8.15, 2.9, 3.02, STEEL, METAL)
    for k in (-0.36, 0.0, 0.36):
        w.tube(sub, [(48.6 + k, 2.25, -9.33), (48.6 + k, 2.62, -9.35 + k), (51.4 + k, 2.62, -9.35 + k), (53.16, 2.86, -9.35 + k * 2)], 0.018, "#b8713a", METAL, segs=6)
        w.tube(sub, [(51.4 + k, 2.25, -9.33), (51.4 + k, 2.62, -9.35 + k)], 0.018, "#b8713a", METAL, segs=6)
    w.box(sub, 49.55, -10.6, 50.45, -10.1, 0.16, 1.75, "#8b8f86", PAINT, bevel=0.015)                                           # the switch cubicle between them
    for k in range(3):
        w.zcyl(sub, 49.75 + k * 0.25, 1.4, -10.1, -10.08, 0.07, CREAM, PAINT, segs=14)
        w.box(sub, 49.68 + k * 0.25, -10.1, 49.82 + k * 0.25, -10.085, 0.9, 1.15, DARK, METAL, jitter=0.0)
    anchor("hum_spot", w.B(50.0, 1.2, -9.4), r)

    # ================================================================================= what the upgrades add
    ups = {n: HDPart(n, seed=6430 + i) for i, n in enumerate(("k1_motor", "k2_head", "k3_lift", "r1_aerial", "r2_horns", "r3_set", "s1_fans"))}
    x0, z0, x1, z1 = PACK
    u = ups["k1_motor"]
    w.box(u, x1 - 1.05, z0 + 0.22, x1 - 0.45, z1 - 0.22, 0.12, 0.52, "#a8542c", PAINT, bevel=0.02)
    w.zcyl(u, x1 - 0.75, 0.32, z1 - 0.22, z1 - 0.1, 0.17, DARK, METAL, segs=16)
    u = ups["k2_head"]
    w.box(u, x0 + 2.2, z0 + 0.3, x0 + 2.5, z1 - 0.3, 1.62, 1.88, "#a8542c", PAINT, bevel=0.015)
    w.box(u, x0 + 2.3, z0 + 0.42, x0 + 2.4, z1 - 0.42, 1.5, 1.62, STEEL, METAL)
    u = ups["k3_lift"]                                                                                                          # a scissor lift at the table's rack end, on a bracket off the frame
    w.box(u, x0 - 0.02, z0 + 0.1, x0 + 0.44, z1 - 0.1, 0.82, 0.86, YEL, PAINT)
    w.beam(u, (x0 + 0.02, 0.1, z1 - 0.13), (x0 + 0.42, 0.8, z1 - 0.13), 0.05, STEEL, METAL)
    w.beam(u, (x0 + 0.42, 0.1, z1 - 0.13), (x0 + 0.02, 0.8, z1 - 0.13), 0.05, STEEL, METAL)
    x0, z0, x1, z1 = HUT
    u = ups["r1_aerial"]
    w.cyl(u, x0 + 0.4, z0 + 0.4, 2.54, 0.028, 2.6, STEEL, METAL, segs=8)
    for y, L in ((4.5, 0.5), (4.75, 0.42), (5.0, 0.34)):
        w.box(u, x0 + 0.4 - L, z0 + 0.39, x0 + 0.4 + L, z0 + 0.41, y, y + 0.02, STEEL, METAL, jitter=0.0)
    for a, b in ((-0.5, 0.9), (0.9, -0.1)):
        w.beam(u, (x0 + 0.4, 4.2, z0 + 0.4), (x0 + 0.4 + a, 2.55, z0 + 0.4 + b), 0.012, STEEL)
    u = ups["r2_horns"]
    w.cyl(u, x1 - 0.12, z1 - 0.12, 2.54, 0.03, 0.8, STEEL, METAL, segs=8)
    for s in (-1, 1):
        for k in range(4):
            a = x1 - 0.12 + s * (0.06 + k * 0.09)
            w.xcyl(u, min(a, a + s * 0.09), max(a, a + s * 0.09), 3.24, z1 - 0.12, 0.05 + k * 0.038, CREAM, PAINT, segs=16)
    u = ups["r3_set"]                                                                                                           # the second set, on the window's shelf outside a flap
    w.box(u, x0 - 0.22, -9.9, x0 - 0.03, -9.4, 0.98, 1.02, WOOD, PAINT)
    w.box(u, x0 - 0.2, -9.86, x0 - 0.05, -9.46, 1.02, 1.26, "#6b7a70", PAINT, bevel=0.01)
    w.xcyl(u, x0 - 0.215, x0 - 0.2, 1.15, -9.72, 0.06, DARK, METAL, segs=14)
    u = ups["s1_fans"]
    for x in (48.6, 51.4):
        for k in (-0.3, 0.3):
            w.zcyl(u, x + k, 0.95, -8.73, -8.66, 0.24, DARK, METAL, segs=18)
            w.zcyl(u, x + k, 0.95, -8.66, -8.64, 0.19, STEEL, METAL, segs=6)
    for part in (base, roof, kit, hut, sub, *ups.values()):
        part.to_object(mats, parent=r)

    meta = {
        "kind": "building", "budget_kib": 390,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.02, "grain": 0.35,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    meta["renders"] = shots("depot_hd", mats, meta, [("", ()), ("_inside", ("dp_roof",))], GREEN_D)
    return r, meta
