"""The second mess cabin and the coil bay's tin roof, HD (Level 9, build 0.59; plans/level9_plan.png, approved 22 Dec 2026).

mc_*: a works mess cabin of 1975 on the old dairy plot: a steel-framed, boarded cabin on blocks, x 28.4..35.2, z 7.6..10.6, its
door in the north wall (x 31.2..32.2), four tables of four with fixed benches, a servery shelf with an urn at the west
end, a gas fire and a notice board at the east. The game places it at world (31.8, 9.1). mc_roof and mc_south fade as
the owner comes in. Anchor mc_sign (over the door, north face) and mc_sign_s (on the south wall).

cr_*: the lean-to roof over the steel coil bay: four posts at the bay's corners, a frame and five corrugated sheets. It hangs from
the empty cr_root, which stands 10 m north of the cabin in the file (so nothing shades it in the bake); the game takes the
empty and stands it on the bay, world (10.7, -1.3). cr_roof is the sheets that stay, cr_sheet (an empty) the one the
storm takes, cr_straps the tie-down straps that come with the storm shutters.
"""
import math

import numpy as np

from ivlib.geo import METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import CORR, World, flag_materials, flags, shots

OX, OZ = 31.8, 9.1
w = World(OX, OZ)
X0, X1, Z0, Z1 = 28.4, 35.2, 7.6, 10.6
T = 0.1
XI0, XI1, ZI0, ZI1 = X0 + T, X1 - T, Z0 + T, Z1 - T
FLOOR, TOP = 0.02, 2.55
DOOR = (31.2, 32.2, 2.08)
TABLES = (29.35, 31.0, 32.65, 34.3)
TZ = (8.8, 10.2)

BOARD, BOARD_IN, TRIM, ROOF_C = "#5f7a6a", "#cfc4a4", "#e6dfca", "#565c5a"
LINO, STEEL, DARK, FORMICA = "#7a5a44", "#8a8f94", "#2b2e30", "#d9cfb4"
SEAT_C, RED, BLUE = "#7a4a2e", "#b3261e", "#34586f"

CX, CZ = 10.7, -1.3                              # the coil bay
OFF = 10.0                                       # how far north (Blender +Y) the roof stands in the file


