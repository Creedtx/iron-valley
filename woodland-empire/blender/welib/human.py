"""Rigged, animated people - v2 (realistic pass).

Visible anatomy is modelled; hidden anatomy is not (no body under the clothes, so nothing can
poke through when the rig bends):
  * head: sculpted from a sphere (cranium, brow ridge, eye sockets, cheekbones, jaw, chin),
    modelled nose with nostril wings, upper and lower lips, ears, eyeballs with an iris texture,
    upper eyelids, eyebrows, short hair cap, optional beard and moustache;
  * neck, hands with a palm and five three-segment fingers, feet in leather sandals;
  * garments as their own shells: kurta (torso, side-slit skirt, sleeves with cuffs, band collar,
    button placket), baggy shalwar gathered at the ankle, optional waistcoat, embroidered topi or
    cloth cap.
Everything is skinned to the same 17-bone rig as v1 with distance-based weights restricted per
garment, so the v1 animations (idle, walk, chop, plant, water, carry, push, wave, cheer) still
apply. The character faces -Y in Blender (+Z in glTF / three.js). Height 1.72 m.
"""
import math

import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

from . import core
from . import textures as T

JOINTS = {
    'pelvis': (0, 0, 0.96), 'waist': (0, 0.005, 1.10), 'chest': (0, 0.0, 1.30), 'neck': (0, 0.01, 1.50), 'head': (0, 0.0, 1.60),
    'shoulder.L': (0.19, 0.01, 1.44), 'elbow.L': (0.25, 0.03, 1.17), 'wrist.L': (0.28, 0.0, 0.93), 'hand.L': (0.29, -0.01, 0.84),
    'shoulder.R': (-0.19, 0.01, 1.44), 'elbow.R': (-0.25, 0.03, 1.17), 'wrist.R': (-0.28, 0.0, 0.93), 'hand.R': (-0.29, -0.01, 0.84),
    'hip.L': (0.095, 0, 0.92), 'knee.L': (0.105, -0.01, 0.50), 'ankle.L': (0.11, 0.02, 0.09), 'toe.L': (0.115, -0.13, 0.03),
    'hip.R': (-0.095, 0, 0.92), 'knee.R': (-0.105, -0.01, 0.50), 'ankle.R': (-0.11, 0.02, 0.09), 'toe.R': (-0.115, -0.13, 0.03),
}
BONES = {
    'root': ('pelvis', None, None), 'spine': ('pelvis', 'waist', 'root'), 'chest': ('waist', 'chest', 'spine'),
    'neck': ('chest', 'neck', 'chest'), 'head': ('neck', 'head', 'neck'),
    'upper_arm.L': ('shoulder.L', 'elbow.L', 'chest'), 'forearm.L': ('elbow.L', 'wrist.L', 'upper_arm.L'), 'hand.L': ('wrist.L', 'hand.L', 'forearm.L'),
    'upper_arm.R': ('shoulder.R', 'elbow.R', 'chest'), 'forearm.R': ('elbow.R', 'wrist.R', 'upper_arm.R'), 'hand.R': ('wrist.R', 'hand.R', 'forearm.R'),
    'thigh.L': ('hip.L', 'knee.L', 'root'), 'shin.L': ('knee.L', 'ankle.L', 'thigh.L'), 'foot.L': ('ankle.L', 'toe.L', 'shin.L'),
    'thigh.R': ('hip.R', 'knee.R', 'root'), 'shin.R': ('knee.R', 'ankle.R', 'thigh.R'), 'foot.R': ('ankle.R', 'toe.R', 'shin.R'),
}
SKIN_TONES = {'light': (198, 150, 118), 'medium': (162, 112, 80), 'deep': (110, 72, 50)}
HC = Vector((0, -0.004, 1.625))  # head centre


def J(name):
    return Vector(JOINTS[name])


