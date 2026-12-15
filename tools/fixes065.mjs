// Build 0.56: the user asked for their old people back (the crew and owner of 0.52) with everything else still HD.
//  1. A new game: the crate machine, the generator and the workshop are HD; the owner and the crew are the old people
//     (owner, worker), the HD people's files are never parsed, and the furniture, seats and name tags are the old sizes.
//  2. They walk at the 0.55 pace (a new loader 1.4 m/s, the owner 1.5, nobody over a brisk 2.4), their legs turning at
//     that pace in the same ratio as in 0.52 (the crew's walk 2.2 m a cycle of rate, the owner's 2.72): the old people
//     unchanged, as the user asked, only slower.
//  3. 80 s of Level 2 at work: nobody moves at a run. Settings no longer says the people are part of HD.
//  4. ?hdpeople=1 still shows the HD people (their tests use it). Phone pictures of the yard.
//   node tools/fixes065.mjs <url of game/index.html> [outDir]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f65'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(q = '', dpr = 1){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:dpr });
  await p.setRequestInterception(true);
  p.on('request', r => { const x = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (x.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', x.slice(pre.length))) });
    if (x.includes('fonts.g') || x.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
  p.ev = (f, a) => p.evaluate(f, a);
  await p.goto(url + q, { waitUntil:'domcontentloaded', timeout:300000 });
  await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
  await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); for (const [id] of v.folk) S.met[id] = true; });
  return p;
}

// ---- 1. a new game: HD machines, the old people ------------------------------------------------------------------------
const p = await page('', 2);
const st = await p.ev(() => { const v = window.__iv, M = v.M;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); const crew = [...v.staffObj.values()];
  return { hd:v.hdOn(), saw:!!(M.saw && v.isHD(M.saw)), gen:!!(M.gen && v.isHD(M.gen)), ws:!!(M.workshop && v.isHD(M.workshop)), peopleHD:v.peopleHD, owner:v.owner.model,
    crew:crew.map(c => c.model), hdParsed:!!(v.A.worker_hd || v.A.owner_hd), tag:v.tagLift(), sit:v.sitDY(v.owner) }; });
check(st.hd && st.saw && st.gen && st.ws, `HD stays on for the machines and buildings (crate machine ${st.saw}, generator ${st.gen}, workshop ${st.ws})`);
check(st.peopleHD === false && st.owner === 'owner' && st.crew.length >= 2 && st.crew.every(m => m === 'worker'), `the owner and the crew are the old people (${st.owner}; ${st.crew.join(', ')})`);
check(!st.hdParsed && st.tag === 0 && st.sit === 0, `the HD people's files are never parsed; name tags and seats at the old sizes (tag lift ${st.tag}, seat ${st.sit})`);

// ---- 2. the old people walk at the 0.55 pace, legs in step ------------------------------------------------------------
// the ankle: the end of the shin bone (0.205 m along it). On the floor (its lowest quarter) it should hardly move.
const gait = await p.ev(() => { const v = window.__iv, T = v.THREE, dt = 1 / 60; v.hold = true;
  const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.state = 'test';
  const bones = n => { let b = null; c.o.traverse(o => { if (o.isBone && o.name.replace(/[^a-zA-Z.]/g, '').toLowerCase() === n) b = o; }); return b; };
  const shins = [bones('shin.l') || bones('shinl'), bones('shin.r') || bones('shinr')];
  const go = () => { c.o.position.set(-2, 0, 6); v.goTo(c, 14, 6); let t = 0, x0 = null; const tr = [[], []];
    while (t < 3.5) { v.walk(c, dt); c.mixer.update(dt); c.o.updateMatrixWorld(true);
      if (t > 1) { if (x0 == null) x0 = [c.o.position.x, t]; shins.forEach((s, i) => { const a = s.localToWorld(new T.Vector3(0, .205, 0)); tr[i].push([a.x, a.y, c.o.position.x]); }); }
      t += dt; }
    const sp = (c.o.position.x - x0[0]) / (t - x0[1]);
    const slide = tr.map(pts => { const ys = pts.map(q => q[1]).sort((a, b) => a - b), lo = ys[Math.floor(ys.length * .25)]; let s = 0, n = 0;
      for (let i = 1; i < pts.length; i++) if (pts[i][1] <= lo && pts[i - 1][1] <= lo) { s += Math.abs(pts[i][0] - pts[i - 1][0]) / dt; n++; } return n ? s / n : 0; });
    return { v:+sp.toFixed(2), rate:+c.action.timeScale.toFixed(2), clip:c.clip, slide:+(Math.max(...slide) / sp).toFixed(2), found:shins.every(Boolean) }; };
  const r = { lv1:go() }; const lv = c.st.lv, hands = v.S.up.hands; c.st.lv = 25; v.S.up.hands = 3; r.top = go(); c.st.lv = lv; v.S.up.hands = hands; return r; });
