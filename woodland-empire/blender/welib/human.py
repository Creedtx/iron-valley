"""Rigged, animated people built from a skeleton graph.

Body: a Skin-modifier mesh grown from a joint graph, subdivided once, then skinned to an
armature with weights computed from distance to each bone (deterministic, no heat solver).
Clothes are assigned per face by body region (kurta to the knee, shalwar, sandals), plus a
flared kurta hem, a modelled head (nose, ears, eyes, brows, optional beard) and a cap.
Animations are keyframed on the bones: idle, walk, chop, plant, water, carry, wave, cheer.
The character faces -Y in Blender, which is +Z in glTF / three.js.
"""
import math

import bmesh
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion

from . import core
from . import textures as T

# Joint positions (metres) for a 1.72 m adult, arms in a relaxed A-pose. x = right of the character.
JOINTS = {
    'pelvis': (0, 0, 0.96), 'waist': (0, 0.005, 1.10), 'chest': (0, 0.0, 1.30), 'neck': (0, 0.01, 1.50), 'head': (0, 0.0, 1.60),
    'shoulder.L': (0.19, 0.01, 1.44), 'elbow.L': (0.25, 0.03, 1.17), 'wrist.L': (0.28, 0.0, 0.93), 'hand.L': (0.29, -0.01, 0.84),
    'shoulder.R': (-0.19, 0.01, 1.44), 'elbow.R': (-0.25, 0.03, 1.17), 'wrist.R': (-0.28, 0.0, 0.93), 'hand.R': (-0.29, -0.01, 0.84),
    'hip.L': (0.095, 0, 0.92), 'knee.L': (0.105, -0.01, 0.50), 'ankle.L': (0.11, 0.02, 0.09), 'toe.L': (0.115, -0.13, 0.03),
    'hip.R': (-0.095, 0, 0.92), 'knee.R': (-0.105, -0.01, 0.50), 'ankle.R': (-0.11, 0.02, 0.09), 'toe.R': (-0.115, -0.13, 0.03),
}
EDGES = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neck'),
         ('chest', 'shoulder.L'), ('shoulder.L', 'elbow.L'), ('elbow.L', 'wrist.L'), ('wrist.L', 'hand.L'),
         ('chest', 'shoulder.R'), ('shoulder.R', 'elbow.R'), ('elbow.R', 'wrist.R'), ('wrist.R', 'hand.R'),
         ('pelvis', 'hip.L'), ('hip.L', 'knee.L'), ('knee.L', 'ankle.L'), ('ankle.L', 'toe.L'),
         ('pelvis', 'hip.R'), ('hip.R', 'knee.R'), ('knee.R', 'ankle.R'), ('ankle.R', 'toe.R')]
RADII = {
    'pelvis': (0.15, 0.11), 'waist': (0.135, 0.095), 'chest': (0.165, 0.105), 'neck': (0.05, 0.05),
    'shoulder.L': (0.066, 0.066), 'elbow.L': (0.048, 0.048), 'wrist.L': (0.033, 0.028), 'hand.L': (0.044, 0.02),
    'shoulder.R': (0.066, 0.066), 'elbow.R': (0.048, 0.048), 'wrist.R': (0.033, 0.028), 'hand.R': (0.044, 0.02),
    'hip.L': (0.092, 0.092), 'knee.L': (0.078, 0.078), 'ankle.L': (0.048, 0.05), 'toe.L': (0.042, 0.03),
    'hip.R': (0.092, 0.092), 'knee.R': (0.078, 0.078), 'ankle.R': (0.048, 0.05), 'toe.R': (0.042, 0.03),
}
# Bones: name -> (head joint, tail joint, parent)
BONES = {
    'root': ('pelvis', None, None), 'spine': ('pelvis', 'waist', 'root'), 'chest': ('waist', 'chest', 'spine'),
    'neck': ('chest', 'neck', 'chest'), 'head': ('neck', 'head', 'neck'),
    'upper_arm.L': ('shoulder.L', 'elbow.L', 'chest'), 'forearm.L': ('elbow.L', 'wrist.L', 'upper_arm.L'), 'hand.L': ('wrist.L', 'hand.L', 'forearm.L'),
    'upper_arm.R': ('shoulder.R', 'elbow.R', 'chest'), 'forearm.R': ('elbow.R', 'wrist.R', 'upper_arm.R'), 'hand.R': ('wrist.R', 'hand.R', 'forearm.R'),
    'thigh.L': ('hip.L', 'knee.L', 'root'), 'shin.L': ('knee.L', 'ankle.L', 'thigh.L'), 'foot.L': ('ankle.L', 'toe.L', 'shin.L'),
    'thigh.R': ('hip.R', 'knee.R', 'root'), 'shin.R': ('knee.R', 'ankle.R', 'thigh.R'), 'foot.R': ('ankle.R', 'toe.R', 'shin.R'),
}
SKIN_TONES = {'light': (0.78, 0.58, 0.45, 1), 'medium': (0.62, 0.42, 0.29, 1), 'deep': (0.42, 0.27, 0.18, 1)}


