"""The export train's engine and brake van, HD (Level 12, build 0.62).

A four-axle diesel of the late 1960s in the county railway's blue with warning-yellow ends, and the brown guard's van that
runs at the other end of the train. Modelled round their own origins, along x; the engine's +x end leads the way east. The
game places and drives them.

Nodes: lo_body (the engine, on its bogies), lo_lampE, lo_lampW (its marker lamps), lo_van (the brake van, 32 m along x),
lo_vanlamp (its red tail lamp). Anchors: exhaust, num_n, num_s (the engine's number and name), guard_spot (the van's veranda).
Engine: 13.4 m over the buffers, 2.6 wide, 3.7 high. Van: 6.6 m over the buffers.
"""
import numpy as np

from ivlib.geo import LAMP, METAL, PAINT
from ivlib.hdgeo import HDPart
from ivlib.scene import anchor, root
from ivlib.world import World, flag_materials, flags, shots

w = World(0.0, 0.0)
BLUE, BLUE_D, YEL, STEEL, DARK, BLACK = "#2f5a80", "#23445f", "#e3a61e", "#9aa0a4", "#2b2e30", "#1d1f22"
GLASS, GREY, CREAM, RED, BROWN, BROWN_D = "#8fa9b2", "#8b8f8c", "#e6e2d0", "#b3261e", "#6a4632", "#4c3224"
H = 6.45                                         # half the engine's body
VX = 32.0                                        # where the van stands in this file


def bogie(p, x, spread, wheel, col):
    for z in (-0.98, 0.9):
        w.box(p, x - spread - 0.55, z, x + spread + 0.55, z + 0.08, 0.44, 0.72, col, METAL)
        for k in (-spread, spread):
            w.box(p, x + k - 0.17, z - 0.02, x + k + 0.17, z + 0.1, 0.34, 0.66, DARK, METAL)
        w.box(p, x - 0.3, z - 0.01, x + 0.3, z + 0.09, 0.72, 0.9, DARK, METAL)
    for k in (-spread, spread):
        for z in (-0.78, 0.66):
            w.zcyl(p, x + k, wheel + 0.08, z, z + 0.12, wheel, STEEL, METAL, segs=22)
            w.zcyl(p, x + k, wheel + 0.08, z - 0.01, z + 0.13, wheel * 0.55, DARK, METAL, segs=16)
        w.zcyl(p, x + k, wheel + 0.08, -0.7, 0.7, 0.07, DARK, METAL, segs=8)


def ends(p, x, s, y=0.86):
    """buffers, coupling and hoses on an end at x, facing s"""
    for z in (-0.85, 0.85):
        w.xcyl(p, min(x, x + s * 0.2), max(x, x + s * 0.2), y, z, 0.08, STEEL, METAL, segs=10)
        w.xcyl(p, min(x + s * 0.2, x + s * 0.24), max(x + s * 0.2, x + s * 0.24), y, z, 0.18, DARK, METAL, segs=18)
    w.box(p, min(x, x + s * 0.18), -0.06, max(x, x + s * 0.18), 0.06, y - 0.1, y + 0.02, DARK, METAL)
    for z in (-0.32, 0.32):
        w.tube(p, [(x, y - 0.1, z), (x + s * 0.12, y - 0.24, z), (x + s * 0.1, y - 0.5, z)], 0.025, BLACK, PAINT, segs=6)


