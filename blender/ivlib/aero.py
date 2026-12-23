"""Smooth shapes for things that fly (Level 16): a body skinned over cross-sections, and lifting surfaces with a real aerofoil.

A cross-section is (x, yc, up, down, half, e, zc): where it stands along x, the height of its middle, how far it reaches up,
down and to the sides, its squareness (2 = an ellipse, more = boxier) and, for things beside the body, its own z.
"""
import bmesh
import numpy as np
from scipy.interpolate import PchipInterpolator

from ivlib.geo import PAINT


class Body:
    def __init__(self, w, keys, n=26):
        k = np.array([tuple(q) + (2.0, 0.0)[len(q) - 5:] for q in sorted(keys)], float)
        self.w, self.n, self.x0, self.x1 = w, n, k[0, 0], k[-1, 0]
        self.f = PchipInterpolator(k[:, 0], k[:, 1:], axis=0)

    def ring(self, x, arc=(0.0, 2 * np.pi), grow=0.0):
        """the points of the section at x, from angle to angle (0 = +z side, a quarter turn = the top), grown outwards"""
        yc, up, dn, hw, e, zc = self.f(np.clip(x, self.x0, self.x1))
        full = arc[1] - arc[0] > 6.28
        t = np.linspace(arc[0], arc[1], self.n, endpoint=not full)
        c, s = np.cos(t), np.sin(t)
        z = zc + (hw + grow) * np.sign(c) * np.abs(c) ** (2 / e)
        y = yc + np.where(s > 0, up + grow, dn + grow) * np.sign(s) * np.abs(s) ** (2 / e)
        return [(x, float(a), float(b)) for a, b in zip(y, z)], full, (yc, zc)

    def skin(self, p, a, b, color, mat=PAINT, arc=(0.0, 2 * np.pi), m=12, grow=0.0, caps=(False, False), **kw):
        """the surface from x = a to x = b; caps = the end at a, the end at b"""
        tmp = bmesh.new()
        rows, mids = [], []
        for x in np.linspace(a, b, m + 1):
            pts, full, mid = self.ring(x, arc, grow)
            rows.append([tmp.verts.new(self.w.B(*q)) for q in pts])
            mids.append(self.w.B(x, *mid))
        N = len(rows[0])
        for i in range(m):
            for k in range(N if full else N - 1):
                k2 = (k + 1) % N
                f = tmp.faces.new([rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k]])
                f.normal_update()
                c = f.calc_center_median()
                mid = [(u + v) / 2 for u, v in zip(mids[i], mids[i + 1])]
                if sum(n * (q - o) for n, q, o in zip(f.normal, c, mid)) < 0:
                    f.normal_flip()
                f.smooth = True
        for on, i, side in ((caps[0], 0, -1), (caps[1], m, 1)):
            if on:
                ring = [tmp.verts.new(v.co) for v in rows[i]]
                f = tmp.faces.new(ring)
                f.normal_update()
                if f.normal.x * side * np.sign(b - a) < 0:
                    f.normal_flip()
        p._merge(tmp, color, mat, **kw)

    def band(self, p, a, width, color, mat=PAINT, grow=0.004, arc=(0.0, 2 * np.pi), **kw):
        """a narrow raised band round the body: a frame, a seam, a stripe"""
        self.skin(p, a - width / 2, a + width / 2, color, mat, arc=arc, m=1, grow=grow, **kw)

    def line(self, a, b, ang, grow=0.004, m=14):
        """a line along the skin at one angle, for a tube or a stripe"""
        out = []
        for x in np.linspace(a, b, m):
            pts, _, _ = self.ring(x, (ang, ang + 1e-4), grow)
            out.append(pts[0])
        return out


def profile(n=8):
    """an aerofoil a chord long and one high: (along the chord, up), over the top from the nose and back below"""
    x = (1 - np.cos(np.linspace(0, np.pi, n + 1))) / 2
    t = 5 * (0.2969 * np.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    return [(a, b) for a, b in zip(x, t)] + [(a, -0.7 * b) for a, b in list(zip(x, t))[-2:0:-1]]


def foil(w, p, stations, color, mat=PAINT, up="y", n=8, m=1, **kw):
    """a wing, tailplane (up = 'y') or fin (up = 'z') skinned over stations (x of its nose, x of its tail, y, z, thickness)"""
    S = np.array(stations, float)
    if m > 1:
        t = np.arange(len(S))
        S = PchipInterpolator(t, S, axis=0)(np.linspace(0, len(S) - 1, (len(S) - 1) * m + 1))
    pr = profile(n)
    tmp = bmesh.new()
    rows = []
    for xl, xt, y, z, th in S:
        rows.append([tmp.verts.new(w.B(xl + (xt - xl) * a, y + (b * th if up == "y" else 0), z + (b * th if up == "z" else 0))) for a, b in pr])
    N = len(pr)
    for i in range(len(rows) - 1):
        for k in range(N):
            k2 = (k + 1) % N
            f = tmp.faces.new([rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k]])
            f.smooth = True
    for r in (rows[0], rows[-1]):
        tmp.faces.new(r)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    p._merge(tmp, color, mat, **kw)


def seam(w, p, stations, at, color, mat=PAINT, up="y", r=0.006, side=1, a=0, b=None):
    """a hinge line or a panel seam on a wing: at a share of the chord, from station a to station b"""
    pr = np.array(profile(20)[:21])
    h = float(np.interp(at, pr[:, 0], pr[:, 1]))
    pts = []
    for xl, xt, y, z, th in stations[a:b]:
        d = side * h * th * (1.0 if side > 0 else 0.7) + side * r * 0.3
        pts.append((xl + (xt - xl) * at, y + (d if up == "y" else 0), z + (d if up == "z" else 0)))
    w.tube(p, pts, r, color, mat, segs=5)
