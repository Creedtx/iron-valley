// Build 0.70: Bolt never gets stuck. One level a run, three parts (all without a third argument):
//   walk    the owner walks to places all over the works and the later sites, by the way finder and by the joystick, and stands; the dog must be there
//   places  his kennel, the bench, the shade, the welcome out of the car and the whole night round, from five corners of the works
//   scenes  the player's video (the owner at the far kerb of Mill Road), a lorry standing across his way, people in the wicket, a shut gate
// IV_SAVES=<folder with save_l<n>.json> node tools/dog070.mjs <url> <out> <level> [parts, with commas] [minutes] [seed]
import { openWorks } from './level_base.mjs';
const [url, out, lv, parts = 'walk,places,scenes', mins = 5, seed = 1] = process.argv.slice(2), has = p => parts === 'all' || parts.split(',').includes(p);
const T = await openWorks(url, `${out}/dog${lv}`, `${process.env.IV_SAVES}/save_l${lv - 1}.json`, { fast:true }), { ev, run, check } = T;
await ev(() => { const v = window.__iv, S = v.S; S.cash = Math.max(S.cash, 3e5); S.faults.length = 0; v.setWx('clear'); v.evNext = 1e9; while (v.cardOpen) v.nextCard(); S.bolt = { joined:true, at:0 }; }); await T.startAt(+lv); await run(3);
await ev(() => { const v = window.__iv, S = v.S, B = v.bolt; S.bolt = { joined:true, at:0 }; S.dogSlip = 0; S.dogSlipAt = [];
  const H = window.__h = {}; H.b = B.o.position; H.o = v.owner.o.position;
  H.free = (x, z, r = .28) => { for (const { b:[x0, z0, x1, z1] } of v.COL.at(x, z)) if (x > x0 - r && x < x1 + r && z > z0 - r && z < z1 + r) return false; return true; };
  H.near = (x, z) => { for (let r = 0; r < 6; r += .3) for (let a = 0; a < 6.28; a += .5) { const q = [x + Math.cos(a) * r, z + Math.sin(a) * r]; if (H.free(...q)) return q; } return [x, z]; };   // the open floor nearest to a spot
  H.dist = () => Math.hypot(H.b.x - H.o.x, H.b.z - H.o.z);
  H.day = () => { while (v.cardOpen) v.nextCard(); S.call = null; v.owner.lock = 0; if (!v.trip) v.owner.o.visible = true; if (S.day && S.time % 600 > 470) S.time -= 300; };
  H.go = (secs, f, each) => { for (let i = 0; i < secs * 20; i++) { H.day(); each && each(); v.step(.05); if (f && f()) return i / 20; } return -1; };
  H.dog = (x, z) => { [H.b.x, H.b.z] = H.near(x, z); Object.assign(B, { path:null, goal:null, trail:[], mode:'follow', noWay:0, ghost:0, hw:null, greetT:0 }); };
  H.owner = (x, z) => { [H.o.x, H.o.z] = H.near(x, z); v.owner.autoPath = null; v.owner.stepTo = null; }; });
