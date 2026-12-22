# Act III (Levels 9-12): checks plans/act3_layout.json against the yard as built (tools/plan_base.mjs writes base.json and
# base.png), then draws the plans for approval.   python3 tools/plan_act3.py <baseDir> [A|B|C]
# The third argument is the beam store's build zone (the player chose one at Level 8): run it for all three.
#  - every new thing stands clear of everything solid already there and of the forklift lanes
#  - every work spot can be walked to from the yard by a man (0.54 m), and by a man with a trolley (1.2 m) where one is used
#  - every vehicle lane is clear for the vehicle's full width, with 1.2 m to spare where people walk beside it
#  - nothing new stands on a work spot or pad already there, and every spot that could be reached still can
#  - no work spot is under the crane
#  - walking distance and time (1.4 m/s) from each work spot to its tap, WC and mess
import json, sys, os, math
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
base = json.load(open(os.path.join(sys.argv[1], 'base.json'))); LAY = json.load(open('plans/act3_layout.json'))
CELL = .1; X0, Z0, X1, Z1 = -42, -24, 64, 34; NX, NZ = int((X1 - X0) / CELL), int((Z1 - Z0) / CELL)
problems = []; bad = lambda s: (problems.append(s), print('PROBLEM', s))
col = {k: b for k, b in base['col'] if k != 'store8'}
STORE = sys.argv[2] if len(sys.argv) > 2 else 'B'; PAD8 = dict(A=[-9.0, -14.3], B=[-22.9, .5], C=[-31.0, -5.2]); sx, sz = PAD8[STORE]; col['store8'] = [sx - 1.75, sz - 1.05, sx + 1.75, sz + 1.05]
F8 = dict(B=[[-20.2, -5.05], [-20.2, -3.0], [-22.9, -2.95], [-22.9, -1.8]], A=[[-20.2, -5.05], [-17.0, -5.0], [-14.8, -7.4], [-14.8, -13.2], [-11.6, -14.3]], C=[[-20.2, -5.05], [-23.4, -5.0], [-26.0, -7.4], [-26.4, -5.2], [-28.6, -5.2]])[STORE]   # fork8Route in game.js
def gap(b, c): return max(b[0] - c[2], c[0] - b[2], b[1] - c[3], c[1] - b[3])   # < 0: overlap
def grid(col, r):   # blocked cells for a round walker of radius r
    g = np.zeros((NX, NZ), bool); xs = X0 + (np.arange(NX) + .5) * CELL; zs = Z0 + (np.arange(NZ) + .5) * CELL
    for b in col.values():
        i0, i1 = np.searchsorted(xs, b[0] - r), np.searchsorted(xs, b[2] + r); j0, j1 = np.searchsorted(zs, b[1] - r), np.searchsorted(zs, b[3] + r)
        if i0 >= i1 or j0 >= j1: continue
        dx = np.maximum(np.maximum(b[0] - xs[i0:i1], xs[i0:i1] - b[2]), 0)[:, None]; dz = np.maximum(np.maximum(b[1] - zs[j0:j1], zs[j0:j1] - b[3]), 0)[None, :]
        g[i0:i1, j0:j1] |= dx * dx + dz * dz < r * r
    return g
def flood(g, at):   # walking distance (m) from a point to everywhere, 8 ways, no corner cutting
    idx = np.arange(NX * NZ).reshape(NX, NZ); R, C, D = [], [], []; s = (int((at[0] - X0) / CELL), int((at[1] - Z0) / CELL)); free = ~g; free[s[0] - 3:s[0] + 4, s[1] - 3:s[1] + 4] |= g[s] ; f = free
    for (a, b, w, k) in ((f[:-1], f[1:], 1, (idx[:-1], idx[1:])), (f[:, :-1], f[:, 1:], 1, (idx[:, :-1], idx[:, 1:])),
        (f[:-1, :-1] & f[1:, :-1] & f[:-1, 1:], f[1:, 1:], 2 ** .5, (idx[:-1, :-1], idx[1:, 1:])), (f[1:, :-1] & f[:-1, :-1] & f[1:, 1:], f[:-1, 1:], 2 ** .5, (idx[1:, :-1], idx[:-1, 1:]))):
        m = a & b; R.append(k[0][m]); C.append(k[1][m]); D.append(np.full(m.sum(), w * CELL))
    G = csr_matrix((np.concatenate(D), (np.concatenate(R), np.concatenate(C))), shape=(NX * NZ, NX * NZ)); return dijkstra(G, directed=False, indices=idx[s]).reshape(NX, NZ)
