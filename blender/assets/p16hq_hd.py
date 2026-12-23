"""The corporation's headquarters on the town square, HD (Level 16, build 0.67; plans/level16_square.png, approved 22 Dec 2026).

Three storeys of brown brick and pale concrete with long windows, an open glass lobby behind the doors: the first crate machine
stands there on a plinth, restored, beside the brass clock; the contract board hangs on the back wall, the legacy collection in
glass cases along the sides. Rectangle and doors are plans/act4_layout.json, "square". The game places every model of the square
at world (32, 25) of the square's own scene.

Nodes: hq_base (floor, back and side walls of the lobby, what stands in it), hq_front (the south wall of the ground floor: fades),
hq_up (the two storeys and the roof above: fades), hq_doorL, hq_doorR (empties: glass doors, slide along x), hq_flags,
hq_lamps (the lobby's ceiling lamps), hq_winlit (the windows' panes: lit at dusk), hq_clock (the brass clock).
Anchors: hq_sign, hq_board, hq_plinth (where the crate machine stands), hq_clockF, hq_case0 .. hq_case7, hq_ribbonL, hq_ribbonR.
"""
import numpy as np

from ivlib import hall as H
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(32.0, 25.0)
BRICKC, STONE, PALE, FRAME, GLASS, DARK, BRASS, WOOD, WOOD_D, CARPET, WHITE, GREEN, STEEL, RED = "#7d4a34", "#cfc8b6", "#ddd6c6", "#3a3d3f", "#8fa9b2", "#26292b", "#c79a3a", "#9a6a3e", "#6d4a30", "#6f2f2b", "#e8e4d8", "#33503f", "#9aa0a4", "#b3261e"
X0, Z0, X1, Z1 = 20.0, 2.0, 44.0, 13.0
DOOR, G, FL, TOP = (30.6, 33.4), 3.5, 3.1, 9.9


