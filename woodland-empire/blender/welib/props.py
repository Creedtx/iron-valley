"""Props and buildings for the woodlot: logs, bundles, stump, shed, fence, gate, trolley, seedling
crate, the weighing scale Bilal uses (timber sells by the kilogram), plots and a village house.
Sizes are real-world metres.
"""
import math

import bmesh
from mathutils import Vector, Matrix

from . import core
from . import textures as T


class Mats:
    """All prop materials, built once."""

    def __init__(self):
        rb, rbn, rbr = T.bark('rough', 512, 21)
        eg, egn = T.end_grain(256, 22)
        pl, pln, plr = T.planks(512, 23)
        so, son, sor = T.soil(512, 24)
        cg, cgm = T.corrugated(256, 25)
        rp, rpn = T.rope(128, 26)
        img = core.image
        tb = T.to_blender
        self.bark = core.pbr('bark_log', base_tex=img('bark_log', tb(rb), (512, 512)), normal_tex=img('bark_log_n', tb(rbn), (512, 512), 'Non-Color'),
                             rough_tex=img('bark_log_r', tb(rbr), (512, 512), 'Non-Color'))
        self.end = core.pbr('end_grain', base_tex=img('end_grain', tb(eg), (256, 256)), normal_tex=img('end_grain_n', tb(egn), (256, 256), 'Non-Color'), rough=0.7)
        self.planks = core.pbr('planks', base_tex=img('planks', tb(pl), (512, 512)), normal_tex=img('planks_n', tb(pln), (512, 512), 'Non-Color'),
                               rough_tex=img('planks_r', tb(plr), (512, 512), 'Non-Color'))
        self.soil = core.pbr('soil_tilled', base_tex=img('soil', tb(so), (512, 512)), normal_tex=img('soil_n', tb(son), (512, 512), 'Non-Color'),
                             rough_tex=img('soil_r', tb(sor), (512, 512), 'Non-Color'), normal_strength=1.4)
        self.tin = core.pbr('corrugated', base_tex=img('corrugated', tb(cg), (256, 256)), rough_tex=img('corrugated_mr', tb(cgm), (256, 256), 'Non-Color'), metal=0.8, rough=0.4)
        self.rope = core.pbr('rope', base_tex=img('rope', tb(rp), (128, 128)), normal_tex=img('rope_n', tb(rpn), (128, 128), 'Non-Color'), rough=0.9)
        self.steel = core.pbr('steel', (0.55, 0.56, 0.58, 1), rough=0.35, metal=1.0)
        self.iron_dark = core.pbr('iron_dark', (0.12, 0.12, 0.13, 1), rough=0.5, metal=0.9)
        self.brass = core.pbr('brass', (0.78, 0.6, 0.26, 1), rough=0.3, metal=1.0)
        self.paint_green = core.pbr('paint_green', (0.08, 0.28, 0.16, 1), rough=0.5)
        self.paint_cream = core.pbr('paint_cream', (0.86, 0.8, 0.66, 1), rough=0.7)
        self.paint_coral = core.pbr('paint_coral', (0.85, 0.36, 0.18, 1), rough=0.55)
        self.dial = core.pbr('scale_dial', (0.95, 0.94, 0.9, 1), rough=0.3)
        self.glass = core.pbr('glass_dark', (0.1, 0.14, 0.16, 1), rough=0.05, metal=0.2)
        self.mud = core.pbr('mud_plaster', (0.72, 0.58, 0.42, 1), rough=0.95)
        self.lime = core.pbr('lime_wash', (0.9, 0.88, 0.8, 1), rough=0.9)
        self.handle_wood = core.pbr('handle_wood', (0.45, 0.3, 0.16, 1), rough=0.6)
        self.can = core.pbr('can_green', (0.2, 0.45, 0.3, 1), rough=0.4, metal=0.6)
        self.rubber = core.pbr('rubber', (0.05, 0.05, 0.05, 1), rough=0.9)
        self.seedling_leaf = None  # set by build from the poplar leaves


def log(bm, start, end, radius, sides=12, rng=None):
    """One log: bark tube with end-grain caps (material index 0 = bark, 1 = end grain)."""
    a, b = Vector(start), Vector(end)
    n = 4
    pts = [a.lerp(b, i / n) for i in range(n + 1)]
    radii = [radius * (1.0 + (rng.uniform(-0.04, 0.04) if rng else 0)) for _ in pts]
    faces, caps = core.tube(bm, pts, radii, sides, cap_start=True, cap_end=True, uv_v_scale=0.8, uv_u_repeat=2)
    for c in caps:
        c.material_index = 1
    return faces, caps


