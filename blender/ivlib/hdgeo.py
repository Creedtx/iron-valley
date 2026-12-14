"""Geometry for HD models: Part plus the shapes real machines are made of.

Differences from the low-poly Part:
  * no grid subdivision (seg=0 everywhere): occlusion lives in the baked texture, not the vertices, so faces
    stay as few as the shape needs; rounded edges come from the baked normal map, not bevel geometry
  * a 'grain' corner attribute for wood: rgb = the primitive's long axis (the grain runs along it), a = 1 on
    wood; the normal bake turns it into grain
  * angle iron, channel, round tube swept along a path (hoses, cables, conduit, ducts), hanging cables,
    hex bolts, fins, expanded-metal mesh, decal quads with their own UVs, heightfield heaps
"""
import math

import bmesh
import numpy as np
from mathutils import Matrix, Vector

from .geo import METAL, PAINT, Part, _mat
from .palette import lin

WOOD = ("wood", "wood_dark", "#a8794a", "#7d5530", "#b48a55", "#9a6d40", "#c49a64")


class HDPart(Part):
    def __init__(self, name, seed=1):
        super().__init__(name, seed)
        self.grain = self.bm.loops.layers.float_color.new("grain")

    def _merge(self, tmp, color, mat=PAINT, group=None, slot=None, jitter=0.03, dirt=0.0, smooth_fn=None,
               nslots=16, wood=None):
        wood = (color in WOOD) if wood is None else wood
        axis = (0.0, 0.0, 1.0)
        if wood and tmp.verts:
            co = np.array([v.co[:] for v in tmp.verts])
            ext = co.max(0) - co.min(0)
            a = int(np.argmax(ext))
            axis = tuple(1.0 if i == a else 0.0 for i in range(3))
        before = set(self.bm.faces)
        super()._merge(tmp, color, mat, group, slot, jitter, 0.0, smooth_fn, nslots)
        g = (*axis, 1.0 if wood else 0.0)
        for f in self.bm.faces:
            if f in before:
                continue
            for loop in f.loops:
                loop[self.grain] = g

    # boxes never subdivide in HD
    def box(self, center, size, color, mat=PAINT, rot=(0, 0, 0), bevel=0.0, seg=0, **kw):
        super().box(center, size, color, mat, rot=rot, bevel=bevel, seg=0, **kw)

    # ------------------------------------------------------------------ steel sections
    def angle(self, a, b, leg, t, color, mat=METAL, flip=(1, 1), **kw):
        """Equal angle iron (leg x leg x t) along an axis-aligned run from a to b. The run is the outer corner;
        flip = (+-1, +-1) sends the two legs along +- the first and second cross axes (XYZ order)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        ax = max(range(3), key=lambda i: abs(d[i]))
        L = abs(d[ax])
        c = (a + b) / 2
        o = [i for i in range(3) if i != ax]
        s1 = [0, 0, 0]; s1[ax] = L; s1[o[0]] = leg; s1[o[1]] = t
        c1 = Vector(c); c1[o[0]] += flip[0] * leg / 2; c1[o[1]] += flip[1] * t / 2
        s2 = [0, 0, 0]; s2[ax] = L; s2[o[0]] = t; s2[o[1]] = leg
        c2 = Vector(c); c2[o[0]] += flip[0] * t / 2; c2[o[1]] += flip[1] * leg / 2
        self.box(tuple(c1), s1, color, mat, **kw)
        self.box(tuple(c2), s2, color, mat, **kw)

    def channel(self, a, b, h, w, t, color, mat=METAL, open_dir=(0, 1), **kw):
        """C channel: web h tall, flanges w wide, along an axis-aligned run; open_dir picks which way it opens
        (index into the two cross axes, sign)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        ax = max(range(3), key=lambda i: abs(d[i]))
        L = abs(d[ax])
        c = (a + b) / 2
        o = [i for i in range(3) if i != ax]
        web_ax, fl_ax = (o[0], o[1]) if open_dir[0] == 0 else (o[1], o[0])
        sgn = open_dir[1]
        sw = [0, 0, 0]; sw[ax] = L; sw[web_ax] = h; sw[fl_ax] = t
        cw = Vector(c); cw[fl_ax] -= sgn * (w - t) / 2
        self.box(cw, sw, color, mat, **kw)
        for s in (-1, 1):
            sf = [0, 0, 0]; sf[ax] = L; sf[web_ax] = t; sf[fl_ax] = w
            cf = Vector(c); cf[web_ax] += s * (h - t) / 2
            self.box(cf, sf, color, mat, **kw)

    # ------------------------------------------------------------------ swept tubes
    def tube(self, pts, r, color, mat=METAL, segs=8, caps=True, smooth=True, radii=None, **kw):
        """A round tube swept along a polyline (hose, cable, conduit, duct), parallel-transport frames."""
        P = [Vector(p) for p in pts]
        n = len(P)
        tmp = bmesh.new()
        T = []
        for i in range(n):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
            T.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
        up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
        N = T[0].cross(up).normalized()
        rings = []
        for i in range(n):
            if i:
                axis = T[i - 1].cross(T[i])
                if axis.length > 1e-6:
                    ang = T[i - 1].angle(T[i])
                    N = (Matrix.Rotation(ang, 3, axis.normalized()) @ N).normalized()
            B = T[i].cross(N).normalized()
            rr = radii[i] if radii else r
            ring = [tmp.verts.new(P[i] + (N * math.cos(k / segs * math.tau) + B * math.sin(k / segs * math.tau)) * rr)
                    for k in range(segs)]
            rings.append(ring)
        for i in range(n - 1):
            for k in range(segs):
                k2 = (k + 1) % segs
                f = tmp.faces.new([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]])
                f.smooth = smooth
        if caps:
            for ring, rev in ((rings[0], True), (rings[-1], False)):
                f = tmp.faces.new(list(reversed(ring)) if rev else ring)
                f.smooth = False
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        self._merge(tmp, color, mat, **kw)

    def hose(self, a, b, sag, r, color, mat=METAL, n=10, segs=8, **kw):
        """A hose or cable hanging between two points: a catenary-like sag (cosh), lowest near the middle."""
        a, b = np.array(a, float), np.array(b, float)
        t = np.linspace(0, 1, n)
        k = 3.0
        c = (np.cosh(k * (2 * t - 1)) - math.cosh(k)) / (math.cosh(k) - 1)   # 0 at the ends, -1 in the middle
        pts = a[None] + (b - a)[None] * t[:, None]
        pts[:, 2] += c * sag
        self.tube(pts.tolist(), r, color, mat, segs=segs, **kw)

    # ------------------------------------------------------------------ fixings and details
    def bolt(self, center, axis="Y", size=0.022, color="gunmetal", sign=-1, **kw):
        """Hex bolt head with a washer, standing out of a face along axis (sign: which way it faces)."""
        c = Vector(center)
        off = Vector((0, 0, 0))
        idx = "XYZ".index(axis)
        off[idx] = sign * size * 0.25
        self.cyl(tuple(c + off), size * 0.95, size * 0.12, color, METAL, axis=axis, segs=10, smooth=False)
        off2 = Vector((0, 0, 0)); off2[idx] = sign * size * 0.55
        self.cyl(tuple(c + off2), size * 0.62, size * 0.45, color, METAL, axis=axis, segs=6, smooth=False, rot=(0, 0, 0))

    def fins(self, center, radius, length, n, depth, color, mat=METAL, axis="X", **kw):
        """Cooling fins round a motor: n thin plates standing radially along its length."""
        c = Vector(center)
        for i in range(n):
            a = i / n * math.tau
            if axis == "X":
                off = Vector((0, math.cos(a), math.sin(a))) * (radius + depth / 2)
                self.box(tuple(c + off), (length, depth, 0.008), color, mat, rot=(math.degrees(a), 0, 0), **kw)
            else:
                off = Vector((math.cos(a), 0, math.sin(a))) * (radius + depth / 2)
                self.box(tuple(c + off), (depth, length, 0.008), color, mat, rot=(0, -math.degrees(a), 0), **kw)

    def mesh_panel(self, center, w, h, color, mat=METAL, axis="Y", pitch=0.05, bar=0.008, frame=0.02, **kw):
        """Guard panel: angle frame and a grid of thin bars (a cheap stand-in for expanded metal)."""
        x, y, z = center
        if axis == "Y":
            for s in (-1, 1):
                self.box((x + s * (w - frame) / 2, y, z), (frame, frame, h), color, mat)
                self.box((x, y, z + s * (h - frame) / 2), (w, frame, frame), color, mat)
            nx = max(1, int(w / pitch))
            for i in range(1, nx):
                self.box((x - w / 2 + i * w / nx, y, z), (bar, bar, h - frame), color, mat)
            nz = max(1, int(h / pitch))
            for i in range(1, nz):
                self.box((x, y + bar, z - h / 2 + i * h / nz), (w - frame, bar, bar), color, mat)
        else:
            for s in (-1, 1):
                self.box((x, y + s * (w - frame) / 2, z), (frame, frame, h), color, mat)
                self.box((x, y, z + s * (h - frame) / 2), (frame, w, frame), color, mat)
            ny = max(1, int(w / pitch))
            for i in range(1, ny):
                self.box((x, y - w / 2 + i * w / ny, z), (bar, bar, h - frame), color, mat)
            nz = max(1, int(h / pitch))
            for i in range(1, nz):
                self.box((x + bar, y, z - h / 2 + i * h / nz), (bar, w - frame, bar), color, mat)

    def belt(self, c1, r1, c2, r2, color="rubber", plane="XZ", at=0.0, thick=0.011, n=40, sag=0.0, **kw):
        """A V-belt round two pulleys: the convex hull (scipy) of the two pulley circles, swept with a small
        section. plane 'XZ' (pulleys facing Y, belt at y = at) or 'YZ' (facing X, at x = at). sag pulls the
        slack (lower) run down in the middle, for a worn, stretched belt."""
        from scipy.spatial import ConvexHull
        a = np.linspace(0, math.tau, n, endpoint=False)
        pts = np.concatenate([np.stack([c1[0] + np.cos(a) * r1, c1[1] + np.sin(a) * r1], 1),
                              np.stack([c2[0] + np.cos(a) * r2, c2[1] + np.sin(a) * r2], 1)])
        hull = pts[ConvexHull(pts).vertices]
        if sag:
            mid = (np.array(c1) + np.array(c2)) / 2
            d = np.array(c2) - np.array(c1)
            nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
            if nrm[1] > 0:
                nrm = -nrm                                    # the lower run
            L = np.linalg.norm(d)
            for i, p in enumerate(hull):
                side = np.dot(p - mid, nrm)
                along = np.dot(p - np.array(c1), d / (L + 1e-9)) / (L + 1e-9)
                if side > 0 and 0.05 < along < 0.95:
                    hull[i] = p + nrm * sag * math.sin(math.pi * along)
        pts3 = [((x, at, z) if plane == "XZ" else (at, x, z)) for x, z in hull]
        pts3.append(pts3[0])
        self.tube(pts3, thick, color, METAL, segs=5, caps=False, smooth=True, **kw)

    def heap(self, center, rx, ry, h, color, res=14, seed=3, **kw):
        """A heap of sawdust or swarf: a smoothed random heightfield (scipy) on an ellipse, skirt to the floor."""
        from scipy.ndimage import gaussian_filter
        rng = np.random.default_rng(seed)
        g = gaussian_filter(rng.random((res, res)), 1.6)
        g = (g - g.min()) / max(1e-6, g.max() - g.min())
        tmp = bmesh.new()
        u = np.linspace(-1, 1, res)
        V = {}
        for i in range(res):
            for j in range(res):
                d = math.hypot(u[i], u[j])
                if d > 1.0:
                    continue
                zz = h * max(0.0, (1 - d * d)) ** 1.2 * (0.7 + 0.6 * g[i, j])
                V[i, j] = tmp.verts.new((center[0] + u[i] * rx, center[1] + u[j] * ry, center[2] + zz))
        for i in range(res - 1):
            for j in range(res - 1):
                q = [V.get((i, j)), V.get((i + 1, j)), V.get((i + 1, j + 1)), V.get((i, j + 1))]
                if all(q):
                    f = tmp.faces.new(q)
                    f.smooth = True
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        for f in tmp.faces:
            if f.normal.z < 0:
                f.normal_flip()
        self._merge(tmp, color, PAINT, **kw)

    def ring(self, center, r_out, r_in, width, color, mat=METAL, axis="Y", segs=24, **kw):
        """A flat ring about an axis (a flywheel or pulley rim, a brake drum, a flange): the outer and inner
        cylinders and the two annular ends. Curved faces smooth, ends flat."""
        tmp = bmesh.new()
        h = width / 2
        rows = []
        for k in range(segs):
            a = k / segs * math.tau
            c, s = math.cos(a), math.sin(a)
            rows.append([tmp.verts.new((c * r, s * r, z)) for r, z in ((r_out, -h), (r_out, h), (r_in, h), (r_in, -h))])
        for k in range(segs):
            A, B = rows[k], rows[(k + 1) % segs]
            for i in range(4):
                j = (i + 1) % 4
                tmp.faces.new([A[i], B[i], B[j], A[j]])
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        tmp.normal_update()
        for f in tmp.faces:
            f.smooth = abs(f.normal.z) < 0.7
        rim = [e for e in tmp.edges if len(e.link_faces) == 2 and e.link_faces[0].smooth != e.link_faces[1].smooth]
        if rim:
            bmesh.ops.split_edges(tmp, edges=rim)
        pre = {"Z": (0, 0, 0), "X": (0, 90, 0), "Y": (90, 0, 0)}[axis]
        bmesh.ops.transform(tmp, matrix=_mat(center) @ _mat((0, 0, 0), pre), verts=tmp.verts)
        self._merge(tmp, color, mat, **kw)


