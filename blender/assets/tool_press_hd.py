"""Tool press, HD (build 0.47). The same machine as tool_press.py for the game: footprint 2.2 x 1.1 m, the same moving
nodes (tcoil, ram, flywheel, tool_out, beacon, status_lamp) and anchors, plus tstrip (the strip off the coil, which
the game turns and stretches to follow the coil down) and die_spot (where the stamping sparks fly). Modelled on how a
small works strip-press line is built, in stages that follow its speed upgrades.

Left to right (Blender X; -Y is the front, towards the camera):
  stock reel: a slit coil on a cantilever mandrel  ->  the strip runs down off the coil's right side to the
  straightener (an entry roll, three rolls under the strip, two over it, screwed down by hand wheels)  ->  the feed
  ->  the press: a gap-frame (C-frame) power press, welded plate. The crankshaft runs front to back through the head;
  the flywheel is on its back end and the motor sits on the head. The slide runs in gibs on the column and carries
  the upper half of a two-post die set. The die notches the strip and cuts each spanner off at the last station; the
  notched-out slugs fall through the bed into a tote at the front.  ->  the run-out, where the spanners collect.
  Behind on the right: the control cabinet, the lamp post and the beacon. In front on the left: the control pedestal.

Upgrade stages (S.up.press = N). A node named sN_... shows from stage N on, xN_... only below it (every child goes
with its parent); t2_ / xt2_ follow the tier 2 refit:
  0 as found      a second-hand 1950s press: an open motor with a flat leather belt to the flywheel; a positive-key
                  clutch tripped by a foot treadle and a band brake on the crank; a hitch feed pushed by a cam bar
                  on the slide; a hinged mesh gate over the die; a plain run-out table; the reel braked by a weighted
                  strap; a one-shot hand oiler, an oil can
  1 V-belt drive  a TEFC motor on a hinged base, three V-belts and a belt guard
  2 air clutch    an air friction clutch and brake: the brake drum and rotary cam switch on the crank's front end,
                  the air service unit and valve; a two-hand control station instead of the treadle
  3 servo feed    a servo roll feed with its motor and pilot release, cabled to the cabinet
  4 guarding      light curtains across the throat instead of the gate; a belt conveyor run-out
  5 powered reel  a geared motor and chain guard on the reel; automatic lubrication to the gibs and crank
  6 monitoring    a stroke counter and die-protection box on the head; a three-colour stack light
  tier 2          the refit's plate; the livery (vertex alpha) takes the new paint in the game's shader
"""
import math
import os
import re
import tempfile

import bpy
import numpy as np

from assets.pipe_machine_hd import _chain, handwheel, shown, stage_of
from ivlib import decals as DEC
from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart, decal
from ivlib.scene import anchor, root

OR, ORD = "#b8632a", "#8f4c22"     # the press's paint, faded, and its darker shade
SD, GM, ST, CH = "steel_dark", "gunmetal", "steel", "chrome"
BLUE = "#2f5d8a"                   # new motors, as on the pipe mill
YEL = "#e3a52a"
RED = "#b3261e"
OLDM = "#4b524a"                   # the old motor's green-grey
LEATHER = "#6b4428"
STRIP = "#9ba2a9"
DIE = "#5b6066"                    # tool steel, oily

PX = 0.15                          # press centre along the line
ZS, TS, SW = 0.6, 0.006, 0.14      # strip: underside height, thickness, width
ZBOL = 0.51                        # bolster top
FX0, FX1 = PX - 0.3, PX + 0.3      # frame, outside the cheek plates
CT = 0.04                          # cheek plate
YF, YB = -0.4, 0.4                 # frame front (bed) and back
YC = 0.16                          # throat back: the column's front face
YH = -0.3                          # head front
ZH0, ZH1 = 1.3, 1.7                # head underside and top
ZK = 1.5                           # crankshaft
FLY = (PX, 0.475, ZK)              # flywheel centre
FR, FW = 0.35, 0.075               # flywheel radius and width
MOT = (0.42, 1.85)                 # the motor's shaft (x, z), along Y; its pulley in the flywheel's plane
RAM_Z = 1.033                      # slide centre at the top of the stroke (the game strokes it 0.16 down)
COIL = (-0.85, 0.0, 0.9)
COIL_R, COIL_W, COIL_IN = 0.32, 0.15, 0.12
G = (-0.585, ZS + TS / 2)          # where the strip leaves the straightener's entry roll (x, z)
OUT = (0.46, 0.0, ZS + 0.008)      # the cut spanner, at the start of its run
TABLE_X1 = 1.13


# ------------------------------------------------------------------------------------------------------ helpers
def tangent(r):
    """the point where the strip leaves a coil of radius r on its way down to G, and the strip's length"""
    cx, cz = COIL[0], COIL[2]
    dx, dz = cx - G[0], cz - G[1]
    L = math.hypot(dx, dz)
    a = math.atan2(dz, dx) - math.asin(r / L)          # the tangent on the coil's right side
    t = math.sqrt(L * L - r * r)
    return (G[0] + t * math.cos(a), G[1] + t * math.sin(a)), t


def spanner(p, x, y, z, L=0.3, col=CH, turn=0.0):
    """a flat open-ended spanner along X (turned about Z by turn degrees): the shaft, two heads offset 15 degrees,
    a different size of opening in each"""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    at = lambda u, v=0.0: (x + u * c - v * s, y + u * s + v * c, z)
    p.box(at(0), (L - 0.07, 0.034, 0.011), col, METAL, rot=(0, 0, turn))
    for k, (rh, wo) in enumerate(((0.036, 0.024), (0.03, 0.02))):
        sg = 1 if k == 0 else -1
        u = sg * (L / 2 - 0.022)
        p.cyl(at(u), rh, 0.013, col, METAL, segs=10)
        p.box(at(u + sg * 0.022), (0.036, wo, 0.0136), "#2b2d30", METAL, rot=(0, 0, turn + sg * 15))