def build(mats):
    mats = flag_materials(mats)
    r = root("loco_hd")
    b = HDPart("lo_body", seed=6501)
    w.box(b, -H, -1.2, H, 1.2, 0.92, 1.12, DARK, PAINT)                                                       # the frame, the fuel tank under it, two bogies
    w.box(b, -1.5, -1.0, 1.5, 1.0, 0.34, 0.9, DARK, METAL, bevel=0.04)
    for x in (-0.9, 0.0, 0.9):
        w.box(b, x - 0.02, 1.0, x + 0.02, 1.012, 0.38, 0.86, "#1a1c1e", METAL, jitter=0.0)
    bogie(b, -4.1, 1.1, 0.46, GREY)
    bogie(b, 4.1, 1.1, 0.46, GREY)
    w.box(b, -H + 0.6, -1.25, H - 0.6, 1.25, 1.12, 2.95, BLUE, PAINT, jitter=0.01, bevel=0.03)                 # the body; the roof leans in in three steps
    w.box(b, -H + 0.62, -1.252, H - 0.62, 1.252, 1.14, 1.3, BLUE_D, PAINT, jitter=0.0)
    for k, (a, y0, y1) in enumerate(((1.16, 2.95, 3.15), (0.98, 3.15, 3.32), (0.7, 3.32, 3.44))):
        w.box(b, -H + 0.62 + k * 0.05, -a, H - 0.62 - k * 0.05, a, y0, y1, "#5f676b", PAINT, jitter=0.02)
    for s in (-1, 1):                                                                                         # the two cabs, yellow fronts sloping back over the windows
        x = s * H
        lo, hi = sorted((x, x - s * 0.62))
        w.box(b, lo, -1.22, hi, 1.22, 1.0, 2.12, YEL, PAINT, jitter=0.01, bevel=0.03)
        for k in range(4):
            a = x - s * (0.06 + k * 0.1)
            l2, h2 = sorted((a, x - s * 0.62))
            w.box(b, l2, -1.2 + k * 0.02, h2, 1.2 - k * 0.02, 2.12 + k * 0.22, 2.34 + k * 0.22, YEL if k == 3 else BLUE_D, PAINT, jitter=0.0)
        for z in (-0.62, 0.62):                                                                               # two windscreens and their wipers
            for k in range(3):
                a = x - s * (0.055 + k * 0.1)
                l2, h2 = sorted((a, a - s * 0.012))
                w.box(b, l2, z - 0.5, h2, z + 0.5, 2.15 + k * 0.22, 2.36 + k * 0.22, GLASS, PAINT, jitter=0.0)
            w.beam(b, (x - s * 0.04, 2.14, z), (x - s * 0.2, 2.56, z + 0.22), 0.018, BLACK, METAL)
        w.box(b, *sorted((x, x + s * 0.012))[:1], -0.42, sorted((x, x + s * 0.012))[1], 0.42, 1.62, 1.92, BLACK, PAINT, jitter=0.0)    # the headcode panel
        for z in (-0.95, 0.95):
            w.xcyl(b, min(x, x + s * 0.03), max(x, x + s * 0.03), 1.36, z, 0.09, "#d5d8d6", METAL, segs=14)
        w.box(b, *sorted((x - s * 0.3, x - s * 0.26))[:1], -1.3, sorted((x - s * 0.3, x - s * 0.26))[1], 1.3, 0.3, 0.92, DARK, METAL)  # the snow plough's plate behind the hoses
        ends(b, x, s, 0.98)
        for z in (-1.262, 1.25):                                                                              # cab doors, side windows, hand rails
            d0, d1 = sorted((x - s * 0.8, x - s * 1.45))
            w.box(b, d0, z, d1, z + 0.012, 1.2, 2.8, BLUE_D, PAINT, jitter=0.0)
            w.box(b, d0 + 0.1, z - 0.004, d1 - 0.1, z + 0.016, 2.15, 2.68, GLASS, PAINT, jitter=0.0)
            d2, d3 = sorted((x - s * 1.6, x - s * 2.3))
            w.box(b, d2, z - 0.004, d3, z + 0.016, 2.15, 2.68, GLASS, PAINT, jitter=0.0)
            for q in (d0 - 0.06, d1 + 0.06):
                w.cyl(b, q, z + (0.03 if z > 0 else -0.018), 1.25, 0.015, 1.4, STEEL, METAL, segs=6)
            w.box(b, d0 + 0.06, z - 0.12 if z < 0 else z, d1 - 0.06, z if z < 0 else z + 0.13, 0.6, 0.64, STEEL, METAL)
    for z, s in ((-1.262, -1), (1.25, 1)):                                                                    # grilles and body-side windows between the cabs
        for x0, x1 in ((-3.6, -2.0), (1.9, 3.8)):
            w.box(b, x0, z, x1, z + 0.012, 1.95, 2.8, "#1f3547", PAINT, jitter=0.0)
            for k in range(8):
                w.box(b, x0 + 0.05, z - 0.01 if s < 0 else z + 0.006, x1 - 0.05, z + 0.006 if s < 0 else z + 0.022, 2.0 + k * 0.1, 2.05 + k * 0.1, BLUE, PAINT, jitter=0.0)
        for x in (-1.2, 0.0, 1.2):
            w.zcyl(b, x, 2.35, min(z, z + 0.014), max(z, z + 0.014), 0.2, GLASS, PAINT, segs=20)
            w.zcyl(b, x, 2.35, min(z, z + 0.01), max(z, z + 0.01), 0.24, STEEL, METAL, segs=20)
        w.box(b, -3.9, z, 3.9, z + 0.008, 1.42, 1.47, CREAM, PAINT, jitter=0.0)
    w.cyl(b, -1.4, 0.0, 3.44, 0.62, 0.06, DARK, METAL, segs=24)                                               # the radiator fan, exhaust, horns
    for k in range(6):
        w.box(b, -1.95, -0.5 + k * 0.19, -0.85, -0.47 + k * 0.19, 3.5, 3.52, STEEL, METAL, jitter=0.0)
    w.box(b, 1.2, -0.18, 1.9, 0.18, 3.44, 3.58, DARK, METAL)
    for z in (-0.1, 0.1):
        w.xcyl(b, 4.4, 4.95, 3.52, z, 0.045, STEEL, METAL, segs=10)
    b.to_object(mats, parent=r)
    for n, s in (("lo_lampE", 1), ("lo_lampW", -1)):
        q = HDPart(n, seed=6505)
        for z in (-0.95, 0.95):
            w.xcyl(q, min(s * (H + 0.03), s * (H + 0.045)), max(s * (H + 0.03), s * (H + 0.045)), 1.36, z, 0.065, "lamp", LAMP, segs=12)
        q.to_object(mats, parent=r)
    anchor("exhaust", w.B(1.55, 3.65, 0), r)
    anchor("num_n", w.B(0, 1.72, -1.27), r)
    anchor("num_s", w.B(0, 1.72, 1.27), r)

    v = HDPart("lo_van", seed=6511)
    a, c = VX - 3.05, VX + 3.05
    w.box(v, a, -1.12, c, 1.12, 0.84, 1.04, DARK, PAINT)
    for k in (-1.75, 1.75):
        for z in (-0.78, 0.66):
            w.zcyl(v, VX + k, 0.5, z, z + 0.12, 0.42, STEEL, METAL, segs=22)
        w.zcyl(v, VX + k, 0.5, -0.7, 0.7, 0.06, DARK, METAL, segs=8)
        for z in (-0.98, 0.9):
            w.box(v, VX + k - 0.55, z, VX + k + 0.55, z + 0.06, 0.6, 0.72, DARK, METAL)
            w.box(v, VX + k - 0.12, z - 0.01, VX + k + 0.12, z + 0.08, 0.38, 0.62, DARK, METAL)
    w.box(v, a + 0.95, -1.12, c - 0.95, 1.12, 1.04, 2.85, BROWN, PAINT, jitter=0.01)                           # the cabin, planked, a veranda each end
    for x in np.arange(a + 1.12, c - 0.95, 0.19):
        for z in (-1.13, 1.12):
            w.box(v, x, z, x + 0.012, z + 0.01, 1.08, 2.8, BROWN_D, PAINT, jitter=0.0)
    for z in (-1.135, 1.12):
        w.box(v, VX - 0.55, z, VX + 0.55, z + 0.016, 1.95, 2.5, GLASS, PAINT, jitter=0.0)
        w.box(v, VX - 0.6, z, VX + 0.6, z + 0.02, 1.88, 1.95, CREAM, PAINT, jitter=0.0)
        w.box(v, VX - 0.6, z, VX + 0.6, z + 0.02, 2.5, 2.56, CREAM, PAINT, jitter=0.0)
    for s in (-1, 1):
        x = VX + s * 3.0
        w.box(v, x - 0.05, -1.12, x + 0.05, 1.12, 1.04, 1.85, BROWN, PAINT)
        for z in (-1.07, 1.07):
            w.box(v, x - 0.05, z - 0.05, x + 0.05, z + 0.05, 1.04, 2.85, BROWN_D, PAINT)
        w.box(v, x - 0.055, -0.5, x + 0.055, 0.5, 1.5, 1.8, YEL, PAINT, jitter=0.0)
        ends(v, VX + s * 3.06, s, 0.9)
    for k, z in enumerate((-1.2, -0.8, -0.4, 0.0, 0.4, 0.8)):                                                  # a roof of six strips, bowed
        y = 2.85 + (0.16, 0.24, 0.28)[min(k, 5 - k)]
        w.box(v, a - 0.08, z, c + 0.08, z + 0.4, 2.82, y, GREY, PAINT, jitter=0.02)
    w.cyl(v, VX + 0.8, 0.45, 3.0, 0.07, 0.55, DARK, METAL, segs=12)
    v.to_object(mats, parent=r)
    q = HDPart("lo_vanlamp", seed=6512)
    w.xcyl(q, VX - 3.2, VX - 3.06, 2.05, 0.75, 0.09, "lamp", LAMP, segs=12)
    q.to_object(mats, parent=r)
    anchor("guard_spot", w.B(VX - 2.55, 1.04, 0), r)

    meta = {
        "kind": "building", "budget_kib": 390,
        "hd": {"size": 2048, "final": 1024, "livery": ("#010203",), "ao_dist": 0.7, "normal_radius": 0.02, "grain": 0.35,
               "encode": {"pos-bits": 14, "uv-bits": 12, "px-mask": 512, "q-mask": 70, "px-normal": 512, "q-normal": 70}},
        "before_export": flags,
    }
    meta["renders"] = shots("loco_hd", mats, meta, [("", ())], BLUE)
    return r, meta
