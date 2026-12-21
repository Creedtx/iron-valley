"""The melt shop, HD (build 0.58): the Level 8 furnace house made a building you walk into and watch steel being made
in (the user's bug 7, approved 18 Dec 2026: plans/melt_shop_plan.png). Same footprint as the 0.40 brick box (game.js
FURN, x -25.0..-15.5, z -17.5..-8.5). Drawn as the HD buildings are: one baked atlas (R occlusion, G wear, B grime) and
a normal map; brick and the corrugated sheet from the game's building shader (vertex alpha flags).

Where it stands: the game places the origin at world (OX, OZ) = (-20.25, -13.0). Blender X = world x - OX, Blender
Y = -(world z - OZ), Z up. So the railway siding (north) is Blender +Y and the camera's side (south, the cooling bed)
is -Y. The coordinates below are written in world metres (x, y up, z) and turned into Blender's by W() / B().

What it is: a steel portal-framed shed of 1975, a red engineering-brick dado to 2 m and dark grey plastisol-coated
corrugated sheet above, a duo-pitch roof with a louvred ridge monitor for the fume, an overhead travelling crane on
runway beams along the north and south walls. Inside, behind a yellow railing (the hot zone, which nobody walks into):
a 10 t electric arc furnace on its tilting cradle, three graphite electrodes through its refractory roof on copper
arms from three masts, flexible cables to the bus from the 11 kV plinth outside the west wall, the fourth-hole elbow
under the fixed fume duct (a gap between them, so the furnace can tilt) to a steel stack outside the west wall, the
tap spout to the east over the ladle car's rails, the slag door to the south with the second operator's platform
before it, a slag pot; the ladle car on its rails from the tap position south to the casting position, its ladle on
trunnions so it tips to pour into the tundish of a one-strand caster, whose strand runs out on a roller table through
the south wall to the cooling bed. The charging conveyor from the raw-store bays comes in through the east wall and
drops through a chute onto the furnace roof. In the north-east corner the glazed control pulpit (the first operator
at the console, three ammeters for the arcs). A walkway from a sliding door in the south wall runs north along the
east wall to a viewing spot by the pulpit (the owner, Joe the foreman).

Nodes the game drives: ms_south (the south wall) and ms_roof (the roof, its monitor and the pulpit's roof) fade as the
owner comes in; ms_tilt (an empty on the tilt pivot: the furnace tilts east to tap), ms_elec under it (an empty: the
electrodes and their arms rise and fall), ms_ladle (an empty: the ladle car runs along z), ms_tip under it (an empty
on the trunnions: the ladle tips south to pour), ms_crane (an empty: the crane bridge). The pivots are empties because
the exporter moves a mesh node's origin to suit its quantisation grid; an empty's origin stays put. Anchors: arc_spot
and spout_tip (in ms_tilt), melt_spot and ladle_lip (in ms_tip), cast_spot and strand_spot (the caster), stack_top,
sign_spot (on the south wall over the door, for the game's name board).
"""
import math
import os

import bpy
import numpy as np

from ivlib import hd as hdlib
from ivlib import render
from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root

BRICK, CORR = 3, 4
FLAGS = {"IV_Brick": 1.0, "IV_Corr": 0.75}

OX, OZ = -20.25, -13.0
X0, X1, Z0, Z1 = -25.0, -15.5, -17.5, -8.5      # outer faces: west, east, north (the siding), south (the camera)
T = 0.25
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
DADO, EAVE, RIDGE, RZ = 2.0, 6.2, 7.0, -13.0    # the brick to 2 m, the eaves, the ridge (along x at z -13)
FLOOR = 0.02
RAIL_X = -17.7                                  # the railing between the hot zone and the walkway
DOOR = (-17.2, -16.0)                           # the walkway's door in the south wall
GATE = (-12.6, -11.9)                           # the railing's gate (z), on the second operator's way to the platform
TABLE = (-20.9, -19.5)                          # the roller table's opening in the south wall
TILT = (-21.1, 0.5, -14.0)                      # the furnace's tilt pivot (world x, y, z)
FX, FZ, FR = -22.4, -14.0, 1.5                  # the furnace
LADLE = (-20.2, -14.0)                          # the ladle car at the tap position
TRUN = 1.0                                      # the ladle's trunnions
ELEC = [(-22.88, -14.0), (-22.16, -14.42), (-22.16, -13.58)]
MASTS = (-14.6, -14.0, -13.4)                   # the masts' z, all at x MAST_X
MAST_X = -24.35
ELEC_Y = 4.0                                    # the electrode arms
PLAT = (-23.4, -12.4, -21.4, -11.6, 0.45)       # the slag-door platform
PULPIT = (-18.4, -17.25, -15.75, -14.6)
PDOOR = (-16.45, -15.85)                        # the pulpit's door, in its south face
SEAT = (-17.35, -15.6)
STACK = (-26.0, -16.4)
CRANE = (-23.9, 5.6, -13.0)                     # parked over the masts, clear of the view down on the furnace

BRICK_C, CLAD, CLAD_IN, ROOF_C = "#7a4632", "#58615e", "#8f958e", "#4a4e4f"
FRAME, CONC, HOTF, PLATE = "#4d5a62", "#8e897f", "#6a655d", "#55575a"
YEL, YEL_D, RED, CREAM = "#e0b020", "#1d1d1d", "#b3261e", "#c9c3b0"
SHELL, PANEL, REFR, GRAPH, COPPER = "#3c3e40", "#55595c", "#a39a8c", "#2e2e30", "#a8683a"
LADLE_C, CAR_C, CABLE, STACK_C = "#3a3c3e", "#c9a227", "#1c1c1c", "#5a3a2e"
GLASS = "lamp"
DUST_COL = "#4a4640"                            # soot and scale


def W(x, z):
    return (x - OX, -(z - OZ))


def B(x, y, z):
    a, b = W(x, z)
    return (a, b, y)


