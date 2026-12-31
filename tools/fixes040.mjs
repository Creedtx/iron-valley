// build 0.40: the Level 4 forklift is bought at its bay (never just there), people never walk through a forklift, and the
// 1973 ice-cream van: parked on the far verge, the owner walks out of the gate to its hatch, pays, carries the tray back,
// and the crew get a cornet each as he comes in. Pictures of the van for the look.
//   node tools/fixes040.mjs <url> <outDir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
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
const shotAt = async (name, at, eye) => { const url = await ev(([at, eye]) => { const v = window.__iv, T = v.THREE; const cam = new T.PerspectiveCamera(36, 900 / 1100, .05, 300); cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], eye[3] || 0, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye]);
  fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(url.split(',')[1], 'base64')); };
// Levels 1-3 quickly; the scrapyard bought, the forklift not
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 40000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.evNext = 1e9; v.applyRestore('yard', false); S.levelUp = true;
  await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard();
  v.hold = true; v.step(.02); });
// 1. no forklift until it is bought
const f0 = await ev(() => { const v = window.__iv, S = v.S; return { owned:v.forkOwned, vis:!!(v.fork.o && v.fork.o.visible), cap:v.capOf('forklift'), pad:v.visiblePads().map(p => p.id).includes('fork'), hint:(() => { v.updateGuide && v.updateGuide(); return v.guideShown; })() }; });
check(!f0.owned && !f0.vis && f0.cap === 0 && f0.pad, `Level 4 starts with no forklift, no driver to hire, and its pad in the forklift yard (${JSON.stringify(f0)})`);
const f1 = await ev(() => { const v = window.__iv, S = v.S; const pad = v.PADS.find(p => p.id === 'fork'); S.cash = 20000; v.owner.o.position.set(pad.at[0], 0, pad.at[1]); v.owner.stepTo = null; v.owner.autoPath = null; let i = 0;
  for (; i < 2000 && !S.lv4.forkBought; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); }
  let seen = -1; for (let j = 0; j < 3000; j++) { if (v.cardOpen) v.nextCard(); v.step(.05); if (v.fork.o && v.fork.o.visible && S.lv4.forkIn) { seen = j; break; } }
  return { bought:!!S.lv4.forkBought, steps:i, cap:v.capOf('forklift'), seen, cash:S.cash }; });
check(f1.bought && f1.cap === 1 && f1.seen >= 0, `paid for at its bay: bought, a driver can be hired, and it comes off the low-loader (${JSON.stringify(f1)})`);
// 2. a parked forklift is solid: walkers go round it, the owner cannot walk into it
const f2 = await ev(() => { const v = window.__iv, S = v.S, f = v.fork; for (let i = 0; i < 40; i++) v.step(.05);
  const inside = (q, pad = 0) => { const [lx, lz] = v.forkLocal(f, q.x, q.z); return lx > -.98 - pad && lx < 1.72 + pad && lz > -.62 - pad && lz < .62 + pad; };
  const fx = f.o.position.x, fz = f.o.position.z, a = f.o.rotation.y, c = Math.cos(a), s = Math.sin(a);
  // a line through the middle of the forklift, across it: 3 m either side
  const A = [fx - 3 * s, fz - 3 * c], B = [fx + 3 * s, fz + 3 * c];
  const w = [...v.staffObj.values()].find(c => c.st.role === 'loader'); w.state = 'idle'; w.job = null; w.o.position.set(A[0], 0, A[1]); v.goTo(w, B[0], B[1]); w.state = 'test';
  let worst = 0, inN = 0, arrived = false; for (let i = 0; i < 600; i++) { const d = v.walk(w, .05); v.step(.0001); if (inside(w.o.position, -.02)) inN++; if (d) { arrived = true; break; } }
  // the owner pushing straight at its side for three seconds
  const o = v.owner; o.o.position.set(A[0], 0, A[1]); o.stepTo = null; o.autoPath = null; const dir = [B[0] - A[0], B[1] - A[1]], L = Math.hypot(...dir); let oin = 0;
  for (let i = 0; i < 60; i++) { o.o.position.x += dir[0] / L * .1; o.o.position.z += dir[1] / L * .1; v.collide && v.collide(o.o.position); v.step(.05); if (inside(o.o.position, -.02)) oin++; }
  return { inN, arrived, oin, still:[...v.FORK_STILL.values()].map(w => !!w.box), at:[+fx.toFixed(2), +fz.toFixed(2)] }; });
