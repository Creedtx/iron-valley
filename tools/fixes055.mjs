// Build 0.45 (HD): the HD pipe mills. Both mills must keep every node and anchor the game drives, turn every roll the way
// the strip runs, show the parts that follow the pipe mill's upgrades (steps 0-6) and the tier 2 refit, wear with the
// mill's condition, light the right lens of the stack light, and swap in place when the setting is tapped. Off unless
// the player turns it on.
//   node tools/fixes055.mjs <url> [outDir]          (phone pictures of each stage go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f55'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(q, dpr = 1){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:dpr });
  await p.setRequestInterception(true);
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
    if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  await p.evaluateOnNewDocument(() => { try { if (!sessionStorage.getItem('s')) { sessionStorage.setItem('s', '1'); localStorage.clear(); } } catch(e){} });
  await p.goto(url + q, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
  await p.evaluate(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); });
  p.ev = (f, a) => p.evaluate(f, a);
  p.live = async n => { const f0 = await p.ev(() => { window.__iv.hold = false; return window.__iv.frames; }); const t0 = Date.now();
    while (Date.now() - t0 < 120000 && await p.ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 100)); await p.ev(() => { window.__iv.hold = true; }); };
  return p;
}
// level 2 with the pipe mill installed, and the warehouse making stock so the mill has work
const L2 = p => p.ev(async () => { const v = window.__iv, S = v.S; S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice();
  v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); S.call = null; v.evNext = 1e9; while (v.cardOpen) v.nextCard(); v.closeOffice(); });
const NODES = ['coil', 'roller_1', 'roller_2', 'roller_3', 'rollb_1', 'rollb_2', 'rollb_3', 'roller_4', 'rollb_4', 'pipe_out', 'status_lamp', 'beacon', 'op_spot', 'out_spot', 'issue_anchor', 'weld_spot'];

// ---- 1. on by default (build 0.46); the setting swaps the mill in place -----------------------------------------------------------------
let p = await page('');
await L2(p);
let st = await p.ev(() => { const v = window.__iv; return { on:v.hdOn(), hd:v.isHD(v.M.mill), oldLoaded:!!(v.A.pipe_machine || v.A.saw_bench), btn:(() => { v.openOffice('charter'); const e = document.querySelector('#offBody [data-toggle="hd"]'); return e ? e.textContent : null; })() }; });
check(st.on && st.hd && st.btn === 'On', `HD is on by default and the pipe mill is the HD model (button ${st.btn})`);
check(!st.oldLoaded, 'the simpler machines are not downloaded while HD is on');
const before = await p.ev(() => { const m = window.__iv.M.mill; return [m.position.x, m.position.y, m.position.z, m.scale.x]; });
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('!window.__iv.isHD(window.__iv.M.mill)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv; return { hd:v.isHD(v.M.mill), saw:v.isHD(v.M.saw), rolls:v.M.millN.rollers.length, saved:v.S.hd }; });
check(!st.hd && !st.saw && st.rolls === 3 && st.saved === false, 'tapping it puts the simpler mill (three rolls driven) and crate machine in');
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('window.__iv.isHD(window.__iv.M.mill)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, m = v.M.mill, N = v.M.millN; let mine = true; for (const o of [N.coil, N.pipe, ...N.rollers]) { let q = o; while (q && q !== m) q = q.parent; if (!q) mine = false; }
  return { hd:v.isHD(m), at:[m.position.x, m.position.y, m.position.z, m.scale.x], mine, rolls:N.rollers.length, saw:v.isHD(v.M.saw) }; });
