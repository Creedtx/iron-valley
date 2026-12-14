"""HD models (build 0.44 pilot: the crate machine): one texture atlas per model, baked with Cycles.

The game's low-poly models carry their colour and occlusion in vertex colours. An HD model keeps the palette
colour in the vertex colour (COLOR_0, no occlusion in it; its alpha marks the livery, the machine's main paint
that a tier 2 refit repaints) and adds two textures on one UV atlas:

  mask   RGB   R = ambient occlusion (a floor under the machine, 0.6 m rays)
               G = wear potential: convex edges and knocks first, then broad patches (the game's shader turns
                   paint to rust where G > 1 - wear, so one texture serves every upgrade stage and condition)
               B = grime potential: cavities, the low parts, horizontal faces where dust settles
  normal RGB   tangent-space normals from a Cycles Bevel shader (rounded edges catch the light like cast and
               pressed steel) with a little cast-iron grain

The mask goes out as the glTF occlusionTexture (three.js reads R as ambient occlusion on its own; the game's wear
shader reads G and B as well), the normal map as normalTexture. tools/optimize.mjs --hd attaches and encodes them.
"""
import math
import os

import bmesh
import bpy
import numpy as np

from .palette import lin


# ------------------------------------------------------------------------------------------------- hidden faces
def cull_hidden(objects, static, moving=lambda o: False, ndirs=96, spacing=0.025, max_grid=24, eps=3e-4, contact=0.02):
    """Delete the faces that no camera above the floor can ever see, before the atlas is made: fewer vertices for
    the size budget and more texels for the faces that show. A face goes when, from every sample point on it,
    every direction above the horizon that it faces is blocked by the model (faces inside other parts, pressed
    against them, or tucked under them). A flat underside goes only when it rests on something within
    `contact` (the floor, a plate, a bed): the undersides of overhangs stay, because the game's shadow map draws
    back faces and they are what an overhang's shadow comes from.

    static(obj): the parts that are always there and never move (they hide the others' faces); every other part
    is tested against the static parts and itself only, so a face that an upgrade's part covers stays for the
    stages without it. moving(obj): parts that turn or slide (what hides them in one pose may not in another):
    they lose only the faces they enclose themselves, seen from every direction, which no pose can show."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    meshes = [o for o in objects if o.type == "MESH"]

    def world(o):
        mw = o.matrix_world
        return [mw @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]

    sv, sp = [], []
    for o in meshes:
        if static(o):
            V, P = world(o)
            k = len(sv)
            sv += V
            sp += [tuple(i + k for i in p) for p in P]
    static_tree = BVHTree.FromPolygons(sv, sp, epsilon=0.0)

    ga = math.pi * (3 - math.sqrt(5))
    dirs = [Vector((math.sqrt(1 - z * z) * math.cos(i * ga), math.sqrt(1 - z * z) * math.sin(i * ga), z))
            for i, z in ((i, (i + 0.5) / ndirs) for i in range(ndirs))]
    dirs += [Vector((math.cos(a), math.sin(a), 0.01)).normalized() for a in (k / 24 * math.tau for k in range(24))]
    sphere = dirs + [Vector((d.x, d.y, -d.z)) for d in dirs]

    def samples(tri):
        """points inside a triangle: the centroids of an m x m subdivision, m from its longest edge"""
        a, b, c = tri
        m = max(1, min(max_grid, math.ceil(max((b - a).length, (c - b).length, (a - c).length) / spacing)))
        out = []
        for i in range(m):
            for j in range(m - i):
                for u, v in (((i + 1 / 3) / m, (j + 1 / 3) / m), ((i + 2 / 3) / m, (j + 2 / 3) / m)):
                    if u + v < 1:
                        out.append(a + (b - a) * u + (c - a) * v)
        g = (a + b + c) / 3                                    # and the corners and edge middles, pulled in a little,
        for q in (a, b, c, (a + b) / 2, (b + c) / 2, (c + a) / 2):   # so a corner that peeps out keeps its face
            out.append(q + (g - q) * 0.04)
        return out

    gone = kept = 0
    for o in meshes:
        me = o.data
        mov = moving(o)
        if mov:
            V, P = world(o)
            tree = BVHTree.FromPolygons(V, P, epsilon=0.0)
        elif static(o):
            tree = static_tree
        else:
            V, P = world(o)
            k = len(sv)
            tree = BVHTree.FromPolygons(sv + V, sp + [tuple(i + k for i in p) for p in P], epsilon=0.0)
        mw = o.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        me.calc_loop_triangles()
        tris = {}
        for lt in me.loop_triangles:
            tris.setdefault(lt.polygon_index, []).append([mw @ me.vertices[i].co for i in lt.vertices])

        def blocked(p, d, dist):
            return tree.ray_cast(p, d, dist)[0] is not None

        def resting(q, n):
            """q (just under a downward face) is on the floor, on something within `contact`, or inside a part
            (the first face the ray meets is the back of a face)"""
            if q.z < contact * -n.z:
                return True
            loc, hn, _, dist = tree.ray_cast(q, n, 50.0)
            return loc is not None and (dist < contact or hn.dot(n) > 0)

        kill = []
        for poly in me.polygons:
            n = (nm @ poly.normal).normalized()
            pts = [q + n * eps for t in tris.get(poly.index, []) for q in samples(t)]
            if not pts:
                continue
            if mov:
                D = sorted((d for d in sphere if n.dot(d) > 0.02), key=lambda d: -n.dot(d))
                hidden = all(blocked(q, d, 50.0) for q in pts for d in D)
            elif n.z < -0.95:
                hidden = all(resting(q, n) for q in pts)
            else:
                D = sorted((d for d in dirs if n.dot(d) > 0.02), key=lambda d: -n.dot(d))
                hidden = all(blocked(q, d, 50.0) for q in pts for d in D)
            if hidden:
                kill.append(poly.index)
        if kill:
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in kill], context="FACES")
            bm.to_mesh(me)
            bm.free()
            me.update()
        gone += len(kill)
        kept += len(me.polygons)
    return gone, kept


# --------------------------------------------------------------------------------------------------- UV atlas
def atlas_unwrap(objects, margin=0.004, angle=62.0):
    """Smart-project every mesh into one shared 0..1 atlas, then pack the islands tightly (rotations allowed),
    keeping one texel density across the whole model."""
    meshes = [o for o in objects if o.type == "MESH"]
    for o in meshes:
        me = o.data
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="SCALED", margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return meshes


# --------------------------------------------------------------------------------------------- bake materials
def _nodes(m):
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt, nt.nodes, nt.links


def _noise(nodes, links, pos, scale, detail=4.0, rough=0.55):
    n = nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    links.new(pos, n.inputs["Vector"])
    return n.outputs[0]


def _math(nodes, links, op, a, b=None, clamp=False):
    n = nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            links.new(v, n.inputs[i])
    return n.outputs[0]


def _image_node(nodes, img):
    t = nodes.new("ShaderNodeTexImage")
    t.image = img
    nodes.active = t
    return t


def _emit_material(name, img, build):
    """A material whose emission is build(nodes, links) -> scalar socket; img is the bake target."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, nodes, links = _nodes(m)
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    val = build(nodes, links)
    links.new(val, em.inputs["Color"])
    links.new(em.outputs[0], out.inputs["Surface"])
    _image_node(nodes, img)
    return m


