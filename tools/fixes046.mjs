// build 0.41e, from the 7 Dec full-game watchdog: at 07:00 Gus and the arriving crew waited on the pavement inside the
// bush by the main gate (bushes are solid since 0.41). Every place to wait on the pavement is clear of anything solid,
// and the walk along the pavement to the gateway goes round it, at every level's crew size.
// Also from that run: Rusty Pike stood stuck behind his Level 4 stall at 17:00 (his way out ran straight through it), and
// a retired Gus was still in the yard when the gates shut (they did not wait for him; his visits ran into the evening),
// and Ada Finch walked home straight through the kerbs of dock 2's ramp (Level 5, her corner plot not yet sold).
// And the Level 8 forklift drove its driver through the bush on its way to the beam store at pad A.
//   node tools/fixes046.mjs <url> l1|l4|l5|l8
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

// 0. the empty machines' hard-hat posts stand off the walking routes (Level 5: mill 2's stood in the aisle the crew walk)
{ const hr = await ev(() => { const v = window.__iv; for (let i = 0; i < 40; i++) v.step(.05); const nav = v.navGraph(), out = [];
    for (const [k, h] of Object.entries(v.M.hats || {})) { if (!h.visible) continue; const d = Math.min(...nav.map(n => Math.hypot(n.x - h.position.x, n.z - h.position.z))); out.push([k, +d.toFixed(2)]); }
    return out; });
  check(hr.every(([, d]) => d >= .9), `hard-hat posts stand off the walking routes (${hr.map(([k, d]) => k + ' ' + d + ' m').join(', ') || 'none up'})`); }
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

// 3. Rusty at his stall (Level 4 on): out round the stall's end at the whistle, the gates not shut on him, back round it in the morning
const rr = await ev(() => { const v = window.__iv, S = v.S, c = v.folk.get('rusty'); if (!c || !v.COLKEYS().includes('stall')) return null;
  const legs = (q, path) => { let px = q[0], pz = q[1]; for (const w of path) { const k = v.wallCrossKey(px, pz, w[0], w[1]); if (k) return `${k} on (${px.toFixed(2)}, ${pz.toFixed(2)}) -> (${w[0].toFixed(2)}, ${w[1].toFixed(2)})`; px = w[0]; pz = w[1]; } return ''; };
  for (const g of v.staffObj.values()) g.st.posted = true;
  v.knockOff(v.dayNo() + 1); let out = null, back = null, shutVis = null, backT = null;
  for (let i = 0; i < 6000; i++) { if (v.cardOpen) v.nextCard(); v.step(.05);
    if (out === null && c.nb && c.nb.st === 'leave' && c.path && c.path.length) out = legs([c.o.position.x, c.o.position.z], c.path);
    if (S.day.closing && S.day.closing.shut && shutVis === null) shutVis = c.o.visible;
    if (!S.day.closing && c.nb && c.nb.st === 'back' && back === null && c.path) back = legs([c.o.position.x, c.o.position.z], c.path);
    if (back !== null && c.nb.st === 'post') { backT = c.nb.t; break; } }
  return { out, back, shutVis, backT, at:[+c.o.position.x.toFixed(2), +c.o.position.z.toFixed(2)], home:c.home }; });
if (rr) { check(rr.out === '', `Rusty's way out at the whistle goes round his stall (${rr.out})`);
  check(rr.shutVis === false, `the gates are not shut while Rusty is still in sight (visible at the shut: ${rr.shutVis})`);
  check(rr.back === '' && rr.backT !== null && rr.backT < 60, `in the morning he walks back round it to his place (${rr.back || 'clear'}, ${rr.backT && rr.backT.toFixed(1)} s, at ${rr.at})`); }

// 4. a retired Gus drops by: at the whistle he leaves with the crew, and the gates wait for him
if (mode === 'l5' || mode === 'l8') { const gr = await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard();
    S.gus.retired = true; S.gus.party = 0; S.gus.partyDue = false; S.gus.visitAt = 0; if (v.folk.get('gus')) { v.folk.get('gus').o.removeFromParent(); v.folkMap.delete('gus'); }
    for (let i = 0; i < 200 && !v.folk.get('gus'); i++) v.step(.05); const g = v.folk.get('gus'); if (!g) return { none:true, min:v.dayMin() };
    for (let i = 0; i < 300; i++) v.step(.05);   // well inside the yard, watching the line
    v.knockOff(v.dayNo() + 1); let shutVis = null, gone = null;
    for (let i = 0; i < 4000; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); if (S.day.closing && S.day.closing.shut && shutVis === null) { shutVis = !!(v.folk.get('gus') && v.folk.get('gus').o.visible); gone = S.day.closing.t; break; } }
    return { shutVis, gone, late:(() => { S.gus.visitAt = 0; return null; })() }; });
  check(!gr.none && gr.shutVis === false, `a visiting Gus is out before the gates shut (${JSON.stringify(gr)})`); }
