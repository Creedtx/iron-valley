"""HD people (build 0.53): adults at real proportions on a fuller rig.

The first people (character.py) are 1.2 m tall with big heads, made of rigid primitives, one bone each. These
are 1.76 m (a woman's body 1.64 m) with anatomical proportions: 7.6 heads tall, the hip joint at 0.92 m, the
shoulder at 1.44 m, elbows at 1.13 m, wrists at 0.88 m. Every limb is one lofted surface, skinned smoothly
across its joints, so knees, elbows, hips and shoulders bend instead of separating.

What they wear is 1973 British workwear: bib-and-brace overalls in drill cotton over a collared work shirt with
the sleeves rolled, leather work boots with a toe cap and a welted sole, flat caps, fibreglass safety helmets
with a peak, Day-Glo nylon tabards (no reflective tape yet), cup ear defenders on a sprung band.

Colour still comes from the 32x1 palette texture (one texel per slot, ivlib.palette.WORKER_SLOTS), so one file
covers every person and the game recolours people as before; occlusion is baked into the vertex colour.

Rig (Blender names; three.js drops the dots): root, hips, spine, chest, neck, head, shoulder.L/R,
upper_arm.L/R, forearm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R. The game's names (hips, spine, head,
upper_arm, forearm, thigh, shin) mean what they meant on the old rig.
"""
import math

import bmesh
import bpy
from mathutils import Vector, kdtree

from ivlib.palette import WORKER_SLOTS

from assets import gait_hd

SL = {n: i for i, n in enumerate(WORKER_SLOTS)}
NS = len(WORKER_SLOTS)
TAU = math.tau

# ------------------------------------------------------------------------------------------------ skeleton
# name: (head, tail, parent, roll reference). Blender axes: X to the person's left, -Y forward, Z up.
BONES = {
    "root": ((0, 0, 0), (0, 0, 0.1), None),
    "hips": ((0, 0.0, 0.95), (0, 0.0, 1.04), "root"),
    "spine": ((0, 0.0, 1.04), (0, 0.008, 1.24), "hips"),
    "chest": ((0, 0.008, 1.24), (0, 0.012, 1.44), "spine"),
    "neck": ((0, 0.02, 1.455), (0, 0.004, 1.565), "chest"),
    "head": ((0, 0.004, 1.565), (0, 0.004, 1.78), "neck"),
    "shoulder.L": ((0.025, 0.005, 1.425), (0.165, 0.02, 1.44), "chest"),
    "upper_arm.L": ((0.183, 0.025, 1.418), (0.212, 0.04, 1.132), "shoulder.L"),
    "forearm.L": ((0.212, 0.04, 1.132), (0.232, 0.0, 0.884), "upper_arm.L"),
    "hand.L": ((0.232, 0.0, 0.884), (0.238, -0.004, 0.71), "forearm.L"),
    "thigh.L": ((0.092, 0.0, 0.925), (0.097, -0.006, 0.505), "hips"),
    "shin.L": ((0.097, -0.006, 0.505), (0.1, 0.02, 0.088), "thigh.L"),
    "foot.L": ((0.1, 0.02, 0.088), (0.106, -0.125, 0.022), "shin.L"),
}
for _n in [k for k in BONES if k.endswith(".L")]:
    _h, _t, _p = BONES[_n]
    BONES[_n[:-2] + ".R"] = ((-_h[0], _h[1], _h[2]), (-_t[0], _t[1], _t[2]), _p[:-2] + ".R" if _p.endswith(".L") else _p)
DEFORM = [b for b in BONES if b != "root"]


def ss(e0, e1, x):
    """smoothstep from e0 to e1 (either order)"""
    if e0 == e1:
        return 1.0 if x >= e1 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def blend(*pairs):
    """weights from (bone, w) pairs: drops zeros, normalises"""
    out = {}
    for b, w in pairs:
        if w > 1e-4:
            out[b] = out.get(b, 0.0) + w
    s = sum(out.values()) or 1.0
    return {b: w / s for b, w in out.items()}


# ------------------------------------------------------------------------------------------ mesh builder
class Skin:
    """One skinned mesh: vertices carry bone weights, faces a palette slot. Faces turn outward from the centre
    they are built round, so no normal recalculation is needed."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.col = self.bm.loops.layers.float_color.new("base")
        self.dl = self.bm.verts.layers.deform.verify()
        self.bi = {b: i for i, b in enumerate(DEFORM)}
        self.pts = []                       # (co, weights) of every vertex, for nearest-weight lookups

    def v(self, co, w):
        nv = self.bm.verts.new(co)
        for b, x in w.items():
            nv[self.dl][self.bi[b]] = x
        self.pts.append((Vector(co), w))
        return nv

    def face(self, vs, slot, inside=None, smooth=True, flip=False, tint=None):
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.smooth = smooth
        f.normal_update()
        if inside is not None:
            if f.normal.dot(f.calc_center_median() - Vector(inside)) < 0:
                f.normal_flip()
        elif flip:
            f.normal_flip()
        u = ((SL[slot] + 0.5) / NS, 0.5)
        for lp in f.loops:
            lp[self.uv].uv = u
            lp[self.col] = (*(tint(lp.vert.co) if tint else (1.0, 1.0, 1.0)), 1.0)
        return f

    def recolour(self, f0, test, slot=None, tint=None):
        """faces built since face index f0 whose centre passes test(c): a new slot and/or a tint fn(co)"""
        for f in list(self.bm.faces)[f0:]:
            if not test(f.calc_center_median()):
                continue
            for lp in f.loops:
                if slot:
                    lp[self.uv].uv = ((SL[slot] + 0.5) / NS, 0.5)
                if tint:
                    c = tint(lp.vert.co)
                    lp[self.col] = (c[0], c[1], c[2], 1.0)

    def loft(self, rings, centres, slot, wfn, cap0=False, cap1=False, closed=True, smooth=True, slots=None, tint=None):
        """rings: lists of points (same count); centres: a point inside each ring (faces turn away from it).
        slots: optional per-band slot list (len(rings) - 1)."""
        vr = [[self.v(p, wfn(Vector(p))) for p in r] for r in rings]
        n = len(rings[0])
        for k in range(len(vr) - 1):
            a, b = vr[k], vr[k + 1]
            c = (Vector(centres[k]) + Vector(centres[k + 1])) / 2
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                self.face([a[i], a[j], b[j], b[i]], slots[k] if slots else slot, inside=c, smooth=smooth, tint=tint)
        for on, k, nb in ((cap0, 0, 1), (cap1, len(vr) - 1, len(vr) - 2)):
            if not on:
                continue
            c = sum((Vector(p) for p in rings[k]), Vector()) / n
            beyond = Vector(centres[k]) * 2 - Vector(centres[nb])     # outward is away from the next ring
            cv = self.v(c, wfn(c))
            for i in range(n):
                j = (i + 1) % n
                f = self.face([vr[k][i], vr[k][j], cv], slot, smooth=smooth, tint=tint)
                if f is not None and f.normal.dot(beyond - Vector(centres[k])) < 0:
                    f.normal_flip()
        return vr

    def grid(self, pts, slot, wfn, inside, closed_u=False, smooth=True, rim=None, tint=None):
        """pts[i][j]: a sheet of points (rows i, columns j). inside: a point (or fn(i, j)) behind the sheet.
        rim: (pts_base) the same grid pushed back onto the surface underneath; walls the sheet's border down to it
        so panels, pockets and straps have a thickness."""
        vs = [[self.v(p, wfn(Vector(p))) for p in row] for row in pts]
        nr, nc = len(pts), len(pts[0])
        for i in range(nr - 1):
            for j in range(nc if closed_u else nc - 1):
                k = (j + 1) % nc
                ins = inside(i, j) if callable(inside) else inside
                self.face([vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]], slot, inside=ins, smooth=smooth, tint=tint)
        if rim is not None:
            border = []
            for j in range(nc - 1):
                border.append(((0, j), (0, j + 1)))
                border.append(((nr - 1, j), (nr - 1, j + 1)))
            if not closed_u:
                for i in range(nr - 1):
                    border.append(((i, 0), (i + 1, 0)))
                    border.append(((i, nc - 1), (i + 1, nc - 1)))
            base = {}
            for e in border:
                for (i, j) in e:
                    if (i, j) not in base:
                        base[(i, j)] = self.v(rim[i][j], wfn(Vector(rim[i][j])))
            mid = sum((Vector(p) for row in pts for p in row), Vector()) / (nr * nc)
            for (a, b) in border:
                q = [vs[a[0]][a[1]], vs[b[0]][b[1]], base[b], base[a]]
                f = self.face(q, slot, smooth=False, tint=tint)
                if f is not None:
                    # the wall faces away from the middle of the sheet
                    if f.normal.dot(f.calc_center_median() - mid) < 0:
                        f.normal_flip()
        return vs

    def nearest_weights(self, co):
        """weights of the nearest vertex already built (for small parts laid on a surface)"""
        if not hasattr(self, "_kd") or self._kd_n != len(self.pts):
            self._kd = kdtree.KDTree(len(self.pts))
            for i, (p, _) in enumerate(self.pts):
                self._kd.insert(p, i)
            self._kd.balance()
            self._kd_n = len(self.pts)
        _, i, _ = self._kd.find(Vector(co))
        return dict(self.pts[i][1])

    def tris(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    def to_object(self, material, parent=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(material)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for b in DEFORM:
            ob.vertex_groups.new(name=b)
        if parent is not None:
            ob.parent = parent
        return ob


# --------------------------------------------------------------------------------------------- sections
def section(c, ux, uy, n, hxo, hxi, yf, yb, p=2.0, dx=0.0, dy=0.0, phase=0.0):
    """Ring of n points round centre c in the plane (ux, uy): half-widths hxo (towards +ux) and hxi (towards
    -ux), depths yb (towards +uy) and yf (towards -uy), superellipse exponent p (2 = ellipse, higher = squarer).
    Point k sits at angle phase + k/n * tau from +ux towards +uy."""
    out = []
    for k in range(n):
        a = phase + k / n * TAU
        ca, sa = math.cos(a), math.sin(a)
        e = 2.0 / p
        X = math.copysign(abs(ca) ** e, ca) * (hxo if ca >= 0 else hxi)
        Y = math.copysign(abs(sa) ** e, sa) * (yb if sa >= 0 else yf)
        out.append(Vector(c) + Vector(ux) * (X + dx) + Vector(uy) * (Y + dy))
    return out


def catmull(rows, s, key):
    """Catmull-Rom through rows[i][key] at rows[i]['s'], evaluated at s (clamped)."""
    ss_ = [r["s"] for r in rows]
    if s <= ss_[0]:
        return rows[0][key]
    if s >= ss_[-1]:
        return rows[-1][key]
    i = max(k for k in range(len(ss_) - 1) if ss_[k] <= s)
    t = (s - ss_[i]) / (ss_[i + 1] - ss_[i])
    p0 = rows[max(0, i - 1)][key]
    p1, p2 = rows[i][key], rows[i + 1][key]
    p3 = rows[min(len(rows) - 1, i + 2)][key]
    t2, t3 = t * t, t * t * t
    v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
    lo, hi = min(p1, p2), max(p1, p2)
    span = hi - lo
    return max(lo - 0.35 * span, min(hi + 0.35 * span, v))   # keep the overshoot small


class Tube:
    """A lofted body part: a polyline spine and a table of sections along it (s in metres from the spine's
    start). Rows: dict(s, hxo, hxi, yf, yb, p, dx, dy). ux_ref is the direction of 'out' (+X for the left side,
    -X for the right); uy is built towards +Y (the back) unless uy_ref says otherwise."""

    def __init__(self, spine, rows, ux_ref=(1, 0, 0), uy_ref=(0, 1, 0)):
        self.spine = [Vector(p) for p in spine]
        self.len = [0.0]
        for a, b in zip(self.spine, self.spine[1:]):
            self.len.append(self.len[-1] + (b - a).length)
        self.rows = [dict(dict(p=2.0, dx=0.0, dy=0.0, hxi=None), **r) for r in rows]
        for r in self.rows:
            if r["hxi"] is None:
                r["hxi"] = r["hxo"]
        self.uxr, self.uyr = Vector(ux_ref), Vector(uy_ref)

    def frame(self, s):
        L = self.len
        s = max(0.0, min(L[-1], s))
        i = min(len(L) - 2, max(k for k in range(len(L) - 1) if L[k] <= s))
        a, b = self.spine[i], self.spine[i + 1]
        t = (s - L[i]) / max(1e-9, L[i + 1] - L[i])
        c = a.lerp(b, t)
        # tangent blended across polyline corners so rings turn smoothly
        d = (b - a).normalized()
        if i > 0 and t < 0.5:
            d0 = (a - self.spine[i - 1]).normalized()
            d = d0.lerp(d, 0.5 + t).normalized()
        elif i < len(L) - 2 and t > 0.5:
            d1 = (self.spine[i + 2] - b).normalized()
            d = d.lerp(d1, t - 0.5).normalized()
        ux = (self.uxr - d * d.dot(self.uxr)).normalized()
        uy = (self.uyr - d * d.dot(self.uyr) - ux * ux.dot(self.uyr)).normalized()
        return c, ux, uy, d

    def sec(self, s):
        return {k: catmull(self.rows, s, k) for k in ("hxo", "hxi", "yf", "yb", "p", "dx", "dy")}

    def point(self, s, a, off=0.0):
        """surface point at distance s, angle a (0 = out, pi/2 = back, pi = in, 3pi/2 = front), pushed off the
        surface by `off` along the ring's outward direction"""
        c, ux, uy, _ = self.frame(s)
        r = self.sec(s)
        p = section(c, ux, uy, 1, r["hxo"], r["hxi"], r["yf"], r["yb"], r["p"], r["dx"], r["dy"], phase=a)[0]
        if off:
            cc = c + ux * r["dx"] + uy * r["dy"]
            # outward: perpendicular to the ring's outline (from neighbouring points), in the ring's plane
            q0 = section(c, ux, uy, 1, r["hxo"], r["hxi"], r["yf"], r["yb"], r["p"], r["dx"], r["dy"], phase=a - 0.02)[0]
            q1 = section(c, ux, uy, 1, r["hxo"], r["hxi"], r["yf"], r["yb"], r["p"], r["dx"], r["dy"], phase=a + 0.02)[0]
            tng = (q1 - q0).normalized()
            _, _, _, d = self.frame(s)
            nrm = tng.cross(d).normalized()
            if nrm.dot(p - cc) < 0:
                nrm = -nrm
            p = p + nrm * off
        return p

    def centre(self, s):
        c, ux, uy, _ = self.frame(s)
        r = self.sec(s)
        return c + ux * r["dx"] + uy * r["dy"]

    def rings(self, s_list, n, phase=0.0, scale=1.0):
        out, cs = [], []
        for s in s_list:
            c, ux, uy, _ = self.frame(s)
            r = self.sec(s)
            out.append(section(c, ux, uy, n, r["hxo"] * scale, r["hxi"] * scale, r["yf"] * scale, r["yb"] * scale,
                               r["p"], r["dx"], r["dy"], phase))
            cs.append(c + ux * r["dx"] + uy * r["dy"])
        return out, cs

    def patch(self, s0, s1, a0, a1, ns, na, off, base_off=0.0):
        """a sheet over the surface between s0..s1 and angles a0..a1: (points, rim points)"""
        pts, rim = [], []
        for i in range(ns + 1):
            s = lerp(s0, s1, i / ns)
            pts.append([self.point(s, lerp(a0, a1, j / na), off) for j in range(na + 1)])
            rim.append([self.point(s, lerp(a0, a1, j / na), base_off) for j in range(na + 1)])
        return pts, rim