def _edge_value(nodes, links, radius):
    """1 at a hard convex or concave edge, 0 on the flat: the Bevel shader's rounded normal against the true one."""
    geo = nodes.new("ShaderNodeNewGeometry")
    bev = nodes.new("ShaderNodeBevel")
    bev.samples = 10
    bev.inputs["Radius"].default_value = radius
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    links.new(bev.outputs["Normal"], dot.inputs[0])
    links.new(geo.outputs["True Normal"], dot.inputs[1])
    e = _math(nodes, links, "SUBTRACT", 1.0, dot.outputs["Value"])
    return _math(nodes, links, "MULTIPLY", e, 7.0, clamp=True), geo


def _cavity(nodes, links, dist):
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.only_local = True
    ao.inputs["Distance"].default_value = dist
    return ao.outputs["AO"]


def wear_material(img):
    """Wear potential, smooth (the game's shader breaks it up with its own noise, so the map stays small):
    exposed convex edges score high, tucked-away edges low, and edges near the floor and the top (kicked,
    handled) a little higher than the middle."""
    def build(nodes, links):
        edge, geo = _edge_value(nodes, links, 0.024)
        cav = _cavity(nodes, links, 0.1)                        # open (1) or tucked away (0)
        convex = _math(nodes, links, "MULTIPLY", edge, _math(nodes, links, "POWER", cav, 1.6))
        sep = nodes.new("ShaderNodeSeparateXYZ")
        links.new(geo.outputs["Position"], sep.inputs[0])
        kick = _math(nodes, links, "SUBTRACT", 1.0, _math(nodes, links, "DIVIDE", sep.outputs["Z"], 0.35), clamp=True)
        v = _math(nodes, links, "ADD", _math(nodes, links, "MULTIPLY", convex, 0.85),
                  _math(nodes, links, "MULTIPLY", _math(nodes, links, "MULTIPLY", kick, cav), 0.3))
        return _math(nodes, links, "ADD", v, _math(nodes, links, "MULTIPLY", cav, 0.12), clamp=True)
    return _emit_material("_bake_wear", img, build)