const slips = async () => JSON.parse(await ev(() => { const S = window.__iv.S, r = JSON.stringify([S.dogSlip || 0, S.dogSlipAt || []]); S.dogSlip = 0; S.dogSlipAt = []; return r; }));
if (has('walk')) {
  await ev(([seed]) => { const v = window.__iv, H = window.__h; let r = seed * 7919 + 13; const rnd = () => (r = (r * 1103515245 + 12345) % 2147483648) / 2147483648, { b, o } = H, K = ['w', 'a', 's', 'd'];
    const D = window.__dog = { legs:0, late:[], held:0, at:{}, inside:0, jumps:[], hist:[], waits:[], tread:0, treadMax:0, treadAt:'' };
    const goal = () => { for (let i = 0; i < 60; i++) { let x, z; const q = v.siteBounds(), X = v.L13 && v.L13.OPEN; if (X && X.length && rnd() < .4) { const e = X[Math.floor(rnd() * X.length)]; x = e[0] + rnd() * (e[2] - e[0]); z = e[1] + rnd() * (e[3] - e[1]); } else { x = q[0] + rnd() * (q[1] - q[0]); z = q[2] + rnd() * (q[3] - q[2]); if (rnd() < .25) { x = 15.5 + rnd() * 1.5; z = q[3] > 17 ? 13 + rnd() * 6 : 11; } }
      if (!H.free(x, z)) continue; const p = v.findPath(o.x, o.z, x, z); if (!p.length || p.cut) continue; let l = 0, e0 = [o.x, o.z], bad = false; for (const e of p) { l += Math.hypot(e[0] - e0[0], e[1] - e0[1]); if (v.segBlocked(e0[0], e0[1], e[0], e[1], .1)) bad = true; e0 = e; } if (!bad && l < 45 && l > 2) return p; } return null; };
    let phase = 'pick', t = 0, k = 0; const dt = .05; H.owner(2, 5); H.dog(1, 6);
    window.__each = () => { H.day(); t += dt; const next = q => { phase = q; t = 0; k = 0; }, d = H.dist();
      if (phase === 'pick') { const p = rnd() < .75 ? goal() : null; if (p) { v.owner.autoPath = p.map(q => q.slice()); v.owner.stepTo = null; next('walk'); } else { v.keys.add(K[Math.floor(rnd() * 4)]); if (rnd() < .5) v.keys.add(K[Math.floor(rnd() * 4)]); next('keys'); k = 1 + rnd() * 3; } }
      else if (phase === 'keys') { if (t > k) { for (const q of K) v.keys.delete(q); next('stand'); } }
      else if (phase === 'walk') { if ((!v.owner.autoPath || !v.owner.autoPath.length) && !v.owner.stepTo || t > 60) { v.owner.autoPath = null; v.owner.stepTo = null; next('stand'); } }
      else { if (d < 2.4) k += dt; if (k > 2 || t > 20) { D.legs++; D.waits.push(t - k); if (t > 20) { D.late.push(`${d.toFixed(1)} m off, dog ${b.x.toFixed(1)},${b.z.toFixed(1)}, owner ${o.x.toFixed(1)},${o.z.toFixed(1)} ${v.bolt.mode}`); H.dog(o.x + .6, o.z); } next('pick'); } }
      for (const { b:[x0, z0, x1, z1] } of v.COL.at(b.x, b.z)) if (b.x > x0 - .15 && b.x < x1 + .15 && b.z > z0 - .15 && b.z < z1 + .15 && !(v.bolt.ghost > v.T)) { D.inside += dt; break; }
      const L = D.hist[D.hist.length - 1]; if (L && phase !== 'pick' && Math.hypot(b.x - L[0], b.z - L[1]) > .5) D.jumps.push(`${L[0].toFixed(1)},${L[1].toFixed(1)} to ${b.x.toFixed(1)},${b.z.toFixed(1)}`);
      // his legs go and he does not get anywhere, however near the owner is
      { const h = D.hist[D.hist.length - 20]; if (h && v.bolt.sp > .5 && Math.hypot(b.x - h[0], b.z - h[1]) < .12) { D.tread += dt; if (D.tread > D.treadMax) { D.treadMax = D.tread; D.treadAt = `${b.x.toFixed(1)},${b.z.toFixed(1)}, owner ${o.x.toFixed(1)},${o.z.toFixed(1)}`; } } else D.tread = 0; }
      D.hist.push([b.x, b.z, o.x, o.z]); if (D.hist.length > 60) { const h = D.hist.shift(); if (Math.hypot(h[0] - h[2], h[1] - h[3]) > 2.4 && d > 2.4 && Math.hypot(b.x - h[0], b.z - h[1]) < .6) { D.held += dt; const key = `${b.x.toFixed(0)},${b.z.toFixed(0)} to ${o.x.toFixed(0)},${o.z.toFixed(0)}`; D.at[key] = (D.at[key] || 0) + dt; } } }; }, [+seed]);
  await run(mins * 60); const D = await ev(() => { window.__each = null; for (const q of ['w', 'a', 's', 'd']) window.__iv.keys.delete(q); const { hist, ...d } = window.__dog; return d; }), [n, at] = await slips();
  console.log(`   Level ${lv}, seed ${seed}: ${D.legs} walks in ${mins} min, longest wait ${Math.max(0, ...D.waits).toFixed(1)} s, held up ${D.held.toFixed(1)} s ${Object.entries(D.at).map(([k, s]) => `${k} ${s.toFixed(1)} s`).slice(0, 4).join(' | ')}, squeezed ${n} ${JSON.stringify(at.slice(0, 3))}`);
  check(D.legs >= mins * 2 && !D.late.length, `Level ${lv}: wherever the owner stops, the dog comes (${D.legs} walks) ${D.late.join(' | ')}`);
  check(D.treadMax < 1, `Level ${lv}: he never treads on the spot (${D.treadMax.toFixed(1)} s${D.treadMax ? ' at ' + D.treadAt : ''})`);
  check(D.held < 3, `Level ${lv}: he is never held up on the way (${D.held.toFixed(1)} s in all)`); check(D.inside < .5, `Level ${lv}: he never stands inside anything (${D.inside.toFixed(1)} s)`); check(!D.jumps.length, `Level ${lv}: he never jumps ${D.jumps.slice(0, 3).join(' | ')}`); check(n <= 1, `Level ${lv}: he hardly ever has to squeeze through (${n})`); }
