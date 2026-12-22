# Shared by tools/plan_act4.py (the checker) and tools/plan_act4_draw.py (the maps): turns plans/act4_layout.json into boxes,
# rounded vehicle paths and the ground each vehicle really sweeps (trailers cut the corner).
import json, math, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LAY = json.load(open(os.path.join(ROOT, 'plans/act4_layout.json'))); VEH = LAY['vehicles']; SITES = LAY['sites']
on = lambda q, lv: q.get('lv', 13) <= lv < q.get('until', 99)
def side_box(box, side, t):   # the strip of wall or fence along one side
    x0, z0, x1, z1 = box
    return {'N': [x0, z0 - t[0], x1, z0 + t[1]], 'S': [x0, z1 - t[1], x1, z1 + t[0]], 'W': [x0 - t[0], z0, x0 + t[1], z1], 'E': [x1 - t[1], z0, x1 + t[0], z1]}[side]
def split(b, side, gaps):   # the strip cut at its gaps
    ax = 0 if side in 'NS' else 1; out, a = [], b[ax]
    for lo, hi in sorted(gaps):
        if lo > a: c = list(b); c[ax] = a; c[ax + 2] = lo; out.append(c)
        a = max(a, hi)
    if a < b[ax + 2]: c = list(b); c[ax] = a; out.append(c)
    return out
def fence_boxes(f, lv, shut=False):
    out = []; R = f.get('round', 0); x0, z0, x1, z1 = f['box']
    if R:   # round corners, as short straight pieces
        for cx, cz, a0 in ((x0 + R, z0 + R, 180), (x1 - R, z0 + R, 270), (x1 - R, z1 - R, 0), (x0 + R, z1 - R, 90)):
            for k in range(9): a, b = math.radians(a0 + k * 10), math.radians(a0 + k * 10 + 10); p = [(cx + R * math.cos(t), cz + R * math.sin(t)) for t in (a, b)]; out.append((f"{f['id']} {'NESW'[int(a0 / 90) - 2]}c{k}", [min(p[0][0], p[1][0]) - .03, min(p[0][1], p[1][1]) - .03, max(p[0][0], p[1][0]) + .03, max(p[0][1], p[1][1]) + .03]))
    for s in f['sides']:
        g = [[a, a + R] for a in ((x0, x1 - R) if s in 'NS' else (z0, z1 - R)) if R] + ([] if shut else [q['span'] for q in f['gates'] if q['side'] == s and on(q, lv)]); out += [(f"{f['id']} {s}{i}", b) for i, b in enumerate(split(side_box(f['box'], s, (.05, .05)), s, g))]
    return out
def hall_boxes(h, lv=99):
    t = h.get('wall', .2); return [(f"{h['id']} wall {s}{i}", b) for s in 'NESW' for i, b in enumerate(split(side_box(h['box'], s, (0, t)), s, [d[1:3] for d in h['doors'] if d[0] == s]))]
def solids(site, lv, shut=(), parked=True, low=True):   # {name: box} of all that is solid at a level; shut: fences whose gates are closed ('all' for every one)
    S = SITES[site]; out = {}
    for f in S['fences']:
        if on(f, lv) and (low or not f.get('low')): out.update(fence_boxes(f, lv, shut == 'all' or f['id'] in shut))
    for h in S['halls']:
        if on(h, lv): out.update(hall_boxes(h))
    for q in S['solids']:
        if on(q, lv) and q['k'] != 'none' and (low or not q.get('low')): out[q['id']] = q['box']
    if parked:
        for q in S.get('park', []):
            if on(q, lv): out[q['id']] = q['box']
    return out