def grime_material(img):
    """Grime potential, smooth: tucked-away corners, the lower half, and faces looking up where dust settles."""
    def build(nodes, links):
        geo = nodes.new("ShaderNodeNewGeometry")
        cav = _cavity(nodes, links, 0.25)
        tucked = _math(nodes, links, "SUBTRACT", 1.0, cav)
        sep = nodes.new("ShaderNodeSeparateXYZ")
        links.new(geo.outputs["Position"], sep.inputs[0])
        low = _math(nodes, links, "SUBTRACT", 1.0, _math(nodes, links, "DIVIDE", sep.outputs["Z"], 1.3), clamp=True)
        nsep = nodes.new("ShaderNodeSeparateXYZ")
        links.new(geo.outputs["Normal"], nsep.inputs[0])
        up = _math(nodes, links, "MULTIPLY", _math(nodes, links, "SUBTRACT", nsep.outputs["Z"], 0.5, clamp=True), 2.0, clamp=True)
        v = _math(nodes, links, "ADD", _math(nodes, links, "MULTIPLY", tucked, 0.7), _math(nodes, links, "MULTIPLY", low, 0.4))
        return _math(nodes, links, "ADD", v, _math(nodes, links, "MULTIPLY", up, 0.25), clamp=True)
    return _emit_material("_bake_grime", img, build)


