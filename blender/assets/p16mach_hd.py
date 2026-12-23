"""The airfield's machines and goods, HD (Level 16, build 0.67; plans/level16_airfield.png, approved 22 Dec 2026).

What the aircraft are made with: the jet engine bench, the airframe jig (built once, set twice), the avionics bench, the jet test
stand; what they are made of: the Wend jet engine, rolled-up sheet stacks, a rotor set, an avionics set; and what moves them: the
tow tractor and its bar. The game places the fixed pieces at world (160, 0); the loose ones lie round their own origins, in a row
south of everything (z 60), and are cloned from there.

Nodes, fixed: jb_base, jb_fan (an empty: turns the engine on the bench about x), jb_lamp; ab_base, ab_screen, ab_lamp; tc_base
(the test stand); rs_jets, rs_parts, rs_sheets, rs_aero (racks).
Loose: jig_base (origin: the middle of the bay), jig_gantry (an empty: the drilling bridge over the airframe, slides along x),
jig_lamp; we_engine (the Wend jet, along x, 1.9 long, lying on y 0), we_stand (its cradle, 0.5 high); al_pack (a pack of twelve
aluminium sheets, 2.4 x 1.2), ro_set (three blades and a hub in a crate), av_set (a box of instruments); tg_body (the tow
tractor, nose to +x), tg_wheels, tg_bar (an empty at its hook: the tow bar, 1.7 long, back along -x).
Anchors: jb_eng, ab_set, tc_eng, tg_seat, tg_hook.
"""
import numpy as np

from ivlib.aero import Body
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(160.0, 0.0)
STEEL, DARK, BLACK, GREEN, GREEN_D, YEL, RED, WHITE, BLUE, CREAM, WOOD, WOOD_D, GREY, ALU, COPPER, BURNT = "#9aa0a4", "#2b2e30", "#1d1f22", "#4f6e5a", "#33503f", "#e3a61e", "#b3261e", "#e6e6e0", "#34586f", "#ddd5c0", "#a8794a", "#7a5a3a", "#87908f", "#c3c9cc", "#b0683e", "#6d6660"
PI = np.pi
LOOSE = {"jig": (120.0, 60.0), "we": (132.0, 60.0), "al": (138.0, 60.0), "ro": (144.0, 60.0), "av": (149.0, 60.0), "tg": (155.0, 60.0)}


class At(World):
    """a world whose zero is a point of the airfield's: a loose piece is written round (0, 0)"""
    def __init__(self, x, z):
        super().__init__(w.ox - x, w.oz - z)


def rail(o, p, x0, z0, x1, z1, y0, y1, col=YEL, step=1.2):
    n = max(1, round((abs(x1 - x0) + abs(z1 - z0)) / step))
    for i in range(n + 1):
        x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
        o.box(p, x - 0.022, z - 0.022, x + 0.022, z + 0.022, y0, y1, col, PAINT, jitter=0.0)
    for y in (y1, (y0 + y1) / 2):
        o.box(p, min(x0, x1) - 0.022, min(z0, z1) - 0.022, max(x0, x1) + 0.022, max(z0, z1) + 0.022, y - 0.02, y + 0.02, col, PAINT, jitter=0.0)


