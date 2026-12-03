"""Level 4 "Growing Enterprise" kit, loaded only when the player reaches level 4.

Roots (each at the origin in the GLB):
  l4_forklift   yellow counterbalance forklift, 2.3 m long with the forks, 1.1 m wide; forks point along +X.
                Moving node 'forks' (carriage, backrest and tines) slides up local Y in three.js. Anchor
                'seat_spot' is where the driver sits, 'load_spot' the middle of the tines.
  l4_stall      Rusty Pike's stall by the gate: a trestle table under a striped awning with boxes of spare
                parts, 1.8 x 0.9 m, front (the customer side) at Blender -Y
  l4_porch      office porch: plank deck 3.2 x 1.5 m, two posts, a corrugated lean-to roof and a step,
                front at Blender -Y, the back edge (y +0.75) meets the office wall
  l4_ice_van    the heat wave's ice-cream van: a 1973 Bedford CF conversion, 4.8 m long, 1.84 m wide, 2.74 m to
                the roof (4.0 m to the top of the fibreglass 99 on it). Nose along +X; the serving hatch on the kerb
                side, Blender +Y (three.js -Z), cut back into the body with the van's inside behind it. Wheel nodes
                'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr' (pivots at the hubs, spin about local Y). Anchors
                'man_spot' (where the van man stands, inside at the hatch) and 'hatch_spot' (the customer at the
                counter). The lettering (dairy name, price board, ICES, plates, MIND THAT CHILD) is painted on in
                the game, on the flat panels left for it.
"""
import math

import bpy

from ivlib.geo import LAMP, METAL, PAINT, Part
from ivlib.scene import anchor, root

SPACING = 3.2
SD = "steel_dark"


def forklift(p, rt, mats):
    yl, bk = "yellow", "black"
    # chassis and counterweight
    p.box((-0.05, 0, 0.42), (1.3, 1.0, 0.42), yl, bevel=0.04, dirt=0.25)
    p.box((-0.78, 0, 0.55), (0.34, 1.04, 0.66), "#2c2f33", METAL, bevel=0.06, dirt=0.3)
    p.box((-0.05, 0, 0.66), (1.0, 0.9, 0.08), SD, METAL, seg=0)                      # floor plate
    for x, y in ((0.42, 0.52), (0.42, -0.52), (-0.5, 0.52), (-0.5, -0.52)):          # wheels
        r = 0.24 if x > 0 else 0.2
        p.cyl((x, y, r), r, 0.2, bk, axis="Y", segs=16)
        p.cyl((x, y + (0.101 if y > 0 else -0.101), r), r * 0.5, 0.01, "steel", METAL, axis="Y", segs=10, smooth=False)
    # seat, wheel, levers
    p.box((-0.3, 0, 0.86), (0.36, 0.44, 0.14), bk, bevel=0.03)
    p.box((-0.45, 0, 1.08), (0.08, 0.44, 0.4), bk, bevel=0.03)
    p.cyl((0.2, 0, 1.0), 0.02, 0.36, SD, METAL, rot=(0, -30, 0), segs=6)
    p.cyl((0.28, 0, 1.15), 0.12, 0.025, bk, rot=(0, -30, 0), segs=14)
    for y in (-0.08, 0.0, 0.08):
        p.cyl((0.32, y + 0.25, 0.92), 0.012, 0.22, SD, METAL, segs=6)
        p.sphere((0.32, y + 0.25, 1.03), 0.025, "red", segs=(6, 4))
    # overhead guard
    for x in (-0.55, 0.38):
        for y in (-0.42, 0.42):
            p.box((x, y, 1.42), (0.05, 0.05, 1.0), bk, METAL, seg=0, rot=(0, 6 if x > 0 else 0, 0))
    p.box((-0.08, 0, 1.94), (1.0, 0.9, 0.05), bk, METAL, seg=0)
    for x in (-0.4, -0.2, 0.0, 0.2):
        p.box((x, 0, 1.97), (0.04, 0.86, 0.03), "#3a3d41", METAL, seg=0, jitter=0)
    p.cyl((-0.5, -0.36, 2.04), 0.05, 0.1, "#ff9a1f", LAMP, segs=10)                 # beacon
    p.box((0.62, 0, 0.5), (0.04, 0.5, 0.05), yl, seg=0)                              # front lights bar
    for y in (-0.3, 0.3):
        p.cyl((0.65, y, 0.52), 0.04, 0.03, "lamp", LAMP, axis="X", segs=10)
    # mast: two channels and a cross head
    for y in (-0.3, 0.3):
        p.box((0.7, y, 1.08), (0.08, 0.1, 2.0), SD, METAL, seg=0)
    p.box((0.7, 0, 2.06), (0.1, 0.7, 0.08), SD, METAL, seg=0)
    p.cyl((0.74, 0, 1.2), 0.03, 1.6, "chrome", METAL, segs=8)                         # lift ram
    p.to_object(mats, parent=rt)

    fk = Part("forks", seed=811)
    fk.box((0.05, 0, 0.38), (0.06, 0.78, 0.62), SD, METAL, seg=0)                     # backrest
    for z in (0.18, 0.4, 0.62):
        fk.box((0.06, 0, z), (0.07, 0.8, 0.04), "#3a3d41", METAL, seg=0, jitter=0)
    for y in (-0.22, 0.22):
        fk.box((0.5, y, 0.03), (0.9, 0.12, 0.05), "steel", METAL, seg=0, bevel=0.01)
        fk.box((0.08, y, 0.25), (0.06, 0.12, 0.44), "steel", METAL, seg=0)
    fk.to_object(mats, parent=rt).location = (0.76, 0, 0.06)
    anchor("seat_spot", (-0.3, 0, 0.62), rt)
    anchor("load_spot", (1.26, 0, 0.2), rt)