# ----------------------------------------------------------------------------- materials
def _materials(look):
    img, tb = core.image, T.to_blender
    n = look['name']
    sk, skn, skr = T.skin(512, look.get('seed', 1) + 30, SKIN_TONES[look['skin']])
    ku, kun, _ = T.cloth(512, look.get('seed', 1) + 31, look['kurta'], folds=7)
    sh, shn, _ = T.cloth(256, look.get('seed', 1) + 32, look['shalwar'], folds=10, fold_strength=1.4)
    ey = T.eye(256, 31, look.get('iris', (92, 62, 36)))
    ha, han, har = T.hair(256, 32)
    le, len_ = T.leather(256, 35)
    m = {
        'skin': core.pbr(f'skin_{n}', base_tex=img(f'skin_{n}', tb(sk), (512, 512)), normal_tex=img(f'skin_{n}_n', tb(skn), (512, 512), 'Non-Color'),
                         rough=0.5, normal_strength=0.4),
        'kurta': core.pbr(f'kurta_{n}', base_tex=img(f'kurta_{n}', tb(ku), (512, 512)), normal_tex=img(f'kurta_{n}_n', tb(kun), (512, 512), 'Non-Color'),
                          rough=0.88, double=True, normal_strength=0.8),
        'shalwar': core.pbr(f'shalwar_{n}', base_tex=img(f'shalwar_{n}', tb(sh), (256, 256)), normal_tex=img(f'shalwar_{n}_n', tb(shn), (256, 256), 'Non-Color'),
                            rough=0.9, double=True, normal_strength=1.0),
        'eye': core.pbr('eyeball', base_tex=img('eyeball', tb(ey), (256, 256)), rough=0.12),
        'hair': core.pbr('hair_dark', base_tex=img('hair_dark', tb(ha), (256, 256)), normal_tex=img('hair_dark_n', tb(han), (256, 256), 'Non-Color'), rough=0.55),
        'lips': core.pbr(f'lips_{n}', (SKIN_TONES[look['skin']][0] / 255 * 0.55, SKIN_TONES[look['skin']][1] / 255 * 0.36, SKIN_TONES[look['skin']][2] / 255 * 0.36, 1), rough=0.4),
        'leather': core.pbr('sandal_leather', base_tex=img('sandal_leather', tb(le), (256, 256)), normal_tex=img('sandal_leather_n', tb(len_), (256, 256), 'Non-Color'), rough=0.6),

        'button': core.pbr('button_horn', (0.16, 0.12, 0.08, 1), rough=0.25),
    }
    if look.get('cap', 'topi') == 'topi':
        em, emn = T.embroidery(512, 33)
        m['cap'] = core.pbr('topi_embroidered', base_tex=img('topi_embroidered', tb(em), (512, 512)), normal_tex=img('topi_embroidered_n', tb(emn), (512, 512), 'Non-Color'), rough=0.8)
    else:
        cp, cpn, cpr = T.cloth(256, 36, look['cap_color'], folds=4, fold_strength=0.4)
        m['cap'] = core.pbr(f'cap_{n}', base_tex=img(f'cap_{n}', tb(cp), (256, 256)), normal_tex=img(f'cap_{n}_n', tb(cpn), (256, 256), 'Non-Color'), rough=0.9)
    if 'vest' in look:
        ve, ven, _ = T.cloth(256, 37, look['vest'], folds=5, fold_strength=0.5)
        m['vest'] = core.pbr(f'vest_{n}', base_tex=img(f'vest_{n}', tb(ve), (256, 256)), normal_tex=img(f'vest_{n}_n', tb(ven), (256, 256), 'Non-Color'), rough=0.75, double=True)
    return m


# ----------------------------------------------------------------------------- head
def _smooth_border(bm, centre, radii, iterations=6):
    """Relax the open border of a cut shell (no stair-steps along the edge), then push the border
    back onto the ellipsoid it was cut from."""
    border = {v for e in bm.edges if e.is_boundary for v in e.verts}
    for _ in range(iterations):
        new = {}
        for v in border:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * 0.4 + (nb[0].co + nb[1].co) * 0.3
        for v, co in new.items():
            v.co = co
    rx, ry, rz = radii
    for v in border:
        d = v.co - centre
        k = math.sqrt((d.x / rx) ** 2 + (d.y / ry) ** 2 + (d.z / rz) ** 2) or 1
        v.co = centre + d / k


