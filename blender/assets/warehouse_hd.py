"""The Level 2 warehouse, HD (build 0.51): the steel-framed store Big Tom's crew puts up at the back of the yard,
drawn as the HD workshop is (one baked atlas: R occlusion, G wear, B grime; a normal map) and replacing level2's
l2_warehouse when HD is on. Same footprint and stock positions: 5.4 x 3.4 m on a 100 mm slab (Blender X right, -Y the
open front towards the camera, Z up, the yard at z 0); sign_spot is where the game hangs the WAREHOUSE board.

What it is: two portal frames at the gables (universal columns, a mono-pitch rafter falling 300 mm to the back,
bolted haunches), an eaves beam over the open front and another at the back, cold-rolled purlins. The roof sheets are
left off, as on every building the camera looks into (it keeps the snow off the floor all the same: the game knows
the roof it stands for). Walls of dense concrete blockwork to 1.2 m with box-profile steel cladding above on
sheeting rails; the inside shows the sheets' pale backing coat. Over the front, a face-fixed roller shutter: its
hood (the sign goes on it), the bottom rail just showing, the guides down the columns and the hand chain.

Inside, from the left: a bay of adjustable pallet racking (galvanised frames with bolted lacing, orange box beams at
three levels, 18 mm chipboard decks), the crate positions of game.js whCratePos on the decks; the aisle where the
Level 3 tool rack stands (painted walkway lines either side); a cantilever rack for pipe (two columns on their base
arms, an upper arm tier, yellow end stops, a braced pair) at the pipe positions of whPipePos; a fire point at the
back right, the lighting isolator on the column and the conduit up to two fluorescent battens on the purlin.

The blockwork and the box profile come from the game's shader (game.js hdBldg, as the workshop's brick does): the
faces say what they are in their vertex alpha, 0.875 blockwork, 0.625 box-profile sheet, 0.5 bare metal (the
galvanised steel), 0 anything else.

Stages, from 'Warehouse racking' (the game's HD_KIND.wh, S.up.whcap; capacity 24 crates and 12 pipes, +12 and +6 a
step):
  s1_   the racking inspector's first visit: upright protectors and a row-end barrier, bollards inside the door
        columns, a DO NOT CLIMB plate
  s2_   a third cantilever column between the two, with its arms
  x3_ / s3_   the chipboard decks give way to galvanised steel shelf panels
  s4_   a stock board on the back wall: chalk tallies of crates and pipes in hand
  x5_ / s5_   the fluorescent battens give way to two mercury-vapour high-bays in spun aluminium reflectors
(It is 1973: no LEDs, no wire-mesh decking.)
"""
import math
import os
import re
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from ivlib import decals as DEC
from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart, decal
from ivlib.scene import anchor, root

BLOCK, BOX = 3, 4                            # flag slots: merged into paint before export, the flag kept in vertex alpha
FLAGS = {"IV_Block": 0.875, "IV_Box": 0.625}

EX, EY = 2.70, 1.70                          # outside faces of the end walls and the back wall
SLAB = 0.10                                  # slab top
CLAD = 0.03                                  # cladding (the profile is the shader's)
RAIL = 0.11                                  # sheeting rails, inside the cladding; the columns' outer faces behind them
BW = 0.14                                    # blockwork
BZ = SLAB + 5 * 0.225                        # top of the blockwork: five courses
COL = 0.152                                  # universal column, 152 x 152
CXF = EX - CLAD - RAIL - COL / 2             # frame line (column centres), 2.484
CYB = EY - CLAD - RAIL - COL / 2             # back column centres, 1.484
YF = -1.62                                   # front face of the front columns
CYF = YF + COL / 2
RZF, RZB = 3.30, 3.00                        # rafter top at the front face, at the back wall
RD = 0.2                                     # rafter, eaves beams: 203 x 133 universal beam
PD = 0.12                                    # purlins
PURLINS = (-0.55, 0.55)

STEEL, CLAD_OUT, CLAD_IN = "#2f5d8a", "#97a09e", "#cdd0ca"   # frame blue (the sign's), goosewing grey, backing coat
BLOCKC, CONC, GALV = "#a19d94", "#a8a498", "#a9b0b2"
ORANGE, YEL, YEL_D = "#e3742a", "#e3a52a", "#1d1d1d"
ANTH, CHIP = "#3b4046", "#b49a6e"
LINE = "#e8b21f"
DUST_COL = "#6b6658"                         # concrete dust and the yard's grit

# the game's stock positions (game.js), in this model's frame
RX0, RX1 = -2.38, -0.52                      # racking frames (upright centres in x)
RY0, RY1 = -0.30, 1.20                       # front and back uprights
UPW, UPD = 0.08, 0.07                        # upright section
DECKS = (0.138, 1.008, 1.908)                # deck tops: the crates sit at 0.14, 1.01, 1.91
BH = 0.10                                    # beam depth
CANT_X = (1.05, 1.75)                        # cantilever columns; the s2 column at 1.40
CANT_Y0, CANT_Y1 = 1.24, 1.44                # column front and back faces
ARM_Z = (0.30, 0.95)                         # the pipes' bases (the lower tier is the base arm itself)
ARM_TIP = -0.24


