"""Procedural trees. Lombardy poplar first: a columnar tree with steep, upward-curving branches.

A tree is a trunk tube, branch tubes and leaf cards (crossed quads with an alpha leaf-cluster
atlas). Leaf normals are bent outward from the crown so the foliage shades as a soft volume.
Every growth stage and LOD is generated from the same seed, so stages look like the same tree.
"""
import math

import bmesh
import bpy
from mathutils import Vector, Matrix, Quaternion

from . import core
from . import textures as T

GOLDEN = math.pi * (3 - math.sqrt(5))

STAGES = {
    # name: (height m, branch density, leaf density, trunk sides)
    'seedling': dict(height=0.7, branches=3, leaves=1.0, sides=6),
    'young': dict(height=2.2, branches=12, leaves=1.0, sides=7),
    'growing': dict(height=4.6, branches=24, leaves=0.85, sides=8),
    'mature': dict(height=7.6, branches=40, leaves=0.75, sides=9),
}


def poplar_materials(seed=11):
    b, bn, br = T.bark('poplar', 512, seed)
    l, ln = T.leaf_atlas(1024, seed + 1, 'poplar', grid=2)
    bark = core.pbr('bark_poplar', base_tex=core.image('bark_poplar', T.to_blender(b), (512, 512)),
                    normal_tex=core.image('bark_poplar_n', T.to_blender(bn), (512, 512), 'Non-Color'),
                    rough_tex=core.image('bark_poplar_r', T.to_blender(br), (512, 512), 'Non-Color'), rough=0.8)
    leaves = core.pbr('leaves_poplar', base_tex=core.image('leaves_poplar', T.to_blender(l), (1024, 1024)),
                      normal_tex=core.image('leaves_poplar_n', T.to_blender(ln), (1024, 1024), 'Non-Color'),
                      rough=0.6, alpha_clip=True, double=True, normal_strength=0.6)
    return bark, leaves


def _curve(start, direction, length, segments, rng, up_pull=0.35, wobble=0.06):
    pts = [start.copy()]
    d = direction.normalized()
    seg = length / segments
    for i in range(segments):
        d = (d + Vector((0, 0, up_pull / segments)) + Vector((rng.uniform(-wobble, wobble), rng.uniform(-wobble, wobble), 0))).normalized()
        pts.append(pts[-1] + d * seg)
    return pts


