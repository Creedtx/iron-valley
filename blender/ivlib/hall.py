"""Works buildings from a few numbers (Act IV): a hall with walls, openings, windows, a roof and a floor.

Every site of Act IV is a set of halls whose rectangles and doors are in plans/act4_layout.json. hall() builds one in world
metres (ivlib/world.py): walls into `base`, the south wall into `south` and the roof into `roof` (the game fades those two
as the owner comes in). Openings are (from, to, bottom, top) along the wall. Faces that look into the hall are limewashed.
"""
import numpy as np

from .geo import METAL, PAINT
from .world import BRICK, CORR

T = 0.22                                                    # a wall's thickness
STONE, WIN, GLASS, WASH, SLAB, JOINT = "#a59f92", "#39483f", "#a9c0c6", "#d9d4c6", "#97938a", "#7f7b72"


def wall(w, p, axis, a, b, at, side, h, color, holes=(), y0=0.1, wash=True, mat=BRICK, band=True):
    """one wall. axis 'x': it runs along x at z = at (its outer face); side +1: its outer face looks to +z / +x, -1: to -z / -x"""
    lo, hi = sorted((at, at - side * T))
    inner = at - side * T

    def seg(a0, a1, b0, b1):
        if a1 - a0 < 0.01 or b1 - b0 < 0.01:
            return
        if axis == "x":
            w.box(p, a0, lo, a1, hi, b0, b1, color, mat, jitter=0.02)
            if wash:
                w.box(p, a0, min(inner, inner - side * 0.012), a1, max(inner, inner - side * 0.012), b0, b1, WASH, PAINT, jitter=0.012)
        else:
            w.box(p, lo, a0, hi, a1, b0, b1, color, mat, jitter=0.02)
            if wash:
                w.box(p, min(inner, inner - side * 0.012), a0, max(inner, inner - side * 0.012), a1, b0, b1, WASH, PAINT, jitter=0.012)
    cur = a
    for h0, h1, lo_y, hi_y in sorted(holes):
        seg(cur, h0, y0, h)
        seg(h0, h1, y0, lo_y)
        seg(h0, h1, hi_y, h)
        cur = h1
        c = (h0 - 0.12, h1 + 0.12)                                                                  # a stone (or concrete) lintel over every opening
        y = (hi_y, hi_y + 0.2)
        o = (at, at + side * 0.03)
        if axis == "x":
            w.box(p, c[0], min(o), c[1], max(o), *y, STONE, PAINT, jitter=0.02)
        else:
            w.box(p, min(o), c[0], max(o), c[1], *y, STONE, PAINT, jitter=0.02)
    seg(cur, b, y0, h)
    if band:                                                                                          # the plinth course and the coping
        for q0, q1, d in ((0.0, 0.32, 0.045), (h, h + 0.09, 0.05)):
            spans, cur = [], a
            for h0, h1, lo_y, hi_y in sorted(holes):
                if lo_y < q1 and q0 < 1:
                    spans.append((cur, h0))
                    cur = h1
            spans.append((cur, b))
            for s0, s1 in spans:
                if s1 - s0 < 0.02:
                    continue
                z0, z1 = sorted((at + side * d, at - side * (T if q0 else 0.02)))
                if axis == "x":
                    w.box(p, s0 - (d if q0 else 0), z0, s1 + (d if q0 else 0), z1, q0, q1, STONE, PAINT, jitter=0.02)
                else:
                    w.box(p, z0, s0, z1, s1, q0, q1, STONE, PAINT, jitter=0.02)


def window(w, p, axis, a, b, y0, y1, at, side, panes=3, color=WIN):
    """a steel window in a wall's opening, with its sill"""
    c = at - side * T * 0.5

    def bx(a0, a1, d0, d1, b0, b1, col, mat):
        z0, z1 = sorted((c + d0, c + d1))
        if axis == "x":
            w.box(p, a0, z0, a1, z1, b0, b1, col, mat, jitter=0.0)
        else:
            w.box(p, z0, a0, z1, a1, b0, b1, col, mat, jitter=0.0)
    for a0, a1, b0, b1 in ((a, b, y1 - 0.05, y1), (a, a + 0.05, y0, y1), (b - 0.05, b, y0, y1)):
        bx(a0, a1, -0.04, 0.04, b0, b1, color, METAL)
    bx(a + 0.04, b - 0.04, -0.008, 0.008, y0 + 0.04, y1 - 0.04, GLASS, PAINT)
    for q in np.linspace(a, b, panes + 1)[1:-1]:
        bx(q - 0.016, q + 0.016, -0.025, 0.025, y0, y1, color, METAL)
    n = max(2, round((y1 - y0) / 0.75))
    for y in np.linspace(y0, y1, n + 1)[1:-1]:
        bx(a, b, -0.022, 0.022, y - 0.014, y + 0.014, color, METAL)
    s0, s1 = sorted((at - side * 0.02, at + side * 0.09))
    if axis == "x":
        w.box(p, a - 0.08, s0, b + 0.08, s1, y0 - 0.08, y0, STONE, PAINT, jitter=0.02)
    else:
        w.box(p, s0, a - 0.08, s1, b + 0.08, y0 - 0.08, y0, STONE, PAINT, jitter=0.02)


