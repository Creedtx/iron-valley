"""Plant 2 complete, HD (Level 15, build 0.66; plans/level15_plan.png, approved 22 Dec 2026).

The four halls that go up in 1979 on the old kiln ground and beside the drawing office: the track shop, the turret line, the big
tank hall with its two south doors, and the research office. Same family as Level 14's halls: brick dado, cream sheet, a blue
band, flat roofs. Rectangles and doors are plans/act4_layout.json, "plant2". The game places every plant 2 model at world
(-44, 90).

Nodes: tk_ (track shop), tu_ (turret line), th_ (tank hall), ro_ (research office), each with _base, _south, _roof (the last two
fade); th_doorL, th_doorR (empties: the leaves of the tank door, slide along x), th_doorC (the crane's door, slides along x).
Anchors: tk_sign, tu_sign, th_sign, ro_sign, th_hot.
"""
from assets import p14halls_hd as M
from ivlib import hall as H
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import CORR, flag_materials, flags, shots

w, BAND, DARK, STEEL, YEL, CREAM, CONC, GREEN = M.w, M.BAND, M.DARK, M.STEEL, M.YEL, M.CREAM, M.CONC, M.GREEN
TRACK, TURRET, TANK, RES = (-41.0, 111.0, -31.6, 123.0), (-30.6, 111.0, -21.4, 123.0), (-18.4, 111.0, 3.6, 123.0), (-7.6, 78.0, 2.0, 86.0)
GREY = "#87908f"


