"""Everyday workwear for the characters (v2.4): plaid work shirt (collar, placket, chest pockets,
sleeves rolled below the elbow), jeans or work trousers with a belt, leather work boots,
baseball cap, and strand-card hair. Neutral by design: no religious, national or political
symbols (bible Ch. 4-5). Same coordinate frame as human.py (character faces -Y, 1.72 m).
"""
import math

import bmesh
from mathutils import Vector, Matrix, Quaternion

from . import core
from . import textures as T

SHIRT = [  # z, half-width, half-depth, y offset (fitted, tucked in at the belt)
    (0.93, 0.168, 0.118, 0.004), (1.0, 0.166, 0.118, 0.004), (1.08, 0.16, 0.114, 0.002), (1.16, 0.168, 0.12, -0.004),
    (1.26, 0.186, 0.13, -0.01), (1.34, 0.192, 0.128, -0.01), (1.40, 0.174, 0.114, 0.0), (1.44, 0.148, 0.098, 0.004),
    (1.47, 0.1, 0.08, 0.008), (1.485, 0.07, 0.068, 0.01),
]


def resample(sections, step=0.02):
    out = [sections[0]]
    for s0, s1 in zip(sections, sections[1:]):
        n = max(1, int(round((s1[0] - s0[0]) / step)))
        for i in range(1, n + 1):
            t = i / n
            out.append(tuple(a + (b - a) * t for a, b in zip(s0, s1)))
    return out


def materials(look, img, tb):
    n = look['name']
    m = {}
    sh = look['shirt']
    if sh.get('plaid'):
        a, an = T.plaid(512, 50 + len(n), sh['base'], sh['stripe'], sh['accent'])
    else:
        a, an = T.twill(512, 54, sh['base'])
    m['shirt'] = core.pbr(f'shirt_{n}', base_tex=img(f'shirt_{n}', tb(a), (512, 512)), normal_tex=img(f'shirt_{n}_n', tb(an), (512, 512), 'Non-Color'), rough=0.85, double=True, normal_strength=0.7)
    tr = look['trousers']
    if tr.get('denim'):
        b, bn = T.denim(512, 51, tr['color'])
        size = 512
    else:
        b, bn = T.twill(256, 52, tr['color'])
        size = 256
    m['trousers'] = core.pbr(f'trousers_{n}', base_tex=img(f'trousers_{n}', tb(b), (size, size)), normal_tex=img(f'trousers_{n}_n', tb(bn), (size, size), 'Non-Color'), rough=0.8, double=True, normal_strength=0.8)
    le, len_ = T.leather(256, 35, look.get('boots', (88, 56, 34)))
    m['boots'] = core.pbr(f'boots_{n}', base_tex=img(f'boots_{n}', tb(le), (256, 256)), normal_tex=img(f'boots_{n}_n', tb(len_), (256, 256), 'Non-Color'), rough=0.5)
    m['belt'] = core.pbr('belt_leather', (0.16, 0.1, 0.06, 1), rough=0.45)
    m['metal'] = core.pbr('buckle_brass', (0.6, 0.5, 0.3, 1), rough=0.3, metal=1.0)
    m['button'] = core.pbr('button_plain', (0.85, 0.82, 0.76, 1), rough=0.3)
    hs = T.hair_strands(512, 53, look.get('hair_color', (42, 30, 22)))
    m['hair_cards'] = core.pbr(f'hair_cards_{n}', base_tex=img(f'hair_cards_{n}', tb(hs), (512, 512)), rough=0.78, alpha_clip=True, double=True)
    if look.get('cap'):
        c, cn = T.twill(256, 55, look['cap'])
        m['cap'] = core.pbr(f'cap_{n}', base_tex=img(f'cap_{n}', tb(c), (256, 256)), normal_tex=img(f'cap_{n}_n', tb(cn), (256, 256), 'Non-Color'), rough=0.8)
    return m