def strip_on(tube_fn, path, width, off, n_w=2):
    """a strap laid along `path` [(s, a)...] on a surface fn(s, a, off) -> point: returns (points, rim)."""
    pts, rim = [], []
    for k, (s, a) in enumerate(path):
        s0, a0 = path[max(0, k - 1)]
        s1, a1 = path[min(len(path) - 1, k + 1)]
        p = tube_fn(s, a, 0.0)
        t = (tube_fn(s1, a1, 0.0) - tube_fn(s0, a0, 0.0)).normalized()
        nrm = (tube_fn(s, a, 0.01) - p).normalized()
        side = t.cross(nrm).normalized()
        pts.append([p + nrm * off + side * (width * (j / n_w - 0.5)) for j in range(n_w + 1)])
        rim.append([p + nrm * 0.0005 + side * (width * (j / n_w - 0.5)) for j in range(n_w + 1)])
    return pts, rim


def strip_surf(fn, path, width, off, n_w=2, zmax=None):
    """like strip_on, but the strap's width is laid out in the surface's own (z, angle) parameters, so a wide
    strap over a sharply curved shoulder stays on the cloth instead of standing off it at its edges"""
    pts, rim = [], []
    e = 1e-3
    for k, (z, a) in enumerate(path):
        z0, a0 = path[max(0, k - 1)]
        z1, a1 = path[min(len(path) - 1, k + 1)]
        p = fn(z, a, 0.0)
        rz = (fn(z + e, a, 0.0) - p).length / e
        ra = (fn(z, a + e, 0.0) - p).length / e
        mz, ma = (z1 - z0) * rz, (a1 - a0) * ra
        L = math.hypot(mz, ma) or 1.0
        pz, pa = -ma / L / rz, mz / L / ra
        row, rr = [], []
        for j in range(n_w + 1):
            u = width * (j / n_w - 0.5)
            zz, aa = z + u * pz, a + u * pa
            if zmax is not None:
                zz = min(zz, zmax)
            row.append(fn(zz, aa, off))
            rr.append(fn(zz, aa, 0.0005))
        pts.append(row)
        rim.append(rr)
    return pts, rim


# ------------------------------------------------------------------------------------------------ weights
def w_torso(p):
    z, ax = p.z, abs(p.x)
    t1, t2, t3 = ss(0.97, 1.07, z), ss(1.19, 1.29, z), ss(1.455, 1.495, z)
    side = "L" if p.x >= 0 else "R"
    sh = ss(0.10, 0.175, ax) * ss(1.30, 1.42, z) * 0.7
    th = ss(0.90, 0.82, z) * ss(0.03, 0.12, ax) * 0.55
    hips, spine, chest, neck = 1 - t1, t1 * (1 - t2), t2 * (1 - t3), t3
    return blend(("hips", hips * (1 - th)), (f"thigh.{side}", hips * th), ("spine", spine),
                 ("chest", chest * (1 - sh)), (f"shoulder.{side}", chest * sh), ("neck", neck))


def w_neck(p):
    t1, t2 = ss(1.45, 1.50, p.z), ss(1.555, 1.60, p.z)
    return blend(("chest", 1 - t1), ("neck", t1 * (1 - t2)), ("head", t2))


def w_head(p):
    t = ss(1.555, 1.60, p.z)
    return blend(("neck", 1 - t), ("head", t))


def w_leg(side):
    def f(p):
        t_th, t_sh = ss(0.99, 0.87, p.z), ss(0.56, 0.45, p.z)
        return blend(("hips", 1 - t_th), (f"thigh.{side}", t_th * (1 - t_sh)), (f"shin.{side}", t_sh))
    return f


def w_boot(side):
    """build 0.54: a boot is stiff. All of it below the ankle (heel, sole, toe) turns with the foot, so the heel
    rolls with the sole instead of staying with the shin; only the shaft round the ankle bends with the leg (at the
    back and the sides from 8.5 cm up; the vamp over the toes is the foot's whatever its height)."""
    def f(p):
        ft = 1 - ss(0.085, 0.135, p.z) * ss(-0.07, -0.02, p.y)
        return blend((f"shin.{side}", 1 - ft), (f"foot.{side}", ft))
    return f


def arm_s(spine, p):
    """distance along an arm's polyline spine of the point nearest p"""
    best, s0 = (1e9, 0.0), 0.0
    for a, b in zip(spine, spine[1:]):
        d = b - a
        L = d.length
        t = max(0.0, min(1.0, (p - a).dot(d) / (L * L)))
        q = a + d * t
        dist = (p - q).length
        if dist < best[0]:
            best = (dist, s0 + t * L)
        s0 += L
    return best[1]


def w_arm(side, spine, elbow_s, wrist_s):
    def f(p):
        s = arm_s(spine, p)
        sh = 0.55 * (1 - ss(0.015, 0.10, s))
        ch = 0.25 * (1 - ss(0.0, 0.045, s))
        fa = ss(elbow_s - 0.03, elbow_s + 0.03, s)
        hd = ss(wrist_s - 0.02, wrist_s + 0.015, s)
        ua = (1 - fa)
        return blend(("chest", ch), (f"shoulder.{side}", sh * (1 - ch)), (f"upper_arm.{side}", ua * (1 - sh - ch)),
                     (f"forearm.{side}", fa * (1 - hd)), (f"hand.{side}", hd))
    return f


def w_hand(side, wrist_z):
    def f(p):
        t = ss(wrist_z + 0.012, wrist_z - 0.015, p.z)
        return blend((f"forearm.{side}", 1 - t), (f"hand.{side}", t))
    return f


# ---------------------------------------------------------------------------------------------- body parts
def zs(z0, z1, step):
    n = max(1, round((z1 - z0) / step))
    return [z0 + (z1 - z0) * i / n for i in range(n + 1)]


# a man in loose work clothes: (z, half width, front, back, squareness, centre y)
TORSO_M = [(0.815, 0.10, 0.06, 0.07, 2.2, 0.0), (0.84, 0.150, 0.087, 0.094, 2.3, 0.005),
           (0.88, 0.171, 0.099, 0.110, 2.4, 0.008), (0.93, 0.179, 0.102, 0.119, 2.4, 0.010),
           (0.98, 0.174, 0.103, 0.112, 2.4, 0.006), (1.04, 0.163, 0.104, 0.101, 2.4, 0.0),
           (1.10, 0.164, 0.110, 0.100, 2.4, -0.003), (1.16, 0.169, 0.117, 0.103, 2.4, -0.005),
           (1.22, 0.175, 0.123, 0.108, 2.5, -0.006), (1.28, 0.179, 0.126, 0.113, 2.5, -0.004),
           (1.33, 0.182, 0.123, 0.117, 2.5, 0.0), (1.37, 0.184, 0.112, 0.118, 2.4, 0.004),
           (1.405, 0.180, 0.098, 0.110, 2.3, 0.008), (1.432, 0.166, 0.084, 0.096, 2.2, 0.012),
           (1.455, 0.134, 0.071, 0.080, 2.1, 0.016), (1.476, 0.094, 0.063, 0.069, 2.0, 0.018),
           (1.493, 0.068, 0.059, 0.063, 2.0, 0.019)]
LEG_M = [(0.0, 0.083, 0.088, 0.095), (0.06, 0.088, 0.090, 0.100), (0.14, 0.085, 0.087, 0.090),
         (0.24, 0.078, 0.080, 0.078), (0.34, 0.071, 0.073, 0.068), (0.42, 0.065, 0.068, 0.062),
         (0.455, 0.063, 0.068, 0.060), (0.50, 0.061, 0.064, 0.061), (0.58, 0.062, 0.061, 0.067),
         (0.66, 0.060, 0.059, 0.066), (0.74, 0.058, 0.059, 0.060), (0.80, 0.058, 0.061, 0.058),
         (0.845, 0.062, 0.067, 0.061)]