LOG_R = 0.097  # 7 logs of about 19 cm, 1.2 m long = 0.22 m3 of wood = 100 kg of poplar at 450 kg/m3


def log_bundle(m, name='log_bundle', seed=1, density=450):
    """A bundle of 7 logs (hexagonal 2-3-2 stack, 1.2 m) tied with two rope bands. Its real volume
    sets its weight, which the build report checks against data/trees.json (bundle_kg)."""
    rng = core.rng(seed)
    bm = bmesh.new()
    L = 1.2
    r = LOG_R
    rows = [(-r, r), (r, r), (-2 * r, r + 1.732 * r), (0, r + 1.732 * r), (2 * r, r + 1.732 * r), (-r, r + 3.464 * r), (r, r + 3.464 * r)]
    vol = 0.0
    for x, z in rows:
        rr = r * rng.uniform(0.92, 1.0)
        off = rng.uniform(-0.05, 0.05)
        log(bm, (x, -L / 2 + off, z), (x, L / 2 + off, z), rr, 12, rng)
        vol += math.pi * rr * rr * L
    o = core.mesh_object(name, bm, [m.bark, m.end], smooth=True)
    bands = []
    cz = r + 1.732 * r
    for y in (-0.33, 0.33):
        br = bmesh.new()
        bmesh.ops.create_cone(br, cap_ends=False, segments=24, radius1=1.0, radius2=1.0, depth=0.04,
                              matrix=Matrix.Translation((0, y, cz)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((3.05 * r, 2.85 * r, 1, 1)))
        core.box_uv(br, br.faces, 8)
        bands.append(core.mesh_object('band', br, m.rope, smooth=True))
    m.rope.use_backface_culling = False
    out = core.join([o] + bands, name)
    out['volume_m3'] = round(vol, 4)
    out['kg'] = round(vol * density, 1)
    return out


def stump(m, name='stump', radius=0.2, seed=3):
    rng = core.rng(seed)
    bm = bmesh.new()
    pts = [Vector((0, 0, -0.05)), Vector((0, 0, 0.1)), Vector((0, 0, 0.32))]
    f, caps = core.tube(bm, pts, [radius * 1.4, radius * 1.08, radius], 14, cap_end=True, uv_v_scale=1.5, uv_u_repeat=2)
    for c in caps:
        c.material_index = 1
    for k in range(6):
        a = k / 6 * 2 * math.pi + rng.uniform(-0.25, 0.25)
        rp = [Vector((math.cos(a) * radius * 0.7, math.sin(a) * radius * 0.7, 0.12)), Vector((math.cos(a) * radius * 1.5, math.sin(a) * radius * 1.5, 0.02)),
              Vector((math.cos(a) * radius * 2.2, math.sin(a) * radius * 2.2, -0.05))]
        core.tube(bm, rp, [radius * 0.35, radius * 0.2, radius * 0.06], 6, uv_v_scale=2)
    return core.mesh_object(name, bm, [m.bark, m.end], smooth=True)


def plot(m, name='plot', size=2.4, seed=4):
    """Tilled bed: a slightly raised, furrowed soil patch with a rounded edge."""
    bm = bmesh.new()
    res = 24
    verts = {}
    for i in range(res + 1):
        for j in range(res + 1):
            x = (i / res - 0.5) * size
            y = (j / res - 0.5) * size
            edge = max(abs(x), abs(y)) / (size / 2)
            hgt = 0.09 * (1 - edge ** 6) + 0.018 * math.cos(y / size * 2 * math.pi * 4) * (1 - edge ** 4)
            verts[i, j] = bm.verts.new((x, y, hgt))
    uv = bm.loops.layers.uv.verify()
    for i in range(res):
        for j in range(res):
            f = bm.faces.new((verts[i, j], verts[i + 1, j], verts[i + 1, j + 1], verts[i, j + 1]))
            for l in f.loops:
                l[uv].uv = (l.vert.co.x / size + 0.5, l.vert.co.y / size + 0.5)
    return core.mesh_object(name, bm, m.soil, smooth=True)


def shed(m, name='shed'):
    """Plank tool shed (4 x 3 m) with a corrugated tin lean-to roof, door, window and sign board."""
    parts = []
    W, D, H = 4.0, 3.0, 2.3
    bm = bmesh.new()
    t = 0.06
    for (cx, cy, sx, sy, h) in [(0, -D / 2, W, t, H + 0.35), (0, D / 2, W, t, H), (-W / 2, 0, t, D, H), (W / 2, 0, t, D, H)]:
        core.box(bm, (cx, cy, h / 2), (sx, sy, h), uv_scale=0.45)
    parts.append(core.mesh_object('walls', bm, m.planks))
    # gable fill on the side walls (lean-to: front higher)
    bm = bmesh.new()
    for x in (-W / 2, W / 2):
        a = bm.verts.new((x, -D / 2, H)); b = bm.verts.new((x, D / 2, H)); c = bm.verts.new((x, -D / 2, H + 0.35))
        bm.faces.new((a, b, c))
    core.box_uv(bm, bm.faces, 0.45)
    parts.append(core.mesh_object('gable', bm, m.planks))
    parts[-1].data.materials[0].use_backface_culling = False
    # corrugated roof: sine profile across x
    bm = bmesh.new()
    nx, ny = 60, 2
    rw, rd = W + 0.5, D + 0.6
    grid = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = (i / nx - 0.5) * rw
            y = (j / ny - 0.5) * rd
            z = H + 0.35 - (y + rd / 2) / rd * 0.42 + 0.025 * math.sin(i / nx * math.pi * 2 * 24) + 0.03
            grid[i, j] = bm.verts.new((x, y, z))
    uv = bm.loops.layers.uv.verify()
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((grid[i, j], grid[i, j + 1], grid[i + 1, j + 1], grid[i + 1, j]))
            for l in f.loops:
                l[uv].uv = (l.vert.co.x * 0.8, l.vert.co.y * 0.8)
    roof = core.mesh_object('roof', bm, m.tin, smooth=True)
    m.tin.use_backface_culling = False
    parts.append(roof)
    # door, window, sign
    bm = bmesh.new(); core.box(bm, (0.6, -D / 2 - 0.04, 0.95), (0.9, 0.04, 1.9), uv_scale=0.6)
    parts.append(core.mesh_object('door', bm, m.paint_green))
    bm = bmesh.new(); core.box(bm, (-1.1, -D / 2 - 0.035, 1.4), (0.8, 0.03, 0.6))
    parts.append(core.mesh_object('window', bm, m.glass))
    bm = bmesh.new()
    for (cx, cz, sx, sz) in [(-1.1, 1.72, 0.92, 0.06), (-1.1, 1.08, 0.92, 0.06), (-1.56, 1.4, 0.06, 0.7), (-0.64, 1.4, 0.06, 0.7), (-1.1, 1.4, 0.04, 0.6)]:
        core.box(bm, (cx, -D / 2 - 0.05, cz), (sx, 0.05, sz))
    parts.append(core.mesh_object('window_frame', bm, m.paint_cream))
    bm = bmesh.new(); core.box(bm, (-0.3, -D / 2 - 0.045, 2.35), (1.9, 0.04, 0.32))
    parts.append(core.mesh_object('sign', bm, m.paint_green))
    bm = bmesh.new(); core.box(bm, (0.95, -D / 2 - 0.09, 0.95), (0.05, 0.05, 0.05))
    parts.append(core.mesh_object('door_knob', bm, m.brass))
    return core.join(parts, name)


def fence_segment(m, name='fence_segment', length=2.0):
    """2 m split-rail segment: one post at the start, two rails (repeat along a path in three.js)."""
    bm = bmesh.new()
    core.box(bm, (0, 0, 0.5), (0.11, 0.11, 1.0), uv_scale=1.2)
    for z in (0.38, 0.78):
        core.box(bm, (length / 2, 0, z), (length + 0.08, 0.06, 0.09), uv_scale=1.2)
    return core.mesh_object(name, bm, m.bark)


def gate(m, name='gate'):
    parts = []
    bm = bmesh.new()
    for x in (-1.7, 1.7):
        core.box(bm, (x, 0, 1.1), (0.2, 0.2, 2.2), uv_scale=1)
    core.box(bm, (0, 0, 2.05), (3.8, 0.16, 0.18), uv_scale=1)
    parts.append(core.mesh_object('posts', bm, m.bark))
    bm = bmesh.new(); core.box(bm, (0, -0.1, 2.45), (2.0, 0.05, 0.42))
    parts.append(core.mesh_object('board', bm, m.paint_green))
    bm = bmesh.new()
    for (cx, cz, sx, sz) in [(0, 2.67, 2.06, 0.04), (0, 2.23, 2.06, 0.04), (-1.01, 2.45, 0.04, 0.48), (1.01, 2.45, 0.04, 0.48)]:
        core.box(bm, (cx, -0.13, cz), (sx, 0.03, sz))
    parts.append(core.mesh_object('board_frame', bm, m.paint_cream))
    return core.join(parts, name)


def trolley(m, name='hand_trolley'):
    """Two-wheel timber trolley: plank bed, steel frame, rubber tyres, long handles."""
    parts = []
    bm = bmesh.new(); core.box(bm, (0, 0, 0.42), (1.1, 0.62, 0.05), uv_scale=1.2)
    for y in (-0.3, 0.3):
        core.box(bm, (0, y, 0.52), (1.1, 0.04, 0.16), uv_scale=1.2)
    parts.append(core.mesh_object('bed', bm, m.planks))
    bm = bmesh.new()
    for y in (-0.27, 0.27):
        core.tube(bm, [Vector((0.55, y, 0.39)), Vector((-0.55, y, 0.39)), Vector((-1.1, y, 0.62))], [0.018, 0.018, 0.016], 8, cap_start=True, cap_end=True)
    core.tube(bm, [Vector((0.3, -0.36, 0.2)), Vector((0.3, 0.36, 0.2))], [0.015, 0.015], 8, cap_start=True, cap_end=True)
    for y in (-0.27, 0.27):
        core.tube(bm, [Vector((0.3, y, 0.2)), Vector((0.3, y, 0.39))], [0.015, 0.015], 6)
    parts.append(core.mesh_object('frame', bm, m.iron_dark, smooth=True))
    for y in (-0.36, 0.36):
        bw = bmesh.new()
        bmesh.ops.create_cone(bw, cap_ends=True, segments=20, radius1=0.2, radius2=0.2, depth=0.07, matrix=Matrix.Translation((0.3, y, 0.2)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        w = core.mesh_object(f'wheel{y}', bw, m.rubber, smooth=True)
        hb = bmesh.new()
        bmesh.ops.create_cone(hb, cap_ends=True, segments=12, radius1=0.09, radius2=0.09, depth=0.075, matrix=Matrix.Translation((0.3, y, 0.2)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        hub = core.mesh_object('hub', hb, m.paint_coral, smooth=True)
        parts += [w, hub]
    for y in (-0.27, 0.27):
        bg = bmesh.new()
        core.tube(bg, [Vector((-1.08, y, 0.61)), Vector((-1.25, y, 0.68))], [0.024, 0.024], 8, cap_start=True, cap_end=True)
        parts.append(core.mesh_object('grip', bg, m.rubber, smooth=True))
    return core.join(parts, name)


def weighing_scale(m, name='weighing_scale'):
    """Tripod with a hanging spring dial scale and a timber sling - Bilal weighs every load."""
    parts = []
    bm = bmesh.new()
    top = Vector((0, 0, 2.1))
    for k in range(3):
        a = k / 3 * 2 * math.pi + 0.3
        foot = Vector((math.cos(a) * 0.95, math.sin(a) * 0.95, 0))
        core.tube(bm, [foot, top], [0.04, 0.032], 8, cap_start=True, cap_end=True, uv_v_scale=1)
    parts.append(core.mesh_object('tripod', bm, m.bark, smooth=True))
    bm = bmesh.new()
    core.tube(bm, [Vector((0, 0, 2.1)), Vector((0, 0, 1.55))], [0.008, 0.008], 6)
    core.tube(bm, [Vector((0, 0, 1.25)), Vector((0, 0, 1.05))], [0.01, 0.01], 6)
    parts.append(core.mesh_object('chain', bm, m.steel, smooth=True))
    bd = bmesh.new()
    bmesh.ops.create_cone(bd, cap_ends=True, segments=24, radius1=0.14, radius2=0.14, depth=0.06, matrix=Matrix.Translation((0, 0, 1.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    parts.append(core.mesh_object('dial_body', bd, m.paint_coral, smooth=True))
    bf = bmesh.new()
    bmesh.ops.create_circle(bf, cap_ends=True, segments=24, radius=0.12, matrix=Matrix.Translation((0, -0.031, 1.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    parts.append(core.mesh_object('dial_face', bf, m.dial))
    bn = bmesh.new(); core.box(bn, (0.04, -0.035, 1.42), (0.09, 0.004, 0.01), rot_z=0)
    needle = core.mesh_object('needle', bn, m.iron_dark)
    needle.rotation_euler = (0, math.radians(-35), 0)
    parts.append(needle)
    # sling: rope cradle under the hook
    bs = bmesh.new()
    for x in (-0.35, 0.35):
        core.tube(bs, [Vector((0, 0, 1.05)), Vector((x, 0, 0.55))], [0.012, 0.012], 6)
    core.tube(bs, [Vector((-0.4, 0, 0.55)), Vector((0, 0, 0.48)), Vector((0.4, 0, 0.55))], [0.015, 0.015, 0.015], 6)
    parts.append(core.mesh_object('sling', bs, m.rope, smooth=True))
    o = core.join(parts, name)
    return o


def seedling_crate(m, leaves_mat, name='seedling_crate', seed=7):
    rng = core.rng(seed)
    parts = []
    bm = bmesh.new()
    core.box(bm, (0, 0, 0.04), (0.9, 0.6, 0.04), uv_scale=1.5)
    for (cx, cy, sx, sy) in [(0, -0.3, 0.9, 0.03), (0, 0.3, 0.9, 0.03), (-0.45, 0, 0.03, 0.6), (0.45, 0, 0.03, 0.6)]:
        core.box(bm, (cx, cy, 0.14), (sx, sy, 0.2), uv_scale=1.5)
    parts.append(core.mesh_object('crate', bm, m.planks))
    bs = bmesh.new()
    core.box(bs, (0, 0, 0.2), (0.86, 0.56, 0.06), uv_scale=1)
    parts.append(core.mesh_object('crate_soil', bs, m.soil))
    bl = bmesh.new()
    cells = [(0.0, 0.5, 0.5, 1.0), (0.5, 0.5, 1.0, 1.0)]
    for i in range(4):
        for j in range(3):
            c = Vector((-0.33 + i * 0.22, -0.18 + j * 0.18, 0.36))
            for a in (0, math.pi / 2):
                n = Vector((math.cos(a + rng.uniform(-0.3, 0.3)), math.sin(a + rng.uniform(-0.3, 0.3)), 0))
                core.card(bl, c, n, Vector((0, 0, 1)), 0.2, 0.28, cells[(i + j) % 2])
    parts.append(core.mesh_object('crate_seedlings', bl, leaves_mat))
    return core.join(parts, name)


def village_house(m, name='village_house', seed=8):
    """Single-storey mud-plaster house with a flat roof, parapet, wooden door and a lime-washed band."""
    rng = core.rng(seed)
    parts = []
    W, D, H = 6.0, 4.5, 3.0
    bm = bmesh.new(); core.box(bm, (0, 0, H / 2), (W, D, H), uv_scale=0.5)
    parts.append(core.mesh_object('walls', bm, m.mud))
    bm = bmesh.new(); core.box(bm, (0, 0, H + 0.2), (W + 0.1, D + 0.1, 0.4), uv_scale=0.5)
    parts.append(core.mesh_object('parapet', bm, m.lime))
    bm = bmesh.new(); core.box(bm, (0, 0, 0.25), (W + 0.12, D + 0.12, 0.5), uv_scale=0.5)
    parts.append(core.mesh_object('plinth', bm, m.lime))
    bm = bmesh.new(); core.box(bm, (0.8, -D / 2 - 0.04, 1.1), (1.1, 0.06, 2.1), uv_scale=0.8)
    parts.append(core.mesh_object('door', bm, m.planks))
    bm = bmesh.new()
    for x in (-1.6, 2.3):
        core.box(bm, (x, -D / 2 - 0.03, 1.7), (0.7, 0.04, 0.7))
    parts.append(core.mesh_object('windows', bm, m.glass))
    # roof beams poking out (vigas)
    bm = bmesh.new()
    for i in range(7):
        x = -W / 2 + 0.4 + i * (W - 0.8) / 6
        core.tube(bm, [Vector((x, -D / 2 - 0.35, H - 0.15)), Vector((x, -D / 2 + 0.1, H - 0.15))], [0.07, 0.07], 8, cap_start=True, cap_end=True)
    beams = core.mesh_object('beams', bm, [m.bark, m.end], smooth=True)
    parts.append(beams)
    return core.join(parts, name)
