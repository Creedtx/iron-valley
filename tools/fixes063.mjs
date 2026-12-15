// Build 0.54: the HD people move like people. The user: they did not walk or run smoothly, were not on the ground, and
// the game stuck a little going into a building.
//  - Going in: the faded walls' see-through shaders (and the phone's desk rings) are compiled up front, so walking into
//    a building compiles nothing.
//  - The walk, the carry and the run are solved frame by frame with the foot in stance planted (gait_hd.py) and keyed
//    on every frame; the game turns the legs at the pace each person moves (gaitTick), whoever moves them, and the
//    owner at full stick runs. Measured here on the skinned soles: a sole on the floor does not slide.
//  - Every clip stands on the floor by the body's real lowest point (the grounding pass), the run's flight above it.
//  - ?hd=0: the simpler people as before.
//   node tools/fixes063.mjs <url> [outDir]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f63'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(q, dpr = 1){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:dpr });
  await p.setRequestInterception(true);
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
    if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
  p.ev = (f, a) => p.evaluate(f, a);
  await p.goto(url + q, { waitUntil:'domcontentloaded', timeout:300000 }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
  await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); for (const [id] of v.folk) S.met[id] = true; });
  p.live = async n => { const f0 = await p.ev(() => { window.__iv.hold = false; return window.__iv.frames; }); const t0 = Date.now();
    while (Date.now() - t0 < 120000 && await p.ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 100)); await p.ev(() => { window.__iv.hold = true; }); };
  return p;
}
// the soles of a person: every point of the boots (skinned to the feet) that is on the floor (within 3 mm) at one
// sample and the next is measured for how far it moved along the ground (planted: nearly nothing; skating: the gap
// between the legs' pace and the body's). only(): sample just while this is true (walking), else start afresh.
const SOLE = `window.__sole = c => { const v = window.__iv, T = v.THREE, q = new T.Vector3(); let m = null;
  c.o.traverse(o => { if (o.isSkinnedMesh && o.visible && /body/.test(o.name)) m = o; });
  const feet = m.skeleton.bones.map((b, i) => /^foot.?[LR]$/i.test(b.name) ? i : -1).filter(i => i >= 0);
  const si = m.geometry.attributes.skinIndex, sw = m.geometry.attributes.skinWeight, idx = [];
  for (let i = 0; i < si.count; i++) { let w = 0; for (let k = 0; k < 4; k++) if (feet.includes(si.getComponent(i, k))) w += sw.getComponent(i, k); if (w > .9) idx.push(i); }
  let prev = null; const sp = [];
  return { n:idx.length, sample(dt, on = true){ if (!on) { prev = null; return; } c.o.updateMatrixWorld(true); m.skeleton.update(); const cur = new Map();
      for (const i of idx) { m.getVertexPosition(i, q); q.applyMatrix4(m.matrixWorld); if (q.y < .003) { cur.set(i, [q.x, q.z]); const p = prev && prev.get(i); if (p) sp.push(Math.hypot(q.x - p[0], q.z - p[1]) / dt); } }
      prev = cur; },
    stats(){ const a = sp.slice().sort((x, y) => x - y); return a.length ? { n:a.length, med:+a[a.length >> 1].toFixed(3), p90:+a[Math.floor(a.length * .9)].toFixed(3) } : { n:0 }; } }; };`;
const LOWS = `(c, clips) => { const v = window.__iv, T = v.THREE, q = new T.Vector3(), out = {}; let m = null;
  c.o.traverse(o => { if (o.isSkinnedMesh && o.visible && /body/.test(o.name)) m = o; });
  for (const clip of v.A[c.model].animations) { if (clips && !clips.includes(clip.name)) continue; c.mixer.stopAllAction(); const a = c.mixer.clipAction(clip); a.reset(); a.setEffectiveWeight(1); a.play(); const lows = [];
    for (let f = 0; f < 16; f++) { a.time = clip.duration * f / 16; c.mixer.update(0); c.o.updateMatrixWorld(true); m.skeleton.update(); let lo = 9;
      const g = m.geometry.attributes.position; for (let i = 0; i < g.count; i += 2) { m.getVertexPosition(i, q); q.applyMatrix4(m.matrixWorld); if (q.y < lo) lo = q.y; } lows.push(lo); }
    out[clip.name] = [Math.min(...lows), Math.max(...lows)].map(x => +x.toFixed(3)); }
  c.mixer.stopAllAction(); c.action = null; c.clip = null; return out; }`;