def poplar(name, stage='mature', seed=1, lod=0, height=None, bark=None, leaves=None, old=False):
    """Build one poplar as a single mesh object with two material slots (bark, leaves)."""
    cfg = dict(STAGES[stage])
    H = height or cfg['height']
    rng = core.rng(seed)
    bm = bmesh.new()
    wood_faces, leaf_faces = [], []
    sides = cfg['sides'] if lod == 0 else max(5, cfg['sides'] - 4)
    nbranch = cfg['branches'] if lod == 0 else max(2, cfg['branches'] // 2)
    if old:
        nbranch = int(nbranch * 1.25)
    # --- trunk
    r0 = 0.03 + 0.022 * H * (1.25 if old else 1.0)
    trunk_len = H * 0.93
    segs = 6 if stage == 'seedling' else 14 if lod == 0 else 7
    trunk = [Vector((0, 0, 0))]
    lean = Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 1)).normalized()
    for i in range(1, segs + 1):
        t = i / segs
        p = lean * trunk_len * t + Vector((math.sin(t * 5 + seed) * 0.03 * H * t, math.cos(t * 4 + seed) * 0.03 * H * t, 0))
        trunk.append(p)
    radii = [r0 * (1.0 - 0.82 * (i / segs)) ** 1.1 * (1.35 if i == 0 else 1.0) for i in range(segs + 1)]
    radii[-1] = max(radii[-1], 0.004)
    f, caps = core.tube(bm, trunk, radii, sides, cap_start=False, cap_end=True, uv_v_scale=1.0 / (2 * math.pi * r0) * 0.5, uv_u_repeat=1)
    wood_faces += f + caps
    # root flare: a few short buttresses on mature trees
    if stage in ('growing', 'mature') and lod == 0:
        for k in range(5):
            a = k / 5 * 2 * math.pi + rng.uniform(-0.3, 0.3)
            d = Vector((math.cos(a), math.sin(a), -0.15)).normalized()
            pts = [Vector((0, 0, 0.35 * r0 * 4)), Vector((math.cos(a) * r0 * 1.2, math.sin(a) * r0 * 1.2, 0.05)), Vector((math.cos(a) * r0 * 2.2, math.sin(a) * r0 * 2.2, -0.05))]
            fr, cr = core.tube(bm, pts, [r0 * 0.5, r0 * 0.35, r0 * 0.12], 5, cap_end=True, uv_v_scale=2)
            wood_faces += fr + cr

    def trunk_at(t):
        x = t * segs
        i = min(segs - 1, int(x))
        return trunk[i].lerp(trunk[i + 1], x - i), radii[i] * (1 - (x - i)) + radii[i + 1] * (x - i)

    crown_axis = lambda z: Vector((0, 0, z))
    leaf_cards = []  # (center, normal, up, size, cell)
    # --- branches (columnar: steep, length peaks low-middle and tapers to the top)
    for b in range(nbranch):
        t = 0.16 + 0.8 * (b + rng.uniform(0, 0.6)) / nbranch
        base, rb = trunk_at(t)
        az = b * GOLDEN * (1 + rng.uniform(-0.05, 0.05))
        elev = math.radians(rng.uniform(18, 34) + (10 if stage == 'seedling' else 0))
        dirv = Vector((math.cos(az) * math.sin(elev), math.sin(az) * math.sin(elev), math.cos(elev)))
        shape = math.sin(math.pi * min(1.0, (1 - t) * 1.25 + 0.05)) ** 0.7
        length = H * (0.17 + 0.14 * shape) * rng.uniform(0.8, 1.15) * (1.15 if old else 1)
        bsegs = 4 if lod == 0 else 3
        pts = _curve(base, dirv, length, bsegs, rng, up_pull=0.3)
        brad = max(0.006, rb * 0.42)
        if stage != 'seedling':
            fb, cb = core.tube(bm, pts, [brad * (1 - 0.8 * i / bsegs) for i in range(bsegs + 1)], 5 if lod == 0 else 4, cap_end=True, uv_v_scale=3)
            wood_faces += fb + cb
        # leaf clusters fill a volume around the outer two thirds of the branch
        nleaf = max(2, int((5 + length * 3.2) * cfg['leaves'] * (1.0 if lod == 0 else 0.55)))
        scale = min(0.75, 0.22 + H * 0.06)
        for k in range(nleaf):
            u = 0.25 + 0.8 * (k + rng.uniform(0, 1)) / nleaf
            u = min(u, 1.0)
            seg = min(bsegs - 1, int(u * bsegs))
            p = pts[seg].lerp(pts[seg + 1], min(1.0, u * bsegs - seg))
            radial = Vector((p.x, p.y, 0))
            radial = radial.normalized() if radial.length > 1e-4 else Vector((dirv.x, dirv.y, 0)).normalized()
            jitter = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.7)))
            size = scale * rng.uniform(0.7, 1.15)
            c = p + radial * size * rng.uniform(0.1, 0.45) + jitter * size * 0.28
            n = (radial + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(-0.1, 0.6)))).normalized()
            up0 = Vector((0, 0, 1)) - n * n.z
            up = (Quaternion(n, rng.uniform(-1.1, 1.1)) @ (up0.normalized() if up0.length > 1e-4 else Vector((1, 0, 0))))
            leaf_cards.append((c, n, up, size, rng.randrange(4)))
    # leader leaves at the top of the trunk
    for k in range(6 if lod == 0 else 3):
        p, _ = trunk_at(0.78 + 0.22 * k / 6)
        a = k * 2.1
        out = Vector((math.cos(a), math.sin(a), 0.3)).normalized()
        size = min(1.1, 0.3 + H * 0.08)
        leaf_cards.append((p + out * size * 0.2, out, Vector((0, 0, 1)), size, rng.randrange(4)))
    if stage == 'seedling':
        for k in range(4):
            p, _ = trunk_at(0.45 + 0.15 * k)
            a = k * 2.4
            leaf_cards.append((p, Vector((math.cos(a), math.sin(a), 0.2)).normalized(), Vector((0, 0, 1)), 0.32, rng.randrange(4)))
    # --- leaf cards: two crossed quads each
    cells = [(0.0, 0.5, 0.5, 1.0), (0.5, 0.5, 1.0, 1.0), (0.0, 0.0, 0.5, 0.5), (0.5, 0.0, 1.0, 0.5)]
    for c, n, up, size, cell in leaf_cards:
        q = Quaternion(up.normalized(), math.pi / 2)
        n2 = q @ n
        for nn in (n, n2) if lod == 0 else (n,):
            leaf_faces.append(core.card(bm, c, nn, up, size * 0.85, size, cells[cell]))
    # materials
    bm.faces.ensure_lookup_table()
    for fc in leaf_faces:
        fc.material_index = 1
    obj = core.mesh_object(name, bm, [bark, leaves], smooth=True)
    # Foliage normals: blend face normal with direction from the crown axis (soft volumetric shading).
    me = obj.data
    loop_normals = [None] * len(me.loops)
    for poly in me.polygons:
        for li in poly.loop_indices:
            if poly.material_index == 1:
                v = me.vertices[me.loops[li].vertex_index].co
                radial = Vector((v.x, v.y, (v.z - H * 0.55) * 0.6))
                nrm = (radial.normalized() * 0.8 + poly.normal * 0.2).normalized()
            else:
                nrm = None
            loop_normals[li] = nrm
    # wood keeps smooth vertex normals
    smooth = {}
    for poly in me.polygons:
        if poly.material_index == 0:
            for vi in poly.vertices:
                smooth.setdefault(vi, Vector()).__iadd__(poly.normal)
    final = []
    for li, loop in enumerate(me.loops):
        n = loop_normals[li]
        if n is None:
            n = smooth.get(loop.vertex_index, Vector((0, 0, 1))).normalized()
        final.append(n)
    me.normals_split_custom_set(final)
    obj['stage'] = stage
    obj['height_m'] = round(H, 2)
    return obj


def stump(name, radius=0.22, bark=None, end=None, seed=3):
    """Stump with root flare and an end-grain cap."""
    rng = core.rng(seed)
    bm = bmesh.new()
    pts = [Vector((0, 0, -0.05)), Vector((0, 0, 0.12)), Vector((0, 0, 0.3))]
    side, caps = core.tube(bm, pts, [radius * 1.35, radius * 1.05, radius], 12, cap_end=True, uv_v_scale=2)
    for f in caps:
        f.material_index = 1
    for k in range(6):
        a = k / 6 * 2 * math.pi + rng.uniform(-0.2, 0.2)
        r_pts = [Vector((math.cos(a) * radius * 0.6, math.sin(a) * radius * 0.6, 0.12)), Vector((math.cos(a) * radius * 1.4, math.sin(a) * radius * 1.4, 0.0)), Vector((math.cos(a) * radius * 2.0, math.sin(a) * radius * 2.0, -0.06))]
        core.tube(bm, r_pts, [radius * 0.32, radius * 0.2, radius * 0.06], 5, uv_v_scale=2)
    return core.mesh_object(name, bm, [bark, end], smooth=True)