class Figure:
    """The body of one person, built into a Skin: keeps the tubes so clothes can be laid on them."""

    def __init__(self, sk, sex="m"):
        self.sk = sk
        self.sex = sex
        self.T = {}
        self.fk = dict(brow=1.0, nose=1.0, jaw=1.0, lips=1.0) if sex == "m" else dict(brow=0.45, nose=0.78, jaw=0.75, lips=1.35)

    def fork(self, sk):
        """the same body's surfaces, building into another mesh (hats, hair, gear)"""
        f = Figure(sk, self.sex)
        f.T, f.fk = self.T, self.fk
        f._head = getattr(self, "_head", None)
        return f

    # ---------------------------------------------------------------- torso
    def torso(self, rows=TORSO_M, slot_fn=None, n=22):
        t = Tube([(0, 0, rows[0][0]), (0, 0, rows[-1][0])],
                 [dict(s=z - rows[0][0], hxo=hx, yf=yf, yb=yb, p=p, dy=dy) for z, hx, yf, yb, p, dy in rows])
        self.T["torso"] = t
        z0 = rows[0][0]
        ss_ = [z - z0 for z in zs(rows[0][0], rows[-1][0], 0.034)]
        rings, cs = t.rings(ss_, n, phase=-TAU / 4)          # start at the front so the seam runs down the front
        slots = [slot_fn((cs[i].z + cs[i + 1].z) / 2) for i in range(len(cs) - 1)] if slot_fn else None
        self.sk.loft(rings, cs, "shirt", w_torso, cap0=True, cap1=True, slots=slots)
        return t

    def tpt(self, z, a, off=0.0):
        """torso surface point at height z, angle a (0 = left side, pi/2 = back, pi = right, 3pi/2 = front)"""
        t = self.T["torso"]
        return t.point(z - t.spine[0].z, a, off)

    # ---------------------------------------------------------------- neck
    def neck(self, slot="skin", k=1.0):
        t = Tube([(0, 0.024, 1.43), (0, 0.006, 1.61)],
                 [dict(s=0.0, hxo=0.066 * k, yf=0.06 * k, yb=0.066 * k), dict(s=0.08, hxo=0.062 * k, yf=0.058 * k, yb=0.062 * k),
                  dict(s=0.18, hxo=0.058 * k, yf=0.054 * k, yb=0.06 * k)])
        self.T["neck"] = t
        rings, cs = t.rings([0.0, 0.04, 0.08, 0.12, 0.15, 0.18], 14)
        self.sk.loft(rings, cs, slot, w_neck)

    # ---------------------------------------------------------------- legs and boots
    def legs(self, slot="suit", rows=LEG_M, n=13, hem=0.845, k=1.0):
        rows = [(s, hx * k, yf * k, yb * k) for s, hx, yf, yb in rows]
        for side, sx in (("L", 1), ("R", -1)):
            sp = [(sx * 0.088, 0.005, 0.96), (sx * 0.097, -0.006, 0.505), (sx * 0.1, 0.02, 0.088)]
            t = Tube(sp, [dict(s=s, hxo=hx, yf=yf, yb=yb) for s, hx, yf, yb in rows], ux_ref=(sx, 0, 0))
            self.T["leg" + side] = t
            sl = [r[0] for r in rows if r[0] <= hem]
            rings, cs = t.rings(sl, n)
            self.sk.loft(rings, cs, slot, w_leg(side))

    def boots(self, slot="boots", sole="spare4", k=1.0, shaft=1.0):
        rows = [(0.080, 0.026, 0.020, 0.070), (0.070, 0.038, 0.012, 0.120), (0.050, 0.045, 0.008, 0.155),
                (0.020, 0.048, 0.008, 0.168), (-0.010, 0.050, 0.008, 0.162), (-0.050, 0.053, 0.008, 0.125),
                (-0.100, 0.055, 0.008, 0.095), (-0.150, 0.055, 0.008, 0.078), (-0.190, 0.051, 0.010, 0.068),
                (-0.215, 0.040, 0.012, 0.058), (-0.228, 0.022, 0.018, 0.045)]
        for side, sx in (("L", 1), ("R", -1)):
            heel, toe = Vector((sx * 0.097, 0.08, 0.07)), Vector((sx * 0.122, -0.228, 0.07))
            fwd = (toe - heel).normalized()
            out = Vector((sx, 0, 0))
            rows_k = [(y, hx * k, zb, zb + (zt - zb) * (shaft if y > -0.06 else 1.0)) for y, hx, zb, zt in rows]
            t = Tube([heel, toe], [dict(s=0.08 - y, hxo=hx, yf=(zt - zb) / 2, yb=(zt - zb) / 2, p=2.8,
                                        dy=(zt + zb) / 2 - 0.07) for y, hx, zb, zt in rows_k],
                     ux_ref=out, uy_ref=(0, 0, 1))
            self.T["boot" + side] = t
            sl = [r[0] for r in [(0.08 - y,) for y, *_ in rows]]
            sl = sorted(set(sl + [0.13, 0.17]))
            sl = [s for s in sl if s <= 0.308]
            rings, cs = t.rings(sl, 10)
            self.sk.loft(rings, cs, slot, w_boot(side), cap0=True, cap1=True)
            # sole and heel: a welted sole proud of the upper, the heel block deeper
            srows = [dict(s=0.0, hxo=0.03 * k, yf=0.016, yb=0.016, p=3.5, dy=-0.054),
                     dict(s=0.012, hxo=0.046 * k, yf=0.018, yb=0.018, p=3.5, dy=-0.052),
                     dict(s=0.075, hxo=0.05 * k, yf=0.018, yb=0.018, p=3.5, dy=-0.052),
                     dict(s=0.095, hxo=0.053 * k, yf=0.012, yb=0.012, p=3.5, dy=-0.058),
                     dict(s=0.18, hxo=0.06 * k, yf=0.012, yb=0.012, p=3.5, dy=-0.058),
                     dict(s=0.27, hxo=0.056 * k, yf=0.012, yb=0.012, p=3.5, dy=-0.057),
                     dict(s=0.296, hxo=0.044 * k, yf=0.012, yb=0.012, p=3.5, dy=-0.056),
                     dict(s=0.311, hxo=0.022 * k, yf=0.01, yb=0.01, p=3.0, dy=-0.055)]
            st = Tube([heel, toe], srows, ux_ref=out, uy_ref=(0, 0, 1))
            rings, cs = st.rings([0.0, 0.012, 0.075, 0.095, 0.18, 0.27, 0.296, 0.311], 10)
            self.sk.loft(rings, cs, sole, w_boot(side), cap0=True, cap1=True)
            # laces: a row of crossed ties on the tongue
            for li in range(3):
                s = 0.10 + li * 0.024
                c = t.point(s, TAU / 4, 0.004)
                a = t.point(s, TAU / 4 - 0.5, 0.003)
                b = t.point(s, TAU / 4 + 0.5, 0.003)
                self._bar(a, c, b, 0.0035, "cord", w_boot(side))

    def _bar(self, a, c, b, r, slot, wfn):
        """a thin round cord through three points"""
        pts = [a, c, b]
        t = Tube(pts, [dict(s=0, hxo=r, yf=r, yb=r)], ux_ref=(0, 0, 1), uy_ref=(1, 0, 0))
        L = t.len[-1]
        rings, cs = t.rings([0.0, L / 2, L], 5)
        self.sk.loft(rings, cs, slot, wfn, cap0=True, cap1=True)

    # ---------------------------------------------------------------- arms and hands
    ARM_SP = [(0.168, 0.02, 1.444), (0.21, 0.04, 1.132), (0.232, 0.0, 0.884)]

    def arms(self, sleeve="shirt", skin="skin", roll=0.30, long=False, k=1.0, cuff=True, hand_k=1.0):
        """shirt sleeves rolled to `roll` metres down the arm (a rolled cuff there), bare forearms below;
        long=True: the sleeve runs to the wrist with a buttoned cuff"""
        for side, sx in (("L", 1), ("R", -1)):
            sp = [Vector((sx * x, y, z)) for x, y, z in self.ARM_SP]
            elbow_s = (sp[1] - sp[0]).length
            wrist_s = elbow_s + (sp[2] - sp[1]).length
            wf = w_arm(side, sp, elbow_s, wrist_s)
            sl_rows = [dict(s=0.0, hxo=0.024, yf=0.024, yb=0.024), dict(s=0.016, hxo=0.042, yf=0.04, yb=0.042),
                       dict(s=0.04, hxo=0.052, yf=0.05, yb=0.053), dict(s=0.075, hxo=0.055, yf=0.052, yb=0.055),
                       dict(s=0.11, hxo=0.054, yf=0.052, yb=0.054), dict(s=0.16, hxo=0.053, yf=0.051, yb=0.053),
                       dict(s=0.22, hxo=0.051, yf=0.05, yb=0.051), dict(s=0.29, hxo=0.049, yf=0.049, yb=0.05),
                       dict(s=0.36, hxo=0.047, yf=0.046, yb=0.046), dict(s=0.45, hxo=0.042, yf=0.04, yb=0.04),
                       dict(s=0.54, hxo=0.036, yf=0.035, yb=0.035), dict(s=wrist_s - 0.012, hxo=0.033, yf=0.034, yb=0.034)]
            for r in sl_rows:
                for q in ("hxo", "yf", "yb"):
                    r[q] *= k
            t = Tube(sp, sl_rows, ux_ref=(sx, 0, 0))
            self.T["sleeve" + side] = t
            end = wrist_s - 0.012 if long else roll
            sl = [0.0, 0.016, 0.04] + [s for s in [0.075 + 0.04 * i for i in range(30)] if s < end - 0.01] + [end]
            rings, cs = t.rings(sl, 12)
            self.sk.loft(rings, cs, sleeve, wf, cap0=True)
            # bare arm (inside the sleeve from above the roll)
            ar_rows = [dict(s=roll - 0.07, hxo=0.042, yf=0.042, yb=0.044), dict(s=roll - 0.02, hxo=0.041, yf=0.04, yb=0.042),
                       dict(s=elbow_s, hxo=0.038, yf=0.04, yb=0.043), dict(s=elbow_s + 0.035, hxo=0.044, yf=0.042, yb=0.04),
                       dict(s=elbow_s + 0.085, hxo=0.043, yf=0.038, yb=0.037),
                       dict(s=elbow_s + 0.145, hxo=0.037, yf=0.032, yb=0.031),
                       dict(s=elbow_s + 0.195, hxo=0.03, yf=0.028, yb=0.027),
                       dict(s=wrist_s - 0.012, hxo=0.023, yf=0.029, yb=0.028), dict(s=wrist_s + 0.01, hxo=0.021, yf=0.03, yb=0.028)]
            for r in ar_rows:
                for q in ("hxo", "yf", "yb"):
                    r[q] *= k
            ta = Tube(sp, ar_rows, ux_ref=(sx, 0, 0))
            self.T["arm" + side] = ta
            if long:
                cuff = [dict(s=wrist_s - 0.07, hxo=0.036, yf=0.037, yb=0.037), dict(s=wrist_s - 0.005, hxo=0.033, yf=0.035, yb=0.035)]
                tc = Tube(sp, cuff, ux_ref=(sx, 0, 0))
                rings, cs = tc.rings([wrist_s - 0.07, wrist_s - 0.064, wrist_s - 0.012, wrist_s - 0.006], 12, scale=1.0)
                self.sk.loft(rings, cs, sleeve, wf, cap1=True)
                rings, cs = ta.rings([wrist_s - 0.03, wrist_s - 0.012, wrist_s + 0.01], 10)
                self.sk.loft(rings, cs, skin, wf)
            else:
                sl = [roll - 0.07] + [s for s in [roll - 0.045 + 0.04 * i for i in range(20)] if s < wrist_s - 0.005] + [wrist_s + 0.01]
                rings, cs = ta.rings(sl, 10)
                self.sk.loft(rings, cs, skin, wf)
                # the rolled cuff: a fat roll of cloth round the sleeve's end
                r0 = t.sec(roll)
                kk = [(roll - 0.012, 1.0), (roll - 0.008, 1.13), (roll + 0.01, 1.16), (roll + 0.022, 1.08), (roll + 0.027, 0.9)]
                if not cuff:   # a plain hem turned in
                    kk = [(roll - 0.004, 1.0), (roll, 1.02), (roll + 0.002, 0.93)]
                rr, cc = [], []
                for s, f in kk:
                    c, ux, uy, _ = t.frame(s)
                    rr.append(section(c, ux, uy, 12, r0["hxo"] * f, r0["hxi"] * f, r0["yf"] * f, r0["yb"] * f))
                    cc.append(c)
                self.sk.loft(rr, cc, sleeve, wf)
            self.hand(side, sx, sp[2], skin, size=hand_k)

    def hand(self, side, sx, wrist, slot, size=1.0):
        """a relaxed hand, palm to the thigh, fingers a little curled"""
        k = size
        w = Vector(wrist)
        wf = w_hand(side, w.z)
        palm = Tube([w, w + Vector((sx * 0.004, -0.004, -0.094 * k))],
                    [dict(s=0.0, hxo=0.021 * k, yf=0.029 * k, yb=0.028 * k), dict(s=0.02 * k, hxo=0.018 * k, yf=0.036 * k, yb=0.032 * k),
                     dict(s=0.05 * k, hxo=0.0165 * k, yf=0.042 * k, yb=0.036 * k, dx=0.002 * k),
                     dict(s=0.075 * k, hxo=0.0145 * k, yf=0.043 * k, yb=0.038 * k, dx=0.002 * k),
                     dict(s=0.094 * k, hxo=0.012 * k, yf=0.04 * k, yb=0.036 * k)], ux_ref=(sx, 0, 0))
        rings, cs = palm.rings([0.0, 0.02 * k, 0.05 * k, 0.075 * k, 0.094 * k], 10)
        self.sk.loft(rings, cs, slot, wf, cap1=True)
        kn = w + Vector((sx * 0.004, -0.004, -0.088 * k))
        for y, L, r in ((-0.0265, 0.072, 0.0105), (-0.0085, 0.080, 0.011), (0.009, 0.075, 0.0104), (0.0255, 0.058, 0.0092)):
            p = kn + Vector((sx * 0.001, y * k, 0.0))
            pts, a = [p], 0.0
            for seg, bend in ((0.45, 0.22), (0.3, 0.4), (0.25, 0.35)):
                a += bend
                d = Vector((-sx * math.sin(a), 0.0, -math.cos(a)))
                p = p + d * (L * seg * k)
                pts.append(p)
            ft = Tube(pts, [dict(s=0.0, hxo=r * k, yf=r * k, yb=r * k), dict(s=L * k * 0.7, hxo=r * 0.88 * k, yf=r * 0.85 * k, yb=r * 0.85 * k),
                            dict(s=L * k, hxo=r * 0.75 * k, yf=r * 0.72 * k, yb=r * 0.72 * k)], ux_ref=(sx, 0, 0))
            Lr = ft.len[-1]
            rings, cs = ft.rings([0.0, Lr * 0.45, Lr * 0.75, Lr], 6)
            self.sk.loft(rings, cs, slot, wf, cap1=True)
        tb = w + Vector((-sx * 0.006, -0.03 * k, -0.025 * k))
        d1 = Vector((-sx * 0.28, -0.42, -0.86)).normalized()
        d2 = Vector((-sx * 0.42, -0.2, -0.88)).normalized()
        pts = [tb, tb + d1 * 0.035 * k, tb + d1 * 0.035 * k + d2 * 0.035 * k]
        ft = Tube(pts, [dict(s=0.0, hxo=0.013 * k, yf=0.013 * k, yb=0.013 * k), dict(s=0.04 * k, hxo=0.0105 * k, yf=0.0095 * k, yb=0.0095 * k),
                        dict(s=0.07 * k, hxo=0.0085 * k, yf=0.008 * k, yb=0.008 * k)], ux_ref=(sx, 0, 0))
        Lr = ft.len[-1]
        rings, cs = ft.rings([0.0, Lr * 0.5, Lr], 6)
        self.sk.loft(rings, cs, slot, wf, cap1=True)

    # ---------------------------------------------------------------- head
    HEAD_C = Vector((0.0, -0.008, 1.662))
    # (z above the head's centre, half width, front, back, squareness, centre y)
    HEAD_M = [(0.112, 0.014, 0.016, 0.018, 2.0, 0.0), (0.106, 0.042, 0.050, 0.056, 2.0, 0.0),
              (0.096, 0.060, 0.071, 0.077, 2.0, 0.0), (0.080, 0.071, 0.087, 0.093, 2.1, 0.0),
              (0.060, 0.075, 0.095, 0.100, 2.2, 0.0), (0.040, 0.077, 0.100, 0.103, 2.3, 0.0),
              (0.024, 0.077, 0.103, 0.104, 2.3, 0.0), (0.008, 0.077, 0.101, 0.103, 2.3, 0.0),
              (-0.010, 0.075, 0.100, 0.099, 2.3, 0.0), (-0.030, 0.071, 0.099, 0.093, 2.3, 0.0),
              (-0.050, 0.066, 0.098, 0.082, 2.4, 0.0), (-0.066, 0.059, 0.096, 0.062, 2.4, 0.0),
              (-0.080, 0.049, 0.094, 0.042, 2.4, 0.0), (-0.093, 0.036, 0.089, 0.022, 2.4, 0.0),
              (-0.104, 0.024, 0.078, 0.004, 2.3, 0.0), (-0.111, 0.012, 0.058, -0.004, 2.2, 0.0)]

    def head_tube(self, rows=None, scale=1.0):
        rows = rows or self.HEAD_M
        c = self.HEAD_C
        return Tube([c + Vector((0, 0, rows[-1][0] * scale)), c + Vector((0, 0, rows[0][0] * scale))],
                    [dict(s=(z - rows[-1][0]) * scale, hxo=hx * scale, yf=yf * scale, yb=yb * scale, p=p, dy=dy)
                     for z, hx, yf, yb, p, dy in reversed(rows)])

    def face_bumps(self, x, z, ax):
        """sculpt of the face: displacement (metres, outward) at x, z relative to the head's centre"""
        g = lambda cx, cz, sx, sz, a: a * math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
        d = 0.0
        for s in (-1, 1):
            d += g(s * 0.03, 0.03, 0.022, 0.009, 0.004 * self.fk["brow"])   # brow ridge
            d += g(s * 0.032, 0.0115, 0.021, 0.0085, -0.0155)   # eye socket
            d += g(s * 0.05, -0.012, 0.018, 0.016, 0.006)      # cheekbone
            d += g(s * 0.068, 0.035, 0.012, 0.02, -0.004)      # temple
            d += g(s * 0.014, -0.036, 0.008, 0.007, 0.006)     # nostril wing
            d += g(s * 0.03, -0.05, 0.012, 0.02, -0.0025)      # nasolabial hollow
        d += g(0.0, 0.028, 0.012, 0.012, 0.002)                 # glabella
        # nose: a ridge from the bridge to the tip, then under to the lip
        zs_ = [0.03, 0.015, 0.0, -0.015, -0.028, -0.036, -0.042, -0.048]
        hs = [0.002, 0.006, 0.010, 0.016, 0.022, 0.019, 0.010, 0.002]
        ws = [0.006, 0.0065, 0.007, 0.008, 0.0105, 0.012, 0.011, 0.01]
        if zs_[-1] < z < zs_[0]:
            i = max(k for k in range(len(zs_) - 1) if zs_[k] >= z)
            t = (zs_[i] - z) / (zs_[i] - zs_[i + 1])
            t = t * t * (3 - 2 * t)
            h, w = lerp(hs[i], hs[i + 1], t), lerp(ws[i], ws[i + 1], t)
            d += h * math.exp(-(x / w) ** 2) * self.fk["nose"]
        d += g(0.0, -0.056, 0.02, 0.0065, 0.0035 * self.fk["lips"])   # upper lip
        d += g(0.0, -0.0625, 0.024, 0.0028, -0.0035)            # the line of the mouth
        d += g(0.0, -0.069, 0.018, 0.006, 0.0035 * self.fk["lips"])   # lower lip
        d += g(0.0, -0.079, 0.016, 0.004, -0.002)               # under the lip
        d += g(0.0, -0.093, 0.02, 0.012, 0.007 * self.fk["jaw"])     # chin
        return d * ax

    def head_pt(self, z, a, off=0.0, tube=None):
        """head surface point: z above the head's centre, angle a (3pi/2 = the front of the face)"""
        t = tube or self._head

        def base(z, a):
            s = z - t.spine[0].z + self.HEAD_C.z
            p = t.point(s, a, 0.0)
            q = p - self.HEAD_C
            front = ss(-0.045, -0.085, q.y)
            if front > 0:
                n0 = t.point(s, a, 0.001) - p
                n0 = n0.normalized() if n0.length > 0 else Vector((0, -1, 0))
                p = p + n0 * self.face_bumps(q.x, q.z, front)
            return p
        p = base(z, a)
        if not off:
            return p
        e = 0.0015
        top = t.spine[-1].z - self.HEAD_C.z
        za, zb = min(z + e, top), max(z - e, t.spine[0].z - self.HEAD_C.z)
        nrm = (base(z, a + 0.01) - base(z, a - 0.01)).cross(base(za, a) - base(zb, a))
        if nrm.length < 1e-9 or z > top - 0.002:
            nrm = Vector((0, 0, 1))
        nrm.normalize()
        if nrm.dot(p - self.HEAD_C) < 0:
            nrm = -nrm
        return p + nrm * off

    def head(self, slot="skin", n=32, nose=1.0):
        t = self._head = self.head_tube()
        self.nose_k = nose
        # angles packed towards the face: 3pi/2 +- pi * |u|^1.45
        angs = []
        for k in range(n):
            u = -1 + 2 * k / n
            angs.append(1.5 * math.pi + math.copysign(abs(u) ** 1.45, u) * math.pi)
        zlist = sorted(set([z for z, *_ in self.HEAD_M if z > 0.07 or z < -0.1] + [0.07 - 0.0072 * i for i in range(25)]), reverse=True)
        zlist = [z for z in zlist if -0.111 <= z <= 0.112]
        rings, cs = [], []
        for z in zlist:
            rings.append([self.head_pt(z, a) for a in angs])
            cs.append(self.HEAD_C + Vector((0, 0, z)))
        C = self.HEAD_C

        def tint(co):
            # lips a little redder and darker than the skin round them, whatever the skin tone; a shade in the
            # eye sockets and under the brows; a little colour in the cheeks
            q = co - C
            if q.y > -0.05:
                return (1.0, 1.0, 1.0)
            lip = math.exp(-(q.x / 0.019) ** 6 - ((q.z + 0.0625) / 0.0095) ** 4)
            sock = sum(math.exp(-((q.x - s * 0.032) / 0.02) ** 2 - ((q.z - 0.012) / 0.012) ** 2) for s in (-1, 1))
            chk = sum(math.exp(-((q.x - s * 0.045) / 0.02) ** 2 - ((q.z + 0.025) / 0.018) ** 2) for s in (-1, 1))
            r = 1.0 - 0.1 * lip - 0.1 * sock
            g = 1.0 - 0.3 * lip - 0.14 * sock - 0.06 * chk
            b = 1.0 - 0.27 * lip - 0.12 * sock - 0.06 * chk
            return (r, g, b)
        self.sk.loft(rings, cs, slot, w_head, cap0=True, cap1=True, tint=tint)
        self.eyes()
        self.ears(slot)

    def eyes(self, white="spare2", iris="eyes", lid="skin", brow="hair"):
        C = self.HEAD_C
        for s in (-1, 1):
            ex, ez = s * 0.0315, 0.0115
            surf = self.head_pt(ez, self._ang(ex, ez), 0.0)
            r = 0.0122
            c = Vector((C.x + ex, surf.y + r - 0.0062, C.z + ez))
            sph = bmesh.new()
            bmesh.ops.create_uvsphere(sph, u_segments=10, v_segments=7, radius=r)
            vm = {}
            for v in sph.verts:
                vm[v] = self.sk.v(c + v.co, w_head(c))
            for f in sph.faces:
                ctr = sum((v.co for v in f.verts), Vector()) / len(f.verts)
                slot = iris if ctr.normalized().y < -0.84 else white
                self.sk.face([vm[v] for v in f.verts], slot, inside=c)
            sph.free()
            # upper lid: a hood of skin over the top of the ball
            lidr = r * 1.08
            rings, cs = [], []
            for k in range(4):
                el = math.radians(12 + k * 24)
                ring = []
                for j in range(7):
                    az = math.radians(-66 + j * 22)
                    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
                    ring.append(c + d * lidr)
                rings.append(ring)
                cs.append(c + Vector((0, 0, 0)))
            self.sk.loft(rings, cs, lid, w_head, closed=False)
            # brow: a band of hair along the ridge
            path = [(ez + 0.0165, self._ang(s * 0.011, ez + 0.0165)), (ez + 0.0205, self._ang(s * 0.025, ez + 0.0205)),
                    (ez + 0.0195, self._ang(s * 0.04, ez + 0.0195)), (ez + 0.0135, self._ang(s * 0.052, ez + 0.0135))]
            pts, rim = strip_on(lambda z, a, off: self.head_pt(z, a, off), path, 0.0042, 0.0013, n_w=1)
            self.sk.grid(pts, brow, w_head, inside=C, rim=rim)

    def _ang(self, x, z):
        """the ring angle whose surface point at height z lies at x on the face"""
        lo, hi = math.pi * 1.5 - 1.4, math.pi * 1.5 + 1.4
        for _ in range(40):
            mid = (lo + hi) / 2
            px = self.head_pt(z, mid).x - self.HEAD_C.x
            if px > x:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2

    def ears(self, slot="skin"):
        C = self.HEAD_C
        for s in (-1, 1):
            c = C + Vector((s * 0.071, 0.012, 0.0))
            sph = bmesh.new()
            bmesh.ops.create_uvsphere(sph, u_segments=9, v_segments=7, radius=1.0)
            vm = {}
            for v in sph.verts:
                x, y, z = v.co
                # a shallow cup: thin across, the outer face dished in (the concha)
                xx = x * 0.01 + s * 0.006
                if x * s > 0:
                    xx -= s * 0.005 * max(0.0, 1 - (y * y + z * z) * 1.6)
                q = Vector((xx, y * 0.019, z * 0.029))
                # tilt the top back
                q = Vector((q.x, q.y + q.z * 0.25, q.z))
                vm[v] = self.sk.v(c + q, w_head(c))
            for f in sph.faces:
                self.sk.face([vm[v] for v in f.verts], slot, inside=c + Vector((s * 0.006, 0, 0)))
            sph.free()

    # ---------------------------------------------------------------- helpers for clothes
    def ang_x(self, tube, s, x, back=False):
        """angle on a tube's front (or back) half whose surface point lies at x"""
        lo, hi = (math.pi, TAU) if not back else (0.0, math.pi)
        for _ in range(36):
            mid = (lo + hi) / 2
            px = tube.point(s, mid).x
            if (px < x) != back:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def F(self, z, x):
        t = self.T["torso"]
        return self.ang_x(t, z - t.spine[0].z, x)

    def B(self, z, x):
        t = self.T["torso"]
        return self.ang_x(t, z - t.spine[0].z, x, back=True) + TAU

    def stud(self, p, nrm, w, h, d, slot, wfn=None, up=(0, 0, 1)):
        """a small block (buckle, button, badge) standing on a surface at p, facing nrm"""
        n = Vector(nrm).normalized()
        u = Vector(up)
        u = (u - n * n.dot(u)).normalized()
        sd = u.cross(n)
        p = Vector(p)
        vs = []
        wts = wfn(p) if wfn else self.sk.nearest_weights(p)
        for k in (0, 1):
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                vs.append(self.sk.v(p + n * (d * k) + sd * (a * w / 2) + u * (b * h / 2), wts))
        c = p + n * (d / 2)
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.sk.face([vs[i] for i in f], slot, inside=c, smooth=False)

    def tnorm(self, z, a):
        return (self.tpt(z, a, 0.01) - self.tpt(z, a, 0.0)).normalized()

    # ---------------------------------------------------------------- bib-and-brace overalls
    def overalls(self, suit="suit", metal="metal", pocket=True):
        sk = self.sk
        z0, z1 = 1.045, 1.335
        t = self.T["torso"]
        ins = lambda z: Vector((0, 0.0, z))
        rows = [z0 + (z1 - z0) * i / 7 for i in range(8)]
        wz = lambda z: lerp(0.152, 0.104, (z - z0) / (z1 - z0))
        pts, rim = [], []
        for z in rows:
            xs = [lerp(-wz(z), wz(z), j / 8) for j in range(9)]
            pts.append([self.tpt(z, self.F(z, x), 0.006) for x in xs])
            rim.append([self.tpt(z, self.F(z, x), 0.0008) for x in xs])
        sk.grid(pts, suit, w_torso, inside=lambda i, j: ins(rows[i]), rim=rim)
        if pocket:
            pz = [1.18 + 0.1 * i / 3 for i in range(4)]
            pts = [[self.tpt(z, self.F(z, x), 0.0095) for x in (-0.06, -0.02, 0.02, 0.06)] for z in pz]
            rim = [[self.tpt(z, self.F(z, x), 0.0062) for x in (-0.06, -0.02, 0.02, 0.06)] for z in pz]
            sk.grid(pts, suit, w_torso, inside=lambda i, j: ins(pz[i]), rim=rim)
            # a pencil in the pocket
            p0 = self.tpt(1.27, self.F(1.27, 0.035), 0.012)
            self.stud(p0 + Vector((0, 0, 0.03)), self.tnorm(1.27, self.F(1.27, 0.035)), 0.007, 0.065, 0.005, "tool", w_torso)
        # back panel, up to the small of the back
        bz = [1.04 + 0.11 * i / 3 for i in range(4)]
        pts = [[self.tpt(z, self.B(z, x), 0.005) for x in [lerp(0.13, -0.13, j / 8) for j in range(9)]] for z in bz]
        rim = [[self.tpt(z, self.B(z, x), 0.0008) for x in [lerp(0.13, -0.13, j / 8) for j in range(9)]] for z in bz]
        sk.grid(pts, suit, w_torso, inside=lambda i, j: ins(bz[i]), rim=rim)
        # braces: over the shoulders and crossed at the back
        for sx, off in ((1, 0.0042), (-1, 0.0056)):
            path = []
            for z, x in ((1.335, 0.09), (1.375, 0.098), (1.41, 0.104), (1.436, 0.107)):
                path.append((z, self.F(z, sx * x)))
            top = TAU if sx > 0 else math.pi
            for z, da in ((1.452, -0.62), (1.462, -0.2), (1.462, 0.22), (1.452, 0.62)):
                path.append((z, top + sx * da))
            for z, x in ((1.43, 0.104), (1.39, 0.09), (1.33, 0.062), (1.26, 0.024), (1.2, -0.02), (1.15, -0.062)):
                b = self.B(z, sx * x)
                path.append((z, b if sx > 0 else b - TAU))
            tp = lambda z, a, o: self.tpt(z, a, o)
            pts, rim = strip_on(tp, path, 0.034, off, n_w=1)
            sk.grid(pts, suit, w_torso, inside=Vector((0, 0.01, 1.35)), rim=rim)
            # buckle on the bib, a button on the back panel
            a = self.F(1.346, sx * 0.09)
            self.stud(self.tpt(1.346, a, 0.0085), self.tnorm(1.346, a), 0.04, 0.026, 0.004, metal, w_torso)
            b = self.B(1.14, -sx * 0.066)
            self.stud(self.tpt(1.14, b, 0.006), self.tnorm(1.14, b), 0.016, 0.016, 0.004, metal, w_torso)
            # side opening buttons at the hip
            for z in (0.995, 1.03):
                a = 0.0 if sx > 0 else math.pi
                self.stud(self.tpt(z, a, 0.004), self.tnorm(z, a), 0.016, 0.016, 0.004, metal, w_torso)

    def shirt_top(self, shirt="shirt", skin="skin", button="metal", open_neck=True):
        """open neck: a V of skin, the collar stand and its two points, one button above the bib.
        open_neck=False: buttoned to the throat for a tie (the stand closes, no skin, no button)"""
        sk = self.sk
        if open_neck:
            vz = [1.428 + 0.07 * i / 4 for i in range(5)]
            pts = [[self.tpt(z, self.F(z, x), 0.0012) for x in [lerp(-1, 1, j / 2) * (z - 1.428) * 0.72 for j in range(3)]] for z in vz]
            sk.grid(pts, skin, w_torso, inside=Vector((0, 0.0, 1.45)))
        n = self.T["neck"]
        gap = 0.34 if open_neck else 0.06
        a0, a1 = 1.5 * math.pi + gap, 1.5 * math.pi - gap + TAU
        ang = [lerp(a0, a1, j / 18) for j in range(19)]
        st = [0.025, 0.055, 0.08] if open_neck else [0.03, 0.068, 0.096]
        offs = [0.006, 0.009, 0.011]
        pts = [[n.point(s, a, o) for a in ang] for s, o in zip(st, offs)]
        rim = [[n.point(s, a, 0.0) for a in ang] for s in st]
        sk.grid(pts, shirt, w_neck, inside=lambda i, j: n.centre(st[i]), rim=rim)
        for sx in (-1, 1):
            top = [self.tpt(1.488, self.F(1.488, sx * x), 0.0075) for x in (0.02, 0.046, 0.074)]
            bot = [self.tpt(1.432, self.F(1.432, sx * x), 0.0075) for x in (0.026, 0.032, 0.04)]
            rt = [self.tpt(1.488, self.F(1.488, sx * x), 0.001) for x in (0.02, 0.046, 0.074)]
            rb = [self.tpt(1.432, self.F(1.432, sx * x), 0.001) for x in (0.026, 0.032, 0.04)]
            sk.grid([top, bot], shirt, w_torso, inside=Vector((0, 0, 1.46)), rim=[rt, rb])
        if open_neck:
            a = self.F(1.39, 0.0)
            self.stud(self.tpt(1.39, a, 0.0), self.tnorm(1.39, a), 0.009, 0.009, 0.003, button, w_torso)

    # ---------------------------------------------------------------- hair
    HAIR_SHORT = [(0, 0.064), (20, 0.066), (38, 0.064), (52, 0.056), (60, 0.04), (66, 0.0), (72, -0.02), (79, -0.02),
                  (84, 0.0), (89, 0.034), (101, 0.034), (109, 0.008), (116, -0.03), (130, -0.054), (150, -0.068), (180, -0.072)]

    def hair(self, line=None, thick=(0.013, 0.008, 0.01), slot="hair", n=28, m=8, part=None):
        """a cap of hair over the scalp down to a hairline (deg from the front, z), tapered to nothing at its
        edge so it meets the skin with no step"""
        line = line or self.HAIR_SHORT
        hl = lambda d: next(lerp(z0, z1, (d - d0) / (d1 - d0)) for (d0, z0), (d1, z1) in zip(line, line[1:]) if d0 <= d <= d1)
        C = self.HEAD_C
        rings, cs = [], []
        angs = [1.5 * math.pi + TAU * k / n for k in range(n)]
        for i in range(m + 1):
            ring = []
            for a in angs:
                phi = math.degrees((a - 1.5 * math.pi + math.pi) % TAU - math.pi)
                d = abs(phi)
                zl = hl(d)
                z = lerp(0.1112, zl, (i / m) ** 0.8)
                base = lerp(thick[0], thick[1], ss(30, 80, d)) if d < 100 else lerp(thick[1], thick[2], ss(100, 140, d))
                if part is not None:
                    base += 0.003 * math.exp(-((phi - part) / 25) ** 2) * ss(0.05, 0.09, z)
                off = base * ss(zl, zl + 0.016, z) + 0.0012 + 0.004 * ss(0.085, 0.104, z)
                ring.append(self.head_pt(z, a, off))
            rings.append(ring)
            cs.append(C + Vector((0, 0.0, lerp(0.07, 0.0, i / m))))

        def tint(co):
            q = co - C
            phi = math.atan2(q.x, -q.y)
            return tuple([0.9 + 0.1 * math.sin(phi * 38 + q.z * 70)] * 3)
        self.sk.loft(rings, cs, slot, w_head, cap0=True, tint=tint)


