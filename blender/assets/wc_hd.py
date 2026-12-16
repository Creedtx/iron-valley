"""The works WCs, HD (build 0.57): a brick lean-to against the workshop's west gable, in the alley by the west fence,
drawn as the HD buildings are (one baked atlas: R occlusion, G wear, B grime; a normal map). facilities.py's
fac_wc_leanto is the simpler model the game uses with HD off: the same footprint, nodes and heights.

Where it stands (Blender X right, -Y the front towards the camera, Z up, the yard at z 0): the origin is on the gable's
outer face, at the lean-to's middle, so it runs x -1.0..0 (1.0 m out from the gable, leaving 0.9 m to the fence) and
y -1.29..1.29 (2.58 m along the gable, from the workshop's back wall line to just short of the gable window, which it
leaves clear). In the game: x -13.0..-12.0, z -10.5..-7.92.

What it is: two water closets of the kind a small works put up between the wars and kept, half-brick walls in
stretcher bond on two courses of blue engineering brick, a brick partition between them, limewashed inside. Each has a
ledged-and-braced plank door in the works' green, opening outwards (an outside WC's door does: there is no room to swing
it inside), hung on black strap hinges, a Suffolk thumb latch, an indicator bolt (VACANT / ENGAGED) and a gap top and
bottom for air. Inside: a white glazed pan with a black seat against the gable, a high-level cast-iron cistern on
brackets with its chain and pull, the flush pipe, a paper holder. The roof is corrugated galvanised sheet on a plate
bolted to the gable, a purlin and the west wall's plate, falling west to a half-round gutter and a downpipe at the
south-west corner; lead flashing where it meets the gable; a cast-iron vent pipe up the gable with its wire balloon.
On the south end, the face the yard sees: a white fireclay Belfast sink on cast brackets under a brass bib tap fed by a
lead pipe with its stopcock, a cake of carbolic soap, an enamel mug on a hook (drinking water) and the roller towel in
its white cabinet; a gully under the waste. A bulkhead lamp in its cage between the doors (wc_lamp, lit at dusk).

Nodes the game drives: wc_door_1 (the south compartment: GENTS) and wc_door_2 (LADIES), each pivoted on its hinge line
(north jamb), opening by turning local Y in three.js (negative); wc_lamp. The enamel plates (GENTS, LADIES, DRINKING
WATER, W.C., NOW WASH YOUR HANDS) and the indicator windows are the game's, as the smokers' corner plate is.

Brick, limewash and the roof sheets come from the game's building shader (game.js hdBldg): vertex alpha 1 brick,
0.25 limewash, 0.375 corrugated sheet whose ribs run along x (down this roof's fall, which is east-west, where the
workshop's and the canopy's run north-south), 0.5 bare metal, 0 anything else.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import root

BRICK, CORRX, LIME = 3, 4, 5                 # flag slots: merged into paint before export, the flag kept in vertex alpha
FLAGS = {"IV_Brick": 1.0, "IV_CorrX": 0.375, "IV_Lime": 0.25}

X0, T = -1.0, 0.115                           # the west face; half-brick walls
XI = X0 + T                                   # the west wall's inside face
Y0, Y1 = -1.29, 1.29                          # south (towards the yard) and north ends, outer faces
YS, YN = Y0 + T, Y1 - T                       # their inside faces
PT = 0.05                                     # half the partition (100 mm)
OPEN_W, OPEN_H = 0.70, 1.98                   # door openings
DOOR_C = ((YS - PT) / 2, (YN + PT) / 2)       # compartment middles: GENTS (south), LADIES (north)
EZW = 2.27                                    # top of the west wall
Z_IN, Z_OUT = 2.72, 2.36                      # the sheets' underside at the gable, at the west wall's outer face
OVH = 0.15                                    # the roof's overhang past the west wall
FLOOR = 0.06

BR, BLUE, CONC, LIMEC = "#9a4a35", "#4a4650", "#8f8a80", "#d9d1bd"
DOOR, DOOR_D = "#34503f", "#2c4436"           # the works' green (the workshop's doors), the shadowed side
TIMBER, TIMBER_D = "#6e5c48", "#5c4b3a"
GALV = ("#878c8f", "#82878a", "#8c9193", "#86867f")
IRON, LEAD, BRASS = "#2a2b2c", "#6f7377", "#a8893f"
CHINA, CHINA_D, SEAT = "#efede6", "#d6d3ca", "#1b1b1b"
DUST_COL = "#5b5a3c"


def slab(p, x0, x1, y0, y1, z0, z1, color, mat=PAINT, **kw):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    p.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), color, mat, **kw)


def hexa(p, pts, color, mat=PAINT, **kw):
    tmp = bmesh.new()
    v = [tmp.verts.new(Vector(q)) for q in pts]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        tmp.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    for f in tmp.faces:
        f.smooth = False
    p._merge(tmp, color, mat, **kw)


def zs(x):
    """the sheets' underside over x (they fall west)"""
    return Z_OUT + (x - X0) * (Z_IN - Z_OUT) / (0 - X0)