if (has('places')) {
  const R = await ev(() => { const v = window.__iv, B = v.bolt, H = window.__h, { b } = H, R = [], spots = [[2, 5], [16, 11.5], [-12, 8], [20, -10], [17, v.siteBounds()[3] > 17 ? Math.min(21, v.siteBounds()[3] - .3) : 11]];
    for (const [name, on] of [['nap', () => { H.owner(9, 8); }], ['hide', () => v.setWx('storm')], ['shade', () => v.setWx('heat')]]) for (const s of spots) { H.owner(-6, 7); H.go(.2); H.dog(...s); on(); const t = H.go(45, () => B.mode === name || B.mode === 'down' && H.dist() < 5, () => { if (name !== 'hide') B.lastMove = -1e9; }); R.push([`${name} from ${s}`, t, b.x, b.z]); v.setWx('clear'); }
    H.owner(9, 8); H.go(1); R.push(['back to the owner', H.go(30, () => H.dist() < 2.4, () => { B.lastMove = v.T; }), b.x, b.z]);
    for (const s of spots) { H.owner(4.5, 11); H.dog(...s); B.greetT = v.T + 20; B.hopped = false; R.push([`the welcome from ${s}`, H.go(25, () => B.hopped), b.x, b.z]); B.greetT = 0; }
    const N = v.NIGHT(); for (let k = 0; k < N.length; k++) { H.dog(N[k][0], N[k][1]); B.mode = 'patrol'; B.pi = k + 1; let i = 0; for (; i < 1200 && B.mode !== 'patrolSniff'; i++) v.boltPatrol(.05); R.push([`night round to ${N[(k + 1) % N.length]}`, i < 1200 ? i / 20 : -1, b.x, b.z]); }
    return R; }), [n, at] = await slips(), bad = R.filter(q => q[1] < 0);
  check(!bad.length, `Level ${lv}: he gets to every place of his own, from everywhere (${R.length - bad.length} of ${R.length}) ${bad.map(q => `${q[0]}: at ${q[2].toFixed(1)},${q[3].toFixed(1)}`).join(' | ')}`); check(n <= 1, `Level ${lv}: and hardly ever squeezes (${n}) ${JSON.stringify(at.slice(0, 3))}`); }