# --------------------------------------------------------------------------------------------------- rig
def make_rig(name):
    arm = bpy.data.armatures.new(f"{name}_rig")
    ob = bpy.data.objects.new(f"{name}_rig", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for bn, (h, t, par) in BONES.items():
        b = arm.edit_bones.new(bn)
        b.head, b.tail = h, t
        d = Vector(t) - Vector(h)
        b.align_roll(Vector((0, 0, 1)) if abs(d.normalized().y) > 0.7 else Vector((0, -1, 0)))
        if par:
            b.parent = eb[par]
            b.use_connect = False
        b.use_deform = bn != "root"
        eb[bn] = b
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob


def _quat(pb, rx, ry, rz, under=None):
    """a rotation given about the armature's own axes (X left, Y back, Z up), applied in the bone's rest
    frame, as the bone's local quaternion: first rz, then ry, then rx. under: the parent's own rotation, taken
    back out, so the rotation given is the bone's whole turn in the armature (a thigh that keeps its line while the
    hips roll and turn above it)"""
    from mathutils import Euler
    R = Euler((rx, ry, rz), "ZYX").to_matrix()     # twist about the bone first, then out/in, then fore/aft
    if under is not None:
        R = Euler(under, "ZYX").to_matrix().inverted() @ R
    M = pb.bone.matrix_local.to_3x3()
    return (M.inverted() @ R @ M).to_quaternion()


def pose(rig, spec):
    """spec: {bone or bare name: (rx, ry, rz) or dict(r=(rx, ry, rz), loc=(x, y, z))}. A bare name ('thigh')
    poses both sides, the right as the left's mirror image; 'thigh.R' overrides one side."""
    full = {}
    for k, v in spec.items():
        v = v if isinstance(v, dict) else {"r": v}
        if k in BONES:
            full[k] = v
        else:
            for sd in ("L", "R"):
                full.setdefault(f"{k}.{sd}", v)
    hips_r = full.get("hips", {}).get("r", (0, 0, 0))
    for pb in rig.pose.bones:
        v = full.get(pb.name, {})
        rx, ry, rz = v.get("r", (0, 0, 0))
        if pb.name.endswith(".R"):
            ry, rz = -ry, -rz
        pb.rotation_quaternion = _quat(pb, rx, ry, rz, hips_r if v.get("abs") else None)
        loc = v.get("loc")
        if loc:
            M = pb.bone.matrix_local.to_3x3()
            pb.location = M.inverted() @ Vector(loc)
        else:
            pb.location = (0, 0, 0)


def key(rig, frame):
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if pb.name == "hips":
            pb.keyframe_insert("location", frame=frame)


def fcurves(act):
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


GROUND = None   # build() sets it: the lowest point of the posed body (z), for the grounding pass
GROUNDED = []


def grounded(rig, spec, air=False):
    """build 0.54: the same pose with the hips raised or lowered so the lowest point of the body (the real mesh,
    boots and all) is on the floor, not through it and not above it. air: only lifted out of the floor (a jump,
    a run's flight)."""
    pose(rig, spec)
    low = GROUND()
    if air:
        low = min(low, 0.0)
    GROUNDED.append(-low)
    if abs(low) < 2e-4:
        return spec
    h = spec.get("hips", {})
    h = h if isinstance(h, dict) else {"r": h}
    x, y, z = h.get("loc", (0.0, 0.0, 0.0))
    return merge(spec, {"hips": dict(r=h.get("r", (0.0, 0.0, 0.0)), loc=(x, y, z - low))})


def clip(rig, name, keys, loop=True, fps=30, ground=True, air=()):
    """keys: [(seconds, spec)]; a loop repeats its first pose one step after the last. ground: every key is put on
    the floor by the body's lowest point (air: these keys only lifted out of it; True for all)"""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    if ground and GROUND is not None:
        keys = [(t, grounded(rig, spec, air is True or i in air)) for i, (t, spec) in enumerate(keys)]
        print(f"[iv] ground {name}: moved {min(GROUNDED):+.3f}..{max(GROUNDED):+.3f} m", flush=True)
        GROUNDED.clear()
    if loop:
        step = keys[1][0] - keys[0][0]
        keys = keys + [(keys[-1][0] + step, keys[0][1])]
    prev = {}
    for t, spec in keys:
        pose(rig, spec)
        # keep quaternions on one hemisphere so interpolation never takes the long way round
        for pb in rig.pose.bones:
            q = pb.rotation_quaternion
            if pb.name in prev and prev[pb.name].dot(q) < 0:
                pb.rotation_quaternion = -q
            prev[pb.name] = pb.rotation_quaternion.copy()
        key(rig, round(t * fps))
    for fc in fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    if ground and GROUND is not None:
        n = settle(rig, act, round(keys[0][0] * fps), round(keys[-1][0] * fps))
        if n:
            print(f"[iv] settle {name}: {n} in-between frames lifted out of the floor", flush=True)
    return act


def settle(rig, act, f0, f1):
    """build 0.54: the frames between the keys as Blender eases them (and the game plays them, frame by frame): one
    that would put a foot through the floor gets a hips key of its own, raised out of it"""
    pb = rig.pose.bones["hips"]
    up = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0.0, 0.0, 1.0))
    curves = [fc for fc in fcurves(act) if fc.data_path == 'pose.bones["hips"].location']
    sc = bpy.context.scene
    n = 0
    for _ in range(3):
        moved = 0
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            low = GROUND()
            if low < -0.001:
                for fc in curves:
                    kp = fc.keyframe_points.insert(f, fc.evaluate(f) - low * up[fc.array_index])
                    kp.interpolation = "BEZIER"
                moved += 1
        n += moved
        if not moved:
            break
    sc.frame_set(f0)
    return n


