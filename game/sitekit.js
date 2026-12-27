// Build 0.63: the tools every works away from plant 1 is made with (Act IV: plant 2, the proving ground, the airfield).
//   GridNav   ways round a site: a fine grid over its ground, so that any free spot can be walked to from any other
//   Way       a rounded route for a vehicle, with its length and heading
//   Crew      the people of a site: a list of things to do each, steps aside for one another, waits for vehicles, never stuck
//   Vehicle   follows a Way, stops for people and for other vehicles, holds at a line until the road is free
//   Stock     many copies of one thing (beams on a rack, sandbags) drawn as one
// Nothing here knows a level or a story. game.js hands over what it shares as G.

/* ================================================================= ways round a site */
export class GridNav {
  // box: the ground it covers [x0, z0, x1, z1]; cell: its fineness; margin: how far a person's middle keeps from a wall
  constructor(box, { cell = .25, margin = .24 } = {}){
    this.box = box; this.cell = cell; this.margin = margin; this.nx = Math.ceil((box[2] - box[0]) / cell); this.nz = Math.ceil((box[3] - box[1]) / cell);
    const n = this.nx * this.nz; this.w = new Uint8Array(n); this.g = new Float32Array(n); this.from = new Int32Array(n); this.seen = new Uint32Array(n); this.shut = new Uint32Array(n); this.turn = 0; this.heap = []; this.searches = 0;
  }
  // solid: boxes nobody walks through; slow: [[box, cost]] ground people keep off when there is another way (a vehicle's lane)
  // stood: vehicles standing still ({ g, L }): nobody walks through those either
  build(solid, slow = [], stood = []){
    this.w.fill(1); const { box, cell, nx, nz, margin:m } = this;
    const fill = (b, k, f) => { const i0 = Math.max(0, Math.ceil((b[0] - k - box[0]) / cell - .5)), i1 = Math.min(nx - 1, Math.floor((b[2] + k - box[0]) / cell - .5)), j0 = Math.max(0, Math.ceil((b[1] - k - box[1]) / cell - .5)), j1 = Math.min(nz - 1, Math.floor((b[3] + k - box[1]) / cell - .5));
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) f(j * nx + i); };
    for (const [b, cost] of slow) fill(b, 0, q => { if (this.w[q] < cost) this.w[q] = cost; });
    for (const b of solid) fill(b, m, q => { this.w[q] = 0; });
    for (const v of stood) { const o = v.g.position, a = v.g.rotation.y, R = Math.hypot(Math.max(v.L.front, v.L.back), v.L.half); fill([o.x - R, o.z - R, o.x + R, o.z + R], m, q => { const [x, z] = this.at(q); if (inOutline(o, a, v.L, x, z, m, m, m)) this.w[q] = 0; }); }
    this.version = (this.version || 0) + 1;
  }
  cellAt(x, z){ const i = Math.floor((x - this.box[0]) / this.cell), j = Math.floor((z - this.box[1]) / this.cell); return i < 0 || j < 0 || i >= this.nx || j >= this.nz ? -1 : j * this.nx + i; }
  at(q){ return [this.box[0] + (q % this.nx + .5) * this.cell, this.box[1] + (Math.floor(q / this.nx) + .5) * this.cell]; }
  free(x, z){ const q = this.cellAt(x, z); return q >= 0 && this.w[q] > 0; }
  nearest(x, z, r = 14){ const q = this.cellAt(x, z); if (q >= 0 && this.w[q]) return q;   // the free cell nearest to a point, ring by ring
    const i0 = Math.floor((x - this.box[0]) / this.cell), j0 = Math.floor((z - this.box[1]) / this.cell); let best = -1, bd = 1e9;
    for (let k = 1; k <= r / this.cell; k++) { if (best >= 0 && (k - 1) * this.cell > bd) break;
      for (let a = -k; a <= k; a++) for (const [i, j] of [[i0 + a, j0 - k], [i0 + a, j0 + k], [i0 - k, j0 + a], [i0 + k, j0 + a]]) { if (i < 0 || j < 0 || i >= this.nx || j >= this.nz) continue; const c = j * this.nx + i; if (!this.w[c]) continue; const [px, pz] = this.at(c), d = Math.hypot(px - x, pz - z); if (d < bd) { bd = d; best = c; } } }
    return best; }
  // nothing solid between two points, and no ground dearer than max
  clear(ax, az, bx, bz, max = 1){ const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / (this.cell * .5))); for (let i = 0; i <= n; i++) { const q = this.cellAt(ax + (bx - ax) * i / n, az + (bz - az) * i / n); if (q < 0 || !this.w[q] || this.w[q] > max) return false; } return true; }
  // the way from (x, z) to (tx, tz): points to walk through, the last the target itself; null when there is none. A way walked
  // before is remembered till the ground changes: the crew walk the same few ways all day
  path(x, z, tx, tz){
    const key = this.cellAt(x, z) + '>' + tx.toFixed(2) + ',' + tz.toFixed(2); if (this.memoV !== this.version) { this.memo = new Map(); this.memoV = this.version; }
    let p = this.memo.get(key); if (p === undefined) { p = this.search(x, z, tx, tz); if (this.memo.size > 400) this.memo.clear(); this.memo.set(key, p); } return p && p.map(q => [q[0], q[1]]);
  }
  search(x, z, tx, tz){
    const a = this.nearest(x, z), b = this.nearest(tx, tz); if (a < 0 || b < 0) return null; this.searches++;
    const end = this.free(tx, tz) ? [tx, tz] : (() => { const p = this.at(b); return Math.hypot(p[0] - tx, p[1] - tz) < .6 ? [tx, tz] : p; })();   // a work spot tight against a machine: the last half step is his own
    // that last half step is taken from the free square beside it, unless the straight line gets as near anyway (0.74: the test driver came to the bulldozer from due north, along the side of a
    // parked trolley: 0.8 m short of his place the ground was closed to him, the way round was the same line again, and there he stood)
    const own = !this.free(tx, tz) && end[0] === tx && end[1] === tz, finish = (px, pz) => { const d = Math.hypot(end[0] - px, end[1] - pz), k = own ? Math.max(0, d - .6) / Math.max(d, .01) : 1; return this.clear(px, pz, px + (end[0] - px) * k, pz + (end[1] - pz) * k, 255) ? [end] : [this.at(b), end]; };
    if (this.free(x, z) && this.clear(x, z, ...this.at(b))) return finish(x, z);
    const { nx, nz, w, g, from, seen, shut } = this, turn = ++this.turn, H = this.heap; H.length = 0; const bi = b % nx, bj = Math.floor(b / nx), D = Math.SQRT2 - 1;
    const h = q => { const di = Math.abs(q % nx - bi), dj = Math.abs(Math.floor(q / nx) - bj); return di > dj ? di + D * dj : dj + D * di; };
    const push = (f, q) => { let i = H.length; H.push([f, q]); while (i > 0) { const p = (i - 1) >> 1; if (H[p][0] <= f) break; H[i] = H[p]; i = p; } H[i] = [f, q]; };
    const pop = () => { const top = H[0], last = H.pop(); if (H.length) { let i = 0; const n = H.length; for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && H[c + 1][0] < H[c][0]) c++; if (H[c][0] >= last[0]) break; H[i] = H[c]; i = c; } H[i] = last; } return top[1]; };
    g[a] = 0; seen[a] = turn; from[a] = -1; push(h(a), a); let ok = a === b;
    while (H.length && !ok) { const q = pop(); if (shut[q] === turn) continue; shut[q] = turn; if (q === b) { ok = true; break; }
      const qi = q % nx, qj = Math.floor(q / nx);
      for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const i = qi + di, j = qj + dj; if (i < 0 || j < 0 || i >= nx || j >= nz) continue; const c = j * nx + i; if (!w[c] || shut[c] === turn) continue;
        if (di && dj && (!w[qj * nx + i] || !w[j * nx + qi])) continue;   // no cutting of corners
        const ng = g[q] + (di && dj ? Math.SQRT2 : 1) * w[c]; if (seen[c] === turn && g[c] <= ng) continue; g[c] = ng; seen[c] = turn; from[c] = q; push(ng + h(c), c); } }
    if (!ok) return null;
    const cells = []; for (let q = b; q >= 0; q = from[q]) cells.push(q); cells.reverse();
    const out = []; let i = 0, px = x, pz = z; if (!this.free(x, z)) { [px, pz] = this.at(cells[0]); out.push([px, pz]); }   // pulled tight: from each corner to the furthest point in plain sight
    while (i < cells.length - 1) { let lo = i + 1, step = 1; const max = k => { let m = 1; for (let q = i; q <= k; q++) if (w[cells[q]] > m) m = w[cells[q]]; return m; }, see = k => this.clear(px, pz, ...this.at(cells[k]), max(k));
      let k = i + 1; while (k < cells.length - 1 && see(Math.min(cells.length - 1, k + step))) { k = Math.min(cells.length - 1, k + step); step *= 2; } while (step > 1) { step >>= 1; if (k + step < cells.length && see(k + step)) k += step; } lo = k;
      i = lo; [px, pz] = this.at(cells[i]); out.push([px, pz]); }
    { if (out.length) out.pop(); const q = out.length ? out[out.length - 1] : [x, z]; out.push(...finish(...q)); }
    if (out.length > 1 && this.free(...end)) { const p = out.length > 2 ? out[out.length - 3] : [x, z], m = out[out.length - 2]; if (this.clear(p[0], p[1], end[0], end[1]) && Math.hypot(m[0] - p[0], m[1] - p[1]) < 60) out.splice(out.length - 2, 1); }
    return out;
  }
}

