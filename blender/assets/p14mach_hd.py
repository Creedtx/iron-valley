"""Plant 2's new machines, HD (Level 14, build 0.65; plans/level14_plan.png, approved 22 Dec 2026).

The plate mill (a roller table, a two-high stand and a shear, one beam in, two hot plates out), the robot weld cell (a fixture
that turns the Tarn's hull, a mesh fence with a light at its gate, the technician's panel), the welding robot itself as jointed
pieces, the battery bank, the racks, and the recovery tractor that stands by for every crossing of the ford. The game places
every plant 2 model at world (-44, 90).

Nodes: pm_base, pm_top, pm_bot (empties: the rolls, turn about z), pm_screw (an empty: up and down), pm_lampG, pm_lampR; wc_base
(fixture stands and floor plate), wc_fence, wc_panel, wc_lampG, wc_lampR, wc_cradle (an empty: the hull's cradle, turns about x);
bk_bank, bk_lamp; rk_plates, rk_beams, rk_weld; tr_body, tr_hook (an empty: the winch's hook). Clones, each round its own
empty and hung one in the other by the game: rb_foot (on the floor), rb_waist (turns about y, its shoulder 0.62 up), rb_arm (0.95
long, along +x from the shoulder), rb_fore (0.8 long, along +x from the elbow), rb_torch (at the wrist, points along +x).
Anchors: pm_in, pm_out, pm_hot, wc_hull, wc_r1, wc_r2, tr_seat, tr_smoke.
"""
import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(-44.0, 90.0)
STEEL, DARK, BLACK, GREEN, GREEN_D, YEL, RED, WHITE, BLUE, CREAM, WOOD, WOOD_D, GREY, ORG = "#9aa0a4", "#2b2e30", "#1d1f22", "#4f6e5a", "#33503f", "#e3a61e", "#b3261e", "#e6e6e0", "#34586f", "#ddd5c0", "#a8794a", "#6d4c30", "#7b8080", "#d9641e"


def roller_table(p, x0, x1, z0, z1, y=0.74, step=0.27, col=BLUE):
    for z in (z0, z1):
        w.box(p, x0, z - 0.05, x1, z + 0.05, y - 0.2, y - 0.02, col, PAINT)
        for x in np.arange(x0 + 0.15, x1, 1.05):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.0, y - 0.2, col, PAINT, jitter=0.02)
    for x in np.arange(x0 + 0.16, x1 - 0.05, step):
        w.zcyl(p, x, y - 0.03, z0 + 0.05, z1 - 0.05, 0.05, STEEL, METAL, segs=10)


