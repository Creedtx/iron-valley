// Build 0.48 (HD): Old Faithful, the HD generator (Mk I). It must keep every node and anchor the game drives (and the
// fixer's spot where the old model had it); turn its flywheel in the plane it faces the camera in, with the starting dog
// on its axle; give the game its exhaust outlet, cable gland and alternator terminals; show the parts that follow the
// Generator tune-up (steps 0-3) and Fuel saver (steps 0-3) lines; repaint at the third tune-up; hide whole when the Mk II
// stands in its place; and swap in place when the setting is tapped.
//   node tools/fixes057.mjs <url> [outDir]          (phone pictures of each stage go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f57'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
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
const frame = p => p.ev(() => { const v = window.__iv; v.camZoom = .42; v.camLock = [v.P.gen[0] - .1, v.P.gen[1] + .5]; v.owner.o.position.set(v.P.gen[0] + 2.6, 0, v.P.gen[1] + 2.6); });
const NODES = ['flywheel', 'status_lamp', 'fix_spot', 'issue_anchor', 'smoke', 'crank_spot', 'feed_spot', 'alt_spot'];
const PARTS = ['x1_rag', 's1_air', 'x2_stack', 's2_stack', 's2_guard', 'x3_hoses', 's3_hoses', 'xf1_line', 'f1_line', 'xf2_tank', 'f2_tank', 'xf2_dec_diesel', 'f2_dec_diesel', 'f3_meter', 'status_lamp'];
const vis = p => p.ev(P => { const m = window.__iv.M.gen, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(P.map(n => [n, V(n)])); }, PARTS);

// ---- 1. on by default; the setting swaps the generator in place -----------------------------------------------------------------------
let p = await page('');
let st = await p.ev(() => { const v = window.__iv; return { on:v.hdOn(), hd:v.isHD(v.M.gen), oldLoaded:!!v.A.generator, btn:(() => { v.openOffice('charter'); const e = document.querySelector('#offBody [data-toggle="hd"]'); return e ? e.textContent : null; })() }; });
check(st.on && st.hd && st.btn === 'On', `HD is on by default and Old Faithful is the HD model (button ${st.btn})`);
check(!st.oldLoaded, 'the simpler generator is not downloaded while HD is on');
const before = await p.ev(() => { const m = window.__iv.M.gen; return [m.position.x, m.position.y, m.position.z, m.scale.x]; });
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('!window.__iv.isHD(window.__iv.M.gen)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, P = v.P; return { hd:v.isHD(v.M.gen), ex:P.exhaust.map(x => +x.toFixed(2)), want:[+(P.gen[0] - .38).toFixed(2), 2.7, +(P.gen[1] - .42).toFixed(2)], crank:P.genCrank, saved:v.S.hd }; });
check(!st.hd && JSON.stringify(st.ex) === JSON.stringify(st.want) && !st.crank && st.saved === false, `tapping it puts the simpler generator in, with its own exhaust (${st.ex})`);
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('window.__iv.isHD(window.__iv.M.gen)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, m = v.M.gen, P = v.P, T = v.THREE; let mine = true; for (const n of ['flywheel', 'status_lamp']) { let q = m.getObjectByName(n); while (q && q !== m) q = q.parent; if (!q) mine = false; }
  const sm = m.getObjectByName('smoke').getWorldPosition(new T.Vector3()), f = v.M.feedMesh.geometry.attributes.position, f0 = new T.Vector3(f.getX(0), f.getY(0), f.getZ(0));
  return { hd:v.isHD(m), at:[m.position.x, m.position.y, m.position.z, m.scale.x], mine, ex:+sm.distanceTo(new T.Vector3(...P.exhaust)).toFixed(3), feed:+f0.distanceTo(new T.Vector3(...P.genFeed)).toFixed(3) }; });