at = lambda d, p: d[int((p[0] - X0) / CELL), int((p[1] - Z0) / CELL)]
L4 = base['lane']; lanes = {f'yard lane {i}-{j}': {'pts': [L4['pts'][i], L4['pts'][j]], 'half': .62} for i, j in L4['links']}; lanes['beam truck to the store'] = {'pts': F8, 'half': .62}
WC = {'works WC': [-13.4, -8.6]}; MESS = {'works mess': [-8.8, -5.1]}
def segdist(b, p, q):   # least distance from a box to a segment (sampled every 5 cm)
    n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / .05)); return min(math.hypot(max(b[0] - x, 0, x - b[2]), max(b[1] - z, 0, z - b[3])) for x, z in ((p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n + 1)))
YARD = [5.0, 10.4]; report = []
def side(p, q, col, s):   # least clear width on one side of a lane, from its middle (6 m at most), and what is there
    n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / .1)); ux, uz = (q[0] - p[0]) / (n * .1), (q[1] - p[1]) / (n * .1); best = []
    for k in range(n + 1):
        x, z = p[0] + ux * k * .1, p[1] + uz * k * .1; t, who = 6, ''
        for nm, b in col.items():
            for u in np.arange(0, t, .05):
                if b[0] <= x - uz * s * u <= b[2] and b[1] <= z + ux * s * u <= b[3]: t, who = u, nm; break
        best.append((t, who))
    return best