def build(mats):
    mats = flag_materials(mats)
    r = root("cabin9_hd")
    shell = HDPart("mc_shell", seed=5961)
    south = HDPart("mc_south", seed=5962)
    roof = HDPart("mc_roof", seed=5963)
    kit = HDPart("mc_kit", seed=5964)

    # ================================================================================= the cabin: its frame, boards and floor
    w.box(shell, X0, Z0, X1, Z1, 0.0, FLOOR - 0.004, DARK, METAL)
    w.box(shell, XI0, ZI0, XI1, ZI1, FLOOR - 0.004, FLOOR, LINO, PAINT, jitter=0.01)
    for k in range(12):                                                                                                # lino tiles: every other one lighter
        for j in range(5):
            if (k + j) % 2:
                w.box(shell, XI0 + 0.05 + k * 0.54, ZI0 + 0.04 + j * 0.54, XI0 + 0.57 + k * 0.54, ZI0 + 0.56 + j * 0.54, FLOOR, FLOOR + 0.002, "#8a6a52", PAINT, jitter=0.01)

    def boards(p, x0, z0, x1, z1, y0, y1, side):
        """boarding on the outer face with its cover strips, a hardboard lining inside"""
        horiz = side in "ns"
        w.box(p, x0, z0, x1, z1, y0, y1, BOARD, PAINT, jitter=0.01)
        n = max(1, round(((x1 - x0) if horiz else (z1 - z0)) / 0.3))
        for k in range(n + 1):
            if horiz:
                x = x0 + (x1 - x0) * k / n
                zf = Z0 if side == "n" else Z1
                s = -1 if side == "n" else 1
                w.box(p, max(x0, x - 0.02), min(zf, zf + s * 0.015), min(x1, x + 0.02), max(zf, zf + s * 0.015), y0, y1, "#54705f", PAINT, jitter=0.02)
            else:
                z = z0 + (z1 - z0) * k / n
                xf = X0 if side == "w" else X1
                s = -1 if side == "w" else 1
                w.box(p, min(xf, xf + s * 0.015), max(z0, z - 0.02), max(xf, xf + s * 0.015), min(z1, z + 0.02), y0, y1, "#54705f", PAINT, jitter=0.02)
        if horiz:
            zi = ZI0 if side == "n" else ZI1
            w.box(p, x0, min(zi, zi + (0.01 if side == "n" else -0.01)), x1, max(zi, zi + (0.01 if side == "n" else -0.01)), y0, y1, BOARD_IN, PAINT, jitter=0.0)
        else:
            xi = XI0 if side == "w" else XI1
            w.box(p, min(xi, xi + (0.01 if side == "w" else -0.01)), z0, max(xi, xi + (0.01 if side == "w" else -0.01)), z1, y0, y1, BOARD_IN, PAINT, jitter=0.0)

    def window(p, a0, a1, side, y0=1.15, y1=2.0):
        zs = (Z0 - 0.03, ZI0 + 0.03) if side == "n" else (ZI1 - 0.03, Z1 + 0.03)
        w.box(p, a0 - 0.05, zs[0], a1 + 0.05, zs[1], y0 - 0.06, y0, TRIM, PAINT)
        w.box(p, a0 - 0.05, zs[0], a1 + 0.05, zs[1], y1, y1 + 0.05, TRIM, PAINT)
        for x in (a0 - 0.025, (a0 + a1) / 2, a1 + 0.025):
            w.box(p, x - 0.025, zs[0], x + 0.025, zs[1], y0, y1, TRIM, PAINT)
        zm = (zs[0] + zs[1]) / 2
        w.box(p, a0, zm - 0.01, a1, zm + 0.01, y0, y1, "#9fb4b8", PAINT, jitter=0.0)

    # north: the door, a window either side; west and east: gable ends; south: three windows
    for a0, a1 in ((X0, 29.0), (30.4, DOOR[0]), (DOOR[1], 33.0), (34.4, X1)):
        boards(shell, a0, Z0, a1, ZI0, 0.05, TOP, "n")
    for a0, a1 in ((29.0, 30.4), (33.0, 34.4)):
        boards(shell, a0, Z0, a1, ZI0, 0.05, 1.1, "n")
        boards(shell, a0, Z0, a1, ZI0, 2.05, TOP, "n")
        window(shell, a0 + 0.05, a1 - 0.05, "n")
    boards(shell, DOOR[0], Z0, DOOR[1], ZI0, DOOR[2], TOP, "n")
    for x in DOOR[:2]:
        w.box(shell, x - 0.04, Z0 - 0.03, x + 0.04, ZI0 + 0.02, 0.0, DOOR[2], TRIM, PAINT)
    w.box(shell, DOOR[0] - 0.04, Z0 - 0.03, DOOR[1] + 0.04, ZI0 + 0.02, DOOR[2], DOOR[2] + 0.08, TRIM, PAINT)
    w.box(shell, DOOR[1] + 0.02, Z0 - 0.09, DOOR[1] + 0.92, Z0 - 0.05, 0.05, DOOR[2] - 0.03, BLUE, PAINT)            # the leaf, hooked back outside
    w.box(shell, DOOR[1] + 0.2, Z0 - 0.095, DOOR[1] + 0.74, Z0 - 0.09, 1.3, 1.85, "#9fb4b8", PAINT, jitter=0.0)
    w.box(shell, DOOR[0] - 0.15, Z0 - 0.5, DOOR[1] + 0.15, Z0, -0.05, 0.012, "#9a958a", PAINT)                        # a flush concrete step
    boards(shell, X0, Z0, XI0, Z1, 0.05, TOP, "w")
    boards(shell, XI1, Z0, X1, Z1, 0.05, TOP, "e")
    cur = X0
    for a0, a1 in ((28.8, 30.4), (31.0, 32.6), (33.2, 34.8)):
        boards(south, cur, ZI1, a0, Z1, 0.05, TOP, "s")
        boards(south, a0, ZI1, a1, Z1, 0.05, 1.1, "s")
        boards(south, a0, ZI1, a1, Z1, 2.05, TOP, "s")
        window(south, a0 + 0.05, a1 - 0.05, "s")
        cur = a1
    boards(south, cur, ZI1, X1, Z1, 0.05, TOP, "s")
    for x in (X0 + 0.02, X1 - 0.02):                                                                                   # corner posts and the lifting lugs
        w.box(shell, x - 0.05, Z0 - 0.03, x + 0.05, Z0 + 0.07, 0.0, TOP + 0.02, DARK, METAL)
        w.box(south, x - 0.05, Z1 - 0.07, x + 0.05, Z1 + 0.03, 0.0, TOP + 0.02, DARK, METAL)

    # ================================================================================= the roof: felted, falling a little to the south, a stove-pipe cowl
    a = math.degrees(math.atan2(0.16, Z1 - Z0))
    roof.box((0.0, 0.0, TOP + 0.1), (X1 - X0 + 0.3, Z1 - Z0 + 0.36, 0.08), ROOF_C, PAINT, rot=(a, 0, 0), jitter=0.02)
    for x in np.linspace(-2.7, 2.7, 4):                                                                                # the felt's laps
        roof.box((x, 0.0, TOP + 0.145), (0.05, Z1 - Z0 + 0.34, 0.012), "#474d4b", PAINT, rot=(a, 0, 0))
    for s, y in ((1, TOP + 0.15), (-1, TOP)):
        roof.box((0.0, s * ((Z1 - Z0) / 2 + 0.17), y), (X1 - X0 + 0.32, 0.03, 0.2), TRIM, PAINT)
    w.cyl(roof, 34.6, 8.3, TOP + 0.1, 0.06, 0.55, DARK, METAL, segs=10)
    w.cyl(roof, 34.6, 8.3, TOP + 0.65, 0.12, 0.08, DARK, METAL, segs=10, radius2=0.03)
    for z in (9.0,):                                                                                                   # the strip light
        w.box(roof, 29.4, z - 0.06, 34.2, z + 0.06, TOP - 0.12, TOP - 0.05, "#f4f0dc", PAINT, jitter=0.0)
    anchor("mc_sign", w.B(31.7, 2.36, Z0 - 0.02), r)
    anchor("mc_sign_s", w.B(31.8, 2.3, Z1 + 0.035), r)

    # ================================================================================= four tables with their benches, laid for dinner
    # (seat 0.31 m and top 0.495 m, as in the first mess: made to the crew's figures, not to a full-size adult)
    for i, x in enumerate(TABLES):
        w.box(kit, x - 0.35, TZ[0], x + 0.35, TZ[1], 0.45, 0.485, "#6d4f33", PAINT)
        w.box(kit, x - 0.35, TZ[0], x + 0.35, TZ[1], 0.485, 0.495, FORMICA, PAINT, jitter=0.01)
        for z in (TZ[0] + 0.12, TZ[1] - 0.12):
            for dx in (-0.28, 0.28):
                w.box(kit, x + dx - 0.02, z - 0.02, x + dx + 0.02, z + 0.02, FLOOR, 0.45, STEEL, METAL)
            w.box(kit, x - 0.6, z - 0.02, x + 0.6, z + 0.02, 0.12, 0.15, STEEL, METAL)
        for dx in (-0.55, 0.55):                                                                                       # the benches, fixed to the table's frame
            w.box(kit, x + dx - 0.14, TZ[0], x + dx + 0.14, TZ[1], 0.27, 0.31, SEAT_C, PAINT, jitter=0.02)
            for z in (TZ[0] + 0.12, TZ[1] - 0.12):
                w.box(kit, x + dx - 0.02, z - 0.02, x + dx + 0.02, z + 0.02, FLOOR, 0.27, STEEL, METAL)
        for dx, z, col in ((-0.2, 9.15, TRIM), (0.2, 9.15, "#8fb0b8"), (-0.2, 9.85, "#c9b48a"), (0.2, 9.85, TRIM)):     # mugs and plates
            w.cyl(kit, x + dx, z, 0.495, 0.09, 0.012, "#efe9da", PAINT, segs=12)
            w.cyl(kit, x + dx * 0.55, z + 0.16, 0.495, 0.034, 0.08, col, PAINT, segs=9)
        w.cyl(kit, x, 9.5, 0.495, 0.035, 0.13, (RED, "#6b3a22", RED, "#6b3a22")[i], PAINT, segs=9, radius2=0.018)       # sauce bottles
        w.box(kit, x - 0.05, 9.36, x + 0.05, 9.42, 0.495, 0.54, "#efe9da", PAINT)
    # the servery shelf at the west end: the urn, a row of mugs, a bread bin; the gas fire and the notice board at the east
    w.box(kit, XI0, 7.75, XI0 + 0.42, 8.62, 0.86, 0.9, "#a8794a", PAINT)
    w.box(kit, XI0, 7.75, XI0 + 0.4, 8.62, FLOOR, 0.86, "#8aa392", PAINT, jitter=0.01)
    w.cyl(kit, XI0 + 0.2, 7.98, 0.9, 0.13, 0.34, STEEL, METAL, segs=16)
    w.cyl(kit, XI0 + 0.2, 7.98, 1.24, 0.14, 0.03, DARK, METAL, segs=16)
    w.xcyl(kit, XI0 + 0.32, XI0 + 0.4, 0.98, 7.98, 0.014, "#b8913a", METAL, segs=6)
    for k in range(4):
        w.cyl(kit, XI0 + 0.12 + (k % 2) * 0.12, 8.28 + (k // 2) * 0.13, 0.9, 0.036, 0.08, TRIM, PAINT, segs=8)
    w.box(kit, XI0, 8.7, XI0 + 0.02, 9.7, 1.25, 1.85, "#b48a55", PAINT)
    for z, y, col in ((8.85, 1.6, TRIM), (9.1, 1.42, "#e0b020"), (9.32, 1.62, "#8fb0b8"), (9.52, 1.4, TRIM)):
        w.box(kit, XI0 + 0.02, z - 0.08, XI0 + 0.026, z + 0.08, y - 0.1, y + 0.1, col, PAINT, jitter=0.0)
    w.box(kit, XI1 - 0.24, 8.05, XI1, 8.75, FLOOR + 0.08, 0.72, "#6b5a48", PAINT)
    w.box(kit, XI1 - 0.26, 8.12, XI1 - 0.24, 8.68, 0.22, 0.6, "#c46a28", PAINT, jitter=0.0)
    w.cyl(kit, 34.98, 8.4, 0.72, 0.045, 1.8, DARK, METAL, segs=8)
    for k in range(5):                                                                                                 # coat hooks along the north wall, two donkey jackets
        w.box(kit, 32.5 + k * 0.1 - 0.01, ZI0 + 0.01, 32.5 + k * 0.1 + 0.01, ZI0 + 0.07, 1.6, 1.63, STEEL, METAL)
    w.box(kit, 32.42, ZI0 + 0.02, 32.72, ZI0 + 0.12, 0.85, 1.6, "#26303a", PAINT)
    w.box(kit, 32.76, ZI0 + 0.02, 32.98, ZI0 + 0.11, 0.95, 1.6, "#3f4a3a", PAINT)

    # ================================================================================= the coil bay's roof
    def C(x, y, z):                                                                                                    # world metres to the file, off the cabin
        return (x - CX, -(z - CZ) + OFF, y)
    frame = HDPart("cr_frame", seed=5971)
    sheets = HDPart("cr_roof", seed=5972)
    loose = HDPart("cr_sheet_m", seed=5973)
    straps = HDPart("cr_straps", seed=5974)

    def cbox(p, x0, z0, x1, z1, y0, y1, col, mat=METAL, **kw):
        p.box(C((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, z1 - z0, y1 - y0), col, mat, **kw)
    HW, HE = 2.75, 2.5                                                                                                 # it falls to the east
    ax0, ax1, az0, az1 = 9.86, 11.56, -3.95, 1.35
    for x, h in ((10.11, HW - 0.03), (11.29, HE - 0.0)):
        for z in (-3.67, 1.07):
            cbox(frame, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 0.0, h, BLUE, METAL)
            cbox(frame, x - 0.11, z - 0.11, x + 0.11, z + 0.11, 0.0, 0.03, STEEL, METAL)
        cbox(frame, x - 0.04, az0 + 0.06, x + 0.04, az1 - 0.06, h - 0.04, h + 0.05, BLUE, METAL)                        # the purlins along the bay
        for z, dz in ((-3.67, 0.5), (1.07, -0.5)):
            frame.beam(C(x, h - 0.55, z), C(x, h - 0.02, z + dz), 0.05, BLUE)                                            # knee braces
    slope = math.degrees(math.atan2(HW - HE, 11.29 - 10.11))
    n = 5
    pitch = (az1 - az0) / n
    LX = (ax1 - ax0) / math.cos(math.radians(slope))
    ym = HW - (HW - HE) * ((ax0 + ax1) / 2 - 10.11) / (11.29 - 10.11) + 0.1

    def sheet(p, k):
        z = az0 + (k + 0.5) * pitch
        lift = 0.012 * (k % 2)
        p.box(C((ax0 + ax1) / 2, ym + lift, z), (LX, pitch + 0.06, 0.02), ("#8f999c", "#879194")[k % 2], CORR, rot=(0, slope, 0), jitter=0.01)
        for dx in (-0.55, 0.55):                                                                                       # hook bolts
            for dz in (-0.35, 0.35):
                p.box(C((ax0 + ax1) / 2 + dx, ym + lift - math.tan(math.radians(slope)) * dx + 0.018, z + dz), (0.035, 0.035, 0.02), DARK, METAL, rot=(0, slope, 0))
    LOOSE = 3                                                                                                          # the second sheet from the south end
    for k in range(n):
        if k != LOOSE:
            sheet(sheets, k)
    sheet(loose, LOOSE)
    for k in range(n + 1):                                                                                             # ratchet straps over the sheets' laps, hooked to the purlins
        z = min(az1 - 0.08, max(az0 + 0.08, az0 + k * pitch))
        straps.box(C((ax0 + ax1) / 2, ym + 0.04, z), (LX + 0.04, 0.05, 0.012), "#e0b020", PAINT, rot=(0, slope, 0), jitter=0.0)
        for x, h in ((ax0, HW + 0.02), (ax1, HE - 0.02)):
            straps.box(C(x, h - 0.02, z), (0.03, 0.05, 0.26), "#e0b020", PAINT, jitter=0.0)
    e_cr = anchor("cr_root", (0.0, OFF, 0.0), r)
    zl = az0 + (LOOSE + 0.5) * pitch
    piv = C((ax0 + ax1) / 2, ym, zl)

    # ================================================================================= objects
    for part in (shell, south, roof, kit):
        part.to_object(mats, parent=r)
    for part in (frame, sheets, straps):
        o = part.to_object(mats, pivot=(0.0, OFF, 0.0), parent=e_cr)
        o.location = (0.0, 0.0, 0.0)
    e_sh = anchor("cr_sheet", (piv[0], piv[1] - OFF, piv[2]), e_cr)
    o = loose.to_object(mats, pivot=piv, parent=e_sh)
    o.location = (0.0, 0.0, 0.0)

    meta = {
        "kind": "building", "budget_kib": 300,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.6, "normal_radius": 0.015, "grain": 0.4,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    meta["renders"] = shots("cabin9_hd", mats, meta, [("", ()), ("_inside", ("mc_roof", "mc_south"))], BOARD)
    return r, meta
