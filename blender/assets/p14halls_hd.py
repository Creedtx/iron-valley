"""Plant 2's new halls, HD (Level 14, build 0.65; plans/level14_plan.png, approved 22 Dec 2026).

The plate mill hall and the robot weld hall, both new in 1978: a brick dado, cream sheet above it, a blue band, flat felted
roofs with domes (nothing like the old brickworks' sheds beside them), and the little battery house of the west yard.
Rectangles and doors are plans/act4_layout.json, "plant2". The game places every plant 2 model at world (-44, 90).

Nodes: pm_ (plate mill), rw_ (robot weld), bh_ (battery house), each with _base, _south, _roof (the last two fade); rw_doorL,
rw_doorR (empties: the leaves of the south door, slide along x), pm_hood (over the hot stands; fades with the roof).
Anchors: pm_sign, rw_sign, bh_sign, pm_steam.
"""
import numpy as np

from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import CORR, World, flag_materials, flags, shots

w = World(-44.0, 90.0)
BR, SHEET, SHEET_B, BAND, GREEN, DARK, STEEL, YEL, RED, CREAM, CONC = "#8a4a3a", "#cfc8b2", "#c3bba3", "#34586f", "#33503f", "#2b2e30", "#9aa0a4", "#e3a61e", "#b3261e", "#ddd5c0", "#8d8a82"
MILL, WELD, BATT = (-24.6, 94.0, -12.0, 104.2), (-8.0, 94.0, 3.6, 104.2), (-64.4, 82.6, -59.8, 86.6)


SIDES = "NSEW"          # which outsides get their sheets: the airfield asks only for the one the camera sees


def clad(p, box, side, h, holes, y0=1.05):
    """sheet cladding outside a brick wall from y0 up, a blue band under the eaves; holes = [(from, to, bottom, top)]"""
    if side not in SIDES:
        return
    x0, z0, x1, z1 = box
    at, s, a, b, ax = {"N": (z0, -1, x0, x1, "x"), "S": (z1, 1, x0, x1, "x"), "W": (x0, -1, z0, z1, "z"), "E": (x1, 1, z0, z1, "z")}[side]
    lo, hi = sorted((at + s * 0.03, at + s * 0.075))

    def seg(a0, a1, b0, b1, col, mat=CORR):
        if a1 - a0 > 0.02 and b1 - b0 > 0.02:
            if ax == "x":
                w.box(p, a0, lo, a1, hi, b0, b1, col, mat, jitter=0.015)
            else:
                w.box(p, lo, a0, hi, a1, b0, b1, col, mat, jitter=0.015)
    cur = a - 0.06
    for h0, h1, l, t in sorted(holes):
        n = max(1, round((h0 - 0.1 - cur) / 1.6))
        for i in range(n):
            seg(cur + (h0 - 0.1 - cur) * i / n, cur + (h0 - 0.1 - cur) * (i + 1) / n, y0, h - 0.45, SHEET if i % 2 else SHEET_B)
        seg(h0 - 0.1, h1 + 0.1, y0, l - 0.1, SHEET)
        seg(h0 - 0.1, h1 + 0.1, t + 0.2, h - 0.45, SHEET)
        cur = h1 + 0.1
    n = max(1, round((b + 0.06 - cur) / 1.6))
    for i in range(n):
        seg(cur + (b + 0.06 - cur) * i / n, cur + (b + 0.06 - cur) * (i + 1) / n, y0, h - 0.45, SHEET if i % 2 else SHEET_B)
    seg(a - 0.06, b + 0.06, h - 0.45, h, BAND, PAINT)


def modern(P, k, box, h, doors, windows, domes):
    H.hall(w, P[k + "_base"], P[k + "_south"], P[k + "_roof"], box, h, BR, doors=doors, windows=windows, roof_kind="flat", domes=domes)
    for side in "NSEW":
        holes = [(d[1], d[2], 0.0, d[3]) for d in doors if d[0] == side] + [(q[1], q[2], q[3], q[4]) for q in windows if q[0] == side]
        clad(P[k + ("_south" if side == "S" else "_base")], box, side, h, holes)