def J(name):
    return Vector(JOINTS[name])


def _materials(look):
    f, fn = T.fabric(256, look.get('seed', 1), look['kurta'])
    t, tn = T.fabric(256, look.get('seed', 1) + 1, look['shalwar'])
    mats = {
        'skin': core.pbr(f"skin_{look['skin']}", SKIN_TONES[look['skin']], rough=0.55),
        'kurta': core.pbr(f"kurta_{look['name']}", base_tex=core.image(f"kurta_{look['name']}", T.to_blender(f), (256, 256)),
                          normal_tex=core.image(f"kurta_{look['name']}_n", T.to_blender(fn), (256, 256), 'Non-Color'), rough=0.9, normal_strength=0.5),
        'shalwar': core.pbr(f"shalwar_{look['name']}", base_tex=core.image(f"shalwar_{look['name']}", T.to_blender(t), (256, 256)),
                            normal_tex=core.image(f"shalwar_{look['name']}_n", T.to_blender(tn), (256, 256), 'Non-Color'), rough=0.9, normal_strength=0.5),
        'sandal': core.pbr('leather_sandal', (0.24, 0.14, 0.08, 1), rough=0.6),
        'hair': core.pbr('hair_black', (0.03, 0.025, 0.02, 1), rough=0.5),
        'eye': core.pbr('eye_dark', (0.02, 0.015, 0.01, 1), rough=0.15),
        'cap': core.pbr(f"cap_{look['name']}", (*[c / 255 for c in look['cap_color']], 1), rough=0.85),
    }
    if 'vest' in look:
        mats['vest'] = core.pbr(f"vest_{look['name']}", (*[c / 255 for c in look['vest']], 1), rough=0.8)
    return mats


