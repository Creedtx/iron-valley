// Build 0.57: the crew's thirst, toilet and tiredness are back (the owner's call, decision D-31), with the works WCs in
// grandad's lean-to on the workshop's west gable (option 1 of the toilet plan; 1.8 m north of the plan along the same
// gable so the gable window stays clear).
//  1. A new game: the lean-to is there, HD, with its two doors, lamp and plates; its colliders; the doors, the tap and
//     every queue spot reachable from the crate machine without crossing anything.
//  2. A drink: a thirsty loader walks to the tap, has a drink and comes back: thirst full, the day's count up.
//  3. The GENTS: an operator who needs to go: the door opens, ENGAGED shows, out of sight inside, the flush, out, a wash at
//     the sink, back to work. A woman uses the LADIES.
//  4. A queue: three men at once: one in, the others a spot apart along the fence, all through in turn.
//  5. Held on: ten minutes before dinner nobody sets off unless desperate.
//  6. Tiredness: below 40% slower at work and on foot; worn out, a breather; back to work at 60%. Worked down to nothing,
//     a moment stood waiting does not undo it: still a breather.
//  7. A whole Level 1 day with a crew (from a real morning: the clock waits at the whistle until a day has closed): trips
//     each, the share of the shift they cost, tea at dinner, nobody stuck; worn down to 30% before dinner, dinner gives 35 back.
//  8. HD off: the simpler lean-to, the same doors, plates and colliders; and back. The office and the cards. Pictures.
//   node tools/fixes066.mjs <url of game/index.html> [outDir]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f66'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(q = '', dpr = 1){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:dpr });
  await p.setRequestInterception(true);
  p.on('request', r => { const x = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (x.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', x.slice(pre.length))) });
    if (x.includes('fonts.g') || x.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
  p.ev = (f, a) => p.evaluate(f, a);
  await p.goto(url + q, { waitUntil:'domcontentloaded', timeout:300000 });
  await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
  await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); for (const [id] of v.folk) S.met[id] = true; });
  return p;
}
const p = await page('', 2);
const shot = async (name, at, eye, look = .9) => { const u = await p.ev(([at, eye, look]) => { const v = window.__iv, T = v.THREE, cam = new T.PerspectiveCamera(36, 390 / 844, .1, 200);
    cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], look, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye, look]);
  fs.writeFileSync(path.join(outDir, name), Buffer.from(u.split(',')[1], 'base64')); };

// ---- 1. the lean-to ------------------------------------------------------------------------------------------------------
const s1 = await p.ev(() => { const v = window.__iv, M = v.M, S = v.S; v.hold = true;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true;
  const m = M.wcBlock, doors = (M.wcDoors || []).filter(Boolean);
  const plates = doors.map(d => d.children.filter(x => x.isMesh && x.geometry.type === 'PlaneGeometry').length);
  const c = [...v.staffObj.values()][0], from = [-1.2, 1.0];   // in front of the crate machine
  const spots = [...v.WC_FRONT.slice(0, v.M.wcEast ? 4 : 2), /* the second block stands from Level 9 */ v.TAP_SPOT, ...v.WC_Q[0], ...v.WC_Q[1], ...v.TAP_Q], bad = [];
  for (const sp of spots) { c.o.position.set(from[0], 0, from[1]); v.goTo(c, sp[0], sp[1]); let a = from, ok = c.path && c.path.length;
    for (const q of c.path || []) { if (v.segBlocked(a[0], a[1], q[0], q[1], .05)) ok = false; a = q; }
    const end = c.path && c.path[c.path.length - 1]; if (!ok || !end || Math.hypot(end[0] - sp[0], end[1] - sp[1]) > .05) bad.push(sp.join(',')); }
  c.path = null;
  return { has:!!m, hd:!!(m && v.isHD(m)), pos:m && [+m.position.x.toFixed(2), +m.position.z.toFixed(2)], doors:doors.length, lamp:!!M.wcLamp, plates,
    cols:['wc', 'wcSink', 'wcPipe'].filter(k => v.COL.has(k)), bad, n:spots.length }; });