// every way point of the level in turn shut off by a gate that stands right on it: no way he is given may lead through it
if (has('scenes')) { const R = await ev(() => { const v = window.__iv, b = v.bolt.o.position, was = [b.x, b.z], bad = []; let n = 0, cut = 0;
    for (const w of v.NAV) for (const [dx, dz] of [[1, 0], [0, 1]]) { const A = [w.x + dx * .75, w.z + dz * .75], C = [w.x - dx * 1.1, w.z - dz * 1.1]; if (!window.__h.free(...A) || !window.__h.free(...C) || v.wallAt(w.x, w.z)) continue; n++;
      v.COL.set('shutT', dx ? [w.x - .1, w.z - 1.2, w.x + .1, w.z + 1.2] : [w.x - 1.2, w.z - .1, w.x + 1.2, w.z + .1]); [b.x, b.z] = A; const r = v.dogPath(...C); let [x, z] = A, hit = false; if (r.cut) cut++;
      for (const q of r.cut ? r.slice(0, -1) : r) { const d = Math.hypot(q[0] - x, q[1] - z), m = Math.max(1, Math.ceil(d / .04)); for (let i = 1; i <= m; i++) if (v.wallAt(x + (q[0] - x) * i / m, z + (q[1] - z) * i / m) === 'shutT') hit = true; [x, z] = q; }
      if (hit) bad.push(`${w.x.toFixed(1)},${w.z.toFixed(1)}`); v.COL.delete('shutT'); }
    [b.x, b.z] = was; return { n, cut, bad }; });
  check(R.n > 30 && !R.bad.length, `Level ${lv}: no way he is given leads through a shut gate (${R.n} gates tried, ${R.cut} with no way round) ${R.bad.length ? R.bad.length + ' through: ' + R.bad.slice(0, 6).join(' | ') : ''}`); }