const p = await page('?hd=1&hdpeople=1');
await p.ev(SOLE);
// ---- 1. going into a building compiles nothing ---------------------------------------------------------------------
const progs = () => p.ev(() => window.__iv.renderer.info.programs.length);
await p.live(20);
const enter = async (label, at) => { await p.ev(at); await p.live(4); const n0 = await progs(); await p.live(30); const n1 = await progs();
  check(n1 === n0 || (n1 - n0) === 0, `${label}: walking in compiles no new shaders (${n1 - n0} new)`); };
await enter('the workshop', () => { const v = window.__iv; v.owner.o.position.set(v.P.workshop[0] + 2, 0, v.P.workshop[1] + 8); });
await p.ev(() => { const v = window.__iv; v.owner.o.position.set(v.P.workshop[0], 0, v.P.workshop[1]); });
const nIn0 = await progs(); await p.live(40); const nIn1 = await progs();
check(nIn1 === nIn0, `inside the workshop, the walls faded: no shader built on the way in (${nIn1 - nIn0} new)`);
check(await p.ev(() => { const v = window.__iv; return v.M.fade.filter(f => f.mats).every(f => f.mats.every(m => m.transparent)); }), 'the faded walls are see-through copies (the fade itself still works)');
await p.ev(() => { const v = window.__iv; v.owner.o.position.set(v.P.workshop[0] + 2, 0, v.P.workshop[1] + 8); }); await p.live(40);
check(await p.ev(() => window.__iv.M.fade.every(f => (f.a ?? 1) > .99)), 'outside again, the walls are solid');
{ const n0 = await progs(); await p.ev(() => { const v = window.__iv; v.newCall && v.newCall(); }); await p.live(20); const n1 = await progs();
  check(n1 === n0, `the phone ringing (the desk rings) compiles nothing new (${n1 - n0})`); }
await p.ev(() => { const v = window.__iv; v.S.call = null; });

// ---- 2. the clips stand on the floor --------------------------------------------------------------------------------
const lows = await p.ev(`(() => { const v = window.__iv; const m = v.makeChar('worker', 0, -40, { parts:['hair_short'] }), w = v.makeChar('worker', 3, -40, { parts:['hair_pony'] });
  const f = ${LOWS}; const r = { man:f(m), woman:f(w) }; m.o.removeFromParent(); w.o.removeFromParent(); return r; })()`);
for (const who of ['man', 'woman']) { const L = lows[who], tol = who === 'man' ? .012 : .02;
  const ground = Object.entries(L).filter(([k]) => !['drive', 'cheer', 'sit'].includes(k));   // 0.55: the brisk walk in place of the run, on the floor like the walk
  check(ground.every(([, [lo, hi]]) => lo > -tol && lo < tol), `${who}: every standing clip touches the floor and never sinks through it (${ground.map(([k, [lo]]) => k + ' ' + lo).join(', ')})`);
  check(L.cheer[0] > -tol, `${who}: the cheer's jump lands on the floor, not in it (${L.cheer})`);
  check(L.sit[0] > -tol, `${who}: seated, the feet rest on the floor (${L.sit})`); }
check(['walk', 'carry', 'brisk', 'carry2', 'hold'].every(n => lows.man[n]) && !lows.man.run, 'the HD people have a walk, a carry, a brisk walk and its carry, and a stand with a load (0.55: no run)');

// ---- 3. the feet stay planted ---------------------------------------------------------------------------------------
await p.ev(() => { const v = window.__iv; for (const r of ['operator', 'loader']) v.hire(r); v.closeOffice(); v.hold = true; });
// a crew member on a path, at the crew's pace (walked as the game walks them, the legs as the game turns them)
const crew = await p.ev(() => { const v = window.__iv, c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.state = 'test';
  c.o.position.set(-2, 0, 6); v.goTo(c, 14, 6); const s = window.__sole(c), dt = .02; let t = 0, clips = new Set();
  while (t < 3) { const d0 = c.dir; v.walk(c, dt); v.gaitTick(c, dt); c.mixer.update(dt); s.sample(dt, Math.abs(c.dir - d0) < .01); clips.add(c.clip); t += dt; }   // walking on, not turning a corner
  return { ...s.stats(), clips:[...clips], rate:+c.action.timeScale.toFixed(2), v:+c.gait.v.toFixed(2), n0:s.n }; });
