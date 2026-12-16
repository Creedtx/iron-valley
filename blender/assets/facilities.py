"""Staff facilities (level 1): the works WCs, the simpler model the game uses with HD off (wc_hd.py is the HD one).

Roots (each at the origin in the GLB):
  fac_wc_leanto     build 0.57: the brick lean-to against the workshop's west gable, two WCs (GENTS to the south,
                    LADIES to the north) with plank doors on the west face opening outwards, a Belfast sink under the
                    drinking-water tap, the mug and the roller towel on the south end, a bulkhead lamp between the doors.
                    The origin is on the gable's outer face at the lean-to's middle: it runs x -1.0..0, y -1.29..1.29
                    (Blender X right, -Y towards the camera), as wc_hd does.
                    named nodes: wc_door_1, wc_door_2 (pivoted on their hinge line, the opening's north jamb; they open
                    by turning local Y negative in three.js), wc_lamp (lamp material)
The old free-standing toilet block, the bottled-water cooler, its rack and the cleaner's mop bucket and sign are gone:
the 1973 works has the lean-to and a mains tap, and no cleaner (Bible 12.1).
"""
import math

import bpy

from ivlib.geo import LAMP, METAL, Part
from ivlib.scene import root

SPACING = 3.4
SD = "steel_dark"
BR, BR_D, BLUE, CONC = "#9a4a35", "#7d3a2a", "#4a4650", "#8f8a80"
DOOR, IRON, LIME = "#34503f", "#2a2b2c", "#d9d1bd"
X0, Y0, Y1 = -1.0, -1.29, 1.29
OPEN_W = 0.70
DOOR_C = (-0.6125, 0.6125)


def zs(x):
    return 2.36 + (x - X0) * 0.36


