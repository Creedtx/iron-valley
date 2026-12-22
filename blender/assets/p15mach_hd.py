"""Plant 2's last machines, HD (Level 15, build 0.66; plans/level15_plan.png, approved 22 Dec 2026).

The track bench (links laid out along a roller bed, a press that drives the pins), the turret jig (a turntable that brings every
seam to the man), the tank stand with its two platforms, the stands where hulls, turrets and tracks wait, the racks, and the
research office's desks with the works' first desktop computers. The game places every plant 2 model at world (-44, 90).

Nodes: tb_base, tb_ram (an empty: the pin press's ram, up and down), tb_drum (an empty: the drum that winds the finished track,
turns about z), tb_lamp; tj_base, tj_table (an empty: turns about y, carries the turret), tj_boom (an empty: the welder's boom,
turns about y), tj_lamp; ts_base (rails, chocks, platforms, steps), ts_lamp; st_hulls, st_turrets, rk_tracks, rk_beamsT,
rk_turret; ds_desks, ds_screens (five lit screens), ds_reelL, ds_reelR (empties: the tape reels, turn about z), ds_board (the
board with the four paths; its face is the game's). Anchors: tb_track, tj_turret, ts_tank, ds_face.
"""
import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(-44.0, 90.0)
STEEL, DARK, BLACK, GREEN, GREEN_D, YEL, RED, WHITE, BLUE, CREAM, WOOD, WOOD_D, GREY, ORG, RUBBER = "#9aa0a4", "#2b2e30", "#1d1f22", "#4f6e5a", "#33503f", "#e3a61e", "#b3261e", "#e6e6e0", "#34586f", "#ddd5c0", "#a8794a", "#7a5a3a", "#8f9494", "#d9641e", "#26282a"


def zring(p, x, y, z, r_out, r_in, width, col, mat=PAINT, **kw):
    """a ring standing up, facing south"""
    a, b = w.W(x, z)
    p.ring((a, b, y), r_out, r_in, width, col, mat, axis="Y", **kw)


def rail(p, x0, z0, x1, z1, y0, y1, col=YEL):
    """a handrail along x or z: posts, a top bar and a knee bar"""
    n = max(1, round((abs(x1 - x0) + abs(z1 - z0)) / 1.2))
    for i in range(n + 1):
        x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
        w.box(p, x - 0.022, z - 0.022, x + 0.022, z + 0.022, y0, y1, col, PAINT, jitter=0.0)
    for y in (y1, (y0 + y1) / 2):
        w.box(p, min(x0, x1) - 0.022, min(z0, z1) - 0.022, max(x0, x1) + 0.022, max(z0, z1) + 0.022, y - 0.02, y + 0.02, col, PAINT, jitter=0.0)


def lamp(r, mats, nme, x, z, y):
    g = HDPart(nme, seed=7590)
    w.cyl(g, x, z, y, 0.06, 0.13, "lamp", LAMP, segs=12)
    g.to_object(mats, parent=r)


