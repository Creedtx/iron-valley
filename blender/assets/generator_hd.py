"""Generator Mk I, HD (build 0.48): "Old Faithful", the workshop's 1948 diesel generating set. The same job as
generator.py in the game (the moving flywheel and status_lamp, fix_spot, issue_anchor, smoke) plus crank_spot (where
the starting handle goes on, for the prologue), feed_spot (where the cable to the switchboard leaves the control
panel) and alt_spot (the alternator's terminal box, where a failing alternator sparks).

How the set is built (Blender X right, -Y the front towards the camera, Z up; the plinth top is z 0):
  a slow-speed two-cylinder water-cooled oil engine, its crankshaft front to back. The big spoked flywheel is on
  the crankshaft's front end, facing the camera, with the starting dog on the nose (hand start: decompression
  levers on both heads). The alternator is coupled to the back end and sits in line behind the engine on the same
  bedplate, its exciter on the far end and its terminal box on the right. Tank cooling: the water runs by
  thermosyphon from the heads to a galvanised tank on the right and back into the block, no pump or fan. Inlet and
  exhaust on the right, the exhaust up a stack stayed to the back wall; the injection pump and governor on the
  left, fed from a gravity tank on a stand. The control panel (meters, main switch, running lamp) stands on legs at
  the back right and the cable to the switchboard leaves it at the bottom.

Upgrade stages follow two of the game's upgrade lines. sN_ shows from Generator tune-up step N on, xN_ only below
it; fN_ / xfN_ the same for Fuel saver (every child goes with its parent):
  tune-up 0   as found: an oily rag tied over the air intake; a plain rusty stack with a tin can for a cap and a rag
              bandage on a blowing joint; perished water hoses patched with tape; a rusty tray under the flywheel
          1   an oil-bath air cleaner on the intake
          2   a proper exhaust: a flexible section, a silencer, a hinged rain flap; a mesh guard over the flywheel's
              lower half
          3   new hoses on clips, a drip tray; fresh paint (the game's shader: the old body wears as if new)
  fuel 0      a dented old tank, the fuel line a rubber hose wired on, a tin catching the drips
       1      a copper line and a glass sediment bowl (water trap)
       2      a galvanised day tank with a sight glass, a vent and a filter cap
       3      a fuel meter on the stand
"""
import math
import os
import re
import tempfile

import bpy

from ivlib import decals as DEC
from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart, decal
from ivlib.scene import anchor, root

RED, RED_D = "#8e3328", "#6c2a22"   # Old Faithful's red, and the bedplate's darker shade
SD, GM, ST, CH = "steel_dark", "gunmetal", "steel", "chrome"
GALV = "#9ea5a8"                     # galvanised sheet
RUST = "#4a3a30"                     # the old stack
PANEL = "#4d5650"                    # switchgear grey-green
OLIVE = "#5f6440"                    # the old fuel tank
COPPER = "#b87333"
RAG = "#8a7d62"
HOSE = "#1e1f21"
TAPE = "#2a2a2a"

CX, CZ = -0.30, 0.50                 # the crankshaft (x, z); it runs along Y
YFLY, FR, FW = -0.72, 0.34, 0.09     # flywheel: centre y, radius, width
C1, C2 = -0.395, -0.145              # the cylinders' centres along Y
TK, TR = (0.24, -0.24), 0.23         # cooling tank: centre (x, y) and radius; z 0.1 .. 0.96
FT_X, FT_Z, FT_R = -0.66, 1.0, 0.14  # fuel tank: x, centre height, radius; it runs y -0.12 .. 0.42
STK = (0.14, 0.28)                   # the exhaust stack (x, y); its outlet at z 2.55
PX0, PX1, PY0, PY1, PZ0, PZ1 = 0.48, 0.88, 0.06, 0.26, 0.5, 1.24   # control panel box


def stage_of(name):
    """('s'|'x'|'f'|'xf', N) for a staged name, else (None, 0)"""
    m = re.match(r"^(xf|f|s|x)(\d)_", name)
    return (m.group(1), int(m.group(2))) if m else (None, 0)


def shown(o, gen, fuel):
    while o is not None:
        k, n = stage_of(o.name)
        if (k == "s" and gen < n) or (k == "x" and gen >= n) or (k == "f" and fuel < n) or (k == "xf" and fuel >= n):
            return False
        o = o.parent
    return True


def _chain(o):
    while o is not None:
        yield o
        o = o.parent


def tank_strips(c, r, z, w, h, uv, n=4, out=0.003):
    """a plate on the front of an upright cylinder, in n strips that follow its curve"""
    u0, v0, u1, v1 = uv
    a_half = w / 2 / r
    quads = []
    for i in range(n):
        a0, a1 = -a_half + 2 * a_half * i / n, -a_half + 2 * a_half * (i + 1) / n
        p0 = (c[0] + math.sin(a0) * (r + out), c[1] - math.cos(a0) * (r + out))
        p1 = (c[0] + math.sin(a1) * (r + out), c[1] - math.cos(a1) * (r + out))
        quads.append(([(p0[0], p0[1], z - h / 2), (p1[0], p1[1], z - h / 2), (p1[0], p1[1], z + h / 2), (p0[0], p0[1], z + h / 2)],
                      (u0 + (u1 - u0) * i / n, v0, u0 + (u1 - u0) * (i + 1) / n, v1)))
    return quads


