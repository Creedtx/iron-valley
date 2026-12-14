// build 0.43, from a player's Level 4 and 5 play on the phone (eight bugs):
//  1. the road frontage's sale board, its "site work" banner and Big Tom's man are on the plot across Mill Road
//  2. Level 5's corner plot has a real goods gate (2.6 m between the posts), mill 2 stands back from it, pipes turn through
//  3. the order cards sit under the HUD's chip row on a phone (Jobs, issues), never over it
//  4. the supervisor always takes a new order and gets it briefed, whatever interrupts her (a break, a chat, being shown her post)
//  5. the forklift with crates for an order that went out without them sets them back and gets on (never stuck "Driving")
//  6. snow: the shovel is held blade-down ahead; shovelling clears the lanes (the ground shows) and heaps the snow at the side
//  7. the owner loads dock 2's lorry by hand, and picks pipes up at mill 2's rack for it
//  8. the car leaving (or coming home) while crew cross the works zebra: nobody waits for anybody for ever
//   node tools/fixes052.mjs <url> l4|l5 [outDir]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode = 'l4', out = '/tmp/fixes052'] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:1100, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a);
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };

// to level 4 (or 5) the way the other tests do
await ev(async n => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9; v.setWx('clear');
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice();
  if (n >= 5) { S.plots.road = { st:3 }; v.finishPlot('road', false);
    for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice();
    while (v.cardOpen) v.nextCard(); v.closeOffice(); S.l5.wing = 2; v.finishWing(false); v.placeFolk(); v.closeOffice(); while (v.cardOpen) v.nextCard();
    S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.closeOffice(); v.startMill2Build(false); v.finishMill2(false); v.closeOffice(); }
  while (v.cardOpen) v.nextCard(); for (const st of S.staff) st.posted = true; v.hold = true; S.evNext = 1e9; S.time = v.dayNo() * v.DAY_S + 30; }, mode === 'l5' ? 5 : 4);
const settle = s => ev(s => { const v = window.__iv, S = v.S; for (let t = 0; t < s; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); } }, s);
const closeStory = () => ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); v.closeOffice(); const st = document.getElementById('story'); if (st && !st.hidden) { const bt = st.querySelector('[data-pick="none"]'); if (bt) bt.click(); } });
// 3. the order cards under every HUD panel that reaches into their column, at phone width
async function hudCheck(tag){ await p.setViewport({ width:390, height:844, deviceScaleFactor:1 }); await new Promise(r => setTimeout(r, 400)); await closeStory();
  await ev(() => { const v = window.__iv; for (let i = 0; i < 30; i++) v.step(.05); v.hold = false; }); await new Promise(r => setTimeout(r, 900));   // the HUD is drawn by the frame loop, which the tests hold
  await p.waitForFunction(() => { const S = window.__iv.S, vis = id => { const e = document.getElementById(id); return e && !e.hidden && e.offsetParent !== null; }; return (!S.order || vis('ticket')) && (!S.order2 || vis('ticket2')); }, { timeout:8000, polling:100 }).catch(() => {});   // a busy machine draws fewer frames
  const r = await ev(() => { const q = id => { const e = document.getElementById(id); if (!e || e.hidden || e.offsetParent === null) return null; const b = e.getBoundingClientRect(); return { l:b.left, r:b.right, t:b.top, b:b.bottom }; };
    const t1 = q('ticket'), t2 = q('ticket2'), panels = [...document.getElementById('chips').children].map(e => e.hidden || e.offsetParent === null ? null : e.getBoundingClientRect()).filter(Boolean).map(b => ({ l:b.left, r:b.right, t:b.top, b:b.bottom }));
    const over = (a, c) => a && c && a.l < c.r - 1 && c.l < a.r - 1 && a.t < c.b - 1 && c.t < a.b - 1;
    return { t1, t2, hits:panels.filter(c => over(t1, c) || over(t2, c)).length, both:over(t1, t2), money:q('money'), order:!!window.__iv.S.order, order2:!!window.__iv.S.order2, story:!document.getElementById('story').hidden }; });
  await p.screenshot({ path:path.join(out, `hud_${tag}.png`) }); await ev(() => { window.__iv.hold = true; }); await p.setViewport({ width:900, height:1100, deviceScaleFactor:1 });
  return r; }

