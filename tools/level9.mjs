// Bible v2.0 Level 9 (Assembly Plant) on the approved map: the shed behind the east gate, Doris's bench (2 pipes + 1 tool =
// 1 valve, 15 s), the racks filled by hand and then by three conveyors, the second WC and mess cabin, Mr. Quill's
// insurance, Thursday's storm and its repair, Hollis's thirty valves - each saved, reloaded and carried on.
//   node tools/level9.mjs <url> <outDir> [parts]   parts, any of: a the bench, belts and orders · b insurance, storm, repair ·
//   c a player who says no to everything · d a whole day of the crew (WC, tap, cabin lunch, nobody stuck). Parts do not depend
//   on each other: run them side by side. IV_SAVE8=<file> starts from a saved finished Level 8 (a localStorage dump).
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out, PARTS = 'abcd'] = process.argv.slice(2), part = k => PARTS.includes(k); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:1100, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(s => { try { if (sessionStorage.seeded) return; sessionStorage.seeded = 1; localStorage.clear(); if (s) for (const [k, q] of Object.entries(JSON.parse(s))) localStorage.setItem(k, q); } catch(e){} }, process.env.IV_SAVE8 ? fs.readFileSync(process.env.IV_SAVE8, 'utf8') : null);   // a reload keeps the save
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a), wait = ms => new Promise(r => setTimeout(r, ms));
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const run = (secs, cond) => ev(([secs, cond]) => { const v = window.__iv, S = v.S, f = cond ? new Function('v', 'S', 'return ' + cond) : null; v.hold = true; let t = 0;
  while (t < secs) { if (v.cardOpen && S.gus.party === 3 && !S.gus.gift) v.giveGift('clock'); if (v.cardOpen && !window.__keep) v.nextCard(); if (S.call) { if (S.call.dock === 2) v.acceptCall2(S.call), S.call = null; else v.acceptCall(); v.closeOffice(); } if (S.order && !S.order.briefed) v.briefOrder(null);
    if (!window.__nosign) { if (S.order && S.order.ready && v.truck.state === 'docked' && !v.trip) v.signOrder(v.owner); if (S.order2 && S.order2.ready && v.truckB.state === 'docked') v.signOrder2(v.owner); }
    if (S.store < 12 && !S.delivery) v.orderTimber(24); if (S.coils < 3 && !S.delivery) v.orderSteel(4); window.__each && window.__each(v); v.step(.05); t += .05; if (f && f(v, S)) break; }
  v.hold = false; return t; }, [secs, cond]);
// the works at the end of Level 8, everything bought (as tools/plan_base.mjs lays it out), and a copy of its save for each part
if (!process.env.IV_SAVE8) { const store = 'B'; await p.evaluate(async store => { const v = window.__iv, S = v.S, post = () => { v.closeOffice(); for (const st of S.staff) st.posted = true; }, cards = () => { while (v.cardOpen) v.nextCard(); }; cards();
  S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 3e6; S.rep = 78; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9; v.setWx('clear');
  v.applyRestore('yard', false); v.hire('operator'); v.hire('loader'); post(); S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); post(); v.applyRestore('hatch', false);
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); cards(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.hire('helper'); post();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); S.levelUp = true; await v.startLevel(4); cards(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); post(); S.plots.road = { st:3 }; v.finishPlot('road', false);
  S.levelUp = true; await v.startLevel(5); cards(); S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); v.hire('operator'); v.hire('loader'); v.hire('mechanic'); post(); S.gus.retired = true; S.perks.freeClerk = true; S.shipped = 1990;
  v.openOfficePlot(false); v.startOfficeBuild(false); S.levelUp = true; await v.startLevel(6); cards(); v.openOffices && v.openOffices(false); v.hire('clerk'); v.hire('forklift'); post(); for (const k of ['saw', 'pipe', 'tool']) v.finishRefit(k, false); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false);
  S.levelUp = true; await v.startLevel(7); cards(); v.applyRestore('clock', false); v.buildDockLamps(); S.levelUp = true; await v.startLevel(8); cards();
  S.l8.scrap = 30; S.l8.ore = 30; v.applyRestore('hd', true); v.applyRestore('furnace', true); v.hire('operator'); v.hire('operator'); v.hire('foreman'); v.hire('forklift'); post(); S.l8.zonesShown = true; v.chooseStore(store); v.applyRestore('bus', false); for (const id of ['counter', 'urn', 'awning', 'bell', 'window', 'lamps', 'canopy']) v.applyRestore(id, false);
  if (S.l8.krane) S.l8.krane.st = 3; S.l8.plot = true; cards(); v.setWx('clear'); v.hold = true; for (let i = 0; i < 200 || (i < 4000 && !v.M.store8); i++) { cards(); v.step(.05); } if (!v.M.store8) throw new Error('the beam store was not finished'); v.rebuildNav(); }, store); }
