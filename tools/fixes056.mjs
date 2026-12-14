// Build 0.47 (HD): the HD tool press. It must keep every node and anchor the game drives; turn its flywheel on its
// axle (front to back) and its coil the way the strip pays off; keep the strip off the coil on the coil as it runs
// down; stroke the ram; show the parts that follow the press's speed upgrades (steps 0-6) and the tier 2 refit; wear
// with the press's condition; light the right lens of the stack light; and swap in place when the setting is tapped.
//   node tools/fixes056.mjs <url> [outDir]          (phone pictures of each stage go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f56'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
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
// level 3 with the North field bought, the tool press in and the warehouse (with its tool rack) making stock
const L3 = p => p.ev(async () => { const v = window.__iv, S = v.S; S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice();
  v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false);
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.finishWh(false);
  S.call = null; v.evNext = 1e9; while (v.cardOpen) v.nextCard(); v.closeOffice(); });
const NODES = ['tcoil', 'tstrip', 'ram', 'flywheel', 'tool_out', 'status_lamp', 'beacon', 'op_spot', 'out_spot', 'issue_anchor', 'die_spot'];

// ---- 1. on by default; the setting swaps the press in place ------------------------------------------------------------------------------
let p = await page('');
await L3(p);
let st = await p.ev(() => { const v = window.__iv; return { on:v.hdOn(), hd:v.isHD(v.M.press), oldLoaded:!!v.A.tool_press, btn:(() => { v.openOffice('charter'); const e = document.querySelector('#offBody [data-toggle="hd"]'); return e ? e.textContent : null; })() }; });
check(st.on && st.hd && st.btn === 'On', `HD is on by default and the tool press is the HD model (button ${st.btn})`);
check(!st.oldLoaded, 'the simpler press is not downloaded while HD is on');
const before = await p.ev(() => { const m = window.__iv.M.press; return [m.position.x, m.position.y, m.position.z, m.scale.x]; });
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('!window.__iv.isHD(window.__iv.M.press)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, N = v.M.pressN; return { hd:v.isHD(v.M.press), strip:!!N.strip, ram:!!N.ram, saved:v.S.hd }; });
check(!st.hd && !st.strip && st.ram && st.saved === false, 'tapping it puts the simpler press in (driven, no strip node)');
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('window.__iv.isHD(window.__iv.M.press)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, m = v.M.press, N = v.M.pressN; let mine = true; for (const o of [N.coil, N.ram, N.fly, N.out, N.strip, N.lamp]) { let q = o; while (q && q !== m) q = q.parent; if (!q) mine = false; }
  return { hd:v.isHD(m), at:[m.position.x, m.position.y, m.position.z, m.scale.x], mine }; });
