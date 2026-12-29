// The true shortest way over the works' ground (build 0.72, a player's Level 8 picture: the owner in dock 2's yard, next to
// his car park, crossed Mill Road, walked along the front fence to the main gate and crossed the road again).
// The net of way points (findPath's own) is quick, but it has holes: a lamp post or a beacon on the pavement, a gap between
// two machines with no way point in it. Where there is a hole it goes round, however far that is. So every answer of the net
// that is clearly longer than the straight line is held against a search of the ground itself, laid out in 20 cm squares:
// the shorter one wins, and a way the net does not know at all is found. One rule, for everybody who walks.
const ST = .2, BODY = .27, SLIM = .13, NEARW = .42, SNAP = 1.1, EPS = 1e-4;
export function makeWay(G){
  let nx = 0, nz = 0, x0 = 0, z0 = 0, kind = null, strip = null, sum = -1, q = 0, g = null, came = null, seen = null, done = null, dyn = null, dynN = 0;
  let hk = new Float32Array(4096), hv = new Int32Array(4096), hn = 0; const memo = new Map(), stat = { asked:0, held:0, searched:0, better:0, found:0, built:0, ms:0, maxMs:0, all:false };
  const X = i => x0 + (i + .5) * ST, Z = j => z0 + (j + .5) * ST;
  // the ground: 0 solid (a person does not fit), 1 a squeeze, 2 beside something, 3 clear
  function mark(b, r, k){ const [a, c, d, e] = b, i0 = Math.max(0, Math.floor((a - r - x0) / ST)), i1 = Math.min(nx - 1, Math.floor((d + r - x0) / ST)), j0 = Math.max(0, Math.floor((c - r - z0) / ST)), j1 = Math.min(nz - 1, Math.floor((e + r - z0) / ST));
    for (let j = j0; j <= j1; j++) { const z = Z(j), dz = z < c ? c - z : z > e ? z - e : 0; for (let i = i0; i <= i1; i++) { const x = X(i), dx = x < a ? a - x : x > d ? x - d : 0; if (dx * dx + dz * dz < r * r && kind[j * nx + i] > k) kind[j * nx + i] = k; } } }
  function build(){ sum = G.ver(); memo.clear(); stat.built++; const b = G.bounds(), nx1 = Math.ceil((b[1] - b[0]) / ST), nz1 = Math.ceil((b[3] - b[2]) / ST); x0 = b[0]; z0 = b[2]; nx = nx1; nz = nz1; const n = nx * nz;
    if (!g || g.length < n) { g = new Float32Array(n); came = new Int32Array(n); seen = new Uint32Array(n); done = new Uint32Array(n); dyn = new Uint32Array(n); q = 0; dynN = 0; }
    kind = new Uint8Array(n).fill(G.open ? 0 : 3); strip = new Uint8Array(n); const B = G.solid();
    if (G.open) for (const [a, c, d, e] of G.open()) for (let j = Math.max(0, Math.ceil((c - z0) / ST - .5)); j < nz && Z(j) < e; j++) for (let i = Math.max(0, Math.ceil((a - x0) / ST - .5)); i < nx && X(i) < d; i++) kind[j * nx + i] = 3;   // (only the ground he may walk on, 0.82)
    for (const s of B) mark(s, NEARW, 2); for (const s of B) mark(s, BODY, 1); for (const s of B) mark(s, G.slim || SLIM, 0);
    for (const [a, c, d, e] of G.strips()) for (let j = Math.max(0, Math.ceil((c - z0) / ST - .5)); j < nz && Z(j) < e; j++) for (let i = Math.max(0, Math.ceil((a - x0) / ST - .5)); i < nx && X(i) < d; i++) strip[j * nx + i] = 1; }
  // the square to set off from or to arrive at: the nearest one a person fits in, with nothing between
  function snap(x, z, free, last = false){ const own = last || G.strips().some(([a, c, d, e]) => x > a && x < d && z > c && z < e); let best = -1, bd = 1e9; const m = Math.ceil(SNAP / ST), ci = Math.floor((x - x0) / ST), cj = Math.floor((z - z0) / ST);
    for (let b = -m; b <= m; b++) for (let a = -m; a <= m; a++) { const i = ci + a, j = cj + b; if (i < 0 || j < 0 || i >= nx || j >= nz) continue; const c = j * nx + i; if (!kind[c] || dyn[c] === dynN || strip[c] && !own && !free) continue;
      const d = Math.hypot(X(i) - x, Z(j) - z) + (kind[c] === 1 ? .3 : 0); if (d < bd && d < SNAP && !G.solidBetween(x, z, X(i), Z(j))) { bd = d; best = c; } }
    return best < 0 && !own ? snap(x, z, free, true) : best; }   // (squeezed in between a thing and the lorries' ground: set off over that)
  function push(k, v){ if (hn === hk.length) { const a = new Float32Array(hn * 2), b = new Int32Array(hn * 2); a.set(hk); b.set(hv); hk = a; hv = b; } let i = hn++; while (i) { const p = (i - 1) >> 1; if (hk[p] <= k) break; hk[i] = hk[p]; hv[i] = hv[p]; i = p; } hk[i] = k; hv[i] = v; }
  function pop(){ const v = hv[0], k = hk[--hn], w = hv[hn]; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && hk[c + 1] < hk[c]) c++; if (hk[c] >= k) break; hk[i] = hk[c]; hv[i] = hv[c]; i = c; } hk[i] = k; hv[i] = w; return v; }
  const COST = [0, 1.8, 1.06, 1], DI = [1, -1, 0, 0, 1, 1, -1, -1], DJ = [0, 0, 1, -1, 1, -1, 1, -1];
  // squares from s to e, or null. A walk may leave the lorries' ground, the road or a verge it starts on, never step onto it; only when the place itself lies there: then that piece of it is open to him
  function search(s, e, free, most){ const n = ++q, ei = e % nx, ej = (e / nx) | 0, h = c => { const a = Math.abs(c % nx - ei), b = Math.abs(((c / nx) | 0) - ej); return (a > b ? a + .4142 * b : b + .4142 * a) * ST; };
    const goal = strip[e] ? G.strips().filter(([a, c, d, f]) => X(ei) > a && X(ei) < d && Z(ej) > c && Z(ej) < f) : null, home = (i, j) => !!goal && goal.some(([a, c, d, f]) => X(i) > a && X(i) < d && Z(j) > c && Z(j) < f);
    hn = 0; g[s] = 0; seen[s] = n; came[s] = -1; push(h(s), s); let steps = 0;
    while (hn) { const f = hk[0], c = pop(); if (done[c] === n) continue; if (c === e) { const r = []; for (let k = e; k >= 0; k = came[k]) r.push(k); return r.reverse(); } if (f > most || ++steps > 60000) return null; done[c] = n; const i = c % nx, j = (c / nx) | 0, gc = g[c], sc = strip[c];
      for (let d = 0; d < 8; d++) { const a = i + DI[d], b = j + DJ[d]; if (a < 0 || b < 0 || a >= nx || b >= nz) continue; const m = b * nx + a, k = kind[m]; if (!k || done[m] === n || dyn[m] === dynN || strip[m] && !sc && !free && !home(a, b)) continue;
        if (d > 3 && (!kind[j * nx + a] || !kind[b * nx + i] || dyn[j * nx + a] === dynN || dyn[b * nx + i] === dynN || !free && !sc && (strip[j * nx + a] || strip[b * nx + i]))) continue;   // never across a corner
        const v = gc + (d > 3 ? 1.4142 : 1) * ST * COST[k]; if (seen[m] !== n || v < g[m] - EPS) { seen[m] = n; g[m] = v; came[m] = c; push(v + h(m), m); } } }
    return null; }
  // the squares pulled straight: from each corner to the furthest one in plain sight
  function pull(x, z, tx, tz, cells){ const pts = cells.map(c => [X(c % nx), Z((c / nx) | 0)]); pts.push([tx, tz]); const out = []; let cx = x, cz = z, i = 0; let loose = 0; const see = k => k < pts.length && G.clear(cx, cz, pts[k][0], pts[k][1], loose), far = () => { let k = i, hop = 1; if (see(pts.length - 1)) return pts.length - 1; while (see(k + hop)) { k += hop; hop *= 2; } while (hop > 1) { hop >>= 1; if (see(k + hop)) k += hop; } return k; };
    while (i < pts.length) { loose = 0; let ok = far(); if (ok === i && i < pts.length - 1) { loose = 1; ok = far(); } out.push(pts[ok]); cx = pts[ok][0]; cz = pts[ok][1]; i = ok + 1; }
    return out; }
  const len = (x, z, p) => { let d = 0; for (const e of p) { d += Math.hypot(e[0] - x, e[1] - z); x = e[0]; z = e[1]; } return d; };
  const through = (x, z, p, into = false) => { for (const e of p) { if ((into ? G.wallBetween : G.solidBetween)(x, z, e[0], e[1])) return true; x = e[0]; z = e[1]; } return false; };
  // through something that has stopped there for a while (a lorry, a forklift)
  const onto = (x, z, p) => { for (const e of p) { if (G.stoodIn(x, z, e[0], e[1]) || e !== p[p.length - 1] && G.under(e[0], e[1])) return true; x = e[0]; z = e[1]; } return false; };
  // the answer: the net's way when it is a good one, else the shortest there is
  function best(x, z, tx, tz, net, guess = false){ stat.asked++; const free = G.free(), D = Math.hypot(tx - x, tz - z), L = len(x, z, net), bad = !!net.cut || through(x, z, net) || onto(x, z, net); if (!bad && L <= D * 1.08 + .5) return net;
    stat.held++; if (sum !== G.ver()) build(); const things = G.standing(x, z, tx, tz), key = `${Math.round(x / .6)},${Math.round(z / .6)},${Math.round(tx / .3)},${Math.round(tz / .3)},${free ? 1 : 0}|${things.key}`, m = memo.get(key);
    if (m) { if (m.none) return net; const w = [...m.via.map(e => e.slice()), [tx, tz]], l = len(x, z, w), a = w[0], b = w.length > 1 ? w[w.length - 2] : [x, z]; if (!bad && L <= l * 1.05 + .3) return net; if (G.clear(x, z, a[0], a[1], 1) && G.clear(b[0], b[1], tx, tz, 1) && !onto(x, z, w)) return w; }   // (a remembered way only when nothing has come to stand on it since)
    if (guess) return net;   // only how far it would be, to choose between places: what is known already will do, no search for it
    if (!stat.all && !G.turn()) { net.todo = true; return net; }   // enough searches for this moment: the net's way to set off on, and asked again at once
    const t0 = G.now(); dynN++; for (const f of things.list) f(markDyn); stat.searched++; const s = snap(x, z, free), e = snap(tx, tz, free); let w = null;
    if (s >= 0 && e >= 0) { const r = search(s, e, free, bad ? 1e9 : L * 1.02 + 1); if (r) { w = pull(x, z, tx, tz, r); if (through(x, z, w, !!strip[e])) { stat.lost = [x, z, tx, tz, w]; w = null; } } }
    const dt = G.now() - t0; stat.ms += dt; if (dt > stat.maxMs) stat.maxMs = dt; if (memo.size > 1500) memo.clear();
    if (!w) { if (bad) memo.set(key, { none:true }); else memo.set(key, { via:net.slice(0, -1).map(p => [p[0], p[1]]) }); return net; }
    if (!bad && len(x, z, w) > L * .95 - .2) { memo.set(key, { via:net.slice(0, -1).map(p => [p[0], p[1]]) }); return net; }
    memo.set(key, { via:w.slice(0, -1).map(p => p.slice()) }); stat[bad ? 'found' : 'better']++; return w; }
  const markDyn = inside => { const [a, c, d, e] = inside.box, i0 = Math.max(0, Math.floor((a - x0) / ST)), i1 = Math.min(nx - 1, Math.floor((d - x0) / ST)), j0 = Math.max(0, Math.floor((c - z0) / ST)), j1 = Math.min(nz - 1, Math.floor((e - z0) / ST)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (inside.has(X(i), Z(j))) dyn[j * nx + i] = dynN; };
  return { best, stat, len, ground:() => ({ nx, nz, x0, z0, st:ST, kind, strip }) };
}