def build(mats):
    mats = flag_materials(mats)
    r = root("p15mach_hd")
    # ============================================================================ the track bench
    p = HDPart("tb_base", seed=7501)
    x0, z0, x1, z1 = -39.8, 116.4, -34.8, 118.8
    for z in (117.0, 118.2):                                                                             # the bed: two channels on legs, rollers between them
        w.box(p, x0 + 0.1, z - 0.06, x1 - 1.0, z + 0.06, 0.56, 0.78, BLUE, PAINT, bevel=0.015)
        for x in np.arange(x0 + 0.3, x1 - 1.0, 1.0):
            w.box(p, x - 0.06, z - 0.06, x + 0.06, z + 0.06, 0.03, 0.56, BLUE, PAINT)
            w.box(p, x - 0.12, z - 0.1, x + 0.12, z + 0.1, 0.03, 0.06, DARK, METAL)
    for x in np.arange(x0 + 0.22, x1 - 1.05, 0.21):
        w.zcyl(p, x, 0.75, 117.06, 118.14, 0.055, STEEL, METAL, segs=12)
    for z in (116.62, 118.58):                                                                            # the pin press: a yellow portal over the bed
        w.box(p, -37.55, z - 0.14, -37.05, z + 0.14, 0.03, 2.1, YEL, PAINT, bevel=0.025)
        w.box(p, -37.65, z - 0.2, -36.95, z + 0.2, 0.03, 0.1, DARK, METAL)
    w.box(p, -37.6, 116.44, -37.0, 118.76, 2.1, 2.5, YEL, PAINT, bevel=0.03)
    for k in range(6):
        w.box(p, -37.0, 116.6 + k * 0.36, -36.994, 116.78 + k * 0.36, 2.16, 2.44, BLACK, PAINT, jitter=0.0)
    w.cyl(p, -37.3, 117.6, 2.5, 0.2, 0.55, BLUE, PAINT, segs=20)
    w.cyl(p, -37.3, 117.6, 3.05, 0.22, 0.05, DARK, METAL, segs=20)
    w.box(p, -39.7, 118.86 - 0.42, -39.2, 118.86 - 0.1, 0.03, 0.95, GREY, PAINT, bevel=0.02)                      # its desk, on the men's side
    for q, c in enumerate((RED, "#3f8f4a", YEL)):
        w.cyl(p, -39.58 + q * 0.13, 118.6, 0.95, 0.026, 0.03, c, PAINT, segs=8)
    w.tube(p, [(-37.5, 2.3, 118.7), (-38.2, 1.9, 118.72), (-39.0, 1.1, 118.66), (-39.4, 0.9, 118.6)], 0.022, BLACK, PAINT, segs=7)
    for z in (116.72, 118.48):                                                                              # the drum's two bearings at the bed's end
        w.box(p, -35.55, z - 0.07, -35.15, z + 0.07, 0.03, 0.86, BLUE, PAINT, bevel=0.02)
    w.box(p, -35.0, 117.2, -34.8, 118.0, 0.03, 0.62, GREEN_D, PAINT, bevel=0.02)
    for k in range(5):                                                                                      # trays of pins and pads along the back
        w.box(p, -39.5 + k * 0.42, 116.44, -39.14 + k * 0.42, 116.8, 0.84, 0.98, GREEN if k % 2 else GREY, PAINT, bevel=0.008)
        w.box(p, -39.47 + k * 0.42, 116.47, -39.17 + k * 0.42, 116.77, 0.95, 0.985, "#6b6f70", METAL, jitter=0.1)
    w.box(p, -39.6, 116.42, -37.7, 116.84, 0.78, 0.84, WOOD_D, PAINT)
    for x in (-39.5, -37.8):
        w.box(p, x - 0.04, 116.5, x + 0.04, 116.58, 0.03, 0.78, GREEN_D, PAINT)
    p.to_object(mats, parent=r)
    e = anchor("tb_ram", w.B(-37.3, 2.1, 117.6), r)
    p = HDPart("tb_ram_m", seed=7502)
    w.cyl(p, -37.3, 117.6, 1.3, 0.075, 0.9, STEEL, METAL, segs=16)
    w.box(p, -37.5, 117.1, -37.1, 118.1, 1.18, 1.32, GREY, METAL, bevel=0.02)
    for z in (117.2, 117.6, 118.0):
        w.cyl(p, -37.3, z, 1.08, 0.035, 0.1, STEEL, METAL, segs=10)
    w.under(p, mats, e, (-37.3, 2.1, 117.6))
    e = anchor("tb_drum", w.B(-35.35, 0.86, 117.6), r)
    p = HDPart("tb_drum_m", seed=7503)
    w.zcyl(p, -35.35, 0.86, 116.8, 118.4, 0.07, STEEL, METAL, segs=14)
    for z in (117.3, 117.9):
        zring(p, -35.35, 0.86, z, 0.34, 0.27, 0.06, YEL, PAINT, segs=24)
        for k in range(4):
            a = k * np.pi / 2
            w.beam(p, (-35.35, 0.86, z), (-35.35 + np.cos(a) * 0.3, 0.86 + np.sin(a) * 0.3, z), 0.045, YEL, PAINT)
    w.under(p, mats, e, (-35.35, 0.86, 117.6))
    lamp(r, mats, "tb_lamp", -37.3, 118.6, 2.5)
    # ============================================================================ the turret jig
    p = HDPart("tj_base", seed=7510)
    cx, cz = -26.0, 117.7
    w.box(p, -28.1, 116.3, -23.9, 119.1, 0.03, 0.07, "#4a4c4d", METAL, jitter=0.02)
    w.cyl(p, cx, cz, 0.07, 0.95, 0.16, GREEN_D, PAINT, segs=36)
    w.cyl(p, cx, cz, 0.23, 0.5, 0.2, DARK, METAL, segs=26)
    w.box(p, cx + 0.8, cz - 0.24, cx + 1.4, cz + 0.24, 0.07, 0.42, BLUE, PAINT, bevel=0.03)                          # the drive
    for x in (-27.7, -24.3):                                                                                    # two posts carry the welding screens and a curtain rail
        w.box(p, x - 0.05, 116.4, x + 0.05, 116.5, 0.07, 2.3, YEL, PAINT)
    w.box(p, -27.7, 116.42, -24.3, 116.48, 2.24, 2.3, YEL, PAINT)
    for k in range(9):
        w.box(p, -27.6 + k * 0.36, 116.43, -27.28 + k * 0.36, 116.46, 0.45, 2.24, "#a84a26" if k % 2 else "#b55530", PAINT, jitter=0.03)
    w.cyl(p, -24.2, 118.7, 0.07, 0.09, 2.5, YEL, PAINT, segs=14)                                                   # the boom's mast
    w.box(p, -28.05, 118.5, -27.55, 119.05, 0.07, 0.95, RED, PAINT, bevel=0.03)                                      # the welding set and its two bottles
    w.box(p, -28.0, 119.05, -27.6, 119.06, 0.55, 0.85, "#e9e4d2", PAINT, jitter=0.0)
    for x, c in ((-27.95, "#5b6f8a"), (-27.68, "#3b3f42")):
        w.cyl(p, x, 118.3, 0.07, 0.1, 1.15, c, PAINT, segs=14)
        w.cyl(p, x, 118.3, 1.22, 0.05, 0.1, "#c8a24a", METAL, segs=10)
    p.to_object(mats, parent=r)
    e = anchor("tj_table", w.B(cx, 0.43, cz), r)
    p = HDPart("tj_table_m", seed=7511)
    w.cyl(p, cx, cz, 0.43, 0.92, 0.08, STEEL, METAL, segs=40)
    for k in range(8):
        a = k * np.pi / 4
        w.beam(p, (cx + np.cos(a) * 0.2, 0.515, cz + np.sin(a) * 0.2), (cx + np.cos(a) * 0.86, 0.515, cz + np.sin(a) * 0.86), 0.03, DARK, METAL)
        if k % 2:
            w.box(p, cx + np.cos(a) * 0.78 - 0.07, cz + np.sin(a) * 0.78 - 0.07, cx + np.cos(a) * 0.78 + 0.07, cz + np.sin(a) * 0.78 + 0.07, 0.51, 0.66, YEL, PAINT, bevel=0.01)
    w.under(p, mats, e, (cx, 0.43, cz))
    e = anchor("tj_boom", w.B(-24.2, 2.4, 118.7), r)
    p = HDPart("tj_boom_m", seed=7512)
    w.box(p, -25.7, 118.65, -24.1, 118.75, 2.36, 2.46, YEL, PAINT, bevel=0.015)
    w.beam(p, (-24.2, 2.1, 118.7), (-24.9, 2.38, 118.7), 0.05, YEL, PAINT)
    w.box(p, -25.0, 118.56, -24.7, 118.84, 2.46, 2.68, ORG, PAINT, bevel=0.02)
    w.tube(p, [(-24.9, 2.5, 118.7), (-25.6, 2.44, 118.7), (-25.72, 1.9, 118.7), (-25.66, 1.5, 118.68)], 0.02, BLACK, PAINT, segs=7)
    w.under(p, mats, e, (-24.2, 2.4, 118.7))
    lamp(r, mats, "tj_lamp", -27.7, 116.45, 2.3)
    # ============================================================================ the tank stand: two runways, chocks, a platform each side
    p = HDPart("ts_base", seed=7520)
    for x in (-10.66, -8.34):
        w.box(p, x - 0.3, 113.9, x + 0.3, 119.9, 0.03, 0.075, STEEL, METAL, jitter=0.02)
        for k in range(14):
            w.box(p, x - 0.28, 114.05 + k * 0.42, x + 0.28, 114.09 + k * 0.42, 0.075, 0.09, "#b4b9bb", METAL, jitter=0.0)
    for s, x in ((-1, -11.62), (1, -7.38)):
        a, b = sorted((x - 0.34, x + 0.34))
        w.box(p, a, 114.5, b, 119.3, 0.52, 0.58, WOOD, PAINT, jitter=0.05)
        for z in np.arange(114.6, 119.4, 1.15):
            w.box(p, a + 0.02, z - 0.03, a + 0.08, z + 0.03, 0.03, 0.52, YEL, PAINT, jitter=0.0)
            w.box(p, b - 0.08, z - 0.03, b - 0.02, z + 0.03, 0.03, 0.52, YEL, PAINT, jitter=0.0)
        w.box(p, a, 114.5, b, 114.54, 0.42, 0.52, YEL, PAINT, jitter=0.0)
        w.box(p, a, 119.26, b, 119.3, 0.42, 0.52, YEL, PAINT, jitter=0.0)
        for i, y in enumerate((0.18, 0.36)):
            w.box(p, a + 0.05, 119.32 + (1 - i) * 0.24, b - 0.05, 119.56 + (1 - i) * 0.24, y - 0.04, y, WOOD, PAINT)
        rail(p, x + s * 0.32, 114.52, x + s * 0.32, 119.28, 0.58, 1.5)
    p.to_object(mats, parent=r)
    lamp(r, mats, "ts_lamp", -7.06, 114.52, 1.52)
    # ============================================================================ where the big pieces wait
    p = HDPart("st_hulls", seed=7530)
    for z in (117.2, 118.9):
        w.box(p, -17.4, z - 0.07, -14.9, z + 0.07, 0.03, 0.4, WOOD_D, PAINT, bevel=0.02)
    p.to_object(mats, parent=r)
    p = HDPart("st_turrets", seed=7531)
    for z in (117.4, 119.5):
        w.cyl(p, -13.98, z, 0.03, 0.62, 0.3, YEL, PAINT, segs=8)
        w.cyl(p, -13.98, z, 0.33, 0.52, 0.03, RUBBER, PAINT, segs=20)
    p.to_object(mats, parent=r)
    p = HDPart("rk_tracks", seed=7532)                                                                       # rolls of track stand between stout posts
    for z in (118.0, 119.2, 120.4, 121.6):
        for x in (-33.7, -31.95):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 1.15, GREEN_D, PAINT)
        w.box(p, -33.7, z - 0.04, -31.95, z + 0.04, 0.03, 0.12, GREEN_D, PAINT)
        w.box(p, -33.7, z - 0.03, -31.95, z + 0.03, 1.05, 1.13, YEL, PAINT)
    p.to_object(mats, parent=r)
    p = HDPart("rk_beamsT", seed=7533)
    for x in (-38.9, -37.4, -35.9):
        w.box(p, x - 0.06, 114.05, x + 0.06, 114.75, 0.36, 0.46, YEL, PAINT)
        for z in (114.08, 114.72):
            w.box(p, x - 0.06, z - 0.04, x + 0.06, z + 0.04, 0.03, 0.95, YEL, PAINT)
    p.to_object(mats, parent=r)
    p = HDPart("rk_turret", seed=7534)
    for z in (111.5, 112.8, 114.1):
        for x in (-30.1, -28.7):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 1.5, GREEN_D, PAINT)
        for y in (0.5, 1.05):
            w.box(p, -30.1, z - 0.04, -28.7, z + 0.04, y - 0.08, y, GREEN_D, PAINT)
    w.box(p, -30.1, 111.5, -28.7, 114.1, 1.05, 1.09, WOOD, PAINT)
    p.to_object(mats, parent=r)
    # ============================================================================ the research office
    p = HDPart("ds_desks", seed=7540)
    g = HDPart("ds_screens", seed=7541)
    for i, x in enumerate((-6.1, -4.25, -2.4, -0.55)):
        w.box(p, x - 0.85, 80.42, x + 0.85, 81.18, 0.7, 0.745, "#c9a878", PAINT, bevel=0.01)
        for a in (-0.78, 0.5):
            w.box(p, x + a, 80.5, x + a + 0.28, 81.1, 0.04, 0.7, "#8d8f8c", PAINT, bevel=0.01)
        for k in range(3):
            w.box(p, x + 0.52, 81.1, x + 0.76, 81.108, 0.12 + k * 0.19, 0.28 + k * 0.19, "#a5a7a3", PAINT, jitter=0.0)
        w.box(p, x - 0.32, 80.5, x + 0.2, 80.92, 0.745, 0.89, CREAM, PAINT, bevel=0.015)                                  # a computer: box, tube, keys, all in cream
        w.box(p, x - 0.28, 80.48, x + 0.16, 80.86, 0.89, 1.26, CREAM, PAINT, bevel=0.03)
        w.box(p, x - 0.23, 80.86, x + 0.11, 80.868, 0.93, 1.21, "#33363a", PAINT, jitter=0.0)
        w.box(g, x - 0.2, 80.868, x + 0.08, 80.873, 0.96, 1.18, "lamp", LAMP)
        w.box(p, x - 0.3, 80.96, x + 0.18, 81.13, 0.745, 0.775, "#bdb6a2", PAINT, bevel=0.006)
        for a in range(4):
            w.box(p, x - 0.27, 80.975 + a * 0.036, x + 0.15, 81.0 + a * 0.036, 0.775, 0.785, "#4d4a44", PAINT, jitter=0.0)
        w.box(p, x + 0.32, 80.6, x + 0.62, 80.95, 0.745, 0.765 + i * 0.02, "#efece0", PAINT, rot=(0, 0, 8 - i * 6))            # paper, a mug, a telephone
        w.cyl(p, x - 0.6, 80.7 + i * 0.05, 0.745, 0.04, 0.09, (RED, BLUE, WHITE, GREEN)[i], PAINT, segs=12)
        if i % 2:
            w.box(p, x - 0.74, 80.9, x - 0.5, 81.1, 0.745, 0.82, BLACK, PAINT, bevel=0.02)
            w.box(p, x - 0.76, 80.94, x - 0.48, 81.0, 0.82, 0.86, BLACK, PAINT, bevel=0.012)
        w.cyl(p, x, 81.62, 0.04, 0.24, 0.04, DARK, METAL, segs=14)                                                           # chairs on a post
        w.cyl(p, x, 81.62, 0.08, 0.03, 0.36, STEEL, METAL, segs=10)
        w.box(p, x - 0.22, 81.4, x + 0.22, 81.84, 0.44, 0.52, ORG, PAINT, bevel=0.03)
        w.box(p, x - 0.2, 81.84, x + 0.2, 81.9, 0.6, 0.94, ORG, PAINT, bevel=0.02)
        w.box(p, x - 0.03, 81.86, x + 0.03, 81.9, 0.46, 0.62, STEEL, METAL)
    w.box(p, -7.3, 78.5, -5.7, 79.1, 0.04, 1.85, "#c4c8c6", PAINT, bevel=0.02)                                               # the shared machine: two tape cabinets and a printer
    w.box(p, -7.24, 79.1, -6.54, 79.108, 0.9, 1.75, "#23272a", PAINT, jitter=0.0)
    w.box(p, -6.46, 79.1, -5.76, 79.108, 0.9, 1.75, "#23272a", PAINT, jitter=0.0)
    w.box(p, -7.3, 79.1, -5.7, 79.11, 0.78, 0.86, BLUE, PAINT, jitter=0.0)
    for k in range(10):
        w.box(p, -7.18 + k * 0.14, 79.11, -7.1 + k * 0.14, 79.116, 0.5, 0.56, (RED, YEL, "#3f8f4a")[k % 3], PAINT, jitter=0.0)
    w.box(p, -5.4, 78.5, -4.4, 79.05, 0.04, 0.82, "#c4c8c6", PAINT, bevel=0.02)
    w.box(p, -5.32, 78.56, -4.48, 78.98, 0.82, 0.98, CREAM, PAINT, bevel=0.02)
    w.box(p, -5.2, 78.98, -4.6, 79.2, 0.82, 0.835, "#efece0", PAINT, jitter=0.0)
    w.box(p, -5.2, 79.2, -4.6, 79.212, 0.1, 0.835, "#efece0", PAINT, jitter=0.02)
    p.to_object(mats, parent=r)
    g.to_object(mats, parent=r)
    for nme, x in (("ds_reelL", -6.89), ("ds_reelR", -6.11)):
        e = anchor(nme, w.B(x, 1.42, 79.13), r)
        p = HDPart(nme + "_m", seed=7542)
        zring(p, x, 1.42, 79.13, 0.24, 0.1, 0.03, "#8a4a2c", PAINT, segs=24)
        zring(p, x, 1.42, 79.13, 0.1, 0.03, 0.036, WHITE, PAINT, segs=18)
        for k in range(3):
            a = k * 2 * np.pi / 3
            w.box(p, x + np.cos(a) * 0.15 - 0.02, 79.144, x + np.cos(a) * 0.15 + 0.02, 79.148, 1.42 + np.sin(a) * 0.15 - 0.02, 1.42 + np.sin(a) * 0.15 + 0.02, WHITE, PAINT, jitter=0.0)
        w.under(p, mats, e, (x, 1.42, 79.13))
    p = HDPart("ds_board", seed=7543)                                                                                      # the board on the east half of the north wall
    w.box(p, -3.1, 78.26, 0.7, 78.32, 2.5 - 1.42, 2.5 + 0.34, WOOD_D, PAINT)
    w.box(p, -3.02, 78.32, 0.62, 78.335, 2.5 - 1.34, 2.5 + 0.26, "#f1efe6", PAINT, jitter=0.0)
    w.box(p, -2.6, 78.32, 0.2, 78.42, 1.04, 1.08, STEEL, METAL)
    p.to_object(mats, parent=r)
    for nme, at in (("tb_track", (-38.4, 0.84, 117.6)), ("tj_turret", (cx, 0.52, cz)), ("ts_tank", (-9.5, 0.08, 116.9)), ("ds_face", (-1.2, 1.96, 78.34))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "machine", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.25,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 64, "px-normal": 512, "q-normal": 64}},
            "before_export": flags}
    meta["renders"] = shots("p15mach_hd", mats, meta, [("", ())], ORG)
    return r, meta
