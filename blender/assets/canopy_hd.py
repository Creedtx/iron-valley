"""The loading-bay canopy, HD: the open timber shed over the bay by the dock, as old as the workshop, drawn as the
HD buildings are (one baked atlas: R occlusion, G wear, B grime; a normal map) and replacing site.py's site_canopy
when HD is on. Same footprint, posts and heights (the game's collision boxes and fade stay as they are): 7.2 x 5.6 m
between post centres, six posts, the roof 3.5 m over the front plate and 4.1 m over the back (Blender X right,
-Y the front towards the camera, Z up, the yard at z 0); canopy_roof is the node the game fades when the owner is
under it.

What it is: sawn timber posts (200 mm square) in cast-iron shoes on concrete pads, a wall plate along the front
and the back, knee braces, rafters at 600 mm centres with battens across them, and corrugated galvanised sheets
(a 1:9 fall is too flat for the shingles the simpler model wears: they would leak) with two GRP roof lights, falling to
a cast-iron half-round gutter on the front and a downpipe down the east front post to a gully. The west side has a
timber rail painted in hazard stripes (a lorry backed into it once); the east side a boarded screen on two rails,
one board gone (r1_board fills the gap once the game's back yard is cleared). An enamel shade lamp hangs under the
front plate.

The corrugations come from the game's building shader (game.js hdBldg), as on the workshop: vertex alpha 0.75 the
sheet, 0.5 bare metal, 0 anything else.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import root

CORR = 3
FLAGS = {"IV_Corr": 0.75}

W, D = 7.2, 5.6
hx, hy = W / 2, D / 2
POSTS_X = (-hx, 0.0, hx)
PS = 0.2                                     # post section
PLATE_F, PLATE_B = 3.28, 3.88                # underside of the front and back plates
PD = 0.22                                    # plate depth
RD = 0.17                                    # rafter depth
BAT = 0.05                                   # battens
OVF, OVB, OVS = 0.45, 0.35, 0.35             # overhangs: front, back, sides
FALL = (PLATE_B - PLATE_F) / D

TIMBER, TIMBER_D, TIMBER_L = "#6e5c48", "#5c4b3a", "#7d6a54"   # weathered sawn softwood, brown going grey
GALV = ("#878c8f", "#82878a", "#8c9193", "#86867f")
GRP, IRON, CONC = "#c4c3ae", "#2a2b2c", "#8f8a80"
YEL, BLK = "#e3a52a", "#1d1d1d"
DUST_COL = "#5b5a3c"
LIGHTS = {(0, 3), (1, 8)}                    # (row, column) of the GRP roof lights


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


def zr(y):
    """the rafters' underside where they sit on the plates, carried on along the fall"""
    return PLATE_F + PD + (y + hy) * FALL


def sloped(p, x0, x1, y0, y1, dz0, dz1, color, mat=PAINT, **kw):
    """a solid following the fall: from zr + dz0 up to zr + dz1"""
    pts = [(x0, y0, zr(y0) + dz0), (x1, y0, zr(y0) + dz0), (x1, y1, zr(y1) + dz0), (x0, y1, zr(y1) + dz0),
           (x0, y0, zr(y0) + dz1), (x1, y0, zr(y0) + dz1), (x1, y1, zr(y1) + dz1), (x0, y1, zr(y1) + dz1)]
    hexa(p, pts, color, mat, **kw)