# ------------------------------------------------------------------------------------------------- clips
# Angles are radians about the armature's axes (X to the left, Y back, Z up) in each bone's own frame, given
# for the left side; the right is mirrored. Reading them: a hanging limb swings forward with -rx and out with
# -ry; a knee bends with +rx, an elbow with -rx; the spine, neck and head bend forward with +rx and turn to the
# person's left with +rz; a foot points its toes down with +rx; a shoulder shrugs with -ry.
D = math.radians


def _foot_low(hip, knee, ankle):
    """lowest point of a foot below the hip joint (negative), sagittal plane, the rig's angles in degrees: the rig's
    own legs and the boot's own sole (gait_hd)"""
    return min(0.0, min(z for _, z in gait_hd.leg_points(hip, knee, hip - knee + ankle)))


def sole_outline(body, rig, side="L"):
    """the boot's sole as built, for the walk to roll on: every point of the body that turns wholly with the foot
    and lies below the ankle, seen from the side (forward, up from the ankle), at rest"""
    pose(rig, {})
    bpy.context.view_layer.update()
    head = rig.matrix_world @ rig.data.bones[f"foot.{side}"].head_local
    g = body.vertex_groups[f"foot.{side}"].index
    mw = body.matrix_world
    pts = []
    for v in body.data.vertices:
        if any(e.group == g and e.weight > 0.99 for e in v.groups):
            q = mw @ v.co
            if q.z < head.z:
                pts.append((-(q.y - head.y), q.z - head.z))
    return pts


def _leg(side, hip, knee, ankle, out=0.0, planted=False):
    """planted: the thigh's angles are its whole turn, whatever the hips do (build 0.54): a foot on the floor stays
    put while the hips roll, turn and sway over it, as the hip joint takes it up in a real stride"""
    th = dict(r=(-D(hip), -out, 0.0), abs=True) if planted else (-D(hip), -out, 0.0)
    return {f"thigh.{side}": th, f"shin.{side}": (D(knee), 0.0, 0.0), f"foot.{side}": (-D(ankle), 0.0, 0.0)}


def _hips(dz, rx=0.0, ry=0.0, rz=0.0, dx=0.0, dy=0.0):
    return {"hips": dict(r=(rx, ry, rz), loc=(dx, dy, dz))}


def merge(*ps):
    out = {}
    for p in ps:
        for k, v in p.items():
            out[k] = v
    return out


def stand(arms=0.1, elbow=0.18, spine=0.02, head=0.0):
    return merge({"spine": (spine, 0, 0), "chest": (0.0, 0, 0), "neck": (0.02, 0, 0), "head": (head, 0, 0),
                  "upper_arm": (0.02, -arms, 0.0), "forearm": (-elbow, 0, 0.0), "hand": (-0.08, 0, 0)},
                 _leg("L", 0, 0, 0, 0.03), _leg("R", 0, 0, 0, 0.03))


# a crate held against the belly, hands flat on its sides near the bottom: the game puts the load where the hands are
# (palms 0.17 m either side of the middle, 0.36 m in front, 1.1 m up: a 0.32 m crate rests on the forearms, its base at 1.0 m)
CARRY = {"upper_arm": (-0.2, 0.05, -0.15), "forearm": (-1.0, 0.0, 0.0), "hand": (0.0, 0.0, -0.15)}


def gait_pose(row, kind="walk"):
    """one frame of a solved gait (gait_hd.cycle): the legs as solved, the hips at the solved height with their
    small roll, turn and sway (the legs take up the sway so the feet stay where they are), and the upper body
    and arms swinging against the legs"""
    ph = row["ph"]
    c = math.cos(TAU * ph)
    sway = (0.012 if kind != "run" else 0.008) * math.sin(TAU * ph)
    k_out = sway / 0.9                                  # the stance leg leans in under the hips as they sway over it
    L, R = row["L"], row["R"]
    roll, yaw = gait_hd.hips_turn(gait_hd.RUN if kind == "run" else gait_hd.WALK, ph)   # the legs were solved for these
    p = merge(_hips(row["dz"], 0.0, roll, yaw, sway),
              _leg("L", L["hip"], L["knee"], L["ankle"], 0.02 - k_out, True), _leg("R", R["hip"], R["knee"], R["ankle"], 0.02 + k_out, True))
    if kind == "run":                                   # leaning into it, arms bent and pumping, the chest turning against the hips
        a = D(26) * math.cos(TAU * (ph - 0.03))            # the hands come forward to the chest, back past the hip
        p = merge(p, {"spine": (0.1, 0.0, 0.04 * c), "chest": (0.05, 0.0, 0.14 * c), "neck": (-0.04, 0.0, -0.06 * c),
                      "head": (-0.1, 0.0, -0.05 * c),
                      "upper_arm.L": (a + 0.02, -0.14, 0.0), "upper_arm.R": (-a + 0.02, -0.14, 0.0),
                      "forearm.L": (-D(72) + max(0.0, -a) * 0.3, 0.0, 0.0), "forearm.R": (-D(72) + max(0.0, a) * 0.3, 0.0, 0.0),
                      "hand": (-0.2, 0.0, 0.1)})
        return p
    p = merge(p, {"spine": (0.05, 0.0, 0.03 * c), "chest": (0.02 if kind != "carry" else -0.06, 0.0, 0.09 * c),
                  "neck": (0.0, 0.0, -0.03 * c), "head": (-0.03, 0.0, -0.02 * c)})
    if kind == "carry":
        return merge(p, {"spine": (-0.04, 0.0, 0.02 * c), **CARRY})
    # the arms swing a little behind the legs; the elbow bends more as the arm comes forward
    a = D(18) * math.cos(TAU * (ph - 0.05))
    fw = (1 - math.cos(TAU * (ph - 0.05))) / 2           # 0 with the left arm back, 1 with it forward
    return merge(p, {"upper_arm.L": (a - 0.03, -0.09, 0.0), "upper_arm.R": (-a - 0.03, -0.09, 0.0),
                     "forearm.L": (-D(14 + 24 * fw), 0.0, 0.0), "forearm.R": (-D(14 + 24 * (1 - fw)), 0.0, 0.0),
                     "hand": (-0.12, 0.0, 0.0)})


