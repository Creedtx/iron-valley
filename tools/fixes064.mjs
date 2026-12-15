// Build 0.55: the user's two videos (Level 2, a Samsung phone in Chrome): the people ran instead of walking, the frame
// rate was low, and going into or out of a building froze the game for a moment.
//  1. In and out of the workshop: no shader is compiled or first drawn on the way (the root cause: a lamp's material
//     copy lost its snow patch and needed a program nobody had drawn), no GL call over 50 ms, no texture or geometry
//     uploaded (all drawn once at load), and the walls fade on the clock, not a step a frame.
//  2. Cheaper frames: the sun's shadow box fits the view (smaller than the old 38 x 38 m square), and the HD people
//     are culled off screen by one bounding sphere a person.
//  3. People walk: the crew 1.4 m/s at Level 1, nobody faster than a brisk 2.4 m/s however trained or booted, the
//     owner 1.5 m/s at full stick; the run is gone. A live stretch of Level 2: nobody seen moving at a run.
//  4. The phone build: ?fps=1 shows the frame-rate meter with its draw count; without it, no meter.
//   node tools/fixes064.mjs <url of game/index.html> [outDir] [url of dist/phone/index.html]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f64', phoneUrl = url.replace(/game\/index\.html.*$/, 'dist/phone/index.html')] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(u, q = '', setup = true){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:1 });
  await p.setRequestInterception(true);
  p.on('request', r => { const x = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (x.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', x.slice(pre.length))) });
    if (x.includes('fonts.g') || x.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} });
  p.ev = (f, a) => p.evaluate(f, a);
  await p.goto(u + q, { waitUntil:'domcontentloaded', timeout:300000 });
  if (setup) { await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
    await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); for (const [id] of v.folk) S.met[id] = true; }); }
  p.live = async n => { const f0 = await p.ev(() => { window.__iv.hold = false; return window.__iv.frames; }); const t0 = Date.now();
    while (Date.now() - t0 < 180000 && await p.ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 50)); await p.ev(() => { window.__iv.hold = true; }); };
  return p;
}

// ---- 1. into and out of the workshop ---------------------------------------------------------------------------------
const p = await page(url, '?hd=1&hdpeople=1');
check(await p.ev(() => window.__iv.warmN >= 1 && window.__iv.uploadsN >= 1), 'at load the shaders are built and everything is drawn once (uploads warmed)');
await p.live(20);
await p.ev(() => { const v = window.__iv, R = v.renderer, gl = R.getContext(), proto = Object.getPrototypeOf(gl); window.__slow = []; window.__first = [];
  for (const k of Object.getOwnPropertyNames(proto)) { const f = gl[k]; if (typeof f !== 'function' || k === 'getProgramInfoLog') continue; gl[k] = function(...a){ const t = performance.now(), r = f.apply(gl, a), d = performance.now() - t; if (d > 50) window.__slow.push(k + ' ' + d.toFixed(0) + ' ms'); return r; }; }
  const pl = gl.getProgramInfoLog; gl.getProgramInfoLog = function(pr){ const e = R.info.programs.find(x => x.program === pr); window.__first.push(e ? e.name : '?'); return pl.call(gl, pr); };   // three reads it on a program's first draw
  window.__mem0 = [R.info.memory.textures, R.info.memory.geometries, R.info.programs.length]; });
const fadeA = [];
for (const [label, dx, dz] of [['going in', 0, 0], ['coming out', 2, 8], ['in again', 0, 0], ['out again', 2, 8]]) {
  await p.ev(([dx, dz]) => { const v = window.__iv; v.owner.o.position.set(v.P.workshop[0] + dx, 0, v.P.workshop[1] + dz); }, [dx, dz]);
  await p.live(30); fadeA.push([label, await p.ev(() => window.__iv.M.fade.map(f => +(f.a ?? 1).toFixed(2)).join('/'))]);
}
const io = await p.ev(() => { const R = window.__iv.renderer; return { slow:window.__slow, first:window.__first, mem:[R.info.memory.textures, R.info.memory.geometries, R.info.programs.length], mem0:window.__mem0 }; });
check(io.first.length === 0, `in and out of the workshop twice: no shader drawn for the first time (${io.first.join(', ') || 'none'})`);
check(io.slow.length === 0, `no GL call over 50 ms on the way in or out (${io.slow.slice(0, 6).join(', ') || 'none'})`);
check(io.mem[0] === io.mem0[0] && io.mem[1] === io.mem0[1] && io.mem[2] === io.mem0[2], `nothing new uploaded or compiled (textures ${io.mem0[0]} -> ${io.mem[0]}, geometries ${io.mem0[1]} -> ${io.mem[1]}, programs ${io.mem0[2]} -> ${io.mem[2]})`);
check(fadeA[0][1].split('/').some(a => +a < .5) && fadeA[1][1].split('/').every(a => +a > .99), `the walls fade going in and come back coming out (${fadeA.map(x => x.join(' ')).join(' | ')})`);
const fd = await p.ev(() => { const v = window.__iv, f = v.M.fade.find(f => f.nodes && f.nodes.length) || v.M.fade[0]; v.owner.o.position.set(v.P.workshop[0] + 2, 0, v.P.workshop[1] + 8); for (let i = 0; i < 60; i++) v.updateFade(1 / 30);
  v.owner.o.position.set(v.P.workshop[0], 0, v.P.workshop[1]); let t = 0; const a0 = f.a ?? 1; while ((f.a ?? 1) > a0 - .5 && t < 3) { v.updateFade(.1); t += .1; } return { t:+t.toFixed(2), a0 }; });   // the frame loop's fade, at 10 frames a second
