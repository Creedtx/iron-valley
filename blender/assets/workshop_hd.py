"""Grandfather's workshop, HD (build 0.50): the brick workshop of 1921 that the player inherits, drawn as the HD
machines are (one baked atlas: R occlusion, G wear, B grime; a normal map) and replacing site.py's site_workshop
when HD is on. Same footprint, nodes and anchors: 14 x 8 m, eaves 4.0 m, ridge 6.1 m (Blender X right, -Y the front
towards the camera, Z up, the floor at z 0); ws_roof and ws_front are what the game fades when the owner walks in;
sign_spot is where it hangs the painted sign, smoke the chimney pot.

What it is: a single-storey workshop of common red brick in English garden-wall bond (three courses of stretchers,
one of headers) on a blue engineering-brick plinth, with an oversailing brick course under the eaves. A cart door
3.6 m wide in the front under a riveted steel joist, its two ledged-and-braced plank doors folded back against the
wall on iron pintles; steel-framed windows of many small panes in the front and back walls and both gables, with
reconstituted-stone sills and lintels. A tall chimney stack at the back (oversailing courses, flaunching, two clay
pots) from a fireplace in the office corner. The roof: corrugated galvanised sheets on timber purlins and steel angle
trusses, two GRP roof lights, a ridge roll, bargeboards; cast-iron half-round gutters and downpipes. Inside the walls
are limewashed above a dado of dark green oil paint.

The brick, the corrugations and the limewash come from the game's shader (game.js hdBldg), not the atlas: the
atlas has a few centimetres to the texel over a building this size, so it carries occlusion and grime and the
faces say what they are in their vertex alpha: 1 brick, 0.75 corrugated sheet, 0.5 bare metal, 0.25 limewash over
brick, 0 anything else (paint, timber, stone).

Stages, from what the player does (the game's HD_KIND.ws lines):
  w1_ / xw1_   'Replace the windows' (restoration): before it the old steel windows are rusted, a dozen panes broken
               and the front and gable windows boarded over; after it new frames, painted, and whole glass
  r1_ / xr1_   Level 2 (the works is a going concern; the roofers have been): before it three sheets are gone or
               slipped on the front slope, a run of gutter hangs off its brackets and the east downpipe has lost its
               shoe length; after it new bright sheets, a new gutter run and pipe
"""
import math
import os
import re

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root

BRICK, CORR, LIME = 3, 4, 5                  # flag slots: merged into paint before export, the flag kept in vertex alpha
FLAGS = {"IV_Brick": 1.0, "IV_Corr": 0.75, "IV_Lime": 0.25}

W, D, H = 14.0, 8.0, 4.0
hx, hy = W / 2, D / 2
T = 0.3                                      # wall thickness
OV = 0.45                                    # roof overhang at the eaves and the verges
NX, NY = hx + OV, hy + OV                    # the roof's half width and the eaves line
EZ, RZ = 3.95, 6.12                          # roof at the eaves line, at the ridge
RISE = RZ - EZ
SL = math.hypot(NY, RISE)                    # slope length, eaves to ridge
ANG = math.degrees(math.atan2(RISE, NY))     # 26 degrees

BR, BR_D, BR_SOOT, BLUE = "#9a4a35", "#86402f", "#55302a", "#4a4650"
STONE, CONC, LIMEC, DADO = "#b3ad9f", "#8f8a80", "#d9d1bd", "#4b5a45"   # DADO: dark green oil paint (black tar read as a hole)
DOOR, BOARD, BOARD2 = "#34503f", "#6e5a45", "#5e4b39"
FR_OLD, FR_NEW = "#3d3f39", "#e4dfd0"
GALV = ("#888d90", "#83888b", "#8d9294", "#878783")   # weathered galvanised: the shader adds the corrugation and rust
GALV_NEW, GRP, LEAD = "#b6bdc1", "#c4c3ae", "#6f7377"
IRON, IRON_NEW, OXIDE = "#2a2b2c", "#1d1f21", "#6b3324"
TIMBER, TRUSS, TERRA = "#5a4632", "#4a4d50", "#a3573a"
DUST_COL = "#5b5a3c"                         # moss, lichen and leaf mould on the roof and the sills

HOLES = {(0, 11), (1, 6), (0, 12)}           # (row, column) of the front slope's missing or slipped sheets
LIGHTS = {(-1, 1, 3), (-1, 1, 15), (1, 1, 8)}   # (slope, row, column): GRP roof lights
NCOL = 20
CW = 2 * NX / NCOL                           # 0.745 m sheets
ROWS = ((0.0, 2.55, 0.0), (2.4, SL + 0.02, 0.014))   # (s0, s1, lift): the upper row laps over the lower one

WIN_F = (-4.6, 4.6)                          # front windows: centres, 1.9 x 1.4 openings, sill 1.4
WIN_B = (-1.2, 2.2, 5.4)                     # back windows (on the inside face; the chimney breast is at -4.6)
CX, CY = -4.6, 3.0                           # chimney stack


