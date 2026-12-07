// build 0.41, from a player's screenshots: nobody walks through a coil (or any other solid thing); loaders carrying to a
// lorry that is loaded or gone turn back; the night line names Bolt only once he has joined; lunch is eaten indoors, in a
// mess that grows a table at a time with the crew, and the smokers go out to their corner on the front wall and talk.
//   node tools/fixes044.mjs <url> <outDir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:900, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a);
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const run = s => ev(s => { const v = window.__iv; for (let i = 0; i < s * 20; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } }, s);

// 0. Level 2 with its crew; the mess has a table for the first three (two hands and Gus), a second when the crew grows to six
const m0 = await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startMillBuild(false); v.finishMill(false);
  for (let i = 0; i < 40; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } const r = { eaters:v.messEaters(), tables:v.messTables() };
  v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.time = v.dayNo() * v.DAY_S + 30;
  for (let i = 0; i < 40; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } r.eaters2 = v.messEaters(); r.tables2 = v.messTables(); r.boxes = v.COLKEYS().filter(k => /^mess\d$/.test(k)).length; r.messN = S.messN; return r; });
check(m0.eaters === 3 && m0.tables === 1, `three eat at first (two hands and Gus): one table of four (${JSON.stringify(m0)})`);
check(m0.eaters2 === 6 && m0.tables2 === 2 && m0.boxes === 2 && m0.messN === 2, `six eat once the crew grows: a second table carried in, both solid (${JSON.stringify(m0)})`);

// 1. solid things: the coil in its cradle at the pipe mill's feed, mill 2's plinth step, the saw's infeed; the owner cannot stand in them
const so = await ev(() => { const v = window.__iv, P = v.P, keys = v.COLKEYS(), r = { keys:['pfeed', 'sawInfeed', 'butts'].filter(k => !keys.includes(k)) };
  const q = v.owner.o.position, x0 = q.x, z0 = q.z; q.set(P.pfeed[0], 0, P.pfeed[1] + .2); v.collide(q, true); r.pushed = !v.wallAt(q.x, q.z); r.at = [+q.x.toFixed(2), +q.z.toFixed(2)];
  r.inCoil = Math.hypot(q.x - P.pfeed[0], q.z - (P.pfeed[1] + .2)) < .3; q.set(x0, 0, z0); return r; });
check(!so.keys.length, `the coil cradle, the saw's infeed and the smokers' bucket are solid (missing: ${so.keys.join(',') || 'none'})`);
check(so.pushed && !so.inCoil, `the owner put into the coil at the pipe mill's feed steps out of it (${JSON.stringify(so)})`);

// 2. the night line: Bolt keeps watch only once he has joined
const nw = await ev(() => { const v = window.__iv, S = v.S, was = S.bolt; S.bolt = null; const a = v.nightWatch(); S.bolt = { joined:true }; const b2 = v.nightWatch(); S.bolt = was; return [a, b2]; });
check(!/Bolt/.test(nw[0]) && /Bolt/.test(nw[1]), `the night line names Bolt only when he is here (${nw.join(' / ')})`);

// 3. lunch indoors: everyone at a place in the mess, the smokers out at their corner after eating, the talk going round
await ev(() => { const v = window.__iv; v.S.time = v.dayNo() * v.DAY_S + 299; });
let seen = { eatAll:false, inMess:true, outside:[], smokers:[], smokeOut:new Set(), hats:false, talk:0 };
for (let t = 0; t < 33; t++) { await run(1);
  const s = await ev(() => { const v = window.__iv, all = [...v.staffObj.values(), v.folk.get('gus')].filter(Boolean), m = v.dayMin();
    return { m:Math.floor(m), lunch:v.lunchTime(), all:all.map(c => ({ n:(c.st && c.st.name) || 'Gus', lunch:c.lunch || null, i:c.lunchI ?? null, kind:c.lunchI != null ? v.SEATS[c.lunchI].kind : null, x:c.o.position.x, z:c.o.position.z, smoker:v.isSmoker(c) })),
      talks:v.S.lunchTalks || 0 }; });
  if (s.lunch && s.m >= 314 && s.m < 318 && s.all.every(c => c.lunch === 'eat')) seen.eatAll = true;
  for (const c of s.all) if (c.lunch === 'eat') { const inside = c.x > -11.7 && c.x < 2 && c.z > -10.2 && c.z < -2.8; if (c.kind === 'mess' && !inside) seen.inMess = false; if (c.kind !== 'mess' && c.kind !== 'smoke') seen.outside.push(c.n); if (c.kind === 'smoke') seen.smokeOut.add(c.n); }
  if (s.m === 320) seen.smokers = s.all.filter(c => c.smoker).map(c => c.n);
  seen.talk = s.talks;
  if (s.m === 321) { await ev(() => { const v = window.__iv; v.owner.o.position.set(-5, 0, -1.2); v.camLock = [-8.4, -3.6]; v.camZoom = .55; }); await new Promise(r => setTimeout(r, 3000)); await p.screenshot({ path:path.join(out, 'f44_mess_lunch.png') }); await ev(() => { window.__iv.camLock = null; }); } }
