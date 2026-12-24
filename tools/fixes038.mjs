// Bible v2.0 gap audit (plans/gap_audit_v2.md): the cross-cutting items for Levels 1-8 on the approved map: the office block and the zebra across Mill Road, Ada's corner
// plot with the second pipe mill and dock 2, the white lorry, loaders carrying pipes up dock 2's ramp, two orders the same
// day, Friday's pay packets from cash and the weekly accounts, Gus's farewell, snow, a loan. Game time, then pictures.
//   node tools/gaps.mjs <url> <outDir>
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
const ev = (f, a) => p.evaluate(f, a), wait = ms => new Promise(r => setTimeout(r, ms));
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const run = (secs, cond) => ev(([secs, cond]) => { const v = window.__iv, S = v.S, f = cond ? new Function('v', 'S', 'return ' + cond) : null; v.hold = true; let t = 0;
  while (t < secs) { if (v.cardOpen && S.gus.party === 3 && !S.gus.gift) v.giveGift('clock'); if (v.cardOpen && !window.__keep) v.nextCard(); if (S.call) { if (S.call.dock === 2) v.acceptCall2(S.call), S.call = null; else v.acceptCall(); v.closeOffice(); } if (S.order && !S.order.briefed) v.briefOrder(null);
    if (!window.__nosign) { if (S.order && S.order.ready && v.truck.state === 'docked' && !v.trip) v.signOrder(v.owner); if (S.order2 && S.order2.ready && v.truckB.state === 'docked') v.signOrder2(v.owner); }
    if (S.store < 12 && !S.delivery) v.orderTimber(24); if (S.coils < 3 && !S.delivery) v.orderSteel(4); window.__each && window.__each(v); v.step(.05); t += .05; if (f && f(v, S)) break; }
  v.hold = false; return t; }, [secs, cond]);
// Levels 1-4 quickly, then Level 5
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 40000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.evNext = 1e9; v.applyRestore('yard', false); S.levelUp = true;
  await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard();
  v.owner.o.position.set(v.P.deskRing[0], 0, v.P.deskRing[1]); S.time = v.dayNo() * v.DAY_S + 20; });
// build 0.38 (Level 4 part): the ice-cream van seen and serving; the forklift parks and its driver goes home at the whistle
const shotAt = async (name, at, eye) => { const url = await ev(([at, eye]) => { const v = window.__iv, T = v.THREE; const cam = new T.PerspectiveCamera(36, 900 / 1100, .05, 300); cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], eye[3] || 0, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye]);
  fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(url.split(',')[1], 'base64')); };
await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); v.hold = true; v.step(.02); S.time = v.dayNo() * v.DAY_S + 200; v.setWx('clear'); v.iceCreamVan(); });   /* one step first: the day's record exists (it was there only when a live frame happened to fall in the setup) */
const van = await ev(() => { const v = window.__iv; let parked = -1; for (let i = 0; i < 400; i++) { v.step(.05); if (v.M.iceVan && v.M.iceVan.userData.st === 'parked') { parked = i; break; } } return { parked, vis:!!v.M.iceVan && v.M.iceVan.visible, at:v.M.iceVan && v.M.iceVan.position.toArray().map(n => +n.toFixed(1)) }; });
check(van.parked > 0 && van.vis, `the ice-cream van drives in and pulls onto the far verge (${JSON.stringify(van)})`);
await shotAt('ice_van', [8, 15.5], [0, 15, -9, 0]);
const buy = await ev(() => { const v = window.__iv, S = v.S; S.cash += 50; v.closeOffice(); v.owner.stepTo = null; v.owner.autoPath = null; let handed = -1, n = 0; for (let i = 0; i < 1200; i++) { if (v.cardOpen) v.nextCard(); if (!S.day.ice.bought) v.owner.o.position.set(v.ICE_AT[0], 0, v.ICE_AT[1]); else v.owner.o.position.set(5.0, 0, 11.4);   /* paid at the van's hatch, then back in through the gate with the tray */ v.step(.05); if (handed < 0 && [...v.staffObj.values()].some(c => c.cornet && c.cornet.up === 1)) { handed = i; n = [...v.staffObj.values()].filter(c => c.cornet).length; break; } }
  return { dbg:[v.owner.o.position.x.toFixed(2), v.owner.o.position.z.toFixed(2), v.ownerStill(), S.day.ice.t, v.M.iceVan.userData.st, S.day.ice.n === v.dayNo()], bought:S.day.ice.bought, handed, n, crew:v.staffObj.size, man:!!v.M.iceMan && v.M.iceMan.o.position.toArray().map(x => +x.toFixed(1)) }; });
