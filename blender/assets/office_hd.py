"""The works offices, HD (build 0.58): a single-storey 1970s office block on the Mill Road field, across the road from
the works, bought at Level 5 and built by Big Tom's crew through that week (the user's plan, approved 16 Dec 2026:
plans/office_site_plan.jpg, office_floor_plan.png). Drawn as the HD buildings are: one baked atlas (R occlusion,
G wear, B grime) and a normal map; brick and the felt roof from the game's building shader (vertex alpha flags).

Where it stands: the game places the origin at world (OX, OZ) = (-2.0, 26.3). Blender X = world x - OX, Blender
Y = -(world z - OZ), Z up. So the road (north, world z 22.6) is Blender +Y, the camera's side (south, z 30.0) is -Y.
The coordinates below are written in world metres (x, z) and turned into Blender's by W().

What it is: a buff-brown brick office of 1973, 16 m by 7.4 m, flat roof behind a deep dark-stained timber fascia,
ribbon windows in bronze aluminium frames over a brick cill wall on two courses of blue engineering brick, a glazed
entrance screen with double doors facing Mill Road under a cantilevered concrete canopy. Inside, off a carpeted
corridor: the entrance hall with the secretary's desk (Priya), the Managing Director's office (the owner: teak desk,
leather chair, a settee he sleeps on, a drinks cabinet), the general office (June the clerk, the ORDER BOARD on its
north wall), the accounts office (the accountant, the safe), the boardroom (a table for eight), personnel (hiring),
the WCs, and the tea room where the peon makes the tea (an urn, cups, a trolley).

Nodes the game drives (construction stages, Big Tom's five): of_slab (1: the slab), of_frame (2: the steel frame,
hidden once the walls are up), of_walls and of_south (3: the brickwork and partitions; of_south is the wall that faces
the camera and fades with the roof), of_roof (4: the roof, fascia and canopy; it fades), of_fit and of_glass
(5: carpets, furniture, doors, glazing). sign_spot marks the fascia over the entrance for the game's name board.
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
from ivlib.scene import anchor, root

BRICK, LIME = 3, 4
FLAGS = {"IV_Brick": 1.0, "IV_Lime": 0.25}

OX, OZ = -2.0, 26.3
X0, X1, Z0, Z1 = -10.0, 6.0, 22.6, 30.0          # outer faces: west, east, north (Mill Road), south (the camera)
T = 0.25                                         # outer walls
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
PT = 0.05                                        # half a partition (100 mm stud and plaster)
CILL, HEAD, CEIL, ROOF_T, FASCIA_T = 0.85, 2.25, 2.6, 3.1, 3.42
FLOOR = 0.03
CZ0, CZ1 = 26.2, 27.4                            # the corridor's partitions (their middle lines)

BR, BLUE, CONC, PLASTER = "#9b6c4a", "#4a4650", "#bdb6a6", "#e6dcc2"
FASC, FRAME, GLASS = "#3a2a1e", "#3b2f25", "lamp"
TEAK, TEAK_D, STEEL, OLIVE = "#8a5a32", "#5a3a22", "#8b8f8c", "#6d7357"
ORANGE, LEATHER, MUSTARD, CREAM = "#b8541e", "#3e2418", "#c0902a", "#ece4d0"
FELT, GRAVEL = "#3d3b38", "#8d877c"
DUST_COL = "#6b6658"


def W(x, z):
    return (x - OX, -(z - OZ))


def wbox(p, x0, z0, x1, z1, y0, y1, color, mat=PAINT, **kw):
    x0, x1 = sorted((x0, x1))
    z0, z1 = sorted((z0, z1))
    (a, b), (c, d) = W(x0, z1), W(x1, z0)
    p.box(((a + c) / 2, (b + d) / 2, (y0 + y1) / 2), (c - a, d - b, y1 - y0), color, mat, **kw)


def wcyl(p, x, z, y0, r, h, color, mat=PAINT, **kw):
    a, b = W(x, z)
    p.cyl((a, b, y0 + h / 2), r, h, color, mat, **kw)


# ------------------------------------------------------------------------------------------------- furniture
def chair(p, x, z, face, seat=ORANGE, swivel=True, back_h=0.45):
    """face: the way the sitter looks, 'n' (-z, towards the road), 's', 'e', 'w'"""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[face]
    if swivel:
        wcyl(p, x, z, 0.03, 0.26, 0.04, "#2a2a2a", METAL, segs=10)
        wcyl(p, x, z, 0.07, 0.03, 0.34, "#9a9ea0", METAL, segs=6)
    else:
        for sx in (-0.19, 0.19):
            for sz in (-0.19, 0.19):
                wbox(p, x + sx - 0.015, z + sz - 0.015, x + sx + 0.015, z + sz + 0.015, FLOOR, 0.42, "#2e2e2e", METAL)
    wbox(p, x - 0.23, z - 0.23, x + 0.23, z + 0.23, 0.41, 0.49, seat, PAINT, jitter=0.02)
    bx, bz = x - dx * 0.21, z - dz * 0.21                       # the back behind the sitter
    hw = 0.22
    if dx:
        wbox(p, bx - 0.04, bz - hw, bx + 0.04, bz + hw, 0.49, 0.49 + back_h, seat, PAINT, jitter=0.02)
    else:
        wbox(p, bx - hw, bz - 0.04, bx + hw, bz + 0.04, 0.49, 0.49 + back_h, seat, PAINT, jitter=0.02)


def desk(p, x, z, w, d, top=TEAK, along="x", ped=True):
    """a teak office desk: top, a pedestal of drawers on one side, a modesty panel"""
    hx, hz = (w / 2, d / 2) if along == "x" else (d / 2, w / 2)
    wbox(p, x - hx, z - hz, x + hx, z + hz, 0.70, 0.74, top, PAINT, jitter=0.02)
    if along == "x":
        wbox(p, x + hx - 0.42, z - hz + 0.03, x + hx - 0.02, z + hz - 0.03, FLOOR, 0.70, TEAK_D, PAINT, jitter=0.02)   # drawers
        wbox(p, x - hx + 0.02, z - hz + 0.03, x - hx + 0.06, z + hz - 0.03, FLOOR, 0.70, TEAK_D, PAINT)
        wbox(p, x - hx + 0.06, z - hz + 0.04, x + hx - 0.42, z - hz + 0.07, 0.25, 0.70, TEAK_D, PAINT)                   # modesty panel
        for k in range(3):
            wbox(p, x + hx - 0.4, z - hz + 0.01, x + hx - 0.04, z - hz + 0.03, 0.08 + k * 0.21, 0.26 + k * 0.21, TEAK, PAINT)
    else:
        wbox(p, x - hx + 0.03, z + hz - 0.42, x + hx - 0.03, z + hz - 0.02, FLOOR, 0.70, TEAK_D, PAINT, jitter=0.02)
        wbox(p, x - hx + 0.03, z - hz + 0.02, x + hx - 0.03, z - hz + 0.06, FLOOR, 0.70, TEAK_D, PAINT)
        wbox(p, x - hx + 0.04, z - hz + 0.06, x - hx + 0.07, z + hz - 0.42, 0.25, 0.70, TEAK_D, PAINT)


def phone(p, x, z, col="#1b1b1b"):
    wbox(p, x - 0.1, z - 0.11, x + 0.1, z + 0.11, 0.74, 0.82, col, PAINT, jitter=0.0)
    wbox(p, x - 0.11, z - 0.03, x + 0.11, z + 0.03, 0.82, 0.86, col, PAINT, jitter=0.0)


def papers(p, x, z, n=3, col="#efe9da"):
    for k in range(n):
        wbox(p, x - 0.15 + k * 0.02, z - 0.11, x + 0.15 + k * 0.02, z + 0.11, 0.74 + k * 0.006, 0.746 + k * 0.006, col, PAINT, jitter=0.03)


def cabinet(p, x, z, face, col=OLIVE, h=1.32, drawers=4):
    """a steel filing cabinet; face: the side its drawers open to"""
    w, d = 0.47, 0.62
    hx, hz = (w / 2, d / 2) if face in "ns" else (d / 2, w / 2)
    wbox(p, x - hx, z - hz, x + hx, z + hz, FLOOR, h, col, METAL, jitter=0.02)
    for k in range(drawers):
        y = FLOOR + 0.06 + k * (h - 0.1) / drawers + (h - 0.1) / drawers / 2
        if face == "s":
            wbox(p, x - 0.08, z + hz, x + 0.08, z + hz + 0.03, y - 0.015, y + 0.015, "#c9c9c4", METAL)
        elif face == "n":
            wbox(p, x - 0.08, z - hz - 0.03, x + 0.08, z - hz, y - 0.015, y + 0.015, "#c9c9c4", METAL)
        elif face == "e":
            wbox(p, x + hx, z - 0.08, x + hx + 0.03, z + 0.08, y - 0.015, y + 0.015, "#c9c9c4", METAL)
        else:
            wbox(p, x - hx - 0.03, z - 0.08, x - hx, z + 0.08, y - 0.015, y + 0.015, "#c9c9c4", METAL)


def plant(p, x, z, h=1.3):
    wcyl(p, x, z, FLOOR, 0.17, 0.32, "#8a4a2a", PAINT, segs=10, radius2=0.13)
    wcyl(p, x, z, FLOOR + 0.32, 0.015, h - 0.4, "#4a3a22", PAINT, segs=5)
    for k in range(7):
        a = k * 2.4
        r = 0.18 + 0.05 * (k % 3)
        bx, by = W(x + math.cos(a) * r * 0.6, z + math.sin(a) * r * 0.6)
        p.sphere((bx, by, FLOOR + 0.55 + k * (h - 0.6) / 7), 0.16, "#2f5a2a", PAINT, segs=(7, 4), scale=(1.3, 0.6, 0.25))


# ------------------------------------------------------------------------------------------------- walls
def wall_x(p, z0, z1, x0, x1, y0, y1, color=PLASTER, mat=PAINT, **kw):
    wbox(p, x0, z0, x1, z1, y0, y1, color, mat, **kw)


def ribbon(p, gl, x0, x1, z0, z1, along="x", n=None, cill=CILL, head=HEAD):
    """a ribbon window in an outer wall from x0..x1 (along x) or z0..z1 (along z): bronze frames, mullions about every
    1.1 m, a concrete cill outside; z0..z1 (x0..x1) is the wall's thickness. The brick above and below is the wall's."""
    a0, a1 = (x0, x1) if along == "x" else (z0, z1)
    n = n or max(1, round((a1 - a0) / 1.1))
    step = (a1 - a0) / n
    mid = (z0 + z1) / 2 if along == "x" else (x0 + x1) / 2
    for k in range(n + 1):                                   # the mullions
        a = a0 + k * step
        if along == "x":
            wbox(p, a - 0.03, mid - 0.06, a + 0.03, mid + 0.06, cill, head, FRAME, METAL)
        else:
            wbox(p, mid - 0.06, a - 0.03, mid + 0.06, a + 0.03, cill, head, FRAME, METAL)
    for y in (cill, head - 0.05, cill + 1.0):                # cill, head and transom
        if along == "x":
            wbox(p, a0, mid - 0.06, a1, mid + 0.06, y, y + 0.05, FRAME, METAL)
        else:
            wbox(p, mid - 0.06, a0, mid + 0.06, a1, y, y + 0.05, FRAME, METAL)
    for k in range(n):                                       # the panes
        b0, b1 = a0 + k * step + 0.03, a0 + (k + 1) * step - 0.03
        if along == "x":
            wbox(gl, b0, mid - 0.01, b1, mid + 0.01, cill + 0.05, head - 0.05, GLASS, LAMP, jitter=0.0)
        else:
            wbox(gl, mid - 0.01, b0, mid + 0.01, b1, cill + 0.05, head - 0.05, GLASS, LAMP, jitter=0.0)


def outer_wall(p, gl, side, spans, doors=()):
    """one outer wall: brick from the plinth up to the fascia, with ribbon windows over a cill wall at `spans`
    [(a0, a1), ...] and full-height openings at `doors` [(a0, a1)]; side: 'n', 's', 'e', 'w'"""
    if side in "ns":
        z0, z1 = (Z0, ZI0) if side == "n" else (ZI1, Z1)
        a_lo, a_hi = X0, X1
    else:
        x0, x1 = (X0, XI0) if side == "w" else (XI1, X1)
        a_lo, a_hi = Z0, Z1
    holes = sorted([(a, b, CILL) for a, b in spans] + [(a, b, 0.0) for a, b in doors])
    cur = a_lo

    def piece(a, b, y0, y1, col=BR, mat=BRICK):
        if b - a < 0.005:
            return
        if side in "ns":
            wbox(p, a, z0, b, z1, y0, y1, col, mat, jitter=0.02)
        else:
            wbox(p, x0, a, x1, b, y0, y1, col, mat, jitter=0.02)
    for a, b, bottom in holes:
        piece(cur, a, 0.0, ROOF_T)
        if bottom > 0:
            piece(a, b, 0.0, bottom)
        piece(a, b, HEAD, ROOF_T, CONC, PAINT)                # the concrete band over the openings
        cur = b
    piece(cur, a_hi, 0.0, ROOF_T)
    # blue engineering brick, two courses, proud of the face
    if side in "ns":
        zo = z0 - 0.012 if side == "n" else z1 + 0.012
        wbox(p, a_lo - 0.012, min(zo, z0 if side == "n" else z1), a_hi + 0.012, max(zo, z0 if side == "n" else z1), 0.0, 0.16, BLUE, BRICK, jitter=0.02)
    else:
        xo = x0 - 0.012 if side == "w" else x1 + 0.012
        wbox(p, min(xo, x0 if side == "w" else x1), a_lo - 0.012, max(xo, x0 if side == "w" else x1), a_hi + 0.012, 0.0, 0.16, BLUE, BRICK, jitter=0.02)
    for a, b in spans:
        if side in "ns":
            ribbon(p, gl, a, b, z0, z1, "x")
            zc = z0 - 0.04 if side == "n" else z1 + 0.04       # the cill outside
            wbox(p, a - 0.05, min(zc, z0 if side == "n" else z1), b + 0.05, max(zc, z0 if side == "n" else z1), CILL - 0.06, CILL, CONC, PAINT)
        else:
            ribbon(p, gl, x0, x1, a, b, "z")
            xc = x0 - 0.04 if side == "w" else x1 + 0.04
            wbox(p, min(xc, x0 if side == "w" else x1), a - 0.05, max(xc, x0 if side == "w" else x1), b + 0.05, CILL - 0.06, CILL, CONC, PAINT)
    # inside: plaster on the wall's inner face
    if side == "n":
        wbox(p, XI0, ZI0, XI1, ZI0 + 0.01, FLOOR, CILL, PLASTER, PAINT)
    elif side == "s":
        wbox(p, XI0, ZI1 - 0.01, XI1, ZI1, FLOOR, CILL, PLASTER, PAINT)


def partition_x(p, x, z0, z1, doors=(), h=CEIL):
    """a stud partition along z at x, from z0 to z1, door openings [(a, b)] with timber frames"""
    cur = z0
    for a, b in sorted(doors):
        if a - cur > 0.005:
            wbox(p, x - PT, cur, x + PT, a, FLOOR, h, PLASTER, PAINT, jitter=0.01)
        wbox(p, x - PT, a, x + PT, b, 2.05, h, PLASTER, PAINT, jitter=0.01)      # over the door
        for e in (a, b):
            wbox(p, x - PT - 0.01, e - 0.03, x + PT + 0.01, e + 0.03, FLOOR, 2.05, TEAK_D, PAINT)
        wbox(p, x - PT - 0.01, a, x + PT + 0.01, b, 2.02, 2.07, TEAK_D, PAINT)
        cur = b
    if z1 - cur > 0.005:
        wbox(p, x - PT, cur, x + PT, z1, FLOOR, h, PLASTER, PAINT, jitter=0.01)


def partition_z(p, z, x0, x1, doors=(), h=CEIL):
    cur = x0
    for a, b in sorted(doors):
        if a - cur > 0.005:
            wbox(p, cur, z - PT, a, z + PT, FLOOR, h, PLASTER, PAINT, jitter=0.01)
        wbox(p, a, z - PT, b, z + PT, 2.05, h, PLASTER, PAINT, jitter=0.01)
        for e in (a, b):
            wbox(p, e - 0.03, z - PT - 0.01, e + 0.03, z + PT + 0.01, FLOOR, 2.05, TEAK_D, PAINT)
        wbox(p, a, z - PT - 0.01, b, z + PT + 0.01, 2.02, 2.07, TEAK_D, PAINT)
        cur = b
    if x1 - cur > 0.005:
        wbox(p, cur, z - PT, x1, z + PT, FLOOR, h, PLASTER, PAINT, jitter=0.01)


def leaf_x(p, hx, hz, w, ang, col=TEAK):
    """a door leaf hung at (hx, hz), standing open at ang (radians from +x, world)"""
    c, s = math.cos(ang), math.sin(ang)
    cx, cz = hx + c * w / 2, hz + s * w / 2
    a, b = W(cx, cz)
    p.box((a, b, (FLOOR + 2.02) / 2), (w, 0.04, 2.0 - FLOOR), col, PAINT, rot=(0, 0, -math.degrees(ang)), jitter=0.02)


# ------------------------------------------------------------------------------------------------- the rooms
DOORS = {   # openings: partitions along z (x fixed) and along x (z fixed); the game reads the same table
    "acc": (CZ0, -7.45, -6.55), "gen": (CZ0, -3.45, -2.55),
    "board": (CZ1, -4.85, -3.95), "pers": (CZ1, 0.15, 1.05), "wc1": (CZ1, 1.72, 2.38), "wc2": (CZ1, 2.62, 3.28), "tea": (CZ1, 4.05, 4.95),
}
MD_DOOR = (2.6, 24.6, 25.5)       # the MD's office opens off the hall (his secretary's desk guards it)
FRONT = (3.8, 5.2)                # the double doors in the glazed entrance screen (3.2..5.8)


def build(mats):
    mats = list(mats[:3])
    for n in FLAGS:
        m = bpy.data.materials.get(n) or mats[0].copy()
        m.name = n
        mats.append(m)
    r = root("office_hd")
    slab_p = HDPart("of_slab", seed=5801)
    frame_p = HDPart("of_frame", seed=5802)
    walls = HDPart("of_walls", seed=5803)
    south = HDPart("of_south", seed=5804)
    roof = HDPart("of_roof", seed=5805)
    fit = HDPart("of_fit", seed=5806)
    gl = HDPart("of_glass", seed=5807)

    # ================================================================================= 1. the slab
    wbox(slab_p, X0 - 0.15, Z0 - 0.15, X1 + 0.15, Z1 + 0.15, -0.12, FLOOR - 0.005, "#a9a396", PAINT, jitter=0.02)
    wbox(slab_p, 3.0, Z0 - 1.25, 6.0, Z0 - 0.15, -0.12, 0.012, "#b7b0a2", PAINT, jitter=0.02)          # the entrance apron
    # ================================================================================= 2. the steel frame (stage 2 only)
    for x in (X0 + 0.12, -6.2, -2.0, 2.0, X1 - 0.12):
        for z in (Z0 + 0.12, Z1 - 0.12):
            wbox(frame_p, x - 0.08, z - 0.08, x + 0.08, z + 0.08, FLOOR, ROOF_T - 0.05, "#4f5a63", METAL)
    for z in (Z0 + 0.12, Z1 - 0.12):
        wbox(frame_p, X0, z - 0.09, X1, z + 0.09, ROOF_T - 0.3, ROOF_T - 0.05, "#4f5a63", METAL)
    for x in (X0 + 0.12, -6.2, -2.0, 2.0, X1 - 0.12):
        wbox(frame_p, x - 0.07, Z0, x + 0.07, Z1, ROOF_T - 0.28, ROOF_T - 0.07, "#4f5a63", METAL)

    # ================================================================================= 3. walls
    # north (Mill Road): accounts, general office, the MD's office, then the glazed entrance screen
    outer_wall(walls, gl, "n", [(-9.55, -6.6), (-5.85, -2.15), (-1.45, 2.25)], doors=[(3.2, 5.8)])
    # the entrance screen: sidelights either side of the double doors, a fanlight over them
    for a, b in ((3.2, FRONT[0]), (FRONT[1], 5.8)):
        for e in (a, b):
            wbox(walls, e - 0.035, Z0 + 0.06, e + 0.035, ZI0 - 0.06, 0.0, HEAD, FRAME, METAL)
        wbox(gl, a + 0.035, Z0 + 0.115, b - 0.035, Z0 + 0.135, 0.1, HEAD - 0.05, GLASS, LAMP, jitter=0.0)
        wbox(walls, a, Z0 + 0.06, b, ZI0 - 0.06, 0.0, 0.1, FRAME, METAL)
    wbox(walls, FRONT[0], Z0 + 0.06, FRONT[1], ZI0 - 0.06, 2.05, HEAD, FRAME, METAL)
    wbox(gl, FRONT[0] + 0.03, Z0 + 0.115, FRONT[1] - 0.03, Z0 + 0.135, 2.08, HEAD - 0.03, GLASS, LAMP, jitter=0.0)
    wbox(walls, 3.2, Z0 + 0.06, 5.8, ZI0 - 0.06, HEAD - 0.05, HEAD, FRAME, METAL)
    # south (the camera's side): boardroom, personnel, the WCs' high window, the tea room
    outer_wall(south, gl, "s", [(-9.55, -3.95), (-3.25, 1.25), (3.75, 5.6)])
    wbox(south, 1.75, ZI1, 3.25, Z1, 1.75, 2.2, CONC, PAINT)                                           # the WCs' frosted lights
    wbox(gl, 1.8, Z1 - 0.13, 3.2, Z1 - 0.11, 1.8, 2.15, "#d9e0e2", PAINT, jitter=0.0)
    # gables: a window in the accounts office and the boardroom (west), the hall and the tea room (east)
    outer_wall(walls, gl, "w", [(23.25, 25.75), (27.85, 29.35)])
    outer_wall(walls, gl, "e", [(23.25, 25.25), (27.85, 29.35)])
    # the corridor's walls, the rooms off them
    partition_z(walls, CZ0, XI0, 2.6, doors=[DOORS["acc"][1:], DOORS["gen"][1:]])
    partition_z(walls, CZ1, XI0, XI1, doors=[DOORS[k][1:] for k in ("board", "pers", "wc1", "wc2", "tea")])
    partition_x(walls, -6.2, ZI0, CZ0 - PT)
    partition_x(walls, -1.8, ZI0, CZ0 - PT)
    partition_x(walls, MD_DOOR[0], ZI0, CZ0 - PT, doors=[MD_DOOR[1:]])
    partition_x(walls, -3.6, CZ1 + PT, ZI1)
    partition_x(walls, 1.6, CZ1 + PT, ZI1)
    partition_x(walls, 2.5, CZ1 + PT, ZI1)
    partition_x(walls, 3.4, CZ1 + PT, ZI1)
    # skirting, a dado rail along the corridor (the walls the camera looks down on read as rooms)
    for z in (CZ0 + PT + 0.01, CZ1 - PT - 0.01):
        wbox(walls, XI0, z - 0.008, 2.6 if z < 27 else XI1, z + 0.008, 0.95, 1.0, TEAK_D, PAINT)
    # the ceiling's edge: a plaster cornice band at ceiling height along every outer wall, so the rooms read boxed in
    for a, b, c, d in ((XI0, ZI0, XI1, ZI0 + 0.06), (XI0, ZI1 - 0.06, XI1, ZI1), (XI0, ZI0, XI0 + 0.06, ZI1), (XI1 - 0.06, ZI0, XI1, ZI1)):
        wbox(walls, a, b, c, d, CEIL - 0.08, CEIL, PLASTER, PAINT)

    # ================================================================================= 4. roof, fascia, canopy
    wbox(roof, X0 - 0.2, Z0 - 0.2, X1 + 0.2, Z1 + 0.2, ROOF_T, ROOF_T + 0.18, "#7d776c", PAINT, jitter=0.01)   # the deck
    wbox(roof, X0, Z0, X1, Z1, ROOF_T + 0.18, ROOF_T + 0.2, FELT, PAINT, jitter=0.02)                           # felt
    wbox(roof, X0 + 0.3, Z0 + 0.3, X1 - 0.3, Z1 - 0.3, ROOF_T + 0.2, ROOF_T + 0.215, GRAVEL, PAINT, jitter=0.05)   # chippings
    # the deep fascia all round: dark-stained boarding with a bronze capping
    for a, b, c, d in ((X0 - 0.26, Z0 - 0.26, X1 + 0.26, Z0 - 0.2), (X0 - 0.26, Z1 + 0.2, X1 + 0.26, Z1 + 0.26),
                       (X0 - 0.26, Z0 - 0.2, X0 - 0.2, Z1 + 0.2), (X1 + 0.2, Z0 - 0.2, X1 + 0.26, Z1 + 0.2)):
        wbox(roof, a, b, c, d, ROOF_T - 0.25, FASCIA_T, FASC, PAINT, jitter=0.02)
        wbox(roof, a - 0.01, b - 0.01, c + 0.01, d + 0.01, FASCIA_T, FASCIA_T + 0.03, "#6e5a3a", METAL, jitter=0.0)
    for k in range(int((X1 - X0) / 0.15)):                                       # vertical boarding lines on the long faces
        x = X0 + 0.07 + k * 0.15
        for z in (Z0 - 0.27, Z1 + 0.27):
            wbox(roof, x - 0.006, z - 0.004, x + 0.006, z + 0.004, ROOF_T - 0.24, FASCIA_T - 0.01, "#2c2018", PAINT, jitter=0.0)
    # a rooflight over the corridor, the tank room over the boardroom, rainwater outlets
    wbox(roof, -7.5, CZ0 + 0.1, 1.5, CZ1 - 0.1, ROOF_T + 0.2, ROOF_T + 0.45, "#5a5a56", PAINT)
    for k in range(9):
        x = -7.45 + k * 1.0
        wbox(gl, x, CZ0 + 0.16, x + 0.9, CZ1 - 0.16, ROOF_T + 0.45, ROOF_T + 0.5, "#c9d8dc", PAINT, jitter=0.0)
    wbox(roof, -9.3, 27.9, -7.6, 29.5, ROOF_T + 0.2, ROOF_T + 1.25, BR, BRICK, jitter=0.02)
    wbox(roof, -9.4, 27.8, -7.5, 29.6, ROOF_T + 1.25, ROOF_T + 1.33, CONC, PAINT)
    wbox(roof, -8.75, Z0 + 5.15, -8.15, 29.55, ROOF_T + 0.2, ROOF_T + 1.0, "#3f4247", PAINT)                     # its louvred door (south)
    for x, z in ((X0 + 0.5, Z1 - 0.5), (X1 - 0.5, Z1 - 0.5), (X0 + 0.5, Z0 + 0.5), (X1 - 0.5, Z0 + 0.5)):
        wcyl(roof, x, z, ROOF_T + 0.21, 0.1, 0.05, "#2a2a2a", METAL, segs=8)
    for x, z in ((X0 - 0.12, Z1 + 0.12), (X1 + 0.12, Z1 + 0.12), (X0 - 0.12, Z0 - 0.12), (X1 + 0.12, Z0 - 0.12)):
        wcyl(roof, x, z, 0.05, 0.05, ROOF_T - 0.3, "#2a2a2a", METAL, segs=8)                                   # downpipes
    # the entrance canopy: a cantilevered concrete slab on two slim steel posts, its soffit lamp
    wbox(roof, 3.0, Z0 - 1.35, 6.0, Z0 + 0.0, HEAD + 0.25, HEAD + 0.43, CONC, PAINT, jitter=0.02)
    wbox(roof, 2.98, Z0 - 1.37, 6.02, Z0 - 1.3, HEAD + 0.25, HEAD + 0.47, FASC, PAINT)
    for x in (3.15, 5.85):
        wbox(roof, x - 0.04, Z0 - 1.25, x + 0.04, Z0 - 1.17, 0.0, HEAD + 0.25, FRAME, METAL)

    # ================================================================================= 5. fit-out: floors, furniture, doors
    def floor(x0, z0, x1, z1, col):
        wbox(fit, x0, z0, x1, z1, FLOOR - 0.004, FLOOR + 0.006, col, PAINT, jitter=0.04)
    floor(XI0, ZI0, -6.2, CZ0, "#6b6a3a")              # accounts: olive
    floor(-6.2, ZI0, -1.8, CZ0, "#b2602a")             # general office: orange
    floor(-1.8, ZI0, 2.6, CZ0, "#5a3a26")              # MD: deep brown
    floor(2.6, ZI0, XI1, CZ1, "#c9c2b2")               # hall: terrazzo, and the corridor's end
    floor(XI0, CZ0, 2.6, CZ1, "#7a4a2a")               # corridor
    floor(XI0, CZ1, -3.6, ZI1, "#2f4a34")              # boardroom: green
    floor(-3.6, CZ1, 1.6, ZI1, "#a88a3a")              # personnel: mustard
    floor(1.6, CZ1, 3.4, ZI1, "#d9d6cc")               # WCs: tiles
    floor(3.4, CZ1, XI1, ZI1, "#b9b08a")               # tea room: lino
    for k in range(int((XI1 - 2.6) / 0.6)):            # terrazzo strips
        x = 2.75 + k * 0.6
        wbox(fit, x, ZI0, x + 0.012, CZ1, FLOOR + 0.006, FLOOR + 0.008, "#a09886", PAINT, jitter=0.0)
    wbox(fit, FRONT[0], ZI0 + 0.05, FRONT[1], ZI0 + 0.75, FLOOR + 0.006, FLOOR + 0.014, "#4a3a2a", PAINT)   # the coir mat
    # front doors: two glazed leaves standing open inwards
    leaf_x(fit, FRONT[0], ZI0, 0.68, math.radians(70), FRAME)
    leaf_x(fit, FRONT[1], ZI0, 0.68, math.radians(110), FRAME)
    # the room doors: teak leaves standing open against the wall
    for k, (z, a, b) in DOORS.items():
        into = 1 if z == CZ1 else -1                     # into the room: south of the corridor, or north
        leaf_x(fit, a + 0.03, z + into * PT, b - a - 0.06, math.radians(90 if into > 0 else -90), TEAK)
    # the MD's door hangs on its north jamb and stands open flat against the partition: the ways to his desk and to the
    # settee stay clear
    leaf_x(fit, MD_DOOR[0] - PT - 0.03, MD_DOOR[1], MD_DOOR[2] - MD_DOOR[1] - 0.06, math.radians(-90), TEAK)
    # --- the hall: Priya's desk (she faces west, the door to the MD on her right), visitors' chairs, a plant, a coat stand.
    # Its north end stands 0.55 m back from the open front door's leaf (build 0.58: at 1.5 m long it filled the right half
    # of the doorway, and nobody could get past the leaf without brushing it)
    desk(fit, 5.0, 24.6, 1.1, 0.6, along="z")
    chair(fit, 5.42, 24.6, "w", ORANGE)
    phone(fit, 4.88, 24.25, CREAM)
    wbox(fit, 4.78, 24.6, 5.18, 25.0, 0.74, 0.86, "#3b4a52", PAINT)               # her typewriter
    papers(fit, 4.9, 25.3, 2)
    wbox(fit, 5.3, 23.3, 5.72, 23.75, 0.74, 1.05, "#2b2b2b", PAINT)                # the switchboard
    for z in (23.75, 24.3):
        chair(fit, 2.95, z, "e", MUSTARD, swivel=False, back_h=0.35)
    plant(fit, 5.45, 25.85)
    wcyl(fit, 3.05, 23.1, FLOOR, 0.02, 1.75, TEAK_D, PAINT, segs=6)               # the coat stand
    wcyl(fit, 3.05, 23.1, FLOOR, 0.2, 0.03, TEAK_D, PAINT, segs=8)
    # --- the MD's office: the desk (he sits with his back to the window, the works across the road behind him)
    desk(fit, 0.5, 24.2, 1.8, 0.85, TEAK_D)
    chair(fit, 0.5, 23.35, "s", LEATHER, back_h=0.7)
    for x in (0.05, 0.95):
        chair(fit, x, 25.15, "n", LEATHER, swivel=False, back_h=0.4)
    phone(fit, 1.15, 23.95)
    wbox(fit, -0.2, 23.9, 0.25, 24.3, 0.74, 0.78, "#2f4a34", PAINT)               # the blotter
    papers(fit, 0.55, 24.25, 2)
    wbox(fit, 0.95, 24.0, 1.05, 24.1, 0.74, 0.9, "#c9a24a", METAL)                # the desk lamp
    # the settee along the west partition (he sleeps on it on a snowy night), the drinks cabinet, a bookcase
    wbox(fit, -1.72, 23.3, -1.08, 25.1, FLOOR, 0.42, LEATHER, PAINT, jitter=0.02)
    wbox(fit, -1.75, 23.3, -1.6, 25.1, 0.42, 0.85, LEATHER, PAINT, jitter=0.02)
    for z in (23.25, 25.05):
        wbox(fit, -1.75, z, -1.08, z + 0.1, 0.42, 0.62, LEATHER, PAINT)
    wbox(fit, -1.72, 25.5, -1.05, 26.1, FLOOR, 0.95, TEAK_D, PAINT)                # drinks cabinet
    for k, col in enumerate(("#6a3a1a", "#2a4a2a", "#c9c2a0")):
        wcyl(fit, -1.6 + k * 0.17, 25.8, 0.95, 0.04, 0.26, col, PAINT, segs=8)
    wbox(fit, 1.8, ZI0 + 0.02, 2.5, ZI0 + 0.38, FLOOR, 1.9, TEAK, PAINT)            # bookcase by the window
    for k in range(4):
        wbox(fit, 1.85, ZI0 + 0.05, 2.45, ZI0 + 0.34, 0.25 + k * 0.42, 0.5 + k * 0.42, ("#7a2a22", "#2a3a5a", "#4a5a2a", "#6a5a3a")[k], PAINT, jitter=0.05)
    wbox(fit, -0.9, 24.6, 1.9, 25.9, FLOOR + 0.006, FLOOR + 0.012, "#7a4a2a", PAINT)   # the rug
    # --- the general office: the order board is the game's (on the north wall, x -4.0); June's desk faces it
    desk(fit, -5.15, 25.15, 1.3, 0.65)
    chair(fit, -5.15, 25.72, "n", ORANGE)
    wbox(fit, -5.45, 24.95, -5.0, 25.35, 0.74, 0.86, "#3b4a52", PAINT)              # her typewriter
    phone(fit, -4.7, 24.95, CREAM)
    for z in (23.25, 23.78, 24.31):
        cabinet(fit, -2.17, z, "w", OLIVE)
    # the telex on its table against the west partition (by the door it stood in the way in)
    wbox(fit, -6.12, 23.5, -5.55, 24.35, FLOOR, 0.72, TEAK, PAINT)
    wbox(fit, -6.05, 23.65, -5.62, 24.2, 0.72, 0.98, "#c9c2a8", PAINT)
    wbox(fit, -6.1, ZI0 + 0.02, -5.7, ZI0 + 0.4, FLOOR, 1.0, STEEL, METAL)          # stationery cupboard by the window
    # --- the accounts office: the accountant's desk, the safe, ledgers
    desk(fit, -8.0, 24.3, 1.4, 0.7)
    chair(fit, -8.0, 24.92, "n", ORANGE)
    wbox(fit, -8.5, 24.1, -8.15, 24.45, 0.74, 0.84, "#5a5a56", PAINT)              # the adding machine
    papers(fit, -7.6, 24.2, 3, "#e8e0c8")
    wbox(fit, -9.72, ZI0 + 0.05, -9.12, ZI0 + 0.65, FLOOR, 1.1, "#2f4a34", METAL, jitter=0.01)   # the safe
    wbox(fit, -9.5, ZI0 + 0.65, -9.3, ZI0 + 0.68, 0.45, 0.75, "#c9a24a", METAL)
    wcyl(fit, -9.4, ZI0 + 0.68, 0.7, 0.05, 0.02, "#c9a24a", METAL, segs=10)
    cabinet(fit, -6.55, 23.3, "w", STEEL)
    wbox(fit, -9.72, 25.3, -9.35, 26.1, FLOOR, 1.8, TEAK, PAINT)                    # ledger shelves
    for k in range(4):
        wbox(fit, -9.7, 25.35, -9.4, 26.05, 0.2 + k * 0.42, 0.5 + k * 0.42, ("#5a2a22", "#2a3a4a", "#5a2a22", "#3a4a2a")[k], PAINT, jitter=0.06)
    # --- the corridor: a notice board, the fire extinguisher
    wbox(fit, -1.0, CZ0 + PT, 0.4, CZ0 + PT + 0.03, 1.2, 1.9, "#a8784a", PAINT)
    wcyl(fit, -9.5, CZ1 - 0.2, FLOOR, 0.08, 0.55, "#b8261e", METAL, segs=10)
    # --- the boardroom: a table for eight, the charter and the works photograph on the west wall, a sideboard
    wbox(fit, -8.5, 28.15, -4.9, 29.05, 0.7, 0.75, TEAK_D, PAINT, jitter=0.01)
    for x in (-8.2, -4.95):
        wbox(fit, x - 0.08, 28.3, x + 0.08 + 0.17, 28.9, FLOOR, 0.7, TEAK_D, PAINT)
    for x in (-7.9, -6.7, -5.5):
        chair(fit, x, 27.75, "s", "#5a3a2a", swivel=False, back_h=0.5)
        chair(fit, x, 29.42, "n", "#5a3a2a", swivel=False, back_h=0.5)
    chair(fit, -8.95, 28.6, "e", "#5a3a2a", swivel=False, back_h=0.55)
    chair(fit, -4.45, 28.6, "w", "#5a3a2a", swivel=False, back_h=0.55)
    wbox(fit, XI0 + 0.01, 28.0, XI0 + 0.04, 29.2, 1.3, 2.0, "#e8dcb8", PAINT)       # the charter, framed
    wbox(fit, XI0 + 0.0, 27.97, XI0 + 0.03, 29.23, 1.27, 2.03, TEAK_D, PAINT)
    # --- personnel: the officer's desk, interview chairs, cabinets, the vacancies board
    desk(fit, -1.0, 28.7, 1.4, 0.7)
    chair(fit, -1.0, 29.35, "n", ORANGE)
    for x in (-1.4, -0.6):
        chair(fit, x, 28.0, "s", MUSTARD, swivel=False, back_h=0.35)
    papers(fit, -1.3, 28.6, 2)
    phone(fit, -0.5, 28.55, CREAM)
    for z in (28.0, 28.53, 29.06):
        cabinet(fit, -3.33, z, "e", OLIVE)
    wbox(fit, 1.5, 28.0, 1.53, 29.2, 1.2, 1.9, "#a8784a", PAINT)                   # VACANCIES
    # --- the WCs: a pan and a basin in each
    for xc in (2.05, 2.95):
        wcyl(fit, xc, 29.45, FLOOR, 0.17, 0.4, "#efede6", PAINT, segs=12)
        wcyl(fit, xc, 29.45, 0.4, 0.19, 0.03, "#2b2b2b", PAINT, segs=12)
        wbox(fit, xc - 0.2, ZI1 - 0.2, xc + 0.2, ZI1, 0.4, 0.85, "#efede6", PAINT)     # the cistern, low level
        wbox(fit, xc - 0.38, 28.1, xc - 0.12, 28.45, 0.78, 0.86, "#efede6", PAINT)      # basin on the partition
    # --- the tea room: the worktop with the urn, the sink and the cups, the table where the peon sits, the trolley
    wbox(fit, 3.5, 29.15, XI1, ZI1, FLOOR, 0.9, "#c9b98a", PAINT)
    wbox(fit, 3.5, 29.15, XI1, ZI1, 0.9, 0.94, "#e2dccb", PAINT)
    wcyl(fit, 5.35, 29.45, 0.94, 0.18, 0.5, "#c9cbcc", METAL, segs=14)              # the urn
    wcyl(fit, 5.35, 29.45, 1.44, 0.1, 0.06, "#2b2b2b", METAL, segs=10)
    wbox(fit, 5.33, 29.22, 5.37, 29.28, 1.02, 1.08, "#2b2b2b", METAL)               # its tap
    wbox(fit, 3.95, 29.25, 4.55, 29.65, 0.8, 0.94, "#9a9ea0", METAL)               # the sink
    for k in range(6):
        wcyl(fit, 4.7 + (k % 3) * 0.13, 29.35 + (k // 3) * 0.14, 0.94, 0.04, 0.08, ("#ece4d0", "#2b4a7a", "#ece4d0", "#a83a2a", "#ece4d0", "#2b4a7a")[k], PAINT, segs=8)
    # the formica table against the east wall, the peon's stool south of it; the way in from the door stays clear
    wbox(fit, 4.95, 27.95, 5.7, 28.5, 0.7, 0.74, "#e2dccb", PAINT)
    wcyl(fit, 5.32, 28.22, FLOOR, 0.04, 0.7, "#9a9ea0", METAL, segs=6)
    wcyl(fit, 5.32, 28.86, FLOOR, 0.17, 0.45, "#b8541e", PAINT, segs=10)               # the stool
    # the tea trolley: two trays on a chrome frame, the pot, cups
    tx, tz = 3.72, 28.75
    for y in (0.3, 0.75):
        wbox(fit, tx - 0.22, tz - 0.34, tx + 0.22, tz + 0.34, y, y + 0.03, "#c9cbcc", METAL)
    for sx in (-0.2, 0.2):
        for sz in (-0.32, 0.32):
            wcyl(fit, tx + sx, tz + sz, FLOOR, 0.012, 0.78, "#c9cbcc", METAL, segs=5)
    wcyl(fit, tx, tz - 0.12, 0.78, 0.09, 0.16, "#7a5a3a", PAINT, segs=10)
    for k in range(4):
        wcyl(fit, tx - 0.12 + (k % 2) * 0.24, tz + 0.1 + (k // 2) * 0.14, 0.78, 0.04, 0.07, "#ece4d0", PAINT, segs=8)

    # ================================================================================= objects
    for part in (slab_p, frame_p, walls, south, roof, fit, gl):
        part.to_object(mats, parent=r)
    anchor("sign_spot", (*W(-2.0, Z0 - 0.3), ROOF_T + 0.08), r)

    meta = {
        "kind": "building", "budget_kib": 380,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.02, "grain": 0.4,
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
        fr = next(o for o in meshes if o.name == "of_frame")
        fr.hide_render = True
        with hdlib.preview(meshes, mats, meta["hd_out"], liv_ref=BR, dust_col=DUST_COL, wear=0.05, grime=0.05, dust=0.05):
            out_.append(render.render_preview(meshes, os.path.join(rdir, "office_hd.png")))
            rf = [o for o in meshes if o.name in ("of_roof", "of_south")]
            for o in rf:
                o.hide_render = True
            out_.append(render.render_preview([o for o in meshes if o not in rf and o is not fr], os.path.join(rdir, "office_hd_inside.png")))
            for o in rf:
                o.hide_render = False
        fr.hide_render = False
        for o in meshes:
            for s, m in zip(o.material_slots, saved[o.name]):
                s.material = m
        return out_
    meta["renders"] = shots
    return r, meta
