// lunch hour at L2 (three hired, Gus): prints where each one is (walking, at a table, at the smoke spot, inside a box) at
// 12:02 to 12:31 and screenshots the mess at 12:10 and 12:22.   node tools/lunch_probe.mjs <url> <outDir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out, LV = '2'] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const T3 = '/home/user/iron-valley/tools/node_modules/three';
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:900, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(T3, u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a);
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startMillBuild(false); v.finishMill(false);
  v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.time = v.dayNo() * v.DAY_S + 30; });
for (let k = 0; k < 6; k++) await ev(() => { const v = window.__iv; for (let i = 0; i < 200; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } });
const st0 = await ev(() => { const v = window.__iv; return { eaters:v.messEaters(), tables:v.messTables(), staff:v.S.staff.map(s => s.role + ':' + s.name), gus:!!v.folk.get('gus') }; });
console.log('before', JSON.stringify(st0));
await ev(() => { const v = window.__iv; v.S.time = v.dayNo() * v.DAY_S + 299; });
const snap = () => ev(() => { const v = window.__iv; return [...v.staffObj.values(), v.folk.get('gus')].filter(Boolean).map(c => `${(c.st && c.st.name) || 'Gus'}:${c.lunch || '-'}:${c.lunchI ?? '-'}:${c.state || c.job}@${c.o.position.x.toFixed(2)},${c.o.position.z.toFixed(2)}${v.wallAt(c.o.position.x, c.o.position.z) ? '[in ' + v.wallAt(c.o.position.x, c.o.position.z) + ']' : ''}${c.say && c.say.until > v.T ? ' "' + c.say.text + '"' : ''}`); });
for (let t = 0; t < 34; t += 1) { await ev(() => { const v = window.__iv; for (let i = 0; i < 20; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } });
  const m = await ev(() => Math.floor(window.__iv.dayMin())); if ([302, 308, 315, 320, 326, 331].includes(m) || t === 33) { console.log('--- min', m, 'lunch', await ev(() => window.__iv.lunchTime())); console.log((await snap()).join('\n')); }
  if (m === 310 || m === 322) { await ev(() => { const v = window.__iv; v.owner.o.position.set(-5, 0, -1.2); v.camLock = [-8.6, -4.2]; v.camZoom = .55; });
    await new Promise(r => setTimeout(r, 2500)); await p.screenshot({ path:path.join(out, `lunch_${m}.png`) }); await ev(() => { window.__iv.camLock = null; }); } }
console.log('talks', await ev(() => window.__iv.S.lunchTalks), 'errs', errs.slice(0, 5));
await b.close();