def floor(w, p, box, y=0.03, color=SLAB, joint=2.6):
    x0, z0, x1, z1 = box
    w.box(p, x0, z0, x1, z1, -0.08, y, color, PAINT, jitter=0.02)
    for x in np.arange(x0 + joint, x1 - 0.6, joint):
        w.box(p, x - 0.012, z0 + T, x + 0.012, z1 - T, y, y + 0.002, JOINT, PAINT, jitter=0.0)
    for z in np.arange(z0 + joint, z1 - 0.6, joint):
        w.box(p, x0 + T, z - 0.012, x1 - T, z + 0.012, y, y + 0.002, JOINT, PAINT, jitter=0.0)


def gable_roof(w, p, box, h, rise, color, axis="x", over=0.3, lights=(), ridge="#6b6660", truss="#4b5a50"):
    """a sheeted roof with its ridge along `axis`; lights = [(from, to)] rooflights along the ridge direction, on both slopes"""
    x0, z0, x1, z1 = box
    a0, a1, b0, b1 = (x0, x1, z0, z1) if axis == "x" else (z0, z1, x0, x1)
    m = (b0 + b1) / 2
    half = (b1 - b0) / 2 + over

    def pt(a, y, b):
        return (a, y, b) if axis == "x" else (b, y, a)
    n = max(3, round((a1 - a0 + 2 * over) / 1.5))
    edges = np.linspace(a0 - over, a1 + over, n + 1)
    for s in (-1, 1):
        for i in range(n):
            s0, s1 = edges[i], edges[i + 1]
            lit = any(l0 <= (s0 + s1) / 2 <= l1 for l0, l1 in lights)
            for k in range(3):                                                                        # three runs of sheet up the slope, each lapping the one below
                f0, f1 = k / 3, (k + 1) / 3
                col, mat = (color, CORR) if not (lit and k == 1) else ("#c3cfcd", PAINT)
                pa = pt((s0 + s1) / 2, h + rise * f0 + k * 0.012, m + s * half * (1 - f0))
                pb = pt((s0 + s1) / 2, h + rise * f1 + k * 0.012, m + s * half * (1 - f1))
                slab(w, p, pa, pb, s1 - s0, 0.035, col, mat, axis, ends=(i == 0, i == n - 1))
        # one sheet closes the slope from below: it is what throws the roof's shadow
        slab(w, p, pt((edges[0] + edges[-1]) / 2, h - 0.03, m + s * half), pt((edges[0] + edges[-1]) / 2, h + rise - 0.03, m), edges[-1] - edges[0], 0.004, truss, PAINT, axis, under=True)
    w.beam(p, pt(a0 - over - 0.02, h + rise + 0.05, m), pt(a1 + over + 0.02, h + rise + 0.05, m), 0.16, ridge, PAINT)
    for s in (-1, 1):                                                                                  # gutters and barge boards
        w.beam(p, pt(a0 - over, h - 0.02, m + s * (half + 0.05)), pt(a1 + over, h - 0.02, m + s * (half + 0.05)), 0.1, truss, METAL)
        for a in (a0 - over, a1 + over):
            w.beam(p, pt(a, h + 0.02, m + s * half), pt(a, h + rise + 0.02, m), 0.09, truss, PAINT)


