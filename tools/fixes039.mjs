// Build 0.39 (watchdog follow-up): the mobile crane still rigged in the main gateway when the crew arrive in the morning.
// They queue at the works wicket and walk in by the zebra, nobody stands against the fence on a straight line through it.
//   node tools/fixes039.mjs <url>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url] = process.argv.slice(2), mode = "l6";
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
// a crew, the crane booked, then held rigged in the gateway (as when hail stops the lift late in the day)
const r0 = await ev(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear');
  for (const r of ['operator', 'loader', 'loader', 'helper', 'forklift']) v.hire(r); v.closeOffice(); for (const st of S.staff) st.posted = true;
  S.l6.tier.saw = 1; S.l6.refit = null; S.time = v.dayNo() * 600 + 30; v.orderRefit('saw'); let n = 0; while (!(v.crane && v.crane.st === 'rig') && n++ < 8000) { if (v.cardOpen) v.nextCard(); v.step(.1); }
  return { st:v.crane && v.crane.st, col:v.COLKEYS().includes('crane') }; });
console.log('crane', JSON.stringify(r0)); check(r0.st === 'rig' && r0.col, 'the crane stands rigged in the main gateway');
// with the crane rigged, the frontage across Mill Road is still reachable both ways (the works zebra), never on a line through the fence
const pr = await ev(() => { const v = window.__iv, f = n => +n.toFixed(1), out = [];
  for (const [a, b] of [[[13.8, 19.9], [10, 3.2]], [[14.6, 11.9], [15.5, 20.3]], [[22.4, 19.8], [22.4, 7.1]], [[13.0, 26.0], [15.0, 24.4]], [[14.2, 13.1], [13.6, 3.6]]]) {
    const path = v.findPath(a[0], a[1], b[0], b[1]); let x = a[0], z = a[1], hit = null;
    for (const q of path) { const n = Math.ceil(Math.hypot(q[0] - x, q[1] - z) / .05); for (let k = 1; k < n && !hit; k++) { const w = v.wallAt(x + (q[0] - x) * k / n, z + (q[1] - z) * k / n); if (w) hit = w; } x = q[0]; z = q[1]; }
    out.push({ a, b, n:path.length, hit, path:path.map(q => q.map(f)) }); }
  return out; });
for (const r of pr) console.log('  path', JSON.stringify(r));
check(pr.every(r => !r.hit), 'with the crane in the gateway the frontage and the yard reach each other by the works zebra, never through a fence');
await ev(() => { window.__hold = () => { const c = window.__iv.crane; if (c) { c.st = 'rig'; c.out = 0; } }; });
// the whistle, the night, the morning: the crane still there
const r1 = await ev(async () => { const v = window.__iv, S = v.S; v.knockOff(v.dayNo() + 1); let n = 0; const d0 = v.dayNo();
  while ((S.day.closing || v.dayNo() === d0) && n++ < 20000) { if (v.cardOpen) v.nextCard(); window.__hold(); v.step(.1); if (v.gateShut() && !window.__rebuilt) { window.__rebuilt = true; v.rebuildNav(); }   /* the map rebuilt at night, gates shut */ if (n % 200 === 0) await new Promise(r => setTimeout(r, 0)); }
  return { min:Math.round(v.dayMin()), crane:v.COLKEYS().includes('crane'), q:[...v.staffObj.values()].map(c => [c.st.name, +c.o.position.x.toFixed(1), +c.o.position.z.toFixed(1)]) }; });
console.log('morning', JSON.stringify(r1)); check(r1.crane && r1.min < 5, 'morning comes with the crane still in the gateway');
const pm = await ev(() => { const v = window.__iv; return [[[13.8, 19.9], [10, 3.2]], [[14.6, 11.9], [15.5, 20.3]], [[22.4, 19.8], [22.4, 7.1]]].map(([a, b]) => v.findPath(a[0], a[1], b[0], b[1]).length); });
check(pm.every(n => n > 1), `a map rebuilt while the gates were shut still links the yard and the frontage in the morning (${pm})`);
check(r1.q.every(([, x, z]) => z > 13 && x > 12 && x < 21), 'the crew wait on the pavement by the works wicket, not at the blocked gate');
// 90 s on: everybody is in through the wicket and at work, nobody against the fence, no walk planned through a wall
const r2 = await ev(async () => { const v = window.__iv, S = v.S; const bad = [];
  for (let i = 0; i < 900; i++) { if (v.cardOpen) v.nextCard(); window.__hold(); v.step(.1);
    for (const c of v.staffObj.values()) { if (!c.path || !c.path.length || c.gone) continue; let x = c.o.position.x, z = c.o.position.z;
      for (const q of c.path) { const n = Math.ceil(Math.hypot(q[0] - x, q[1] - z) / .05); for (let k = 1; k < n; k++) { const w = v.wallAt(x + (q[0] - x) * k / n, z + (q[1] - z) * k / n); if (w && !v.wallAt(x, z)) { bad.push(`${c.st.name} via ${w}`); break; } } x = q[0]; z = q[1]; } } }
  const out = [...v.staffObj.values()].filter(c => !c.gone && c.o.position.z > 12.6).map(c => `${c.st.name} ${c.state} (${c.o.position.x.toFixed(1)}, ${c.o.position.z.toFixed(1)})`);
  return { bad:[...new Set(bad)].slice(0, 6), out, states:[...v.staffObj.values()].map(c => c.st.name + ':' + c.state) }; });
console.log('in', JSON.stringify(r2));
check(!r2.out.length, 'everybody is inside the fence 90 s after the whistle');
check(!r2.bad.length, 'no walk is planned through a wall or fence');
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 2).join(' | ') : ''));
await b.close(); console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