check(st.hd && st.saw, 'tapping it again puts the HD pipe mill (and the HD crate machine) back');
check(JSON.stringify(st.at) === JSON.stringify(before), `in the same place at the same size (${st.at})`);
check(st.mine && st.rolls === 8, `the game now drives the new model's coil, pipe and all ${st.rolls} rolls`);
check(!p.errs.length, 'no errors switching' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 2. ?hd=1 at level 2: nodes, anchors, roll directions, the mill running, stages, wear, stack light, pictures --------------
p = await page('?hd=1', 2);
await L2(p);
const nodes = await p.ev(N => { const v = window.__iv, m = v.M.mill; return { hd:v.isHD(m), miss:N.filter(n => !m.getObjectByName(n)) }; }, NODES);
check(nodes.hd, 'with ?hd=1 the pipe mill is the HD model');
check(!nodes.miss.length, 'every node and anchor the game drives is there' + (nodes.miss.length ? ': missing ' + nodes.miss : ''));
await p.ev(() => window.__iv.loadModels(['pipe_machine']));   // the simpler mill, only to compare against
const anch = await p.ev(() => { const v = window.__iv, a = v.A.pipe_machine.scene, h = v.A.pipe_machine_hd.scene;
  return ['op_spot', 'out_spot', 'issue_anchor', 'coil'].map(n => [n, +h.getObjectByName(n).position.distanceTo(a.getObjectByName(n).position).toFixed(3)]); });
const off = anch.filter(([, d]) => d > .005);
check(!off.length, 'the operator, out and issue spots and the coil sit where the old model had them' + (off.length ? ': ' + JSON.stringify(off) : ''));
// every roll's contact runs with the strip (+x along the line); the coil pays off from its right side, going down
const dirs = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.mill, N = v.M.millN; m.updateMatrixWorld(true); const inv = new T.Matrix4().copy(m.matrixWorld).invert(), out = {};
  const vel = (o, side) => { const c = o.getWorldPosition(new T.Vector3()).applyMatrix4(inv), p0 = c.clone().add(new T.Vector3(0, side * .05, 0)).applyMatrix4(m.matrixWorld);   // a point under (top roll) or over (bottom roll) the axis
    const loc = o.worldToLocal(p0.clone()); o.rotation.z -= .05; o.updateMatrixWorld(true); const p1 = o.localToWorld(loc.clone()).applyMatrix4(inv); o.rotation.z += .05; o.updateMatrixWorld(true);
    return p1.sub(p0.clone().applyMatrix4(inv)); };
  for (const o of N.rollers) out[o.name] = +vel(o, /^roller/.test(o.name) ? -1 : 1).x.toFixed(4);
  const cr = (() => { const o = N.coil, c = o.getWorldPosition(new T.Vector3()).applyMatrix4(inv), p0 = c.clone().add(new T.Vector3(.3, 0, 0)).applyMatrix4(m.matrixWorld), loc = o.worldToLocal(p0.clone());
    o.rotation.z -= .05; o.updateMatrixWorld(true); const p1 = o.localToWorld(loc.clone()).applyMatrix4(inv); o.rotation.z += .05; o.updateMatrixWorld(true); return p1.sub(p0.clone().applyMatrix4(inv)); })();
  out.coil = +cr.y.toFixed(4); return out; });
const wrong = Object.entries(dirs).filter(([k, x]) => k === 'coil' ? !(x < 0) : !(x > 0));
check(!wrong.length, 'every roll runs with the strip and the coil pays off downwards' + (wrong.length ? ': ' + JSON.stringify(wrong) : '') + ` ${JSON.stringify(dirs)}`);
// the mill runs: the owner at the controls, a coil on, the warehouse wanting stock
await p.ev(() => { const v = window.__iv, S = v.S; S.wh.make = true; S.coilLeft = 5; S.coilFeed = 2; S.pipes = 0; v.owner.o.position.set(v.P.pop[0], 0, v.P.pop[1]); v.camZoom = .5; v.camLock = [v.P.pmill[0] + .3, v.P.pmill[1] + .4]; while (v.cardOpen) v.nextCard(); });
const r0 = await p.ev(() => { const N = window.__iv.M.millN; return { r:N.rollers.map(o => o.rotation.z), c:N.coil.rotation.z, x:N.pipe.position.x }; });
await p.live(60);
const r1 = await p.ev(() => { const v = window.__iv, N = v.M.millN; return { r:N.rollers.map(o => o.rotation.z), c:N.coil.rotation.z, x:N.pipe.position.x, vis:N.pipe.visible, on:v.pipeOn ?? null, weld:!!N.weld }; });
const turned = r1.r.filter((z, i) => z !== r0.r[i]).length;
check(turned === 8 && r1.c !== r0.c && r1.vis, `running: all ${turned} rolls and the coil turn, the pipe comes out on the run-out (x ${r0.x.toFixed(2)} -> ${r1.x.toFixed(2)})`);
check(r1.weld, 'the weld sparks come from the weld point');
await p.ev(() => { const v = window.__iv, S = v.S; S.wh.make = false; v.owner.o.position.set(v.P.pmill[0] + 2.6, 0, v.P.pmill[1] + 2.2); S.up.pipe = 0; v.applyUpgradeVisuals(); });
const stage = async n => p.ev(n => { const v = window.__iv; v.S.up.pipe = n; v.applyUpgradeVisuals(); }, n);
const PARTS = ['x1_can', 's1_coolant', 's1_dec_coolant', 'x2_motor', 's2_motor', 'x2_brake', 's2_unc_drive', 'x3_weld', 's3_hf', 's3_dec_hf', 'x4_cutoff', 's4_flysaw', 's4_guards',
  's5_sizing', 's6_rail', 's6_cord', 's6_ndt', 's6_stack', 'status_lamp', 'xt2_dec_maker', 't2_dec_maker'];