def slab(w, p, a, b, width, t, color, mat, axis, ends=(True, True), under=False):
    """a flat sheet from a to b (up a slope), `width` across it along the ridge's axis; ends: which of its two rakes shows"""
    import bmesh
    from mathutils import Vector
    A, B = Vector(w.B(*a)), Vector(w.B(*b))
    ex = Vector((1, 0, 0)) if axis == "x" else Vector((0, 1, 0))
    up = (B - A).cross(ex).normalized()
    if up.z < 0:
        up = -up
    tmp = bmesh.new()
    vs = []
    for d in (0.0, -t):
        for q, s in ((A, -1), (A, 1), (B, 1), (B, -1)):
            vs.append(tmp.verts.new(q + ex * s * width / 2 + up * d))
    mid = sum((v.co for v in vs), Vector()) / 8
    for f in ([(7, 6, 5, 4)] if under else [(0, 1, 2, 3), (0, 4, 5, 1)] + [q for q, on in zip(((3, 7, 4, 0), (1, 5, 6, 2)), ends) if on]):
        fc = tmp.faces.new([vs[i] for i in f])
        fc.normal_update()
        if fc.normal.dot(fc.calc_center_median() - mid) < 0:                                            # an open sheet: every face looks away from the slab's middle
            fc.normal_flip()
    p._merge(tmp, color, mat, jitter=0.03)