/* ================================================================= a vehicle's way */
// pts: corner points; r: how wide it swings round them. yaw follows the game's vehicles: nose along +x at 0, turning towards -z
export class Way {
  constructor(pts, r = 4, step = .2){
    const P = []; const add = (x, z) => { const l = P[P.length - 1]; if (!l || Math.hypot(x - l[0], z - l[1]) > 1e-3) P.push([x, z]); };
    for (let i = 0; i < pts.length; i++) { const p = pts[i], a = pts[i - 1], b = pts[i + 1]; if (!a || !b) { add(p[0], p[1]); continue; }
      const la = Math.hypot(p[0] - a[0], p[1] - a[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]), u = [(a[0] - p[0]) / la, (a[1] - p[1]) / la], v = [(b[0] - p[0]) / lb, (b[1] - p[1]) / lb], cos = u[0] * v[0] + u[1] * v[1], half = Math.acos(Math.max(-1, Math.min(1, cos))) / 2;
      if (half > Math.PI / 2 - .02) { add(p[0], p[1]); continue; }
      const t = Math.min((p[2] || r) / Math.tan(half), la * (i === 1 ? 1 : .5), lb * (i === pts.length - 2 ? 1 : .5)), rr = t * Math.tan(half), c0 = [p[0] + u[0] * t, p[1] + u[1] * t], c1 = [p[0] + v[0] * t, p[1] + v[1] * t], m = [(u[0] + v[0]), (u[1] + v[1])], ml = Math.hypot(...m), cx = p[0] + m[0] / ml * rr / Math.sin(half), cz = p[1] + m[1] / ml * rr / Math.sin(half);
      let a0 = Math.atan2(c0[1] - cz, c0[0] - cx), a1 = Math.atan2(c1[1] - cz, c1[0] - cx), d = a1 - a0; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; const n = Math.max(2, Math.ceil(Math.abs(d) * rr / step));
      for (let k = 0; k <= n; k++) add(cx + Math.cos(a0 + d * k / n) * rr, cz + Math.sin(a0 + d * k / n) * rr); }
    this.p = P; this.s = [0]; for (let i = 1; i < P.length; i++) this.s.push(this.s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); this.len = this.s[this.s.length - 1];
  }
  at(d){ const S = this.s, P = this.p; d = Math.max(0, Math.min(this.len, d)); let lo = 0, hi = S.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m] <= d) lo = m; else hi = m; } const k = (d - S[lo]) / Math.max(1e-6, S[hi] - S[lo]), a = P[lo], b = P[hi]; return { x:a[0] + (b[0] - a[0]) * k, z:a[1] + (b[1] - a[1]) * k, yaw:Math.atan2(-(b[1] - a[1]), b[0] - a[0]) }; }
  // how far along the way the point nearest to (x, z) lies
  near(x, z){ let best = 0, bd = 1e9; const P = this.p, S = this.s; for (let i = 1; i < P.length; i++) { const ax = P[i - 1][0], az = P[i - 1][1], dx = P[i][0] - ax, dz = P[i][1] - az, k = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(ax + dx * k - x, az + dz * k - z); if (d < bd - 1e-9) { bd = d; best = S[i - 1] + (S[i] - S[i - 1]) * k; } } return best; }
}
// a closed ring with rounded corners, clockwise seen from above (east along the north side), starting half way along the north side
export const ringWay = (b, r) => new Way([[(b[0] + b[2]) / 2, b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]], [(b[0] + b[2]) / 2, b[1]]], r);
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
// is (x, z) inside a vehicle's outline, front and back lengthened by f and b, sides by s
export function inOutline(o, yaw, L, x, z, f = 0, b = 0, s = 0){ const c = Math.cos(yaw), n = -Math.sin(yaw), dx = x - o.x, dz = z - o.z, a = dx * c + dz * n, d = -dx * n + dz * c; return a < L.front + f && a > -L.back - b && Math.abs(d) < L.half + s; }

