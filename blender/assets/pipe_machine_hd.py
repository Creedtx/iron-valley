"""Pipe mill, HD (build 0.45). Same footprint (2.3 x 1.1 m), moving nodes and anchors as pipe_machine.py, so the
game drives it the same way; modelled from how a small works tube mill is built, in stages that follow its upgrades.
Settings > Graphics > HD machines (or ?hd=1) swaps it in; until then the game uses pipe_machine.

Left to right (Blender X; -Y is the front, towards the camera):
  uncoiler: the coil on an expanding mandrel between two pedestals  ->  entry guide  ->  three forming stands; each
  bends the strip further, from a shallow trough to a nearly closed C (the 'flower')  ->  weld: the seam is heated and
  the squeeze rolls press the edges together  ->  scarfer (cuts the outside bead off; its chip curls away)  ->
  cooling  ->  sizing stand  ->  cut-off  ->  run-out trough.
  Behind: the main motor and the line shaft with a bevel box per stand, the welder, the control cabinet.
  In front: the push-button station by the entry.

Rolls: the game turns every roller_N / rollb_N node about its axis the same way. The bottom rolls (rollb_N) turn so
their top runs with the strip; the top rolls (roller_N) are built turned half round, so the same turn runs their
underside with the strip too, and their gears mesh with the bottom rolls' gears.

Upgrade stages (S.up.pipe = N). A node named sN_... shows from stage N on, xN_... only below it (every child goes
with its parent); t2_ / xt2_ follow the tier 2 refit:
  0 as found      the wear shader; a strap brake on the uncoiler, a drip can over the stands and a bucket, open
                  gears, the old open main motor, low-frequency resistance welding (copper electrode wheels, an
                  oil-filled transformer), a hand-lever abrasive cut-off, a heap of grit and swarf, offcuts
  1 coolant       a tank and pump, a copper spray header over the stands, a spray hood over the weld
  2 new drive     a TEFC main motor; the uncoiler powered (a geared motor and a disc brake)
  3 HF welding    a high-frequency welder: its cabinet, the work head, the induction coil round the tube, the impeder
  4 guarding      yellow guards over the gears, the coupling and the line shaft; a flying cut-off saw in a guard
  5 sizing        a side-roll stand and a Turk's head straightener after the sizing stand
  6 safety        a fixed guard in front of the coil, a pull-cord stop wire along the line, an eddy-current weld
                  tester, a three-colour stack light
  tier 2          the refit's plate; the livery (vertex alpha) takes the new paint in the game's shader
"""
import math
import os
import re
import tempfile

import bmesh
import bpy
from mathutils import Vector

from ivlib import decals as DEC
from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart, decal
from ivlib.scene import anchor, root

OL, OLD = "olive", "olive_dark"
SD, GM, ST, CH = "steel_dark", "gunmetal", "steel", "chrome"
GALV = "#a3aab0"
RUB = "rubber"
BLUE = "#2f5d8a"
YEL = "#e3a52a"
RED = "#b3261e"
COP = "#b87333"
STRIP = "#9ba2a9"                 # cold-rolled strip, bright
HFG = "#7f8a8f"                   # the HF welder's grey
TANKC = "#5d6b74"

ZBED = 0.33                       # bed top
ZB = 0.52                         # pass line: the strip's underside
W, TS = 0.32, 0.005               # strip width, thickness
TR = W / math.tau                 # the closed tube's radius
ZC = ZB + TR                      # tube centre
ZL = 0.45                         # bottom roll axes
STANDS = (-0.32, -0.09, 0.14)
THETA = (0.3 * math.pi, 0.75 * math.pi, 1.3 * math.pi)
XE0 = -0.48                       # strip enters the guide
XCOIL = 0.245                     # HF induction coil
XW = 0.32                         # squeeze rolls: the weld point
XS = 0.63                         # sizing stand
XE = 0.89                         # cut-off plane; the pipe leaves here
PIPE_L, PIPE_R = 0.55, TR + 0.002
COIL = (-0.85, 0.0, 0.9)
COIL_R, COIL_W = 0.32, 0.3


# ------------------------------------------------------------------------------------------------------ helpers
def arc_z(y, th):
    """height of the strip's underside above the pass line at y, for a section bent through th (lower half only)"""
    if th < 1e-3:
        return 0.0
    R = W / th
    y = min(abs(y), R * 0.999)
    return R - math.sqrt(R * R - y * y)


def edge(th):
    """(half-width, height) of the strip's edges for a section bent through th"""
    if th < 1e-3:
        return W / 2, 0.0
    R = W / th
    return R * math.sin(th / 2), R * (1 - math.cos(th / 2))


def ztop(i):
    return ZB + edge(THETA[i])[1] + 0.065


def lathe(p, prof, color, mat=METAL, segs=16, y0=0.0):
    """a body of revolution about the local Y axis: prof = [(y, r), ...]"""
    p.tube([(0, y0 + y, 0) for y, _ in prof], 0.0, color, mat, segs=segs, radii=[r for _, r in prof])


def top_profile(i):
    th, zt = THETA[i], ztop(i)
    ye, eh = edge(th)
    R = W / th
    nose = min(ye, R) * (0.8 if th <= math.pi else 0.78)
    sh = zt - (ZB + eh) - 0.012
    prof = []
    n = 3
    for k in range(-n, n + 1):
        y = nose * k / n
        prof.append((y, zt - (ZB + TS + arc_z(y, th)) - 0.002))
    prof = [(-0.17, sh), (-nose - 0.012, sh)] + prof + [(nose + 0.012, sh), (0.17, sh)]
    return prof


def bottom_profile(i):
    th = THETA[i]
    ye, _ = edge(th)
    R = W / th
    yb = min(ye, R * 0.97)
    n = 3
    prof = [(yb * k / n, ZB - ZL + arc_z(yb * k / n, th) - 0.001) for k in range(-n, n + 1)]
    fl = prof[-1][1] + 0.01
    return [(-0.17, fl), (-yb - 0.008, fl)] + prof + [(yb + 0.008, fl), (0.17, fl)]


def roll(p, prof, gear_r, teeth, back, front_nut=True):
    """a forming roll: the profiled body, the spindle out through both chocks, a hex nut on the front end (so the turn
    reads) and the drive gear at the back. back: +1 if the back is local +Y, -1 if the node is turned half round."""
    lathe(p, prof, CH, METAL, segs=12)
    p.cyl((0, back * 0.08, 0), 0.03, 0.66 if back > 0 else 0.62, ST, METAL, axis="Y", segs=10)
    if front_nut:
        p.cyl((0, -back * 0.245, 0), 0.034, 0.03, GM, METAL, axis="Y", segs=6, smooth=False)
    if gear_r:
        p.gear((0, back * 0.3, 0), gear_r, teeth, 0.012, 0.03, GM, METAL, axis="Y")
        p.cyl((0, back * 0.3, 0), gear_r * 0.45, 0.034, SD, METAL, axis="Y", segs=10)


