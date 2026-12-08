// build 0.41h, from the 8 Dec snow watchdog on 0.41g:
// - Level 2: Vera Lind, on her way from her sale board to the main gate, stood in front of the board for good (two levels),
//   and the lorry waited on her every day: 2 cm off the board's face nothing was in sight at the 0.12 m test, the search
//   fell back on the nearest way point unseen, behind the front fence, and she walked into the board. A walk along the
//   pavement from such a spot now goes along the pavement, round whatever stands on it.
//   node tools/fixes049.mjs <url>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url] = process.argv.slice(2), mode = 'l2';
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (mode === 'l3' || mode === 'l4' || mode === 'l5' || mode === 'l6' || mode === 'l7' || mode === 'l8') await p.evaluate(async () => { const v = window.__iv; await v.loadModels(['tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
const ev = (f, a) => p.evaluate(f, a); const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const errs = []; p.on('pageerror', e => errs.push(e.message));
for (const wxk of ['snow', 'clear']) {
const r = await ev(async wxk => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard();
  S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx(wxk); S.level = 2; S.plots.north = { st:0 }; v.placeFolk(); v.solidProps(); v.rebuildNav();
  S.met.vera = false; S.time = v.dayNo() * 600 + 100; S.order = null; S.call = null;
  let n = 0; while (!v.veraWalk && n++ < 600) { if (v.cardOpen) v.nextCard(); v.step(.1); }
  const w = v.veraWalk; if (!w) return { err:'no Vera' };
  const fo = v.P.frontOut, fz = v.siteBounds()[3], out = [];
  const pts = [[-9.5, 13.9], [-8.9, 13.9], [-8.3, 13.9], [-7.7, 13.9], [-8.3, 13.95], [-8.9, 14.0], [-8.3, 13.83]];
  for (let i = 0; i <= pts.length - (wxk === 'snow' ? 0 : 1); i++) {   // the lorry once, in the snow: after that it stands in its bay
    const lorry = i === pts.length, at = lorry ? [-8.3, 13.9] : pts[i], c = w.c;
    c.o.position.set(at[0], 0, at[1]); w.st = 'in'; w.t = 0; c.path = v.findPath(at[0], at[1], fo[0], fo[1]); c.goal = fo.slice(); c.wd = null;
    let px = at[0], pz = at[1], legWall = null; for (const q of c.path) { const k = v.wallCrossKey(px, pz, q[0], q[1]); if (k && !legWall) legWall = k; px = q[0]; pz = q[1]; }
    const first = c.path.slice(0, 2).map(q => q.map(e => +e.toFixed(2)));
    if (lorry) { S.order = { id:91, client:'Test A', qty:0, pq:12, tq:0, pay:1000, deadline:5000, time:0, ready:false, briefed:true, met:true, l:{} }; v.truck.t = 1e3; }
    let t = 0, still = 0, maxStill = 0, last = [at[0], at[1]], minZ = 99, got = null, docked = null;
    while (t < (lorry ? 90 : 40)) { if (v.cardOpen) v.nextCard(); v.step(.1); t += .1; const q = c.o.position;
      const m = Math.hypot(q.x - last[0], q.z - last[1]) < .003 && w.st === 'in'; still = m ? still + .1 : 0; maxStill = Math.max(maxStill, still); last = [q.x, q.z];
      if (w.st === 'in') minZ = Math.min(minZ, q.z); if (got == null && w.st !== 'in') got = +t.toFixed(1);
      if (got != null && w.st !== 'pin') { w.st = 'pin'; w.t = -1e9; c.path = []; c.o.position.set(v.P.frontIn[0], 0, v.P.frontIn[1]); }   // in at the gate: out of the lorry's way, waiting there
      if (lorry && docked == null && v.truck.state === 'docked') docked = +t.toFixed(1);
      if (got != null && (!lorry || docked != null)) break;
      if (Math.round(t * 10) % 300 === 0) await new Promise(r => setTimeout(r, 0)); }
    out.push({ at, lorry, first, legWall, got, maxStill:+maxStill.toFixed(1), minZ:+minZ.toFixed(2), docked }); }
  return { fz, out }; }, wxk);
if (r.err) { check(false, r.err); continue; }
console.log(wxk, JSON.stringify(r.out));
check(r.out.every(o => !o.legWall), `${wxk}: no leg of her way from in front of the board runs through a wall or the board (${r.out.map(o => o.legWall || '-').join(' ')})`);
check(r.out.every(o => o.got != null && o.got < 25), `${wxk}: from every spot in front of the board she gets to the gateway (${r.out.map(o => o.got).join(', ')} s)`);
check(r.out.every(o => o.maxStill < 6), `${wxk}: she never stands still on the way (${r.out.map(o => o.maxStill).join('/')} s)`);
check(r.out.every(o => o.minZ > r.fz + 1.1), `${wxk}: she keeps to the pavement, never pressed against the front fence (lowest z ${Math.min(...r.out.map(o => o.minZ))})`);
const lo = r.out[r.out.length - 1]; if (lo.lorry) check(lo.docked != null && lo.docked < 80, `${wxk}: the lorry arriving behind her gets to its bay (${lo.docked} s)`);
}
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 2).join(' | ') : ''));
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