if (has('scenes')) {
  const R = await ev(() => { const v = window.__iv, H = window.__h, { b, o } = H, R = [], far = v.siteBounds()[3] > 17;
    const scene = (name, secs, own, dog, each, end) => { H.owner(...own); H.go(.3); H.dog(...dog); const t = H.go(secs, () => H.dist() < 2.4, () => { v.bolt.lastMove = v.T; each && each(); }); end && end(); R.push([name, t, b.x, b.z]); };
    if (far) for (const [i, d] of [[1, [16, 13.4]], [2, [15.2, 13.6]], [3, [16.8, 12.9]], [4, [16, 9]], [5, [8, 13.5]]]) scene(`the video, ${i}: the owner at the far kerb, the dog at ${d}`, 14, [17, 18.9], d);
    if (far) scene('the owner back in the yard, the dog left at the far kerb', 14, [15.6, 9.5], [17, 18.8]);
    // a lorry that stands across his way
    { const m = v.M.truck, was = [m.visible, m.position.x, m.position.z, m.rotation.y, v.truck.state]; scene('a lorry stands across his way', 14, [-6, 8], [4, 8], () => { v.truck.state = 'docked'; m.visible = true; m.position.set(-1, 0, 7.6); m.rotation.y = Math.PI / 2; }, () => { m.visible = was[0]; m.position.set(was[1], 0, was[2]); m.rotation.y = was[3]; v.truck.state = was[4]; }); }
    // people who stand in a narrow place for good: the works wicket, or a gap made for the test
    { const cs = [...v.staffObj.values()].slice(0, 3), at = cs.map(c => [c.o.position.x, c.o.position.z]); v.COL.set('t1', [-3.2, 6, -3, 7.5]); v.COL.set('t2', [-3.2, 8.3, -3, 9.8]); scene('three of the crew stand in a gap', 14, [-6, 8], [0, 8], () => cs.forEach((c, i) => { c.o.visible = true; c.o.position.set(-3.1 + i * .25, 0, 7.75 + (i % 2) * .3); }), () => { cs.forEach((c, i) => c.o.position.set(at[i][0], 0, at[i][1])); }); v.COL.delete('t1'); v.COL.delete('t2'); }
    // the owner stands in a corner, the last footprints a loop along its walls the dog cannot get into: beside the owner he is there, and stands
    { v.COL.set('k1', [-6.2, 7, -3, 7.3]); v.COL.set('k2', [-3.3, 7, -3, 9.4]); H.owner(-3.75, 7.9); H.go(.3); H.dog(-4.2, 8.05); v.bolt.trail = [[-3.45, 7.45], [-3.5, 7.4], [-3.4, 7.5], [-3.42, 8.1], [o.x, o.z]]; let legs = 0; H.go(6, null, () => { v.bolt.lastMove = v.T; if (v.bolt.sp > .5) legs += .05; }); R.push([`the owner in a corner, the dog beside: his legs go for ${legs.toFixed(1)} s of 6`, legs < 1.5 && H.dist() < 2.4 ? 1 : -1, b.x, b.z]); v.COL.delete('k1'); v.COL.delete('k2'); }
    // shut in: no way at all to the owner. He goes as near as he can and waits, without running to and fro; opened, he comes at once
    { const W = [[-8, 5, 4, 5.2], [-8, 9.8, 4, 10], [-8, 5, -7.8, 10], [3.8, 5, 4, 10], [-3.1, 5, -2.9, 10]]; W.forEach((w, i) => v.COL.set('w' + i, w)); const PEN = q => q && q.position.x > -8 && q.position.x < 4 && q.position.z > 5 && q.position.z < 10;
      // from five places: the way he is given ends at the wall and not at a way point inside it. A forklift that drives in the pen is stepped aside for, which costs a few metres more
      for (const [x0, z0] of [[2, 7.5], [2, 8.4], [-1.5, 8.8], [-2.4, 7.55], [0, 6.6]]) { H.owner(-6, 7.5); H.go(.3); H.dog(x0, z0); let way = 0, L = [b.x, b.z], legs = 0, n = 0, veh = false; H.go(7, null, () => { v.bolt.lastMove = v.T; if (PEN(v.fork.o) || (v.bolt.traffic || []).some(q => PEN(q[0]))) veh = true; if (++n > 70 && v.bolt.sp > .5) legs += .05; way += Math.hypot(b.x - L[0], b.z - L[1]); L = [b.x, b.z]; });
        R.push([`shut in, from ${x0},${z0}: he waits near by, ${way.toFixed(1)} m walked, then his legs go for ${legs.toFixed(1)} s${veh ? ', a vehicle in there with him' : ''}`, way < (veh ? 14 : 9) && (veh || legs < .5) ? 1 : -1, b.x, b.z]); }
      W.forEach((w, i) => v.COL.delete('w' + i)); R.push(['the gate opens: he comes at once', H.go(6, () => H.dist() < 2.4, () => { v.bolt.lastMove = v.T; }), b.x, b.z]); }
    void o; return R; }), [n, at] = await slips(), bad = R.filter(q => q[1] < 0);
  for (const q of R) console.log(`   ${q[0]}: ${q[1] < 0 ? 'NOT, he is at ' + q[2].toFixed(1) + ',' + q[3].toFixed(1) : q[1].toFixed(1) + ' s'}`);
  check(!bad.length, `Level ${lv}: every scene ends with the dog beside the owner (${R.length - bad.length} of ${R.length})`); console.log(`   squeezed ${n} ${JSON.stringify(at)}`); }
check(!T.errs.length, 'no errors ' + T.errs.slice(0, 2).join(' | ')); await T.done(); await T.b.close(); console.log(T.fails.length ? `${T.fails.length} FAILED` : 'ALL PASS'); process.exit(T.fails.length ? 1 : 0);