check(crew.n0 > 40 && crew.n > 50, `the soles are found and touch the floor (${crew.n0} boot points, ${crew.n} samples)`);
check(crew.med < .05 && crew.p90 < .3 && Math.abs(crew.rate - crew.v / (crew.clips.includes('brisk') ? 1.95 : 1.4)) < .05, `a crew member walking a path at ${crew.v} m/s (legs at ${crew.rate}): the sole on the floor stays put (median ${crew.med} m/s, 90% ${crew.p90}; the 0.53 walk skated)`);
// anyone moved at a pace of their own while some code asks for the walk at a rate of its own (folkGo asked sp/1.6)
const folk = await p.ev(() => { const v = window.__iv, c = v.makeChar('worker', 0, 8, { parts:['hair_short', 'hat_cap'] }); c.faceNow(Math.PI / 2); const s = window.__sole(c), dt = .02; let t = 0;
  while (t < 3) { c.o.position.x += 1.1 * dt; c.play('walk', 1.1 / 1.6); v.step(dt); s.sample(dt); t += dt; }
  const r = { ...s.stats(), rate:+c.action.timeScale.toFixed(2) }; c.o.removeFromParent(); return r; });
check(folk.med < .05 && folk.p90 < .3 && Math.abs(folk.rate - 1.1 / 1.4) < .06, `a passer-by at 1.1 m/s: the legs turn at 0.79 (not the caller's 0.69) and the sole stays put (median ${folk.med}, 90% ${folk.p90}, rate ${folk.rate})`);
const woman = await p.ev(() => { const v = window.__iv, c = v.makeChar('worker', 0, 9, { parts:['hair_pony'] }); c.faceNow(Math.PI / 2); const s = window.__sole(c), dt = .02; let t = 0;
  while (t < 3) { c.o.position.x += 1.8 * dt; c.play('walk'); v.step(dt); s.sample(dt); t += dt; }
  const r = { ...s.stats(), rate:+c.action.timeScale.toFixed(2), clip:c.clip }; c.o.removeFromParent(); return r; });
check(woman.clip === 'brisk' && woman.med < .05 && woman.p90 < .3 && Math.abs(woman.rate - 1.8 / (1.95 * .93)) < .06, `a woman (drawn at .93) at 1.8 m/s walks briskly, her stride hers (${woman.clip} at ${woman.rate}), her sole stays put (median ${woman.med}, 90% ${woman.p90})`);

// ---- 4. the owner: full stick walks (0.55: 1.5 m/s); in good boots, a brisk walk; the change keeps the stride's phase --
const ownRun = boots => p.ev(b => { const v = window.__iv, o = v.owner, dt = .02; v.S.up.boots = b; o.o.position.set(-4, 0, 5); o.faceNow(Math.PI / 2); v.keys.clear(); v.keys.add('d');
  const s = window.__sole(o); let t = 0, ph = null; const seen = [];
  while (t < 3) { const was = o.clip, wt = o.action && o.action.time / o.action.getClip().duration; v.step(dt); s.sample(dt, t > .6); if (was === 'walk' && o.clip === 'brisk' && ph == null) ph = [wt, o.action.time / o.action.getClip().duration]; if (!seen.includes(o.clip)) seen.push(o.clip); t += dt;
    if (o.o.position.x > .4) { o.o.position.x = -4; s.sample(dt, false); } }   // the yard is clear from -4 to the wall at x 1 (a jump back is no step)
  const r = { ...s.stats(), clip:o.clip, seen, ph, rate:+o.action.timeScale.toFixed(2), speed:+o.gait.v.toFixed(2) }; v.keys.clear(); v.S.up.boots = 0; return r; }, boots);
const own0 = await ownRun(0);
check(own0.clip === 'walk' && Math.abs(own0.speed - 1.5) < .1 && Math.abs(own0.rate - own0.speed / 1.4) < .06, `the owner at full stick walks, he does not run (${own0.seen.join(' -> ')}, ${own0.speed} m/s, the walk at ${own0.rate})`);
check(own0.med < .05 && own0.p90 < .35, `walking (after the start), the sole on the floor stays put (median ${own0.med}, 90% ${own0.p90})`);
const own = await ownRun(3);
check(own.clip === 'brisk' && own.speed > 1.9 && own.speed < 2.45, `in three steps of good boots, a brisk walk (${own.seen.join(' -> ')}, ${own.speed} m/s, at ${own.rate})`);
check(own.med < .05 && own.p90 < .35, `walking briskly (after the start), the sole on the floor stays put (median ${own.med}, 90% ${own.p90})`);
check(own.ph && Math.abs(own.ph[1] - own.ph[0]) < .1, `from the walk into the brisk walk the stride carries on where it was (${own.ph && own.ph.map(x => x.toFixed(2)).join(' -> ')})`);
const wall = await p.ev(() => { const v = window.__iv, o = v.owner, dt = .02; o.o.position.set(0, 0, 5); v.keys.clear(); v.keys.add('d'); let t = 0;
  while (t < 1.5) { v.step(dt); t += dt; } const r = { clip:o.clip, x:+o.o.position.x.toFixed(2), v:+o.gait.v.toFixed(2) }; v.keys.clear();
  for (let i = 0; i < 10; i++) v.step(dt); return r; });