// 5. Level 5, Ada's corner not sold yet: Ada and Vera walk home round dock 2's ramp, are gone before the gates shut, and come back
if (mode === 'l5') { const ar = await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.plots.shop = { st:0 }; v.placeFolk();
    const who = ['ada', 'vera'].map(id => v.folk.get(id)).filter(Boolean); if (!who.length) return { none:true };
    const bad = [], seen = new Map(); let shutVis = null, back = 0;
    v.knockOff(v.dayNo() + 1);
    for (let i = 0; i < 6000; i++) { if (v.cardOpen) v.nextCard(); const before = who.map(c => [c.o.position.x, c.o.position.z]); v.step(.05);
      who.forEach((c, j) => { if (!c.o.visible) return; const q = c.o.position, k = v.wallAt(q.x, q.z) || v.wallCrossKey(before[j][0], before[j][1], q.x, q.z); if (k && !seen.has(c.folk + k)) { seen.set(c.folk + k, 1); bad.push(`${c.folk} ${c.nb && c.nb.st} at (${q.x.toFixed(2)}, ${q.z.toFixed(2)}) in/through ${k}`); } });
      if (S.day.closing && S.day.closing.shut && shutVis === null) shutVis = who.filter(c => c.o.visible).map(c => c.folk).join(',');
      if (!S.day.closing && who.every(c => c.nb && c.nb.st === 'post')) { back = 1; break; } }
    return { bad, shutVis, back, at:who.map(c => `${c.folk} ${c.o.position.x.toFixed(2)},${c.o.position.z.toFixed(2)}`) }; });
  check(!ar.none && !ar.bad.length, `Ada and Vera walk home and back without touching a wall (${(ar.bad || []).slice(0, 3).join('; ') || 'clear'})`);
  check(ar.shutVis === '', `they are gone before the gates shut (in sight: ${ar.shutVis})`);
  check(ar.back === 1, `in the morning they are back at their places (${ar.at})`); }
// 6. Level 8, the beam store at pad A: nothing solid in the forklift's lane (a bush stood in it)
if (mode === 'l8') { const fr = await ev(() => { const v = window.__iv, S = v.S, L = S.l8; while (v.cardOpen) v.nextCard(); S.cash = Math.max(S.cash, 1e6); L.zonesShown = true; L.pad = null; v.chooseStore('A'); v.closeOffice(); let n = 0;
    while (!(v.M.storeBuilder && v.M.storeBuilder.state === 'build') && n++ < 20000) { if (v.cardOpen) v.nextCard(); v.step(.1); }
    if (v.M.storeBuilder) { L.padT = 23.9; for (let i = 0; i < 40 && !v.fork8.o; i++) v.step(.05); }
    if (!v.fork8.o) return { none:true, st:v.M.storeBuilder && v.M.storeBuilder.state };
    const route = v.fork8Route(), hit = new Set();
    for (let i = 1; i < route.length; i++) { const [ax, az] = route[i - 1], [bx, bz] = route[i], d = Math.hypot(bx - ax, bz - az), m = Math.ceil(d / .1), nx = -(bz - az) / d, nz = (bx - ax) / d;
      for (let j = 0; j <= m; j++) for (const off of [-.5, 0, .5]) { const k = v.wallAt(ax + (bx - ax) * j / m + nx * off, az + (bz - az) * j / m + nz * off); if (k && /^solid\d+$/.test(k)) hit.add(k); } }
    return { hit:[...hit], bushes:v.scene.getObjectsByProperty ? null : null }; });
  check(!fr.none && !fr.hit.length, `nothing solid stands in the Level 8 forklift's lane to pad A (${fr.none ? 'no forklift: ' + fr.st : fr.hit.join(', ') || 'clear'})`); }
check(!errs.length, `no page errors (${errs.slice(0, 2).join(' | ')})`);
console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