def robot(r, mats, ox, oz):
    """the welding robot in five jointed pieces, each modelled round its own joint; they lie side by side in the file"""
    e = anchor("rb_foot", w.B(ox, 0, oz), r)
    p = HDPart("rb_foot_m", seed=7401)
    w.box(p, ox - 0.42, oz - 0.42, ox + 0.42, oz + 0.42, 0.0, 0.05, DARK, METAL, bevel=0.01)
    w.cyl(p, ox, oz, 0.05, 0.3, 0.24, GREY, PAINT, segs=22, radius2=0.25)
    for k in range(6):
        a = k * np.pi / 3
        w.cyl(p, ox + np.cos(a) * 0.35, oz + np.sin(a) * 0.35, 0.05, 0.025, 0.035, STEEL, METAL, segs=6)
    w.under(p, mats, e, (ox, 0, oz))
    ox += 1.2
    e = anchor("rb_waist", w.B(ox, 0.29, oz), r)
    p = HDPart("rb_waist_m", seed=7402)
    w.cyl(p, ox, oz, 0.29, 0.27, 0.12, DARK, METAL, segs=22)
    w.box(p, ox - 0.24, oz - 0.2, ox + 0.18, oz + 0.2, 0.41, 0.72, ORG, PAINT, bevel=0.05)
    for s in (-1, 1):
        w.box(p, ox - 0.13, oz + s * 0.2, ox + 0.13, oz + s * 0.12, 0.7, 1.02, ORG, PAINT, bevel=0.04)
        w.zcyl(p, ox, 0.91, oz + s * 0.2, oz + s * 0.25, 0.12, DARK, METAL, segs=18)
    w.box(p, ox - 0.44, oz - 0.13, ox - 0.24, oz + 0.13, 0.48, 0.7, DARK, METAL, bevel=0.02)                   # the motor on its back
    w.under(p, mats, e, (ox, 0.29, oz))
    ox += 1.2
    e = anchor("rb_arm", w.B(ox, 0.91, oz), r)
    p = HDPart("rb_arm_m", seed=7403)
    w.zcyl(p, ox, 0.91, oz - 0.115, oz + 0.115, 0.14, ORG, PAINT, segs=20)
    w.box(p, ox - 0.05, oz - 0.085, ox + 0.95, oz + 0.085, 0.82, 1.0, ORG, PAINT, bevel=0.03)
    w.zcyl(p, ox + 0.95, 0.91, oz - 0.13, oz + 0.13, 0.12, DARK, METAL, segs=18)
    w.box(p, ox - 0.42, oz - 0.1, ox - 0.12, oz + 0.1, 0.8, 1.02, DARK, METAL, bevel=0.03)                     # the balance weight
    w.tube(p, [(ox + 0.05, 1.02, oz + 0.05), (ox + 0.5, 1.1, oz + 0.05), (ox + 0.92, 1.05, oz + 0.05)], 0.022, BLACK, PAINT, segs=7)
    w.under(p, mats, e, (ox, 0.91, oz))
    ox += 1.8
    e = anchor("rb_fore", w.B(ox, 0.91, oz), r)
    p = HDPart("rb_fore_m", seed=7404)
    w.box(p, ox - 0.16, oz - 0.12, ox + 0.2, oz + 0.12, 0.8, 1.06, ORG, PAINT, bevel=0.03)
    w.xcyl(p, ox + 0.2, ox + 0.72, 0.93, oz, 0.075, ORG, PAINT, segs=16)
    w.xcyl(p, ox + 0.72, ox + 0.82, 0.93, oz, 0.06, DARK, METAL, segs=14)
    w.box(p, ox - 0.34, oz - 0.09, ox - 0.16, oz + 0.09, 0.84, 1.02, DARK, METAL, bevel=0.02)
    w.tube(p, [(ox - 0.1, 1.08, oz), (ox + 0.3, 1.14, oz), (ox + 0.74, 1.03, oz)], 0.02, BLACK, PAINT, segs=7)
    w.under(p, mats, e, (ox, 0.91, oz))
    ox += 1.4
    e = anchor("rb_torch", w.B(ox, 0.93, oz), r)
    p = HDPart("rb_torch_m", seed=7405)
    w.zcyl(p, ox, 0.93, oz - 0.06, oz + 0.06, 0.055, STEEL, METAL, segs=14)
    w.box(p, ox, oz - 0.03, ox + 0.12, oz + 0.03, 0.9, 0.96, DARK, METAL)
    w.xcyl(p, ox + 0.12, ox + 0.3, 0.93, oz, 0.025, "#c98f4a", METAL, segs=10)
    w.xcyl(p, ox + 0.3, ox + 0.35, 0.93, oz, 0.014, STEEL, METAL, segs=8)
    w.under(p, mats, e, (ox, 0.93, oz))