/* ================================================================= the kit, made once with what game.js shares */
export function makeKit(G){
  const { THREE } = G, dummy = new THREE.Object3D(), WALK_V = 1.4;

  const v_sites = v => v.sites ? v.sites.length : 1;   // a vehicle two sites share is looked at twice a step
  /* ------------------------------------------------------------- a site: its ground, people and vehicles */
  class Site {
    constructor(id, { box, root, slow = [], home, gate }){ this.id = id; this.box = box; this.root = root; this.slow = slow; this.home = home; this.nav = new GridNav(box); this.people = []; this.vehicles = []; this.barriers = []; this.near = true; this.dirty = true; this.t = 0; this.gate = gate; }
    has(x, z, m = 0){ const b = this.box; return x > b[0] - m && x < b[2] + m && z > b[1] - m && z < b[3] + m; }
    rebuild(){ this.dirty = false; const solid = [], b = this.box; for (const [k, q] of G.COL) if (!G.WALK_THRU.test(k) && q[2] > b[0] && q[0] < b[2] && q[3] > b[1] && q[1] < b[3]) solid.push(q); this.nav.build(solid, this.slow, this.stood || []); for (const p of this.people) if (p.path) p.replan = true; }
    // more ground: a later level builds beyond the edge
    widen(box){ this.box = box; this.nav = new GridNav(box); this.dirty = true; }
    addCol(b, id){ this.dirty = true; return G.addCol(b, id); }
    dropCol(id){ if (G.COL.has(id)) { G.COL.delete(id); this.dirty = true; } }
    // everybody who can stand in somebody's way: the site's own people, the owner when here, and guests
    crowd(){ const out = this._crowd || (this._crowd = []); out.length = 0; for (const p of this.people) if (p.c.o.visible && !p.riding) out.push(p.c); if (this.others) for (const c of this.others()) if (c.o.visible && this.has(c.o.position.x, c.o.position.z)) out.push(c); const w = G.owner; if (w && w.o.visible && !w.riding && this.has(w.o.position.x, w.o.position.z)) out.push(w); return out; }
    // a vehicle that has stood still for a second is part of the ground: people plan their way round it, not into its side
    parked(dt){ let key = ''; const out = []; for (const v of this.vehicles) { if (!v.g.visible) continue; const o = v.g.position, m = Math.abs((v.px || 0) - o.x) + Math.abs((v.pz || 0) - o.z) > .004; v.px = o.x; v.pz = o.z; v.still = m ? 0 : Math.min(9, (v.still ?? 9) + dt / v_sites(v)); if (v.still < 1 || !this.has(o.x, o.z, 4)) continue; out.push(v); key += `${o.x.toFixed(1)},${o.z.toFixed(1)},${v.g.rotation.y.toFixed(1)};`; }
      if (key !== (this.stoodKey || '')) { this.stoodKey = key; this.stood = out; this.dirty = true; } }
    step(dt){ this.t += dt; this.parked(dt); if (this.dirty) this.rebuild(); this.crowd(); for (const v of [...this.vehicles]) if (v.site === this) v.step(dt); for (const p of [...this.people]) p.step(dt); }
  }

  /* ------------------------------------------------------------- somebody who works or calls here */
  // st: what is saved of him { id, name, role, look, n:[thirst, toilet, energy] }. think(p): asked for the next things to do when he has none.
  class Person {
    constructor(site, st, x, z, { think, parts, cols, model = 'worker' } = {}){
      this.site = site; this.st = st; this.think = think; this.q = []; this.act = null; this.path = null; this.wait = 0; this.speed = 1; this.ghost = 0; this.stuck = 0; this.fixed = false; this.load = null;
      const c = this.c = G.makeChar(model, x, z, { parts, cols }); c.st = st; c.site = site; c.state = 'site'; c.person = this; if (c.o.parent !== site.root) site.root.add(c.o); c.play('idle'); site.people.push(this);
    }
    get x(){ return this.c.o.position.x; } get z(){ return this.c.o.position.z; }
    show(v){ this.c.o.visible = v; return this; }
    put(x, z, dir){ this.c.o.position.set(x, 0, z); if (dir !== undefined) this.c.faceNow(dir); this.path = null; this.act = null; this.fixed = false; return this; }
    // the list of things to do: go, face, work, until, sit, call
    do(...a){ this.q.push(...a.filter(Boolean)); return this; }
    drop(){ this.q.length = 0; this.bk = ''; this.act = null; this.path = null; this.fixed = false; this.c.o.position.y = 0; return this; }
    say(t, s = 3){ this.c.say = { text:t, until:G.T + s }; return this; }
    get idle(){ return !this.act && !this.q.length; }
    remove(){ const i = this.site.people.indexOf(this); if (i >= 0) this.site.people.splice(i, 1); G.dropChar(this.c); }
    // what is in his hands or on his trolley: n of a kind; the game's own way of carrying (goods in the arms, or on a trolley he pushes)
    take(kind, n, cart = false){ this.put0(); if (!n) return; this.load = { kind, n, cart }; const c = this.c, make = G.goods[kind]; if (cart) { const k = this.cartO ||= G.makeCart(); c.o.add(k); k.position.set(0, 0, 0); k.rotation.set(0, 0, 0); c.cart = k; }
      if (make && make.whole) { const m = make(n); (cart ? this.cartO : c.o).add(m); this.whole = m; } else { c.carryType = kind; for (let i = 0; i < Math.min(n, make && make.max || 12); i++) c.stack.push(make()); G.layoutCarry(c); } c.play('carry', 0); }
    less(n = 1){ const L = this.load; if (!L) return; L.n -= n; const c = this.c; while (c.stack.length > L.n) c.stack.pop().removeFromParent(); if (L.n <= 0) this.put0(L.cart); }
    put0(keepCart = false){ const c = this.c; for (const m of c.stack.splice(0)) m.removeFromParent(); if (this.whole) { this.whole.removeFromParent(); this.whole = null; } c.carryType = null; this.load = null; if (!keepCart && this.cartO) { this.cartO.removeFromParent(); c.cart = null; } }
    cartOnly(on = true){ if (on) { const k = this.cartO ||= G.makeCart(); this.c.o.add(k); k.position.set(0, 0, 0); this.c.cart = k; } else if (this.cartO) { this.cartO.removeFromParent(); this.c.cart = null; } }
    // his trolley stays where he leaves it while he drinks, eats or sits, and he comes back for it
    leaveCart(){ const k = this.cartO; if (!k || !this.c.cart) return; const o = this.c.o; o.updateMatrixWorld(true); k.removeFromParent(); this.site.root.add(k); k.position.set(o.position.x, 0, o.position.z); k.rotation.set(0, o.rotation.y, 0); this.c.cart = null; this.cartAt = [o.position.x, o.position.z, o.rotation.y]; }
    fetchCart(){ if (this.c.cart) return; if (this.cartAt && this.cartO) { const [x, z, r] = this.cartAt; this.do(this.go(x, z), { k:'call', f:() => { this.cartAt = null; this.cartO.removeFromParent(); this.c.faceNow(r); this.cartOnly(true); } }); } else this.do({ k:'call', f:() => this.cartOnly(true) }); }
    pose(clip, sp){ this.c.play(clip, sp); }
    stand(){ this.c.play(this.load || this.c.cart ? 'carry' : 'idle', this.load || this.c.cart ? 0 : 1); }
    // need: is what he goes for still there, and still wanted? Asked four times a second for as long as his hands are empty (0.69)
    go(x, z, need){ return { k:'go', x, z, need }; }
    // somebody else has done it: he stops where he is, and looks for the next thing
    giveUp(){ this.drop(); this.task = ''; if (G.gaveUp) G.gaveUp(this); }
    step(dt){ const c = this.c; if (!c.o.visible && !this.act && !this.q.length) { if (this.think) this.think(this, dt); return; }
      if (this.wait > 0) { this.wait -= dt; return; }
      if (!this.act) { if (!this.q.length) { if (this.think) this.think(this, dt); if (!this.q.length) { this.stand(); return; } } this.act = this.q.shift(); this.begin(this.act); }
      const a = this.act; if (a && a.need && !this.load && (a.nt = (a.nt || 0) + dt) > .25) { a.nt = 0; a.no = a.need() ? 0 : (a.no || 0) + 1; if (a.no > 1) { this.giveUp(); return; } }
      if (a && this.run(a, dt) && this.act === a) { this.act = null; this.path = null; } }
    begin(a){ a.t0 = this.site.t; if (a.k === 'go') { this.fixed = false; this.path = this.site.nav.path(this.x, this.z, a.x, a.z); this.goal = [a.x, a.z]; this.stuck = 0; this.lost = this.path ? 0 : 1; if (!this.path) this.path = [[a.x, a.z]]; } }
    run(a, dt){ const c = this.c;
      switch (a.k) {
        case 'go': return this.walk(dt);
        case 'face': c.faceTo([a.x, a.z], dt); this.stand(); a.n = (a.n || 0) + dt; return a.n > .3;
        case 'work': { this.fixed = true; if (a.face) c.faceTo(a.face, dt); this.pose(a.clip || 'work', a.speed || 1); a.n = (a.n || 0) + dt * (a.rate || 1); if (a.tick) a.tick(a.n, dt); if (a.n >= a.t) { this.fixed = false; if (a.done) a.done(this); if (a.take && !this.load) this.giveUp(); /* there was nothing left to take: he does not walk on with empty hands */ return true; } return false; }
        case 'until': { this.fixed = true; if (a.face) c.faceTo(a.face, dt); const clip = typeof a.clip === 'function' ? a.clip(this) : a.clip; if (clip) this.pose(clip, a.speed || 1); else this.stand(); if (a.f(this, dt)) { this.fixed = false; return true; } return false; }
        case 'sit': { this.fixed = true; const [x, z, dir] = a.at; if (!a.in) { a.in = true; a.from = [this.x, this.z]; c.o.position.set(x, G.sitY(c, a.h || .46), z); c.faceNow(dir); c.outStep = true; } this.pose('sit'); if (a.f(this, dt)) { c.o.position.set(a.from[0], 0, a.from[1]); c.outStep = true; this.fixed = false; return true; } return false; }
        // a few straight steps where the map has none: through a WC's door, up into a cab
        case 'step': { const dx = a.x - this.x, dz = a.z - this.z, d = Math.hypot(dx, dz), st = Math.min(d, (a.v || 1.1) * dt); this.fixed = true; if (d < .02) { this.fixed = false; return true; } c.o.position.x += dx / d * st; c.o.position.z += dz / d * st; if (!a.back) c.face(dx, dz, dt); this.pose('walk', (a.v || 1.1) / 2.72); return false; }
        case 'call': a.f(this); return true;
      }
      return true; }
    // one step along the way: round people, behind vehicles, and never held for good
    walk(dt){ const c = this.c, p = c.o.position, nav = this.site.nav; if (this.replan) { this.replan = false; const q = nav.path(p.x, p.z, ...this.goal); if (q) this.path = q; }
      const w = this.path; if (!w || !w.length) return true; let [tx, tz] = w[0], dx = tx - p.x, dz = tz - p.z, d = Math.hypot(dx, dz);
      const last = w.length === 1; if (d < .07 || (!last && d < .22 && nav.clear(p.x, p.z, w[1][0], w[1][1], 255))) { w.shift(); return !w.length; }   // a corner is cut only when the next stretch is clear from here
      const v = WALK_V * this.speed * (this.c.o.scale.x) * (this.load && this.load.cart ? .94 : 1) * (G.walkK ? G.walkK(this) : 1), st = Math.min(d, v * dt); let ux = dx / d, uz = dz / d;
      if (this.held(p.x + ux * .5, p.z + uz * .5, dt)) { c.face(ux, uz, dt); this.stand(); return false; }
      let sx = 0, sz = 0; if (last && d < .5) { /* the last half metre is walked straight, even to a spot where somebody stands: stepping aside there, he circled it for good */ } else if (!(this.ghost > 0)) for (const o of this.site._crowd || []) { if (o === c || !o.o.visible) continue; const ox = o.o.position.x - p.x, oz = o.o.position.z - p.z, r = Math.hypot(ox, oz); if (r > 1.25 || r < 1e-3) continue;
        const ah = ox * ux + oz * uz, lat = -ox * uz + oz * ux; if (ah > -.1 && Math.abs(lat) < .55 && ah < Math.min(1.25, d + .3)) { const k = (1.25 - r) * 1.5 * (lat > .02 || (Math.abs(lat) <= .02) ? 1 : -1); sx += uz * k; sz -= ux * k; } }   // to the side away from him, the right when he is dead ahead
      else this.ghost -= dt;
      let mx = ux + sx, mz = uz + sz; const ml = Math.hypot(mx, mz) || 1; mx /= ml; mz /= ml; const x0 = p.x, z0 = p.z;
      let nx = p.x + mx * st, nz = p.z + mz * st; if (!nav.free(nx, nz)) { nx = p.x + ux * st; nz = p.z + uz * st;   /* no stepping aside into a wall, nor from a tight spot further into it (0.76: at the foot of a bed, making room for the nurse, a visitor backed into the bed) */ if (nav.free(p.x, p.z) && !nav.free(nx, nz) && !(last && d < .7) && !nav.free(p.x + ux * .3, p.z + uz * .3)) {   /* (a line that only grazes a blocked square's corner goes on: walls are twice as thick as that) */ if (nav.free(nx, p.z)) nz = p.z; else if (nav.free(p.x, nz)) nx = p.x; else if (!this.lost) { this.replan = true; } } }
      p.x = nx; p.z = nz; const got = ((nx - x0) * ux + (nz - z0) * uz) / Math.max(1e-6, st);
      this.stuck = got < .3 ? this.stuck + dt : Math.max(0, this.stuck - dt * 2); if (this.stuck > 1.1) { this.stuck = 0; this.ghost = 1.6; this.replan = true; }
      if (this.replan && this.lastPlan && this.site.t - this.lastPlan < .5) this.replan = false; else if (this.replan) this.lastPlan = this.site.t;
      c.face(nx - x0, nz - z0, dt); this.pose(this.load || c.cart ? 'carry' : 'walk', v / 2.72); return false; }
    // is something on wheels coming over the next step, or a barrier down across it?
    held(x, z, dt){ const p = this.c.o.position; for (const b of this.site.barriers) if (b.down && x > b.box[0] && x < b.box[2] && z > b.box[1] && z < b.box[3] && !(p.x > b.box[0] && p.x < b.box[2] && p.z > b.box[1] && p.z < b.box[3])) return true;
      if (this.gave && this.waits(p)) return true;
      let hit = null; for (const v of G.stands ? [...this.site.vehicles, ...G.stands(this.site)] : this.site.vehicles) { if (!v.g.visible) continue; const mv = v.v > .15; if (inOutline(v.g.position, v.g.rotation.y, v.L, x, z, mv ? 1.6 + v.v * .5 : .12, .1, mv ? .3 : .12) && !inOutline(v.g.position, v.g.rotation.y, v.L, p.x, p.z, mv ? 1.0 : .05, .05, .2)) hit = v; }
      if (!hit) { // the same for whatever drives by the road's rules: the workers' bus on the Trust's drive, a lorry on Mill Road (0.75: somebody at the bus stand walked against its side as it drew up)
        const late = (this.roadT || 0) > 6;   // tired of waiting he goes when it is still some way off (it stops for him), but never into its side
        if (G.comes && G.comes(x, z, .3, this.site, late) && !G.comes(p.x, p.z, .26, this.site, late)) { this.roadT = (this.roadT || 0) + dt; return true; }
        if (this.aside(p)) return false;
        this.roadT = Math.max(0, (this.roadT || 0) - dt); this.vehT = this.rounds = 0; return false; } this.vehT = (this.vehT || 0) + dt; if (hit.e && !(hit.v > .15) && this.aside(p, hit.e)) { this.vehT = 0; return false; } if (hit.v > .15) return this.vehT < 3;   // three seconds at the most: then he goes, and it stops for him
      if (this.vehT > .5 && !((this.rounds || 0) > 4)) { this.replan = false; const f = this.round(hit); if (f) { this.vehT = 0; this.rounds = (this.rounds || 0) + 1; this.path.unshift(...f); } } return this.vehT < 2.5; }   // wedged between two parked ones, with no way round: after two and a half seconds they squeeze past
    // On the ground a vehicle by the road's rules is about to cover, and going on would not take him off it: he steps clear and lets it pass (0.76). Before, the driver stopped for him, he stopped for the
    // vehicle, both waited, and then he squeezed through its corner: the works bus and whoever left the Trust by its gate as it turned in
    aside(p, e0){ if (!G.over || !this.path || !this.path.length || (this.gaveT ?? -99) > this.site.t - 3) return false; const e = e0 || G.over(p.x, p.z, .26, this.site); if (!e || !G.covers(e, p.x, p.z, .26, 9)) return false;
      let [x, z] = [p.x, p.z], left = 1.7; for (const q of this.path) { const d = Math.hypot(q[0] - x, q[1] - z), k = Math.min(1, left / Math.max(d, 1e-6)); x += (q[0] - x) * k; z += (q[1] - z) * k; left -= d; if (left <= 0) break; } if (!G.covers(e, x, z, .26, 9)) return false;   // two more steps and he is off it anyway
      const nav = this.site.nav, q = G.refuge(p.x, p.z, k => nav.free(...k) && nav.clear(p.x, p.z, ...k, 9) && !inOutline(e.m.position, e.m.rotation.y, e.L, (k[0] + p.x) / 2, (k[1] + p.z) / 2, .2, .2, .2)); if (!q) return false;
      this.replan = false; this.gaveT = this.site.t; this.gave = { e, q, t:this.site.t }; this.path.unshift(q); return true; }
    // there, till it has gone by (ten seconds at the most)
    waits(p){ const g = this.gave, t = this.site.t - g.t, w = this.path; if (!w || !w.length || t > 14) { this.gave = null; return false; } if (w[0] === g.q) { if (Math.hypot(p.x - g.q[0], p.z - g.q[1]) > .25) return false; w.shift(); g.t = Math.max(g.t, this.site.t - 4); if (!w.length) { this.gave = null; return false; } }
      const q = w[0], d = Math.hypot(q[0] - p.x, q[1] - p.z) || 1; for (let k = .4; k <= Math.min(d, 4); k += .5) if (G.covers(g.e, p.x + (q[0] - p.x) * k / d, p.z + (q[1] - p.z) * k / d, .3, 14)) { this.gaveT = this.site.t; return true; } this.gave = null; return false; }
    // round a vehicle that stands in the way: past its corners, the shorter way about, until the way ahead is free of it (0.75: only ever the nearest corner was asked for. From there the way led through it
    // again, the nearest corner was the one he stood at, and after some seconds he went through the workers' bus)
    round(v){ const o = v.g.position, a = v.g.rotation.y, c = Math.cos(a), n = -Math.sin(a), m = .55, L = v.L, q = [[L.front + m, L.half + m], [L.front + m, -L.half - m], [-L.back - m, -L.half - m], [-L.back - m, L.half + m]].map(([f, s]) => [o.x + c * f - n * s, o.z + n * f + c * s]), t = this.path[0], nav = this.site.nav, me = [this.x, this.z];
      const free = (p, r, m = .25) => { const d = Math.hypot(r[0] - p[0], r[1] - p[1]), k = Math.ceil(d / .15); for (let i = 1; i < k; i++) if (inOutline(o, a, L, p[0] + (r[0] - p[0]) * i / k, p[1] + (r[1] - p[1]) * i / k, m, m, m)) return false; return true; }, ok = (p, r) => nav.free(...r) && nav.clear(p[0], p[1], ...r, 9) && free(p, r, p === me ? .02 : .25);
      let best = null, bd = 1e9; for (let i = 0; i < 4; i++) for (const way of [1, 3]) { const w = []; let at = me, d = 0; for (let k = 0; k < 4; k++) { const r = q[(i + way * k) % 4]; if (!ok(at, r)) break; d += Math.hypot(r[0] - at[0], r[1] - at[1]); w.push(r); at = r; if (free(at, t) || k === 2) { d += Math.hypot(t[0] - at[0], t[1] - at[1]) + (free(at, t) ? 0 : 50); if (d < bd) { bd = d; best = w; } break; } } }
      return best; }
  }

  /* ------------------------------------------------------------- something on wheels */
  // L: { front, back, half } from its origin; vmax m/s. way + s: where it is; stops: [{ s, hold:() => bool }]
  class Vehicle {
    constructor(site, g, L, { vmax = 4, acc = 1.6, brake = 4, name = '' } = {}){ this.site = site; this.g = g; this.L = L; this.vmax = vmax; this.acc = acc; this.brake = brake; this.v = 0; this.way = null; this.s = 0; this.stops = []; this.name = name; this.blockT = 0; this.sites = [site]; site.vehicles.push(this); }
    set(way, s = 0, { stops = [], done = null, vmax = null, rev = false } = {}){ this.way = way; this.s = s; this.stops = stops; this.done = done; this.top = vmax || this.vmax; this.rev = rev; this.place(); return this; }
    place(){ if (!this.way) return; const q = this.way.at(this.s); this.g.position.x = q.x; this.g.position.z = q.z; this.g.rotation.y = this.rev ? wrap(q.yaw + Math.PI) : q.yaw; if (this.trail) this.pull(0); }
    remove(){ for (const s of this.sites) { const i = s.vehicles.indexOf(this); if (i >= 0) s.vehicles.splice(i, 1); } this.g.removeFromParent(); }
    // a trailer follows its king pin; len: pin to its wheels
    hitch(t, len, pin = 0){ this.trail = t; this.tl = len; this.pin = pin; t.rotation.y = this.g.rotation.y; this.pull(0); return this; }
    pull(){ const a = this.g.rotation.y, px = this.g.position.x + Math.cos(a) * this.pin, pz = this.g.position.z - Math.sin(a) * this.pin, t = this.trail; if (this.tx === undefined) { const b = t.rotation.y; this.tx = px - Math.cos(b) * this.tl; this.tz = pz + Math.sin(b) * this.tl; }
      const dx = px - this.tx, dz = pz - this.tz, d = Math.hypot(dx, dz) || 1; this.tx = px - dx / d * this.tl; this.tz = pz - dz / d * this.tl; t.position.set(px, t.position.y, pz); t.rotation.y = Math.atan2(-dz, dx); }
    straighten(){ this.tx = undefined; this.trail.rotation.y = this.g.rotation.y; this.pull(); }
    // how far the way ahead is free of people and vehicles
    room(max){ const nose = this.rev ? this.L.back : this.L.front; let free = max, who = null; const chk = (x, z, r, w, extra = 0) => { const d = Math.hypot(x - this.g.position.x, z - this.g.position.z); if (d > max + nose + 3) return;
        for (let k = 0; k <= max; k += .5) { const q = this.way.at(this.s + k), dx = x - q.x, dz = z - q.z, c = Math.cos(q.yaw), n = -Math.sin(q.yaw), a = dx * c + dz * n, l = Math.abs(-dx * n + dz * c); if (a > 0 && a < nose + r && l < this.L.half + r + extra) { const f = Math.max(0, k - .7); if (f < free) { free = f; who = w; } return; } } };
      for (const s of this.sites) { for (const c of s._crowd || s.crowd()) if (!c.riding && !(this.ignore && this.ignore(c))) chk(c.o.position.x, c.o.position.z, .34, c);
        for (const v of s.vehicles) { if (v === this || v === this.through || !v.g.visible || (this.passes && this.passes(v))) continue; const a = v.g.rotation.y; const len = v.L.front + v.L.back, n = Math.max(2, Math.ceil(len / 1.7)); /* no gap along a long trailer that somebody could nose into (0.66) */ for (let i = 0; i <= n; i++) for (const h of [-v.L.half * .8, v.L.half * .8]) { const f = v.L.front - len * i / n; chk(v.g.position.x + Math.cos(a) * f + Math.sin(a) * h, v.g.position.z - Math.sin(a) * f + Math.cos(a) * h, .25, v); } } }
      // on Mill Road: the works' people. Whoever stands beside the body, not before it, holds it up only if the body really comes over them (roadYield's rule of 0.72, here too since 0.75: the owner, half over the
      // works zebra, walked up to the shuttle's side; people are kept 1.35 m from its middle, it waited for anybody within 1.38 m, and both stood there for five minutes)
      const at0 = this.way.at(this.s), tail = this.rev ? this.L.front : this.L.back, by = (x, z) => { const dx = x - at0.x, dz = z - at0.z, c = Math.cos(at0.yaw), n = -Math.sin(at0.yaw), a = dx * c + dz * n; return a < nose && a > -tail && Math.abs(-dx * n + dz * c) > this.L.half; };
      if (G.roadFolk) for (const c of G.roadFolk(this)) { const { x, z } = c.o.position; chk(x, z, by(x, z) ? .05 : .2, c); }
      if (G.dog && G.dog()) { const b = G.dog(), q = b.o.position; if (!(this.ignore && this.ignore(b))) chk(q.x, q.z, .22, b); }   // the dog too, wherever he goes (0.72)
      if (this.also) for (const q of this.also()) chk(q[0], q[1], .5, null);
      return [free, who]; }
    step(dt){ if (!this.way) return; const left = this.way.len - this.s; if (left <= .03) { const d = this.done; this.v = 0; if (left > 0) { this.s = this.way.len; this.place(); }   /* it brakes for a point 2 cm short: that is there */ if (d) { this.done = null; d(this); } return; }
      let lim = left; const near = this.v * this.v / (1.4 * this.brake) + 1.2;   // a line is asked about only from where it would have to brake for it: some lines give the way to whoever asks first
      for (const h of this.stops) if (h.s > this.s - .05 && h.s - this.s < Math.min(lim, near) && h.hold()) lim = Math.max(0, h.s - this.s);
      const look = this.v * this.v / (2 * this.brake) + 1.6 + this.v * .4, [free, who] = this.room(Math.min(look, left)); this.blockBy = free < Math.min(look, lim) - .01 ? who : null; lim = Math.min(lim, free);
      const want = Math.min(this.top * (this.pace ? this.pace(this.s) : 1), Math.sqrt(Math.max(0, 2 * this.brake * .7 * Math.max(0, lim - .02)))); this.v += Math.max(-this.brake * dt * 1.4, Math.min(this.acc * dt, want - this.v)); if (this.v < .02 && lim < .06) this.v = 0;
      this.s = Math.min(this.way.len, this.s + this.v * dt); this.place(); if (this.onMove) this.onMove(this.v * dt);
      // the last resort: whoever holds a junction and is kept on it by somebody who waits for that very junction goes past him after a minute. A works must never stand still for good. Each time is counted (G.jams), and a test that finds one fails
      const b = this.blockBy, stuck = this.v < .02 && b && b.L && b.way && b.v < .02 && b !== this.through && G.holdsWay && G.holdsWay(this); this.jamT = stuck ? (this.jamT || 0) + dt : 0; if (this.jamT > 60) { this.through = b; this.jamT = 0; (G.jams ||= []).push(`${this.kind || 'lorry'} at ${this.g.position.x.toFixed(1)}, ${this.g.position.z.toFixed(1)} past ${b.kind || 'lorry'} at ${b.g.position.x.toFixed(1)}, ${b.g.position.z.toFixed(1)}, turned ${b.g.rotation.y.toFixed(2)}`); }
      if (this.through && Math.hypot(this.through.g.position.x - this.g.position.x, this.through.g.position.z - this.g.position.z) > 14) this.through = null;
      // somebody standing idle in the way for a while is asked to step aside
      if (this.blockBy && this.blockBy === G.owner && this.v < .1 && !G.owner.stepTo) { const t = this.ownT = (this.ownT || 0) + dt, o = G.owner; if (t - dt < 2 && t >= 2) G.sfxAt('horn', this.g.position.x, this.g.position.z, .4); if (t > 5 && G.ownerStill()) { this.ownT = 2.5; const q = this.aside({ x:o.o.position.x, z:o.o.position.z }); if (q) o.stepTo = q; } } else if (!this.blockBy) this.ownT = 0;   // the owner, lost in thought in the road: a toot, then he steps aside
      if (this.blockBy && this.blockBy.person && this.v < .1) { this.blockT += dt; const p = this.blockBy.person; if (this.blockT > 2.2) { this.blockT = 0; if (p.idle || (p.act && p.act.k === 'go')) { const q = this.aside(p); if (q) { if (p.act && p.act.k === 'go') { p.path.unshift(q); p.ghost = 1; } else p.do(p.go(...q)); } } }
        // somebody at his work or waiting for something, just where it must go: after twelve seconds he steps out of the way, and goes back to it
        this.stillT = (this.stillT || 0) + dt; if (this.stillT > 12 && !p.riding && p.act && (p.act.k === 'until' || p.act.k === 'work')) { this.stillT = 4; const q = this.aside(p); if (q) { const a = p.act, x = p.x, z = p.z; p.act = null; p.path = null; p.fixed = false; const w = this.way, s1 = this.s + this.L.front + this.L.back + 3;
          p.q.unshift(p.go(...q), { k:'until', clip:'idle', f:(o, d) => (o.act.s = (o.act.s || 0) + d) > 40 || this.way !== w || this.s > Math.min(s1, w.len - .1) }, { k:'call', f:() => { if (!inOutline(this.g.position, this.g.rotation.y, this.L, x, z, .5, .5, .5)) p.q.unshift(p.go(x, z)); } }, a); } } } else this.blockT = this.stillT = 0; }
    aside(p){ const a = this.g.rotation.y, c = Math.cos(a), n = -Math.sin(a), maps = this.sites.map(s => s.nav).filter(m => m && m.cellAt(p.x, p.z) >= 0), nav = maps.find(m => m.free(p.x, p.z)) || maps[0] || this.site.nav;   /* the map of the place where that somebody stands, not of the yard the vehicle belongs to */ for (const k of [1.4, 2, 2.8, 3.6]) for (const s of [1, -1]) { const q = [p.x - n * s * k, p.z + c * s * k]; if (nav.free(...q) && !inOutline(this.g.position, a, this.L, ...q, 6, 0, .4)) return q; } return null; }
  }

  /* ------------------------------------------------------------- many of one thing, drawn as one (a draw call for each of its materials) */
  class Stock {
    // proto: the thing itself; at(i) -> [x, y, z, ry, scale, rx, rz]: where the i-th lies
    constructor(parent, proto, max, at){ this.max = max; this.at = at; this.n = 0; this.ms = []; proto.updateMatrixWorld(true); const inv = proto.matrixWorld.clone().invert(), box = new THREE.Box3().setFromObject(proto), c = proto.getWorldPosition(new THREE.Vector3()), all = new THREE.Box3(), r = Math.max(box.getSize(new THREE.Vector3()).length(), .2); for (let i = 0; i < max; i++) { const q = at(i); all.expandByPoint(new THREE.Vector3(q[0], q[1], q[2])); } const sph = all.getBoundingSphere(new THREE.Sphere()); sph.radius += r;
      proto.traverse(m => { if (!m.isMesh || Array.isArray(m.material)) return; const I = new THREE.InstancedMesh(m.geometry, m.material, max); I.userData.rel = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld); I.count = 0; I.castShadow = I.receiveShadow = true; I.boundingSphere = sph.clone(); I.visible = false; parent.add(I); this.ms.push(I); }); }
    set(n){ n = Math.max(0, Math.min(this.max, Math.round(n))); if (n === this.n) return; const mx = new THREE.Matrix4(); for (let i = this.top || 0; i < n; i++) { const q = this.at(i); dummy.position.set(q[0], q[1], q[2]); dummy.rotation.set(q[5] || 0, q[3] || 0, q[6] || 0); dummy.scale.setScalar(q[4] || 1); dummy.updateMatrix(); for (const I of this.ms) I.setMatrixAt(i, mx.multiplyMatrices(dummy.matrix, I.userData.rel)); } this.top = Math.max(this.top || 0, n); this.n = n; for (const I of this.ms) { I.count = n; I.visible = n > 0; I.instanceMatrix.needsUpdate = true; } }
  }

  /* ------------------------------------------------------------- the ground: tar, kerbs and lines from a list of roads */
  // a flat strip along a way, its texture laid by the ground's own metres so that strips run into one another
  function strip(way, half, y, mat, { from = 0, to = null, skip = null, uv = 4, side = 0 } = {}){ const pos = [], idx = [], uvs = []; const end = to ?? way.len, n = Math.max(1, Math.ceil((end - from) / .5)); let prev = -1;
    for (let i = 0; i <= n; i++) { const s = from + (end - from) * i / n, q = way.at(s), nx = Math.sin(q.yaw), nz = Math.cos(q.yaw), x = q.x + nx * side, z = q.z + nz * side; if (skip && skip(x, z)) { prev = -1; continue; }
      const k = pos.length / 3; for (const h of [-half, half]) { const px = x + nx * h, pz = z + nz * h; pos.push(px, y, pz); uvs.push(px / uv, -pz / uv); } if (prev >= 0) idx.push(prev, prev + 1, k, prev + 1, k + 1, k); prev = k; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m; }
  // a flat piece of any outline
  function patch(pts, y, mat, uv = 4){ const sh = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z))), g = new THREE.ShapeGeometry(sh, 24); g.rotateX(-Math.PI / 2); const p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { p.setY(i, y); u.setXY(i, p.getX(i) / uv, -p.getZ(i) / uv); } g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m; }
  const rect = (b, y, mat, uv) => patch([[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]], y, mat, uv);
  // everything in a group that never moves, drawn as one mesh for each material
  function merge(root, keep = () => false){ root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), by = new Map(), gone = [];
    root.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || Array.isArray(m.material) || m.material.transparent) return; for (let p = m; p && p !== root; p = p.parent) if (keep(p) || !p.visible) return; const k = m.material.uuid + '|' + Object.keys(m.geometry.attributes).sort().join(',') + '|' + m.castShadow; if (!by.has(k)) by.set(k, []); by.get(k).push(m); });
    for (const L of by.values()) { if (L.length < 2) continue; const g = G.mergeGeometries(L.map(m => { const q = G.floatGeo(m.geometry, m); return q; }), false); if (!g) continue; g.applyMatrix4(inv); const o = new THREE.Mesh(g, L[0].material); o.castShadow = L[0].castShadow; o.receiveShadow = true; o.name = 'site_batch'; root.add(o); gone.push(...L); }
    for (const m of gone) m.removeFromParent(); return gone.length; }
  return { GridNav, Way, ringWay, Site, Person, Vehicle, Stock, strip, patch, rect, merge, inOutline, wrap, WALK_V };
}
