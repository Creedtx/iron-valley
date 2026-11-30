"""Props and buildings for the woodlot: logs, bundles, stump, shed, fence, gate, trolley, seedling
crate, the weighing scale Leo the buyer uses (timber sells by the kilogram), plots and a village house.
Sizes are real-world metres.
"""
import math

import bmesh
from mathutils import Vector, Matrix

from . import core
from . import textures as T


def text(body, mat, loc, size, max_width):
    """Lettering as real geometry (Blender's built-in font), facing -Y, centred on loc."""
    import bpy
    cu = bpy.data.curves.new('lettering', 'FONT')
    cu.body = body
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.size = size
    cu.extrude = 0.004
    o = bpy.data.objects.new('lettering', cu)
    core.link(o)
    bpy.context.view_layer.update()
    w = o.dimensions.x
    if w > max_width:
        cu.size = size * max_width / w
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = loc
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.view_layer.objects.active
    o.data.materials.clear()
    o.data.materials.append(mat)
    bm = bmesh.new(); bm.from_mesh(o.data)
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uvl].uv = (0.5, 0.5)
    bm.to_mesh(o.data); bm.free()
    return core.clean(o)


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
        st, stn = T.stone(256, 40)
        pa, pan = T.plaster(512, 41)
        self.stone = core.pbr('field_stone', base_tex=img('field_stone', tb(st), (256, 256)), normal_tex=img('field_stone_n', tb(stn), (256, 256), 'Non-Color'), rough=0.9)
        self.mud = core.pbr('mud_plaster', base_tex=img('mud_plaster', tb(pa), (512, 512)), normal_tex=img('mud_plaster_n', tb(pan), (512, 512), 'Non-Color'), rough=0.95)
        self.lime = core.pbr('lime_wash', (0.9, 0.88, 0.8, 1), rough=0.9)
        self.handle_wood = core.pbr('handle_wood', (0.45, 0.3, 0.16, 1), rough=0.6)
        self.can = core.pbr('can_green', (0.2, 0.45, 0.3, 1), rough=0.4, metal=0.6)
        self.rubber = core.pbr('rubber', (0.05, 0.05, 0.05, 1), rough=0.9)
        self.seedling_leaf = None  # set by build from the poplar leaves


