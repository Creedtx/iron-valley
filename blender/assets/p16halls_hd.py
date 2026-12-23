"""Ashcombe Flats airfield, the works side, HD (Level 16, build 0.67; plans/level16_airfield.png, approved 22 Dec 2026).

The aluminium store by the railway, the jet engine shop, the airfield mess, the big aircraft works with its saw-tooth roof and
its two shutters, and the avionics bay. The family of plant 2's halls: brick dado, cream sheet, a blue band. Rectangles and
doors are plans/act4_layout.json, "airfield". The game places every airfield model at world (160, 0).

Nodes: al_ (store), je_ (jet shop), am_ (mess), aw_ (aircraft works), av_ (avionics bay), each with _base, _south, _roof (the last
two fade); aw_door1, aw_door2 (empties at the top of the two shutters: scale y from 1, shut, to about 0.06, rolled up).
Anchors: al_sign, je_sign, am_sign, aw_sign, av_sign, je_hot.
"""
import numpy as np

from assets import p14halls_hd as M
from ivlib import hall as H
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import CORR, World, flag_materials, flags, shots

w = World(160.0, 0.0)
BAND, DARK, STEEL, YEL, CREAM, CONC, GREEN, RED = M.BAND, M.DARK, M.STEEL, M.YEL, M.CREAM, M.CONC, M.GREEN, M.RED
GREY = "#87908f"
ALU, JET, MESS, WORKS, AVI = (104.0, -17.6, 116.0, -9.6), (103.0, -6.2, 117.0, 3.2), (103.0, 4.4, 114.4, 11.4), (122.0, -16.6, 157.0, 6.0), (158.6, -16.6, 167.4, -8.6)


def shutter(P, r, mats, nme, a, b, at, side, h, seed):
    """a roller shutter: guides and a drum over the door, the curtain on an empty at the top"""
    p = P
    z0, z1 = sorted((at + side * 0.03, at + side * 0.13))
    for x in (a, b):
        w.box(p, x - 0.07, z0, x + 0.07, z1 + 0.03, 0.03, h, DARK, METAL)
        for k in range(5):
            w.box(p, x - 0.075, z0 - 0.002, x + 0.075, z1 + 0.036, 0.1 + k * 0.3, 0.25 + k * 0.3, YEL, PAINT, jitter=0.0)
    w.box(p, a - 0.2, min(at, at + side * 0.42), b + 0.2, max(at, at + side * 0.42), h, h + 0.46, BAND, PAINT, bevel=0.03)
    lf = HDPart(nme + "_m", seed=seed)
    n = round(h / 0.18)
    for k in range(n):
        w.box(lf, a + 0.05, z0 + 0.02, b - 0.05, z1 - 0.03, 0.05 + k * (h - 0.05) / n, 0.05 + (k + 1) * (h - 0.05) / n - 0.018, GREY, METAL, jitter=0.012)
    w.box(lf, a + 0.05, z0 + 0.025, b - 0.05, z1 - 0.04, 0.05, h, "#70797a", METAL, jitter=0.0)
    w.box(lf, a + 0.05, z0, b - 0.05, z1 - 0.01, 0.03, 0.14, YEL, PAINT, jitter=0.0)
    e = anchor(nme, w.B((a + b) / 2, h, at), r)
    w.under(lf, mats, e, ((a + b) / 2, h, at))