check(seen.eatAll, 'by 12:14 the whole crew and Gus are at lunch, every one at his place');
check(seen.inMess && !seen.outside.length, `the places are in the mess inside the workshop or at the smokers' corner, none out on the yard (${seen.outside.join(',')})`);
check(seen.smokers.length > 0 && seen.smokers.every(n => seen.smokeOut.has(n)), `the smokers (${seen.smokers.join(', ')}) go out to their corner after eating (${[...seen.smokeOut].join(', ')})`);
check(seen.talk >= 2, `they talk over lunch (${seen.talk} exchanges)`);
await run(4);
const after = await ev(() => { const v = window.__iv; return [...v.staffObj.values(), v.folk.get('gus')].filter(Boolean).map(c => ({ n:(c.st && c.st.name) || 'Gus', lunch:c.lunch, inBox:v.wallAt(c.o.position.x, c.o.position.z) })); });
check(after.every(c => !c.lunch && !c.inBox), `12:30: everybody up from the tables and back out, nobody left standing in a table (${JSON.stringify(after.filter(c => c.lunch || c.inBox))})`);

// 3b. the hard hat on its post while the saw's operator is away at the training bench: solid, and clear of every work spot
const hat = await ev(() => { const v = window.__iv, S = v.S, op = v.staffOf('operator')[0]; op.st.trainUntil = S.time + 120; for (let i = 0; i < 20; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); }
  const h = v.M.hats && v.M.hats.saw, r = { shown:!!(h && h.visible), solid:v.COLKEYS().includes('hat_saw') }; if (h) { const q = h.position; r.at = [+q.x.toFixed(2), +q.z.toFixed(2)];
    r.near = Object.entries(v.P).filter(([k, p]) => Array.isArray(p) && p.length === 2 && typeof p[0] === 'number' && Math.hypot(p[0] - q.x, p[1] - q.z) < .7).map(([k]) => k); }
  op.st.trainUntil = 0; for (let i = 0; i < 20; i++) v.step(.05); r.gone = !v.COLKEYS().includes('hat_saw'); return r; });
check(hat.shown && hat.solid && !hat.near.length && hat.gone, `the saw operator's hard hat hangs on its post while he trains: solid, clear of every work spot, gone when he is back (${JSON.stringify(hat)})`);

// 4. loaders turn back: carrying crates to a lorry whose order is complete, they take them back to the pallet
const tb = await ev(() => { const v = window.__iv, S = v.S; S.time = v.dayNo() * v.DAY_S + 60; S.call = { qty:6, pq:0, tq:0, l2:false, l3:false, l4:false, pay:400, client:'Test Co', deadline:900 }; v.acceptCall(); v.closeOffice(); while (v.cardOpen) v.nextCard();
  S.pallet = 10; v.syncPallet(); v.briefOrder(v.owner); let i = 0, c = null;
  for (; i < 6000; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); c = v.staffOf('loader').find(o => o.state === 'toTruck' && o.stack.length && Math.hypot(o.o.position.x - v.P.drop[0], o.o.position.z - v.P.drop[1]) > 3 && Math.hypot(o.o.position.x - v.P.pallet[0], o.o.position.z - v.P.pallet[1]) > 3); if (c) break; }
  if (!c) return { found:false, truck:v.truck.state, bed:S.bed };
  const r = { found:true, carry:c.stack.length, before:S.turnBacks || 0, pallet0:S.pallet, bed0:S.bed }; S.order.ready = true;
  for (let k = 0; k < 8; k++) v.step(.05); r.state = c.state; r.after = S.turnBacks || 0;
  for (let k = 0; k < 1200 && c.stack.length; k++) { if (v.cardOpen) v.nextCard(); v.step(.05); } r.left = c.stack.length; r.pallet1 = S.pallet; r.bed1 = S.bed; return r; });