def guard_lines(p, box, y=0.031):
    x0, z0, x1, z1 = box
    for a, b, c, d in ((x0, z0, x1, z0 + 0.09), (x0, z1 - 0.09, x1, z1), (x0, z0, x0 + 0.09, z1), (x1 - 0.09, z0, x1, z1)):
        w.box(p, a, b, c, d, y, y + 0.003, YEL, PAINT, jitter=0.02)


def lamp(p, x, z, y):
    w.box(p, x - 0.09, z + 0.07, x + 0.09, z + 0.13, y, y + 0.16, DARK, METAL)
    w.box(p, x - 0.07, z + 0.13, x + 0.07, z + 0.2, y + 0.02, y + 0.13, "lamp", LAMP)


def build(mats):
    mats = flag_materials(mats)
    r = root("p14halls_hd")
    P = {n: HDPart(n, seed=7300 + i) for i, n in enumerate(f"{a}_{b}" for a in ("pm", "rw", "bh") for b in ("base", "south", "roof"))}
    # ============================================================================ the plate mill hall
    h = 4.7
    modern(P, "pm", MILL, h, [("N", -22.8, -18.4, 3.2), ("S", -17.2, -14.2, 3.05)],
           [("S", a, a + 1.9, 1.3, 3.7, 3) for a in (-24.0, -21.7, -19.4)] + [("N", a, a + 1.7, 1.7, 3.7, 3) for a in (-17.6, -15.3)] + [("W", z, z + 1.8, 1.7, 3.7, 3) for z in (95.4, 98.2, 101.0)] + [("E", 99.4, 101.2, 1.7, 3.7, 3)],
           ((-22.6, 96.0), (-14.2, 96.0), (-22.6, 102.4), (-14.2, 102.4)))
    p = P["pm_base"]
    guard_lines(p, (-23.9, 98.1, -15.5, 101.0))
    w.box(p, -18.9, 98.2, -15.6, 100.9, 0.02, 0.032, "#6e6a62", PAINT, jitter=0.02)                       # scale and scorch under the cooling table
    q = P["pm_roof"]
    w.box(q, -21.4, 98.6, -17.0, 100.6, h + 0.25, h + 0.95, "#87908f", CORR, jitter=0.02)                 # the steam louvre over the stands
    for k in range(8):
        for z, s in ((98.6, -1), (100.6, 1)):
            a, b = sorted((z, z + s * 0.03))
            w.box(q, -21.25 + k * 0.53, a, -20.85 + k * 0.53, b, h + 0.34, h + 0.84, DARK, METAL, jitter=0.0)
    w.box(q, -21.6, 98.4, -16.8, 100.8, h + 0.95, h + 1.02, "#5a5a56", PAINT)
    w.cyl(q, -13.2, 99.2, h + 0.25, 0.22, 1.5, "#87908f", METAL, segs=14)
    H.sliding_door(w, P["pm_south"], "x", -17.2, -14.2, 3.05, MILL[3] + 0.08, 1, BAND, slid=1.0, way=-1)
    H.sliding_door(w, P["pm_base"], "x", -22.8, -18.4, 3.2, MILL[1] - 0.08, -1, BAND, slid=1.0, way=1)
    lamp(P["pm_south"], -13.6, MILL[3], 3.2)
    lamp(P["pm_south"], -17.9, MILL[3], 3.2)
    # ============================================================================ the robot weld hall
    h = 4.7
    modern(P, "rw", WELD, h, [("N", -6.2, -3.2, 3.05), ("S", -4.4, 0.6, 3.4)],
           [("S", -7.4, -5.2, 1.3, 3.7, 3), ("S", 1.3, 3.0, 1.3, 3.7, 3)] + [("N", a, a + 1.7, 1.7, 3.7, 3) for a in (-2.2, 0.2)] + [("W", z, z + 1.8, 1.7, 3.7, 3) for z in (95.2, 101.0)] + [("E", z, z + 1.8, 1.7, 3.7, 3) for z in (95.4, 98.2, 101.0)],
           ((-6.0, 96.0), (-1.8, 96.0), (2.0, 96.0), (-6.0, 102.4), (-1.8, 102.4), (2.0, 102.4)))
    p = P["rw_base"]
    guard_lines(p, (-5.4, 97.2, 1.8, 102.0))
    w.box(p, 2.05, 99.0, 2.8, 100.2, 0.03, 0.045, "#2f3133", PAINT, jitter=0.0)                            # the technician's rubber mat
    for nme, a, b, way in (("rw_doorL", -4.4, -1.9, -1), ("rw_doorR", -1.9, 0.6, 1)):
        lf = HDPart(nme + "_m", seed=7343)
        H.sliding_door(w, P["rw_south"], "x", a, b, 3.4, WELD[3] + 0.08, 1, BAND, way=way, leaf=lf)
        e = anchor(nme, w.B((a + b) / 2, 1.7, WELD[3] + 0.08), r)
        w.under(lf, mats, e, ((a + b) / 2, 1.7, WELD[3] + 0.08))
    lamp(P["rw_south"], 2.2, WELD[3], 3.75)
    q = P["rw_roof"]
    for x in (-4.0, 0.4):                                                                                # two fans draw the weld smoke
        w.cyl(q, x, 99.4, h + 0.25, 0.42, 0.5, "#87908f", METAL, segs=18)
        w.cyl(q, x, 99.4, h + 0.75, 0.56, 0.12, "#87908f", METAL, segs=18, radius2=0.34)
    # ============================================================================ the battery house
    h = 2.7
    H.hall(w, P["bh_base"], P["bh_south"], P["bh_roof"], BATT, h, BR, doors=[("E", 84.0, 85.2, 2.15)], windows=[("S", -63.7, -62.5, 1.25, 2.1, 2), ("S", -61.7, -60.5, 1.25, 2.1, 2)], roof_kind="flat")
    q = P["bh_roof"]
    for x in (-63.3, -61.0):                                                                             # batteries breathe: two ventilators
        w.cyl(q, x, 84.6, h + 0.25, 0.13, 0.3, "#87908f", METAL, segs=12)
        w.cyl(q, x, 84.6, h + 0.55, 0.22, 0.08, "#87908f", METAL, segs=12, radius2=0.1)
    p = P["bh_base"]
    w.box(p, BATT[2] + 0.01, 83.88, BATT[2] + 0.05, 83.96, 0.0, 2.15, GREEN, METAL)
    w.box(p, BATT[2] + 0.02, 84.0, BATT[2] + 0.07, 85.2, 0.0, 0.05, CONC, PAINT)
    w.box(p, BATT[2] + 0.02, 85.24, BATT[2] + 0.07, 86.44, 0.06, 2.1, GREEN, PAINT, jitter=0.02)               # its door, standing open against the wall
    for n in P:
        P[n].to_object(mats, parent=r)
    for nme, at in (("pm_sign", (-20.6, 4.0, MILL[3] + 0.1)), ("rw_sign", (-1.9, 4.05, WELD[3] + 0.1)), ("bh_sign", (-62.1, 2.35, BATT[3] + 0.05)), ("pm_steam", (-19.2, 5.7, 99.6))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.03, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 62, "px-normal": 512, "q-normal": 62}},
            "before_export": flags}
    meta["renders"] = shots("p14halls_hd", mats, meta, [("", ()), ("_inside", ("pm_roof", "pm_south", "rw_roof", "rw_south", "bh_roof", "bh_south", "rw_doorL_m", "rw_doorR_m"))], BAND)
    return r, meta
