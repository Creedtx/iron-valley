// Build 0.72: no vehicle drives through anything (a player's picture: the timber and coil lorry through the wall and the gate pillar on its way out, dock 2's lorry too). The body of
// every vehicle, measured on its own model, is held against every solid box (walls, pillars, open gate leaves, posts) and against every other vehicle at every step of two working days,
// wherever it goes; on plant 2, the hill and the airfield the whole planned way as well. It first proves that it can see a lorry in a wall and a lorry in a lorry.
// IV_SAVES=<folder with save_l<n>.json> node tools/sweep072.mjs <url> <out> <level>
import { openWorks } from './level_base.mjs';
const [url, out, lvS] = process.argv.slice(2), lv = +lvS;
const T = await openWorks(url, `${out}/sweep${lv}`, lv > 1 ? `${process.env.IV_SAVES}/save_l${lv - 1}.json` : 'new', { fast:true }), { ev, run, check, done } = T;
await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); if (lv > 1) await T.startAt(lv);
await ev(() => {
  const v = window.__iv, V3 = v.owner.o.position.constructor, W = window.__V = { hit:new Map(), seen:new Map(), ways:new Map(), kinds:{}, n:0, moved:0 }, body = new Map(), p = new V3(), f2 = n => +n.toFixed(2);
  // the outline of a vehicle in its own measure [back, front, left, right]: every solid part of it between knee and roof, without shadow and glass
  // (measured anew whenever it sets off on another way: the crane's legs are out for its load test and in on the road; of a side seen twice the narrower counts: the body, not what a forklift holds over a lorry's bed)
  const outline = (m, way = null) => {
    const had = body.get(m); if (had && had.way === way) return had.b; let b; b = [1e9, -1e9, 1e9, -1e9]; m.updateWorldMatrix(true, true); const inv = m.matrixWorld.clone().invert();
    m.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || !o.visible || /blob|shadow|load|bed_|glow|beam/i.test(o.name) || o.material && o.material.transparent) return;
      let q = o; while (q && q !== m) { if (q.userData && q.userData.cargo) return; q = q.parent; }
      const a = o.geometry.attributes.position; for (let i = 0; i < a.count; i += Math.max(1, a.count >> 9)) { p.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).applyMatrix4(inv); if (p.y < .3 || p.y > 2.6) continue; b[0] = Math.min(b[0], p.x); b[1] = Math.max(b[1], p.x); b[2] = Math.min(b[2], p.z); b[3] = Math.max(b[3], p.z); } });
    if (b[0] > b[1]) b = null; else { const k = m.scale.x || 1; b = b.map((n, i) => { n *= k; const h = had && had.b ? had.b[i] : n; return i % 2 ? Math.min(n, h) : Math.max(n, h); }); } body.set(m, { b, way }); return b; };
  // two turned rectangles: how far they are into each other (0 = clear)
  const rect = (x, z, yaw, b) => { const c = Math.cos(yaw), s = Math.sin(yaw), ox = (b[0] + b[1]) / 2, oz = (b[2] + b[3]) / 2; return { c, s, x:x + ox * c + oz * s, z:z - ox * s + oz * c, hx:(b[1] - b[0]) / 2, hz:(b[3] - b[2]) / 2 }; };
  const box = B => ({ c:1, s:0, x:(B[0] + B[2]) / 2, z:(B[1] + B[3]) / 2, hx:(B[2] - B[0]) / 2, hz:(B[3] - B[1]) / 2 });
  const meet = (A, B) => { const dx = B.x - A.x, dz = B.z - A.z, half = (q, ax, az) => Math.abs(ax * q.c - az * q.s) * q.hx + Math.abs(ax * q.s + az * q.c) * q.hz; let m = 1e9;
    for (const [ax, az] of [[A.c, -A.s], [A.s, A.c], [B.c, -B.s], [B.s, B.c]]) { const o = half(A, ax, az) + half(B, ax, az) - Math.abs(dx * ax + dz * az); if (o <= 0) return 0; m = Math.min(m, o); } return m; };
  const note = (key, d, at, st, what) => { const e = W.hit.get(key); if (!e || d > e[0]) W.hit.set(key, [f2(d), at.map(f2), st, what.map(f2), Math.round(v.S.time)]); };
  const walls = (name, r, R, at, st, not) => { for (const [k, q] of v.COL) { if (q[2] < r.x - R || q[0] > r.x + R || q[3] < r.z - R || q[1] > r.z + R || k.startsWith('gateShut') || not(k)) continue; const d = meet(r, box(q)); if (d > .03) note(`${name} into ${k}`, d, at, st, q); } };
  const OWN = { truck:/^(truck|vehTmp)$/, flat:/^(supply|vehTmp)$/, truck2:/^(truck2|vehTmp)$/, car:/^(car|vehTmp)$/, iceVan:/^(ice|van|vehTmp)/, bus:/^(trBus|vehTmp)$/ }, stOf = n => n === 'truck' ? v.truck.state : n === 'flat' ? v.sup.state : n === 'truck2' ? v.truckB.state : n === 'car' ? (v.trip ? `${v.trip.phase}` : 'parked') : n === 'bus' ? v.BUS.state : 'on its way';
  const list = () => { const L = [['truck', v.M.truck], ['flat', v.M.flat], ['truck2', v.M.truck2], ['car', v.M.car], ['iceVan', v.M.iceVan]], X = v.L13; if (v.BUS && v.BUS.o) L.push(['bus', v.BUS.o]); if (X && X.sh && X.sh.g) L.push(['shuttle', X.sh.g]);
    for (const site of X ? [X.p2, X.west, X.hill && X.hill.site, X.air].filter(Boolean) : []) (site.vehicles || []).forEach((q, i) => { if (q.g && !L.some(e => e[1] === q.g)) L.push([`${site.id || 'site'}:${q.kind || q.name || (q.g.name || (q.g.children[0] || {}).name || '') + '#' + i}`, q.g, q]); }); return L; };
  // what may stand in each other: the low-loader with its own trailer and what drives up onto it; the tug with the aeroplane on its bar (a rectangle is no aeroplane)
  const together = (a, b) => (/ll_|lowloader/.test(a + b) && /:/.test(a) && /:/.test(b)) || (/air:(tug|air)/.test(a) && /air:(tug|air)/.test(b));
  const look = (n, m, q, L) => { const b = outline(m, q && q.way || null); if (!b) return; const o = m.position, a = m.rotation.y, r = rect(o.x, o.z, a, b), R = Math.hypot(r.hx, r.hz) + .1, at = [o.x, o.z, a], st = stOf(n); W.moved++; W.kinds[`${n} ${st}`] = (W.kinds[`${n} ${st}`] || 0) + 1;
    if (q && q.way && q.way.at && !W.ways.has(q.way)) W.ways.set(q.way, [n, b, !!q.rev]);
    const ford = /:dun/.test(n) && Math.abs(o.x - 1.7) < 2;   // the ford: Duns drive through the river there
    walls(n, r, R, at, st, k => (OWN[n] && OWN[n].test(k)) || /^p2:v/.test(k) || (ford && /^p2:(bank|riverGate)/.test(k)));
    if (Math.abs(o.x) > 76 && o.z > 13 && o.z < 19) return;   // beyond the picture's edge the road's traffic is made and put away
    for (const [n2, m2, q2] of L) { if (m2 === m || !m2 || !m2.visible || !m2.parent || Math.hypot(m2.position.x - o.x, m2.position.z - o.z) > 9 || together(n, n2)) continue; const b2 = outline(m2, q2 && q2.way || null); if (!b2) continue; const d = meet(r, rect(m2.position.x, m2.position.z, m2.rotation.y, b2)); if (d > .05) note(`${n} into the vehicle ${n2}`, d, at, st, [m2.position.x, m2.position.z, m2.rotation.y]); } };
  W.proof = () => { const m = v.M.truck, was = [m.position.x, m.position.z, m.rotation.y, m.visible], L = [['truck', m], ['flat', v.M.flat]], f = v.M.flat, wf = [f.position.x, f.position.z, f.visible]; m.visible = true; m.position.set(22.5, 0, 12.5); m.rotation.y = 0; f.visible = true; f.position.set(22, 0, 14); look('truck', m, null, L); const k = [...W.hit.keys()]; [m.position.x, m.position.z, m.rotation.y, m.visible] = was; [f.position.x, f.position.z, f.visible] = wf; W.hit.clear(); W.kinds = {}; W.moved = 0; return k; };
  // the whole way of everything that drove on plant 2, the hill and the airfield, not only the piece it had time for (doors open for whoever passes)
  W.sweepWays = () => { let n = 0; for (const [w, [name, b, rev]] of W.ways) { if (/air:air/.test(name)) continue;
    for (let d = 0; d <= w.len; d += .25) { const o = w.at(d), a = o.yaw + (rev ? Math.PI : 0), r = rect(o.x, o.z, a, b); n++; if (Math.abs(o.x - 1.7) < 1 && /dun|tarn/i.test(name)) continue; walls(`way of ${name}`, r, Math.hypot(r.hx, r.hz) + .1, [o.x, o.z, a], `at ${Math.round(d)}`, k => /xgS|^p2:v|bank|riverGate|Door|bigtom/.test(k)); } } return [W.ways.size, n]; };
  const dk = [0, 0];
  window.__each = () => { W.n++; const S = v.S;
    dk[0] = v.truck.state === 'docked' ? dk[0] + .05 : 0; dk[1] = v.truckB.state === 'docked' ? dk[1] + .05 : 0; if (dk[0] > 30 && S.order) S.order.ready = true; if (dk[1] > 30 && S.order2) S.order2.ready = true;   // loaded in half a minute: this is about the driving
    const L = list(); for (const [n, m, q] of L) { if (!m || !m.visible || !m.parent) continue; const o = m.position, was = W.seen.get(m); if (!isFinite(o.x + o.z + m.rotation.y)) { W.hit.set(`${n} is nowhere`, [9, [], '', [], 0]); continue; }
      W.seen.set(m, [o.x, o.z, m.rotation.y]); if (was && Math.hypot(was[0] - o.x, was[1] - o.z) + Math.abs(was[2] - m.rotation.y) > 1e-4) look(n, m, q, L); } };
});
const proof = await ev(() => window.__V.proof()); check(proof.some(k => k.startsWith('truck into c') || /Fence/.test(k)) && proof.includes('truck into the vehicle flat'), `the test sees a lorry in the gate pillar and a lorry in a lorry (${proof.join(', ')})`);
const deliver = () => ev(lv => { const v = window.__iv, S = v.S; S.cash = Math.max(S.cash, 3e5); v.setWx('clear');   /* in deep snow the owner sleeps at the office */
  if (lv >= 3 && !S.delivery) { S.store = Math.min(S.store, 10); for (const m of ['steel', 'timber']) { const l = v.lotsNow(m).filter(l => !v.noOrder(m, l[0])); if (l.length) v.orderMat(m, l[0][0]); } } if (S.call && !(S.order && S.order2)) v.acceptCall(); }, lv);
for (let i = 0; i < 8; i++) { await deliver(); await run(150); }
const R = await ev(() => { const W = window.__V; const sw = W.sweepWays(); return { sw, kinds:W.kinds, moved:W.moved, hit:[...W.hit].map(([k, e]) => [k, ...e]).sort((a, b) => b[1] - a[1]) }; });
const need = ['truck', ...(lv > 2 ? ['flat'] : []), ...(lv > 5 ? ['truck2'] : [])].flatMap(n => [`${n} arrive`, `${n} leave`]).concat(['car out', 'car back', 'car park']).filter(k => !(R.kinds[k] > 20));
check(!need.length, `Level ${lv}: every lorry was seen coming and going, and the car (not seen: ${need.join(', ') || 'none'})`);
check(R.moved > 500 && !R.hit.length, `Level ${lv}: no vehicle drives through anything (${R.moved} places of moving vehicles looked at, ${R.hit.length} things hit): ${R.hit.slice(0, 40).map(e => JSON.stringify(e)).join(' ')}`);
console.log('whole ways looked at', JSON.stringify(R.sw)); console.log('driven:', JSON.stringify(R.kinds)); done();