def stage_of(name):
    m = re.match(r"^(x?)([wr])(\d)_", name)
    return (m.group(1) + m.group(2), int(m.group(3))) if m else (None, 0)


def _chain(o):
    while o is not None:
        yield o
        o = o.parent


def shown(o, windows, roof):
    for a in _chain(o):
        k, n = stage_of(a.name)
        lv = {"w": windows, "xw": windows, "r": roof, "xr": roof}.get(k)
        if k and ((not k.startswith("x") and lv < n) or (k.startswith("x") and lv >= n)):
            return False
    return True


def slab(p, x0, x1, y0, y1, z0, z1, color, mat=PAINT, **kw):
    p.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), color, mat, **kw)


def hexa(p, pts, color, mat=PAINT, **kw):
    """a six-sided solid from 8 corners: the bottom four then the top four, in the same order"""
    tmp = bmesh.new()
    v = [tmp.verts.new(Vector(q)) for q in pts]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        tmp.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    for f in tmp.faces:
        f.smooth = False
    p._merge(tmp, color, mat, **kw)


def on_slope(sy, x, s, lift=0.0):
    """a point on roof slope sy (-1 front, 1 back): x along the ridge, s up the slope from the eaves line, lifted off it"""
    y = sy * (NY - s * NY / SL)
    z = EZ + s * RISE / SL
    return (x, y + sy * RISE / SL * lift, z + NY / SL * lift)


def zr(y):
    return RZ - RISE * abs(y) / NY


def on_roof(p, sy, x0, x1, s0, s1, l0, l1, color, mat=PAINT, **kw):
    """a solid lying on the slope: x0..x1 along it, s0..s1 up it, l0..l1 off it"""
    pts = [on_slope(sy, x, s, l0) for x, s in ((x0, s0), (x1, s0), (x1, s1), (x0, s1))]
    pts += [on_slope(sy, x, s, l1) for x, s in ((x0, s0), (x1, s0), (x1, s1), (x0, s1))]
    hexa(p, pts, color, mat, **kw)


def sheet_col(sy, k, row):
    if (sy, row, k) in LIGHTS:
        return GRP
    return GALV[(k * 7 + (sy > 0) * 5) % 4]


# ----------------------------------------------------------------------------------------------- windows
def steel_window(p, at, w, h, cols, rows, col, axis="X", fr=0.045, bar=0.022, depth=0.03, hopper=True):
    """an industrial steel window in a vertical plane: outer frame, glazing bars, a hopper light in the middle.
    at = the centre of the bars' plane; axis X spans x (front and back walls), Y spans y (the gables)."""
    cx, cy, cz = at

    def b(u, v, su, sv, sd=depth, d=0.0):
        if axis == "X":
            p.box((cx + u, cy + d, cz + v), (su, sd, sv), col, PAINT, jitter=0.02)
        else:
            p.box((cx + d, cy + u, cz + v), (sd, su, sv), col, PAINT, jitter=0.02)
    b(0, h / 2 - fr / 2, w, fr); b(0, -h / 2 + fr / 2, w, fr)
    b(-w / 2 + fr / 2, 0, fr, h); b(w / 2 - fr / 2, 0, fr, h)
    iw, ih = w - 2 * fr, h - 2 * fr
    for k in range(1, cols):
        b(-iw / 2 + k * iw / cols, 0, bar, ih, depth * 0.8)
    for k in range(1, rows):
        b(0, -ih / 2 + k * ih / rows, iw, bar, depth * 0.8)
    if hopper and cols >= 4 and rows >= 3:                     # the opening light: two panes wide, its own frame
        c0, r0 = cols // 2 - 1, rows // 2
        u0, u1 = -iw / 2 + c0 * iw / cols, -iw / 2 + (c0 + 2) * iw / cols
        v0, v1 = -ih / 2 + r0 * ih / rows, -ih / 2 + (r0 + 1) * ih / rows
        for v in (v0, v1):
            b((u0 + u1) / 2, v, u1 - u0 + bar * 1.6, bar * 1.6, depth * 0.9, -0.004)
        for u in (u0, u1):
            b(u, (v0 + v1) / 2, bar * 1.6, v1 - v0, depth * 0.9, -0.004)


def cells(w, h, cols, rows, fr=0.045):
    iw, ih = w - 2 * fr, h - 2 * fr
    return [(-iw / 2 + (c + 0.5) * iw / cols, -ih / 2 + (r + 0.5) * ih / rows, iw / cols, ih / rows)
            for r in range(rows) for c in range(cols)]