def _head(m, look):
    parts = []
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x * 0.078, v.co.y * 0.098, v.co.z * 0.118
        front = max(0.0, -v.co.y)          # 1 at the face
        # cranium a little wider at the back-top, flatter at the sides
        if z > 0:
            x *= 1.0 + 0.06 * (z / 0.118)
        # jaw and chin narrow, chin forward
        if z < -0.02:
            k = min(1.0, (-0.02 - z) / 0.098)
            x *= 1.0 - 0.28 * k
            if front > 0.3:
                y -= 0.012 * k * front
        # forehead and brow ridge
        if 0.015 < z < 0.04 and front > 0.6:
            y -= 0.006 * front
        # eye sockets
        for sx in (1, -1):
            d = math.hypot(x - sx * 0.032, (z - 0.012) * 1.4)
            if front > 0.5 and d < 0.026:
                y += 0.010 * (1 - d / 0.026) * front
        # cheekbones
        for sx in (1, -1):
            d = math.hypot(x - sx * 0.05, z + 0.012)
            if front > 0.3 and d < 0.03:
                y -= 0.006 * (1 - d / 0.03)
        v.co = HC + Vector((x, y, z))
    parts.append(core.mesh_object('skull', bm, m['skin'], smooth=True))
    # nose: bridge to tip with nostril wings
    bm = bmesh.new()
    pts = [HC + Vector((0, -0.086, 0.012)), HC + Vector((0, -0.093, -0.004)), HC + Vector((0, -0.1, -0.022)), HC + Vector((0, -0.104, -0.031)), HC + Vector((0, -0.098, -0.038))]
    core.loft(bm, pts, [(0.005, 0.005), (0.006, 0.006), (0.008, 0.008), (0.01, 0.009), (0.007, 0.005)], 10, cap_end=True)
    for sx in (1, -1):
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0, matrix=Matrix.Translation(HC + Vector((sx * 0.011, -0.092, -0.034))) @ Matrix.Diagonal((0.0075, 0.0085, 0.0065, 1)))
    parts.append(core.mesh_object('nose', bm, m['skin'], smooth=True))
    # lips
    for name, z, thick, push in (('lip_upper', -0.055, 0.0042, -0.091), ('lip_lower', -0.063, 0.005, -0.089)):
        bm = bmesh.new()
        pts = [HC + Vector((x, push + 0.012 * (abs(x) / 0.024) ** 2, z + (0.002 if name == 'lip_upper' and abs(x) < 0.006 else 0))) for x in (-0.024, -0.016, -0.008, 0.0, 0.008, 0.016, 0.024)]
        core.loft(bm, pts, [(thick * (1 - (abs(i - 3) / 3.5) ** 2), thick * 0.9) for i in range(7)], 8, side_hint=(0, 0, 1), cap_start=True, cap_end=True)
        parts.append(core.mesh_object(name, bm, m['lips'], smooth=True))
    # ears: curled rim + lobe
    for sx in (1, -1):
        bm = bmesh.new()
        pts = []
        for i in range(9):
            a = math.radians(-70 + 220 * i / 8)
            pts.append(HC + Vector((sx * 0.08, 0.008 + 0.016 * math.cos(a), 0.004 + 0.028 * math.sin(a))))
        core.loft(bm, pts, [(0.006, 0.004)] * 9, 8, side_hint=(sx, 0, 0), cap_start=True, cap_end=True)
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0, matrix=Matrix.Translation(HC + Vector((sx * 0.078, 0.006, -0.022))) @ Matrix.Diagonal((0.006, 0.009, 0.011, 1)))
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0, matrix=Matrix.Translation(HC + Vector((sx * 0.077, 0.008, 0.004))) @ Matrix.Diagonal((0.005, 0.014, 0.024, 1)))
        parts.append(core.mesh_object(f'ear{sx}', bm, m['skin'], smooth=True))
    # eyes (iris on the -Y pole), upper lids, brows
    for sx in (1, -1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.0118,
                                  matrix=Matrix.Translation(HC + Vector((sx * 0.032, -0.077, 0.012))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:
                d = (l.vert.co - (HC + Vector((sx * 0.032, -0.077, 0.012)))).normalized()
                l[uv].uv = (0.5 + math.atan2(d.x, d.z) / (2 * math.pi), (-d.y + 1) / 2)
        parts.append(core.mesh_object(f'eye{sx}', bm, m['eye'], smooth=True))
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.0128, matrix=Matrix.Translation(HC + Vector((sx * 0.032, -0.0775, 0.0125))))
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < HC.z + 0.0155 or f.calc_center_median().y > HC.y - 0.077], context='FACES')
        parts.append(core.mesh_object(f'lid{sx}', bm, m['skin'], smooth=True))
        bm = bmesh.new()
        pts = [HC + Vector((sx * (0.016 + 0.034 * t), -0.088 + 0.012 * t * t, 0.033 + 0.006 * math.sin(math.pi * t))) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        core.loft(bm, pts, [(0.0035, 0.0018), (0.004, 0.002), (0.0038, 0.002), (0.003, 0.0016), (0.0015, 0.001)], 6, side_hint=(0, 0, 1), cap_start=True, cap_end=True)
        parts.append(core.mesh_object(f'brow{sx}', bm, m['hair'], smooth=True))
    # hair cap: shell over the cranium behind a hairline
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0)
    keep = []
    for v in bm.verts:
        x, y, z = v.co.x * 0.083, v.co.y * 0.103, v.co.z * 0.122
        if z > 0:
            x *= 1.0 + 0.06 * (z / 0.122)
        v.co = HC + Vector((x, y + 0.002, z + 0.002))
    hairline = lambda c: (c.z - HC.z) > 0.045 - 0.09 * max(0.0, (c.y - HC.y) / 0.103) + (0.02 if (c.y - HC.y) < -0.06 else 0)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not hairline(f.calc_center_median()) or (f.calc_center_median().z - HC.z) < -0.045], context='FACES')
    parts.append(core.mesh_object('hair', bm, m['hair'], smooth=True))
    if look.get('beard'):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=56, v_segments=36, radius=1.0)
        for v in bm.verts:
            x, y, z = v.co.x * 0.08, v.co.y * 0.1, v.co.z * 0.12
            if z < -0.02:
                k = min(1.0, (-0.02 - z) / 0.1)
                x *= 1.0 - 0.25 * k
                if y < 0:
                    y -= 0.014 * k
            v.co = HC + Vector((x, y, z))
        def beard_keep(c):
            rz, ry, side = c.z - HC.z, c.y - HC.y, min(1.0, abs(c.x) / 0.07)
            below = rz < -0.066 + 0.07 * side ** 2            # under the lips at the front, up to the sideburns at the sides
            mouth = abs(c.x) < 0.024 and rz > -0.074 and ry < -0.05
            return below and ry < 0.025 and not mouth and rz > -0.135
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not beard_keep(f.calc_center_median())], context='FACES')
        _smooth_border(bm, HC, (0.08, 0.1, 0.12), iterations=8)
        parts.append(core.mesh_object('beard', bm, m['hair'], smooth=True))
        bm = bmesh.new()
        pts = [HC + Vector((x, -0.094 + 0.01 * (abs(x) / 0.026) ** 2, -0.047 - 0.006 * (abs(x) / 0.026) ** 2)) for x in (-0.026, -0.013, 0, 0.013, 0.026)]
        core.loft(bm, pts, [(0.002, 0.003), (0.005, 0.004), (0.006, 0.004), (0.005, 0.004), (0.002, 0.003)], 6, side_hint=(0, 0, 1), cap_start=True, cap_end=True)
        parts.append(core.mesh_object('moustache', bm, m['hair'], smooth=True))
    # cap
    bm = bmesh.new()
    if look.get('cap', 'topi') == 'topi':
        pts = [HC + Vector((0, 0.004, 0.058)), HC + Vector((0, 0.004, 0.1)), HC + Vector((0, 0.004, 0.128))]
        core.loft(bm, pts, [(0.086, 0.104), (0.087, 0.105), (0.084, 0.102)], 32, side_hint=(1, 0, 0), cap_end=True, uv_v_scale=7)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=10, radius=1.0, matrix=Matrix.Translation(HC + Vector((0, 0.004, 0.07))) @ Matrix.Diagonal((0.092, 0.112, 0.06, 1)))
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < HC.z + 0.065], context='FACES')
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(HC + Vector((0, -0.112, 0.068))) @ Matrix.Rotation(0.25, 4, 'X') @ Matrix.Diagonal((0.15, 0.06, 0.008, 1)))
        core.box_uv(bm, bm.faces, 6)
    parts.append(core.mesh_object('cap', bm, m['cap'], smooth=True))
    # neck (skinned, not rigid)
    bm = bmesh.new()
    pts = [Vector((0, 0.012, 1.40)), Vector((0, 0.01, 1.47)), Vector((0, 0.004, 1.54)), Vector((0, 0.0, 1.585))]
    core.loft(bm, pts, [(0.062, 0.06), (0.055, 0.052), (0.05, 0.05), (0.055, 0.058)], 16, uv_v_scale=4)
    neck = core.mesh_object('neck', bm, m['skin'], smooth=True)
    head = core.join(parts, 'head')
    return head, neck