check(s1.has && s1.hd && s1.pos[0] === -12 && s1.pos[1] === -9.21, `the lean-to stands on the workshop's west gable, HD (${s1.pos})`);
check(s1.doors === 2 && s1.lamp && s1.plates.every(n => n === 2), `two doors, each with its plate and VACANT bolt (${s1.plates}); the bulkhead lamp`);
check(s1.cols.length === 3, `its colliders: ${s1.cols.join(', ')}`);
check(s1.bad.length === 0, `the doors, the tap and all ${s1.n} queue spots reachable from the crate machine${s1.bad.length ? ': not ' + s1.bad.join(' | ') : ''}`);
const s1b = await p.ev(() => { const v = window.__iv, T = v.THREE, M = v.M; const box = o => { o.updateMatrixWorld(true); const b = new T.Box3(); o.traverse(x => { if (x.isMesh && x.geometry.type !== 'PlaneGeometry') b.expandByObject(x, true); }); return b; };
  const r = M.wcDoors.map((d, i) => { d.rotation.y = 0; const shut = box(d); d.rotation.y = -1.4; const open = box(d); d.rotation.y = 0; d.updateMatrixWorld(true);
    const pl = d.children.find(x => x.geometry && x.geometry.type === 'PlaneGeometry'), wp = new T.Vector3(); pl.getWorldPosition(wp);
    return { shut:[+shut.min.x.toFixed(2), +shut.max.x.toFixed(2), +shut.min.z.toFixed(2), +shut.max.z.toFixed(2), +shut.max.y.toFixed(2)], openX:+open.min.x.toFixed(2), plate:wp.toArray().map(x => +x.toFixed(2)) }; });
  return r; });
const okDoor = (d, z0, z1) => d.shut[0] > -13.1 && d.shut[1] < -12.9 && Math.abs(d.shut[2] - z0) < .05 && Math.abs(d.shut[3] - z1) < .05 && d.shut[4] < 1.95 && d.openX < -13.5 && Math.abs(d.plate[0] + 13.01) < .02 && Math.abs(d.plate[1] - 1.55) < .01 && Math.abs(d.plate[2] - (z0 + z1) / 2) < .05;
check(okDoor(s1b[0], -8.95, -8.27) && okDoor(s1b[1], -10.17, -9.49), `the doors hang in their openings, swing out into the alley on the north jambs, plates on the leaves (GENTS ${JSON.stringify(s1b[0])}; LADIES ${JSON.stringify(s1b[1])})`);
await shot('wc_yard.png', [-12.6, -8.8], [-5.5, 4.2, 6.5], 1.2);

// ---- 2. a drink ----------------------------------------------------------------------------------------------------------
const s2 = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 30; S.time = v.dayNo() * v.DAY_S + 120;
  const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.o.position.set(2, 0, 4); c.state = 'idle'; c.path = null;
  c.st.thirst = 25; c.st.bladder = 95; c.st.needDay = v.dayNo(); const d0 = v.welDay().drink, stages = new Set(); let t = 0, drank = null, at = null;
  while (t < 90) { v.step(dt); t += dt; if (c.need) { stages.add(c.need.stage); if (c.need.stage === 'drink' && !at) at = [c.o.position.x, c.o.position.z]; } else if (stages.size) { drank = t; break; } }
  return { stages:[...stages], t:drank && +drank.toFixed(1), thirst:Math.round(c.st.thirst), d:v.welDay().drink - d0, at:at && at.map(x => +x.toFixed(2)),
    why:[c.state, c.stack.length, !!c.cart, !!c.trolley, c.lunch || '', !!c.talk, !!c.job, (c.lock || 0) > 0, !!c.seated, Math.round(v.dayMin()), S.tutDone, v.cardOpen].join('/') }; });
check(s2.stages.includes('drink') && s2.thirst === 100 && s2.d === 1, `a thirsty loader goes for a drink: ${s2.stages.join(' > ')}; thirst ${s2.thirst}, the day's drinks +${s2.d}${s2.d ? '' : ' (' + s2.why + ')'}`);
check(s2.at && Math.hypot(s2.at[0] + 12.55, s2.at[1] + 7.13) < .1 && s2.t < 60, `drinks at the tap (${s2.at}) and is back to work in ${s2.t} min`);