def rounded(pts, r, step=.1):   # a line with its corners rounded: [(x, z, heading)], and the tightest radius it had to use
    P = [tuple(map(float, p)) for p in pts]; out, tight = [], 99; segs = []
    cuts = [0] * len(P)
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; h0 = math.atan2(b[1] - a[1], b[0] - a[0]); h1 = math.atan2(c[1] - b[1], c[0] - b[0]); d = (h1 - h0 + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 1e-3: continue
        want = r * math.tan(abs(d) / 2); la, lb = math.dist(a, b), math.dist(b, c); room = min(la if i == 1 else la / 2, lb if i == len(P) - 2 else lb / 2)
        t = min(want, room); cuts[i] = t; tight = min(tight, t / math.tan(abs(d) / 2)) if abs(d) > .06 else tight
    cur = P[0]
    def line(a, b):
        L = math.dist(a, b); h = math.atan2(b[1] - a[1], b[0] - a[0]); n = max(1, int(L / step))
        if L > 1e-6: out.extend((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, h) for k in range(n + 1))
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; h0 = math.atan2(b[1] - a[1], b[0] - a[0]); h1 = math.atan2(c[1] - b[1], c[0] - b[0]); d = (h1 - h0 + math.pi) % (2 * math.pi) - math.pi; t = cuts[i]
        if t == 0: line(cur, b); cur = b; continue
        s = (b[0] - math.cos(h0) * t, b[1] - math.sin(h0) * t); line(cur, s); R = t / math.tan(abs(d) / 2); sg = 1 if d > 0 else -1; cx, cz = s[0] - math.sin(h0) * R * sg, s[1] + math.cos(h0) * R * sg; n = max(2, int(abs(d) * R / step))
        for k in range(1, n + 1): h = h0 + d * k / n; out.append((cx + math.sin(h) * R * sg, cz - math.cos(h) * R * sg, h))
        cur = out[-1][:2]
    line(cur, P[-1]); return out, tight
def ring_pts(g): x0, z0, x1, z1 = g['box']; m = (x0 + x1) / 2; return [[m, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0], [m, z0]]
def rect(x, z, h, l0, l1, w0, w1=None):   # a turned box: from l0 behind to l1 ahead, w wide
    c, s = math.cos(h), math.sin(h); w1 = w0 if w1 is None else w1; return [(x + c * l - s * w, z + s * l + c * w) for l, w in ((l0, -w0), (l1, -w0), (l1, w1), (l0, w1))]
def shapes(veh, pts):   # the boxes a vehicle covers all along a path (tractor and trailer apart)
    v = VEH[veh]; out = []
    if 'trailer' in v:
        T, h = v['trailer'], pts[0][2]; ax = (pts[0][0] - math.cos(h) * T * .8, pts[0][1] - math.sin(h) * T * .8)
        for x, z, a in pts:
            th = math.atan2(z - ax[1], x - ax[0]); ax = (x - math.cos(th) * T * .8, z - math.sin(th) * T * .8); out.append((rect(x, z, a, -.6, v['l'] - .6, v['w'] / 2), rect(ax[0], ax[1], th, -T * .2, T * .8 + .2, v['w'] / 2)))
    else: out = [(rect(x, z, a, -v['l'] / 2, v['l'] / 2, v['w'] / 2),) for x, z, a in pts]
    return out
def poly_box_gap(p, b):   # how far a turned box is from an upright one (0 when they touch)
    def sat(A, B):
        g = -1e9
        for P, Q in ((A, B), (B, A)):
            for i in range(4):
                nx, nz = P[(i + 1) % 4][1] - P[i][1], P[i][0] - P[(i + 1) % 4][0]; L = math.hypot(nx, nz)
                if L < 1e-9: continue
                nx, nz = nx / L, nz / L; pa = [nx * q[0] + nz * q[1] for q in P]; qa = [nx * q[0] + nz * q[1] for q in Q]; g = max(g, min(qa) - max(pa), min(pa) - max(qa))
        return g
    return sat(p, [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])])
def banks(x):   # the river's two edges at x
    B = LAY['river']['banks']
    for a, b in zip(B, B[1:]):
        if a[0] <= x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); k = k * k * (3 - 2 * k); return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k
    return B[0][1:] if x < B[0][0] else B[-1][1:]