def build(mats):
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    r = root("canopy_hd")
    b = HDPart("cn_hd_body", seed=2201)

    # ========================================================================== pads, shoes, posts, plates, braces
    for x in POSTS_X:
        for y in (-hy, hy):
            slab(b, x - 0.24, x + 0.24, y - 0.24, y + 0.24, -0.05, 0.06, CONC, jitter=0.04)
            slab(b, x - PS / 2 - 0.008, x + PS / 2 + 0.008, y - 0.06, y + 0.06, 0.06, 0.075, IRON, METAL)      # the shoe's base
            for s in (-1, 1):                                                                                   # its two cheeks, bolted through
                slab(b, x + s * (PS / 2 + 0.002), x + s * (PS / 2 + 0.01), y - 0.06, y + 0.06, 0.075, 0.3, IRON, METAL)
                for z in (0.14, 0.24):
                    b.cyl((x + s * (PS / 2 + 0.016), y, z), 0.014, 0.012, IRON, METAL, axis="X", segs=6, smooth=False)
            top = PLATE_F if y < 0 else PLATE_B
            slab(b, x - PS / 2, x + PS / 2, y - PS / 2, y + PS / 2, 0.075, top, TIMBER, wood=True, jitter=0.05)
    for y, z0 in ((-hy, PLATE_F), (hy, PLATE_B)):
        slab(b, -hx - OVS, hx + OVS, y - 0.075, y + 0.075, z0, z0 + PD, TIMBER_D, wood=True, jitter=0.04)
        for x in POSTS_X:                                                                                       # strap over each post head
            slab(b, x - 0.04, x + 0.04, y - 0.085, y + 0.085, z0 - 0.25, z0 + 0.02, IRON, METAL)
            for side in (-1, 1):                                                                                # knee braces along the plate
                if (x == -hx and side < 0) or (x == hx and side > 0):
                    continue
                a = Vector((x + side * PS / 2, y, z0 - 0.75))
                c = Vector((x + side * 0.8, y, z0))
                d = c - a
                b.box(tuple((a + c) / 2), (d.length, 0.09, 0.1), TIMBER_L, PAINT, rot=(0, -math.degrees(math.atan2(d.z, d.x)), 0), wood=True, jitter=0.05)
    for x in POSTS_X:                                                                                           # tie beams on the post lines
        sloped(b, x - 0.04, x + 0.04, -hy, hy, -0.2, -0.02, TIMBER_D, wood=True, jitter=0.04)

    # ========================================================================== west rail, east screen, lamp
    # both sides stay inside the game's collision boxes (x 3.6 to 3.75 out from the post centres)
    for y in (-hy + 0.2, 0.0, hy - 0.2):                                                                       # the rail's stubs
        slab(b, -hx - 0.09, -hx + 0.01, y - 0.05, y + 0.05, 0.0, 0.95, TIMBER, wood=True)
    slab(b, -hx - 0.148, -hx - 0.09, -hy + 0.1, hy - 0.1, 0.55, 0.85, YEL)
    for k in range(10):                                                                                         # hazard stripes on its face
        yc = -hy + 0.45 + k * 0.5
        b.box((-hx - 0.15, yc, 0.7), (0.004, 0.14, 0.4), BLK, PAINT, rot=(35, 0, 0), jitter=0.0)
    for z in (0.35, 1.3):                                                                                       # east screen: two rails on the posts, boards
        slab(b, hx + 0.1, hx + 0.128, -hy - 0.1, hy + 0.1, z - 0.05, z + 0.05, TIMBER_D, wood=True)
    n = 21
    bw = (D - 0.4) / n
    for k in range(n):
        if k == 13:
            continue                                                                                            # the board that went
        y0 = -hy + 0.2 + k * bw
        h = 1.58 + ((k * 37) % 5) * 0.02
        slab(b, hx + 0.128, hx + 0.148, y0 + 0.006, y0 + bw - 0.006, 0.04, h, TIMBER if k % 3 else TIMBER_L, wood=True, jitter=0.08)
    # once the back yard is cleared (the game's 'yard' restoration, line r) a new board fills the gap: fresh sawn deal
    nb = HDPart("r1_board", seed=2203)
    y0 = -hy + 0.2 + 13 * bw
    slab(nb, hx + 0.128, hx + 0.148, y0 + 0.006, y0 + bw - 0.006, 0.04, 1.6, "#a88a62", wood=True, jitter=0.03)
    lx, ly = 1.8, -hy                                                                                          # enamel shade lamp on a bracket
    b.tube([(lx, ly, PLATE_F + 0.05), (lx, ly - 0.25, PLATE_F + 0.05), (lx, ly - 0.25, PLATE_F - 0.2)], 0.012, IRON, METAL, segs=6)
    b.cyl((lx, ly - 0.25, PLATE_F - 0.28), 0.04, 0.1, "#2f4a3a", PAINT, segs=10)
    b.cyl((lx, ly - 0.25, PLATE_F - 0.38), 0.2, 0.09, "#2f4a3a", PAINT, segs=18, radius2=0.05)
    b.cyl((lx, ly - 0.25, PLATE_F - 0.43), 0.19, 0.005, "#e9e4d4", PAINT, segs=18)
    b.sphere((lx, ly - 0.25, PLATE_F - 0.44), 0.045, "#f1eee2", PAINT, segs=(10, 6))
    b.tube([(lx, ly + 0.07, PLATE_F + 0.1), (hx - 0.3, ly + 0.07, PLATE_F + 0.1), (hx - 0.3, ly + 0.07, 2.2)], 0.008, "#1b1b1b", PAINT, segs=5)   # its cable
    b.box((hx - 0.3, ly - 0.06, 2.1), (0.1, 0.06, 0.14), "#3a3d41", METAL)                                   # the switch

    # ========================================================================== the roof (fades): rafters, battens, sheets, gutter
    rf = HDPart("canopy_roof", seed=2202)
    y0r, y1r = -hy - OVF, hy + OVB
    nr = 13
    for k in range(nr):
        x = -hx - OVS + 0.04 + k * (W + 2 * OVS - 0.08) / (nr - 1)
        sloped(rf, x - 0.035, x + 0.035, y0r, y1r, 0.0, RD, TIMBER_D, wood=True, jitter=0.04)
    for k in range(8):
        y = y0r + 0.1 + k * (y1r - y0r - 0.2) / 7
        sloped(rf, -hx - OVS, hx + OVS, y - 0.035, y + 0.035, RD, RD + BAT, TIMBER, wood=True, jitter=0.05)
    ncol, lap = 10, 0.06                                              # ten sheets across, each lapping the next by 60 mm
    sx = hx + OVS + 0.03                                              # the sheets run 30 mm past the verges, both sides alike
    cw = (2 * sx - lap) / ncol
    rows = ((y0r - 0.08, 1.5, 0.0), (1.25, y1r + 0.03, 0.012))        # the upper row laps over the lower
    for ri, (ya, yb, lift) in enumerate(rows):
        for k in range(ncol):
            xa = -sx + k * cw
            col = GRP if (ri, k) in LIGHTS else GALV[(k * 7 + ri * 3) % 4]
            sloped(rf, xa, xa + cw + lap, ya, yb, RD + BAT + lift, RD + BAT + lift + 0.012, col, PAINT if col == GRP else CORR, jitter=0.0)
    for s in (-1, 1):                                                                                           # bargeboards on the verges
        x = s * (hx + OVS + 0.02)
        sloped(rf, x - 0.015, x + 0.015, y0r, y1r, RD - 0.05, RD + BAT + 0.06, TIMBER_D, wood=True)
    sloped(rf, -hx - OVS, hx + OVS, y0r - 0.025, y0r, 0.0, RD + BAT, TIMBER_D, wood=True)                     # fascia
    # half-round gutter on rise-and-fall brackets, a stop end at the west, the outlet and downpipe at the east post
    gy, gz = y0r - 0.1, zr(y0r) + 0.03
    gl = [(x, gy, gz + (x + hx) * 0.006) for x in (-hx - OVS + 0.05, hx + 0.02)]
    rf.tube(gl, 0.058, IRON, METAL, segs=10)
    for k in range(7):
        x = -hx - OVS + 0.3 + k * (W + 2 * OVS - 0.6) / 6
        slab(rf, x - 0.012, x + 0.012, gy - 0.06, y0r - 0.02, gz - 0.06, gz - 0.05, IRON, METAL)
    # the downpipe hugs the post's face (inside the post's collision box) and its shoe barely kicks out over the gully
    pts = [(hx, gy, gz - 0.02), (hx, gy, gz - 0.25), (hx, -hy - PS / 2 - 0.05, gz - 0.45), (hx, -hy - PS / 2 - 0.05, 0.24),
           (hx, -hy - PS / 2 - 0.1, 0.08)]
    rf.tube(pts[:3], 0.04, IRON, METAL, segs=10)                                                               # the swan neck fades with the roof,
    b.tube(pts[2:], 0.04, IRON, METAL, segs=10)                                                                 # the pipe down the post does not
    for z in (0.9, 1.9, 2.8):
        slab(b, hx - 0.06, hx + 0.06, -hy - PS / 2 - 0.1, -hy - PS / 2, z - 0.02, z + 0.02, IRON, METAL)     # pipe clips
    slab(b, hx - 0.14, hx + 0.14, -hy - PS / 2 - 0.34, -hy - PS / 2 - 0.08, 0.0, 0.02, IRON, METAL)          # the gully grid

    b.to_object(mats, parent=r)
    nb.to_object(mats, parent=r)
    rf.to_object(mats, parent=r)

    # ========================================================================== bake, flags, renders
    meta = {
        "kind": "building", "budget_kib": 300,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.025, "grain": 0.6,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 640, "q-mask": 70, "px-normal": 512, "q-normal": 70},
               "ao_passes": [(lambda o: o.name != "r1_board", lambda o: o.name != "r1_board"), (lambda o: True, lambda o: o.name == "r1_board")],
               "cull": {"static": lambda o: o.name == "cn_hd_body"}},
    }

    def flags(root_):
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
        with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=TIMBER, dust_col=DUST_COL, wear=0.6, grime=0.5, dust=0.35):
            out_.append(render.render_preview(meshes, os.path.join(rdir, "canopy_hd.png")))
        for o in meshes:
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out_
    meta["renders"] = shots
    return r, meta
