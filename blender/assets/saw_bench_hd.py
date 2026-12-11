"""Crate machine, HD (build 0.44 pilot). Same line, footprint, moving nodes and anchors as saw_bench.py, so the
game drives it the same way; modelled from how a 1950s works crate line is built, and in stages that follow its
upgrades. Settings > Graphics > HD machines (or ?hd=1) swaps it in; until then the game uses saw_bench.

Left to right (Blender X; -Y is the front, towards the camera):
  infeed roller table, angle-iron frame  ->  saw: cabinet on a plinth, cast table, a hood with a guarded window
  onto the blade, the motor on top driving a jackshaft pulley by V-belts  ->  nailing station: jig table, a
  channel gantry with a tie-rod air cylinder and the nail gun on its rod  ->  outfeed rollers.
  Behind: the compressor (tank, pump, flywheel), the dust cyclone, an offcut bin. In front: the push-button
  station on its post and the operator's rubber mat.

Upgrade stages (S.up.saw = N). A node named sN_... shows from stage N on, xN_... only below it (and every child
goes with its parent); t2_ / xt2_ follow the tier 2 refit:
  0 as found      worn paint (the game's wear shader), one cracked belt of the two, a plywood board screwed over
                  the drive, the old open motor, a sawdust heap, the cyclone's hose lying loose, its bag split
  1 new blade     carbide-tipped blade with expansion slots, a matched pair of new belts
  2 new motor     blue TEFC motor with fins and a fan cowl, a steel mesh guard round the drive
  3 power feed    a three-wheel stock feeder on a column and swinging arm over the infeed
  4 extraction    spiral duct from the hood to the cyclone, a steel drum under it, the heap gone
  5 twin nailer   a second nail gun on the head
  6 safety        tubular guard rail along the front, a pull-cord stop wire, a three-colour stack light
  tier 2          the refit's plate; the livery (vertex alpha) takes the new paint in the game's shader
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

FOOT = (3.4, 1.5)
TOP = 0.86
OL, OLD = "olive", "olive_dark"
SD, GM, ST, CH = "steel_dark", "gunmetal", "steel", "chrome"
GALV = "#a3aab0"
RUB = "rubber"
BLUE = "#2f5d8a"
YEL = "#e3a52a"
RED = "#b3261e"
PULLEY = (0.38, -0.53, TOP + 0.36)          # the game's 'pulley' node (jackshaft, faces the front)
MOTOR_C = (0.08, -0.12, TOP + 0.92)        # the saw motor on the hood, shaft to the front
MP = (MOTOR_C[0], -0.53, MOTOR_C[2])       # the motor pulley, in the belt plane y = -0.53


# ------------------------------------------------------------------------------------------------------ helpers
def legs(p, x0, x1, y0, y1, h, col=SD, stretch=0.18):
    """angle-iron legs with foot plates and bolts, and stretchers round the bottom"""
    for x in (x0, x1):
        for y in (y0, y1):
            fx = 1 if x == x0 else -1
            fy = 1 if y == y0 else -1
            p.angle((x, y, 0.012), (x, y, h), 0.05, 0.006, col, METAL, flip=(fx, fy))
            p.box((x + fx * 0.025, y + fy * 0.025, 0.006), (0.11, 0.11, 0.012), GM, METAL)
    for y, fy in ((y0, 1), (y1, -1)):
        p.angle((x0, y, stretch), (x1, y, stretch), 0.04, 0.005, col, METAL, flip=(fy, 1))
    for x, fx in ((x0, 1), (x1, -1)):
        p.angle((x, y0, stretch + 0.04), (x, y1, stretch + 0.04), 0.04, 0.005, col, METAL, flip=(fx, 1))


def crate(p, cx, cy, cz, s=0.42, open_top=False):
    """a slatted crate (sawn boards, nailed), centred at (cx, cy), base at cz"""
    for k in range(3):
        z = cz + 0.06 + k * 0.13
        for sy in (-1, 1):
            p.box((cx, cy + sy * s / 2, z), (s, 0.022, 0.1), "wood", jitter=0.07)
        for sx in (-1, 1):
            p.box((cx + sx * s / 2, cy, z), (0.022, s - 0.02, 0.1), "wood", jitter=0.07)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box((cx + sx * (s / 2 - 0.022), cy + sy * (s / 2 - 0.022), cz + 0.2), (0.04, 0.04, 0.4), "wood_dark")
    for k in range(4):
        p.box((cx, cy - s * 0.375 + k * s / 4, cz + 0.012), (s, s / 4 - 0.01, 0.024), "wood_dark", jitter=0.06)
    if not open_top:
        for k in range(3):
            p.box((cx, cy - s / 3 + k * s / 3, cz + 0.412), (s + 0.02, 0.12, 0.022), "wood", jitter=0.07)


def blade_disc(p, teeth, tips, col, slots):
    p.gear((0, 0, 0), 0.3, teeth, 0.026, 0.005, col, METAL, axis="Y")
    p.cyl((0, 0, 0), 0.25, 0.0052, col, METAL, axis="Y", segs=24, smooth=False)
    if tips:                                                    # the carbide tips: a dark band round the rim
        p.cyl((0, 0, 0), 0.287, 0.0056, "#4a4d52", METAL, axis="Y", segs=teeth, smooth=False, radius2=None)
    for i in range(slots):                                      # expansion slots, so the rim can grow when hot
        a = i / slots * math.tau
        p.box((math.cos(a) * 0.255, 0, math.sin(a) * 0.255), (0.05, 0.0056, 0.005), "black", rot=(0, -math.degrees(a), 0), jitter=0)


def motor(p, c, r, L, col, new):
    """foot-mounted motor, shaft along -Y (to the front): a TEFC with fins and a fan cowl, or the old open one"""
    x, y, z = c
    if new:
        p.cyl((x, y, z), r, L, col, PAINT, axis="Y", segs=20)
        p.fins((x, y, z), r - 0.004, L * 0.86, 16, 0.022, col, PAINT, axis="Y")
        p.cyl((x, y + L / 2 + 0.06, z), r * 0.95, 0.12, col, PAINT, axis="Y", segs=20)            # fan cowl
        p.cyl((x, y + L / 2 + 0.121, z), r * 0.8, 0.004, "black", axis="Y", segs=20, smooth=False)  # its grille
        p.cyl((x, y - L / 2 - 0.02, z), r * 0.9, 0.04, col, PAINT, axis="Y", segs=20)               # end shield
        p.box((x, y - 0.02, z + r + 0.04), (0.12, 0.14, 0.08), col, PAINT)                           # terminal box
        p.tube([(x, y + 0.05, z + r + 0.08), (x, y + 0.14, z + r + 0.16), (x - 0.2, y + 0.3, z + r + 0.16)], 0.014, "black")
        p.cyl((x, y - 0.06, z + r + 0.1), 0.02, 0.03, GM, METAL, segs=8)                             # eye bolt
    else:
        p.cyl((x, y, z), r, L, col, PAINT, axis="Y", segs=18)
        for k in range(-2, 3):
            p.cyl((x, y + k * L / 5.5, z), r + 0.008, 0.02, SD, METAL, axis="Y", segs=18, smooth=False)  # bands
        for k in range(6):                                                                           # vent slots
            a = k / 6 * math.tau + 0.4
            p.box((x + math.cos(a) * (r + 0.001), y - L / 2 + 0.05, z + math.sin(a) * (r + 0.001)), (0.03, 0.05, 0.03), "black",
                  rot=(0, -math.degrees(a), 0), jitter=0)
        p.cyl((x, y - L / 2 - 0.02, z), r * 0.85, 0.04, col, PAINT, axis="Y", segs=18)
        p.tube([(x + r * 0.7, y, z + r * 0.6), (x + 0.24, y + 0.1, z + 0.05), (x + 0.3, y + 0.3, z - 0.1)], 0.012, "black")
    for s in (-1, 1):                                                                                # feet
        p.box((x + s * r * 0.75, y, z - r - 0.005), (0.05, L * 0.7, 0.03), GM, METAL)
    p.cyl((x, y - L / 2 - 0.1, z), 0.016, 0.2, CH, METAL, axis="Y", segs=8)                         # shaft
    p.cyl((MP[0], MP[1] + 0.005, MP[2]), 0.07, 0.06, GM, METAL, axis="Y", segs=16)                  # its pulley
    p.cyl((MP[0], MP[1] - 0.027, MP[2]), 0.074, 0.006, SD, METAL, axis="Y", segs=16, smooth=False)


def stage_of(name):
    """(kind, n): ('s', N) shows from stage N, ('x', N) below N, ('t', 2) from tier 2, ('xt', 2) below it"""
    m = re.match(r"^(s|x)(\d)_", name)
    if m:
        return m.group(1), int(m.group(2))
    if name.startswith("xt2_"):
        return "xt", 2
    if name.startswith("t2_"):
        return "t", 2
    return None, 0


def shown(o, stage, tier):
    while o is not None:
        k, n = stage_of(o.name)
        if (k == "s" and stage < n) or (k == "x" and stage >= n) or (k == "t" and tier < n) or (k == "xt" and tier >= n):
            return False
        if o.name.startswith("s6_lamp") and stage < 6:
            return False
        if o.name == "status_lamp" and stage >= 6:
            return False
        o = o.parent
    return True


# -------------------------------------------------------------------------------------------------------- build
def build(mats):
    r = root("saw_bench_hd")
    tmp = tempfile.mkdtemp(prefix="iv_dec_")
    sheet_path = os.path.join(tmp, "saw_bench_hd_decals.png")
    UV = DEC.sheet(sheet_path)
    sheet = bpy.data.images.load(sheet_path)
    b = HDPart("saw_bench_body", seed=11)

    # ---- infeed roller table (x -1.70 .. -0.62) ---------------------------------------------------------------
    legs(b, -1.66, -0.68, -0.36, 0.36, TOP - 0.1)
    for sy in (-1, 1):
        b.channel((-1.72, sy * 0.4, TOP - 0.05), (-0.62, sy * 0.4, TOP - 0.05), 0.1, 0.04, 0.006, OL, PAINT, open_dir=(1, sy))
        for i in range(6):                                                                   # roller axle nuts
            b.cyl((-1.6 + i * 0.17, sy * 0.425, TOP - 0.02), 0.012, 0.012, GM, METAL, axis="Y", segs=6, smooth=False)
    for x in (-1.5, -0.85):                                                                  # fence brackets
        b.box((x, 0.3, TOP + 0.0), (0.04, 0.2, 0.012), ST, METAL)
        b.cyl((x, 0.36, TOP + 0.03), 0.014, 0.05, "#c23b2a", PAINT, segs=8)                   # clamp knobs
    b.box((-1.17, 0.205, TOP + 0.05), (1.1, 0.03, 0.08), "#b9bec3", METAL)                    # rip fence (alloy)
    b.box((-1.17, 0.19, TOP + 0.05), (1.1, 0.004, 0.06), "#9aa0a6", METAL)

    # ---- saw: cabinet, table, hood (x -0.65 .. 0.35) -------------------------------------------------------------
    b.box((-0.15, 0, 0.035), (0.98, 0.94, 0.07), SD, METAL)                                   # plinth
    b.box((-0.15, 0, 0.43), (0.92, 0.9, 0.72), OL, PAINT)                                     # cabinet
    b.box((-0.15, -0.455, 0.42), (0.7, 0.012, 0.56), OLD, PAINT)                              # door
    for z in (0.22, 0.62):
        b.cyl((-0.5, -0.465, z), 0.016, 0.07, GM, METAL, segs=8)                              # hinges
    b.box((0.14, -0.468, 0.44), (0.025, 0.02, 0.12), CH, METAL)                               # handle
    b.cyl((0.14, -0.47, 0.52), 0.014, 0.01, GM, METAL, axis="Y", segs=8)                      # lock
    for k in range(6):                                                                        # louvres
        z = 0.16 + k * 0.032
        b.box((-0.15, -0.462, z), (0.42, 0.004, 0.012), "black", jitter=0)
        b.box((-0.15, -0.466, z + 0.008), (0.42, 0.012, 0.006), OLD, PAINT, rot=(-30, 0, 0))
    # isolator on the cabinet's left side, its conduit down into the floor duct
    b.box((-0.655, -0.22, 0.62), (0.09, 0.17, 0.22), "#c9c3ad", PAINT)
    b.cyl((-0.705, -0.22, 0.64), 0.03, 0.02, "#e8b21f", PAINT, axis="X", segs=12)
    b.box((-0.72, -0.22, 0.64), (0.02, 0.02, 0.09), RED, PAINT)
    b.tube([(-0.655, -0.22, 0.51), (-0.655, -0.22, 0.06), (-0.66, -0.22, 0.02), (-0.66, 0.2, 0.02), (-0.62, 0.42, 0.02)], 0.013, GM)
    # cast table: T-slots, the blade insert, a skirt, the fence rail with its scale
    b.box((-0.15, 0, TOP - 0.025), (1.0, 1.0, 0.05), ST, METAL)
    b.box((-0.15, -0.485, TOP - 0.085), (1.0, 0.03, 0.07), ST, METAL)
    for y in (-0.3, 0.3):
        b.box((-0.15, y, TOP + 0.0005), (0.98, 0.016, 0.002), "black", jitter=0)
    b.box((-0.15, 0, TOP + 0.0008), (0.64, 0.09, 0.003), "#c4c8cc", METAL)
    b.box((-0.15, 0, TOP + 0.0012), (0.6, 0.012, 0.003), "black", jitter=0)
    b.tube([(-0.68, -0.53, TOP - 0.05), (0.38, -0.53, TOP - 0.05)], 0.02, CH, segs=10)
    for x in (-0.6, 0.28):
        b.box((x, -0.51, TOP - 0.05), (0.04, 0.05, 0.03), GM, METAL)
    # the hood: a box frame with a guarded window onto the blade, openings each side for the plank
    hx0, hx1, hy, hz0, hz1 = -0.65, 0.35, 0.475, TOP + 0.03, TOP + 0.66
    hcx, hw = (hx0 + hx1) / 2, hx1 - hx0
    wx0, wx1, wz0, wz1 = -0.52, 0.16, TOP + 0.1, TOP + 0.46
    b.box((hcx, hy - 0.01, (hz0 + hz1) / 2), (hw, 0.02, hz1 - hz0), OL, PAINT)                 # back
    b.box((hcx, 0, hz1 - 0.01), (hw, hy * 2, 0.02), OL, PAINT)                                 # roof
    for x, s in ((hx0 + 0.01, -1), (hx1 - 0.01, 1)):                                           # sides, plank openings
        b.box((x, 0, (TOP + 0.13 + hz1) / 2), (0.02, hy * 2, hz1 - TOP - 0.13), OL, PAINT)
        for y in (-1, 1):
            b.box((x, y * 0.33, (hz0 + TOP + 0.13) / 2), (0.02, 0.29, TOP + 0.13 - hz0), OL, PAINT)
    for (x0, x1, z0, z1) in ((hx0, wx0, hz0, hz1), (wx1, hx1, hz0, hz1), (wx0, wx1, hz0, wz0), (wx0, wx1, wz1, hz1)):
        b.box(((x0 + x1) / 2, -hy + 0.01, (z0 + z1) / 2), (x1 - x0, 0.02, z1 - z0), OL, PAINT)   # front, round the window
    b.box((hcx, 0, hz1 + 0.03), (hw - 0.12, hy * 2 - 0.12, 0.04), OLD, PAINT)                    # roof cap
    for x in (hx0 + 0.04, hx1 - 0.04):                                                       # corner angles
        for y in (-hy + 0.02, hy - 0.02):
            b.box((x, y, (hz0 + hz1) / 2), (0.03, 0.03, hz1 - hz0 + 0.01), OLD, PAINT)
    # window guard: frame and bars (you see the blade spin behind them)
    b.mesh_panel(((wx0 + wx1) / 2, -hy - 0.005, (wz0 + wz1) / 2), wx1 - wx0, wz1 - wz0, SD, METAL, pitch=0.075, bar=0.007, frame=0.022)
    for x in (wx0 + 0.03, wx1 - 0.03):
        for z in (wz0 + 0.03, wz1 - 0.03):
            b.cyl((x, -hy - 0.02, z), 0.012, 0.012, GM, METAL, axis="Y", segs=6, smooth=False)
    # rubber anti-kickback curtain at the infeed opening
    for k in range(6):
        b.box((hx0 - 0.004, -0.15 + k * 0.06, TOP + 0.1), (0.006, 0.052, 0.06), RUB, jitter=0.0)
    # a riveted seam and the dust spigot on the roof
    b.cyl((-0.38, 0.22, hz1 + 0.08), 0.085, 0.12, GALV, METAL, segs=16)
    b.cyl((-0.38, 0.22, hz1 + 0.05), 0.1, 0.012, GALV, METAL, segs=16, smooth=False)
    # the jackshaft: a bracket on the hood's front right corner and its bearing
    b.box((0.33, -0.49, PULLEY[2]), (0.16, 0.016, 0.26), OL, PAINT)
    b.cyl((PULLEY[0], -0.47, PULLEY[2]), 0.05, 0.05, GM, METAL, axis="Y", segs=12)
    for dz in (-0.09, 0.09):
        b.cyl((0.3, -0.497, PULLEY[2] + dz), 0.011, 0.012, GM, METAL, axis="Y", segs=6, smooth=False)
    # motor mounting plate on the roof, with slotted adjusters
    b.box((MOTOR_C[0], MOTOR_C[1], hz1 + 0.06), (0.36, 0.46, 0.02), GM, METAL)

    # ---- nailing station (x 0.37 .. 1.2) ----------------------------------------------------------------------------
    legs(b, 0.4, 1.16, -0.42, 0.42, TOP - 0.06)
    b.box((0.78, 0, TOP - 0.015), (0.86, 0.9, 0.03), ST, METAL)                                 # jig plate
    for sy in (-1, 1):
        b.channel((0.36, sy * 0.44, TOP - 0.06), (1.2, sy * 0.44, TOP - 0.06), 0.06, 0.035, 0.005, OL, PAINT, open_dir=(1, sy))
        b.box((0.78, sy * 0.27, TOP + 0.025), (0.6, 0.03, 0.05), "#c23b2a", PAINT)                 # jig stops
        b.cyl((0.78, sy * 0.37, TOP + 0.06), 0.026, 0.1, CH, METAL, axis="Y", segs=10)             # side clamps
        b.box((0.78, sy * 0.31, TOP + 0.06), (0.06, 0.02, 0.06), RUB)
        b.box((0.78, sy * 0.425, TOP + 0.06), (0.06, 0.03, 0.07), GM, METAL)
    b.box((1.08, 0, TOP + 0.025), (0.03, 0.5, 0.05), "#c23b2a", PAINT)
    # the gantry: two channel posts on base plates, a top beam, an arm out over the jig
    for x in (0.42, 1.14):
        b.channel((x, 0.38, 0.02), (x, 0.38, 1.95), 0.1, 0.05, 0.008, OLD, PAINT, open_dir=(0, 1))
        b.box((x, 0.38, 0.01), (0.2, 0.2, 0.02), GM, METAL)
    b.box((0.78, 0.38, 1.92), (0.86, 0.12, 0.12), OLD, PAINT)
    b.box((0.78, 0.2, 1.9), (0.16, 0.36, 0.1), OLD, PAINT)
    b.prism([(0.0, 0.0), (0.0, -0.18), (-0.18, 0.0)], 0.012, OLD, PAINT, plane="YZ", center=(0.78, 0.32, 1.85))
    # the air cylinder: tie rods between square end caps, an aluminium barrel, the valve and its solenoid
    cx_, cy_ = 0.78, 0.04
    b.cyl((cx_, cy_, 1.64), 0.062, 0.28, "#c7cbcf", METAL, segs=16)
    for z in (1.48, 1.8):
        b.box((cx_, cy_, z), (0.15, 0.15, 0.04), GM, METAL)
    for dx in (-0.055, 0.055):
        for dy in (-0.055, 0.055):
            b.cyl((cx_ + dx, cy_ + dy, 1.64), 0.007, 0.36, CH, METAL, segs=6, smooth=False)
    b.box((cx_, cy_ + 0.06, 1.85), (0.1, 0.08, 0.06), "#2f5d8a", PAINT)                            # valve
    b.box((cx_ + 0.07, cy_ + 0.06, 1.86), (0.05, 0.05, 0.05), "black")                            # solenoid
    b.tube([(cx_ + 0.07, cy_ + 0.09, 1.86), (cx_ + 0.15, 0.2, 1.88), (1.1, 0.3, 1.87)], 0.009, "black")
    for z in (1.5, 1.78):                                                                         # air lines to the ports
        b.tube([(cx_ - 0.075, cy_, z), (cx_ - 0.12, cy_ + 0.05, z), (cx_ - 0.1, cy_ + 0.08, 1.84), (cx_ - 0.04, cy_ + 0.06, 1.85)],
               0.007, "#2b5d9a", segs=6)
    # FRL on the left post: filter bowl, regulator and its gauge, lubricator
    fx, fy, fz = 0.42, 0.31, 1.32
    b.box((fx, fy + 0.02, fz), (0.22, 0.02, 0.06), GM, METAL)
    for k, dx in enumerate((-0.07, 0.0, 0.07)):
        b.box((fx + dx, fy - 0.02, fz), (0.06, 0.06, 0.06), "#3a3d41", METAL)
        if k != 1:
            b.cyl((fx + dx, fy - 0.02, fz - 0.07), 0.026, 0.08, "#c9a86a" if k == 0 else "#d9c27a", PAINT, segs=10)
    b.cyl((fx, fy - 0.06, fz + 0.01), 0.026, 0.02, GM, METAL, axis="Y", segs=12)
    b.cyl((fx, fy - 0.01, fz + 0.06), 0.02, 0.05, "black", segs=8)
    b.hose((fx + 0.1, fy - 0.02, fz), (cx_ - 0.04, cy_ + 0.07, 1.86), 0.12, 0.009, "black", n=12)
    # ---- outfeed rollers (x 1.22 .. 1.72) -----------------------------------------------------------------------------
    legs(b, 1.26, 1.66, -0.32, 0.32, TOP - 0.12)
    for sy in (-1, 1):
        b.channel((1.2, sy * 0.36, TOP - 0.09), (1.72, sy * 0.36, TOP - 0.09), 0.08, 0.035, 0.005, OL, PAINT, open_dir=(1, sy))
        b.angle((1.22, sy * 0.3, TOP - 0.04), (1.7, sy * 0.3, TOP - 0.04), 0.04, 0.005, ST, METAL, flip=(-sy, 1))
    b.box((1.705, 0, TOP - 0.02), (0.03, 0.62, 0.1), "#c23b2a", PAINT)
    b.box((1.72, 0, TOP - 0.02), (0.006, 0.5, 0.06), RUB)

    # ---- push-button station on its post, the floor conduit, the operator's mat ----------------------------------------
    px_, py_ = -0.75, -0.72
    b.box((px_, py_ + 0.04, 0.008), (0.16, 0.16, 0.016), GM, METAL)
    b.cyl((px_, py_ + 0.04, 0.5), 0.028, 0.98, SD, METAL, segs=10)
    b.box((px_, py_, 1.16), (0.24, 0.11, 0.34), "#b9b39c", PAINT)                                  # cast alloy station
    b.box((px_, py_ - 0.058, 1.16), (0.2, 0.006, 0.3), "#a9a38c", PAINT)
    for k, (z, col) in enumerate(((1.25, "#2e7d32"), (1.15, RED))):
        b.cyl((px_ - 0.05, py_ - 0.07, z), 0.022, 0.02, col, PAINT, axis="Y", segs=12)
        b.cyl((px_ - 0.05, py_ - 0.062, z), 0.03, 0.008, GM, METAL, axis="Y", segs=12, smooth=False)
    b.cyl((px_ + 0.055, py_ - 0.085, 1.04), 0.042, 0.03, RED, PAINT, axis="Y", segs=14)               # mushroom e-stop
    b.cyl((px_ + 0.055, py_ - 0.064, 1.04), 0.05, 0.012, "#e8b21f", PAINT, axis="Y", segs=14, smooth=False)
    b.cyl((px_ - 0.05, py_ - 0.066, 1.04), 0.016, 0.02, GM, METAL, axis="Y", segs=8)                  # key switch
    b.tube([(px_, py_ + 0.06, 0.99), (px_, py_ + 0.06, 0.04), (px_ + 0.02, py_ + 0.1, 0.018), (-0.66, -0.4, 0.018), (-0.63, -0.3, 0.06)], 0.014, "black")
    b.box((-0.35, -1.0, 0.007), (0.74, 0.46, 0.014), RUB)
    for k in range(7):
        b.box((-0.35, -1.21 + k * 0.07, 0.016), (0.7, 0.018, 0.006), "#262626", jitter=0)

    # ---- the compressor behind the nailing station --------------------------------------------------------------------------
    b.cyl((1.2, 0.86, 0.28), 0.2, 0.64, "#9e2a22", PAINT, axis="X", segs=20)
    for s in (-1, 1):
        b.sphere((1.2 + s * 0.32, 0.86, 0.28), 0.2, "#9e2a22", PAINT, segs=(16, 6), scale=(0.35, 1, 1))
        b.box((1.2 + s * 0.24, 0.86, 0.05), (0.05, 0.34, 0.1), SD, METAL)
    b.box((1.2, 0.8, 0.49), (0.5, 0.42, 0.02), GM, METAL)                                          # platform
    b.box((1.2, 0.86, 0.58), (0.24, 0.2, 0.16), GM, METAL)                                         # pump crankcase
    for k in range(4):
        b.box((1.15, 0.86, 0.68 + k * 0.025), (0.14, 0.14, 0.008), "#4a4e53", METAL)                  # cylinder fins
    b.cyl((1.15, 0.86, 0.73), 0.05, 0.1, "#4a4e53", METAL, segs=12)
    b.cyl((1.0, 0.64, 0.59), 0.075, 0.24, "#7c8487", PAINT, axis="X", segs=16)                      # its motor
    b.cyl((1.43, 0.64, 0.59), 0.035, 0.04, GM, METAL, axis="X", segs=12)
    b.cyl((1.25, 0.64, 0.59), 0.01, 0.36, CH, METAL, axis="X", segs=6)                              # shaft out to it
    b.belt((0.64, 0.59), 0.035, (0.86, 0.62), 0.12, plane="YZ", at=1.455, thick=0.008, n=18)
    b.box((0.86, 0.71, 0.42), (0.07, 0.05, 0.07), "#c9c3ad", PAINT)                                 # pressure switch
    b.cyl((0.86, 0.67, 0.42), 0.032, 0.02, "#e8eef0", PAINT, axis="Y", segs=14)                     # gauge body
    b.cyl((1.32, 0.86, 0.5), 0.015, 0.06, "#b8913a", METAL, segs=8)                                 # safety valve
    b.cyl((1.2, 0.86, 0.07), 0.012, 0.05, "#b8913a", METAL, segs=8)                                 # drain cock
    b.tube([(1.25, 0.86, 0.79), (1.25, 0.86, 0.95), (1.2, 0.62, 0.98), (0.55, 0.47, 0.98), (0.5, 0.44, 1.0), (0.5, 0.44, 1.26), (0.5, 0.32, 1.3)],
           0.01, "#b87333", segs=6)                                                                 # copper air main

    # ---- the cyclone behind the saw ---------------------------------------------------------------------------------------------
    cx, cy = -0.72, 0.78
    for a in range(3):
        ang = a / 3 * math.tau + 0.5
        b.beam((cx + math.cos(ang) * 0.3, cy + math.sin(ang) * 0.22, 0.0), (cx + math.cos(ang) * 0.2, cy + math.sin(ang) * 0.16, 1.52), 0.04, SD)
        b.box((cx + math.cos(ang) * 0.3, cy + math.sin(ang) * 0.22, 0.008), (0.1, 0.1, 0.016), GM, METAL)
    b.cyl((cx, cy, 1.76), 0.24, 0.5, GALV, METAL, segs=20)
    b.cyl((cx, cy, 1.36), 0.24, 0.3, GALV, METAL, segs=20, radius2=0.08)
    for z in (1.51, 2.01):
        b.cyl((cx, cy, z), 0.25, 0.015, "#8f969c", METAL, segs=20, smooth=False)
    b.cyl((cx, cy, 1.2), 0.08, 0.04, "#8f969c", METAL, segs=14)
    b.box((cx + 0.2, cy - 0.17, 1.86), (0.14, 0.1, 0.14), GALV, METAL)                           # tangential inlet
    b.cyl((cx + 0.26, cy - 0.22, 1.86), 0.06, 0.08, GALV, METAL, axis="Y", segs=14)
    b.cyl((cx, cy, 2.08), 0.09, 0.14, GALV, METAL, segs=14)                                       # outlet
    b.cyl((cx, cy, 2.2), 0.14, 0.1, "#5d636b", PAINT, segs=18)                                    # the fan and its motor
    b.cyl((cx, cy, 2.32), 0.08, 0.14, "#5d636b", PAINT, segs=14)
    b.box((cx + 0.15, cy, 2.2), (0.12, 0.1, 0.08), "#5d636b", PAINT)
    # ---- offcut bin -----------------------------------------------------------------------------------------------------------------
    bx, by = -1.45, 0.78
    b.box((bx, by, 0.03), (0.44, 0.36, 0.02), OLD, PAINT)
    for s in (-1, 1):
        b.box((bx + s * 0.21, by, 0.22), (0.02, 0.36, 0.4), OLD, PAINT)
        b.box((bx, by + s * 0.17, 0.22), (0.44, 0.02, 0.4), OLD, PAINT)
    for k in range(6):
        b.box((bx - 0.12 + k * 0.05, by + ((k * 37) % 5 - 2) * 0.03, 0.4 + (k % 3) * 0.02), (0.05, 0.07, 0.32),
              "wood" if k % 2 else "wood_dark", rot=(14 * (k - 2.5), 9 * (k % 3 - 1), 0))
    b.to_object(mats, parent=r)

    # ===================================================================================== stage parts (static)
    def part(name, fn, seed):
        p = HDPart(name, seed=seed)
        fn(p)
        return p.to_object(mats, parent=r)

    # 0/1: one old belt (the other is missing, the left one cracked and slack) / a matched new pair
    part("x1_belt_old", lambda p: p.belt((MP[0], MP[2]), 0.066, (PULLEY[0], PULLEY[2]), 0.186, "#2a2622", at=-0.522, sag=0.035, n=22), 21)

    def new_belts(p):
        for at in (-0.522, -0.538):
            p.belt((MP[0], MP[2]), 0.066, (PULLEY[0], PULLEY[2]), 0.186, "#1c1c1c", at=at, n=22)
    part("s1_belts", new_belts, 22)

    # 0..1: the old open motor / 2: the TEFC
    part("x2_motor_old", lambda p: motor(p, MOTOR_C, 0.15, 0.42, OLD, False), 23)
    part("s2_motor", lambda p: motor(p, MOTOR_C, 0.15, 0.4, BLUE, True), 24)

    # 0..1: a plywood board screwed over the top of the drive / 2: a steel mesh guard round all of it
    def ply(p):
        # screwed on square over the belt run, the way someone would in an afternoon (a tilted board read as falling off)
        p.box((0.24, -0.615, 1.6), (0.46, 0.012, 0.3), "#b48a55", PAINT, wood=True)
        for x in (0.04, 0.44):
            p.box((x, -0.575, 1.6), (0.035, 0.07, 0.3), "wood_dark")                                  # battens it is screwed to
            for z in (1.5, 1.7):
                p.cyl((x, -0.622, z), 0.008, 0.008, GM, METAL, axis="Y", segs=6, smooth=False)
    part("x2_guard_ply", ply, 25)

    def guard(p):
        gx0, gx1, gz0, gz1 = -0.02, 0.62, TOP + 0.12, MP[2] + 0.12
        gx, gz = (gx0 + gx1) / 2, (gz0 + gz1) / 2
        p.mesh_panel((gx, -0.6, gz), gx1 - gx0, gz1 - gz0, YEL, PAINT, pitch=0.065, bar=0.006, frame=0.025)
        for x in (gx0, gx1):
            p.box((x, -0.55, gz), (0.025, 0.09, gz1 - gz0), YEL, PAINT)
        for z in (gz0, gz1):
            p.box((gx, -0.55, z), (gx1 - gx0, 0.09, 0.025), YEL, PAINT)
        for z in (gz0 + 0.05, gz1 - 0.05):
            p.cyl((gx0 - 0.01, -0.53, z), 0.012, 0.012, GM, METAL, axis="X", segs=6, smooth=False)
    part("s2_guard", guard, 26)

    # 3: power feeder: column at the back of the infeed, a swinging arm, the feed unit with three wheels
    def feeder(p):
        fx0, fy0 = -1.2, 0.47
        p.box((fx0, fy0, TOP + 0.01), (0.2, 0.14, 0.02), GM, METAL)
        p.cyl((fx0, fy0, TOP + 0.34), 0.04, 0.64, "#e07b1f", PAINT, segs=14)
        p.cyl((fx0, fy0, TOP + 0.6), 0.055, 0.08, GM, METAL, segs=14)
        p.box((fx0, fy0 - 0.2, TOP + 0.62), (0.08, 0.42, 0.07), "#e07b1f", PAINT)                     # arm
        p.cyl((fx0, fy0 - 0.4, TOP + 0.58), 0.045, 0.1, GM, METAL, segs=12)                           # knuckle
        p.box((fx0, 0.02, TOP + 0.34), (0.5, 0.2, 0.18), "#e07b1f", PAINT)                             # gearbox
        p.cyl((fx0 + 0.12, 0.02, TOP + 0.5), 0.07, 0.16, "#e07b1f", PAINT, segs=14)                    # its motor
        p.fins((fx0 + 0.12, 0.02, TOP + 0.5), 0.068, 0.12, 8, 0.012, "#e07b1f", PAINT, axis="X")
        p.box((fx0 - 0.1, 0.02, TOP + 0.48), (0.08, 0.08, 0.06), "#3a3d41", METAL)                     # switch
        for k in range(3):
            x = fx0 - 0.16 + k * 0.16
            p.cyl((x, 0.0, TOP + 0.12), 0.05, 0.07, RUB, PAINT, axis="Y", segs=16)                     # feed wheels
            p.cyl((x, 0.0, TOP + 0.12), 0.025, 0.074, GM, METAL, axis="Y", segs=10)
            p.box((x, 0.05, TOP + 0.2), (0.03, 0.02, 0.16), GM, METAL)
        p.tube([(fx0 + 0.2, 0.12, TOP + 0.5), (fx0 + 0.3, 0.3, TOP + 0.5), (fx0 + 0.25, fy0, TOP + 0.4), (fx0 + 0.04, fy0, TOP + 0.1)], 0.012, "black")
    part("s3_feeder", feeder, 27)

    # 0..3: the cyclone's hose lying loose and its bag split; the sawdust heap / 4: duct, drum, a clean floor
    def loose(p):
        p.tube([(-0.46, 0.56, 1.86), (-0.45, 0.6, 1.6), (-0.42, 0.62, 1.0), (-0.38, 0.62, 0.4), (-0.32, 0.64, 0.08), (-0.12, 0.7, 0.066),
                (0.1, 0.75, 0.066)], 0.065, "#3a3a38", PAINT, segs=12)
    part("x4_hose", loose, 28)
    part("x4_bag", lambda p: (p.dome((cx, cy, 0.0), 0.28, "#d8cfb8", segs=(14, 5), scale=(1, 1, 2.3)),
                              p.cyl((cx, cy, 1.05), 0.075, 0.3, "#d8cfb8", segs=12),
                              p.box((cx + 0.2, cy - 0.17, 0.3), (0.12, 0.012, 0.16), "#e9e2cf", rot=(0, 0, 40)),
                              p.heap((cx + 0.15, cy - 0.3, 0.0), 0.22, 0.14, 0.05, "#c49a64", res=10, seed=5)), 29)
    part("x4_heap", lambda p: (p.heap((-0.2, -0.66, 0.0), 0.5, 0.26, 0.12, "#c49a64", res=13, seed=3),
                               p.heap((-0.72, -0.3, 0.0), 0.16, 0.12, 0.05, "#b48a55", res=10, seed=9)), 30)

    def duct(p):
        path = [(-0.38, 0.22, TOP + 0.74), (-0.38, 0.22, 1.86), (-0.4, 0.3, 1.97), (-0.44, 0.5, 1.92), (-0.46, 0.56, 1.86)]
        p.tube(path, 0.072, GALV, METAL, segs=14)
        for z in (1.2, 1.45, 1.7):
            p.cyl((-0.38, 0.22, z), 0.076, 0.01, "#8f969c", METAL, segs=14, smooth=False)
        p.box((-0.38, 0.22, 1.32), (0.2, 0.03, 0.03), "#8f969c", METAL)                             # blast gate
        p.box((-0.27, 0.22, 1.32), (0.04, 0.04, 0.04), RED, PAINT)
        for z in (1.1, 1.6):                                                                       # clips to the hood
            p.box((-0.38, 0.3, z), (0.03, 0.08, 0.02), GM, METAL)
        # the drum under the cone, on castors, with a flexible sleeve up to it
        p.cyl((cx, cy, 0.3), 0.21, 0.5, "#5d6b74", PAINT, segs=20)
        for z in (0.12, 0.48):
            p.cyl((cx, cy, z), 0.215, 0.02, "#4b565e", PAINT, segs=20, smooth=False)
        p.cyl((cx, cy, 0.565), 0.215, 0.03, "#4b565e", PAINT, segs=20)
        p.cyl((cx, cy, 0.88), 0.085, 0.6, "#3a3a38", PAINT, segs=12)
        for a in range(4):
            ang = a / 4 * math.tau + 0.4
            p.cyl((cx + math.cos(ang) * 0.16, cy + math.sin(ang) * 0.16, 0.03), 0.03, 0.025, RUB, PAINT, axis="X", segs=10)
    part("s4_duct", duct, 31)

    # 6: guard rail along the front of the nailing station and outfeed, a pull-cord stop wire along the line, stack light
    def rail(p):
        y = -0.62                                    # the nailing station's front only: the outfeed end stays open for the loader
        posts = (0.38, 0.79, 1.2)
        for x in posts:
            p.cyl((x, y, 0.55), 0.022, 1.08, YEL, PAINT, segs=12)
            p.box((x, y, 0.006), (0.12, 0.12, 0.012), GM, METAL)
        for z in (0.55, 1.08):
            p.tube([(posts[0], y, z), (posts[-1], y, z)], 0.02, YEL, PAINT, segs=12)
    part("s6_rail", rail, 32)

    def cord(p):
        y = -0.44
        for x in (-1.66, -1.15, -0.66):
            p.box((x, y, TOP - 0.05), (0.03, 0.04, 0.03), GM, METAL)
            p.cyl((x, y - 0.015, TOP - 0.02), 0.012, 0.004, GM, METAL, axis="Y", segs=8, smooth=False)
        p.tube([(-1.68, y - 0.02, TOP - 0.02), (-0.66, y - 0.02, TOP - 0.02)], 0.004, RED, PAINT, segs=6)
        p.box((-0.7, y - 0.03, TOP - 0.13), (0.07, 0.05, 0.12), "#e8b21f", PAINT)                      # pull-wire switch
    part("s6_cord", cord, 33)

    stack = HDPart("s6_stack", seed=34)
    stack.cyl((1.14, 0.38, 2.0), 0.02, 0.1, SD, METAL, segs=8)
    stack.cyl((1.14, 0.38, 2.06), 0.045, 0.03, GM, METAL, segs=14)
    stack.cyl((1.14, 0.38, 2.34), 0.045, 0.02, GM, METAL, segs=14)
    so = stack.to_object(mats, parent=r)
    for k, (nm, z) in enumerate((("s6_lamp_g", 2.1), ("s6_lamp_a", 2.17), ("s6_lamp_r", 2.24))):
        lp = HDPart(nm, seed=40 + k)
        lp.cyl((0, 0, 0), 0.04, 0.065, "lamp", LAMP, segs=12)
        lp.cyl((0, 0, 0.034), 0.043, 0.006, GM, METAL, segs=12, smooth=False)
        o = lp.to_object(mats, parent=so)
        o.location = (1.14, 0.38, z)

    # ===================================================================================== moving parts
    bl = HDPart("blade", seed=12)
    bl.cyl((0, 0, 0), 0.06, 0.03, GM, METAL, axis="Y", segs=14)                                   # flange
    bl.cyl((0, -0.022, 0), 0.03, 0.018, ST, METAL, axis="Y", segs=6, smooth=False)                  # arbor nut
    blo = bl.to_object(mats, parent=r)
    blo.location = (-0.15, 0, TOP - 0.06)
    for nm, teeth, tips, col, slots, seed in (("x1_blade_old", 24, False, "#6f6b63", 0, 35), ("s1_blade_tct", 36, True, "#d3d7db", 4, 36)):
        d = HDPart(nm, seed=seed)
        blade_disc(d, teeth, tips, col, slots)
        d.to_object(mats, parent=blo)

    pul = HDPart("pulley", seed=15)
    pul.cyl((0, 0, 0), 0.2, 0.066, GM, METAL, axis="Y", segs=24)
    for dy in (-0.012, 0.012):
        pul.cyl((0, dy, 0), 0.188, 0.01, "#25282c", METAL, axis="Y", segs=24, smooth=False)        # grooves
    pul.cyl((0, -0.035, 0), 0.05, 0.03, GM, METAL, axis="Y", segs=12)
    for k in range(3):                                                                         # cast spokes (painted)
        a = k / 3 * math.tau
        pul.box((math.cos(a) * 0.1, -0.034, math.sin(a) * 0.1), (0.14, 0.012, 0.03), YEL, PAINT, rot=(0, -math.degrees(a), 0))
    pul.to_object(mats, parent=r).location = PULLEY

    for i in range(8):
        x = -1.6 + i * 0.17 if i < 6 else 1.34 + (i - 6) * 0.22
        z = TOP - 0.02 if i < 6 else TOP - 0.07
        L = 0.78 if i < 6 else 0.66
        ro = HDPart(f"roller_{i}", seed=30 + i)
        ro.cyl((0, 0, 0), 0.04, L, GALV, METAL, axis="Y", segs=10)
        ro.box((0.038, 0.0, 0), (0.006, 0.5, 0.012), "#3a3d41", METAL, jitter=0)              # a weld seam, so the spin reads
        ro.to_object(mats, parent=r).location = (x, 0, z)

    pk = HDPart("plank", seed=13)
    pk.box((0, 0, 0), (0.9, 0.34, 0.045), "wood")
    for sx in (-1, 1):
        pk.box((sx * 0.4505, 0, 0), (0.002, 0.338, 0.043), "#8a5f35", wood=False)              # sawn end grain
    pk.box((0.2, 0.0, 0.0232), (0.004, 0.28, 0.0008), "#3a3d41", jitter=0)                   # pencil line
    pk.to_object(mats, parent=r).location = (-1.2, 0, TOP + 0.045)

    ph = HDPart("press_head", seed=16)
    ph.cyl((0, 0, 0.12), 0.02, 0.3, CH, METAL, segs=10)                                         # piston rod

    def gun(p, x):
        p.cyl((x, 0, -0.01), 0.048, 0.1, "#3a3d41", METAL, segs=14)                             # nailer cylinder
        p.cyl((x, 0, 0.045), 0.04, 0.02, GM, METAL, segs=14)
        p.box((x, -0.0, -0.085), (0.05, 0.07, 0.06), "#c23b2a", PAINT)                          # body
        p.box((x, 0, -0.13), (0.022, 0.03, 0.04), CH, METAL)                                    # nose
        p.box((x, 0.1, -0.09), (0.03, 0.16, 0.045), "#2c2f33", METAL, rot=(-12, 0, 0))            # magazine
        p.box((x, 0.1, -0.06), (0.012, 0.15, 0.01), "#b8913a", METAL, rot=(-12, 0, 0))           # nail strip
    gun(ph, 0.0)
    pho = ph.to_object(mats, parent=r)
    pho.location = (0.78, 0.04, 1.28)

    def twin(p):
        p.box((0.09, 0, 0.06), (0.24, 0.05, 0.04), GM, METAL)
        gun(p, 0.18)
        p.tube([(0.18, 0.02, 0.06), (0.14, 0.06, 0.2), (0.05, 0.03, 0.35)], 0.008, "black", segs=6)
    tw = HDPart("s5_twin", seed=37)
    twin(tw)
    tw.to_object(mats, parent=pho)

    wip = HDPart("crate_wip", seed=17)
    crate(wip, 0, 0, 0, s=0.46, open_top=True)
    wip.to_object(mats, parent=r).location = (0.78, 0, TOP)
    co = HDPart("crate_out", seed=18)
    crate(co, 0, 0, 0, s=0.42)
    co.to_object(mats, parent=r).location = (1.4, 0, TOP - 0.05)

    cw = HDPart("comp_wheel", seed=19)
    cw.cyl((0, 0, 0), 0.13, 0.035, "#9e2a22", PAINT, axis="X", segs=20)
    cw.cyl((0, 0, 0), 0.105, 0.04, "#3a3d41", METAL, axis="X", segs=20, smooth=False)
    for k in range(4):                                                                          # fan-spoked flywheel
        a = k / 4 * math.tau
        cw.box((0.0, math.cos(a) * 0.06, math.sin(a) * 0.06), (0.03, 0.09, 0.03), "#9e2a22", PAINT, rot=(math.degrees(a), 20, 0))
    cw.cyl((0, 0, 0), 0.03, 0.05, GM, METAL, axis="X", segs=10)
    cw.to_object(mats, parent=r).location = (1.43, 0.86, 0.62)

    cp = HDPart("comp_piston", seed=20)
    cp.cyl((0, 0, 0), 0.045, 0.06, "#4a4e53", METAL, segs=12)
    cp.box((0, 0, 0.045), (0.13, 0.13, 0.03), GM, METAL)
    cp.to_object(mats, parent=r).location = (1.15, 0.86, 0.84)

    lamp = HDPart("status_lamp", seed=14)
    lamp.cyl((0, 0, -0.06), 0.02, 0.1, SD, METAL, segs=8)
    lamp.cyl((0, 0, -0.025), 0.06, 0.03, GM, METAL, segs=14)
    lamp.dome((0, 0, 0), 0.065, "lamp", LAMP, segs=(14, 4), scale=(1, 1, 1.4))
    lamp.to_object(mats, parent=r).location = (1.14, 0.38, 2.13)

    # ===================================================================================== decal plates
    off = 0.004
    quads = [
        ((-0.33, -hy - off, TOP + 0.56), 0.24, 0.12, "-Y", UV["danger"]),
        ((-0.62, -hy - off, TOP + 0.28), 0.09, 0.045, "-Y", UV["hands"]),
        ((hx0 - off, -0.24, TOP + 0.45), 0.26, 0.1, "-X", UV["number"]),
        ((-0.15, -0.5 - off, TOP - 0.085), 0.9, 0.03, "-Y", UV["scale"]),
        ((-0.15, -0.471, 0.11), 0.7, 0.05, "-Y", UV["stripes"]),
        ((0.78, -0.45 - off, TOP - 0.06), 0.8, 0.04, "-Y", UV["stripes"]),
        ((-0.705, -0.22, 0.56), 0.13, 0.04, "-X", UV["isolator"]),
        ((px_ - 0.05 + 0.085, py_ - 0.062, 1.25), 0.07, 0.035, "-Y", UV["start"]),
        ((px_ - 0.05 + 0.085, py_ - 0.062, 1.15), 0.07, 0.035, "-Y", UV["stop"]),
        ((px_, py_ - 0.062, 0.97), 0.18, 0.035, "-Y", UV["estop"]),
        ((px_ + 0.055, py_ - 0.062, 1.2), 0.08, 0.06, "-Y", UV["ammeter"]),
        ((0.86, 0.659, 0.42), 0.05, 0.05, "-Y", UV["gauge"]),
        ((fx, fy - 0.071, fz + 0.01), 0.04, 0.04, "-Y", UV["gauge"]),
        ((0.42, 0.33 - 0.001, 1.55), 0.12, 0.06, "-Y", UV["air"]),
    ]
    decal("dec_main", [q for q in quads if q[1] > 0], mats, sheet, parent=r)
    decal("xt2_dec_maker", [((0.0, -hy - off, TOP + 0.56), 0.24, 0.12, "-Y", UV["maker"])], mats, sheet, parent=r)
    decal("t2_dec_maker", [((0.0, -hy - off, TOP + 0.56), 0.24, 0.075, "-Y", UV["tier2"])], mats, sheet, parent=r)
    mx, my, mz = MOTOR_C
    decal("x2_dec_motor", [((mx + 0.152, my + 0.05, mz), 0.12, 0.05, "+X", UV["rating_old"])], mats, sheet, parent=r)
    decal("s2_dec_motor", [((mx + 0.17, my + 0.05, mz), 0.12, 0.05, "+X", UV["rating"])], mats, sheet, parent=r)

    anchor("op_spot", (-0.35, -1.12, 0), r)
    anchor("out_spot", (1.55, -1.6, 0), r)
    anchor("issue_anchor", (0.2, 0, 2.5), r)
    anchor("dust_spot", (-0.15, -0.3, TOP + 0.15), r)
    anchor("nail_spot", (0.78, -0.1, TOP + 0.3), r)

    # ===================================================================================== bake and renders
    is_s = lambda o: any(stage_of(a.name)[0] in ("s", "t") for a in _chain(o))
    is_x = lambda o: any(stage_of(a.name)[0] in ("x", "xt") for a in _chain(o))
    meta = {
        # 400 KiB, the per-file limit: maps at 384 px looked the same on the phone, at the closest zoom, as at 512 or 1024
        # (1024 cost 230 KiB more). Position and UV bits hardly change the compressed size; the rest is 47 parts' geometry.
        "kind": "machine", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": (OL, OLD),
               "encode": {"pos-bits": 12, "uv-bits": 10, "px-mask": 384, "q-mask": 72, "px-normal": 384, "q-normal": 76, "q-decal": 66},
               # occlusion: the machine as found (base and the old parts), then the upgraded parts with the base
               "ao_passes": [(lambda o: not is_s(o), lambda o: not is_s(o)), (lambda o: not is_x(o), lambda o: is_s(o))]},
    }

    def shots(root_, rdir):
        meshes = [o for o in root_.children_recursive if o.type == "MESH"]
        out = []
        looks = [("s0", 0, 1, dict(wear=0.8, grime=0.65, dust=0.55)),
                 ("s2", 2, 1, dict(wear=0.7, grime=0.5, dust=0.45)),
                 ("s4", 4, 1, dict(wear=0.6, grime=0.35, dust=0.15)),
                 ("s6", 6, 1, dict(wear=0.5, grime=0.25, dust=0.1)),
                 ("t2", 6, 2, dict(wear=0.05, grime=0.08, dust=0.05, livery="#4f6f84"))]
        for tag, st, tier, kw in looks:
            for o in meshes:
                o.hide_render = not shown(o, st, tier)
            with hdlib.preview(meshes, mats, meta["hd_out"], **kw):
                out.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"saw_bench_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
        return out
    meta["renders"] = shots
    return r, meta


def _chain(o):
    while o is not None:
        yield o
        o = o.parent