def log(bm, start, end, radius, sides=14, rng=None, knots=2):
    """One log: irregular bark tube (radial noise, a slight bend, branch knots) with end-grain caps
    (material index 0 = bark, 1 = end grain)."""
    a, b = Vector(start), Vector(end)
    n = 6
    bend = Vector((rng.uniform(-0.01, 0.01), 0, rng.uniform(-0.01, 0.01))) if rng else Vector()
    pts = [a.lerp(b, i / n) + bend * math.sin(math.pi * i / n) for i in range(n + 1)]
    radii = [radius * (1.0 + (rng.uniform(-0.03, 0.03) if rng else 0)) * (1.02 - 0.04 * i / n) for i in range(n + 1)]
    faces, caps = core.tube(bm, pts, radii, sides, cap_start=True, cap_end=True, uv_v_scale=0.8, uv_u_repeat=2)
    for c in caps:
        c.material_index = 1
    if rng:
        side_verts = {v for f in faces for v in f.verts}
        axis = (b - a).normalized()
        for v in side_verts:
            t = (v.co - a).dot(axis)
            centre = a + axis * t
            d = v.co - centre
            if d.length > 1e-6:
                v.co = centre + d * (1 + rng.uniform(-0.035, 0.035))
        for _ in range(knots):
            t = rng.uniform(0.2, 0.8)
            ang = rng.uniform(0, 2 * math.pi)
            centre = a.lerp(b, t)
            for v in side_verts:
                d = v.co - (a + axis * (v.co - a).dot(axis))
                if d.length < 1e-6:
                    continue
                dirn = d.normalized()
                ref = Vector((math.cos(ang), 0, math.sin(ang))) if abs(axis.y) > 0.9 else Vector((0, math.cos(ang), math.sin(ang)))
                w = max(0.0, dirn.dot(ref)) ** 12 * max(0.0, 1 - abs((v.co - centre).dot(axis)) / (radius * 0.8))
                v.co += dirn * radius * 0.22 * w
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
    """Board-and-gap tool shed (4 x 3 m): stone footing, corner posts, individual vertical boards,
    lean-to corrugated roof on purlins with fascia, braced plank door with strap hinges and latch,
    four-pane window with sill, painted name board with lettering. Front faces -Y."""
    rng = core.rng(77)
    parts = []
    W, D, H = 4.0, 3.0, 2.3
    # stone footing
    bm = bmesh.new()

    def course(y0, y1, x0, x1, along_x):
        nonlocal bm
        pos = x0
        while pos < x1:
            L = rng.uniform(0.32, 0.5)
            c = min(pos + L / 2, x1)
            if along_x:
                core.box(bm, (c, (y0 + y1) / 2, 0.08), (min(L, x1 - pos) - 0.02, 0.26, 0.18 + rng.uniform(-0.03, 0.03)), rot_z=rng.uniform(-0.04, 0.04), uv_scale=1.5)
            else:
                core.box(bm, ((y0 + y1) / 2, c, 0.08), (0.26, min(L, x1 - pos) - 0.02, 0.18 + rng.uniform(-0.03, 0.03)), rot_z=rng.uniform(-0.04, 0.04), uv_scale=1.5)
            pos += L
    course(-D / 2 - 0.05, -D / 2 + 0.15, -W / 2 - 0.1, W / 2 + 0.1, True)
    course(D / 2 - 0.15, D / 2 + 0.05, -W / 2 - 0.1, W / 2 + 0.1, True)
    course(-W / 2 - 0.05, -W / 2 + 0.15, -D / 2 + 0.15, D / 2 - 0.15, False)
    course(W / 2 - 0.15, W / 2 + 0.05, -D / 2 + 0.15, D / 2 - 0.15, False)
    parts.append(core.bevel_mesh(core.mesh_object('footing', bm, m.stone), 0.025, 1))
    # boards: front (-Y) taller for the lean-to roof
    bm = bmesh.new()
    bw, t = 0.19, 0.025
    def wall(axis, fixed, length, h0, h1, door=None, window=None):
        nb = int(length / (bw + 0.012))
        for i in range(nb):
            u = -length / 2 + (i + 0.5) * length / nb
            hh = h0 + (h1 - h0) * (i + 0.5) / nb if axis == 'y' else h0
            if door and door[0] < u < door[1]:
                continue
            w = bw * rng.uniform(0.92, 1.0)
            if axis == 'x':
                segs = [(0.17, hh)] if not (window and window[0] < u < window[1]) else [(0.17, window[2]), (window[3], hh)]
                for z0, z1 in segs:
                    core.box(bm, (u, fixed, (z0 + z1) / 2), (w, t, z1 - z0), uv_scale=0.45)
            else:
                core.box(bm, (fixed, u, (0.17 + hh) / 2), (t, w, hh - 0.17), uv_scale=0.45)
    wall('x', -D / 2, W, H + 0.35, H + 0.35, door=(0.12, 1.08), window=(-1.55, -0.65, 1.1, 1.75))
    wall('x', D / 2, W, H, H)
    wall('y', -W / 2, D, H + 0.35, H)
    wall('y', W / 2, D, H + 0.35, H)
    boards = core.mesh_object('boards', bm, m.planks)  # the gaps between boards carry the detail; no bevel needed
    parts.append(boards)
    # corner posts and top plates
    bm = bmesh.new()
    for cx in (-W / 2, W / 2):
        for cy, hh in ((-D / 2, H + 0.35), (D / 2, H)):
            core.box(bm, (cx, cy, (0.17 + hh) / 2), (0.1, 0.1, hh - 0.17), uv_scale=0.8)
    parts.append(core.bevel_mesh(core.mesh_object('posts', bm, m.bark), 0.01, 2))
    # purlins and fascia under the roof
    bm = bmesh.new()
    for y in (-D / 2 - 0.15, 0, D / 2 + 0.15):
        z = H + 0.35 - (y + D / 2 + 0.3) / (D + 0.6) * 0.42
        core.box(bm, (0, y, z - 0.01), (W + 0.5, 0.08, 0.1), uv_scale=0.8)
    parts.append(core.bevel_mesh(core.mesh_object('purlins', bm, m.planks), 0.008, 1))
    # corrugated roof: sine profile across x, overhanging
    bm = bmesh.new()
    nx, ny = 64, 2
    rw, rd = W + 0.5, D + 0.6
    grid = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            xx = (i / nx - 0.5) * rw
            yy = (j / ny - 0.5) * rd
            zz = H + 0.35 - (yy + rd / 2) / rd * 0.42 + 0.02 * math.sin(i / nx * math.pi * 2 * 26) + 0.06
            grid[i, j] = bm.verts.new((xx, yy, zz))
    uv = bm.loops.layers.uv.verify()
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((grid[i, j], grid[i, j + 1], grid[i + 1, j + 1], grid[i + 1, j]))
            for l in f.loops:
                l[uv].uv = (l.vert.co.x * 0.8, l.vert.co.y * 0.8)
    m.tin.use_backface_culling = False
    parts.append(core.mesh_object('roof', bm, m.tin, smooth=True))
    # door: vertical planks, Z brace, strap hinges, latch
    bm = bmesh.new()
    for k in range(5):
        core.box(bm, (0.17 + k * 0.18, -D / 2 - 0.015, 1.02), (0.17, 0.03, 1.9), uv_scale=0.6)
    for z in (0.4, 1.65):
        core.box(bm, (0.53, -D / 2 - 0.045, z), (0.9, 0.03, 0.12), uv_scale=0.6)
    door = core.mesh_object('door', bm, m.paint_green)
    core.bevel_mesh(door, 0.004, 1)
    parts.append(door)
    bm = bmesh.new()
    brace = Matrix.Translation((0.53, -D / 2 - 0.045, 1.02)) @ Matrix.Rotation(math.atan2(1.25, 0.8), 4, 'Y') @ Matrix.Diagonal((1.45, 0.03, 0.11, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=brace)
    core.box_uv(bm, bm.faces, 0.6)
    parts.append(core.mesh_object('door_brace', bm, m.paint_green))
    bm = bmesh.new()
    for z in (0.4, 1.65):
        core.box(bm, (0.35, -D / 2 - 0.065, z), (0.5, 0.008, 0.05))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.018, radius2=0.018, depth=0.1, matrix=Matrix.Translation((0.11, -D / 2 - 0.06, z)))
    core.box(bm, (0.95, -D / 2 - 0.07, 1.05), (0.12, 0.01, 0.03))
    parts.append(core.mesh_object('ironwork', bm, m.iron_dark, smooth=True))
    # window: glass, frame with mullions, sill
    bm = bmesh.new(); core.box(bm, (-1.1, -D / 2 + 0.0, 1.425), (0.9, 0.012, 0.65))
    parts.append(core.mesh_object('glass', bm, m.glass))
    bm = bmesh.new()
    for (cx, cz, sx, sz) in [(-1.1, 1.77, 0.98, 0.06), (-1.1, 1.08, 0.98, 0.06), (-1.57, 1.425, 0.06, 0.72), (-0.63, 1.425, 0.06, 0.72), (-1.1, 1.425, 0.035, 0.66), (-1.1, 1.425, 0.9, 0.035)]:
        core.box(bm, (cx, -D / 2 - 0.03, cz), (sx, 0.05, sz))
    core.box(bm, (-1.1, -D / 2 - 0.06, 1.04), (1.1, 0.12, 0.04))
    parts.append(core.bevel_mesh(core.mesh_object('window_frame', bm, m.paint_cream), 0.006, 1))
    # name board with lettering
    bm = bmesh.new(); core.box(bm, (-0.3, -D / 2 - 0.04, 2.38), (2.0, 0.04, 0.34))
    parts.append(core.bevel_mesh(core.mesh_object('sign', bm, m.paint_green), 0.008, 1))
    parts.append(text('WOODLOT  &  SAW', m.paint_cream, (-0.3, -D / 2 - 0.062, 2.38), 0.17, 1.8))
    return core.join(parts, name)