def build(mats):
    mats = flag_materials(mats)
    r = root("p15halls_hd")
    P = {n: HDPart(n, seed=7500 + i) for i, n in enumerate(f"{a}_{b}" for a in ("tk", "tu", "th", "ro") for b in ("base", "south", "roof"))}
    # ============================================================================ the track shop
    h = 4.7
    M.modern(P, "tk", TRACK, h, [("N", -39.6, -35.2, 3.2)],
             [("S", a, a + 1.9, 1.3, 3.7, 3) for a in (-40.4, -37.3, -34.2)] + [("N", -34.2, -32.4, 1.7, 3.7, 3)] + [("W", z, z + 1.8, 1.7, 3.7, 3) for z in (112.6, 116.0, 119.4)],
             ((-38.8, 113.4), (-33.8, 113.4), (-38.8, 120.6), (-33.8, 120.6)))
    H.sliding_door(w, P["tk_base"], "x", -39.6, -35.2, 3.2, TRACK[1] - 0.08, -1, BAND, slid=0.92, way=1)
    M.guard_lines(P["tk_base"], (-40.2, 116.0, -34.4, 119.0))
    M.lamp(P["tk_south"], -36.3, TRACK[3], 3.9)
    # ============================================================================ the turret line
    M.modern(P, "tu", TURRET, h, [("N", -27.4, -24.2, 3.2)],
             [("S", a, a + 1.9, 1.3, 3.7, 3) for a in (-29.9, -26.9, -23.9)] + [("N", -30.0, -28.4, 1.7, 3.7, 3)] + [("E", z, z + 1.8, 1.7, 3.7, 3) for z in (116.4, 119.6)],
             ((-28.2, 113.4), (-23.8, 113.4), (-28.2, 120.6), (-23.8, 120.6)))
    H.sliding_door(w, P["tu_base"], "x", -27.4, -24.2, 3.2, TURRET[1] - 0.08, -1, BAND, slid=0.84, way=1)
    M.guard_lines(P["tu_base"], (-28.6, 115.8, -23.4, 119.4))
    M.lamp(P["tu_south"], -25.9, TURRET[3], 3.9)
    # ============================================================================ the tank hall: taller, for the crane's boom
    h = 6.2
    M.modern(P, "th", TANK, h, [("N", -15.2, -10.8, 3.4), ("S", -12.3, -6.7, 3.9), ("S", -5.5, -0.9, 3.9)],
             [("S", -17.6, -14.6, 1.3, 4.9, 4), ("S", 0.2, 3.0, 1.3, 4.9, 4)] + [("N", a, a + 2.0, 1.7, 4.9, 3) for a in (-9.4, -6.4, -3.4, -0.4)] + [("W", z, z + 2.0, 1.7, 4.9, 3) for z in (112.6, 119.4)] + [("E", z, z + 2.0, 1.7, 4.9, 3) for z in (112.6, 116.0, 119.4)],
             tuple((x, z) for x in (-16.0, -11.5, -7.0, -2.5, 1.6) for z in (113.2, 120.8)))
    p = P["th_base"]
    M.guard_lines(p, (-12.2, 113.2, -6.8, 120.6))
    M.guard_lines(p, (-5.4, 113.0, -1.8, 120.4))
    w.box(p, -10.6, 114.0, -8.4, 119.8, 0.03, 0.036, "#6e6a62", PAINT, jitter=0.02)                                     # oil and boot marks under the stand
    for x in (-17.9, 3.1):                                                                                       # steel columns in the corners, painted hazard stripes to shoulder height
        for z in (111.6, 117.0, 122.4):
            w.box(p, x - 0.12, z - 0.12, x + 0.12, z + 0.12, 0.03, h, GREEN, PAINT)
            for k in range(4):
                w.box(p, x - 0.126, z - 0.126, x + 0.126, z + 0.126, 0.2 + k * 0.36, 0.38 + k * 0.36, YEL, PAINT, jitter=0.0)
    H.sliding_door(w, p, "x", -15.2, -10.8, 3.4, TANK[1] - 0.08, -1, BAND, slid=0.96, way=1)
    for nme, a, b, way in (("th_doorL", -12.3, -9.5, -1), ("th_doorR", -9.5, -6.7, 1), ("th_doorC", -5.5, -0.9, 1)):
        lf = HDPart(nme + "_m", seed=7543)
        H.sliding_door(w, P["th_south"], "x", a, b, 3.9, TANK[3] + 0.08, 1, BAND, way=way, leaf=lf)
        e = anchor(nme, w.B((a + b) / 2, 1.95, TANK[3] + 0.08), r)
        w.under(lf, mats, e, ((a + b) / 2, 1.95, TANK[3] + 0.08))
    for x in (-13.6, -6.1, 1.6):
        M.lamp(P["th_south"], x, TANK[3], 5.3)
    q = P["th_roof"]
    w.box(q, -14.6, 116.2, -4.4, 117.8, h + 0.25, h + 0.95, GREY, CORR, jitter=0.02)                                    # one long louvre over the stand
    for k in range(18):
        for z, s in ((116.2, -1), (117.8, 1)):
            a, b = sorted((z, z + s * 0.03))
            w.box(q, -14.45 + k * 0.56, a, -14.05 + k * 0.56, b, h + 0.34, h + 0.84, DARK, METAL, jitter=0.0)
    w.box(q, -14.8, 116.0, -4.2, 118.0, h + 0.95, h + 1.02, "#5a5a56", PAINT)
    # ============================================================================ the research office, joined to the drawing office's east wall
    h = 3.3
    M.modern(P, "ro", RES, h, [("S", -3.8, -2.6, 2.2)],
             [("S", a, a + 1.5, 1.0, 2.5, 3) for a in (-7.0, -5.4)] + [("S", a, a + 1.5, 1.0, 2.5, 3) for a in (-2.1, -0.5)] + [("N", a, a + 1.7, 1.1, 2.5, 3) for a in (-6.6, -4.0, -1.4)] + [("E", z, z + 1.7, 1.1, 2.5, 3) for z in (79.4, 82.8)],
             ((-5.2, 80.6), (-0.4, 80.6), (-5.2, 83.8), (-0.4, 83.8)))
    p = P["ro_base"]
    w.box(p, -7.4, 78.2, 1.8, 85.8, 0.03, 0.036, "#5a6a72", PAINT, jitter=0.03)                                          # carpet: the only one in the works
    w.box(p, -7.4, 81.95, -6.9, 85.4, 0.03, 1.05, CREAM, PAINT, bevel=0.015)                                              # cupboards along the shared wall
    p = P["ro_south"]
    w.box(p, -4.4, RES[3] + 0.02, -2.0, RES[3] + 0.9, 2.42, 2.5, BAND, PAINT, bevel=0.02)                                    # a little canopy, its step, the door standing open
    w.box(p, -4.0, RES[3] + 0.02, -2.4, RES[3] + 0.7, 0.0, 0.06, CONC, PAINT)
    w.box(p, -3.86, RES[3] + 0.08, -3.8, RES[3] + 1.2, 0.08, 2.14, BAND, PAINT, jitter=0.02)
    M.lamp(p, -1.7, RES[3], 2.6)
    q = P["ro_roof"]
    w.box(q, 0.2, 79.0, 1.4, 80.0, h + 0.25, h + 0.95, GREY, METAL, bevel=0.02)                                              # the cooler for the machines inside
    for k in range(5):
        w.box(q, 0.28, 80.0, 1.32, 80.012, h + 0.34 + k * 0.11, h + 0.39 + k * 0.11, DARK, METAL, jitter=0.0)
    w.cyl(q, -6.6, 79.2, h + 0.25, 0.02, 1.9, STEEL, METAL, segs=6)
    for n in P:
        P[n].to_object(mats, parent=r)
    for nme, at in (("tk_sign", (-36.3, 4.05, TRACK[3] + 0.1)), ("tu_sign", (-26.0, 4.05, TURRET[3] + 0.1)), ("th_sign", (-7.4, 5.1, TANK[3] + 0.1)), ("ro_sign", (-1.2, 2.78, RES[3] + 0.1)), ("th_hot", (-9.5, 5.6, 117.0))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.03, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 62, "px-normal": 512, "q-normal": 62}},
            "before_export": flags}
    meta["renders"] = shots("p15halls_hd", mats, meta, [("", ()), ("_inside", ("tk_roof", "tk_south", "tu_roof", "tu_south", "th_roof", "th_south", "ro_roof", "ro_south", "th_doorL_m", "th_doorR_m", "th_doorC_m"))], BAND)
    return r, meta