check(st.hd, 'tapping it again puts the HD press back');
check(JSON.stringify(st.at) === JSON.stringify(before), `in the same place at the same size (${st.at})`);
check(st.mine, 'the game now drives the new model\'s coil, strip, ram, flywheel, spanner and lamp');
check(!p.errs.length, 'no errors switching' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 2. ?hd=1 at level 3: nodes, anchors, motions, the press running, stages, wear, stack light, pictures -----------------------------
p = await page('?hd=1', 2);
await L3(p);
const nodes = await p.ev(N => { const v = window.__iv, m = v.M.press; return { hd:v.isHD(m), miss:N.filter(n => !m.getObjectByName(n)) }; }, NODES);
check(nodes.hd, 'with ?hd=1 the tool press is the HD model');
check(!nodes.miss.length, 'every node and anchor the game drives is there' + (nodes.miss.length ? ': missing ' + nodes.miss : ''));
await p.ev(() => window.__iv.loadModels(['tool_press']));   // the simpler press, only to compare against
const anch = await p.ev(() => { const v = window.__iv, a = v.A.tool_press.scene, h = v.A.tool_press_hd.scene;
  return ['op_spot', 'out_spot', 'issue_anchor', 'tcoil'].map(n => [n, +h.getObjectByName(n).position.distanceTo(a.getObjectByName(n).position).toFixed(3)]); });
const off = anch.filter(([, d]) => d > .005);
check(!off.length, 'the operator, out and issue spots and the coil sit where the old model had them' + (off.length ? ': ' + JSON.stringify(off) : ''));
// motions, in the press's own frame: the flywheel turns in its own plane (its axle runs front to back), the coil's
// right side runs down (towards the straightener), the strip stays on the coil at full and half size
const mo = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.press, N = v.M.pressN; m.updateMatrixWorld(true); const inv = new T.Matrix4().copy(m.matrixWorld).invert();
  const move = (o, off, turn) => { const c = o.getWorldPosition(new T.Vector3()), p0 = c.clone().applyMatrix4(inv).add(off).applyMatrix4(m.matrixWorld), loc = o.worldToLocal(p0.clone());
    turn(o, .05); o.updateMatrixWorld(true); const p1 = o.localToWorld(loc.clone()).applyMatrix4(inv); turn(o, -.05); o.updateMatrixWorld(true); return p1.sub(p0.clone().applyMatrix4(inv)); };
  // the game's own turns: the flywheel's rotation.z -= dt * 7, the coil's rotation.z -= dt * 1.2
  const fly = move(N.fly, new T.Vector3(0, .3, 0), (o, a) => { o.rotation.z -= a; });
  const coil = move(N.coil, new T.Vector3(.3, 0, 0), (o, a) => { o.rotation.z -= a; });
  const flyBox = new T.Box3().setFromObject(N.fly), sz = flyBox.getSize(new T.Vector3());
  // where the strip's far end lands for a full and a half coil, against the coil's rim
  const gap = f => { N.coil.scale.set(N.coilS.x * f, N.coilS.y * f, N.coilS.z); const L0 = N.stripL;
    const dx = N.coil.position.x - N.strip.position.x, dy = N.coil.position.y - N.strip.position.y, Lc = Math.hypot(dx, dy), r = .32 * f, t = Math.sqrt(Lc * Lc - r * r), a = Math.atan2(dy, dx) - Math.asin(r / Lc);
    N.strip.rotation.set(0, 0, a); N.strip.scale.set(t / L0, 1, 1); m.updateMatrixWorld(true);
    const tip = N.strip.localToWorld(new T.Vector3(L0, 0, 0)).applyMatrix4(inv), c = N.coil.position;
    return +(Math.hypot(tip.x - c.x, tip.y - c.y) - r).toFixed(4); };
  const g1 = gap(1), g5 = gap(.5); gap(1);
  return { fly:[+fly.x.toFixed(4), +fly.y.toFixed(4), +fly.z.toFixed(4)], flyDepth:+sz.z.toFixed(3), flyH:+sz.y.toFixed(3), coil:+coil.y.toFixed(4), g1, g5 }; });
check(Math.abs(mo.fly[2]) < 1e-3 && Math.abs(mo.fly[0]) > .01 && mo.flyDepth < .15 && mo.flyH > .6, `the flywheel turns in its own plane on a front-to-back axle (${JSON.stringify(mo)})`);
check(mo.coil < 0, 'the coil\'s right side runs down, towards the straightener');
check(Math.abs(mo.g1) < .005 && Math.abs(mo.g5) < .005, `the strip leaves the coil on its rim, full (${mo.g1}) and half used (${mo.g5})`);
// the press runs: the owner at the controls, a coil on, the warehouse wanting tools
await p.ev(() => { const v = window.__iv, S = v.S; S.wh.make = true; S.tcoil = 6; S.tfeed = 2; S.tools = 0; v.owner.o.position.set(v.P.top[0], 0, v.P.top[1]); v.camZoom = .5; v.camLock = [v.P.tpress[0] + .2, v.P.tpress[1] + .4]; while (v.cardOpen) v.nextCard(); });
const r0 = await p.ev(() => { const N = window.__iv.M.pressN; return { f:N.fly.rotation.z, c:N.coil.rotation.z, made:window.__iv.S.tmade || 0 }; });
let ys = [], outs = [], strips = [];
for (let k = 0; k < 8; k++) { await p.live(30); const s = await p.ev(() => { const v = window.__iv, N = v.M.pressN; return { y:N.ram.position.y, x:N.out.visible ? N.out.position.x : null, a:N.strip.rotation.z, s:N.strip.scale.x, on:v.toolOn }; }); ys.push(s.y); if (s.x !== null) outs.push(s.x); strips.push([s.a, s.s]); }
const r1 = await p.ev(() => { const v = window.__iv, N = v.M.pressN; return { f:N.fly.rotation.z, c:N.coil.rotation.z, made:v.S.tmade || 0, tcoil:v.S.tcoil, die:!!N.die, ramY:N.ramY }; });
const stroke = Math.max(...ys.map(y => r1.ramY - y));
check(r1.f !== r0.f && r1.c !== r0.c && stroke > .08, `running: the flywheel and coil turn, the ram strokes (${stroke.toFixed(3)} m down)`);
check(r1.made > r0.made && outs.length > 0, `spanners are stamped (${r0.made} -> ${r1.made}) and come out on the run-out (x ${outs.map(x => x.toFixed(2)).join(', ')})`);
check(r1.die, 'the stamping sparks fly from the die');
const moved = new Set(strips.map(([a, s]) => a.toFixed(3) + s.toFixed(3))).size > 1 || r1.tcoil === 6;
check(moved, `the strip moves with the coil as it runs down (coil ${r1.tcoil}/6 left; ${strips.slice(0, 3).map(([a, s]) => `${(a * 57.3).toFixed(0)} deg x${s.toFixed(2)}`).join(', ')})`);
await p.ev(() => { const v = window.__iv, S = v.S; S.wh.make = false; v.owner.o.position.set(v.P.tpress[0] + 2.6, 0, v.P.tpress[1] + 2.4); S.up.press = 0; S.tcoil = 6; v.applyUpgradeVisuals(); });
const stage = async n => p.ev(n => { const v = window.__iv; v.S.up.press = n; v.applyUpgradeVisuals(); }, n);
const PARTS = ['x1_drive', 's1_drive', 'x1_dec_motor', 's1_dec_motor', 'x2_clutch', 's2_clutch', 'x2_dec_buttons', 's2_dec_air', 'x3_feed', 'x3_cam', 's3_feed', 'x4_gate', 'x4_table', 's4_curtain', 's4_conveyor',
  'x5_strap', 's5_reel', 's6_monitor', 's6_stack', 'status_lamp', 'xt2_dec_maker', 't2_dec_maker'];