def build(mats):
    mats = flag_materials(mats)
    r = root("p16hq_hd")
    P = {n: HDPart(n, seed=8700 + i) for i, n in enumerate(("hq_base", "hq_front", "hq_up", "hq_flags", "hq_lamps", "hq_winlit", "hq_clock"))}
    # ============================================================================ the lobby: a stone floor, a red carpet, panelled walls
    p = P["hq_base"]
    w.box(p, X0, Z0, X1, Z1, -0.1, 0.03, STONE, PAINT, jitter=0.01)
    for i, x in enumerate(np.arange(X0 + 0.4, X1 - 0.5, 1.45)):
        for k, z in enumerate(np.arange(Z0 + 0.4, Z1 - 0.5, 1.45)):
            w.box(p, x, z, min(x + 1.43, X1 - 0.3), min(z + 1.43, Z1 - 0.3), 0.03, 0.036, "#b9b19d" if (i + k) % 2 else "#d8d1bf", PAINT, jitter=0.015)
    w.box(p, 30.9, 6.6, 33.1, Z1, 0.036, 0.046, CARPET, PAINT, jitter=0.03)
    for z0, z1, at, sg, ax, a, b in ((0, 0, Z0, -1, "x", X0, X1), (0, 0, X0, -1, "z", Z0 + H.T, Z1 - H.T), (0, 0, X1, 1, "z", Z0 + H.T, Z1 - H.T)):
        holes = [(6.4, 8.4, 1.1, 2.7), (9.6, 11.6, 1.1, 2.7)] if ax == "z" else []
        H.wall(w, p, ax, a, b, at, sg, G, BRICKC, holes)
        for q in holes:
            H.window(w, p, ax, *q, at, sg, 3, FRAME)
    for x in np.arange(X0 + 0.3, X1 - 0.4, 1.17):                                                               # wood panels along the back wall
        w.box(p, x, Z0 + 0.23, x + 1.13, Z0 + 0.27, 0.1, 2.5, WOOD, PAINT, jitter=0.05, bevel=0.01)
    w.box(p, X0 + 0.24, Z0 + 0.22, X1 - 0.24, Z0 + 0.3, 2.5, 2.58, BRASS, METAL)
    for x in (27.6, 34.6):                                                                                    # four columns carry the floors above
        for z in (5.4, 10.4):
            w.box(p, x - 0.22, z - 0.22, x + 0.22, z + 0.22, 0.03, G, PALE, PAINT, bevel=0.03)
            w.box(p, x - 0.26, z - 0.26, x + 0.26, z + 0.26, 0.03, 0.22, BRASS, METAL, bevel=0.02)
    w.box(p, 21.2, 3.6, 26.4, 7.2, 0.03, 0.2, PALE, PAINT, bevel=0.03)                                                 # the plinth of the first crate machine, a rope round it
    w.box(p, 21.35, 3.75, 26.25, 7.05, 0.2, 0.215, GREEN, PAINT)
    for x in (21.3, 23.0, 24.7, 26.3):
        w.cyl(p, x, 7.5, 0.036, 0.13, 0.03, BRASS, METAL, segs=14)
        w.cyl(p, x, 7.5, 0.06, 0.022, 0.86, BRASS, METAL, segs=8)
        w.cyl(p, x, 7.5, 0.92, 0.045, 0.07, BRASS, METAL, segs=10)
    for a, b in ((21.3, 23.0), (23.0, 24.7), (24.7, 26.3)):
        p.hose(w.B(a, 0.9, 7.5), w.B(b, 0.9, 7.5), 0.22, 0.022, RED, PAINT, n=8, segs=6)
    w.box(p, 35.4, 5.2, 39.4, 5.8, 0.03, 1.05, WOOD, PAINT, bevel=0.02)                                              # the reception desk
    w.box(p, 35.3, 5.1, 39.5, 5.95, 1.05, 1.12, WOOD_D, PAINT, bevel=0.015)
    for k in range(5):
        w.box(p, 35.55 + k * 0.78, 5.8, 36.2 + k * 0.78, 5.815, 0.2, 0.92, WOOD_D, PAINT)
    w.box(p, 38.6, 5.25, 39.0, 5.55, 1.12, 1.24, WHITE, PAINT, bevel=0.03)                                             # a telephone, papers, a plant
    w.box(p, 36.2, 5.3, 36.6, 5.7, 1.12, 1.14, WHITE, PAINT)
    for x, z in ((20.8, 12.0), (43.2, 12.0), (43.2, 3.0)):
        w.cyl(p, x, z, 0.036, 0.3, 0.5, "#8c5238", PAINT, segs=18, radius2=0.36)
        for k in range(9):
            a = k * 2 * np.pi / 9
            w.beam(p, (x, 0.5, z), (x + np.cos(a) * 0.42, 1.15 + 0.25 * (k % 3), z + np.sin(a) * 0.42), 0.09, "#4f7a3e" if k % 2 else "#3f6632", PAINT)
    cases = [(28.2, 3.0), (29.9, 3.0), (34.1, 3.0), (41.8, 5.4), (41.8, 7.2), (41.8, 9.0), (22.2, 9.2), (22.2, 10.9)]
    for i, (x, z) in enumerate(cases):                                                                        # the legacy collection's cases: a plinth, brass corners; the glass is the game's
        w.box(p, x - 0.55, z - 0.4, x + 0.55, z + 0.4, 0.036, 0.78, WOOD_D, PAINT, bevel=0.02)
        w.box(p, x - 0.58, z - 0.43, x + 0.58, z + 0.43, 0.78, 0.84, BRASS, METAL, bevel=0.01)
        for a in (-0.55, 0.55):
            for b in (-0.4, 0.4):
                w.box(p, x + a - 0.015, z + b - 0.015, x + a + 0.015, z + b + 0.015, 0.84, 1.62, BRASS, METAL, jitter=0.0)
        for a, b, c, d in ((-0.57, -0.42, 0.57, -0.38), (-0.57, 0.38, 0.57, 0.42), (-0.57, -0.42, -0.53, 0.42), (0.53, -0.42, 0.57, 0.42)):
            w.box(p, x + a, z + b, x + c, z + d, 1.62, 1.66, BRASS, METAL, jitter=0.0)
        w.box(p, x - 0.3, z + 0.43, x + 0.3, z + 0.44, 0.56, 0.7, BRASS, METAL)
        anchor(f"hq_case{i}", w.B(x, 0.85, z), r)
    w.box(p, 36.0, Z0 + 0.28, 40.6, Z0 + 0.36, 0.95, 2.75, WOOD_D, PAINT, bevel=0.02)                                    # the contract board's frame; its face is the game's
    # ============================================================================ the brass clock on its bracket, between the machine and the carpet
    p = P["hq_clock"]
    w.box(p, 27.05, Z0 + 0.3, 27.45, Z0 + 0.62, 0.036, 2.0, WOOD_D, PAINT, bevel=0.03)
    w.box(p, 26.98, Z0 + 0.28, 27.52, Z0 + 0.68, 2.0, 2.1, WOOD, PAINT, bevel=0.02)
    bx, by = w.W(27.25, Z0 + 0.6)
    p.ring((bx, by, 1.62), 0.2, 0.165, 0.06, BRASS, METAL, axis="Y", segs=28)
    w.zcyl(p, 27.25, 1.62, Z0 + 0.6, Z0 + 0.625, 0.17, WHITE, PAINT, segs=28)
    w.box(p, 27.12, Z0 + 0.62, 27.38, Z0 + 0.63, 0.35, 1.2, "#c3d0d0", METAL)
    w.zcyl(p, 27.25, 0.62, Z0 + 0.63, Z0 + 0.65, 0.09, BRASS, METAL, segs=18)
    w.box(p, 27.24, Z0 + 0.63, 27.26, Z0 + 0.645, 0.7, 1.18, BRASS, METAL)
    # ============================================================================ the front of the ground floor: glass between stone piers, the doors in the middle
    p = P["hq_front"]
    piers = [X0 + 0.25, 22.6, 25.0, 27.4, 30.35, 33.65, 36.6, 39.0, 41.4, X1 - 0.25]
    for x in piers:
        w.box(p, x - 0.25, Z1 - 0.4, x + 0.25, Z1 + 0.06, 0.0, G, STONE, PAINT, bevel=0.02, jitter=0.02)
    for a, b in zip(piers, piers[1:]):
        if a > 30 and b < 34:
            continue
        w.box(p, a + 0.25, Z1 - 0.3, b - 0.25, Z1, 0.0, 0.5, BRICKC, H.BRICK, jitter=0.02)
        w.box(p, a + 0.25, Z1 - 0.2, b - 0.25, Z1 - 0.16, 0.5, 2.9, GLASS, METAL, jitter=0.0)
        for y in (0.5, 2.1, 2.86):
            w.box(p, a + 0.25, Z1 - 0.22, b - 0.25, Z1 - 0.13, y, y + 0.06, FRAME, METAL)
        w.box(p, (a + b) / 2 - 0.03, Z1 - 0.22, (a + b) / 2 + 0.03, Z1 - 0.13, 0.5, 2.9, FRAME, METAL)
    w.box(p, X0, Z1 - 0.35, X1, Z1 + 0.02, 2.92, G, PALE, PAINT)
    w.box(p, 30.6, Z1 - 0.3, 33.4, Z1, 2.5, 2.92, FRAME, METAL)
    w.box(p, 29.6, Z1 + 0.02, 34.4, Z1 + 2.2, 2.95, 3.2, PALE, PAINT, bevel=0.04)                                       # a porch on two brass-shod posts, two steps under it
    w.box(p, 29.7, Z1 + 2.2, 34.3, Z1 + 2.22, 2.98, 3.17, BRASS, METAL)
    for x in (29.85, 34.15):
        w.box(p, x - 0.12, Z1 + 1.9, x + 0.12, Z1 + 2.14, 0.0, 2.95, STONE, PAINT, bevel=0.02)
        w.box(p, x - 0.14, Z1 + 1.88, x + 0.14, Z1 + 2.16, 0.0, 0.2, BRASS, METAL)
    w.box(p, 29.6, Z1, 34.4, Z1 + 2.2, 0.0, 0.03, STONE, PAINT)
    for nme, a, b in (("hq_doorL", 30.6, 32.0), ("hq_doorR", 32.0, 33.4)):
        lf = HDPart(nme + "_m", seed=8720)
        w.box(lf, a + 0.02, Z1 - 0.46, b - 0.02, Z1 - 0.42, 0.06, 2.46, GLASS, METAL, jitter=0.0)
        for x0, x1, y0, y1 in ((a, b, 0.04, 0.16), (a, b, 2.4, 2.5), (a, a + 0.07, 0.04, 2.5), (b - 0.07, b, 0.04, 2.5)):
            w.box(lf, x0, Z1 - 0.48, x1, Z1 - 0.4, y0, y1, FRAME, METAL, jitter=0.0)
        c = b - 0.16 if a < 31 else a + 0.16
        w.cyl(lf, c, Z1 - 0.37, 0.9, 0.022, 0.6, BRASS, METAL, segs=8)
        e = anchor(nme, w.B((a + b) / 2, 0, Z1 - 0.44), r)
        w.under(lf, mats, e, ((a + b) / 2, 0, Z1 - 0.44))
    # ============================================================================ two storeys above: ribbon windows between concrete bands, a set-back roof
    p, lit = P["hq_up"], P["hq_winlit"]
    w.box(p, X0 - 0.12, Z0 - 0.12, X1 + 0.12, Z1 + 0.12, G, G + 0.32, PALE, PAINT, jitter=0.015, bevel=0.03)
    for f in range(2):
        y = G + 0.32 + f * FL
        for a, b, c, d in ((X0, Z1 - 0.3, X1, Z1), (X0, Z0, X1, Z0 + 0.3), (X0, Z0 + 0.3, X0 + 0.3, Z1 - 0.3), (X1 - 0.3, Z0 + 0.3, X1, Z1 - 0.3)):
            w.box(p, a, b, c, d, y, y + 0.9, BRICKC, H.BRICK, jitter=0.02)
            w.box(p, a, b, c, d, y + 2.5, y + FL, BRICKC, H.BRICK, jitter=0.02)
        for x in np.arange(X0 + 0.0, X1 + 0.01, 24.0 / 10):                                                         # piers between the windows
            x0, x1 = max(X0, x - 0.2), min(X1, x + 0.2)
            w.box(p, x0, Z1 - 0.3, x1, Z1 + 0.05, y, y + FL, STONE, PAINT, jitter=0.02)
            w.box(p, x0, Z0 - 0.05, x1, Z0 + 0.3, y, y + FL, STONE, PAINT, jitter=0.02)
        for z in np.arange(Z0, Z1 + 0.01, 11.0 / 5):
            z0, z1 = max(Z0, z - 0.2), min(Z1, z + 0.2)
            for a, b in ((X0 - 0.05, X0 + 0.3), (X1 - 0.3, X1 + 0.05)):
                w.box(p, a, z0, b, z1, y, y + FL, STONE, PAINT, jitter=0.02)
        for i in range(10):
            a, b = X0 + i * 2.4 + 0.2, X0 + (i + 1) * 2.4 - 0.2
            for z in (Z1 - 0.12, Z0 + 0.08):
                w.box(lit, a, z, b, z + 0.03, y + 0.9, y + 2.5, GLASS, METAL, jitter=0.02)
            for q in (a, (a + b) / 2 - 0.025, b - 0.05):
                w.box(p, q, Z1 - 0.14, q + 0.05, Z1 - 0.04, y + 0.9, y + 2.5, FRAME, METAL, jitter=0.0)
            for v in (0.9, 1.95, 2.44):
                w.box(p, a, Z1 - 0.14, b, Z1 - 0.04, y + v, y + v + 0.06, FRAME, METAL, jitter=0.0)
            w.box(p, a - 0.05, Z1, b + 0.05, Z1 + 0.09, y + 0.82, y + 0.9, STONE, PAINT)
        for i in range(5):
            a, b = Z0 + i * 2.2 + 0.2, Z0 + (i + 1) * 2.2 - 0.2
            for x in (X0 + 0.08, X1 - 0.12):
                w.box(lit, x, a, x + 0.03, b, y + 0.9, y + 2.5, GLASS, METAL, jitter=0.02)
                for q in (a, (a + b) / 2 - 0.025, b - 0.05):
                    w.box(p, x - 0.02, q, x + 0.06, q + 0.05, y + 0.9, y + 2.5, FRAME, METAL, jitter=0.0)
    y = G + 0.32 + 2 * FL
    w.box(p, X0 - 0.2, Z0 - 0.2, X1 + 0.2, Z1 + 0.2, y, y + 0.4, PALE, PAINT, bevel=0.03, jitter=0.015)
    w.box(p, X0 + 0.2, Z0 + 0.2, X1 - 0.2, Z1 - 0.2, y + 0.4, y + 0.42, "#4c4e4d", PAINT, jitter=0.02)
    for a, b, c, d in ((X0 - 0.2, Z0 - 0.2, X1 + 0.2, Z0), (X0 - 0.2, Z1, X1 + 0.2, Z1 + 0.2), (X0 - 0.2, Z0, X0, Z1), (X1, Z0, X1 + 0.2, Z1)):
        w.box(p, a, b, c, d, y + 0.4, y + 0.75, PALE, PAINT, jitter=0.015)
    w.box(p, 27.0, 4.2, 37.0, 9.4, y + 0.42, y + 2.3, "#a8a294", PAINT, bevel=0.04)                                         # the plant room; the sign's frame stands before it
    w.box(p, 26.8, 4.0, 37.2, 9.6, y + 2.3, y + 2.45, PALE, PAINT)
    for k in range(9):
        w.box(p, 27.6 + k * 1.05, 9.4, 28.3 + k * 1.05, 9.42, y + 0.9, y + 1.8, DARK, METAL)
    for x in np.linspace(24.4, 39.6, 7):
        w.box(p, x - 0.04, Z1 - 0.55, x + 0.04, Z1 - 0.47, y + 0.42, y + 2.0, FRAME, METAL)
        w.beam(p, (x, y + 1.7, Z1 - 0.55), (x, y + 0.5, Z1 - 1.5), 0.06, FRAME, METAL)
    for v in (0.95, 1.9):
        w.box(p, 24.4, Z1 - 0.5, 39.6, Z1 - 0.45, y + v, y + v + 0.06, FRAME, METAL)
    w.cyl(p, 41.0, 5.0, y + 0.42, 0.9, 1.5, "#87908f", METAL, segs=24)                                                      # the water tank
    w.cyl(p, 41.0, 5.0, y + 1.92, 0.95, 0.08, "#70797a", METAL, segs=24)
    p = P["hq_flags"]
    for i, (x, c) in enumerate(((27.0, GREEN), (28.2, "#23395b"), (35.8, "#23395b"), (37.0, GREEN))):                          # four flagpoles before the porch
        w.cyl(p, x, 16.6, 0.0, 0.05, 6.4, WHITE, PAINT, segs=10)
        w.cyl(p, x, 16.6, 0.0, 0.16, 0.12, STONE, PAINT, segs=14)
        w.cyl(p, x, 16.6, 6.4, 0.08, 0.1, BRASS, METAL, segs=10)
        for k in range(6):
            w.box(p, x + 0.06 + k * 0.2, 16.6 + 0.05 * np.sin(k * 1.3 + i) - 0.012, x + 0.265 + k * 0.2, 16.6 + 0.05 * np.sin(k * 1.3 + i) + 0.012, 5.35, 6.2, c, PAINT, jitter=0.02)
            w.box(p, x + 0.06 + k * 0.2, 16.6 + 0.05 * np.sin(k * 1.3 + i) - 0.015, x + 0.265 + k * 0.2, 16.6 + 0.05 * np.sin(k * 1.3 + i) + 0.015, 5.68, 5.86, "#d0a13a", PAINT, jitter=0.02)
    p = P["hq_lamps"]
    for x in (23.8, 29.2, 34.8, 40.4):
        for z in (4.8, 9.8):
            w.cyl(p, x, z, 2.9, 0.22, 0.1, "lamp", LAMP, segs=18)
    for n in P:
        P[n].to_object(mats, parent=r)
    for nme, at in (("hq_sign", (32.0, y + 1.42, Z1 - 0.42)), ("hq_board", (38.3, 1.85, Z0 + 0.37)), ("hq_plinth", (23.8, 0.215, 5.4)), ("hq_clockF", (27.25, 1.62, Z0 + 0.64)), ("hq_ribbonL", (29.85, 1.05, Z1 + 2.02)), ("hq_ribbonR", (34.15, 1.05, Z1 + 2.02))):
        anchor(nme, w.B(*at), r)
    meta = {"kind": "building", "budget_kib": 395,
            "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.025, "grain": 0.3,
                   "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 62, "px-normal": 512, "q-normal": 62}},
            "before_export": flags}
    meta["renders"] = shots("p16hq_hd", mats, meta, [("", ()), ("_lobby", ("hq_up", "hq_front", "hq_winlit", "hq_lamps", "hq_doorL_m", "hq_doorR_m"))], GREEN)
    return r, meta
