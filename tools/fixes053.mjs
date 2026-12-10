// Build 0.39 (watchdog follow-up): the mobile crane still rigged in the main gateway when the crew arrive in the morning.
// They queue at the works wicket and walk in by the zebra, nobody stands against the fence on a straight line through it.
//   node tools/fixes039.mjs <url>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = "/tmp/f53"] = process.argv.slice(2), mode = "l6"; fs.mkdirSync(outDir, { recursive:true });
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
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
// build 0.43b, a player's report at Level 6: "Choose a machine for its tier 2 refit (office, Machines)", and the Machines tab had no
// refits in it (the panel with the refits and the service book was written but never put in a tab). Everything here is done by tapping.
// live frames for the HUD and the desk ring: software rendering is slow here, so wait for real frames, not a time
const live = async n => { const f0 = await ev(() => { window.__iv.hold = false; return window.__iv.frames; }); const t0 = Date.now();
  while (Date.now() - t0 < 60000 && await ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 100)); await ev(() => { window.__iv.hold = true; }); };
const offTab = () => ev(() => { const b = document.querySelector('#tabs .tab[aria-selected="true"]'); return { open:window.__iv.officeOpenNow, tab:b && b.dataset.tab }; });
await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear');
  for (const r of ['clerk', 'operator', 'loader', 'mechanic']) v.hire(r); v.closeOffice(); for (const st of S.staff) st.posted = true;
  S.call = null; S.l6.refit = null; for (const k of Object.keys(v.REFIT)) S.l6.tier[k] = 1; S.l6.refits = 0; S.faults = []; for (const k of Object.keys(S.l6.cyc)) S.l6.cyc[k] = 0;
  const o = v.owner.o; o.position.set(v.P.deskRing[0] + 3, 0, v.P.deskRing[1] + 2); v.hold = true; });
await live(4);
const ob = await ev(() => { const v = window.__iv, o = v.objective(), e = document.getElementById('obj'); return { t:o.t, alert:!!o.alert, tap:e.classList.contains('tap'), shown:e.offsetParent !== null, txt:document.getElementById('objT').textContent }; });
console.log('objective', JSON.stringify(ob));
check(/tier 2 refit/.test(ob.t) && ob.alert, 'the objective asks for a tier 2 refit');
check(ob.tap && ob.shown, 'its banner is a button (it names the Machines tab)');
// 1. tap the banner: the office opens at the Machines tab, with the refits in it, marked
await ev(() => document.getElementById('obj').click());
let t = await offTab(); const panel = await ev(() => { const B = document.getElementById('offBody'), need = B.querySelector('.dept.need'), btns = [...B.querySelectorAll('[data-refit]')];
  return { need:!!need, needTxt:need ? need.querySelector('b').textContent : '', btns:btns.map(b => [b.dataset.refit, b.disabled]), book:/Service book/.test(B.textContent) }; });
console.log('banner tap', JSON.stringify(t), JSON.stringify(panel));
check(t.open && t.tab === 'plant', 'tapping the banner opens the office at the Machines tab');
check(panel.need && /Tier 2 refits/.test(panel.needTxt), 'the Machines tab shows the tier 2 refits, marked as the thing to do');
check(panel.btns.length >= 3 && panel.btns.every(([, d]) => !d), `every machine has its refit button, ready to tap (${panel.btns.map(b => b[0]).join(', ')})`);
check(panel.book, 'the service book is in the Machines tab too');
await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:2 }); await live(2); await p.screenshot({ path:path.join(outDir, 'machines_tab.png') });   // a phone picture
await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:1 }); await live(2);
// 2. the bottom bar's Machines button opens the same
await ev(() => window.__iv.closeOffice()); await ev(() => document.querySelector('#dock button[data-i="2"]').click());
t = await offTab(); const viaDock = await ev(() => document.querySelectorAll('#offBody [data-refit]').length);
check(t.open && t.tab === 'plant' && viaDock >= 3, `the bottom bar's Machines button shows the refits (${viaDock} buttons)`);
// 3. from another tab, the Needs-you card takes you there
await ev(() => { const v = window.__iv; v.closeOffice(); v.openOffice('orders'); });
const sm = await ev(() => { const b = document.querySelector('#offBody [data-showme]'); return b ? { to:b.dataset.tabTo, label:b.textContent } : null; });
await ev(() => { const b = document.querySelector('#offBody [data-showme]'); if (b) b.click(); });
t = await offTab(); const need2 = await ev(() => !!document.querySelector('#offBody .dept.need'));
console.log('show me', JSON.stringify(sm), JSON.stringify(t));
check(sm && sm.to === 'plant' && t.open && t.tab === 'plant' && need2, `the Needs-you card's button ("${sm && sm.label}") turns to the Machines tab`);
// 4. walking in at the desk opens the office at the Machines tab
await ev(() => { const v = window.__iv; v.closeOffice(); v.openOffice('staff'); v.closeOffice(); });
await live(3);
await ev(() => { const v = window.__iv, o = v.owner.o; o.position.set(v.P.deskRing[0], 0, v.P.deskRing[1]); });
await live(4); t = await offTab();
check(t.open && t.tab === 'plant', `walking in at the desk opens the office at the Machines tab (${t.tab})`);
// 5. tap a refit: paid, the crew starts, the card says so
const before = await ev(() => window.__iv.S.cash);
await ev(() => { const v = window.__iv; v.openOffice('plant'); document.querySelector('#offBody [data-refit="pipe"]').click(); });
const ref = await ev(() => { const v = window.__iv, S = v.S; return { refit:S.l6.refit, paid:S.cash, price:v.REFIT.pipe.price, under:/Under way/.test(document.getElementById('offBody').textContent) }; });
console.log('refit', JSON.stringify(ref));
check(ref.refit && ref.refit.k === 'pipe' && before - ref.paid === ref.price && ref.under, `tapping the pipe mill's refit pays ${ref.price} and starts it ("Under way")`);
await ev(() => { const v = window.__iv; v.finishRefit('pipe', false); v.closeOffice(); });
// 6. a service due: the Book button in the service book books the mechanic
await ev(() => { const v = window.__iv, S = v.S; S.l6.cyc.saw = v.svcAt('saw') + 1; v.svcPost('saw'); v.openOffice('plant'); });
const bk = await ev(() => { const b = document.querySelector('#offBody [data-book="saw"]'); if (b) b.click(); const S = window.__iv.S, f = S.faults.find(f => window.__iv.FAULTS[f.kind].svc === 'saw'); return { btn:!!b, booked:!!(f && f.booked), shows:/Service booked/.test(document.getElementById('offBody').textContent) }; });
console.log('book', JSON.stringify(bk));
check(bk.btn && bk.booked && bk.shows, 'a service due has its Book button, and tapping it books the mechanic');
await ev(() => window.__iv.closeOffice());
check(!errs.length, `no page errors (${errs.slice(0, 3).join(' | ')})`);
console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
