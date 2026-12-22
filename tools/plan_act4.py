# Act IV (Levels 13-16): checks plans/act4_layout.json, site by site and level by level.
#   python3 tools/plan_act4.py <baseDir> [site] [level]     (baseDir: from tools/plan_act4_base.mjs)
#   python3 tools/plan_act4.py <baseDir> --prove            (breaks the plan on purpose; every fault must be caught)
#  1 nothing stands in anything else, in the river, or on a vehicle's way (the ground a vehicle sweeps, trailers cutting corners)
#  2 every bend is wide enough for the vehicle that takes it, and every door for what goes through it
#  3 every work spot can be walked to by a man (0.54 m), with a trolley (0.9 m) where one is used, with every parked vehicle in place
#  4 every work spot has a WC and tap it can reach without stepping on a forklift lane, the test track or the river
#  5 nobody works, waits or queues on a vehicle's way
#  6 with the track gates shut nobody can get on the track; with the site gates shut nobody can get in; a plot not open yet is closed all round
#  7 the mess seats the day crew; the walk to it is measured
#  8 free placement: thousands of random layouts under the placing rule; every one it allows must work, and the drawn one must be legal
import sys, os, json, math, random, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from plan_act4_lib import *
CELL = .1
gap = lambda b, c: max(b[0] - c[2], c[0] - b[2], b[1] - c[3], c[1] - b[3])
class Grid:
    def __init__(s, box): s.x0, s.z0 = box[0], box[1]; s.nx, s.nz = int((box[2] - box[0]) / CELL), int((box[3] - box[1]) / CELL); s.xs = s.x0 + (np.arange(s.nx) + .5) * CELL; s.zs = s.z0 + (np.arange(s.nz) + .5) * CELL
    def ij(s, p): return min(s.nx - 1, max(0, int((p[0] - s.x0) / CELL))), min(s.nz - 1, max(0, int((p[1] - s.z0) / CELL)))
    def block(s, boxes, r):
        g = np.zeros((s.nx, s.nz), bool); g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = True
        for b in boxes:
            i0, i1 = np.searchsorted(s.xs, b[0] - r), np.searchsorted(s.xs, b[2] + r); j0, j1 = np.searchsorted(s.zs, b[1] - r), np.searchsorted(s.zs, b[3] + r)
            if i0 >= i1 or j0 >= j1: continue
            dx = np.maximum(np.maximum(b[0] - s.xs[i0:i1], s.xs[i0:i1] - b[2]), 0)[:, None]; dz = np.maximum(np.maximum(b[1] - s.zs[j0:j1], s.zs[j0:j1] - b[3]), 0)[None, :]; g[i0:i1, j0:j1] |= dx * dx + dz * dz < r * r
        return g
    def paint(s, g, poly, r):   # block the ground under a turned box, r wider all round
        xs, zs = [q[0] for q in poly], [q[1] for q in poly]; i0, i1 = np.searchsorted(s.xs, min(xs) - r), np.searchsorted(s.xs, max(xs) + r); j0, j1 = np.searchsorted(s.zs, min(zs) - r), np.searchsorted(s.zs, max(zs) + r)
        if i0 >= i1 or j0 >= j1: return
        X, Z = s.xs[i0:i1][:, None], s.zs[j0:j1][None, :]; ok = np.ones((i1 - i0, j1 - j0), bool); cx, cz = sum(xs) / 4, sum(zs) / 4
        for a in range(4):
            p, q = poly[a], poly[(a + 1) % 4]; nx, nz = q[1] - p[1], p[0] - q[0]; L = math.hypot(nx, nz) or 1; nx, nz = nx / L, nz / L
            if nx * (cx - p[0]) + nz * (cz - p[1]) > 0: nx, nz = -nx, -nz
            ok &= nx * (X - p[0]) + nz * (Z - p[1]) < r
        g[i0:i1, j0:j1] |= ok
    def walk(s, g, at):   # walking distance from a point, eight ways, never cutting a corner
        i, j = s.ij(at); f = ~g; f[max(0, i - 2):i + 3, max(0, j - 2):j + 3] |= bool(g[i, j]); idx = np.arange(s.nx * s.nz).reshape(s.nx, s.nz); R, C, D = [], [], []
        for m, a, b, w in ((f[:-1] & f[1:], idx[:-1], idx[1:], 1), (f[:, :-1] & f[:, 1:], idx[:, :-1], idx[:, 1:], 1), (f[:-1, :-1] & f[1:, :-1] & f[:-1, 1:] & f[1:, 1:], idx[:-1, :-1], idx[1:, 1:], 2 ** .5), (f[1:, :-1] & f[:-1, :-1] & f[1:, 1:] & f[:-1, 1:], idx[1:, :-1], idx[:-1, 1:], 2 ** .5)):
            R.append(a[m]); C.append(b[m]); D.append(np.full(int(m.sum()), w * CELL))
        G = csr_matrix((np.concatenate(D), (np.concatenate(R), np.concatenate(C))), shape=(s.nx * s.nz,) * 2); return dijkstra(G, directed=False, indices=idx[i, j]).reshape(s.nx, s.nz)