check(fd.t > .1 && fd.t < .45, `at 10 frames a second the fade still takes its time, not three frames (${fd.t} s to half)`);

// ---- 2. cheaper frames -----------------------------------------------------------------------------------------------
const sh = await p.ev(() => { const v = window.__iv, [l, r, bt, t, w, h] = v.shadowBox; return { w:+(r - l).toFixed(1), h:+(t - bt).toFixed(1), map:[w, h] }; });
check(sh.w * sh.h < 38 * 38 * .7 && sh.map[0] <= 2048 && sh.map[1] <= 2048, `the sun's shadow box fits the view: ${sh.w} x ${sh.h} m, map ${sh.map.join(' x ')} (was 38 x 38 m, 2048 x 2048)`);
const cull = await p.ev(() => { const v = window.__iv; v.hire('operator'); v.hire('loader'); v.closeOffice(); const out = []; for (const c of [v.owner, ...v.staffObj.values()]) c.o.traverse(m => { if (m.isSkinnedMesh) out.push([m.frustumCulled, m.boundingSphere && +m.boundingSphere.radius.toFixed(2)]); }); return out; });
check(cull.length > 2 && cull.every(([fc, r]) => fc && r > .8 && r < 2.6), `every HD person's skinned mesh is culled off screen by a bounding sphere (${cull.length} meshes, radii ${[...new Set(cull.map(x => x[1]))].join(', ')})`);

// ---- 3. people walk --------------------------------------------------------------------------------------------------
const crew = await p.ev(() => { const v = window.__iv, res = {}; v.hold = true;
  const c = [...v.staffObj.values()].find(c => c.st.role === 'loader'); c.state = 'test';
  const go = () => { c.o.position.set(-2, 0, 6); c.gait = null; v.goTo(c, 14, 6); const dt = 1 / 30; let t = 0, x0 = null, clips = new Set(); while (t < 3) { v.walk(c, dt); v.gaitTick(c, dt); c.mixer.update(dt); if (t > 1 && x0 == null) x0 = [c.o.position.x, t]; clips.add(c.clip); t += dt; } return { v:+((c.o.position.x - x0[0]) / (t - x0[1])).toFixed(2), clips:[...clips] }; };
  res.lv1 = go(); const lv = c.st.lv, hands = v.S.up.hands; c.st.lv = 25; v.S.up.hands = 3; res.top = go(); c.st.lv = lv; v.S.up.hands = hands; return res; });
check(Math.abs(crew.lv1.v - 1.4) < .12 && crew.lv1.clips.includes('walk') && !crew.lv1.clips.includes('brisk'), `a new loader walks at an ordinary 1.4 m/s (${crew.lv1.v} m/s, ${crew.lv1.clips.join('/')})`);
check(crew.top.v > 1.75 && crew.top.v < 2.45 && crew.top.clips.includes('brisk') && !crew.top.clips.includes('run'), `fully trained with the best gloves, a brisk walk, not a run (${crew.top.v} m/s, ${crew.top.clips.join('/')})`);
const own = await p.ev(() => { const v = window.__iv, o = v.owner, dt = 1 / 30, S = v.S;
  const go = () => { o.o.position.set(-4, 0, 5); o.faceNow(Math.PI / 2); v.keys.clear(); v.keys.add('d'); let t = 0, x0 = null; const seen = new Set();
    while (t < 2.5) { v.step(dt); if (t > 1 && x0 == null) x0 = [o.o.position.x, t]; seen.add(o.clip); t += dt; if (o.o.position.x > .4) { o.o.position.x = -4; x0 = null; } }
    v.keys.clear(); for (let i = 0; i < 5; i++) v.step(dt); return { v:x0 ? +((o.o.position.x - x0[0]) / (t - x0[1])).toFixed(2) : +o.gait.v.toFixed(2), clips:[...seen] }; };
  const r = { base:go() }; S.up.boots = 5; S.skills.walk = 3; r.top = go(); S.up.boots = 0; S.skills.walk = 0; return r; });
