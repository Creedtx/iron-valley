// The opening film (build 0.42, plans/prologue_script.md). A new game opens on it; this test asks for it with
// ivPrologue=force (automated browsers keep the old opening unless asked).
//   play: the film plays through (the letter is read when it opens); screenshots of every scene; then the end state, and
//         the first crate of the first order must come within 30 s of game time after the film
//   skip: SKIP at every scene, 0 to 8, each on a new game; every skip must land on the same end state
//   old:  an old save (the letter read) never sees the film; a game without the film still opens on the letter
// usage: node tools/prologue.mjs <url> <outdir> [play|skip|old|all] [width height]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out = '/tmp/prologue', mode = 'all', W = '390', H = '844'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
const wait = ms => new Promise(r => setTimeout(r, ms));
let fails = 0; const ok = (c, msg) => { console.log((c ? 'PASS ' : 'FAIL ') + msg); if (!c) fails++; return c; };
async function open(w, h, setup){
  const p = await b.newPage(); await p.setViewport({ width:+w, height:+h, deviceScaleFactor:1 });
  await p.setRequestInterception(true);
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
    if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push('pageerror: ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !m.text().startsWith('Failed to load resource')) p.errs.push(m.text().slice(0, 240)); });   // the fonts this test blocks
  await p.evaluateOnNewDocument(setup); await p.goto(url, { waitUntil:'domcontentloaded' });
  await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:400000 });
  return p;
}
const force = () => { try { localStorage.clear(); localStorage.setItem('ivPrologue', 'force'); } catch(e){} window.__ivNoBake = true; };
const film = p => p.evaluate(() => { const R = window.__iv.PRO; return R ? { t:R.t, sc:R.scene, line:R.line ? R.line.text : null, card:window.__iv.cardOpen, au:!!(R.au && R.mu && R.mu.bar > 0 && window.__iv.audio === 'running') } : null; });
const readLetter = p => p.evaluate(() => { const bt = document.querySelector('#storyBody .btn.primary'); if (bt) bt.click(); else window.__iv.nextCard(); });
// the state the film ends in, whether it played out or was skipped
async function endState(p, tag, natural){
  await wait(2500);
  // a slow machine draws a few frames a second: wait for the hand-over to settle (the film gone, the HUD faded in, the hint redrawn)
  await p.waitForFunction(() => { const v = window.__iv, hud = document.getElementById('hud'); return !v.PRO && !document.getElementById('pro') && hud && +getComputedStyle(hud).opacity > .95 && /Answer the phone/.test((document.getElementById('objT') || {}).textContent || ''); }, { timeout:20000, polling:250 }).catch(() => {});
  if (natural) await p.waitForFunction('!window.__iv.proTail', { timeout:120000 }).catch(() => {});
  const e = await p.evaluate(() => { const v = window.__iv, S = v.S, g = v.folkMap.get('gus'), hud = document.getElementById('hud');
    return { PRO:!!v.PRO, PROB:!!v.PROB, set:!!v.scene.getObjectByName('prologue'), el:!!document.getElementById('pro'), cine:document.body.classList.contains('cine'), letter:S.letter, met:!!S.met.gus, prologue:S.prologue, call:!!(S.call || S.order),
      gates:v.gateRot, open:v.M.gateLeaves.map(L => +L.open.toFixed(2)), owner:[v.owner.o.position.x, v.owner.o.position.z], ownerVis:v.owner.o.visible, gus:g ? [g.o.position.x, g.o.position.z] : null, gusVis:g ? g.o.visible : false, home:v.P.gus,
      power:v.powerOn(), errors:S.errors || 0, obj:(document.getElementById('objT') || {}).textContent || '', hud:hud ? +getComputedStyle(hud).opacity : 0, card:v.cardOpen, fog:v.scene.fog ? v.scene.fog.far : null }; });
  ok(!e.PRO && !e.PROB && !e.set && !e.el && !e.cine, `${tag}: the film is gone (set, overlay, bars) ${JSON.stringify([e.PRO, e.PROB, e.set, e.el, e.cine])}`);
  ok(e.letter && e.met && e.prologue === 1, `${tag}: the letter read, Gus met, the film marked seen`);
  ok(e.call, `${tag}: the phone is ringing (the first call is waiting)`);
  ok(e.gates.every((r, i) => Math.abs(r - e.open[i]) < .02), `${tag}: both gates open ${JSON.stringify(e.gates)}`);
  ok(e.ownerVis && (natural ? Math.hypot(e.owner[0] - .55, e.owner[1] - 5.55) < 1.5 : Math.hypot(e.owner[0] - .55, e.owner[1] - 5.55) < .05), `${tag}: the owner is in the yard by the crate machine ${e.owner.map(x => x.toFixed(2))}`);
  ok(e.gus && e.gusVis && Math.hypot(e.gus[0] - e.home[0], e.gus[1] - e.home[1]) < .4, `${tag}: Gus is at his spot by the workshop ${e.gus && e.gus.map(x => x.toFixed(2))}`);
  ok(e.power, `${tag}: Old Faithful is running (power on)`);
  ok(/Answer the phone/.test(e.obj), `${tag}: the first hint reads "${e.obj}"`);
  ok(e.hud > .95 && !e.card, `${tag}: the HUD is back and no card is open (HUD ${e.hud.toFixed(2)}, card ${e.card})`);
  ok(e.errors === 0 && !p.errs.length, `${tag}: no errors ${p.errs.slice(0, 3).join(' | ')}`);
  return e;
}
// after the film: walk to the office phone, take the order, walk to the crate machine; the first crate within 30 s of game time
async function firstCrate(p){
  const t0 = await p.evaluate(() => window.__iv.S.time);
  await p.evaluate(() => { window.__iv.speed = 2; });
  const route = to => p.evaluate(to => { const v = window.__iv, o = v.owner; o.autoPath = v.findPath(o.o.position.x, o.o.position.z, to[0], to[1]); o.stepTo = null; }, to);
  const near = (to, d) => p.evaluate(([to, d]) => { const o = window.__iv.owner.o.position; return Math.hypot(o.x - to[0], o.z - to[1]) < d; }, [to, d]);
  const P = await p.evaluate(() => window.__iv.P);
  // at the desk the game opens the office (the phone) and the owner stops there: that is arriving
  await route(P.deskRing); for (let i = 0; i < 400 && !(await near(P.deskRing, .5)) && !(await p.evaluate(() => window.__iv.officeOpenNow)); i++) await wait(150);
  await p.evaluate(() => { const v = window.__iv; if (v.S.call) v.acceptCall(); v.closeOffice(); if (v.cardOpen) v.nextCard(); });
  await route(P.op); let cut = false;
  for (let i = 0; i < 900; i++) { cut = await p.evaluate(() => { const v = window.__iv; if (v.cardOpen) v.nextCard(); return !!(v.S.order && v.S.order.cut >= 1); }); if (cut) break; await wait(150); }
  const dt = (await p.evaluate(() => window.__iv.S.time)) - t0;
  ok(cut && dt <= 30, `the first crate came ${dt.toFixed(1)} s (game time) after the film`);
}