if (mode === 'l4') {
  // 1. the road frontage, Level 4: the board across Mill Road, offers in the office; the site work over there too
  const f1 = await ev(() => { const v = window.__iv, S = v.S, pl = v.PLOTS.road; v.openOffice('town'); const btn = document.querySelector('[data-deal="road"]'); const r = { st:v.plotSt('road'), sign:[+v.M.roadSign.position.x.toFixed(2), +v.M.roadSign.position.z.toFixed(2)], ring:pl.ring, roadZ:v.ROAD_Z, btn:!!btn, rings:!!(v.M.rings && v.M.rings.road) };
    if (btn) btn.click(); r.card = !!document.querySelector('#story:not([hidden])'); return r; });
  check(f1.st === 0 && f1.sign[1] > f1.roadZ + 1.4 && f1.ring === null && !f1.rings, `the frontage's sale board stands across Mill Road, no ring on our side (${JSON.stringify(f1)})`);
  check(f1.btn && f1.card, `the offer for it is made in the office (Town tab): ${JSON.stringify(f1)}`);
  await closeStory();
  const f1b = await ev(() => { const v = window.__iv, S = v.S, pl = v.PLOTS.road; S.plots.road = { st:2, t:0, permit:0 }; let minZ = 99, at = null, worked = false;
    for (let t = 0; t < 40; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); const m = v.M.site_road; if (m && m.o) { minZ = Math.min(minZ, m.o.position.z); at = [+m.o.position.x.toFixed(1), +m.o.position.z.toFixed(1)]; if (Math.hypot(m.o.position.x - pl.work[0], m.o.position.z - pl.work[1]) < .6) worked = true; } }
    S.plots.road.t = 1e6; for (let t = 0; t < 2; t += .05) v.step(.05); const g = v.M.roadGravel;
    return { minZ:+minZ.toFixed(2), at, worked, st:v.plotSt('road'), gravel:!!g && g.visible, gz:g ? +g.children[0].position.z.toFixed(2) : null, roadZ:v.ROAD_Z }; });
  check(f1b.worked && f1b.minZ > f1b.roadZ + 1.4, `Big Tom's man does the site work on the plot itself, never on our side of the road (${JSON.stringify(f1b)})`);
  check(f1b.st === 3 && f1b.gravel && f1b.gz > f1b.roadZ + 1.4, `the gravel and pegs go down across the road (${JSON.stringify(f1b)})`);

  // 4. the supervisor: every way the order used to get lost
  await ev(() => { const v = window.__iv, S = v.S; const l = S.staff.find(s => s.role === 'operator' && (s.mach || 'saw') === 'saw'); l.lv = 5; S.cash += 5000; v.promote(l.id); v.hire('operator'); v.closeOffice(); while (v.cardOpen) v.nextCard();
    const sup = v.supervisor(); S.lv4.post = v.zoneHint(); sup.st.post = S.lv4.post; sup.state = 'toPatrol'; sup.path = null;
    window.__order = () => { S.call = { qty:5, pq:0, tq:0, pay:400, client:'Test Co', deadline:900 }; v.acceptCall(); v.closeOffice(); while (v.cardOpen) v.nextCard(); };
    for (let t = 0; t < 20; t += .05) { if (S.call) S.call = null; v.step(.05); } });
  const sup = (name, setup) => ev(([name, setup]) => { const v = window.__iv, S = v.S, sup = v.supervisor(), o = v.owner; window.__did = 0; window.__hook = null;
    S.order = null; S.call = null; for (let t = 0; t < 3; t += .05) v.step(.05); (new Function('v', 'S', 'sup', 'o', setup))(v, S, sup, o);
    let t = 0; for (; t < 45 && S.order && !S.order.briefed; t += .05) { if (S.call) S.call = null; if (v.cardOpen) v.nextCard(); if (window.__hook) window.__hook(t); v.step(.05); }
    window.__hook = null; return { name, briefed:!!(S.order && S.order.briefed), t:+t.toFixed(1), st:sup.state }; }, [name, setup]);
  const cases = {
    plain: `window.__order();`,
    'a break straight after hearing it': `window.__order(); window.__hook = t => { if (sup.state === 'toBrief' && !window.__did) { window.__did = 1; sup.state = 'idle'; sup.path = null; } };`,
    'heard, then lunch': `window.__order(); S.order.met = true; sup.state = 'idle';`,
    'in a chat': `const w = [...v.staffObj.values()].find(c => c.st.role === 'loader'); w.idleT = 9; v.startTalk(sup, w); sup.state = 'talking'; window.__order();`,
    'being shown her post': `v.movePost(); v.closeOffice(); o.o.position.set(sup.o.position.x + 1, 0, sup.o.position.z); window.__order(); window.__hook = t => { o.o.position.x += Math.sin(t * 2) * .02; };`,
    'the owner in the office': `sup.st.post = S.lv4.post = v.zoneHint(); sup.state = 'idle'; o.o.position.set(v.P.deskRing[0], 0, v.P.deskRing[1]); window.__order();`,
  };
  for (const [k, s] of Object.entries(cases)) { const r = await sup(k, s); check(r.briefed && r.t < 30, `supervisor, ${k}: the order is taken and briefed (${JSON.stringify(r)})`); }
  const note = await ev(() => { const v = window.__iv, S = v.S, sp = v.supervisor(); S.order = null; window.__order(); sp.state = 'break'; const a = v.supOrderNote(v.orderSup()); sp.state = 'idle'; const b2 = v.supOrderNote(v.orderSup()); S.order = null; return { onBreak:a, free:b2 }; });
  check(/break/.test(note.onBreak) && !/coming/.test(note.onBreak) && /coming|taking|briefing/.test(note.free), `the HUD says the supervisor is on a break rather than "coming" (${JSON.stringify(note)})`);

  // 5. the forklift: crates for an order that went out without them
  const fk = await ev(() => { const v = window.__iv, S = v.S, fork = v.fork; S.order = null; if (!v.staffOf('forklift').length) v.hire('forklift'); v.closeOffice(); for (const st of S.staff) st.posted = true;
    let t = 0; for (; t < 90 && ![...v.staffObj.values()].some(c => c.st.role === 'forklift' && c.seated); t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); }
    S.lv4.pallet2 = 14; v.syncPallet2(); S.wh.c = v.whCapC(); v.syncWh();
    S.call = { qty:10, pq:0, tq:0, pay:400, client:'Crate Co', deadline:900 }; v.acceptCall(); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.briefOrder(null);
    let loaded = false, cut = false, labels = new Set(), drv = [...v.staffObj.values()].find(c => c.st.role === 'forklift');
    for (t = 0; t < 240; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05);
      if (!cut && fork.state === 'toDrop' && fork.stack.length) { loaded = fork.stack.length; cut = true; S.order.ready = true; S.order = null; }   // the order goes out without these
      if (cut && drv) labels.add(v.statusOf(drv)[1]);
      if (cut && !fork.stack.length && ['park', 'idle', 'toPark'].includes(fork.state)) break; }
    return { loaded, cut, t:+t.toFixed(1), left:fork.stack.length, state:fork.state, pallet2:S.lv4.pallet2, labels:[...labels] }; });
  check(fk.cut && fk.left === 0 && fk.t < 90 && fk.pallet2 >= 14, `the forklift sets the crates back on the pallet and gets on (${JSON.stringify(fk)})`);
  check(!fk.labels.includes('Driving'), `its label says what it is doing, never a bare "Driving" (${JSON.stringify(fk.labels)})`);

  // 6. snow: shovels held right, lanes cleared, the snow heaped at the side
  const sn = await ev(() => { const v = window.__iv, S = v.S, T3 = v.THREE; S.order = null; S.call = null; v.hold = false; (S.wx ||= {}); v.setWx('heavysnow'); S.wx.lying = 1; let shov = 0, pose = null;
    for (let t = 0; t < 110; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.setWx(t < 6 ? 'heavysnow' : 'overcast'); S.wx.lying = 1; v.step(.05);
      const on = [...v.staffObj.values()].filter(c => c.state === 'shovelling'); shov = Math.max(shov, on.length);
      if (on[0] && !pose && !(on[0].throwT > 0)) { const c = on[0], sh = c.shovel, bl = sh.userData.blade.children[0].getWorldPosition(new T3.Vector3()), gr = sh.userData.blade.children[5].getWorldPosition(new T3.Vector3()), q = c.o.position, a = c.o.rotation.y;
        pose = { bladeY:+bl.y.toFixed(2), bladeAhead:+((bl.x - q.x) * Math.sin(a) + (bl.z - q.z) * Math.cos(a)).toFixed(2), gripY:+gr.y.toFixed(2), gripAhead:+((gr.x - q.x) * Math.sin(a) + (gr.z - q.z) * Math.cos(a)).toFixed(2) }; } }
    const L = v.snowLanes(); return { shov, pose, cleared:+S.wx.cleared.toFixed(3), heaps:v.heaps.length, stints:L.stints.length, bare:L.pts.filter(q => v.clearAt(q[0], q[1]) > .8).length }; });
  check(sn.pose && sn.pose.bladeY < .1 && sn.pose.bladeAhead > .5 && sn.pose.gripY > .45 && sn.pose.gripAhead < sn.pose.bladeAhead - .3, `the shovel: blade flat on the ground ahead, the grip up at the hands (${JSON.stringify(sn.pose)})`);
  check(sn.shov >= 1 && sn.cleared > .1 && sn.bare >= 20, `loaders with nothing else to do shovel the lanes clear (${JSON.stringify(sn)})`);
  check(sn.heaps >= 3, `the snow they lift is heaped at the lanes' edges (${sn.heaps} heaps)`);
  await ev(() => { const v = window.__iv, S = v.S; S.wx.lying = 0; v.setWx('clear'); for (let t = 0; t < 2; t += .05) v.step(.05); });
  const gone = await ev(() => window.__iv.heaps.length); check(gone === 0, `the heaps go with the snow (${gone} left)`);

  // 3. the HUD at phone width with an order card up
  await ev(() => { const v = window.__iv, S = v.S; S.order = null; S.call = { qty:12, pq:6, tq:4, pay:900, client:'Test Co', deadline:900 }; v.acceptCall(); v.closeOffice(); while (v.cardOpen) v.nextCard(); });
  const h = await hudCheck('l4'); check(h.t1 && h.hits === 0, `phone: the order card sits under the chip row, over none of it (${JSON.stringify(h)})`);
}

