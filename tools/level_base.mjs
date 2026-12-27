// What the Level 10 and later tests share: a browser on the game, a works built up level by level to the end of Level 9 (or a
// saved one, IV_SAVE9=<localStorage dump>), and the helpers that play it: run, day, card, press, reload, shot.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
// fast: the page draws only while a picture is taken, and loads in a small window; between the runs the works stand still
export async function openWorks(url, out, save9 = process.env.IV_SAVE9, { fast = false } = {}){
  fs.mkdirSync(out, { recursive:true });
  const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); const view = big => p.setViewport(big ? { width:900, height:1100, deviceScaleFactor:+(process.env.IV_DSF || 1) } : { width:360, height:440, deviceScaleFactor:.5 }); await view(!fast);
  await p.setRequestInterception(true);
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
    if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
  await p.evaluateOnNewDocument(s => { try { if (sessionStorage.seeded) return; sessionStorage.seeded = 1; localStorage.clear(); if (s) for (const [k, q] of Object.entries(JSON.parse(s))) localStorage.setItem(k, q); } catch(e){} }, save9 && save9 !== 'new' ? fs.readFileSync(save9, 'utf8') : null);
  if (fast) await p.evaluateOnNewDocument(() => { window.__ivQuiet = true; });
  const ready = () => Promise.race([new Promise((_, no) => p.once('pageerror', e => no(new Error('the page does not load: ' + e.message)))), p.waitForFunction(fast ? 'window.__iv && window.__iv.owner' : 'window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000, polling:fast ? 50 : 'raf' })]);
  await p.goto(url, { waitUntil:'domcontentloaded' }); await ready();
  const ev = (f, a) => p.evaluate(f, a), wait = ms => new Promise(r => setTimeout(r, ms));
  const fail = [], t0 = Date.now(); const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what + (process.env.IV_TIME ? `   [${Math.round((Date.now() - t0) / 1000)} s]` : '')); if (!ok) fail.push(what); };
  // secs of play in 20ths of a second, or until cond is true; the owner's daily chores (calls, briefings, signatures, stock) are done
  const run = (secs, cond) => ev(([secs, cond, fast]) => { const v = window.__iv, S = v.S, f = cond ? new Function('v', 'S', 'return ' + cond) : null; v.hold = true; let t = 0;
    while (t < secs) { if (v.cardOpen && S.gus.party === 3 && !S.gus.gift) v.giveGift('clock'); if (v.cardOpen && !window.__keep) v.nextCard(); if (S.call) { if (S.call.dock === 2) v.acceptCall2(S.call), S.call = null; else v.acceptCall(); v.closeOffice(); } if (S.order && !S.order.briefed) v.briefOrder(null);
      if (!window.__nosign) { if (S.order && S.order.ready && v.truck.state === 'docked' && !v.trip) v.signOrder(v.owner); if (S.order2 && S.order2.ready && v.truckB.state === 'docked') v.signOrder2(v.owner); }
      if (!window.__nobuy) { if (S.store < 12 && !S.delivery) v.orderTimber(24); if (S.coils < 3 && !S.delivery) v.orderSteel(4); } window.__each && window.__each(v); v.step(.05); t += .05; if (f && f(v, S)) break; }
    v.hold = fast; return t; }, [secs, cond, fast]);
  // 'new': a new game, the film skipped and the first lessons behind it, with a crew: Level 1 as it is (build 0.72; without a save the works is built up to Level 9)
  if (save9 === 'new') await p.evaluate(async () => { const v = window.__iv, S = v.S; for (let i = 0; i < 40 && v.PRO; i++) { v.proSkip(); await new Promise(r => setTimeout(r, 100)); } while (v.cardOpen) v.nextCard();
    S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 3e4; v.applyRestore('yard', false); v.hire('operator'); v.hire('loader'); for (const st of S.staff) st.posted = true; v.closeOffice(); while (v.cardOpen) v.nextCard(); });
  if (!save9) await p.evaluate(async () => { const v = window.__iv, S = v.S, post = () => { v.closeOffice(); for (const st of S.staff) st.posted = true; }, cards = () => { while (v.cardOpen) v.nextCard(); }; cards();
    S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 3e6; S.rep = 78; S.orderSeq = 8; S.delivered = 8; S.sales.told = true; v.evNext = 1e9; v.setWx('clear');
    v.applyRestore('yard', false); v.hire('operator'); v.hire('loader'); post(); S.levelUp = true; await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); post(); v.applyRestore('hatch', false);
    S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); cards(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.hire('helper'); post();
    S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); S.levelUp = true; await v.startLevel(4); cards(); v.startSaw2Build(false); v.finishSaw2(false); v.hire('operator'); v.hire('loader'); post(); S.plots.road = { st:3 }; v.finishPlot('road', false);
    S.levelUp = true; await v.startLevel(5); cards(); S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); v.hire('operator'); v.hire('loader'); v.hire('mechanic'); post(); S.gus.retired = true; S.perks.freeClerk = true; S.shipped = 1990;
    v.openOfficePlot(false); v.startOfficeBuild(false); S.levelUp = true; await v.startLevel(6); cards(); v.openOffices && v.openOffices(false); v.hire('clerk'); v.hire('forklift'); post(); for (const k of ['saw', 'pipe', 'tool']) v.finishRefit(k, false); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false);
    S.levelUp = true; await v.startLevel(7); cards(); v.applyRestore('clock', false); v.buildDockLamps(); S.levelUp = true; await v.startLevel(8); cards();
    S.l8.scrap = 30; S.l8.ore = 30; v.applyRestore('hd', true); v.applyRestore('furnace', true); v.hire('operator'); v.hire('operator'); v.hire('foreman'); v.hire('forklift'); post(); S.l8.zonesShown = true; v.chooseStore('B'); v.applyRestore('bus', false); for (const id of ['counter', 'urn', 'awning', 'bell', 'window', 'lamps', 'canopy']) v.applyRestore(id, false);
    if (S.l8.krane) S.l8.krane.st = 3; S.l8.plot = true; cards(); v.setWx('clear'); v.hold = true; for (let i = 0; i < 200 || (i < 4000 && !v.M.store8); i++) { cards(); v.step(.05); } if (!v.M.store8) throw new Error('the beam store was not finished'); v.rebuildNav();
    S.cash = 3e6; S.mains = { st:3, t:0 }; S.levelUp = true; await v.startLevel(9); cards(); S.l9.convOpen = true; v.hireDoris(); for (const r of ['helper', 'helper', 'loader', 'loader']) v.hire(r); post(); for (const k of ['conv1', 'conv2', 'conv3']) v.applyRestore(k, false); S.l9.storm = 3; S.l9.quill = 1; S.store = 48; S.coils = 12; });
  const dump = () => ev(() => { window.__iv.save(); return JSON.stringify(Object.fromEntries(Object.entries(localStorage))); });
  const load = async s => { await ev(s => { window.__iv.save = () => {}; localStorage.clear(); for (const [k, q] of Object.entries(JSON.parse(s))) localStorage.setItem(k, q); Storage.prototype.setItem = function(){}; }, s); await p.reload({ waitUntil:'domcontentloaded' }); await ready(); await ev(() => { window.__iv.hold = true; }); };
  const reload = async () => load(await dump());
  // a level begun at seven in the morning, whatever the hour the last one ended
  const startAt = n => ev(async n => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.time = v.dayNo() * 600 + 2; if (S.day) S.day.closing = null; S.levelUp = true; S.nextLevel = 0; await v.startLevel(n); while (v.cardOpen) v.nextCard(); v.closeOffice(); for (const st of S.staff) st.posted = true; if (S.restored.late10 && S.met && v.TR) S.met.nell = true; /* 0.75: whose night driver would come by one morning and hold the game with her card */ }, n);
  // the calendar moved on to a weekday (0 = Monday) and a minute of the day, without playing the days between
  const day = (wd, min) => ev(([wd, min]) => { const v = window.__iv, S = v.S, d = v.dayNo(); const c = v.calDay(d); S.cal.off = c + (wd - c % 5 + 5) % 5 - d; S.time = d * 600 + min; S.day.n = d; S.day.closing = null; }, [wd, min]);
  const card = () => ev(() => window.__iv.cardOpen ? (document.getElementById('storyBody') || {}).innerText || '' : '');
  const press = sel => ev(sel => { const q = document.querySelector('#storyBody ' + sel); if (!q) return false; q.click(); return true; }, sel);
  const office = (tab, sel) => ev(([tab, sel]) => { const v = window.__iv; v.openOffice(tab); const q = sel && document.querySelector('#offBody ' + sel); const txt = document.getElementById('offBody').innerText; if (q && !q.disabled) q.click(); v.closeOffice(); return sel ? !!(q && !q.disabled) : txt; }, [tab, sel]);
  const keep = on => ev(on => { window.__keep = on; }, on);
  // play until a card that reads like this one is open (the day's own cards that come first are closed on the way)
  const cardLike = async (re, secs = 40) => { await keep(true); for (let i = 0; i < 12; i++) { await run(secs, 'v.cardOpen'); const c = await card(); if (re.test(c)) return true; if (!c) break; await ev(() => window.__iv.nextCard()); } console.log('  last card:', (await card()).slice(0, 80)); return false; };
  const shot = async (name, x, z, zoom = 1.4) => { if (fast) await view(true); await ev(([at, zoom]) => { const v = window.__iv; v.hold = false; v.camLock = at; v.camZoom = zoom; window.__f0 = v.frames; }, [[x, z], zoom]); await wait(fast ? 900 : 2600); await p.waitForFunction('window.__iv.frames > window.__f0 + 4', { timeout:120000 }); await p.screenshot({ path:path.join(out, name + '.png') }); await ev(() => { window.__iv.camLock = null; window.__iv.camZoom = 1; window.__iv.hold = true; }); if (fast) await view(false); };
  const done = async () => { const jams = await p.evaluate(() => { const v = window.__iv; return v && v.L13 && v.L13.G.jams || []; }).catch(() => []); if (jams.length) check(false, 'a vehicle had to be helped out of a jam: ' + jams.slice(0, 3).join(' | ')); check(!errs.length, 'no page errors' + (errs.length ? ': ' + errs.slice(0, 4).join(' | ') : '')); console.log(fail.length ? `\n${fail.length} FAILED` : '\nCLEAN'); await b.close(); process.exit(fail.length ? 1 : 0); };
  return { fails:fail, b, p, view, ev, wait, check, run, dump, load, reload, startAt, day, card, press, office, keep, cardLike, shot, done, errs };
}