check(Math.abs(own.base.v - 1.5) < .12 && !own.base.clips.includes('run'), `the owner at full stick walks at 1.5 m/s (${own.base.v} m/s, ${own.base.clips.join('/')}; 0.54: 3.4 m/s, running)`);
check(own.top.v < 2.45 && own.top.v > 2.1 && own.top.clips.includes('brisk'), `in the best boots with the walking skill, a brisk 2.4 m/s at most (${own.top.v} m/s, ${own.top.clips.join('/')}; 0.54: 7.1 m/s)`);
check(p.errs.length === 0, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// a stretch of Level 2 with its crew at work (the user's videos): every person's pace over the ground, every frame
const q = await page(url, '?hd=1&hdpeople=1');
const l2 = await q.ev(async () => { const v = window.__iv, S = v.S; S.tut = 99; S.met.gus = true; S.cash = 300000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startMillBuild(false); v.finishMill(false);
  v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice(); for (const st of S.staff) st.posted = true; S.time = v.dayNo() * v.DAY_S + 60; v.hold = true;
  const dt = 1 / 30, top = new Map(), clips = new Map(), last = new Map(); let moving = 0;   // each person's pace over each second (a crowd's nudge is not a pace)
  for (let i = 0; i < 2400; i++) { if (v.cardOpen) v.nextCard(); if (S.call) v.acceptCall(); v.step(dt);
    for (const c of [...v.staffObj.values(), ...v.temps, v.owner]) { if (!c || !c.gait || !c.o.visible) continue; if (c.gait.v > .5) moving++; const k = c.st ? c.st.name : 'owner'; clips.set(c.clip, (clips.get(c.clip) || 0) + 1);
      if (i % 30 === 0) { const p0 = last.get(c), p = c.o.position; if (p0 && p0.vis) { const sp = Math.hypot(p.x - p0.x, p.z - p0.z); if (sp < 6) top.set(k, Math.max(top.get(k) || 0, sp)); } last.set(c, { x:p.x, z:p.z, vis:c.o.visible }); } } }
  return { top:[...top].map(([k, x]) => [k, +x.toFixed(2)]), clips:Object.fromEntries(clips), moving }; });
const fastest = Math.max(...l2.top.map(x => x[1]));
check(l2.moving > 500 && fastest < 2.5 && !l2.clips.run, `80 s of Level 2 at work: nobody moves at a run (fastest over a second ${fastest} m/s; ${l2.top.map(x => x.join(' ')).join(', ')})`);
check((l2.clips.brisk || 0) + (l2.clips.carry2 || 0) < ((l2.clips.walk || 0) + (l2.clips.carry || 0)) / 4, `a new crew mostly walks; the brisk walk is the exception (frames: ${JSON.stringify(l2.clips)})`);
check(q.errs.length === 0, 'no errors at Level 2' + (q.errs.length ? ': ' + q.errs.slice(0, 3).join(' | ') : ''));
await q.close();

// ---- 4. the phone build's frame-rate meter -----------------------------------------------------------------------------
for (const [qs, want] of [['?fps=1', true], ['', false]]) {
  const r = await page(phoneUrl, qs, false); await r.waitForFunction('document.getElementById("fps")', { timeout:300000 });
  await new Promise(res => setTimeout(res, 4000)); let txt = ''; const t0 = Date.now();
  while (Date.now() - t0 < 60000) { txt = await r.ev(() => document.getElementById('fps').textContent); if (txt || !want) break; await new Promise(res => setTimeout(res, 500)); }
  if (!want) { await new Promise(res => setTimeout(res, 3000)); txt = await r.ev(() => document.getElementById('fps').textContent); }
  check(want ? /FPS \d+/.test(txt) && /draws \d+/.test(txt) : txt === '', `the phone build ${qs || 'without ?fps=1'}: ${want ? 'the meter shows the frame rate and the draw count' : 'no meter'} (${JSON.stringify(txt.replace(/\n/g, ' | '))})`);
  await r.close();
}
await b.close();
console.log(fail.length ? `\n${fail.length} FAILED` : '\nALL PASS'); process.exit(fail.length ? 1 : 0);