const dump = () => ev(() => { window.__iv.save(); return JSON.stringify(Object.fromEntries(Object.entries(localStorage))); });
const base8 = await dump(); if (process.env.IV_DUMP8) fs.writeFileSync(process.env.IV_DUMP8, base8);
const ready = () => p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
const load = async s => { await ev(s => { window.__iv.save = () => {}; localStorage.clear(); for (const [k, q] of Object.entries(JSON.parse(s))) localStorage.setItem(k, q); const set = Storage.prototype.setItem; Storage.prototype.setItem = function(){}; void set; }, s); await p.reload({ waitUntil:'domcontentloaded' }); await ready(); await ev(() => { window.__iv.hold = true; }); };
const reload = async () => load(await dump());
const start9 = async () => { await load(base8); await ev(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.cash = 2e6; S.mains = { st:3, t:0 }; S.rep = 76; S.levelUp = true; await v.startLevel(9); while (v.cardOpen) v.nextCard(); v.closeOffice(); for (const st of S.staff) st.posted = true; S.store = 48; S.coils = 8; v.syncStore && v.syncStore(); v.syncCoilBay && v.syncCoilBay(); }); };
// the calendar moved on to a weekday (0 = Monday) and a minute of the day, without playing the days between
const day = (wd, min) => ev(([wd, min]) => { const v = window.__iv, S = v.S, d = v.dayNo(); const c = v.calDay(d); S.cal.off = c + (wd - c % 5 + 5) % 5 - d; S.time = d * 600 + min; S.day.n = d; S.day.closing = null; }, [wd, min]);
const card = () => ev(() => window.__iv.cardOpen ? (document.getElementById('storyBody') || {}).innerText || '' : '');
const press = sel => ev(sel => { const q = document.querySelector('#storyBody ' + sel); if (!q) return false; q.click(); return true; }, sel);
// play until a card that reads like this one is open (the day's own cards that come first are closed on the way)
const cardLike = async (re, secs = 40) => { await keep(true); for (let i = 0; i < 12; i++) { await run(secs, 'v.cardOpen'); const c = await card(); if (re.test(c)) return true; if (!c) break; await ev(() => window.__iv.nextCard()); } console.log('  last card:', (await card()).slice(0, 80)); return false; };
const keep = on => ev(on => { window.__keep = on; }, on);
const crew = extra => ev(extra => { const v = window.__iv; for (const r of extra) v.hire(r); v.closeOffice(); for (const st of v.S.staff) st.posted = true; }, extra);
const shot = async (n, x, z, k) => { await ev(([x, z, k]) => { const v = window.__iv; v.camLock = [x, z]; v.camZoom = k; v.hold = false; }, [x, z, k]); await wait(2200); await p.screenshot({ path:path.join(out, n + '.png') }); await ev(() => { const v = window.__iv; v.hold = true; v.camLock = null; }); };
const goods = () => ev(() => { const v = window.__iv, L = v.S.l9; return { p:L.pr + L.bp + L.belt[0], t:L.tr + L.bt + L.belt[1], v:v.siteValves(), job:L.job ? 1 : 0, made:L.made }; });
const never = () => ev(() => { const v = window.__iv, L = v.S.l9; return [L.pr, L.tr, L.bp, L.bt, L.out, L.pal, ...L.belt].every(q => Number.isInteger(q) && q >= 0) && L.pr <= v.RACK9.p.cap() && L.tr <= v.RACK9.t.cap() && L.pal <= v.valveCap(); });