def jet(o, p, x=0.0, y=0.0, z=0.0):
    """the Wend jet engine along x, its fan to +x: 1.9 long, 0.62 across, its lowest point at y"""
    c = y + 0.32
    b = Body(o, [(x - 0.95, c, 0.15, 0.15, 0.15), (x - 0.62, c, 0.2, 0.2, 0.2), (x - 0.3, c, 0.24, 0.24, 0.24), (x + 0.0, c, 0.21, 0.21, 0.21), (x + 0.4, c, 0.23, 0.23, 0.23), (x + 0.62, c, 0.3, 0.3, 0.3), (x + 0.95, c, 0.31, 0.31, 0.31)], n=22)
    if z:
        f = b.f
        b.f = lambda q: np.array([*f(q)[:5], z])
    b.skin(p, x - 0.95, x - 0.3, BURNT, METAL, m=5)
    b.skin(p, x - 0.3, x + 0.4, ALU, METAL, m=5)
    b.skin(p, x + 0.4, x + 0.95, STEEL, METAL, m=4)
    b.skin(p, x + 0.94, x + 0.93, BLACK, PAINT, m=1, grow=-0.02, caps=(True, False))
    o.xcyl(p, x - 0.945, x - 0.93, c, z, 0.12, BLACK, PAINT, segs=16)
    for k in range(16):                                                                                        # the fan, seen in the mouth, and its hub
        a = k * PI / 8
        o.beam(p, (x + 0.93, c + np.cos(a) * 0.07, z + np.sin(a) * 0.07), (x + 0.93, c + np.cos(a) * 0.27, z + np.sin(a) * 0.27), 0.022, ALU, METAL)
    o.xcyl(p, x + 0.9, x + 1.0, c, z, 0.075, RED, PAINT, segs=14)
    for q in (-0.62, -0.3, 0.02, 0.4, 0.62, 0.94):
        b.band(p, x + q, 0.03, DARK, METAL, grow=0.012)
    for a in (0.5, 1.2, 1.9, 2.6, 4.4, 5.4):                                                                     # pipes along the casing
        o.tube(p, b.line(x - 0.55, x + 0.55, a, 0.03, 8), 0.012, COPPER if a < 2 else STEEL, METAL, segs=5)
    o.box(p, x - 0.12, z - 0.12, x + 0.24, z + 0.12, c + 0.2, c + 0.33, GREEN_D, PAINT, bevel=0.02)                      # the gearbox on top
    o.cyl(p, x + 0.3, z + 0.06, c + 0.22, 0.05, 0.12, DARK, METAL, segs=10)


def cradle(o, p, x, z, h=0.5, col=YEL):
    for s in (-1, 1):
        o.box(p, x - 0.8, z + s * 0.3 - 0.03, x + 0.8, z + s * 0.3 + 0.03, 0.03, 0.1, col, PAINT)
        for q in (-0.5, 0.5):
            o.box(p, x + q - 0.035, z + s * 0.3 - 0.035, x + q + 0.035, z + s * 0.3 + 0.035, 0.03, h + 0.18, col, PAINT)
    for q in (-0.5, 0.5):
        o.box(p, x + q - 0.035, z - 0.3, x + q + 0.035, z + 0.3, h - 0.1, h - 0.02, col, PAINT)