def sloped(p, x0, x1, y0, y1, dz0, dz1, color, mat=PAINT, **kw):
    """a solid following the fall: from zs + dz0 up to zs + dz1"""
    pts = [(x0, y0, zs(x0) + dz0), (x1, y0, zs(x1) + dz0), (x1, y1, zs(x1) + dz0), (x0, y1, zs(x0) + dz0),
           (x0, y0, zs(x0) + dz1), (x1, y0, zs(x1) + dz1), (x1, y1, zs(x1) + dz1), (x0, y1, zs(x0) + dz1)]
    hexa(p, pts, color, mat, **kw)


def end_wall(p, y0, y1, color=BR, mat=BRICK, x0=X0, x1=0.0, top=-0.012, **kw):
    """a wall across the lean-to from x0 to x1 whose top follows the roof's fall"""
    pts = [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0),
           (x0, y0, zs(x0) + top), (x1, y0, zs(x1) + top), (x1, y1, zs(x1) + top), (x0, y1, zs(x0) + top)]
    hexa(p, pts, color, mat, **kw)


def wc_pan(p, yc):
    """the pan against the gable, its seat, the high-level cistern on brackets, the flush pipe, the chain and pull"""
    x = -0.3
    p.cyl((x + 0.02, yc, FLOOR + 0.15), 0.11, 0.3, CHINA, PAINT, segs=14, radius2=0.13)          # the pedestal
    p.sphere((x - 0.02, yc, FLOOR + 0.33), 0.2, CHINA, PAINT, segs=(16, 8), scale=(1.15, 0.92, 0.42))   # the bowl
    p.cyl((x - 0.03, yc, FLOOR + 0.41), 0.15, 0.004, "#3d4a52", PAINT, segs=16)                  # water in it
    p.cyl((x - 0.03, yc, FLOOR + 0.425), 0.19, 0.025, SEAT, PAINT, segs=16)                       # the black seat
    p.box((-0.075, yc, FLOOR + 0.62), (0.02, 0.34, 0.38), SEAT, PAINT, rot=(0, -12, 0))           # its lid, up
    slab(p, -0.12, -0.0, yc - 0.12, yc + 0.12, FLOOR + 0.3, FLOOR + 0.42, CHINA_D, PAINT)         # the pan's back
    # the cistern: a cast-iron box on two brackets, the flush pipe down to the pan, the chain and its white pull
    cz = 2.02
    slab(p, -0.2, -0.02, yc - 0.21, yc + 0.21, cz, cz + 0.24, IRON, METAL)
    slab(p, -0.215, -0.02, yc - 0.225, yc + 0.225, cz + 0.24, cz + 0.26, IRON, METAL)             # its lid
    for dy in (-0.16, 0.16):
        p.prism([(-0.0, 0.0), (-0.2, 0.0), (-0.0, -0.18)], 0.025, IRON, METAL, plane="XZ", offset=yc + dy, center=(0, 0, cz))
    p.tube([(-0.11, yc - 0.12, cz), (-0.11, yc - 0.12, FLOOR + 0.62), (-0.12, yc - 0.06, FLOOR + 0.46)], 0.016, "#c9cbcc", METAL, segs=8)
    p.box((-0.2, yc + 0.17, cz + 0.08), (0.18, 0.02, 0.02), IRON, METAL)                           # the lever
    p.tube([(-0.29, yc + 0.17, cz + 0.07), (-0.29, yc + 0.17, 1.42)], 0.004, "#8a8a84", METAL, segs=4)   # the chain
    p.cyl((-0.29, yc + 0.17, 1.36), 0.018, 0.12, CHINA, PAINT, segs=10, radius2=0.012)            # PULL
    # the paper holder on the partition side
    side = 1 if yc < 0 else -1
    yw = -PT if yc < 0 else PT
    slab(p, -0.42, -0.26, yw - side * 0.06, yw, 0.72, 0.86, "#4a4f55", METAL)