def wbox(p, x0, z0, x1, z1, y0, y1, color, mat=PAINT, **kw):
    x0, x1 = sorted((x0, x1))
    z0, z1 = sorted((z0, z1))
    (a, b), (c, d) = W(x0, z1), W(x1, z0)
    p.box(((a + c) / 2, (b + d) / 2, (y0 + y1) / 2), (c - a, d - b, y1 - y0), color, mat, **kw)


def wcyl(p, x, z, y0, r, h, color, mat=PAINT, **kw):
    a, b = W(x, z)
    p.cyl((a, b, y0 + h / 2), r, h, color, mat, **kw)


def xcyl(p, x0, x1, y, z, r, color, mat=METAL, **kw):
    a, b = W((x0 + x1) / 2, z)
    p.cyl((a, b, y), r, abs(x1 - x0), color, mat, axis="X", **kw)


def zcyl(p, x, y, z0, z1, r, color, mat=METAL, **kw):
    a, b = W(x, (z0 + z1) / 2)
    p.cyl((a, b, y), r, abs(z1 - z0), color, mat, axis="Y", **kw)


def wtube(p, pts, r, color, mat=METAL, **kw):
    p.tube([B(*q) for q in pts], r, color, mat, **kw)


def wbeam(p, a, b, t, color, mat=METAL, **kw):
    p.beam(B(*a), B(*b), t, color, mat, **kw)


def under(part, mats, empty, piv):
    """the part's mesh under a pivot empty: its geometry is in world metres, the empty stands at piv"""
    o = part.to_object(mats, pivot=B(*piv), parent=empty)
    o.location = (0.0, 0.0, 0.0)
    return o


def rel(a, b):
    return tuple(x - y for x, y in zip(B(*a), B(*b)))


# ------------------------------------------------------------------------------------------------- pieces
def chair(p, x, z, face, seat="#3e4a3a"):
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
    wcyl(p, x, z, FLOOR, 0.26, 0.04, "#2a2a2a", METAL, segs=10)
    wcyl(p, x, z, FLOOR + 0.04, 0.03, 0.34, "#9a9ea0", METAL, segs=6)
    wbox(p, x - 0.23, z - 0.23, x + 0.23, z + 0.23, 0.41, 0.49, seat, PAINT, jitter=0.02)
    bx, bz = x - dx * 0.21, z - dz * 0.21
    if dx:
        wbox(p, bx - 0.04, bz - 0.22, bx + 0.04, bz + 0.22, 0.49, 0.94, seat, PAINT, jitter=0.02)
    else:
        wbox(p, bx - 0.22, bz - 0.04, bx + 0.22, bz + 0.04, 0.49, 0.94, seat, PAINT, jitter=0.02)


def railing_z(p, x, z0, z1, h=1.1, posts=1.2):
    """a handrail along z at x: posts, the top and knee rails, a toe board"""
    n = max(1, round((z1 - z0) / posts))
    for k in range(n + 1):
        z = z0 + (z1 - z0) * k / n
        wbox(p, x - 0.025, z - 0.025, x + 0.025, z + 0.025, FLOOR, h, YEL, PAINT)
    for y in (h - 0.04, h * 0.5):
        zcyl(p, x, y, z0, z1, 0.022, YEL, PAINT, segs=6)
    wbox(p, x - 0.01, z0, x + 0.01, z1, FLOOR, 0.12, YEL, PAINT)


def louvres(p, side, a0, a1, y0, y1, n=6):
    """a louvred band in an outer wall (side 'w', 'e'): a dark frame, slats sloping out"""
    x = X0 if side == "w" else X1
    xo = x - 0.03 if side == "w" else x + 0.03
    wbox(p, min(x, xo) - 0.01, a0, max(x, xo) + 0.01, a1, y0, y1, "#2b2e30", METAL, jitter=0.0)
    for k in range(n):
        y = y0 + 0.06 + (y1 - y0 - 0.12) * (k + 0.5) / n
        a, b = W(xo + (-0.04 if side == "w" else 0.04), (a0 + a1) / 2)
        p.box((a, b, y), (0.12, a1 - a0 - 0.06, 0.02), CLAD, METAL, rot=(0, 35 if side == "w" else -35, 0))


def gable(p, x, t, color, mat):
    """the triangle over the eaves at a gable wall (along z), x its outer face, t its thickness inwards"""
    a = W(x, 0)[0] + (t / 2 if x < OX else -t / 2)
    y0, y1 = W(0, Z0)[1] + 0.0, W(0, Z1)[1]
    p.prism([(y1, EAVE), (y0, EAVE), (0.0, RIDGE)], t, color, mat, plane="YZ", offset=a)


