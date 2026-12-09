// Build 0.42a (a player's report: "level 3 not open after level 2 completed"). Two ways a finished charter could fail to
// open the next level:
//  1. the last line ticked over on a path that never checked the charter (here the daily target's bonus, which pays into
//     the level's earnings): every line showed done and no level card came. The charter is now checked every game second.
//  2. the new level's models failed to load the morning it was due: the level was lost with the charter done. The load is
//     now tried again, and the level stays booked until it opens.
//   node tools/fixes051.mjs <url> [outDir]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|\[iv\] level 3/.test(m.text())) errs.push(m.text().slice(0, 300)); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
await p.goto(url, { waitUntil:'domcontentloaded' });
await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a), wait = ms => new Promise(r => setTimeout(r, ms));
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
// the game's own step() in chunks of ten game seconds, with the page free between chunks (a level loads its models then)
const chunk = gsecs => ev(gsecs => { const v = window.__iv; v.hold = true; let t = 0;
  while (t < gsecs) { if (v.cardOpen) { const B = document.getElementById('storyBody'), bt = B.querySelector('[data-next]') || B.querySelector('[data-pick]') || B.querySelector('button'); if (bt) bt.click(); if (v.cardOpen) v.nextCard(); continue; }
    if (!document.getElementById('levelup').hidden) break; const S = v.S; if (S.call) { v.acceptCall(); v.closeOffice(); } if (S.order && !S.order.briefed) v.briefOrder(null);
    v.step(.05); t += .05; }
  v.hold = false; }, gsecs);
const play = async (gsecs, cond) => { for (let t = 0; t < gsecs; t += 10) { if (cond && await ev(cond)) return true; await chunk(10); await wait(30); } return cond ? !!(await ev(cond)) : true; };
await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 20000; S.rep = 64; S.orderSeq = 6; S.delivered = 6; S.sales.told = true;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.evNext = 1e9; });
await ev(async () => { const v = window.__iv; if (!v.S.restored.yard) v.applyRestore('yard', false); v.S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.startMillBuild(false); v.finishMill(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); for (const st of v.S.staff) st.posted = true; });
await play(20);
check(await ev(() => window.__iv.S.level === 2 && !window.__iv.S.levelUp), 'level 2 is running, its charter not done');
// 1. every line but the money done, and the money $10 short, with nothing that checks the charter on its way
await ev(() => { const v = window.__iv, S = v.S; S.pshipped = (S.lv2.ps0 || 0) + 100; if (!S.restored.lanes) v.applyRestore('lanes', false); S.up.gen2 = Math.max(1, S.up.gen2 || 0); if (S.lv2.wh < 2) { v.startWhBuild(false); v.finishWh(false); } S.ontime = (S.lv2.ot0 || 0) + 6; S.rep = 66;
  S.day.target = { kind:'takings', need:1e9, bonus:0, done:true };   // today's own target out of the way: the test sets the one that finishes the charter
  S.earned = S.lv2.e0 + 9990; S.cashPile = 0; });
await play(3);
const short = await ev(() => { const v = window.__iv; return { up:v.S.levelUp, left:v.charter().filter(c => !v.lineDone(c)).map(c => c.id).join(), money:v.lineText(v.charter()[0]) }; });
check(!short.up && short.left === 'money', 'seven lines done, the money $10 short: no level card yet ' + JSON.stringify(short));
// the day's target is met (the takings): its bonus pays into the level's earnings and finishes the charter
await ev(() => { const S = window.__iv.S; S.day.target = { kind:'takings', need:1, bonus:50, done:false }; });
await play(3);
check(await ev(() => window.__iv.S.day.target.done && window.__iv.charter().every(window.__iv.lineDone)), 'the target bonus finishes the charter');
check(await ev(() => window.__iv.S.levelUp), 'the charter finished by a target bonus calls the level up (it used to wait for the next order)');
check(await p.waitForFunction(() => !document.getElementById('levelup').hidden, { timeout:30000 }).then(() => true, () => false), 'the level card comes up: "Open level 3"');
// 2. the morning Level 3 is due, its models fail to load the first time
const keep = await ev(() => { const M = window.IV_MODELS; window.__keepM = { tool_press:M.tool_press, level3:M.level3 }; delete M.tool_press; delete M.level3; return !!window.__keepM.level3; });
await p.click('#luOk'); await wait(600);
check(await ev(() => window.__iv.S.nextLevel === 3), 'Open level 3: the whistle goes early, Level 3 opens in the morning');
const due = await play(900, () => window.__iv.S.errors > 0 || window.__iv.S.level === 3);
check(due && await ev(() => window.__iv.S.level === 2 && window.__iv.S.nextLevel === 3 && window.__iv.S.levelUp), 'the models fail to load: Level 3 stays booked, the charter still done');
await ev(() => { Object.assign(window.IV_MODELS, window.__keepM); });
await p.waitForFunction('window.__iv.S.level === 3', { timeout:120000 }).catch(() => {});
check(await ev(() => window.__iv.S.level === 3 && !window.__iv.S.levelUp && window.__iv.S.nextLevel === 0), 'the load is tried again and Level 3 opens');
check(await ev(() => window.__iv.dateOf(window.__iv.calDay()) === 'Tuesday 5 June 1973'), 'on its own date, Tuesday 5 June 1973');
check(!errs.length, 'no other errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS');
await b.close(); process.exit(fail.length ? 1 : 0);