def strip(p, path, thetas, nacross=8):
    """the strip as a band of thickness TS swept along path (points in XZ, y = 0), bent at each point through thetas;
    the band's 'up' is the path's tangent turned a quarter anticlockwise (seen from the front)"""
    tmp = bmesh.new()
    rows_o, rows_i = [], []
    n = len(path)
    for k in range(n):
        a = Vector((path[max(k - 1, 0)][0], 0, path[max(k - 1, 0)][1]))
        b = Vector((path[min(k + 1, n - 1)][0], 0, path[min(k + 1, n - 1)][1]))
        t = (b - a).normalized()
        up = Vector((-t.z, 0, t.x))
        P = Vector((path[k][0], 0, path[k][1]))
        th = thetas[k]
        ro, ri = [], []
        for j in range(nacross + 1):
            s = -W / 2 + W * j / nacross
            if th < 1e-3:
                y, h, ny, nh = s, 0.0, 0.0, 1.0
            else:
                R = W / th
                ph = s / R
                y, h = R * math.sin(ph), R * (1 - math.cos(ph))
                ny, nh = -math.sin(ph), math.cos(ph)
            q = P + Vector((0, y, 0)) + up * h
            ro.append(tmp.verts.new(q))
            ri.append(tmp.verts.new(q + Vector((0, ny * TS, 0)) + up * (nh * TS)))
        rows_o.append(ro)
        rows_i.append(ri)
    for k in range(n - 1):
        for j in range(nacross):
            tmp.faces.new([rows_o[k][j], rows_o[k + 1][j], rows_o[k + 1][j + 1], rows_o[k][j + 1]])
            tmp.faces.new([rows_i[k][j + 1], rows_i[k + 1][j + 1], rows_i[k + 1][j], rows_i[k][j]])
        for j, rev in ((0, False), (nacross, True)):
            q = [rows_o[k][j], rows_i[k][j], rows_i[k + 1][j], rows_o[k + 1][j]]
            tmp.faces.new(q[::-1] if rev else q)
    for k, rev in ((0, True), (n - 1, False)):
        for j in range(nacross):
            q = [rows_o[k][j], rows_o[k][j + 1], rows_i[k][j + 1], rows_i[k][j]]
            tmp.faces.new(q[::-1] if rev else q)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    for f in tmp.faces:
        f.smooth = True
    p._merge(tmp, STRIP, METAL)


def motor_x(p, c, r, L, col, new):
    """foot-mounted motor, shaft along +X: a TEFC with fins and a fan cowl, or the old open one"""
    x, y, z = c
    if new:
        p.cyl((x, y, z), r, L, col, PAINT, axis="X", segs=20)
        p.fins((x, y, z), r - 0.004, L * 0.86, 10, 0.02, col, PAINT, axis="X")
        p.cyl((x - L / 2 - 0.05, y, z), r * 0.95, 0.1, col, PAINT, axis="X", segs=20)          # fan cowl
        p.cyl((x - L / 2 - 0.101, y, z), r * 0.8, 0.004, "black", axis="X", segs=20, smooth=False)
        p.cyl((x + L / 2 + 0.02, y, z), r * 0.9, 0.04, col, PAINT, axis="X", segs=20)          # end shield
        p.box((x + 0.02, y, z + r + 0.035), (0.13, 0.11, 0.07), col, PAINT)                      # terminal box
        p.cyl((x - 0.06, y, z + r + 0.09), 0.018, 0.03, GM, METAL, segs=8)                        # eye bolt
    else:
        p.cyl((x, y, z), r, L, col, PAINT, axis="X", segs=18)
        for k in (-1, 1):
            p.cyl((x + k * L / 3.5, y, z), r + 0.008, 0.02, SD, METAL, axis="X", segs=16, smooth=False)
        for k in range(6):
            a = k / 6 * math.tau + 0.4
            p.box((x - L / 2 + 0.05, y + math.cos(a) * (r + 0.001), z + math.sin(a) * (r + 0.001)), (0.05, 0.03, 0.03), "black",
                  rot=(math.degrees(a), 0, 0), jitter=0)
        p.cyl((x - L / 2 - 0.02, y, z), r * 0.85, 0.04, col, PAINT, axis="X", segs=18)
        p.box((x + 0.03, y - r * 0.6, z + r * 0.6), (0.1, 0.06, 0.06), "#3a3d41", METAL, rot=(45, 0, 0))   # terminal box
    for s in (-1, 1):
        p.box((x, y + s * r * 0.75, z - r - 0.005), (L * 0.7, 0.05, 0.03), GM, METAL)
    p.cyl((x + L / 2 + 0.06, y, z), 0.02, 0.1, CH, METAL, axis="X", segs=8)