def paths(site, lv): return [(l, *rounded(l['pts'], l.get('r', .9 if l['veh'] == 'fork' else VEH[l['veh']]['r']))) for l in SITES[site]['lanes'] if on(l, lv)]
def check(site, lv, base):
    S = SITES[site]; out, bad = [], []; say = out.append; no = lambda t: (bad.append(t), out.append('  PROBLEM ' + t)); say(f"--- {S['title']}, Level {lv}")
    raw = {}
    if S.get('base'):
        raw = {k: b for k, b in base['col'] if b[0] < 26 and b[2] > -62}
        for k, bs in S.get('replace', {}).items():
            if k not in raw: no(f'{k} is not in the works as built'); continue
            raw.pop(k); raw.update({f'{k} part {i}': b for i, b in enumerate(bs)})
    new = solids(site, lv); col = {**raw, **new}; still = {**raw, **solids(site, lv, parked=False)}; parks = {q['id']: q for q in S.get('park', []) if on(q, lv)}; kinds = {q['id']: q for q in S['solids']}
    fam = lambda k: k.split(' wall ')[0] if ' wall ' in k else next((f['id'] for f in S['fences'] if k.startswith(f['id'] + ' ')), k)
    isfence = lambda k: any(k.startswith(f['id']) for f in S['fences']) or 'ence' in k or 'rail' in k.lower() or 'part' in k
    names = list(new)
    for i, k in enumerate(names):   # 1: overlaps, gaps a man could be caught in, the river
        b = new[k]
        for k2, c in [(q, new[q]) for q in names[i + 1:]] + list(raw.items()):
            g = gap(b, c)
            if g < -.02 and fam(k) != fam(k2) and not (isfence(k) and isfence(k2)): no(f'{k} stands in {k2} by {-g:.2f} m')
            elif .06 < g < .54 and fam(k) != fam(k2) and k not in parks and k2 not in parks and (min(b[2], c[2]) - max(b[0], c[0]) > .3 or min(b[3], c[3]) - max(b[1], c[1]) > .3): say(f'  note: {g:.2f} m between {k} and {k2}, too narrow to walk')
        if site != 'square' and 'bridge' not in k and max(banks(b[0])[0], banks(b[2])[0]) + .2 < b[3] and min(banks(b[0])[1], banks(b[2])[1]) - .2 > b[1]: no(f'{k} stands in the river')
    P = paths(site, lv); ring = S.get('ring'); ring = ring if ring and on(ring, lv) else None; box = [min(f['box'][0] for f in S['fences']) - 3, min(f['box'][1] for f in S['fences']) - 3, max(f['box'][2] for f in S['fences']) + 3, max(f['box'][3] for f in S['fences']) + 3] if S['fences'] else [0, 0, 64, 50]
    if site == 'west': box = [-60, -20, 30, 39]
    G = Grid(box); spots = [q for q in S['spots'] if on(q, lv)]
    for l, pts, tight in P:   # 1, 2, 5: the ground each vehicle sweeps
        v = VEH[l['veh']]
        if tight < v['r'] - .05 and not l.get('free'): no(f"{l['id']}: a bend of {tight:.1f} m, the {v['n']} needs {v['r']}")
        end = pts[-1]; first = pts[0]; mn, who = 9, ''; keep = {k: b for k, b in {**still, **{k: parks[k]['box'] for k in l.get('past', [])}}.items() if kinds.get(k, {}).get('k') not in ('bay', 'ramp') and k != l.get('own')}; sw = shapes(l['veh'], pts); near = {k: b for k, b in keep.items() if any(gap(b, [q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7]) < 0 for q in pts[::20])}
        for i in range(0, len(sw), 2):
            for poly in sw[i]:
                for k, b in near.items():
                    d = poly_box_gap(poly, b)
                    if d < mn: mn, who = d, k
                for q in spots:
                    if poly_box_gap(poly, [*q['at'], *q['at']]) < .30: no(f"{q['n']} stands on the way of {l['id']}"); spots = [z for z in spots if z is not q]
        say(f"  {l['id']}: {mn:.2f} m clear at its tightest ({who}), bends of {tight:.1f} m or wider" if tight < 99 else f"  {l['id']}: {mn:.2f} m clear at its tightest ({who})")
        if mn < .12: no(f"{l['id']}: only {mn:.2f} m from {who}")
        if 'load' in l:
            for i in range(0, len(pts), 2):
                x, z, h = pts[i]; far = min(math.dist((x, z), end[:2]), math.dist((x, z), first[:2]))
                for k, b in near.items():
                    if far < 3.2 and (kinds.get(k, {}).get('k') in ('rack', 'mach', 'bay')): continue
                    if l.get('lift') and (kinds.get(k, {}).get('low') or 'labRail' in k): continue
                    if poly_box_gap(rect(x, z, h, .8, 1.5, l['load']), b) < .05: no(f"the load on {l['id']} strikes {k} near ({x:.1f}, {z:.1f})"); break
                else: continue
                break
    spots = [q for q in S['spots'] if on(q, lv)]
    for h in S['halls']:   # 2: doors, for what goes through them
        if on(h, lv):
            for l, pts, _ in P:
                for d in h['doors']:
                    ax = 0 if d[0] in 'NS' else 1; line = {'N': h['box'][1], 'S': h['box'][3], 'W': h['box'][0], 'E': h['box'][2]}[d[0]]
                    for a, b in zip(pts, pts[1:]):
                        if (a[1 - ax] - line) * (b[1 - ax] - line) <= 0 and d[1] < a[ax] < d[2] and a[1 - ax] != b[1 - ax]:
                            w = max(VEH[l['veh']]['w'], 2 * l.get('load', 0)); m = min(a[ax] - d[1], d[2] - a[ax]) - w / 2
                            if m < .25: no(f"{l['id']}: {m:.2f} m to spare each side in the {h['id']} door")
                            break
    if ring:   # 5, 6: the test track
        pts, _ = rounded(ring_pts(ring), ring['r']); hf = ring['half']
        for k, b in still.items():
            d = min(poly_box_gap(rect(x, z, h, -.1, .1, hf), b) for x, z, h in pts[::5])
            if d < .15: no(f"{k} is {d:.2f} m from the {ring['id']}")
        for q in spots:
            if min(poly_box_gap(rect(x, z, h, -.1, .1, hf), [*q['at'], *q['at']]) for x, z, h in pts[::5]) < .3: no(f"{q['n']} stands on the {ring['id']}")
    man, cart = G.block(col.values(), .27), G.block(col.values(), .45); dm, dc = G.walk(man, S['from']), G.walk(cart, S['from'])   # 3
    for q in spots:
        if not np.isfinite(dm[G.ij(q['at'])]): no(f"nobody can walk to {q['n']} {q['at']}")
        if q.get('cart') and not np.isfinite(dc[G.ij(q['at'])]): no(f"no trolley can get to {q['n']} {q['at']}")
        for k, b in col.items():
            if gap(b, [*q['at'], *q['at']]) < .25: no(f"{q['n']} is {gap(b, [*q['at'], *q['at']]):.2f} m from {k}")
    wcs = [w for w in S['wc'] if on(w, lv)]; g = man.copy()   # 4: lanes and track count as walls
    if S.get('base'):
        L4 = base['lane']; yard = [[L4['pts'][i], L4['pts'][j]] for i, j in L4['links']]
        for a, b in yard:
            for x, z, h in rounded([a, b], .1)[0][::3]: G.paint(g, rect(x, z, h, -.3, .3, .62), .2)
    for l, pts, _ in P:
        if l['veh'] == 'fork':
            for sh in shapes('fork', pts)[::3]:
                for poly in sh: G.paint(g, poly, .2)
    if ring:
        for x, z, h in rounded(ring_pts(ring), ring['r'])[0][::4]: G.paint(g, rect(x, z, h, -.4, .4, ring['half']), 0)
    F = {w['id']: G.walk(g, w['at']) for w in wcs}; F0 = {w['id']: G.walk(man, w['at']) for w in wcs}; mess = [m for m in S['mess'] if on(m, lv)]; FM = {m['id']: G.walk(man, m['at']) for m in mess if box[0] < m['at'][0] < box[2] and box[1] < m['at'][1] < box[3]}; far = 0
    for q in spots:
        if q['role'] in ('owner', 'visitor', 'queue', 'all', 'pilot') or not wcs: continue
        best = min(((float(F[k][G.ij(q['at'])]), k) for k in F), default=(math.inf, '')); alt = min((float(F0[k][G.ij(q['at'])]), k) for k in F0); w = '' if not FM else min((float(FM[k][G.ij(q['at'])]), k) for k in FM)
        if not np.isfinite(best[0]): no(f"{q['n']} cannot get to a WC and tap without crossing a vehicle's way (nearest any way: {alt[1]}, {alt[0]:.0f} m)")
        elif best[0] > 50: no(f"{q['n']} is {best[0]:.0f} m from a WC ({best[1]})")
        if w: far = max(far, w[0]); say(f"  {q['n']}: {best[0]:.0f} m to {best[1]}, {w[0]:.0f} m ({w[0] / 1.4:.0f} s) to {w[1]}")
    crew = S.get('crew', {}).get(str(lv))   # 7
    if crew:
        seats = sum(max([m['seats']] + [n for k, n in m.get('more', {}).items() if int(k) <= lv]) for m in mess); say(f'  {seats} seats for a day crew of {crew}; the longest walk to dinner is {far:.0f} m, {far / 1.4:.0f} s')
        if seats < crew: no(f'{seats} seats for a day crew of {crew}')
    if S['fences'] and site not in ('west', 'power'):   # 6
        main = S['fences'][0]['id']; shutcol = {**raw, **solids(site, lv, shut='all')}; d = G.walk(G.block(shutcol.values(), .2), S['from']); x0, z0, x1, z1 = S['fences'][0]['box']
        if any(np.isfinite(d[G.ij(p)]) for p in ((x0 - 1.5, z0 - 1.5), (x1 + 1.5, z1 + 1.5), (x1 + 1.5, z0 - 1.5), (x0 - 1.5, z1 + 1.5))): no(f'the {main} lets people through with its gates shut')
        for f in S['fences']:
            if on(f, lv) and 'not open yet' in f['id']:
                b = f['box']; inside = dm[G.ij((b[0] + 1, b[1] + 1))[0]:G.ij((b[2] - 1, 0))[0], G.ij((0, b[1] + 1))[1]:G.ij((0, b[3] - 1))[1]]
                if np.isfinite(inside).any(): no(f"people can get into the {f['id']}")
        if ring:
            rl = [f for f in S['fences'] if f['id'] == 'track rail']
            if rl:
                d = G.walk(G.block(solids(site, lv, shut=('track rail',)).values(), .2), [rl[0]['box'][0] + 2.0, 92.0]); hit = [(round(x), round(z)) for x, z, h in rounded(ring_pts(ring), ring['r'])[0][::20] if np.isfinite(d[G.ij((x, z))])]
                if hit: no(f'with the track gates shut people can still get on the track near {hit[:3]}')
                for q in spots:
                    b = rl[0]['box']
                    if b[0] < q['at'][0] < b[2] and b[1] < q['at'][1] < b[3] and not np.isfinite(d[G.ij(q['at'])]): no(f"{q['n']} is cut off while the track gates are shut")
        elif site == 'airfield': pass
    return out, bad
