"""Scene, material, mesh and export helpers shared by every asset generator.

Everything here is deterministic: the same seed gives the same model, byte for byte where
Blender allows, so assets can be rebuilt at any time from code (bible Ch. 23).
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

BUILD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build')


def reset():
    """Empty scene with metric units, Y-up export handled by the glTF exporter."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _images.clear()
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.render.fps = 30
    return s


def rng(seed):
    return random.Random(seed)


# ----------------------------------------------------------------------------- materials
_images = {}


def image(name, pixels_rgba, size, colorspace='sRGB'):
    """Create (or reuse) a packed Blender image from a flat float RGBA list/array (bottom row first)."""
    existing = bpy.data.images.get(name)
    if existing is not None:
        return existing
    w, h = size
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = colorspace
    img.pixels.foreach_set(pixels_rgba)
    img.pack()
    _images[name] = img
    return img


def pbr(name, color=(0.8, 0.8, 0.8, 1), rough=0.8, metal=0.0, base_tex=None, normal_tex=None, rough_tex=None,
        alpha_clip=False, double=False, normal_strength=1.0, emission=None):
    """Principled BSDF material; textures are connected so the glTF exporter writes them."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if base_tex is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = base_tex
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
        if alpha_clip:
            nt.links.new(t.outputs['Alpha'], bsdf.inputs['Alpha'])
    if rough_tex is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = rough_tex
        t.image.colorspace_settings.name = 'Non-Color'
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t.outputs['Color'], sep.inputs['Color'])
        # glTF packs roughness in G (metal in B)
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    if normal_tex is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = normal_tex
        t.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = normal_strength
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = emission
        bsdf.inputs['Emission Strength'].default_value = 1.0
    if alpha_clip:
        # The game sets alphaTest on these materials (extras.alpha_clip); Blender only needs dithered alpha for previews.
        for attr, val in (('surface_render_method', 'DITHERED'), ('blend_method', 'CLIP')):
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
        m['alpha_clip'] = 1
    m.use_backface_culling = not double
    return m


# ----------------------------------------------------------------------------- objects
def link(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_object(name, bm, material=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges[:])
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    link(obj)
    if material is not None:
        if isinstance(material, (list, tuple)):
            for mm in material:
                me.materials.append(mm)
        else:
            me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return obj


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    link(e)
    if parent is not None:
        e.parent = parent
    return e


def parent(child, par, keep=True):
    child.parent = par
    if keep:
        child.matrix_parent_inverse = par.matrix_world.inverted()
    return child


def apply_transform(obj):
    bpy.context.view_layer.update()
    me = obj.data
    me.transform(obj.matrix_basis)
    obj.matrix_basis = Matrix.Identity(4)


def join(objs, name):
    """Join mesh objects into one (materials kept as slots)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def tri_count(obj):
    if obj.type != 'MESH':
        return 0
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ----------------------------------------------------------------------------- geometry builders
def box(bm, center, size, rot_z=0.0, uv_scale=1.0):
    """Axis box into an existing bmesh, with box-projected UVs (metres * uv_scale)."""
    m = Matrix.Translation(Vector(center)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    uv = bm.loops.layers.uv.verify()
    for v in res['verts']:
        pass
    faces = {f for v in res['verts'] for f in v.link_faces}
    box_uv(bm, faces, uv_scale)
    return faces


def box_uv(bm, faces, scale=1.0):
    uv = bm.loops.layers.uv.verify()
    for f in faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            if ax == 0:
                l[uv].uv = (c.y * scale, c.z * scale)
            elif ax == 1:
                l[uv].uv = (c.x * scale, c.z * scale)
            else:
                l[uv].uv = (c.x * scale, c.y * scale)


def tube(bm, points, radii, sides=8, cap_start=False, cap_end=True, uv_v_scale=1.0, uv_u_repeat=1.0, twist=0.0):
    """A tapered tube along a polyline (list of Vector) with UVs: u around, v along length."""
    uv = bm.loops.layers.uv.verify()
    rings = []
    n = len(points)
    up = Vector((0, 0, 1))
    prev_normal = None
    length_acc = [0.0]
    for i in range(1, n):
        length_acc.append(length_acc[-1] + (points[i] - points[i - 1]).length)
    for i, p in enumerate(points):
        if i == 0:
            t = (points[1] - points[0]).normalized()
        elif i == n - 1:
            t = (points[-1] - points[-2]).normalized()
        else:
            t = ((points[i + 1] - points[i]).normalized() + (points[i] - points[i - 1]).normalized()).normalized()
        if prev_normal is None:
            ref = up if abs(t.dot(up)) < 0.95 else Vector((1, 0, 0))
            nrm = t.cross(ref).normalized()
        else:
            nrm = (prev_normal - t * prev_normal.dot(t)).normalized()
        prev_normal = nrm
        bin_ = t.cross(nrm).normalized()
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides + twist * i
            d = nrm * math.cos(a) + bin_ * math.sin(a)
            ring.append(bm.verts.new(p + d * radii[i]))
        rings.append(ring)
    faces = []
    for i in range(n - 1):
        for k in range(sides):
            a, b = rings[i][k], rings[i][(k + 1) % sides]
            c, d = rings[i + 1][(k + 1) % sides], rings[i + 1][k]
            f = bm.faces.new((a, b, c, d))
            faces.append(f)
            v0, v1 = length_acc[i] * uv_v_scale, length_acc[i + 1] * uv_v_scale
            u0, u1 = k / sides * uv_u_repeat, (k + 1) / sides * uv_u_repeat
            for loop, (u, v) in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                loop[uv].uv = (u, v)
    caps = []
    if cap_end:
        caps.append(bm.faces.new(rings[-1]))
    if cap_start:
        caps.append(bm.faces.new(list(reversed(rings[0]))))
    for f in caps:
        c = sum((v.co for v in f.verts), Vector()) / len(f.verts)
        rad = max((v.co - c).length for v in f.verts) or 1
        for l in f.loops:
            dvec = l.vert.co - c
            l[uv].uv = (0.5 + dvec.x / rad * 0.5, 0.5 + dvec.y / rad * 0.5)
    return faces, caps


def card(bm, center, normal, up, w, h, uv_rect=(0, 0, 1, 1)):
    """A single quad (leaf card) facing `normal`, uv_rect = (u0, v0, u1, v1) in an atlas."""
    uv = bm.loops.layers.uv.verify()
    right = up.cross(normal).normalized() * (w / 2)
    upv = up.normalized() * (h / 2)
    c = Vector(center)
    vs = [bm.verts.new(c - right - upv), bm.verts.new(c + right - upv), bm.verts.new(c + right + upv), bm.verts.new(c - right + upv)]
    f = bm.faces.new(vs)
    u0, v0, u1, v1 = uv_rect
    for l, (u, v) in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        l[uv].uv = (u, v)
    return f


# ----------------------------------------------------------------------------- export
def export_glb(path, objects=None, animations=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    if objects:
        for o in objects:
            o.select_set(True)
            for c in o.children_recursive:
                c.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=bool(objects), export_apply=True,
              export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
              export_image_format='WEBP', export_image_quality=85, export_extras=True)
    kw['export_animations'] = animations
    kw['export_vertex_color'] = 'ACTIVE'  # baked AO travels as COLOR_0; three.js multiplies it in
    if animations:
        kw['export_animation_mode'] = 'ACTIONS'
        kw['export_force_sampling'] = True
    bpy.ops.export_scene.gltf(**kw)
    return os.path.getsize(path)


def loft(bm, points, ellipses, sides=16, side_hint=(1, 0, 0), cap_start=False, cap_end=False, uv_v_scale=1.0, offsets=None, close_u=True):
    """Elliptical loft along a polyline. ellipses[i] = (a, b): a along the side axis (from side_hint),
    b along the front axis (tangent x side). offsets[i] = optional Vector added to each ring.
    UV: u around (0..1), v = arc length * uv_v_scale. Returns (side faces, cap faces, rings)."""
    uv = bm.loops.layers.uv.verify()
    n = len(points)
    hint = Vector(side_hint)
    rings, acc = [], [0.0]
    for i in range(1, n):
        acc.append(acc[-1] + (points[i] - points[i - 1]).length)
    for i, p in enumerate(points):
        if i == 0:
            t = (points[1] - points[0]).normalized()
        elif i == n - 1:
            t = (points[-1] - points[-2]).normalized()
        else:
            t = ((points[i + 1] - points[i]).normalized() + (points[i] - points[i - 1]).normalized()).normalized()
        side = (hint - t * hint.dot(t))
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        front = t.cross(side).normalized()
        a, b = ellipses[i]
        off = offsets[i] if offsets else Vector()
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            ring.append(bm.verts.new(p + off + side * math.cos(ang) * a + front * math.sin(ang) * b))
        rings.append(ring)
    faces = []
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            if not close_u and k2 == 0:
                continue
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            faces.append(f)
            u0, u1 = k / sides, (k + 1) / sides
            v0, v1 = acc[i] * uv_v_scale, acc[i + 1] * uv_v_scale
            for loop, (u, v) in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                loop[uv].uv = (u, v)
    caps = []
    if cap_start:
        caps.append(bm.faces.new(list(reversed(rings[0]))))
    if cap_end:
        caps.append(bm.faces.new(rings[-1]))
    return faces, caps, rings


def smooth_mesh(obj, levels=1, solid=False):
    """Catmull-Clark subdivision applied (for organic parts)."""
    m = obj.modifiers.new('sub', 'SUBSURF')
    m.levels = levels
    m.render_levels = levels
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier='sub')
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def bevel_mesh(obj, width=0.01, segments=2, limit_angle=0.6):
    """Rounded hard edges (catches highlights like real timber and metal), then weighted normals."""
    m = obj.modifiers.new('bevel', 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = limit_angle
    m.harden_normals = False
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier='bevel')
    wn = obj.modifiers.new('wn', 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier='wn')
    return clean(obj)