def broken(p, at, w, h, cols, rows, which, axis="X", d=0.008):
    """dark holes where panes are gone (behind the bars, in front of the glass)"""
    cx, cy, cz = at
    cl = cells(w, h, cols, rows)
    for i in which:
        u, v, cw, ch = cl[i % len(cl)]
        if axis == "X":
            p.box((cx + u, cy + d, cz + v), (cw - 0.02, 0.003, ch - 0.02), "#111315", PAINT, jitter=0.0)
        else:
            p.box((cx + d, cy + u, cz + v), (0.003, cw - 0.02, ch - 0.02), "#111315", PAINT, jitter=0.0)


def boards(p, at, w, axis="X", face=-1):
    """weathered planks nailed over a window, three across and one on the slant, as the game used to add"""
    cx, cy, cz = at
    for i, (dz, a) in enumerate(((-0.42, 0.0), (0.05, 4.6), (0.45, -2.3))):
        L = w + 0.2
        if axis == "X":
            p.box((cx, cy + face * 0.014, cz + dz), (L, 0.025, 0.24), BOARD if i % 2 else BOARD2, PAINT, rot=(0, a, 0), jitter=0.06)
            for s in (-1, 1):
                p.box((cx + s * (L / 2 - 0.08), cy + face * 0.028, cz + dz + s * math.sin(math.radians(-a)) * (L / 2 - 0.08)), (0.018, 0.006, 0.018), "#2b2724", METAL)
        else:
            p.box((cx + face * 0.014, cy, cz + dz), (0.025, L, 0.24), BOARD if i % 2 else BOARD2, PAINT, rot=(-a, 0, 0), jitter=0.06)
    L = w + 0.25
    if axis == "X":
        p.box((cx, cy + face * 0.04, cz), (L, 0.025, 0.2), BOARD2, PAINT, rot=(0, 31.5, 0), jitter=0.06)
    else:
        p.box((cx + face * 0.04, cy, cz), (0.025, L, 0.2), BOARD2, PAINT, rot=(-31.5, 0, 0), jitter=0.06)


# ----------------------------------------------------------------------------------------------- doors
def door_leaf(p, x_hinge, x_far):
    """a ledged-and-braced plank door folded back flat against the front wall: its inside (ledges, braces) faces out"""
    x0, x1 = sorted((x_hinge, x_far))
    w, n = x1 - x0, 12
    yb = -hy - 0.035 - 0.0175                                  # clear of the plinth
    for k in range(n):
        slab(p, x0 + k * w / n + 0.003, x0 + (k + 1) * w / n - 0.003, yb - 0.0175, yb + 0.0175, 0.05, 2.65, DOOR, jitter=0.05)
    yl = yb - 0.0175 - 0.016
    zs = (0.35, 1.35, 2.35)
    for z in zs:
        slab(p, x0 + 0.05, x1 - 0.05, yl - 0.016, yl + 0.016, z - 0.075, z + 0.075, DOOR, jitter=0.04)
    for za, zb in zip(zs, zs[1:]):                             # braces: up from the hinge side
        ax, bx = (x0 + 0.12, x1 - 0.12) if x_hinge < x_far else (x1 - 0.12, x0 + 0.12)
        dx, dz = bx - ax, (zb - 0.08) - (za + 0.08)
        p.box(((ax + bx) / 2, yl, (za + zb) / 2), (math.hypot(dx, dz), 0.03, 0.12), DOOR, PAINT,
              rot=(0, -math.degrees(math.atan2(dz, dx)), 0), jitter=0.04)
    hx_ = x_hinge
    for z in (0.35, 2.35):                                     # the strap hinges' knuckles on the iron pintles
        p.cyl((hx_, -hy - 0.05, z), 0.022, 0.12, IRON, METAL, segs=8)
        p.box((hx_ + (-0.04 if x_hinge > x_far else 0.04), -hy - 0.04, z), (0.08, 0.05, 0.04), IRON, METAL)
    # a drop bolt and a hook that holds the leaf back against the wall
    fx = x_far + (0.06 if x_far < x_hinge else -0.06)
    p.box((fx, yl - 0.02, 1.0), (0.02, 0.02, 0.3), IRON, METAL)
    p.box((x_far + (-0.02 if x_far < x_hinge else 0.02), -hy - 0.01, 1.6), (0.04, 0.02, 0.04), IRON, METAL)


def crate(p, cx, cy, z0, s=0.5, rz=0.0):
    """a slatted timber crate"""
    c = math.cos(math.radians(rz)); sn = math.sin(math.radians(rz))
    def at(u, v, w):
        return (cx + u * c - v * sn, cy + u * sn + v * c, z0 + w)
    h = s
    for u in (-1, 1):
        for v in (-1, 1):
            p.box(at(u * (s / 2 - 0.025), v * (s / 2 - 0.025), h / 2), (0.05, 0.05, h), "#8a6a48", PAINT, rot=(0, 0, rz), jitter=0.06)
    for k in range(3):
        z = 0.06 + k * (h - 0.12) / 2
        for u, v, su, sv in ((0, -s / 2 + 0.012, s, 0.024), (0, s / 2 - 0.012, s, 0.024), (-s / 2 + 0.012, 0, 0.024, s), (s / 2 - 0.012, 0, 0.024, s)):
            p.box(at(u, v, z), (su, sv, 0.1), "#9a7854" if k % 2 else "#8c6c4a", PAINT, rot=(0, 0, rz), jitter=0.08)
    for k in range(4):
        p.box(at(-s / 2 + (k + 0.5) * s / 4, 0, h - 0.012), (s / 4 - 0.012, s, 0.024), "#9a7854", PAINT, rot=(0, 0, rz), jitter=0.08)