def _segment_distance(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
    return (p - (a + ab * t)).length, t


def _bone_segments():
    segs = {}
    for name, (h, tl, _) in BONES.items():
        if tl is None:
            continue
        segs[name] = (J(h), J(tl))
    segs['head'] = (J('neck'), J('head') + Vector((0, 0, 0.12)))
    return segs


def _body(mats):
    """Skin-modifier body, applied and subdivided, with clothing materials per region."""
    me = bpy.data.meshes.new('body')
    names = [n for n in JOINTS if n in RADII]  # the head is modelled separately
    me.from_pydata([JOINTS[n] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    obj = bpy.data.objects.new('body', me)
    core.link(obj)
    sk = obj.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        me.skin_vertices[0].data[i].radius = RADII[n]
    me.skin_vertices[0].data[names.index('pelvis')].use_root = True
    sub = obj.modifiers.new('sub', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier='skin')
    bpy.ops.object.modifier_apply(modifier='sub')
    order = ['skin', 'kurta', 'shalwar', 'sandal']
    for k in order:
        me.materials.append(mats[k])
    segs = _bone_segments()
    hem = 0.58  # kurta hem height (just above the knee)
    for poly in me.polygons:
        c = poly.center
        best, bname = 9, None
        for name, (a, b) in segs.items():
            dd, _ = _segment_distance(c, a, b)
            if dd < best:
                best, bname = dd, name
        if bname in ('hand.L', 'hand.R') or (bname == 'neck' and c.z > 1.455):
            region = 'skin'
        elif bname in ('foot.L', 'foot.R') or c.z < 0.13:
            region = 'sandal' if c.z < 0.06 or bname.startswith('foot') else 'skin'
        elif bname.startswith(('thigh', 'shin')):
            region = 'kurta' if c.z > hem else 'shalwar'
        elif bname.startswith('forearm') and c.z < 0.97:
            region = 'skin'
        else:
            region = 'kurta'
        poly.material_index = order.index(region)
        poly.use_smooth = True
    return obj


def _kurta_hem(mats):
    """A flared panel from waist to just above the knee, so the long shirt reads as cloth."""
    bm = bmesh.new()
    pts = [Vector((0, 0, 1.0)), Vector((0, 0, 0.8)), Vector((0, 0, 0.6))]
    core.tube(bm, pts, [0.165, 0.19, 0.215], 20, cap_end=False, uv_v_scale=3, uv_u_repeat=4)
    o = core.mesh_object('kurta_hem', bm, mats['kurta'], smooth=True)
    for v in o.data.vertices:
        v.co.y *= 0.78
    mats['kurta'].use_backface_culling = False
    return o


def _head_with_materials(mats, look):
    """Build the head in parts so each part keeps its material."""
    parts = []
    hc = J('head') + Vector((0, -0.005, 0.03))

    def sphere(name, mat, m, u=16, v=10, keep=None):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=m)
        if keep:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES')
        parts.append(core.mesh_object(name, bm, mat, smooth=True))

    def skull_keep(c):
        return True
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=16, radius=1.0, matrix=Matrix.Translation(hc) @ Matrix.Diagonal((0.09, 0.103, 0.118, 1)))
    for v in bm.verts:
        d = v.co - hc
        if d.z < -0.03:  # narrower jaw and chin
            v.co.x = hc.x + d.x * (0.82 + 0.18 * max(0, 1 + d.z / 0.118))
        if d.y < -0.07 and -0.075 < d.z < 0.0:
            v.co.y -= 0.006
        if d.y < -0.06 and 0.0 < d.z < 0.05 and abs(d.x) > 0.02:  # eye sockets
            v.co.y += 0.006
    nm = Matrix.Translation(hc + Vector((0, -0.1, -0.012))) @ Matrix.Rotation(math.radians(-80), 4, 'X') @ Matrix.Diagonal((0.016, 0.022, 0.04, 1))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=1.0, radius2=0.45, depth=1.0, matrix=nm)
    for sx in (1, -1):
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0, matrix=Matrix.Translation(hc + Vector((sx * 0.09, 0.008, -0.002))) @ Matrix.Diagonal((0.012, 0.024, 0.034, 1)))
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0, matrix=Matrix.Translation(hc + Vector((0, -0.088, -0.058))) @ Matrix.Diagonal((0.026, 0.012, 0.008, 1)))  # lips
    parts.append(core.mesh_object('face', bm, mats['skin'], smooth=True))
    for sx in (1, -1):
        sphere(f'eye{sx}', mats['eye'], Matrix.Translation(hc + Vector((sx * 0.033, -0.088, 0.016))) @ Matrix.Diagonal((0.012, 0.009, 0.01, 1)), 8, 6)
        bmb = bmesh.new()
        bmesh.ops.create_cube(bmb, size=1.0, matrix=Matrix.Translation(hc + Vector((sx * 0.035, -0.097, 0.04))) @ Matrix.Rotation(sx * 0.18, 4, 'Y') @ Matrix.Diagonal((0.034, 0.008, 0.009, 1)))
        parts.append(core.mesh_object(f'brow{sx}', bmb, mats['hair'], smooth=False))
    # hair: back and sides only
    sphere('hair', mats['hair'], Matrix.Translation(hc + Vector((0, 0.008, 0.012))) @ Matrix.Diagonal((0.095, 0.108, 0.113, 1)), 18, 12,
           keep=lambda c: (c - hc).y > -0.035 and c.z > hc.z - 0.06)
    if look.get('beard'):
        sphere('beard', mats['hair'], Matrix.Translation(hc + Vector((0, -0.035, -0.06))) @ Matrix.Diagonal((0.086, 0.074, 0.072, 1)), 16, 10,
               keep=lambda c: c.z < hc.z - 0.07 and (c - hc).y < 0.02)
        sphere('moustache', mats['hair'], Matrix.Translation(hc + Vector((0, -0.094, -0.042))) @ Matrix.Diagonal((0.03, 0.01, 0.008, 1)), 8, 6)
    bmc = bmesh.new()
    if look.get('cap', 'topi') == 'topi':
        bmesh.ops.create_cone(bmc, cap_ends=True, segments=24, radius1=1.0, radius2=0.96, depth=1.0, matrix=Matrix.Translation(hc + Vector((0, 0.006, 0.082))) @ Matrix.Diagonal((0.1, 0.11, 0.075, 1)))
    else:
        bmesh.ops.create_uvsphere(bmc, u_segments=18, v_segments=8, radius=1.0, matrix=Matrix.Translation(hc + Vector((0, 0.005, 0.088))) @ Matrix.Diagonal((0.105, 0.116, 0.05, 1)))
        bmesh.ops.create_cube(bmc, size=1.0, matrix=Matrix.Translation(hc + Vector((0, -0.108, 0.07))) @ Matrix.Rotation(0.2, 4, 'X') @ Matrix.Diagonal((0.15, 0.07, 0.01, 1)))
    parts.append(core.mesh_object('cap', bmc, mats['cap'], smooth=True))
    return core.join(parts, 'head')