def normal_material(img, radius=0.02, grain=0.5):
    """Rounded edges (Bevel) and, on wood, grain along each board's long axis (the 'grain' attribute from
    hdgeo.HDPart). Painted and steel faces get no noise: flat stays exactly flat, which keeps the map small."""
    m = bpy.data.materials.new("_bake_normal")
    m.use_nodes = True
    nt, nodes, links = _nodes(m)
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    geo = nodes.new("ShaderNodeNewGeometry")
    ga = nodes.new("ShaderNodeVertexColor"); ga.layer_name = "grain"
    inv = nodes.new("ShaderNodeVectorMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = (1, 1, 1)
    links.new(ga.outputs["Color"], inv.inputs[1])
    across = nodes.new("ShaderNodeVectorMath"); across.operation = "SCALE"; across.inputs["Scale"].default_value = 70.0
    links.new(inv.outputs[0], across.inputs[0])
    along = nodes.new("ShaderNodeVectorMath"); along.operation = "SCALE"; along.inputs["Scale"].default_value = 2.5
    links.new(ga.outputs["Color"], along.inputs[0])
    sc = nodes.new("ShaderNodeVectorMath"); sc.operation = "ADD"
    links.new(across.outputs[0], sc.inputs[0]); links.new(along.outputs[0], sc.inputs[1])
    pv = nodes.new("ShaderNodeVectorMath"); pv.operation = "MULTIPLY"
    links.new(geo.outputs["Position"], pv.inputs[0]); links.new(sc.outputs[0], pv.inputs[1])
    gn = _noise(nodes, links, pv.outputs[0], 1.0, 6.0, 0.65)
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.002
    links.new(_math(nodes, links, "MULTIPLY", ga.outputs["Alpha"], grain), bump.inputs["Strength"])
    links.new(gn, bump.inputs["Height"])
    bev = nodes.new("ShaderNodeBevel")
    bev.samples = 16
    bev.inputs["Radius"].default_value = radius
    links.new(bump.outputs["Normal"], bev.inputs["Normal"])
    links.new(bev.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs[0], out.inputs["Surface"])
    _image_node(nodes, img)
    return m


def ao_material(img):
    m = bpy.data.materials.new("_bake_ao")
    m.use_nodes = True
    nt, nodes, links = _nodes(m)
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfDiffuse")
    links.new(bsdf.outputs[0], out.inputs["Surface"])
    _image_node(nodes, img)
    return m


# --------------------------------------------------------------------------------------------------- baking
def livery_alpha(meshes, livery):
    """Vertex colour alpha, three levels: 1 = livery paint (the machine's main colour, which a tier 2 refit
    repaints), 0.5 = bare or bright metal, 0 = any other paint. It lets one material draw the whole machine
    (half the draw calls and glTF bookkeeping of a Paint + Metal pair); three.js ignores alpha on opaque
    materials, the game's wear shader reads it."""
    cols = np.array([lin(c) for c in livery], dtype=np.float32)
    cn = cols / (cols.sum(-1, keepdims=True) + 1e-4)
    hit = 0
    for o in meshes:
        me = o.data
        col = me.color_attributes["Col"]
        arr = np.empty(len(col.data) * 4, dtype=np.float32)
        col.data.foreach_get("color", arr)
        arr = arr.reshape(-1, 4)
        rgb = arr[:, :3]
        # tints are jittered a few percent per primitive: match on hue, loosely on value
        rn = rgb / (rgb.sum(-1, keepdims=True) + 1e-4)
        d = np.linalg.norm(rn[:, None, :] - cn[None], axis=-1) + np.abs(np.log((rgb.sum(-1)[:, None] + 1e-4) / cols.sum(-1)[None])) * 0.02
        mi = np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("material_index", mi)
        lt = np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("loop_total", lt)
        slot = np.repeat(mi, lt)
        metal = np.array([s.material is not None and s.material.name.startswith("IV_Metal") for s in o.material_slots] or [False])
        is_metal = metal[np.clip(slot, 0, len(metal) - 1)]
        arr[:, 3] = np.where(is_metal, 0.5, (d.min(1) < 0.02).astype(np.float32))
        hit += int((arr[:, 3] == 1).sum())
        col.data.foreach_set("color", arr.ravel())
    return hit


def one_material(meshes, paint, metal):
    """Before export: metal faces onto the paint slot (the vertex alpha now says which is which)."""
    for o in meshes:
        idx = [i for i, s in enumerate(o.material_slots) if s.material == metal]
        pi = next((i for i, s in enumerate(o.material_slots) if s.material == paint), None)
        if not idx or pi is None:
            continue
        mi = np.empty(len(o.data.polygons), dtype=np.int32)
        o.data.polygons.foreach_get("material_index", mi)
        mi[np.isin(mi, idx)] = pi
        o.data.polygons.foreach_set("material_index", mi)
        o.data.update()


def _bake(meshes, mat, kind, size_margin, use_clear_first=True, **kw):
    saved = {o.name: [s.material for s in o.material_slots] for o in meshes}
    for o in meshes:
        if not o.material_slots:
            o.data.materials.append(mat)
        for s in o.material_slots:
            s.material = mat
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.bake(type=kind, margin=size_margin, margin_type="EXTEND", use_clear=use_clear_first,
                        target="IMAGE_TEXTURES", **kw)
    for o in meshes:
        for s, m in zip(o.material_slots, saved[o.name]):
            s.material = m


def _img(name, size):
    if name in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[name])
    im = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.generated_color = (0, 0, 0, 0)
    return im


def _pixels(im):
    a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)[::-1]          # Blender stores rows bottom-up