check(wall.clip === 'idle' && wall.v < .2, `pushing into a wall at full stick the owner stands against it, not stepping on the spot (${wall.clip} at x ${wall.x}, ${wall.v} m/s)`);
const box = await p.ev(() => { const v = window.__iv, c = v.makeChar('worker', 0, 9, { parts:['hair_short'] }), dt = .02, out = []; c.faceNow(Math.PI / 2); let t = 0;
  while (t < 1) { c.play('carry', 0); v.step(dt); t += dt; } out.push(c.clip); const s = window.__sole(c); t = 0;
  while (t < 2) { c.o.position.x += 1.6 * dt; c.play('carry', 0); v.step(dt); s.sample(dt); t += dt; } out.push(c.clip, +c.action.timeScale.toFixed(2)); t = 0;
  while (t < 1) { c.play('carry', 0); v.step(dt); t += dt; } out.push(c.clip); c.o.removeFromParent(); return { seen:out, ...s.stats() }; });
check(box.seen[0] === 'hold' && box.seen[1] === 'carry' && Math.abs(box.seen[2] - 1.6 / 1.4) < .06 && box.seen[3] === 'hold' && box.med < .05,
  `with a crate in the arms: standing, both feet down (${box.seen[0]}); moving at 1.6 m/s, the carry at its pace (${box.seen[1]} ${box.seen[2]}, sole median ${box.med}); stopped, standing again (${box.seen[3]})`);
const own2 = await p.ev(() => { const v = window.__iv, o = v.owner, dt = .02; o.o.position.set(-4, 0, 5); o.stepTo = null; o.autoPath = null; const s = window.__sole(o); let t = 0;
  while (t < 2) { o.stepTo = [o.o.position.x + 2, o.o.position.z]; v.step(dt); s.sample(dt, t > .5); t += dt; } const r = { clip:o.clip, speed:+o.gait.v.toFixed(2), rate:+o.action.timeScale.toFixed(2), ...s.stats() }; o.stepTo = null; return r; });   // moved by the game's own step
check(own2.clip === 'walk' && Math.abs(own2.rate - own2.speed / 1.4) < .08 && own2.n > 30 && own2.med < .05 && own2.p90 < .35, `on a route at ${own2.speed} m/s (moved by the game's own step) the owner walks again, at the pace he moves (rate ${own2.rate}), his soles planted (median ${own2.med}, 90% ${own2.p90})`);
const steps = await p.ev(() => { const v = window.__iv, o = v.owner, dt = .02; o.o.position.set(-4, 0, 5); v.keys.clear(); v.keys.add('d'); o.steps = 0; let t = 0;
  while (t < 2) { v.step(dt); t += dt; if (o.o.position.x > .4) o.o.position.x = -4; } v.keys.clear(); return { n:o.steps, dur:o.action.getClip().duration / o.action.timeScale }; });
check(steps.n >= Math.floor(2 / steps.dur * 2) - 2, `walking, the footsteps fall, two a stride (${steps.n} in 2 s)`);
check(p.errs.length === 0, 'no errors with HD on' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 5. the simpler people (?hd=0) as before ------------------------------------------------------------------------
const q = await page('?hd=0');
const old = await q.ev(() => { const v = window.__iv, o = v.owner, dt = .02; o.o.position.set(-4, 0, 5); v.keys.clear(); v.keys.add('d'); let t = 0; while (t < 1) { v.step(dt); t += dt; } v.keys.clear();
  return { hd:o.hd, clip:o.clip, rate:+o.action.timeScale.toFixed(2), run:v.A[o.model].animations.some(a => a.name === 'run') }; });
check(!old.hd && old.clip === 'walk' && !old.run && Math.abs(old.rate - 1.5 / 2.72) < .02, `?hd=0: the simpler owner walks at full stick at his pace, rate ${old.rate}`);
check(q.errs.length === 0, 'no errors with HD off' + (q.errs.length ? ': ' + q.errs.slice(0, 3).join(' | ') : ''));
await b.close();
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); process.exit(fail.length ? 1 : 0);
