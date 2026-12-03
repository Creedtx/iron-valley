// build 0.40b, from the full-game watchdog: Big Tom's man walks out of the gate once a Level 6 refit is signed off (he
// stood frozen where he worked: the refit record is cleared at the sign-off), and likewise once Level 8's beam store
// stands. Run at Level 6 (the refits) and Level 8 (the store):
//   node tools/fixes042b.mjs <url> l6|l8
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode] = process.argv.slice(2);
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
await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); v.hold = true;
  for (const r of ['operator', 'loader', 'helper']) v.hire(r); v.closeOffice(); for (const st of S.staff) st.posted = true; });
// does the man go out of the gate: walking, then gone, within 70 s
const gone = key => ev(key => { const v = window.__iv; const B = v.M[key]; if (!B) return { none:true }; const p0 = [B.o.position.x, B.o.position.z]; let i = 0, moved = 0;
  for (; i < 1400 && v.M[key]; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); if (v.M[key]) moved = Math.max(moved, Math.hypot(B.o.position.x - p0[0], B.o.position.z - p0[1])); }
  return { gone:!v.M[key], secs:+(i * .05).toFixed(1), moved:+moved.toFixed(1), from:p0.map(x => +x.toFixed(1)) }; }, key);
if (mode === 'l6') for (const k of ['pipe', 'tool', 'saw2']) {
  const st = await ev(k => { const v = window.__iv, S = v.S; S.l6.refit = null; S.time = v.dayNo() * 600 + 60; v.orderRefit(k); v.closeOffice(); let n = 0;
    while (!(S.l6.refit && S.l6.refit.st === 'fit' && v.M.refitBuilder && v.M.refitBuilder.state === 'build') && n++ < 20000) { if (v.cardOpen) v.nextCard(); v.step(.1); }
    if (!v.M.refitBuilder) return 'no builder'; S.l6.refit.t = 23.9; for (let i = 0; i < 10 && v.M.refitBuilder.state === 'build'; i++) v.step(.05); return v.M.refitBuilder.state; }, k);
  const r = st === 'leave' ? await gone('refitBuilder') : { st };
  check(r.gone && r.moved > 3, `the ${k} refit signed off, Big Tom's man walks out of the gate (${JSON.stringify(r)})`); }
if (mode === 'l8') {
  const st = await ev(() => { const v = window.__iv, S = v.S, L = S.l8; L.zonesShown = true; L.pad = null; v.chooseStore('A'); v.closeOffice(); let n = 0;
    while (!(v.M.storeBuilder && v.M.storeBuilder.state === 'build') && n++ < 20000) { if (v.cardOpen) v.nextCard(); v.step(.1); }
    if (!v.M.storeBuilder) return 'no builder'; L.padT = 23.9; for (let i = 0; i < 10 && v.M.storeBuilder.state === 'build'; i++) v.step(.05); return v.M.storeBuilder.state + (v.M.store8 ? ' store' : ''); });
  const r = st === 'leave store' ? await gone('storeBuilder') : { st };
  check(r.gone && r.moved > 3, `the beam store standing, Big Tom's man walks out of the gate (${JSON.stringify(r)})`); }
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