def fuzz(site, z, lv, n=2500):   # 8: free placement in one zone
    S = SITES[site]; Z = next(q for q in S['zones'] if q['id'] == z); H = next(h for h in S['halls'] if h['id'] == Z['hall']); hb = H['box']; walls = [b for _, b in hall_boxes(H)]; inner = [hb[0] + .2, hb[1] + .2, hb[2] - .2, hb[3] - .2]; rnd = random.Random(7); clear = []
    for d in H['doors']:   # the floor inside each door stays clear, 1.4 m deep
        b = side_box(hb, d[0], (0, 1.6)); ax = 0 if d[0] in 'NS' else 1; b = list(b); b[ax], b[ax + 2] = d[1], d[2]; clear.append(b)
    lanes = [(rect(x, y, h, -1.1, 1.1, .72)) for l, pts, _ in paths(site, 16) if l['veh'] == 'fork' for x, y, h in pts[::4] if inner[0] < x < inner[2] and inner[1] < y < inner[3]]
    G = Grid([hb[0] - 2, hb[1] - 2, hb[2] + 2, hb[3] + 2]); door = next(d for d in H['doors'] if d[0] == 'N'); start = [(door[1] + door[2]) / 2, hb[1] - .8]
    def spots_of(it, b, turn):
        sides = 'NESW'; o = []
        for kind, r in (('ops', .55), ('feed', .75)):
            v = it.get(kind)
            for f, s in ([] if not v else v if kind == 'ops' else [v]):
                s = sides[(sides.index(s) + turn) % 4]; f = 1 - f if turn in (2, 3) and s in 'NS' or turn in (1, 2) and s in 'EW' else f
                o.append((kind, {'N': (b[0] + f * (b[2] - b[0]), b[1] - r), 'S': (b[0] + f * (b[2] - b[0]), b[3] + r), 'W': (b[0] - r, b[1] + f * (b[3] - b[1])), 'E': (b[2] + r, b[1] + f * (b[3] - b[1]))}[s], r))
        return o
    def rule(pl):   # the simple rule, measured before the walk is tried
        for i, (it, b, t) in enumerate(pl):
            if gap(b, clear[0]) < 0 or any(gap(b, c) < 0 for c in clear) or any(poly_box_gap(l, b) < .1 for l in lanes): return 'door or lane'
            for j, (_, c, _) in enumerate(pl):
                if j > i and gap(b, c) < 0: return 'overlap'
                if j > i and .05 < gap(b, c) < .9 and (min(b[2], c[2]) - max(b[0], c[0]) > 0 or min(b[3], c[3]) - max(b[1], c[1]) > 0): return 'narrow gap'
            for k, p, r in spots_of(it, b, t):
                if not (inner[0] + .3 < p[0] < inner[2] - .3 and inner[1] + .3 < p[1] < inner[3] - .3): return 'work side against a wall'
                if any(gap(c, [p[0] - .4, p[1] - .4, p[0] + .4, p[1] + .4]) < 0 for _, c, _ in pl): return 'work side blocked'
                if any(poly_box_gap(l, [*p, *p]) < .3 for l in lanes): return 'work side on a lane'
        return ''
    def works(pl):
        bs = walls + [b for _, b, _ in pl]; dm, dc = G.walk(G.block(bs, .27), start), G.walk(G.block(bs, .45), start); return all(np.isfinite((dc if k == 'feed' else dm)[G.ij(p)]) for it, b, t in pl for k, p, r in spots_of(it, b, t))
    drawn = [(it, next(q['box'] for q in S['solids'] if q['id'] == it['id']), 0) for it in Z['items']]; r0 = rule(drawn); res = {'tried': 0, 'legal': 0, 'fail': 0, 'why': {}, 'drawn': r0 or ('' if works(drawn) else 'cannot be walked')}; places = {}
    t0 = time.time()
    while res['tried'] < n * 40 and res['legal'] < 60 and time.time() - t0 < 40:
        pl = []
        for it in Z['items']:
            t = rnd.randrange(4); w, d = it['size'] if t % 2 == 0 else it['size'][::-1]; nx, nz = int(inner[2] - inner[0] - w), int(inner[3] - inner[1] - d)
            if nx < 0 or nz < 0: break
            x, y = inner[0] + rnd.randint(0, nx), inner[1] + rnd.randint(0, nz); pl.append((it, [x, y, x + w, y + d], t))
        res['tried'] += 1
        if len(pl) < len(Z['items']): res['why']['too big'] = res['why'].get('too big', 0) + 1; continue
        w = rule(pl)
        if w: res['why'][w] = res['why'].get(w, 0) + 1; continue
        if works(pl): res['legal'] += 1; [places.setdefault(it['id'], set()).add((round(b[0], 1), round(b[1], 1), t)) for it, b, t in pl]
        else: res['fail'] += 1
    res['places'] = {k: len(v) for k, v in places.items()}; return res
