// Build 0.44 (HD pilot): the HD crate machine. It must keep every node and anchor the game drives, show the parts that
// follow its upgrades (steps 0-6) and the tier 2 refit, wear with its condition, light the right lens of the stack
// light, and swap in place when the setting is tapped. It is off unless the player turns it on.
//   node tools/fixes054.mjs <url> [outDir]          (phone pictures of each stage go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f54'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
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
    while (Date.now() - t0 < 90000 && await p.ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 100)); await p.ev(() => { window.__iv.hold = true; }); };
  return p;
}
const NODES = ['blade', 'pulley', 'plank', ...[...Array(8)].map((_, i) => 'roller_' + i), 'press_head', 'crate_wip', 'crate_out', 'comp_wheel', 'comp_piston', 'status_lamp',
  'op_spot', 'out_spot', 'issue_anchor', 'dust_spot', 'nail_spot'];

// ---- 1. on by default (build 0.46); the setting swaps it in place -----------------------------------------------------------------------
let p = await page('');
let st = await p.ev(() => { const v = window.__iv; return { on:v.hdOn(), hd:v.isHD(v.M.saw), oldLoaded:!!v.A.saw_bench, btn:(() => { v.openOffice('charter'); const e = document.querySelector('#offBody [data-toggle="hd"]'); return e ? e.textContent : null; })() }; });
check(st.on && st.hd && st.btn === 'On', `HD is on by default, and the Settings card has its button (${st.btn})`);
check(!st.oldLoaded, 'the old crate machine is not downloaded while HD is on');
const before = await p.ev(() => { const m = window.__iv.M.saw; return [m.position.x, m.position.z, m.scale.x]; });
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('!window.__iv.isHD(window.__iv.M.saw)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, m = v.M.saw; return { hd:v.isHD(m), at:[m.position.x, m.position.z, m.scale.x], saved:v.S.hd, btn:document.querySelector('#offBody [data-toggle="hd"]').textContent }; });
check(!st.hd && st.saved === false && st.btn === 'Off', 'tapping it puts the simpler crate machine in and remembers the choice');
check(JSON.stringify(st.at) === JSON.stringify(before), `in the same place at the same size (${st.at})`);
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('window.__iv.isHD(window.__iv.M.saw)', { timeout:60000 }).catch(() => {});
check(await p.ev(() => window.__iv.isHD(window.__iv.M.saw) && window.__iv.S.hd === true), 'tapping it again puts the HD model back');
check(!p.errs.length, 'no errors switching' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 2. ?hd=1: nodes, anchors, the line running, stages, wear, the stack light, pictures ----------------------------------------
p = await page('?hd=1', 2);
const nodes = await p.ev(N => { const v = window.__iv, m = v.M.saw; return { hd:v.isHD(m), miss:N.filter(n => !m.getObjectByName(n)) }; }, NODES);
check(nodes.hd, 'with ?hd=1 the crate machine is the HD model');
check(!nodes.miss.length, 'every node and anchor the game drives is there' + (nodes.miss.length ? ': missing ' + nodes.miss : ''));
// the anchors are where the old model had them (the operator, the pallet, the badges and effects line up)
await p.ev(() => window.__iv.loadModels(['saw_bench']));   // the simpler model, only to compare against
const anch = await p.ev(() => { const v = window.__iv, a = v.A.saw_bench.scene, h = v.A.saw_bench_hd.scene;
  return ['op_spot', 'out_spot', 'issue_anchor', 'dust_spot', 'nail_spot', 'blade', 'plank', 'crate_wip', 'crate_out'].map(n => [n, h.getObjectByName(n).position.distanceTo(a.getObjectByName(n).position)]); });
const off = anch.filter(([, d]) => d > .005);
check(!off.length, 'anchors and moving parts sit where the old model had them' + (off.length ? ': ' + JSON.stringify(off) : ''));
// the nail gun hangs lower on its rod than the old block did; what matters is that at the bottom of its 13 cm stroke it reaches
// the crate as the old one did
const reach = await p.ev(() => { const v = window.__iv, T = v.THREE, out = {};
  for (const [k, n] of [['old', 'saw_bench'], ['hd', 'saw_bench_hd']]) { const sc = v.A[n].scene; sc.updateMatrixWorld(true); const hb = new T.Box3(), mb = new T.Box3();
    sc.getObjectByName('press_head').traverse(o => { if (!o.isMesh) return; for (let q = o; q; q = q.parent) if (/^s\d_/.test(q.name)) return; hb.union(mb.setFromObject(o)); });
    out[k] = +(hb.min.y - .13 - new T.Box3().setFromObject(sc.getObjectByName('crate_wip')).max.y).toFixed(3); } return out; });
check(Math.abs(reach.hd - reach.old) < .04, `at the bottom of its stroke the nail gun reaches the crate as the old one did (lowest point against the crate top: ${reach.hd} m, old ${reach.old} m)`);
// the line runs: blade spins, the plank feeds, the nailer strokes
await p.ev(() => { const v = window.__iv; v.owner.o.position.set(v.P.op[0], 0, v.P.op[1]); v.camZoom = .5; v.camLock = [v.P.saw[0] + .2, v.P.saw[1] + .3]; });
const run0 = await p.ev(() => { const v = window.__iv, m = v.M.saw; return { b:m.getObjectByName('blade').rotation.z, h:m.getObjectByName('pulley').rotation.z }; });
const stage = async n => p.ev(n => { const v = window.__iv; v.S.up.saw = n; v.applyUpgradeVisuals(); }, n);
const vis = () => p.ev(() => { const m = window.__iv.M.saw, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(['x1_belt_old', 's1_belts', 'x1_blade_old', 's1_blade_tct', 'x2_motor_old', 's2_motor', 'x2_guard_ply', 's2_guard', 's3_feeder', 'x4_heap', 'x4_hose', 'x4_bag', 's4_duct',
    's5_twin', 's6_rail', 's6_cord', 's6_stack', 'status_lamp', 'xt2_dec_maker', 't2_dec_maker'].map(n => [n, V(n)])); });
const EXPECT = {
  0:{ x1_belt_old:true, s1_belts:false, x1_blade_old:true, s1_blade_tct:false, x2_motor_old:true, s2_motor:false, s3_feeder:false, x4_heap:true, s4_duct:false, s5_twin:false, s6_rail:false, status_lamp:true, xt2_dec_maker:true, t2_dec_maker:false },
  1:{ x1_belt_old:false, s1_belts:true, x1_blade_old:false, s1_blade_tct:true, x2_motor_old:true, s2_motor:false },
  2:{ x2_motor_old:false, s2_motor:true, x2_guard_ply:false, s2_guard:true, s3_feeder:false },
  3:{ s3_feeder:true, x4_heap:true, s4_duct:false },
  4:{ x4_heap:false, x4_hose:false, x4_bag:false, s4_duct:true, s5_twin:false },
  5:{ s5_twin:true, s6_rail:false, status_lamp:true },
  6:{ s6_rail:true, s6_cord:true, s6_stack:true, status_lamp:false },
};
const looks = {};
for (let n = 0; n <= 6; n++) { await stage(n); const v = await vis(); const bad = Object.entries(EXPECT[n]).filter(([k, want]) => v[k] !== want);
  check(!bad.length, `upgrade step ${n}: the right parts show` + (bad.length ? ': ' + bad.map(([k, w]) => `${k} should be ${w ? 'shown' : 'hidden'}`).join(', ') : ''));
  looks[n] = await p.ev(() => { const m = window.__iv.M.saw; return Object.fromEntries(Object.entries(m.userData.hdM).map(([g, mat]) => [g, Object.fromEntries(Object.entries(mat.userData.hdU).filter(([k]) => !/Col$/.test(k)).map(([k, u]) => [k, +u.value.toFixed(3)]))])); });
  if (n === 0 || n === 2 || n === 4 || n === 6) { await p.live(6); await p.screenshot({ path:path.join(outDir, `hd_step${n}.png`) }); } }
check(looks[0].old.uDust > looks[4].old.uDust + .2, `the extraction (step 4) takes most of the sawdust away (dust ${looks[0].old.uDust} -> ${looks[4].old.uDust})`);
check(looks[6].new.uWear < looks[6].old.uWear - .3, `new parts are cleaner than grandad's old paint (wear ${looks[6].new.uWear} vs ${looks[6].old.uWear})`);
// condition: a run-down machine is dirtier and more worn; a service puts it back
const worn = await p.ev(() => { const v = window.__iv; v.S.cond.saw = 15; v.hdApply(v.M.saw); const a = v.M.saw.userData.hdM.old.userData.hdU; const r = [a.uWear.value, a.uGrime.value, a.uDust.value];
  v.S.cond.saw = 100; v.hdApply(v.M.saw); return [r, [a.uWear.value, a.uGrime.value, a.uDust.value]]; });
check(worn[0].every((x, i) => x > worn[1][i]), `low condition wears and dirties it, a service brings it back (${worn[0].map(x => x.toFixed(2))} -> ${worn[1].map(x => x.toFixed(2))})`);
// the stack light: at step 6 the lens for the machine's state is lit, the others dark
const lamps = await p.ev(() => { const v = window.__iv, m = v.M.saw, e = n => { let k = 0; m.getObjectByName(n).traverse(x => { if (x.isMesh && !x.material.userData.hdWear) k = Math.max(k, x.material.emissiveIntensity * (x.material.emissive.r + x.material.emissive.g)); }); return +k.toFixed(2); };
  v.sawLamp(m, '#ff2a1a', 3.2); const stop = ['r', 'a', 'g'].map(s => e('s6_lamp_' + s)); v.sawLamp(m, '#3dff5a', 3); const run = ['r', 'a', 'g'].map(s => e('s6_lamp_' + s)); return { stop, run }; });
check(lamps.stop[0] > 1 && !lamps.stop[1] && !lamps.stop[2] && lamps.run[2] > 1 && !lamps.run[0], `stack light: red alone when stopped, green alone when running (${JSON.stringify(lamps)})`);
// the line animation drives the HD machine's nodes: a spinning blade (as at the end of a cut) turns it and its pulley
await p.ev(() => { const v = window.__iv; v.S.up.saw = 0; v.applyUpgradeVisuals(); v.M.saw.userData.spin = 34; });
await p.live(40);
const run1 = await p.ev(() => { const m = window.__iv.M.saw; return { b:m.getObjectByName('blade').rotation.z, h:m.getObjectByName('pulley').rotation.z }; });
check(run1.b !== run0.b && run1.h !== run0.h, `the blade and its pulley turn on the HD machine (${run0.b.toFixed(2)} -> ${run1.b.toFixed(2)})`);
// tier 2: the new paint and the makers' plate
await p.ev(() => { const v = window.__iv; v.S.up.saw = 6; v.M.saw.userData.tier = 2; v.applyUpgradeVisuals(); });   // the makers' machine at Level 6, all six steps done
const t2 = await p.ev(() => { const m = window.__iv.M.saw; return { liv:m.userData.hdM.old.userData.hdU.uLiv.value, plate:m.getObjectByName('t2_dec_maker').visible, old:m.getObjectByName('xt2_dec_maker').visible, wear:m.userData.hdM.old.userData.hdU.uWear.value }; });
check(t2.liv === 1 && t2.plate && !t2.old && t2.wear < .2, `tier 2: repainted, the refit plate on, clean (${JSON.stringify(t2)})`);
await p.live(6); await p.screenshot({ path:path.join(outDir, 'hd_tier2.png') });
// cost: draw calls and triangles for the machine
const cost = await p.ev(() => { const v = window.__iv; let calls = 0, tris = 0; v.M.saw.traverse(o => { if (o.isMesh) { let vis = true; for (let q = o; q; q = q.parent) if (!q.visible) vis = false; if (vis) { calls++; tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } } });
  const old = v.A.saw_bench.scene; let oc = 0, ot = 0; old.traverse(o => { if (o.isMesh) { oc++; ot += o.geometry.index.count / 3; } }); return { calls, tris, oc, ot }; });
console.log('cost', JSON.stringify(cost));
check(cost.calls <= 60, `draw calls for the HD machine at step 6, tier 2: ${cost.calls} (old model ${cost.oc}); triangles ${cost.tris} (old ${cost.ot})`);
check(!p.errs.length, 'no errors with the HD machine' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
// the old model for comparison, same camera
await p.ev(() => { const v = window.__iv; v.S.up.saw = 0; v.M.saw.userData.tier = 1; v.applyUpgradeVisuals(); });
await p.close();
p = await page('?hd=0', 2);
await p.ev(() => { const v = window.__iv; v.owner.o.position.set(v.P.op[0], 0, v.P.op[1]); v.camZoom = .5; v.camLock = [v.P.saw[0] + .2, v.P.saw[1] + .3]; });
await p.live(6); await p.screenshot({ path:path.join(outDir, 'old_model.png') });
check(await p.ev(() => !window.__iv.isHD(window.__iv.M.saw)), '?hd=0 keeps the old model');
await p.close(); await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