// ---- 3. the GENTS and the LADIES -------------------------------------------------------------------------------------------
const s3 = await p.ev(() => { const v = window.__iv, S = v.S, M = v.M, dt = 1 / 30;
  const run = (c, tag) => { c.o.position.set(-1, 0, 2.5); c.state = 'idle'; c.path = null; c.st.bladder = 20; c.st.thirst = 90; c.st.needDay = v.dayNo(); c.needCD = 0;
    const r = { stages:[], hid:false, eng:false, door:0, washed:false, at:null }; let t = 0; const w0 = v.welDay().wc;
    v.startNeed(c, 'wc'); const w = c.need.wc;
    while (t < 120 && c.need) { v.step(dt); t += dt; const n = c.need; if (!n) break; if (r.stages[r.stages.length - 1] !== n.kind + ':' + n.stage) r.stages.push(n.kind + ':' + n.stage);
      if (n.stage === 'inside') { r.hid ||= !c.o.visible; const ind = M.wcDoors[w].userData.ind; r.eng ||= ind.userData.eng === true; }
      if (n.stage === 'open') r.door = Math.max(r.door, v.wcDoorOpen[w]); if (n.stage === 'wash') r.washed = true; if (n.stage === 'toDoor') r.at = null; if (n.stage === 'open' && !r.at) r.at = [c.o.position.x, c.o.position.z]; }
    r.t = +t.toFixed(1); r.w = w; r.bladder = Math.round(c.st.bladder); r.vis = c.o.visible; r.uses = v.welDay().wc - w0; r.after = v.wcDoorOpen[w]; r.vacant = M.wcDoors[w].userData.ind.userData.eng === false; return r; };
  const op = [...v.staffObj.values()].find(c => c.st.role === 'operator'); op.st.name = 'Walt';
  const men = run(op);
  const lo = [...v.staffObj.values()].find(c => c.st.role === 'loader'); const nm = lo.st.name; lo.st.name = 'Doris';
  const women = run(lo); lo.st.name = nm;
  return { men, women }; });
const g = s3.men, l = s3.women;
check(g.w === 0 && g.stages.includes('wc:open') && g.stages.includes('wc:inside') && g.stages.includes('wc:out'), `an operator goes to the GENTS: ${g.stages.join(' > ')}`);
check(g.door > .6 && g.after < .1, `the door swings open for him and shuts behind (open ${g.door.toFixed(2)}, after ${g.after.toFixed(2)})`);
check(g.hid && g.eng && g.vacant, 'out of sight inside, ENGAGED on the bolt, VACANT again after');
check(g.washed && g.bladder === 100 && g.vis && g.uses === 1 && g.t < 75, `washes at the sink after; back in ${g.t} min, bladder ${g.bladder}`);
check(l.w === 1 && l.stages.includes('wc:inside') && l.washed && l.at && Math.abs(l.at[1] + 9.82) < .1, `a woman uses the LADIES (door at z ${l.at && l.at[1].toFixed(2)}): ${l.stages.slice(0, 5).join(' > ')}`);

// ---- 5. held on before dinner -----------------------------------------------------------------------------------------------
const s5 = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 30;
  const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.o.position.set(2, 0, 4); c.state = 'idle'; c.path = null; c.need = null; c.needCD = 0;
  S.time = v.dayNo() * v.DAY_S + 300 - 10; c.st.thirst = 20; c.st.bladder = 90; c.st.needDay = v.dayNo();
  for (let i = 0; i < 30; i++) v.step(dt); const held = !c.need;
  const was = [c.state, !!c.cart, c.lunch || '', c.task && c.task.type || ''].join('/');
  c.st.thirst = 5; for (let i = 0; i < 300 && !c.need; i++) v.step(dt); const went = !!c.need;   // a trolley goes back to the bay first
  if (c.need) v.endNeed(c); c.lunch = null; c.lunchI = undefined;
  return { held, went, was, now:[c.state, !!c.cart].join('/') }; });