def motor_y(p, c, r, L, col, new):
    """a foot-mounted motor, shaft along +Y (the pulley end at the back): a TEFC with fins and a fan cowl at the
    front, or the old drip-proof one with its vents"""
    x, y, z = c
    if new:
        p.cyl((x, y, z), r, L, col, PAINT, axis="Y", segs=18)
        p.fins((x, y, z), r - 0.004, L * 0.86, 10, 0.018, col, PAINT, axis="Y")
        p.cyl((x, y - L / 2 - 0.045, z), r * 0.95, 0.09, col, PAINT, axis="Y", segs=18)              # fan cowl
        p.cyl((x, y - L / 2 - 0.091, z), r * 0.8, 0.004, "black", axis="Y", segs=18, smooth=False)
        p.box((x, y + 0.02, z + r + 0.03), (0.1, 0.11, 0.06), col, PAINT)                             # terminal box
        p.cyl((x, y - 0.06, z + r + 0.02), 0.016, 0.03, GM, METAL, segs=8)                             # eye bolt
    else:
        p.cyl((x, y, z), r, L, col, PAINT, axis="Y", segs=16)
        for k in (-1, 1):
            p.cyl((x, y + k * L / 3.5, z), r + 0.007, 0.02, SD, METAL, axis="Y", segs=16, smooth=False)
        for k in range(5):
            a = k / 5 * math.tau + 0.6
            p.box((x + math.cos(a) * (r + 0.001), y - L / 2 + 0.045, z + math.sin(a) * (r + 0.001)), (0.026, 0.045, 0.026), "black",
                  rot=(0, -math.degrees(a), 0))
        p.cyl((x, y - L / 2 - 0.018, z), r * 0.85, 0.036, col, PAINT, axis="Y", segs=16)
        p.box((x + r * 0.6, y + 0.03, z + r * 0.6), (0.06, 0.09, 0.06), "#3a3d41", METAL, rot=(0, -45, 0))   # terminal box
    for s in (-1, 1):
        p.box((x + s * r * 0.75, y, z - r - 0.005), (0.045, L * 0.7, 0.026), GM, METAL)                 # feet
    p.cyl((x, y + L / 2 + 0.05, z), 0.018, 0.1, CH, METAL, axis="Y", segs=8)                            # shaft


def hull2(circles, n=20):
    """convex outline round circles [(x, z, r)] in the XZ plane, anticlockwise"""
    from scipy.spatial import ConvexHull
    a = np.linspace(0, math.tau, n, endpoint=False)
    pts = np.concatenate([np.stack([x + np.cos(a) * r, z + np.sin(a) * r], 1) for x, z, r in circles])
    return [tuple(q) for q in pts[ConvexHull(pts).vertices]]