def make_clips(rig):
    out = []
    # idle: breathing, a slow weight shift and a look round; the spine barely moves
    def idle(look, br, shift):
        return merge(stand(arms=0.1 + br * 0.015, elbow=0.18 + br * 0.03),
                     _hips(-0.004 * br - 0.006 * abs(shift), 0.0, 0.03 * shift, 0.0, 0.012 * shift),
                     {"spine": (0.02, -0.02 * shift, 0.0), "chest": (-0.012 * br, -0.01 * shift, 0.0),
                      "neck": (0.02, 0.0, look * 0.4), "head": (0.02 * abs(look), 0.0, look * 0.6),
                      "shoulder": (0.0, -0.02 * br, 0.0)},
                     _leg("L", 0, 3 * max(0.0, -shift), 0, 0.03), _leg("R", 0, 3 * max(0.0, shift), 0, 0.03))
    out.append(clip(rig, "idle", [(0.0, idle(0.0, 0.0, 0.0)), (1.0, idle(-0.2, 1.0, 0.4)), (2.0, idle(-0.22, 0.0, 0.6)),
                                  (3.0, idle(0.0, 1.0, 0.0)), (4.0, idle(0.25, 0.0, -0.5)), (5.0, idle(0.22, 1.0, -0.6))]))
    # build 0.54: the walk, the carry and the run are solved frame by frame (gait_hd: the foot in stance planted,
    # the hips at the height the legs allow) and keyed on every frame
    wrows, _, _ = gait_hd.cycle(gait_hd.WALK)
    rrows, _, _ = gait_hd.cycle(gait_hd.RUN)
    out.append(clip(rig, "walk", [(f / gait_hd.FPS, gait_pose(r)) for f, r in enumerate(wrows)]))
    out.append(clip(rig, "carry", [(f / gait_hd.FPS, gait_pose(r, "carry")) for f, r in enumerate(wrows)]))
    out.append(clip(rig, "run", [(f / gait_hd.FPS, gait_pose(r, "run")) for f, r in enumerate(rrows)], air=True))

    # hold: standing still with a load, the arms as in the carry (the game hangs the load on them), both feet down,
    # breathing; the game plays it when a carrier stops (at a stack, a lorry, in a queue) instead of freezing the carry
    def hold(br, shift):
        return merge(stand(), _hips(-0.004 * br - 0.005 * abs(shift), 0.0, 0.02 * shift, 0.0, 0.01 * shift),
                     _leg("L", 0, 3 * max(0.0, -shift), 0, 0.03), _leg("R", 0, 3 * max(0.0, shift), 0, 0.03),
                     {"spine": (-0.04, 0.0, 0.0), "chest": (-0.06 - 0.01 * br, 0.0, 0.0), "neck": (0.02, 0, 0), "head": (-0.02, 0, 0)},
                     CARRY)
    out.append(clip(rig, "hold", [(0.0, hold(0.0, 0.0)), (1.2, hold(1.0, 0.3)), (2.4, hold(0.0, 0.4)), (3.6, hold(1.0, 0.0))]))

    # work: at a bench, bent a little at the waist, both hands busy at 1 m in front
    def work(a):
        return merge(stand(), _hips(-0.012, 0.04), _leg("L", 4, 8, 4, 0.06), _leg("R", 4, 8, 4, 0.06),
                     {"spine": (0.14, 0.0, 0.03 * a), "chest": (0.1, 0.0, 0.04 * a), "neck": (0.12, 0, 0), "head": (0.22, 0, -0.05 * a),
                      "upper_arm.L": (-0.32 - 0.1 * a, -0.12, 0.1), "upper_arm.R": (-0.36 + 0.12 * a, -0.12, 0.1),
                      "forearm.L": (-0.62 + 0.12 * a, 0.0, 0.0), "forearm.R": (-0.58 - 0.14 * a, 0.0, 0.0),
                      "hand": (0.1, 0.0, 0.3)})
    out.append(clip(rig, "work", [(0.0, work(1.0)), (0.35, work(-1.0))]))

    # fix: down on one knee at the machine, a spanner or hammer going in the right hand
    def fix(a):
        return merge(stand(), _hips(-0.41, 0.06, 0.0, 0.1, 0.0, 0.05),
                     _leg("L", 84, 84, 4, 0.12), _leg("R", 4, 96, -40, 0.06),
                     {"spine": (0.24, 0.0, 0.08), "chest": (0.12, 0.0, 0.05), "neck": (0.14, 0, 0), "head": (0.26, 0, -0.1),
                      "upper_arm.R": (-1.1 - 0.35 * a, -0.15, 0.2), "forearm.R": (-0.5 + 0.45 * a, 0.0, 0.0), "hand.R": (0.2 * a, 0, 0),
                      "upper_arm.L": (-0.75, -0.12, 0.1), "forearm.L": (-0.95, 0.0, 0.0)})
    out.append(clip(rig, "fix", [(0.0, fix(1.0)), (0.15, fix(-1.0)), (0.3, fix(1.0))], loop=False))

    # sit: on a 46 cm seat, thighs level, feet flat; a mug comes up now and then
    def sit(look, cup):
        return merge(stand(), _hips(-0.375, -0.06), _leg("L", 83, 77, -6, 0.06), _leg("R", 80, 74, -6, 0.08),
                     {"spine": (-0.02, 0, 0), "chest": (0.02 + cup * 0.04, 0, 0), "neck": (0.04, 0, look * 0.4),
                      "head": (0.03 - cup * 0.15, 0, look * 0.6),
                      "upper_arm.L": (-0.32, -0.08, 0.1), "forearm.L": (-0.95, 0, 0.2), "hand.L": (-0.15, 0, 0),
                      "upper_arm.R": (-0.38 - cup * 0.5, -0.12, 0.15 + cup * 0.2), "forearm.R": (-1.0 - cup * 0.95, 0, 0.3),
                      "hand.R": (-0.2, 0, 0)})
    out.append(clip(rig, "sit", [(0.0, sit(-0.3, 0.0)), (1.5, sit(0.0, 1.0)), (3.0, sit(0.3, 0.0))]))

    # drive: at the wheel of a car or a lorry. The pelvis rolls back on the seat, the thighs rise a little to the
    # knees and the shins reach forward to the pedals, feet tipped onto them; the hip joint sits 0.25 m above the
    # heels, as in a saloon. The root is the cab floor. Hands at ten to two on the wheel, a small correction now and
    # then; the eyes on the road, a glance at the mirror.
    def drive(steer, look):
        hip_w, knee, ankle, tilt = 100, 50, -25, 11.5
        dz = -(0.925 + _foot_low(hip_w, knee, ankle))
        return merge(stand(), _hips(dz, -D(tilt)),
                     _leg("L", hip_w - tilt, knee, ankle, 0.1), _leg("R", hip_w - tilt + 3, knee + 4, ankle, 0.07),
                     {"spine": (0.06, 0, 0), "chest": (0.05, 0, 0), "neck": (0.06, 0, look * 0.4), "head": (0.1, 0, look * 0.6),
                      "upper_arm.L": (-1.0 - 0.07 * steer, 0.21, 0.1), "upper_arm.R": (-1.0 + 0.07 * steer, 0.21, 0.1),
                      "forearm.L": (-0.7 + 0.05 * steer, 0.0, 0.0), "forearm.R": (-0.7 - 0.05 * steer, 0.0, 0.0),
                      "hand": (0.1, 0.0, -0.2)})
    out.append(clip(rig, "drive", [(0.0, drive(0.0, 0.0)), (1.2, drive(1.0, 0.1)), (2.4, drive(-0.6, -0.35)), (3.4, drive(0.0, 0.0))], ground=False))

    # cheer: a crouch, a jump with both arms up, twice
    base = stand()
    crouch = merge(stand(arms=0.15), _hips(-0.1, 0.12), _leg("L", 34, 62, 30, 0.05), _leg("R", 34, 62, 30, 0.05),
                   {"spine": (0.15, 0, 0), "head": (-0.05, 0, 0), "upper_arm": (-0.4, -0.2, 0), "forearm": (-0.9, 0, 0)})
    up = merge(stand(), _hips(0.07, -0.06), _leg("L", -4, 6, -32, 0.06), _leg("R", -4, 6, -32, 0.06),
               {"spine": (-0.08, 0, 0), "chest": (-0.06, 0, 0), "head": (-0.22, 0, 0), "shoulder": (0.0, -0.3, 0.0),
                "upper_arm": (0.12, -2.6, 0.0), "forearm": (-0.2, 0, 0), "hand": (0.0, 0, 0)})
    out.append(clip(rig, "cheer", [(0.0, base), (0.2, crouch), (0.45, up), (0.7, crouch), (0.95, up), (1.3, base)], loop=False, air=(2, 4)))

    # inspect: clipboard up in the left hand, the right hand writing; looks from the board to the job
    def inspect(down, pen):
        return merge(stand(), {"spine": (0.03, 0, 0), "neck": (0.1 * down, 0, (1 - down) * 0.15),
                               "head": (0.25 * down, 0, (1 - down) * 0.15),
                               "upper_arm.L": (-0.42, 0.05, 0.25), "forearm.L": (-1.45, 0.0, 0.35), "hand.L": (-0.5, 0.0, 0.0),
                               "upper_arm.R": (-0.42 - 0.04 * pen, 0.18, -0.2), "forearm.R": (-1.5 - 0.1 * pen, 0.0, -0.3),
                               "hand.R": (0.1, 0, 0)})
    out.append(clip(rig, "inspect", [(0.0, inspect(1, 0)), (0.35, inspect(1, 1)), (0.7, inspect(1, 0)), (1.05, inspect(1, 1)),
                                     (1.6, inspect(0, 0)), (2.4, inspect(0, 0))]))

    # point: an instruction, the right arm out straight, the left hand on the hip
    def point(k):
        return merge(stand(), _hips(-0.005, 0, 0.03, 0.0, 0.01), _leg("R", 0, 0, 0, 0.05), _leg("L", 2, 6, 2, 0.08),
                     {"spine": (0.02, 0, -0.06), "chest": (0.0, 0, -0.06), "head": (-0.03 + 0.03 * k, 0, -0.1),
                      "upper_arm.R": (-1.4 - 0.12 * k, -0.18, 0.0), "forearm.R": (-0.1, 0, 0), "hand.R": (0.1, 0, -0.3),
                      "upper_arm.L": (0.3, -0.62, 0.4), "forearm.L": (-1.6, 0.0, 0.5), "hand.L": (0.3, 0, 0)})
    out.append(clip(rig, "point", [(0.0, point(0)), (0.3, point(1)), (0.6, point(0)), (0.9, point(1))]))

    # 'phone' (taking it easy): weight on one leg, a mug or a cigarette up to the mouth now and then
    def ease(k):
        return merge(stand(), _hips(-0.012, 0.0, -0.06, 0.08, -0.025), _leg("R", -2, 2, 0, 0.02), _leg("L", 8, 16, 6, 0.1),
                     {"spine": (0.0, 0.05, 0.0), "chest": (-0.02, 0.02, 0.0), "neck": (0.0, -0.04, -0.15 + 0.3 * k),
                      "head": (0.06 * k, -0.04, -0.05 + 0.1 * k),
                      "upper_arm.R": (-0.35 - 0.3 * k, -0.22 - 0.1 * k, -0.25 - 0.55 * k), "forearm.R": (-1.1 - 1.2 * k, 0.0, 0.0), "hand.R": (-0.3, 0, 0),
                      "upper_arm.L": (0.15, -0.3, 0.2), "forearm.L": (-1.2, 0, 0.5), "hand.L": (0.2, 0, 0)})
    out.append(clip(rig, "phone", [(0.0, ease(0)), (1.2, ease(1)), (2.4, ease(0.15))]))
    return out


# ------------------------------------------------------------------------------------------- the woman
TORSO_F = [(0.815, 0.10, 0.06, 0.07, 2.2, 0.0), (0.84, 0.156, 0.09, 0.098, 2.3, 0.006),
           (0.88, 0.179, 0.1, 0.116, 2.4, 0.01), (0.93, 0.184, 0.101, 0.121, 2.4, 0.012),
           (0.98, 0.172, 0.099, 0.112, 2.4, 0.008), (1.04, 0.15, 0.096, 0.096, 2.4, 0.0),
           (1.10, 0.145, 0.099, 0.092, 2.4, -0.002), (1.16, 0.15, 0.109, 0.094, 2.4, -0.004),
           (1.22, 0.158, 0.13, 0.098, 2.5, -0.004), (1.28, 0.162, 0.135, 0.102, 2.5, -0.002),
           (1.33, 0.164, 0.118, 0.106, 2.5, 0.0), (1.37, 0.166, 0.103, 0.107, 2.4, 0.004),
           (1.405, 0.163, 0.091, 0.101, 2.3, 0.008), (1.432, 0.152, 0.079, 0.089, 2.2, 0.012),
           (1.455, 0.122, 0.067, 0.075, 2.1, 0.016), (1.476, 0.088, 0.059, 0.065, 2.0, 0.018),
           (1.493, 0.062, 0.055, 0.059, 2.0, 0.019)]


def w_skirt(p):
    """a coat's skirt: follows the thigh on its own side, the hips at the top"""
    side = "L" if p.x >= 0 else "R"
    th = ss(0.93, 0.62, p.z) * ss(-0.02, 0.07, abs(p.x)) * 0.85
    front = ss(0.03, -0.06, p.y)
    th *= 0.55 + 0.45 * front
    return blend(("hips", 1 - th), (f"thigh.{side}", th))