check(s5.held && s5.went, `ten minutes before dinner a thirsty loader waits for his tea (held ${s5.held}); a parched one still goes (${s5.went}; ${s5.was} > ${s5.now})`);

// ---- 6. tiredness ------------------------------------------------------------------------------------------------------------
const s6 = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 30;
  S.time = v.dayNo() * v.DAY_S + 100; const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.need = null; c.lunch = null; c.lunchI = undefined; c.st.thirst = 95; c.st.bladder = 95; c.st.needDay = v.dayNo();
  c.st.energy = 100; const k100 = v.crewSpeed(c); c.st.energy = 20; const k20 = v.crewSpeed(c); c.st.energy = 0; const k0 = v.crewSpeed(c);
  c.o.position.set(-6, 0, 2); c.state = 'idle'; c.path = null; c.stack.length = 0; const due = v.breakDue(c); v.startBreak(c); c.seat0 = c.seat;
  let t = 0, sat = false, back = null; const r0 = v.welDay().rest;
  while (t < 30) { v.step(dt); t += dt; if (c.state === 'break') sat = true; if (sat && c.state !== 'break' && c.state !== 'toBreak') { back = t; break; } }
  return { k20:+(k20 / k100).toFixed(3), k0:+(k0 / k100).toFixed(3), due, sat, back:back && +back.toFixed(1), e:Math.round(c.st.energy), seat:c.seat0, rest:v.welDay().rest - r0 + 1 }; });
check(Math.abs(s6.k20 - .96) < .005 && Math.abs(s6.k0 - .92) < .005, `tired: 20% energy works and walks at ${s6.k20}, worn out at ${s6.k0}`);
check(s6.due && s6.sat && s6.back && s6.back < 16 && s6.e >= 60, `worn out, a breather (${s6.seat >= 0 ? 'on the bench' : 'stood'}); back to work after ${s6.back} min at ${s6.e}%`);

// worked down to nothing, then a moment stood waiting (which gives a little back): still worn out, still a breather
const s6b = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 30;
  S.time = v.dayNo() * v.DAY_S + 140; const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.need = null; c.lunch = null; c.lunchI = undefined;
  c.st.thirst = 95; c.st.bladder = 95; c.st.needDay = v.dayNo(); c.stack.length = 0; c.st.worn = false; c.st.energy = .4; c.o.position.set(-6, 0, 2); c.path = null;
  c.state = 'toRack'; for (let i = 0; i < 4; i++) v.updateNeeds(c, .5); const worn = !!c.st.worn, e0 = c.st.energy;
  c.state = 'waiting'; v.updateNeeds(c, 1); const e1 = c.st.energy, due = v.breakDue(c); let went = false;
  for (let i = 0; i < 90 && !went; i++) { v.step(dt); went = c.state === 'toBreak' || c.state === 'break'; }
  let t = 0; while (t < 30 && (c.state === 'toBreak' || c.state === 'break')) { v.step(dt); t += dt; }
  return { worn, e0, e1:+e1.toFixed(2), due, went, after:!c.st.worn, e:Math.round(c.st.energy) }; });
check(s6b.worn && s6b.e0 === 0 && s6b.e1 > 0 && s6b.due && s6b.went && s6b.after && s6b.e >= 60, `worked down to nothing, a moment's wait gives ${s6b.e1}% back: still worn out, he takes his breather (${s6b.went}) and is back at ${s6b.e}%`);