def handwheel(p, c, r, axis="Z"):
    x, y, z = c
    a = Vector((0, 0, 1)) if axis == "Z" else Vector((0, 1, 0)) if axis == "Y" else Vector((1, 0, 0))
    u = Vector((1, 0, 0)) if axis != "X" else Vector((0, 1, 0))
    v = a.cross(u)
    C = Vector(c)
    ring = [tuple(C + (u * math.cos(k / 8 * math.tau) + v * math.sin(k / 8 * math.tau)) * r) for k in range(9)]
    p.tube(ring, 0.008, SD, METAL, segs=4, caps=False)
    p.beam(tuple(C - v * r), tuple(C + v * r), 0.008, SD)                                     # the spokes, one bar through the hub
    p.box(c, (0.03, 0.03, 0.03), SD, METAL)                                                    # the hub
    p.cyl(tuple(C + u * r + a * 0.025), 0.008, 0.05, "black", axis=axis, segs=6, smooth=False)  # handle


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
    r = root("pipe_machine_hd")
    tmp = tempfile.mkdtemp(prefix="iv_dec_")
    sheet_path = os.path.join(tmp, "pipe_machine_hd_decals.png")
    UV = DEC.sheet(sheet_path, seed=9, text={
        "maker": ("TUBE MILL  TYPE TM-2", "No. 5208      1938"),
        "danger": ("KEEP HANDS", "CLEAR OF ROLLS"),
        "rating": ("3 PHASE  415 V  50 Hz", "30 kW   1460 rpm", "TEFC  IP55  CLASS F", "No. 74-2231"),
        "rating_old": ("3 PH  400 V  50 c/s", "40 HP   960 r.p.m.", "S.P.D.P.", "No. 48-0917"),
        "number": "M2",
        "air": ("#2e7d32", "#ffffff", "COOLANT"),
        "gauge": ("PSI", 100, 0.8, 0.4),
        "ammeter": ("AMPS", 600, 0.85, 0.55),
        "hv": ("DANGER", "HIGH VOLTAGE", "H.F. 400 kHz"),
    })
    sheet = bpy.data.images.load(sheet_path)
    b = HDPart("pipe_machine_body", seed=51)

    # ---- the bed (x -0.52 .. 1.15): a fabricated box on levelling feet, access panels in front, a coolant trough on top
    bx0, bx1 = -0.52, 1.15
    bcx, bw = (bx0 + bx1) / 2, bx1 - bx0
    b.box((bcx, 0, ZBED / 2 + 0.02), (bw, 0.6, ZBED - 0.04), OL, PAINT)
    b.box((bcx, 0, ZBED - 0.01), (bw + 0.02, 0.62, 0.02), ST, METAL)                            # top plate
    b.box((bcx, 0, 0.03), (bw + 0.02, 0.62, 0.06), OLD, PAINT)                                   # plinth
    for k, (x0, x1) in enumerate(((bx0 + 0.04, -0.06), (-0.02, 0.5), (0.54, bx1 - 0.04))):  # access panels, bolted
        b.box(((x0 + x1) / 2, -0.302, 0.17), (x1 - x0, 0.006, 0.2), OLD, PAINT)
        if k == 1:
            for j in range(5):
                b.box(((x0 + x1) / 2, -0.307, 0.12 + j * 0.022), (0.3, 0.004, 0.008), "black", jitter=0)
    b.cyl((0.95, -0.31, 0.05), 0.012, 0.04, "#b8913a", METAL, axis="Y", segs=8)                 # coolant drain cock
    # coolant trough along the top
    tx0, tx1 = -0.46, 1.12
    b.box(((tx0 + tx1) / 2, 0, ZBED + 0.003), (tx1 - tx0, 0.26, 0.006), "#2b2a27", METAL)
    for s in (-1, 1):
        b.box(((tx0 + tx1) / 2, s * 0.135, ZBED + 0.025), (tx1 - tx0, 0.012, 0.05), GM, METAL)

    # ---- uncoiler (x -1.15 .. -0.55)
    b.box((-0.85, 0, 0.02), (0.6, 0.84, 0.04), GM, METAL)                                        # base plate
    for s in (-1, 1):
        y = s * 0.24
        b.box((-0.85, y, 0.06), (0.26, 0.12, 0.04), OLD, PAINT)                                    # pedestal foot
        b.box((-0.85, y, 0.46), (0.16, 0.07, 0.8), OL, PAINT)                                      # pedestal
        b.box((-0.85, y - s * 0.04, 0.46), (0.03, 0.01, 0.74), OLD, PAINT)                         # its flange
        b.prism([(0, 0), (0.12, 0), (0, 0.3)], 0.02, OLD, PAINT, plane="XZ", center=(-0.77, y, 0.08))   # gussets
        b.prism([(0, 0), (-0.12, 0), (0, 0.3)], 0.02, OLD, PAINT, plane="XZ", center=(-0.93, y, 0.08))
        b.box((-0.85, y, 0.88), (0.17, 0.1, 0.08), GM, METAL)                                      # pillow block
        b.cyl((-0.85, y, 0.9), 0.065, 0.1, GM, METAL, axis="Y", segs=14)
        b.cyl((-0.85, y, 0.975), 0.008, 0.03, "#b8913a", METAL, segs=6)                            # grease nipple
    b.cyl((-0.85, -0.04, 0.9), 0.045, 0.6, CH, METAL, axis="Y", segs=12)                          # mandrel shaft
    # entry guide: edge rollers either side, a hold-down roller over the strip
    b.box((XE0 + 0.02, 0, ZBED + 0.05), (0.1, 0.5, 0.1), OLD, PAINT)
    for s in (-1, 1):
        b.box((XE0 + 0.02, s * 0.215, ZB - 0.01), (0.08, 0.05, 0.2), OLD, PAINT)
        b.cyl((XE0 + 0.02, s * (W / 2 + 0.022), ZB + 0.02), 0.02, 0.07, CH, METAL, segs=10)
        b.cyl((XE0 + 0.02, s * 0.255, ZB + 0.03), 0.018, 0.04, "black", axis="Y", segs=8)                # adjusting knob
    b.box((XE0 + 0.02, 0, ZB + 0.1), (0.05, 0.48, 0.04), OLD, PAINT)
    b.cyl((XE0 + 0.02, 0, ZB + 0.032), 0.025, 0.36, CH, METAL, axis="Y", segs=10)
    # the strip: off the coil's right side, down to the entry, then bent stand by stand to the weld
    C, E = Vector((COIL[0], 0, COIL[2])), Vector((XE0, 0, ZB))
    d = E - C
    a0 = math.atan2(d.z, d.x) + math.acos(COIL_R / d.length)
    T0 = Vector((C.x + math.cos(a0) * COIL_R, 0, C.z + math.sin(a0) * COIL_R))
    t0 = Vector((math.sin(a0), 0, -math.cos(a0)))
    B = [T0, T0 + t0 * 0.18, E - Vector((0.1, 0, 0)), E]
    drop = []
    for k in range(9):
        u = k / 8
        q = B[0] * (1 - u) ** 3 + B[1] * 3 * (1 - u) ** 2 * u + B[2] * 3 * (1 - u) * u * u + B[3] * u ** 3
        drop.append((q.x, q.z))
    keys = [(XE0, 0.0), (STANDS[0], THETA[0]), (STANDS[1], THETA[1]), (STANDS[2], THETA[2]), (XCOIL, 1.8 * math.pi), (XW, 1.96 * math.pi)]
    form = []
    for (xa, ta), (xb, tb) in zip(keys, keys[1:]):
        n = max(2, int((xb - xa) / 0.04))
        for k in range(1, n + 1):
            u = k / n
            form.append((xa + (xb - xa) * u, ta + (tb - ta) * (0.5 - 0.5 * math.cos(math.pi * u))))
    path = drop + [(x, ZB) for x, _ in form]
    thetas = [0.0] * len(drop) + [t for _, t in form]
    strip(b, path, thetas)
    # the welded tube from the squeeze rolls to the cut-off: the bead on top until the scarfer, scarfed bright after
    b.cyl(((XW + XE) / 2, 0, ZC), TR, XE - XW, ST, METAL, axis="X", segs=16)
    b.cyl(((XW + 0.41) / 2, 0, ZC + TR), 0.006, 0.41 - XW, "#3d3a36", METAL, axis="X", segs=6)
    b.box(((0.41 + XE) / 2, 0, ZC + TR + 0.0005), (XE - 0.41, 0.014, 0.002), "#c9ced3", METAL, jitter=0)

    # ---- forming stands: housings, chocks, the screw-down and its handwheel; bottom rolls' bevel boxes behind
    for i, x in enumerate(STANDS):
        zt = ztop(i)
        b.box((x, 0, ZBED + 0.015), (0.2, 0.52, 0.03), GM, METAL)                                  # sole plate
        for s in (-1, 1):
            y = s * 0.2
            for dx in (-0.052, 0.052):                                                              # the posts, a window between
                b.box((x + dx, y, (ZBED + zt + 0.12) / 2), (0.036, 0.06, zt + 0.12 - ZBED), OL, PAINT)
            b.box((x, y, ZBED + 0.05), (0.14, 0.06, 0.04), OL, PAINT)
            for z in (ZL, zt):
                b.box((x, y, z), (0.07, 0.07, 0.09), GM, METAL)                                    # bearing chocks
            b.box((x, y, (ZL + zt) / 2), (0.068, 0.05, zt - ZL - 0.09), OLD, PAINT)                  # spacer
        b.box((x, 0, zt + 0.15), (0.17, 0.5, 0.07), OL, PAINT)                                     # cap
        for y in (-0.2, 0.2):
            b.cyl((x, y, zt + 0.19), 0.02, 0.02, GM, METAL, segs=6, smooth=False)                  # tie-bolt nuts
        b.cyl((x, 0, zt + 0.23), 0.022, 0.1, CH, METAL, segs=10)                                    # screw-down
        handwheel(b, (x, 0, zt + 0.28), 0.075)
        b.box((x, 0.45, 0.36), (0.15, 0.13, 0.3), OLD, PAINT)                                       # bevel box
        b.cyl((x, 0.385, ZL), 0.045, 0.01, GM, METAL, axis="Y", segs=12, smooth=False)
        b.cyl((x, 0.45, 0.52), 0.015, 0.02, "#b8913a", METAL, segs=6)                              # breather
    b.cyl((-0.14, 0.43, 0.26), 0.022, 0.56, CH, METAL, axis="X", segs=10)                           # line shaft
    for x in (-0.42, -0.2, 0.02):
        b.cyl((x, 0.43, 0.26), 0.045, 0.04, GM, METAL, axis="X", segs=12)                          # couplings
    b.box((-0.6, 0.43, 0.08), (0.3, 0.2, 0.12), GM, METAL)                                          # motor stool

    # ---- squeeze rolls at the weld; the scarfer; the cooling section
    for s in (-1, 1):
        b.box((XW, s * 0.15, ZBED + 0.12), (0.1, 0.09, 0.24), OL, PAINT)
        b.cyl((XW, s * (TR + 0.045), ZC), 0.045, 0.07, CH, METAL, segs=14)
        b.box((XW, s * 0.13, ZC), (0.08, 0.05, 0.1), GM, METAL)
        b.cyl((XW, s * 0.235, ZC), 0.02, 0.03, "black", axis="Y", segs=8)                                 # adjusting knob
        b.cyl((XW, s * 0.2, ZC), 0.012, 0.07, CH, METAL, axis="Y", segs=8)
    b.box((0.41, 0.17, 0.52), (0.05, 0.05, 0.38), OLD, PAINT)                                       # scarfer post
    b.box((0.41, 0.08, 0.7), (0.05, 0.22, 0.05), OLD, PAINT)
    b.box((0.41, 0.0, 0.66), (0.04, 0.04, 0.07), GM, METAL)                                         # tool block
    b.box((0.41, 0.0, ZC + TR + 0.012), (0.012, 0.018, 0.024), "#e0c25a", METAL)                    # the tool
    helix = [(0.418 + 0.0025 * k, 0.012 + 0.0042 * k + 0.018 * math.cos(k * 0.55), ZC + TR + 0.03 + 0.018 * math.sin(k * 0.55))
             for k in range(34)]
    b.tube(helix, 0.0032, "#6a5a4c", METAL, segs=5)                                                 # the scarf chip
    # sizing stand: two grooved rolls (roller_4 / rollb_4), a lighter housing
    zst, zsb = ZC + TR + 0.052, ZC - TR - 0.052
    b.box((XS, 0, ZBED + 0.015), (0.14, 0.38, 0.03), GM, METAL)
    for s in (-1, 1):
        for dx in (-0.04, 0.04):
            b.box((XS + dx, s * 0.15, (ZBED + zst + 0.1) / 2), (0.028, 0.05, zst + 0.1 - ZBED), OL, PAINT)
        for z in (zsb, zst):
            b.box((XS, s * 0.15, z), (0.055, 0.055, 0.07), GM, METAL)
    b.box((XS, 0, zst + 0.12), (0.12, 0.36, 0.05), OL, PAINT)
    b.cyl((XS, 0, zst + 0.17), 0.016, 0.07, CH, METAL, segs=8)
    handwheel(b, (XS, 0, zst + 0.21), 0.05)
    # the run-out trough (x 0.93 .. 1.15)
    for s in (-1, 1):
        b.box((1.04, s * 0.04, ZC - TR - 0.01), (0.22, 0.09, 0.006), ST, METAL, rot=(s * 40, 0, 0))
        b.box((1.04, s * 0.085, 0.42), (0.22, 0.012, 0.18), GM, METAL)
    for x in (0.95, 1.13):
        b.box((x, 0, (ZBED + 0.48) / 2), (0.03, 0.17, 0.48 - ZBED), GM, METAL)

    # ---- the control cabinet behind the cut-off, its lamp post and the beacon mast
    cx0, cx1, cy0, cy1 = 0.77, 1.13, 0.3, 0.53
    ccx, ccy = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    b.box((ccx, ccy, 0.66), (cx1 - cx0, cy1 - cy0, 1.24), OLD, PAINT)
    b.box((ccx, ccy, 0.02), (cx1 - cx0 + 0.02, cy1 - cy0 + 0.02, 0.04), GM, METAL)
    b.box((ccx, ccy, 1.29), (cx1 - cx0 + 0.03, cy1 - cy0 + 0.03, 0.02), OL, PAINT)                 # drip cap
    b.box((ccx, cy0 - 0.003, 0.7), (0.004, 0.006, 1.08), "black", jitter=0)                          # door split
    for x in (ccx - 0.03, ccx + 0.03):
        b.box((x, cy0 - 0.012, 0.78), (0.02, 0.02, 0.1), CH, METAL)                                 # handles
    for k in range(5):
        b.box((ccx, cy0 - 0.004, 0.14 + k * 0.025), (0.24, 0.004, 0.008), "black", jitter=0)        # louvres
    b.cyl((cx1 + 0.03, ccy, 0.9), 0.04, 0.05, GM, METAL, axis="X", segs=12)                         # isolator handle
    b.box((cx1 + 0.065, ccy, 0.9), (0.02, 0.12, 0.025), RED, PAINT)
    b.cyl((0.87, 0.42, 1.35), 0.016, 0.1, SD, METAL, segs=8)                                        # lamp post
    b.cyl((1.03, 0.42, 1.4), 0.018, 0.2, SD, METAL, segs=8)                                         # beacon mast
    b.cyl((1.03, 0.42, 1.505), 0.05, 0.015, GM, METAL, segs=14, smooth=False)
    # conduit along the back, the cabinet to the main motor
    b.tube([(0.8, 0.53, 0.08), (0.8, 0.53, 0.03), (0.75, 0.53, 0.02), (-0.44, 0.53, 0.02), (-0.5, 0.53, 0.05), (-0.5, 0.53, 0.16)],
           0.014, GM, METAL, segs=6)

    # ---- the push-button station by the entry
    px, py = -0.44, -0.44
    b.box((px, py, 0.008), (0.14, 0.14, 0.016), GM, METAL)
    b.cyl((px, py, 0.5), 0.026, 0.98, SD, METAL, segs=10)
    b.box((px, py - 0.01, 1.1), (0.22, 0.1, 0.26), "#b9b39c", PAINT)
    b.box((px, py - 0.062, 1.1), (0.19, 0.006, 0.23), "#a9a38c", PAINT)
    for z, col in ((1.17, "#2e7d32"), (1.09, RED)):
        b.cyl((px - 0.05, py - 0.072, z), 0.02, 0.02, col, PAINT, axis="Y", segs=10)
        b.cyl((px - 0.05, py - 0.064, z), 0.028, 0.008, GM, METAL, axis="Y", segs=10, smooth=False)
    b.cyl((px + 0.055, py - 0.085, 1.02), 0.038, 0.03, RED, PAINT, axis="Y", segs=12)               # e-stop
    b.cyl((px + 0.055, py - 0.066, 1.02), 0.046, 0.012, "#e8b21f", PAINT, axis="Y", segs=12, smooth=False)
    b.tube([(px, py + 0.03, 0.98), (px, py + 0.03, 0.04), (px + 0.02, py + 0.06, 0.016), (-0.4, -0.31, 0.016), (-0.38, -0.3, 0.06)],
           0.012, "black", METAL)
    b.to_object(mats, parent=r)

    # ===================================================================================== stage parts (static)
    def part(name, fn, seed):
        p = HDPart(name, seed=seed)
        fn(p)
        return p.to_object(mats, parent=r)

    # 0: a drip can over the stands, a bucket of coolant and an oil can / 1: the coolant system
    def can(p):
        p.box((0.025, 0.0, ztop(1) + 0.09), (0.03, 0.03, 0.2), OLD, PAINT)                            # bracket off stand 2's cap
        p.cyl((0.025, 0.0, ztop(1) + 0.24), 0.05, 0.1, "#7d6a45", PAINT, segs=12)
        p.cyl((0.025, 0.0, ztop(1) + 0.18), 0.006, 0.03, "#b8913a", METAL, segs=6)
        p.tube([(0.025, 0.0, ztop(1) + 0.17), (0.05, -0.02, ZC + 0.11), (0.06, -0.02, ZC + 0.08)], 0.003, "#b8913a", METAL, segs=5)
        p.cyl((0.0, -0.42, 0.13), 0.1, 0.26, "#6f7478", METAL, segs=14, radius2=0.12)                 # the bucket
        p.cyl((0.0, -0.42, 0.24), 0.105, 0.005, "#7d8a6a", PAINT, segs=14, smooth=False)              # milky coolant in it
        p.tube([(-0.11, -0.42, 0.26), (0.0, -0.42, 0.36), (0.11, -0.42, 0.26)], 0.004, GM, METAL, segs=5)
        p.cyl((0.9, -0.12, ZBED + 0.05), 0.045, 0.09, "#9e2a22", PAINT, segs=12)                       # an oil can on the bed
        p.cyl((0.9, -0.12, ZBED + 0.1), 0.02, 0.03, "#9e2a22", PAINT, segs=8, radius2=0.008)
    part("x1_can", can, 61)

    def coolant(p):
        tx, ty = 0.55, -0.425
        p.box((tx, ty, 0.14), (0.42, 0.2, 0.28), TANKC, PAINT)
        p.box((tx, ty, 0.285), (0.44, 0.22, 0.012), "#4b565e", PAINT)
        p.cyl((tx - 0.12, ty, 0.36), 0.06, 0.14, BLUE, PAINT, segs=14)                                  # pump motor
        p.cyl((tx - 0.12, ty, 0.3), 0.05, 0.03, GM, METAL, segs=12)
        p.cyl((tx + 0.0, ty, 0.33), 0.045, 0.08, GM, METAL, segs=12)                                    # pump body
        p.cyl((tx + 0.12, ty + 0.03, 0.32), 0.02, 0.06, "#b8913a", METAL, segs=8)                       # filler cap
        p.cyl((tx + 0.05, ty - 0.06, 0.33), 0.028, 0.02, "#e8eef0", PAINT, axis="Y", segs=14)          # gauge
        hdr = [(tx, ty, 0.37), (tx, ty, 0.5), (tx, -0.29, 0.58), (tx, -0.29, 0.8), (-0.4, -0.29, 0.8)]
        p.tube(hdr, 0.012, COP, METAL, segs=8)
        for x in STANDS + (0.52,):
            p.tube([(x + (0.1 if x < 0.4 else 0), -0.29, 0.8), (x + (0.1 if x < 0.4 else 0), -0.2, 0.78), (x + (0.1 if x < 0.4 else 0), -0.1, ZC + 0.12)],
                   0.007, COP, METAL, segs=6)
        # spray hood over the cooling section, open underneath
        p.box((0.49, 0, ZC + 0.1), (0.1, 0.2, 0.006), GALV, METAL)
        for s in (-1, 1):
            p.box((0.49, s * 0.1, ZC + 0.04), (0.1, 0.006, 0.12), GALV, METAL)
        p.tube([(0.49, -0.1, ZC + 0.1), (0.49, -0.2, ZC + 0.2), (0.52, -0.29, 0.8)], 0.008, COP, METAL, segs=6)
        p.tube([(tx + 0.18, -0.32, 0.27), (tx + 0.2, -0.31, 0.32), (tx + 0.22, -0.31, ZBED - 0.02)], 0.02, "#2b2a27", METAL, segs=8)  # return
    part("s1_coolant", coolant, 62)

    # 0/1: the old open main motor / 2: a TEFC; the uncoiler's strap brake / its geared motor and disc brake
    part("x2_motor", lambda p: motor_x(p, (-0.6, 0.43, 0.26), 0.1, 0.26, OLD, False), 63)
    part("s2_motor", lambda p: motor_x(p, (-0.6, 0.43, 0.26), 0.1, 0.24, BLUE, True), 64)

    def brake(p):
        p.cyl((-0.85, -0.34, 0.9), 0.13, 0.06, GM, METAL, axis="Y", segs=20)
        band = [(-0.85 + math.cos(a) * 0.136, -0.34, 0.9 + math.sin(a) * 0.136) for a in [math.radians(-60 + 300 * k / 16) for k in range(17)]]
        p.tube(band, 0.006, "#4a3d2e", METAL, segs=5, caps=False)
        p.beam((-0.78, -0.34, 0.78), (-0.5, -0.34, 0.73), 0.025, SD)                                    # lever
        p.cyl((-0.78, -0.34, 0.78), 0.02, 0.05, GM, METAL, axis="Y", segs=8)
        p.tube([(-0.53, -0.34, 0.735), (-0.53, -0.34, 0.66)], 0.004, GM, METAL, segs=5)
        p.cyl((-0.53, -0.34, 0.62), 0.045, 0.08, "#3a3d41", METAL, segs=12)                            # the weight
    part("x2_brake", brake, 65)

    def unc_drive(p):
        p.cyl((-0.85, -0.3, 0.9), 0.12, 0.012, CH, METAL, axis="Y", segs=20, smooth=False)               # brake disc
        p.box((-0.85 + 0.1, -0.3, 0.98), (0.06, 0.05, 0.06), RED, PAINT, rot=(0, -40, 0))               # caliper
        p.box((-0.85, -0.4, 0.88), (0.2, 0.1, 0.22), BLUE, PAINT)                                       # reducer
        p.cyl((-0.85, -0.4, 0.99), 0.012, 0.02, "#b8913a", METAL, segs=6)
        p.cyl((-0.85, -0.42, 0.66), 0.07, 0.2, BLUE, PAINT, segs=16)                                    # motor, hanging
        p.cyl((-0.85, -0.42, 0.535), 0.065, 0.06, BLUE, PAINT, segs=16)
        p.cyl((-0.85, -0.42, 0.502), 0.052, 0.004, "black", segs=16, smooth=False)
        p.box((-0.85 + 0.08, -0.42, 0.7), (0.05, 0.07, 0.08), BLUE, PAINT)
        p.tube([(-0.85 + 0.1, -0.42, 0.7), (-0.7, -0.44, 0.6), (-0.66, -0.44, 0.05), (-0.62, -0.4, 0.04)], 0.01, "black", METAL, segs=6)
    part("s2_unc_drive", unc_drive, 66)

    # 0..2: low-frequency resistance welding: an oil-filled transformer behind, a head over the line with copper wheels
    def lf(p):
        p.box((0.53, 0.43, 0.3), (0.36, 0.2, 0.56), "#4f5a52", PAINT)
        p.box((0.53, 0.43, 0.59), (0.38, 0.22, 0.02), "#3e4842", PAINT)
        for k in range(4):                                                                               # radiator tubes
            p.box((0.41 + k * 0.08, 0.32, 0.3), (0.03, 0.02, 0.44), "#4f5a52", PAINT)
        p.cyl((0.53, 0.47, 0.66), 0.05, 0.26, "#4f5a52", PAINT, axis="X", segs=14)                       # conservator
        for x in (0.43, 0.63):
            p.box((x, 0.47, 0.61), (0.02, 0.04, 0.04), GM, METAL)
        for x in (0.45, 0.6):                                                                            # bushings
            p.cyl((x, 0.37, 0.645), 0.03, 0.05, "#e8e2d0", PAINT, segs=10, radius2=0.022)
            p.cyl((x, 0.37, 0.72), 0.008, 0.04, COP, METAL, segs=6)
        # the head: two posts and a beam over the line, the head box, copper shoes down to the wheels
        for s in (-1, 1):
            p.box((XW, s * 0.25, (ZBED + 1.0) / 2), (0.05, 0.05, 1.0 - ZBED), OL, PAINT)
        p.box((XW, 0, 1.0), (0.07, 0.56, 0.06), OL, PAINT)
        p.box((XW, 0, 0.86), (0.18, 0.2, 0.17), "#4f5a52", PAINT)
        for s in (-1, 1):
            p.box((XW, s * 0.06, 0.73), (0.06, 0.02, 0.1), COP, METAL)
            p.cyl((XW, s * 0.035, 0.665), 0.05, 0.018, COP, METAL, axis="Y", segs=14)
            p.cyl((XW, s * 0.035, 0.665), 0.012, 0.03, GM, METAL, axis="Y", segs=8)
        p.beam((0.45, 0.37, 0.74), (XW + 0.05, 0.08, 0.92), 0.018, COP)
        p.beam((0.6, 0.37, 0.74), (XW + 0.07, 0.1, 0.9), 0.018, COP)
        for s in (-1, 1):
            p.hose((XW - 0.08, s * 0.08, 0.9), (0.4, 0.5, 0.62), 0.12, 0.009, "black", n=8, segs=6)
    part("x3_weld", lf, 67)

    # 3: high-frequency welding: the welder cabinet, the work head over the line, the induction coil, the impeder
    def hf(p):
        hx0, hx1, hy0, hy1 = 0.3, 0.74, 0.3, 0.535
        hcx, hcy = (hx0 + hx1) / 2, (hy0 + hy1) / 2
        p.box((hcx, hcy, 0.66), (hx1 - hx0, hy1 - hy0, 1.24), HFG, PAINT)
        p.box((hcx, hcy, 0.02), (hx1 - hx0 + 0.02, hy1 - hy0 + 0.02, 0.04), GM, METAL)
        p.box((hcx, hcy, 1.29), (hx1 - hx0 + 0.02, hy1 - hy0 + 0.02, 0.02), "#6c767b", PAINT)
        p.box((hcx, hy0 - 0.003, 0.66), (0.004, 0.006, 1.1), "black", jitter=0)
        for x in (hcx - 0.03, hcx + 0.03):
            p.box((x, hy0 - 0.012, 0.66), (0.02, 0.02, 0.12), CH, METAL)
        for k in range(4):
            p.box((hcx, hy0 - 0.004, 0.1 + k * 0.03), (0.34, 0.004, 0.008), "black", jitter=0)
        for k, col in enumerate(("#2e7d32", "#e8b21f", RED)):
            p.cyl((hx0 + 0.07 + k * 0.05, hy0 - 0.008, 1.0), 0.014, 0.014, col, PAINT, axis="Y", segs=8)
        p.cyl((hcx, hcy, 1.33), 0.11, 0.06, "#6c767b", PAINT, segs=14)                                     # exhaust fan
        p.cyl((hcx, hcy, 1.361), 0.095, 0.004, "black", segs=14, smooth=False)
        # work head on an arm, copper leads down to the coil, water hoses back to the cabinet
        p.box((XCOIL, 0.24, 0.8), (0.04, 0.14, 0.04), GM, METAL)
        p.box((XCOIL, 0.13, 0.76), (0.14, 0.12, 0.15), HFG, PAINT)
        p.box((XCOIL, 0.24, 0.8), (0.06, 0.12, 0.05), GM, METAL)
        p.beam((XCOIL, 0.31, 0.8), (XCOIL + 0.06, hy0, 0.82), 0.03, GM)
        for s in (-1, 1):
            p.box((XCOIL + s * 0.016, 0.05, 0.665), (0.012, 0.08, 0.07), COP, METAL)
            p.hose((XCOIL + s * 0.03, 0.18, 0.84), (hx0 + 0.05 + 0.04 * (s + 1), hy0, 0.9), 0.08, 0.012, "black", n=8, segs=6)
        helix = [(XCOIL - 0.022 + 0.044 * k / 25, math.sin(k / 25 * 2.5 * math.tau) * (TR + 0.025),
                  ZC + math.cos(k / 25 * 2.5 * math.tau) * (TR + 0.025)) for k in range(26)]
        p.tube(helix, 0.007, COP, METAL, segs=4)
        # impeder: a ferrite rod inside the closing tube, on a water-cooled holder that dips in through the gap
        p.box((0.06, 0.0, 0.88), (0.04, 0.04, 0.12), GM, METAL)
        p.tube([(0.06, 0, 0.82), (0.07, 0, ZC + 0.1), (0.12, 0, ZC + 0.03), (0.2, 0, ZC), (XW + 0.06, 0, ZC)], 0.01, GM, METAL, segs=6)
        p.hose((0.06, 0.02, 0.9), (hx0 + 0.02, hy0, 1.05), 0.1, 0.008, "black", n=8, segs=6)
    part("s3_hf", hf, 68)

    # 0..3: a hand-lever abrasive cut-off; grit and swarf under it, offcuts / 4: a flying saw, yellow guards
    def chop(p):
        p.box((XE, 0.24, (ZBED + 0.72) / 2), (0.05, 0.05, 0.72 - ZBED), OLD, PAINT)                    # post
        p.cyl((XE + 0.03, 0.24, 0.72), 0.03, 0.08, GM, METAL, axis="X", segs=10)                        # pivot
        p.beam((XE + 0.04, 0.24, 0.72), (XE + 0.04, -0.02, 0.77), 0.04, OLD)                            # arm
        p.beam((XE + 0.04, -0.02, 0.77), (XE + 0.04, -0.3, 0.82), 0.025, SD)                            # handle bar
        p.cyl((XE + 0.04, -0.33, 0.83), 0.018, 0.08, RUB, PAINT, axis="Y", segs=8)                      # grip
        p.cyl((XE, 0.0, 0.75), 0.11, 0.004, "#3b3833", METAL, axis="X", segs=24, smooth=False)          # abrasive disc
        p.cyl((XE - 0.003, 0.0, 0.75), 0.035, 0.004, RED, PAINT, axis="X", segs=14, smooth=False)       # its label
        p.cyl((XE + 0.01, 0.0, 0.75), 0.02, 0.02, GM, METAL, axis="X", segs=6, smooth=False)
        half = [(math.cos(a) * 0.125, math.sin(a) * 0.125) for a in [math.radians(-20 + 220 * k / 12) for k in range(13)]]
        p.prism(half, 0.035, OLD, PAINT, plane="YZ", center=(XE + 0.012, 0.0, 0.75))                    # disc guard
        p.cyl((XE + 0.11, 0.14, 0.84), 0.065, 0.16, OLD, PAINT, axis="X", segs=16)                      # motor on the arm
        p.box((XE + 0.04, 0.07, 0.8), (0.03, 0.17, 0.1), OLD, PAINT)                                    # belt guard
        p.heap((0.98, -0.43, 0.0), 0.15, 0.09, 0.05, "#3f3a36", res=10, seed=4)                         # grit and swarf
        p.heap((0.76, -0.4, 0.0), 0.09, 0.07, 0.03, "#4a443e", res=8, seed=6)
        for k in range(3):                                                                              # offcuts
            p.cyl((1.06 - k * 0.05, -0.36 - k * 0.04, TR * 0.9), TR * 0.9, 0.12 - k * 0.02, ST, METAL, axis="X", segs=12, rot=(0, 0, 18 * k - 10))
    part("x4_cutoff", chop, 69)

    def flysaw(p):
        for s in (-1, 1):
            p.box((0.94, s * 0.2, ZBED + 0.04), (0.36, 0.04, 0.03), CH, METAL)                            # rails
            p.box((0.88, s * 0.2, (ZBED + 0.95) / 2 + 0.06), (0.05, 0.05, 0.95 - ZBED - 0.06), YEL, PAINT)  # columns
            p.box((0.88, s * 0.2, ZBED + 0.09), (0.16, 0.07, 0.05), GM, METAL)                           # carriage shoes
            p.box((XE, s * (TR + 0.02), ZC), (0.04, 0.025, 0.05), GM, METAL)                             # clamp jaws
            p.cyl((XE, s * (TR + 0.09), ZC), 0.025, 0.12, "#c7cbcf", METAL, axis="Y", segs=10)           # their cylinders
        p.box((0.88, 0, 0.97), (0.07, 0.46, 0.06), YEL, PAINT)
        p.box((XE, 0, ZC + 0.12), (0.07, 0.3, 0.3), YEL, PAINT)                                         # blade guard
        p.box((XE - 0.036, 0, ZC + 0.12), (0.004, 0.2, 0.18), "black", jitter=0)
        p.cyl((XE + 0.11, 0, 0.78), 0.075, 0.18, BLUE, PAINT, axis="X", segs=16)                        # saw motor
        p.cyl((XE + 0.22, 0, 0.78), 0.07, 0.05, BLUE, PAINT, axis="X", segs=16)
        p.box((XE + 0.05, 0, 0.88), (0.06, 0.08, 0.14), GM, METAL)                                      # feed slide
        p.hose((XE, 0.18, 0.9), (0.95, 0.3, 1.05), 0.08, 0.009, "black", n=8, segs=6)
    part("s4_flysaw", flysaw, 70)

    def guards(p):
        for i, x in enumerate(STANDS):
            zt = ztop(i)
            rg = (zt - ZL) / 2
            p.box((x, 0.3, (ZL + zt) / 2), (2 * rg + 0.06, 0.07, zt - ZL + 2 * rg + 0.06), YEL, PAINT)
            for z in (ZL - rg, zt + rg):
                p.cyl((x, 0.264, z), 0.01, 0.006, GM, METAL, axis="Y", segs=6, smooth=False)
        p.box((-0.14, 0.43, 0.315), (0.62, 0.1, 0.012), YEL, PAINT)                                      # line shaft cover
        for s in (-1, 1):
            p.box((-0.14, 0.43 + s * 0.05, 0.27), (0.62, 0.012, 0.09), YEL, PAINT)
        p.cyl((-0.42, 0.43, 0.26), 0.07, 0.1, YEL, PAINT, axis="X", segs=14)                             # coupling guard
    part("s4_guards", guards, 71)

    # 5: a side-roll stand and a Turk's head straightener after the sizing stand
    def sizing(p):
        x = 0.705
        p.box((x, 0, ZBED + 0.015), (0.1, 0.34, 0.03), GM, METAL)
        for s in (-1, 1):
            p.box((x, s * 0.13, (ZBED + ZC + 0.08) / 2), (0.07, 0.05, ZC + 0.08 - ZBED), OL, PAINT)
            p.cyl((x, s * (TR + 0.04), ZC), 0.04, 0.07, CH, METAL, segs=14)
            p.box((x, s * (TR + 0.04), ZC + 0.05), (0.06, 0.08, 0.03), GM, METAL)
            p.cyl((x, s * 0.175, ZC), 0.016, 0.04, "black", axis="Y", segs=8)
        tx = 0.78
        p.box((tx, 0, ZBED + 0.015), (0.08, 0.3, 0.03), GM, METAL)
        for s in (-1, 1):
            p.box((tx, s * 0.12, ZC), (0.05, 0.03, 0.26), OL, PAINT)
            p.box((tx, 0, ZC + s * 0.12), (0.05, 0.27, 0.03), OL, PAINT)
            p.cyl((tx, 0, ZC + s * (TR + 0.03)), 0.03, 0.04, CH, METAL, axis="Y", segs=12)              # top and bottom rolls
            p.cyl((tx, s * (TR + 0.03), ZC), 0.03, 0.04, CH, METAL, segs=12)                            # side rolls
            p.cyl((tx, s * 0.15, ZC), 0.01, 0.05, CH, METAL, axis="Y", segs=6)
        p.cyl((tx, 0, ZC + 0.155), 0.01, 0.04, CH, METAL, segs=6)
        handwheel(p, (tx, 0, ZC + 0.18), 0.03)
        p.box((tx, 0, ZBED + 0.06), (0.05, 0.05, 0.06), OL, PAINT)
    part("s5_sizing", sizing, 72)

    # 6: a fixed guard in front of the coil, a pull-cord stop wire, an eddy-current weld tester, the stack light
    def rail(p):
        y = -0.5
        posts = (-1.12, -0.86, -0.6)
        for x in posts:
            p.box((x, y, 0.55), (0.04, 0.04, 1.08), YEL, PAINT)
            p.box((x, y, 0.006), (0.1, 0.1, 0.012), GM, METAL)
        p.box(((posts[0] + posts[-1]) / 2, y, 1.07), (posts[-1] - posts[0], 0.035, 0.035), YEL, PAINT)
        for x0, x1 in zip(posts, posts[1:]):                                                      # full-height mesh panels
            p.mesh_panel(((x0 + x1) / 2, y, 0.58), x1 - x0 - 0.045, 0.94, YEL, PAINT, pitch=0.09, bar=0.006, frame=0.022)
    part("s6_rail", rail, 73)

    def cord(p):
        y = -0.31
        for x in STANDS + (XS,):
            p.box((x + 0.06, -0.27, 0.72), (0.02, 0.06, 0.02), GM, METAL)
            p.cyl((x + 0.06, y, 0.72), 0.011, 0.004, GM, METAL, axis="Y", segs=8, smooth=False)
        p.tube([(-0.38, y, 0.72), (0.86, y, 0.72)], 0.004, RED, PAINT, segs=6)
        p.box((0.88, y, 0.68), (0.07, 0.06, 0.12), "#e8b21f", PAINT)                                     # pull-wire switch
        p.box((-0.4, y, 0.68), (0.03, 0.04, 0.1), GM, METAL)
    part("s6_cord", cord, 74)

    def ndt(p):
        x = 0.565
        p.box((x, 0, ZC), (0.05, 0.16, 0.16), "#dcd6c4", PAINT)
        p.cyl((x, 0, ZC), TR + 0.012, 0.052, "#2b2a27", PAINT, axis="X", segs=16)
        p.box((x, 0, ZBED + 0.08), (0.04, 0.04, ZC - 0.08 - ZBED - 0.0), GM, METAL)
        p.cyl((x + 0.05, 0.0, ZC + 0.12), 0.014, 0.06, "#e8b21f", PAINT, segs=8)                          # paint marker
        p.hose((x, 0.08, ZC + 0.04), (0.78, 0.3, 0.55), 0.06, 0.007, "black", n=8, segs=6)
    part("s6_ndt", ndt, 75)

    stack = HDPart("s6_stack", seed=76)
    stack.cyl((0.87, 0.42, 1.33), 0.02, 0.08, SD, METAL, segs=8)
    stack.cyl((0.87, 0.42, 1.385), 0.04, 0.03, GM, METAL, segs=14)
    stack.cyl((0.87, 0.42, 1.615), 0.04, 0.02, GM, METAL, segs=14)
    so = stack.to_object(mats, parent=r)
    for k, (nm, z) in enumerate((("s6_lamp_g", 1.43), ("s6_lamp_a", 1.497), ("s6_lamp_r", 1.564))):
        lp = HDPart(nm, seed=80 + k)
        lp.cyl((0, 0, 0), 0.036, 0.06, "lamp", LAMP, segs=12)
        lp.cyl((0, 0, 0.031), 0.039, 0.006, GM, METAL, segs=12, smooth=False)
        o = lp.to_object(mats, parent=so)
        o.location = (0.87, 0.42, z)

    # ===================================================================================== moving parts
    coil = HDPart("coil", seed=52)
    coil.cyl((0, 0, 0), COIL_R, COIL_W, STRIP, METAL, axis="Y", segs=24)
    for k, rr in enumerate((0.28, 0.23, 0.18)):                                                    # the wraps, seen end on
        coil.cyl((0, 0, 0), rr, COIL_W + 0.002 + 0.001 * k, "#7d858c" if k % 2 == 0 else "#8d949b", METAL, axis="Y", segs=20, smooth=False)
    coil.cyl((0, 0, 0), 0.125, COIL_W + 0.008, "#2b2d30", METAL, axis="Y", segs=16, smooth=False)  # bore
    for s in (-1, 1):                                                                               # mandrel keepers
        coil.cyl((0, s * 0.165, 0), 0.15, 0.014, GM, METAL, axis="Y", segs=16, smooth=False)
        coil.cyl((0, s * 0.175, 0), 0.07, 0.012, SD, METAL, axis="Y", segs=10, smooth=False)
        for k in range(3):
            a = k / 3 * math.tau + 0.3
            coil.cyl((math.cos(a) * 0.11, s * 0.175, math.sin(a) * 0.11), 0.014, 0.012, CH, METAL, axis="Y", segs=6, smooth=False)
    coil.to_object(mats, parent=r).location = COIL

    # forming rolls: tops turned half round (see the docstring), so the same turn runs every roll with the strip
    for i, x in enumerate(STANDS):
        zt = ztop(i)
        rg = (zt - ZL) / 2
        teeth = min(9, int(round(rg / 0.011)))                                                   # coarse, as on an old mill's drive gears
        t = HDPart(f"roller_{i + 1}", seed=90 + i)
        roll(t, top_profile(i), rg, teeth, back=-1)
        o = t.to_object(mats, parent=r)
        o.location = (x, 0, zt)
        o.rotation_euler = (0, 0, math.pi)
        bt = HDPart(f"rollb_{i + 1}", seed=95 + i)
        roll(bt, bottom_profile(i), rg, teeth, back=1)
        bt.cyl((0, 0.36, 0), 0.03, 0.06, ST, METAL, axis="Y", segs=10)                              # into the bevel box
        bt.to_object(mats, parent=r).location = (x, 0, ZL)
    # sizing rolls: a round groove each, no gears (driven by the tube)
    sprof = [(-0.1, 0.088), (-TR * 0.95 - 0.004, 0.088)] + [(TR * 0.95 * k / 2, 0.052 + TR - math.sqrt(TR * TR - (TR * 0.95 * k / 2) ** 2)) for k in range(-2, 3)] + [(TR * 0.95 + 0.004, 0.088), (0.1, 0.088)]
    for nm, z, flip, seed in (("roller_4", zst, True, 98), ("rollb_4", zsb, False, 99)):
        sp = HDPart(nm, seed=seed)
        lathe(sp, sprof, CH, METAL, segs=12)
        sp.cyl((0, 0, 0), 0.022, 0.36, ST, METAL, axis="Y", segs=8)
        sp.cyl((0, -0.175, 0), 0.026, 0.02, GM, METAL, axis="Y", segs=6, smooth=False)
        sp.box((0, -0.186, 0.0), (0.04, 0.004, 0.01), "black", jitter=0)
        o = sp.to_object(mats, parent=r)
        o.location = (XS, 0, z)
        if flip:
            o.rotation_euler = (0, 0, math.pi)

    pipe = HDPart("pipe_out", seed=53)
    pipe.cyl((0, 0, 0), PIPE_R, PIPE_L, ST, METAL, axis="X", segs=16)
    pipe.cyl((PIPE_L / 2 + 0.001, 0, 0), PIPE_R - 0.006, 0.003, "#2b2d30", METAL, axis="X", segs=16, smooth=False)  # its bore
    pipe.box((0, 0, PIPE_R + 0.0005), (PIPE_L, 0.014, 0.002), "#c9ced3", METAL, jitter=0)         # the scarfed seam
    pipe.to_object(mats, parent=r).location = (1.4 - PIPE_L / 2, 0, ZC)                         # at the end of its stroke it reaches 1.4, as the old one did

    beacon = HDPart("beacon", seed=54)
    beacon.cyl((0, 0, -0.04), 0.045, 0.02, GM, METAL, segs=14)
    beacon.dome((0, 0, -0.03), 0.05, "#ff9a1f", LAMP, segs=(14, 4), scale=(1, 1, 1.5))
    beacon.to_object(mats, parent=r).location = (1.03, 0.42, 1.55)

    lamp = HDPart("status_lamp", seed=55)
    lamp.cyl((0, 0, -0.025), 0.05, 0.03, GM, METAL, segs=14)
    lamp.dome((0, 0, -0.01), 0.055, "lamp", LAMP, segs=(14, 4), scale=(1, 1, 1.3))
    lamp.to_object(mats, parent=r).location = (0.87, 0.42, 1.42)

    # ===================================================================================== decal plates
    off = 0.004
    quads = [
        ((-0.18, -0.3 - off, 0.2), 0.24, 0.12, "-Y", UV["danger"]),
        ((0.04, -0.3 - off, 0.2), 0.1, 0.05, "-Y", UV["hands"]),
        ((0.78, -0.3 - off, 0.18), 0.2, 0.075, "-Y", UV["number"]),
        ((bcx, -0.31 - off, ZBED - 0.03), bw, 0.035, "-Y", UV["stripes"]),
        ((1.04, -0.091 - off, 0.45), 0.2, 0.018, "-Y", UV["scale"]),
        ((cx1 + off, ccy, 1.02), 0.13, 0.04, "+X", UV["isolator"]),
        ((ccx + 0.1, cy0 - off, 1.0), 0.09, 0.07, "-Y", UV["ammeter"]),
        ((px - 0.05 + 0.08, py - 0.066, 1.17), 0.06, 0.03, "-Y", UV["start"]),
        ((px - 0.05 + 0.08, py - 0.066, 1.09), 0.06, 0.03, "-Y", UV["stop"]),
        ((px, py - 0.066, 0.96), 0.17, 0.032, "-Y", UV["estop"]),
    ]
    decal("dec_main", quads, mats, sheet, parent=r)
    decal("xt2_dec_maker", [((ccx - 0.04, cy0 - off, 1.14), 0.2, 0.1, "-Y", UV["maker"])], mats, sheet, parent=r)
    decal("t2_dec_maker", [((ccx - 0.04, cy0 - off, 1.14), 0.2, 0.0625, "-Y", UV["tier2"])], mats, sheet, parent=r)
    decal("x2_dec_motor", [((-0.6, 0.43, 0.26 + 0.1 + 0.003), 0.12, 0.05, "+Z", UV["rating_old"])], mats, sheet, parent=r)
    decal("s2_dec_motor", [((-0.6 + 0.02, 0.43, 0.26 + 0.1 + 0.073), 0.12, 0.05, "+Z", UV["rating"])], mats, sheet, parent=r)
    decal("s1_dec_coolant", [((0.55, -0.525 - off, 0.17), 0.14, 0.07, "-Y", UV["air"]),
                             ((0.6, -0.485 - 0.001, 0.33), 0.05, 0.05, "-Y", UV["gauge"])], mats, sheet, parent=r)
    decal("s3_dec_hf", [((0.52, 0.3 - off, 1.12), 0.24, 0.096, "-Y", UV["hv"]),
                        ((0.4, 0.3 - off, 0.86), 0.09, 0.07, "-Y", UV["ammeter"]),
                        ((0.52, 0.3 - off, 0.86), 0.09, 0.07, "-Y", UV["gauge"])], mats, sheet, parent=r)

    anchor("op_spot", (0.1, -1.0, 0), r)
    anchor("out_spot", (1.65, -0.95, 0), r)
    anchor("issue_anchor", (0, 0, 1.75), r)
    anchor("weld_spot", (XW, 0, ZC + 0.05), r)                                                    # the game's weld sparks

    # ===================================================================================== bake and renders
    is_s = lambda o: any(stage_of(a.name)[0] in ("s", "t") for a in _chain(o))
    is_x = lambda o: any(stage_of(a.name)[0] in ("x", "xt") for a in _chain(o))
    meta = {
        "kind": "machine", "budget_kib": 400,
        "hd": {"size": 2048, "final": 1024, "livery": (OL, OLD),
               "encode": {"pos-bits": 12, "uv-bits": 10, "px-mask": 384, "q-mask": 72, "px-normal": 384, "q-normal": 76, "q-decal": 66},
               "ao_passes": [(lambda o: not is_s(o), lambda o: not is_s(o)), (lambda o: not is_x(o), lambda o: is_s(o))],
               "cull": {"static": lambda o: o.name == "pipe_machine_body",
                        "moving": lambda o: any(MOVING.match(a.name) for a in _chain(o))}},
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
                out.append(render.render_preview([o for o in meshes if not o.hide_render], os.path.join(rdir, f"pipe_machine_hd_{tag}.png")))
        for o in meshes:
            o.hide_render = False
        return out
    meta["renders"] = shots
    return r, meta


MOVING = re.compile(r"^(roll(er|b)_\d+|coil|pipe_out|beacon|status_lamp|s6_lamp_.)$")


def _chain(o):
    while o is not None:
        yield o
        o = o.parent