def _vest(mats):
    """Open waistcoat over the kurta (Bilal)."""
    bm = bmesh.new()
    pts = [Vector((0, 0, 1.43)), Vector((0, 0, 1.25)), Vector((0, 0, 1.05)), Vector((0, 0, 0.98))]
    faces, _ = core.tube(bm, pts, [0.13, 0.178, 0.165, 0.17], 22, cap_end=False, uv_v_scale=3)
    for v in bm.verts:
        v.co.y *= 0.72
    # open front
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -0.09 and abs(f.calc_center_median().x) < 0.045], context='FACES')
    o = core.mesh_object('vest', bm, mats['vest'], smooth=True)
    mats['vest'].use_backface_culling = False
    return o


def _armature(name):
    arm = bpy.data.armatures.new(name + '_rig')
    ao = bpy.data.objects.new(name, arm)
    core.link(ao)
    bpy.context.view_layer.objects.active = ao
    ao.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bname, (h, tl, par) in BONES.items():
        b = arm.edit_bones.new(bname)
        b.head = J(h)
        b.tail = J(tl) if tl else J(h) + Vector((0, 0, 0.12))
        if bname == 'head':
            b.tail = J('head') + Vector((0, 0, 0.14))
        if par:
            b.parent = eb[par]
            b.use_connect = False
        b.roll = 0
        eb[bname] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    return ao


def _skin_to(obj, ao, rigid=None):
    """Vertex weights from distance to each bone segment (two nearest, smooth falloff)."""
    segs = _bone_segments()
    groups = {b: obj.vertex_groups.new(name=b) for b in BONES}
    mw = obj.matrix_world
    for v in obj.data.vertices:
        p = mw @ v.co
        if rigid:
            groups[rigid].add([v.index], 1.0, 'REPLACE')
            continue
        # Torso vertices (inside the shoulder line) never follow the arms; this keeps the chest and
        # armpit from tearing when the arms go overhead.
        cand = {n: ab for n, ab in segs.items() if not (n.startswith(('upper_arm', 'forearm', 'hand')) and abs(p.x) < 0.17 and p.z > 1.0)}
        ds = sorted(((_segment_distance(p, a, b)[0], n) for n, (a, b) in cand.items()))
        (d0, n0), (d1, n1) = ds[0], ds[1]
        w0 = 1.0 / max(1e-4, d0) ** 4
        w1 = 1.0 / max(1e-4, d1) ** 4
        # do not blend across the body (arm to torso only near the shoulder, leg to leg never)
        if (n0.endswith('.L') and n1.endswith('.R')) or (n0.endswith('.R') and n1.endswith('.L')):
            w1 = 0
        s = w0 + w1
        groups[n0].add([v.index], w0 / s, 'REPLACE')
        if w1 > 0:
            groups[n1].add([v.index], w1 / s, 'ADD')
    mod = obj.modifiers.new('rig', 'ARMATURE')
    mod.object = ao
    obj.parent = ao