def bake_hd(objects, out_dir, name, size=2048, final=1024, livery=("olive", "olive_dark"), ao_dist=0.6,
            samples=48, floor=True, ao_passes=None, normal_radius=0.02, grain=0.5):
    """Unwrap, bake every map and write <name>_mask.png (RGB) and <name>_normal.png at `final` px.

    ao_passes: [(visible(obj), target(obj)), ...] for models whose parts swap with upgrades: each pass shows
    only its visible parts and bakes occlusion for its targets (each part in the first pass that targets it),
    so the old motor does not shade the new one that replaces it.
    normal_radius, grain: the rounded edges and the wood grain in the normal map (a building's texels are a few
    centimetres, so it takes broader edges and no grain)."""
    import cv2  # OpenCV finishes the maps: downsampling, channel packing, PNG out

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.bake.target = "IMAGE_TEXTURES"
    meshes = atlas_unwrap(objects)
    livery_alpha(meshes, livery)
    margin = max(4, size // 128)

    ground = None
    if floor:
        me = bpy.data.meshes.new("_hd_floor")
        s = 30
        me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
        ground = bpy.data.objects.new("_hd_floor", me)
        scene.collection.objects.link(ground)

    maps = {}
    scene.world.light_settings.distance = ao_dist
    scene.cycles.samples = samples
    im = _img("_hd_ao", size)
    if not ao_passes:
        _bake(meshes, ao_material(im), "AO", margin)
    else:
        aom, done = ao_material(im), set()
        for i, (vis, tgt) in enumerate(ao_passes):
            todo = [o for o in meshes if o.name not in done and tgt(o)]
            if not todo:
                continue
            for o in meshes:
                o.hide_render = not vis(o)
            _bake(todo, aom, "AO", margin, use_clear_first=(not done))
            done.update(o.name for o in todo)
        for o in meshes:
            o.hide_render = False
        left = [o for o in meshes if o.name not in done]
        if left:
            _bake(left, aom, "AO", margin, use_clear_first=False)
    maps["ao"] = _pixels(im)[..., 0]
    if ground:
        bpy.data.objects.remove(ground, do_unlink=True)
    scene.cycles.samples = 24
    im = _img("_hd_wear", size); _bake(meshes, wear_material(im), "EMIT", margin); maps["wear"] = _pixels(im)
    im = _img("_hd_grime", size); _bake(meshes, grime_material(im), "EMIT", margin); maps["grime"] = _pixels(im)[..., 0]
    scene.cycles.samples = 32
    im = _img("_hd_normal", size); _bake(meshes, normal_material(im, normal_radius, grain), "NORMAL", margin, normal_space="TANGENT"); nrm = _pixels(im)[..., :3]

    cover = maps["wear"][..., 3] > 0.5                         # texels inside an island (or its bleed margin)
    wear = maps["wear"][..., 0]
    # spread the wear and grime potentials over 0..1 on the machine itself, so a wear setting means the same on every model
    def spread(v):
        lo, hi = np.percentile(v[cover], [2, 99.5]) if cover.any() else (0, 1)
        return np.clip((v - lo) / max(1e-3, hi - lo), 0, 1)
    wear, grime = spread(wear), spread(maps["grime"])
    ao = np.clip(maps["ao"], 0, 1)
    ao[~cover] = 1.0
    nrm[~cover] = (0.5, 0.5, 1.0)

    def calm(v, sigma):
        """Blur inside the islands only (normalised convolution), so sampling noise goes and nothing bleeds
        across an island's border; it is what makes the smooth maps compress."""
        w = cover.astype(np.float32)
        num = cv2.GaussianBlur(v * w, (0, 0), sigma)
        den = cv2.GaussianBlur(w, (0, 0), sigma)
        return np.where(cover, num / np.maximum(den, 1e-4), v)
    ao, grime = calm(ao, 2.2), calm(grime, 2.2)
    wear = calm(wear, 1.2)
    rgb = np.stack([ao, wear, grime], -1)
    flat = np.abs(nrm - (0.5, 0.5, 1.0)).max(-1) < 0.012            # snap near-flat normals to exactly flat
    nrm[flat] = (0.5, 0.5, 1.0)

    def down(a):
        return cv2.resize(a, (final, final), interpolation=cv2.INTER_AREA) if final != size else a
    os.makedirs(out_dir, exist_ok=True)
    mask_p = os.path.join(out_dir, f"{name}_mask.png")
    nrm_p = os.path.join(out_dir, f"{name}_normal.png")
    m8 = (np.clip(down(rgb), 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(mask_p, cv2.cvtColor(m8, cv2.COLOR_RGB2BGR))
    n8 = (np.clip(down(nrm), 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(nrm_p, cv2.cvtColor(n8, cv2.COLOR_RGB2BGR))
    return {"mask": mask_p, "normal": nrm_p, "cover": float(cover.mean()), "size": final}


# ------------------------------------------------------------------------------------------ preview materials
# The game's wear shader (game.js, hdWear) and these Cycles preview materials share one recipe:
#   n1 = fbm(world * 3), n2 = fbm(world * 14)                      noise, 0..1 (patches ~30 cm, chips ~7 cm)
#   sig  = G * (0.45 + 0.9 n1) + (n2 - 0.5) * 0.35                  where the paint gives up first
#   t    = 1.55 - 1.25 wear                                          wear 0: nothing, wear 1: most edges and patches
#   chip = smoothstep(t, t + 0.04, sig)                              paint chipped to grey primer and bright steel
#   rust = smoothstep(t + 0.14, t + 0.22, sig + (n1 - 0.5) * 0.2)    old chips gone to rust
#   grime= smoothstep(1 - grime, 1.25 - grime, B + (n1 - 0.5) * 0.3) * 0.7
#   dust = smoothstep(0.55, 0.9, up) * smoothstep(1 - dust, 1.2 - dust, 0.6 B + 0.5 n2)
#   colour = livery mix, chip, rust, grime, dust, then x occlusion R (direct light too, half strength)
RUST, BARE, GRIME, DUST = "#6e4528", "#8f949a", "#2b241c", "#cfab72"


def _preview_material(name, mask, nimg, metal, wear, grime, dust, livery, liv_ref="olive", dust_col=DUST):
    """What the game's wear shader draws (game.js, hdWear), in Cycles nodes, so renders match the phone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, nodes, links = _nodes(m)
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], out.inputs["Surface"])
    vc = nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    mt = nodes.new("ShaderNodeTexImage"); mt.image = mask
    sep = nodes.new("ShaderNodeSeparateColor")
    links.new(mt.outputs["Color"], sep.inputs[0])
    R, G, B = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    geo = nodes.new("ShaderNodeNewGeometry")
    n1 = _noise(nodes, links, geo.outputs["Position"], 3.0, 2.0, 0.5)
    n2 = _noise(nodes, links, geo.outputs["Position"], 14.0, 2.0, 0.5)
    M = lambda op, a, b=None, c=False: _math(nodes, links, op, a, b, c)

    def mix(fac, a, b, blend="MIX"):
        n = nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
        for sock, v in ((n.inputs["Factor"], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, (int, float, tuple)):
                sock.default_value = v
            else:
                links.new(v, sock)
        return n.outputs[2]

    def smooth(v, e0, e1):
        mr = nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
        links.new(v, mr.inputs["Value"]); mr.inputs["From Min"].default_value = e0; mr.inputs["From Max"].default_value = e1
        return mr.outputs["Result"]

    col = vc.outputs["Color"]
    if livery:                       # livery parts (alpha 1) take the new paint, keeping their light/dark tone
        tone = M("DIVIDE", _lum(nodes, links, col), sum(lin(liv_ref)) / 3)
        lv = nodes.new("ShaderNodeVectorMath"); lv.operation = "SCALE"; lv.inputs[0].default_value = lin(livery)
        links.new(tone, lv.inputs["Scale"])
        col = mix(smooth(vc.outputs["Alpha"], 0.75, 0.8), col, lv.outputs[0])
    # the same thresholds as the game (game.js HD_FRAG), set from the baked atlas's own percentiles
    ss = lambda e0, e1, x: min(1.0, max(0.0, (x - e0) / (e1 - e0))) ** 2 * (3 - 2 * min(1.0, max(0.0, (x - e0) / (e1 - e0))))
    if metal:
        col = mix(1.0, col, (0.78, 0.78, 0.78, 1), "MULTIPLY")   # bare and galvanised steel a shade darker
    sig = M("ADD", M("MULTIPLY", G, smooth(n1, 0.4, 0.6)), M("MULTIPLY", M("SUBTRACT", n2, 0.5), 0.2))
    t = 1.03 - 0.57 * wear
    chip = smooth(sig, t, t + 0.05) if (wear > 0.001 and not metal) else 0.0
    rust = M("MULTIPLY", chip, M("MULTIPLY", smooth(n2, 0.48, 0.6), ss(0.3, 0.8, wear))) if chip else 0.0
    if chip:
        col = mix(chip, col, (*lin(BARE), 1))
        col = mix(rust, col, (*lin(RUST), 1))
    gr = M("MULTIPLY", smooth(M("ADD", B, M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.4)), 1.05 - 0.5 * grime, 1.3 - 0.5 * grime), 0.6)
    col = mix(gr, col, (*lin(GRIME), 1))
    ns = nodes.new("ShaderNodeSeparateXYZ"); links.new(geo.outputs["Normal"], ns.inputs[0])
    du = M("MULTIPLY", M("MULTIPLY", smooth(ns.outputs["Z"], 0.55, 0.9),
           smooth(M("ADD", M("MULTIPLY", B, 0.8), M("MULTIPLY", n2, 0.6)), 1.1 - 0.45 * dust, 1.45 - 0.45 * dust)), 0.75) if dust > 0.001 else 0.0
    if du:
        col = mix(du, col, (*lin(dust_col), 1))
    col = mix(0.5, col, mix(1.0, col, R, "MULTIPLY"))          # half the occlusion on direct light, as in the game
    links.new(col, bsdf.inputs["Base Color"])
    dull = M("MAXIMUM", gr, du if du else 0.0) if not rust else M("MAXIMUM", rust, M("MAXIMUM", gr, du if du else 0.0))
    bare = M("SUBTRACT", chip, rust, True) if chip else 0.0
    rough = M("ADD", 0.45 if metal else 0.62, M("MULTIPLY", dull, 0.4), True)
    if chip:
        rough = M("SUBTRACT", rough, M("MULTIPLY", bare, 0.2), True)
    links.new(rough, bsdf.inputs["Roughness"])
    met = M("MULTIPLY", M("SUBTRACT", 1.0, dull), 0.3) if metal else (M("MULTIPLY", bare, 0.3) if chip else None)
    if met is None:
        bsdf.inputs["Metallic"].default_value = 0.0
    else:
        links.new(met, bsdf.inputs["Metallic"])
    nt_ = nodes.new("ShaderNodeTexImage"); nt_.image = nimg
    nm = nodes.new("ShaderNodeNormalMap"); links.new(nt_.outputs["Color"], nm.inputs["Color"])
    links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _lum(nodes, links, col):
    sep = nodes.new("ShaderNodeSeparateColor")
    links.new(col, sep.inputs[0])
    a = _math(nodes, links, "ADD", sep.outputs[0], sep.outputs[1])
    return _math(nodes, links, "DIVIDE", _math(nodes, links, "ADD", a, sep.outputs[2]), 3.0)


class preview:
    """with preview(meshes, mats, hd, wear=.., grime=.., dust=.., livery=..): render ...
    Swaps IV_Paint and IV_Metal for preview copies on every slot, and back afterwards."""

    def __init__(self, meshes, mats, hd, wear=0.0, grime=0.2, dust=0.0, livery=None, liv_ref="olive", dust_col=DUST):
        self.meshes, self.mats = meshes, mats
        mask = bpy.data.images.load(hd["mask"], check_existing=True); mask.colorspace_settings.name = "Non-Color"
        nimg = bpy.data.images.load(hd["normal"], check_existing=True); nimg.colorspace_settings.name = "Non-Color"
        self.swap = {mats[0]: _preview_material("_pv_paint", mask, nimg, False, wear, grime, dust, livery, liv_ref, dust_col),
                     mats[1]: _preview_material("_pv_metal", mask, nimg, True, wear, grime, dust, livery, liv_ref, dust_col)}

    def __enter__(self):
        for o in self.meshes:
            for s in o.material_slots:
                if s.material in self.swap:
                    s.material = self.swap[s.material]
        return self

    def __exit__(self, *a):
        back = {v: k for k, v in self.swap.items()}
        for o in self.meshes:
            for s in o.material_slots:
                if s.material in back:
                    s.material = back[s.material]
        for m in self.swap.values():
            bpy.data.materials.remove(m)