def stall(p, rt, mats):
    # trestle table
    p.box((0, 0, 0.78), (1.8, 0.8, 0.05), "wood", bevel=0.01)
    for x in (-0.75, 0.75):
        for y in (-0.3, 0.3):
            p.box((x, y, 0.39), (0.06, 0.06, 0.78), "wood_dark", seg=0)
    # awning poles and the striped canopy, sloping to the front
    for x in (-0.86, 0.86):
        p.box((x, 0.38, 1.1), (0.05, 0.05, 2.2), "wood_dark", seg=0)
        p.box((x, -0.42, 0.95), (0.05, 0.05, 1.9), "wood_dark", seg=0)
    for k in range(8):
        x = -0.9 + 0.225 * (k + 0.5)
        p.box((x, -0.02, 2.0), (0.225, 1.0, 0.03), "red" if k % 2 == 0 else "cream", rot=(-14, 0, 0), seg=0, jitter=0)
    for k in range(8):   # scalloped valance at the front
        x = -0.9 + 0.225 * (k + 0.5)
        p.box((x, -0.5, 1.82), (0.2, 0.02, 0.12), "red" if k % 2 == 0 else "cream", seg=0, jitter=0)
    # boxes of parts, a bin of bolts and a hand-written board
    for k, (x, col) in enumerate(((-0.6, "#b88a52"), (-0.2, "#a8794a"), (0.25, "#b88a52"))):
        p.box((x, 0.05, 0.92), (0.32, 0.28, 0.22), col, seg=0)
        p.cyl((x, -0.09, 0.95), 0.05, 0.004, "#2f5d8a", axis="Y", segs=8, smooth=False)
    p.cyl((0.62, 0.0, 0.88), 0.14, 0.16, SD, METAL, segs=12)
    for k in range(6):
        a = k * 1.05
        p.cyl((0.62 + 0.07 * math.cos(a), 0.07 * math.sin(a), 0.97), 0.025, 0.03, "steel", METAL, segs=6)
    p.box((0, 0.36, 1.45), (1.1, 0.03, 0.42), "cream", seg=0, jitter=0)                # price board
    p.box((0, 0.345, 1.58), (0.8, 0.005, 0.06), "red", seg=0, jitter=0)
    for k in range(3):
        p.box((-0.2 + k * 0.2, 0.345, 1.42 - k * 0.0), (0.12, 0.005, 0.03), "#2c2621", seg=0, jitter=0)
    p.to_object(mats, parent=rt)
    anchor("keeper_spot", (0, 0.75, 0), rt)


