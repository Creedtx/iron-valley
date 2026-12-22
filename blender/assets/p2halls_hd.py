"""Plant 2's halls, HD (Level 13, build 0.64; plans/level13_plan.png, approved 22 Dec 2026).

Row 2: the engine test cell (thick walls, a silencer stack, a blast wall with an armoured window beside it), the engine line
hall and the heavy press hall. Row 3: the vehicle hall, with a travelling hoist's rails. The brick shells of the old
brickworks' drying sheds, re-roofed in sheet with rooflights. Rectangles and doors are plans/act4_layout.json, "plant2".
The game places every plant 2 model at world (-44, 90).

Nodes: tc_door, vh_doorL, vh_doorR (empties: the door leaves, slide along x), el_ (engine line), tc_ (test cell), hp_ (heavy press), vh_ (vehicle hall), each with _base, _south, _roof (the last
two fade), tc_lamp and tc_red (the lamps over the test cell's door), vh_hoist (an empty: the hoist's bridge, moves along z),
vh_trolley (an empty under it: moves along x), vh_hook (an empty under that: moves up and down). Anchors: el_sign, tc_sign,
hp_sign, vh_sign, tc_exhaust.
"""
import numpy as np

from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, CORR, World, flag_materials, flags, shots

w = World(-44.0, 90.0)
BR, BR2, BR3, STONE, GREEN, GREEN_D, DARK, STEEL, YEL, RED, WHITE, WOOD, WOOD_D, BLUE, CONC = "#8f4c39", "#7f4333", "#945440", "#a59f92", "#4f6e5a", "#33503f", "#2b2e30", "#9aa0a4", "#e3a61e", "#b3261e", "#e6e6e0", "#a8794a", "#6d4c30", "#34586f", "#aaa59b"
ENG, CELL, PRESS, HALL = (-54.5, 94.0, -43.5, 104.2), (-64.5, 94.4, -57.6, 103.2), (-36.4, 94.0, -25.4, 104.2), (-62.5, 111.0, -46.5, 123.0)


def lamp(p, x, z, y, side=1):
    w.box(p, x - 0.09, min(z, z + side * 0.05), x + 0.09, max(z, z + side * 0.05), y, y + 0.16, DARK, METAL)
    w.box(p, x - 0.07, min(z + side * 0.05, z + side * 0.12), x + 0.07, max(z + side * 0.05, z + side * 0.12), y + 0.02, y + 0.13, "lamp", LAMP)


def trusses(p, box, h, rise, axis="x", step=2.6):
    x0, z0, x1, z1 = box
    a0, a1, b0, b1 = (x0, x1, z0, z1) if axis == "x" else (z0, z1, x0, x1)
    m = (b0 + b1) / 2

    def pt(a, y, b):
        return (a, y, b) if axis == "x" else (b, y, a)
    for a in np.arange(a0 + step / 2, a1 - 0.4, step):
        w.beam(p, pt(a, h, b0 + 0.15), pt(a, h, b1 - 0.15), 0.1, GREEN_D, PAINT)
        w.beam(p, pt(a, h, m), pt(a, h + rise * 0.92, m), 0.07, GREEN_D, PAINT)
        for q in (0.25, 0.75):
            b = b0 + (b1 - b0) * q
            w.beam(p, pt(a, h, b), pt(a, h + rise * 0.48, b), 0.06, GREEN_D, PAINT)


def guard_lines(p, box, y=0.031):
    """a yellow frame on the floor round a machine's place"""
    x0, z0, x1, z1 = box
    for a, b, c, d in ((x0, z0, x1, z0 + 0.09), (x0, z1 - 0.09, x1, z1), (x0, z0, x0 + 0.09, z1), (x1 - 0.09, z0, x1, z1)):
        w.box(p, a, b, c, d, y, y + 0.003, YEL, PAINT, jitter=0.02)


def vent(p, x, z, y):
    """a round roof ventilator"""
    w.cyl(p, x, z, y, 0.24, 0.42, "#87908f", METAL, segs=14)
    w.cyl(p, x, z, y + 0.42, 0.36, 0.1, "#87908f", METAL, segs=14, radius2=0.2)