def build(mats):
    mats = flag_materials(mats)
    r = root("p16mach_hd")
    # ============================================================================ the jet engine bench: a roll-over frame, a crane arm, trays of blades
    p = HDPart("jb_base", seed=8601)
    x0, z0, x1, z1 = 105.6, -2.8, 111.2, -0.6
    w.box(p, x0 + 0.1, z0 + 0.15, x1 - 0.1, z1 - 0.15, 0.03, 0.1, DARK, METAL, jitter=0.02)
    for x in (106.9, 109.7):                                                                                      # two trunnion posts, the engine turns between them
        w.box(p, x - 0.16, -2.05, x + 0.16, -1.35, 0.1, 1.05, BLUE, PAINT, bevel=0.04)
        w.box(p, x - 0.26, -2.25, x + 0.26, -1.15, 0.1, 0.24, BLUE, PAINT, bevel=0.03)
        w.xcyl(p, x - 0.2, x + 0.2, 1.05, -1.7, 0.16, YEL, PAINT, segs=20)
    w.box(p, 110.2, -2.5, 111.0, -0.9, 0.1, 0.9, GREEN, PAINT, bevel=0.03)                                            # the control desk at the east end
    w.box(p, 110.3, -2.4, 110.9, -1.7, 0.9, 1.45, GREEN_D, PAINT, bevel=0.03)
    for k in range(3):
        w.zcyl(p, 110.45 + k * 0.16, 1.2, -1.7, -1.685, 0.06, WHITE, PAINT, segs=14)
    for k, c in enumerate((RED, "#3f8f4a", YEL, BLACK)):
        w.cyl(p, 110.4 + k * 0.14, -1.2, 0.9, 0.026, 0.03, c, PAINT, segs=8)
    for k in range(4):                                                                                             # trays: blades in rows, bolts, copper pipes
        x = 105.8 + (k % 2) * 0.42
        z = -2.62 + (k // 2) * 0.9
        w.box(p, x - 0.12, z, x + 0.26, z + 0.7, 0.72, 0.8, GREY, PAINT, bevel=0.01)
        for q in range(6):
            if k == 1:
                w.box(p, x - 0.06, z + 0.06 + q * 0.1, x + 0.2, z + 0.1 + q * 0.1, 0.8, 0.86, ALU, METAL)
            elif k == 2:
                w.cyl(p, x + 0.0 + 0.1 * (q % 2), z + 0.1 + q * 0.09, 0.8, 0.03, 0.05, DARK, METAL, segs=8)
            else:
                w.beam(p, (x - 0.04, 0.84, z + 0.08 + q * 0.1), (x + 0.18, 0.84, z + 0.08 + q * 0.1), 0.024, COPPER if k else STEEL, METAL)
    for x in (105.75, 106.4):
        for z in (-2.55, -0.95):
            w.box(p, x - 0.03, z - 0.03, x + 0.03, z + 0.03, 0.1, 0.72, GREEN_D, PAINT)
    w.cyl(p, 108.3, -2.62, 0.1, 0.09, 2.6, YEL, PAINT, segs=16)                                                          # the swinging arm with its chain hoist
    w.box(p, 108.22, -2.66, 108.38, -0.9, 2.6, 2.76, YEL, PAINT, bevel=0.02)
    w.beam(p, (108.3, 2.05, -2.6), (108.3, 2.62, -1.7), 0.07, YEL, PAINT)
    w.box(p, 108.18, -1.82, 108.42, -1.56, 2.36, 2.6, RED, PAINT, bevel=0.03)
    w.cyl(p, 108.3, -1.7, 1.62, 0.012, 0.76, STEEL, METAL, segs=5)
    p.to_object(mats, parent=r)
    e = anchor("jb_fan", w.B(108.3, 1.05, -1.7), r)
    p = HDPart("jb_eng_m", seed=8602)
    jet(w, p, 108.3, 0.73, -1.7)
    for x in (107.14, 109.46):
        w.xcyl(p, x - 0.03, x + 0.03, 1.05, -1.7, 0.2, YEL, PAINT, segs=20)
    w.under(p, mats, e, (108.3, 1.05, -1.7))
    g = HDPart("jb_lamp", seed=8603)
    w.cyl(g, 110.6, -2.1, 1.45, 0.06, 0.13, "lamp", LAMP, segs=12)
    g.to_object(mats, parent=r)
    # ============================================================================ the avionics bench: white, a lens lamp, a test rack with dials
    p = HDPart("ab_base", seed=8610)
    x0, z0, x1, z1 = 160.4, -15.8, 165.4, -14.8
    w.box(p, x0, z0, x1, z1, 0.86, 0.94, "#d9d2bd", PAINT, bevel=0.012)
    for x in (x0 + 0.1, 162.2, 163.6, x1 - 0.1):
        w.box(p, x - 0.04, z0 + 0.08, x + 0.04, z1 - 0.08, 0.03, 0.86, GREY, PAINT)
    w.box(p, 162.24, z0 + 0.1, 163.56, z1 - 0.15, 0.2, 0.84, GREY, PAINT, bevel=0.01)
    for k in range(3):
        w.box(p, 162.3, z1 - 0.15, 163.5, z1 - 0.135, 0.26 + k * 0.2, 0.42 + k * 0.2, CREAM, PAINT)
    w.box(p, x0 + 0.1, z0 + 0.02, 162.6, z0 + 0.4, 0.94, 1.75, GREEN_D, PAINT, bevel=0.02)                                   # the test rack
    for i in range(6):
        for j in range(2):
            w.zcyl(p, x0 + 0.32 + i * 0.35, 1.15 + j * 0.34, z0 + 0.4, z0 + 0.415, 0.11, WHITE, PAINT, segs=16)
            w.zcyl(p, x0 + 0.32 + i * 0.35, 1.15 + j * 0.34, z0 + 0.4, z0 + 0.42, 0.02, BLACK, PAINT, segs=8)
    for k in range(8):
        w.cyl(p, x0 + 0.24 + k * 0.26, z0 + 0.42, 0.98, 0.018, 0.03, RED if k % 3 == 0 else BLACK, PAINT, segs=6)
    w.tube(p, [(163.2, 0.94, -15.6), (163.2, 1.5, -15.55), (163.0, 1.62, -15.2), (162.95, 1.5, -15.05)], 0.018, STEEL, METAL, segs=6)     # the lens lamp
    w.cyl(p, 162.95, -15.05, 1.44, 0.13, 0.05, WHITE, PAINT, segs=18)
    for k in range(4):                                                                                             # sets being wired, reels of coloured wire
        w.box(p, 163.6 + k * 0.42, -15.65, 163.94 + k * 0.42, -15.3, 0.94, 1.12, DARK if k % 2 else GREY, PAINT, bevel=0.015)
        w.xcyl(p, 163.7 + k * 0.36, 163.78 + k * 0.36, 1.0, -15.05, 0.06, (RED, BLUE, YEL, GREEN)[k], PAINT, segs=12)
    p.to_object(mats, parent=r)
    p = HDPart("ab_screen", seed=8611)
    w.box(p, 162.68, -15.74, 163.1, -15.4, 0.94, 1.3, CREAM, PAINT, bevel=0.02)
    w.box(p, 162.73, -15.4, 163.0, -15.39, 1.02, 1.24, "#6fd38a", LAMP)
    p.to_object(mats, parent=r)
    g = HDPart("ab_lamp", seed=8612)
    w.cyl(g, 165.2, -15.5, 1.12, 0.05, 0.11, "lamp", LAMP, segs=12)
    g.to_object(mats, parent=r)
    # ============================================================================ the jet test stand: a braced frame bolted down, a thrust plate, a fuel line
    p = HDPart("tc_base", seed=8620)
    w.box(p, 218.4, -14.6, 222.0, -12.0, 0.03, 0.09, DARK, METAL, jitter=0.02)
    for s in (-13.7, -12.9):
        w.box(p, 218.7, s - 0.07, 221.6, s + 0.07, 0.09, 0.26, YEL, PAINT, bevel=0.02)
        for x in (219.2, 220.4):
            w.box(p, x - 0.06, s - 0.06, x + 0.06, s + 0.06, 0.26, 0.98, YEL, PAINT)
        w.beam(p, (221.5, 0.26, s), (220.4, 0.95, s), 0.08, YEL, PAINT)
    for x in (219.2, 220.4):
        w.box(p, x - 0.05, -13.72, x + 0.05, -12.88, 0.9, 0.98, YEL, PAINT)
    w.box(p, 221.3, -13.9, 221.5, -12.7, 0.26, 1.5, BLUE, PAINT, bevel=0.03)
    w.tube(p, [(219.0, 0.1, -12.2), (219.0, 0.6, -12.3), (219.5, 1.2, -12.8), (219.8, 1.35, -13.1)], 0.035, BLACK, PAINT, segs=8)
    w.box(p, 221.55, -14.5, 221.95, -13.95, 0.09, 1.2, RED, PAINT, bevel=0.03)                                           # the extinguisher locker
    p.to_object(mats, parent=r)
    # ============================================================================ the racks
    p = HDPart("rs_sheets", seed=8630)                                                                                 # A-frames in the store: the packs lie on them, drawn by the game
    for a in (104.4, 113.4):
        for z in (-16.6, -14.4, -12.2):
            w.box(p, a + 0.05, z - 0.05, a + 2.35, z + 0.05, 0.03, 0.14, WOOD_D, PAINT)
        for x in (a + 0.02, a + 2.3):
            for z in (-16.7, -12.1):
                w.box(p, x, z - 0.04, x + 0.08, z + 0.04, 0.03, 1.9, GREEN, PAINT)
            w.box(p, x, -16.7, x + 0.08, -12.1, 1.82, 1.9, GREEN, PAINT)
    p.to_object(mats, parent=r)

    def shelf(p, x0, z0, x1, z1, hs=(0.12, 0.72), col=GREEN, step=1.7):
        n = max(1, round((x1 - x0) / step))
        for i in range(n + 1):
            x = x0 + 0.04 + (x1 - x0 - 0.08) * i / n
            for z in (z0 + 0.04, z1 - 0.04):
                w.box(p, x - 0.035, z - 0.035, x + 0.035, z + 0.035, 0.03, hs[-1] + 0.55, col, PAINT)
        for y in hs:
            w.box(p, x0, z0, x1, z1, y - 0.05, y, WOOD if y > 0.3 else WOOD_D, PAINT, jitter=0.03)
            w.box(p, x0, z1 - 0.03, x1, z1, y - 0.09, y + 0.02, YEL, PAINT, jitter=0.0)
    p = HDPart("rs_parts", seed=8631)
    shelf(p, 103.4, -5.8, 106.8, -5.0)
    p.to_object(mats, parent=r)
    p = HDPart("rs_jets", seed=8632)                                                                                   # three cradles where finished jets wait: two in front, the third behind
    for x, z in ((114.9, 1.05), (114.9, 1.72), (114.9, 2.4)):
        cradle(w, p, x, z, 0.32, GREEN)
    p.to_object(mats, parent=r)
    p = HDPart("rs_aero", seed=8633)
    shelf(p, 124.0, -15.8, 134.0, -14.4, hs=(0.12,))
    shelf(p, 142.0, -15.8, 152.0, -14.4, hs=(0.12, 0.86))
    p.to_object(mats, parent=r)
    # ============================================================================ the loose pieces, each round its own origin
    o = At(*LOOSE["jig"])                                                                                              # the airframe jig: 8.4 x 8.0, open to the south
    e = anchor("jig_o", o.B(0, 0, 0), r)
    p = HDPart("jig_base", seed=8640)
    for s in (-1, 1):
        o.box(p, -4.1, s * 3.75 - 0.09, 4.1, s * 3.75 + 0.09, 0.031, 0.075, STEEL, METAL)                                    # the gantry's rails in the floor
    for x in (-2.6, 2.2):                                                                                          # two saddles that hold the airframe: low, on wheels, out of the wheels' way
        for s in (-1, 1):
            o.box(p, x - 0.12, s * 0.62 - 0.07, x + 0.12, s * 0.62 + 0.07, 0.05, 0.62, YEL, PAINT, bevel=0.015)
        o.box(p, x - 0.14, -0.7, x + 0.14, 0.7, 0.62, 0.74, YEL, PAINT, bevel=0.015)
        for s in (-1, 1):
            o.box(p, x - 0.1, s * 0.42 - 0.08, x + 0.1, s * 0.42 + 0.08, 0.74, 0.84, BLACK, PAINT, bevel=0.02)
    for s in (-1, 1):                                                                                              # a work platform along each side, with steps
        for a, b in ((-3.6, -1.9), (1.9, 3.6)):
            o.box(p, a, s * 3.0 - 0.32, b, s * 3.0 + 0.32, 0.5, 0.56, STEEL, METAL, jitter=0.02)
            for x in (a + 0.06, b - 0.06):
                for z in (s * 3.0 - 0.27, s * 3.0 + 0.27):
                    o.box(p, x - 0.03, z - 0.03, x + 0.03, z + 0.03, 0.03, 0.5, BLUE, PAINT)
            rail(o, p, a, s * 3.3, b, s * 3.3, 0.56, 1.45, YEL, step=0.85)
            c = a - 0.2 if a < 0 else b + 0.2
            o.box(p, c - 0.18, s * 3.0 - 0.26, c + 0.18, s * 3.0 + 0.26, 0.24, 0.29, STEEL, METAL)
    o.box(p, -4.1, -3.4, -3.75, -1.0, 0.03, 1.5, BLUE, PAINT, bevel=0.02)                                              # the board with the drawings and the tools
    o.box(p, -3.75, -3.3, -3.735, -1.1, 0.75, 1.42, CREAM, PAINT)
    for k in range(7):
        o.box(p, -3.735, -3.2 + k * 0.29, -3.72, -3.05 + k * 0.29, 0.85 + 0.1 * (k % 2), 1.28, (STEEL, RED, DARK)[k % 3], METAL if k % 3 != 1 else PAINT)
    p.to_object(mats, pivot=o.B(0, 0, 0), parent=e).location = (0, 0, 0)
    ge = anchor("jig_gantry", o.B(-3.2, 0, 0), r)
    p = HDPart("jig_gantry_m", seed=8641)
    for s in (-1, 1):
        o.box(p, -3.45, s * 3.75 - 0.16, -2.95, s * 3.75 + 0.16, 0.08, 0.3, DARK, METAL, bevel=0.02)
        o.box(p, -3.32, s * 3.75 - 0.1, -3.08, s * 3.75 + 0.1, 0.3, 3.3, YEL, PAINT, bevel=0.02)
        for k in range(4):
            o.box(p, -3.326, s * 3.75 - 0.106, -3.074, s * 3.75 + 0.106, 0.4 + k * 0.36, 0.58 + k * 0.36, BLACK, PAINT, jitter=0.0)
    o.box(p, -3.36, -3.9, -3.04, 3.9, 3.3, 3.62, YEL, PAINT, bevel=0.03)
    for z in (-1.9, 0.0, 1.9):                                                                                     # three riveting heads hang from it
        o.box(p, -3.42, z - 0.18, -2.98, z + 0.18, 2.98, 3.3, BLUE, PAINT, bevel=0.03)
        o.cyl(p, -3.2, z, 2.72, 0.035, 0.28, STEEL, METAL, segs=10)
        o.cyl(p, -3.2, z, 2.66, 0.06, 0.08, DARK, METAL, segs=10)
    o.tube(p, [(-3.2, 3.62, -3.6), (-3.2, 3.8, -2.4), (-3.2, 3.64, -1.2), (-3.2, 3.8, 0.4), (-3.2, 3.64, 1.8)], 0.03, BLACK, PAINT, segs=7)
    o.under(p, mats, ge, (-3.2, 0, 0))
    g = HDPart("jig_lamp", seed=8642)
    o.cyl(g, -3.92, -2.2, 1.5, 0.06, 0.13, "lamp", LAMP, segs=12)
    o.under(g, mats, anchor("jig_lampO", o.B(0, 0, 0), r), (0, 0, 0))
    o = At(*LOOSE["we"])
    e = anchor("we_engine", o.B(0, 0, 0), r)
    p = HDPart("we_engine_m", seed=8650)
    jet(o, p)
    o.under(p, mats, e, (0, 0, 0))
    o = At(*LOOSE["al"])
    e = anchor("al_pack", o.B(0, 0, 0), r)
    p = HDPart("al_pack_m", seed=8651)
    for k in range(4):
        o.box(p, -1.2 + 0.012 * (k % 2), -0.6 + 0.01 * (k % 3), 1.2 - 0.01 * (k % 3), 0.6 - 0.012 * (k % 2), 0.08 + k * 0.035, 0.108 + k * 0.035, ALU, METAL, jitter=0.03)
    for x in (-0.8, 0.0, 0.8):
        o.box(p, x - 0.05, -0.6, x + 0.05, 0.6, 0.0, 0.08, WOOD_D, PAINT)
    for x in (-0.6, 0.6):
        o.box(p, x - 0.015, -0.606, x + 0.015, 0.606, 0.215, 0.222, BLUE, PAINT)
    o.under(p, mats, e, (0, 0, 0))
    o = At(*LOOSE["ro"])
    e = anchor("ro_set", o.B(0, 0, 0), r)
    p = HDPart("ro_set_m", seed=8652)
    for z in (-0.26, 0.26):
        o.box(p, -1.0, z - 0.02, 1.0, z + 0.02, 0.0, 0.3, WOOD, PAINT, jitter=0.04)
    for x in (-0.98, 0.98):
        o.box(p, x - 0.02, -0.26, x + 0.02, 0.26, 0.0, 0.3, WOOD, PAINT, jitter=0.04)
    o.box(p, -0.98, -0.25, 0.98, 0.25, 0.02, 0.06, WOOD_D, PAINT)
    for k in (-0.14, 0.0, 0.14):
        o.box(p, -0.9, k - 0.055, 0.86, k + 0.055, 0.24, 0.27, "#3c4144", PAINT, bevel=0.006)
        o.box(p, 0.7, k - 0.056, 0.86, k + 0.056, 0.239, 0.272, "#d0a13a", PAINT, bevel=0.006)
    o.cyl(p, -0.72, 0, 0.27, 0.1, 0.12, STEEL, METAL, segs=16)
    o.cyl(p, -0.72, 0, 0.39, 0.05, 0.06, DARK, METAL, segs=12)
    o.under(p, mats, e, (0, 0, 0))
    o = At(*LOOSE["av"])
    e = anchor("av_set", o.B(0, 0, 0), r)
    p = HDPart("av_set_m", seed=8653)
    o.box(p, -0.24, -0.17, 0.24, 0.17, 0.0, 0.3, "#d9d2bd", PAINT, bevel=0.02)
    for k in range(3):
        o.zcyl(p, -0.14 + k * 0.14, 0.18, 0.17, 0.182, 0.05, BLACK, PAINT, segs=12)
        o.zcyl(p, -0.14 + k * 0.14, 0.18, 0.18, 0.186, 0.036, WHITE, PAINT, segs=12)
    o.tube(p, [(-0.14, 0.3, 0), (-0.1, 0.38, 0), (0.1, 0.38, 0), (0.14, 0.3, 0)], 0.012, DARK, METAL, segs=6)
    o.box(p, -0.2, 0.17, 0.2, 0.176, 0.04, 0.09, RED, PAINT)
    o.under(p, mats, e, (0, 0, 0))
    # ============================================================================ the tow tractor: low, yellow, a bench for one, a bar at its nose
    o = At(*LOOSE["tg"])
    e = anchor("tg_o", o.B(0, 0, 0), r)
    p = HDPart("tg_body", seed=8660)
    o.box(p, -1.1, -0.6, 1.1, 0.6, 0.26, 0.62, YEL, PAINT, bevel=0.06)
    o.box(p, 0.15, -0.52, 1.05, 0.52, 0.62, 0.92, YEL, PAINT, bevel=0.06)
    for k in range(5):
        o.box(p, 1.08, -0.4 + k * 0.17, 1.095, -0.3 + k * 0.17, 0.4, 0.8, BLACK, PAINT, jitter=0.0)
    o.box(p, -0.75, -0.42, -0.25, 0.42, 0.62, 0.78, BLACK, PAINT, bevel=0.04)
    o.box(p, -0.9, -0.42, -0.74, 0.42, 0.72, 1.14, BLACK, PAINT, bevel=0.04)
    o.tube(p, [(0.2, 0.85, 0), (-0.02, 1.08, 0)], 0.02, DARK, METAL, segs=6)
    bx, by, bz = o.B(-0.03, 1.1, 0)
    p.ring((bx, by, bz), 0.17, 0.14, 0.025, BLACK, PAINT, axis="X", segs=18)
    for s in (-1, 1):
        for k in range(6):                                                                                         # chequered sills: a thing that drives among aircraft must be seen
            a, b = sorted((s * 0.601, s * 0.607))
            o.box(p, -1.0 + k * 0.34, a, -0.83 + k * 0.34, b, 0.34, 0.54, BLACK, PAINT, jitter=0.0)
        o.xcyl(p, 1.09, 1.13, 0.72, s * 0.38, 0.08, "#e8e2c8", PAINT, segs=14)
    o.cyl(p, -0.95, 0.4, 0.62, 0.02, 1.35, DARK, METAL, segs=6)
    o.cyl(p, -0.95, 0.4, 1.97, 0.06, 0.1, "#d9822b", PAINT, segs=12)
    o.box(p, -1.22, -0.12, -1.08, 0.12, 0.3, 0.46, DARK, METAL, bevel=0.02)
    o.under(p, mats, e, (0, 0, 0))
    p = HDPart("tg_wheels", seed=8661)
    for x, rr in ((-0.68, 0.3), (0.72, 0.27)):
        for s in (-1, 1):
            o.zcyl(p, x, rr, s * 0.46, s * 0.68, rr, BLACK, PAINT, segs=20)
            o.zcyl(p, x, rr, s * 0.5, s * 0.69, rr * 0.55, CREAM, PAINT, segs=16)
    o.under(p, mats, anchor("tg_wheelO", o.B(0, 0, 0), r), (0, 0, 0))
    e = anchor("tg_bar", o.B(-1.2, 0.36, 0), r)
    p = HDPart("tg_bar_m", seed=8662)
    o.xcyl(p, -2.75, -1.2, 0.32, 0, 0.035, RED, PAINT, segs=10)
    for k in range(4):
        o.xcyl(p, -2.6 + k * 0.4, -2.4 + k * 0.4, 0.32, 0, 0.037, WHITE, PAINT, segs=10)
    o.box(p, -2.95, -0.14, -2.75, 0.14, 0.24, 0.4, RED, PAINT, bevel=0.02)
    for s in (-1, 1):
        o.zcyl(p, -2.0, 0.1, s * 0.14, s * 0.2, 0.1, BLACK, PAINT, segs=12)
    o.box(p, -2.03, -0.16, -1.97, 0.16, 0.1, 0.32, DARK, METAL)
    o.under(p, mats, e, (-1.2, 0.36, 0))
    tg = LOOSE["tg"]
    for nme, at in (("jb_eng", (108.3, 0.73, -1.7)), ("ab_set", (163.95, 0.95, -15.1)), ("tc_eng", (219.8, 0.98, -13.3)), ("tg_seat", (tg[0] - 0.5, 0.78, tg[1])), ("tg_hook", (tg[0] - 1.2, 0.36, tg[1]))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "machine", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.5, "normal_radius": 0.015, "grain": 0.25,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 60, "px-normal": 512, "q-normal": 60}},
            "before_export": flags}
    meta["renders"] = shots("p16mach_hd", mats, meta, [("", ())], BLUE)
    return r, meta