if (mode === 'play' || mode === 'all') {
  const p = await open(W, H, force);
  ok(await p.evaluate(() => !!window.__iv.PRO && document.body.classList.contains('cine')), 'play: a new game opens on the film');
  await wait(800); await p.screenshot({ path:path.join(out, 'p0_title.png') });
  const f0 = await film(p);   // scene 0 is the title, up until the tap and gone the frame after it: seen here, before the tap
  await p.evaluate(() => { window.__iv.speed = 3; window.__iv.proTap(); });
  const seen = new Set(f0 && f0.sc === 0 && f0.t > 0 ? [0] : []), lines = []; let music = false, letter = false, t0 = Date.now(), lastT = -1, stuck = 0;
  while (Date.now() - t0 < 1200000) {
    const f = await film(p); if (!f) break;
    if (f.card) { letter = true; await p.screenshot({ path:path.join(out, 'p5_letter.png') }); await readLetter(p); continue; }
    if (f.line && !lines.includes(f.line)) lines.push(f.line); if (f.au) music = true;
    if (!seen.has(f.sc) && f.t > 0) { seen.add(f.sc); await wait(f.sc === 1 ? 1500 : 600); await p.screenshot({ path:path.join(out, `p${f.sc}.png`) }); }
    stuck = f.t === lastT ? stuck + 1 : 0; lastT = f.t; if (stuck > 200) { ok(false, 'play: the film stands still at ' + JSON.stringify(f)); break; }
    await wait(150);
  }
  ok([0, 1, 2, 3, 4, 5, 6, 7, 8].every(s => seen.has(s)), `play: every scene played (${[...seen].join(',')})`);
  ok(letter, 'play: the letter opened in the office');
  ok(music, 'play: the film\'s sound and music play (the audio bus and the bars of the theme)');
  const want = ['You\'ll be Walter\'s. You\'ve got his walk.', 'Mr Mallory?', 'Gus. Fifty-two years at these gates. Started the week he did.', 'Fourteen, I was. All elbows and no sense.', 'He wrote about you. Every Christmas.',
    'Did he now. Well. I kept her ticking for him.', 'She sticks. Squeeze through.', 'Lorries queued to the bridge once. Now it\'s me and the pigeons.', 'Every Monday I came in. Oiled the saw. Had a word with her.', 'With the saw?', 'She listens better than most.',
    'His keys are in the desk. I never had the heart.', 'Toffee? He always had a tin going.', 'There. Let the valley see we\'re open.', '"Mind the old generator." He means Old Faithful.', 'Does she bite?', 'Only on Mondays. Stand back.',
    'Fifty-two years, and she still makes me nervous.', 'Hear that? The office phone. First order in years.', 'Go on, Boss. It\'s your works now.'];
  const miss = want.filter(l => !lines.includes(l)); ok(!miss.length, `play: all ${want.length} lines of the script were said${miss.length ? ' (missing: ' + miss.join(' / ') + ')' : ''}`);
  await endState(p, 'play', true); await p.screenshot({ path:path.join(out, 'p9_game.png') });
  await firstCrate(p); await p.screenshot({ path:path.join(out, 'p10_first_crate.png') });
  // the film again from Settings: nothing in the game changes
  const before = await p.evaluate(() => { const v = window.__iv; return JSON.stringify([v.S.letter, v.S.order && v.S.order.cut, v.S.cash, v.gateRot]); });
  await p.evaluate(() => { const v = window.__iv; v.openOffice('charter'); }); await wait(500);
  const btn = await p.evaluate(() => { const b = document.querySelector('[data-replay]'); if (b) b.click(); return !!b; });
  ok(btn && await p.evaluate(() => !!window.__iv.PRO), 'replay: Settings > Opening film > Watch plays the film again');
  await p.evaluate(() => window.__iv.proTap()); await wait(4000); await p.evaluate(() => window.__iv.proSkip()); await wait(2500);
  const after = await p.evaluate(() => { const v = window.__iv; return JSON.stringify([v.S.letter, v.S.order && v.S.order.cut, v.S.cash, v.gateRot]); });
  ok(after === before && await p.evaluate(() => !window.__iv.PRO && window.__iv.owner.o.visible && !document.body.classList.contains('cine')), `replay: skipped, the game is as it was ${after}`);
  ok(!p.errs.length, 'play: no errors ' + p.errs.slice(0, 3).join(' | '));
  await p.close();
}
if (mode === 'skip' || mode === 'all') {
  for (let k = 0; k <= 8; k++) {
    const p = await open(200, 400, force); await wait(400);
    if (k > 0) { await p.evaluate(() => { window.__iv.speed = 4; window.__iv.proTap(); });
      let f = null; for (let i = 0; i < 4000; i++) { f = await film(p); if (!f) break; if (f.card) { await readLetter(p); continue; } if (f.sc > k || (f.sc === k && f.t > 0)) break; await wait(100); }
      await wait(500 + Math.random() * 1500); f = await film(p); if (f && f.card) await readLetter(p); }
    const at = await film(p); await p.evaluate(() => window.__iv.proSkip());
    await endState(p, `skip in scene ${k} (${at ? 'scene ' + at.sc + ' at ' + at.t.toFixed(1) + ' s' : 'over'})`, false);
    if (k === 3) { await p.screenshot({ path:path.join(out, 'k3_after_skip.png') }); await firstCrate(p); }
    await p.close();
  }
}
if (mode === 'old' || mode === 'all') {
  // a game without the film (an automated browser, or ivPrologue=off) opens on the letter as before
  const p = await open(200, 400, () => { try { if (!sessionStorage.getItem('s')) { sessionStorage.setItem('s', '1'); localStorage.clear(); localStorage.setItem('ivPrologue', 'off'); } } catch(e){} window.__ivNoBake = true; });
  await wait(1000); ok(await p.evaluate(() => !window.__iv.PRO && window.__iv.cardOpen && window.__iv.S.letter), 'old: without the film a new game opens on the letter');
  // a saved game that has read the letter never sees the film
  await p.evaluate(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); v.save(); localStorage.setItem('ivPrologue', 'force'); });
  await p.reload({ waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:400000 }); await wait(1000);
  ok(await p.evaluate(() => !window.__iv.PRO && !document.getElementById('pro')), 'old: a saved game never sees the film, even when asked for it');
  ok(!p.errs.length, 'old: no errors ' + p.errs.slice(0, 3).join(' | '));
  await p.close();
}
console.log(fails ? `${fails} FAILED` : 'ALL PASS');
await b.close(); process.exit(fails ? 1 : 0);