# ------------------------------------------------------------------------------------------------- build
def build(mats):
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    r = root("melt_shop_hd")
    shell = HDPart("ms_shell", seed=5901)
    south = HDPart("ms_south", seed=5902)
    roof = HDPart("ms_roof", seed=5903)
    fur = HDPart("ms_furnace", seed=5904)
    elec = HDPart("ms_elec_m", seed=5905)
    car = HDPart("ms_car_m", seed=5906)
    ladle = HDPart("ms_ladle_m", seed=5907)
    crane = HDPart("ms_crane_m", seed=5908)

    # ================================================================================= the slab and the floor
    wbox(shell, X0 - 0.12, Z0 - 0.12, X1 + 0.12, Z1 + 0.12, -0.12, FLOOR - 0.006, CONC, PAINT, jitter=0.02)
    wbox(shell, XI0, ZI0, RAIL_X, ZI1, FLOOR - 0.006, FLOOR, HOTF, PAINT, jitter=0.02)                      # the hot zone, scaled and dark
    for x0, z0, x1, z1 in ((-24.6, -16.0, -20.6, -12.0), (-21.0, -15.5, -19.4, -9.9)):                    # steel floor plates
        wbox(shell, x0, z0, x1, z1, FLOOR, FLOOR + 0.008, PLATE, METAL, jitter=0.04)
    # the walkway: yellow lines either side, the viewing spot by the pulpit, an arrow in from the door
    for x in (RAIL_X + 0.12, XI1 - 0.1):
        wbox(shell, x - 0.04, PULPIT[3] + 0.05, x + 0.04, ZI1 - 0.02, FLOOR, FLOOR + 0.004, YEL, PAINT, jitter=0.0)
    a, b = W(-16.85, -13.85)
    shell.ring((a, b, FLOOR + 0.003), 0.36, 0.28, 0.006, YEL, PAINT, axis="Z", segs=20)
    for k in range(3):
        z = -9.6 - k * 1.4
        wbox(shell, -16.7, z - 0.3, -16.5, z + 0.1, FLOOR, FLOOR + 0.004, YEL, PAINT, jitter=0.0)

    # ================================================================================= the walls (north, east, west)
    def wall(p, side, holes=()):
        """brick to DADO through the wall's thickness (above a low opening too), a flashing on it, then the corrugated
        sheet at the outer face to the eaves with its pale backing coat just inside; holes: [(a0, a1, top)]"""
        if side in "ns":
            band = (Z0, ZI0) if side == "n" else (ZI1, Z1)
            out = (Z0, Z0 + 0.07) if side == "n" else (Z1 - 0.07, Z1)
            inn = (Z0 + 0.07, Z0 + 0.08) if side == "n" else (Z1 - 0.08, Z1 - 0.07)
            lo, hi = X0, X1

            def seg(a0, a1, y0, y1, col, mat, b=band):
                wbox(p, a0, b[0], a1, b[1], y0, y1, col, mat, jitter=0.02)
        else:
            band = (X0, XI0) if side == "w" else (XI1, X1)
            out = (X0, X0 + 0.07) if side == "w" else (X1 - 0.07, X1)
            inn = (X0 + 0.07, X0 + 0.08) if side == "w" else (X1 - 0.08, X1 - 0.07)
            lo, hi = Z0, Z1

            def seg(a0, a1, y0, y1, col, mat, b=band):
                wbox(p, b[0], a0, b[1], a1, y0, y1, col, mat, jitter=0.02)
        fl = (band[0] - 0.02, band[1] + 0.02)
        cur = lo
        for a0, a1, top in sorted(holes) + [(hi, hi, EAVE)]:
            if a0 - cur > 0.005:
                seg(cur, a0, 0.0, DADO, BRICK_C, BRICK)
                seg(cur, a0, DADO, DADO + 0.04, CLAD, METAL, fl)
                seg(cur, a0, DADO + 0.04, EAVE, CLAD, CORR, out)
                seg(cur, a0, DADO + 0.04, EAVE - 0.05, CLAD_IN, PAINT, inn)
            if a1 > a0:
                if top < DADO:
                    seg(a0, a1, top, DADO, BRICK_C, BRICK)
                    seg(a0, a1, DADO, DADO + 0.04, CLAD, METAL, fl)
                y = max(top, DADO + 0.04)
                seg(a0, a1, y, EAVE, CLAD, CORR, out)
                seg(a0, a1, y, EAVE - 0.05, CLAD_IN, PAINT, inn)
            cur = a1
        if side in "we":
            gable(p, X0 if side == "w" else X1, 0.07, CLAD, CORR)
    wall(shell, "n")
    wall(shell, "e")
    wall(shell, "w")
    louvres(shell, "w", -15.8, -9.1, 4.7, 5.8, 5)
    louvres(shell, "e", -13.0, -9.2, 4.7, 5.8, 6)
    # the frame: universal columns in the walls' line, the crane's runway beams on brackets along the north and south
    for x in (-24.87, -21.4, -15.63):
        for z in (-17.37, -8.63):
            wbox(shell if z < -13 else south, x - 0.12, z - 0.12, x + 0.12, z + 0.12, DADO, EAVE, FRAME, METAL)
    for z in (-17.0, -9.0):
        p = shell if z < -13 else south
        wbox(p, XI0, z - 0.11, XI1, z + 0.11, 5.12, 5.6, FRAME, METAL)
        wbox(p, XI0, z - 0.04, XI1, z + 0.04, 5.6, 5.66, "#8a8f94", METAL)                                  # the crane rail
        for x in (-24.6, -21.4, -15.9):
            zz = -17.25 if z < -13 else -8.75
            wbox(p, x - 0.08, min(z, zz), x + 0.08, max(z, zz), 4.9, 5.12, FRAME, METAL)                    # brackets

    # ================================================================================= the south wall (it fades)
    holes = [(DOOR[0], DOOR[1], 2.25), (TABLE[0], TABLE[1], 1.35)]
    wall(south, "s", holes)
    for a0, a1, top in holes:                                                                               # steel frames round the openings
        for x in (a0, a1):
            wbox(south, x - 0.05, ZI1 - 0.02, x + 0.05, Z1 + 0.02, FLOOR, top, FRAME, METAL)
        wbox(south, a0 - 0.05, ZI1 - 0.02, a1 + 0.05, Z1 + 0.02, top, top + 0.12, FRAME, METAL)
    # the sliding door, run back west along the outside of the wall on its track
    wbox(south, -18.5, Z1, -17.15, Z1 + 0.05, FLOOR, 2.2, "#5e6a6c", CORR, jitter=0.02)
    wbox(south, -18.55, Z1, -15.8, Z1 + 0.07, 2.22, 2.3, "#2b2e30", METAL)
    wbox(south, -18.45, Z1 + 0.04, -18.35, Z1 + 0.07, 0.9, 1.3, "#1d1d1d", METAL)                         # its handle
    # a hood over the roller table's opening, the fire point, a hard-hat plate and DANGER by the door
    wbox(south, TABLE[0] - 0.1, Z1, TABLE[1] + 0.1, Z1 + 0.35, 1.45, 1.6, FRAME, METAL)
    wcyl(south, -15.78, Z1 + 0.06, 0.6, 0.075, 0.5, RED, METAL, segs=10)
    wbox(south, -15.9, Z1, -15.62, Z1 + 0.02, 0.5, 1.2, RED, PAINT)
    wbox(south, -17.95, Z1 + 0.05, -17.55, Z1 + 0.07, 1.35, 1.75, "#2a5aa8", PAINT)
    wbox(south, -17.92, Z1 + 0.07, -17.58, Z1 + 0.075, 1.38, 1.72, "#e8e4d8", PAINT)
    wbox(south, -15.95, Z1 + 0.0, -15.6, Z1 + 0.02, 1.4, 1.75, "#e8b21f", PAINT)
    anchor("sign_spot", B(-20.25, 4.55, Z1 + 0.08), r)

    # ================================================================================= the roof (it fades)
    ang = math.degrees(math.atan2(RIDGE - EAVE, (Z1 - Z0) / 2))
    L = math.hypot((Z1 - Z0) / 2 + 0.35, (RIDGE - EAVE) * (1 + 0.35 / ((Z1 - Z0) / 2)))
    for s in (1, -1):                                                                                       # north (+Y) and south slopes
        yc = s * L / 2 * math.cos(math.radians(ang))
        zc = RIDGE - (RIDGE - EAVE) * (abs(yc) / ((Z1 - Z0) / 2)) + 0.03
        roof.box((W(OX, 0)[0], yc, zc), (X1 - X0 + 0.5, L, 0.06), ROOF_C, CORR, rot=(-s * ang, 0, 0), jitter=0.02)
        yg = s * ((Z1 - Z0) / 2 + 0.38)
        roof.box((0.0, yg, EAVE - 0.1), (X1 - X0 + 0.5, 0.14, 0.12), "#2b2e30", METAL)                      # the gutters
    for x in (-21.4,):                                                                                        # the mid truss
        for zs in (Z0, Z1):
            wbeam(roof, (x, EAVE, zs + (0.15 if zs < -13 else -0.15)), (x, RIDGE - 0.12, RZ), 0.2, FRAME)
        wbox(roof, x - 0.07, Z0 + 0.15, x + 0.07, Z1 - 0.15, EAVE - 0.08, EAVE + 0.1, FRAME, METAL)
    # the ridge monitor: louvred sides, its own little roof
    mx0, mx1, mz0, mz1 = -24.2, -16.3, -13.8, -12.2
    for z in (mz0, mz1):
        wbox(roof, mx0, z - 0.03, mx1, z + 0.03, RIDGE - 0.15, RIDGE + 0.6, "#2b2e30", METAL, jitter=0.0)
        for k in range(4):
            a, b = W((mx0 + mx1) / 2, z + (-0.05 if z < RZ else 0.05))
            roof.box((a, b, RIDGE + k * 0.17), (mx1 - mx0, 0.13, 0.02), CLAD, METAL, rot=(32 if z < RZ else -32, 0, 0))
    for x in (mx0, mx1):
        wbox(roof, x - 0.03, mz0, x + 0.03, mz1, RIDGE - 0.15, RIDGE + 0.6, CLAD, CORR)
    for s in (1, -1):
        half = (mz1 - mz0) / 2 + 0.25
        roof.box((W((mx0 + mx1) / 2, 0)[0], s * half / 2, RIDGE + 0.72), (mx1 - mx0 + 0.3, half + 0.02, 0.05), ROOF_C, CORR, rot=(-s * 14, 0, 0))
    # the pulpit's roof
    wbox(roof, PULPIT[0] - 0.08, ZI0, XI1, PULPIT[3] + 0.08, 2.36, 2.48, "#4a4e4f", METAL)

    # ================================================================================= the pulpit (north-east)
    px0, pz0, px1, pz1 = PULPIT
    wbox(shell, px0, pz0, px0 + 0.08, pz1, FLOOR, 1.0, CREAM, PAINT)                                       # west face: panel, glass
    wbox(shell, px0, pz1 - 0.08, PDOOR[0], pz1, FLOOR, 1.0, CREAM, PAINT)                                   # south face, to the door
    wbox(shell, PDOOR[1], pz1 - 0.08, px1, pz1, FLOOR, 2.36, CREAM, PAINT)
    wbox(shell, px0, pz0, px0 + 0.08, pz1, 2.2, 2.36, CREAM, PAINT)                                       # the headers
    wbox(shell, px0, pz1 - 0.08, PDOOR[1], pz1, 2.2, 2.36, CREAM, PAINT)
    for z in np.linspace(pz0 + 0.02, pz1 - 0.02, 4):                                                       # mullions
        wbox(shell, px0, z - 0.03, px0 + 0.08, z + 0.03, 1.0, 2.2, "#3b3f42", METAL)
    for x in np.linspace(px0 + 0.02, PDOOR[0], 3):
        wbox(shell, x - 0.03, pz1 - 0.08, x + 0.03, pz1, 1.0, 2.2, "#3b3f42", METAL)
    wbox(shell, px0 + 0.03, pz0, px0 + 0.05, pz1, 1.02, 2.18, GLASS, LAMP, jitter=0.0)
    wbox(shell, px0, pz1 - 0.05, PDOOR[0], pz1 - 0.03, 1.02, 2.18, GLASS, LAMP, jitter=0.0)
    for x in PDOOR:                                                                                         # the door's frame, its leaf open in
        wbox(shell, x - 0.03, pz1 - 0.09, x + 0.03, pz1 + 0.01, FLOOR, 2.1, "#3b3f42", METAL)
    wbox(shell, PDOOR[0], pz1 - 0.09, PDOOR[1], pz1 + 0.01, 2.1, 2.2, "#3b3f42", METAL)
    wbox(shell, PDOOR[1] - 0.05, pz1 - 0.68, PDOOR[1], pz1 - 0.1, FLOOR, 2.05, CREAM, PAINT)
    # the console along the west window, the ammeters on the north wall, the chair
    wbox(shell, px0 + 0.1, pz0 + 0.1, px0 + 0.62, pz1 - 0.25, FLOOR, 0.78, "#5b6e5a", PAINT, jitter=0.02)
    a, b = W(px0 + 0.4, (pz0 + pz1) / 2 - 0.08)
    shell.box((a, b, 0.86), (0.32, pz1 - pz0 - 0.4, 0.06), "#4a5a4a", PAINT, rot=(0, 28, 0))
    for k in range(9):
        z = pz0 + 0.35 + k * 0.24
        a, b = W(px0 + 0.38, z)
        shell.cyl((a, b, 0.9), 0.03, 0.03, ("#c0392b", "#2e8b57", "#e8b21f")[k % 3], PAINT, segs=8, rot=(0, 28, 0))
        a, b = W(px0 + 0.5, z + 0.1)
        shell.box((a, b, 0.86), (0.05, 0.05, 0.08), "#1d1d1d", METAL, rot=(0, 28, 0))
    wbox(shell, -17.7, pz0, -16.1, pz0 + 0.04, 1.3, 2.05, "#2b2f33", METAL)
    for k in range(3):
        a, b = W(-17.45 + k * 0.53, pz0 + 0.04)
        shell.cyl((a, b, 1.75), 0.17, 0.02, "#ece4d0", PAINT, axis="Y", segs=14)
        a, b = W(-17.45 + k * 0.53 + 0.05, pz0 + 0.05)
        shell.box((a, b, 1.78), (0.12, 0.004, 0.012), "#1d1d1d", PAINT, rot=(0, -35 + k * 20, 0))
        wbox(shell, -17.5 + k * 0.53, pz0 + 0.04, -17.4 + k * 0.53, pz0 + 0.05, 1.45, 1.5, "#c0392b", PAINT)
    chair(shell, SEAT[0], SEAT[1], "w")
    wbox(shell, -16.3, pz0 + 0.05, -15.85, pz0 + 0.45, FLOOR, 0.72, "#6d7357", PAINT)                      # a cupboard, the phone on it
    wbox(shell, -16.2, pz0 + 0.12, -16.0, pz0 + 0.32, 0.72, 0.8, "#1b1b1b", PAINT)

    # ================================================================================= the railing, the gate, the signs
    railing_z(shell, RAIL_X, PULPIT[3], GATE[0])
    railing_z(shell, RAIL_X, GATE[1], ZI1)
    for z in GATE:
        wbox(shell, RAIL_X - 0.04, z - 0.04, RAIL_X + 0.04, z + 0.04, FLOOR, 1.12, YEL, PAINT)
    for y in (1.06, 0.55):                                                                                  # the gate, swung open into the hot zone
        xcyl(shell, RAIL_X - 0.68, RAIL_X - 0.04, y, GATE[0] + 0.02, 0.02, YEL, PAINT, segs=6)
    wbox(shell, RAIL_X - 0.7, GATE[0] - 0.01, RAIL_X - 0.65, GATE[0] + 0.05, FLOOR + 0.05, 1.08, YEL, PAINT)
    for z, col in ((-10.2, RED), (-13.6, RED)):                                                             # DANGER: MOLTEN METAL
        wbox(shell, RAIL_X + 0.0, z - 0.22, RAIL_X + 0.02, z + 0.22, 0.7, 1.0, col, PAINT)
        wbox(shell, RAIL_X + 0.02, z - 0.19, RAIL_X + 0.025, z + 0.19, 0.78, 0.92, "#ece4d0", PAINT)

    # ================================================================================= the rails, the caster, the roller table
    for x in (LADLE[0] - 0.5, LADLE[0] + 0.5):
        wbox(shell, x - 0.04, -15.45, x + 0.04, -10.6, FLOOR, FLOOR + 0.05, "#8a8f94", METAL)
    wbox(shell, LADLE[0] - 0.6, -15.6, LADLE[0] + 0.6, -15.45, FLOOR, 0.35, "#b3261e", METAL)              # the buffer stop
    # the tundish on its stand, the mould under it (water to it), the strand's first rolls
    tz0, tz1 = -10.55, -9.95
    for x in (-20.7, -19.7):
        for z in (tz0 + 0.05, tz1 - 0.05):
            wbox(shell, x - 0.04, z - 0.04, x + 0.04, z + 0.04, FLOOR, 0.62, FRAME, METAL)
    wbox(shell, -20.75, tz0, -19.65, tz1, 0.62, 0.92, "#4a3a30", METAL, jitter=0.02)
    wbox(shell, -20.65, tz0 + 0.06, -19.75, tz1 - 0.06, 0.9, 0.93, REFR, PAINT)
    wbox(shell, -20.42, tz0 + 0.15, -19.98, tz1 + 0.12, 0.3, 0.62, "#a8683a", METAL)
    shell.hose(B(-19.98, 0.45, -10.0), B(-18.9, 0.05, -10.6), 0.05, 0.035, "#2a2a2a", METAL, n=8, segs=6)
    anchor("cast_spot", B(-20.2, 0.93, -10.25), r)
    anchor("strand_spot", B(-20.2, 0.58, -9.9), r)
    # the run-out roller table: through the wall to the cooling bed (outside, in the shell: it stays when the wall fades)
    rz0, rz1 = -9.85, -7.55
    for x in (-20.78, -19.62):
        wbox(shell, x - 0.04, rz0, x + 0.04, rz1, 0.12, 0.46, FRAME, METAL)
    for z in np.arange(rz0 + 0.12, rz1, 0.3):
        xcyl(shell, -20.72, -19.68, 0.48, z, 0.06, "#8a8f94", METAL, segs=8)
    for z in (rz0 + 0.2, -8.95, -8.1, rz1 - 0.15):
        for x in (-20.78, -19.62):
            wbox(shell, x - 0.05, z - 0.05, x + 0.05, z + 0.05, FLOOR, 0.14, FRAME, METAL)

    # ================================================================================= the platform, the slag pot, the rack, the preheater
    x0, z0, x1, z1, h = PLAT
    wbox(shell, x0, z0, x1, z1, FLOOR, h, PLATE, METAL, jitter=0.02)
    for x in (x0, x1):
        wbox(shell, x - 0.03, z1 - 0.03, x + 0.03, z1 + 0.03, h, h + 1.05, YEL, PAINT)
    xcyl(shell, x0, x1, h + 1.02, z1, 0.022, YEL, PAINT, segs=6)
    xcyl(shell, x0, x1, h + 0.55, z1, 0.022, YEL, PAINT, segs=6)
    for k in range(2):                                                                                      # two steps up from the east
        wbox(shell, x1, z0 + 0.05, x1 + 0.28 - k * 0.14, z1 - 0.05, FLOOR, 0.15 + k * 0.15, PLATE, METAL)
    wcyl(shell, -24.05, -11.3, FLOOR, 0.42, 0.62, "#3d3a36", METAL, segs=14, radius2=0.5)                  # the slag pot
    wcyl(shell, -24.05, -11.3, 0.6, 0.47, 0.04, "#6a5a48", PAINT, segs=14)
    for z in (-17.12, -16.72):                                                                              # spare electrodes on their rack
        wbox(shell, -20.95, z - 0.04, -18.55, z + 0.04, FLOOR, 0.12, FRAME, METAL)
    for k, (y, dz) in enumerate(((0.24, -0.15), (0.24, 0.15), (0.47, 0.0))):
        xcyl(shell, -20.9, -18.7, y, -16.92 + dz, 0.12, GRAPH, METAL, segs=10)
    for x in (-20.8, -18.85):
        wbox(shell, x - 0.04, -17.15, x + 0.04, -16.7, FLOOR, 0.6, FRAME, METAL)
    # the spare ladle on its stand under the gas preheater's lid
    wbox(shell, -24.4, -10.1, -22.8, -9.0, FLOOR, 0.3, FRAME, METAL)
    wcyl(shell, -23.6, -9.55, 0.3, 0.5, 0.85, LADLE_C, METAL, segs=16, radius2=0.6)
    wcyl(shell, -23.6, -9.55, 1.15, 0.62, 0.08, REFR, PAINT, segs=16)
    wbox(shell, -24.62, -9.7, -24.45, -9.4, FLOOR, 2.1, FRAME, METAL)
    wbeam(shell, (-24.53, 2.0, -9.55), (-23.6, 1.6, -9.55), 0.1, FRAME)
    wcyl(shell, -23.6, -9.55, 1.28, 0.66, 0.18, "#5a4a40", METAL, segs=16, radius2=0.5)
    wtube(shell, [(-24.5, 1.95, -9.4), (-24.62, 1.95, -9.0), (-24.62, 0.3, -8.85)], 0.04, "#c0392b", METAL, segs=6)

    # ================================================================================= the charging belt, the fume duct, the stack
    # the belt in through the east wall at 2.9 m, rising west over the walkway, the chute down to the furnace roof
    a0, a1, y0, y1 = XI1 + 0.25, -20.55, 2.9, 4.05
    run = a1 - a0
    ang_b = math.degrees(math.atan2(y1 - y0, abs(run)))
    Lb = math.hypot(run, y1 - y0)
    a, b = W((a0 + a1) / 2, -14.0)
    shell.box((a, b, (y0 + y1) / 2), (Lb, 0.7, 0.12), "#2b2f33", METAL, rot=(0, ang_b, 0))
    for s in (-1, 1):
        shell.box((a, b + s * 0.38, (y0 + y1) / 2 + 0.12), (Lb, 0.04, 0.22), FRAME, METAL, rot=(0, ang_b, 0))
    for x in (-17.0, -19.0):                                                                                # hangers from the roof frame
        y = y0 + (y1 - y0) * (x - a0) / run
        for dz in (-0.42, 0.42):
            wbox(shell, x - 0.02, -14.0 + dz - 0.02, x + 0.02, -14.0 + dz + 0.02, y, EAVE, FRAME, METAL)
    wbox(shell, X1, -14.5, X1 + 0.35, -13.5, 2.6, 3.5, FRAME, METAL)                                       # the hood outside, round the belt
    wtube(shell, [(-20.5, 4.0, -14.0), (-21.0, 3.6, -14.0), (-21.45, 3.05, -14.0)], 0.2, "#4a4c4e", METAL, segs=10)
    # the fume duct: from over the fourth-hole elbow (a gap, so the furnace tilts) up, north and out to the stack
    wtube(shell, [(-23.05, 3.55, -14.85), (-23.05, 4.3, -15.25), (-23.05, 4.95, -16.0), (-23.4, 5.05, -16.38), (-25.5, 5.05, -16.4), (-25.75, 5.05, -16.4)], 0.32, "#5b5f62", METAL, segs=14)
    wcyl(shell, STACK[0], STACK[1], -0.05, 0.5, 0.35, CONC, PAINT, segs=6)
    wcyl(shell, STACK[0], STACK[1], 0.3, 0.42, 12.8, STACK_C, METAL, segs=16, radius2=0.36)
    for y in (3.5, 6.5, 9.5, 12.4):
        wcyl(shell, STACK[0], STACK[1], y, 0.46 - y * 0.005, 0.12, "#3a2a22", METAL, segs=16)
    wcyl(shell, STACK[0], STACK[1], 12.95, 0.4, 0.2, "#1d1d1d", METAL, segs=16)
    for k in range(18):                                                                                     # the ladder up its south side
        y = 0.6 + k * 0.7
        rr = 0.44 - y * 0.0045
        wbox(shell, STACK[0] - 0.18, STACK[1] + rr, STACK[0] + 0.18, STACK[1] + rr + 0.03, y, y + 0.03, "#2b2e30", METAL)
    for dx in (-0.2, 0.2):
        wbox(shell, STACK[0] + dx - 0.02, STACK[1] + 0.42, STACK[0] + dx + 0.02, STACK[1] + 0.46, 0.5, 12.9, "#2b2e30", METAL)
    anchor("stack_top", B(STACK[0], 13.2, STACK[1]), r)
    # the bus from the 11 kV plinth: a duct on two posts into the west wall, the tubes through it to the masts
    wbox(shell, -26.55, -13.25, X0, -12.75, 3.45, 3.8, "#55613a", METAL)
    for x in (-26.45,):
        wbox(shell, x - 0.07, -13.07, x + 0.07, -12.93, 0.0, 3.45, FRAME, METAL)
    for z in MASTS:
        xcyl(shell, XI0, XI0 + 0.15, 4.6, z, 0.06, COPPER, METAL, segs=8)
    wbox(shell, XI0, -14.9, XI0 + 0.08, -13.1, 3.4, 4.75, "#55613a", METAL)

    # ================================================================================= the furnace (it tilts) and its electrodes
    # the cradle and the rockers stay on the floor; the shell, the roof, the spout, the slag door and the masts tilt
    for z in (-15.0, -13.0):
        wbox(shell, -24.2, z - 0.18, -20.9, z + 0.18, FLOOR, 0.22, FRAME, METAL)                          # the rocker rails
        a = W(0, z)[1]
        pts = [(W(x, 0)[0], y) for x, y in ((-24.0, 0.5), (-23.2, 0.32), (-22.2, 0.24), (-21.2, 0.28), (-20.95, 0.5))]
        fur.prism(pts, 0.25, FRAME, METAL, plane="XZ", offset=a)                                         # the rockers
    wbox(fur, -24.7, -15.0, -20.9, -13.0, 0.48, 0.62, FRAME, METAL)                                        # the tilting platform
    wcyl(fur, FX, FZ, 0.62, FR - 0.25, 0.2, SHELL, METAL, segs=24, radius2=FR)                             # the bottom
    wcyl(fur, FX, FZ, 0.82, FR, 1.28, SHELL, METAL, segs=24)                                               # the shell
    for k in range(12):                                                                                     # its water-cooled panels
        t = k / 12 * math.tau + 0.13
        x, z = FX + math.cos(t) * (FR + 0.02), FZ + math.sin(t) * (FR + 0.02)
        a, b = W(x, z)
        fur.box((a, b, 1.55), (0.06, 0.55, 0.95), PANEL, METAL, rot=(0, 0, -math.degrees(t)))
    for y in (0.95, 2.05):
        a, b = W(FX, FZ)
        fur.ring((a, b, y), FR + 0.07, FR - 0.05, 0.08, "#2b2d2f", METAL, axis="Z", segs=24)
    a, b = W(FX, FZ)
    fur.ring((a, b, 2.16), FR + 0.05, FR - 0.25, 0.14, PANEL, METAL, axis="Z", segs=24)                   # the roof ring
    fur.dome((a, b, 2.2), FR - 0.12, REFR, PAINT, segs=(24, 4), scale=(1, 1, 0.33))                        # the refractory roof
    for ex, ez in ELEC:                                                                                     # the electrode ports
        a, b = W(ex, ez)
        fur.ring((a, b, 2.62), 0.2, 0.13, 0.1, "#6e6a62", METAL, axis="Z", segs=12)
    a, b = W(-21.48, -14.0)
    fur.ring((a, b, 2.5), 0.24, 0.16, 0.1, "#6e6a62", METAL, axis="Z", segs=12)                           # the charging hole
    wtube(fur, [(-23.0, 2.45, -14.55), (-23.05, 3.1, -14.7), (-23.05, 3.3, -14.85)], 0.3, "#5b5f62", METAL, segs=12)   # the fourth-hole elbow
    # the tap spout to the east, the slag door to the south
    wbox(fur, -21.0, -14.2, -20.45, -13.8, 1.55, 1.62, "#4a3a30", METAL)
    for dz in (-0.2, 0.2):
        wbox(fur, -21.0, -14.0 + dz - 0.04, -20.45, -14.0 + dz + 0.04, 1.6, 1.82, "#4a3a30", METAL)
    wbox(fur, -21.0, -14.16, -20.45, -13.84, 1.62, 1.64, REFR, PAINT)
    wbox(fur, -22.9, FZ + FR - 0.05, -21.9, FZ + FR + 0.1, 1.05, 1.85, "#2b2d2f", METAL)
    wbox(fur, -22.75, FZ + FR + 0.1, -22.05, FZ + FR + 0.14, 1.12, 1.6, "#3a2e26", METAL)
    # the masts (they tilt with it), their guides; the electrodes and the arms are ms_elec
    for z in MASTS:
        wbox(fur, MAST_X - 0.11, z - 0.11, MAST_X + 0.11, z + 0.11, 0.62, 5.0, "#6b7075", METAL)
    wbox(fur, MAST_X - 0.13, MASTS[0] - 0.13, MAST_X + 0.13, MASTS[-1] + 0.13, 4.95, 5.08, "#6b7075", METAL)
    wbox(fur, MAST_X - 0.13, MASTS[0] - 0.13, MAST_X + 0.13, MASTS[-1] + 0.13, 2.4, 2.5, "#6b7075", METAL)
    for (ex, ez), mz in zip(ELEC, (MASTS[1], MASTS[0], MASTS[2])):
        wbeam(elec, (MAST_X + 0.12, ELEC_Y, mz), (ex - 0.2, ELEC_Y, ez), 0.2, COPPER)                     # the arms
        wbox(elec, MAST_X - 0.16, mz - 0.16, MAST_X + 0.16, mz + 0.16, ELEC_Y - 0.3, ELEC_Y + 0.3, "#8a8f94", METAL)   # the carriages
        wbox(elec, ex - 0.2, ez - 0.2, ex + 0.2, ez + 0.2, ELEC_Y - 0.14, ELEC_Y + 0.14, COPPER, METAL)    # the clamps
        wcyl(elec, ex, ez, 1.9, 0.12, 2.95, GRAPH, METAL, segs=10)                                         # the graphite electrodes
        wcyl(elec, ex, ez, 4.85, 0.125, 0.06, "#4a4a4c", METAL, segs=10)                                   # a joint nipple showing
        elec.hose(B(XI0 + 0.15, 4.6, mz), B(-23.75, ELEC_Y + 0.1, mz + (ez - mz) * 0.25), 0.4, 0.06, CABLE, METAL, n=9, segs=6)   # the flexible cables

    # ================================================================================= the ladle car and its ladle
    lx, lz = LADLE
    wbox(car, lx - 0.62, lz - 0.62, lx + 0.62, lz + 0.62, 0.14, 0.38, CAR_C, PAINT, jitter=0.02)
    for x in (lx - 0.5, lx + 0.5):
        for z in (lz - 0.42, lz + 0.42):
            xcyl(car, x - 0.06, x + 0.06, 0.15, z, 0.14, "#2b2d2f", METAL, segs=10)
    for x in (lx - 0.56, lx + 0.56):                                                                        # the trunnion bearings
        wbox(car, x - 0.06, lz - 0.12, x + 0.06, lz + 0.12, 0.38, TRUN - 0.04, CAR_C, PAINT)
    for k in range(4):                                                                                      # black and yellow ends
        wbox(car, lx - 0.62 + k * 0.31, lz + 0.62, lx - 0.47 + k * 0.31, lz + 0.64, 0.16, 0.36, YEL_D, PAINT)
    wcyl(ladle, lx, lz, 0.42, 0.42, 0.88, LADLE_C, METAL, segs=18, radius2=0.52)
    a, b = W(lx, lz)
    ladle.ring((a, b, 1.3), 0.53, 0.42, 0.06, REFR, PAINT, axis="Z", segs=18)
    xcyl(ladle, lx - 0.58, lx + 0.58, TRUN, lz, 0.07, "#6b7075", METAL, segs=8)
    for y in (0.62, 1.05):
        a, b = W(lx, lz)
        ladle.ring((a, b, y), 0.5 if y > 1 else 0.47, 0.4, 0.06, "#2b2d2f", METAL, axis="Z", segs=18)
    wbox(ladle, lx - 0.1, lz + 0.5, lx + 0.1, lz + 0.62, 1.2, 1.32, REFR, PAINT)                           # the pouring lip (south)

    # ================================================================================= the crane (parked over the ladle track)
    cx, cy, cz = CRANE
    for dx in (-0.25, 0.25):
        wbox(crane, cx + dx - 0.12, ZI0 + 0.2, cx + dx + 0.12, ZI1 - 0.2, cy + 0.08, cy + 0.55, CAR_C, PAINT, jitter=0.02)
    for z in (-17.0, -9.0):                                                                                 # the end carriages on the rails
        wbox(crane, cx - 0.6, z - 0.18, cx + 0.6, z + 0.18, cy + 0.06, cy + 0.4, CAR_C, PAINT)
        for x in (cx - 0.42, cx + 0.42):
            zcyl(crane, x, cy + 0.12, z - 0.05, z + 0.05, 0.1, "#2b2d2f", METAL, segs=8)
    wbox(crane, cx - 0.42, -11.6, cx + 0.42, -10.9, cy + 0.55, cy + 0.85, "#8a6a1a", PAINT)               # the trolley and its hoist
    for dx in (-0.08, 0.08):
        wbox(crane, cx + dx - 0.01, -11.26, cx + dx + 0.01, -11.24, cy - 1.0, cy + 0.55, "#2b2d2f", METAL)
    wbox(crane, cx - 0.16, -11.36, cx + 0.16, -11.14, cy - 1.35, cy - 1.0, YEL, PAINT)
    for k in range(3):
        wbox(crane, cx - 0.16 + k * 0.11, -11.37, cx - 0.11 + k * 0.11, -11.36, cy - 1.33, cy - 1.02, YEL_D, PAINT)
    wcyl(crane, cx, -11.25, cy - 1.6, 0.05, 0.25, "#6b7075", METAL, segs=8)
    wbox(crane, cx + 0.15, -9.6, cx + 0.55, -9.0, cy - 0.35, cy + 0.06, "#8a6a1a", PAINT)                 # the driver's cab (south end, clear of the duct)

    # ================================================================================= objects
    for part in (shell, south, roof):
        part.to_object(mats, parent=r)
    e_tilt = anchor("ms_tilt", B(*TILT), r)
    under(fur, mats, e_tilt, TILT)
    e_elec = anchor("ms_elec", rel((FX, ELEC_Y, FZ), TILT), e_tilt)
    under(elec, mats, e_elec, (FX, ELEC_Y, FZ))
    anchor("spout_tip", rel((-20.48, 1.66, -14.0), TILT), e_tilt)
    anchor("arc_spot", rel((FX, 2.75, FZ), TILT), e_tilt)
    e_car = anchor("ms_ladle", B(lx, 0.0, lz), r)
    under(car, mats, e_car, (lx, 0.0, lz))
    e_tip = anchor("ms_tip", rel((lx, TRUN, lz), (lx, 0.0, lz)), e_car)
    under(ladle, mats, e_tip, (lx, TRUN, lz))
    anchor("melt_spot", rel((lx, 1.2, lz), (lx, TRUN, lz)), e_tip)
    anchor("ladle_lip", rel((lx, 1.3, lz + 0.62), (lx, TRUN, lz)), e_tip)
    e_cr = anchor("ms_crane", B(*CRANE), r)
    under(crane, mats, e_cr, CRANE)

    meta = {
        "kind": "building", "budget_kib": 390,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.8, "normal_radius": 0.02, "grain": 0.4,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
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
        with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=BRICK_C, dust_col=DUST_COL, wear=0.05, grime=0.15, dust=0.1):
            out_.append(render.render_preview(meshes, os.path.join(rdir, "melt_shop_hd.png")))
            rf = [o for o in meshes if o.name in ("ms_roof", "ms_south")]
            for o in rf:
                o.hide_render = True
            out_.append(render.render_preview([o for o in meshes if o not in rf], os.path.join(rdir, "melt_shop_hd_inside.png")))
            for o in rf:
                o.hide_render = False
        for o in meshes:
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out_
    meta["renders"] = shots
    return r, meta