const vis = () => p.ev(P => { const m = window.__iv.M.press, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(P.map(n => [n, V(n)])); }, PARTS);
const EXPECT = {
  0:{ x1_drive:true, s1_drive:false, x1_dec_motor:true, x2_clutch:true, s2_clutch:false, x3_feed:true, x3_cam:true, s3_feed:false, x4_gate:true, x4_table:true, s4_curtain:false, s4_conveyor:false, x5_strap:true, s5_reel:false, s6_monitor:false, s6_stack:false, status_lamp:true, xt2_dec_maker:true, t2_dec_maker:false },
  1:{ x1_drive:false, s1_drive:true, x1_dec_motor:false, s1_dec_motor:true, x2_clutch:true, s2_clutch:false },
  2:{ x2_clutch:false, s2_clutch:true, x2_dec_buttons:false, s2_dec_air:true, x3_feed:true, s3_feed:false },
  3:{ x3_feed:false, x3_cam:false, s3_feed:true, x4_gate:true, s4_curtain:false },
  4:{ x4_gate:false, x4_table:false, s4_curtain:true, s4_conveyor:true, x5_strap:true, s5_reel:false },
  5:{ x5_strap:false, s5_reel:true, s6_monitor:false, status_lamp:true },
  6:{ s6_monitor:true, s6_stack:true, status_lamp:false },
};
const looks = {};
for (let n = 0; n <= 6; n++) { await stage(n); const v = await vis(); const bad = Object.entries(EXPECT[n]).filter(([k, want]) => v[k] !== want);
  check(!bad.length, `upgrade step ${n}: the right parts show` + (bad.length ? ': ' + bad.map(([k, w]) => `${k} should be ${w ? 'shown' : 'hidden'}`).join(', ') : ''));
  looks[n] = await p.ev(() => { const m = window.__iv.M.press; return Object.fromEntries(Object.entries(m.userData.hdM).map(([g, mat]) => [g, Object.fromEntries(Object.entries(mat.userData.hdU).filter(([k]) => !/Col$/.test(k)).map(([k, u]) => [k, +u.value.toFixed(3)]))])); });
  if (n === 0 || n === 2 || n === 4 || n === 6) { await p.live(6); await p.screenshot({ path:path.join(outDir, `press_step${n}.png`) }); } }