def decal(name, quads, mats, image, parent=None):
    """Decal plates: each quad = (center, w, h, face, uv_rect) with face one of '-Y', '+Y', '-X', '+X', '+Z',
    or (corners, uv_rect) with the four corners given (bottom-left, bottom-right, top-right, top-left as read), for
    a plate that follows a curved face in strips; uv_rect = (u0, v0, u1, v1) in the decal sheet. One mesh, one
    material with the sheet as base colour."""
    import bpy
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    col = bm.loops.layers.float_color.new("base")
    for q in quads:
        if len(q) == 2:
            ps, (u0, v0, u1, v1) = q
            face = None
        else:
            (cx, cy, cz), w, h, face, (u0, v0, u1, v1) = q
            hw, hh = w / 2, h / 2
        if face is None:
            pass
        elif face == "-Y":
            ps = [(cx - hw, cy, cz - hh), (cx + hw, cy, cz - hh), (cx + hw, cy, cz + hh), (cx - hw, cy, cz + hh)]
        elif face == "+Y":
            ps = [(cx + hw, cy, cz - hh), (cx - hw, cy, cz - hh), (cx - hw, cy, cz + hh), (cx + hw, cy, cz + hh)]
        elif face == "-X":
            ps = [(cx, cy + hw, cz - hh), (cx, cy - hw, cz - hh), (cx, cy - hw, cz + hh), (cx, cy + hw, cz + hh)]
        elif face == "+X":
            ps = [(cx, cy - hw, cz - hh), (cx, cy + hw, cz - hh), (cx, cy + hw, cz + hh), (cx, cy - hw, cz + hh)]
        else:  # +Z, reads from the front
            ps = [(cx - hw, cy - hh, cz), (cx + hw, cy - hh, cz), (cx + hw, cy + hh, cz), (cx - hw, cy + hh, cz)]
        vs = [bm.verts.new(p) for p in ps]
        f = bm.faces.new(vs)
        f.material_index = 0
        for loop, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            loop[uvl].uv = uv
            loop[col] = (1, 1, 1, 1)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get("IV_Decal")
    if m is None:
        m = bpy.data.materials.new("IV_Decal")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Roughness"].default_value = 0.55
        b.inputs["Metallic"].default_value = 0.0
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o