def door_part(name, yh, seed):
    """a ledged-and-braced plank door hung on its hinge line (the opening's north jamb): its leaf runs south from yh.
    Built where it hangs; the game's node pivots at (X0, yh)."""
    d = HDPart(name, seed=seed)
    w, z0, z1 = 0.66, FLOOR + 0.1, 1.9                     # a gap at the foot and over the head
    y0, y1 = yh - 0.02 - w, yh - 0.02
    n = 5
    pw = w / n
    for k in range(n):                                     # the boards, outside face at the wall face
        ya, yb = y0 + k * pw + 0.0015, y0 + (k + 1) * pw - 0.0015
        slab(d, X0 - 0.002, X0 + 0.02, ya, yb, z0, z1 - (0.004 if k % 2 else 0.0), DOOR if k % 3 else DOOR_D, PAINT, wood=True, jitter=0.03)
    for z in (z0 + 0.12, (z0 + z1) / 2, z1 - 0.14):        # ledges and braces on the inside face
        slab(d, X0 + 0.02, X0 + 0.045, y0 + 0.03, y1 - 0.03, z - 0.06, z + 0.06, DOOR_D, PAINT, wood=True)
    for za, zb in ((z0 + 0.18, (z0 + z1) / 2 - 0.06), ((z0 + z1) / 2 + 0.06, z1 - 0.2)):
        a, b = Vector((X0 + 0.0325, y1 - 0.06, za)), Vector((X0 + 0.0325, y0 + 0.06, zb))   # braces rise away from the hinge
        c = (a + b) / 2
        L = (b - a).length
        ang = math.degrees(math.atan2(b.z - a.z, b.y - a.y))
        d.box(tuple(c), (0.025, L, 0.1), DOOR_D, PAINT, rot=(ang, 0, 0), wood=True)
    for z in (z0 + 0.12, z1 - 0.14):                       # black strap hinges across the boards, outside
        slab(d, X0 - 0.008, X0 - 0.002, y1 - 0.48, y1 + 0.01, z - 0.018, z + 0.018, IRON, METAL)
        d.cyl((X0 - 0.01, y1 + 0.012, z), 0.012, 0.07, IRON, METAL, segs=8)             # the knuckle
        for k in range(3):
            d.cyl((X0 - 0.009, y1 - 0.08 - k * 0.15, z), 0.006, 0.004, "#1b1b1b", METAL, axis="X", segs=6, smooth=False)
    # the Suffolk latch near the free edge: back plate, grip, thumb lever; the indicator bolt's brass plate above it
    yl = y0 + 0.09
    slab(d, X0 - 0.006, X0 - 0.002, yl - 0.02, yl + 0.02, 0.98, 1.22, IRON, METAL)
    d.tube([(X0 - 0.004, yl, 1.0), (X0 - 0.045, yl, 1.04), (X0 - 0.045, yl, 1.16), (X0 - 0.004, yl, 1.2)], 0.008, IRON, METAL, segs=6)
    d.box((X0 - 0.02, yl, 1.215), (0.03, 0.012, 0.008), IRON, METAL, rot=(0, 20, 0))
    slab(d, X0 - 0.005, X0 - 0.002, yl + 0.02, yl + 0.15, 1.27, 1.33, BRASS, METAL)                # the indicator plate
    slab(d, X0 + 0.045, X0 + 0.06, yl + 0.0, yl + 0.12, 1.28, 1.32, BRASS, METAL)                  # the bolt, inside
    return d