check(f2.inN === 0 && f2.oin === 0, `a parked forklift is solid: a loader walked round it and the owner could not push into it (${JSON.stringify(f2)})`);
// 3. a driven forklift never has anybody inside it
const f3 = await ev(() => { const v = window.__iv, S = v.S, f = v.fork; v.hire('forklift'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.store = 40;
  const inside = (q) => { const [lx, lz] = v.forkLocal(f, q.x, q.z); return lx > -.96 && lx < 1.7 && lz > -.6 && lz < .6; }; let bad = 0, moved = 0, last = null, who = '';
  for (let i = 0; i < 2400; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); if (last) moved += Math.hypot(f.o.position.x - last[0], f.o.position.z - last[1]); last = [f.o.position.x, f.o.position.z];
    for (const c of [...v.staffObj.values(), v.owner]) { if (!c.o.visible || c.seated || c.state === 'toFork') continue; if (inside(c.o.position)) { bad++; who = c.st ? c.st.name + ':' + c.state : 'owner'; } } }
  return { bad, who, moved:+moved.toFixed(1) }; });
check(f3.moved > 5 && f3.bad === 0, `while the forklift works, nobody is ever inside its outline (${JSON.stringify(f3)})`);
// 4. the ice-cream van
await ev(() => { const v = window.__iv, S = v.S; S.time = v.dayNo() * v.DAY_S + 200; v.setWx('clear'); v.iceCreamVan(); });
const van = await ev(() => { const v = window.__iv; let parked = -1; for (let i = 0; i < 600; i++) { v.step(.05); if (v.M.iceVan && v.M.iceVan.userData.st === 'parked') { parked = i; break; } }
  const V = v.M.iceVan; return { parked, vis:!!V && V.visible, at:V && V.position.toArray().map(n => +n.toFixed(2)), rot:V && +V.rotation.y.toFixed(3), col:v.COLKEYS().includes('iceVan'), hint:v.iceHint() && v.iceHint().t, line:(v.objective() || {}).t || '' }; });
check(van.parked > 0 && van.vis && van.col && Math.abs(van.at[0] - .6) < .05 && van.rot === 3.142 && !van.hint && !/ice|hatch/i.test(van.line), `the van drives in and parks square on the far verge, solid; it is a treat, so the guide does not call the owner to it (0.86) (${JSON.stringify(van)})`);
await shotAt('van_kerb', [.9, 19.6], [2.6, 2.4, 5.4, 1.4]);
await shotAt('van_front', [.6, 19.4], [-5.4, 2.2, 2.4, 1.2]);
await shotAt('van_road', [.6, 19.4], [1.8, 3.2, -6.0, 1.2]);
await shotAt('van_rear', [.6, 19.4], [6.2, 2.4, 2.6, 1.4]);
// the owner walks there with the keys: out of the gate, over the road, round the van to the hatch
const walkTo = (pts, secs) => ev(([pts, secs]) => { const v = window.__iv, o = v.owner.o, K = v.keys; v.owner.stepTo = null; v.owner.autoPath = null; let k = 0, t = 0, track = [], outFence = 0;
  for (; t < secs && k < pts.length; t += .05) { const [tx, tz] = pts[k], dx = tx - o.position.x, dz = tz - o.position.z; K.clear(); if (Math.abs(dx) > .12) K.add(dx > 0 ? 'd' : 'a'); if (Math.abs(dz) > .12) K.add(dz > 0 ? 's' : 'w');
    if (!K.size) { k++; continue; } if (v.cardOpen) v.nextCard(); v.step(.05); track.push([+o.position.x.toFixed(2), +o.position.z.toFixed(2)]); if (v.wallAt && v.wallAt(o.position.x, o.position.z)) outFence++; }
  K.clear(); for (let i = 0; i < 30; i++) v.step(.05); return { reached:k >= pts.length, at:[+o.position.x.toFixed(2), +o.position.z.toFixed(2)], t:+t.toFixed(1), inWall:outFence, last:track.slice(-3) }; }, [pts, secs]);