def wc_leanto(p):
    # walls: the west wall's three piers and the brick over the lintels; the end walls and partition stepped to the fall
    for y0, y1 in ((Y0, DOOR_C[0] - OPEN_W / 2), (DOOR_C[0] + OPEN_W / 2, DOOR_C[1] - OPEN_W / 2), (DOOR_C[1] + OPEN_W / 2, Y1)):
        p.box((X0 + 0.0575, (y0 + y1) / 2, 1.135), (0.115, y1 - y0, 2.27), BR, seg=0, dirt=0.35, jitter=0.05)
    for yc in DOOR_C:
        p.box((X0 + 0.0575, yc, 2.2), (0.115, OPEN_W, 0.14), BR, seg=0, jitter=0.05)
        p.box((X0 + 0.055, yc, 2.055), (0.125, OPEN_W + 0.22, 0.15), "#a9a49a", seg=0, jitter=0.03)      # lintel
        p.box((-0.44, yc, 0.03), (0.88, 1.1, 0.06), "concrete", seg=0)                                     # floor
        p.box((-0.006, yc, 1.3), (0.012, 1.1, 2.5), LIME, seg=0, jitter=0.03)                             # limewash on the gable
        # the pan, its seat, the cistern up high and its flush pipe
        p.cyl((-0.3, yc, 0.2), 0.12, 0.3, "#efede6", segs=12)
        p.cyl((-0.32, yc, 0.4), 0.2, 0.08, "#efede6", segs=14)
        p.cyl((-0.32, yc, 0.45), 0.19, 0.02, "black", segs=14)
        p.box((-0.11, yc, 2.14), (0.2, 0.42, 0.26), IRON, METAL, seg=0)
        p.cyl((-0.11, yc - 0.12, 1.2), 0.016, 1.6, "#c9cbcc", METAL, segs=6)
    for k, (yc, n) in enumerate(((Y0 + 0.0575, 3), (0.0, 3), (Y1 - 0.0575, 3))):
        th = 0.115 if k != 1 else 0.1
        for i in range(n):                                                                    # stepped tops under the sheets
            xa, xb = X0 + i / n, X0 + (i + 1) / n
            p.box(((xa + xb) / 2, yc, zs(xa) / 2), (xb - xa, th, zs(xa) - 0.01), BR if k != 1 else BR_D, seg=0, dirt=0.3, jitter=0.04)
    p.box((X0 - 0.006, 0, 0.08), (0.012, Y1 - Y0, 0.16), BLUE, seg=0)                         # blue-brick courses
    p.box((-0.5, Y0 - 0.006, 0.08), (1.0, 0.012, 0.16), BLUE, seg=0)
    # the roof: sheets falling west, ribs down the fall, a gutter, the downpipe at the south-west corner, flashing
    run = math.hypot(1.15, 0.414)
    ang = -math.degrees(math.atan2(0.414, 1.15))
    p.box((-0.575, 0, (zs(-1.15) + zs(0)) / 2 + 0.01), (run, Y1 - Y0 + 0.14, 0.03), "#5d6266", METAL, rot=(0, ang, 0), seg=0, dirt=0.2, jitter=0.05)
    for k in range(13):
        y = Y0 - 0.05 + k * (Y1 - Y0 + 0.1) / 12
        p.box((-0.575, y, (zs(-1.15) + zs(0)) / 2 + 0.035), (run, 0.025, 0.025), "#6a6f73" if k % 5 else "#7a5a44", METAL, rot=(0, ang, 0), seg=0, jitter=0.06)
    p.box((-0.04, 0, zs(0) + 0.1), (0.012, Y1 - Y0 + 0.1, 0.17), "#6f7377", METAL, seg=0)
    p.cyl((-1.22, 0, zs(-1.15) - 0.09), 0.05, Y1 - Y0 + 0.1, IRON, METAL, axis="Y", segs=8)
    p.cyl((X0 - 0.06, Y0 - 0.06, 1.15), 0.038, 2.3, IRON, METAL, segs=8)
    p.cyl((-0.07, Y1 - 0.25, 3.15), 0.048, 1.3, IRON, METAL, segs=8)                            # soil vent
    p.box((-0.75, -0.45, 0.006), (0.75, Y1 - Y0 + 0.5, 0.012), "concrete", seg=0)               # path along the doors
    # the south end: Belfast sink on brackets, the tap, the mug, the roller towel
    p.box((-0.55, Y0 - 0.21, 0.78), (0.6, 0.42, 0.24), "#efede6", bevel=0.02, seg=0)
    p.box((-0.55, Y0 - 0.2, 0.9), (0.5, 0.32, 0.01), "#c9c5ba", seg=0, jitter=0)
    for dx in (-0.2, 0.2):
        p.box((-0.55 + dx, Y0 - 0.15, 0.55), (0.03, 0.3, 0.22), IRON, METAL, seg=0)
    p.cyl((-0.2, Y0 - 0.025, 0.54), 0.013, 1.08, "#6f7377", METAL, segs=6)
    p.box((-0.55, Y0 - 0.08, 1.1), (0.04, 0.16, 0.04), "#a8893f", METAL, seg=0)
    p.cyl((-0.86, Y0 - 0.075, 1.12), 0.042, 0.095, "#e9e6dc", segs=10)
    p.box((-0.14, Y0 - 0.05, 1.34), (0.22, 0.1, 0.36), "#e8e4da", seg=0)
    p.box((-0.14, Y0 - 0.05, 0.99), (0.18, 0.04, 0.34), "#d8d4c8", seg=0, jitter=0)

    def door(yh):
        def fn(q):
            w = 0.66
            q.box((X0 + 0.01, yh - 0.02 - w / 2, 1.03), (0.024, w, 1.74), DOOR, seg=0, dirt=0.25)
            for z in (0.28, 1.76):                                                            # strap hinges
                q.box((X0 - 0.004, yh - 0.26, z), (0.006, 0.48, 0.036), IRON, METAL, seg=0, jitter=0)
            q.box((X0 - 0.03, yh - 0.02 - w + 0.09, 1.1), (0.04, 0.02, 0.2), IRON, METAL, seg=0, jitter=0)   # latch
            q.box((X0 - 0.004, yh - 0.02 - w + 0.175, 1.3), (0.006, 0.13, 0.06), "#a8893f", METAL, seg=0, jitter=0)   # indicator
        return fn

    def lamp(q):
        q.box((X0 - 0.06, 0, 2.1), (0.1, 0.22, 0.14), "lamp", LAMP, seg=0)

    p.box((X0 - 0.03, 0, 2.1), (0.05, 0.24, 0.17), IRON, METAL, seg=0)
    return {"wc_door_1": (door(DOOR_C[0] + OPEN_W / 2), (X0, DOOR_C[0] + OPEN_W / 2, 0)),
            "wc_door_2": (door(DOOR_C[1] + OPEN_W / 2), (X0, DOOR_C[1] + OPEN_W / 2, 0)),
            "wc_lamp": (lamp, (0, 0, 0))}


ITEMS = {"fac_wc_leanto": wc_leanto}


def build(mats):
    container = root("facilities")
    roots = []
    for i, (name, fn) in enumerate(ITEMS.items()):
        rt = root(name)
        rt.parent = container
        rt.location = ((i % 3) * SPACING, -(i // 3) * SPACING, 0)
        p = Part(name + "_mesh", seed=600 + i)
        extras = fn(p) or {}
        p.to_object(mats, parent=rt)
        for k, (efn, pivot) in extras.items():
            q = Part(k, seed=980 + i)
            efn(q)
            o = q.to_object(mats, pivot=pivot, parent=rt)
            o.name = k
        roots.append(rt)

    def before_export(_root):
        for rt in roots:
            rt.location = (0, 0, 0)
        bpy.context.view_layer.update()

    return container, {"kind": "props", "budget_kib": 60, "before_export": before_export,
                       "bake": {"distance": 0.35, "samples": 48}}