# ----------------------------------------------------------------------------- hands and feet
def _hand(m, side):
    """Relaxed hand in local space (wrist at origin, fingers down -Z, palm facing +X for the left
    hand), then placed on the wrist and aimed along the forearm."""
    bm = bmesh.new()
    palm_pts = [Vector((0, 0, 0)), Vector((0, 0, -0.04)), Vector((0, 0, -0.08))]
    core.loft(bm, palm_pts, [(0.018, 0.026), (0.016, 0.042), (0.014, 0.044)], 12, side_hint=(1, 0, 0), cap_start=True)
    fingers = [(-0.026, 0.06, 0.0086), (-0.009, 0.068, 0.0088), (0.008, 0.064, 0.0085), (0.024, 0.052, 0.0076)]  # y offset, length, radius
    nails = []
    for fy, length, r in fingers:
        base = Vector((0.002, fy * 0.95, -0.078))
        pts, d = [base], Vector((0, 0, -1))
        for k in range(3):
            d = (d + Vector((0.16 * (k + 1), -fy * 0.6, 0))).normalized()  # curl towards the palm, fingers converge
            pts.append(pts[-1] + d * length / 3)
        core.loft(bm, pts, [(r, r * 0.95), (r * 0.95, r * 0.9), (r * 0.85, r * 0.82), (r * 0.7, r * 0.7)], 8, side_hint=(1, 0, 0), cap_end=True)
        nails.append((pts[-1] + Vector((-0.004, 0, 0.004)), d))
    # thumb: from the palm side, pointing forward-down
    tb = [Vector((0.006, -0.03, -0.02)), Vector((0.012, -0.048, -0.04)), Vector((0.016, -0.056, -0.06)), Vector((0.018, -0.058, -0.078))]
    core.loft(bm, tb, [(0.012, 0.011), (0.0105, 0.0095), (0.009, 0.0085), (0.0075, 0.007)], 8, side_hint=(1, 0, 0), cap_end=True)
    o = core.mesh_object(f'hand_{side}', bm, m['skin'], smooth=True)
    core.smooth_mesh(o, 1)
    # orient: left hand palm faces +X (towards the body is -X for the left hand), mirror for right
    wrist, tip = (J('wrist.L'), J('hand.L')) if side == 'L' else (J('wrist.R'), J('hand.R'))
    aim = (tip - wrist).normalized()
    rot = Vector((0, 0, -1)).rotation_difference(aim).to_matrix().to_4x4()
    flip = Matrix.Scale(-1, 4, (1, 0, 0)) if side == 'L' else Matrix.Identity(4)
    o.data.transform(Matrix.Translation(wrist) @ rot @ flip)
    if side == 'L':
        o.data.flip_normals()
    return o


def _foot(m, side):
    """Bare foot (top visible) in a leather sandal: sole, toe strap, ankle strap."""
    sx = 1 if side == 'L' else -1
    ank, toe = J(f'ankle.{side}'), J(f'toe.{side}')
    bm = bmesh.new()
    pts = [ank + Vector((0, 0.035, -0.02)), ank + Vector((0, 0.0, -0.035)), ank.lerp(toe, 0.5) + Vector((0, 0, -0.03)), toe + Vector((0, -0.01, -0.012)), toe + Vector((0, -0.035, -0.016))]
    core.loft(bm, pts, [(0.03, 0.032), (0.036, 0.036), (0.042, 0.024), (0.044, 0.016), (0.03, 0.01)], 12, side_hint=(1, 0, 0), cap_start=True, cap_end=True)
    foot = core.mesh_object(f'foot_{side}', bm, m['skin'], smooth=True)
    for v in foot.data.vertices:
        v.co.z = max(v.co.z, 0.008)
    bm = bmesh.new()
    c = ank.lerp(toe, 0.45)
    core.loft(bm, [Vector((c.x, ank.y + 0.06, 0.004)), Vector((c.x, c.y, 0.004)), Vector((c.x, toe.y - 0.05, 0.004))], [(0.042, 0.004), (0.05, 0.004), (0.044, 0.004)], 14, side_hint=(1, 0, 0), cap_start=True, cap_end=True)
    sole = core.mesh_object(f'sole_{side}', bm, m['leather'], smooth=True)
    bm = bmesh.new()
    for (cy, cz, ra, rb) in ((toe.y + 0.015, 0.02, 0.046, 0.024), (ank.y - 0.005, 0.045, 0.04, 0.042)):
        pts = [Vector((c.x + 0.05 * math.cos(a), cy, cz + 0.032 * math.sin(a))) for a in [math.radians(t) for t in range(0, 181, 30)]]
        core.loft(bm, pts, [(0.009, 0.0035)] * len(pts), 6, side_hint=(0, 1, 0), cap_start=True, cap_end=True)
    strap = core.mesh_object(f'strap_{side}', bm, m['leather'], smooth=True)
    return core.join([foot, sole, strap], f'foot_{side}')


