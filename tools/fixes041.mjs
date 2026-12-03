// build 0.40: dock 2 is no longer starved. Steel coils go to the machine whose order is due first (the second mill was
// always served last); dock 2 loads from the warehouse's pipes; the supervisor sends hands with coils and stock and warns
// the owner when the bay will not cover the open orders. Also the big lorry gate in dock 2's yard fence.
//   node tools/fixes041.mjs <url> <outDir>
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
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice(); S.plots.road = { st:3 }; v.finishPlot('road', false);
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice();
  S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); v.setWx('clear'); v.hire('operator'); v.closeOffice();
  const l = S.staff.find(s => s.role === 'operator' && (s.mach || 'saw') === 'saw'); l.lv = 5; v.promote(l.id); v.hire('operator'); v.closeOffice(); while (v.cardOpen) v.nextCard(); S.lv4.post = v.zoneHint(); const sp = v.supervisor(); if (sp) { sp.state = 'idle'; sp.path = null; }
  for (const st of S.staff) st.posted = true; v.hold = true; v.step(.02); S.time = v.dayNo() * v.DAY_S + 30; });
check(await ev(() => window.__iv.S.level === 5 && !!window.__iv.supervisor() && window.__iv.mill2Ready()), 'set up at Level 5 with the second mill and a supervisor');
const loop = (secs, cond) => ev(([secs, cond]) => { const v = window.__iv, S = v.S, f = cond ? new Function('v', 'S', 'return ' + cond) : null; let t = 0;
  for (; t < secs; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) v.declineCall && v.declineCall(); if (S.order && !S.order.briefed) v.briefOrder(null); v.step(.05); if (f && f(v, S)) break; } return +t.toFixed(1); }, [secs, cond]);
// 1. the coil queue: whichever order is due first gets the steel, whatever machine makes it
const q = await ev(() => { const v = window.__iv, S = v.S; S.coils = 3; S.coilFeed = 0; S.coilLeft = 0; S.l5.coil2 = 0; S.l5.coilLeft2 = 0; S.l5.rack2 = 0; S.wh.p = 0; S.pipes = 0; S.tfeed = 2;
  S.order = { id:91, client:'Test A', qty:0, pq:12, tq:0, pay:1000, deadline:500, time:0, ready:false, briefed:true, met:true, l:{} };
  S.order2 = { id:92, client:'Test B', qty:0, pq:12, tq:0, pay:1000, deadline:200, time:0, ready:false, dock:2, l:{ c:0, p:0, t:0 } };
  const a = v.coilWants().map(w => w.task); S.order2.deadline = 900; const b = v.coilWants().map(w => w.task); S.order2.deadline = 200; return { a, b }; });
check(q.a[0] === 'coils2' && q.b[0] === 'coils', `the coil goes to the machine whose order is due first: dock 2 due first -> ${q.a}, dock 1 due first -> ${q.b}`);
// 2. with steel short, the second mill is fed for a dock 2 order due first (it used to wait behind the first mill)
const fed = await ev(() => { const v = window.__iv, S = v.S; for (const c of v.staffObj.values()) { if (c.st.role === 'loader') { c.state = 'idle'; c.task = null; c.forceTask = null; c.path = null; } } let t = 0, first = null;
  for (; t < 90 && !first; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); for (const c of v.staffObj.values()) if (c.carryType === 'coil' && c.stack.length && !first) first = c.coilDest; } return { first, t:+t.toFixed(1), coils2:S.l5.coil2 + S.l5.coilLeft2 }; });
