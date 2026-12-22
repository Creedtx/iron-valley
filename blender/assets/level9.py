"""Level 9 "Assembly Plant" goods, loaded only when the player reaches level 9.

l9_valve  a gate valve as Doris Kemp's bench makes them: a blue-painted iron body between two bolted flanges, the bonnet, a
          brass spindle and a red hand wheel. 0.36 m long (X), 0.40 m tall, its foot at the origin. Drawn by the hundred
          (the pallet, the warehouse, the lorry), so it is kept light.
"""
import math

import bpy

from ivlib.geo import METAL, Part
from ivlib.scene import anchor, root


def valve(p, rt, mats):
    body, y = "#34586f", 0.115
    p.cyl((0, 0, y), 0.06, 0.3, body, METAL, axis="X", segs=8)
    p.sphere((0, 0, y), 0.085, body, METAL, segs=(8, 5), scale=(1.05, 0.9, 1.0))
    for s in (-1, 1):
        p.cyl((s * 0.165, 0, y), 0.112, 0.03, body, METAL, axis="X", segs=10)
        p.cyl((s * 0.183, 0, y), 0.075, 0.008, "steel", METAL, axis="X", segs=8)
        for k in range(4):
            t = k * math.pi / 2 + math.pi / 4
            p.cyl((s * 0.165, math.cos(t) * 0.088, y + math.sin(t) * 0.088), 0.014, 0.045, "steel_dark", METAL, axis="X", segs=4)
    p.cyl((0, 0, y + 0.1), 0.06, 0.05, body, METAL, segs=8)
    p.cyl((0, 0, y + 0.135), 0.078, 0.022, "steel", METAL, segs=8)
    p.cyl((0, 0, y + 0.18), 0.032, 0.07, body, METAL, segs=6, radius2=0.022)
    p.cyl((0, 0, y + 0.245), 0.011, 0.075, "brass", METAL, segs=5)
    # the hand wheel: a rim of eight straight pieces, two spokes, the nut
    n, R, z = 8, 0.092, y + 0.262
    for k in range(n):
        a, b = k / n * math.tau, (k + 1) / n * math.tau
        p.beam((math.cos(a) * R, math.sin(a) * R, z), (math.cos(b) * R, math.sin(b) * R, z), 0.022, "red", METAL)
    for a in (0.4, 0.4 + math.pi / 2):
        p.beam((math.cos(a) * -R, math.sin(a) * -R, z), (math.cos(a) * R, math.sin(a) * R, z), 0.014, "red", METAL)
    p.cyl((0, 0, z + 0.014), 0.018, 0.016, "steel", METAL, segs=5)
    p.to_object(mats, parent=rt)
    anchor("wheel_spot", (0, 0, z), rt)


ITEMS = {"l9_valve": valve}


def build(mats):
    container = root("level9")
    for name, fn in ITEMS.items():
        rt = root(name)
        rt.parent = container
        fn(Part(name + "_mesh", seed=990), rt, mats)
    bpy.context.view_layer.update()
    return container, {"kind": "props", "budget_kib": 40, "bake": {"distance": 0.2, "samples": 48}}