SPOTS = {k: q for k, q in base['spots'].items()}; SPOTS.update({f'pad {q[0]}': q[2] for q in base['pads'] if q[2]})
was = flood(grid(col, .27), YARD) if True else None; OPEN = {k: q for k, q in SPOTS.items() if X0 < q[0] < X1 and Z0 < q[1] < Z1 and np.isfinite(was[int((q[0] - X0) / CELL), int((q[1] - Z0) / CELL)])}
for lv in ('9', '10', '11', '12'):
    L = LAY[lv]; print(f"--- {L['title']}")
    for k in L.get('remove', []): col.pop(k, None) or print('  (not in the yard:', k, ')')
    for k, (a, c) in L.get('cut', {}).items(): b = col[k]; b = list(b); b[1] = c; col[k] = b; print(f'  {k}: the fence comes down from z {a} to {c}')
    for g in L.get('gates', []):
        b = col.pop(g['fence']); a, c = g['span']; w = c - a; ax = 1 if g['axis'] == 'z' else 0
        lo, hi = list(b), list(b); lo[ax + 2] = a; hi[ax] = c; col[g['fence'] + 'L'] = lo; col[g['fence'] + 'R'] = hi
        for v in (a, c): m = (b[1 - ax] + b[3 - ax]) / 2; col[f"{g['id']}post{v}"] = [m - .2, v - .2, m + .2, v + .2] if ax else [v - .2, m - .2, v + .2, m + .2]
        print(f"  gate {g['id']}: {w:.1f} m between posts, {w - .4:.1f} m clear")
    isf = lambda k: 'ence' in k or 'meadow' in k or k[0] == 'c' and k[1:3].isdigit() or 'post' in k
    new = L.get('solid', {}); fam = lambda k: k.rstrip('0123456789').rstrip('NESWABCD')
    for k, b in new.items():
        for k2, c in col.items():
            if gap(b, c) < -.02 and not (fam(k) == fam(k2) and len(fam(k)) > 2) and not (isf(k) and isf(k2)): bad(f'{lv}: {k} stands in {k2} by {-gap(b, c):.2f} m')
        for n, q in OPEN.items():
            if max(b[0] - q[0], q[0] - b[2], b[1] - q[1], q[1] - b[3]) < .2: bad(f'{lv}: {k} covers {n} {q}, already in the yard')
        for n, l in lanes.items():
            for p, q in zip(l['pts'], l['pts'][1:]):
                d = segdist(b, p, q)
                if d < l['half'] + .1: bad(f'{lv}: {k} is {d:.2f} m from the middle of {n} (needs {l["half"] + .1:.2f})')
    col.update(new); keys = list(col)
    for i, k in enumerate(keys):   # a gap narrower than a man between a new thing and anything else
        if k not in new: continue
        for k2 in keys:
            if k2 == k or (k2 in new and keys.index(k2) < i): continue
            b, c = col[k], col[k2]; g = gap(b, c)
            if .05 < g < .54 and min(b[2], c[2]) - max(b[0], c[0]) > .3 or .05 < g < .54 and min(b[3], c[3]) - max(b[1], c[1]) > .3: print(f'  note: {g:.2f} m between {k} and {k2} (narrower than a man)')
    for n, l in L.get('lanes', {}).items():
        lanes[n] = l; mn, who = 9, ''
        for p, q in zip(l['pts'], l['pts'][1:]):
            for k, b in col.items():
                d = segdist(b, p, q)
                if d < mn and k not in ('coolbed',): mn, who = d, k
        print(f'  lane "{n}": nearest thing {who} {mn:.2f} m from its middle; {mn - l["half"]:.2f} m to spare');
        if mn < l['half'] + .1: bad(f'{lv}: lane {n} too close to {who}')
        if n == 'terminal forklift':   # people walk beside this one
            a = [(max(u[0], v[0]) - l['half'], u[1], v[1]) for p, q in zip(l['pts'], l['pts'][1:]) for u, v in zip(side(p, q, col, 1), side(p, q, col, -1))]; m = min(a); print(f'  lane "{n}": the walking strip beside it is {m[0]:.2f} m at its narrowest (between {m[1]} and {m[2]})')
            if m[0] < 1.18: bad(f'{lv}: only {m[0]:.2f} m to walk beside {n}')
        if 'load' in l:   # what it carries sticks out to its sides: 1.8 m each way for 3.6 m beams, from the given leg on
            hw, i0 = l['load']
            for p, q in list(zip(l['pts'], l['pts'][1:]))[i0:]:
                for k, b in col.items():
                    if k in ('coolbed',) or 'Rack' in k: continue
                    d = segdist(b, p, q)
                    if d < hw + .03: bad(f'{lv}: the load on {n} passes through {k} ({d:.2f} m from its middle, needs {hw})')
    man, cart = grid(col, .27), grid(col, .45); dm, dc = flood(man, YARD), flood(cart, YARD)
    for n, p in L.get('spots', {}).items():
        d = at(dm, p); r = [lv, n, p, d];
        if not np.isfinite(d): bad(f'{lv}: nobody can walk to {n} {p}')
        report.append(r)
        for ln, l in lanes.items():
            m = min(segdist([p[0], p[1], p[0], p[1]], a, b) for a, b in zip(l['pts'], l['pts'][1:]))
            if m < l['half'] + .27 and 'coil bay repair' not in n and "Ma P" not in n: bad(f'{lv}: {n} stands in {ln} ({m:.2f} m from its middle)')
    for n, p in L.get('cartSpots', {}).items():
        if not np.isfinite(at(dc, p)): bad(f'{lv}: no trolley can get to {n} {p}')
        else: print(f'  trolley to {n}: {at(dc, p):.0f} m from the main gate')
    for n, q in OPEN.items():
        if not np.isfinite(at(dm, q)): bad(f'{lv}: {n} {q} can no longer be walked to')
    for n, u in L.get('under', {}).items():
        for m, p in L['spots'].items():
            if u[0] < p[0] < u[2] and u[1] < p[1] < u[3]: bad(f'{lv}: {m} is under {n}')
    if lv == '9': WC['east WC'] = L['spots']['east WC doors']; MESS['east mess cabin'] = L['spots']['east mess cabin']
    if lv == '11': WC['lab WC'] = L['spots']['lab WC doors']
    if lv == '12': WC['terminal WC'] = L['spots']['terminal WC doors']
    LAST = man
fw = {n: flood(LAST, p) for n, p in WC.items()}; fm = {n: flood(LAST, p) for n, p in MESS.items()}
print('\nwork spot | from the main gate | nearest WC and tap | nearest mess'); out = []
for lv, n, p, d in report:
    w = min(fw, key=lambda k: at(fw[k], p)); m = min(fm, key=lambda k: at(fm[k], p)); a, b = at(fw[w], p), at(fm[m], p); out.append([lv, n, round(float(d), 1), w, round(float(a), 1), m, round(float(b), 1), round(float(b) / 1.4)])
    print(f'L{lv} {n} | {d:.0f} m | {w} {a:.0f} m | {m} {b:.0f} m, {b / 1.4:.0f} s')
json.dump(out, open(os.path.join(sys.argv[1], 'walks.json'), 'w'))
print(f'\nPLAN CLEAN (beam store in zone {STORE})' if not problems else f'\n{len(problems)} PROBLEMS')