def bake_ao(objs, samples=24, distance=0.6, strength=1.0, floor=0.35):
    """Bake ambient occlusion into a vertex colour layer (exported as glTF COLOR_0). The game
    multiplies it into the base colour, so creases, inner leaves and contact points darken."""
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.world = s.world or bpy.data.worlds.new('ao_world')
    s.world.light_settings.distance = distance
    meshes = [o for o in objs if o.type == 'MESH']
    for o in meshes:
        ca = o.data.color_attributes.get('AO') or o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER')  # linear values; byte colours are sRGB and would darken twice
        o.data.color_attributes.active_color = ca
        o.data.color_attributes.render_color_index = o.data.color_attributes.active_color_index
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    if not meshes:
        return
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    # remap: never fully black, optional strength
    for o in meshes:
        ca = o.data.color_attributes['AO']
        vals = [0.0] * (len(ca.data) * 4)
        ca.data.foreach_get('color', vals)
        for i in range(0, len(vals), 4):
            a = vals[i]
            a = floor + (1 - floor) * (1 - strength * (1 - a))
            vals[i] = vals[i + 1] = vals[i + 2] = a
            vals[i + 3] = 1.0
        ca.data.foreach_set('color', vals)


def clean(obj, dist=1e-6):
    """Remove zero-area faces and zero-length edges left by modifiers or text conversion."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges[:])
    bad = [f for f in bm.faces if f.calc_area() < 1e-9]
    if bad:
        bmesh.ops.delete(bm, geom=bad, context='FACES')
    bm.to_mesh(me)
    bm.free()
    return obj
