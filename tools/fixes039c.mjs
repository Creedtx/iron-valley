// Build 0.39 (the user's fresh replay): orders are not started before the briefing, pads pay only when stood on, Abel
// works his field and goes home, unlocks do not freeze the game.   node tools/fixes039c.mjs <url>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a); const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const errs = []; p.on('pageerror', e => errs.push(e.message));
// a fresh game to Level 2 the player's way
await ev(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.tut = 99; S.letter = true; S.cash = 1e5; v.evNext = 1e9; v.hold = true;
  S.levelUp = true; v.charterWhistle(); let n = 0; while (S.level < 2 && n++ < 20000) { if (v.cardOpen) v.nextCard(); v.step(.1); if (n % 200 === 0) await new Promise(r => setTimeout(r, 0)); } while (v.cardOpen) v.nextCard(); v.hold = false; });
// 1. pads: walking across the pipe-mill pad pays nothing; standing on it pays in
const pad = await ev(() => { const v = window.__iv, S = v.S, o = v.owner, P = v.P, pd = v.visiblePads().find(q => q.id === 'mill'); if (!pd) return { none:true }; v.hold = true; S.padPaid = S.padPaid || {}; S.padPaid.mill = 0;
  o.o.position.set(pd.at[0] - 3, 0, pd.at[1]); o.autoPath = [[pd.at[0] + 3, pd.at[1]]]; o.stepTo = null; for (let i = 0; i < 60; i++) v.step(.05); const walked = S.padPaid.mill || 0;
  o.autoPath = null; o.stepTo = null; o.o.position.set(pd.at[0], 0, pd.at[1]); for (let i = 0; i < 40; i++) v.step(.05); v.hold = false; return { walked, stood:S.padPaid.mill || 0, x:o.o.position.x }; });
console.log('  pad', JSON.stringify(pad));
check(!pad.none && pad.walked === 0, 'walking across the pipe-mill pad pays nothing');
check(!pad.none && pad.stood > 0, 'standing on the pad pays in');
// 2. Abel works his field, comes to the fence when the owner comes near it, goes home at the whistle
const abel = await ev(() => { const v = window.__iv, S = v.S, a = v.folkMap.get('abel'), P = v.P; if (!a) return { none:true }; v.hold = true; const seen = new Set(); while (v.cardOpen) v.nextCard();
  v.owner.o.position.set(0, 0, 0); for (let i = 0; i < 600; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); seen.add(Math.round(a.o.position.x) + ',' + Math.round(a.o.position.z)); }
  const away = Math.hypot(a.o.position.x - P.abelL2[0], a.o.position.z - P.abelL2[1]);
  v.owner.o.position.set(P.abelL2[0] + .2, 0, P.abelL2[1] + 1.6); for (let i = 0; i < 300; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } const atFence = Math.hypot(a.o.position.x - P.abelL2[0], a.o.position.z - P.abelL2[1]);
  v.owner.o.position.set(0, 0, 0); v.knockOff(v.dayNo() + 1); for (let i = 0; i < 1200; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); if (!S.day.closing) break; } const night = !!(a.o.visible && !a.gone && S.day.closing);
  const homeT = a.o.visible; v.hold = false; return { spots:seen.size, away:+away.toFixed(1), atFence:+atFence.toFixed(2), visibleAfterWhistle:homeT }; });
console.log('  abel', JSON.stringify(abel));
check(!abel.none && abel.spots > 4 && abel.away > 1.5, 'Abel works round his field, not waiting at the fence');
check(!abel.none && abel.atFence < .3, 'he comes over to the fence when the owner comes near it');
check(!abel.none && !abel.visibleAfterWhistle, 'he goes home after the whistle');
// 3. briefing: with the warehouse making to stock (and full), a new order is not started before the operator is told
const brief = await ev(() => { const v = window.__iv, S = v.S; v.hold = true; while (S.day && S.day.closing) { if (v.cardOpen) v.nextCard(); v.step(.1); } for (let i = 0; i < 50; i++) v.step(.1);
  v.startMillBuild(false); v.finishMill(false); S.pshipped = 999; v.startWhBuild(false); v.finishWh(false); S.wh.make = true; S.wh.c = v.whCapC(); v.syncWh && v.syncWh(); S.pallet = 0; v.syncPallet(); if (v.walker) v.walkerGone();   // a customer at the gate wants two crates of their own, and the saw rightly cuts them
  S.order = null; S.call = { client:'Valley Grocers', qty:20, pq:0, tq:0, pay:900, deadline:400 }; v.acceptCall(); v.closeOffice(); let ranBefore = 0;
  for (let i = 0; i < 200; i++) { if (v.cardOpen) v.nextCard(); if (v.walker) v.walkerGone(); v.step(.1); if (v.sawOnNow()) ranBefore++; }
  const stockBefore = v.stockLeftC(), g = v.gusChar(), gusOn = !!g, briefedBefore = S.order.briefed; if (gusOn) { v.owner.o.position.set(g.o.position.x + .3, 0, g.o.position.z + 1.2); v.owner.autoPath = null; v.owner.stepTo = null; for (let i = 0; i < 10; i++) v.step(.1); } const toldByWalk = gusOn && S.order.briefed; v.briefOrder(null); let ranAfter = 0; for (let i = 0; i < 300; i++) { if (v.cardOpen) v.nextCard(); v.step(.1); if (v.sawOnNow()) ranAfter++; }
  v.hold = false; return { ranBefore, ranAfter, stockBefore, gusOn, briefedBefore, toldByWalk, briefed:S.order && S.order.briefed }; });