def coat_f(F, coat="suit", blouse="shirt", button="spare2"):
    """1973 wrap-over nylon work coat, knee length, short sleeves, a tie belt and two patch pockets"""
    sk = F.sk
    t = F.T["torso"]
    # skirt of the coat from the waist to below the knee, flared
    rows = [dict(s=0.0, hxo=0.152, yf=0.1, yb=0.1), dict(s=0.08, hxo=0.183, yf=0.106, yb=0.122),
            dict(s=0.16, hxo=0.19, yf=0.112, yb=0.124), dict(s=0.3, hxo=0.198, yf=0.122, yb=0.126),
            dict(s=0.47, hxo=0.208, yf=0.13, yb=0.13), dict(s=0.56, hxo=0.212, yf=0.134, yb=0.132)]
    sk_t = Tube([(0, 0.004, 1.05), (0, 0.008, 0.49)], rows)
    F.T["skirt"] = sk_t
    rings, cs = sk_t.rings([0.0, 0.04, 0.08, 0.12, 0.16, 0.23, 0.3, 0.385, 0.47, 0.53, 0.56], 22, phase=-TAU / 4)
    sk.loft(rings, cs, coat, w_skirt)
    # hem turned inside: a short inner band so the open bottom has thickness
    rings, cs = sk_t.rings([0.56, 0.545], 22, phase=-TAU / 4, scale=0.96)
    sk.loft(rings, cs, coat, w_skirt)
    # tie belt
    for z0, z1, o in ((1.035, 1.072, 0.006),):
        rr, cc = [], []
        for z, k in ((z0, 0.0), (z0 + 0.004, 1.0), (z1 - 0.004, 1.0), (z1, 0.0)):
            s_ = z - t.spine[0].z
            ring = [t.point(s_, a, 0.002 + o * k) for a in [TAU * j / 22 - TAU / 4 for j in range(22)]]
            rr.append(ring)
            cc.append(t.centre(s_))
        sk.loft(rr, cc, coat, w_torso)
    # the wrap's edge down the front, buttons, the pockets
    for z in (1.12, 1.2, 1.28):
        a = F.F(z, -0.03)
        F.stud(F.tpt(z, a, 0.0), F.tnorm(z, a), 0.012, 0.012, 0.004, button, w_torso)
    for sx in (-1, 1):
        a0 = lerp(TAU * 0.75, TAU * (0.75 + sx * 0.14), 1.0)
        pts, rim = [], []
        for i in range(3):
            s_ = 0.07 + 0.11 * i / 2
            pts.append([sk_t.point(s_, lerp(TAU * 0.75 + sx * 0.25, TAU * 0.75 + sx * 0.6, j / 2), 0.005) for j in range(3)])
            rim.append([sk_t.point(s_, lerp(TAU * 0.75 + sx * 0.25, TAU * 0.75 + sx * 0.6, j / 2), 0.0008) for j in range(3)])
        sk.grid(pts, coat, w_skirt, inside=sk_t.centre(0.12), rim=rim)
    # collar: the blouse's collar out over the coat's
    n = F.T["neck"]
    ang = [lerp(1.5 * math.pi + 0.4, 1.5 * math.pi - 0.4 + TAU, j / 18) for j in range(19)]
    st, offs = [0.025, 0.05, 0.07], [0.007, 0.009, 0.01]
    pts = [[n.point(s_, a, o) for a in ang] for s_, o in zip(st, offs)]
    rim = [[n.point(s_, a, 0.0) for a in ang] for s_ in st]
    sk.grid(pts, blouse, w_neck, inside=lambda i, j: n.centre(st[i]), rim=rim)
    vz = [1.415 + 0.075 * i / 4 for i in range(5)]
    pts = [[F.tpt(z, F.F(z, x), 0.0012) for x in [lerp(-1, 1, j / 2) * (z - 1.415) * 0.62 for j in range(3)]] for z in vz]
    sk.grid(pts, "skin", w_torso, inside=Vector((0, 0.0, 1.45)))
    for sx in (-1, 1):   # the coat's lapels
        top = [F.tpt(1.485, F.F(1.485, sx * x), 0.0075) for x in (0.03, 0.055, 0.08)]
        bot = [F.tpt(1.36, F.F(1.36, sx * x), 0.0075) for x in (0.005, 0.012, 0.02)]
        rt = [F.tpt(1.485, F.F(1.485, sx * x), 0.001) for x in (0.03, 0.055, 0.08)]
        rb = [F.tpt(1.36, F.F(1.36, sx * x), 0.001) for x in (0.005, 0.012, 0.02)]
        sk.grid([top, bot], coat, w_torso, inside=Vector((0, 0, 1.42)), rim=[rt, rb])


HAIR_F = [(0, 0.05), (25, 0.054), (45, 0.052), (60, 0.03), (70, 0.0), (80, -0.01), (90, 0.0), (102, 0.0),
          (115, -0.03), (135, -0.06), (160, -0.075), (180, -0.078)]


def hair_pony(F, slot="hair", tie="spare1"):
    """shoulder-length hair drawn back into a pony tail, a soft fringe"""
    F.hair(line=HAIR_F, thick=(0.014, 0.011, 0.014), part=-30)
    C = F.HEAD_C
    base = F.head_pt(0.035, 0.5 * math.pi, 0.016)
    pts = [base, base + Vector((0, 0.04, -0.035)), base + Vector((0, 0.055, -0.11)), base + Vector((0, 0.045, -0.19))]
    t = Tube(pts, [dict(s=0.0, hxo=0.03, yf=0.026, yb=0.028), dict(s=0.05, hxo=0.03, yf=0.028, yb=0.03),
                   dict(s=0.13, hxo=0.026, yf=0.022, yb=0.024), dict(s=0.2, hxo=0.012, yf=0.01, yb=0.01)],
             ux_ref=(1, 0, 0), uy_ref=(0, 0, -1))
    L = t.len[-1]
    rings, cs = t.rings([0.0, L * 0.15, L * 0.35, L * 0.55, L * 0.75, L * 0.92, L], 10)
    wn = lambda p: blend(("head", ss(1.5, 1.62, p.z)), ("neck", 1 - ss(1.5, 1.62, p.z)))
    F.sk.loft(rings, cs, slot, wn, cap1=True)
    rings, cs = t.rings([L * 0.06, L * 0.1], 10, scale=1.12)
    F.sk.loft(rings, cs, tie, wn)


def beard(F, slot="stache", tache=True):
    """a full 1970s beard over the jaw and chin, with its moustache"""
    top = [(0, -0.077), (12, -0.073), (20, -0.064), (28, -0.046), (40, -0.034), (55, -0.026), (68, -0.016), (80, -0.006)]
    hl = lambda d: next(lerp(z0, z1, (d - d0) / (d1 - d0)) for (d0, z0), (d1, z1) in zip(top, top[1:]) if d0 <= d <= d1)
    C = F.HEAD_C
    rows = []
    phis = [lerp(-80, 80, j / 20) for j in range(21)]
    for i in range(7):
        row = []
        for ph in phis:
            zt = hl(abs(ph))
            z = lerp(zt, -0.106, (i / 6) ** 0.9)
            k = ss(zt, zt - 0.012, z)
            off = 0.0012 + k * (0.008 + 0.005 * math.exp(-(ph / 25) ** 2) * ss(-0.07, -0.1, z))
            row.append(F.head_pt(z, 1.5 * math.pi + math.radians(ph), off))
        rows.append(row)
    tint = lambda co: tuple([0.9 + 0.1 * math.sin((co.x * 400) + co.z * 220)] * 3)
    F.sk.grid(rows, slot, w_head, inside=C + Vector((0, 0, -0.04)), tint=tint)
    if tache:
        moustache(F, slot)


def moustache(F, slot="stache", droop=0.012):
    C = F.HEAD_C
    phis = [lerp(-30, 30, j / 12) for j in range(13)]
    rows = []
    for i in range(4):
        row = []
        for ph in phis:
            zt = -0.041
            zb = -0.059 - droop * ss(14, 28, abs(ph)) * 1.4
            z = lerp(zt, zb, i / 3)
            off = 0.0012 + 0.0055 * math.sin(math.pi * min(1.0, max(0.0, i / 3 * 0.9 + 0.1))) * ss(32, 20, abs(ph))
            row.append(F.head_pt(z, 1.5 * math.pi + math.radians(ph), off))
        rows.append(row)
    F.sk.grid(rows, slot, w_head, inside=C)


# ------------------------------------------------------------------------------------------------- hats
def _dome(F, c, rx, ry, rz, zcut, n=22, m=6, slot="hat", tilt=0.0, inner="cord"):
    """an ellipsoidal shell from its crown down to a rim zcut (relative), closed underneath"""
    rings, cs = [], []
    for i in range(1, m + 1):
        el = math.pi / 2 - (math.pi / 2 - math.asin(max(-1, min(1, zcut / rz)))) * i / m
        ring = []
        for k in range(n):
            a = TAU * k / n
            x, y, z = math.cos(a) * math.cos(el) * rx, math.sin(a) * math.cos(el) * ry, math.sin(el) * rz
            z += tilt * y
            ring.append(c + Vector((x, y, z)))
        rings.append(ring)
        cs.append(c + Vector((0, 0, rz * math.sin(el) - 0.02)))
    F.sk.loft(rings, cs, slot, w_head, cap0=True)
    rc = sum((Vector(p) for p in rings[-1]), Vector()) / n
    F.sk.loft([rings[-1], [rc + (Vector(p) - rc) * 0.9 for p in rings[-1]]], [cs[-1], cs[-1] + Vector((0, 0, 0.01))], inner, w_head, cap1=True)
    return rings


def hat_hard(F, slot="hat", band="cord"):
    """a 1970s fibreglass safety helmet: a high crown with a ridge, a short peak at the front"""
    C = F.HEAD_C
    # the shell rides on its cradle ~2.5 cm clear of the crown; the rim sits level just above the brows
    c = C + Vector((0, 0.002, 0.064))
    rings = _dome(F, c, 0.103, 0.128, 0.092, -0.012, n=24, m=7, slot=slot, tilt=0.0)
    # the ridge along the crown
    path = [(math.radians(a)) for a in (-70, -45, -20, 0, 20, 45, 70)]
    pts, rim = [], []
    for el in path:
        d = Vector((0, -math.sin(el) * 0.128 * 1.0, math.cos(el) * 0.092))
        p = c + Vector((0, d.y, d.z))
        nrm = Vector((0, d.y / 0.128 ** 2, d.z / 0.092 ** 2)).normalized()
        pts.append([p + nrm * 0.008 + Vector((x, 0, 0)) for x in (-0.012, 0.012)])
        rim.append([p - nrm * 0.002 + Vector((x, 0, 0)) for x in (-0.016, 0.016)])
    F.sk.grid(pts, slot, w_head, inside=c, rim=rim)
    # the peak: a lip round the rim, wider at the front
    rim0 = rings[-1]
    n = len(rim0)
    outer = []
    for k, p in enumerate(rim0):
        q = Vector(p) - c
        a = math.atan2(q.y, q.x)
        front = max(0.0, -math.sin(a)) ** 3
        r = 0.012 + 0.045 * front
        d = Vector((q.x, q.y, 0)).normalized()
        outer.append(Vector(p) + d * r + Vector((0, 0, -0.006 - 0.012 * front)))
    lower = [Vector(p) + Vector((0, 0, -0.006)) for p in outer]
    inner = [Vector(p) + Vector((0, 0, -0.004)) for p in rim0]
    sk = F.sk
    vs = [[sk.v(p, w_head(Vector(p))) for p in ring] for ring in (rim0, outer, lower, inner)]
    for r0, r1 in ((0, 1), (1, 2), (2, 3)):
        for k in range(n):
            j = (k + 1) % n
            f = sk.face([vs[r0][k], vs[r0][j], vs[r1][j], vs[r1][k]], slot, smooth=r0 != 1)
            if f is not None:
                ref = Vector((0, 0, 1)) if r0 == 0 else (Vector((0, 0, -1)) if r0 == 2 else (f.calc_center_median() - c))
                if f.normal.dot(ref) < 0:
                    f.normal_flip()


def hat_cap(F, slot="hat"):
    """a cloth flat cap: the crown pulled forward over a short stiff peak, a button on top"""
    C = F.HEAD_C
    sk = F.sk
    band_c = C + Vector((0, 0.004, 0.055))
    rows = [(0.0, 0.092, 0.105, 0.116, -0.004, 0.0), (0.02, 0.097, 0.116, 0.118, -0.006, 0.0),
            (0.041, 0.099, 0.127, 0.112, -0.012, 0.0), (0.06, 0.093, 0.128, 0.097, -0.014, 0.0),
            (0.077, 0.078, 0.11, 0.079, -0.012, 0.0), (0.09, 0.05, 0.074, 0.052, -0.01, 0.0)]
    rings, cs = [], []
    for dz, hx, yf, yb, dy, _ in rows:
        cc = band_c + Vector((0, dy, dz))
        ring = section(cc, (1, 0, 0), (0, 1, 0), 22, hx, hx, yf, yb, 2.3, phase=-TAU / 4)
        # the crown slopes down to the front
        ring = [p + Vector((0, 0, -0.02 * max(0.0, -(p - cc).y) / max(yf, 1e-3) * (dz / 0.09))) for p in ring]
        rings.append(ring)
        cs.append(cc)
    sk.loft(rings, cs, slot, w_head, cap1=True)
    rc = band_c + Vector((0, -0.004, 0.0))
    sk.loft([rings[0], [rc + (p - rc) * 0.92 + Vector((0, 0, 0.008)) for p in rings[0]]], [band_c, band_c + Vector((0, 0, 0.01))],
            "cord", w_head, cap1=True)
    # peak
    pk = []
    for i in range(3):
        row = []
        for j in range(7):
            a = math.radians(lerp(-62, 62, j / 6))
            r = lerp(0.0, 0.055, i / 2)
            p = band_c + Vector((math.sin(a) * (0.09 + r * 0.6), -math.cos(a) * (0.104 + r), -0.004 - 0.016 * i / 2))
            row.append(p)
        pk.append(row)
    lower = [[p + Vector((0, 0, -0.005)) for p in row] for row in pk]
    sk.grid(pk, slot, w_head, inside=band_c + Vector((0, 0, -0.05)), rim=lower)
    sk.grid(lower, slot, w_head, inside=band_c + Vector((0, 0, 0.05)))
    top = rings[-1]
    tc = sum((Vector(p) for p in top), Vector()) / len(top)
    F.stud(tc + Vector((0, 0, 0.001)), (0, 0, 1), 0.016, 0.016, 0.006, slot, w_head, up=(0, -1, 0))


def earmuffs(F, cup="muff", band="metal", pad="cord"):
    """cup ear defenders on a sprung band over the top (it clears a helmet)"""
    C = F.HEAD_C
    sk = F.sk
    for s in (-1, 1):
        c = C + Vector((s * 0.094, 0.012, 0.0))
        t = Tube([c - Vector((s * 0.02, 0, 0)), c + Vector((s * 0.022, 0, 0))],
                 [dict(s=0.0, hxo=0.036, yf=0.032, yb=0.032), dict(s=0.012, hxo=0.04, yf=0.036, yb=0.036),
                  dict(s=0.034, hxo=0.036, yf=0.032, yb=0.032), dict(s=0.042, hxo=0.022, yf=0.02, yb=0.02)],
                 ux_ref=(0, 0, 1), uy_ref=(0, 1, 0))
        rings, cs = t.rings([0.0, 0.004, 0.012], 14)
        sk.loft(rings, cs, pad, w_head, cap0=True)
        rings, cs = t.rings([0.012, 0.016, 0.034, 0.042], 14)
        sk.loft(rings, cs, cup, w_head, cap1=True)
    pts = []
    for k in range(13):
        a = math.pi * k / 12
        r = Vector((math.cos(a) * 0.124, 0.012, math.sin(a) * 0.174))
        pts.append(C + r + Vector((0, 0, 0.0)) if k not in (0, 12) else C + Vector((math.cos(a) * 0.112, 0.012, 0.03)))
    t = Tube(pts, [dict(s=0, hxo=0.006, yf=0.014, yb=0.014)], ux_ref=(0, 0, 1), uy_ref=(0, 1, 0))
    L = t.len[-1]
    rings, cs = t.rings([L * i / 14 for i in range(15)], 6)
    sk.loft(rings, cs, band, w_head, cap0=True, cap1=True)