if (part('a')) {
  await start9();
  check(await ev(() => window.__iv.dateOf(window.__iv.calDay()) === 'Monday 8 September 1975'), 'Level 9 opens on Monday 8 September 1975');
  check(await ev(() => { const c = window.__iv.charter(); return c.length === 7 && c[0].need === 3500000 && c.some(x => x.id === 'valves' && x.need === 250) && c.some(x => x.id === 'conv' && x.need === 3) && ['insured', 'storm', 'rep'].every(id => c.some(x => x.id === id)); }), 'the charter: $3.5M, 250 valves, 3 conveyors, insurance, the storm repaired, a full day never starved, 78%');
  check(await ev(() => { const v = window.__iv; return !!v.M.shed && !!v.M.cabin && !!v.M.wcEast && !!v.M.coilRoof && ['as_bench', 'wcE'].every(k => v.COLKEYS().includes(k)); }), 'the shed, the mess cabin, the second WC and the coil bay\'s roof stand, with their collision boxes');
  check(await ev(() => { const v = window.__iv; return [v.S9.wait, v.S9.p.spot, v.S9.t.spot, v.S9.valve.spot, ...v.PADS.filter(q => q.lv === 9).map(q => q.at)].every(q => { const w = v.findPath(-3, 0, ...q), e = w && w[w.length - 1]; return e && Math.hypot(e[0] - q[0], e[1] - q[1]) < .35; }); }), 'every spot and pad in the shed can be walked to from the yard, through the east gate');
  check(await cardLike(/Doris Kemp/), 'Doris Kemp walks in on the Monday'); await press('[data-doris]'); await keep(false); await crew(['helper', 'helper', 'helper', 'loader', 'loader']);
  check(await ev(() => { const c = window.__iv.benchOp(); return !!c && c.st.name === 'Doris' && c.st.sur === 'Kemp'; }), 'the card\'s button puts her on the assembly bench, no hiring fee');
  await run(220, 'S.l9.pal >= 1'); check(await ev(() => window.__iv.S.l9.made >= 1 && window.__iv.S.l9.pal >= 1), 'parts carried by hand: the first valve is made and carried to the pallet'); await ev(() => { window.__iv.owner.o.position.set(31.4, 0, 0); }); await run(2); await shot('l9_bench', 32, 2, 1.3);
  await run(60, 'S.l9.job > 0 && S.l9.bp > 0'); const g0 = await goods(); await reload(); await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); const g1 = await goods();
  check(await ev(() => window.__iv.S.level === 9 && window.__iv.M.l9Built && !!window.__iv.benchOp()), 'saved and loaded: Level 9 stands with Doris at her bench'); check(g1.p >= g0.p - 1 && g1.t >= g0.t - 1 && g1.v >= g0.v - 2 && g1.made === g0.made, `the shed's goods come back with it (${JSON.stringify(g0)} / ${JSON.stringify(g1)})`);
  // the first valve order: loaded, signed, paid
  const s0 = await ev(() => window.__iv.S.vshipped || 0); await ev(() => { const v = window.__iv, S = v.S; S.l9.pal = Math.max(S.l9.pal, 6); v.syncValves(); S.order = null; S.call = v.valveCall(); }); await run(420, `(S.vshipped || 0) >= ${s0 + 4}`); check(await ev(s0 => (window.__iv.S.vshipped || 0) >= s0 + 4, s0), 'a call for four valves: loaded from the pallet, signed for and shipped');
  // Tuesday: the conveyors, one at a time
  await day(1, 30); await run(6, 'S.l9.convOpen'); check(await ev(() => window.__iv.S.l9.convOpen), 'Tuesday: the rollers are here');
  await ev(() => { const v = window.__iv, L = v.S.l9; L.pr = 16; L.tr = 8; v.syncShed(); });
  for (let i = 0; i < 3; i++) { await ev(i => window.__iv.applyRestore('conv' + (i + 1), true), i); await ev(() => { const v = window.__iv, L = v.S.l9; L.pr = Math.max(L.pr, 8); L.tr = Math.max(L.tr, 4); v.syncShed(); window.__b = [0, 0, 0]; window.__each = v => { v.beltOn.forEach((q, k) => { if (q && v.S.l9.belt[k] > 0) window.__b[k]++; }); }; }); await run(60, `window.__b[${i}] > 20`); check(await ev(i => window.__b[i] > 0, i), `conveyor ${i + 1} is laid and carries goods by itself`); await reload(); check(await ev(i => window.__iv.S.restored['conv' + (i + 1)] && window.__iv.M.shed.getObjectByName('as_cv' + (i + 1)).visible, i), `conveyor ${i + 1} is there after a reload`); await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); }
  await ev(() => { const v = window.__iv, L = v.S.l9; L.pr = 24; L.tr = 12; L.pal = 0; L.out = 0; L.belt[2] = 0; v.syncShed(); v.syncValves(); window.__m0 = L.made; window.__hand = 0; window.__each = v => { for (const c of v.staffObj.values()) if (/^leg/.test(c.state)) window.__hand++; }; });
  await run(150); const made = await ev(() => window.__iv.S.l9.made - window.__m0); check(made >= 7, `with the belts laid the bench keeps going (${made} valves in 150 s)`); check(await ev(() => window.__hand === 0), 'and nobody carries by hand inside the shed any more'); await ev(() => { window.__iv.owner.o.position.set(31.4, 0, 0); }); await run(2); await shot('l9_belts', 32, 2, 1.3);
  check(await never(), 'no rack, belt or pallet ever over its room or below nothing');
  await ev(() => { const v = window.__iv, L = v.S.l9; window.__each = null; L.pr = 0; L.bp = 0; L.belt[0] = 0; v.syncShed(); }); await run(18, "v.benchReason().label.join(' ').includes('pipe')"); check(/pipe/i.test(await ev(() => window.__iv.benchReason().label.join(' '))), 'an empty rack is named: the bench says it waits for pipes');
  // customers, calls and orders come before it on that line: wait for a quiet moment, the rack kept empty meanwhile
  await ev(() => { window.__each = v => { const S = v.S, L = S.l9; L.pr = 0; L.bp = 0; L.belt[0] = 0; L.job = null; S.call = null; if (S.order) S.order.briefed = true; const o = v.objective(); if (o && /short of pipes/.test(o.t || '')) window.__hint = o.t; }; });
  await run(150, '!!window.__hint'); const hint = await ev(() => { window.__each = null; return window.__hint || (window.__iv.objective() || {}).t; }); check(/short of pipes/.test(hint || ''), `and the line at the top says so (${hint})`);
}