check(st.hd, 'tapping it again puts the HD generator back');
check(JSON.stringify(st.at) === JSON.stringify(before), `in the same place at the same size (${st.at})`);
check(st.mine && st.ex < .01, `the game turns the new model's flywheel, lights its lamp and smokes from its stack (exhaust ${st.ex} m off)`);
check(st.feed < .06, `the cable to the switchboard is laid again from the new panel's gland (${st.feed} m)`);
check(!p.errs.length, 'no errors switching' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 2. ?hd=1 at level 1: nodes, anchors, the flywheel, running, stages, wear, the Mk II, pictures ---------------------------------------
p = await page('?hd=1', 2);
const nodes = await p.ev(N => { const v = window.__iv, m = v.M.gen; return { hd:v.isHD(m), miss:N.filter(n => !m.getObjectByName(n)) }; }, NODES);
check(nodes.hd, 'with ?hd=1 the generator is the HD model');
check(!nodes.miss.length, 'every node and anchor the game drives is there' + (nodes.miss.length ? ': missing ' + nodes.miss : ''));
const sp = await p.ev(() => { const v = window.__iv, P = v.P, g = P.gen, r = a => a && a.map(x => +x.toFixed(2));
  return { fix:r([P.genFix[0] - g[0], P.genFix[1] - g[1]]), ex:r(P.exhaust), crank:r(P.genCrank), feed:r(P.genFeed), alt:r(P.genAlt), g }; });
check(Math.abs(sp.fix[0] - 1.15) < .01 && Math.abs(sp.fix[1] - .8) < .01, `the fixer's spot is where the old model had it (${sp.fix})`);
check(sp.ex[1] > 2.5 && Math.abs(sp.ex[0] - sp.g[0]) < 1 && Math.abs(sp.ex[2] - sp.g[1]) < 1, `the smoke comes from the stack's top (${sp.ex})`);
check(sp.crank[2] > sp.g[1] + .7 && sp.crank[1] > .5 && sp.crank[1] < .8, `the starting dog is on the front at crank height (${sp.crank})`);
check(sp.feed[0] > sp.g[0] + .6 && sp.alt && Math.hypot(sp.alt[0] - sp.g[0], sp.alt[2] - sp.g[1]) < .6, `the feed leaves the panel on the right (${sp.feed}); the alternator sparks at its terminals (${sp.alt})`);
// the flywheel turns about the crankshaft, which runs front to back (three's z), and the starting dog sits on that axle
const fly = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.gen, fw = m.getObjectByName('flywheel'); m.updateMatrixWorld(true);
  const c = fw.getWorldPosition(new T.Vector3()), rim = fw.localToWorld(new T.Vector3(.3, 0, 0)), r0 = rim.clone(); v.genTurn(.4); fw.updateMatrixWorld(true); const r1 = fw.localToWorld(new T.Vector3(.3, 0, 0)); v.genTurn(-.4);
  const crank = new T.Vector3(...v.P.genCrank); return { dz:+(r1.z - r0.z).toFixed(4), moved:+r1.distanceTo(r0).toFixed(3), off:+Math.hypot(crank.x - c.x, crank.y - c.y).toFixed(3) }; });
check(Math.abs(fly.dz) < .001 && fly.moved > .1, `the flywheel turns in the plane it faces the camera in (rim moved ${fly.moved} m, ${fly.dz} m in depth)`);
check(fly.off < .005, `the starting dog sits on the flywheel's axle (${fly.off} m off)`);
// running from the start of level 1: the flywheel turns, the lamp is lit
const r0 = await p.ev(() => window.__iv.M.gen.getObjectByName('flywheel').rotation.z);
await frame(p); await p.live(20);
const run = await p.ev(() => { const v = window.__iv, l = v.M.gen.getObjectByName('status_lamp'); let k = 0; l.traverse(x => { if (x.isMesh) k = Math.max(k, x.material.emissiveIntensity || 0); }); return { rz:v.M.gen.getObjectByName('flywheel').rotation.z, on:v.genActive(), lamp:+k.toFixed(2) }; });
check(run.on && run.rz !== r0 && run.lamp > .5, `Old Faithful runs: the flywheel turns (${r0.toFixed(2)} -> ${run.rz.toFixed(2)}), the lamp is lit (${run.lamp})`);
// stages: Generator tune-up (gen) and Fuel saver (fuel)
const stage = (g, f) => p.ev(([g, f]) => { const v = window.__iv; v.S.up.gen = g; v.S.up.fuel = f; v.applyUpgradeVisuals(); }, [g, f]);
const EXPECT = {
  '0,0':{ x1_rag:true, s1_air:false, x2_stack:true, s2_stack:false, s2_guard:false, x3_hoses:true, s3_hoses:false, xf1_line:true, f1_line:false, xf2_tank:true, f2_tank:false, xf2_dec_diesel:true, f2_dec_diesel:false, f3_meter:false, status_lamp:true },
  '1,1':{ x1_rag:false, s1_air:true, x2_stack:true, s2_stack:false, xf1_line:false, f1_line:true, xf2_tank:true, f2_tank:false },
  '2,2':{ s1_air:true, x2_stack:false, s2_stack:true, s2_guard:true, x3_hoses:true, xf2_tank:false, f2_tank:true, xf2_dec_diesel:false, f2_dec_diesel:true, f3_meter:false },
  '3,3':{ x3_hoses:false, s3_hoses:true, f3_meter:true, status_lamp:true },
  '3,0':{ s1_air:true, s2_stack:true, s3_hoses:true, xf1_line:true, xf2_tank:true, f3_meter:false },
  '0,3':{ x1_rag:true, x2_stack:true, x3_hoses:true, f1_line:true, f2_tank:true, f3_meter:true },
};
const looks = {};
for (const k of Object.keys(EXPECT)) { const [g, f] = k.split(',').map(Number); await stage(g, f); const v = await vis(p); const bad = Object.entries(EXPECT[k]).filter(([n, want]) => v[n] !== want);
  check(!bad.length, `tune-up ${g}, fuel saver ${f}: the right parts show` + (bad.length ? ': ' + bad.map(([n, w]) => `${n} should be ${w ? 'shown' : 'hidden'}`).join(', ') : ''));
  looks[k] = await p.ev(() => { const m = window.__iv.M.gen; return Object.fromEntries(Object.entries(m.userData.hdM).map(([g, mat]) => [g, Object.fromEntries(Object.entries(mat.userData.hdU).filter(([n]) => !/Col$/.test(n)).map(([n, u]) => [n, +u.value.toFixed(3)]))])); });
  if (g === f) { await frame(p); await p.live(6); await p.screenshot({ path:path.join(outDir, `gen_s${g}f${f}.png`) }); } }
