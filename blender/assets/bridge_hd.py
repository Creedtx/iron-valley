"""The bridge over the River Wend, HD (Level 13, build 0.63; plans/level13_plan.png, approved 22 Dec 2026).

Three spans of plate girder on two stone piers with cutwaters, brick abutments, a tarred deck between kerbs with two steel
expansion joints, a footpath each side and brick parapets with stone copings: a county bridge of 1977. The parapets stand
at x -52..-51.7 and -43.3..-43, z 40..60 (plans/act4_layout.json, west). The deck is at the ground's level, the water 1.5 m
below. The game places the origin at world (-47.5, 50).

Nodes: br_deck (all of it). Anchors: plate_spot (the opening plaque on the east parapet's inner face), ribbon_a, ribbon_b.
"""
import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import BRICK, World, flag_materials, flags, shots

w = World(-47.5, 50.0)
BR, STONE, STONE_D, TAR, TAR_D, KERB, GIRDER, RIVET, YEL = "#8a4a38", "#b0a895", "#8f8878", "#3d3f41", "#333537", "#a8a69e", "#3f5a4c", "#33493e", "#e3b23c"
XW, XE, Z0, Z1 = -52.0, -43.0, 40.0, 60.0


def build(mats):
    mats = flag_materials(mats)
    r = root("bridge_hd")
    p = HDPart("br_deck", seed=6601)
    # ---------------------------------------------------------------- the deck: tar between kerbs, footpaths, joints, a centre line
    w.box(p, XW, Z0 - 0.6, XE, Z1 + 0.6, -0.42, -0.02, STONE_D, PAINT, jitter=0.02)
    x0, x1 = -50.7, -44.3
    n = 10
    for i in range(n):                                                                       # the tar laid in bays, no two quite alike
        a, b = Z0 - 0.6 + (Z1 - Z0 + 1.2) * i / n, Z0 - 0.6 + (Z1 - Z0 + 1.2) * (i + 1) / n
        w.box(p, x0, a, x1, b, -0.02, 0.004, TAR if i % 3 else TAR_D, PAINT, jitter=0.04)
    for a, b in ((XW + 0.3, x0 - 0.14), (x1 + 0.14, XE - 0.3)):
        for i in range(13):                                                                  # the footpaths: flags
            z = Z0 - 0.6 + 21.2 * i / 13
            w.box(p, a, z + 0.01, b, z + 21.2 / 13 - 0.01, -0.02, 0.09, STONE, PAINT, jitter=0.05)
    for x in (x0, x1):
        for i in range(17):
            z = Z0 - 0.6 + 21.2 * i / 17
            w.box(p, x - 0.14 if x < -47 else x, z + 0.006, x if x < -47 else x + 0.14, z + 21.2 / 17 - 0.006, -0.02, 0.1, KERB, PAINT, jitter=0.04)
    for z in (46.6, 53.4):                                                                   # the expansion joints: combs of steel the lorry's wheels sing on
        w.box(p, x0 - 0.14, z - 0.13, x1 + 0.14, z + 0.13, 0.0, 0.012, "#54585b", METAL, jitter=0.0)
        for i in range(32):
            x = x0 + 0.1 + i * 0.196
            w.box(p, x, z - 0.1, x + 0.09, z + 0.1, 0.012, 0.018, "#8d9396", METAL, jitter=0.0)
    for i in range(7):
        w.box(p, -47.57, 40.6 + i * 3.0, -47.43, 42.1 + i * 3.0, 0.004, 0.009, "#d9d2bd", PAINT, jitter=0.03)
    # ---------------------------------------------------------------- parapets: brick, stone copings, a pier over each river pier and at the ends
    for x, s in ((XW, 1), (XE, -1)):
        a, b = sorted((x, x + s * 0.3))
        w.box(p, a, Z0, b, Z1, -0.05, 0.92, BR, BRICK, jitter=0.02)
        for i in range(10):
            w.box(p, a - 0.05, Z0 + i * 2 + 0.008, b + 0.05, Z0 + i * 2 + 1.992, 0.92, 1.05, STONE, PAINT, jitter=0.05, bevel=0.015)
        for z in (Z0 - 0.15, 46.6, 53.4, Z1 + 0.15):
            w.box(p, a - 0.11, z - 0.32, b + 0.11, z + 0.32, -0.6, 1.12, BR, BRICK, jitter=0.02)
            w.box(p, a - 0.17, z - 0.38, b + 0.17, z + 0.38, 1.12, 1.25, STONE, PAINT, bevel=0.02)
            w.box(p, a - 0.08, z - 0.29, b + 0.08, z + 0.29, 1.25, 1.34, STONE, PAINT, bevel=0.02)
    # ---------------------------------------------------------------- the girders under it, their stiffeners and rivets
    for x, s in ((XW + 0.04, -1), (XE - 0.04, 1)):
        a, b = sorted((x, x + s * 0.06))
        w.box(p, a, Z0, b, Z1, -1.3, -0.3, GIRDER, PAINT, jitter=0.01)
        a, b = sorted((x, x + s * 0.2))
        for y in (-1.34, -0.34):
            w.box(p, a, Z0, b, Z1, y, y + 0.05, GIRDER, PAINT, jitter=0.01)
        for i in range(21):
            z = Z0 + 0.5 + i * 0.95
            w.box(p, a, z - 0.025, b, z + 0.025, -1.3, -0.3, RIVET, PAINT, jitter=0.0)
    for z in (46.6, 53.4):                                                                   # the piers, pointed to the stream both ways
        w.box(p, XW - 0.1, z - 0.55, XE + 0.1, z + 0.55, -3.0, -1.34, STONE_D, PAINT, jitter=0.03)
        for x, s in ((XW - 0.1, -1), (XE + 0.1, 1)):
            for k in range(3):
                a, b = sorted((x + s * k * 0.3, x + s * (k + 1) * 0.3))
                hw = 0.55 - (k + 1) * 0.15
                w.box(p, a, z - hw, b, z + hw, -3.0, -1.5 - k * 0.06, STONE, PAINT, jitter=0.03)
        w.box(p, XW - 0.2, z - 0.62, XE + 0.2, z + 0.62, -1.46, -1.34, STONE, PAINT)
    for z, s in ((Z0, -1), (Z1, 1)):                                                         # the abutments and their wing walls
        a, b = sorted((z, z + s * 0.9))
        w.box(p, XW - 0.4, a, XE + 0.4, b, -3.0, -0.12, BR, BRICK, jitter=0.02)
        for x, t in ((XW - 0.4, -1), (XE + 0.4, 1)):
            for k in range(4):
                q0, q1 = sorted((x + t * k * 0.55, x + t * (k + 1) * 0.55))
                w.box(p, q0, a + s * k * 0.22, q1, b + s * k * 0.22, -3.0, -0.02 - k * 0.3, BR, BRICK, jitter=0.02)
                w.box(p, q0, a + s * k * 0.22 - 0.04, q1, b + s * k * 0.22 + 0.04, -0.02 - k * 0.3, 0.06 - k * 0.3, STONE, PAINT)
    w.box(p, XE - 0.32, 48.9, XE - 0.3, 51.1, 0.34, 0.82, "#4c5a50", METAL, jitter=0.0)       # the plaque's bronze back
    p.to_object(mats, parent=r)
    anchor("plate_spot", w.B(XE - 0.325, 0.58, 50.0), r)
    anchor("ribbon_a", w.B(XW + 0.3, 0.95, 40.4), r)
    anchor("ribbon_b", w.B(XE - 0.3, 0.95, 40.4), r)
    meta = {"kind": "building", "budget_kib": 390,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.025, "grain": 0.35, "floor": False,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
            "before_export": flags}
    meta["renders"] = shots("bridge_hd", mats, meta, [("", ())], BR)
    return r, meta