def gable_end(w, p, box, h, rise, at, side, color, axis="x", mat=BRICK):
    """the triangle of brick over an end wall of a gable roof whose ridge runs along `axis`"""
    import bmesh
    from mathutils import Vector
    x0, z0, x1, z1 = box
    b0, b1 = (z0, z1) if axis == "x" else (x0, x1)

    def P(d, y, b):
        return Vector(w.B(at - side * d, y, b) if axis == "x" else w.B(b, y, at - side * d))
    tmp = bmesh.new()
    out = [tmp.verts.new(P(0, *q)) for q in ((h, b0), (h, b1), (h + rise, (b0 + b1) / 2))]
    inn = [tmp.verts.new(P(T, *q)) for q in ((h, b0), (h, b1), (h + rise, (b0 + b1) / 2))]
    tmp.faces.new(out)
    tmp.faces.new(list(reversed(inn)))
    for i in range(3):
        j = (i + 1) % 3
        tmp.faces.new((out[i], out[j], inn[j], inn[i]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    p._merge(tmp, color, mat, jitter=0.02)


def flat_roof(w, p, box, h, color="#4c4e4d", over=0.12, domes=()):
    """a felted roof with a kerb; domes = [(x, z)]"""
    x0, z0, x1, z1 = box
    w.box(p, x0 - over, z0 - over, x1 + over, z1 + over, h, h + 0.16, color, PAINT, jitter=0.02)
    for a, b, c, d in ((x0 - over, z0 - over, x1 + over, z0 - over + 0.12), (x0 - over, z1 + over - 0.12, x1 + over, z1 + over), (x0 - over, z0 - over, x0 - over + 0.12, z1 + over), (x1 + over - 0.12, z0 - over, x1 + over, z1 + over)):
        w.box(p, a, b, c, d, h + 0.16, h + 0.26, STONE, PAINT, jitter=0.02)
    for x, z in domes:
        w.box(p, x - 0.5, z - 0.5, x + 0.5, z + 0.5, h + 0.16, h + 0.34, STONE, PAINT)
        w.cyl(p, x, z, h + 0.34, 0.4, 0.14, "#d5dedd", PAINT, segs=16)


def hall(w, base, south, roof, box, h, color, doors=(), windows=(), roof_kind="gable", rise=1.5, axis="x", sheet="#7f8f95", lights=(), domes=(), open_doors=2.6, y_floor=0.03, wash=True):
    """doors: [(side N/S/E/W, from, to, top)]; windows: [(side, from, to, y0, y1, panes)]"""
    x0, z0, x1, z1 = box
    floor(w, base, box, y_floor)
    for side in "NSEW":
        ax = "x" if side in "NS" else "z"
        a, b = (x0, x1) if ax == "x" else (z0 + T, z1 - T)
        at = {"N": z0, "S": z1, "E": x1, "W": x0}[side]
        sg = 1 if side in "SE" else -1
        p = south if side == "S" else base
        holes = [(d[1], d[2], 0.0, d[3] if len(d) > 3 else open_doors) for d in doors if d[0] == side] + [(q[1], q[2], q[3], q[4]) for q in windows if q[0] == side]
        wall(w, p, ax, a, b, at, sg, h, color, holes, wash=wash)
        for q in windows:
            if q[0] == side:
                window(w, p, ax, q[1], q[2], q[3], q[4], at, sg, q[5] if len(q) > 5 else 3)
    if roof_kind == "gable":
        gable_roof(w, roof, box, h + 0.08, rise, sheet, axis, lights=lights)
        for at, sg in (((x1, 1), (x0, -1)) if axis == "x" else ((z1, 1), (z0, -1))):
            gable_end(w, south if axis == "z" and sg == 1 else base if axis == "x" else roof, box, h + 0.08, rise * (1 - 0.3 / ((z1 - z0 if axis == "x" else x1 - x0) / 2 + 0.3)), at, sg, color, axis)
    elif roof_kind == "flat":
        flat_roof(w, roof, box, h + 0.09, domes=domes)


def arch_wall(w, p, x0, x1, at, side, h, rise, color, mat=CORR, n=20, holes=(), t=T):
    """a wall that runs along x at z = at and closes a barrel roof: its top is the arch; holes as in wall()"""
    m, half = (x0 + x1) / 2, (x1 - x0) / 2
    z0, z1 = sorted((at, at - side * t))

    def top(x):
        return h + rise * (1 - ((x - m) / half) ** 2)
    xs = sorted(set([x0, x1] + [round(v, 4) for v in np.linspace(x0, x1, n + 1)] + [q for o in holes for q in o[:2]]))
    for a, b in zip(xs, xs[1:]):
        c = (a + b) / 2
        lo = max([o[3] for o in holes if o[0] <= c <= o[1]] or [h])                                        # it stands on the wall below, whose top is at h
        if min(top(a), top(b)) - lo < 0.02:
            continue
        p.prism([(a - w.ox, lo), (b - w.ox, lo), (b - w.ox, top(b)), (a - w.ox, top(a))], z1 - z0, color, mat, plane="XZ", offset=-((z0 + z1) / 2 - w.oz), jitter=0.02)


def barrel_roof(w, p, box, h, rise, color, over=0.35, n=14, m=7, lights=(), rib="#4b5a50"):
    """a hangar's arched roof, its ridge along z; lights = the strips (0 .. n - 1) that are glazed in their middle lengths"""
    x0, z0, x1, z1 = box
    c, half = (x0 + x1) / 2, (x1 - x0) / 2
    xs = np.linspace(-1, 1, n + 1)
    ys = h + rise * (1 - xs ** 2)
    zs = np.linspace(z0 - over, z1 + over, m + 1)
    for i in range(n):
        for k in range(m):
            lit = i in lights and 0 < k < m - 1
            slab(w, p, (c + xs[i] * half, ys[i] + 0.05, (zs[k] + zs[k + 1]) / 2), (c + xs[i + 1] * half, ys[i + 1] + 0.05, (zs[k] + zs[k + 1]) / 2), zs[k + 1] - zs[k], 0.035, "#c3cfcd" if lit else color, PAINT if lit else CORR, "z", ends=(k == 0, k == m - 1))
        slab(w, p, (c + xs[i] * half, ys[i] - 0.02, (zs[0] + zs[-1]) / 2), (c + xs[i + 1] * half, ys[i + 1] - 0.02, (zs[0] + zs[-1]) / 2), zs[-1] - zs[0], 0.004, rib, PAINT, "z", under=True)
    for z in (zs[0], zs[-1]):                                                                          # the barge boards follow the arch
        for i in range(n):
            w.beam(p, (c + xs[i] * half, ys[i] + 0.03, z), (c + xs[i + 1] * half, ys[i + 1] + 0.03, z), 0.1, rib, PAINT)
    for s in (-1, 1):
        w.beam(p, (c + s * (half + 0.06), h + 0.0, zs[0]), (c + s * (half + 0.06), h + 0.0, zs[-1]), 0.14, rib, METAL)


def saw_roof(w, p, ends, box, h, rise, color, bays, over=0.12, n=12, frame="#39483f", lights=()):
    """a north-light roof: every tooth has its glass upright on the north side and slopes down to the south; ends = the part that
    takes the triangles of wall over the west and east ends"""
    import bmesh
    x0, z0, x1, z1 = box
    d = (z1 - z0) / bays
    xs = np.linspace(x0 - over, x1 + over, n + 1)
    for i in range(bays):
        a, b = z0 + i * d, z0 + (i + 1) * d
        for k in range(n):
            pa, pb = ((xs[k] + xs[k + 1]) / 2, h + rise + 0.03, a - 0.06), ((xs[k] + xs[k + 1]) / 2, h + 0.03, b)
            if k in lights:
                mid = tuple((u + v) / 2 for u, v in zip(pa, pb))
                q = tuple(u + (v - u) * 0.28 for u, v in zip(pa, pb))
                slab(w, p, pa, q, xs[k + 1] - xs[k], 0.035, color, CORR, "x", ends=(k == 0, k == n - 1))
                slab(w, p, q, tuple(u + (v - u) * 0.72 for u, v in zip(pa, pb)), xs[k + 1] - xs[k], 0.03, "#c3cfcd", PAINT, "x", ends=(k == 0, k == n - 1))
                slab(w, p, tuple(u + (v - u) * 0.72 for u, v in zip(pa, pb)), pb, xs[k + 1] - xs[k], 0.035, color, CORR, "x", ends=(k == 0, k == n - 1))
            else:
                slab(w, p, pa, pb, xs[k + 1] - xs[k], 0.035, color, CORR, "x", ends=(k == 0, k == n - 1))
        slab(w, p, ((x0 + x1) / 2, h + rise - 0.03, a), ((x0 + x1) / 2, h - 0.03, b), x1 - x0 + 2 * over, 0.004, "#4b5a50", PAINT, "x", under=True)
        w.box(p, x0, a + 0.01, x1, a + 0.05, h + 0.1, h + rise - 0.06, GLASS, PAINT, jitter=0.0)                       # the glass and its bars
        for x in np.linspace(x0, x1, 2 * n + 1):
            w.box(p, x - 0.025, a - 0.02, x + 0.025, a + 0.06, h + 0.06, h + rise - 0.04, frame, METAL, jitter=0.0)
        w.box(p, x0 - over, a - 0.05, x1 + over, a + 0.05, h, h + 0.12, frame, METAL)
        w.beam(p, (x0 - over, h + rise + 0.05, a - 0.05), (x1 + over, h + rise + 0.05, a - 0.05), 0.12, "#6b6660", PAINT)
        w.box(p, x0 - over, b - 0.14, x1 + over, b + 0.04, h - 0.02, h + 0.06, "#4b5a50", METAL)                        # the gutter in the valley
        for at, sg in ((x0, -1), (x1, 1)):
            tmp = bmesh.new()
            tri = ((h, a), (h, b), (h + rise, a))
            out = [tmp.verts.new(w.B(at, y, z)) for y, z in tri]
            inn = [tmp.verts.new(w.B(at - sg * T, y, z)) for y, z in tri]
            tmp.faces.new(out)
            tmp.faces.new(list(reversed(inn)))
            for q in range(3):
                j = (q + 1) % 3
                tmp.faces.new((out[q], out[j], inn[j], inn[q]))
            bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
            ends._merge(tmp, "#ddd5c0", CORR, jitter=0.02)


def sliding_door(w, p, axis, a, b, h, at, side, color, slid=0.0, rail="#3a3f42", way=1, leaf=None):
    """a boarded sliding door on its rail outside the wall; slid 0 closed .. 1 beside the opening (way 1: towards
    b, -1: towards a); leaf: a part of its own for the leaf, when the game moves it"""
    d = (b - a) * slid * way
    o0, o1 = sorted((at + side * 0.04, at + side * 0.1))
    q0, q1 = sorted((at + side * 0.02, at + side * 0.13))

    def bx(a0, a1, d0, d1, y0, y1, col, mat, **kw):
        if axis == "x":
            w.box(p, a0, d0, a1, d1, y0, y1, col, mat, **kw)
        else:
            w.box(p, d0, a0, d1, a1, y0, y1, col, mat, **kw)
    far = (b - a) if slid or leaf else 0
    bx(a - 0.1 - (far if way < 0 else 0), b + 0.1 + (far if way > 0 else 0), q0, q1, h + 0.04, h + 0.12, rail, METAL)
    p = leaf or p
    n = max(3, round((b - a) / 0.32))
    for i in range(n):
        u0, u1 = a + d + (b - a) * i / n, a + d + (b - a) * (i + 1) / n
        bx(u0 + 0.006, u1 - 0.006, o0, o1, 0.06, h + 0.02, color, PAINT, jitter=0.04)
    e0, e1 = sorted((at + side * 0.1, at + side * 0.125))
    for y in (0.3, h * 0.52, h - 0.25):
        bx(a + d, b + d, e0, e1, y, y + 0.12, color, PAINT, jitter=0.02)