await ev(() => { const v = window.__iv; v.owner.o.position.set(5.0, 0, 10.6); v.S.cash = Math.max(v.S.cash, 200); });
const w1 = await walkTo([[5.0, 12.0], [5.0, 15.0], [5.0, 18.6], [5.0, 21.05], [1.15, 21.05]], 40);
const buy = await ev(() => { const v = window.__iv, S = v.S; for (let i = 0; i < 60 && !S.day.ice.bought; i++) v.step(.05); return { bought:S.day.ice.bought, tray:!!S.day.ice.tray, held:!!v.owner.iceTray, k:v.feedK ? 1 : 1 }; });
check(w1.reached && w1.inWall === 0 && buy.bought && buy.tray && buy.held, `the owner walks out of the gate, over the road and round to the hatch, pays, and has the tray (${JSON.stringify([w1, buy])})`);
await shotAt('van_buy', [1.15, 20.6], [2.2, 2.6, 4.2, 1.2]);
// he can not wander off down the road, and not into the van
const roam = await walkTo([[12, 19.5]], 6), roam2 = await walkTo([[1.0, 19.4]], 4);
const box = await ev(() => window.__iv.iceBox()), inBox = q => q[0] > box[0] && q[0] < box[2] && q[1] > box[1] && q[1] < box[3];
check(roam.at[0] <= 6.65 && !inBox(roam2.at) && roam2.at[0] >= box[2] + .2, `the far verge ends at the gate's crossing and the van is solid (${JSON.stringify([roam.at, roam2.at, box])})`);
await walkTo([[5.0, 21.0]], 10);
const w2 = await walkTo([[5.0, 18.0], [5.0, 13.0], [5.0, 11.2]], 30);
// 0.68: the tray stays in his hands and he serves them: everybody gets his from the owner, those at their machines when he stops beside them
const hand = await ev(() => { const v = window.__iv, S = v.S, ic = S.day.ice, o = v.owner.o; for (const c of v.staffObj.values()) if (c.state === 'test') { while (c.stack.length) c.stack.pop().removeFromParent(); c.carryType = null; c.state = 'idle'; }   /* a man an earlier check stood still with a load */ for (let i = 0; i < 20; i++) v.step(.05); const atGate = !!v.owner.iceTray; let t = 0;
  for (; t < 120 && ic.tray; t += .05) { if (v.cardOpen) v.nextCard(); const h = v.iceHint(); if (h && h.at && Math.round(t * 20) % 60 === 0) { let b = null, bd = 1e9; for (let a = 0; a < 12; a++) { const x = h.at[0] + Math.cos(a / 12 * 6.283) * 1.3, z = h.at[1] + Math.sin(a / 12 * 6.283) * 1.3, d = Math.hypot(x - o.position.x, z - o.position.z); if (v.kerbFree(x, z) && d < bd) { bd = d; b = [x, z]; } } if (b) o.position.set(b[0], 0, b[1]); } v.step(.05); }
  return { wait:ic.tray ? [...v.staffObj.values()].filter(c => !ic.got[c.st.id]).map(c => [c.st.role, c.state, c.stack.length, !!c.cart, c.need && c.need.stage, !!c.lunch, c.o.visible, [c.o.position.x.toFixed(1), c.o.position.z.toFixed(1)], [o.position.x.toFixed(1), o.position.z.toFixed(1)]]) : [], atGate, tray:!!ic.tray, held:!!v.owner.iceTray, served:Object.keys(ic.got).length, crew:v.staffObj.size, own:!!v.owner.cornet, t:Math.round(t) }; });
check(w2.reached && hand.atGate && !hand.tray && !hand.held && hand.served >= hand.crew && hand.own, `in through the gate with the tray and round with it: a cornet for each of the crew from the owner's hands, the last one his (${JSON.stringify([w2.at, hand])})`);
const gone = await ev(() => { const v = window.__iv; for (let i = 0; i < 1600; i++) { v.step(.05); if (v.S.day.ice.left) break; } return { left:!!v.S.day.ice.left, vis:v.M.iceVan.visible, col:v.COLKEYS().includes('iceVan') }; });
check(gone.left && !gone.vis && !gone.col, `the van pulls off the verge and drives away (${JSON.stringify(gone)})`);
const back = await walkTo([[5.0, 15.0]], 6);
check(back.at[1] <= 12.2, `back in the yard with the van paid for, the gate holds him in again (${JSON.stringify(back.at)})`);
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
