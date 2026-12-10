// Bible v2.0 Level 5 (Regional Manufacturer) on the approved map: the office block and the zebra across Mill Road, Ada's corner
// plot with the second pipe mill and dock 2, the white lorry, loaders carrying pipes up dock 2's ramp, two orders the same
// day, Friday's pay packets from cash and the weekly accounts, Gus's farewell, snow, a loan. Game time, then pictures.
//   node tools/level5.mjs <url> <outDir>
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
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); v.applyRestore('hatch', false);
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.hire('helper'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); v.closeOffice(); S.plots.road = { st:3 }; v.finishPlot('road', false);
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(5); while (v.cardOpen) v.nextCard(); v.closeOffice(); });
// build 0.38 (Level 5 part): the frontage laid as concrete with real gates, the second mill on a base, the works wicket and
// zebra so coils go over the short way, and the supervisor looking after that side and sending coils
await ev(() => { const v = window.__iv, S = v.S; S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); v.setWx('clear'); (S.wx ||= {}).lying = 0; if (!v.supervisor()) { const l = S.staff.find(s => s.role === 'operator' && (s.mach || 'saw') === 'saw'); l.lv = 5; S.cash += 5000; v.promote(l.id); v.hire('operator'); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const st of S.staff) st.posted = true; S.lv4.post = [2, 2]; const sv = v.supervisor(); if (sv) { sv.state = 'idle'; sv.st.post = null; } } v.hold = true; for (let i = 0; i < 20; i++) { while (v.cardOpen) v.nextCard(); v.step(.05); } });
const shot = async (name, at, eye) => { const url = await ev(([at, eye]) => { const v = window.__iv, T = v.THREE; const cam = new T.PerspectiveCamera(40, 900 / 1100, .1, 300); cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], 0, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye]);
  fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(url.split(',')[1], 'base64')); };
check(await ev(() => { const v = window.__iv; return !!v.M.zebra2 && !!v.M.frontGates && !!v.M.mill2Base && v.M.mill2.position.y > .1 && v.M.gateLeaves.length >= 6 && !!v.M.frontPad; }), 'the frontage: concrete hardstanding, a gate in each gateway, the second mill bolted to a concrete base, the works wicket and zebra');
console.log('path', await ev(() => JSON.stringify(window.__iv.findPath(10.7, -1.3, 14.3, 24.4).map(q => q.map(n => +n.toFixed(1)))) + ' navout ' + JSON.stringify(window.__iv.NAVOUT || null)));
check(await ev(() => { const v = window.__iv, [tx, tz] = v.P.coil2Ring, p = v.findPath(9.8, -1.3, tx, tz); let x = 9.8, z = -1.3, ok = true, viaW = false, through = null; for (const q of p) { const n = Math.ceil(Math.hypot(q[0] - x, q[1] - z) / .1); for (let i = 1; i <= n; i++) { const px = x + (q[0] - x) * i / n, pz = z + (q[1] - z) * i / n; if (pz > 14.1 && pz < 18.3 && (px < 13.4 || px > 15.4) && !(px > 4.1 && px < 5.9)) ok = false; if (Math.abs(pz - 12.5) < .15 && px > 13.9 && px < 14.9) viaW = true; const k = v.wallAt(px, pz); if (k && !/^gateShut/.test(k)) through = k; } x = q[0]; z = q[1]; } window.__pc = { ok, viaW, through }; return ok && viaW && !through; }), 'a coil run from the coil bay goes out by the works wicket, over the works zebra and in at the plot\'s goods gate to the coil stand, through no wall');
// the supervisor sends coils over when the second mill runs short
const sent = await ev(() => { const v = window.__iv, S = v.S, sv = v.supervisor(); if (!sv) return 'no supervisor'; S.coils = 6; S.l5.coil2 = 0; S.l5.coilLeft2 = 0; let said = '', run = null; for (let i = 0; i < 1600; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); if (sv.say && /second mill/i.test(sv.say.text)) said = sv.say.text; const w = [...v.staffObj.values()].find(o => o.coilFor === 'mill2' && o.carryType === 'coil' && o.stack.length); if (w && !run) run = w.st.name; if (S.l5.coil2 > 0) break; }
  return { said, run, coil2:S.l5.coil2 }; });
check(sent && sent.coil2 > 0 && !!sent.run, `the second mill runs short: coils are carried over to it (${JSON.stringify(sent)})`);
// at night the frontage gates and the works wicket shut (and nobody gets through them)
const shut = await ev(() => { const v = window.__iv, S = v.S; S.day.closing = { t:99, shut:true, at:S.time }; for (let i = 0; i < 80; i++) v.step(.05); const k = [...v.COL.keys()].filter(k => /^gateShut/.test(k)); const leaves = v.M.gateLeaves.map(L => Math.abs(L.g.rotation.y - L.shut) < .05); S.day.closing = null; for (let i = 0; i < 100; i++) v.updateGates(.05); return { k:k.length, allShut:leaves.every(Boolean), open:v.M.gateLeaves.every(L => Math.abs(L.g.rotation.y - L.open) < .05), rot:v.M.gateLeaves.map(L => [L.g.rotation.y.toFixed(2), L.open.toFixed(2)].join('/')), cl:JSON.stringify(S.day.closing) }; });
check(shut.k >= 4 && shut.allShut && shut.open, `the gates shut at night, barred, and open again in the morning (${JSON.stringify(shut)})`);
const pri = await ev(() => { const v = window.__iv, S = v.S, o = v.owner.o.position; S.l5.wing = 2; v.finishWing(false); v.placeFolk(); const pr = v.folk.get('priya'); if (!pr) return null; v.closeOffice(); while (v.cardOpen) v.nextCard(); o.set(6, 0, 6); v.step(.05); const far = pr.o.visible; o.set(v.P.deskRing[0] + .4, 0, v.P.deskRing[1] + .8); v.step(.05); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.step(.05);
  return { block:!!v.M.officeBlock, wing:!!v.M.officeWing, far, near:pr.o.visible, at:[+pr.o.position.x.toFixed(2), +pr.o.position.z.toFixed(2)] }; });
check(pri && !pri.block && pri.wing && !pri.far && pri.near, `one office: the works office has its upper floor; Priya works up there and comes down to the owner's desk (${JSON.stringify(pri)})`);
await shot('office_wing', [-8.5, -6.5], [7, 13, 19]);
await shot('front_top', [13, 18.5], [0, 26, 7]); await shot('front_low', [15, 21.5], [-5, 6, -8]); await shot('works_wicket', [14.4, 13.5], [-3, 5, -6]);
console.log('pc', await ev(() => JSON.stringify(window.__pc)));
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