def build(mats):
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    r = root("wc_hd")
    b = HDPart("wc_hd_body", seed=2301)

    # ========================================================================== walls
    # the west wall: three piers, brick over the concrete lintels; the end walls and the partition under the fall
    piers = ((Y0, DOOR_C[0] - OPEN_W / 2), (DOOR_C[0] + OPEN_W / 2, DOOR_C[1] - OPEN_W / 2), (DOOR_C[1] + OPEN_W / 2, Y1))
    for y0, y1 in piers:
        slab(b, X0, XI, y0, y1, 0.0, EZW, BR, BRICK, jitter=0.02)
    for yc in DOOR_C:
        slab(b, X0, XI, yc - OPEN_W / 2, yc + OPEN_W / 2, OPEN_H + 0.15, EZW, BR, BRICK, jitter=0.02)
        slab(b, X0 - 0.006, XI, yc - OPEN_W / 2 - 0.11, yc + OPEN_W / 2 + 0.11, OPEN_H, OPEN_H + 0.15, CONC, PAINT, jitter=0.03)   # lintel
        slab(b, X0 - 0.01, XI, yc - OPEN_W / 2, yc + OPEN_W / 2, 0.0, FLOOR, CONC, PAINT, jitter=0.02)                               # threshold
        for s in (-1, 1):                                                                                                             # timber frame
            y = yc + s * (OPEN_W / 2 - 0.02)
            slab(b, X0 + 0.02, XI, y - 0.02, y + 0.02, FLOOR, OPEN_H, TIMBER_D, PAINT, wood=True)
        slab(b, X0 + 0.02, XI, yc - OPEN_W / 2, yc + OPEN_W / 2, OPEN_H - 0.04, OPEN_H, TIMBER_D, PAINT, wood=True)
    end_wall(b, Y0, YS, jitter=0.02)
    end_wall(b, YN, Y1, jitter=0.02)
    end_wall(b, -PT, PT, x0=XI, top=-0.03, jitter=0.02)
    slab(b, X0 - 0.012, X0, Y0 - 0.012, Y1, 0.0, 0.16, BLUE, BRICK, jitter=0.02)           # two courses of blue brick
    slab(b, X0 - 0.012, 0.0, Y0 - 0.012, Y0, 0.0, 0.16, BLUE, BRICK, jitter=0.02)
    slab(b, X0 - 0.006, 0.0, Y0 - 0.006, Y0, 0.16, 0.172, BLUE, BRICK, jitter=0.0)
    slab(b, X0 - 0.006, X0, Y0 - 0.006, Y1, 0.16, 0.172, BLUE, BRICK, jitter=0.0)
    # inside: concrete floors, limewash on every wall face (the gable's too)
    for yc in DOOR_C:
        ya, yb = (YS, -PT) if yc < 0 else (PT, YN)
        slab(b, XI, 0.0, ya, yb, 0.0, FLOOR, CONC, PAINT, jitter=0.02)
        slab(b, -0.012, 0.0, ya, yb, FLOOR, zs(0) - 0.02, LIMEC, LIME, jitter=0.02)
        slab(b, XI, XI + 0.01, ya, yb, FLOOR, EZW - 0.02, LIMEC, LIME, jitter=0.02)
        for y, sgn in ((ya, 1), (yb, -1)):
            end_wall(b, *sorted((y, y + sgn * 0.01)), color=LIMEC, mat=LIME, x0=XI + 0.01, x1=-0.012, top=-0.04, jitter=0.02)
        wc_pan(b, yc)

    # ========================================================================== the roof: plates, purlin, sheets, flashing
    slab(b, -0.075, 0.0, Y0, Y1, zs(0) - 0.12, zs(0) - 0.005, TIMBER_D, PAINT, wood=True)                 # the plate on the gable
    for y in (-0.95, -0.3, 0.3, 0.95):                                                                   # its coach bolts
        b.cyl((-0.078, y, zs(0) - 0.06), 0.012, 0.008, IRON, METAL, axis="X", segs=6, smooth=False)
    sloped(b, X0, XI, Y0 + T, Y1 - T, -0.08, -0.005, TIMBER_D, PAINT, wood=True)                          # the west wall's plate
    sloped(b, -0.54, -0.46, YS, YN, -0.15, -0.005, TIMBER, PAINT, wood=True)                              # the purlin
    rf = HDPart("wc_roof", seed=2302)
    sx0, sx1 = X0 - OVH, 0.0
    ys = [Y0 - 0.07 + k * (Y1 - Y0 + 0.14) / 4 for k in range(5)]
    for k in range(4):                                                                                   # four sheets, each lapping the next
        lift = 0.006 * (k % 2)
        sloped(rf, sx0, sx1, ys[k] - (0.035 if k else 0), ys[k + 1], lift, lift + 0.011, GALV[(k * 3) % 4], CORRX, jitter=0.0)
    for x in (sx0 + 0.05, -0.5, -0.06):                                                                  # hook bolts through the crowns
        for k in range(9):
            y = Y0 - 0.02 + k * (Y1 - Y0 + 0.04) / 8
            rf.cyl((x, y, zs(x) + 0.02), 0.009, 0.006, "#9a9e9f", METAL, segs=6, smooth=False)
    # lead flashing dressed down over the sheets and up the gable, under a mortar fillet
    sloped(rf, -0.14, 0.0, Y0 - 0.05, Y1 + 0.05, 0.021, 0.025, LEAD, METAL)
    slab(rf, -0.006, 0.0, Y0 - 0.05, Y1 + 0.05, zs(0) + 0.015, zs(0) + 0.17, LEAD, METAL)
    slab(rf, -0.02, 0.0, Y0 - 0.05, Y1 + 0.05, zs(0) + 0.17, zs(0) + 0.19, CONC, PAINT)
    # verges: a bargeboard on the south end (the yard's side), a plain one on the north; fascia, gutter, downpipe
    for y, k in ((Y0 - 0.075, 1), (Y1 + 0.075, -1)):
        pts = [(sx0, y - 0.012, zs(sx0) - 0.12), (sx1, y - 0.012, zs(sx1) - 0.12), (sx1, y + 0.012, zs(sx1) - 0.12), (sx0, y + 0.012, zs(sx0) - 0.12),
               (sx0, y - 0.012, zs(sx0) + 0.04), (sx1, y - 0.012, zs(sx1) + 0.04), (sx1, y + 0.012, zs(sx1) + 0.04), (sx0, y + 0.012, zs(sx0) + 0.04)]
        hexa(rf, pts, TIMBER_D, PAINT, wood=True, jitter=0.04)
    slab(rf, sx0 - 0.02, sx0, Y0 - 0.09, Y1 + 0.09, zs(sx0) - 0.14, zs(sx0) + 0.02, TIMBER_D, PAINT, wood=True)
    gx, gz = sx0 - 0.07, zs(sx0) - 0.09
    rf.tube([(gx, Y1 + 0.06, gz + 0.012), (gx, Y0 - 0.02, gz)], 0.05, IRON, METAL, segs=10)                # half-round, falling south
    for k in range(4):
        y = Y1 - 0.2 - k * (Y1 - Y0 - 0.4) / 3
        slab(rf, gx - 0.01, sx0 - 0.02, y - 0.012, y + 0.012, gz - 0.055, gz - 0.045, IRON, METAL)
    dp = [(gx, Y0 - 0.02, gz - 0.02), (gx, Y0 - 0.02, gz - 0.2), (X0 - 0.06, Y0 - 0.06, gz - 0.38), (X0 - 0.06, Y0 - 0.06, 0.22), (X0 - 0.06, Y0 - 0.14, 0.07)]
    b.tube(dp, 0.038, IRON, METAL, segs=10)
    for z in (0.7, 1.5):
        slab(b, X0 - 0.11, X0 - 0.01, Y0 - 0.075, Y0 - 0.045, z - 0.02, z + 0.02, IRON, METAL)          # pipe clips
    slab(b, X0 - 0.2, X0 + 0.06, Y0 - 0.32, Y0 - 0.06, 0.0, 0.025, IRON, METAL)                          # the gully grid
    # the soil vent: up the gable at the north end, a wire balloon on its top
    vy = Y1 - 0.25
    b.tube([(-0.07, vy, zs(-0.07) + 0.02), (-0.07, vy, 3.75)], 0.048, IRON, METAL, segs=10)
    b.cyl((-0.07, vy, zs(-0.07) + 0.05), 0.075, 0.06, LEAD, METAL, segs=12)                                 # its slate collar
    for z in (3.05, 3.55):
        slab(b, -0.13, -0.0, vy - 0.06, vy + 0.06, z - 0.015, z + 0.015, IRON, METAL)
    b.sphere((-0.07, vy, 3.81), 0.06, "#3a3d41", METAL, segs=(8, 5), scale=(1, 1, 1.2))

    # ========================================================================== the south end: sink, tap, mug, towel
    sxc, sw, sd = -0.55, 0.6, 0.42
    y0s, y1s = Y0 - sd, Y0
    zt = 0.9
    slab(b, sxc - sw / 2, sxc + sw / 2, y0s, y1s - 0.005, zt - 0.05, zt - 0.0, CHINA_D, PAINT)             # the floor of the bowl
    slab(b, sxc - sw / 2, sxc + sw / 2, y0s, y1s - 0.005, zt - 0.24, zt - 0.17, CHINA, PAINT)              # its base
    for x0, x1, y0, y1 in ((sxc - sw / 2, sxc + sw / 2, y0s, y0s + 0.045), (sxc - sw / 2, sxc + sw / 2, y1s - 0.05, y1s - 0.005),
                           (sxc - sw / 2, sxc - sw / 2 + 0.045, y0s, y1s), (sxc + sw / 2 - 0.045, sxc + sw / 2, y0s, y1s)):
        slab(b, x0, x1, y0, y1, zt - 0.24, zt, CHINA, PAINT, jitter=0.01)
    slab(b, sxc - sw / 2 + 0.045, sxc + sw / 2 - 0.045, y0s + 0.045, y1s - 0.05, zt - 0.17, zt - 0.05, "#c9c5ba", PAINT)   # inside the bowl
    for dx in (-0.2, 0.2):                                                                                       # cast brackets
        b.prism([(0.0, 0.0), (-0.36, 0.0), (0.0, -0.36)], 0.03, IRON, METAL, plane="YZ", offset=sxc + dx, center=(0, Y0, zt - 0.24))
    b.tube([(sxc, y0s + 0.2, zt - 0.24), (sxc, y0s + 0.2, 0.12), (sxc, y0s + 0.16, 0.04)], 0.02, LEAD, METAL, segs=8)   # the waste
    slab(b, sxc - 0.12, sxc + 0.12, y0s + 0.06, y0s + 0.3, 0.0, 0.02, IRON, METAL)                             # its gully
    # the cold main up the wall in lead, a stopcock, across to the brass bib tap over the sink
    px = sxc + 0.35
    b.tube([(px, Y0 - 0.025, 0.0), (px, Y0 - 0.025, 1.08), (sxc + 0.05, Y0 - 0.025, 1.08)], 0.013, LEAD, METAL, segs=8)
    b.cyl((px, Y0 - 0.045, 0.42), 0.022, 0.05, BRASS, METAL, axis="Y", segs=8)
    b.cyl((px, Y0 - 0.075, 0.42), 0.006, 0.04, BRASS, METAL, axis="Y", segs=6)
    b.box((px, Y0 - 0.09, 0.42), (0.06, 0.008, 0.012), IRON, METAL)
    b.tube([(sxc + 0.05, Y0 - 0.025, 1.08), (sxc, Y0 - 0.025, 1.08), (sxc, Y0 - 0.13, 1.08), (sxc, Y0 - 0.16, 1.03)], 0.014, BRASS, METAL, segs=8)
    b.cyl((sxc, Y0 - 0.1, 1.12), 0.008, 0.06, BRASS, METAL, segs=6)
    b.box((sxc, Y0 - 0.1, 1.155), (0.07, 0.012, 0.01), BRASS, METAL)
    b.box((sxc, Y0 - 0.1, 1.155), (0.012, 0.07, 0.01), BRASS, METAL)
    b.box((sxc - 0.16, Y0 - 0.06, zt + 0.012), (0.085, 0.05, 0.026), "#b8572a", PAINT)                         # carbolic soap
    # the mug on its hook by the corner, the roller towel in its white cabinet by the gable
    mx = X0 + 0.14
    b.cyl((mx, Y0 - 0.03, 1.22), 0.005, 0.06, IRON, METAL, axis="Y", segs=6)
    b.cyl((mx, Y0 - 0.075, 1.12), 0.042, 0.095, "#e9e6dc", PAINT, segs=12)
    b.cyl((mx, Y0 - 0.075, 1.168), 0.043, 0.008, "#2b4a7a", PAINT, segs=12)                                    # its blue rim
    b.tube([(mx, Y0 - 0.032, 1.145), (mx, Y0 - 0.03, 1.2)], 0.007, "#e9e6dc", PAINT, segs=6)                    # the handle
    tx = -0.14
    slab(b, tx - 0.11, tx + 0.11, Y0 - 0.1, Y0, 1.16, 1.52, "#e8e4da", PAINT, jitter=0.01)
    slab(b, tx - 0.09, tx + 0.09, Y0 - 0.06, Y0 - 0.04, 0.82, 1.16, "#d8d4c8", PAINT, jitter=0.02)              # the towel's loop
    slab(b, tx - 0.09, tx + 0.09, Y0 - 0.09, Y0 - 0.07, 0.86, 1.16, "#cfcabd", PAINT, jitter=0.02)
    slab(b, -0.98, 0.0, Y0 - 0.002, Y0, 0.172, 0.4, "#5f5048", PAINT, jitter=0.03)                             # splashes, the damp at the foot

    # ========================================================================== a concrete path along the doors, the bulkhead lamp
    slab(b, X0 - 0.75, X0, Y0 - 0.5, Y1, -0.01, 0.012, CONC, PAINT, jitter=0.03)
    lp = HDPart("wc_lamp", seed=2303)
    lp.sphere((X0 - 0.06, 0.0, 2.1), 0.075, "lamp", LAMP, segs=(10, 6), scale=(0.7, 1.4, 0.9))
    b.box((X0 - 0.03, 0.0, 2.1), (0.05, 0.24, 0.17), IRON, METAL)                                              # the bulkhead's body
    for k in range(3):
        b.box((X0 - 0.11, -0.07 + k * 0.07, 2.1), (0.008, 0.008, 0.15), IRON, METAL)                            # its cage
    b.tube([(X0 - 0.01, 0.13, 2.1), (X0 - 0.01, 0.13, 2.22), (X0 - 0.01, 0.2, EZW - 0.02)], 0.007, "#1b1b1b", PAINT, segs=5)

    # ========================================================================== doors (outward, hinged on the north jamb)
    doors = [door_part(f"wc_door_{i + 1}", yc + OPEN_W / 2, 2310 + i) for i, yc in enumerate(DOOR_C)]

    b.to_object(mats, parent=r)
    rf.to_object(mats, parent=r)
    lp.to_object(mats, parent=r)
    for d, yc in zip(doors, DOOR_C):
        d.to_object(mats, pivot=(X0, yc + OPEN_W / 2, 0.0), parent=r)

    # the workshop's gable and back wall, for the occlusion bake only (the lean-to stands in their shade); gone before export
    occ = HDPart("_occ_gable", seed=2309)
    slab(occ, 0.0, 0.3, -6.71, Y1, 0.0, 4.0, BR, PAINT)
    slab(occ, 0.0, 3.0, Y1 - 0.3, Y1, 0.0, 4.0, BR, PAINT)
    occ_o = occ.to_object(mats)

    # ========================================================================== bake, flags, renders
    meta = {
        "kind": "building", "budget_kib": 200,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.6, "normal_radius": 0.02, "grain": 0.6,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70},
               "cull": {"static": lambda o: o.name in ("wc_hd_body", "wc_roof"), "moving": lambda o: o.name.startswith("wc_door")}},
    }

    def flags(root_):
        if occ_o.name in bpy.data.objects:
            bpy.data.objects.remove(occ_o, do_unlink=True)
        for o in root_.children_recursive:
            if o.type != "MESH":
                continue
            me = o.data
            names = [s.material.name if s.material else "" for s in o.material_slots]
            if "IV_Paint" not in names:
                continue
            mi = np.empty(len(me.polygons), dtype=np.int32)
            me.polygons.foreach_get("material_index", mi)
            lt = np.empty(len(me.polygons), dtype=np.int32)
            me.polygons.foreach_get("loop_total", lt)
            col = me.color_attributes["Col"]
            arr = np.empty(len(col.data) * 4, dtype=np.float32)
            col.data.foreach_get("color", arr)
            arr = arr.reshape(-1, 4)
            slot = np.repeat(mi, lt)
            arr[np.isin(slot, [i for i, n in enumerate(names) if n == "IV_Paint"]), 3] = 0.0
            for i, n in enumerate(names):
                if n in FLAGS:
                    arr[slot == i, 3] = FLAGS[n]
                    mi[mi == i] = names.index("IV_Paint")
            col.data.foreach_set("color", arr.ravel())
            me.polygons.foreach_set("material_index", mi)
            while len(me.materials) > 3:
                me.materials.pop()
            me.update()
    meta["before_export"] = flags

    def shots(root_, rdir):
        meshes = [o for o in root_.children_recursive if o.type == "MESH"]
        saved = {o.name: [s.material for s in o.material_slots] for o in meshes}
        for o in meshes:
            for s in o.material_slots:
                if s.material and s.material.name in FLAGS:
                    s.material = mats[0]
        out_ = []
        d1 = root_.children_recursive and next(o for o in root_.children_recursive if o.name == "wc_door_1")
        d1.rotation_euler = (0, 0, -1.3)                                     # the GENTS door stands open for the picture
        occ_o.hide_render = True                                             # the gable stand-in is for the AO bake only
        az0, render.CAM_AZ = render.CAM_AZ, -40.0                            # from the alley (south-west), not from behind the gable
        with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=BR, dust_col=DUST_COL, wear=0.6, grime=0.5, dust=0.35):
            out_.append(render.render_preview(meshes, os.path.join(rdir, "wc_hd.png")))
        render.CAM_AZ = az0
        occ_o.hide_render = False
        d1.rotation_euler = (0, 0, 0)
        for o in meshes:
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out_
    meta["renders"] = shots
    return r, meta