const vis = () => p.ev(P => { const m = window.__iv.M.mill, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(P.map(n => [n, V(n)])); }, PARTS);
const EXPECT = {
  0:{ x1_can:true, s1_coolant:false, x2_motor:true, s2_motor:false, x2_brake:true, s2_unc_drive:false, x3_weld:true, s3_hf:false, x4_cutoff:true, s4_flysaw:false, s4_guards:false, s5_sizing:false, s6_rail:false, s6_stack:false, status_lamp:true, xt2_dec_maker:true, t2_dec_maker:false },
  1:{ x1_can:false, s1_coolant:true, s1_dec_coolant:true, x2_motor:true, s2_motor:false },
  2:{ x2_motor:false, s2_motor:true, x2_brake:false, s2_unc_drive:true, x3_weld:true, s3_hf:false },
  3:{ x3_weld:false, s3_hf:true, s3_dec_hf:true, x4_cutoff:true, s4_flysaw:false },
  4:{ x4_cutoff:false, s4_flysaw:true, s4_guards:true, s5_sizing:false },
  5:{ s5_sizing:true, s6_rail:false, status_lamp:true },
  6:{ s6_rail:true, s6_cord:true, s6_ndt:true, s6_stack:true, status_lamp:false },
};
const looks = {};
for (let n = 0; n <= 6; n++) { await stage(n); const v = await vis(); const bad = Object.entries(EXPECT[n]).filter(([k, want]) => v[k] !== want);
  check(!bad.length, `upgrade step ${n}: the right parts show` + (bad.length ? ': ' + bad.map(([k, w]) => `${k} should be ${w ? 'shown' : 'hidden'}`).join(', ') : ''));
  looks[n] = await p.ev(() => { const m = window.__iv.M.mill; return Object.fromEntries(Object.entries(m.userData.hdM).map(([g, mat]) => [g, Object.fromEntries(Object.entries(mat.userData.hdU).filter(([k]) => !/Col$/.test(k)).map(([k, u]) => [k, +u.value.toFixed(3)]))])); });
  if (n === 0 || n === 2 || n === 4 || n === 6) { await p.live(6); await p.screenshot({ path:path.join(outDir, `mill_step${n}.png`) }); } }
check(looks[0].old.uDust > looks[4].old.uDust + .2, `the flying saw (step 4) ends the cut-off's grit (dust ${looks[0].old.uDust} -> ${looks[4].old.uDust})`);
check(looks[6].new.uWear < looks[6].old.uWear - .3, `new parts are cleaner than the mill's old paint (wear ${looks[6].new.uWear} vs ${looks[6].old.uWear})`);
const dcol = await p.ev(() => '#' + window.__iv.M.mill.userData.hdM.old.userData.hdU.uDustCol.value.getHexString());
check(dcol !== '#cfab72', `the mill's dust is grit and scale, not sawdust (${dcol})`);
// condition: the pipe mill's own condition wears and dirties it; a service brings it back
const worn = await p.ev(() => { const v = window.__iv; v.S.cond.pipe = 15; v.hdApply(v.M.mill); const a = v.M.mill.userData.hdM.old.userData.hdU; const r = [a.uWear.value, a.uGrime.value, a.uDust.value];
  v.S.cond.pipe = 100; v.hdApply(v.M.mill); return [r, [a.uWear.value, a.uGrime.value, a.uDust.value]]; });
check(worn[0].every((x, i) => x > worn[1][i]), `low condition wears and dirties it, a service brings it back (${worn[0].map(x => x.toFixed(2))} -> ${worn[1].map(x => x.toFixed(2))})`);
// the stack light at step 6
const lamps = await p.ev(() => { const v = window.__iv, m = v.M.mill, e = n => { let k = 0; m.getObjectByName(n).traverse(x => { if (x.isMesh && !x.material.userData.hdWear) k = Math.max(k, x.material.emissiveIntensity * (x.material.emissive.r + x.material.emissive.g)); }); return +k.toFixed(2); };
  v.hdLamp(m, v.M.millN.lamp, '#ff2a1a', 3.2); const stop = ['r', 'a', 'g'].map(s => e('s6_lamp_' + s)); v.hdLamp(m, v.M.millN.lamp, '#3dff5a', 3); const run = ['r', 'a', 'g'].map(s => e('s6_lamp_' + s)); return { stop, run }; });