def build(mats):
    mats = flag_materials(mats)
    r = root("p14mach_hd")
    # ============================================================================ the plate mill: table, stand, table, shear
    p = HDPart("pm_base", seed=7410)
    z0, z1 = 98.75, 100.1
    roller_table(p, -23.5, -21.05, z0, z1)
    roller_table(p, -19.85, -15.9, z0, z1)
    for z in (z0 - 0.12, z1 + 0.12):                                                                  # the two housings: windowed castings
        a, b = z - 0.17, z + 0.17
        w.box(p, -21.05, a, -20.72, b, 0.0, 2.35, GREEN, PAINT, bevel=0.03)
        w.box(p, -20.18, a, -19.85, b, 0.0, 2.35, GREEN, PAINT, bevel=0.03)
        w.box(p, -21.1, a, -19.8, b, 2.35, 2.72, GREEN, PAINT, bevel=0.04)
        w.box(p, -21.15, a - 0.05, -19.75, b + 0.05, 0.0, 0.16, GREEN_D, PAINT)
        w.box(p, -20.72, a + 0.03, -20.18, b - 0.03, 0.42, 0.62, STEEL, METAL)
    w.box(p, -21.0, z0 - 0.2, -19.9, z1 + 0.2, 2.72, 2.84, YEL, PAINT)                                   # the platform over them, its rail
    for x in (-20.95, -19.95):
        for z in (z0 - 0.15, 99.42, z1 + 0.15):
            w.cyl(p, x, z, 2.84, 0.02, 0.55, YEL, METAL, segs=6)
        w.beam(p, (x, 3.38, z0 - 0.15), (x, 3.38, z1 + 0.15), 0.035, YEL, PAINT)
    w.box(p, -21.0, 98.42 - 0.02, -19.9, 98.42 + 0.0, 0.1, 0.12, DARK, METAL)
    w.zcyl(p, -20.45, 0.95, 97.9 + 0.55, 98.5, 0.1, STEEL, METAL, segs=12)                                 # drive: motor, gear case, two spindles, behind the mill
    w.box(p, -21.3, 98.42 - 0.0, -21.12, 98.6, 0.0, 0.9, GREEN_D, PAINT)
    w.box(p, -23.4, 100.32, -21.6, 100.74, 0.0, 0.95, GREEN_D, PAINT, bevel=0.03)                          # its power pack, along the south side
    w.xcyl(p, -23.2, -22.5, 1.15, 100.53, 0.19, BLUE, PAINT, segs=18)
    for k in range(6):
        w.xcyl(p, -23.1 + k * 0.09, -23.07 + k * 0.09, 1.15, 100.53, 0.21, BLUE, PAINT, segs=16)
    w.box(p, -22.3, 100.36, -21.7, 100.7, 0.95, 1.25, GREY, PAINT, bevel=0.02)
    for z in (z0 - 0.02, z1 + 0.02):                                                                     # the shear, a portal half way along the run-out
        w.box(p, -18.0, z - 0.1, -17.6, z + 0.1, 0.0, 1.75, YEL, PAINT, bevel=0.02)
    w.box(p, -18.05, z0 - 0.12, -17.55, z1 + 0.12, 1.75, 2.05, YEL, PAINT, bevel=0.03)
    w.box(p, -17.9, z0 + 0.12, -17.7, z1 - 0.12, 1.1, 1.5, STEEL, METAL)
    for z in (99.05, 99.8):
        w.cyl(p, -17.8, z, 1.5, 0.05, 0.3, STEEL, METAL, segs=10)
    for k in range(5):                                                                                 # hazard stripes on the shear's beam
        w.box(p, -17.54, 98.72 + k * 0.3, -17.535, 98.86 + k * 0.3, 1.78, 2.02, BLACK, PAINT, jitter=0.0)
    for x in (-21.0, -17.8):                                                                              # two desks for the operators, on the south side
        w.box(p, x - 0.3, 100.42, x + 0.3, 100.72, 0.0, 0.95, GREY, PAINT, bevel=0.02)
        w.beam(p, (x - 0.28, 1.0, 100.57), (x + 0.28, 1.0, 100.57), 0.12, "#8f9494", PAINT)
        for q, c in enumerate((RED, "#3f8f4a", YEL)):
            w.cyl(p, x - 0.18 + q * 0.18, 100.6, 1.06, 0.03, 0.03, c, PAINT, segs=8)
    p.to_object(mats, parent=r)
    for nme, y in (("pm_top", 1.02), ("pm_bot", 0.5)):
        e = anchor(nme, w.B(-20.45, y, 99.42), r)
        p = HDPart(nme + "_m", seed=7411)
        w.zcyl(p, -20.45, y, 98.85, 100.0, 0.25, STEEL, METAL, segs=28)
        for z in (98.7, 100.14):
            w.zcyl(p, -20.45, y, z - 0.13, z + 0.13, 0.13, "#7d8386", METAL, segs=18)
        for z in (98.86, 99.99):
            w.box(p, -20.47, z - 0.012, -20.43, z + 0.012, y + 0.05, y + 0.2, DARK, METAL, jitter=0.0)
        w.under(p, mats, e, (-20.45, y, 99.42))
    e = anchor("pm_screw", w.B(-20.45, 1.6, 99.42), r)
    p = HDPart("pm_screw_m", seed=7412)
    for z in (98.63, 100.21):
        w.cyl(p, -20.45, z, 1.2, 0.09, 1.2, STEEL, METAL, segs=14)
        w.box(p, -20.68, z - 0.14, -20.22, z + 0.14, 1.12, 1.32, GREY, METAL, bevel=0.02)
    w.under(p, mats, e, (-20.45, 1.6, 99.42))
    for nme, x, c in (("pm_lampG", -20.7, "lamp"), ("pm_lampR", -20.2, "lamp")):
        g = HDPart(nme, seed=7413)
        w.cyl(g, x, 100.3, 2.84, 0.07, 0.16, c, LAMP, segs=12)
        g.to_object(mats, parent=r)
    # ============================================================================ the robot weld cell
    p = HDPart("wc_base", seed=7420)
    w.box(p, -4.7, 97.9, 1.1, 101.3, 0.03, 0.06, "#4a4c4d", METAL, jitter=0.02)
    for x in (-4.55, 0.55):                                                                             # head and tail stock: they hold the hull and turn it
        w.box(p, x - 0.2, 99.05, x + 0.2, 100.15, 0.06, 0.95, BLUE, PAINT, bevel=0.03)
        w.xcyl(p, x - 0.22, x + 0.22, 0.95, 99.6, 0.32, GREY, METAL, segs=22)
    w.box(p, -4.92, 99.2, -4.75, 100.0, 0.06, 0.8, DARK, METAL, bevel=0.02)
    for x in (-3.6, -0.4):                                                                              # two bottles of gas and the wire drums by each robot
        w.cyl(p, x - 0.55, 98.0, 0.06, 0.11, 1.15, "#5b6f8a", PAINT, segs=14)
        w.cyl(p, x - 0.55, 98.0, 1.21, 0.05, 0.1, "#c8a24a", METAL, segs=10)
        w.cyl(p, x + 0.55, 98.02, 0.06, 0.17, 0.4, "#b98a4a", PAINT, segs=16)
    p.to_object(mats, parent=r)
    e = anchor("wc_cradle", w.B(-2.0, 0.95, 99.6), r)
    p = HDPart("wc_cradle_m", seed=7421)
    for x in (-4.28, 0.28):
        w.xcyl(p, x - 0.05, x + 0.05, 0.95, 99.6, 0.42, YEL, PAINT, segs=22)
        w.box(p, min(x, x * 0.9 + (-2.0) * 0.1), 98.98, max(x, x * 0.9 + (-2.0) * 0.1), 100.22, 0.6, 0.72, YEL, PAINT)
    for z in (99.05, 100.15):
        w.box(p, -4.25, z - 0.06, 0.25, z + 0.06, 0.56, 0.68, YEL, PAINT)
    w.under(p, mats, e, (-2.0, 0.95, 99.6))
    p = HDPart("wc_fence", seed=7422)
    x0, z0, x1, z1 = -5.0, 97.6, 1.4, 101.6
    posts = [(x, z) for x in np.linspace(x0, x1, 5) for z in (z0, z1)] + [(x, z) for x in (x0, x1) for z in np.linspace(z0, z1, 4)[1:-1]]
    for x, z in posts:
        w.box(p, x - 0.035, z - 0.035, x + 0.035, z + 0.035, 0.03, 1.55, YEL, PAINT, jitter=0.0)
    for z in (z0, z1):
        xs = np.linspace(x0, x1, 5)
        for a, b in zip(xs[:-1], xs[1:]):
            for y in (0.16, 0.86, 1.52):
                w.box(p, a, z - 0.018, b, z + 0.018, y - 0.018, y + 0.018, DARK, METAL, jitter=0.0)
            for q in np.linspace(a, b, 11)[1:-1]:
                w.box(p, q - 0.006, z - 0.006, q + 0.006, z + 0.006, 0.16, 1.52, DARK, METAL, jitter=0.0)
    for x in (x0, x1):
        zs = np.linspace(z0, z1, 4)
        for a, b in zip(zs[:-1], zs[1:]):
            for y in (0.16, 0.86, 1.52):
                w.box(p, x - 0.018, a, x + 0.018, b, y - 0.018, y + 0.018, DARK, METAL, jitter=0.0)
            for q in np.linspace(a, b, 9)[1:-1]:
                w.box(p, x - 0.006, q - 0.006, x + 0.006, q + 0.006, 0.16, 1.52, DARK, METAL, jitter=0.0)
    p.to_object(mats, parent=r)
    p = HDPart("wc_panel", seed=7423)                                                                        # the technician's cabinet: dials, a small green screen, a board of lamps
    w.box(p, 1.48, 99.0, 1.84, 100.2, 0.03, 1.12, CREAM, PAINT, bevel=0.02)
    w.box(p, 1.48, 99.0, 1.7, 100.2, 1.12, 1.78, CREAM, PAINT, bevel=0.02)
    w.box(p, 1.7, 99.12, 1.715, 99.52, 1.3, 1.64, "#0f2b1c", PAINT, jitter=0.0)
    for k in range(4):
        w.box(p, 1.715, 99.16, 1.718, 99.3 + (k * 7 % 4) * 0.05, 1.56 - k * 0.07, 1.58 - k * 0.07, "#7dd08a", PAINT, jitter=0.0)
    for k in range(3):
        for j in range(4):
            w.xcyl(p, 1.7, 1.72, 1.36 + k * 0.12, 99.66 + j * 0.13, 0.028, (RED, YEL, "#3f8f4a", WHITE)[(k + j) % 4], PAINT, segs=8)
    w.box(p, 1.7, 99.1, 1.96, 100.1, 1.08, 1.13, GREY, METAL)
    w.cyl(p, 1.88, 99.95, 1.13, 0.05, 0.05, RED, PAINT, segs=12)
    p.to_object(mats, parent=r)
    for nme, z in (("wc_lampG", 97.95), ("wc_lampR", 97.75)):
        g = HDPart(nme, seed=7424)
        w.cyl(g, 1.4, z, 1.56, 0.06, 0.14, "lamp", LAMP, segs=12)
        g.to_object(mats, parent=r)
    robot(r, mats, -3.6, 104.9)
    # ============================================================================ the battery bank: three shelves of glass cells
    p = HDPart("bk_bank", seed=7430)
    for x in (-64.02, -62.68):
        for z in (83.0, 84.6, 86.2):
            w.box(p, x - 0.035, z - 0.035, x + 0.035, z + 0.035, 0.03, 1.5, GREEN_D, PAINT)
    for lv, y in enumerate((0.35, 0.95)):
        w.box(p, -64.02, 83.0, -62.68, 86.2, y - 0.06, y, WOOD_D, PAINT)
        for i in range(4):
            for j in range(9):
                x, z = -63.84 + i * 0.33, 83.2 + j * 0.35
                w.box(p, x - 0.13, z - 0.14, x + 0.13, z + 0.14, y, y + 0.3, "#8fa9a4" if (i + j) % 5 else "#7d9893", PAINT, jitter=0.03)
                w.box(p, x - 0.13, z - 0.14, x + 0.13, z + 0.14, y + 0.3, y + 0.33, BLACK, PAINT, jitter=0.0)
                w.cyl(p, x - 0.07, z, y + 0.33, 0.018, 0.04, RED if j % 2 else "#8f9593", METAL, segs=6)
        for i in range(4):
            x = -63.84 + i * 0.33
            w.beam(p, (x - 0.07, y + 0.38, 83.2), (x - 0.07, y + 0.38, 86.0), 0.022, "#b87333", METAL)
    w.box(p, -61.0, 82.86, -60.2, 83.05, 0.5, 1.75, GREY, PAINT, bevel=0.02)                                    # the charger on the north wall
    w.box(p, -60.9, 83.05, -60.3, 83.07, 1.25, 1.6, "#e9e4d2", PAINT, jitter=0.0)
    p.to_object(mats, parent=r)
    g = HDPart("bk_lamp", seed=7431)
    w.cyl(g, -60.6, 82.98, 1.76, 0.05, 0.1, "lamp", LAMP, segs=10)
    g.to_object(mats, parent=r)
    # ============================================================================ racks: plates off the mill, beams at it, plates at the cell
    p = HDPart("rk_plates", seed=7440)
    for x in (-14.7, -13.55, -12.4):
        for z in (98.7, 100.5):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 0.85, GREEN_D, PAINT)
        w.box(p, x - 0.05, 98.65, x + 0.05, 100.55, 0.2, 0.3, GREEN_D, PAINT)
    p.to_object(mats, parent=r)
    p = HDPart("rk_beams", seed=7441)
    for x in (-22.1, -20.6, -19.1):
        w.box(p, x - 0.06, 96.25, x + 0.06, 96.95, 0.36, 0.46, YEL, PAINT)
        for z in (96.28, 96.92):
            w.box(p, x - 0.06, z - 0.04, x + 0.06, z + 0.04, 0.03, 0.95, YEL, PAINT)
    p.to_object(mats, parent=r)
    p = HDPart("rk_weld", seed=7442)
    for z in (97.55, 98.8, 100.05):
        for x in (-7.5, -6.5):
            w.box(p, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.03, 0.85, GREEN_D, PAINT)
        w.box(p, -7.55, z - 0.05, -6.45, z + 0.05, 0.2, 0.3, GREEN_D, PAINT)
    p.to_object(mats, parent=r)
    # ============================================================================ the recovery tractor: a crawler with a winch, its nose to the river (north)
    p = HDPart("tr_body", seed=7450)
    x, z = 8.0, 64.0
    for s in (-1, 1):
        cx = x + s * 0.92
        w.box(p, cx - 0.2, z - 1.0, cx + 0.2, z + 1.0, 0.1, 0.7, BLACK, PAINT, bevel=0.22)                       # the tracks
        for k in range(11):
            q = z - 0.98 + k * 0.196
            w.box(p, cx - 0.23, q - 0.035, cx + 0.23, q + 0.035, 0.66, 0.73, "#3a3d40", METAL, jitter=0.02)
            w.box(p, cx - 0.23, q - 0.035, cx + 0.23, q + 0.035, 0.0, 0.1, "#3a3d40", METAL, jitter=0.02)
        for k in range(4):
            w.xcyl(p, cx + s * 0.2 - 0.03, cx + s * 0.2 + 0.03, 0.36, z - 0.62 + k * 0.42, 0.17, YEL, PAINT, segs=14)
    w.box(p, x - 0.68, z - 1.0, x + 0.68, z + 1.05, 0.4, 0.8, YEL, PAINT, bevel=0.03)
    w.box(p, x - 0.42, z - 1.08, x + 0.42, z + 0.1, 0.8, 1.42, YEL, PAINT, bevel=0.04)                            # bonnet, radiator, stack
    for k in range(6):
        w.box(p, x - 0.34, z - 1.1, x + 0.34, z - 1.08, 0.86 + k * 0.09, 0.9 + k * 0.09, BLACK, PAINT, jitter=0.0)
    w.cyl(p, x + 0.2, z - 0.55, 1.42, 0.045, 0.55, DARK, METAL, segs=10)
    w.box(p, x - 0.62, z + 0.2, x + 0.62, z + 0.95, 0.8, 0.98, DARK, METAL)
    w.box(p, x - 0.3, z + 0.35, x + 0.3, z + 0.8, 0.98, 1.1, "#5a3a2a", PAINT, bevel=0.03)                           # seat and its back, levers, a roof on four posts
    w.box(p, x - 0.3, z + 0.74, x + 0.3, z + 0.84, 1.1, 1.5, "#5a3a2a", PAINT, bevel=0.03)
    for s in (-0.12, 0.12):
        w.beam(p, (x + s, 0.95, z + 0.18), (x + s, 1.38, z + 0.26), 0.03, STEEL, METAL)
    for a in (-0.6, 0.6):
        for b in (0.12, 1.0):
            w.box(p, x + a - 0.03, z + b - 0.03, x + a + 0.03, z + b + 0.03, 0.8, 2.12, YEL, PAINT, jitter=0.0)
    w.box(p, x - 0.72, z + 0.02, x + 0.72, z + 1.1, 2.12, 2.18, YEL, PAINT, bevel=0.02)
    w.xcyl(p, x - 0.42, x + 0.42, 0.72, z - 1.2, 0.17, "#8a6a45", METAL, segs=18)                                     # the winch drum at the nose, full of cable
    for s in (-0.46, 0.46):
        w.xcyl(p, x + s - 0.03, x + s + 0.03, 0.72, z - 1.2, 0.25, RED, PAINT, segs=18)
    p.to_object(mats, parent=r)
    e = anchor("tr_hook", w.B(x, 0.62, z - 1.42), r)
    p = HDPart("tr_hook_m", seed=7451)
    w.ring(p, x, 0.62, z - 1.46, 0.09, 0.05, 0.05, RED, METAL, segs=14)
    w.beam(p, (x, 0.66, z - 1.2), (x, 0.62, z - 1.4), 0.025, STEEL, METAL)
    w.under(p, mats, e, (x, 0.62, z - 1.42))
    for nme, at in (("pm_in", (-23.2, 0.8, 99.42)), ("pm_out", (-16.4, 0.8, 99.42)), ("pm_hot", (-19.0, 0.8, 99.42)), ("wc_hull", (-2.0, 0.6, 99.6)), ("wc_r1", (-3.6, 0.06, 98.35)), ("wc_r2", (-0.4, 0.06, 98.35)), ("tr_seat", (8.0, 1.1, 64.55)), ("tr_smoke", (8.2, 1.98, 63.45))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "machine", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.35, "normal_radius": 0.012, "grain": 0.25,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 64, "px-normal": 512, "q-normal": 64}},
            "before_export": flags}
    meta["renders"] = shots("p14mach_hd", mats, meta, [("", ())], ORG)
    return r, meta
