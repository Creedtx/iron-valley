// build 0.41g, from the 8 Dec watchdog on 0.41f:
// - Level 8: Joe on his rounds and the beam forklift waited on each other at the cooling bed. A way point inside a standing
//   forklift's box was still offered to a walk (a leg may end inside it, for its driver), so he was sent to a point in the
//   forklift, pushed off its body every frame, and the forklift stood waiting for him.
// - Level 5+: the car backing in and two crew through the works wicket waited on each other all morning: the man beside
//   its back corner was asked to step aside across its line (the wicket leaf stood in the way of the step back), a step
//   walkers may not take; he now steps back through the wicket, on his own side of its line.
//   node tools/fixes048.mjs <url> l6|l8
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode = 'l1'] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (mode === 'l3' || mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; await v.loadModels(['tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
if (mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); v.S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false); });
if (mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); });
if (mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false); v.M.tarp || 0; });
if (mode === 'l6') await p.evaluate(() => { const v = window.__iv; if (!v.M.tarp) { v.S.l6.tarp = 1; } });
if (mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(7); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.applyRestore('clock', false); v.buildDockLamps(); });
if (mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.lv3.field = true; v.S.levelUp = true; await v.startLevel(8); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l8.pad = 'A'; v.chooseStore; v.applyRestore('bus', false); });
const ev = (f, a) => p.evaluate(f, a); const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const errs = []; p.on('pageerror', e => errs.push(e.message));
if (mode === 'l8') {
  // the beam store stands, its forklift parked with nobody on it; then it stands where Joe met it, twice
  await ev(() => { const v = window.__iv, S = v.S; S.cash = 1e7; v.S.l8.pad = null; v.chooseStore('A'); });
  await ev(() => { const v = window.__iv; for (let i = 0; i < 6000 && !v.M.store8; i++) { while (v.cardOpen) v.nextCard(); if (v.M.storeBuilder && v.M.storeBuilder.state === 'build') v.S.l8.padT = 24; v.step(.05); } for (let i = 0; i < 40; i++) { while (v.cardOpen) v.nextCard(); v.step(.05); } });   // the builder walks in; his 24 s on site are skipped
  check(await ev(() => !!window.__iv.M.store8 && !!window.__iv.fork8.o), 'the beam store stands in zone A with its forklift');
  for (const [fx, fz, ry, from, label] of [[-19.16, -5.03, -1.59, [-18.28, -4.51], 'face to face north of the cooling bed'], [-17.0, -5.0, -0.74, [-18.29, -4.98], 'backing to its stand past the bed\'s end']]) {
    const r = await ev(([fx, fz, ry, from]) => { const v = window.__iv, f = v.fork8; f.state = 'park'; f.o.position.set(fx, 0, fz); f.o.rotation.y = ry; for (let i = 0; i < 20; i++) { while (v.cardOpen) v.nextCard(); v.step(.05); }
      const w8 = v.FORK_STILL.get('f8'); if (!w8 || !w8.box || Math.abs(w8.x - fx) > .01) return { stale:true, out:[] };
      const c = Math.cos(ry), sn = Math.sin(ry), F = [-0.98, 1.72, -0.62, 0.62], loc = (x, z) => [(x - fx) * c - (z - fz) * sn, (x - fx) * sn + (z - fz) * c];
      const inside = (q, pad) => { const [lx, lz] = loc(q[0], q[1]); return lx > F[0] - pad && lx < F[1] + pad && lz > F[2] - pad && lz < F[3] + pad; };
      const through = (a, b) => { for (let k = 1; k < 40; k++) { const t = k / 40; if (inside([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], .05)) return true; } return false; }, out = [];
      for (const to of [[-20.2, -8.0], v.P.sawFix, [v.P.drop[0] - 1.5, v.P.drop[1]], [-23.4, -5.0], [-14.8, -7.4]]) { const w = { o:{ position:{ x:from[0], z:from[1] } } }; v.goTo(w, to[0], to[1]);
        let a = from, legs = 0; for (const q of w.path) { if (through(a, q)) legs++; a = q; }
        out.push({ to, path:w.path.map(q => q.map(n => +n.toFixed(2))), bad:w.path.slice(0, -1).filter(q => inside(q, .22)).length + legs }); }
      const box = [F[0], F[1], F[2], F[3]];
      return { box:box.map(n => +n.toFixed(2)), still:!!v.FORK_STILL && v.FORK_STILL.get && !!(v.FORK_STILL.get('f8') || {}).box, out }; }, [fx, fz, ry, from]);
    for (const o of r.out) console.log('  ', label, '->', o.to.map(n => n.toFixed(1)).join(','), o.path.map(q => q.join(',')).join(' '));
    check(!r.stale && r.out.every(o => !o.bad), `${label}: no walk is sent to a way point in the standing forklift's outline, nor through it`); }
} else {
  // the car backs in; two crew step through the works wicket into its lane as it comes (the 8 Dec deadlock, staged)
  const runs = [];
  for (const X of [16.6, 16.3, 16.0]) {
    const r = await ev(async X => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear');
      if (v.staffObj.size < 2) { for (const k of ['loader', 'helper']) v.hire(k); v.closeOffice(); } for (const st of S.staff) st.posted = true; S.time = v.dayNo() * 600 + 30; S.order = null; S.call = null;
      if (v.trip) return { skip:true };
      v.startTrip('visit', 'farm'); let n = 0, placed = false, placedAt = 0, parked = null, last = [], still = [0, 0], maxStill = [0, 0], road = false, home = [null, null];
      const cs = [...v.staffObj.values()].filter(c => c.st.role !== 'operator').slice(0, 2), goals = [[20.1, -5.4], [-7.3, -5.1]];
      while (n++ < 9000) { if (v.cardOpen) { const b = document.querySelector('#storyBody [data-pick="none"]'); if (b) b.click(); if (v.cardOpen) v.nextCard(); }
        if (v.trip && v.trip.phase === 'park' && !placed && v.M.car.position.x < X) { placed = true; placedAt = n;
          [[14.45, 13.4], [14.45, 12.6]].forEach((at, i) => { const c = cs[i]; c.o.position.set(at[0], 0, at[1]); c.state = 'arrive'; c.task = null; c.path = v.findPath(at[0], at[1], ...goals[i]); c.goal = goals[i].slice(); c.wd = null; }); last = cs.map(c => [c.o.position.x, c.o.position.z]); }
        v.step(.1);
        if (placed) { if (parked == null && !v.trip) parked = (n - placedAt) / 10;
          cs.forEach((c, i) => { const p = c.o.position, m = Math.hypot(p.x - last[i][0], p.z - last[i][1]) < .003 && c.path && c.path.length; still[i] = m ? still[i] + .1 : 0; maxStill[i] = Math.max(maxStill[i], still[i]); last[i] = [p.x, p.z];
            if (p.z > 14.05 && !(p.x > 13.65 && p.x < 15.25)) road = true; if (home[i] == null && c.state !== 'arrive') home[i] = (n - placedAt) / 10; }); }
        if (placed && parked != null && home.every(h => h != null)) break; if (placed && n - placedAt > 900) break; if (n % 300 === 0) await new Promise(r => setTimeout(r, 0)); }
      const res = { X, placed, parked, home, maxStill:maxStill.map(s => +s.toFixed(1)), road, car:[+v.M.car.position.x.toFixed(1), +v.M.car.position.z.toFixed(1)] };
      for (let i = 0; i < 100; i++) v.step(.1); return res; }, X);
    console.log('  ', JSON.stringify(r)); if (!r.skip) runs.push(r); }
  check(runs.length >= 2 && runs.every(r => r.placed && r.parked != null && r.parked < 15), `the car backs into its spot with two crew coming through the wicket into its lane (${runs.map(r => r.parked).join(', ')} s)`);
  check(runs.every(r => r.maxStill.every(s => s < 8)), `nobody stands waiting on it more than a few seconds (${runs.map(r => r.maxStill.join('/')).join(', ')} s)`);
  check(runs.every(r => r.home.every(h => h != null && h < 60) && !r.road), 'both get in to work, and whoever steps back out stays on the pavement or the zebra, off the road');
}
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 2).join(' | ') : ''));
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