// ---- 7. a whole day at Level 1 -------------------------------------------------------------------------------------------------
const s7 = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 20;
  const tick = () => { if (v.cardOpen) v.nextCard(); if (S.call) v.acceptCall(); if (S.order && !S.order.briefed) v.briefOrder(null); v.step(dt); };   // the owner takes every call and tells the operator
  for (const c of v.staffObj.values()) { c.need = null; c.o.visible = true; c.state = 'idle'; c.path = null; c.lunch = null; c.lunchI = undefined; c.teaSeen = false; c.st.teaDay = -1; }
  // on to the next morning: the clock waits at the whistle until the day has closed, so step through the knock-off and the night
  S.time = (v.dayNo() + 1) * v.DAY_S + 1; v.wcBy[0] = v.wcBy[1] = null; tick();
  if (v.dayMin() > 30) { const d0 = v.dayNo(); for (let g = 0; g < 40000 && !(v.dayNo() > d0 && v.dayMin() < 30); g++) tick(); }
  const day = v.dayNo(), m0 = Math.round(v.dayMin());
  const rec = new Map(); const crew = () => [...v.staffObj.values()].filter(v.hasNeeds); let tea = 0, lunchWC = 0, t = 0;
  for (const c of crew()) rec.set(c.st.id, { k:c.st.name + ' (' + c.st.role + ')', trips:0, away:0, kinds:[], maxNeed:0, cur:0, low:100 });
  while (t < 590 && v.dayNo() === day) { tick(); t += dt;
    for (const c of crew()) { const r = rec.get(c.st.id); if (!r) continue;
      if (!r.tired && v.dayMin() >= 285) { r.tired = true; r.e285 = Math.round(c.st.energy); c.st.energy = 30; }   // worn down by the morning: dinner gives some back
      r.low = Math.min(r.low, c.st.energy);
      if (c.need) { if (!r.cur) { r.trips++; r.kinds.push(c.need.kind + '@' + Math.round(v.dayMin())); if (v.lunchTime()) lunchWC++; } r.cur += dt; if (!v.lunchTime()) r.away += dt; r.maxNeed = Math.max(r.maxNeed, r.cur); }
      else r.cur = 0;
      if (c.lunch === 'eat' && c.st.teaDay === day && !c.teaSeen) { c.teaSeen = true; tea++; }
      if (c.lunch === 'eat' && r.preE == null && r.tired) { r.preE = r.lastE; r.postE = c.st.energy; r.eatAt = Math.round(v.dayMin()); } r.lastE = c.st.energy; } }
  return { rec:[...rec.values()].map(r => ({ k:r.k, trips:r.trips, away:+(r.away / 540 * 100).toFixed(1), kinds:r.kinds, max:+r.maxNeed.toFixed(1), low:Math.round(r.low), e285:r.e285,
    dinner:r.preE == null ? null : Math.round(r.postE - r.preE), eatAt:r.eatAt })), tea, lunchWC, n:crew().length, day:v.welToday(), from:m0, ran:Math.round(t) }; });
const away = s7.rec.map(r => r.away), avg = away.reduce((a, x) => a + x, 0) / away.length;
check(s7.rec.every(r => r.trips >= 1 && r.trips <= 4), `a day at Level 1: everyone goes (trips ${s7.rec.map(r => `${r.k} ${r.trips}: ${r.kinds.join(' ')}`).join('; ')})`);
check(avg < 9 && Math.max(...away) < 13, `the trips cost ${avg.toFixed(1)}% of the working day on average (most ${Math.max(...away)}%)`);
check(s7.rec.every(r => r.max < 40), `nobody stuck on a trip (longest ${Math.max(...s7.rec.map(r => r.max))} min)`);
check(s7.tea === s7.n, `tea with dinner for all ${s7.n} (${s7.tea}); WC trips from the mess ${s7.lunchWC}; the day: ${s7.day}`);
check(s7.rec.every(r => r.dinner != null && r.dinner >= 30), `worn down to 30% by dinner, dinner gives energy back (${s7.rec.map(r => `${r.k} +${r.dinner} at ${r.eatAt}`).join(', ')})`);
console.log(`  the day from ${s7.from} min for ${s7.ran} min; energy at 285 min: ` + s7.rec.map(r => `${r.k} ${r.e285}%`).join(', ') + '; lows ' + s7.rec.map(r => `${r.low}%`).join(', '));

// ---- Level 2: more hands ---------------------------------------------------------------------------------------------------
const nL2 = await p.ev(async () => { const v = window.__iv, S = v.S; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true;
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startMillBuild(false); v.finishMill(false);
  v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.hold = true; while (v.cardOpen) v.nextCard(); return [...v.staffObj.values()].filter(v.hasNeeds).length; });
