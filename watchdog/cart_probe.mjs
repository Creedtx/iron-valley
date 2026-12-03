// Probe: the owner holding a trolley at the whistle walks to the bay and parks it (watchdog lateShut, owner (cart) at (0.6, 6.4)).
import { createRequire } from 'node:module';   // the libraries live in tools/ (cd tools && npm install)
const requireTools = createRequire(new URL('../tools/package.json', import.meta.url)), pc = requireTools('puppeteer-core'), puppeteer = pc.default || pc;
import fs from 'node:fs'; import path from 'node:path';
const [url, mode = "l3"] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, '../tools/node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (mode === 'l3' || mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; await v.loadModels(['tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
if (mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); v.S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false); });
if (mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); });
if (mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false); v.M.tarp || 0; });
if (process.argv[4] === 'nocart') await p.evaluate(() => { window.__nocart = true; });
const r = await p.evaluate(async () => { const v = window.__iv, S = v.S, o = v.owner; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.closeOffice();
  const out = { carts:v.carts.map(k => [k.slot, !!k.by]) }; const k = v.carts.find(k => !k.by); o.o.position.set(...v.cartSpot(k.slot).concat([]).slice(0, 1), 0, v.cartSpot(k.slot)[1]); o.o.position.set(v.cartSpot(k.slot)[0], 0, v.cartSpot(k.slot)[1]); if (window.__nocart) o.o.position.set(0.6, 0, 6.4); else { v.takeCart(o, k); o.o.position.set(4, 0, 2); } S.time = v.dayNo() * 600 + 500; v.knockOff(v.dayNo() + 1); const log = [];
  for (let i = 0; i < 1400; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); const N = S.day.closing && S.day.closing.night; if (i % 50 === 0) log.push([i / 10, N && N.st, N && N.kind, N && N.slot, o.stepTo && o.stepTo.map(n => +n.toFixed(2)), o.autoPath && o.autoPath[0] && o.autoPath[0].map(n => +n.toFixed(2)), +o.o.position.x.toFixed(2), +o.o.position.z.toFixed(2), !!o.cart, o.autoPath ? o.autoPath.length : 0]); if (!S.day.closing) break; }
  return { ...out, log }; });
console.log(JSON.stringify(r.carts)); for (const l of r.log) console.log(JSON.stringify(l));
await b.close();