def porch(p, rt, mats):
    # deck on short piers, planks across
    p.box((0, 0, 0.16), (3.2, 1.5, 0.08), "wood", bevel=0.01, dirt=0.25)
    for k in range(12):
        p.box((-1.6 + 3.2 / 12 * (k + 0.5), 0, 0.205), (0.012, 1.48, 0.006), "wood_dark", seg=0, jitter=0)
    for x in (-1.5, 0, 1.5):
        p.box((x, -0.6, 0.06), (0.12, 0.12, 0.12), "concrete", seg=0)
    p.box((0, -0.92, 0.07), (1.2, 0.34, 0.08), "wood", seg=0)                           # step
    # posts and a lean-to roof of corrugated steel
    for x in (-1.5, 1.5):
        p.box((x, -0.66, 1.3), (0.1, 0.1, 2.2), "wood_dark", seg=0)
    p.box((0, -0.66, 2.38), (3.3, 0.1, 0.1), "wood_dark", seg=0)
    p.box((0, -0.05, 2.5), (3.5, 1.7, 0.04), "#7d8a94", METAL, rot=(-9, 0, 0), seg=0, dirt=0.3)
    for k in range(14):
        p.box((-1.7 + 3.4 / 14 * (k + 0.5), -0.05, 2.53), (0.02, 1.68, 0.02), "#9aa5ad", METAL, rot=(-9, 0, 0), seg=0, jitter=0)
    # railing at the sides and a bench by the door
    for x in (-1.55, 1.55):
        p.box((x, 0.0, 0.62), (0.05, 1.3, 0.05), "wood_dark", seg=0)
        p.box((x, 0.0, 0.42), (0.04, 1.3, 0.04), "wood_dark", seg=0)
    p.box((-0.9, 0.5, 0.45), (1.0, 0.36, 0.06), "wood", seg=0)
    for x in (-1.3, -0.5):
        p.box((x, 0.5, 0.31), (0.06, 0.3, 0.24), "wood_dark", seg=0)
    p.to_object(mats, parent=rt)