check(buy.bought && buy.handed > 0 && buy.n >= 1, `paid at the van's hatch, the tray carried in through the gate, and the first of the crew has his cornet off it (${JSON.stringify(buy)})`);
const hand = await ev(() => { const v = window.__iv; return [...v.staffObj.values(), v.owner].filter(c => c && c.cornet).map(c => { const w = c.cornet.g.getWorldPosition(c.o.position.clone()); return { y:+w.y.toFixed(2), d:+Math.hypot(w.x - c.o.position.x, w.z - c.o.position.z).toFixed(2), name:c.st ? c.st.name : 'owner', at:[c.o.position.x, c.o.position.z] }; }); });
// each cornet is held (by the holder, off the ground: a man bent over his work holds it low), and a man standing holds it at hand height
check(hand.length > 0 && hand.every(h => h.d < .5 && h.y > .2 && h.y < 1.2) && hand.some(h => h.y > .45), `the cornet is in a hand (${JSON.stringify(hand)})`);
if (hand.length) await shotAt('ice_cornet', hand[0].at, [1.2, 1.2, 1.6, .7]);
const gone = await ev(() => { const v = window.__iv; for (let i = 0; i < 1600; i++) { v.step(.05); if (v.S.day.ice.left) break; } return { left:!!v.S.day.ice.left, vis:v.M.iceVan.visible }; });
check(gone.left && !gone.vis, 'the van man walks back and the van drives off');
// the forklift at the whistle: parks, the driver climbs down and goes home
const fk = await ev(() => { const v = window.__iv, S = v.S; S.lv4.forkIn = true; if (!v.staffOf('forklift').length) { v.hire('forklift'); v.closeOffice(); } for (const st of S.staff) st.posted = true; for (let i = 0; i < 1200 && !(v.staffOf('forklift')[0] || {}).seated; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); }
  const drv = v.staffOf('forklift')[0]; const seated0 = !!(drv && drv.seated); S.time = v.dayNo() * v.DAY_S + 597; let parked = false, gone = false, moved = 0, lastP = null;
  for (let i = 0; i < 3000; i++) { if (v.cardOpen) { const B = document.getElementById('storyBody'); const bt = B && (B.querySelector('[data-pick="none"]') || B.querySelector('[data-next]') || B.querySelector('button')); if (bt) bt.click(); else v.nextCard(); } v.step(.05); if (S.day && S.day.closing) { if (v.fork.state === 'park') parked = true; if (lastP && parked) moved += Math.hypot(v.fork.o.position.x - lastP[0], v.fork.o.position.z - lastP[1]); lastP = [v.fork.o.position.x, v.fork.o.position.z]; if (drv && (drv.gone || !drv.o.visible)) { gone = true; break; } } }
  return { seated0, parked, gone, moved:+moved.toFixed(2), state:v.fork.state, drv:drv && [drv.state, drv.seated, drv.leaving, drv.gone] }; });
check(fk.seated0 && fk.parked && fk.moved < .2 && fk.gone, `at the whistle the forklift goes back to its bay, stays there, and its driver goes home (${JSON.stringify(fk)})`);
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