def stage_of(name):
    m = re.match(r"^([sx])(\d)_", name)
    return (m.group(1), int(m.group(2))) if m else (None, 0)


def _chain(o):
    while o is not None:
        yield o
        o = o.parent


def shown(o, step):
    for a in _chain(o):
        k, n = stage_of(a.name)
        if (k == "s" and step < n) or (k == "x" and step >= n):
            return False
    return True


def slab(p, x0, x1, y0, y1, z0, z1, color, mat=PAINT, **kw):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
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


def zr(y):
    """the rafters' top (the purlins sit on it)"""
    return RZF - (RZF - RZB) * (y - YF) / (EY - YF)


def sloped(p, x0, x1, y0, y1, dz0, dz1, color, mat=PAINT, **kw):
    """a solid under the roof line: x0..x1 across, y0..y1 along the fall, from zr - dz0 down to zr - dz1"""
    pts = [(x0, y0, zr(y0) - dz1), (x1, y0, zr(y0) - dz1), (x1, y1, zr(y1) - dz1), (x0, y1, zr(y1) - dz1),
           (x0, y0, zr(y0) - dz0), (x1, y0, zr(y0) - dz0), (x1, y1, zr(y1) - dz0), (x0, y1, zr(y1) - dz0)]
    hexa(p, pts, color, mat, **kw)


def ibeam_x(p, x0, x1, y, z_top, d=RD, w=0.133, tw=0.008, tf=0.013, color=STEEL, mat=PAINT):
    """a universal beam along X, web upright"""
    slab(p, x0, x1, y - w / 2, y + w / 2, z_top - tf, z_top, color, mat)
    slab(p, x0, x1, y - w / 2, y + w / 2, z_top - d, z_top - d + tf, color, mat)
    slab(p, x0, x1, y - tw / 2, y + tw / 2, z_top - d + tf, z_top - tf, color, mat)


def column(p, x, y, z1, d=COL, color=STEEL):
    """a universal column, web along Y (the gable frames bend in the YZ plane), on a base plate with four bolts"""
    tf, tw = 0.012, 0.008
    for s in (-1, 1):
        slab(p, x + s * (d / 2 - tf), x + s * d / 2, y - d / 2, y + d / 2, SLAB, z1, color)
    slab(p, x - tw / 2, x + tw / 2, y - d / 2 + 0.001, y + d / 2 - 0.001, SLAB, z1, color)
    slab(p, x - 0.13, x + 0.13, y - 0.13, y + 0.13, SLAB, SLAB + 0.02, color)
    slab(p, x - 0.15, x + 0.15, y - 0.15, y + 0.15, SLAB - 0.004, SLAB + 0.004, "#8d8a82", jitter=0.0)   # grout
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.cyl((x + sx * 0.1, y + sy * 0.1, SLAB + 0.03), 0.014, 0.022, "#3a3d41", METAL, segs=6, smooth=False)


def racking_frame(p, x):
    """an upright frame: two galvanised uprights, bolted lacing (horizontals and diagonals), footplates"""
    for y in (RY0, RY1):
        slab(p, x - UPW / 2, x + UPW / 2, y - UPD / 2, y + UPD / 2, SLAB, 2.70, GALV, METAL)
        slab(p, x - 0.012, x + 0.012, y - UPD / 2 - 0.002, y + UPD / 2 + 0.002, SLAB + 0.02, 2.69, "#8e9598", METAL, jitter=0.0)   # the omega's slot line
        slab(p, x - 0.07, x + 0.07, y - 0.06, y + 0.06, SLAB, SLAB + 0.008, GALV, METAL)
        for s in (-1, 1):
            p.cyl((x + s * 0.045, y, SLAB + 0.016), 0.01, 0.016, "#3a3d41", METAL, segs=6, smooth=False)
        p.box((x, y, 2.705), (UPW, UPD, 0.01), "#6f7578", METAL)                                         # cap
    ya, yb = RY0 + UPD / 2, RY1 - UPD / 2
    zs = (0.22, 0.82, 1.42, 2.02, 2.62)
    for z in (zs[0], zs[-1]):
        p.beam((x, ya, z), (x, yb, z), 0.026, GALV, METAL)
    for i, (za, zb) in enumerate(zip(zs, zs[1:])):
        a, b = (ya, yb) if i % 2 == 0 else (yb, ya)
        p.beam((x, a, za + 0.02), (x, b, zb - 0.02), 0.024, GALV, METAL)


def beam_pair(p, z_top):
    """front and back box beams of one level, with their end connectors"""
    x0, x1 = RX0 + UPW / 2, RX1 - UPW / 2
    for y, s in ((RY0 - UPD / 2 + 0.025, -1), (RY1 + UPD / 2 - 0.025, 1)):
        slab(p, x0, x1, y - 0.025, y + 0.025, z_top - BH, z_top, ORANGE, jitter=0.02)
        for xe, sx in ((x0, 1), (x1, -1)):
            slab(p, xe, xe + sx * 0.012, y - 0.03, y + 0.03, z_top - BH - 0.05, z_top + 0.01, ORANGE)