def build(mats):
    r = root("generator_hd")
    tmp = tempfile.mkdtemp(prefix="iv_dec_")
    sheet_path = os.path.join(tmp, "generator_hd_decals.png")
    UV = DEC.sheet(sheet_path, seed=13, text={
        "maker_name": ("VALLEY MACHINE CO.", "OIL ENGINES"),
        "maker": ("2 CYL   18 B.H.P.   1000 R.P.M.", "No. 1127          1948"),
        "rating_old": ("ALTERNATOR  12.5 kVA  0.8 P.F.", "415/240 V  3 PH  50 c/s", "1000 r.p.m.   CONT.", "No. 48-0573"),
        "gauge": ("VOLTS", 500, 0.9, 0.83),
        "ammeter": ("AMPS", 30, 0.8, 0.45),
        "air": ("#b3261e", "#f2ede0", "DIESEL"),
        "hv": ("DANGER", "415 VOLTS"),
        "name": ("#9aa0a2", "#f1ead6", "Old Faithful"),
    })
    sheet = bpy.data.images.load(sheet_path)
    b = HDPart("generator_body", seed=81)

    # ================================================================================= bedplate and engine
    for x in (CX - 0.25, CX + 0.25):                                                                  # two channels
        b.channel((x, -0.66, 0.06), (x, 0.8, 0.06), 0.12, 0.06, 0.008, RED_D, PAINT, open_dir=(1, -1 if x < CX else 1))
    for y in (-0.64, 0.03, 0.78):                                                                     # cross members
        b.box((CX, y, 0.06), (0.44, 0.04, 0.1), RED_D, PAINT)
    for x in (CX - 0.25, CX + 0.25):                                                                  # holding-down bolts
        for y in (-0.6, 0.1, 0.74):
            b.bolt((x + (-0.035 if x < CX else 0.035), y, 0.0), axis="Z", size=0.02, sign=1)
    # crankcase: sump flange, the case, two doors on the right, the front main bearing and the crank stub
    b.box((CX, -0.27, 0.145), (0.46, 0.62, 0.05), RED, PAINT)
    b.box((CX, -0.27, 0.4), (0.38, 0.58, 0.48), RED, PAINT)
    for y in (C1, C2):
        b.box((CX + 0.193, y, 0.38), (0.008, 0.17, 0.2), RED, PAINT)
        for dy in (-0.07, 0.07):
            for dz in (-0.08, 0.08):
                b.bolt((CX + 0.197, y + dy, 0.38 + dz), axis="X", size=0.014, sign=1)
    b.cyl((CX, -0.585, CZ), 0.1, 0.05, RED, PAINT, axis="Y", segs=20)
    b.cyl((CX, -0.64, CZ), 0.045, 0.08, ST, METAL, axis="Y", segs=12)
    # cylinder block, water-jacket covers, heads with their nuts, rocker covers, lifting eyes
    b.box((CX, -0.27, 0.81), (0.31, 0.52, 0.34), RED, PAINT)
    for s in (-1, 1):
        b.box((CX + s * 0.158, -0.27, 0.8), (0.006, 0.38, 0.2), RED, PAINT)
    for i, y in enumerate((C1, C2)):
        b.box((CX, y, 1.04), (0.3, 0.236, 0.12), RED, PAINT)
        for dx in (-0.11, 0.11):
            for dy in (-0.09, 0.09):
                b.cyl((CX + dx, y + dy, 1.11), 0.013, 0.02, SD, METAL, segs=6, smooth=False)
        b.box((CX, y, 1.13), (0.2, 0.17, 0.06), RED, PAINT, bevel=0.01)
        b.cyl((CX, y, 1.16), 0.07, 0.17, RED, PAINT, axis="Y", segs=12)
        b.cyl((CX + 0.06, y - 0.04, 1.2), 0.012, 0.02, SD, METAL, segs=6, smooth=False)               # cover nut
        if i == 0:
            b.cyl((CX - 0.05, y, 1.235), 0.026, 0.03, "brass", METAL, segs=10)                         # oil filler
        # decompression lever: a short arm on the head's left with a ball
        b.beam((CX - 0.1, y + 0.06, 1.12), (CX - 0.2, y + 0.06, 1.2), 0.016, SD)
        b.sphere((CX - 0.2, y + 0.06, 1.2), 0.018, "black", METAL, segs=(8, 5))
        # injector, slanted out of the head's left side, its leak-off pipe
        b.cyl((CX - 0.16, y - 0.02, 1.09), 0.018, 0.11, ST, METAL, segs=10, rot=(0, -30, 0))
        b.cyl((CX - 0.19, y - 0.02, 1.14), 0.012, 0.03, GM, METAL, segs=6, rot=(0, -30, 0), smooth=False)
    b.tube([(CX - 0.19, C1 - 0.02, 1.16), (CX - 0.2, -0.27, 1.19), (CX - 0.19, C2 - 0.02, 1.16)], 0.004, ST, METAL, segs=5)
    for y in (-0.52, -0.02):
        b.ring((CX, y, 1.12), 0.03, 0.018, 0.012, SD, METAL, axis="X", segs=10)                        # lifting eyes
    # front water outlet, an oil pressure gauge on a bracket over the flywheel
    b.cyl((CX + 0.06, -0.53, 1.05), 0.035, 0.04, RED, PAINT, axis="Y", segs=12)
    b.box((CX - 0.12, -0.545, 0.93), (0.012, 0.03, 0.1), SD, METAL)
    b.cyl((CX - 0.12, -0.56, 0.98), 0.033, 0.02, "black", METAL, axis="Y", segs=14)
    b.cyl((CX - 0.12, -0.571, 0.98), 0.027, 0.004, "cream", PAINT, axis="Y", segs=14, smooth=False)
    b.box((CX - 0.12 + 0.008, -0.574, 0.985), (0.003, 0.002, 0.02), "black", PAINT, rot=(0, -35, 0))
    # left side: the injection pump on its cambox, delivery pipes to the injectors, the governor and speed lever
    b.box((CX - 0.215, -0.3, 0.55), (0.05, 0.2, 0.09), RED, PAINT)
    b.box((CX - 0.235, -0.3, 0.66), (0.07, 0.15, 0.13), "#2c2f33", METAL)
    for y, yi in ((-0.34, C1), (-0.26, C2)):
        b.cyl((CX - 0.235, y, 0.74), 0.013, 0.03, ST, METAL, segs=6, smooth=False)
        b.tube([(CX - 0.235, y, 0.755), (CX - 0.25, y, 0.86), (CX - 0.2, (y + yi) / 2, 0.98), (CX - 0.18, yi - 0.02, 1.12)], 0.004, ST, METAL, segs=5)
    b.dome((CX - 0.17, -0.505, 0.48), 0.07, RED, PAINT, segs=(12, 4), scale=(1, 0.6, 1))
    b.beam((CX - 0.215, -0.47, 0.5), (CX - 0.27, -0.47, 0.7), 0.014, SD)
    b.sphere((CX - 0.27, -0.47, 0.71), 0.017, "black", METAL, segs=(8, 5))
    b.tube([(CX - 0.255, -0.47, 0.64), (CX - 0.255, -0.38, 0.67)], 0.006, "#b8b8b0", METAL, segs=5)  # governor spring
    b.cyl((CX - 0.2, -0.05, 0.665), 0.03, 0.05, RED, PAINT, segs=12)                                     # breather
    b.tube([(CX + 0.17, -0.1, 0.62), (CX + 0.2, -0.1, 0.75)], 0.004, ST, METAL, segs=4)                    # dipstick
    b.ring((CX + 0.2, -0.1, 0.77), 0.016, 0.009, 0.004, ST, METAL, axis="Y", segs=8)
    # right side: exhaust manifold and pipe to the stack, the inlet manifold and riser
    for y in (C1, C2):
        b.box((CX + 0.165, y, 1.02), (0.03, 0.07, 0.07), RED, PAINT)
    b.tube([(-0.1, -0.46, 1.02), (-0.1, -0.06, 1.02), (-0.08, 0.1, 1.03), (0.02, 0.22, 1.07), (STK[0], STK[1], 1.13), (STK[0], STK[1], 1.17)],
           0.04, RUST, METAL, segs=10)
    b.tube([(-0.12, -0.44, 1.1), (-0.12, -0.1, 1.1)], 0.028, RED, PAINT, segs=8)
    for y in (C1, C2):
        b.box((CX + 0.163, y + 0.03, 1.1), (0.026, 0.05, 0.05), RED, PAINT)
    b.tube([(-0.12, -0.27, 1.1), (-0.07, -0.27, 1.13), (-0.05, -0.27, 1.17), (-0.05, -0.27, 1.22)], 0.03, RED, PAINT, segs=10)
    # the coupling between engine and alternator
    b.cyl((CX, 0.065, CZ), 0.12, 0.05, SD, METAL, axis="Y", segs=16)

    # ================================================================================= the alternator
    b.cyl((CX, 0.35, CZ), 0.22, 0.42, RED, PAINT, axis="Y", segs=24)
    for y in (0.12, 0.58):                                                                            # end shields
        b.cyl((CX, y, CZ), 0.205, 0.04, RED, PAINT, axis="Y", segs=24)
    for k in range(8):                                                                                # air slots
        a = k / 8 * math.tau
        b.box((CX + math.cos(a) * 0.14, 0.598, CZ + math.sin(a) * 0.14), (0.05, 0.006, 0.02), "#1b1b1b", METAL,
              rot=(0, -math.degrees(a), 0))
    b.cyl((CX, 0.66, CZ), 0.13, 0.12, RED, PAINT, axis="Y", segs=20)                                    # exciter
    b.cyl((CX, 0.73, CZ), 0.1, 0.03, RED, PAINT, axis="Y", segs=18)
    for y in (0.22, 0.5):                                                                             # feet
        for s in (-1, 1):
            b.box((CX + s * 0.17, y, 0.2), (0.08, 0.07, 0.16), RED, PAINT)
            b.bolt((CX + s * 0.2, y, 0.28), axis="Z", size=0.016, sign=1)
    b.ring((CX, 0.36, CZ + 0.23), 0.032, 0.02, 0.014, SD, METAL, axis="Y", segs=10)                     # lifting eye
    b.box((CX + 0.25, 0.32, 0.62), (0.08, 0.16, 0.14), RED, PAINT)                                       # terminal box
    for dy in (-0.06, 0.06):
        for dz in (-0.055, 0.055):
            b.bolt((CX + 0.292, 0.32 + dy, 0.62 + dz), axis="X", size=0.012, sign=1)
    b.cyl((CX + 0.31, 0.32, 0.6), 0.018, 0.04, "brass", METAL, axis="X", segs=10)                        # gland
    b.tube([(CX + 0.33, 0.32, 0.6), (0.1, 0.32, 0.56), (0.2, 0.3, 0.44), (0.4, 0.2, 0.44), (0.47, 0.16, 0.54)], 0.014, "black", METAL, segs=8)

    # ================================================================================= cooling tank and pipes
    tx, ty = TK
    for k in range(3):                                                                                # stand legs
        a = k / 3 * math.tau + 0.5
        b.beam((tx + math.cos(a) * 0.19, ty + math.sin(a) * 0.19, 0), (tx + math.cos(a) * 0.19, ty + math.sin(a) * 0.19, 0.1), 0.035, SD)
    b.ring((tx, ty, 0.1), TR + 0.01, TR - 0.03, 0.025, SD, METAL, axis="Z", segs=24)
    b.cyl((tx, ty, 0.53), TR, 0.86, GALV, METAL, segs=28)
    for z in (0.12, 0.53, 0.94):                                                                      # rolled seams
        b.ring((tx, ty, z), TR + 0.006, TR - 0.004, 0.018, GALV, METAL, axis="Z", segs=28)
    b.cyl((tx, ty, 1.0), TR + 0.004, 0.08, GALV, METAL, segs=28, radius2=0.07)                           # conical roof
    b.cyl((tx, ty, 1.055), 0.055, 0.03, GALV, METAL, segs=16)                                            # filler and cap
    b.cyl((tx, ty, 1.08), 0.065, 0.02, SD, METAL, segs=16)
    b.tube([(tx + 0.07, ty + 0.12, 1.0), (tx + 0.07, ty + 0.12, 1.07), (tx + 0.11, ty + 0.12, 1.1), (tx + 0.15, ty + 0.12, 1.06)],
           0.01, GALV, METAL, segs=6)                                                                    # vent / overflow
    gx_, gy_ = tx - 0.1, ty - math.sqrt(TR * TR - 0.01) - 0.02                                           # gauge glass
    for z in (0.3, 0.88):
        b.box((gx_, gy_ + 0.01, z), (0.03, 0.04, 0.025), "brass", METAL)
    b.cyl((gx_, gy_, 0.59), 0.009, 0.58, "glass", METAL, segs=8)
    b.cyl((gx_, gy_, 0.5), 0.0095, 0.38, "#6f8a96", PAINT, segs=8)                                         # the water in it
    b.cyl((tx + 0.05, ty - TR - 0.01, 0.16), 0.012, 0.05, "brass", METAL, axis="Y", segs=8)            # drain cock
    b.box((tx + 0.05, ty - TR - 0.035, 0.16), (0.04, 0.008, 0.01), "brass", METAL)
    # hot water: head outlet -> along the front over the flywheel -> hose -> into the tank's upper side
    b.tube([(CX + 0.06, -0.55, 1.05), (CX + 0.06, -0.58, 1.05), (-0.06, -0.58, 1.05)], 0.022, RED, PAINT, segs=8)
    b.tube([(0.04, -0.48, 0.93), (0.09, -0.42, 0.87)], 0.022, GALV, METAL, segs=8)
    b.cyl((0.0, -0.58, 1.08), 0.02, 0.05, "brass", METAL, segs=8)                                      # thermometer
    b.cyl((0.0, -0.58, 1.11), 0.026, 0.012, "cream", PAINT, segs=12)
    # cold water: the tank's lower side -> hose -> up the crankcase -> into the block
    b.tube([(0.03, -0.3, 0.25), (-0.02, -0.3, 0.25)], 0.022, GALV, METAL, segs=8)
    b.tube([(-0.1, -0.3, 0.5), (-0.1, -0.3, 0.7), (-0.145, -0.3, 0.7)], 0.022, RED, PAINT, segs=8)

    # ================================================================================= fuel stand and the panel
    for y in (-0.06, 0.36):                                                                           # the tank's stand
        for s in (-1, 1):
            b.angle((FT_X + s * 0.13, y, 0), (FT_X + s * 0.04, y, FT_Z - FT_R - 0.02), 0.035, 0.004, SD, METAL)
        b.box((FT_X, y, FT_Z - FT_R - 0.025), (0.24, 0.04, 0.012), SD, METAL)
        b.box((FT_X, y, 0.35), (0.2, 0.025, 0.025), SD, METAL)
    b.cyl((FT_X, -0.05, FT_Z - FT_R - 0.05), 0.012, 0.04, "brass", METAL, segs=8)                     # tap
    b.box((FT_X + 0.025, -0.05, FT_Z - FT_R - 0.05), (0.04, 0.008, 0.008), "brass", METAL)
    # control panel on two legs; door, hinges, handle; meters, main switch, the gland where the feed leaves
    for x in (PX0 + 0.04, PX1 - 0.04):
        b.angle((x, (PY0 + PY1) / 2, 0), (x, (PY0 + PY1) / 2, PZ0), 0.04, 0.004, SD, METAL)
    b.box(((PX0 + PX1) / 2, (PY0 + PY1) / 2, (PZ0 + PZ1) / 2), (PX1 - PX0, PY1 - PY0, PZ1 - PZ0), PANEL, PAINT)
    b.box(((PX0 + PX1) / 2, (PY0 + PY1) / 2, PZ1 + 0.01), (PX1 - PX0 + 0.02, PY1 - PY0 + 0.02, 0.02), PANEL, PAINT)
    b.box(((PX0 + PX1) / 2, PY0 - 0.005, (PZ0 + PZ1) / 2), (PX1 - PX0 - 0.02, 0.01, PZ1 - PZ0 - 0.03), PANEL, PAINT)
    for z in (0.62, 1.12):
        b.cyl((PX0 + 0.012, PY0 - 0.01, z), 0.01, 0.06, SD, METAL, segs=6)
    b.box((PX1 - 0.03, PY0 - 0.018, 0.87), (0.016, 0.02, 0.07), CH, METAL)
    pcx = (PX0 + PX1) / 2
    for x in (pcx - 0.1, pcx + 0.1):
        b.box((x, PY0 - 0.017, 0.99), (0.13, 0.014, 0.12), "black", METAL)                              # meter bezels
    b.cyl((pcx - 0.1, PY0 - 0.016, 0.84), 0.036, 0.012, "black", METAL, axis="Y", segs=14)            # frequency meter
    b.cyl((pcx - 0.1, PY0 - 0.023, 0.84), 0.03, 0.002, "cream", PAINT, axis="Y", segs=14, smooth=False)
    b.box((pcx - 0.1, PY0 - 0.025, 0.85), (0.003, 0.002, 0.024), "black", PAINT)
    b.box((pcx + 0.1, PY0 - 0.016, 0.84), (0.09, 0.012, 0.045), "black", METAL)                         # hour meter
    b.box((pcx + 0.1, PY0 - 0.023, 0.84), (0.06, 0.002, 0.02), "cream", PAINT)
    b.cyl((pcx, PY0 - 0.02, 0.69), 0.045, 0.02, "black", METAL, axis="Y", segs=16)                    # main switch
    b.box((pcx, PY0 - 0.04, 0.69), (0.11, 0.022, 0.024), "red", PAINT, rot=(0, -30, 0))
    b.cyl((PX1 - 0.04, (PY0 + PY1) / 2, PZ0 - 0.01), 0.02, 0.03, "brass", METAL, segs=10)              # outgoing gland
    b.tube([(PX1 - 0.04, (PY0 + PY1) / 2, PZ0 - 0.025), (PX1 - 0.04, (PY0 + PY1) / 2, 0.47)], 0.016, "black", METAL, segs=8)

    # ================================================================================= the exhaust's stay
    b.ring((STK[0], STK[1], 2.05), 0.065, 0.05, 0.035, SD, METAL, axis="Z", segs=14)
    b.beam((STK[0], STK[1] + 0.06, 2.05), (STK[0], 1.38, 0.8), 0.012, SD)
    b.box((STK[0], 1.39, 0.8), (0.08, 0.04, 0.05), SD, METAL)
    # the oil can by the bedplate
    b.cyl((-0.62, -0.52, 0.045), 0.045, 0.09, "#b8862a", METAL, segs=14)
    b.cyl((-0.62, -0.52, 0.11), 0.045, 0.04, "#b8862a", METAL, segs=14, radius2=0.012)
    b.tube([(-0.62, -0.52, 0.13), (-0.62, -0.58, 0.2), (-0.62, -0.62, 0.23)], 0.004, "#b8862a", METAL, segs=5)
    b.to_object(mats, parent=r)

    # ================================================================================= tune-up stages
    p = HDPart("x1_rag", seed=82)                                                                     # rag over the intake
    p.sphere((-0.05, -0.27, 1.245), 0.045, RAG, PAINT, segs=(10, 6), scale=(1, 1, 0.7))
    p.cyl((-0.05, -0.27, 1.215), 0.036, 0.04, RAG, PAINT, segs=10)
    p.ring((-0.05, -0.27, 1.205), 0.037, 0.03, 0.006, SD, METAL, axis="Z", segs=10)
    p.to_object(mats, parent=r)
    p = HDPart("s1_air", seed=83)                                                                     # oil-bath air cleaner
    p.cyl((-0.05, -0.27, 1.245), 0.032, 0.05, RED, PAINT, segs=12)
    p.cyl((-0.05, -0.27, 1.3), 0.088, 0.08, "#2f5d8a", PAINT, segs=20)                                   # oil bowl
    p.cyl((-0.05, -0.27, 1.43), 0.08, 0.18, "#2f5d8a", PAINT, segs=20)
    p.cyl((-0.05, -0.27, 1.53), 0.095, 0.025, "#2f5d8a", PAINT, segs=20)                                 # cap
    p.cyl((-0.05, -0.27, 1.555), 0.012, 0.03, CH, METAL, segs=6, smooth=False)                         # wing nut
    p.box((-0.05, -0.27, 1.57), (0.05, 0.006, 0.014), CH, METAL)
    for a in (0.6, 2.7, 4.8):
        p.box((-0.05 + math.cos(a) * 0.09, -0.27 + math.sin(a) * 0.09, 1.34), (0.012, 0.012, 0.04), CH, METAL)
    p.to_object(mats, parent=r)

    sx, sy = STK
    p = HDPart("x2_stack", seed=84)                                                                   # plain old stack
    p.cyl((sx, sy, 1.86), 0.05, 1.38, RUST, METAL, segs=12)
    p.cyl((sx, sy, 1.38), 0.066, 0.12, RAG, PAINT, segs=10)                                             # rag bandage
    for z in (1.33, 1.43):
        p.ring((sx, sy, z), 0.068, 0.062, 0.006, SD, METAL, axis="Z", segs=10)
    p.cyl((sx + 0.015, sy, 2.6), 0.062, 0.11, "#6b5040", METAL, segs=12, rot=(0, 28, 0), caps=False)  # tin can cap
    p.cyl((sx + 0.04, sy, 2.645), 0.062, 0.006, "#6b5040", METAL, segs=12, rot=(0, 28, 0))
    p.to_object(mats, parent=r)
    p = HDPart("s2_stack", seed=85)                                                                   # the proper exhaust
    for k in range(6):                                                                                # flexible section
        p.ring((sx, sy, 1.19 + k * 0.025), 0.062, 0.045, 0.016, ST, METAL, axis="Z", segs=12)
    p.cyl((sx, sy, 1.41), 0.05, 0.18, "#3a3a3a", METAL, segs=12)
    p.cyl((sx, sy, 1.52), 0.11, 0.06, "#3a3a3a", METAL, segs=18, radius2=0.05)
    p.cyl((sx, sy, 1.8), 0.11, 0.5, "#3a3a3a", METAL, segs=20)                                         # silencer
    p.cyl((sx, sy, 2.08), 0.05, 0.06, "#3a3a3a", METAL, segs=18, radius2=0.11)
    for z in (1.62, 1.98):
        p.ring((sx, sy, z), 0.114, 0.108, 0.02, SD, METAL, axis="Z", segs=18)
    p.cyl((sx, sy, 2.33), 0.045, 0.44, "#3a3a3a", METAL, segs=12)
    p.cyl((sx, sy + 0.05, 2.555), 0.008, 0.03, SD, METAL, axis="X", segs=6)                            # rain flap hinge
    p.cyl((sx, sy + 0.005, 2.58), 0.056, 0.008, "#3a3a3a", METAL, segs=14, rot=(-25, 0, 0))
    p.to_object(mats, parent=r)
    p = HDPart("s2_guard", seed=86)                                                                   # flywheel guard
    p.mesh_panel((CX, YFLY - 0.08, 0.26), 0.78, 0.26, SD, METAL, axis="Y", pitch=0.045)
    for s in (-1, 1):
        p.angle((CX + s * 0.39, YFLY - 0.08, 0.0), (CX + s * 0.39, YFLY - 0.08, 0.4), 0.03, 0.004, SD, METAL)
        p.box((CX + s * 0.39, YFLY + 0.0, 0.39), (0.025, 0.16, 0.025), SD, METAL)
        p.box((CX + s * 0.39, YFLY + 0.0, 0.13), (0.025, 0.16, 0.025), SD, METAL)
    p.to_object(mats, parent=r)

    p = HDPart("x3_hoses", seed=87)                                                                   # perished, taped
    p.tube([(-0.06, -0.58, 1.05), (0.0, -0.55, 1.01), (0.04, -0.48, 0.93)], 0.028, HOSE, PAINT, segs=10)
    p.tube([(-0.02, -0.3, 0.25), (-0.08, -0.3, 0.3), (-0.1, -0.3, 0.5)], 0.028, HOSE, PAINT, segs=10)
    for c in ((-0.02, -0.565, 1.03), (-0.08, -0.3, 0.32)):
        p.sphere(c, 0.034, TAPE, PAINT, segs=(10, 5), scale=(1.1, 1.1, 0.9))
    p.box((CX, YFLY + 0.02, 0.018), (0.36, 0.15, 0.036), "#5a4434", METAL)                              # rusty tray
    p.box((CX, YFLY + 0.02, 0.031), (0.33, 0.12, 0.008), "#2e261c", PAINT)                              # old oil in it
    p.box((CX - 0.25, 0.4, 0.125), (0.09, 0.2, 0.012), RAG, PAINT, rot=(0, 0, 8))                      # oily rag
    p.to_object(mats, parent=r)
    p = HDPart("s3_hoses", seed=88)                                                                   # new, on clips
    p.tube([(-0.06, -0.58, 1.05), (0.0, -0.55, 1.01), (0.04, -0.48, 0.93)], 0.027, "black", PAINT, segs=12)
    p.tube([(-0.02, -0.3, 0.25), (-0.08, -0.3, 0.3), (-0.1, -0.3, 0.5)], 0.027, "black", PAINT, segs=12)
    for c, ax in (((-0.05, -0.58, 1.05), "X"), ((0.03, -0.49, 0.94), "Y"), ((-0.03, -0.3, 0.25), "X"), ((-0.1, -0.3, 0.48), "Z")):
        p.ring(c, 0.031, 0.026, 0.012, CH, METAL, axis=ax, segs=12)
    p.box((CX, -0.25, 0.122), (0.42, 0.7, 0.008), GALV, METAL)                                           # drip tray
    p.to_object(mats, parent=r)

    # ================================================================================= fuel saver stages
    line = [(FT_X, -0.05, FT_Z - FT_R - 0.07), (FT_X, -0.06, 0.74), (-0.62, -0.16, 0.7), (CX - 0.27, -0.24, 0.67)]
    p = HDPart("xf1_line", seed=89)                                                                   # rubber hose, wired
    p.tube(line, 0.008, "#2a2622", PAINT, segs=6)
    for c in (line[1], line[2]):
        p.ring(c, 0.011, 0.007, 0.006, ST, METAL, axis="Z", segs=6)
    p.cyl((FT_X + 0.02, -0.08, 0.04), 0.04, 0.08, "#7a6a50", METAL, segs=12, caps=False)                # drip tin
    p.cyl((FT_X + 0.02, -0.08, 0.002), 0.04, 0.004, "#7a6a50", METAL, segs=12)
    p.to_object(mats, parent=r)
    p = HDPart("f1_line", seed=90)                                                                    # copper and a trap
    p.tube(line, 0.005, COPPER, METAL, segs=6)
    bw = (FT_X, -0.06, 0.78)
    p.cyl((bw[0], bw[1], bw[2] + 0.02), 0.026, 0.03, "brass", METAL, segs=12)                           # bowl head
    p.cyl((bw[0], bw[1], bw[2] - 0.02), 0.022, 0.05, "glass", METAL, segs=14)                           # glass bowl
    p.sphere((bw[0], bw[1], bw[2] - 0.028), 0.014, "#c9a24a", PAINT, segs=(8, 5))                       # the fuel in it
    p.tube([(bw[0] - 0.024, bw[1], bw[2] + 0.005), (bw[0] - 0.024, bw[1], bw[2] - 0.05), (bw[0] + 0.024, bw[1], bw[2] - 0.05),
            (bw[0] + 0.024, bw[1], bw[2] + 0.005)], 0.0025, ST, METAL, segs=4)                          # wire bail
    p.to_object(mats, parent=r)

    p = HDPart("xf2_tank", seed=91)                                                                   # the old tank
    p.cyl((FT_X, 0.15, FT_Z), FT_R, 0.52, OLIVE, PAINT, axis="Y", segs=22)
    for y in (-0.11, 0.41):
        p.cyl((FT_X, y, FT_Z), FT_R - 0.01, 0.02, OLIVE, PAINT, axis="Y", segs=22, radius2=FT_R - 0.04)  # dished ends
    for y in (0.03, 0.29):
        p.ring((FT_X, y, FT_Z), FT_R + 0.006, FT_R - 0.004, 0.025, SD, METAL, axis="Y", segs=22)          # straps
    p.cyl((FT_X, 0.25, FT_Z + FT_R + 0.02), 0.03, 0.05, OLIVE, PAINT, segs=12)                           # filler and cap
    p.cyl((FT_X, 0.25, FT_Z + FT_R + 0.05), 0.036, 0.015, SD, METAL, segs=12)
    p.sphere((FT_X + 0.02, 0.27, FT_Z + FT_R + 0.06), 0.03, RAG, PAINT, segs=(8, 5), scale=(1.2, 1, 0.6))
    p.to_object(mats, parent=r)
    p = HDPart("f2_tank", seed=92)                                                                    # galvanised day tank
    p.box((FT_X, 0.15, FT_Z), (0.28, 0.54, 0.3), GALV, METAL)
    for y in (-0.12, 0.42):
        p.box((FT_X, y, FT_Z), (0.29, 0.01, 0.31), GALV, METAL)                                          # folded flanges
    p.cyl((FT_X, 0.25, FT_Z + 0.17), 0.035, 0.04, "brass", METAL, segs=12)                               # filter cap
    p.cyl((FT_X, 0.25, FT_Z + 0.195), 0.042, 0.012, "brass", METAL, segs=12)
    p.tube([(FT_X - 0.08, 0.38, FT_Z + 0.15), (FT_X - 0.08, 0.38, FT_Z + 0.28), (FT_X - 0.08, 0.33, FT_Z + 0.33), (FT_X - 0.08, 0.3, FT_Z + 0.3)],
           0.008, ST, METAL, segs=6)                                                                    # vent
    gx = FT_X + 0.1                                                                                   # sight glass
    for z in (FT_Z - 0.13, FT_Z + 0.13):
        p.box((gx, -0.135, z), (0.03, 0.03, 0.025), "brass", METAL)
    p.cyl((gx, -0.135, FT_Z), 0.008, 0.24, "glass", METAL, segs=8)
    p.cyl((gx, -0.135, FT_Z - 0.06), 0.0085, 0.11, "#c9a24a", PAINT, segs=8)                             # the fuel level
    p.to_object(mats, parent=r)
    p = HDPart("f3_meter", seed=93)                                                                   # fuel meter
    p.box((FT_X - 0.05, -0.08, 0.56), (0.08, 0.06, 0.1), "#2c2f33", METAL)
    p.cyl((FT_X - 0.05, -0.112, 0.57), 0.033, 0.008, "black", METAL, axis="Y", segs=14)
    p.cyl((FT_X - 0.05, -0.117, 0.57), 0.028, 0.002, "cream", PAINT, axis="Y", segs=14, smooth=False)
    p.box((FT_X - 0.05, -0.119, 0.575), (0.003, 0.002, 0.022), "red", PAINT, rot=(0, 40, 0))
    p.tube([(FT_X - 0.05, -0.06, 0.61), (FT_X - 0.05, -0.06, 0.7), (FT_X, -0.06, 0.74)], 0.005, COPPER, METAL, segs=5)
    p.to_object(mats, parent=r)

    # ================================================================================= moving parts
    # the flywheel turns about Y (the game turns it about its z): an empty on the crankshaft with the wheel as its
    # child, because the exporter moves a mesh node's origin to suit its quantisation grid; an empty's origin stays
    piv = anchor("flywheel", (CX, YFLY, CZ), r)
    fw = HDPart("flywheel_wheel", seed=94)
    fw.ring((0, 0, 0), FR, FR - 0.05, FW, RED, PAINT, axis="Y", segs=32)
    fw.ring((0, 0, 0), FR + 0.002, FR - 0.004, FW - 0.004, ST, METAL, axis="Y", segs=32)                 # machined rim face
    fw.cyl((0, 0, 0), 0.075, 0.14, RED, PAINT, axis="Y", segs=16)                                        # hub
    for k in range(6):
        a = k / 6 * math.tau + 0.26
        ca, sa = math.cos(a), math.sin(a)
        fw.tube([(ca * 0.07, 0, sa * 0.07), (ca * 0.18 - sa * 0.012, 0, sa * 0.18 + ca * 0.012), (ca * (FR - 0.045), 0, sa * (FR - 0.045))],
                0.022, RED, PAINT, segs=8, radii=[0.03, 0.022, 0.026])
    fw.cyl((0, -0.085, 0), 0.032, 0.03, ST, METAL, axis="Y", segs=12)                                    # starting dog
    fw.beam((-0.045, -0.095, 0), (0.045, -0.095, 0), 0.016, ST)
    fw.to_object(mats, parent=piv)

    lamp = HDPart("status_lamp", seed=95)
    lamp.cyl((0, 0, -0.02), 0.028, 0.03, CH, METAL, segs=12)
    lamp.dome((0, 0, -0.005), 0.032, "lamp", LAMP, segs=(12, 4), scale=(1, 1, 1.3))
    lamp.to_object(mats, parent=r).location = (pcx, (PY0 + PY1) / 2, PZ1 + 0.045)

    # ================================================================================= decal plates
    off = 0.0035
    quads = [
        ((CX, -0.53 - off, 0.905), 0.17, 0.085, "-Y", UV["maker"]),
        ((pcx, PY0 - 0.01 - off, 1.16), 0.2, 0.08, "-Y", UV["hv"]),
        ((pcx - 0.1, PY0 - 0.024 - off, 0.99), 0.11, 0.11, "-Y", UV["gauge"]),
        ((pcx + 0.1, PY0 - 0.024 - off, 0.99), 0.11, 0.0825, "-Y", UV["ammeter"]),
        ((pcx, PY0 - 0.01 - off, 0.625), 0.1, 0.025, "-Y", UV["isolator"]),
        ((pcx, PY0 - 0.01 - off, 0.56), 0.19, 0.08, "-Y", UV["rating_old"]),
    ] + tank_strips(TK, TR, 0.66, 0.3, 0.06, UV["name"], n=5)
    decal("dec_main", quads, mats, sheet, parent=r)
    decal("xf2_dec_diesel", [((FT_X, -0.123 - off, FT_Z), 0.13, 0.065, "-Y", UV["air"])], mats, sheet, parent=r)
    decal("f2_dec_diesel", [((FT_X - 0.03, -0.126 - off, FT_Z + 0.04), 0.14, 0.07, "-Y", UV["air"])], mats, sheet, parent=r)

    anchor("fix_spot", (1.15, -0.8, 0), r)
    anchor("issue_anchor", (0, 0, 2.15), r)
    anchor("smoke", (STK[0], STK[1], 2.6), r)                                                            # the exhaust outlet
    anchor("crank_spot", (CX, YFLY - 0.105, CZ), r)                                                       # the starting dog
    anchor("feed_spot", (PX1 - 0.04, (PY0 + PY1) / 2, 0.47), r)                                           # cable to the board
    anchor("alt_spot", (CX + 0.29, 0.32, 0.62), r)                                                        # terminal box

    # ================================================================================= bake and renders
    is_new = lambda o: any(stage_of(a.name)[0] in ("s", "f") for a in _chain(o))
    is_old = lambda o: any(stage_of(a.name)[0] in ("x", "xf") for a in _chain(o))
    meta = {
        "kind": "machine", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": (RED, RED_D),
               "encode": {"pos-bits": 12, "uv-bits": 10, "px-mask": 384, "q-mask": 72, "px-normal": 384, "q-normal": 76, "q-decal": 66},
               "ao_passes": [(lambda o: not is_new(o), lambda o: not is_new(o)), (lambda o: not is_old(o), lambda o: is_new(o))],
               "cull": {"static": lambda o: o.name == "generator_body",
                        "moving": lambda o: any(MOVING.match(a.name) for a in _chain(o))}},
    }

    def shots(root_, rdir):
        meshes = [o for o in root_.children_recursive if o.type == "MESH"]
        out_ = []
        looks = [("s0", 0, 0, dict(wear=0.8, grime=0.65, dust=0.5)),
                 ("s1", 1, 1, dict(wear=0.75, grime=0.55, dust=0.45)),
                 ("s2", 2, 2, dict(wear=0.7, grime=0.45, dust=0.35)),
                 ("s3", 3, 3, dict(wear=0.12, grime=0.12, dust=0.1))]
        for tag, g, f, kw in looks:
            for o in meshes:
                o.hide_render = not shown(o, g, f)
            with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=RED, dust_col=DUST_COL, **kw):
                out_.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"generator_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
        return out_
    meta["renders"] = shots
    return r, meta


DUST_COL = "#4a4640"               # what settles on a diesel set: oily soot and yard dust
MOVING = re.compile(r"^(flywheel|status_lamp)$")