# ------------------------------------------------------------------------------------------------- gear
def vest(F, slot="vest"):
    """a Day-Glo nylon waistcoat: front and back over the overalls, open V at the neck (no tape in 1973)"""
    sk = F.sk
    t = F.T["torso"]
    zl = zs(0.985, 1.43, 0.04)
    N = 23
    pts, rim, cen = [], [], []
    for z in zl:
        xe = max(0.003, (z - 1.24) * 0.42)         # the V opens from the chest up; below it the front closes
        a0, a1 = F.F(z, xe), F.F(z, -xe) + TAU
        if a1 < a0:
            a1 += TAU
        angs = [lerp(a0, a1, j / (N - 1)) for j in range(N)]
        pts.append([F.tpt(z, a, 0.0155) for a in angs])
        rim.append([F.tpt(z, a, 0.0105) for a in angs])
        cen.append(t.centre(z - t.spine[0].z))
    sk.grid(pts, slot, w_torso, inside=lambda i, j: cen[i], rim=rim)
    # over the shoulders
    for sx in (1, -1):
        path = []
        for z, x in ((1.415, 0.105), (1.44, 0.11)):
            path.append((z, F.F(z, sx * x)))
        top = TAU if sx > 0 else math.pi
        for z, da in ((1.452, -0.62), (1.466, -0.2), (1.466, 0.22), (1.452, 0.62)):
            path.append((z, top + sx * da))
        for z, x in ((1.44, 0.11), (1.415, 0.105)):
            b = F.B(z, sx * x)
            path.append((z, b if sx > 0 else b - TAU))
        pts, rim = strip_surf(lambda z, a, o: F.tpt(z, a, o), path, 0.075, 0.0165, n_w=2, zmax=1.49)
        sk.grid(pts, slot, w_torso, inside=Vector((0, 0.01, 1.38)), rim=rim)


# a portly works owner: the same frame with a comfortable belly in front
TORSO_OWNER = [(z, hx + 0.012 * ss(0.9, 1.0, z) * ss(1.3, 1.2, z), yf + 0.046 * math.exp(-((z - 1.1) / 0.13) ** 2), yb, p_, dy - 0.004 * math.exp(-((z - 1.1) / 0.13) ** 2))
               for z, hx, yf, yb, p_, dy in TORSO_M]


def waistcoat(F, slot="suit", lining=0.62, buttons="metal", welt="belt"):
    """a three-piece suit's waistcoat: cloth fronts with points at the hem, a V to the chest, a darker lining
    back (a tint of the same slot), five brass buttons and four welt pockets"""
    sk = F.sk
    t = F.T["torso"]
    off = 0.0068
    zl = zs(1.0, 1.43, 0.036)
    N = 25

    def hem(x, f):
        # level at the sides and back, down to two points either side of a notch at the front
        return 0.985 - 0.05 * f * f + 0.03 * f * max(0.0, 1 - abs(x) / 0.05)

    pts, rim, cen = [], [], []
    for i, z in enumerate([None] + zl):
        zz = zl[0] if z is None else z
        xe = max(0.002, (zz - 1.205) * 0.42)
        a0, a1 = F.F(zz, xe), F.F(zz, -xe) + TAU
        if a1 < a0:
            a1 += TAU
        row, rr = [], []
        for j in range(N):
            a = lerp(a0, a1, j / (N - 1))
            zq = zz
            if z is None:
                q = F.tpt(zz, a, off)
                zq = hem(q.x, max(0.0, -math.sin(a)))
            row.append(F.tpt(zq, a, off))
            rr.append(F.tpt(zq, a, off - 0.0045))
        pts.append(row)
        rim.append(rr)
        cen.append(t.centre(zz - t.spine[0].z))
    back = lambda co: (lining,) * 3 if co.y > 0.035 else (1.0,) * 3
    sk.grid(pts, slot, w_torso, inside=lambda i, j: cen[i], rim=rim, tint=back)
    # over the shoulders, narrower than the work vest
    for sx in (1, -1):
        path = []
        for z, x in ((1.415, 0.1), (1.44, 0.104)):
            path.append((z, F.F(z, sx * x)))
        top = TAU if sx > 0 else math.pi
        for z, da in ((1.452, -0.62), (1.466, -0.2), (1.466, 0.22), (1.452, 0.62)):
            path.append((z, top + sx * da))
        for z, x in ((1.44, 0.104), (1.415, 0.1)):
            b = F.B(z, sx * x)
            path.append((z, b if sx > 0 else b - TAU))
        sp, srim = strip_surf(lambda z, a, o: F.tpt(z, a, o), path, 0.06, off + 0.001, n_w=2, zmax=1.49)
        sk.grid(sp, slot, w_torso, inside=Vector((0, 0.01, 1.38)), rim=srim, tint=back)
    for z in (1.0, 1.044, 1.088, 1.132, 1.176):
        a = F.F(z, 0.0)
        F.stud(F.tpt(z, a, off + 0.001), F.tnorm(z, a), 0.011, 0.011, 0.004, buttons, w_torso)
    for sx in (-1, 1):
        for z, x in ((1.05, 0.088), (1.27, 0.092)):
            a = F.F(z, sx * x)
            F.stud(F.tpt(z, a, off), F.tnorm(z, a), 0.07, 0.009, 0.002, welt, w_torso)
    return off


def tie(F, slot="spare1"):
    """a wide 1970s kipper tie from a knot under the collar, down under the waistcoat"""
    sk = F.sk
    rows = []
    for z in (1.17, 1.24, 1.31, 1.38, 1.44):
        w = lerp(0.085, 0.05, (z - 1.17) / 0.27)
        rows.append([F.tpt(z, F.F(z, x), 0.0032) for x in (-w / 2, 0.0, w / 2)])
    rim = [[F.tpt(z, F.F(z, x), 0.0008) for x in (-w / 2, 0.0, w / 2)]
           for z, w in [(z, lerp(0.085, 0.05, (z - 1.17) / 0.27)) for z in (1.17, 1.24, 1.31, 1.38, 1.44)]]
    sk.grid(rows, slot, w_torso, inside=Vector((0, 0.05, 1.3)), rim=rim)
    a = F.F(1.462, 0.0)
    F.stud(F.tpt(1.47, a, 0.006), F.tnorm(1.47, a), 0.028, 0.03, 0.016, slot, w_torso)


def watch_chain(F, off, slot="metal"):
    """a brass Albert chain from the middle button to the watch pocket, sagging between"""
    a = F.tpt(1.088, F.F(1.088, 0.0), off + 0.003)
    c = F.tpt(1.058, F.F(1.058, 0.05), off + 0.003)
    b = F.tpt(1.056, F.F(1.056, 0.09), off + 0.003)
    F._bar(a, c, b, 0.0024, slot, w_torso)


def handlebar(F, slot="stache"):
    """a full handlebar moustache, the waxed ends turned up off the cheeks"""
    C = F.HEAD_C
    phis = [lerp(-46, 46, j / 18) for j in range(19)]
    rows = []
    for i in range(4):
        row = []
        for ph in phis:
            d = abs(ph)
            tip = ss(22, 46, d)
            zc = -0.051 + 0.024 * tip ** 1.6 - 0.004 * ss(10, 22, d) * (1 - tip)
            h = 0.022 * (1 - 0.82 * tip)
            z = zc + h / 2 - h * i / 3
            off = 0.0012 + 0.0065 * math.sin(math.pi * (0.1 + 0.8 * i / 3)) * (1 - 0.5 * tip) + 0.007 * tip
            row.append(F.head_pt(z, 1.5 * math.pi + math.radians(ph), off))
        rows.append(row)
    F.sk.grid(rows, slot, w_head, inside=C)


def toolbelt(F, belt="belt", tool="tool", metal="metal", wood="board"):
    sk = F.sk
    t = F.T["torso"]
    rr, cc = [], []
    for z, o in ((0.965, 0.008), (0.969, 0.015), (1.009, 0.015), (1.013, 0.008)):
        s_ = z - t.spine[0].z
        rr.append([t.point(s_, TAU * j / 24 - TAU / 4, o) for j in range(24)])
        cc.append(t.centre(s_))
    sk.loft(rr, cc, belt, w_torso)
    a = F.F(0.989, 0.0)
    F.stud(F.tpt(0.989, a, 0.015), F.tnorm(0.989, a), 0.05, 0.04, 0.006, metal, w_torso)
    for sx in (-1, 1):
        a = F.F(0.95, sx * 0.135)
        p, n = F.tpt(0.95, a, 0.016), F.tnorm(0.95, a)
        F.stud(p, n, 0.085, 0.11, 0.045, belt, w_torso)                             # leather pouch
        F.stud(p + n * 0.045 + Vector((0, 0, 0.045)), n, 0.06, 0.03, 0.012, belt, w_torso)   # its flap
        tip = p + n * 0.02 + Vector((sx * 0.02, 0, 0.075))
        F.stud(tip, n, 0.014, 0.06, 0.014, tool, w_torso)                         # screwdriver handle
        F.stud(tip + Vector((-sx * 0.035, 0, -0.005)), n, 0.01, 0.05, 0.02, metal, w_torso)   # pliers
    # hammer in a loop on the right hip
    a = math.pi + 0.15
    p, n = F.tpt(0.94, a, 0.02), F.tnorm(0.94, a)
    F.stud(p + Vector((0, 0, -0.08)), n, 0.024, 0.26, 0.024, wood, w_torso)
    F.stud(p + Vector((0, 0, 0.055)), n, 0.03, 0.03, 0.11, metal, w_torso, up=(0, 1, 0))


def clipboard(F, board="board", paper="paper", metal="metal", ink="cord"):
    """held by its top edge in the left hand: hangs by the thigh, comes up flat when the forearm lifts"""
    sk = F.sk
    wh = lambda p: {"hand.L": 1.0}
    c = Vector((0.245, -0.06, 0.66))
    F.stud(c - Vector((0.004, 0, 0)), (1, 0, 0), 0.23, 0.32, 0.006, board, wh, up=(0, 0, 1))
    F.stud(c + Vector((0.002, 0.0, -0.01)), (1, 0, 0), 0.2, 0.27, 0.003, paper, wh, up=(0, 0, 1))
    for k in range(5):
        F.stud(c + Vector((0.0045, 0.0, 0.08 - k * 0.04)), (1, 0, 0), 0.15, 0.006, 0.001, ink, wh, up=(0, 0, 1))
    F.stud(c + Vector((0.002, 0.0, 0.145)), (1, 0, 0), 0.08, 0.03, 0.012, metal, wh, up=(0, 0, 1))


def wrench(F, metal="metal"):
    """a big open-ended spanner hanging from the right hand"""
    wh = lambda p: {"hand.R": 1.0}
    x, y = -0.24, -0.03
    F.stud(Vector((x, y, 0.64)), (-1, 0, 0), 0.026, 0.27, 0.009, metal, wh)
    for dy in (-0.022, 0.022):
        F.stud(Vector((x, y + dy, 0.49)), (-1, 0, 0), 0.016, 0.05, 0.011, metal, wh)
    F.stud(Vector((x, y, 0.515)), (-1, 0, 0), 0.06, 0.02, 0.011, metal, wh)


# ------------------------------------------------------------------------------------------------ build
def bind(o, rig):
    o.parent = rig
    mod = o.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    return o


def build(mats, name, bodies, variants, sheet=None, budget=400, report=None):
    """bodies: [(object name, 'm'|'f', fn(Figure))], the first one always shown; variants: [(object name, body
    it is built on, fn(Figure))]. Every mesh is skinned to one rig carrying all the clips."""
    from ivlib.scene import root
    r = root(name)
    rig = make_rig(name)
    rig.parent = r
    objs, figs = {}, {}
    for oname, sex, fn in bodies:
        sk = Skin(oname)
        F = Figure(sk, sex)
        fn(F)
        figs[oname] = F
        if report is not None:
            report[oname] = sk.tris()
        objs[oname] = bind(sk.to_object(mats[3]), rig)
    for vname, base, fn in variants:
        sk = Skin(vname)
        fn(figs[base].fork(sk))
        if report is not None:
            report[vname] = sk.tris()
        objs[vname] = bind(sk.to_object(mats[3]), rig)
    global GROUND
    body0 = objs[bodies[0][0]]

    def lowest():
        bpy.context.view_layer.update()
        ev = body0.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        mw = ev.matrix_world
        z = min((mw @ v.co).z for v in me.vertices)
        ev.to_mesh_clear()
        return z
    GROUND = lowest
    # the walk rolls on this boot's own sole
    gait_hd.set_sole(sole_outline(body0, rig))
    print("[iv] sole:", " ".join(f"({f:+.3f},{u:+.4f})" for f, u in gait_hd.SOLE), flush=True)
    clips = make_clips(rig)
    GROUND = None
    rig.animation_data.action = None
    pose(rig, {})
    main = objs[bodies[0][0]]
    groups = [[objs[b[0]]] for b in bodies] + [[objs[base], objs[v]] for v, base, _ in variants]

    def renders(_root, rdir):
        if sheet:
            return sheet(rig, objs, mats, clips, rdir)
        from ivlib import render
        return [render.render_preview([main], f"{rdir}/{name}.png", size=720, margin=1.3)]

    return r, {"kind": "character", "budget_kib": budget, "animations": True, "uvs": True, "renders": renders,
               "frame_step": 1,   # 0.54: every frame (the walk and run are keyed on every frame); tools/optimize.mjs --resample thins the slow clips
               "bake": {"distance": 0.22, "strength": 0.62, "samples": 64, "groups": groups}}


def clone_posed(rig, objs, show, at, action=None, frame=0, material=None, made=None, scale=1.0):
    """a copy of the rig and some of its meshes, frozen in one frame of a clip, for preview sheets"""
    sc = bpy.context.scene
    rg = rig.copy()
    rg.data = rig.data
    rg.animation_data_clear()
    sc.collection.objects.link(rg)
    rg.parent = None
    rg.location = at
    rg.scale = (scale, scale, scale)
    out = []
    for k in show:
        o = objs[k].copy()
        o.hide_render = False
        sc.collection.objects.link(o)
        o.parent = rg
        o.matrix_parent_inverse.identity()
        o.location = (0, 0, 0)
        o.modifiers["Armature"].object = rg
        if material is not None:
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = material
        out.append(o)
    if action is not None:
        rg.animation_data_create()
        rg.animation_data.action = action
        if hasattr(rg.animation_data, "action_slot") and action.slots:
            rg.animation_data.action_slot = action.slots[0]
        sc.frame_set(frame)
        vals = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in rg.pose.bones}
        rg.animation_data.action = None
        for pb in rg.pose.bones:
            pb.rotation_quaternion, pb.location = vals[pb.name]
    if made is not None:
        made.extend([rg] + out)
    return out