def deck_chip(p, z_top):
    x0, x1 = RX0 + UPW / 2 + 0.004, RX1 - UPW / 2 - 0.004
    y0, y1 = RY0 - UPD / 2 + 0.045, RY1 + UPD / 2 - 0.045
    z_top -= 0.003
    n = 3
    for k in range(n):                                       # three boards, short gaps between them
        xa = x0 + k * (x1 - x0) / n + 0.003
        xb = x0 + (k + 1) * (x1 - x0) / n - 0.003
        slab(p, xa, xb, y0, y1, z_top - 0.018, z_top, CHIP, jitter=0.05)


def deck_steel(p, z_top):
    """galvanised steel shelf panels, five across the bay (one under each column of crates, the seams between them),
    each with its edges turned down and a pressed rib"""
    x0, x1 = RX0 + UPW / 2 + 0.004, RX1 - UPW / 2 - 0.004
    y0, y1 = RY0 - UPD / 2 + 0.045, RY1 + UPD / 2 - 0.045
    z_top -= 0.002
    n = 5
    for k in range(n):
        xa = x0 + k * (x1 - x0) / n + 0.002
        xb = x0 + (k + 1) * (x1 - x0) / n - 0.002
        slab(p, xa, xb, y0, y1, z_top - 0.003, z_top, GALV, METAL, jitter=0.03)
        for xe in (xa, xb - 0.003):                                                   # turned-down edges
            slab(p, xe, xe + 0.003, y0, y1, z_top - 0.04, z_top - 0.003, GALV, METAL, jitter=0.0)
        xm = (xa + xb) / 2                                                            # the pressed rib
        slab(p, xm - 0.012, xm + 0.012, y0 + 0.02, y1 - 0.02, z_top - 0.0005, z_top + 0.0035, "#b9c0c2", METAL, jitter=0.0)


def cant_column(p, x):
    """a cantilever column: its base arm along the floor (the lower tier), an upper arm, end stops"""
    cy = (CANT_Y0 + CANT_Y1) / 2
    slab(p, x - 0.065, x + 0.065, CANT_Y0, CANT_Y1, SLAB + 0.2, 2.10, ANTH)                           # column (UB 203 x 133)
    slab(p, x - 0.004, x + 0.004, CANT_Y0 - 0.003, CANT_Y1 + 0.003, SLAB + 0.2, 2.10, "#30353a")
    slab(p, x - 0.07, x + 0.07, CANT_Y0 - 0.005, CANT_Y1 + 0.005, 2.10, 2.115, ANTH)                   # cap
    # the base: a deep section along the floor, out to the arm tip, the lower tier on its top
    slab(p, x - 0.065, x + 0.065, ARM_TIP, CANT_Y1 + 0.08, SLAB, ARM_Z[0], ANTH)
    slab(p, x - 0.09, x + 0.09, CANT_Y1 - 0.1, CANT_Y1 + 0.1, SLAB, SLAB + 0.012, ANTH)                # foot plate
    for sx in (-1, 1):
        p.cyl((x + sx * 0.065, CANT_Y1 + 0.05, SLAB + 0.02), 0.012, 0.02, "#2a2d31", METAL, segs=6, smooth=False)
    # upper arm: tapered I, bolted to the column flange through its end plate
    zt = ARM_Z[1]
    pts = [(x - 0.04, ARM_TIP, zt - 0.06), (x + 0.04, ARM_TIP, zt - 0.06), (x + 0.04, CANT_Y0, zt - 0.14), (x - 0.04, CANT_Y0, zt - 0.14),
           (x - 0.04, ARM_TIP, zt), (x + 0.04, ARM_TIP, zt), (x + 0.04, CANT_Y0, zt), (x - 0.04, CANT_Y0, zt)]
    hexa(p, pts, ANTH)
    slab(p, x - 0.07, x + 0.07, CANT_Y0 - 0.015, CANT_Y0, zt - 0.2, zt + 0.02, ANTH)                   # end plate
    for z in (zt - 0.17, zt - 0.01):
        for sx in (-1, 1):
            p.cyl((x + sx * 0.05, CANT_Y0 - 0.02, z), 0.009, 0.012, "#2a2d31", METAL, axis="Y", segs=6, smooth=False)
    for z0 in ARM_Z:                                                                                  # end stops, yellow
        slab(p, x - 0.04, x + 0.04, ARM_TIP, ARM_TIP + 0.05, z0, z0 + 0.09, YEL)
        slab(p, x - 0.05, x + 0.05, ARM_TIP - 0.002, ARM_TIP + 0.052, z0 + 0.09, z0 + 0.1, YEL)
    return cy