check(fed.first === 'mill2', `with dock 2 due first, the first coil out of the bay goes to the second mill (${JSON.stringify(fed)})`);
// 3. dock 2 loads from the warehouse: no steel at all, the warehouse full of pipes, the white truck at dock 2
const wh = await ev(() => { const v = window.__iv, S = v.S; S.order = null; S.coils = 0; S.coilFeed = 0; S.coilLeft = 0; S.l5.coil2 = 0; S.l5.coilLeft2 = 0; S.l5.rack2 = 0; S.wh.p = 16; v.syncWh(); v.syncCoilBay && v.syncCoilBay();
  for (const c of v.staffObj.values()) if (c.carryType === 'coil') { while (c.stack.length) c.stack.pop().removeFromParent(); c.carryType = null; c.state = 'idle'; }
  S.order2 = null; const o = v.dock2Spec(); o.pq = 10; o.deadline = 400; v.acceptCall2(o); let t = 0; for (; t < 120 && v.truckB.state !== 'docked'; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); }
  const docked = v.truckB.state === 'docked', wh0 = S.wh.p, tick = v.short2(); let ready = false, t2 = 0, txt = '', sent = false;
  for (; t2 < 300 && !ready; t2 += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); if (S.order2 && S.order2.ready) ready = true; if (!txt && [...v.staffObj.values()].some(c => c.state === 'takeWh2')) txt = document.querySelector('#tk2, .tk2') ? 'x' : 'y'; if ([...v.staffObj.values()].some(c => c.forceTask === 'whPipes2' || c.task === 'whPipes2')) sent = true; }
  return { docked, short:tick, ready, t2:+t2.toFixed(1), whFrom:wh0, whNow:S.wh.p, loaded:S.order2 && S.order2.l.p, took:!!txt, sent }; });
check(wh.docked && wh.short === '' && wh.ready && wh.whNow <= wh.whFrom - 10, `dock 2 fills from the warehouse's pipes with the steel gone: nothing short, loaded, 10 out of stock (${JSON.stringify(wh)})`);
// 4. the supervisor tells the owner the bay will not cover the open orders (before the mills stop, not after)
const warn = await ev(() => { const v = window.__iv, S = v.S; S.order2 = null; S.l5.rack2 = 0; S.wh.p = 0; S.coils = 1; S.delivery = null; S.lv4.steelTold = null;
  S.order = { id:93, client:'Test C', qty:0, pq:20, tq:0, pay:1000, deadline:900, time:0, ready:false, briefed:true, met:true, l:{} }; const sp = v.supervisor(); sp.state = 'idle'; sp.path = null; let t = 0;
  for (; t < 60 && !S.lv4.steelTold; t += .05) { if (v.cardOpen) v.nextCard(); if (S.call) S.call = null; v.step(.05); } return { told:S.lv4.steelTold, t:+t.toFixed(1), short:v.steelShort() }; });
check(!!warn.told && warn.short > 0, `the supervisor warns the owner the coils will not cover the open orders (${JSON.stringify(warn)})`);
// 5. dock 2's lorry gate: steel leaves 2 m tall, swung clear of the white lorry's body; the pine felled for dock 2 is gone
const gate = await ev(() => { const v = window.__iv, T = v.THREE, M = v.M; const box = new T.Box3(); const lorry = [26.25 - 1.15, 22.85 - 3.2, 26.25 + 1.15, 22.85 + 3.2];
  const leaves = M.gateLeaves.filter(L => L.g.position.x > 24 && L.g.position.x < 28.5 && L.g.position.z > 18 && L.g.position.z < 20); for (const L of leaves) L.g.rotation.y = L.open;
  const hits = leaves.map(L => { L.g.updateMatrixWorld(true); box.setFromObject(L.g); return { h:+(box.max.y).toFixed(2), clash:box.max.x > lorry[0] + .05 && box.min.x < lorry[2] - .05 && box.max.z > lorry[1] && box.min.z < lorry[3] }; });
  const tree = M.cornerTree; let inBake = false; v.scene.traverse(o => { if (o.isMesh && o.userData.baked) { /* baked meshes are merged; the tree's own mesh is what is shown */ } });
  return { n:leaves.length, hits, treeShown:!!(tree && tree.visible && tree.parent) }; });
check(gate.n === 2 && gate.hits.every(h => h.h > 1.9 && !h.clash) && !gate.treeShown, `dock 2's lorry gate: a pair of 2 m steel leaves, open clear of the lorry, and the corner pine felled (${JSON.stringify(gate)})`);
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
