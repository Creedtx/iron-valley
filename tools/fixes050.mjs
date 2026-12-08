// build 0.41i, from the 8 Dec watchdog runs on 0.41h:
// - Level 4: the owner, up off the office couch at 07:00, was sent a step 1.2 m straight on, into the mess room's fourth
//   table (there once the crew is big enough for it), and was pushed through it. The step now goes to clear floor.
// - Level 2, snow: the gates shut while Abel was still crossing his field to his own gate; the shut now waits for him.
// - Every level: the sight test of the way search tests only the boxes a segment can touch (the same answers), and each
//   sight line is tested once when no way point is in sight: the 07:00 step of a Level 4 morning took 0.4 s in the watchdog.
//   node tools/fixes050.mjs <url> l2|l4
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode = 'l4'] = process.argv.slice(2);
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
// the sight test as it was, to hold the new one to the same answers
const sameSight = async () => ev(() => { const v = window.__iv, NAVOUT = [[13.95, 9.97, 22.45, 12.45]], lerp = (a, b, t) => a + (b - a) * t;
  const old = (ax, az, bx, bz, pad) => { const n = Math.ceil(Math.hypot(bx - ax, bz - az) / 0.15);
    for (let i = 1; i < n; i++) { const t = i / n, x = lerp(ax, bx, t), z = lerp(az, bz, t);
      for (const [k, [x0, z0, x1, z1]] of v.COL) { if (k === 'truck' || k === 'supply') continue; if (x > x0 - pad && x < x1 + pad && z > z0 - pad && z < z1 + pad) return true; }
      for (const [x0, z0, x1, z1] of NAVOUT) if (x > x0 && x < x1 && z > z0 && z < z1 && !(ax > x0 && ax < x1 && az > z0 && az < z1)) return true; }
    return false; };
  const [x0, x1, z0, z1] = v.siteBounds(), R = (a, b) => a + Math.random() * (b - a), pads = [0, .02, .05, .12, .14, .15, .27];
  let n = 0, diff = 0, blocked = 0, ex = null; const t0 = performance.now();
  for (let i = 0; i < 20000; i++) { const ax = R(x0 - 3, x1 + 3), az = R(z0 - 3, z1 + 5), far = i % 3 === 0, L = far ? R(5, 40) : R(0, 3), a = R(0, Math.PI * 2);
    const bx = ax + Math.cos(a) * L, bz = az + Math.sin(a) * L, pad = pads[i % pads.length], o = old(ax, az, bx, bz, pad), q = v.segBlocked(ax, az, bx, bz, pad);
    n++; if (o) blocked++; if (o !== q) { diff++; ex ||= [ax, az, bx, bz, pad, o, q].map(e => typeof e === 'number' ? +e.toFixed(3) : e); } }
  return { n, diff, blocked, ex, ms:Math.round(performance.now() - t0) }; });
