// Stuck-walker probe (watchdog follow-up): lays out a level as layout_lint does, then for each (from, to) pair reports the
// path findPath gives, the wall each leg crosses, and what stands at the start.   node tools/stuck_probe.mjs <url> l6
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (mode === 'l3' || mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; await v.loadModels(['tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
if (mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.scrap = { st:3 }; v.openScrapyard(false); v.S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false); });
if (mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); });
if (mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false); v.M.tarp || 0; });
if (mode === 'l6') await p.evaluate(() => { const v = window.__iv; if (!v.M.tarp) { v.S.l6.tarp = 1; } });
if (mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(7); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.applyRestore('clock', false); v.buildDockLamps(); });
if (mode === 'l8') await p.evaluate(async () => { const v = window.__iv; v.S.lv3.field = true; v.S.levelUp = true; await v.startLevel(8); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l8.pad = 'A'; v.chooseStore; v.applyRestore('bus', false); });
const PAIRS = { l4:[[[-12.8, 0], [-19.3, 4.1]], [[10.3, 5.6], [4.5, 13.8]]],
  l6:[[[13.8, 19.9], [10, 3.2]], [[14.5, 12.0], [15.6, 21.9]], [[15.3, 19.7], [15.8, 6.4]], [[14.2, 13.1], [13.6, 3.6]], [[18.8, -5.4], [10, 3.2]], [[18.8, -5.4], [15.7, 6.5]], [[18.8, -5.4], [17.4, 23.2]]],
  l8:[[[-21.4, -8.1], [4.5, 13.8]], [[-19.0, -8.1], [5.5, 13.8]], [[-12.9, -.3], [-21.4, -8.1]], [[-12.9, -.3], [-19.0, -8.1]], [[-12.9, -.3], [-20.2, -8.0]], [[-12.7, -.2], [-19.3, 4.1]]] };
const R = await p.evaluate(pairs => { const v = window.__iv, f = n => +n.toFixed(2);
  const seg = (ax, az, bx, bz) => { const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / .04)); for (let i = 1; i <= n; i++) { const k = v.wallAt(ax + (bx - ax) * i / n, az + (bz - az) * i / n); if (k) return k + '@' + f(ax + (bx - ax) * i / n) + ',' + f(az + (bz - az) * i / n); } return null; };
  return pairs.map(([a, b]) => { const path = v.findPath(a[0], a[1], b[0], b[1]) || []; let x = a[0], z = a[1]; const legs = [];
    for (const q of path) { legs.push([f(q[0]), f(q[1]), seg(x, z, q[0], q[1])]); x = q[0]; z = q[1]; }
    const near = []; for (const [k, bx] of v.COL) if (bx[2] >= a[0] - 2.5 && bx[0] <= a[0] + 2.5 && bx[3] >= a[1] - 2.5 && bx[1] <= a[1] + 2.5) near.push(k + '[' + bx.map(f).join(',') + ']');
    return { from:a, to:b, at:v.wallAt(a[0], a[1]), legs, near }; }); }, PAIRS[mode]);
for (const r of R) { console.log(`${r.from} -> ${r.to}  start in ${r.at || '-'}\n    near: ${r.near.join(' ')}`); for (const l of r.legs) console.log('   ', l[0], l[1], l[2] ? 'BLOCKED ' + l[2] : ''); }
await b.close();