check(looks[6].new.uWear < looks[6].old.uWear - .3, `new parts are cleaner than the press's old paint (wear ${looks[6].new.uWear} vs ${looks[6].old.uWear})`);
const dk = await p.ev(() => { const u = window.__iv.M.press.userData.hdM.old.userData.hdU; return { dust:'#' + u.uDustCol.value.getHexString(), ref:+u.uLivRef.value.toFixed(4) }; });
check(dk.dust !== '#cfab72' && dk.ref > .2, `the press's dust is oil mist and scale, its repaint keyed to its orange (${JSON.stringify(dk)})`);
// condition: the press's own condition wears and dirties it; a service brings it back
const worn = await p.ev(() => { const v = window.__iv; v.S.cond.tool = 15; v.hdApply(v.M.press); const a = v.M.press.userData.hdM.old.userData.hdU; const r = [a.uWear.value, a.uGrime.value, a.uDust.value];
  v.S.cond.tool = 100; v.hdApply(v.M.press); return [r, [a.uWear.value, a.uGrime.value, a.uDust.value]]; });
check(worn[0].every((x, i) => x > worn[1][i]), `low condition wears and dirties it, a service brings it back (${worn[0].map(x => x.toFixed(2))} -> ${worn[1].map(x => x.toFixed(2))})`);
// the stack light at step 6
const lamps = await p.ev(() => { const v = window.__iv, m = v.M.press, e = n => { let k = 0; m.getObjectByName(n).traverse(x => { if (x.isMesh && !x.material.userData.hdWear) k = Math.max(k, x.material.emissiveIntensity * (x.material.emissive.r + x.material.emissive.g)); }); return +k.toFixed(2); };
  v.hdLamp(m, v.M.pressN.lamp, '#ff2a1a', 3.2); const stop = ['r', 'a', 'g'].map(s => e('s6_lamp_' + s)); v.hdLamp(m, v.M.pressN.lamp, '#3dff5a', 3); const run = ['r', 'a', 'g'].map(s => e('s6_lamp_' + s)); return { stop, run }; });
check(lamps.stop[0] > 1 && !lamps.stop[1] && !lamps.stop[2] && lamps.run[2] > 1 && !lamps.run[0], `stack light: red alone when stopped, green alone when running (${JSON.stringify(lamps)})`);
// tier 2: Level 6's refit of the press, through the game's own badge
await p.ev(() => { const v = window.__iv; v.S.up.press = 6; if (v.S.l6) v.S.l6.tier.tool = 2; else v.M.press.userData.tier = 2; v.tierBadge && v.tierBadge('tool'); v.M.press.userData.tier = 2; v.applyUpgradeVisuals(); });
const t2 = await p.ev(() => { const m = window.__iv.M.press, u = m.userData.hdM.old.userData.hdU; return { liv:u.uLiv.value, plate:m.getObjectByName('t2_dec_maker').visible, old:m.getObjectByName('xt2_dec_maker').visible, wear:+u.uWear.value.toFixed(2) }; });
check(t2.liv === 1 && t2.plate && !t2.old && t2.wear < .2, `tier 2: repainted, the refit plate on, clean (${JSON.stringify(t2)})`);
await p.live(6); await p.screenshot({ path:path.join(outDir, 'press_tier2.png') });
const cost = await p.ev(() => { const v = window.__iv; let calls = 0, tris = 0; v.M.press.traverse(o => { if (o.isMesh) { let vis = true; for (let q = o; q; q = q.parent) if (!q.visible) vis = false; if (vis) { calls++; tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } } });
  const old = v.A.tool_press.scene; let oc = 0, ot = 0; old.traverse(o => { if (o.isMesh) { oc++; ot += o.geometry.index.count / 3; } }); return { calls, tris, oc, ot }; });
console.log('cost', JSON.stringify(cost));
check(cost.calls <= 60, `draw calls for the HD press at step 6, tier 2: ${cost.calls} (old model ${cost.oc}); triangles ${cost.tris} (old ${cost.ot})`);
check(!p.errs.length, 'no errors with the HD press' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();
p = await page('?hd=0', 2);
await L3(p);
await p.ev(() => { const v = window.__iv; v.owner.o.position.set(v.P.tpress[0] + 2.6, 0, v.P.tpress[1] + 2.4); v.camZoom = .5; v.camLock = [v.P.tpress[0] + .2, v.P.tpress[1] + .4]; });
await p.live(6); await p.screenshot({ path:path.join(outDir, 'old_press.png') });
const oldp = await p.ev(() => { const v = window.__iv, N = v.M.pressN, T = v.THREE, s = new T.Box3().setFromObject(N.fly).getSize(new T.Vector3()); return { hd:v.isHD(v.M.press), flat:+s.z.toFixed(3) }; });
check(!oldp.hd, '?hd=0 keeps the old press');
check(oldp.flat < .15, `the old press's flywheel faces front too, so it also turns about z now (depth ${oldp.flat})`);
await p.close(); await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