def build(mats):
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    r = root("warehouse_hd")
    tmp = tempfile.mkdtemp(prefix="iv_dec_")
    sheet_path = os.path.join(tmp, "warehouse_hd_decals.png")
    UV = DEC.sheet(sheet_path, seed=21, text={
        "maker_name": ("LOAD NOTICE", "VALLEY STORAGE CO."),
        "maker": ("1000 kg PER BEAM LEVEL  UDL", "3000 kg PER BAY    3 LEVELS"),
        "danger": ("DO NOT CLIMB", "THE RACKING"),
        "air": ("#b3261e", "#ffffff", "FIRE POINT"),
        "hv": None,
        "name": ("#1f2723", "#e2e1d8", "Stock in hand"),
    })
    sheet = bpy.data.images.load(sheet_path)

    b = HDPart("wh_hd_body", seed=2101)

    # =================================================================================== slab
    slab(b, -EX, EX, -EY + 0.0, EY, 0.0, SLAB, CONC, jitter=0.0)
    slab(b, -EX - 0.002, EX + 0.002, -EY - 0.003, -EY + 0.045, SLAB - 0.045, SLAB + 0.003, GALV, METAL)   # nosing angle
    slab(b, -EX + 0.04, EX - 0.04, -EY + 0.06, -EY + 0.11, SLAB, SLAB + 0.002, LINE, jitter=0.0)        # edge line
    for x in (-0.36, 0.36):                                                                           # the aisle's walkway lines
        slab(b, x - 0.025, x + 0.025, -EY + 0.14, 1.40, SLAB, SLAB + 0.002, LINE, jitter=0.0)
    slab(b, -0.003, 0.003, -EY, 1.52, SLAB - 0.004, SLAB + 0.0012, "#6d6a62", jitter=0.0)              # saw cut

    # =================================================================================== frame
    for sx in (-1, 1):
        x = sx * CXF
        column(b, x, CYF, zr(CYF) - RD)
        column(b, x, CYB, zr(CYB) - RD)
        # rafter on the gable frame: top flange, web, bottom flange, all following the fall
        sloped(b, x - 0.0665, x + 0.0665, YF - 0.03, EY - CLAD, 0.0, 0.013, STEEL)
        sloped(b, x - 0.004, x + 0.004, YF - 0.03, EY - CLAD, 0.013, RD - 0.013, STEEL)
        sloped(b, x - 0.0665, x + 0.0665, YF - 0.03, EY - CLAD, RD - 0.013, RD, STEEL)
        for near, far in ((CYF + COL / 2, CYF + COL / 2 + 0.45), (CYB - COL / 2, CYB - COL / 2 - 0.45)):   # haunches
            zn, zf = zr(near) - RD, zr(far) - RD
            b.prism([(near, zn), (far, zf), (near, zn - 0.3)], 0.008, STEEL, PAINT, plane="YZ", offset=x)
            b.prism([(near, zn - 0.3), (far, zf), (far, zf - 0.012), (near, zn - 0.312)], 0.12, STEEL, PAINT, plane="YZ", offset=x)
    ibeam_x(b, -CXF + COL / 2, CXF - COL / 2, CYF, zr(CYF))                                               # front eaves beam
    ibeam_x(b, -CXF + COL / 2, CXF - COL / 2, CYB, zr(CYB))                                               # back eaves beam
    for y in PURLINS + (CYF + 0.02, CYB - 0.02):                                                          # purlins (Zed, galvanised)
        z0 = zr(y)
        slab(b, -CXF - 0.07, CXF + 0.07, y - 0.0015, y + 0.0015, z0, z0 + PD, GALV, METAL)
        slab(b, -CXF - 0.07, CXF + 0.07, y - 0.0015, y + 0.062, z0, z0 + 0.0025, GALV, METAL)
        slab(b, -CXF - 0.07, CXF + 0.07, y - 0.062, y + 0.0015, z0 + PD - 0.0025, z0 + PD, GALV, METAL)
        for sx in (-1, 1):
            slab(b, sx * CXF - 0.004, sx * CXF + 0.004, y + 0.0015, y + 0.07, z0, z0 + 0.1, GALV, METAL)   # cleat
    for sx in (-1, 1):                                                                                   # eaves-beam end plates
        for y in (CYF, CYB):
            slab(b, sx * (CXF - COL / 2) - 0.01, sx * (CXF - COL / 2) + 0.01, y - 0.07, y + 0.07, zr(y) - RD - 0.02, zr(y), STEEL)

    # =================================================================================== walls
    # blockwork to 1.2 m, back and ends (the ends from the front columns); the shader draws the joints
    slab(b, -EX, EX, EY - BW, EY, SLAB, BZ, BLOCKC, BLOCK, jitter=0.0)
    for sx in (-1, 1):
        slab(b, sx * (EX - BW), sx * EX, YF, EY - BW, SLAB, BZ, BLOCKC, BLOCK, jitter=0.0)
    # a pressed steel flashing over the blockwork, the cladding's foot
    slab(b, -EX - 0.02, EX + 0.02, EY - BW - 0.005, EY + 0.02, BZ, BZ + 0.012, CLAD_OUT, jitter=0.0)
    for sx in (-1, 1):
        slab(b, sx * (EX - BW) - sx * 0.005, sx * (EX + 0.02), YF - 0.005, EY - BW - 0.005, BZ, BZ + 0.012, CLAD_OUT, jitter=0.0)
    # cladding: an outer skin (goosewing grey) and the inner face's backing coat; the box profile is the shader's
    top_b = zr(EY) + PD
    slab(b, -EX, EX, EY - CLAD / 2, EY, BZ + 0.012, top_b, CLAD_OUT, BOX, jitter=0.0)
    slab(b, -EX + CLAD, EX - CLAD, EY - CLAD, EY - CLAD / 2, BZ + 0.012, top_b, CLAD_IN, BOX, jitter=0.0)
    for sx in (-1, 1):
        x_out, x_in = sx * EX, sx * (EX - CLAD)
        for (xa, xb, col) in ((x_out - sx * CLAD / 2, x_out, CLAD_OUT), (x_in, x_in + sx * CLAD / 2, CLAD_IN)):
            x0, x1 = sorted((xa, xb))
            y0, y1 = YF, EY - (CLAD if col == CLAD_IN else 0.0)
            pts = [(x0, y0, BZ + 0.012), (x1, y0, BZ + 0.012), (x1, y1, BZ + 0.012), (x0, y1, BZ + 0.012),
                   (x0, y0, zr(y0) + PD), (x1, y0, zr(y0) + PD), (x1, y1, zr(y1) + PD), (x0, y1, zr(y1) + PD)]
            hexa(b, pts, col, BOX)
        # the corner and front-edge flashings, and the verge capping along the top
        slab(b, sx * (EX + 0.004) - 0.0, sx * (EX - 0.07), YF - 0.006, YF + 0.004, BZ, zr(YF) + PD + 0.01, CLAD_OUT, jitter=0.0)
        pts = [(sx * (EX + 0.012), YF - 0.01, 0), (sx * (EX - CLAD - 0.01), YF - 0.01, 0), (sx * (EX - CLAD - 0.01), EY + 0.012, 0), (sx * (EX + 0.012), EY + 0.012, 0)]
        hexa(b, [(px, py, zr(min(py, EY)) + PD) for px, py, _ in pts] + [(px, py, zr(min(py, EY)) + PD + 0.02) for px, py, _ in pts], CLAD_OUT)
    slab(b, -EX - 0.012, EX + 0.012, EY - CLAD - 0.01, EY + 0.012, top_b, top_b + 0.02, CLAD_OUT, jitter=0.0)
    # sheeting rails inside the cladding (Zed, galvanised), back and ends
    for z in (1.85, 2.55):
        slab(b, -CXF + COL / 2, CXF - COL / 2, EY - CLAD - RAIL, EY - CLAD, z - 0.0015, z + 0.0015, GALV, METAL)
        slab(b, -CXF + COL / 2, CXF - COL / 2, EY - CLAD - RAIL, EY - CLAD - RAIL + 0.003, z - 0.07, z, GALV, METAL)
        slab(b, -CXF + COL / 2, CXF - COL / 2, EY - CLAD - 0.003, EY - CLAD, z, z + 0.07, GALV, METAL)
        for sx in (-1, 1):
            xr_ = sx * (EX - CLAD - RAIL)
            slab(b, xr_, xr_ + sx * RAIL, CYF + COL / 2, CYB - COL / 2, z - 0.0015, z + 0.0015, GALV, METAL)
            slab(b, xr_, xr_ + sx * 0.003, CYF + COL / 2, CYB - COL / 2, z - 0.07, z, GALV, METAL)

    # =================================================================================== roller shutter, front
    hz0, hz1 = 2.70, 3.06
    slab(b, -EX + 0.06, EX - 0.06, -1.745, YF, hz0, hz1, CLAD_OUT, jitter=0.0)                            # hood
    slab(b, -EX + 0.06, EX - 0.06, -1.75, -1.742, hz1 - 0.012, hz1 + 0.006, CLAD_OUT, jitter=0.0)         # its folded top edge
    for sx in (-1, 1):
        slab(b, sx * (EX - 0.06), sx * (EX - 0.05), -1.748, YF, hz0 - 0.004, hz1 + 0.004, "#8a9290", jitter=0.0)   # end plates
        gx = sx * CXF
        slab(b, gx - 0.045, gx + 0.045, -1.71, YF, SLAB, hz0, "#8e9496", METAL)                            # guide channel
        slab(b, gx - sx * 0.02 - 0.012, gx - sx * 0.02 + 0.012, -1.715, -1.70, SLAB, hz0, "#2b2e31", METAL, jitter=0.0)   # its slot
    slab(b, -CXF + 0.04, CXF - 0.04, -1.70, -1.64, hz0 - 0.05, hz0, "#6f7579", METAL)                     # bottom rail
    for x in (-1.2, 1.2):
        slab(b, x - 0.06, x + 0.06, -1.715, -1.70, hz0 - 0.07, hz0 - 0.05, "#2b2e31", METAL)               # lifting handles
    gx = CXF - 0.12                                                                                      # hand chain and its keeper
    for dx in (-0.025, 0.025):
        b.tube([(gx + dx, -1.735, hz0 + 0.05), (gx + dx, -1.735, 1.2)], 0.004, "#5a5f63", METAL, segs=4, caps=False)
    slab(b, gx - 0.04, gx + 0.04, -1.735, -1.70, 1.12, 1.2, "#3a3d41", METAL)

    # =================================================================================== racking, left
    for x in (RX0, RX1):
        racking_frame(b, x)
    for z in DECKS:
        beam_pair(b, z)
    # pipe cantilever, right: two columns braced together
    for x in CANT_X:
        cant_column(b, x)
    xa, xb = CANT_X[0] + 0.065, CANT_X[1] - 0.065
    yb_ = CANT_Y1 - 0.01
    for za, zb in ((0.45, 1.25), (1.25, 2.0)):
        b.beam((xa, yb_, za), (xb, yb_, zb), 0.03, ANTH)
        b.beam((xa, yb_, zb), (xb, yb_, za), 0.03, ANTH)
    for z in (1.25, 2.0):
        slab(b, xa, xb, yb_ - 0.025, yb_ + 0.025, z - 0.03, z + 0.03, ANTH)

    # =================================================================================== fire point, isolator, conduit
    fx, fy = 2.18, 1.36
    slab(b, fx - 0.22, fx + 0.22, fy - 0.12, fy + 0.12, SLAB, SLAB + 0.03, "#b3261e")                    # the stand
    slab(b, fx - 0.21, fx + 0.21, fy + 0.1, fy + 0.12, SLAB + 0.03, SLAB + 0.42, "#b3261e")
    for dx, co2 in ((-0.1, False), (0.1, True)):                                                        # water; CO2 with its horn
        z0 = SLAB + 0.03
        b.cyl((fx + dx, fy, z0 + 0.25), 0.075, 0.5, "#c0281f", PAINT, segs=12)
        b.dome((fx + dx, fy, z0 + 0.5), 0.075, "#c0281f", PAINT, segs=(12, 3), scale=(1, 1, 0.35))
        b.cyl((fx + dx, fy, z0 + 0.55), 0.025, 0.06, "#2a2a2a", METAL, segs=8)
        b.box((fx + dx + 0.02, fy - 0.02, z0 + 0.59), (0.07, 0.02, 0.015), "#2a2a2a", METAL)
        if co2:
            b.tube([(fx + dx + 0.03, fy - 0.02, z0 + 0.56), (fx + dx + 0.08, fy - 0.06, z0 + 0.5)], 0.008, "#1b1b1b", PAINT, segs=5)
            b.cyl((fx + dx + 0.08, fy - 0.08, z0 + 0.4), 0.03, 0.18, "#1b1b1b", PAINT, segs=10, radius2=0.012)
        else:
            b.tube([(fx + dx + 0.03, fy - 0.02, z0 + 0.56), (fx + dx + 0.07, fy - 0.05, z0 + 0.47), (fx + dx + 0.06, fy - 0.07, z0 + 0.28)], 0.008, "#1b1b1b", PAINT, segs=5)
    ix, iy, iz = CXF, CYB - COL / 2, 1.45                                                                # isolator on the back column
    slab(b, ix - 0.07, ix + 0.07, iy - 0.07, iy, iz - 0.11, iz + 0.11, "#c9c6bd")
    b.cyl((ix, iy - 0.075, iz), 0.03, 0.014, "#b3261e", PAINT, axis="Y", segs=10)
    b.box((ix, iy - 0.085, iz), (0.012, 0.012, 0.06), "#e3a52a", PAINT, rot=(0, 35, 0))
    cy_ = 0.58                                                                                           # along the rafter, then the purlin
    b.tube([(ix, iy - 0.035, iz + 0.11), (ix, iy - 0.035, zr(iy) - RD - 0.03), (ix - 0.1, iy - 0.035, zr(iy) - RD - 0.03),
            (ix - 0.1, cy_, zr(cy_) - RD - 0.03), (ix - 0.1, cy_, zr(cy_) - 0.02), (-2.2, cy_, zr(cy_) - 0.02)], 0.011, GALV, METAL, segs=6)
    # a sack truck stood against the end wall, by the pipe
    sx_, sy_ = 2.36, 0.35                                                    # its frame leans back on the wall, wheels to the wall
    for dy in (-0.17, 0.17):
        b.tube([(sx_ - 0.04, sy_ + dy, SLAB + 0.1), (sx_ + 0.08, sy_ + dy, SLAB + 0.75), (sx_ + 0.12, sy_ + dy * 0.8, SLAB + 1.22)], 0.014, "#c0281f", PAINT, segs=6)
        b.cyl((sx_ + 0.04, sy_ + dy * 1.25, SLAB + 0.12), 0.12, 0.06, "#1b1b1b", PAINT, axis="Y", segs=12)
    b.beam((sx_ + 0.04, sy_ - 0.2, SLAB + 0.12), (sx_ + 0.04, sy_ + 0.2, SLAB + 0.12), 0.02, "#5a5f63", METAL)   # axle
    for z in (0.45, 0.85):
        xz = sx_ - 0.04 + 0.12 * (z - 0.1) / 0.65
        b.beam((xz, sy_ - 0.17, SLAB + z), (xz, sy_ + 0.17, SLAB + z), 0.016, "#c0281f", PAINT)
    slab(b, sx_ - 0.24, sx_ - 0.03, sy_ - 0.18, sy_ + 0.18, SLAB, SLAB + 0.01, "#8d939a", METAL)          # toe plate

    # =================================================================================== stage parts
    s1 = HDPart("s1_guards", seed=2111)                    # the racking inspection's first recommendations
    for x in (RX0, RX1):
        y = RY0
        slab(s1, x - 0.065, x + 0.065, y - UPD / 2 - 0.012, y - UPD / 2 - 0.004, SLAB, SLAB + 0.4, YEL)
        for s in (-1, 1):
            slab(s1, x + s * 0.065 - 0.004, x + s * 0.065 + 0.004, y - UPD / 2 - 0.012, y + UPD / 2 + 0.01, SLAB, SLAB + 0.4, YEL)
        for k in range(3):
            slab(s1, x - 0.066, x + 0.066, y - UPD / 2 - 0.014, y - UPD / 2 - 0.011, SLAB + 0.06 + k * 0.13, SLAB + 0.11 + k * 0.13, YEL_D, jitter=0.0)
    bx_ = RX1 + 0.09                                                                                     # row-end barrier on the aisle side
    for y in (RY0 - 0.04, RY1):
        s1.box((bx_, y, SLAB + 0.2), (0.08, 0.08, 0.4), YEL, PAINT)
        slab(s1, bx_ - 0.07, bx_ + 0.07, y - 0.07, y + 0.07, SLAB, SLAB + 0.01, YEL)
    slab(s1, bx_ - 0.03, bx_ + 0.03, RY0 - 0.04, RY1, SLAB + 0.28, SLAB + 0.38, YEL)
    for k in range(5):
        y0 = RY0 + 0.1 + k * 0.28
        slab(s1, bx_ + 0.03, bx_ + 0.033, y0, y0 + 0.12, SLAB + 0.28, SLAB + 0.38, YEL_D, jitter=0.0)
    for sx in (-1, 1):                                                                                   # door bollards
        x, y = sx * (CXF - 0.19), -1.56
        s1.cyl((x, y, SLAB + 0.5), 0.055, 1.0, YEL, PAINT, segs=12)
        s1.dome((x, y, SLAB + 1.0), 0.055, YEL, PAINT, segs=(12, 3), scale=(1, 1, 0.5))
        for z in (0.7, 0.85):
            s1.cyl((x, y, SLAB + z), 0.056, 0.06, YEL_D, PAINT, segs=12, smooth=True)
        slab(s1, x - 0.1, x + 0.1, y - 0.1, y + 0.1, SLAB, SLAB + 0.01, YEL)

    s2 = HDPart("s2_cant", seed=2112)                       # the third cantilever column
    cant_column(s2, (CANT_X[0] + CANT_X[1]) / 2)

    chip = HDPart("x3_decks", seed=2113)
    mesh = HDPart("s3_decks", seed=2114)
    for z in DECKS:
        deck_chip(chip, z)
        deck_steel(mesh, z)

    s4 = HDPart("s4_board", seed=2115)                      # the stock board: a blackboard in a timber frame, on the back wall
    BX0, BX1, BZ0, BZ1 = -0.45, 0.45, 1.42, 2.04
    by = EY - CLAD - RAIL                                    # in front of the sheeting rails
    slab(s4, BX0, BX1, by - 0.02, by, BZ0, BZ1, "#1f2723", jitter=0.0)
    for x0_, x1_, z0_, z1_ in ((BX0 - 0.03, BX1 + 0.03, BZ1, BZ1 + 0.03), (BX0 - 0.03, BX1 + 0.03, BZ0 - 0.03, BZ0),
                               (BX0 - 0.03, BX0, BZ0, BZ1), (BX1, BX1 + 0.03, BZ0, BZ1)):
        slab(s4, x0_, x1_, by - 0.03, by, z0_, z1_, "#7a5a3a", jitter=0.04)
    slab(s4, BX0, BX1, by - 0.075, by - 0.02, BZ0 - 0.045, BZ0 - 0.03, "#7a5a3a", jitter=0.04)               # chalk ledge
    s4.box((-0.2, by - 0.05, BZ0 - 0.022), (0.06, 0.012, 0.012), "#efeee6", PAINT)                          # a stick of chalk
    s4.box((0.25, by - 0.05, BZ0 - 0.012), (0.12, 0.04, 0.03), "#8a6a48", PAINT)                            # the duster
    ch = "#d9d8cf"
    yc = by - 0.0215
    slab(s4, -0.002, 0.002, yc - 0.001, yc + 0.001, BZ0 + 0.04, BZ1 - 0.12, ch, jitter=0.0)                  # the column rule
    slab(s4, BX0 + 0.04, BX1 - 0.04, yc - 0.001, yc + 0.001, BZ1 - 0.122, BZ1 - 0.118, ch, jitter=0.0)
    for col, groups in ((-0.4, 6), (0.05, 4)):                                                         # tallies in fives
        for g in range(groups):
            gx = col + 0.03 + (g % 3) * 0.12
            gz = BZ1 - 0.2 - (g // 3) * 0.14
            for k in range(4):
                slab(s4, gx + k * 0.02, gx + k * 0.02 + 0.004, yc - 0.001, yc + 0.001, gz - 0.05, gz + 0.05, ch, jitter=0.0)
            s4.box((gx + 0.03, yc, gz), (0.004, 0.002, 0.125), ch, PAINT, rot=(0, 58, 0), jitter=0.0)

    old_l = HDPart("x5_lights", seed=2116)                  # twin 5 ft fluorescent battens on chains from the purlin
    new_l = HDPart("s5_lights", seed=2117)
    py = PURLINS[1]
    for lx in (-1.45, 1.40):
        z = zr(py) - 0.42
        slab(old_l, lx - 0.76, lx + 0.76, py - 0.06, py + 0.06, z, z + 0.06, "#e7e6df")
        for dy in (-0.03, 0.03):
            old_l.cyl((lx, py + dy, z - 0.012), 0.013, 1.46, "#f4f3ea", PAINT, axis="X", segs=8)
        for dx in (-0.6, 0.6):
            old_l.tube([(lx + dx, py, z + 0.06), (lx + dx, py, zr(py) - 0.005)], 0.004, "#5a5f63", METAL, segs=4, caps=False)
        z = zr(py) - 0.48                                   # high-bay: spun aluminium bell, the gear box over it, the lamp's tip below (7 cm over the top crates)
        new_l.cyl((lx, py, z + 0.13), 0.25, 0.26, "#c3c8ca", METAL, segs=20, radius2=0.09)
        new_l.cyl((lx, py, z + 0.27), 0.09, 0.03, "#9aa0a3", METAL, segs=14)
        new_l.box((lx, py, z + 0.33), (0.2, 0.14, 0.1), "#5f6668", METAL)
        new_l.sphere((lx, py, z - 0.005), 0.06, "#efeee2", PAINT, segs=(10, 6), scale=(1, 1, 0.7))
        new_l.tube([(lx, py, z + 0.38), (lx, py, zr(py) - 0.005)], 0.005, "#5a5f63", METAL, segs=4, caps=False)
        new_l.tube([(lx + 0.1, py, z + 0.33), (lx + 0.25, py + 0.02, z + 0.38), (lx + 0.3, 0.58, zr(0.58) - 0.03)], 0.006, "#1b1b1b", PAINT, segs=4)

    for part in (b, s1, s2, chip, mesh, s4, old_l, new_l):
        part.to_object(mats, parent=r)

    # =================================================================================== decal plates
    off = 0.003
    quads = [
        ((RX1, RY0 - UPD / 2 - off, 1.56), 0.24, 0.12, "-Y", UV["maker"]),                                # load notice on the end frame
        ((fx, EY - CLAD - off, 1.55), 0.24, 0.12, "-Y", UV["air"]),                                        # FIRE POINT
        ((ix, iy - 0.07 - off, iz + 0.075), 0.09, 0.03, "-Y", UV["isolator"]),
    ]
    decal("dec_main", quads, mats, sheet, parent=r)
    decal("s4_dec_board", [((-0.12, by - 0.0225, BZ1 - 0.065), 0.58, 0.09, "-Y", UV["name"])], mats, sheet, parent=r)
    decal("s1_dec_climb", [((RX0, RY0 - UPD / 2 - off, 0.82), 0.2, 0.1, "-Y", UV["danger"])], mats, sheet, parent=r)

    anchor("sign_spot", (0, -1.752, 2.86), r)

    # =================================================================================== bake, flags, renders
    is_new = lambda o: any(stage_of(a.name)[0] == "s" for a in _chain(o))
    is_old = lambda o: any(stage_of(a.name)[0] == "x" for a in _chain(o))
    meta = {
        "kind": "building", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.02, "grain": 0.0,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 768, "q-mask": 70, "px-normal": 512, "q-normal": 70, "q-decal": 66},
               "ao_passes": [(lambda o: not is_new(o), lambda o: not is_new(o)), (lambda o: not is_old(o), lambda o: is_new(o))],
               "cull": {"static": lambda o: o.name == "wh_hd_body"}},
    }

    def flags(root_):
        """vertex alpha from the flag slots, then the faces onto the paint slot and the flag slots dropped"""
        for o in root_.children_recursive:
            if o.type != "MESH" or "dec_" in o.name:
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
        meshes = [o for o in root_.children_recursive if o.type == "MESH" and not "dec_" in o.name]
        saved = {o.name: [s.material for s in o.material_slots] for o in meshes}
        for o in meshes:
            for s in o.material_slots:
                if s.material and s.material.name in FLAGS:
                    s.material = mats[0]
        out_ = []
        for tag, st, kw in (("s0", 0, dict(wear=0.08, grime=0.12, dust=0.15)), ("s5", 5, dict(wear=0.3, grime=0.35, dust=0.35))):
            for o in meshes:
                o.hide_render = not shown(o, st)
            with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=STEEL, dust_col=DUST_COL, **kw):
                out_.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"warehouse_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out_
    meta["renders"] = shots
    return r, meta