check(nL2 >= 3 && await p.ev(() => !!window.__iv.M.wcBlock), `Level 2: the lean-to still there; ${nL2} of the crew with needs`);

// ---- 4. a queue at the GENTS ---------------------------------------------------------------------------------------------
const s4 = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 30;
  S.time = v.dayNo() * v.DAY_S + 120; for (const c of v.staffObj.values()) { c.need = null; c.o.visible = true; } v.wcBy[0] = v.wcBy[1] = null;
  while (v.cardOpen) v.nextCard();
  const men = [...v.staffObj.values()].filter(v.hasNeeds).slice(0, 3); men.forEach((c, i) => { c.st.name = ['Walt', 'Ted', 'Bert'][i]; c.o.position.set(-1 + i * .8, 0, 3); c.state = 'idle'; c.path = null; c.stack.length = 0;
    c.st.bladder = 15; c.st.thirst = 95; c.st.needDay = v.dayNo(); c.needCD = 0; v.startNeed(c, 'wc'); });
  let t = 0, maxQ = 0, both = false, inside = 0, spots = new Set(); const done = new Map();
  while (t < 200 && men.some(c => c.need)) { if (v.cardOpen) v.nextCard(); v.step(dt); t += dt;
    const q = men.filter(c => c.need && c.need.kind === 'wc' && c.need.stage === 'qwait'); maxQ = Math.max(maxQ, q.length);
    for (const c of q) spots.add(c.need.q); const ins = men.filter(c => c.need && c.need.kind === 'wc' && ['open', 'inside', 'out'].includes(c.need.stage)).length; inside = Math.max(inside, ins);
    if (q.length >= 2 && q.every(c => Math.abs(c.o.position.x + 13.45) < .3)) both = true;
    for (const c of men) if (!c.need && !done.has(c)) done.set(c, +t.toFixed(0)); }
  return { maxQ, both, inside, spots:[...spots], done:[...done.values()], left:men.filter(c => c.need).length }; });
check(s4.inside === 1 && s4.maxQ >= 2 && s4.both, `three men at once: one in at a time, ${s4.maxQ} waiting along the fence (queue places ${s4.spots.join(', ')})`);
check(s4.left === 0 && s4.done.length === 3, `all three through in turn (done at ${s4.done.join(', ')} min)`);

// ---- 8. HD off and back; the office and the cards; pictures ----------------------------------------------------------------
const s8 = await p.ev(async () => { const v = window.__iv, M = v.M, S = v.S; const look = () => ({ hd:v.isHD(M.wcBlock), doors:(M.wcDoors || []).filter(Boolean).length,
    plates:(M.wcDoors || []).filter(Boolean).map(d => d.children.filter(x => x.isMesh && x.geometry.type === 'PlaneGeometry').length), lamp:!!M.wcLamp, n:v.scene.getObjectsByProperty ? 0 : 0, cols:['wc', 'wcSink', 'wcPipe'].filter(k => v.COL.has(k)).length });
  S.hd = false; await v.hdSwitch(); const off = look(); const blocks = []; v.scene.traverse(o => { if (o.name === 'fac_wc_leanto' || o.name === 'wc_hd') blocks.push(o.name); });
  S.hd = true; await v.hdSwitch(); const on = look(); v.scene.traverse(o => { if (o.name === 'fac_wc_leanto' || o.name === 'wc_hd') blocks.push('then ' + o.name); });
  return { off, on, blocks }; });