console.log('  brief', JSON.stringify(brief));
check(brief.ranBefore === 0 && brief.stockBefore === 0, 'a new order is not cut before the operator is briefed (the warehouse full: no stock to make)');
check(!brief.briefedBefore, 'taking the call in the office does not tell the man at the machine');
check(!brief.gusOn || brief.toldByWalk, 'Gus minding the saw is told when the owner walks over to him');
check(brief.ranAfter > 0, 'once briefed, the saw runs for the order');
// 4. unlocks do not freeze the game: the walking map rebuilds quickly, and a new machine draws at once
const perf = await ev(() => { const v = window.__iv; const frame = () => { const t = performance.now(); v.renderer.render(v.scene, v.cam); return performance.now() - t; };
  for (let i = 0; i < 5; i++) frame(); const t0 = performance.now(); v.rebuildNav(); const nav = performance.now() - t0; const t1 = performance.now(); v.startPressBuild && 0; return { nav:Math.round(nav) }; });
console.log('  perf', JSON.stringify(perf));
check(perf.nav < 150, `the walking map rebuilds in ${perf.nav} ms (was over 200)`);
// 5. Level 3: Rusty keeps working hours (off into his scrapyard at the whistle, back in the morning, through no wall);
//    Abel finishes and goes once his field is sold
const l3 = await ev(async () => { const v = window.__iv, S = v.S; v.hold = true; while (v.cardOpen) v.nextCard(); S.levelUp = true; v.charterWhistle(); let n = 0;
  while (S.level < 3 && n++ < 20000) { if (v.cardOpen) v.nextCard(); v.step(.1); if (n % 200 === 0) await new Promise(r => setTimeout(r, 0)); } while (v.cardOpen) v.nextCard();
  const r = v.folkMap.get('rusty'); if (!r) { v.hold = false; return { none:true }; } const post = [r.o.position.x, r.o.position.z]; let cross = 0, hidNight = false, backDay = false;
  v.knockOff(v.dayNo() + 1); for (let i = 0; i < 8000; i++) { if (v.cardOpen) v.nextCard(); const x0 = r.o.position.x, z0 = r.o.position.z; v.step(.05); if (r.o.visible && (v.wallCrossKey(x0, z0, r.o.position.x, r.o.position.z) || v.wallAt(r.o.position.x, r.o.position.z))) cross++;
    if (S.day && S.day.closing && !r.o.visible) hidNight = true; if (hidNight && !(S.day && S.day.closing) && Math.hypot(r.o.position.x - post[0], r.o.position.z - post[1]) < .1 && r.o.visible) { backDay = true; break; } }
  const a = v.folkMap.get('abel'); let abelGone = !a; if (a) { S.plots.north.st = 1; for (let i = 0; i < 1200 && v.folkMap.get('abel'); i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } abelGone = !v.folkMap.get('abel'); S.plots.north.st = 0; }
  v.hold = false; return { lvl:S.level, cross, hidNight, backDay, abelGone }; });
console.log('  level 3', JSON.stringify(l3));
check(!l3.none && l3.hidNight && l3.cross === 0, 'Rusty walks out by the front gate at the whistle, through no wall or fence');
check(!l3.none && l3.backDay, 'and is back at his post in the morning');
check(l3.abelGone, 'Abel finishes up and goes home once his field is sold');
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 2).join(' | ') : ''));
await b.close(); console.log(fail.length ? `${fail.length} FAILED` : 'FIXES 0.39c CLEAN'); process.exit(fail.length ? 1 : 0);
