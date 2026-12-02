// Hitch probe: how long each unlock takes (the action, then the first frame drawn after it) against a normal frame.
//   node watchdog/hitch_probe.mjs <url>
import { createRequire } from 'node:module';   // the libraries live in tools/ (cd tools && npm install)
const requireTools = createRequire(new URL('../tools/package.json', import.meta.url)), pc = requireTools('puppeteer-core'), puppeteer = pc.default || pc;
import fs from 'node:fs'; import path from 'node:path';
const [url, mode] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, '../tools/node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
const R = await p.evaluate(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.tut = 99; S.letter = true; S.cash = 1e6; v.evNext = 1e9; v.closeOffice();
  const frame = () => { const t = performance.now(); v.renderer.render(v.scene, v.cam); return performance.now() - t; };
  const out = []; for (let i = 0; i < 5; i++) frame(); const base = [...Array(5)].map(frame).sort((a, b) => a - b)[2];
  const time = async (name, f) => { const t0 = performance.now(); await f(); const a = performance.now() - t0, r = frame(), r2 = frame(); out.push({ name, action:+a.toFixed(0), firstFrame:+r.toFixed(0), next:+r2.toFixed(0) }); };
  out.push({ name:'normal frame', firstFrame:+base.toFixed(0) });
  await time('rebuild walking map', () => v.rebuildNav());
  S.levelUp = true; await time('Level 2 starts', () => v.startLevel(2));
  await time('pipe mill paid: scaffold and contractor', () => v.startMillBuild(true));
  await time('pipe mill finished', () => v.finishMill(true));
  await time('Generator Mk II', () => v.buyUpgrade('gen2'));
  await time('lanes restored', () => v.applyRestore('lanes', true));
  S.pshipped = 999; await time('warehouse paid', () => v.startWhBuild(true));
  await time('warehouse finished', () => v.finishWh(true));
  await time('hire a loader', () => { v.hire('loader'); v.closeOffice(); });
  // the walking map is the same as the slow test would build: every link checked against segBlocked
  const N = v.navGraph(); let links = 0, diff = 0; for (let i = 0; i < N.length; i++) for (let j = i + 1; j < N.length; j++) { const a = N[i], b = N[j]; if (Math.hypot(a.x - b.x, a.z - b.z) >= 9) continue; const slow = !v.segBlocked(a.x, a.z, b.x, b.z, .18), fast = a.nb.includes(j); if (slow) links++; if (slow !== fast) diff++; }
  out.push({ name:`walking map: ${N.length} points, ${links} links, ${diff} differ from the slow test`, firstFrame:'-' });
  return out; });
for (const r of R) console.log(`${r.name.padEnd(42)} action ${String(r.action ?? '-').padStart(5)} ms   first frame ${String(r.firstFrame).padStart(5)} ms   next ${r.next ?? '-'} ms`);
await b.close();