# ----------------------------------------------------------------------------- animation
def _key(ao, frame, poses):
    """poses: {bone: (rx, ry, rz) degrees} plus optional 'root_loc': (x, y, z)."""
    for bname, rot in poses.items():
        if bname == 'root_loc':
            # given in world metres (x right, y forward, z up); the root bone points up, so its
            # local axes are x = X, y = Z (up), z = -Y.
            pb = ao.pose.bones['root']
            pb.location = (rot[0], rot[2], -rot[1])
            pb.keyframe_insert('location', frame=frame)
            continue
        pb = ao.pose.bones[bname]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = Euler([math.radians(a) for a in rot], 'XYZ')
        pb.keyframe_insert('rotation_euler', frame=frame)


REST = {b: (0, 0, 0) for b in BONES if b != 'root'}


def _action(ao, name, frames, keys, cyclic=True):
    """keys: list of (frame, poses) where poses override REST."""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    ao.animation_data_create()
    ao.animation_data.action = act
    for pb in ao.pose.bones:
        pb.rotation_mode = 'XYZ'
    for f, pose in keys:
        full = dict(REST)
        full.update(pose)
        full.setdefault('root_loc', (0, 0, 0))
        _key(ao, f, full)
    for fc in act.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
        if cyclic:
            fc.modifiers.new('CYCLES')
    act.frame_range = (1, frames)
    # push to an NLA track so the exporter keeps it
    tr = ao.animation_data.nla_tracks.new()
    tr.name = name
    tr.strips.new(name, 1, act)
    ao.animation_data.action = None
    return act


def _mirror(pose):
    out = {}
    for k, (x, y, z) in pose.items():
        if k == 'root_loc':
            out[k] = (-x, y, z)
            continue
        if k.endswith('.L'):
            out[k[:-2] + '.R'] = (x, -y, -z)
        elif k.endswith('.R'):
            out[k[:-2] + '.L'] = (x, -y, -z)
        else:
            out[k] = (x, -y, -z)
    return out