def build(mats):
    mats = flag_materials(mats)
    r = root("p2halls_hd")
    P = {n: HDPart(n, seed=6800 + i) for i, n in enumerate(f"{a}_{b}" for a in ("el", "tc", "hp", "vh") for b in ("base", "south", "roof"))}

    # ============================================================================ the engine line hall
    h, rise = 4.1, 1.75
    H.hall(w, P["el_base"], P["el_south"], P["el_roof"], ENG, h, BR, doors=[("N", -46.6, -43.74, 3.05), ("S", -46.6, -43.74, 3.05), ("W", 101.2, 103.6, 2.5)],
           windows=[("N", a, a + 1.7, 1.5, 3.4, 3) for a in (-53.7, -51.4, -49.1)] + [("S", a, a + 1.7, 1.1, 3.4, 3) for a in (-53.7, -51.4, -49.1)] + [("W", 96.0, 97.8, 1.5, 3.4, 3), ("W", 98.4, 100.2, 1.5, 3.4, 3), ("E", 96.2, 98.0, 1.5, 3.4, 3), ("E", 99.8, 101.6, 1.5, 3.4, 3)],
           rise=rise, lights=((-53.4, -50.6), (-48.8, -46.0)))
    trusses(P["el_roof"], ENG, h, rise)
    vent(P["el_roof"], -49.8, 99.1, h + rise + 0.05)
    vent(P["el_roof"], -52.6, 99.1, h + rise + 0.05)
    p = P["el_base"]
    guard_lines(p, (-54.0, 96.9, -46.8, 100.0))
    w.box(p, -46.72, 94.3, -46.64, 103.9, 0.031, 0.034, YEL, PAINT, jitter=0.02)
    for k in range(3):                                                                           # tool boards and a bench along the north wall
        a = -53.9 + k * 1.1
        w.box(p, a, 94.24, a + 1.0, 94.72, 0.03, 0.86, WOOD, PAINT, jitter=0.03)
        w.box(p, a - 0.02, 94.24, a + 1.02, 94.76, 0.86, 0.92, WOOD_D, PAINT)
        for q in range(4):
            w.box(p, a + 0.12 + q * 0.22, 94.4 + (q % 2) * 0.1, a + 0.24 + q * 0.22, 94.56, 0.92, 0.95 + (q % 3) * 0.05, (STEEL, RED, BLUE, DARK)[q], METAL)
    lamp(P["el_south"], -47.2, ENG[3], 3.2)
    H.sliding_door(w, P["el_south"], "x", -46.6, -43.74, 3.05, ENG[3], 1, GREEN, slid=1.0, way=-1)

    # ============================================================================ the engine test cell: a brick box with walls you could hide behind
    h = 3.5
    x0, z0, x1, z1 = CELL
    H.floor(w, P["tc_base"], CELL, 0.03, "#7f7c75")
    old, H.T = H.T, 0.35
    H.wall(w, P["tc_base"], "x", x0, x1, z0, -1, h, BR2, [(-62.2, -60.0, 1.9, 3.0)])
    H.wall(w, P["tc_base"], "z", z0 + 0.35, z1 - 0.35, x0, -1, h, BR2)
    H.wall(w, P["tc_base"], "z", z0 + 0.35, z1 - 0.35, x1, 1, h, BR2, [(96.0, 97.4, 1.15, 1.85)])
    H.wall(w, P["tc_south"], "x", x0, x1, z1, 1, h, BR2, [(-62.4, -59.8, 0.0, 2.6)])
    H.window(w, P["tc_base"], "z", 96.0, 97.4, 1.15, 1.85, x1, 1, 2)
    H.window(w, P["tc_base"], "x", -62.2, -60.0, 1.9, 3.0, z0, -1, 4)
    H.T = old
    H.flat_roof(w, P["tc_roof"], CELL, h + 0.09, color="#5a5a56")
    for x in (x0 + 0.4, (x0 + x1) / 2, x1 - 0.4):                                                  # buttresses
        for z, s in ((z1, 1), (z0, -1)):
            if s == 1 and abs(x - (x0 + x1) / 2) < 1.4:
                continue
            a, b = sorted((z, z + s * 0.3))
            w.box(P["tc_south"] if s == 1 else P["tc_base"], x - 0.22, a, x + 0.22, b, 0.0, 2.7, BR2, BRICK, jitter=0.02)
            w.box(P["tc_south"] if s == 1 else P["tc_base"], x - 0.25, a - 0.02, x + 0.25, b + 0.02, 2.7, 2.8, STONE, PAINT)
    q = P["tc_roof"]                                                                                 # the silencer and stack on the roof
    w.xcyl(q, -63.2, -60.4, h + 0.75, 96.4, 0.36, "#6f6a62", METAL, segs=18)
    for x in (-62.9, -60.7):
        w.xcyl(q, x - 0.03, x + 0.03, h + 0.75, 96.4, 0.385, DARK, METAL, segs=18)
        w.box(q, x - 0.05, 96.1, x + 0.05, 96.7, h + 0.25, h + 0.5, DARK, METAL)
    w.cyl(q, -60.0, 96.4, h + 0.5, 0.2, 2.1, "#6f6a62", METAL, segs=16)
    w.cyl(q, -60.0, 96.4, h + 2.6, 0.26, 0.08, DARK, METAL, segs=16)
    w.xcyl(q, -60.4, -60.0, h + 0.75, 96.4, 0.14, "#6f6a62", METAL, segs=12)
    w.box(q, -62.6, 100.2, -59.6, 101.6, h + 0.25, h + 0.75, "#87908f", METAL, bevel=0.02)            # the air intake's louvres
    for k in range(8):
        w.box(q, -62.5 + k * 0.37, 101.6, -62.22 + k * 0.37, 101.64, h + 0.32, h + 0.68, DARK, METAL, jitter=0.0)
    p = P["tc_base"]
    for z in np.arange(z0 + 0.5, z1 - 0.6, 0.95):                                                     # sound boards inside: pegged panels
        for x, s in ((x0 + 0.35, 1), (x1 - 0.35, -1)):
            if s == -1 and 95.6 < z + 0.3 < 97.8:
                continue
            a, b = sorted((x, x + s * 0.06))
            w.box(p, a, z, b, z + 0.58, 0.5, 2.9, "#b8b09c", PAINT, jitter=0.04)
    guard_lines(p, (-62.9, 96.8, -59.5, 100.0))
    w.box(P["tc_south"], -62.4, z1 - 0.02, -62.3, z1 + 0.06, 0.0, 2.6, GREEN_D, METAL)
    lf = HDPart("tc_door_m", seed=6829)
    H.sliding_door(w, P["tc_south"], "x", -62.4, -59.8, 2.6, z1, 1, "#6b4a3a", way=-1, leaf=lf)
    e = anchor("tc_door", w.B(-61.1, 1.3, z1), r)
    w.under(lf, mats, e, (-61.1, 1.3, z1))
    for nme, x, c in (("tc_lamp", -58.9, "lamp"), ("tc_red", -58.55, "lamp")):
        g = HDPart(nme, seed=6830)
        w.box(g, x - 0.1, z1 + 0.02, x + 0.1, z1 + 0.14, 2.75, 2.95, c, LAMP)
        g.to_object(mats, parent=r)
    # the blast wall between the cell and the engine hall, its armoured window and the panel of dials beside it
    q = P["tc_base"]
    a, b, c, d = -57.0, 94.0, -56.4, 104.0
    w.box(q, a, b, c, 96.0, 0.0, 2.6, CONC, PAINT, jitter=0.02)
    w.box(q, a, 97.4, c, d, 0.0, 2.6, CONC, PAINT, jitter=0.02)
    w.box(q, a, 96.0, c, 97.4, 0.0, 1.1, CONC, PAINT)
    w.box(q, a, 96.0, c, 97.4, 1.9, 2.6, CONC, PAINT)
    w.box(q, a + 0.2, 96.0, a + 0.4, 97.4, 1.1, 1.9, "#8fb0a8", PAINT, jitter=0.0)
    for y in (1.06, 1.88):
        w.box(q, c - 0.02, 95.92, c + 0.05, 97.48, y, y + 0.08, DARK, METAL)
    for z in (95.92, 97.4):
        w.box(q, c - 0.02, z, c + 0.05, z + 0.08, 1.06, 1.96, DARK, METAL)
    w.box(q, a - 0.05, b - 0.05, c + 0.05, d + 0.05, 2.6, 2.7, STONE, PAINT)
    for k in range(5):
        w.box(q, a - 0.012, b + 0.2 + k * 2.0, a, b + 1.2 + k * 2.0, 0.2, 0.5, YEL if k % 2 else DARK, PAINT, jitter=0.0)
    w.box(q, c, 97.7, c + 0.16, 99.0, 0.9, 1.85, GREEN, METAL, bevel=0.01)
    for k in range(4):
        w.xcyl(q, c + 0.16, c + 0.18, 1.6 if k < 2 else 1.22, 98.02 + (k % 2) * 0.62, 0.14, WHITE, PAINT, segs=16)

    # ============================================================================ the heavy press hall: taller, its lantern open to the smoke
    h, rise = 4.9, 1.6
    H.hall(w, P["hp_base"], P["hp_south"], P["hp_roof"], PRESS, h, BR3, doors=[("N", -33.1, -28.7, 3.05), ("S", -28.8, -25.8, 3.05)],
           windows=[("S", a, a + 1.8, 1.1, 3.9, 3) for a in (-35.8, -33.4, -31.0)] + [("W", 96.0, 98.0, 1.4, 3.9, 3), ("W", 99.8, 101.8, 1.4, 3.9, 3), ("E", 95.2, 97.0, 1.4, 3.9, 3), ("E", 101.6, 103.2, 2.0, 3.9, 3), ("N", -35.9, -34.1, 1.8, 3.9, 3), ("N", -27.9, -26.1, 1.8, 3.9, 3)],
           rise=rise)
    trusses(P["hp_roof"], PRESS, h, rise)
    q = P["hp_roof"]
    x0, z0, x1, z1 = PRESS
    zm = (z0 + z1) / 2
    w.box(q, x0 + 1.6, zm - 0.85, x1 - 1.6, zm + 0.85, h + rise - 0.25, h + rise + 0.55, "#7a8a86", CORR, jitter=0.02)   # the lantern along the ridge
    for k in range(10):
        a = x0 + 1.75 + k * 0.76
        for s in (-1, 1):
            zz = zm + s * 0.85
            w.box(q, a, min(zz, zz + s * 0.02), a + 0.66, max(zz, zz + s * 0.02), h + rise + 0.02, h + rise + 0.45, DARK, METAL, jitter=0.0)
    w.box(q, x0 + 1.4, zm - 1.1, x1 - 1.4, zm + 1.1, h + rise + 0.55, h + rise + 0.62, "#7f8f95", CORR)
    p = P["hp_base"]
    guard_lines(p, (-34.0, 98.4, -29.2, 102.9))
    lamp(P["hp_south"], -29.3, z1, 3.2)
    for s, x in ((0, x0 + 0.45), (1, x1 - 0.45)):                                                     # crane rails on brackets along both sides
        w.box(p, x - 0.08, z0 + 0.25, x + 0.08, z1 - 0.25, 3.98, 4.14, YEL, PAINT)
        for z in np.arange(z0 + 0.9, z1, 2.05):
            w.box(p, x - 0.2, z - 0.07, x + 0.2, z + 0.07, 3.72, 3.98, GREEN_D, METAL)

    # ============================================================================ the vehicle hall: the widest, ridge north to south, its name over the big doors
    h, rise = 4.8, 2.1
    H.hall(w, P["vh_base"], P["vh_south"], P["vh_roof"], HALL, h, BR, doors=[("N", -57.7, -53.3, 3.3), ("S", -53.7, -48.3, 3.9)],
           windows=[("S", -61.8, -60.0, 1.1, 3.6, 3), ("S", -59.4, -57.6, 1.1, 3.6, 3), ("S", -57.0, -55.2, 1.1, 3.6, 3), ("N", -52.4, -50.6, 1.5, 3.7, 3), ("N", -50.0, -48.2, 1.5, 3.7, 3), ("N", -61.6, -59.8, 1.9, 3.7, 3)]
           + [("W", z, z + 1.9, 1.3, 3.7, 3) for z in (112.4, 115.0, 117.6, 120.2)] + [("E", z, z + 1.9, 1.3, 3.7, 3) for z in (115.6, 118.2, 120.6)],
           rise=rise, axis="z", lights=((112.4, 115.4), (117.2, 120.2)))
    trusses(P["vh_roof"], HALL, h, rise, axis="z", step=2.9)
    for z in (113.9, 118.7):
        vent(P["vh_roof"], -54.5, z, h + rise + 0.05)
    p = P["vh_base"]
    x0, z0, x1, z1 = HALL
    guard_lines(p, (-53.0, 113.95, -49.0, 120.7))
    w.box(p, -52.2, 114.6, -49.8, 120.0, 0.02, 0.032, "#6e6a62", PAINT, jitter=0.02)
    for x in (-51.75, -50.25):                                                                       # two wheel plates set in the floor of the build bay
        w.box(p, x - 0.3, 114.4, x + 0.3, 123.0, 0.03, 0.036, STEEL, METAL, jitter=0.02)
    for nme, a, b, way in (("vh_doorL", -53.7, -51.0, -1), ("vh_doorR", -51.0, -48.3, 1)):              # two leaves that part
        lf = HDPart(nme + "_m", seed=6843)
        H.sliding_door(w, P["vh_south"], "x", a, b, 3.9, z1, 1, GREEN, way=way, leaf=lf)
        e = anchor(nme, w.B((a + b) / 2, 1.95, z1), r)
        w.under(lf, mats, e, ((a + b) / 2, 1.95, z1))
    lamp(P["vh_south"], -54.3, z1, 3.9)
    lamp(P["vh_south"], -47.5, z1, 3.9)
    for x in (x0 + 0.42, x1 - 0.42):                                                                 # the hoist's rails
        w.box(p, x - 0.07, z0 + 0.25, x + 0.07, z1 - 0.25, 4.02, 4.2, YEL, PAINT)
        for z in np.arange(z0 + 0.9, z1, 2.02):
            w.box(p, x - 0.18, z - 0.06, x + 0.18, z + 0.06, 3.78, 4.02, GREEN_D, METAL)
    e1 = anchor("vh_hoist", w.B(-54.5, 4.2, 117.3), r)
    g = HDPart("vh_hoist_m", seed=6840)
    for dz in (-0.42, 0.42):
        w.box(g, x0 + 0.3, 117.3 + dz - 0.09, x1 - 0.3, 117.3 + dz + 0.09, 4.24, 4.52, YEL, PAINT, jitter=0.01)
    for x in (x0 + 0.42, x1 - 0.42):
        w.box(g, x - 0.16, 116.6, x + 0.16, 118.0, 4.2, 4.4, DARK, METAL)
    w.under(g, mats, e1, (-54.5, 4.2, 117.3))
    e2 = anchor("vh_trolley", (3.5, 0, 0), e1)                                                         # over the build bay (x -51)
    g = HDPart("vh_trolley_m", seed=6841)
    w.box(g, -51.42, 116.84, -50.58, 117.76, 4.52, 4.78, DARK, METAL, bevel=0.02)
    w.xcyl(g, -51.32, -50.68, 4.86, 117.3, 0.16, RED, PAINT, segs=14)
    w.under(g, mats, e2, (-51.0, 4.2, 117.3))
    e3 = anchor("vh_hook", (0, 0, -0.6), e2)
    g = HDPart("vh_hook_m", seed=6842)
    for dx in (-0.1, 0.1):
        w.box(g, -51.0 + dx - 0.012, 117.29, -51.0 + dx + 0.012, 117.31, 3.6, 4.6, DARK, METAL, jitter=0.0)
    w.box(g, -51.18, 117.18, -50.82, 117.42, 3.38, 3.62, YEL, PAINT, bevel=0.03)
    w.box(g, -51.05, 117.26, -50.95, 117.34, 3.18, 3.38, STEEL, METAL, bevel=0.02)
    w.under(g, mats, e3, (-51.0, 3.6, 117.3))
    for p_ in P.values():
        p_.to_object(mats, parent=r)
    for n_, a in (("el_sign", (-50.4, 3.78, 104.24)), ("tc_sign", (-61.1, 3.1, 103.25)), ("hp_sign", (-31.6, 4.42, 104.24)), ("vh_sign", (-54.5, 5.1, 123.05)), ("tc_exhaust", (-60.0, 6.25, 96.4))):
        anchor(n_, w.B(*a), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.03, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 66, "px-normal": 512, "q-normal": 66}},
            "before_export": flags}
    hide = tuple(f"{a}_{b}" for a in ("el", "tc", "hp", "vh") for b in ("south", "roof"))
    meta["renders"] = shots("p2halls_hd", mats, meta, [("", ()), ("_inside", hide)], BR)
    return r, meta