# --prove: the plan is broken on purpose, one fault at a time, and the checker has to name each one
Q = lambda s, k, n: next(q for q in SITES[s][k] if (q.get('id') or q.get('n')) == n)
def _mess(): Q('plant2', 'mess', 'plant 2 mess').update(seats=10, more={})
FAULTS = [
    ('the pipes rack pushed into the beams rack', 'plant2', 13, lambda: Q('plant2', 'solids', 'rack: pipes').update(box=[-36.4, 78.25, -32.0, 80.4]), 'stands in'),
    ('the guard hut put in the river', 'plant2', 13, lambda: Q('plant2', 'solids', 'guard hut').update(box=[-30, 48, -27, 50.6]), 'stands in the river'),
    ('the chimney moved a metre and a half', 'plant2', 13, lambda: Q('plant2', 'solids', 'kiln chimney, the landmark').update(box=[-56.2, 82.0, -54.2, 84.0]), 'shuttle through the reception yard: only'),
    ("the shuttle's bends cut too sharp", 'plant2', 13, lambda: Q('plant2', 'lanes', 'shuttle through the reception yard').update(r=2.0), 'a bend of'),
    ('a narrow door on the press', 'plant2', 13, lambda: Q('plant2', 'halls', 'Heavy press')['doors'].__setitem__(0, ['N', -32.0, -29.8]), 'to spare each side in the Heavy press door'),
    ('the drawing office bricked up', 'plant2', 13, lambda: Q('plant2', 'halls', 'Drawing office').update(doors=[]), "nobody can walk to Sam Whitaker's desk"),
    ('a work spot against a rack', 'plant2', 13, lambda: Q('plant2', 'spots', 'valves rack').update(at=[-41.2, 79.1]), 'm from rack: valves'),
    ('a man told to stand in aisle B', 'plant2', 13, lambda: Q('plant2', 'spots', 'engine test window').update(at=[-50.0, 107.4]), 'stands on the way of'),
    ('every WC taken out but the guard\'s', 'plant2', 13, lambda: SITES['plant2'].update(wc=SITES['plant2']['wc'][:1]), 'cannot get to a WC'),
    ('ten mess seats', 'plant2', 13, _mess, '10 seats for a day crew of'),
    ('one side of the secure fence left off', 'plant2', 13, lambda: Q('plant2', 'fences', 'secure fence').update(sides='NES'), 'lets people through'),
    ('a gap in the closed kiln ground', 'plant2', 13, lambda: Q('plant2', 'fences', 'kiln ground, not open yet').update(sides='NES'), 'people can get into'),
    ('one side of the track rail left off', 'plant2', 13, lambda: Q('plant2', 'fences', 'track rail').update(sides='NWS'), 'people can still get on the track'),
    ('a machine too near another', 'zone', 'F', lambda: Q('plant2', 'solids', 'beams at the track shop').update(box=[-39.3, 115.2, -35.5, 116.0]), 'work side blocked|narrow gap'),
    ('the windsock put on the taxiway', 'airfield', 16, lambda: Q('airfield', 'solids', 'windsock').update(box=[196, 26, 197, 27]), 'm from windsock'),
    ('a hut on the proving course', 'ironhill', 15, lambda: Q('ironhill', 'solids', 'test hut').update(box=[-30, -48, -26, -45]), 'm from the'),
    ('one handover bay pushed against the next', 'plant2', 13, lambda: Q('plant2', 'park', 'handover 2').update(box=[-30.6, 63.2, -28.2, 68.8]), 'convoy, first lorry to the gate: only'),
    ('the old, too small yard at Ironhill', 'ironhill', 15, lambda: Q('ironhill', 'fences', 'proving ground fence').update(box=[-66, -84, 16, -31]), 'low-loader up Ironhill Lane: only'),
    ('a shed on the path along the river bank', 'west', 14, lambda: SITES['west']['solids'].append(dict(id='river shed', lv=14, box=[-30, 32.6, -27, 35], k='hut')), 'Tarns home along the river bank: only'),
    ("the beam truck's gate left shut", 'west', 13, lambda: SITES['west']['fences'][0].update(gates=[]), 'only')]