def animations(ao):
    # Arm relaxed down: upper arm rotated forward/down slightly is the rest pose already (A-pose).
    walk_a = {'thigh.L': (-28, 0, 0), 'shin.L': (12, 0, 0), 'foot.L': (8, 0, 0), 'thigh.R': (22, 0, 0), 'shin.R': (40, 0, 0), 'foot.R': (-12, 0, 0),
              'upper_arm.L': (20, 0, 0), 'forearm.L': (-15, 0, 0), 'upper_arm.R': (-22, 0, 0), 'forearm.R': (-25, 0, 0),
              'spine': (3, 0, 4), 'chest': (0, 0, -6), 'root_loc': (0, 0, -0.01)}
    walk_mid = {'thigh.L': (0, 0, 0), 'shin.L': (8, 0, 0), 'thigh.R': (-5, 0, 0), 'shin.R': (55, 0, 0), 'foot.R': (-25, 0, 0),
                'spine': (3, 0, 0), 'root_loc': (0, 0, 0.02)}
    walk_b = _mirror(walk_a)
    walk_mid_b = _mirror(walk_mid)
    _action(ao, 'walk', 31, [(1, walk_a), (8, walk_mid), (16, walk_b), (23, walk_mid_b), (31, walk_a)])
    _action(ao, 'idle', 61, [(1, {'chest': (0, 0, 0), 'head': (0, 0, 0)}), (31, {'chest': (-2, 0, 0), 'spine': (-1, 0, 0), 'head': (2, 0, 3), 'upper_arm.L': (2, 0, 0), 'upper_arm.R': (2, 0, 0)}), (61, {'chest': (0, 0, 0), 'head': (0, 0, 0)})])
    # chop: axe in the right hand, two-handed overhead swing into the trunk at waist height
    up = {'upper_arm.R': (-150, 0, 20), 'forearm.R': (-30, 0, 0), 'upper_arm.L': (-140, 0, -30), 'forearm.L': (-35, 0, 0),
          'spine': (-8, 0, 10), 'chest': (-10, 0, 10), 'head': (-10, 0, 0), 'thigh.L': (-10, 0, 0), 'thigh.R': (8, 0, 0)}
    hit = {'upper_arm.R': (-60, 0, 25), 'forearm.R': (-10, 0, 0), 'upper_arm.L': (-55, 0, -35), 'forearm.L': (-15, 0, 0),
           'spine': (18, 0, -12), 'chest': (16, 0, -12), 'head': (12, 0, 0), 'thigh.L': (-14, 0, 0), 'shin.L': (14, 0, 0), 'thigh.R': (10, 0, 0), 'root_loc': (0, 0, -0.04)}
    _action(ao, 'chop', 25, [(1, up), (11, up), (15, hit), (19, hit), (25, up)])
    # plant: kneel on the right knee, dig and press soil
    kneel = {'thigh.L': (-80, 0, 0), 'shin.L': (85, 0, 0), 'foot.L': (-5, 0, 0), 'thigh.R': (-10, 0, 0), 'shin.R': (120, 0, 0), 'foot.R': (40, 0, 0),
             'spine': (35, 0, 0), 'chest': (15, 0, 0), 'head': (-15, 0, 0), 'root_loc': (0, -0.08, -0.38)}
    dig1 = dict(kneel, **{'upper_arm.R': (-70, 0, 10), 'forearm.R': (-40, 0, 0), 'upper_arm.L': (-50, 0, -10), 'forearm.L': (-30, 0, 0)})
    dig2 = dict(kneel, **{'upper_arm.R': (-40, 0, 10), 'forearm.R': (-20, 0, 0), 'upper_arm.L': (-45, 0, -10), 'forearm.L': (-25, 0, 0), 'chest': (22, 0, 0)})
    _action(ao, 'plant', 45, [(1, dig1), (12, dig2), (23, dig1), (34, dig2), (45, dig1)])
    # water: watering can in the right hand, tilt and pour
    pour = {'upper_arm.R': (-55, 0, 15), 'forearm.R': (-20, 0, 0), 'hand.R': (0, 0, 0), 'spine': (12, 0, 0), 'chest': (8, 0, 0), 'head': (8, 0, 0), 'upper_arm.L': (-5, 0, -5)}
    pour2 = dict(pour, **{'hand.R': (35, 0, 0), 'forearm.R': (-10, 0, 0)})
    _action(ao, 'water', 45, [(1, pour), (15, pour2), (30, pour2), (45, pour)])
    # carry: log bundle on the right shoulder, walking
    carry_arms = {'upper_arm.R': (-150, 0, 35), 'forearm.R': (-95, 0, 0), 'upper_arm.L': (-30, 0, -10), 'forearm.L': (-60, 0, 0)}
    ca = dict(walk_a, **carry_arms); cb = dict(walk_b, **carry_arms); cm = dict(walk_mid, **carry_arms); cmb = dict(walk_mid_b, **carry_arms)
    _action(ao, 'carry', 31, [(1, ca), (8, cm), (16, cb), (23, cmb), (31, ca)])
    # push: hands forward low on the trolley handle
    push_arms = {'upper_arm.R': (-45, 0, 10), 'forearm.R': (-30, 0, 0), 'upper_arm.L': (-45, 0, -10), 'forearm.L': (-30, 0, 0), 'spine': (12, 0, 0)}
    _action(ao, 'push', 31, [(1, dict(walk_a, **push_arms)), (8, dict(walk_mid, **push_arms)), (16, dict(walk_b, **push_arms)), (23, dict(walk_mid_b, **push_arms)), (31, dict(walk_a, **push_arms))])
    # wave: right arm raised, hand waving
    w1 = {'upper_arm.R': (-20, 0, 150), 'forearm.R': (0, 0, 20), 'hand.R': (0, 0, 0), 'head': (0, 0, -8)}
    w2 = dict(w1, **{'forearm.R': (0, 0, -25)})
    _action(ao, 'wave', 37, [(1, w1), (10, w2), (19, w1), (28, w2), (37, w1)])
    # cheer: both arms up, small hop
    c1 = {'upper_arm.R': (-10, 0, 160), 'upper_arm.L': (-10, 0, -160), 'forearm.R': (0, 0, 10), 'forearm.L': (0, 0, -10), 'root_loc': (0, 0, 0)}
    c2 = dict(c1, **{'root_loc': (0, 0, 0.12), 'thigh.L': (-15, 0, 0), 'thigh.R': (-15, 0, 0), 'shin.L': (25, 0, 0), 'shin.R': (25, 0, 0)})
    _action(ao, 'cheer', 25, [(1, c1), (8, c2), (14, c1), (25, c1)])