if (part('b')) {
  await start9(); await cardLike(/Doris Kemp/); await press('[data-doris]'); await keep(false); await crew(['helper', 'helper', 'loader', 'loader']);
  await day(2, 50); check(await cardLike(/Mr. Quill/), 'Wednesday: Mr. Quill calls'); await shot('l9_quill', 5, 0, 1); await press('[data-insure]'); await keep(false); check(await ev(() => window.__iv.S.l9.insured && window.__iv.S.l9.premium === 15000), 'insured, for a weekly premium');
  await reload(); check(await ev(() => window.__iv.S.l9.insured), 'and still insured after a reload');
  await day(3, 141); await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); v.S.coils = 8; v.syncCoilBay(); v.setWx('storm'); }); await run(40, 'S.l9.storm === 1'); check(await ev(() => window.__iv.S.l9.storm === 1 && !window.__iv.coilOpen() && window.__iv.coilsOut() === 0 && window.__iv.S.coils > 0), 'Thursday: the storm tears a sheet off the coil bay\'s roof; the bay shuts, its coils unharmed'); await run(3); await shot('l9_storm', 10.5, 0, 1.4);
  check(await ev(() => window.__iv.S.staff.length > 0 && window.__iv.S.staff.every(s => !s.hurt && !s.quit)), 'nobody is hurt');
  await reload(); check(await ev(() => window.__iv.S.l9.storm === 1 && window.__iv.coilsOut() === 0), 'reloaded: the roof is still open');
  const c0 = await ev(() => { const v = window.__iv; v.setWx('clear'); v.S.cash = 1e6; v.owner.o.position.set(v.S9.coil[0], 0, v.S9.coil[1]); window.__cash = 0; return v.S.l9.claims; }); await run(8, 'S.l9.storm === 2'); check(await ev(c0 => window.__iv.S.l9.storm === 2 && window.__iv.S.l9.claims - c0 === 54000, c0), 'the owner sends for Big Tom at the bay: $90,000, and Mr. Quill pays 60% of it');
  await run(90, 'S.l9.stormT > 40'); const st = await ev(() => window.__iv.S.l9.stormT); await reload(); await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); check(await ev(st => window.__iv.S.l9.storm === 2 && window.__iv.S.l9.stormT >= st - 1, st), 'reloaded half way: the repair carries on from where it was');
  const t0 = await ev(() => window.__iv.S.time); await run(420, 'S.l9.storm === 3'); const t1 = await ev(() => window.__iv.S.time); check(await ev(() => window.__iv.S.l9.storm === 3 && window.__iv.S.l9.mended === 1 && window.__iv.coilOpen()), `mended (${Math.round(st + t1 - t0)} s of work): the bay is open again`);
  check(await ev(() => window.__iv.lineDone(window.__iv.charter().find(c => c.id === 'storm')) && window.__iv.lineDone(window.__iv.charter().find(c => c.id === 'insured'))), 'both lines of the charter are ticked'); await reload(); check(await ev(() => window.__iv.S.l9.storm === 3 && window.__iv.coilOpen()), 'and stay so after a reload');
  check(await ev(() => { const v = window.__iv; const a = v.stormFixT(); v.applyRestore('shutters', false); return v.stormFixT() === a / 2; }), 'storm shutters halve the next repair');
  await day(4, 42); await ev(() => { const v = window.__iv, S = v.S; S.call = null; S.l9.made = Math.max(1, S.l9.made); while (v.cardOpen) v.nextCard(); }); check(await cardLike(/Thirty valves/i), 'Friday: Hollis Reed wants thirty valves'); await press('[data-hol9]'); await keep(false); check(await ev(() => (window.__iv.S.book || []).some(o => o.vq === 30) || (window.__iv.S.order || {}).vq === 30), 'shaken on: it waits in the book until the yard is free');
  check(await ev(() => { const v = window.__iv, a = v.weekAccounts(); return a.premium === 15000 && a.total >= 15000; }), 'the premium is on Friday\'s account');
}