if (mode === 'l2') {
  await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9;
    S.level = 2; S.plots.north = { st:0 }; v.placeFolk(); v.solidProps(); v.rebuildNav(); });
  const sg = await sameSight(); check(sg.diff === 0, `Level 2: the sight test gives the old answers (${sg.n} segments, ${sg.blocked} blocked, ${sg.diff} different${sg.ex ? ': ' + JSON.stringify(sg.ex) : ''})`);
  for (const wxk of ['heavysnow', 'clear']) {
    const r = await ev(async wxk => { const v = window.__iv, S = v.S; v.setWx(wxk); for (let i = 0; i < 50; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); }
      const a = v.folk.get('abel'); if (!a) return { err:'no Abel' };
      S.time = v.dayNo() * 600 + 599.5; let t = 0, shutAt = null, abelAtShut = null, homeAt = null, seenAway = 0, placed = false; const d0 = v.dayNo();
      while (t < 200) { if (v.cardOpen) break; v.step(.1); t += .1; const D = S.day || {};
        if (D.closing && !placed) { placed = true; a.o.position.set(7.4, 0, -18.1); }   // at the whistle he is at the far side of his field
        if (D.closing && a.o.visible) seenAway = Math.max(seenAway, Math.hypot(a.o.position.x - 22.2, a.o.position.z + 20.3));
        if (homeAt == null && D.closing && !a.o.visible) homeAt = +t.toFixed(1);
        if (shutAt == null && D.closing && D.closing.shut) { shutAt = +t.toFixed(1); abelAtShut = a.o.visible ? [+a.o.position.x.toFixed(2), +a.o.position.z.toFixed(2)] : null; }
        if (shutAt != null && t > shutAt + 1) break; if (Math.round(t * 10) % 50 === 0) await new Promise(r => setTimeout(r, 0)); }
      while (v.cardOpen) v.nextCard(); for (let i = 0; i < 40; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); }
      return { night:v.nightKind(), shutAt, abelAtShut, homeAt, seenAway:+seenAway.toFixed(1), morning:v.dayNo() > d0 && a.o.visible }; }, wxk);
    if (r.err) { check(false, r.err); continue; }
    console.log(wxk, JSON.stringify(r));
    check(r.seenAway > 10, `${wxk}: Abel had his field to cross at the whistle (${r.seenAway} m from his gate)`);
    check(r.shutAt != null && r.shutAt < 120, `${wxk}: the gates shut (${r.shutAt} s after the whistle)`);
    check(r.abelAtShut == null, `${wxk}: Abel is home before they do (in at ${r.homeAt} s${r.abelAtShut ? '; still out at ' + r.abelAtShut : ''})`);
    check(r.morning, `${wxk}: back at work in his field in the morning`);
  }
} else {
  const r = await ev(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 1e6; S.tutDone = true; S.letter = true; v.evNext = 1e9;
    for (const role of ['loader', 'loader', 'loader', 'loader', 'loader', 'loader', 'operator', 'operator', 'operator', 'operator', 'helper', 'helper', 'cleaner', 'forklift']) v.hire(role);
    S.messC = Math.max(S.messC || 0, 14);   // chairs for a crew that once ate 14 strong (they are never taken out): the fourth table
    for (let i = 0; i < 30; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); }
    v.setWx('heavysnow'); for (let i = 0; i < 60; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); }
    const mess = v.COLKEYS().filter(k => /^mess\d$/.test(k)), dr = v.P.deskRing, oldStep = [dr[0] + .2, dr[1] + 1.2];
    const out = { crew:v.staffObj.size, mess, oldStepIn:v.wallAt(oldStep[0], oldStep[1]), night:v.nightKind(), mornings:[] };
    for (let day = 0; day < 2; day++) {
      S.time = v.dayNo() * 600 + 599.5; const d0 = v.dayNo(); let t = 0, st = null, prev = null, inBox = [], cross = [], slow = 0, ms = 0;
      while (t < 260) { if (v.cardOpen) v.nextCard(); const a = performance.now(); v.step(.1); const dms = performance.now() - a; t += .1;
        const o = v.owner, q = o.o.position;
        if (v.dayNo() > d0) { ms = Math.max(ms, dms); if (st == null) st = o.stepTo ? o.stepTo.map(e => +e.toFixed(2)) : 'none';
          if (o.o.visible) { const w = v.wallAt(q.x, q.z); if (w) inBox.push(w); if (prev) { const k = v.wallCrossKey(prev[0], prev[1], q.x, q.z); if (k) cross.push(k); } prev = [q.x, q.z]; }
          if (v.dayMin() > 4) break; }
        if (Math.round(t * 10) % 50 === 0) await new Promise(r => setTimeout(r, 0)); }
      const clear = Array.isArray(st) && !v.COLKEYS().some(k => { const b = v.COL.get(k); return !/^(truck2?|supply|car|vehTmp|cartBay\d|fork|tarp|palletStack)$/.test(k) && st[0] > b[0] - .3 && st[0] < b[2] + .3 && st[1] > b[1] - .3 && st[1] < b[3] + .3; });
      out.mornings.push({ day:v.dayNo(), stepTo:st, clear, inBox:[...new Set(inBox)], cross:[...new Set(cross)], maxStepMs:Math.round(ms) }); }
    return out; });
  console.log(JSON.stringify(r));
  check(r.night === 'office', `heavy snow: the owner beds down on the office couch (${r.night})`);
  check(r.mess.includes('mess3'), `the crew is big enough for the mess room's fourth table (${r.crew} staff; ${r.mess.join(' ')})`);
  check(r.oldStepIn === 'mess3', `the step the build before sent him on ends inside that table (${r.oldStepIn})`);
  for (const m of r.mornings) {
    check(m.clear, `day ${m.day}, 07:00: his step off the couch ends on clear floor (${JSON.stringify(m.stepTo)})`);
    check(!m.inBox.length && !m.cross.length, `day ${m.day}: he never stands in or walks across anything (${m.inBox.join(' ') || '-'} / ${m.cross.join(' ') || '-'})`);
    console.log(`  day ${m.day}: the 07:00 steps took up to ${m.maxStepMs} ms`); }
  const sg = await sameSight(); check(sg.diff === 0, `Level 4: the sight test gives the old answers (${sg.n} segments, ${sg.blocked} blocked, ${sg.diff} different${sg.ex ? ': ' + JSON.stringify(sg.ex) : ''})`);
}
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 2).join(' | ') : ''));
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