def build(mats):
    mats = flag_materials(mats)
    r = root("p16halls_hd")
    keep, M.w, M.SIDES = M.w, w, "S"                                                                                    # plant 2's helpers, in the airfield's own metres
    try:
        P = {n: HDPart(n, seed=8400 + i) for i, n in enumerate(f"{a}_{b}" for a in ("al", "je", "am", "aw", "av") for b in ("base", "south", "roof"))}
        # ============================================================================ the aluminium store: a wide way straight through it
        h = 4.4
        M.modern(P, "al", ALU, h, [("N", 108.0, 112.4, 3.3), ("S", 108.0, 112.4, 3.3)],
                 [("S", 104.6, 106.8, 1.5, 3.5, 3), ("S", 113.4, 115.4, 1.5, 3.5, 3), ("N", 104.8, 106.8, 1.7, 3.5, 3), ("N", 113.6, 115.4, 1.7, 3.5, 3)] + [("W", -14.8, -12.6, 1.7, 3.5, 3), ("E", -14.8, -12.6, 1.7, 3.5, 3)],
                 ((106.0, -15.6), (114.2, -15.6), (106.0, -11.6), (114.2, -11.6)))
        p = P["al_base"]
        M.guard_lines(p, (107.6, -17.2, 112.8, -10.0))
        H.sliding_door(w, p, "x", 108.0, 112.4, 3.3, ALU[1] - 0.08, -1, BAND, slid=0.94, way=1)
        H.sliding_door(w, P["al_south"], "x", 108.0, 112.4, 3.3, ALU[3] + 0.08, 1, BAND, slid=0.94, way=-1)
        for x in (104.3, 115.7):                                                                             # timber bearers for the stacks
            for z in (-16.2, -14.4, -12.6):
                w.box(p, x - 0.02, z - 0.06, x + 0.02, z + 0.06, 0.03, 2.4, "#7a5a3a", PAINT)
        M.lamp(P["al_south"], 110.2, ALU[3], 3.75)
        # ============================================================================ the jet engine shop
        h = 4.4
        M.modern(P, "je", JET, h, [("N", 108.0, 112.4, 3.3), ("E", -4.2, -1.2, 3.1), ("S", 104.6, 106.0, 2.3)],
                 [("S", a, a + 2.1, 1.4, 3.5, 3) for a in (107.4, 110.4, 113.4)] + [("N", 104.2, 106.4, 1.7, 3.5, 3), ("N", 113.8, 116.0, 1.7, 3.5, 3)] + [("W", z, z + 2.0, 1.7, 3.5, 3) for z in (-4.6, -0.6)] + [("E", 0.2, 2.2, 1.7, 3.5, 3)],
                 ((105.6, -3.8), (114.4, -3.8), (105.6, 0.9), (114.4, 0.9)))
        p = P["je_base"]
        w.box(p, 103.3, -5.9, 116.7, 2.9, 0.03, 0.035, "#8f9a92", PAINT, jitter=0.02)                              # a painted floor: jet engines like it clean
        M.guard_lines(p, (105.0, -3.4, 111.8, -0.3), y=0.036)
        M.guard_lines(p, (113.1, 0.3, 116.6, 2.95), y=0.036)
        H.sliding_door(w, p, "x", 108.0, 112.4, 3.3, JET[1] - 0.08, -1, BAND, slid=0.94, way=1)
        H.sliding_door(w, p, "z", -4.2, -1.2, 3.1, JET[2] + 0.08, 1, BAND, slid=1.0, way=1)
        M.lamp(P["je_south"], 106.7, JET[3], 2.7)
        q = P["je_roof"]
        w.box(q, 107.0, -2.6, 110.4, -1.2, h + 0.25, h + 0.85, GREY, CORR, jitter=0.02)                               # the extractor over the bench
        for k in range(5):
            w.box(q, 107.15 + k * 0.66, -1.2, 107.6 + k * 0.66, -1.17, h + 0.34, h + 0.76, DARK, METAL, jitter=0.0)
        w.cyl(q, 112.2, -4.6, h + 0.25, 0.24, 1.5, GREY, METAL, segs=14)
        w.cyl(q, 112.2, -4.6, h + 1.75, 0.34, 0.1, DARK, METAL, segs=14)
        # ============================================================================ the mess
        h = 3.3
        M.modern(P, "am", MESS, h, [("S", 108.6, 110.2, 2.3)],
                 [("S", a, a + 1.7, 1.1, 2.5, 3) for a in (103.8, 106.2, 111.2)] + [("N", a, a + 1.9, 1.3, 2.5, 3) for a in (104.2, 107.4, 111.0)] + [("W", 6.6, 9.0, 1.3, 2.5, 3), ("E", 9.2, 10.8, 1.3, 2.5, 2)],
                 ((105.6, 7.9), (111.8, 7.9)))
        p = P["am_base"]
        w.box(p, 103.3, 4.7, 114.1, 11.1, 0.03, 0.036, "#8c5f47", PAINT, jitter=0.05)                                 # red lino
        p = P["am_south"]
        w.box(p, 108.3, MESS[3] + 0.02, 110.5, MESS[3] + 0.95, 2.5, 2.58, BAND, PAINT, bevel=0.02)
        w.box(p, 108.5, MESS[3] + 0.02, 110.3, MESS[3] + 0.6, 0.0, 0.05, CONC, PAINT)
        w.box(p, 108.62, MESS[3] + 0.08, 108.68, MESS[3] + 1.5, 0.08, 2.24, BAND, PAINT, jitter=0.02)
        M.lamp(p, 110.8, MESS[3], 2.65)
        q = P["am_roof"]
        w.cyl(q, 104.4, 5.6, h + 0.25, 0.2, 1.2, GREY, METAL, segs=14)                                                 # the kitchen's flue and fan
        w.box(q, 105.4, 5.2, 106.6, 6.2, h + 0.25, h + 0.75, GREY, METAL, bevel=0.03)
        # ============================================================================ the aircraft works: saw-tooth roof, two shutters to the apron
        h = 5.4
        doors = [("W", -5.0, 0.0, 3.4), ("S", 127.6, 137.6, 3.5), ("S", 142.6, 152.6, 3.5), ("E", -13.4, -11.8, 2.4)]
        wins = [("S", 123.0, 126.4, 1.4, 4.4, 4), ("S", 138.4, 141.8, 1.4, 4.4, 4), ("S", 153.6, 156.2, 1.4, 4.4, 3)] + [("N", a, a + 2.8, 1.7, 4.4, 4) for a in np.arange(123.4, 154.0, 4.3)]
        wins += [("W", z, z + 2.2, 1.7, 4.4, 3) for z in (-15.4, -11.6, -8.0)] + [("W", 1.6, 4.2, 1.7, 4.4, 3)] + [("E", z, z + 2.2, 1.7, 4.4, 3) for z in (-10.4, -6.8, -3.2, 0.4, 3.2)]
        H.hall(w, P["aw_base"], P["aw_south"], P["aw_roof"], WORKS, h, M.BR, doors=doors, windows=wins, roof_kind="none")
        for side in "NSEW":
            holes = [(d[1], d[2], 0.0, d[3]) for d in doors if d[0] == side] + [(q[1], q[2], q[3], q[4]) for q in wins if q[0] == side]
            M.clad(P["aw_south" if side == "S" else "aw_base"], WORKS, side, h, holes)
        H.saw_roof(w, P["aw_roof"], P["aw_roof"], WORKS, h + 0.09, 1.7, "#7f8f95", bays=4, n=14, lights=(2, 5, 8, 11))
        p = P["aw_base"]
        for a in (132.6, 147.6):                                                                               # a yellow way from each jig out to the apron
            for s in (-1, 1):
                w.box(p, a + s * 4.7 - 0.05, -9.2, a + s * 4.7 + 0.05, 5.7, 0.031, 0.034, YEL, PAINT, jitter=0.02)
            w.box(p, a - 0.06, -0.2, a + 0.06, 5.7, 0.031, 0.034, "#e6e6e0", PAINT, jitter=0.02)
        M.guard_lines(p, (123.4, -16.0, 134.6, -13.2))
        M.guard_lines(p, (141.4, -16.0, 152.6, -13.2))
        for x in (122.5, 139.9, 156.5):                                                                          # the roof's columns: only along the walls and between the two ways
            for z in (-16.1, -10.9, -5.3 if x != 122.5 else -5.6, 0.4, 5.5):
                w.box(p, x - 0.13, z - 0.13, x + 0.13, z + 0.13, 0.03, h, GREEN, PAINT)
                for k in range(4):
                    w.box(p, x - 0.136, z - 0.136, x + 0.136, z + 0.136, 0.2 + k * 0.36, 0.38 + k * 0.36, YEL, PAINT, jitter=0.0)
        H.sliding_door(w, p, "z", -5.0, 0.0, 3.4, WORKS[0] - 0.08, -1, BAND, slid=1.0, way=1)
        for i, (a, b) in enumerate(((127.6, 137.6), (142.6, 152.6))):
            shutter(P["aw_south"], r, mats, f"aw_door{i + 1}", a, b, WORKS[3] + 0.06, 1, 3.5, 8440 + i)
        for x in (124.7, 140.1, 154.9):
            M.lamp(P["aw_south"], x, WORKS[3], 4.65)
        # ============================================================================ the avionics bay: small, white and cool
        h = 3.3
        M.modern(P, "av", AVI, h, [("W", -13.4, -11.8, 2.4)],
                 [("S", a, a + 1.9, 1.1, 2.5, 3) for a in (159.4, 162.1, 164.8)] + [("N", a, a + 1.9, 1.3, 2.5, 3) for a in (159.6, 164.4)] + [("E", z, z + 1.9, 1.3, 2.5, 3) for z in (-15.4, -11.6)],
                 ((161.0, -12.6), (165.0, -12.6)))
        p = P["av_base"]
        w.box(p, 158.9, -16.3, 167.1, -8.9, 0.03, 0.036, "#c9d0cf", PAINT, jitter=0.02)                                 # a white floor in tiles
        for x in np.arange(159.8, 167.0, 0.9):
            w.box(p, x - 0.006, -16.3, x + 0.006, -8.9, 0.036, 0.037, "#a7aead", PAINT, jitter=0.0)
        for z in np.arange(-15.4, -9.0, 0.9):
            w.box(p, 158.9, z - 0.006, 167.1, z + 0.006, 0.036, 0.037, "#a7aead", PAINT, jitter=0.0)
        M.lamp(P["av_south"], 161.7, AVI[3], 2.75)
        q = P["av_roof"]
        w.box(q, 162.2, -15.6, 164.6, -14.4, h + 0.25, h + 1.05, GREY, METAL, bevel=0.02)                                  # the cooler
        for k in range(6):
            w.box(q, 162.3, -14.4, 164.5, -14.388, h + 0.34 + k * 0.11, h + 0.39 + k * 0.11, DARK, METAL, jitter=0.0)
        for x in (159.4, 166.6):                                                                               # two aerials: here they listen to what they have built
            w.cyl(q, x, -9.6, h + 0.25, 0.02, 2.2, STEEL, METAL, segs=6)
            for k in range(4):
                w.box(q, x - 0.3 + k * 0.05, -9.61, x + 0.3 - k * 0.05, -9.59, h + 1.5 + k * 0.24, h + 1.515 + k * 0.24, STEEL, METAL)
        for n in P:
            w.seen(P[n])
            P[n].to_object(mats, parent=r)
    finally:
        M.w, M.SIDES = keep, "NSEW"
    for nme, at in (("al_sign", (110.2, 4.0, ALU[3] + 0.12)), ("je_sign", (110.0, 3.86, JET[3] + 0.1)), ("am_sign", (109.4, 2.86, MESS[3] + 0.1)), ("aw_sign", (140.1, 4.74, WORKS[3] + 0.1)), ("av_sign", (163.0, 2.78, AVI[3] + 0.1)), ("je_hot", (108.4, 3.6, -1.7))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.03, "grain": 0.35,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 62, "px-normal": 512, "q-normal": 62}},
            "before_export": flags}
    meta["renders"] = shots("p16halls_hd", mats, meta, [("", ()), ("_inside", tuple(f"{a}_{b}" for a in ("al", "je", "am", "aw", "av") for b in ("roof", "south")) + ("aw_door1_m", "aw_door2_m"))], BAND)
    return r, meta