check(looks['3,3'].old.uWear < looks['0,0'].old.uWear - .3 && looks['3,3'].old.uLiv === 0, `the third tune-up repaints her in her own red (wear ${looks['0,0'].old.uWear} -> ${looks['3,3'].old.uWear}, no new livery)`);
check(looks['2,2'].old.uWear > .5, `before that she keeps her fifty years of chipped paint (wear ${looks['2,2'].old.uWear})`);
const dk = await p.ev(() => { const u = window.__iv.M.gen.userData.hdM.old.userData.hdU; return { dust:'#' + u.uDustCol.value.getHexString(), ref:+u.uLivRef.value.toFixed(4) }; });
check(dk.dust === '#4a4640', `what settles on her is oily soot (${dk.dust})`);
const worn = await p.ev(() => { const v = window.__iv; v.S.cond.engine = 15; v.hdApply(v.M.gen); const a = v.M.gen.userData.hdM.old.userData.hdU; const r = [a.uWear.value, a.uGrime.value];
  v.S.cond.engine = 100; v.hdApply(v.M.gen); return [r, [a.uWear.value, a.uGrime.value]]; });
check(worn[0].every((x, i) => x > worn[1][i]), `a run-down engine wears and dirties her, a service brings it back (${worn[0].map(x => x.toFixed(2))} -> ${worn[1].map(x => x.toFixed(2))})`);
const cost = await p.ev(() => { const v = window.__iv; let calls = 0, tris = 0; v.M.gen.traverse(o => { if (o.isMesh) { let vv = true; for (let q = o; q; q = q.parent) if (!q.visible) vv = false; if (vv) { calls++; tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } } });
  return { calls, tris }; });
console.log('cost', JSON.stringify(cost));
check(cost.calls <= 60, `draw calls for Old Faithful fully upgraded: ${cost.calls}; triangles ${cost.tris}`);
// the Mk II takes her place at level 2: every part of the Mk I hides and stays hidden
await p.ev(async () => { const v = window.__iv, S = v.S; S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); S.up.gen2 = 1; v.applyUpgradeVisuals(); });
await p.live(30);
const mk2 = await p.ev(() => { const v = window.__iv; let shown = 0; v.M.gen.traverse(o => { if (o.isMesh && o.visible) { let vv = true; for (let q = o; q; q = q.parent) if (!q.visible) vv = false; if (vv) shown++; } }); return { mk2:!!v.M.gen2, shown }; });
check(mk2.mk2 && mk2.shown === 0, `Generator Mk II stands in her place and none of the Mk I shows (${mk2.shown} parts)`);
check(!p.errs.length, 'no errors with the HD generator' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 3. ?hd=0: the simpler generator, as before -------------------------------------------------------------------------------------
p = await page('?hd=0', 2);
await frame(p); await p.live(8); await p.screenshot({ path:path.join(outDir, 'old_gen.png') });
const old = await p.ev(() => { const v = window.__iv, fw = v.M.gen.getObjectByName('flywheel'), x0 = fw.rotation.x; v.genTurn(.3); const x1 = fw.rotation.x; v.genTurn(-.3); return { hd:v.isHD(v.M.gen), turn:+(x1 - x0).toFixed(2), crank:v.P.genCrank }; });
check(!old.hd && old.turn === .3 && !old.crank, `?hd=0 keeps the old generator, its flywheel turning on x as before (${JSON.stringify(old)})`);
check(!p.errs.length, 'no errors with the old generator' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close(); await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
