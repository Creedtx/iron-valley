"""Generator Mk II, HD (build 0.49): the works' second generating set, bought at Level 2, with the Mk III booster set
that joins it at Level 4. It replaces level2.py's l2_gen_mk2 (a green box turned end-on to the camera) and the boxes
the game used to stack beside it for the Mk III.

The Mk II is a 1973 sound-attenuated set: a four-cylinder water-cooled diesel and a 20 kVA brushless alternator in a
steel canopy on a base frame that is also its fuel tank. It stands on the old generator's plinth with its long side,
doors and control panel to the camera (Blender X right, -Y the front towards the camera, Z up; the plinth top is
z 0). Engine and radiator at the west end: the radiator blows up through a grille in the roof, where the fan can be
seen turning. Alternator and control panel at the east end. Exhaust: a silencer on the roof, the tail pipe up from
its east end. Fuel filler, gauge and the output terminal box on the base frame's front lip.

The Mk III booster is a small air-cooled two-cylinder set (blue) that runs in parallel with the Mk II. It stands at
the plinth's east end, end-on: the flywheel fan behind its round guard faces the camera, its alternator behind, the
stack at the back. Its cable runs to the Mk II's east end.

Upgrade stages follow three of the game's upgrade lines (every child goes with its parent):
  sN_ / xN_   Generator Mk II, steps 1-7 (step 1 is the purchase; each later step is 2 kW more)
          2   turbocharged: a cyclone pre-cleaner on the roof for the air intake
          3   a residential silencer in place of the plain industrial one
          4   a bigger radiator: a raised discharge hood over the roof grille (the fan still shows through it)
          5   an automatic-start control module in place of the meters, an AUTO START warning plate
          6   a heavier output: a bigger terminal box with an isolator
          7   acoustic hoods over the door louvres
  bN_ / xbN_  Generator Mk III (the booster), steps 1-5
          1   the booster set, its cable to the Mk II, its fuel hose from the Mk II's base tank
          2   a turbocharger and a dry air cleaner in place of the small oil-bath one
          3   a synchronising panel over the fan (synchroscope, lamps, voltmeter, breaker)
          4   its own galvanised day tank on a frame over the alternator, in place of the hose
          5   a residential silencer on its stack
  fN_         Fuel saver: 1 a water separator with a glass bowl; 2 a governor speed controller on the middle door
              (it holds the speed on the load with less fuel); 3 a fuel flow meter on the base lip

Anchors: fix_spot (where the fitter stands, before the engine doors), filler_spot (before the filler cap),
smoke and smoke2 (the two exhaust outlets), feed_spot (the output gland), alt_spot (the terminal box, where a
failing alternator sparks), beacon_spot (the roof, where the game stands its status beacon), issue_anchor.
Moving: gen2_fan (an empty on the radiator fan's hub; it turns about Z), gen3_fan (the booster's fan, about Y),
gen2_lamp (the running lamp on the panel door).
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

GRN, GRN_D = "#3e6b45", "#2f4f35"   # the Mk II's green (level2.py's), and its trim
BL, BL_D = "#2f5d8a", "#24486b"     # the Mk III booster's blue
SKID = "#2b2f2c"                     # base frames
SD, GM, ST, CH = "steel_dark", "gunmetal", "steel", "chrome"
GALV = "#9ea5a8"
PANEL = "#4d5650"                    # switchgear grey-green
COPPER = "#b87333"
HOSE = "#1e1f21"
YEL = "#e8b21f"

# the Mk II: base frame (its fuel tank), canopy, the radiator's opening in the roof, doors
SX0, SX1, SY0, SY1, SZ1 = -1.30, 0.50, -0.56, 0.50, 0.26
KX0, KX1, KY0, KY1, KZ0, KZT, KZ1 = -1.27, 0.47, -0.45, 0.45, 0.26, 1.30, 1.38   # canopy body to KZT, roof cap to KZ1
OX0, OX1, OY0, OY1 = -1.20, -0.62, -0.35, 0.35
FAN = (-0.91, 0.0, 1.335)
DOORS = ((-1.22, -0.64), (-0.60, -0.02), (0.02, 0.42))
DZ0, DZ1 = 0.32, 1.28
DY = KY0 - 0.01                      # the doors' outer face
EXO = (0.16, 0.16, 1.96)             # the Mk II's exhaust outlet (both silencers)
TB = (0.30, SY0)                     # output terminal box on the base lip (x, front face y)
# the booster
BX0, BX1, BY0, BY1 = 0.62, 1.32, -0.30, 0.95
BCX, BCZ = 0.97, 0.42                # its crankshaft (x, z); it runs along Y
EX3 = (1.24, 0.88, 1.92)             # the booster's exhaust outlet


def stage_of(name):
    """(kind, N) for a staged name: kind one of s, x, b, xb, f, xf; else (None, 0)"""
    m = re.match(r"^(xb|xf|b|f|s|x)(\d)_", name)
    return (m.group(1), int(m.group(2))) if m else (None, 0)


def shown(o, mk2, mk3, fuel):
    while o is not None:
        k, n = stage_of(o.name)
        lv = {"s": mk2, "x": mk2, "b": mk3, "xb": mk3, "f": fuel, "xf": fuel}.get(k)
        if k and ((k in ("s", "b", "f") and lv < n) or (k in ("x", "xb", "xf") and lv >= n)):
            return False
        o = o.parent
    return True


def _chain(o):
    while o is not None:
        yield o
        o = o.parent


def louvres(p, x0, x1, z0, z1, y, color, n=7):
    """a louvred inlet in a door: a dark opening and slats sloping down and out"""
    w = x1 - x0
    p.box(((x0 + x1) / 2, y + 0.003, (z0 + z1) / 2), (w, 0.004, z1 - z0), "black", PAINT)
    for i in range(n):
        z = z0 + (i + 0.5) * (z1 - z0) / n
        p.box(((x0 + x1) / 2, y - 0.012, z), (w, 0.04, 0.005), color, PAINT, rot=(38, 0, 0))
    for s in (x0, x1):
        p.box((s, y - 0.012, (z0 + z1) / 2), (0.012, 0.03, z1 - z0), color, PAINT)


def gauge_face(p, c, r, needle_deg, face="cream"):
    """a small round gauge on a front face: bezel, dial, needle"""
    x, y, z = c
    p.cyl((x, y, z), r, 0.02, "black", METAL, axis="Y", segs=14)
    p.cyl((x, y - 0.011, z), r * 0.82, 0.002, face, PAINT, axis="Y", segs=14, smooth=False)
    p.box((x, y - 0.013, z + r * 0.3), (0.003, 0.002, r * 0.6), "black", PAINT, rot=(0, needle_deg, 0))


def build(mats):
    r = root("generator_mk2_hd")
    tmp = tempfile.mkdtemp(prefix="iv_dec_")
    sheet_path = os.path.join(tmp, "generator_mk2_hd_decals.png")
    UV = DEC.sheet(sheet_path, seed=17, text={
        "maker_name": ("VALLEY MACHINE CO.", "GENERATING SETS"),
        "maker": ("MK II   20 kVA   1500 R.P.M.", "No. 7342          1973"),
        "rating": ("ALTERNATOR  20 kVA  0.8 P.F.", "415/240 V  3 PH  50 Hz", "1500 rpm   BRUSHLESS", "No. 73-2210"),
        "danger": ("THIS SET MAY START", "WITHOUT WARNING"),
        "number": "MK II",
        "number_bg": (GRN, GRN_D),
        "gauge": ("VOLTS", 500, 0.9, 0.83),
        "ammeter": ("AMPS", 60, 0.8, 0.5),
        "air": ("#b3261e", "#f2ede0", "DIESEL"),
        "hv": ("DANGER", "415 VOLTS"),
    })
    sheet = bpy.data.images.load(sheet_path)
    b = HDPart("generator_mk2_body", seed=101)

    # ================================================================================= Mk II: base frame and fuel tank
    cx, cy = (SX0 + SX1) / 2, (SY0 + SY1) / 2
    b.box((cx, cy, SZ1 / 2), (SX1 - SX0, SY1 - SY0, SZ1), SKID, PAINT)
    for z in (0.02, 0.24):                                                                            # channel flanges
        b.box((cx, SY0 - 0.006, z), (SX1 - SX0 + 0.004, 0.012, 0.04), SKID, PAINT)
    for x in (-0.78, 0.02):                                                                           # fork pockets
        b.box((x, SY0 - 0.004, 0.125), (0.2, 0.006, 0.075), "black", PAINT)
        for dz in (-0.05, 0.05):
            b.box((x, SY0 - 0.012, 0.125 + dz), (0.24, 0.016, 0.022), SKID, PAINT)
        for dx in (-0.11, 0.11):
            b.box((x + dx, SY0 - 0.012, 0.125), (0.022, 0.016, 0.12), SKID, PAINT)
    b.cyl((-1.16, -0.505, 0.29), 0.032, 0.06, SKID, PAINT, segs=12)                                  # filler neck
    b.cyl((-1.16, -0.505, 0.325), 0.042, 0.02, SD, METAL, segs=14)                                   # locking cap
    b.box((-1.11, -0.505, 0.325), (0.02, 0.012, 0.032), "brass", METAL)
    b.tube([(-1.16, -0.465, 0.33), (-1.2, -0.45, 0.31), (-1.22, -0.45, 0.33)], 0.003, ST, METAL, segs=4)   # its chain
    gauge_face(b, (-0.45, SY0 - 0.01, 0.135), 0.042, 30)                                              # fuel gauge
    b.cyl((-1.22, SY0 - 0.01, 0.045), 0.016, 0.02, "brass", METAL, axis="Y", segs=8)                # drain plug
    for x in (SX0 + 0.06, SX1 - 0.06):                                                                # holding-down bolts
        for y in (SY0 + 0.05, SY1 - 0.05):
            b.bolt((x, y, SZ1), axis="Z", size=0.02, sign=1)

    # ================================================================================= the canopy
    b.box(((KX0 + KX1) / 2, 0, (KZ0 + KZT) / 2), (KX1 - KX0, KY1 - KY0, KZT - KZ0), GRN, PAINT)
    # roof cap with a drip edge, round the radiator's opening; inside the opening it is dark
    rz, rh = (KZT + KZ1) / 2, KZ1 - KZT
    b.box(((KX0 - 0.02 + OX0) / 2, 0, rz), (OX0 - KX0 + 0.02, KY1 - KY0 + 0.04, rh), GRN, PAINT)
    b.box(((OX1 + KX1 + 0.02) / 2, 0, rz), (KX1 + 0.02 - OX1, KY1 - KY0 + 0.04, rh), GRN, PAINT)
    for y0, y1 in ((KY0 - 0.02, OY0), (OY1, KY1 + 0.02)):
        b.box(((OX0 + OX1) / 2, (y0 + y1) / 2, rz), (OX1 - OX0, y1 - y0, rh), GRN, PAINT)
    b.box(((OX0 + OX1) / 2, 0, KZT + 0.002), (OX1 - OX0, OY1 - OY0, 0.004), "black", PAINT)
    b.ring((FAN[0], FAN[1], KZT + 0.03), 0.275, 0.262, 0.06, SD, METAL, axis="Z", segs=28)              # fan cowl ring
    b.box((FAN[0], FAN[1], KZT + 0.006), (0.08, 0.66, 0.012), SD, METAL)                              # fan bearing bar
    # lifting point
    b.box((-0.42, -0.14, KZ1 + 0.005), (0.16, 0.12, 0.01), GRN, PAINT)
    b.ring((-0.42, -0.14, KZ1 + 0.05), 0.045, 0.028, 0.02, SD, METAL, axis="X", segs=12)
    b.box((-0.42, -0.14, KZ1 + 0.02), (0.05, 0.02, 0.03), SD, METAL)
    # the exhaust comes up through the roof in a rain collar
    b.cyl((-0.45, 0.16, KZ1 + 0.02), 0.075, 0.04, GRN, PAINT, segs=16)
    b.cyl((-0.45, 0.16, KZ1 + 0.06), 0.04, 0.05, SD, METAL, segs=12)

    # doors: panels proud of the canopy, dark seams, hinges, locking handles; louvres in the two engine doors
    for i, (x0, x1) in enumerate(DOORS):
        b.box(((x0 + x1) / 2, KY0 - 0.005, (DZ0 + DZ1) / 2), (x1 - x0, 0.01, DZ1 - DZ0), GRN, PAINT)
        for z in (DZ0 + 0.16, DZ1 - 0.16):
            b.cyl((x0 + 0.012, DY - 0.006, z), 0.011, 0.07, SD, METAL, segs=8)
        b.box((x1 - 0.045, DY - 0.004, 0.8), (0.035, 0.008, 0.1), CH, METAL)
        b.box((x1 - 0.045, DY - 0.016, 0.8), (0.016, 0.02, 0.016), CH, METAL)
        b.box((x1 - 0.045, DY - 0.026, 0.79), (0.012, 0.01, 0.06), CH, METAL)
        if i < 2:
            louvres(b, x0 + 0.06, x1 - 0.06, 0.62, 1.0, DY, GRN)
    for x in (-0.62, 0.0, KX0 + 0.02, KX1 - 0.02):                                                   # seams
        b.box((x, DY + 0.003, (DZ0 + DZ1) / 2), (0.012, 0.006, DZ1 - DZ0), GRN_D, PAINT)
    for z in (DZ0 - 0.012, DZ1 + 0.012):
        b.box(((KX0 + KX1) / 2, DY + 0.003, z), (KX1 - KX0, 0.006, 0.012), GRN_D, PAINT)
    # the panel door: a window onto the control panel, the key switch, the emergency stop
    wx0, wx1, wz0, wz1 = 0.07, 0.37, 0.78, 1.2
    for x in (wx0, wx1):
        b.box((x, DY - 0.006, (wz0 + wz1) / 2), (0.022, 0.012, wz1 - wz0 + 0.022), "black", PAINT)
    for z in (wz0, wz1):
        b.box(((wx0 + wx1) / 2, DY - 0.006, z), (wx1 - wx0 + 0.022, 0.012, 0.022), "black", PAINT)
    b.box(((wx0 + wx1) / 2, DY - 0.001, (wz0 + wz1) / 2), (wx1 - wx0, 0.002, wz1 - wz0), "#1c1e1f", PAINT)   # panel face
    b.cyl((0.12, DY - 0.008, 0.64), 0.026, 0.016, "black", METAL, axis="Y", segs=14)                   # key switch
    b.box((0.12, DY - 0.022, 0.64), (0.008, 0.012, 0.03), CH, METAL, rot=(0, 30, 0))
    b.cyl((0.32, DY - 0.004, 0.64), 0.045, 0.008, YEL, PAINT, axis="Y", segs=18)                        # emergency stop
    b.cyl((0.32, DY - 0.016, 0.64), 0.016, 0.02, "black", METAL, axis="Y", segs=10)
    b.sphere((0.32, DY - 0.03, 0.64), 0.03, "red", PAINT, segs=(12, 6), scale=(1, 0.55, 1))
    b.box((0.36, DY - 0.006, 1.245), (0.05, 0.01, 0.05), "black", METAL)                              # lamp holder

    b.to_object(mats, parent=r)

    # output terminal box on the base lip (x6: the original; s6 adds a bigger one round it)
    p = HDPart("x6_tbox", seed=102)
    p.box((TB[0], TB[1] - 0.04, 0.15), (0.16, 0.08, 0.16), PANEL, PAINT)
    p.box((TB[0], TB[1] - 0.082, 0.15), (0.14, 0.006, 0.14), PANEL, PAINT)
    for dx in (-0.055, 0.055):
        for dz in (-0.055, 0.055):
            p.bolt((TB[0] + dx, TB[1] - 0.085, 0.15 + dz), axis="Y", size=0.01, sign=-1)
    p.cyl((TB[0], TB[1] - 0.04, 0.055), 0.022, 0.03, "brass", METAL, segs=10)
    p.to_object(mats, parent=r)
    p = HDPart("s6_tbox", seed=103)
    p.box((TB[0] - 0.02, TB[1] - 0.06, 0.16), (0.26, 0.12, 0.2), PANEL, PAINT)
    p.box((TB[0] - 0.02, TB[1] - 0.122, 0.16), (0.24, 0.006, 0.18), PANEL, PAINT)
    for dx in (-0.1, 0.1):
        for dz in (-0.075, 0.075):
            p.bolt((TB[0] - 0.02 + dx, TB[1] - 0.125, 0.16 + dz), axis="Y", size=0.011, sign=-1)
    p.box((TB[0] + 0.15, TB[1] - 0.05, 0.2), (0.08, 0.1, 0.12), PANEL, PAINT)                         # isolator
    p.cyl((TB[0] + 0.15, TB[1] - 0.105, 0.205), 0.03, 0.01, YEL, PAINT, axis="Y", segs=14)
    p.box((TB[0] + 0.15, TB[1] - 0.115, 0.205), (0.05, 0.012, 0.014), "red", PAINT, rot=(0, 35, 0))
    p.cyl((TB[0], TB[1] - 0.04, 0.05), 0.03, 0.03, "brass", METAL, segs=12)                           # armoured gland
    p.ring((TB[0], TB[1] - 0.04, 0.04), 0.034, 0.024, 0.012, "brass", METAL, axis="Z", segs=12)
    p.to_object(mats, parent=r)

    # ================================================================================= Mk II stages on the roof
    ex, ey, ez = EXO
    p = HDPart("x3_exh", seed=104)                                                                    # industrial silencer
    p.tube([(-0.45, 0.16, KZ1 + 0.08), (-0.45, 0.16, 1.48), (-0.41, 0.16, 1.52), (-0.36, 0.16, 1.52)], 0.035, "#3a3a3a", METAL, segs=10)
    p.cyl((-0.08, 0.16, 1.52), 0.085, 0.56, "#3a3a3a", METAL, axis="X", segs=16)
    for x in (-0.36, 0.2):
        p.cyl((x, 0.16, 1.52), 0.06, 0.03, "#3a3a3a", METAL, axis="X", segs=14)
    for x in (-0.26, 0.1):                                                                            # saddles
        p.box((x, 0.16, (KZ1 + 1.44) / 2), (0.03, 0.12, 1.44 - KZ1), SD, METAL)
        p.ring((x, 0.16, 1.52), 0.09, 0.085, 0.03, SD, METAL, axis="X", segs=16)
    p.cyl((ex, ey, (1.6 + ez) / 2), 0.032, ez - 1.6, "#3a3a3a", METAL, segs=10)
    p.cyl((ex, ey + 0.035, ez - 0.01), 0.006, 0.03, SD, METAL, axis="X", segs=6)
    p.cyl((ex, ey + 0.003, ez + 0.012), 0.04, 0.006, "#3a3a3a", METAL, segs=12, rot=(-22, 0, 0))     # rain flap
    p.to_object(mats, parent=r)
    p = HDPart("s3_exh", seed=105)                                                                    # residential silencer
    p.tube([(-0.45, 0.16, KZ1 + 0.08), (-0.45, 0.16, 1.5), (-0.42, 0.16, 1.56)], 0.035, "#3a3a3a", METAL, segs=10)
    p.cyl((-0.06, 0.16, 1.58), 0.14, 0.64, "#2e2e2e", METAL, axis="X", segs=22)
    for x, s in ((-0.4, -1), (0.28, 1)):
        p.cyl((x + s * 0.02, 0.16, 1.58), 0.1, 0.04, "#2e2e2e", METAL, axis="X", segs=20, radius2=0.14)
    for x in (-0.24, 0.12):
        p.box((x, 0.16, (KZ1 + 1.46) / 2), (0.04, 0.24, 1.46 - KZ1), SD, METAL)
        p.ring((x, 0.16, 1.58), 0.146, 0.138, 0.035, SD, METAL, axis="X", segs=22)
    p.cyl((ex, ey, (1.7 + ez) / 2), 0.036, ez - 1.7, "#2e2e2e", METAL, segs=12)
    p.cyl((ex, ey + 0.04, ez - 0.012), 0.007, 0.03, SD, METAL, axis="X", segs=6)
    p.cyl((ex, ey + 0.005, ez + 0.014), 0.048, 0.008, "#2e2e2e", METAL, segs=14, rot=(-28, 0, 0))
    p.to_object(mats, parent=r)

    p = HDPart("s2_air", seed=106)                                                                    # cyclone pre-cleaner
    p.cyl((-0.15, -0.2, KZ1 + 0.015), 0.06, 0.03, GRN, PAINT, segs=14)
    p.cyl((-0.15, -0.2, 1.5), 0.04, 0.22, "#3a3a3a", METAL, segs=12)
    p.cyl((-0.15, -0.2, 1.65), 0.075, 0.09, "#b9b29a", METAL, segs=18)                                # the dust bowl
    p.cyl((-0.15, -0.2, 1.72), 0.085, 0.05, "black", PAINT, segs=18, radius2=0.05)
    p.cyl((-0.15, -0.2, 1.755), 0.02, 0.02, CH, METAL, segs=8)
    for k in range(6):                                                                                # vanes
        a = k / 6 * math.tau
        p.box((-0.15 + math.cos(a) * 0.07, -0.2 + math.sin(a) * 0.07, 1.68), (0.03, 0.006, 0.03), "black", PAINT, rot=(0, 0, math.degrees(a) + 30))
    p.to_object(mats, parent=r)

    fx, fy = FAN[0], FAN[1]
    p = HDPart("x4_grille", seed=107)                                                                 # flat roof grille
    nb = 13
    for i in range(nb + 1):
        x = OX0 + 0.01 + i * (OX1 - OX0 - 0.02) / nb
        p.box((x, 0, KZ1 - 0.004), (0.008, OY1 - OY0, 0.012), SD, METAL)
    for y in (OY0 + 0.01, 0, OY1 - 0.01):
        p.box(((OX0 + OX1) / 2, y, KZ1 - 0.008), (OX1 - OX0, 0.012, 0.016), SD, METAL)
    p.to_object(mats, parent=r)
    p = HDPart("s4_hood", seed=108)                                                                   # raised discharge hood
    hz0, hz1, t = KZ1, 1.62, 0.015
    for y in (OY0 - 0.03, OY1 + 0.03):
        p.box(((OX0 + OX1) / 2, y, (hz0 + hz1) / 2), (OX1 - OX0 + 0.06 + t, t, hz1 - hz0), GRN, PAINT)
    for x in (OX0 - 0.03, OX1 + 0.03):
        p.box((x, 0, (hz0 + hz1) / 2), (t, OY1 - OY0 + 0.06, hz1 - hz0), GRN, PAINT)
    for y in (OY0 - 0.03, OY1 + 0.03):                                                                # lip round the open top
        p.box(((OX0 + OX1) / 2, y, hz1), (OX1 - OX0 + 0.1, 0.04, 0.02), GRN_D, PAINT)
    for x in (OX0 - 0.03, OX1 + 0.03):
        p.box((x, 0, hz1), (0.04, OY1 - OY0 + 0.1, 0.02), GRN_D, PAINT)
    for i in range(nb + 1):
        x = OX0 + i * (OX1 - OX0) / nb
        p.box((x, 0, hz1 + 0.012), (0.008, OY1 - OY0 + 0.04, 0.012), SD, METAL)
    louvres(p, OX0 + 0.02, OX1 - 0.02, hz0 + 0.04, hz1 - 0.04, OY0 - 0.03 - t / 2, GRN, n=4)
    p.to_object(mats, parent=r)

    # ================================================================================= Mk II panel stages
    p = HDPart("x5_meters", seed=110)                                                                 # the analogue panel
    for c in ((0.15, 1.06), (0.29, 1.06)):
        p.box((c[0], DY - 0.002, c[1]), (0.11, 0.01, 0.11), "black", METAL)
    gauge_face(p, (0.15, DY + 0.002, 0.88), 0.035, -25)                                               # frequency
    p.box((0.29, DY - 0.002, 0.88), (0.08, 0.012, 0.04), "black", METAL)                              # hour meter
    p.box((0.29, DY - 0.009, 0.88), (0.055, 0.002, 0.018), "cream", PAINT)
    for x in (0.12, 0.18):
        p.box((x, DY + 0.0, 0.81), (0.03, 0.01, 0.018), "black", METAL)
    p.to_object(mats, parent=r)
    p = HDPart("s5_module", seed=111)                                                                 # auto-start module
    p.box((0.22, DY - 0.004, 1.0), (0.24, 0.016, 0.3), "#1f2326", METAL)
    p.box((0.22, DY - 0.013, 1.08), (0.16, 0.003, 0.07), "#5d7a52", PAINT)                            # its display
    for i, col in enumerate(("red", "#f2ede0", "#2e7d32", "#2e7d32")):
        p.cyl((0.15 + i * 0.047, DY - 0.014, 0.96), 0.014, 0.008, col, PAINT, axis="Y", segs=10)
    for i in range(3):
        p.sphere((0.16 + i * 0.03, DY - 0.013, 0.9), 0.007, "#3dff5a" if i == 0 else "#2c2f33", PAINT, segs=(8, 4), scale=(1, 0.5, 1))
    p.to_object(mats, parent=r)

    p = HDPart("s7_hoods", seed=112)                                                                  # acoustic hoods
    for x0, x1 in DOORS[:2]:
        p.prism([(DY, 1.06), (DY - 0.1, 1.0), (DY - 0.1, 0.6), (DY, 0.6)], x1 - x0 - 0.08, GRN, PAINT, plane="YZ",
                center=((x0 + x1) / 2, 0, 0))
        p.box(((x0 + x1) / 2, DY - 0.05, 0.595), (x1 - x0 - 0.1, 0.09, 0.004), "black", PAINT)
        for s in (x0 + 0.06, x1 - 0.06):
            for z in (0.66, 0.98):
                p.bolt((s, DY - 0.1, z), axis="Y", size=0.01, sign=-1)
    p.to_object(mats, parent=r)

    # ================================================================================= fuel saver on the base lip
    p = HDPart("f1_sep", seed=113)                                                                    # water separator
    hx = -1.06
    p.box((hx, KY0 - 0.025, 0.46), (0.07, 0.05, 0.05), SD, METAL)
    p.box((hx, KY0 - 0.006, 0.46), (0.1, 0.012, 0.07), SD, METAL)
    p.cyl((hx, KY0 - 0.03, 0.39), 0.03, 0.09, "glass", METAL, segs=14)
    p.cyl((hx, KY0 - 0.03, 0.365), 0.031, 0.04, "#c9a24a", PAINT, segs=14)                           # diesel in the bowl
    p.cyl((hx, KY0 - 0.03, 0.335), 0.012, 0.02, "brass", METAL, segs=8)
    p.tube([(hx - 0.03, KY0 - 0.025, 0.47), (hx - 0.07, KY0 - 0.03, 0.47), (hx - 0.07, KY0 - 0.04, SZ1)], 0.006, COPPER, METAL, segs=5)
    p.tube([(hx + 0.03, KY0 - 0.025, 0.47), (hx + 0.07, KY0 - 0.02, 0.5), (hx + 0.07, KY0 - 0.002, 0.55)], 0.006, COPPER, METAL, segs=5)
    p.to_object(mats, parent=r)
    p = HDPart("f2_gov", seed=115)                                                                    # governor speed controller
    gx, gy, gz = -0.15, DY - 0.03, 0.45                                                               # on the middle door, under its louvres
    p.box((gx, gy, gz), (0.15, 0.05, 0.13), PANEL, PAINT, bevel=0.004)
    p.box((gx, gy - 0.026, gz + 0.048), (0.13, 0.003, 0.004), "black", PAINT)                         # lid seam
    p.cyl((gx - 0.035, gy - 0.03, gz - 0.01), 0.02, 0.016, "black", METAL, axis="Y", segs=14)         # speed trim knob
    p.box((gx - 0.035, gy - 0.039, gz - 0.002), (0.004, 0.003, 0.014), "cream", PAINT)
    p.cyl((gx + 0.035, gy - 0.029, gz + 0.012), 0.011, 0.012, "#e8ab2c", PAINT, axis="Y", segs=10)   # governing lamp (amber)
    p.cyl((gx + 0.035, gy - 0.029, gz - 0.025), 0.011, 0.012, "#2e9e4a", PAINT, axis="Y", segs=10)   # supply lamp (green)
    for sx in (-0.062, 0.062):
        for sz in (-0.052, 0.052):
            p.bolt((gx + sx, gy - 0.026, gz + sz), axis="Y", size=0.008, sign=-1)
    p.tube([(gx + 0.05, gy + 0.005, gz - 0.065), (gx + 0.05, gy + 0.005, 0.33), (gx + 0.05, KY0 - 0.045, 0.3),
            (gx + 0.05, KY0 - 0.045, SZ1)], 0.008, HOSE, PAINT, segs=6)                              # conduit down into the set
    p.to_object(mats, parent=r)
    p = HDPart("f3_meter", seed=114)                                                                  # fuel flow meter
    mx = -0.66
    p.box((mx, -0.5, SZ1 + 0.05), (0.1, 0.07, 0.1), "#2c2f33", METAL)
    gauge_face(p, (mx, -0.545, SZ1 + 0.06), 0.032, 40)
    p.tube([(mx - 0.05, -0.49, SZ1 + 0.04), (mx - 0.1, -0.48, SZ1 + 0.03), (mx - 0.12, -0.47, SZ1)], 0.006, COPPER, METAL, segs=5)
    p.to_object(mats, parent=r)

    # ================================================================================= the Mk III booster
    # everything of the booster hangs under one empty, so the whole set (its xbN_ parts too) waits for step 1
    bo = anchor("b1_booster", (0, 0, 0), r)
    q = HDPart("booster_set", seed=120)
    for x in (BX0 + 0.04, BX1 - 0.04):                                                                # skid channels
        q.channel((x, BY0, 0.045), (x, BY1, 0.045), 0.09, 0.06, 0.007, SKID, PAINT, open_dir=(1, -1 if x < BCX else 1))
    for y in (BY0 + 0.04, 0.34, BY1 - 0.04):
        q.box((BCX, y, 0.045), (BX1 - BX0 - 0.1, 0.04, 0.08), SKID, PAINT)
    # crankcase and sump, two finned cylinders, heads, the cooling duct over them
    q.box((BCX, 0.1, 0.13), (0.32, 0.46, 0.08), BL_D, PAINT)
    q.box((BCX, 0.1, 0.33), (0.3, 0.44, 0.34), BL, PAINT)
    for y in (0.0, 0.2):
        q.cyl((BCX, y, 0.6), 0.075, 0.24, GM, METAL, segs=16)
        for k in range(7):
            q.ring((BCX, y, 0.5 + k * 0.032), 0.1, 0.07, 0.008, GM, METAL, axis="Z", segs=16)
        q.box((BCX, y, 0.76), (0.2, 0.18, 0.07), BL, PAINT)
        q.box((BCX, y, 0.815), (0.14, 0.13, 0.04), BL_D, PAINT, bevel=0.01)
        q.cyl((BCX - 0.11, y - 0.03, 0.75), 0.014, 0.08, ST, METAL, segs=8, rot=(0, -35, 0))          # injector
    q.box((BCX, 0.1, 0.86), (0.26, 0.5, 0.012), BL, PAINT)                                              # duct top
    q.box((BCX - 0.135, 0.1, 0.68), (0.012, 0.5, 0.36), BL, PAINT)                                      # duct side (left)
    # flywheel fan housing at the front, its round guard
    q.cyl((BCX, -0.16, BCZ), 0.215, 0.1, BL, PAINT, axis="Y", segs=28)
    q.ring((BCX, -0.215, BCZ), 0.215, 0.19, 0.012, BL_D, PAINT, axis="Y", segs=28)
    q.box((BCX, -0.15, BCZ + 0.27), (0.2, 0.12, 0.12), BL, PAINT)                                        # into the duct
    q.cyl((BCX, -0.213, BCZ), 0.188, 0.004, "#141414", PAINT, axis="Y", segs=24)                         # dark inside
    for rr in (0.2, 0.14, 0.08):
        q.ring((BCX, -0.28, BCZ), rr, rr - 0.007, 0.006, SD, METAL, axis="Y", segs=24)
    for k in range(4):
        a = k / 4 * math.tau + math.pi / 4
        q.beam((BCX + math.cos(a) * 0.03, -0.28, BCZ + math.sin(a) * 0.03), (BCX + math.cos(a) * 0.2, -0.28, BCZ + math.sin(a) * 0.2), 0.008, SD)
        q.beam((BCX + math.cos(a) * 0.2, -0.28, BCZ + math.sin(a) * 0.2), (BCX + math.cos(a) * 0.2, -0.215, BCZ + math.sin(a) * 0.2), 0.008, SD)
    q.cyl((BCX, -0.28, BCZ), 0.032, 0.01, SD, METAL, axis="Y", segs=12)
    # fuel pump and governor on the left, starter on the right, dipstick, oil filler
    q.box((BCX - 0.17, 0.08, 0.36), (0.05, 0.14, 0.1), "#2c2f33", METAL)
    for y in (0.0, 0.2):
        q.tube([(BCX - 0.17, y * 0.4 + 0.05, 0.42), (BCX - 0.2, y, 0.6), (BCX - 0.12, y - 0.03, 0.74)], 0.004, ST, METAL, segs=5)
    q.cyl((BCX + 0.19, 0.12, 0.24), 0.05, 0.16, "black", METAL, axis="Y", segs=14)
    q.cyl((BCX + 0.06, 0.3, 0.52), 0.022, 0.03, "#c9a24a", PAINT, segs=10)
    # exhaust manifold on the right and the pipe back to the stack's riser
    q.tube([(BCX + 0.1, 0.0, 0.74), (BCX + 0.17, 0.0, 0.72), (BCX + 0.17, 0.2, 0.72), (BCX + 0.1, 0.2, 0.74)], 0.025, "#4a4440", METAL, segs=8)
    q.tube([(BCX + 0.17, 0.2, 0.72), (BCX + 0.22, 0.5, 0.7), (EX3[0], EX3[1] - 0.04, 0.68), (EX3[0], EX3[1], 0.72), (EX3[0], EX3[1], 0.8)], 0.03, "#4a4440", METAL, segs=8)
    q.box((EX3[0], EX3[1] + 0.06, 0.45), (0.04, 0.04, 0.75), SD, METAL)                                  # stack stay
    # the alternator behind, its terminal box, the cable to the Mk II
    q.cyl((BCX, 0.62, BCZ), 0.19, 0.46, BL, PAINT, axis="Y", segs=24)
    for y in (0.4, 0.84):
        q.cyl((BCX, y, BCZ), 0.175, 0.04, BL_D, PAINT, axis="Y", segs=24)
    for k in range(8):
        a = k / 8 * math.tau
        q.box((BCX + math.cos(a) * 0.11, 0.862, BCZ + math.sin(a) * 0.11), (0.045, 0.006, 0.018), "#1b1b1b", METAL, rot=(0, -math.degrees(a), 0))
    for y in (0.5, 0.76):
        for s in (-1, 1):
            q.box((BCX + s * 0.15, y, 0.16), (0.07, 0.06, 0.14), BL_D, PAINT)
    q.box((BCX - 0.05, 0.62, BCZ + 0.24), (0.16, 0.14, 0.1), BL_D, PAINT)
    q.cyl((BCX - 0.135, 0.62, BCZ + 0.22), 0.02, 0.03, "brass", METAL, axis="X", segs=10)
    q.tube([(BCX - 0.155, 0.62, BCZ + 0.22), (0.72, 0.6, 0.5), (0.6, 0.45, 0.42), (KX1 + 0.02, 0.3, 0.42)], 0.018, "black", METAL, segs=8)
    q.cyl((KX1 + 0.012, 0.3, 0.42), 0.026, 0.024, "brass", METAL, axis="X", segs=10)
    q.ring((BCX, 0.62, BCZ + 0.2), 0.03, 0.018, 0.014, SD, METAL, axis="Y", segs=10)                     # lifting eye
    q.to_object(mats, parent=bo)

    p = HDPart("xb2_air", seed=121)                                                                   # small oil-bath cleaner
    p.tube([(BCX - 0.12, 0.1, 0.8), (BCX - 0.2, 0.1, 0.86), (BCX - 0.2, 0.1, 0.93)], 0.022, BL, PAINT, segs=8)
    p.cyl((BCX - 0.2, 0.1, 0.97), 0.06, 0.08, BL_D, PAINT, segs=16)
    p.cyl((BCX - 0.2, 0.1, 1.02), 0.066, 0.02, BL_D, PAINT, segs=16)
    p.to_object(mats, parent=bo)
    p = HDPart("b2_turbo", seed=122)                                                                  # turbo and dry cleaner
    tx, ty, tz = BCX + 0.2, 0.32, 0.86
    p.cyl((tx, ty, tz), 0.07, 0.06, "#6d6a66", METAL, axis="X", segs=16)                                 # turbine housing
    p.cyl((tx - 0.06, ty, tz), 0.06, 0.06, "#9a9690", METAL, axis="X", segs=16)                          # compressor
    p.tube([(BCX + 0.22, 0.38, 0.7), (tx, ty, tz - 0.06)], 0.025, "#4a4440", METAL, segs=8)
    p.tube([(tx - 0.09, ty, tz + 0.03), (BCX - 0.1, ty, 0.95), (BCX - 0.18, 0.15, 0.92), (BCX - 0.12, 0.1, 0.8)], 0.024, "black", PAINT, segs=8)
    p.tube([(tx - 0.06, ty + 0.06, tz), (BCX + 0.02, 0.55, 0.95), (BCX - 0.04, 0.62, 0.95)], 0.03, "black", PAINT, segs=8)
    p.cyl((BCX - 0.04, 0.74, 0.95), 0.08, 0.24, BL_D, PAINT, axis="Y", segs=18)                          # dry air cleaner
    p.cyl((BCX - 0.04, 0.87, 0.95), 0.07, 0.03, "black", PAINT, axis="Y", segs=16)
    for y in (0.66, 0.82):
        p.box((BCX - 0.04, y, BCZ + 0.39), (0.03, 0.02, 0.15), SD, METAL)
    p.to_object(mats, parent=bo)

    p = HDPart("b3_sync", seed=123)                                                                   # synchronising panel
    for x in (BX0 + 0.06, BX1 - 0.06):
        p.angle((x, BY0 - 0.02, 0.09), (x, BY0 - 0.02, 1.0), 0.035, 0.004, SD, METAL)
    sx0, sx1, sz0, sz1 = BX0 + 0.04, BX1 - 0.04, 0.72, 1.1
    sy = BY0 - 0.045
    p.box(((sx0 + sx1) / 2, sy + 0.03, (sz0 + sz1) / 2), (sx1 - sx0, 0.06, sz1 - sz0), PANEL, PAINT)
    p.box(((sx0 + sx1) / 2, sy - 0.003, (sz0 + sz1) / 2), (sx1 - sx0 - 0.02, 0.006, sz1 - sz0 - 0.02), PANEL, PAINT)
    p.box(((sx0 + sx1) / 2, sy + 0.03, sz1 + 0.015), (sx1 - sx0 + 0.02, 0.08, 0.02), PANEL, PAINT)
    p.cyl((sx0 + 0.13, sy - 0.01, 0.94), 0.075, 0.018, "black", METAL, axis="Y", segs=20)               # synchroscope
    p.cyl((sx0 + 0.13, sy - 0.02, 0.94), 0.063, 0.002, "cream", PAINT, axis="Y", segs=20, smooth=False)
    p.box((sx0 + 0.13, sy - 0.022, 0.965), (0.004, 0.002, 0.05), "black", PAINT, rot=(0, 25, 0))
    for i, col in enumerate(("#c0392b", "#2e9e4a")):                                                     # sync lamps
        p.cyl((sx0 + 0.3 + i * 0.07, sy - 0.006, 1.03), 0.022, 0.012, CH, METAL, axis="Y", segs=12)
        p.sphere((sx0 + 0.3 + i * 0.07, sy - 0.016, 1.03), 0.017, col, PAINT, segs=(10, 5), scale=(1, 0.6, 1))
    p.box((sx0 + 0.45, sy - 0.008, 0.92), (0.1, 0.012, 0.1), "black", METAL)                           # voltmeter bezel
    p.box((sx0 + 0.34, sy - 0.012, 0.8), (0.07, 0.016, 0.07), "black", METAL)                            # breaker
    p.box((sx0 + 0.34, sy - 0.03, 0.8), (0.016, 0.03, 0.05), "red", PAINT, rot=(0, -30, 0))
    p.tube([(sx1 - 0.05, BY0 + 0.0, sz0), (sx1 - 0.05, BY0 + 0.1, 0.6), (BCX + 0.1, 0.55, BCZ + 0.24)], 0.012, "black", METAL, segs=6)
    p.to_object(mats, parent=bo)

    p = HDPart("xb4_hose", seed=124)                                                                  # fuel from the Mk II
    p.tube([(SX1 - 0.04, 0.3, 0.2), (SX1 + 0.04, 0.32, 0.04), (BX0 + 0.06, 0.25, 0.06), (BCX - 0.17, 0.15, 0.2),
            (BCX - 0.17, 0.12, 0.33)], 0.009, HOSE, PAINT, segs=6)
    p.to_object(mats, parent=bo)
    p = HDPart("b4_tank", seed=125)                                                                   # its own day tank
    tcx = BCX - 0.03
    for y in (0.46, 0.76):
        for s in (-1, 1):
            p.angle((tcx + s * 0.18, y, 0.09), (tcx + s * 0.18, y, 1.06), 0.03, 0.004, SD, METAL)
        p.box((tcx, y, 1.07), (0.4, 0.03, 0.02), SD, METAL)
    p.box((tcx, 0.62, 1.2), (0.34, 0.36, 0.24), GALV, METAL)
    for y in (0.44, 0.8):
        p.box((tcx, y, 1.2), (0.35, 0.01, 0.25), GALV, METAL)
    p.cyl((tcx + 0.1, 0.7, 1.34), 0.035, 0.04, "brass", METAL, segs=12)
    p.tube([(tcx - 0.1, 0.76, 1.32), (tcx - 0.1, 0.76, 1.42), (tcx - 0.1, 0.7, 1.45)], 0.007, ST, METAL, segs=5)
    for z in (1.1, 1.3):
        p.box((BCX - 0.12, 0.425, z), (0.03, 0.02, 0.02), "brass", METAL)
    p.cyl((BCX - 0.12, 0.42, 1.2), 0.007, 0.2, "glass", METAL, segs=8)
    p.cyl((BCX - 0.12, 0.42, 1.17), 0.0075, 0.12, "#c9a24a", PAINT, segs=8)
    p.tube([(BCX - 0.15, 0.5, 1.08), (BCX - 0.2, 0.3, 0.6), (BCX - 0.17, 0.12, 0.38)], 0.005, COPPER, METAL, segs=6)
    p.to_object(mats, parent=bo)

    hx, hy, hz = EX3
    p = HDPart("xb5_stack", seed=126)                                                                 # plain stack
    p.cyl((hx, hy, (0.8 + hz) / 2), 0.03, hz - 0.8, "#4a4440", METAL, segs=10)
    p.ring((hx, hy, 1.5), 0.04, 0.03, 0.03, SD, METAL, axis="Z", segs=10)
    p.cyl((hx, hy + 0.035, hz - 0.01), 0.006, 0.03, SD, METAL, axis="X", segs=6)
    p.cyl((hx, hy + 0.003, hz + 0.012), 0.038, 0.006, "#4a4440", METAL, segs=12, rot=(-22, 0, 0))
    p.to_object(mats, parent=bo)
    p = HDPart("b5_stack", seed=127)                                                                  # with a silencer
    p.cyl((hx, hy, 0.88), 0.03, 0.16, "#3a3a3a", METAL, segs=10)
    p.cyl((hx, hy, 0.98), 0.1, 0.04, "#2e2e2e", METAL, segs=18, radius2=0.03)
    p.cyl((hx, hy, 1.24), 0.1, 0.48, "#2e2e2e", METAL, segs=18)
    p.cyl((hx, hy, 1.5), 0.03, 0.04, "#2e2e2e", METAL, segs=18, radius2=0.1)
    for z in (1.08, 1.4):
        p.ring((hx, hy, z), 0.106, 0.098, 0.02, SD, METAL, axis="Z", segs=18)
    p.cyl((hx, hy, (1.52 + hz) / 2), 0.032, hz - 1.52, "#2e2e2e", METAL, segs=10)
    p.cyl((hx, hy + 0.04, hz - 0.012), 0.007, 0.03, SD, METAL, axis="X", segs=6)
    p.cyl((hx, hy + 0.004, hz + 0.014), 0.044, 0.008, "#2e2e2e", METAL, segs=12, rot=(-28, 0, 0))
    p.to_object(mats, parent=bo)

    # ================================================================================= moving parts
    # fans turn about their hubs: an empty on the hub with the blades as its child (the exporter moves a mesh node's
    # origin to suit its quantisation grid; an empty's origin stays)
    piv = anchor("gen2_fan", FAN, r)
    f = HDPart("gen2_fan_blades", seed=130)
    f.cyl((0, 0, 0), 0.05, 0.045, SD, METAL, segs=14)
    for k in range(6):
        a = k / 6 * math.tau
        f.box((math.cos(a) * 0.15, math.sin(a) * 0.15, 0), (0.2, 0.075, 0.005), "#c9a227", PAINT, rot=(28, 0, math.degrees(a)))
    f.to_object(mats, parent=piv)
    piv3 = anchor("gen3_fan", (BCX, -0.245, BCZ), bo)
    f = HDPart("gen3_fan_blades", seed=131)
    f.cyl((0, 0, 0), 0.04, 0.03, SD, METAL, axis="Y", segs=12)
    for k in range(8):
        a = k / 8 * math.tau
        f.box((math.cos(a) * 0.11, 0, math.sin(a) * 0.11), (0.14, 0.005, 0.05), "#8d939a", METAL, rot=(30, -math.degrees(a), 0))
    f.to_object(mats, parent=piv3)

    lamp = HDPart("gen2_lamp", seed=132)
    lamp.cyl((0, 0.004, 0), 0.022, 0.012, CH, METAL, axis="Y", segs=12)
    lamp.sphere((0, -0.004, 0), 0.02, "lamp", LAMP, segs=(12, 6), scale=(1, 0.7, 1))
    lamp.to_object(mats, parent=r).location = (0.36, DY - 0.016, 1.245)

    # ================================================================================= decal plates
    off = 0.0035
    quads = [
        ((-0.93, DY - off, 1.14), 0.34, 0.128, "-Y", UV["number"]),
        ((-0.8, DY - off, 0.47), 0.2, 0.086, "-Y", UV["rating"]),
        ((-0.31, DY - off, 1.14), 0.24, 0.12, "-Y", UV["maker"]),
        ((0.22, DY - off, 0.42), 0.2, 0.08, "-Y", UV["hv"]),
        ((0.12, DY - off, 0.585), 0.07, 0.035, "-Y", UV["start"]),
        ((0.32, DY - off, 0.565), 0.11, 0.028, "-Y", UV["estop"]),
        ((-1.12, SY0 - off, 0.13), 0.15, 0.075, "-Y", UV["air"]),
    ]
    decal("dec_main", quads, mats, sheet, parent=r)
    decal("x5_dec_meters", [((0.15, DY - 0.008 - off, 1.06), 0.09, 0.09, "-Y", UV["gauge"]),
                            ((0.29, DY - 0.008 - off, 1.06), 0.09, 0.0675, "-Y", UV["ammeter"])], mats, sheet, parent=r)
    decal("s5_dec_auto", [((-0.31, DY - off, 0.47), 0.2, 0.1, "-Y", UV["danger"])], mats, sheet, parent=r)
    decal("b3_dec_volts", [((BX0 + 0.49, BY0 - 0.045 - 0.014 - off, 0.92), 0.085, 0.085, "-Y", UV["gauge"])], mats, sheet, parent=bo)

    anchor("fix_spot", (-0.3, -0.98, 0), r)                                                              # before the engine doors
    anchor("filler_spot", (-1.16, -0.95, 0), r)                                                          # before the filler cap
    anchor("issue_anchor", (-0.4, 0, 2.2), r)
    anchor("smoke", (EXO[0], EXO[1], EXO[2] + 0.04), r)
    anchor("smoke2", (EX3[0], EX3[1], EX3[2] + 0.04), bo)
    anchor("feed_spot", (TB[0], TB[1] - 0.04, 0.04), r)                                                  # the output gland
    anchor("alt_spot", (TB[0], TB[1] - 0.09, 0.17), r)
    anchor("beacon_spot", (0.33, -0.26, KZ1), r)

    # ================================================================================= bake and renders
    # occlusion is baked twice: the old world (the body and the parts that go at an upgrade) and the new one (the body,
    # the parts upgrades bring, and the booster with all its own stages, which only ever stands beside a Mk II)
    near = lambda o: next((stage_of(a.name)[0] for a in _chain(o) if stage_of(a.name)[0]), None)
    is_new = lambda o: any(stage_of(a.name)[0] in ("s", "b", "f") for a in _chain(o))
    is_old = lambda o: near(o) in ("x", "xf")
    meta = {
        "kind": "machine", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": (GRN, GRN_D),
               "encode": {"pos-bits": 12, "uv-bits": 10, "px-mask": 384, "q-mask": 72, "px-normal": 384, "q-normal": 76, "q-decal": 66},
               "ao_passes": [(lambda o: not is_new(o), lambda o: not is_new(o)), (lambda o: not is_old(o), lambda o: is_new(o))],
               "cull": {"static": lambda o: o.name == "generator_mk2_body",
                        "moving": lambda o: any(MOVING.match(a.name) for a in _chain(o))}},
    }

    def shots(root_, rdir):
        meshes = [o for o in root_.children_recursive if o.type == "MESH"]
        out_ = []
        looks = [("s1", 1, 0, 0, dict(wear=0.1, grime=0.15, dust=0.15)),
                 ("s3", 3, 0, 1, dict(wear=0.2, grime=0.3, dust=0.25)),
                 ("s5b3", 5, 3, 3, dict(wear=0.25, grime=0.35, dust=0.3)),
                 ("s7b5", 7, 5, 3, dict(wear=0.15, grime=0.2, dust=0.2))]
        for tag, g2, g3, fu, kw in looks:
            for o in meshes:
                o.hide_render = not shown(o, g2, g3, fu)
            with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=GRN, dust_col=DUST_COL, **kw):
                out_.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"generator_mk2_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
        return out_
    meta["renders"] = shots
    return r, meta


DUST_COL = "#4a4640"               # oily soot and yard dust
MOVING = re.compile(r"^(gen2_fan|gen3_fan|gen2_lamp)$")