if (mode === 'l5') {
  await settle(40);   // the crew clocked in and at work
  // 1 at Level 5: the frontage's board and the site gravel have gone with the dock 2 yard built
  const f5 = await ev(() => { const v = window.__iv; return { board:!!(v.M.roadBoard && v.M.roadBoard.visible), gravel:!!(v.M.roadGravel && v.M.roadGravel.visible), shopSign:!!(v.M.shopSign && v.M.shopSign.visible) }; });
  check(!f5.board && !f5.gravel && !f5.shopSign, `Level 5: no sale boards or site gravel left on land that is ours (${JSON.stringify(f5)})`);
  // 2. the corner plot's goods gate, mill 2's apron
  const g = await ev(() => { const v = window.__iv, [g0, g1] = v.GATE5, z = v.CORNER[1]; let run = 0, best = 0;
    for (let x = g0 - .6; x <= g1 + .6; x += .02) { if (!v.wallAt(x, z) && !v.wallAt(x, z + .4)) { run += .02; best = Math.max(best, run); } else run = 0; }
    let apron = 0; for (let x = 14.6; x <= 16.4; x += .2) for (let zz = z + .4; zz <= 20.7; zz += .2) if (v.wallAt(x, zz)) apron++;
    return { clear:+best.toFixed(2), apron, mill2:v.P.mill2, gate:[g0, g1] }; });
  check(g.clear >= 2.3, `the corner plot's goods gate is a real gate: ${g.clear} m clear between the posts and open leaves`);
  check(g.apron === 0 && g.mill2[1] - 19.2 > 2.4, `mill 2 stands back from the gate with a clear apron in front (${JSON.stringify(g)})`);
  // pipes through the two gates (the works wicket, the corner plot's gate): turned lengthwise, through no post
  const pp = await ev(() => { const v = window.__iv, S = v.S, T3 = v.THREE; const c = [...v.staffObj.values()].find(o => o.st.role === 'loader'); v.giveCarry(c, 'pipe', 6); c.state = 'arrive'; c.task = null; c.holdUntil = 0; c.hideTillClear = false; c.o.visible = true;
    const from = v.P.whSpotP, to = v.P.drop2; c.o.position.set(from[0], 0, from[1]); c.path = v.findPath(from[0], from[1], to[0], to[1]); c.goal = to.slice(); c.wd = null; const bb = new T3.Box3(); let hits = 0, near = 0, turned = 0, t = 0;
    for (; t < 80 && c.state === 'arrive'; t += .05) { v.step(.05); const q = c.o.position; const atGate = Math.abs(q.z - 12.5) < 1.2 && q.x > 12.8 && q.x < 16 || Math.abs(q.z - v.CORNER[1]) < 1.2 && q.x > v.GATE5[0] - .5 && q.x < v.GATE5[1] + .5; if (!atGate) continue; near++; if (c.pTurn > .9) turned++;
      c.o.updateMatrixWorld(true); for (const m of c.stack) { bb.setFromObject(m); for (const [k, r] of v.COL) { if (/truck|bed|lorry/i.test(k)) continue; if (bb.min.x < r[2] - .02 && bb.max.x > r[0] + .02 && bb.min.z < r[3] - .02 && bb.max.z > r[1] + .02) { hits++; break; } } } }
    const arrived = c.state !== 'arrive'; v.giveCarry(c, 'pipe', 0); c.state = 'idle'; return { arrived, near, turned, hits, t:+t.toFixed(1) }; });
  check(pp.arrived && pp.near > 10 && pp.turned > 0 && pp.hits === 0, `pipes carried through the works wicket and the corner gate touch no post (${JSON.stringify(pp)})`);

  // 7. the owner at dock 2: loads by hand, picks up at mill 2's rack
  const d2 = await ev(() => { const v = window.__iv, S = v.S, o = v.owner, tb = v.truckB; S.order2 = null; const sp = v.dock2Spec(); sp.pq = 10; sp.deadline = 900; v.acceptCall2(sp); v.closeOffice();
    for (let t = 0; t < 150 && tb.state !== 'docked'; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); }
    S.wh.p = 0; S.l5.rack2 = 0;   // nothing for the crew to bring: only the owner loads
    S.wh.p = 0; const r = { docked:tb.state }; v.giveCarry(o, 'pipe', 4); o.o.position.set(v.P.drop2[0], 0, v.P.drop2[1]); v.keys.clear();
    for (let t = 0; t < 6; t += .05) v.step(.05); r.loaded = S.order2.l.p; r.left = o.stack.length;
    S.l5.rack2 = 6; v.syncRack2(); o.o.position.set(v.P.rack2Spot[0], 0, v.P.rack2Spot[1]); for (let t = 0; t < 5; t += .05) v.step(.05); r.picked = o.carryType === 'pipe' ? o.stack.length : 0; r.rack2 = S.l5.rack2;
    v.giveCarry(o, 'pipe', 0); return r; });
  check(d2.docked === 'docked' && d2.loaded === 4 && d2.left === 0, `the owner loads 4 pipes onto dock 2's lorry by hand (${JSON.stringify(d2)})`);
  check(d2.picked > 0 && d2.rack2 < 6, `the owner picks pipes up at mill 2's rack for dock 2 (${JSON.stringify(d2)})`);

  // 8. the car out (and home) while crew cross the works zebra
  for (const phase of ['out', 'park']) {
    const r = await ev(async phase => { const v = window.__iv, S = v.S; S.order2 = null; for (const role of ['loader', 'helper']) for (let i = 0; i < 2; i++) v.hire(role); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const st of S.staff) st.posted = true;
      v.setWx('clear'); S.order = null; S.call = null; for (let i = 0; i < 60; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); }
      const crew = [...v.staffObj.values()].filter(c => c.st.role === 'loader' || c.st.role === 'helper').slice(0, 4);
      if (!v.trip) { v.owner.o.position.set(...v.P.carDoor); v.startTrip('visit', 'farm'); while (v.cardOpen) v.nextCard(); }
      const legs = [[[14.5, 19.0], [11.0, 8.0]], [[14.5, 12.9], [16.0, 23.5]], [[14.6, 18.6], [10.0, 6.0]], [[14.4, 13.6], [17.0, 24.5]]];
      const set = (c, at, to) => { c.o.position.set(at[0], 0, at[1]); c.o.visible = true; c.state = 'arrive'; c.task = null; c.stack.length = 0; c.carryType = null; c.path = v.findPath(at[0], at[1], to[0], to[1]); c.goal = to.slice(); c.wd = null; };
      let placed = false, n = 0, at0 = 0, gone = null, crewT = null;
      while (n++ < 9000) { if (v.cardOpen) { const bt = document.querySelector('#storyBody [data-pick="none"]'); if (bt) bt.click(); if (v.cardOpen) v.nextCard(); }
        const tp = v.trip && v.trip.phase;
        if (!placed && ((phase === 'out' && tp === 'out' && v.CARs.s >= 5) || (phase === 'park' && tp === 'park' && v.CARs.s >= 5))) { placed = true; at0 = n; crew.forEach((c, k) => set(c, ...legs[k])); }
        v.step(.05);
        if (placed && gone == null && (phase === 'out' ? !(v.trip && v.trip.phase === 'out') : !v.trip)) gone = (n - at0) * .05;
        if (placed && crewT == null && crew.every(c => c.state !== 'arrive')) crewT = (n - at0) * .05;
        if (placed && gone != null && crewT != null) break; if (placed && n - at0 > 1600) break; if (n % 300 === 0) await new Promise(r => setTimeout(r, 0)); }
      return { phase, placed, gone, crewT, trip:v.trip && v.trip.phase, s:v.CARs.s, holder:v.gateHolder, q:v.CARs.queueFor ? 1 : 0, car:[+v.M.car.position.x.toFixed(1), +v.M.car.position.z.toFixed(1)], tr:[v.truck.state, v.truckB.state] }; }, phase);
    check(r.placed && r.gone != null && r.gone < 25 && r.crewT != null && r.crewT < 60, `the car ${phase === 'out' ? 'pulls out' : 'parks'} while four cross the zebra: car through in ${r.gone} s, crew across in ${r.crewT} s (${JSON.stringify(r)})`);
  }

  // 3. the HUD at phone width, both order cards up
  await ev(() => { const v = window.__iv, S = v.S; S.order = null; S.call = { qty:12, pq:6, tq:4, pay:900, client:'Test Co', deadline:900 }; v.acceptCall(); v.closeOffice(); while (v.cardOpen) v.nextCard(); S.order2 = null; const o = v.dock2Spec(); o.pq = 10; o.deadline = 400; v.acceptCall2(o); v.closeOffice(); });
  const h = await hudCheck('l5'); check(h.t1 && h.t2 && h.hits === 0 && !h.both, `phone: both order cards sit under the chip row and clear of each other (${JSON.stringify(h)})`);
}

check(!errs.length, `no page errors (${errs.slice(0, 3).join(' | ')})`);
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
