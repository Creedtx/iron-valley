"""Model QA: checks every built asset against data/art/asset_specs.json.

Measured on the evaluated mesh in its rest pose (modifiers applied, armature at rest):
real-world bounding box, triangles, UV coverage, degenerate faces, baked AO, material count,
required animation clips and required child nodes.
"""
import bmesh
import bpy
from mathutils import Vector


def _meshes(root):
    out = [root] if root.type == 'MESH' else []
    out += [c for c in root.children_recursive if c.type == 'MESH']
    return out


def measure(root, exclude=()):
    deps = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    tris = uvless = degenerate = no_ao = 0
    mats = set()
    for o in _meshes(root):
        if o.hide_render or any(o.name.endswith(x) for x in exclude):
            continue
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        mw = o.matrix_world
        for v in me.vertices:
            p = mw @ v.co
            lo = Vector((min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)))
            hi = Vector((max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)))
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        bad = sum(1 for p in me.polygons if p.area < 1e-9)
        degenerate += bad
        if bad:
            print(f'  degenerate faces in {o.name}: {bad}')
        if not me.uv_layers:
            uvless += 1
        if 'AO' not in me.color_attributes:
            no_ao += 1
        mats |= {m.name for m in o.data.materials if m}
        ev.to_mesh_clear()
    size = [round(hi[i] - lo[i], 3) for i in range(3)]
    return {'size_m': size, 'tris': tris, 'uvless_meshes': uvless, 'degenerate_faces': degenerate, 'meshes_without_ao': no_ao, 'materials': sorted(mats)}


def check(root, spec, defaults, animations=None):
    m = measure(root, tuple(spec.get('size_exclude', ())))
    issues = []
    name = root.name
    for axis, rng in zip('XYZ', spec.get('size_m', [None, None, None])):
        if rng is None:
            continue
        v = m['size_m']['XYZ'.index(axis)]
        if not (rng[0] <= v <= rng[1]):
            issues.append(f'{name}: {axis} size {v} m outside [{rng[0]}, {rng[1]}]')
    if m['tris'] > spec.get('tris', 1e9):
        issues.append(f'{name}: {m["tris"]} triangles > budget {spec["tris"]}')
    if defaults.get('uv', True) and m['uvless_meshes']:
        issues.append(f'{name}: {m["uvless_meshes"]} mesh(es) without UVs')
    if m['degenerate_faces']:
        issues.append(f'{name}: {m["degenerate_faces"]} zero-area faces')
    if spec.get('ao', defaults.get('ao', True)) and m['meshes_without_ao']:
        issues.append(f'{name}: {m["meshes_without_ao"]} mesh(es) without baked AO')
    maxm = spec.get('max_materials', defaults.get('max_materials', 8))
    if len(m['materials']) > maxm:
        issues.append(f'{name}: {len(m["materials"])} materials > {maxm} (draw calls)')
    for clip in spec.get('animations', []):
        if animations is None or clip not in animations:
            issues.append(f'{name}: animation "{clip}" missing')
    names = {c.name for c in root.children_recursive}
    for child in spec.get('children', []):
        if child not in names:
            issues.append(f'{name}: child node "{child}" missing')
    return m, issues