def ice_van(p, rt, mats):
    W = 1.84
    HY = W / 2
    cream, rasp, ch, bk = "#efe5cc", "#c4466a", "chrome", "black"
    glass, inside = "#3a4f5c", "#d8d2c2"
    # the raspberry skirt below the waist, all round
    p.prism([(-2.29, 0.5), (2.31, 0.5), (2.43, 0.62), (2.43, 1.08), (-2.29, 1.08)], W + 0.02, rasp, plane="XZ", dirt=0.3)
    # the cream cab: short sloping bonnet, raked windscreen
    p.prism([(1.08, 1.08), (2.42, 1.08), (2.36, 1.15), (2.22, 1.21), (1.98, 1.29), (1.72, 1.97), (1.62, 2.06), (1.08, 2.06)], W, cream, plane="XZ")
    # the box body: the road half solid, the kerb half cut round the serving hatch
    body = [(-2.28, 1.08), (1.1, 1.08), (1.1, 2.06), (1.02, 2.74), (-2.1, 2.74), (-2.22, 2.7), (-2.28, 2.58)]
    p.prism(body, HY, cream, plane="XZ", offset=-HY / 2)
    p.box((-0.59, HY / 2, 1.25), (3.38, HY, 0.34), cream, seg=0)                                    # below the hatch
    p.prism([(-2.28, 2.28), (1.074, 2.28), (1.02, 2.74), (-2.1, 2.74), (-2.22, 2.7), (-2.28, 2.58)], HY, cream, plane="XZ", offset=HY / 2)
    p.box((-1.9, HY / 2, 1.85), (0.76, HY, 0.86), cream, seg=0)                                     # beside it, at the back
    p.prism([(0.42, 1.42), (1.1, 1.42), (1.1, 2.06), (1.074, 2.28), (0.42, 2.28)], HY, cream, plane="XZ", offset=HY / 2)
    # inside the hatch: the back wall with its shelves, the counter, the soft-ice machine, the cone tube, the light
    p.box((-0.55, 0.012, 1.85), (1.94, 0.02, 0.86), inside, seg=0, jitter=0)
    for z in (1.78, 2.06):
        p.box((-0.55, 0.06, z), (1.9, 0.1, 0.025), "wood_dark", seg=0, jitter=0)
    for k in range(9):
        p.box((-1.4 + k * 0.2, 0.06, 1.85), (0.1, 0.08, 0.12), ["#c4466a", "#e8b33a", "#5a8fc4", "#7a4a2e", "#f3efe4"][k % 5], seg=0)
    p.box((-0.55, HY + 0.06, 1.445), (2.06, 0.32, 0.05), "steel", METAL, seg=0)                     # the counter, out over the kerb
    p.box((-0.55, HY + 0.215, 1.4), (2.06, 0.02, 0.1), ch, METAL, seg=0)
    p.box((-1.18, 0.4, 1.68), (0.42, 0.36, 0.46), "steel", METAL, bevel=0.02, seg=0)               # soft-ice machine
    p.box((-1.18, 0.6, 1.8), (0.3, 0.06, 0.06), bk, seg=0)
    for dx in (-0.08, 0.08):
        p.cyl((-1.18 + dx, 0.62, 1.5), 0.025, 0.1, "steel", METAL, segs=8)
    p.cyl((0.2, 0.45, 1.62), 0.07, 0.34, "#c9d6dc", segs=12)                                         # cone tube
    for k in range(4):
        p.cyl((0.2, 0.45, 1.5 + k * 0.06), 0.055, 0.12, "#d6a45a", radius2=0.02, rot=(180, 0, 0), segs=10)
    p.box((-0.55, 0.45, 2.26), (1.8, 0.04, 0.03), "#fffbe8", LAMP, seg=0, jitter=0)                 # strip light
    # the hatch's chrome frame
    for x in (-1.54, 0.44):
        p.box((x, HY + 0.012, 1.85), (0.05, 0.03, 0.95), ch, METAL, seg=0)
    p.box((-0.55, HY + 0.012, 2.3), (2.04, 0.03, 0.05), ch, METAL, seg=0)
    # striped awning over the hatch, sloping out, with a scalloped valance
    n = 10
    for k in range(n):
        x = -1.6 + 2.1 / n * (k + 0.5)
        col = rasp if k % 2 == 0 else "#f6f2e8"
        p.box((x, HY + 0.27, 2.38), (2.1 / n, 0.56, 0.02), col, rot=(-20, 0, 0), seg=0, jitter=0)
        p.box((x, HY + 0.535, 2.22), (2.1 / n - 0.01, 0.015, 0.12), col, seg=0, jitter=0)
    # waist chrome strip, the raspberry band under the roof, door seams, handles
    for s in (-1, 1):
        p.box((0.06, s * (HY + 0.012), 1.11), (4.66, 0.02, 0.035), ch, METAL, seg=0)
        p.box((-0.62, s * (HY + 0.004), 2.6), (3.22, 0.01, 0.09), rasp, seg=0, jitter=0)
        p.box((1.11, s * (HY + 0.006), 1.36), (0.012, 0.01, 1.4), bk, seg=0, jitter=0)
        p.box((2.0, s * (HY + 0.006), 0.98), (0.012, 0.01, 0.9), bk, seg=0, jitter=0)
        p.box((1.3, s * (HY + 0.02), 1.33), (0.12, 0.03, 0.025), ch, METAL, seg=0)
        p.box((1.92, s * (HY + 0.1), 1.62), (0.03, 0.2, 0.03), bk, seg=0)                          # mirror arm
        p.box((1.93, s * (HY + 0.22), 1.66), (0.05, 0.11, 0.17), bk, bevel=0.015, seg=0)            # mirror
    p.box((-2.33, 0, 1.6), (0.01, 0.012, 1.9), bk, seg=0, jitter=0)                                  # the back doors' join
    p.box((-2.34, -0.14, 1.36), (0.03, 0.16, 0.03), ch, METAL, seg=0)
    # glass: windscreen, the cab's side windows (one prism through the cab), the back doors' windows
    p.box((1.87, 0, 1.64), (0.02, 1.62, 0.7), glass, METAL, rot=(0, -20.9, 0), seg=0, jitter=0)
    p.prism([(1.16, 1.42), (1.86, 1.42), (1.7, 1.93), (1.16, 1.93)], W + 0.016, glass, METAL, plane="XZ", jitter=0)
    for y in (-0.45, 0.45):
        p.box((-2.285, y, 1.82), (0.02, 0.6, 0.4), glass, METAL, seg=0, jitter=0)
    for y in (-0.42, 0.3):
        p.box((1.96, y, 1.5), (0.02, 0.018, 0.46), bk, rot=(0, -20.9, 0), seg=0, jitter=0)          # wipers
    # the front: chrome-ringed grille, round lamps in chrome bezels, indicators, bumpers, plates' backing
    p.box((2.44, 0, 0.84), (0.03, 1.0, 0.3), ch, METAL, seg=0)
    p.box((2.455, 0, 0.84), (0.02, 0.92, 0.24), bk, seg=0)
    for k in range(4):
        p.box((2.47, 0, 0.75 + k * 0.06), (0.012, 0.9, 0.018), ch, METAL, seg=0, jitter=0)
    p.box((2.475, 0, 0.99), (0.02, 0.16, 0.05), ch, METAL, seg=0)
    for s in (-1, 1):
        p.cyl((2.445, s * 0.68, 0.86), 0.13, 0.03, ch, METAL, axis="X", segs=18)
        p.cyl((2.465, s * 0.68, 0.86), 0.105, 0.02, "#f6f2df", LAMP, axis="X", segs=18)
        p.box((2.44, s * 0.7, 0.66), (0.03, 0.14, 0.06), "#f09a28", seg=0)
        p.box((-2.305, s * 0.74, 0.82), (0.03, 0.07, 0.14), "#b51e1a", seg=0)                     # tail lamps
        p.box((-2.305, s * 0.74, 0.68), (0.03, 0.07, 0.06), "#f09a28", seg=0)
    p.box((2.5, 0, 0.57), (0.12, W + 0.06, 0.12), ch, METAL, bevel=0.02, seg=0)
    p.box((-2.36, 0, 0.57), (0.12, W + 0.02, 0.12), ch, METAL, bevel=0.02, seg=0)
    # chassis in the shadow, the wheel wells and their black arches
    p.box((0.05, 0, 0.44), (4.2, 1.5, 0.16), bk, seg=0, dirt=0.4)
    for x in (-1.42, 1.52):
        p.prism([(x + 0.41 * math.cos(a), 0.34 + 0.41 * math.sin(a)) for a in [k * math.pi / 12 for k in range(13)]], W + 0.03, "#0e0e10", plane="XZ", jitter=0)
        for s in (-1, 1):
            pts = [(x + 0.44 * math.cos(k * math.pi / 10), 0.34 + 0.44 * math.sin(k * math.pi / 10)) for k in range(11)]
            for a, b in zip(pts, pts[1:]):
                p.beam((a[0], s * (HY + 0.03), a[1]), (b[0], s * (HY + 0.03), b[1]), 0.06, bk, PAINT)
    # the roof: the big fibreglass 99 on its plinth, the chime horn at the front
    p.cyl((-1.35, 0, 2.8), 0.24, 0.1, bk, segs=16)
    p.cyl((-1.35, 0, 3.2), 0.02, 0.72, "#d6a45a", radius2=0.27, segs=18)
    for r, sz, z in ((0.27, 0.55, 3.58), (0.21, 0.55, 3.73), (0.14, 0.6, 3.86), (0.07, 0.8, 3.96)):
        p.sphere((-1.35, 0, z), r, "#f7f0df", segs=(16, 8), scale=(1, 1, sz))
    p.cyl((-1.35, 0, 4.03), 0.03, 0.08, "#f7f0df", radius2=0.0, segs=10)
    p.box((-1.22, 0.05, 3.8), (0.06, 0.06, 0.4), "#5a3a20", rot=(0, 26, 0), seg=0)                # the flake
    p.cyl((0.86, 0, 2.88), 0.03, 0.26, "steel", METAL, axis="X", radius2=0.13, caps=False, segs=14)
    p.box((0.7, 0, 2.82), (0.12, 0.1, 0.1), bk, seg=0)
    p.to_object(mats, parent=rt)
    # wheels: tyre, chrome hub cap, nut; each its own node so the game can roll them
    for name, x, s in (("wheel_fl", 1.52, -1), ("wheel_fr", 1.52, 1), ("wheel_rl", -1.42, -1), ("wheel_rr", -1.42, 1)):
        w = Part(name, seed=900)
        w.cyl((0, 0, 0), 0.34, 0.22, "rubber", axis="Y", segs=20)
        w.cyl((0, s * 0.112, 0), 0.19, 0.01, ch, METAL, axis="Y", segs=16, smooth=False)
        w.cyl((0, s * 0.12, 0), 0.05, 0.01, bk, axis="Y", segs=8, smooth=False)
        w.to_object(mats, parent=rt).location = (x, s * (HY - 0.07), 0.34)
    anchor("man_spot", (-0.45, 0.45, 1.0), rt)
    anchor("hatch_spot", (-0.55, HY + 0.6, 0), rt)


ITEMS = {"l4_forklift": forklift, "l4_stall": stall, "l4_porch": porch, "l4_ice_van": ice_van}


def build(mats):
    container = root("level4")
    roots = []
    for i, (name, fn) in enumerate(ITEMS.items()):
        rt = root(name)
        rt.parent = container
        rt.location = (i * SPACING * 1.4, 0, 0)
        p = Part(name + "_mesh", seed=800 + i)
        fn(p, rt, mats)
        roots.append(rt)

    def before_export(_root):
        for rt in roots:
            rt.location = (0, 0, 0)
        bpy.context.view_layer.update()

    return container, {"kind": "props", "budget_kib": 170, "before_export": before_export,
                       "bake": {"distance": 0.3, "samples": 48}}