check(tb.found && tb.after > tb.before && /^return/.test(tb.state), `a loader on his way to the lorry turns back when its order is complete (${JSON.stringify(tb)})`);
check(tb.found && tb.left === 0 && tb.bed1 === tb.bed0, `he puts the crates back instead of loading them (${JSON.stringify(tb)})`);

// 5. the mess at full size: six tables, every place walkable to, the desk still reachable
const fs6 = await ev(() => { const v = window.__iv; v.S.messN = 6; v.syncMess(); for (let i = 0; i < 10; i++) v.step(.05);
  // a body (radius .27) fits all the way, allowing a sidestep of up to .3 m: a lane narrower than a man passes the path search's
  // .18 m padding and stops the man (build 0.41b: the lane by the wall and the aisle between the rows were 0.45 and 0.5 m)
  const boxes = [...v.COL.entries()].filter(([k]) => !/^(truck|truck2|supply|car|vehTmp|fork)/.test(k)).map(e => e[1]), R = .265;
  const clear = (x, z) => Math.min(...boxes.map(b => Math.hypot(x - Math.max(b[0], Math.min(x, b[2])), z - Math.max(b[1], Math.min(z, b[3])))));
  const fits = (x, z, ux, uz) => { for (let o = 0; o <= .3 + 1e-9; o += .05) if (clear(x - uz * o, z + ux * o) >= R || clear(x + uz * o, z - ux * o) >= R) return true; return false; };
  const res = { tables:v.messTables(), bad:[] }, walkOk = (path, x, z) => { let px = x, pz = z; for (const w of path) { const L = Math.hypot(w[0] - px, w[1] - pz), n = Math.ceil(L / .05); if (L < 1e-6) continue; const ux = (w[0] - px) / L, uz = (w[1] - pz) / L;
      for (let i = 1; i <= n; i++) { const qx = px + (w[0] - px) * i / n, qz = pz + (w[1] - pz) * i / n, k = v.wallAt(qx, qz); if (k) return k; if (!fits(qx, qz, ux, uz)) return `no room for a body at ${qx.toFixed(2)},${qz.toFixed(2)}`; } px = w[0]; pz = w[1]; } return null; };
  v.SEATS.forEach((s, i) => { if (s.u != null && clear(s.ax, s.az) < R) res.bad.push(`${i}: his place behind the chair is ${clear(s.ax, s.az).toFixed(2)} m from a box`); });
  v.SEATS.forEach((s, i) => { for (const [x, z] of [[-5, -1.2], [3, 4], [-9, -7.15]]) { const pth = v.findPath(x, z, s.ax, s.az), e = pth[pth.length - 1], hit = walkOk(pth, x, z); if (hit || Math.hypot(e[0] - s.ax, e[1] - s.az) > .05) res.bad.push(`${i} from ${x},${z}: ${hit || 'short'}`); } });
  const d = v.findPath(-5, -1.2, ...v.P.deskRing); res.desk = walkOk(d, -5, -1.2); res.messN = v.S.messN; return res; });
check(fs6.tables === 6 && !fs6.bad.length && !fs6.desk, `six tables (24 places): every place and the desk reached clear of the tables (${fs6.bad.slice(0, 4).join('; ')}${fs6.desk ? ' desk: ' + fs6.desk : ''})`);
await ev(() => { const v = window.__iv; v.owner.o.position.set(-8.6, 0, -4.9); v.camLock = [-8.6, -4.6]; v.camZoom = .5; }); await new Promise(r => setTimeout(r, 4000)); await p.screenshot({ path:path.join(out, 'f44_mess_full.png') });
check(!errs.length, `no page errors (${errs.slice(0, 3).join(' | ')})`);
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
