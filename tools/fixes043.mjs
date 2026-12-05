// build 0.40c, from a player's Level 2 play on the phone: Big Tom no longer waits at the warehouse plot before it is paid
// for (he pegs it out and comes back with his crew once paid), and the customer's lorry may back in before the owner has
// briefed its order, but nobody loads it (loaders, Gus, the forklift) until he has.
//   node tools/fixes043.mjs <url> <outDir>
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
const LOAD = ['crates', 'pipes', 'tools', 'whCrates', 'whPipes', 'whTools'];
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9; v.setWx('clear');
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startMillBuild(false); v.finishMill(false);
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.hold = true; S.time = v.dayNo() * v.DAY_S + 30; });
// 1. the warehouse plot comes up for sale: pegged out, a sign and a pad, and nobody waiting by it
const wh = await ev(() => { const v = window.__iv, S = v.S; v.applyRestore('yard', false); S.pshipped = 999; for (let i = 0; i < 40; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } v.syncL2Marks();
  const r = { level:S.level, unlocked:v.whUnlocked(S), wh:S.lv2.wh, plot:!!v.M.whPlot && v.M.whPlot.visible, tom:!!v.folk.get('tom'), builder:!!v.M.whBuilder };
  v.startWhBuild(true); v.closeOffice(); r.paidBuilder = !!v.M.whBuilder; r.paidState = v.M.whBuilder && v.M.whBuilder.state; return r; });
check(wh.level === 2 && wh.unlocked && wh.wh === 0 && wh.plot && !wh.tom && !wh.builder, `the warehouse plot is pegged out for sale with nobody waiting at it (${JSON.stringify(wh)})`);
check(wh.paidBuilder && wh.paidState === 'toSite', `paid for: Big Tom's man comes in to build it (${JSON.stringify(wh)})`);
await ev(() => { const v = window.__iv; v.finishWh(false); for (let i = 0; i < 200 && v.M.whBuilder; i++) v.step(.05); });
// 2. an order taken but not briefed; the lorry backs in; stock is on the pallet and in the warehouse: nobody loads it
const order = (v, S) => { S.call = { qty:5, pq:0, tq:0, l2:false, l3:false, l4:false, pay:400, client:'Test Co', deadline:900 }; v.acceptCall(); v.closeOffice(); while (v.cardOpen) v.nextCard(); };
const dockIt = (v, S) => { let i = 0; for (; i < 8000 && v.truck.state !== 'docked'; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } return i; };
const un = await ev(([LOAD, order, dockIt]) => { const v = window.__iv, S = v.S; order = eval(order); dockIt = eval(dockIt); S.pallet = 8; v.syncPallet(); S.wh.c = 6;
  order(v, S); const steps = dockIt(v, S); let loading = new Set(), bed = 0;
  for (let i = 0; i < 1200; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); for (const c of v.staffOf('loader')) if (LOAD.includes(c.task)) loading.add(c.st.name + ':' + c.task); bed = Math.max(bed, S.bed); }
  return { docked:v.truck.state, steps, briefed:S.order.briefed, bed, pallet:S.pallet, loading:[...loading], hint:v.objective && v.objective().t }; }, [LOAD, order.toString(), dockIt.toString()]);
check(un.docked === 'docked' && !un.briefed && un.bed === 0 && !un.loading.length, `the lorry docked with the order not briefed: nobody loads it for a minute (${JSON.stringify(un)})`);
const br = await ev(LOAD => { const v = window.__iv, S = v.S; v.briefOrder(v.owner); let i = 0; for (; i < 2400 && S.bed < 1; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } const r = { bed:S.bed, secs:+(i * .05).toFixed(1) };
  for (let k = 0; k < 6000 && !S.order.ready; k++) { if (v.cardOpen) v.nextCard(); v.step(.05); } if (S.order.ready) v.signOrder(v.owner); for (let k = 0; k < 400; k++) v.step(.05); r.done = !S.order; return r; }, LOAD);
check(br.bed > 0 && br.done, `briefed: the loaders load it, and it ships (${JSON.stringify(br)})`);
// 3. Level 4: the forklift with a pallet of crates at the second saw likewise waits for the briefing
await ev(async () => { const v = window.__iv, S = v.S; v.hold = false; S.levelUp = true; await v.startLevel(3); while (v.cardOpen) v.nextCard(); v.closeOffice(); S.plots.north = { st:3 }; v.buyField(false); v.startPressBuild(false); v.finishPress(false);
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift(false); S.levelUp = true; await v.startLevel(4); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startSaw2Build(false); v.finishSaw2(false);
  v.hire('forklift'); v.closeOffice(); for (const st of S.staff) st.posted = true; while (v.cardOpen) v.nextCard(); v.hold = true; S.time = v.dayNo() * v.DAY_S + 30; for (let i = 0; i < 100; i++) v.step(.05); });
const fk = await ev(([LOAD, order, dockIt]) => { const v = window.__iv, S = v.S; order = eval(order); dockIt = eval(dockIt); if (S.order) { S.order.briefed = true; S.order.ready = true; v.signOrder(v.owner); for (let k = 0; k < 400; k++) v.step(.05); }
  S.pallet = 0; v.syncPallet(); S.lv4.pallet2 = 6; S.wh.c = 6; order(v, S); const steps = dockIt(v, S); const tasks = new Set(); let bed = 0, loading = new Set();
  for (let i = 0; i < 1200; i++) { if (v.cardOpen) v.nextCard(); S.lv4.pallet2 = Math.max(S.lv4.pallet2, 6); v.step(.05); tasks.add(v.fork.task); bed = Math.max(bed, S.bed); for (const c of v.staffOf('loader')) if (LOAD.includes(c.task)) loading.add(c.st.name + ':' + c.task); }
  const before = { level:S.level, docked:v.truck.state, steps, fork:!!v.fork.o, tasks:[...tasks], bed, loading:[...loading] };
  v.briefOrder(v.owner); const t2 = new Set(); let i = 0; for (; i < 2400 && S.bed < 1; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); t2.add(v.fork.task); }
  return { before, after:{ tasks:[...t2], bed:S.bed, secs:+(i * .05).toFixed(1) } }; }, [LOAD, order.toString(), dockIt.toString()]);
check(fk.before.level === 4 && fk.before.docked === 'docked' && fk.before.fork && !fk.before.tasks.some(t => ['cratesTruck', 'whTruck'].includes(t)) && fk.before.bed === 0 && !fk.before.loading.length, `Level 4: with the order not briefed the forklift and the loaders leave the lorry alone (${JSON.stringify(fk.before)})`);
check(fk.after.bed > 0, `briefed: the lorry is loaded (${JSON.stringify(fk.after)})`);
check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