def shirt(m, J):
    parts = []
    sec = resample(SHIRT, 0.03)
    bm = bmesh.new()
    core.loft(bm, [Vector((0, s[3], s[0])) for s in sec], [(s[1], s[2]) for s in sec], 36, uv_v_scale=1.6)
    parts.append(core.mesh_object('shirt_body', bm, m['shirt'], smooth=True))
    # pointed collar: stand + two wings
    bm = bmesh.new()
    core.loft(bm, [Vector((0, 0.012, 1.478)), Vector((0, 0.012, 1.505))], [(0.072, 0.07), (0.068, 0.066)], 28, uv_v_scale=6)
    for sx in (1, -1):
        a = bm.verts.new((sx * 0.006, -0.066, 1.50)); b = bm.verts.new((sx * 0.062, -0.03, 1.50))
        c = bm.verts.new((sx * 0.05, -0.084, 1.43)); d = bm.verts.new((sx * 0.012, -0.08, 1.455))
        f = bm.faces.new((a, b, c, d) if sx > 0 else (d, c, b, a))
    core.box_uv(bm, bm.faces, 6)
    parts.append(core.mesh_object('collar', bm, m['shirt'], smooth=True))
    # placket, buttons, chest pockets with flaps
    bm = bmesh.new()
    core.box(bm, (0, -0.124, 1.25), (0.032, 0.006, 0.46), uv_scale=4)
    for sx in (1, -1):
        core.box(bm, (sx * 0.085, -0.13, 1.3), (0.11, 0.008, 0.12), uv_scale=4)
        core.box(bm, (sx * 0.085, -0.135, 1.36), (0.115, 0.012, 0.035), uv_scale=4)
    parts.append(core.mesh_object('placket_pockets', bm, m['shirt']))
    bm = bmesh.new()
    for z in (1.43, 1.35, 1.27, 1.19, 1.11):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0055, radius2=0.0055, depth=0.004, matrix=Matrix.Translation((0, -0.128, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    for sx in (1, -1):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.005, radius2=0.005, depth=0.004, matrix=Matrix.Translation((sx * 0.085, -0.142, 1.355)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    core.box_uv(bm, bm.faces, 8)
    parts.append(core.mesh_object('buttons', bm, m['button'], smooth=True))
    body = core.join(parts, 'shirt')
    sleeves = []
    for side in ('L', 'R'):
        sx = 1 if side == 'L' else -1
        sh, el, wr = J(f'shoulder.{side}'), J(f'elbow.{side}'), J(f'wrist.{side}')
        arc = [Vector((sx * x, 0.008, z)) for x, z in ((0.11, 1.385), (0.145, 1.398), (0.172, 1.394), (0.194, 1.38), (0.21, 1.355), (0.22, 1.325))]
        roll_at = el + (wr - el).normalized() * 0.06
        pts = arc + [sh.lerp(el, 0.55), el, roll_at]
        radii = [(0.054, 0.054), (0.057, 0.056), (0.058, 0.057), (0.058, 0.056), (0.058, 0.056), (0.057, 0.055), (0.054, 0.052), (0.05, 0.048), (0.047, 0.045)]
        bm = bmesh.new()
        core.loft(bm, pts, radii, 16, side_hint=(0, 1, 0), cap_start=True, uv_v_scale=2)
        sl = core.mesh_object(f'sleeve_{side}', bm, m['shirt'], smooth=True)
        bm = bmesh.new()  # rolled cuff: a thick soft ring
        d = (wr - el).normalized()
        core.loft(bm, [roll_at - d * 0.035, roll_at - d * 0.012, roll_at + d * 0.012, roll_at + d * 0.03], [(0.05, 0.048), (0.056, 0.054), (0.056, 0.054), (0.048, 0.046)], 16, side_hint=(0, 1, 0), uv_v_scale=8)
        cuff = core.mesh_object(f'roll_{side}', bm, m['shirt'], smooth=True)
        sleeves.append((core.join([sl, cuff], f'sleeve_{side}'), roll_at))
    return body, sleeves


def forearm(m_skin, J, side, start):
    """Bare forearm from the rolled cuff to the wrist (visible skin)."""
    el, wr = J(f'elbow.{side}'), J(f'wrist.{side}')
    d = (wr - el).normalized()
    pts = [start - d * 0.02, start.lerp(wr, 0.4), start.lerp(wr, 0.8), wr + d * 0.01]
    bm = bmesh.new()
    core.loft(bm, pts, [(0.043, 0.04), (0.04, 0.036), (0.033, 0.028), (0.03, 0.025)], 14, side_hint=(0, 1, 0), uv_v_scale=4)
    return core.mesh_object(f'forearm_{side}', bm, m_skin, smooth=True)


def trousers(m, J):
    parts = []
    bm = bmesh.new()  # seat and waist: closed hip block that covers where the legs start
    sec = [(0.80, 0.16, 0.12, 0.012), (0.88, 0.175, 0.128, 0.01), (0.95, 0.172, 0.123, 0.006), (1.01, 0.165, 0.12, 0.004)]
    core.loft(bm, [Vector((0, s[3], s[0])) for s in sec], [(s[1], s[2]) for s in sec], 32, cap_start=False, uv_v_scale=1.5)
    parts.append(core.mesh_object('seat', bm, m['trousers'], smooth=True))
    for side in ('L', 'R'):
        sx = 1 if side == 'L' else -1
        hip, knee, ank = J(f'hip.{side}'), J(f'knee.{side}'), J(f'ankle.{side}')
        pts = [Vector((sx * 0.085, 0.004, 0.9)), hip, hip.lerp(knee, 0.5), knee, knee.lerp(ank, 0.5), ank + Vector((0, 0, 0.1)), ank + Vector((0, 0, 0.065))]
        radii = [(0.096, 0.098), (0.094, 0.096), (0.084, 0.086), (0.068, 0.07), (0.062, 0.064), (0.062, 0.064), (0.064, 0.066)]
        bm = bmesh.new()
        core.loft(bm, pts, radii, 18, side_hint=(1, 0, 0), uv_v_scale=1.5)
        parts.append(core.mesh_object(f'leg_{side}', bm, m['trousers'], smooth=True))
    trou = core.join(parts, 'trousers')
    # belt with buckle and loops
    bm = bmesh.new()
    core.loft(bm, [Vector((0, 0.006, 0.975)), Vector((0, 0.006, 1.012))], [(0.172, 0.126), (0.17, 0.124)], 36, uv_v_scale=10)
    belt = core.mesh_object('belt', bm, m['belt'], smooth=True)
    bm = bmesh.new()
    core.box(bm, (0, -0.128, 0.993), (0.05, 0.008, 0.04), uv_scale=8)
    buckle = core.mesh_object('buckle', bm, m['metal'])
    core.bevel_mesh(buckle, 0.002, 1)
    return trou, core.join([belt, buckle], 'belt')


def boot(m, J, side):
    """Leather work boot: lofted upper from shaft to toe cap, rubber sole with heel, laces."""
    ank, toe = J(f'ankle.{side}'), J(f'toe.{side}')
    x = ank.x
    pts = [Vector((x, ank.y + 0.005, 0.2)), Vector((x, ank.y + 0.006, 0.12)), Vector((x, ank.y - 0.02, 0.075)),
           Vector((x, ank.y - 0.08, 0.06)), Vector((x, toe.y - 0.005, 0.05)), Vector((x, toe.y - 0.04, 0.042))]
    radii = [(0.055, 0.057), (0.05, 0.056), (0.052, 0.06), (0.05, 0.045), (0.049, 0.034), (0.038, 0.026)]
    bm = bmesh.new()
    core.loft(bm, pts, radii, 16, side_hint=(1, 0, 0), cap_end=True, uv_v_scale=3)
    for v in bm.verts:
        v.co.z = max(v.co.z, 0.03)
    upper = core.mesh_object(f'boot_{side}', bm, m['boots'], smooth=True)
    bm = bmesh.new()
    core.loft(bm, [Vector((x, ank.y + 0.06, 0.016)), Vector((x, ank.y - 0.04, 0.016)), Vector((x, toe.y - 0.05, 0.016))],
              [(0.05, 0.016), (0.048, 0.016), (0.044, 0.016)], 14, side_hint=(1, 0, 0), cap_start=True, cap_end=True)
    sole = core.mesh_object(f'sole_{side}', bm, m['belt'], smooth=True)  # shares the dark leather material (one less draw call)
    bm = bmesh.new()
    for k in range(5):
        y = ank.y - 0.015 - k * 0.018
        z = 0.155 - k * 0.022
        core.box(bm, (x, y - 0.052 + k * 0.004, z), (0.05, 0.006, 0.006), uv_scale=8)
    laces = core.mesh_object(f'laces_{side}', bm, m['belt'])
    return core.join([upper, sole, laces], f'boot_{side}')


def cap(m, HC):
    """Baseball cap: six-panel crown, curved brim, button on top."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0, matrix=Matrix.Translation(HC + Vector((0, 0.006, 0.045))) @ Matrix.Diagonal((0.094, 0.112, 0.085, 1)))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < HC.z + 0.05], context='FACES')
    crown = core.mesh_object('cap_crown', bm, m['cap'], smooth=True)
    bm = bmesh.new()
    rows = []
    for i in range(7):
        t = i / 6
        ang = math.radians(-60 + 120 * t)
        row = []
        for r in (0.09, 0.165):
            x = math.sin(ang) * r * 0.95
            y = -math.cos(ang) * r * 0.62 - 0.05
            z = HC.z + 0.062 - (0.012 if r > 0.1 else 0) - 0.01 * abs(math.sin(ang))
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(6):
        bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
    core.box_uv(bm, bm.faces, 6)
    brim = core.mesh_object('cap_brim', bm, m['cap'], smooth=True)
    sol = brim.modifiers.new('solid', 'SOLIDIFY')
    sol.thickness = 0.006
    import bpy
    bpy.context.view_layer.objects.active = brim
    brim.select_set(True)
    bpy.ops.object.modifier_apply(modifier='solid')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.008, matrix=Matrix.Translation(HC + Vector((0, 0.006, 0.13))))
    core.box_uv(bm, bm.faces, 6)
    btn = core.mesh_object('cap_button', bm, m['cap'], smooth=True)
    return core.join([crown, brim, btn], 'cap')


def hair_cards(m, HC, radii=(0.084, 0.104, 0.124), count=140, seed=9, under_cap=False):
    """Clumps of strand cards over the scalp shell, combed back and down from the crown."""
    rng = core.rng(seed)
    bm = bmesh.new()
    golden = math.pi * (3 - math.sqrt(5))
    placed = 0
    i = 0
    while placed < count and i < count * 6:
        i += 1
        zf = 1 - (i / (count * 6)) * 1.6
        if zf < -0.6:
            break
        r = math.sqrt(max(0.0, 1 - zf * zf))
        a = i * golden
        n = Vector((math.cos(a) * r, math.sin(a) * r, zf))
        rel = Vector((n.x * radii[0], n.y * radii[1], n.z * radii[2]))
        front = -n.y
        # hairline: high at the forehead, at the temples on the sides, down to the nape at the back
        side = 1 - abs(front)
        limit = 0.062 * max(0.0, front) - 0.075 * max(0.0, n.y) + 0.0 * side
        if rel.z < limit or n.z > 0.9:  # the crown is covered by the scalp hair; cards there catch sky glare
            continue
        if under_cap and (rel.z > 0.035 or rel.z < -0.035):
            continue
        p = HC + rel * 1.04
        nrm = Vector((n.x / radii[0], n.y / radii[1], n.z / radii[2])).normalized()
        flow = (Vector((0, 0.6, -1)) - nrm * nrm.dot(Vector((0, 0.6, -1)))).normalized()
        if flow.length < 0.1:
            flow = Vector((0, 1, 0))
        flow = Quaternion(nrm, rng.uniform(-0.4, 0.4)) @ flow
        w, h = rng.uniform(0.035, 0.05), rng.uniform(0.045, 0.065) * (0.6 if under_cap else 1.0)
        centre = p + flow * h * 0.3 + nrm * 0.002
        cell = (0.0, 0.0, 0.5, 1.0) if rng.random() < 0.5 else (0.5, 0.0, 1.0, 1.0)
        core.card(bm, centre, nrm, -flow, w, h, cell)
        placed += 1
    return core.mesh_object('hair_cards', bm, m['hair_cards'], smooth=True)