# ----------------------------------------------------------------------------- garments
TORSO = [  # z, half-width, half-depth, y offset  (kurta shell, ~2 cm off the body)
    (0.55, 0.245, 0.17, 0.0), (0.66, 0.225, 0.155, 0.0), (0.80, 0.205, 0.142, 0.0), (0.92, 0.192, 0.135, 0.005),
    (1.04, 0.176, 0.126, 0.004), (1.14, 0.182, 0.13, -0.004), (1.26, 0.196, 0.138, -0.01), (1.34, 0.198, 0.134, -0.01),
    (1.40, 0.178, 0.118, 0.0), (1.44, 0.15, 0.1, 0.004), (1.47, 0.1, 0.08, 0.008), (1.485, 0.072, 0.07, 0.01),
]


def resample(sections, step=0.02):
    """Linear resampling of (z, a, b, y) sections so cuts and slits get smooth edges."""
    out = [sections[0]]
    for s0, s1 in zip(sections, sections[1:]):
        n = max(1, int(round((s1[0] - s0[0]) / step)))
        for i in range(1, n + 1):
            t = i / n
            out.append(tuple(a + (b - a) * t for a, b in zip(s0, s1)))
    return out


def _kurta(m):
    parts = []
    bm = bmesh.new()
    sec = resample(TORSO, 0.03)
    pts = [Vector((0, s[3], s[0])) for s in sec]
    faces, _, rings = core.loft(bm, pts, [(s[1], s[2]) for s in sec], 40, uv_v_scale=1.2)
    # side slits from the hem up to the hip
    kill = []
    for f in faces:
        c = f.calc_center_median()
        if c.z < 0.80 and abs(c.x) > 0.17 and abs(c.y) < 0.05:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    parts.append(core.mesh_object('kurta_body', bm, m['kurta'], smooth=True))
    # band collar
    bm = bmesh.new()
    core.loft(bm, [Vector((0, 0.01, 1.478)), Vector((0, 0.01, 1.51))], [(0.074, 0.072), (0.07, 0.068)], 28, uv_v_scale=8)
    parts.append(core.mesh_object('collar', bm, m['kurta'], smooth=True))
    # placket + buttons
    bm = bmesh.new()
    core.box(bm, (0, -0.132, 1.36), (0.03, 0.006, 0.2), uv_scale=4)
    parts.append(core.mesh_object('placket', bm, m['kurta']))
    bm = bmesh.new()
    for z in (1.43, 1.37, 1.31):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.006, radius2=0.006, depth=0.004, matrix=Matrix.Translation((0, -0.137, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    parts.append(core.mesh_object('buttons', bm, m['button'], smooth=True))
    # sleeves
    sleeves = []
    for side in ('L', 'R'):
        sx = 1 if side == 'L' else -1
        sh, el, wr = J(f'shoulder.{side}'), J(f'elbow.{side}'), J(f'wrist.{side}')
        arc = [Vector((sx * x, 0.008, z)) for x, z in ((0.11, 1.385), (0.145, 1.4), (0.175, 1.398), (0.198, 1.385), (0.214, 1.36), (0.224, 1.33))]
        pts = arc + [sh.lerp(el, 0.55), el, el.lerp(wr, 0.6), wr + (wr - el).normalized() * 0.005]
        radii = [(0.055, 0.055), (0.058, 0.057), (0.059, 0.058), (0.06, 0.058), (0.06, 0.058), (0.059, 0.057), (0.057, 0.055), (0.055, 0.053), (0.051, 0.049), (0.046, 0.044)]
        bm = bmesh.new()
        core.loft(bm, pts, radii, 18, side_hint=(0, 1, 0), cap_start=True, uv_v_scale=2)
        sl = core.mesh_object(f'sleeve_{side}', bm, m['kurta'], smooth=True)
        bm = bmesh.new()
        core.loft(bm, [wr - (wr - el).normalized() * 0.03, wr + (wr - el).normalized() * 0.008], [(0.049, 0.047), (0.048, 0.046)], 18, side_hint=(0, 0, 1), uv_v_scale=8)
        cuff = core.mesh_object(f'cuff_{side}', bm, m['kurta'], smooth=True)
        sleeves.append(core.join([sl, cuff], f'sleeve_{side}'))
    return core.join(parts, 'kurta'), sleeves


def _shalwar(m):
    legs = []
    for side in ('L', 'R'):
        sx = 1 if side == 'L' else -1
        hip, knee, ank = J(f'hip.{side}'), J(f'knee.{side}'), J(f'ankle.{side}')
        pts = [Vector((sx * 0.085, 0.0, 1.02)), hip, hip.lerp(knee, 0.5), knee, knee.lerp(ank, 0.5), ank + Vector((0, 0, 0.06)), ank + Vector((0, 0, 0.03)), ank + Vector((0, 0, 0.015))]
        radii = [(0.12, 0.12), (0.13, 0.13), (0.128, 0.126), (0.118, 0.116), (0.1, 0.098), (0.07, 0.068), (0.052, 0.05), (0.05, 0.048)]
        bm = bmesh.new()
        core.loft(bm, pts, radii, 22, side_hint=(1, 0, 0), uv_v_scale=1.2)
        legs.append(core.mesh_object(f'shalwar_{side}', bm, m['shalwar'], smooth=True))
    return core.join(legs, 'shalwar')


def _vest(m):
    """Open-front waistcoat: each ring spans only the closed part, so the V edge is exact."""
    sec = resample([(0.90, 0.21, 0.15, 0.0), (1.04, 0.194, 0.142, 0.004), (1.14, 0.2, 0.146, -0.004), (1.26, 0.212, 0.153, -0.01), (1.34, 0.214, 0.15, -0.01),
                    (1.40, 0.193, 0.133, 0.0), (1.44, 0.163, 0.114, 0.004), (1.47, 0.11, 0.092, 0.008)], 0.015)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    cols = 48
    rings = []
    for z, ra, rb, yo in sec:
        k = min(1.0, max(0.0, (z - 1.0) / 0.47))
        gap = math.radians(8 + 52 * k ** 1.3)          # half-angle of the opening at the front
        a0, a1 = -math.pi / 2 + gap, -math.pi / 2 + 2 * math.pi - gap
        rings.append([bm.verts.new((math.cos(a0 + (a1 - a0) * i / cols) * ra, yo + math.sin(a0 + (a1 - a0) * i / cols) * rb, z)) for i in range(cols + 1)])
    for r in range(len(rings) - 1):
        for i in range(cols):
            f = bm.faces.new((rings[r][i], rings[r][i + 1], rings[r + 1][i + 1], rings[r + 1][i]))
            for l, (u, v) in zip(f.loops, ((i / cols, r / len(rings)), ((i + 1) / cols, r / len(rings)), ((i + 1) / cols, (r + 1) / len(rings)), (i / cols, (r + 1) / len(rings)))):
                l[uv].uv = (u * 3, v * 2)
    # armholes: drop the side panels between chest and shoulder
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > 0.14 and 1.27 < f.calc_center_median().z < 1.48 and abs(f.calc_center_median().y) < 0.075], context='FACES')
    v = core.mesh_object('vest_body', bm, m['vest'], smooth=True)
    bm = bmesh.new()
    for z in (1.16, 1.07, 0.98):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.007, radius2=0.007, depth=0.004, matrix=Matrix.Translation((0.028, -0.148, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    bt = core.mesh_object('vest_buttons', bm, m['button'], smooth=True)
    return core.join([v, bt], 'vest')


# ----------------------------------------------------------------------------- rig
def _segment_distance(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
    return (p - (a + ab * t)).length, t


def _bone_segments():
    segs = {name: (J(h), J(tl)) for name, (h, tl, _) in BONES.items() if tl is not None}
    segs['head'] = (J('neck'), J('head') + Vector((0, 0, 0.12)))
    return segs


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
        b.roll = 0
        eb[bname] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    return ao


def _skin_to(obj, ao, allow=None, rigid=None, power=4, torso_guard=True):
    """Weights from distance to the allowed bone segments (two nearest blended)."""
    segs = {k: v for k, v in _bone_segments().items() if allow is None or k in allow}
    groups = {b: obj.vertex_groups.new(name=b) for b in BONES}
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        if rigid:
            groups[rigid].add([v.index], 1.0, 'REPLACE')
            continue
        cand = {n: ab for n, ab in segs.items()
                if not (torso_guard and n.startswith(('upper_arm', 'forearm', 'hand')) and abs(p.x) < 0.17 and p.z > 1.0)}
        ds = sorted(((_segment_distance(p, a, b)[0], n) for n, (a, b) in cand.items()))
        (d0, n0) = ds[0]
        w0 = 1.0 / max(1e-4, d0) ** power
        w1, n1 = 0.0, None
        if len(ds) > 1:
            d1, n1 = ds[1]
            w1 = 1.0 / max(1e-4, d1) ** power
            if (n0.endswith('.L') and n1.endswith('.R')) or (n0.endswith('.R') and n1.endswith('.L')):
                w1 = 0
        s = w0 + w1
        groups[n0].add([v.index], w0 / s, 'REPLACE')
        if w1 > 0:
            groups[n1].add([v.index], w1 / s, 'ADD')
    mod = obj.modifiers.new('rig', 'ARMATURE')
    mod.object = ao
    obj.parent = ao


# ----------------------------------------------------------------------------- animation (same clips as v1)
def _key(ao, frame, poses):
    for bname, rot in poses.items():
        if bname == 'root_loc':
            pb = ao.pose.bones['root']
            pb.location = (rot[0], rot[2], -rot[1])  # world (x, fwd, up) -> root bone local
            pb.keyframe_insert('location', frame=frame)
            continue
        pb = ao.pose.bones[bname]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = Euler([math.radians(a) for a in rot], 'XYZ')
        pb.keyframe_insert('rotation_euler', frame=frame)


REST = {b: (0, 0, 0) for b in BONES if b != 'root'}


def _action(ao, name, frames, keys, cyclic=True):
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
        elif k.endswith('.L'):
            out[k[:-2] + '.R'] = (x, -y, -z)
        elif k.endswith('.R'):
            out[k[:-2] + '.L'] = (x, -y, -z)
        else:
            out[k] = (x, -y, -z)
    return out


def animations(ao):
    walk_a = {'thigh.L': (-28, 0, 0), 'shin.L': (12, 0, 0), 'foot.L': (8, 0, 0), 'thigh.R': (22, 0, 0), 'shin.R': (40, 0, 0), 'foot.R': (-12, 0, 0),
              'upper_arm.L': (20, 0, 0), 'forearm.L': (-15, 0, 0), 'upper_arm.R': (-22, 0, 0), 'forearm.R': (-25, 0, 0),
              'spine': (3, 0, 4), 'chest': (0, 0, -6), 'root_loc': (0, 0, -0.01)}
    walk_mid = {'thigh.L': (0, 0, 0), 'shin.L': (8, 0, 0), 'thigh.R': (-5, 0, 0), 'shin.R': (55, 0, 0), 'foot.R': (-25, 0, 0), 'spine': (3, 0, 0), 'root_loc': (0, 0, 0.02)}
    walk_b, walk_mid_b = _mirror(walk_a), _mirror(walk_mid)
    _action(ao, 'walk', 31, [(1, walk_a), (8, walk_mid), (16, walk_b), (23, walk_mid_b), (31, walk_a)])
    _action(ao, 'idle', 61, [(1, {}), (31, {'chest': (-2, 0, 0), 'spine': (-1, 0, 0), 'head': (2, 0, 3), 'upper_arm.L': (2, 0, 0), 'upper_arm.R': (2, 0, 0)}), (61, {})])
    up = {'upper_arm.R': (-150, 0, 20), 'forearm.R': (-30, 0, 0), 'upper_arm.L': (-140, 0, -30), 'forearm.L': (-35, 0, 0),
          'spine': (-8, 0, 10), 'chest': (-10, 0, 10), 'head': (-10, 0, 0), 'thigh.L': (-10, 0, 0), 'thigh.R': (8, 0, 0)}
    hit = {'upper_arm.R': (-60, 0, 25), 'forearm.R': (-10, 0, 0), 'upper_arm.L': (-55, 0, -35), 'forearm.L': (-15, 0, 0),
           'spine': (18, 0, -12), 'chest': (16, 0, -12), 'head': (12, 0, 0), 'thigh.L': (-14, 0, 0), 'shin.L': (14, 0, 0), 'thigh.R': (10, 0, 0), 'root_loc': (0, 0, -0.04)}
    _action(ao, 'chop', 25, [(1, up), (11, up), (15, hit), (19, hit), (25, up)])
    kneel = {'thigh.L': (-80, 0, 0), 'shin.L': (85, 0, 0), 'foot.L': (-5, 0, 0), 'thigh.R': (-10, 0, 0), 'shin.R': (120, 0, 0), 'foot.R': (40, 0, 0),
             'spine': (35, 0, 0), 'chest': (15, 0, 0), 'head': (-15, 0, 0), 'root_loc': (0, -0.08, -0.38)}
    dig1 = dict(kneel, **{'upper_arm.R': (-70, 0, 10), 'forearm.R': (-40, 0, 0), 'upper_arm.L': (-50, 0, -10), 'forearm.L': (-30, 0, 0)})
    dig2 = dict(kneel, **{'upper_arm.R': (-40, 0, 10), 'forearm.R': (-20, 0, 0), 'upper_arm.L': (-45, 0, -10), 'forearm.L': (-25, 0, 0), 'chest': (22, 0, 0)})
    _action(ao, 'plant', 45, [(1, dig1), (12, dig2), (23, dig1), (34, dig2), (45, dig1)])
    pour = {'upper_arm.R': (-55, 0, 15), 'forearm.R': (-20, 0, 0), 'spine': (12, 0, 0), 'chest': (8, 0, 0), 'head': (8, 0, 0), 'upper_arm.L': (-5, 0, -5)}
    pour2 = dict(pour, **{'hand.R': (35, 0, 0), 'forearm.R': (-10, 0, 0)})
    _action(ao, 'water', 45, [(1, pour), (15, pour2), (30, pour2), (45, pour)])
    carry_arms = {'upper_arm.R': (-150, 0, 35), 'forearm.R': (-95, 0, 0), 'upper_arm.L': (-30, 0, -10), 'forearm.L': (-60, 0, 0)}
    _action(ao, 'carry', 31, [(1, dict(walk_a, **carry_arms)), (8, dict(walk_mid, **carry_arms)), (16, dict(walk_b, **carry_arms)), (23, dict(walk_mid_b, **carry_arms)), (31, dict(walk_a, **carry_arms))])
    push_arms = {'upper_arm.R': (-45, 0, 10), 'forearm.R': (-30, 0, 0), 'upper_arm.L': (-45, 0, -10), 'forearm.L': (-30, 0, 0), 'spine': (12, 0, 0)}
    _action(ao, 'push', 31, [(1, dict(walk_a, **push_arms)), (8, dict(walk_mid, **push_arms)), (16, dict(walk_b, **push_arms)), (23, dict(walk_mid_b, **push_arms)), (31, dict(walk_a, **push_arms))])
    w1 = {'upper_arm.R': (-20, 0, 150), 'forearm.R': (0, 0, 20), 'head': (0, 0, -8)}
    w2 = dict(w1, **{'forearm.R': (0, 0, -25)})
    _action(ao, 'wave', 37, [(1, w1), (10, w2), (19, w1), (28, w2), (37, w1)])
    c1 = {'upper_arm.R': (-10, 0, 160), 'upper_arm.L': (-10, 0, -160), 'forearm.R': (0, 0, 10), 'forearm.L': (0, 0, -10)}
    c2 = dict(c1, **{'root_loc': (0, 0, 0.12), 'thigh.L': (-15, 0, 0), 'thigh.R': (-15, 0, 0), 'shin.L': (25, 0, 0), 'shin.R': (25, 0, 0)})
    _action(ao, 'cheer', 25, [(1, c1), (8, c2), (14, c1), (25, c1)])


# ----------------------------------------------------------------------------- tools held in the hand
def axe(mats_wood, mats_metal):
    bm = bmesh.new()
    core.tube(bm, [Vector((0, 0, -0.05)), Vector((0, 0, 0.3)), Vector((0, 0.01, 0.58))], [0.016, 0.0145, 0.014], 10, cap_start=True, cap_end=True, uv_v_scale=2)
    o = core.mesh_object('axe_handle', bm, mats_wood, smooth=True)
    bh = bmesh.new()
    bmesh.ops.create_cube(bh, size=1.0, matrix=Matrix.Translation((0.05, 0.01, 0.53)) @ Matrix.Diagonal((0.12, 0.024, 0.075, 1)))
    for v in bh.verts:
        if v.co.x > 0.08:
            v.co.z = 0.53 + (v.co.z - 0.53) * 1.7
            v.co.y = 0.01 + (v.co.y - 0.01) * 0.2
    h = core.mesh_object('axe_head', bh, mats_metal)
    core.bevel_mesh(h, 0.003, 1)
    return core.join([o, h], 'axe')


def watering_can(mat):
    bm = bmesh.new()
    core.loft(bm, [Vector((0, 0, 0)), Vector((0, 0, 0.2)), Vector((0, 0, 0.23))], [(0.09, 0.09), (0.085, 0.085), (0.06, 0.06)], 20, cap_start=True, cap_end=True)
    core.tube(bm, [Vector((0, -0.07, 0.04)), Vector((0, -0.2, 0.16)), Vector((0, -0.29, 0.25))], [0.016, 0.013, 0.011], 8, cap_end=True)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.012, radius2=0.03, depth=0.03, matrix=Matrix.Translation((0, -0.3, 0.262)) @ Matrix.Rotation(math.radians(-45), 4, 'X'))
    core.tube(bm, [Vector((0, 0.07, 0.19)), Vector((0, 0.03, 0.3)), Vector((0, -0.05, 0.22))], [0.009, 0.009, 0.009], 8, cap_end=True, cap_start=True)
    return core.mesh_object('watering_can', bm, mat, smooth=True)


# ----------------------------------------------------------------------------- build
def person(name, look, wood_mat, metal_mat, can_mat):
    """Build one rigged character; returns (armature object, list of mesh parts)."""
    m = _materials(look)
    head, neck = _head(m, look)
    kurta, sleeves = _kurta(m)
    shalwar = _shalwar(m)
    hands = [_hand(m, 'L'), _hand(m, 'R')]
    feet = [_foot(m, 'L'), _foot(m, 'R')]
    vest = _vest(m) if 'vest' in look else None
    ao = _armature(name)
    torso_bones = {'root', 'spine', 'chest', 'neck', 'thigh.L', 'thigh.R', 'upper_arm.L', 'upper_arm.R'}
    _skin_to(kurta, ao, allow=torso_bones)
    if vest:
        _skin_to(vest, ao, allow=torso_bones)
    for s, side in zip(sleeves, ('L', 'R')):
        _skin_to(s, ao, allow={'chest', f'upper_arm.{side}', f'forearm.{side}'}, torso_guard=False)
    _skin_to(shalwar, ao, allow={'root', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'})
    for h, side in zip(hands, ('L', 'R')):
        _skin_to(h, ao, allow={f'hand.{side}', f'forearm.{side}'}, torso_guard=False)
    for f, side in zip(feet, ('L', 'R')):
        _skin_to(f, ao, allow={f'foot.{side}', f'shin.{side}'})
    _skin_to(neck, ao, allow={'chest', 'neck', 'head'})
    _skin_to(head, ao, rigid='head')
    parts = [head, neck, kurta, *sleeves, shalwar, *hands, *feet] + ([vest] if vest else [])
    for p in parts:
        p.name = f'{name}_{p.name}'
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
    for pb in ao.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    ao['character'] = name
    ao['height_m'] = 1.72
    return ao, parts + [ax, can]