# ----------------------------------------------------------------------------- props held by people
def axe(mats_wood, mats_metal):
    bm = bmesh.new()
    pts = [Vector((0, 0, -0.05)), Vector((0, 0, 0.55))]
    core.tube(bm, pts, [0.016, 0.014], 8, cap_start=True, cap_end=True, uv_v_scale=2)
    o = core.mesh_object('axe_handle', bm, mats_wood, smooth=True)
    bh = bmesh.new()
    bmesh.ops.create_cube(bh, size=1.0, matrix=Matrix.Translation((0.05, 0, 0.5)) @ Matrix.Diagonal((0.12, 0.022, 0.075, 1)))
    for v in bh.verts:
        if v.co.x > 0.08:
            v.co.z = 0.5 + (v.co.z - 0.5) * 1.6
            v.co.y *= 0.25
    h = core.mesh_object('axe_head', bh, mats_metal)
    return core.join([o, h], 'axe')


def watering_can(mat):
    bm = bmesh.new()
    core.tube(bm, [Vector((0, 0, 0)), Vector((0, 0, 0.22))], [0.09, 0.08], 14, cap_start=True, cap_end=True)
    core.tube(bm, [Vector((0, -0.07, 0.05)), Vector((0, -0.2, 0.18)), Vector((0, -0.28, 0.26))], [0.018, 0.014, 0.012], 6, cap_end=True)
    core.tube(bm, [Vector((0, 0.06, 0.2)), Vector((0, 0.0, 0.3)), Vector((0, -0.06, 0.2))], [0.01, 0.01, 0.01], 6, cap_end=True)
    return core.mesh_object('watering_can', bm, mat, smooth=True)


def person(name, look, wood_mat, metal_mat, can_mat):
    """Build one rigged character with props attached to hands; returns the armature object."""
    mats = _materials(look)
    body = _body(mats)
    head = _head_with_materials(mats, look)
    hem = _kurta_hem(mats)
    parts = [body, hem]
    if 'vest' in look:
        parts.append(_vest(mats))
    ao = _armature(name)
    for p in parts:
        _skin_to(p, ao)
    _skin_to(head, ao, rigid='head')
    for p in parts + [head]:
        p.name = f'{name}_{p.name}'
    # Props: child of a bone (glTF writes them as children of the joint node); hidden by the game until used.
    ax = axe(wood_mat, metal_mat)
    ax.name = f'{name}_axe'
    ax.parent = ao; ax.parent_type = 'BONE'; ax.parent_bone = 'hand.R'
    ax.location = (0.0, -0.04, 0.0)
    ax.rotation_euler = (math.radians(90), 0, 0)
    can = watering_can(can_mat)
    can.name = f'{name}_can'
    can.parent = ao; can.parent_type = 'BONE'; can.parent_bone = 'hand.R'
    can.location = (0.0, -0.05, 0.0)
    can.rotation_euler = (math.radians(180), 0, 0)
    animations(ao)
    for pb in ao.pose.bones:  # leave the rig in its rest pose
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    ao['character'] = name
    return ao, [body, head, hem] + parts[2:] + [ax, can]