if (part('c')) {
  await start9(); await cardLike(/Doris Kemp/); await press('[data-next]'); await keep(false);
  check(await ev(() => !window.__iv.benchOp()), 'a player who says no to Doris'); await run(30); check(await ev(() => !window.__iv.cardOpen && window.__iv.S.level === 9), 'is not asked twice, and the works carries on');
  await ev(() => { const v = window.__iv; v.S.castNext = null; if (v.S.staff.filter(s => s.role === 'operator').length < v.capOf('operator')) v.hire('operator'); v.closeOffice(); for (const st of v.S.staff) st.posted = true; }); check(await ev(() => !!window.__iv.benchOp()), 'an operator hired from the Staff tab takes the empty bench');
  await day(2, 50); check(await cardLike(/Mr. Quill/), 'Mr. Quill calls on the Wednesday'); await press('[data-next]'); await keep(false); check(await ev(() => !window.__iv.S.l9.insured && window.__iv.S.l9.quill === 1), 'no to Mr. Quill');
  await day(3, 141); await ev(() => { const v = window.__iv; v.setWx('storm'); v.S.cash = 2000; }); await run(40, 'S.l9.storm === 1'); check(await ev(() => window.__iv.S.l9.storm === 1), 'the storm comes all the same');
  const b0 = await ev(() => window.__iv.S.bills || 0); await ev(() => { window.__iv.owner.o.position.set(-3, 0, 1); window.__iv.S.cash = 2000; }); await run(150, 'S.l9.storm === 2'); check(await ev(b0 => window.__iv.S.l9.storm === 2 && window.__iv.S.bills - b0 >= 90000 - 1 && window.__iv.S.l9.claims === 0, b0), 'left alone and with an empty till, Joe Brennan sends for Big Tom: on account, uninsured, every dollar the owner\'s');
  await run(420, 'S.l9.storm === 3'); check(await ev(() => window.__iv.S.l9.storm === 3), 'and the bay is mended all the same: never stuck');
  await ev(() => { const v = window.__iv; v.insure(); }); check(await ev(() => window.__iv.lineDone(window.__iv.charter().find(c => c.id === 'insured'))), 'insurance can still be taken out afterwards, from the Finance page');
  // nobody at the bench, no conveyors: the owner can do every job by hand
  await ev(() => { const v = window.__iv, S = v.S, c = v.benchOp(); if (c) { c.st.mach = null; c.st.posted = false; } S.l9.pr = 10; S.l9.tr = 5; S.l9.bp = 0; S.l9.bt = 0; v.syncShed(); v.owner.stack.length && v.dropCarry && v.dropCarry(v.owner); v.owner.o.position.set(v.S9.p.spot[0], 0, v.S9.p.spot[1]); }); await run(8, 'v.owner.stack.length >= 2'); const took = await ev(() => [window.__iv.owner.carryType, window.__iv.owner.stack.length]); check(took[0] === 'pipe' && took[1] >= 2, `the owner takes pipes from the shed's rack (${took})`);
  await ev(() => { const v = window.__iv; v.owner.o.position.set(...[v.S9.wait[0], 0, v.S9.wait[1]]); }); await run(8, 'S.l9.bp >= 2'); check(await ev(() => window.__iv.S.l9.bp >= 2), 'and lays them on the bench');
}

