// Build 0.39: the car backing into its spot while crew cross its lane to the works wicket (Level 5+): nobody waits on
// anybody for good. The car parks; the crew get through.   node tools/fixes039b.mjs <url>
import fs from 'node:fs'; import path from 'node:path';
import puppeteer from 'puppeteer-core';
const [url] = process.argv.slice(2), mode = "l5";
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (mode === 'l3' || mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; await v.loadModels(['tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
if (mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); v.S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false); });
if (mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); });
if (mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false); v.M.tarp || 0; });
const ev = (f, a) => p.evaluate(f, a); const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const errs = []; p.on('pageerror', e => errs.push(e.message));
const r = await ev(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear');
  for (const r of ['loader', 'helper']) v.hire(r); v.closeOffice(); for (const st of S.staff) st.posted = true; S.time = v.dayNo() * 600 + 30; S.order = null; S.call = null;
  v.startTrip('visit', 'farm'); let n = 0, placed = false, log = [], placedAt = 0;
  while (n++ < 12000) { if (v.cardOpen) { const b = document.querySelector('#storyBody [data-pick="none"]'); if (b) b.click(); if (v.cardOpen) v.nextCard(); }
    const tp = v.trip && v.trip.phase;
    if (tp === 'park' && !placed && v.M.car.position.x < 16.6) { placed = true; placedAt = n; const cs = [...v.staffObj.values()].filter(c => c.st.role !== 'operator').slice(0, 2);
      const set = (c, at, to) => { c.o.position.set(at[0], 0, at[1]); c.state = 'arrive'; c.task = null; c.path = v.findPath(at[0], at[1], to[0], to[1]); c.goal = to.slice(); c.wd = null; };
      if (cs[0]) set(cs[0], [14.8, 10.3], [14.3, 24.4]); if (cs[1]) set(cs[1], [11.5, 10.0], [16.4, 22.6]); }
    if (placed && n - placedAt === 200) { const c = [...v.staffObj.values()].filter(c => c.st.role !== 'operator')[1]; const q = c.path && c.path[0]; if (q) { const dx = q[0] - c.o.position.x, dz = q[1] - c.o.position.z, d = Math.hypot(dx, dz) || 1, nx = c.o.position.x + dx / d * .2, nz = c.o.position.z + dz / d * .2; const vw = v.vehInWay(c, nx, nz); window.__dbg = { veh:vw === 'wait' ? 'wait' : vw ? (vw.round ? 'round' : 'obj') : null, vm:vw && vw.m ? [vw.m === v.M.car ? 'car' : vw.m === v.M.truck ? 'lorry' : vw.m === v.fork.o ? 'forklift' : '?', +vw.m.position.x.toFixed(2), +vw.m.position.z.toFixed(2)] : null, round:vw && vw.round, next:q, laneCur:v.carLane(c.o.position.x, c.o.position.z), laneNext:v.carLane(nx, nz), wall:v.wallAt(nx, nz), wd:c.wd && { t:+c.wd.t.toFixed(1), n:c.wd.n, gave:c.wd.gave }, rnd:c.rnd, roundT:c.roundT, gaveT:c.gaveT, T:v.T, giveWayT:c.giveWayT, carYield:v.CARs.yieldT, carHeld:v.CARs.heldFrom, carPos:[v.M.car.position.x, v.M.car.position.z, v.M.car.rotation.y].map(n => +n.toFixed(2)) }; } }
    v.step(.1); if (placed && !v.trip && !window.__parkedN) window.__parkedN = n; if (placed && n % 20 === 0) log.push([tp, v.dayMin() | 0, window.__iv.CARs && +(window.__iv.CARs.yieldT || 0).toFixed(1), +v.T.toFixed(1), +v.M.car.position.x.toFixed(1), ...[...v.staffObj.values()].filter(c => c.st.role !== 'operator').slice(0, 2).map(c => c.state + '@' + c.o.position.x.toFixed(1) + ',' + c.o.position.z.toFixed(1) + ' p' + (c.path ? c.path.length + ':' + (c.path[0] ? c.path[0].map(n => n.toFixed(1)).join(',') : '') : '-') + (c.pauseUntil > v.T ? ' paused' : ''))]);
    if (placed && !v.trip && [...v.staffObj.values()].filter(c => c.st.role !== 'operator').slice(0, 2).every(c => c.state !== 'arrive')) break; if (n % 300 === 0) await new Promise(r => setTimeout(r, 0)); }
  return { dbg:window.__dbg, placed, trip:v.trip && v.trip.phase, t:n / 10, parkedIn:window.__parkedN ? (window.__parkedN - placedAt) / 10 : null, log:log.slice(0, 10), cs:[...v.staffObj.values()].filter(c => c.st.role !== 'operator').slice(0, 2).map(c => [c.state, +c.o.position.x.toFixed(1), +c.o.position.z.toFixed(1)]) }; });
console.log(JSON.stringify(r).slice(0, 1500));
check(r.placed && r.parkedIn != null && r.parkedIn < 60, `the car backs in and parks within a minute with crew crossing its lane (${r.parkedIn} s)`);
check(r.cs.every(c => c[0] !== 'arrive'), 'both crossed: one to the works wicket, one the other way');
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 2).join(' | ') : ''));
await b.close(); console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
