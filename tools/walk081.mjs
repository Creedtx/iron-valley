// build 0.81: nobody is held up on their way, and nobody is under a wheel
// IV_SAVES=<folder with save_l1..l15.json> node tools/walk081.mjs <url> <outDir> <day|front|body|cross|posts|switch> <level> [seconds]     (Level 1 needs no save)
//   day    a whole working day: nobody has to be freed by the watchdog, and nobody treads on the spot (the legs walk, the body stays)
//   front  the dog is put on the ground in front of everything that really drives, over and over: never under it, and no error
//   body   (Levels 13 to 16) every vehicle that stands on the later sites, in its bay or on its way: the dog and the owner go round it, never through it
//   cross  (from Level 8 on) the works bus has stopped for somebody who goes over the road right in front of it, nearer and nearer: they are over in a few seconds, and it drives on
//   posts  somebody has been pushed against a post, a rail's end or a pier, onto its very edge, and wants to go past it: they are round it in a few seconds (build 0.82: 7.7 s of standing still by the lamp post at the bus stop)
//   switch (Level 16) the last building of the level stands, and from now on Mill Road is driven one way at a time, just as the works bus comes in from the west and two lorries set off for home: nobody stands still (build 0.82: till the evening)
import { openWorks } from './level_base.mjs';
const [url, out, part, L, secs = part === 'day' ? 660 : part === 'body' ? 60 : 700] = process.argv.slice(2), lv = +L, T = await openWorks(url, `${out}/walk081_${part}${lv}`, lv === 1 ? 'new' : `${process.env.IV_SAVES}/save_l${lv - 1}.json`, { fast:true }), { ev, run, check } = T;
await T.startAt(lv);
if (part === 'day') {
  await ev(() => { const v = window.__iv, r1 = x => +x.toFixed(1), R = window.__d = { freed:[], tread:[], n0:v.S.unstuck || 0, n:0 }, H = new Map();
    window.__each = v => { if ((v.S.unstuck || 0) !== R.n0) { R.freed.push(...v.S.unstuckLog.slice(R.n0 - v.S.unstuck)); R.n0 = v.S.unstuck; }
      for (const c of v.staffObj.values()) { const p = c.o.position, legs = c.o.visible && c.path && c.path.length && (c.clip === 'walk' || c.clip === 'carry' && c.action && c.action.timeScale > 0) && !c.seated && !c.seated8 && !c.riding; let h = H.get(c); if (legs) R.n++;
        if (!legs || !h || Math.hypot(p.x - h.x, p.z - h.z) > .3) { H.set(c, legs ? { x:p.x, z:p.z, t:0 } : null); continue; }
        h.t += .05; if (h.t > 1.5 && !h.told) { h.told = true; R.tread.push(`${c.st.name}:${c.state} at ${r1(p.x)},${r1(p.z)} to ${c.path[0].slice(0, 2).map(r1)} (${Math.round(v.dayMin())} min)`); } } }; });
  await run(+secs); const R = await ev(() => window.__d);
  check(R.n > 500 && !R.freed.length, `Level ${lv}: nobody had to be freed on the way in ${secs} s (${R.n} steps walked)${R.freed.length ? `. BUT ${R.freed.length}: ${R.freed.slice(0, 6).join(' | ')}` : ''}`);
  check(!R.tread.length, `Level ${lv}: nobody treads on the spot${R.tread.length ? `. BUT ${R.tread.length}: ${R.tread.slice(0, 6).join(' | ')}` : ''}`);
} else if (part === 'cross') {
  await run(5);
  const R = await ev(() => { const v = window.__iv, B = v.BUS, out = [], c = [...v.staffObj.values()].find(c => c.st.role === 'clerk') || [...v.staffObj.values()][0]; if (!B || !B.o) return null; let s0 = B.ways().inStop, day = v.S.time; while (v.cardOpen) v.nextCard();
    for (let gap = .1; gap < 1.05; gap += .05) { B.go('east', s0 + 3.4); v.step(.05); B.v = 0; const x = B.o.position.x + 3.62 + gap, far = [x - .5, 22.15];   // on the road already, half a stride from the kerb by the gate, over to the far side: the line comes nearer to its bumper with every step (June's did)
      c.need = null; c.lunch = null; c.task = null; c.seated = false; c.ofSat = false; c.ofPts = c.outPts = null; c.gone = false; c.leaving = false; c.bus = false; c.o.visible = true; c.roundT = c.rnd = c.rndSum = c.slimT = 0; c.wd = null; c.state = 'toDesk'; c.o.position.set(x, 0, 14.7); c.path = [far.slice()]; c.goal = far.slice();
      let t = 0; for (; t < 30; t += .05) { v.S.time = day; v.step(.05); if (c.o.position.z > 17.7) break; if (c.state !== 'toDesk') break; } out.push([+gap.toFixed(2), +t.toFixed(1)]); }
    return out; });
  if (!R) check(false, `Level ${lv}: there is no works bus yet`); else check(R.every(r => r[1] < 5), `Level ${lv}: the bus stands, somebody goes over the road .10 to 1.00 m in front of it, ${R.length} times: over in ${Math.max(...R.map(r => r[1]))} s at most ${JSON.stringify(R.filter(r => r[1] >= 5))}`);
} else if (part === 'posts') {
  await run(5);
  const R = await ev(() => { const v = window.__iv, f = x => +x.toFixed(2), out = [], c = [...v.staffObj.values()].find(c => c.st.role === (v.S.level >= 8 ? 'clerk' : 'operator')) || [...v.staffObj.values()][0], L = new Map(), day = v.S.time, ST = v.S.level >= 8 ? 'toDesk' : 'toWork'; while (v.cardOpen) v.nextCard();
    for (let x = -60; x < 90; x += .5) for (let z = -24; z < 48; z += .5) for (const e of v.COL.at(x, z)) if (!e.thru && !/truck|car|leaf|veh|bus|fork|sup/i.test(e.k) && e.b[2] - e.b[0] < .6 && e.b[3] - e.b[1] < .6 && Math.min(e.b[2] - e.b[0], e.b[3] - e.b[1]) > .1) L.set(e.k, e.b);
    const inBox = (x, z, k0, m = 0) => v.COL.at(x, z).some(({ k, b, thru }) => !thru && k !== k0 && x > b[0] - m && x < b[2] + m && z > b[1] - m && z < b[3] + m), open = (ax, az, bx, bz, k0) => { const n = Math.ceil(Math.hypot(bx - ax, bz - az) / .1); for (let i = 0; i <= n; i++) if (inBox(ax + (bx - ax) * i / n, az + (bz - az) * i / n, k0, .3)) return false; return true; };
    for (const [k, b] of L) { const cx = (b[0] + b[2]) / 2, cz = (b[1] + b[3]) / 2, hx = (b[2] - b[0]) / 2, hz = (b[3] - b[1]) / 2; let did = 0;
      for (const [ex, ez, gx, gz] of [[0, 1, -1, 0], [0, 1, 1, 0], [0, -1, -1, 0], [0, -1, 1, 0], [1, 0, 0, 1], [1, 0, 0, -1], [-1, 0, 0, 1], [-1, 0, 0, -1], [1, 0, -1, 0], [-1, 0, 1, 0], [0, 1, 0, -1], [0, -1, 0, 1]]) { const x = cx + ex * (hx - .02), z = cz + ez * (hz - .02), t = [cx + gx * (hx + 2), cz + gz * (hz + 2)];
        if (did >= 3 || inBox(x, z, k) || !open(cx + gx * (hx + .4), cz + gz * (hz + .4), ...t, k)) continue; did++;
        c.need = null; c.lunch = null; c.task = null; c.seated = false; c.ofSat = false; c.ofPts = c.outPts = null; c.gone = false; c.leaving = false; c.bus = false; c.o.visible = true; c.outQ = null; c.outT = c.pauseUntil = c.roundT = c.rnd = c.rndSum = c.slimT = c.wallN = c.detourN = 0; c.wd = null; c.state = ST; c.o.position.set(x, 0, z); c.path = [t.slice()]; c.goal = t.slice();
        let s = 0; for (; s < 12; s += .05) { v.S.time = day; c.state = ST; v.step(.05); if (Math.hypot(c.o.position.x - x, c.o.position.z - z) > .5 || !c.path || !c.path.length) break; } out.push([k, f(x), f(z), +s.toFixed(1), f(c.o.position.x), f(c.o.position.z), s >= 3 ? JSON.stringify([c.path && c.path.slice(0, 2), t, c.clip, c.detourN, c.pauseUntil > v.T, [...v.staffObj.values()].filter(q => q !== c && q.o.visible && Math.hypot(q.o.position.x - x, q.o.position.z - z) < 1).map(q => `${q.st.name} ${q.state} ${f(q.o.position.x)},${f(q.o.position.z)}`)]) : '']); } }
    return out; });
  const bad = R.filter(r => r[3] >= 3); check(R.length > 5 && !bad.length, `Level ${lv}: pushed onto the edge of a post or a pier, ${R.length} times at ${new Set(R.map(r => r[0])).size} of them: on their way again after ${Math.max(...R.map(r => r[3]))} s at most${bad.length ? `. BUT ${bad.length}: ${bad.slice(0, 8).map(r => `${r[0]} at ${r[1]},${r[2]}: ${r[3]} s ${r[6]}`).join(' | ')}` : ''}`);
} else if (part === 'switch') {
  await T.day(2, 200); await run(3); const id = await ev(() => { const S = window.__iv.S, k = ['tower16', 'mess16'].find(k => S.restored[k]); delete S.restored[k]; return k; }), base = await T.dump();
  for (const X0 of [-75, -58, -48, -20, 20]) { await T.load(base); await run(2); const R = await ev(([id, X0]) => { const v = window.__iv, S = v.S, B = v.BUS, was = !!v.L16.built; B.go('east', 0); for (let k = 0; k < 900 && B.o.position.x < X0; k++) v.step(.05); v.W.finish(id); for (let i = 0; i < 4; i++) v.step(.05); let n = 0; if (v.truck.state === 'docked' && S.order) { S.order.ready = true; v.signOrder(v.owner); n++; } if (v.truckB.state === 'docked' && S.order2) { S.order2.ready = true; v.signOrder2(v.owner); n++; }
      const M3 = [['the bus', () => B.state === 'east' && B.o], ['dock 1 lorry', () => v.truck.state === 'leave' && v.M.truck], ['dock 2 lorry', () => v.truckB.state === 'leave' && v.M.truck2]].map(([k, m]) => ({ k, m, t:0, w:0, x:0, z:0 })); for (let i = 0; i < 1600; i++) { S.call = null; while (v.cardOpen) v.nextCard(); v.step(.05); for (const e of M3) { const m = e.m(); if (!m) { e.t = 0; continue; } const p = m.position; if (Math.hypot(p.x - e.x, p.z - e.z) < .002) e.w = Math.max(e.w, e.t += .05); else e.t = 0; e.x = p.x; e.z = p.z; } }
      return { was, now:!!v.L16.built, n, w:M3.map(e => [e.k, +e.w.toFixed(1)]), home:B.state !== 'east' && v.truck.state !== 'leave' && v.truckB.state !== 'leave' }; }, [id, X0]);
    check(!R.was && R.now && R.n > 0 && R.home && R.w.every(e => e[1] < 30), `Level ${lv}: the road changes its rule with the bus at ${X0}: ${R.n} lorries go home, everybody arrives, nobody stands still for long (${R.w.map(e => e.join(' ')).join(' s, ')} s)${R.was || !R.now ? ' THE LEVEL WAS NOT FINISHED JUST THEN' : ''}`); }
} else if (part === 'body') {
  await run(+secs); const R = await ev(() => { const v = window.__iv, S = v.S, B = v.bolt, o = v.owner; S.bolt = { joined:true, at:0 }; v.step(.05); const b = B.o.position, q = o.o.position, r1 = x => +x.toFixed(1), out = [], seen = new Set(), list = [];
    for (const s of [v.L13.p2, v.L13.west, v.L13.hill, v.L13.air]) for (const e of s ? s.vehicles : []) if (e.g && e.L && !seen.has(e.g)) { seen.add(e.g); list.push(e); }
    const free = ([x, z], r = .28) => { for (const { b:[x0, z0, x1, z1] } of v.COL.at(x, z)) if (x > x0 - r && x < x1 + r && z > z0 - r && z < z1 + r) return false; return true; };
    const inside = (e, p, r) => { const g = e.g.position, a = e.g.rotation.y, c = Math.cos(a), s = Math.sin(a), dx = p.x - g.x, dz = p.z - g.z, x = dx * c - dz * s, z = dx * s + dz * c; return x > -e.L.back - r && x < e.L.front + r && Math.abs(z) < e.L.half + r; };
    const wor = (e, x, z) => { const g = e.g.position, a = e.g.rotation.y, c = Math.cos(a), s = Math.sin(a); return [g.x + x * c + z * s, g.z - x * s + z * c]; }, tick = () => { while (v.cardOpen) v.nextCard(); S.call = null; o.lock = 0; v.step(.05); };
    for (const e of list) { const real = () => e.g.visible && e.g.parent, name = `${e.kind || (e.way ? 'lorry' : 'parked')} ${r1(e.g.position.x)},${r1(e.g.position.z)}`; if (!real() || Math.abs(e.v || 0) > .02) continue;
      const mid = (e.L.front - e.L.back) / 2, m = e.L.half + .75, A = wor(e, mid, m), C = wor(e, mid, -m), taken = p => !free(p) || list.some(u => u !== e && u.g.visible && u.g.parent && inside(u, { x:p[0], z:p[1] }, .25)); if (taken(A) || taken(C)) continue;
      const P0 = e.g.position.clone(), still = () => real() && e.g.position.distanceTo(P0) < .05; let dogIn = 0, own = 0, t = 0, slip = S.dogSlip || 0, ok = true;
      q.x = C[0]; q.z = C[1]; o.autoPath = null; o.stepTo = null; b.x = A[0]; b.z = A[1]; Object.assign(B, { path:null, goal:null, trail:[], mode:'follow', noWay:0, ghost:0, hw:null, greetT:0, off:null, v:0, dodge:null, asideTo:null });
      for (; t < 9 && ok; t += .05) { q.x = C[0]; q.z = C[1]; tick(); ok = still(); if (ok && inside(e, b, -.08)) dogIn += .05; if (Math.hypot(b.x - q.x, b.z - q.z) < 1.8 && !inside(e, b, 0) && B.v < .3) break; }
      slip = (S.dogSlip || 0) - slip; if (ok) { b.x = A[0]; b.z = A[1]; q.x = C[0]; q.z = C[1]; for (let k = 0; k < 90 && ok; k++) { if (!o.autoPath || !o.autoPath.length) o.autoPath = [A.slice()]; tick(); ok = still(); if (ok && inside(e, q, -.08)) own += .05; if (Math.hypot(q.x - A[0], q.z - A[1]) < .3) break; } o.autoPath = null; }
      out.push({ name, dogIn, own, t, slip }); }
    return out; });
  const f = R.filter(q => q.dogIn > .11 || q.own > .11 || q.slip); check(R.length >= 1 && !f.length, `Level ${lv}: ${R.length} standing vehicles on the later sites, the dog and the owner go round every one (he is with the owner after ${Math.max(0, ...R.map(q => q.t)).toFixed(1)} s at most)${f.length ? `. BUT ${f.length}: ${f.slice(0, 6).map(q => `${q.name}: dog in it ${q.dogIn.toFixed(1)} s, owner ${q.own.toFixed(1)} s${q.slip ? ', slipped' : ''}`).join(' | ')}` : ''}`);
} else {
  await ev(() => { const v = window.__iv, S = v.S, B = v.bolt; S.bolt = { joined:true, at:0 }; const R = window.__u = { n:0, bad:[], held:0, by:{}, err:[] }; let cur = null, seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, r1 = x => +x.toFixed(1);
    const free = (x, z, r = .28) => { for (const { b:[x0, z0, x1, z1] } of v.COL.at(x, z)) if (x > x0 - r && x < x1 + r && z > z0 - r && z < z1 + r) return false; return true; };
    const over = (e, p, r) => { const o = e.m.position, a = e.m.rotation.y, c = Math.cos(a), s = Math.sin(a), dx = p.x - o.x, dz = p.z - o.z, x = dx * c - dz * s, z = dx * s + dz * c; return x > -e.L.back - r && x < e.L.front + r && Math.abs(z) < e.L.half + r; };
    const name = e => e.V === v.truck ? 'lorry 1' : e.V === v.sup ? 'supply' : e.V === v.truckB ? 'lorry 2' : e.m === v.M.car ? 'car' : e.m === v.M.bus ? 'bus' : 'site';
    const st = v.step; v.step = dt => { try { st(dt); } catch (e) { if (R.err.length < 4) R.err.push(e.stack.split('\n').slice(0, 2).join(' ')); } };
    window.__each = v => { if (!B.o || !B.o.visible) return; const b = B.o.position; let LV; try { LV = v.HEED.all(); } catch (e) { return; }
      if (cur) { cur.t += .05; const e = LV.find(q => q.m === cur.m); if (e) { if (over(e, b, -.08)) cur.under += .05; if (e.v < .1) cur.held += .05; } if (!e || cur.t > 7) { R.held = Math.max(R.held, cur.held); if (cur.under > .05) R.bad.push(`${cur.n} at ${cur.at} for ${cur.under.toFixed(2)} s`); cur = null; } return; }
      const c = LV.filter(e => e.v > .4 && e.len - e.s > 3.4); if (!c.length) return; const e = c[Math.floor(rnd() * c.length)], q = e.at(e.s + 3.1 + rnd() * Math.min(5, e.len - e.s - 3.2)), side = (rnd() - .5) * 2.2, go = e.at(e.s + .6), dx = go.x - e.m.position.x, dz = go.z - e.m.position.z, x = q.x + Math.sin(q.yaw) * side + dx * 2.8, z = q.z + Math.cos(q.yaw) * side + dz * 2.8;
      if (over(e, { x, z }, .5) || !free(x, z) || v.HEED.reach(e, x, z, .1, 12) === Infinity) return; b.x = x; b.z = z; Object.assign(B, { path:null, goal:null, trail:[], mode:'follow', noWay:0, ghost:0, hw:null, greetT:0, off:null, v:0 }); const n = name(e); R.n++; R.by[n] = (R.by[n] || 0) + 1; cur = { m:e.m, n, t:0, under:0, held:0, at:[r1(x), r1(z)] }; }; });
  await run(+secs); const R = await ev(() => window.__u);
  check(R.n >= 5 && !R.bad.length, `Level ${lv}: ${R.n} times in front of something that drives (${Object.entries(R.by).map(a => a.join(' ')).join(', ')}), never under it (it waited for him ${R.held.toFixed(1)} s at most)${R.bad.length ? `. BUT ${R.bad.join(' | ')}` : ''}`);
  check(!R.err.length, `Level ${lv}: no error while he looks at it${R.err.length ? `. BUT ${R.err.join(' | ').slice(0, 300)}` : ''}`);
}
await T.done();