if (part('d')) {
  await start9(); await cardLike(/Doris Kemp/); await press('[data-doris]'); await keep(false); await crew(['helper', 'helper', 'helper', 'loader', 'loader', 'mechanic', 'supervisor', 'forklift']);
  await ev(() => { const v = window.__iv; for (const k of ['conv1', 'conv2', 'conv3']) v.applyRestore(k, false); window.__use = { wc:[0, 0], tap:[0, 0], cab:new Set(), names:{} }; window.__stuck = {}; window.__last = new Map(); let n = 0;
    window.__each = v => { if (++n % 20) return; const U = window.__use; for (const c of v.staffObj.values()) { const q = c.need, x = c.o.position.x, z = c.o.position.z; if (q && c.__cnt !== q.kind) { c.__cnt = q.kind; U[q.kind === 'wc' ? 'wc' : 'tap'][q.s || 0]++; } if (!q) { c.__cnt = null; c.__nq = null; } else { if (c.__nq !== q) { c.__nq = q; c.__nt = 0; } c.__nt++; U.long = U.long || {}; if (c.__nt > 120) U.long[c.st.name] = `${q.kind}/${q.stage} ${x.toFixed(1)},${z.toFixed(1)} ${c.__nt} s`; } if (c.lunch === 'eat' && x > 28 && z > 7.6) U.cab.add(c.st.name);
      const L = window.__last.get(c) || { x, z, t:0 }; if (c.path && c.path.length && Math.hypot(x - L.x, z - L.z) < .02) L.t++; else { L.x = x; L.z = z; L.t = 0; } window.__last.set(c, L); if (L.t > 25) window.__stuck[c.st.name + ' ' + c.state + ' ' + (c.lunch || '')] = [Math.round(v.S.time % 600), +x.toFixed(2), +z.toFixed(2), L.t, 'to', c.path[0], 'goal', c.goal, c.path.cut ? 'cut' : '', c.aside ? 'aside' : '', c.o.visible ? '' : 'hidden', 'by', [...v.staffObj.values(), v.owner].filter(o => o !== c && Math.hypot(o.o.position.x - x, o.o.position.z - z) < 1).map(o => (o.st ? o.st.name : 'OWNER') + ' ' + o.state).join(', ')]; } }; });
  await run(305); await ev(() => { const v = window.__iv; v.owner.o.position.set(31.7, 0, 7.9); }); await run(5); await shot('l9_lunch', 31.8, 8.5, 1.5); await ev(() => { window.__iv.owner.o.position.set(31.4, 0, 0); }); await run(60); await shot('l9_shed_open', 32, 2, 1.3); await run(225);
  const U = await ev(() => ({ wc:window.__use.wc, tap:window.__use.tap, cab:[...window.__use.cab], stuck:window.__stuck, long:window.__use.long || {}, gave:window.__iv.S.needGaveUp || 0, d:window.__iv.S.time % 600 })); console.log('  day:', JSON.stringify(U));
  check(U.wc[0] > 0 && U.wc[1] > 0, `both WCs are used (yard ${U.wc[0]}, shed ${U.wc[1]})`); check(U.tap[0] + U.tap[1] > 0, `both taps serve (yard ${U.tap[0]}, shed ${U.tap[1]})`); check(U.cab.length >= 1, `dinner in the new mess cabin (${U.cab.join(', ')})`); check(!Object.keys(U.stuck).length, 'nobody stood stuck on a path all day' + (Object.keys(U.stuck).length ? ': ' + JSON.stringify(U.stuck) : ''));
  check(!Object.keys(U.long).length && !U.gave, 'nobody away at the toilet or the tap for two minutes' + (Object.keys(U.long).length || U.gave ? ': ' + JSON.stringify([U.long, U.gave]) : ''));
  check(await never(), 'the shed\'s counts stay whole through the day');
  // the next morning: the calendar turns, and by 07:40 the fitter is at the bench
  const d0 = await ev(() => { window.__each = null; return window.__iv.dayNo(); }); await run(90, `v.dayNo() === ${d0 + 1} && v.S.time % 600 > 60`); const next = await ev(() => { const v = window.__iv, c = v.benchOp(); return { d:v.dayNo(), m:Math.round(v.S.time % 600), at:c && [+c.o.position.x.toFixed(1), +c.o.position.z.toFixed(1)], st:c && c.state, need:!!(c && c.need) }; });
  check(next.d === d0 + 1 && next.m >= 60, 'knock-off passes into the next morning'); check(next.at && (next.need || Math.hypot(next.at[0] - 35.5, next.at[1]) < 1.5), `and the fitter is back at the bench by 08:00 (${JSON.stringify(next)})`);
}
check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nLEVEL 9 CLEAN (' + PARTS + ')');
await b.close(); process.exit(fail.length ? 1 : 0);
