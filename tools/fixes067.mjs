// Build 0.58: the player's 13 reports (screenshots and two videos from Levels 1-8).
//  1. Level 1: the owner cannot run, feed or mend a machine with the trolley in his hands (bug 1); the trolley is solid: up
//     the dock's back ramp and pushed at its side rail, then into the lamp post at the ramp's foot, it never goes into either
//     (bugs 2 and 6); the crate machine's sawdust heap is gone from the operator's spot (bug 4); grandad's car parked in the
//     snow has its lamps off, a lorry driving in has them on (bug 8); a coil used up in mid-air never lands again as a ghost
//     (bug 12).
//  2. Level 4: the forklift's lanes at the dock (the ramp's head and the deck where it turns, the toe where it lines up): a
//     spot beside somebody is stepped out of them; the supervisor stood at the ramp head steps aside and the forklift gets
//     up onto the deck (bug 5).
//  3. Level 5, Ada's plot unsold: Ada and Vera come and go through her back gate, never against her fence (the watchdog); a
//     spot beside somebody on the works zebra is never out on Mill Road (the watchdog); Bolt comes back from the pine on the
//     far verge by the zebra; walkers on the pavement reach the works wicket from anywhere along it (bug 13). No errors.
//   node tools/fixes067.mjs <url of game/index.html> [outDir]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f67'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:1800000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:1 });
  await p.setRequestInterception(true);
  p.on('request', r => { const x = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (x.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', x.slice(pre.length))) });
    if (x.includes('fonts.g') || x.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
  p.ev = (f, a) => p.evaluate(f, a);
  await p.goto(url, { waitUntil:'domcontentloaded', timeout:300000 });
  await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
  await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); for (const [id] of v.folk) S.met[id] = true; v.hold = true; });
  return p;
}
// skip ahead the way the level tests do (Level 4, or Level 5 with Ada's plot bought or not)
const toLevel = (p, n, shop) => p.ev(async ([n, shop]) => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice();
  if (n >= 5) { S.plots.road = { st:3 }; v.finishPlot('road', false); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice();
    while (v.cardOpen) v.nextCard(); v.closeOffice(); S.l5.wing = 2; v.finishWing(false); v.placeFolk(); v.closeOffice(); while (v.cardOpen) v.nextCard();
    if (shop) { S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.closeOffice(); v.startMill2Build(false); v.finishMill2(false); v.closeOffice(); } }
  while (v.cardOpen) v.nextCard(); v.hold = true; S.evNext = 1e9; }, [n, shop]);