def fence_segment(m, name='fence_segment', length=2.0):
    """2 m split-rail segment: a round post at the start, two hewn rails (repeat along a path)."""
    bm = bmesh.new()
    core.tube(bm, [Vector((0, 0, -0.05)), Vector((0, 0, 1.02))], [0.065, 0.058], 10, cap_end=True, uv_v_scale=1)
    rails = bmesh.new()
    for z in (0.4, 0.8):
        core.box(rails, (length / 2, 0, z), (length + 0.12, 0.07, 0.1), uv_scale=1.2)
    r = core.mesh_object('rails', rails, m.bark)
    core.bevel_mesh(r, 0.012, 2)
    post = core.mesh_object('post', bm, m.bark, smooth=True)
    return core.join([post, r], name)


def gate(m, name='gate'):
    """Timber gateway: two round posts, a cross beam with knee braces, and a painted name board."""
    parts = []
    bm = bmesh.new()
    for x in (-1.7, 1.7):
        core.tube(bm, [Vector((x, 0, -0.1)), Vector((x, 0, 2.25))], [0.12, 0.105], 12, cap_end=True, uv_v_scale=0.8)
    parts.append(core.mesh_object('posts', bm, m.bark, smooth=True))
    bm = bmesh.new()
    core.box(bm, (0, 0, 2.1), (3.9, 0.16, 0.18), uv_scale=1)
    parts.append(core.bevel_mesh(core.mesh_object('beam', bm, m.bark), 0.015, 2))
    bm = bmesh.new()
    for sx in (1, -1):
        core.tube(bm, [Vector((sx * 1.62, 0, 1.6)), Vector((sx * 1.2, 0, 2.02))], [0.04, 0.04], 8, cap_start=True, cap_end=True)
    parts.append(core.mesh_object('braces', bm, m.bark, smooth=True))
    bm = bmesh.new(); core.box(bm, (0, -0.1, 2.48), (2.0, 0.05, 0.44))
    parts.append(core.bevel_mesh(core.mesh_object('board', bm, m.paint_green), 0.01, 2))
    bm = bmesh.new()
    for (cx, cz, sx, sz) in [(0, 2.71, 2.08, 0.04), (0, 2.25, 2.08, 0.04), (-1.02, 2.48, 0.04, 0.5), (1.02, 2.48, 0.04, 0.5)]:
        core.box(bm, (cx, -0.13, cz), (sx, 0.03, sz))
    parts.append(core.mesh_object('board_frame', bm, m.paint_cream))
    parts.append(text('GREEN VALLEY TIMBER', m.paint_cream, (0, -0.128, 2.48), 0.2, 1.8))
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
    """Tripod with a hanging spring dial scale and a timber sling - Leo the buyer weighs every load."""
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
    bt = bmesh.new()
    for k in range(16):  # dial graduations
        a = math.radians(-120 + 240 * k / 15)
        L = 0.022 if k % 5 == 0 else 0.012
        r0 = 0.105
        cx, cz = math.sin(a) * (r0 - L / 2), 1.4 + math.cos(a) * (r0 - L / 2)
        bmesh.ops.create_cube(bt, size=1.0, matrix=Matrix.Translation((cx, -0.034, cz)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Diagonal((0.003, 0.002, L, 1)))
    core.box_uv(bt, bt.faces, 1)
    parts.append(core.mesh_object('ticks', bt, m.iron_dark))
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
    """Single-storey mud-plaster house: stone plinth, plastered walls, lime-washed parapet and band,
    projecting roof beams, timber door frame and double door, shuttered windows, two steps."""
    rng = core.rng(seed)
    parts = []
    W, D, H = 6.0, 4.5, 3.0
    bm = bmesh.new(); core.box(bm, (0, 0, H / 2 + 0.25), (W, D, H - 0.5), uv_scale=0.35)
    parts.append(core.bevel_mesh(core.mesh_object('walls', bm, m.mud), 0.05, 3))
    bm = bmesh.new(); core.box(bm, (0, 0, 0.25), (W + 0.16, D + 0.16, 0.5), uv_scale=1.2)
    parts.append(core.bevel_mesh(core.mesh_object('plinth', bm, m.stone), 0.04, 2))
    bm = bmesh.new()
    core.box(bm, (0, 0, H + 0.2), (W + 0.12, D + 0.12, 0.4), uv_scale=0.5)
    parts.append(core.bevel_mesh(core.mesh_object('parapet', bm, m.lime), 0.03, 2))
    bm = bmesh.new()
    for z in (2.25,):
        core.box(bm, (0, -D / 2 - 0.01, z), (W + 0.02, 0.03, 0.12), uv_scale=0.5)
    parts.append(core.mesh_object('band', bm, m.lime))
    # door: frame + two leaves
    bm = bmesh.new()
    for (cx, cz, sx, sz) in [(0.8, 2.33, 1.4, 0.14), (0.15, 1.2, 0.12, 2.3), (1.45, 1.2, 0.12, 2.3)]:
        core.box(bm, (cx, -D / 2 - 0.05, cz), (sx, 0.12, sz), uv_scale=1)
    parts.append(core.bevel_mesh(core.mesh_object('door_frame', bm, m.bark), 0.012, 2))
    bm = bmesh.new()
    for cx in (0.47, 1.13):
        core.box(bm, (cx, -D / 2 - 0.02, 1.27), (0.62, 0.05, 2.04), uv_scale=0.7)
    parts.append(core.bevel_mesh(core.mesh_object('door', bm, m.planks), 0.006, 1))
    # windows with shutters
    bm = bmesh.new()
    for x in (-1.6, 2.4):
        core.box(bm, (x, -D / 2 + 0.01, 1.75), (0.7, 0.03, 0.7))
    parts.append(core.mesh_object('windows', bm, m.glass))
    bm = bmesh.new()
    for x in (-1.6, 2.4):
        for sx in (-1, 1):
            core.box(bm, (x + sx * 0.55, -D / 2 - 0.04, 1.75), (0.36, 0.04, 0.78), rot_z=sx * 0.25, uv_scale=0.8)
        core.box(bm, (x, -D / 2 - 0.06, 1.36), (0.86, 0.14, 0.06))
    parts.append(core.bevel_mesh(core.mesh_object('shutters', bm, m.paint_green), 0.006, 1))
    # steps
    bm = bmesh.new()
    core.box(bm, (0.8, -D / 2 - 0.35, 0.12), (1.6, 0.4, 0.24), uv_scale=1.2)
    core.box(bm, (0.8, -D / 2 - 0.65, 0.05), (1.8, 0.3, 0.1), uv_scale=1.2)
    parts.append(core.bevel_mesh(core.mesh_object('steps', bm, m.stone), 0.02, 2))
    # projecting roof beams (vigas)
    bm = bmesh.new()
    for i in range(7):
        x = -W / 2 + 0.4 + i * (W - 0.8) / 6
        core.tube(bm, [Vector((x, -D / 2 - 0.4, H - 0.12)), Vector((x, -D / 2 + 0.1, H - 0.12))], [0.075, 0.075], 10, cap_start=True, cap_end=True)
    beams = core.mesh_object('beams', bm, [m.bark, m.end], smooth=True)
    parts.append(beams)
    return core.join(parts, name)