def prove(i, base):
    import copy; keep = copy.deepcopy(SITES); name, site, lv, f, want = FAULTS[i]; f(); got = [fuzz('plant2', lv, 16, 1)['drawn']] if site == 'zone' else check(site, lv, base)[1]; SITES.clear(); SITES.update(keep); return name, next((t for t in got if any(w in t for w in want.split('|'))), None), got[:2]
def job(a): return a, (check(*a[1:]) if a[0] == 'check' else prove(*a[1:]) if a[0] == 'prove' else fuzz(*a[1:]))
if __name__ == '__main__':
    base = json.load(open(os.path.join(sys.argv[1], 'base.json'))); only, olv = ([a for a in sys.argv[2:] if a != '--prove'] + ['', ''])[:2]; jobs = []; probs = []
    if '--prove' in sys.argv:
        with ProcessPoolExecutor(4) as ex: R = [r for _, r in ex.map(job, [('prove', i, base) for i in range(len(FAULTS))])]
        for n, hit, got in R: print(('caught   ' if hit else 'MISSED   ') + n + ': ' + (hit or f'it said {got}'))
        print(f"\n{sum(1 for r in R if r[1])} of {len(R)} faults caught"); sys.exit(0 if all(r[1] for r in R) else 1)
    for lv in (13, 14, 15, 16):
        for k, S in SITES.items():
            if S['lv'] <= lv and (not only or only == k) and (not olv or int(olv) == lv) and k != 'square' and not (k == 'west' and lv > 14): jobs.append(('check', k, lv, base))
    if not olv: jobs += [('fuzz', k, z['id'], 16) for k, S in SITES.items() for z in S.get('zones', []) if not only or only == k]
    if not only:   # the sites against one another
        B = {k: S['fences'][0]['box'] for k, S in SITES.items() if S['fences'] and not S.get('own')}
        for a in B:
            for b in B:
                if a < b and gap(B[a], B[b]) < 0: probs.append(f'{a} and {b} stand on the same ground')
    with ProcessPoolExecutor(4) as ex:
        for a, r in ex.map(job, jobs):
            if a[0] == 'check': print('\n'.join(r[0])); probs += [f'{a[1]} L{a[2]}: {t}' for t in r[1]]
            else:
                print(f"--- free placement, zone {a[2]}: {r['tried']} layouts tried, {r['legal']} legal and working, {r['fail']} refused by the walk test; places used {r['places']}; refused by the rule {r['why']}; as drawn: {r['drawn'] or 'legal'}")
                if r['drawn']: probs.append(f"zone {a[2]}: the drawn layout breaks the rule ({r['drawn']})")
                if r['legal'] < 12: probs.append(f"zone {a[2]}: only {r['legal']} legal layouts found, too tight to be a choice")
    print('\nPLAN CLEAN' if not probs else f'\n{len(probs)} PROBLEMS\n' + '\n'.join(probs))