// ---- 1. Level 1 -----------------------------------------------------------------------------------------------------------
{ const p = await page();
  const r1 = await p.ev(() => { const v = window.__iv, o = v.owner; for (let i = 0; i < 20; i++) v.step(.05);
    o.o.position.set(v.P.op[0], 0, v.P.op[1]); v.takeCart(o, v.carts[0]); const withCart = v.handOn(null, v.P.op, 'saw'), free1 = v.handsFree(o);
    v.parkCart(o, 0); const without = v.handOn(null, v.P.op, 'saw'); return { withCart:withCart === o, free1, without:without === o }; });
  check(!r1.withCart && !r1.free1 && r1.without, `the owner runs the crate machine only with both hands free (with the trolley: ${r1.withCart ? 'runs it' : 'no'}; without: ${r1.without ? 'runs it' : 'no'})`);
  // the trolley up the back ramp of the dock, then pushed against the ramp's side rail
  const r2 = await p.ev(() => { const v = window.__iv, o = v.owner, R = v.LDOCK.ramp, zc = (R[1] + R[3]) / 2, dt = .02; v.takeCart(o, v.carts[0]);
    o.o.position.set(R[0] - 1.4, 0, zc); o.faceNow(Math.PI / 2); v.keys.clear(); v.keys.add('d'); let worst = 0, t = 0, maxX = -99, out = 0;
    const pts = () => { const p = o.o.position, r = o.o.rotation.y, sn = Math.sin(r), cs = Math.cos(r); return v.CART_PTS.map(([lx, lz]) => [p.x + lx * cs + lz * sn, p.z - lx * sn + lz * cs]); };
    while (t < 3.2) { v.step(dt); t += dt; worst = Math.max(worst, v.cartPen(o, false)); maxX = Math.max(maxX, o.o.position.x); }
    v.keys.add('s'); while (t < 5.2) { v.step(dt); t += dt; worst = Math.max(worst, v.cartPen(o, false)); for (const [x, z] of pts()) if (x > R[0] + .3 && x < R[2] && (z > R[3] - .05 || z < R[1] + .05)) out++; }
    v.keys.clear(); return { worst:+worst.toFixed(3), climbed:+(maxX - R[0]).toFixed(2), y:+o.o.position.y.toFixed(2), out }; });
  check(r2.climbed > 1.5 && r2.worst <= .03 && r2.out === 0, `up the dock's back ramp with the trolley (${r2.climbed} m up it, ${r2.y} m high) and pushed at its side rail: the trolley never goes into it (deepest ${r2.worst} m, ${r2.out} wheel points off the ramp)`);
  // the lamp post at the ramp's foot (the player's picture): the trolley stops at it, it never passes through
  const r3 = await p.ev(() => { const v = window.__iv, o = v.owner, R = v.LDOCK.ramp, dt = .02; let post = null, pd = 1e9;
    for (const [k, c] of v.COL) { const w = c[2] - c[0], d = c[3] - c[1], cx = (c[0] + c[2]) / 2, cz = (c[1] + c[3]) / 2, dd = Math.hypot(cx - R[0], cz - R[3]);
      if (w < .5 && d < .5 && dd < 3.5 && dd < pd && !/^cartBay/.test(k)) { pd = dd; post = [k, c]; } }
    if (!post) return { none:true }; const [k, c] = post, cx = (c[0] + c[2]) / 2, cz = (c[1] + c[3]) / 2;
    const res = []; for (const [sx, sz, key] of [[-1.6, 0, 'd'], [1.6, 0, 'a'], [0, -1.6, 's'], [0, 1.6, 'w']]) {
      v.parkCart(o, 0); o.o.position.set(cx + sx, 0, cz + sz); if (v.wallAt(cx + sx, cz + sz)) continue; v.takeCart(o, v.carts[0]); o.faceNow(Math.atan2(-sx, -sz)); v.keys.clear(); v.keys.add(key);
      let worst = 0, t = 0, near = 9; while (t < 2.4) { v.step(dt); t += dt; worst = Math.max(worst, v.cartPen(o, false));
        const p = o.o.position, r = o.o.rotation.y, sn = Math.sin(r), cs = Math.cos(r); for (const [lx, lz] of v.CART_PTS) { const qx = p.x + lx * cs + lz * sn, qz = p.z - lx * sn + lz * cs; near = Math.min(near, Math.hypot(qx - Math.max(c[0], Math.min(c[2], qx)), qz - Math.max(c[1], Math.min(c[3], qz)))); } }
      res.push([key, +worst.toFixed(3), +near.toFixed(2)]); }
    v.keys.clear(); v.parkCart(o, 0); return { k, at:[+cx.toFixed(2), +cz.toFixed(2)], res }; });
  check(!r3.none && r3.res.length >= 2 && r3.res.every(([, w, n]) => w <= .03 && n >= v_CART_R() - .03), `the lamp post at the ramp's foot (${r3.k} at ${r3.at}): pushed at from ${r3.res ? r3.res.length : 0} sides, the trolley stops at it (${JSON.stringify(r3.res)})`);
  function v_CART_R(){ return .2; }
  const r4 = await p.ev(() => { const v = window.__iv; for (let i = 0; i < 10; i++) v.step(.05); let n = 0, shown = 0; v.scene.traverse(o => { if (o.name === 'x4_heap') { n++; if (o.visible) shown++; } }); return { n, shown, hd:v.hdOn() }; });
  check(r4.shown === 0, `no sawdust heap on the crate machine's operator spot (${r4.n} heap node(s), ${r4.shown} shown, HD ${r4.hd})`);
  const r5 = await p.ev(() => { const v = window.__iv, M = v.M; v.setWx('snow'); for (let i = 0; i < 10; i++) v.step(.05);
    const car = M.car, hl = car && car.userData.hl, parked = { trip:!!v.trip, on:v.engineOn(car), lamps:!!(hl && hl.visible) };
    const st0 = v.truck.state; v.truck.state = 'arrive'; const lorry = v.engineOn(M.truck); v.truck.state = 'docked'; const docked = v.engineOn(M.truck); v.truck.state = st0; v.setWx('clear'); return { parked, lorry, docked }; });
  check(!r5.parked.trip && !r5.parked.on && !r5.parked.lamps && r5.lorry && !r5.docked, `snow: grandad's car parked empty has its lamps off (${JSON.stringify(r5.parked)}); a lorry's lamps are on driving in, off stood at the bay`);
  const r6 = await p.ev(() => { const v = window.__iv, T = v.THREE, m = new T.Mesh(new T.BoxGeometry(.3, .3, .3)), to = new T.Group();   // a coil's stand-in (its model loads with Level 2) v.scene.add(to); m.position.set(0, 0, 0); v.scene.add(m);
    v.fly(m, to, new T.Vector3(1, 0, 1), .4); for (let i = 0; i < 3; i++) v.step(.05); m.removeFromParent(); for (let i = 0; i < 20; i++) v.step(.05);
    const ghost = m.parent !== null, left = v.flights().some(f => f.obj === m); to.removeFromParent(); return { ghost, left }; });
  check(!r6.ghost && !r6.left, `a coil used up in mid-air never lands as a ghost (${JSON.stringify(r6)})`);
  check(p.errs.length === 0, 'Level 1: no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
  await p.close(); }

// ---- 2. Level 4: the forklift's lanes at the dock ------------------------------------------------------------------------
{ const p = await page(); await toLevel(p, 4);
  const s = await p.ev(() => { const v = window.__iv, S = v.S; v.owner.o.position.set(v.P.deskRing[0], 0, v.P.deskRing[1]);
    v.hire('forklift'); v.hire('loader'); v.closeOffice(); S.store = 30;
    const l = S.staff.find(s => s.role === 'operator' && (s.mach || 'saw') === 'saw'); l.lv = 5; S.cash += 1000; v.promote(l.id); v.hire('operator'); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const st of S.staff) st.posted = true;
    for (let i = 0; i < 1200; i++) { v.step(.05); while (v.cardOpen) v.nextCard(); const d = [...v.staffObj.values()].find(c => c.st.role === 'forklift'); if (d && d.seated) break; }
    const lanes = v.forkLanes(), inL = (x, z) => lanes.some(([x0, z0, x1, z1]) => x > x0 && x < x1 && z > z0 && z < z1);
    const tries = [[15.1, 5.2], [15.0, 6.3], [15.8, 5.6], [15.0, 1.2], [14.6, .8]].map(q => v.freeSpot(...q)), sign = [v.P.drop[0] - .1, v.P.drop[1] + 1.05];
    return { lanes:lanes.length, out:tries.every(q => !inL(...q)), tries:tries.map(q => q.map(x => +x.toFixed(2))), signOut:!inL(...sign) }; });
  check(s.lanes >= 2 && s.out && s.signOut, `a spot beside somebody is stepped out of the forklift's lanes at the dock (${s.lanes} lanes; ${JSON.stringify(s.tries)}), and the supervisor signs by the lorry's side, not at the ramp head`);
  const r = await p.ev(() => { const v = window.__iv, c = v.supervisor(); c.o.position.set(15.1, 0, 5.2); c.path = null; c.state = 'check'; c.wait = 60; c.tgt = { type:'idle', id:-99, at:[15.1, 5.2] };
    v.fork.wait = 0; v.forkRoute(v.P.forkDock, 'toHold'); let t = 0, got = -1, aside = false;
    for (let i = 0; i < 1400 && got < 0; i++) { v.step(.05); while (v.cardOpen) v.nextCard(); t += .05; if (c.aside) aside = true; const q = v.fork.o.position; if (Math.hypot(q.x - v.P.forkDock[0], q.z - v.P.forkDock[1]) < .1) got = t; }
    return { got:+got.toFixed(1), aside }; });
  check(r.got > 0 && r.aside, `the supervisor stood at the ramp head steps aside and the forklift drives up onto the deck (${r.got} s from its bay)`);
  check(p.errs.length === 0, 'Level 4: no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
  await p.close(); }

// ---- 3. Level 5, Ada's plot unsold ----------------------------------------------------------------------------------------
{ const p = await page(); await toLevel(p, 5, false);
  const r = await p.ev(() => { const v = window.__iv, S = v.S; for (let i = 0; i < 100; i++) { v.step(.05); while (v.cardOpen) v.nextCard(); }
    const seen = { ada:!!v.folk.get('ada'), vera:!!v.folk.get('vera') }; S.time = Math.ceil(S.time / v.DAY_S) * v.DAY_S - 2; let hit = null, home = 0, back = 0, t = 0;
    for (; t < 200; t += .05) { v.step(.05); while (v.cardOpen) v.nextCard(); S.call = null;
      for (const id of ['ada', 'vera']) { const c = v.folk.get(id); if (!c) continue; if (c.o.visible) { const w = v.wallAt(c.o.position.x, c.o.position.z); if (w) hit = `${id} in ${w}`; }
        if (c.nb && c.nb.st === 'home') home |= id === 'ada' ? 1 : 2; if (home === 3 && c.nb && c.nb.st === 'post') back |= id === 'ada' ? 1 : 2; }
      if (back === 3) break; }
    return { seen, hit, home, back, t:+t.toFixed(1) }; });
  check(r.seen.ada && r.seen.vera && !r.hit && r.home === 3 && r.back === 3, `Ada and Vera go home through her back gate at the whistle and are back at her plot next morning, never in her fence (${JSON.stringify(r)})`);
  const z = await p.ev(() => { const v = window.__iv, onRoad = ([x, z]) => z > 14.05 && z < 18.35 && !(x > 4.15 && x < 5.85) && !(x > 13.65 && x < 15.25); const q = [[15.8, 17.5], [15.7, 16.0], [9.0, 16.2], [-3, 15.0]].map(a => v.freeSpot(...a));
    return { q:q.map(a => a.map(x => +x.toFixed(2))), bad:q.filter(onRoad).length }; });
  check(z.bad === 0, `a spot beside somebody on the works zebra is never out on Mill Road (${JSON.stringify(z.q)})`);
  const bo = await p.ev(() => { const v = window.__iv, S = v.S, B = v.bolt; S.bolt = S.bolt || {}; S.bolt.joined = true; const o = v.owner.o; o.position.set(-9, 0, -8.45); const res = [];
    for (const [x, z] of [[-6.8, 21.3], [-6, 22.0], [-3, 13.7]]) { B.o.position.set(x, 0, z); B.path = null; B.mode = 'follow'; B.trail = []; B.goal = null; let t = 0;
      for (; t < 40; t += .05) { while (v.cardOpen) v.nextCard(); S.call = null; v.step(.05); if (Math.hypot(B.o.position.x - o.position.x, B.o.position.z - o.position.z) < 2.5) break; } res.push(+t.toFixed(1)); }
    return res; });
  check(bo.every(t => t < 40), `Bolt comes back from the pine on the far verge and the pavement to the owner in the office (${bo.join(', ')} s)`);
  const pv = await p.ev(() => { const v = window.__iv, S = v.S, res = []; const c = v.makeChar('worker', 0, 0); c.st = { id:-77, name:'Walker', role:'walkin', lv:1, energy:100, focus:100 };
    for (const x of [-14, -8, -3, 2, 8, 12, 18, 24]) for (const zz of [13.05, 13.8]) { c.o.position.set(x, 0, zz); v.goTo(c, ...v.P.frontIn); let t = 0; for (; t < 60; t += .05) { if (v.walk(c, .05)) break; } res.push([x, zz, +t.toFixed(1), Math.hypot(c.o.position.x - v.P.frontIn[0], c.o.position.z - v.P.frontIn[1]) < .3]); }
    c.o.removeFromParent(); return res; });
  check(pv.every(q => q[3]), `a walker anywhere along the north pavement reaches the works wicket (${pv.filter(q => !q[3]).length} of ${pv.length} did not)`);
  check(p.errs.length === 0, 'Level 5: no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
  await p.close(); }

await b.close();
console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