def flat_belt(p, c1, r1, c2, r2, y, width, col):
    """a flat belt round two pulleys in the XZ plane at y: thin plates along the outline"""
    pts = hull2([(c1[0], c1[1], r1 + 0.004), (c2[0], c2[1], r2 + 0.004)], n=22)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        L = math.dist(a, b)
        if L < 1e-4:
            continue
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        p.box(((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2), (L + 0.004, width, 0.005), col, PAINT, rot=(0, -ang, 0))


# -------------------------------------------------------------------------------------------------------- build
def build(mats):
    r = root("tool_press_hd")
    tmp = tempfile.mkdtemp(prefix="iv_dec_")
    sheet_path = os.path.join(tmp, "tool_press_hd_decals.png")
    UV = DEC.sheet(sheet_path, seed=11, text={
        "maker": ("POWER PRESS  OBI 25", "No. 3361      1952"),
        "danger": ("KEEP HANDS", "OUT OF THE DIE"),
        "rating": ("3 PHASE  415 V  50 Hz", "5.5 kW   1440 rpm", "TEFC  IP55  CLASS F", "No. 74-3307"),
        "rating_old": ("3 PH  400 V  50 c/s", "7.5 HP   1450 r.p.m.", "S.P.D.P.", "No. 52-1184"),
        "number": "M3",
        "air": ("#1f5aa6", "#ffffff", "AIR 80 PSI"),
        "gauge": ("PSI", 160, 0.75, 0.5),
        "ammeter": ("AMPS", 30, 0.8, 0.35),
        "hv": None,
    })
    sheet = bpy.data.images.load(sheet_path)
    b = HDPart("tool_press_body", seed=71)

    # ---- the press frame: two C-shaped cheek plates, the bed, the column and the head welded between them
    for xc in (FX0 + CT / 2, FX1 - CT / 2):
        b.box((xc, 0, 0.29), (CT, YB - YF, 0.42), OR, PAINT)                                    # lower jaw (the bed)
        b.box((xc, (YC + YB) / 2, 0.9), (CT, YB - YC, 0.8), OR, PAINT)                           # the column
        b.box((xc, (YH - 0.02 + YB) / 2, (ZH0 + ZH1) / 2), (CT, YB - YH + 0.02, ZH1 - ZH0), OR, PAINT)   # upper jaw (the head)
        b.box((xc, YF + 0.03, 0.04), (0.12, 0.1, 0.08), GM, METAL)                               # anti-vibration mounts
        b.box((xc, YB - 0.03, 0.04), (0.12, 0.1, 0.08), GM, METAL)
    ix0, ix1 = FX0 + CT, FX1 - CT
    icx, iw = (ix0 + ix1) / 2, ix1 - ix0
    b.box((icx, 0, 0.275), (iw, YB - YF - 0.04, 0.39), ORD, PAINT)                                # bed
    b.box((icx, (YC + YB) / 2 - 0.01, 0.9), (iw, YB - YC - 0.02, 0.8), ORD, PAINT)              # column
    b.box((icx, (YH + YB) / 2 - 0.01, (ZH0 + ZH1) / 2), (iw, YB - YH - 0.02, ZH1 - ZH0 - 0.02), ORD, PAINT)   # head
    b.box((PX, (YH + YB) / 2, ZH1 - 0.005), (FX1 - FX0 + 0.02, YB - YH + 0.02, 0.02), OR, PAINT)  # head top plate
    for x in (PX - 0.12, PX + 0.12):                                                               # ribs behind the column
        b.box((x, YB + 0.015, 0.9), (0.03, 0.03, 0.78), OR, PAINT)
    # bed front: the slug chute's door and a bolted inspection cover on the head
    b.box((PX, YF + 0.017, 0.27), (0.26, 0.006, 0.2), ORD, PAINT)
    b.box((PX, YH - 0.005, 1.5), (0.32, 0.01, 0.22), OR, PAINT)
    for dx in (-0.14, 0.14):
        for dz in (-0.09, 0.09):
            b.bolt((PX + dx, YH - 0.01, 1.5 + dz), axis="Y", size=0.016, sign=-1)
    # bolster with T-slots, die clamps
    b.box((icx, -0.03, ZBOL - 0.02), (iw, 0.66, 0.04), SD, METAL)
    for y in (-0.27, 0.21):
        b.box((icx, y, ZBOL + 0.0005), (iw, 0.024, 0.002), "#1d1f21", METAL)
    # the throat's gibs on the column's front face, with their adjusting screws
    for s in (-1, 1):
        b.box((PX + s * 0.165, YC - 0.035, 1.05), (0.04, 0.07, 0.5), GM, METAL)
        for z in (0.88, 1.05, 1.22):
            b.cyl((PX + s * 0.19, YC - 0.035, z), 0.009, 0.02, SD, METAL, axis="X", segs=6, smooth=False)
    # crankshaft: the rear bearing and the stub into the flywheel; the front bearing cap
    b.cyl((PX, YB + 0.015, ZK), 0.075, 0.03, GM, METAL, axis="Y", segs=16)
    b.cyl((PX, (YB + FLY[1]) / 2, ZK), 0.045, FLY[1] - YB, ST, METAL, axis="Y", segs=12)
    b.cyl((PX, YH - 0.02, ZK + 0.12), 0.05, 0.03, GM, METAL, axis="Y", segs=14)                  # front bearing cap, above the cover

    # ---- the die set: lower shoe and die block on the bolster, two guide posts at the front, the stripper
    b.box((PX, 0, 0.535), (0.46, 0.3, 0.05), DIE, METAL)
    b.box((PX, 0, 0.58), (0.34, 0.18, 0.04), "#6d737a", METAL)                                    # die block
    b.box((PX, 0, 0.621), (0.32, 0.18, 0.018), DIE, METAL)                                        # stripper, the strip runs under it
    for dx in (-0.14, 0.14):
        b.box((PX + dx, -0.075, 0.606), (0.03, 0.03, 0.012), SD, METAL)                            # its spacers
    for s in (-1, 1):
        b.cyl((PX + s * 0.19, -0.1, 0.72), 0.018, 0.32, CH, METAL, segs=10)                       # guide posts
        b.cyl((PX + s * 0.19, -0.1, 0.565), 0.03, 0.012, SD, METAL, segs=12, smooth=False)
    for s in (-1, 1):                                                                               # strap clamps on the shoe
        cx = PX + s * 0.26
        b.box((cx, -0.08, ZBOL + 0.04), (0.09, 0.04, 0.02), GM, METAL)
        b.box((cx + s * 0.035, -0.08, ZBOL + 0.015), (0.02, 0.04, 0.03), GM, METAL)
        b.cyl((cx - s * 0.005, -0.08, ZBOL + 0.06), 0.012, 0.03, GM, METAL, segs=6, smooth=False)
    b.box((PX - 0.2, 0, 0.58), (0.06, 0.18, 0.04), DIE, METAL)                                    # stock guide in
    for s in (-1, 1):
        b.box((PX - 0.2, s * 0.08, 0.607), (0.06, 0.02, 0.014), DIE, METAL)
    # the strip: from the entry roll through the straightener and the feed to the die's last station
    sx0, sx1 = G[0], PX + 0.15
    b.box(((sx0 + sx1) / 2, 0, ZS + TS / 2), (sx1 - sx0, SW, TS), STRIP, METAL)
    b.box((PX + 0.235, 0, ZS - 0.003), (0.17, 0.16, 0.006), SD, METAL)                             # exit plate to the run-out

    # ---- stock reel: a column on a base, the bearing, the cantilever mandrel the coil turns on
    rx = COIL[0]
    b.box((rx, 0.12, 0.02), (0.42, 0.5, 0.04), GM, METAL)
    b.box((rx, 0.23, 0.5), (0.16, 0.12, 0.9), OR, PAINT)
    b.box((rx, 0.23, 0.08), (0.26, 0.2, 0.08), ORD, PAINT)
    b.cyl((rx, 0.16, COIL[2]), 0.07, 0.04, GM, METAL, axis="Y", segs=14)
    b.cyl((rx, 0.04, COIL[2]), 0.05, 0.28, CH, METAL, axis="Y", segs=12)                           # mandrel, front end at -0.1

    # ---- straightener: an entry roll, three rolls under the strip and two over it, screwed down by hand wheels
    stx0, stx1 = -0.57, -0.34
    scx = (stx0 + stx1) / 2
    b.box((scx, 0, 0.25), (0.17, 0.18, 0.5), OR, PAINT)                                           # stand
    b.box((scx, 0, 0.02), (0.26, 0.26, 0.04), GM, METAL)
    for s in (-1, 1):
        b.box((scx, s * 0.11, 0.57 if s < 0 else 0.6), (stx1 - stx0, 0.02, 0.14 if s < 0 else 0.2), OR, PAINT)   # side plates (the front one low)
    b.box((scx, 0.0, 0.71), (stx1 - stx0, 0.24, 0.03), OR, PAINT)                                 # top bar
    for x in (-0.53, -0.45, -0.37):
        b.cyl((x, 0, ZS - 0.02), 0.02, 0.2, CH, METAL, axis="Y", segs=10)
    for x in (-0.49, -0.41):
        b.cyl((x, 0, ZS + TS + 0.02), 0.02, 0.2, CH, METAL, axis="Y", segs=10)
        b.cyl((x, 0, 0.67), 0.012, 0.08, ST, METAL, segs=8)                                         # screw-down
        handwheel(b, (x, 0, 0.745), 0.035)
    b.cyl((G[0], 0, ZS - 0.025), 0.025, 0.2, CH, METAL, axis="Y", segs=12)                        # entry roll
    for s in (-1, 1):
        b.box((G[0] + 0.01, s * 0.11, ZS - 0.04), (0.05, 0.02, 0.05), OR, PAINT)
    b.box((-0.25, 0, 0.515), (0.2, 0.18, 0.03), GM, METAL)                                        # feed bracket off the cheek

    # ---- run-out: the spanners collect at its end against a stop
    for x in (0.52, TABLE_X1 - 0.03):
        for s in (-1, 1):
            b.box((x, s * 0.1, 0.29), (0.035, 0.035, 0.58), GM, METAL)                              # legs
    b.box((TABLE_X1 - 0.008, 0, ZS + 0.03), (0.016, 0.26, 0.06), GM, METAL)                        # end stop
    for k, (x, y, z, t) in enumerate(((1.0, -0.04, ZS + 0.006, 4), (0.98, 0.05, ZS + 0.019, -9), (1.02, 0.0, ZS + 0.032, 12))):
        spanner(b, x, y, z, turn=t)

    # ---- control cabinet behind the run-out, its lamp post and the beacon mast
    cx0, cx1, cy0, cy1 = 0.77, 1.13, 0.3, 0.53
    ccx, ccy = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    b.box((ccx, ccy, 0.66), (cx1 - cx0, cy1 - cy0, 1.24), ORD, PAINT)
    b.box((ccx, ccy, 0.02), (cx1 - cx0 + 0.02, cy1 - cy0 + 0.02, 0.04), GM, METAL)
    b.box((ccx, ccy, 1.29), (cx1 - cx0 + 0.03, cy1 - cy0 + 0.03, 0.02), OR, PAINT)                 # drip cap
    b.box((ccx, cy0 - 0.003, 0.7), (0.004, 0.006, 1.08), "black")                                   # door split
    for x in (ccx - 0.03, ccx + 0.03):
        b.box((x, cy0 - 0.012, 0.78), (0.02, 0.02, 0.1), CH, METAL)
    for k in range(4):
        b.box((ccx, cy0 - 0.004, 0.14 + k * 0.03), (0.24, 0.004, 0.009), "black")                  # louvres
    b.cyl((cx1 + 0.03, ccy, 0.9), 0.04, 0.05, GM, METAL, axis="X", segs=12)                         # isolator
    b.box((cx1 + 0.065, ccy, 0.9), (0.02, 0.12, 0.025), RED, PAINT)
    b.cyl((0.87, 0.42, 1.35), 0.016, 0.1, SD, METAL, segs=8)                                        # lamp post
    b.cyl((1.03, 0.42, 1.4), 0.018, 0.2, SD, METAL, segs=8)                                         # beacon mast
    b.cyl((1.03, 0.42, 1.505), 0.05, 0.015, GM, METAL, segs=14, smooth=False)
    # conduit: the cabinet along the back to the column and up to the head, where the motor is
    b.tube([(0.8, 0.53, 0.08), (0.8, 0.5, 0.03), (0.75, 0.47, 0.02), (FX1 - 0.04, 0.47, 0.02), (FX1 - 0.04, YB + 0.03, 0.06),
            (FX1 - 0.04, YB + 0.03, ZH1 - 0.05), (FX1 - 0.04, YB - 0.02, ZH1 + 0.01)], 0.013, GM, METAL, segs=6)

    # ---- control pedestal in front on the left; its cable to the bed
    px, py = -0.5, -0.6
    b.box((px, py, 0.008), (0.16, 0.16, 0.016), GM, METAL)
    b.cyl((px, py, 0.5), 0.028, 0.98, SD, METAL, segs=10)
    b.tube([(px, py + 0.03, 0.9), (px, py + 0.03, 0.04), (px + 0.02, py + 0.06, 0.016), (FX0 - 0.02, YF - 0.02, 0.016),
            (FX0 + 0.01, YF + 0.03, 0.1)], 0.011, "black", METAL)

    # ---- the slug tote at the bed's front, under the chute
    tx, ty = PX + 0.02, -0.48
    b.box((tx, ty, 0.07), (0.26, 0.14, 0.14), "#5f666c", METAL)
    b.box((tx, ty, 0.139), (0.24, 0.12, 0.002), "#3f4448", METAL)
    b.heap((tx, ty, 0.14), 0.1, 0.05, 0.03, "#8e9399", res=8, seed=5)
    b.box((tx, YF - 0.035, 0.2), (0.16, 0.06, 0.006), SD, METAL, rot=(-35, 0, 0))                   # chute
    b.to_object(mats, parent=r)

    # ===================================================================================== stage parts (static)
    def part(name, fn, seed):
        p = HDPart(name, seed=seed)
        fn(p)
        return p.to_object(mats, parent=r)

    pul = (MOT[0], FLY[1], MOT[1])
    # 0: the old open motor, a flat leather belt / 1: a TEFC on a hinged base, three V-belts, a belt guard
    def motor_base(p, col):
        p.box((MOT[0], 0.12, ZH1 + 0.012), (0.22, 0.36, 0.024), GM, METAL)
        for y in (0.0, 0.25):
            p.box((MOT[0], y, ZH1 + 0.045), (0.2, 0.03, 0.05), col, PAINT)
        p.cyl((MOT[0], 0.13, MOT[1] - 0.12), 0.012, 0.4, ST, METAL, axis="Y", segs=6)              # hinge pin

    def old_drive(p):
        motor_base(p, GM)
        motor_y(p, (MOT[0], 0.13, MOT[1]), 0.08, 0.24, OLDM, False)
        p.cyl(pul, 0.055, 0.06, "#6d6a63", METAL, axis="Y", segs=14)                                # flat pulley
        flat_belt(p, (MOT[0], MOT[1]), 0.055, (FLY[0], FLY[2]), FR, FLY[1], 0.05, LEATHER)
    part("x1_drive", old_drive, 81)

    def new_drive(p):
        motor_base(p, BLUE)
        motor_y(p, (MOT[0], 0.13, MOT[1]), 0.085, 0.24, BLUE, True)
        p.cyl(pul, 0.06, 0.07, GM, METAL, axis="Y", segs=14)                                         # three-groove pulley
        for k in (-1, 0, 1):
            p.belt((MOT[0], MOT[1]), 0.058, (FLY[0], FLY[2]), FR + 0.002, plane="XZ", at=FLY[1] + k * 0.02, thick=0.006, n=28)
        # the guard: round the pulley and the belts' upper run, open over the flywheel's spokes
        fx, fz = FLY[0], FLY[2]
        d = np.array([MOT[0] - fx, MOT[1] - fz]); d /= np.linalg.norm(d)
        q = (fx + d[0] * (FR - 0.02), fz + d[1] * (FR - 0.02))
        outline = hull2([(MOT[0], MOT[1], 0.09), (q[0], q[1], 0.08)])
        p.prism(outline, 0.012, YEL, PAINT, plane="XZ", center=(0, FLY[1] + 0.05, 0))
        p.prism(outline, 0.012, YEL, PAINT, plane="XZ", center=(0, FLY[1] - 0.05, 0))
        for i in range(len(outline)):                                                               # the rim between the two sides
            a, c = outline[i], outline[(i + 1) % len(outline)]
            if a[1] < q[1] - 0.04 and c[1] < q[1] - 0.04:
                continue
            ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
            p.box(((a[0] + c[0]) / 2, FLY[1], (a[1] + c[1]) / 2), (math.dist(a, c) + 0.004, 0.11, 0.008), YEL, PAINT, rot=(0, -ang, 0))
    part("s1_drive", new_drive, 82)

    # 0/1: a band brake on the crank's front end, the trip rod down to a foot treadle, the old button box
    # 2: the air clutch-brake's drum, a rotary cam switch, the air service unit and valve, a two-hand station
    def old_clutch(p):
        c = (PX, YH - 0.07, ZK - 0.1)
        p.ring(c, 0.085, 0.05, 0.05, GM, METAL, axis="Y", segs=16)
        p.cyl(c, 0.05, 0.05, SD, METAL, axis="Y", segs=12)
        p.tube([(PX - 0.09, YH - 0.07, ZK - 0.1), (PX - 0.1, YH - 0.07, ZK + 0.0), (PX - 0.02, YH - 0.07, ZK - 0.012)], 0.005, "#3d3428", METAL, segs=5)   # band
        p.box((PX - 0.16, YH - 0.07, ZK - 0.06), (0.14, 0.02, 0.02), SD, METAL, rot=(0, 30, 0))        # its lever
        p.cyl((PX - 0.22, YH - 0.07, ZK - 0.2), 0.012, 0.12, "#6e6a5e", METAL, segs=8)                 # spring
        tx = FX1 + 0.03
        p.box((tx, YF + 0.02, 0.9), (0.02, 0.02, 1.0), SD, METAL)                                        # trip rod
        p.box((tx - 0.03, YH + 0.0, 1.41), (0.08, 0.03, 0.03), SD, METAL)
        p.box((PX + 0.05, YF - 0.12, 0.05), (0.5, 0.06, 0.025), SD, METAL)                               # the treadle
        p.box((PX + 0.05, YF - 0.12, 0.066), (0.48, 0.05, 0.008), "#2b2d30", METAL)
        p.box((tx, YF - 0.06, 0.05), (0.03, 0.14, 0.03), SD, METAL)
        p.box((-0.5, -0.6, 1.07), (0.14, 0.1, 0.18), "#9a9585", PAINT)                                 # button box
        for z, col in ((1.11, "#2e7d32"), (1.04, RED)):
            p.cyl((-0.5, -0.655, z), 0.018, 0.016, col, PAINT, axis="Y", segs=10)
    part("x2_clutch", old_clutch, 83)

    def air_clutch(p):
        c = (PX, YH - 0.06, ZK - 0.1)
        p.ring(c, 0.1, 0.05, 0.07, "#6d737a", METAL, axis="Y", segs=18)
        p.cyl(c, 0.05, 0.07, SD, METAL, axis="Y", segs=12)
        p.cyl((PX, YH - 0.11, ZK - 0.1), 0.03, 0.04, CH, METAL, axis="Y", segs=10)                      # rotary air union
        p.hose((PX, YH - 0.13, ZK - 0.1), (FX0 + 0.0, YH - 0.06, ZK + 0.05), 0.04, 0.007, "black", n=7, segs=6)
        p.box((PX + 0.17, YH - 0.05, ZK - 0.12), (0.1, 0.06, 0.12), "#d0cbb8", PAINT)                   # rotary cam switch
        p.cyl((PX + 0.11, YH - 0.05, ZK - 0.1), 0.012, 0.03, GM, METAL, axis="X", segs=8)
        # the air service unit: filter, regulator and gauge, lubricator; the dual valve; the feed pipe
        ax, ay = FX0 - 0.03, -0.12
        p.box((ax, ay, ZK + 0.02), (0.02, 0.26, 0.05), GM, METAL)
        for k, (y, col) in enumerate(((ay - 0.08, "#c9d4da"), (ay, GM), (ay + 0.08, "#d8c89a"))):
            p.box((ax - 0.04, y, ZK + 0.02), (0.05, 0.05, 0.05), GM, METAL)
            if k != 1:
                p.cyl((ax - 0.04, y, ZK - 0.05), 0.02, 0.08, col, METAL, segs=10)                       # the bowls
        p.cyl((ax - 0.072, ay, ZK + 0.02), 0.022, 0.012, "#e8eef0", PAINT, axis="X", segs=12)         # gauge
        p.box((ax - 0.03, ay + 0.2, ZK + 0.02), (0.06, 0.1, 0.08), "#3b5d8a", PAINT)                    # dual valve
        p.tube([(ax - 0.04, ay - 0.105, ZK + 0.02), (ax - 0.04, ay - 0.16, ZK + 0.02), (ax - 0.04, ay - 0.16, 0.05),
                (ax - 0.2, ay - 0.16, 0.02), (-0.75, -0.3, 0.02)], 0.008, "#1f5aa6", METAL, segs=6)
        # the two-hand station on the pedestal: two palm buttons, an emergency stop between them
        p.box((-0.5, -0.6, 1.02), (0.42, 0.12, 0.08), YEL, PAINT)
        for x in (-0.66, -0.34):
            p.cyl((x, -0.6, 1.075), 0.012, 0.03, GM, METAL, segs=8)
            p.dome((x, -0.6, 1.09), 0.04, RED, PAINT, segs=(12, 3), scale=(1, 1, 0.55))
            p.ring((x, -0.6, 1.075), 0.06, 0.048, 0.04, YEL, PAINT, axis="Z", segs=14)                # shrouds
        p.cyl((-0.5, -0.6, 1.075), 0.03, 0.03, RED, PAINT, segs=12)
        p.cyl((-0.5, -0.6, 1.062), 0.04, 0.008, YEL, PAINT, segs=12, smooth=False)
    part("s2_clutch", air_clutch, 84)

    # 0..2: a hitch feed (the slide's cam bar pushes it; see the ram) / 3: a servo roll feed
    def hitch(p):
        for s in (-1, 1):
            p.cyl((-0.25, s * 0.085, 0.565), 0.009, 0.2, CH, METAL, axis="X", segs=8)
        p.box((-0.27, 0, 0.635), (0.06, 0.2, 0.05), GM, METAL)                                        # gripper block
        p.box((-0.27, 0, 0.67), (0.03, 0.06, 0.03), SD, METAL)
        p.cyl((-0.27, -0.11, 0.64), 0.014, 0.02, ST, METAL, axis="Y", segs=10)                        # cam roller
        p.box((-0.17, 0, 0.617), (0.03, 0.2, 0.022), GM, METAL)                                       # stock lock
        p.cyl((-0.33, 0, 0.58), 0.016, 0.06, "#6e6a5e", METAL, axis="X", segs=8)                      # return spring
    part("x3_feed", hitch, 85)

    def servo(p):
        fx = -0.25
        p.box((fx, 0, 0.605), (0.15, 0.2, 0.15), "#d6d1c2", PAINT)
        p.box((fx, 0, 0.685), (0.16, 0.21, 0.012), "#bdb7a6", PAINT)
        for s in (-1, 1):
            p.cyl((fx - 0.08, 0, ZS + TS / 2 + s * 0.024), 0.022, 0.16, CH, METAL, axis="Y", segs=10)  # the feed rolls
        p.cyl((fx, 0.15, 0.6), 0.045, 0.1, "#2b2d30", PAINT, axis="Y", segs=14)                         # servo motor
        p.cyl((fx, 0.205, 0.6), 0.04, 0.012, "#1d1f21", PAINT, axis="Y", segs=14, smooth=False)
        p.cyl((fx + 0.02, 0, 0.72), 0.022, 0.06, CH, METAL, segs=10)                                   # pilot release cylinder
        p.hose((fx, 0.21, 0.6), (0.79, 0.3, 0.3), 0.3, 0.008, "#e06a1a", n=10, segs=6)                  # servo cable
    part("s3_feed", servo, 86)

    # 0..3: a hinged mesh gate over the die; a plain run-out table / 4: light curtains; a belt conveyor
    def gate(p):
        p.mesh_panel((PX, YF + 0.01, 0.79), 0.56, 0.42, YEL, PAINT, axis="Y", pitch=0.07, bar=0.006, frame=0.022)
        for z in (0.64, 0.92):
            p.cyl((FX0 + 0.01, YF + 0.01, z), 0.012, 0.05, GM, METAL, segs=8)                        # hinges
        p.box((FX1 - 0.02, YF + 0.0, 0.79), (0.02, 0.03, 0.05), RED, PAINT)                          # its latch

    def table(p):
        x0 = PX + 0.32
        p.box(((x0 + TABLE_X1) / 2, 0, ZS - 0.006), (TABLE_X1 - x0, 0.24, 0.012), "#868c92", METAL)
        for s in (-1, 1):
            p.box(((x0 + TABLE_X1) / 2, s * 0.125, ZS + 0.01), (TABLE_X1 - x0, 0.01, 0.04), GM, METAL)
    part("x4_gate", gate, 87)
    part("x4_table", table, 88)

    def curtain(p):
        for s, x in ((1, FX0 - 0.02), (-1, FX1 + 0.02)):
            p.box((x, YF - 0.03, 0.8), (0.035, 0.035, 0.56), YEL, PAINT)
            p.box((x + s * 0.0185, YF - 0.03, 0.8), (0.002, 0.022, 0.5), "#1a1a1a", PAINT)              # the lens strip
            for z in (0.515, 1.085):
                p.box((x, YF - 0.03, z), (0.04, 0.04, 0.012), "#1d1f21", PAINT)
            p.box((x - s * 0.0, YF + 0.0, 0.62), (0.03, 0.04, 0.02), GM, METAL)                          # brackets
            p.box((x, YF + 0.0, 0.98), (0.03, 0.04, 0.02), GM, METAL)
            p.tube([(x, YF - 0.03, 0.51), (x, YF - 0.03, 0.03), (x, YF + 0.03, 0.015)], 0.006, "#1d1d1d", METAL, segs=5)

    def conveyor(p):
        x0 = PX + 0.32
        for s in (-1, 1):
            p.box(((x0 + TABLE_X1) / 2, s * 0.125, ZS - 0.03), (TABLE_X1 - x0, 0.012, 0.07), "#8a9096", METAL)   # side frames
        p.box(((x0 + TABLE_X1) / 2, 0, ZS - 0.004), (TABLE_X1 - x0 - 0.06, 0.22, 0.008), "#232323", PAINT)          # the belt
        p.box(((x0 + TABLE_X1) / 2, 0, ZS - 0.045), (TABLE_X1 - x0 - 0.06, 0.22, 0.008), "#232323", PAINT)
        for x in (x0 + 0.03, TABLE_X1 - 0.03):
            p.cyl((x, 0, ZS - 0.025), 0.024, 0.22, "#232323", PAINT, axis="Y", segs=12)                            # drums
        p.box((TABLE_X1 - 0.06, -0.19, ZS - 0.03), (0.1, 0.11, 0.09), BLUE, PAINT)                                # geared motor
        p.cyl((TABLE_X1 - 0.06, -0.29, ZS - 0.03), 0.04, 0.1, BLUE, PAINT, axis="Y", segs=14)
    part("s4_curtain", curtain, 89)
    part("s4_conveyor", conveyor, 90)

    # 0..4: the reel's weighted strap brake; a one-shot hand oiler; an oil can / 5: a geared motor and chain guard
    # on the reel; an automatic lubrication pump with lines to the gibs and the crank
    def strap(p):
        p.ring((rx, 0.12, COIL[2]), 0.1, 0.055, 0.04, GM, METAL, axis="Y", segs=16)
        p.tube([(rx + 0.1, 0.12, COIL[2] - 0.02), (rx + 0.05, 0.12, COIL[2] + 0.095), (rx - 0.07, 0.12, COIL[2] + 0.075),
                (rx - 0.105, 0.12, COIL[2] - 0.03), (rx - 0.2, 0.12, COIL[2] - 0.12)], 0.005, "#3d3428", METAL, segs=5)
        p.box((rx - 0.2, 0.12, COIL[2] - 0.2), (0.07, 0.05, 0.08), SD, METAL)                         # the weight
        p.box((FX0 - 0.03, 0.08, ZK + 0.1), (0.05, 0.08, 0.1), "#7d6a45", PAINT)                      # one-shot oiler
        p.cyl((FX0 - 0.03, 0.08, ZK + 0.18), 0.008, 0.06, CH, METAL, segs=6)
        p.cyl((FX0 - 0.03, 0.08, ZK + 0.215), 0.02, 0.012, "black", segs=8)
        p.tube([(FX0 - 0.03, 0.08, ZK + 0.05), (FX0 - 0.03, 0.08, ZH0 - 0.02), (FX0 + 0.04, YC - 0.03, ZH0 - 0.03)], 0.004, "#b8913a", METAL, segs=5)
        p.cyl((PX - 0.19, -0.27, ZBOL + 0.045), 0.04, 0.09, "#9e2a22", PAINT, segs=12)                 # oil can on the bolster
        p.cyl((PX - 0.19, -0.27, ZBOL + 0.1), 0.018, 0.03, "#9e2a22", PAINT, segs=8, radius2=0.007)
    part("x5_strap", strap, 91)

    def powered(p):
        p.box((rx, 0.36, 0.16), (0.16, 0.12, 0.2), BLUE, PAINT)                                       # gearbox
        p.cyl((rx + 0.15, 0.36, 0.16), 0.055, 0.16, BLUE, PAINT, axis="X", segs=14)                    # its motor
        p.box((rx, 0.31, 0.56), (0.12, 0.04, 0.78), YEL, PAINT)                                       # chain guard
        p.cyl((rx, 0.31, COIL[2]), 0.075, 0.04, YEL, PAINT, axis="Y", segs=14)
        p.hose((rx + 0.15, 0.4, 0.2), (0.79, 0.45, 0.05), 0.04, 0.008, "black", n=8, segs=6)
        # auto-lube: a pump and reservoir on the column, copper lines to the gibs and the crank bearings
        lx, ly = FX0 - 0.04, 0.27
        p.box((lx, ly, 0.95), (0.06, 0.1, 0.12), "#2b4f7a", PAINT)
        p.cyl((lx, ly, 1.07), 0.04, 0.12, "#d8d4c6", PAINT, segs=12)
        p.cyl((lx, ly, 1.135), 0.042, 0.01, "#2b4f7a", PAINT, segs=12, smooth=False)
        for z in (0.9, 1.15, ZK):
            p.tube([(lx + 0.03, ly - 0.03, 0.93), (lx + 0.04, YC + 0.01, 0.93), (FX0 + CT + 0.01, YC - 0.005, z),
                    (PX - 0.18, YC - 0.005, z)], 0.0035, "#b87333", METAL, segs=4)
    part("s5_reel", powered, 92)

    # 6: a stroke counter and die-protection box on the head; the stack light on the lamp post
    def monitor(p):
        p.box((PX - 0.2, YH - 0.04, 1.42), (0.14, 0.06, 0.1), "#d6d1c2", PAINT)
        p.box((PX - 0.2, YH - 0.071, 1.435), (0.1, 0.002, 0.035), "#10261a", PAINT)
        p.hose((PX - 0.2, YH - 0.04, 1.37), (PX - 0.1, -0.12, 0.64), 0.06, 0.004, "#e8b21f", n=8, segs=5)   # die sensor lead
    part("s6_monitor", monitor, 93)

    stack = HDPart("s6_stack", seed=94)
    stack.cyl((0.87, 0.42, 1.33), 0.02, 0.08, SD, METAL, segs=8)
    stack.cyl((0.87, 0.42, 1.385), 0.04, 0.03, GM, METAL, segs=14)
    stack.cyl((0.87, 0.42, 1.615), 0.04, 0.02, GM, METAL, segs=14)
    so = stack.to_object(mats, parent=r)
    for k, (nm, z) in enumerate((("s6_lamp_g", 1.43), ("s6_lamp_a", 1.497), ("s6_lamp_r", 1.564))):
        lp = HDPart(nm, seed=95 + k)
        lp.cyl((0, 0, 0), 0.036, 0.06, "lamp", LAMP, segs=12)
        lp.cyl((0, 0, 0.031), 0.039, 0.006, GM, METAL, segs=12, smooth=False)
        o = lp.to_object(mats, parent=so)
        o.location = (0.87, 0.42, z)

    # ===================================================================================== moving parts
    coil = HDPart("tcoil", seed=72)
    coil.cyl((0, 0, 0), COIL_R, COIL_W, STRIP, METAL, axis="Y", segs=24)
    for k, rr in enumerate((0.27, 0.215, 0.165)):                                                     # the wraps, end on
        coil.cyl((0, 0, 0), rr, COIL_W + 0.002 + 0.001 * k, "#7d858c" if k % 2 == 0 else "#8d949b", METAL, axis="Y", segs=20, smooth=False)
    coil.cyl((0, 0, 0), COIL_IN, COIL_W + 0.008, "#2b2d30", METAL, axis="Y", segs=16, smooth=False)    # bore
    coil.cyl((0, -0.09, 0), 0.06, 0.02, GM, METAL, axis="Y", segs=12)                                  # keeper hub
    for k in range(4):                                                                                  # keeper arms
        a = k / 4 * math.tau + 0.4
        coil.box((math.cos(a) * 0.15, -0.09, math.sin(a) * 0.15), (0.2, 0.014, 0.03), GM, METAL, rot=(0, -math.degrees(a), 0))
    coil.ring((0, 0.088, 0), 0.24, 0.06, 0.012, GM, METAL, axis="Y", segs=20)                          # back plate
    coil.to_object(mats, parent=r).location = COIL

    # the strip off the coil: an empty at G (the pivot the game turns and stretches), the strip along its +X, laid
    # for a full coil. The strip is the empty's child because the exporter moves a mesh node's origin to suit its
    # quantisation grid; an empty's origin stays put.
    (tx_, tz_), L0 = tangent(COIL_R)
    piv = anchor("tstrip", (G[0], 0, G[1]), r)
    piv.rotation_euler = (0, -math.atan2(tz_ - G[1], tx_ - G[0]), 0)
    st = HDPart("tstrip_strip", seed=73)
    st.box((L0 / 2, 0, 0), (L0, SW, TS), STRIP, METAL)
    st.to_object(mats, parent=piv)

    # the slide, the upper die (shoe, punch plate, punches, bushings), the connection screw; the hitch feed's cam bar
    ram = HDPart("ram", seed=74)
    ram.box((0, 0, 0), (0.3, 0.26, 0.3), OR, PAINT)
    ram.box((0, -0.131, -0.05), (0.31, 0.004, 0.03), "#1d1f21", METAL)                                 # knockout slot
    ram.cyl((0, 0, 0.17), 0.07, 0.04, GM, METAL, segs=6, smooth=False)                                 # adjusting nut
    ram.cyl((0, 0, 0.3), 0.045, 0.26, CH, METAL, segs=12)                                              # connection screw
    ram.box((0, 0, -0.175), (0.46, 0.3, 0.05), DIE, METAL)                                              # upper shoe
    ram.box((0, 0, -0.2125), (0.28, 0.16, 0.025), "#6d737a", METAL)                                    # punch plate
    for dx in (-0.1, 0.0, 0.1):
        ram.box((dx, 0, -0.25), (0.05 if dx else 0.11, 0.06 if dx else 0.05, 0.05), CH, METAL)           # punches
    for s in (-1, 1):
        ram.cyl((s * 0.19, -0.1, -0.13), 0.028, 0.04, SD, METAL, segs=12)                               # bushings
    for s in (-1, 1):
        ram.box((s * 0.25, -0.08, -0.175), (0.04, 0.05, 0.03), GM, METAL)                               # clamps
    cam = HDPart("x3_cam", seed=75)
    cam.box((-0.27, -0.12, 0.0), (0.24, 0.02, 0.03), SD, METAL)
    cam.box((-0.405, -0.12, -0.17), (0.02, 0.02, 0.37), SD, METAL)
    cam.box((-0.4, -0.12, -0.33), (0.03, 0.022, 0.05), GM, METAL, rot=(0, 12, 0))                        # the wedge
    ro = ram.to_object(mats, parent=r)
    ro.location = (PX, 0, RAM_Z)
    cam.to_object(mats, parent=ro)

    fly = HDPart("flywheel", seed=76)
    fly.ring((0, 0, 0), FR, FR - 0.045, FW, GM, METAL, axis="Y", segs=28)
    fly.cyl((0, 0, 0), 0.07, FW + 0.02, SD, METAL, axis="Y", segs=14)
    for k in range(6):
        a = k / 6 * math.tau
        fly.beam((math.cos(a) * 0.06, 0, math.sin(a) * 0.06), (math.cos(a) * (FR - 0.04), 0, math.sin(a) * (FR - 0.04)), 0.034, GM)
    fly.cyl((0, -FW / 2 - 0.02, 0), 0.04, 0.02, SD, METAL, axis="Y", segs=6, smooth=False)             # hub nut
    fly.to_object(mats, parent=r).location = FLY

    out = HDPart("tool_out", seed=77)
    spanner(out, 0, 0, 0)
    out.to_object(mats, parent=r).location = OUT

    beacon = HDPart("beacon", seed=78)
    beacon.cyl((0, 0, -0.04), 0.045, 0.02, GM, METAL, segs=14)
    beacon.dome((0, 0, -0.03), 0.05, "#ff9a1f", LAMP, segs=(14, 4), scale=(1, 1, 1.5))
    beacon.to_object(mats, parent=r).location = (1.03, 0.42, 1.55)

    lamp = HDPart("status_lamp", seed=79)
    lamp.cyl((0, 0, -0.025), 0.05, 0.03, GM, METAL, segs=14)
    lamp.dome((0, 0, -0.01), 0.055, "lamp", LAMP, segs=(14, 4), scale=(1, 1, 1.3))
    lamp.to_object(mats, parent=r).location = (0.87, 0.42, 1.42)

    # ===================================================================================== decal plates
    off = 0.004
    quads = [
        ((PX - 0.06, YF + 0.02 - off, 0.33), 0.22, 0.11, "-Y", UV["danger"]),
        ((PX + 0.11, YF + 0.02 - off, 0.33), 0.09, 0.045, "-Y", UV["hands"]),
        ((PX + 0.12, YH - 0.01 - off, 1.64), 0.12, 0.045, "-Y", UV["number"]),
        ((icx, -0.36 - off, ZBOL - 0.02), iw, 0.03, "-Y", UV["stripes"]),
        ((cx1 + off, ccy, 1.02), 0.13, 0.04, "+X", UV["isolator"]),
        ((ccx + 0.1, cy0 - off, 1.0), 0.09, 0.07, "-Y", UV["ammeter"]),
    ]
    decal("dec_main", quads, mats, sheet, parent=r)
    decal("xt2_dec_maker", [((PX - 0.07, YH - 0.01 - off, 1.64), 0.16, 0.08, "-Y", UV["maker"])], mats, sheet, parent=r)
    decal("t2_dec_maker", [((PX - 0.07, YH - 0.01 - off, 1.64), 0.16, 0.05, "-Y", UV["tier2"])], mats, sheet, parent=r)
    decal("x1_dec_motor", [((MOT[0], 0.13, MOT[1] + 0.08 + 0.003), 0.1, 0.045, "+Z", UV["rating_old"])], mats, sheet, parent=r)
    decal("s1_dec_motor", [((MOT[0], 0.15, MOT[1] + 0.085 + 0.061), 0.09, 0.04, "+Z", UV["rating"])], mats, sheet, parent=r)
    decal("x2_dec_buttons", [((-0.5 + 0.04, -0.6 - 0.05 - off, 1.11), 0.05, 0.025, "-Y", UV["start"]),
                             ((-0.5 + 0.04, -0.6 - 0.05 - off, 1.04), 0.05, 0.025, "-Y", UV["stop"])], mats, sheet, parent=r)
    decal("s2_dec_air", [((-0.5, -0.6 - 0.06 - off, 1.02), 0.2, 0.04, "-Y", UV["estop"]),
                         ((FX0 - 0.03, -0.12 - 0.135 - off, ZK + 0.08), 0.1, 0.045, "-Y", UV["air"])], mats, sheet, parent=r)

    anchor("op_spot", (-0.25, -1.0, 0), r)
    anchor("out_spot", (1.65, -0.95, 0), r)
    anchor("issue_anchor", (0, 0, 2.2), r)
    anchor("die_spot", (PX, -0.06, 0.63), r)                                                          # the game's stamping sparks

    # ===================================================================================== bake and renders
    is_s = lambda o: any(stage_of(a.name)[0] in ("s", "t") for a in _chain(o))
    is_x = lambda o: any(stage_of(a.name)[0] in ("x", "xt") for a in _chain(o))
    meta = {
        "kind": "machine", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": (OR, ORD),
               "encode": {"pos-bits": 12, "uv-bits": 10, "px-mask": 384, "q-mask": 72, "px-normal": 384, "q-normal": 76, "q-decal": 66},
               "ao_passes": [(lambda o: not is_s(o), lambda o: not is_s(o)), (lambda o: not is_x(o), lambda o: is_s(o))],
               "cull": {"static": lambda o: o.name == "tool_press_body",
                        "moving": lambda o: any(MOVING.match(a.name) for a in _chain(o))}},
    }

    def shots(root_, rdir):
        meshes = [o for o in root_.children_recursive if o.type == "MESH"]
        out_ = []
        looks = [("s0", 0, 1, dict(wear=0.8, grime=0.65, dust=0.5)),
                 ("s2", 2, 1, dict(wear=0.7, grime=0.5, dust=0.4)),
                 ("s4", 4, 1, dict(wear=0.6, grime=0.35, dust=0.15)),
                 ("s6", 6, 1, dict(wear=0.5, grime=0.25, dust=0.1)),
                 ("t2", 6, 2, dict(wear=0.05, grime=0.08, dust=0.05, livery="#4f6f84"))]
        for tag, st_, tier, kw in looks:
            for o in meshes:
                o.hide_render = not shown(o, st_, tier)
            with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=OR, dust_col=DUST_COL, **kw):
                out_.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"tool_press_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
        return out_
    meta["renders"] = shots
    return r, meta


DUST_COL = "#5e5a52"               # what settles on a press: oil mist, scale and fine steel
MOVING = re.compile(r"^(tcoil|tstrip|ram|flywheel|tool_out|beacon|status_lamp|s6_lamp_.)$")