def build(mats):
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    r = root("site_workshop_hd")
    b = HDPart("ws_hd_body", seed=1701)

    # =================================================================================== walls
    # back wall, gables (one pentagon each, under the roof), front stubs (they stay when the front fades)
    slab(b, -hx, hx, hy - T, hy, 0, H, BR, BRICK, jitter=0.02)
    for sx in (-1, 1):
        x = sx * (hx - T / 2)
        top = zr(hy) - 0.06
        b.prism([(-hy, 0), (hy, 0), (hy, top), (0, zr(0) - 0.06), (-hy, top)], T, BR, BRICK, plane="YZ", offset=x, jitter=0.02)
    for x0, x1 in ((-hx, -1.8), (1.8, hx)):
        slab(b, x0, x1, -hy, -hy + T, 0, 1.0, BR, BRICK, jitter=0.02)
    # blue-brick plinth with a chamfered cap, round the front and the gables
    for x0, x1 in ((-hx - 0.03, -1.8), (1.8, hx + 0.03)):
        slab(b, x0, x1, -hy - 0.03, -hy, 0, 0.45, BLUE, BRICK, jitter=0.02)
        b.prism([(-hy - 0.03, 0.45), (-hy, 0.45), (-hy, 0.48)], x1 - x0, BLUE, BRICK, plane="YZ", offset=(x0 + x1) / 2, jitter=0.0)
    for sx in (-1, 1):
        slab(b, *sorted((sx * hx, sx * (hx + 0.03))), -hy - 0.03, hy, 0, 0.45, BLUE, BRICK, jitter=0.02)
        slab(b, *sorted((sx * hx, sx * (hx + 0.015))), -hy - 0.03, hy, 0.45, 0.475, BLUE, BRICK, jitter=0.0)
    # inside: limewash above a painted dado, on the back wall and the gables
    yi = hy - T
    slab(b, -hx + T, hx - T, yi - 0.012, yi, 0.9, 2.7, LIMEC, LIME, jitter=0.02)
    slab(b, -hx + T, hx - T, yi - 0.014, yi, 0.0, 0.9, DADO, PAINT, jitter=0.02)
    for sx in (-1, 1):
        xi = sx * (hx - T)
        slab(b, *sorted((xi, xi - sx * 0.012)), -hy + T, yi, 0.9, 2.7, LIMEC, LIME, jitter=0.02)
        slab(b, *sorted((xi, xi - sx * 0.014)), -hy + T, yi, 0.0, 0.9, DADO, PAINT, jitter=0.02)

    # =================================================================================== chimney (back left, the office fireplace)
    slab(b, CX - 0.45, CX + 0.45, CY - 0.45, hy - T, 0, 4.0, BR_D, BRICK, jitter=0.02)          # the breast, to the wall
    slab(b, CX - 0.45, CX + 0.45, CY - 0.45, CY + 0.45, 4.0, 7.45, BR_D, BRICK, jitter=0.02)    # the stack
    slab(b, CX - 0.51, CX + 0.51, CY - 0.51, CY + 0.51, 7.45, 7.525, BR_D, BRICK, jitter=0.0)    # oversailing courses
    slab(b, CX - 0.55, CX + 0.55, CY - 0.55, CY + 0.55, 7.525, 7.6, BR_SOOT, BRICK, jitter=0.0)
    slab(b, CX - 0.45, CX + 0.45, CY - 0.45, CY + 0.45, 7.6, 8.15, BR_SOOT, BRICK, jitter=0.0)
    slab(b, CX - 0.51, CX + 0.51, CY - 0.51, CY + 0.51, 8.15, 8.225, BR_SOOT, BRICK, jitter=0.0)
    slab(b, CX - 0.47, CX + 0.47, CY - 0.47, CY + 0.47, 8.225, 8.29, CONC, PAINT, jitter=0.0)      # flaunching
    slab(b, CX - 0.36, CX + 0.36, CY - 0.36, CY + 0.36, 8.29, 8.33, CONC, PAINT, jitter=0.0)
    for dx in (-0.22, 0.22):                                                                     # two clay pots
        b.cyl((CX + dx, CY, 8.33 + 0.22), 0.125, 0.44, TERRA, PAINT, segs=12, radius2=0.1)
        b.cyl((CX + dx, CY, 8.33 + 0.455), 0.112, 0.04, TERRA, PAINT, segs=12)
        b.cyl((CX + dx, CY, 8.33 + 0.47), 0.08, 0.01, "#1a1614", PAINT, segs=10)
    # lead flashings where the stack comes through the back slope
    slab(b, CX - 0.5, CX + 0.5, CY - 0.5, CY - 0.44, zr(CY - 0.47) - 0.02, zr(CY - 0.47) + 0.14, LEAD, METAL, jitter=0.0)
    for sx in (-1, 1):
        b.box((CX + sx * 0.47, CY, zr(CY) + 0.06), (0.04, 0.94, 0.14), LEAD, METAL, rot=(-ANG, 0, 0), jitter=0.0)
    # the fireplace in the breast: a cast-iron surround round a black opening, a hearth stone
    fy = CY - 0.45
    slab(b, CX - 0.3, CX + 0.3, fy - 0.006, fy, 0.08, 0.72, "#141210", PAINT, jitter=0.0)
    for x0, x1, z0, z1 in ((-0.38, -0.3, 0.06, 0.8), (0.3, 0.38, 0.06, 0.8), (-0.38, 0.38, 0.72, 0.8)):
        slab(b, CX + x0, CX + x1, fy - 0.03, fy, z0, z1, "#2a2a2a", METAL, jitter=0.0)
    slab(b, CX - 0.45, CX + 0.45, fy - 0.2, fy, 0.0, 0.05, STONE, PAINT, jitter=0.02)

    # =================================================================================== downpipe shoes, water butt, crates
    for x, y in ((-hx - 0.5, -2.8),):                                                            # the water butt
        b.cyl((x, y, 0.45), 0.31, 0.9, "#5d6b3a", METAL, segs=18)
        for z in (0.2, 0.7):
            b.cyl((x, y, z), 0.318, 0.05, "#4e5a32", METAL, segs=18)
        b.cyl((x, y, 0.91), 0.32, 0.025, "#4a5530", METAL, segs=18)
        b.cyl((x + 0.12, y - 0.05, 0.925), 0.03, 0.02, "#3a3d41", METAL, segs=8)
    crate(b, hx + 0.4, -2.62, 0.0, 0.5, 3.0)
    crate(b, hx + 0.42, -2.6, 0.5, 0.46, -7.0)

    # =================================================================================== back and gable windows (glass in ws_glass)
    gl = HDPart("ws_glass", seed=1702)
    wo, wn = HDPart("xw1_windows", seed=1703), HDPart("w1_windows", seed=1704)
    for i, x in enumerate(WIN_B):
        w, h, cz = 1.4, 1.3, 2.2
        yb = yi - 0.03
        slab(gl, x - w / 2 + 0.03, x + w / 2 - 0.03, yi - 0.016, yi - 0.013, cz - h / 2 + 0.03, cz + h / 2 - 0.03, "lamp", LAMP, jitter=0.0)
        slab(b, x - w / 2 - 0.08, x + w / 2 + 0.08, yi - 0.1, yi, cz - h / 2 - 0.06, cz - h / 2, STONE, PAINT, jitter=0.02)   # inner sill
        steel_window(wo, (x, yb, cz), w, h, 5, 5, FR_OLD, hopper=True)
        steel_window(wn, (x, yb, cz), w, h, 5, 5, FR_NEW, hopper=True)
        broken(wo, (x, yb, cz), w, h, 5, 5, [(3 + i * 7) % 25, (11 + i * 5) % 25, (19 + i * 3) % 25][: 2 + i % 2], d=0.012)
    for sx in (-1, 1):                                                                           # one window in each gable
        x, y, cz, w, h = sx * (hx + 0.022), 0.6, 2.0, 1.3, 1.2
        slab(gl, *sorted((sx * hx, sx * (hx + 0.008))), y - w / 2 + 0.03, y + w / 2 - 0.03, cz - h / 2 + 0.03, cz + h / 2 - 0.03, "lamp", LAMP, jitter=0.0)
        slab(b, *sorted((sx * hx, sx * (hx + 0.1))), y - w / 2 - 0.08, y + w / 2 + 0.08, cz - h / 2 - 0.07, cz - h / 2, STONE, PAINT, jitter=0.02)
        slab(b, *sorted((sx * hx, sx * (hx + 0.012))), y - w / 2 - 0.1, y + w / 2 + 0.1, cz + h / 2, cz + h / 2 + 0.2, STONE, PAINT, jitter=0.02)
        steel_window(wo, (x, y, cz), w, h, 4, 4, FR_OLD, axis="Y")
        steel_window(wn, (x, y, cz), w, h, 4, 4, FR_NEW, axis="Y")
        boards(wo, (x + sx * 0.02, y, cz), w, axis="Y", face=sx)

    # =================================================================================== the roof (ws_roof): fades with the front
    rf = HDPart("ws_roof", seed=1710)
    # steel angle trusses on the walls, timber purlins
    for x in (-3.5, 0.0, 3.5):
        top = (x, 0.0, RZ - 0.14)
        rf.beam((x, -hy + 0.05, 4.03), (x, hy - 0.05, 4.03), 0.06, TRUSS, PAINT)
        for sy in (-1, 1):
            rf.beam((x, sy * (hy - 0.1), 4.06), top, 0.065, TRUSS, PAINT)
            rf.beam((x, 0.0, 4.03), (x, sy * 2.0, zr(2.0) - 0.16), 0.05, TRUSS, PAINT)
            rf.beam((x, sy * 2.0, 4.03), (x, sy * 2.0, zr(2.0) - 0.16), 0.045, TRUSS, PAINT)
        rf.beam((x, 0.0, 4.03), top, 0.05, TRUSS, PAINT)
    for sy in (-1, 1):
        for s in (0.55, 1.75, 2.95, 4.15):
            on_roof(rf, sy, -NX + 0.05, NX - 0.05, s - 0.04, s + 0.04, -0.17, -0.02, TIMBER, PAINT, jitter=0.05)
        # fascia board along the eaves, bargeboards up the verges
        hexa(rf, [(-NX, sy * (NY - 0.03), EZ - 0.2), (NX, sy * (NY - 0.03), EZ - 0.2), (NX, sy * (NY - 0.06), EZ - 0.2), (-NX, sy * (NY - 0.06), EZ - 0.2),
                  (-NX, sy * (NY - 0.03), EZ - 0.01), (NX, sy * (NY - 0.03), EZ - 0.01), (NX, sy * (NY - 0.06), EZ - 0.01), (-NX, sy * (NY - 0.06), EZ - 0.01)], "#3f342a", PAINT)
        for sx in (-1, 1):
            x0, x1 = sorted((sx * (NX - 0.035), sx * (NX - 0.005)))
            on_roof(rf, sy, x0, x1, 0.0, SL, -0.2, -0.008, "#3f342a", PAINT, jitter=0.03)
    # the sheets: twenty a row, two rows a slope; three of the front slope's are the stage parts
    rold, rnew = HDPart("xr1_roof", seed=1711), HDPart("r1_roof", seed=1712)
    for sy in (-1, 1):
        for row, (s0, s1, lift) in enumerate(ROWS):
            for k in range(NCOL):
                x0, x1 = -NX + k * CW, -NX + (k + 1) * CW + 0.05
                l0 = lift + (k % 2) * 0.004
                if sy < 0 and (row, k) in HOLES:
                    on_roof(rnew, sy, x0, x1, s0, s1, l0, l0 + 0.01, GALV_NEW, CORR, jitter=0.02)
                    continue
                on_roof(rf, sy, x0, x1, s0, s1, l0, l0 + 0.01, sheet_col(sy, k, row), CORR, jitter=0.04)
        # ridge flaps and roll
        on_roof(rf, sy, -NX, NX, SL - 0.2, SL + 0.01, 0.026, 0.034, "#868b8e", METAL, jitter=0.02)
    rf.cyl((0, 0, RZ + 0.055), 0.04, 2 * NX, "#868b8e", METAL, axis="X", segs=10)
    # before the roofers: a torn remnant at the top of the first hole, the next sheet slipped and skewed down the slope
    k = 11
    x0 = -NX + k * CW
    for i, (a, b2) in enumerate(((0.0, 0.18), (0.18, 0.37), (0.37, 0.56), (0.56, CW))):
        on_roof(rold, -1, x0 + a, x0 + b2, 2.55 - 0.35 - (0.22, 0.4, 0.15, 0.3)[i], 2.55, 0.004, 0.014, "#6e4a33", CORR, jitter=0.05)
    k = 12
    x0 = -NX + k * CW
    sl = [on_slope(-1, x, s, l) for l in (0.0, 0.01) for x, s in ((x0 + 0.06, -0.42), (x0 + CW + 0.11, -0.3), (x0 + CW - 0.02, 2.2), (x0 - 0.07, 2.08))]
    hexa(rold, sl, "#7d7a70", CORR)
    # gutters: cast-iron half rounds on brackets, three runs at the front; the east run hangs off before the roofers
    GY, GZ = NY + 0.06, EZ - 0.09
    runs = {-1: ((-NX, -2.5), (-2.5, 3.0)), 1: ((-NX, NX),)}
    for sy, rr in runs.items():
        for a, b2 in rr:
            rf.cyl(((a + b2) / 2, sy * GY, GZ), 0.065, b2 - a, IRON, PAINT, axis="X", segs=12)
        for x in np.arange(-NX + 0.3, NX, 0.95):
            if sy < 0 and x > 3.0:
                continue
            rf.box((x, sy * (GY - 0.04), GZ - 0.05), (0.03, 0.12, 0.02), IRON, METAL)
        for x in (-NX, NX) if sy > 0 else (-NX,):
            rf.cyl((x, sy * GY, GZ), 0.068, 0.012, IRON, PAINT, axis="X", segs=12)
    drop = 0.3                                             # the east run, off its brackets: built level, tilted below
    g_old = HDPart("xr1_gutter", seed=1713)
    g_old.cyl((0, 0, 0), 0.065, NX - 3.0, IRON, PAINT, axis="X", segs=12)
    g_old.cyl(((NX - 3.0) / 2, 0, 0), 0.068, 0.012, IRON, PAINT, axis="X", segs=12)
    rnew.cyl(((3.0 + NX) / 2, -GY, GZ), 0.065, NX - 3.0, IRON_NEW, PAINT, axis="X", segs=12)
    rnew.cyl((NX, -GY, GZ), 0.068, 0.012, IRON_NEW, PAINT, axis="X", segs=12)
    for x in np.arange(3.3, NX, 0.95):
        rnew.box((x, -(GY - 0.04), GZ - 0.05), (0.03, 0.12, 0.02), IRON_NEW, METAL)
    for x in np.arange(3.3, NX, 0.95):                     # the old brackets, bent or empty
        rold.box((x, -(GY - 0.04), GZ - 0.05), (0.03, 0.12, 0.02), IRON, METAL, rot=(18 if int(x * 10) % 2 else 0, 0, 0))

    # =================================================================================== the front (ws_front): fades when the owner is inside
    fr = HDPart("ws_front", seed=1720)
    y0f, y1f = -hy, -hy + T
    for sx in (-1, 1):
        wx0, wx1 = sorted((sx * 3.65, sx * 5.55))
        slab(fr, *sorted((sx * hx, sx * 5.55)), y0f, y1f, 1.0, H, BR, BRICK, jitter=0.02)
        slab(fr, *sorted((sx * 3.65, sx * 1.8)), y0f, y1f, 1.0, H, BR, BRICK, jitter=0.02)
        slab(fr, wx0, wx1, y0f, y1f, 1.0, 1.36, BR, BRICK, jitter=0.02)                      # under the sill
        slab(fr, wx0, wx1, y0f, y1f, 3.02, H, BR, BRICK, jitter=0.02)                        # over the lintel
        slab(fr, wx0 - 0.1, wx1 + 0.1, y0f - 0.01, y1f, 2.8, 3.02, STONE, PAINT, jitter=0.02)   # stone lintel
        fr.box(((wx0 + wx1) / 2, y0f + 0.02, 1.38), (wx1 - wx0 + 0.16, 0.2, 0.06), STONE, PAINT, rot=(-6, 0, 0), jitter=0.02)   # sill, weathered forward
        slab(fr, wx0 - 0.08, wx1 + 0.08, y0f - 0.09, y0f - 0.07, 1.33, 1.345, STONE, PAINT, jitter=0.0)    # its drip
    slab(fr, -1.8, 1.8, y0f, y1f, 2.92, H, BR, BRICK, jitter=0.02)                           # over the door
    # oversailing courses under the eaves
    slab(fr, -hx - 0.035, hx + 0.035, y0f - 0.035, y0f, 3.85, 3.925, BR, BRICK, jitter=0.0)
    slab(fr, -hx - 0.07, hx + 0.07, y0f - 0.07, y0f, 3.925, 4.0, BR, BRICK, jitter=0.0)
    # the door: a riveted steel joist over it (a second one behind), iron pintles in the jambs, the leaves folded back
    for zf in (2.70, 2.88):
        slab(fr, -2.05, 2.05, y0f - 0.006, y0f + 0.1, zf, zf + 0.04, OXIDE, PAINT, jitter=0.0)
    slab(fr, -2.05, 2.05, y0f + 0.04, y0f + 0.055, 2.74, 2.88, OXIDE, PAINT, jitter=0.0)
    slab(fr, -2.05, 2.05, y0f + 0.1, y1f, 2.70, 2.92, OXIDE, PAINT, jitter=0.0)
    for x in np.linspace(-1.85, 1.85, 9):
        fr.bolt((x, y0f + 0.04, 2.81), axis="Y", size=0.018, sign=-1)
    door_leaf(fr, -1.8, -3.58)
    door_leaf(fr, 1.8, 3.58)
    # the sign board (the game paints the name on it) in a moulded frame
    slab(fr, -2.3, 2.3, y0f - 0.05, y0f - 0.01, 2.97, 3.53, "#3a2b20", PAINT, jitter=0.02)
    for z0, z1 in ((2.97, 3.04), (3.46, 3.53)):
        slab(fr, -2.3, 2.3, y0f - 0.08, y0f - 0.05, z0, z1, "#2c2118", PAINT, jitter=0.0)
    for x0, x1 in ((-2.3, -2.23), (2.23, 2.3)):
        slab(fr, x0, x1, y0f - 0.08, y0f - 0.05, 2.97, 3.53, "#2c2118", PAINT, jitter=0.0)
    # downpipes at the front corners, from the gutter ends to cast shoes (the east one lacks its foot before the roofers)
    pipe_new = HDPart("r1_pipe", seed=1721)
    for sx in (-1, 1):
        x = sx * 6.8
        top = [(x, -GY, GZ - 0.03), (x, -GY, GZ - 0.16), (x, -hy - 0.07, GZ - 0.5), (x, -hy - 0.07, 1.7)]
        fr.tube(top, 0.045, IRON, PAINT, segs=8)
        foot = [(x, -hy - 0.07, 1.7), (x, -hy - 0.07, 0.2), (x, -hy - 0.2, 0.07)]
        (pipe_new if sx > 0 else fr).tube(foot, 0.045, IRON_NEW if sx > 0 else IRON, PAINT, segs=8)
        for z in (0.9, 2.3, 3.3):
            (pipe_new if sx > 0 and z < 1.7 else fr).box((x, -hy - 0.035, z), (0.11, 0.035, 0.03), IRON, METAL)
    # the front windows: stone surrounds above, steel frames set back in the reveals; glass in ws_glass_front
    gf = HDPart("ws_glass_front", seed=1722)
    fo, fn = HDPart("xw1_front", seed=1723), HDPart("w1_front", seed=1724)
    for i, x in enumerate(WIN_F):
        w, h, cz = 1.9, 1.4, 2.1
        yb = -hy + 0.1
        slab(gf, x - w / 2, x + w / 2, yb + 0.012, yb + 0.018, cz - h / 2, cz + h / 2, "lamp", LAMP, jitter=0.0)
        steel_window(fo, (x, yb, cz), w, h, 6, 5, FR_OLD)
        steel_window(fn, (x, yb, cz), w, h, 6, 5, FR_NEW)
        broken(fo, (x, yb, cz), w, h, 6, 5, [(4 + i * 9) % 30, (13 + i * 4) % 30, (22 + i * 7) % 30, (27 - i * 5) % 30])
        boards(fo, (x, -hy - 0.005, cz), w)

    # =================================================================================== to objects
    b.to_object(mats, parent=r)
    gl.to_object(mats, parent=r)
    wo.to_object(mats, parent=r)
    wn.to_object(mats, parent=r)
    roof = rf.to_object(mats, parent=r)
    rold.to_object(mats, parent=roof)
    rnew.to_object(mats, parent=roof)
    go = g_old.to_object(mats, pivot=(0, 0, 0), parent=roof)
    go.location = ((3.0 + NX) / 2, -GY - 0.05, GZ - drop / 2)
    go.rotation_euler = (0, math.atan2(drop, NX - 3.0), 0)
    front = fr.to_object(mats, parent=r)
    pipe_new.to_object(mats, parent=front)
    gf.to_object(mats, parent=front)
    fo.to_object(mats, parent=front)
    fn.to_object(mats, parent=front)
    bpy.context.view_layer.update()
    go.data.transform(go.matrix_basis)                         # bake the sag into the mesh (gltfpack moves origins anyway)
    go.matrix_basis.identity()

    anchor("sign_spot", (0, -hy - 0.06, 3.25), r)
    anchor("smoke", (CX - 0.22, CY, 8.86), r)

    # =================================================================================== bake, flags, renders
    is_new = lambda o: any(stage_of(a.name)[0] in ("w", "r") for a in _chain(o))
    is_old = lambda o: any(stage_of(a.name)[0] in ("xw", "xr") for a in _chain(o))
    meta = {
        "kind": "building", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 1.0, "normal_radius": 0.03, "grain": 0.0,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 768, "q-mask": 70, "px-normal": 512, "q-normal": 70},
               "ao_passes": [(lambda o: not is_new(o), lambda o: not is_new(o)), (lambda o: not is_old(o), lambda o: is_new(o))],
               "cull": {"static": lambda o: o.name == "ws_hd_body"}},
    }

    def flags(root_):
        """vertex alpha from the flag slots, then the faces onto the paint slot and the flag slots dropped"""
        for o in root_.children_recursive:
            if o.type != "MESH":
                continue
            me = o.data
            names = [s.material.name if s.material else "" for s in o.material_slots]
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
        for tag, wv, rv, kw in (("l1", 0, 0, dict(wear=0.6, grime=0.5, dust=0.35)), ("restored", 1, 1, dict(wear=0.45, grime=0.35, dust=0.25))):
            for o in meshes:
                o.hide_render = not shown(o, wv, rv)
            with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=BR, dust_col=DUST_COL, **kw):
                out_.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"workshop_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out_
    meta["renders"] = shots
    return r, meta