check(!s8.off.hd && s8.off.doors === 2 && s8.off.plates.every(n => n === 2) && s8.off.lamp && s8.off.cols === 3, `HD off: the simpler lean-to with its doors, plates (${s8.off.plates}), lamp and colliders`);
check(s8.on.hd && s8.on.doors === 2 && s8.on.plates.every(n => n === 2), `HD back on: the HD lean-to again (${s8.blocks.join(', ')})`);
const s9 = await p.ev(() => { const v = window.__iv, S = v.S; const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.st.energy = 30; c.st.thirst = 40; c.st.bladder = 20;
  const card = v.cardHtml({ type:'staff', c }), wc = v.cardHtml({ type:'machine', id:'wc' });
  v.openOffice('staff'); const off = document.querySelector('#office') ? document.querySelector('#office').innerHTML : document.body.innerHTML; v.closeOffice();
  return { card, wc, bars:(off.match(/mini (energy|water|wc|low)/g) || []).length, note:/The WCs: GENTS and LADIES/.test(off), cleaner:/Cleaner/.test(off), water:/Drinking water<\/b><small>Cooler/.test(off) }; });
check(/Energy/.test(s9.card) && /Tired: slower/.test(s9.card) && /Could do with a drink/.test(s9.card) && /Needs to go/.test(s9.card), 'a staff card: Energy "Tired: slower", Thirst "Could do with a drink", Toilet "Needs to go"');
check(/The works WCs/.test(s9.wc) && /Gents/.test(s9.wc) && /Ladies/.test(s9.wc) && /Drinking water/.test(s9.wc), 'the WCs\' card: Gents, Ladies, the tap, today\'s count');
check(s9.bars >= 6 && s9.note && !s9.cleaner && !s9.water, `the office: everyone's energy, thirst and toilet bars (${s9.bars}), the WCs' note; no cleaner, no water bottles`);

// pictures: the GENTS door open with a man at it, a drink at the tap, the queue
const doorStage = await p.ev(() => { const v = window.__iv, S = v.S, dt = 1 / 30; S.time = v.dayNo() * v.DAY_S + 150;
  const crew = [...v.staffObj.values()]; crew.forEach((c, i) => { c.need = null; c.o.visible = true; c.state = 'idle'; c.path = null; c.o.position.set(-1 + i * .7, 0, 3); c.st.needDay = v.dayNo(); c.needCD = 0; c.st.thirst = 95; c.st.bladder = 95; });
  v.wcBy[0] = v.wcBy[1] = null; crew[0].st.name = 'Walt'; crew[1].st.name = 'Ted'; crew[2].st.name = 'Bert'; crew[0].st.bladder = 10; crew[1].st.bladder = 12; crew[2].st.thirst = 10;
  v.startNeed(crew[0], 'wc'); v.startNeed(crew[1], 'wc'); v.startNeed(crew[2], 'drink');
  for (let t = 0; t < 60 && !(crew[0].need && crew[0].need.stage === 'open'); t += dt) { if (v.cardOpen) v.nextCard(); v.step(dt); } for (let i = 0; i < 12; i++) v.step(dt); const c = crew[0]; return [c.need && c.need.stage, c.st.role, c.o.position.x.toFixed(2), c.o.position.z.toFixed(2), c.o.visible, v.staffObj.get(c.st.id) === c].join(' '); });
console.log('  picture: the GENTS door at stage ' + doorStage);
await shot('wc_door.png', [-13.2, -8.6], [-1.0, 3.4, 3.6], 1.0);
await p.ev(() => { const v = window.__iv, dt = 1 / 30; const c = [...v.staffObj.values()][2]; for (let t = 0; t < 30 && !(c.need && c.need.stage === 'drink'); t += dt) v.step(dt); for (let i = 0; i < 10; i++) v.step(dt); });
await shot('wc_tap.png', [-12.6, -7.4], [-1.1, 3.0, 3.4], 1.0);
// the game's own view of the alley (its camera, 46 degrees down from 50 m, centred by the lean-to)
const gv = await p.ev(() => { const v = window.__iv, cam = v.cam.clone(), el = 46 * Math.PI / 180, x = -11.5, z = -7.5; cam.position.set(x, Math.sin(el) * 50, z + Math.cos(el) * 50); cam.lookAt(x, 0, z); cam.updateProjectionMatrix();
  v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); });
fs.writeFileSync(path.join(outDir, 'wc_game.png'), Buffer.from(gv.split(',')[1], 'base64'));
check(p.errs.length === 0, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

await b.close();
console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