check(gait.lv1.found, 'the old rig\'s shins found');
check(Math.abs(gait.lv1.v - 1.4) < .12 && gait.lv1.clip === 'walk', `a new loader walks at an ordinary 1.4 m/s (${gait.lv1.v} m/s, ${gait.lv1.clip} at rate ${gait.lv1.rate})`);
check(gait.top.v > 1.6 && gait.top.v < 2.45, `fully trained with the best gloves, a brisk walk, not a run (${gait.top.v} m/s, rate ${gait.top.rate})`);
check(Math.abs(gait.lv1.rate - gait.lv1.v / 2.2) < .05 && Math.abs(gait.top.rate - gait.top.v / 2.2) < .06, `their legs keep the 0.52 step: the walk turns at the pace over 2.2 m (rate ${gait.lv1.rate} at ${gait.lv1.v} m/s, ${gait.top.rate} at ${gait.top.v})`);
const own = await p.ev(() => { const v = window.__iv, o = v.owner, dt = 1 / 30, S = v.S;
  const go = () => { o.o.position.set(-4, 0, 5); o.faceNow(Math.PI / 2); v.keys.clear(); v.keys.add('d'); let t = 0, x0 = null;
    while (t < 2.5) { v.step(dt); if (t > 1 && x0 == null) x0 = [o.o.position.x, t]; t += dt; if (o.o.position.x > .4) { o.o.position.x = -4; x0 = null; } }
    const r = { v:x0 ? +((o.o.position.x - x0[0]) / (t - x0[1])).toFixed(2) : 0, clip:o.clip, rate:+o.action.timeScale.toFixed(2) }; v.keys.clear(); for (let i = 0; i < 5; i++) v.step(dt); return r; };
  const r = { base:go() }; S.up.boots = 5; S.skills.walk = 3; r.top = go(); S.up.boots = 0; S.skills.walk = 0; return r; });
check(Math.abs(own.base.v - 1.5) < .12 && own.base.clip === 'walk' && Math.abs(own.base.rate - own.base.v / 2.72) < .05, `the owner at full stick walks at 1.5 m/s, legs at his pace (${own.base.v} m/s, rate ${own.base.rate})`);
check(own.top.v < 2.45 && own.top.v > 2.0, `in the best boots with the walking skill, 2.4 m/s at most (${own.top.v} m/s)`);
const hdRow = await p.ev(async () => { const s = await (await fetch('game.js')).text(); return (s.match(/HD machines <small>\(([^)]*)\)/) || [, ''])[1]; });
check(hdRow && !/people/i.test(hdRow), `Settings: "HD machines" no longer lists the people (${hdRow})`);
check(p.errs.length === 0, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));

// ---- 3. Level 2 at work: nobody runs; pictures --------------------------------------------------------------------------
const l2 = await p.ev(async () => { const v = window.__iv, S = v.S; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true;
  for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startMillBuild(false); v.finishMill(false);
  v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.time = v.dayNo() * v.DAY_S + 60; v.hold = true;
  const dt = 1 / 30, top = new Map(), last = new Map(), clips = new Map(); let moving = 0;
  for (let i = 0; i < 2400; i++) { if (v.cardOpen) v.nextCard(); if (S.call) v.acceptCall(); v.step(dt);
    for (const c of [...v.staffObj.values(), ...v.temps, v.owner]) { if (!c || !c.o.visible) continue; const k = c.st ? c.st.name : 'owner'; clips.set(c.clip, (clips.get(c.clip) || 0) + 1);
      if (i % 30 === 0) { const p0 = last.get(c), q = c.o.position; if (p0) { const sp = Math.hypot(q.x - p0.x, q.z - p0.z); if (sp > .5) moving++; if (sp < 6) top.set(k, Math.max(top.get(k) || 0, sp)); } last.set(c, { x:q.x, z:q.z }); } } }
  return { top:[...top].map(([k, x]) => [k, +x.toFixed(2)]), moving, clips:Object.fromEntries(clips), models:[...v.staffObj.values()].map(c => c.model) }; });
const fastest = Math.max(...l2.top.map(x => x[1]));
check(l2.moving > 15 && fastest < 2.5 && l2.models.every(m => m === 'worker'), `80 s of Level 2 at work, the old people: nobody moves at a run (fastest over a second ${fastest} m/s; ${l2.top.map(x => x.join(' ')).join(', ')})`);
const shot = async (name, at, eye) => { const u = await p.ev(([at, eye]) => { const v = window.__iv, T = v.THREE, cam = new T.PerspectiveCamera(36, 390 / 844, .1, 200);
    cam.position.set(at[0] + eye[0], eye[1], at[1] + eye[2]); cam.lookAt(at[0], .7, at[1]); v.renderer.render(v.scene, cam); return v.renderer.domElement.toDataURL('image/png'); }, [at, eye]);
  fs.writeFileSync(path.join(outDir, name), Buffer.from(u.split(',')[1], 'base64')); };
await p.ev(() => { const v = window.__iv; for (let i = 0; i < 300; i++) v.step(1 / 30); });
const who = await p.ev(() => { const v = window.__iv; return [...v.staffObj.values()].map(c => [c.o.position.x, c.o.position.z]); });
await shot('l2_yard.png', who[0] || [6, 6], [4, 6, 9]);
await shot('l2_close.png', who[1] || who[0] || [6, 6], [1.6, 2.2, 3.2]);
check(p.errs.length === 0, 'no errors at Level 2' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 4. ?hdpeople=1 still shows the HD people ---------------------------------------------------------------------------
const q = await page('?hdpeople=1');
const hq = await q.ev(() => { const v = window.__iv; return { peopleHD:v.peopleHD, owner:v.owner.model }; });
check(hq.peopleHD === true && hq.owner === 'owner_hd', `?hdpeople=1: the HD people (${hq.owner})`);
check(q.errs.length === 0, 'no errors with ?hdpeople=1' + (q.errs.length ? ': ' + q.errs.slice(0, 3).join(' | ') : ''));
await q.close();

await b.close();
console.log(fail.length ? `FAILED ${fail.length}` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
