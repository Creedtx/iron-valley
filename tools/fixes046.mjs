// build 0.41e, from the 7 Dec full-game watchdog: at 07:00 Gus and the arriving crew waited on the pavement inside the
// bush by the main gate (bushes are solid since 0.41). Every place to wait on the pavement is clear of anything solid,
// and the walk along the pavement to the gateway goes round it, at every level's crew size.
//   node tools/fixes046.mjs <url> l1|l5|l8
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

// 1. the waiting places along the pavement (a full crew and Gus: up to 30 of them) and the walk to the gateway
const r = await ev(() => { const v = window.__iv, bad = [], R = .25;
  for (let k = 0; k < 30; k++) { const w = v.wayIn(k), q = w.q;
    for (const [dx, dz] of [[0, 0], [R, 0], [-R, 0], [0, R], [0, -R]]) { const key = v.wallAt(q[0] + dx, q[2] + dz); if (key) { bad.push(`spot ${k} (${q[0].toFixed(2)}, ${q[2].toFixed(2)}) in ${key}`); break; } }
    let px = q[0], pz = q[2]; for (const s of w.path.slice(0, w.path.length - 2)) { const key = v.wallCrossKey(px, pz, s[0], s[1]); if (key) bad.push(`walk ${k} from (${px.toFixed(2)}, ${pz.toFixed(2)}) to (${s[0].toFixed(2)}, ${s[1].toFixed(2)}) through ${key}`); px = s[0]; pz = s[1]; }
    if (q[2] > 14.3 - R) bad.push(`spot ${k} in the road`); }
  return { bad, bushes:v.COLKEYS().filter(k => /^solid/.test(k)).length }; });
check(!r.bad.length, `nobody waits in a bush or walks through one on the pavement (${r.bad.slice(0, 4).join('; ') || 'clear'})`);

// 2. a morning: the crew clock in and nobody stands in a solid as they wait
await ev(() => { const v = window.__iv; v.S.cash = 1e6; for (let i = 0; i < 24; i++) if (v.S.staff.length < 16) v.hire(['loader', 'helper', 'operator'][i % 3]); v.closeOffice(); });
const m = await ev(async () => { const v = window.__iv; v.S.day = v.S.day || {}; v.S.day.closing = { at:v.S.time, night:null }; for (const c of v.staffObj.values()) { c.gone = true; c.o.visible = false; }
  const g = v.folk.get('gus'); if (g) { g.gone = true; g.o.visible = false; }
  v.clockIn(); const bad = []; for (const c of [...v.staffObj.values(), g].filter(Boolean)) { const q = c.o.position, key = v.wallAt(q.x, q.z); if (key) bad.push(`${c.st ? c.st.name : 'Gus'} in ${key}`); }
  return { bad, n:v.staffObj.size }; });
check(!m.bad.length, `the crew of ${m.n} and Gus wait outside clear of any solid (${m.bad.join('; ') || 'clear'})`);
check(!errs.length, `no page errors (${errs.slice(0, 2).join(' | ')})`);
console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
