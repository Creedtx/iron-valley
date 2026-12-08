// build 0.41f, from the 8 Dec regression (workday: the saw had cut the gate customer's crates before he reached the hatch):
// a customer at the main gate walked 15 m for a hatch 4 m inside it, 7 m into the yard and back. The nearest way point in
// sight from the pavement stood tucked beside the open gate leaf, and every link out of it ran deep into the yard. Walks now
// set off for the best of the few way points in sight, a way point's links leave it at its own 0.12 m clearance, and a
// walk goes straight to its goal from the first way point that can see it.
//   node tools/fixes047.mjs <url> l1|l4|l5|l8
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
await ev(() => { const v = window.__iv; for (let i = 0; i < 200; i++) v.step(.05); v.rebuildNav(); });
const len = (pth, a) => { let L = 0, px = a[0], pz = a[1]; for (const [x, z] of pth) { L += Math.hypot(x - px, z - pz); px = x; pz = z; } return L; };
// 1. the walk-in customer: from the pavement outside the main gate to the trade hatch, in through the gateway
{ const r = await ev(() => { const v = window.__iv, c = { o:{ position:{ x:v.P.frontOut[0], z:v.P.frontOut[1] } } }; v.goTo(c, ...v.P.trade); return { path:c.path, from:v.P.frontOut, gates:v.gateRot, shut:v.gateShut() }; });
  const L = len(r.path, r.from), D = Math.hypot(r.path[r.path.length - 1][0] - r.from[0], r.path[r.path.length - 1][1] - r.from[1]);
  console.log(' gate -> hatch', r.path.map(q => q.map(n => n.toFixed(2)).join(',')).join(' '), `${L.toFixed(1)} m (straight ${D.toFixed(1)})`, 'leaves', r.gates);
  check(!r.shut && L < D * 1.6 + 1, `the customer walks ${L.toFixed(1)} m from the gate to the hatch, not round the yard`);
  check(r.path.every(([x, z]) => z > 8), 'and never goes deeper into the yard than the hatch'); }
// 2. the hatch and the gate the other way: the customer leaving
{ const r = await ev(() => { const v = window.__iv, c = { o:{ position:{ x:v.P.trade[0], z:v.P.trade[1] } } }; v.goTo(c, ...v.P.frontOut); return { path:c.path, from:v.P.trade }; });
  const L = len(r.path, r.from); console.log(' hatch -> gate', r.path.map(q => q.map(n => n.toFixed(2)).join(',')).join(' ')); check(L < 10, `and walks ${L.toFixed(1)} m back out to the pavement`); }
// 3. every planned walk between the work spots: no leg through a wall, and none planned where it was not before (cut)
{ const r = await ev(() => { const v = window.__iv, lim = v.siteBounds(), spots = [], seen = new Set();
    for (const q of Object.values(v.P)) { if (!Array.isArray(q) || q.length < 2 || typeof q[0] !== 'number' || typeof q[1] !== 'number') continue;
      const x = q[0], z = q[q.length === 3 ? 2 : 1]; if (x < lim[0] || x > lim[1] || z < lim[2] || z > lim[3] || v.wallAt(x, z)) continue;
      const k = x.toFixed(1) + ',' + z.toFixed(1); if (!seen.has(k)) { seen.add(k); spots.push([x, z]); } }
    let n = 0, wall = 0, ex = null;
    for (const a of spots) for (const b of spots) { if (a === b || Math.hypot(b[0] - a[0], b[1] - a[1]) < 1) continue; const c = { o:{ position:{ x:a[0], z:a[1] } } }; v.goTo(c, ...b); n++;
      if (c.path.cut) continue; let px = a[0], pz = a[1]; for (const [x, z] of c.path) { const k = v.wallCrossKey(px, pz, x, z); if (k) { wall++; ex ||= `${a} -> ${b} through ${k}`; } px = x; pz = z; } }
    return { n, wall, ex }; });
  check(r.wall === 0, `${r.n} walks between the work spots, ${r.wall} legs through a wall${r.ex ? ' (' + r.ex + ')' : ''}`); }
// 4. walking a route and asking the way again every 0.8 m (the dog asks every 0.4 s, at a trot): he still arrives, in about the
//    distance first planned (Bolt went to and fro beside a lamp post at Level 4, sent back to the way point behind him on
//    every new plan, and never reached the owner)
{ const r = await ev(() => { const v = window.__iv, lim = v.siteBounds(), spots = [], seen = new Set();
    for (const q of Object.values(v.P)) { if (!Array.isArray(q) || q.length < 2 || typeof q[0] !== 'number' || typeof q[1] !== 'number') continue;
      const x = q[0], z = q[q.length === 3 ? 2 : 1]; if (x < lim[0] || x > lim[1] || z < lim[2] || z > lim[3] || v.wallAt(x, z) || v.segBlocked(x - .1, z, x + .1, z, .001)) continue;   /* not a spot inside a vehicle's or the tarp's box */
      const k = x.toFixed(1) + ',' + z.toFixed(1); if (!seen.has(k)) { seen.add(k); spots.push([x, z]); } }
    let n = 0, late = 0, ex = null;
    for (let i = 0; i < spots.length; i += 2) for (let j = 1; j < spots.length; j += 9) { const a = spots[i], g = spots[(j + i) % spots.length]; if (Math.hypot(g[0] - a[0], g[1] - a[1]) < 3) continue;
      const c = { o:{ position:{ x:a[0], z:a[1] } } }; v.goTo(c, ...g); if (c.path.cut) continue; n++;
      let L0 = 0, qx = a[0], qz = a[1]; for (const [x, z] of c.path) { L0 += Math.hypot(x - qx, z - qz); qx = x; qz = z; }
      let px = a[0], pz = a[1], path = c.path.slice(), walked = 0, ok = false;
      for (let it = 0; it < 400 && walked < L0 * 1.3 + 2; it++) { while (path.length > 1 && Math.hypot(path[0][0] - px, path[0][1] - pz) < .05) path.shift();   /* standing on a way point the new plan starts at */
        if (!path.length) { ok = true; break; } const [tx, tz] = path[0], d = Math.hypot(tx - px, tz - pz);
        if (d <= .8) { walked += d; px = tx; pz = tz; path.shift(); if (!path.length) { ok = true; break; } }
        else { px += (tx - px) / d * .8; pz += (tz - pz) / d * .8; walked += .8; }
        const c2 = { o:{ position:{ x:px, z:pz } } }; v.goTo(c2, ...g); if (c2.path.cut) break; path = c2.path.slice(); }
      if (!ok) { late++; ex ||= `${a.map(q => q.toFixed(1))} -> ${g.map(q => q.toFixed(1))}: planned ${L0.toFixed(1)} m, at (${px.toFixed(2)}, ${pz.toFixed(2)}) after ${walked.toFixed(1)} m`; } }
    return { n, late, ex }; });
  check(r.late === 0, `${r.n} routes walked, asking the way again every 0.8 m: ${r.late} did not arrive${r.ex ? ' (' + r.ex + ')' : ''}`); }
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs[0] : ''));
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