check(lamps.stop[0] > 1 && !lamps.stop[1] && !lamps.stop[2] && lamps.run[2] > 1 && !lamps.run[0], `stack light: red alone when stopped, green alone when running (${JSON.stringify(lamps)})`);
// tier 2: the new paint and the makers' plate (Level 6's refit of the pipe mill)
await p.ev(() => { const v = window.__iv; v.S.up.pipe = 6; v.M.mill.userData.tier = 2; v.applyUpgradeVisuals(); });
const t2 = await p.ev(() => { const m = window.__iv.M.mill; return { liv:m.userData.hdM.old.userData.hdU.uLiv.value, plate:m.getObjectByName('t2_dec_maker').visible, old:m.getObjectByName('xt2_dec_maker').visible, wear:+m.userData.hdM.old.userData.hdU.uWear.value.toFixed(2) }; });
check(t2.liv === 1 && t2.plate && !t2.old && t2.wear < .2, `tier 2: repainted, the refit plate on, clean (${JSON.stringify(t2)})`);
await p.live(6); await p.screenshot({ path:path.join(outDir, 'mill_tier2.png') });
const cost = await p.ev(() => { const v = window.__iv; let calls = 0, tris = 0; v.M.mill.traverse(o => { if (o.isMesh) { let vis = true; for (let q = o; q; q = q.parent) if (!q.visible) vis = false; if (vis) { calls++; tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } } });
  const old = v.A.pipe_machine.scene; let oc = 0, ot = 0; old.traverse(o => { if (o.isMesh) { oc++; ot += o.geometry.index.count / 3; } }); return { calls, tris, oc, ot }; });
console.log('cost', JSON.stringify(cost));
check(cost.calls <= 60, `draw calls for the HD mill at step 6, tier 2: ${cost.calls} (old model ${cost.oc}); triangles ${cost.tris} (old ${cost.ot})`);
check(!p.errs.length, 'no errors with the HD mill' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();
p = await page('?hd=0', 2);
await L2(p);
await p.ev(() => { const v = window.__iv; v.owner.o.position.set(v.P.pmill[0] + 2.6, 0, v.P.pmill[1] + 2.2); v.camZoom = .5; v.camLock = [v.P.pmill[0] + .3, v.P.pmill[1] + .4]; });
await p.live(6); await p.screenshot({ path:path.join(outDir, 'old_mill.png') });
check(await p.ev(() => !window.__iv.isHD(window.__iv.M.mill)), '?hd=0 keeps the old mill');
await p.close();

// ---- 3. mill 2 at level 5: the HD model, driven, its own tier ------------------------------------------------------------------
p = await page('?hd=1');
await p.ev(async () => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); await v.previewL2Layout();
  await v.loadModels(['tool_press', 'level3']); S.plots.north.st = 3; S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false);
  S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false);
  S.plots.road = { st:3 }; v.finishPlot('road', false); S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); S.plots.shop = { st:3 }; v.finishPlot('shop', false);
  v.startMill2Build(false); v.finishMill2(false); });
const m2 = await p.ev(() => { const v = window.__iv, m = v.M.mill2, N = v.M.mill2N; v.S.up.pipe = 3; v.applyUpgradeVisuals(); const hf = m.getObjectByName('s3_hf').visible;
  v.S.l6 && (v.S.l6.tier.mill2 = 2); v.hdApply(m); const liv = m.userData.hdM.old.userData.hdU.uLiv.value; v.S.l6 && (v.S.l6.tier.mill2 = 1); v.hdApply(m);
  return { hd:v.isHD(m), y:m.position.y, rolls:N.rollers.length, hf, liv, mill1:v.isHD(v.M.mill) }; });
check(m2.hd && m2.mill1 && m2.rolls === 8 && Math.abs(m2.y - .16) < 1e-6, `mill 2 is the HD model on its base, all 8 rolls driven (${JSON.stringify(m2)})`);
check(m2.hf && m2.liv === 1, 'mill 2 follows the pipe mill upgrades and its own tier 2 refit');
check(!p.errs.length, 'no errors at level 5' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close(); await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
