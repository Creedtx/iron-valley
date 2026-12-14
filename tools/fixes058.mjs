// Build 0.49 (HD): Generator Mk II, the canopied 1973 set, along the plinth facing the camera, with the Mk III booster set
// end-on at the plinth's east end. It must keep every node and anchor the game drives; turn the Mk II's roof fan about
// the vertical and the booster's fan in the plane it faces the camera in; smoke from both stacks once the booster runs;
// show the parts that follow the Mk II (steps 1-7), Mk III (steps 1-5) and Fuel saver (steps 0-3) lines; move the fixer's
// and the diesel filler's spots to the plinth's front strip, where they are walked to; close the slot behind the sets and
// the booster's corner; put the beacon on the canopy roof; hide the whole Mk I; swap in place when the setting is tapped;
// come back the same from a saved game; and leave ?hd=0 with the simpler Mk II, as before.
//   node tools/fixes058.mjs <url> [outDir]          (phone pictures of each stage go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f58'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(q, dpr = 1, fresh = true){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:dpr });
  await p.setRequestInterception(true);
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
    if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
    if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) p.errs.push(m.text()); });
  if (fresh) await p.evaluateOnNewDocument(() => { try { if (!sessionStorage.getItem('s')) { sessionStorage.setItem('s', '1'); localStorage.clear(); } } catch(e){} });
  p.ev = (f, a) => p.evaluate(f, a);
  p.open = async () => { await p.goto(url + q, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
    await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); }); };
  p.live = async n => { const f0 = await p.ev(() => { window.__iv.hold = false; return window.__iv.frames; }); const t0 = Date.now();
    while (Date.now() - t0 < 120000 && await p.ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 100)); await p.ev(() => { window.__iv.hold = true; }); };
  await p.open(); return p;
}
// level 2 with the Mk II fitted (the level's own choice card: Mk II or the warehouse first)
const toL2 = p => p.ev(async () => { const v = window.__iv, S = v.S; S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); S.up.gen2 = 1; v.applyUpgradeVisuals(); });
const frame = p => p.ev(() => { const v = window.__iv; v.camZoom = .42; v.camLock = [v.P.gen[0] + .1, v.P.gen[1] + .6]; v.owner.o.position.set(v.P.gen[0] + 2.9, 0, v.P.gen[1] + 2.6); });
const NODES = ['gen2_fan', 'gen2_fan_blades', 'gen3_fan', 'gen3_fan_blades', 'gen2_lamp', 'fix_spot', 'filler_spot', 'issue_anchor', 'smoke', 'smoke2', 'feed_spot', 'alt_spot', 'beacon_spot', 'b1_booster'];
const PARTS = ['x6_tbox', 's6_tbox', 'x3_exh', 's3_exh', 's2_air', 'x4_grille', 's4_hood', 'x5_meters', 'x5_dec_meters', 's5_module', 's5_dec_auto', 's7_hoods',
  'f1_sep', 'f2_gov', 'f3_meter', 'b1_booster', 'xb2_air', 'b2_turbo', 'b3_sync', 'b3_dec_volts', 'xb4_hose', 'b4_tank', 'xb5_stack', 'b5_stack', 'gen3_fan_blades', 'gen2_lamp'];
const vis = p => p.ev(P => { const m = window.__iv.M.gen2, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(P.map(n => [n, V(n)])); }, PARTS);
const shown = (p, k) => p.ev(k => { let n = 0; window.__iv.M[k].traverse(o => { if (!o.isMesh) return; for (let q = o; q; q = q.parent) if (!q.visible) return; n++; }); return n; }, k);

// ---- 1. HD by default at level 2: the Mk II and its spots, collision, beacon, fans, smoke, stages, pictures -------------------------------
let p = await page('', 2);
await toL2(p); await p.live(20);
let st = await p.ev(N => { const v = window.__iv, m = v.M.gen2; return { hd:v.isHD(m), on:v.hdOn(), miss:m ? N.filter(n => !m.getObjectByName(n)) : N, oldMk2:!!v.A.generator_mk2, at:m && [m.position.x, +m.position.y.toFixed(3), m.position.z, m.rotation.y], g:v.P.gen }; }, NODES);
check(st.on && st.hd, 'HD is on by default and Generator Mk II is the HD model');
check(st.at && st.at[0] === st.g[0] && st.at[2] === st.g[1] && st.at[1] === .14 && st.at[3] === 0, `it stands on the plinth top, square to the camera (${st.at})`);
check(!st.miss.length, 'every node and anchor the game drives is there' + (st.miss.length ? ': missing ' + st.miss : ''));
check(await shown(p, 'gen') === 0, 'none of the Mk I shows');
// spots: the fixer and the diesel filler on the plinth's front strip, the smoke from both stacks, the feed from the gland
const sp = await p.ev(() => { const v = window.__iv, P = v.P, g = P.gen, T = v.THREE, m = v.M.gen2, r = a => a && a.map(x => +x.toFixed(2)), w = n => m.getObjectByName(n).getWorldPosition(new T.Vector3());
  const f = v.M.feedMesh.geometry.attributes.position, f0 = new T.Vector3(f.getX(0), f.getY(0), f.getZ(0));
  return { g, fix:r([P.genFix[0] - g[0], P.genFix[1] - g[1]]), fill:r([P.filler[0] - g[0], P.filler[1] - g[1]]), face:r(P.fillerFace), ex:r(P.exhaust), ex2:r(P.exhaust2),
    ex0:+w('smoke').distanceTo(new T.Vector3(...P.exhaust)).toFixed(3), feed:+f0.distanceTo(new T.Vector3(...P.genFeed)).toFixed(3), alt:r(P.genAlt), crank:P.genCrank,
    beacon:r(P.genBeacon), bg:r(v.M.genBeacon.g.position.toArray()), cols:Object.fromEntries(['gen', 'genBack', 'genEast'].map(k => [k, v.COLKEYS().includes(k)])), kw:v.genKW() }; });
check(sp.fix[1] > .85 && sp.fix[1] < 1.25 && Math.abs(sp.fix[0]) < 1.2, `the fixer works from the plinth's front strip, at the set's door (${sp.fix} from the plinth centre)`);
check(sp.fill[1] > .85 && sp.fill[1] < 1.25 && sp.fill[0] < -.8, `the diesel filler is on the front of the base tank, at its west end (${sp.fill})`);
check(sp.face && Math.abs(sp.face[0] - sp.g[0] - sp.fill[0]) < .01 && Math.abs(sp.face[1] - sp.g[1]) < .01, `whoever fills it faces the tank, straight in (${sp.face})`);
check(sp.ex0 < .01 && sp.ex[1] > 1.8, `the Mk II smokes from its own exhaust outlet on the roof (${sp.ex})`);
check(sp.ex2 && sp.ex2[0] > sp.g[0] + .8 && sp.ex2[1] > 1.8, `the booster has its own stack, at the east end (${sp.ex2})`);
check(sp.feed < .06, `the cable to the switchboard is laid from the new set's gland (${sp.feed} m)`);
check(sp.alt && Math.hypot(sp.alt[0] - sp.g[0], sp.alt[2] - sp.g[1]) < 1, `the alternator sparks at its terminals (${sp.alt})`);
check(!sp.crank, 'the Mk II has no starting handle (an electric start)');
check(sp.beacon[1] > 1.5 && JSON.stringify(sp.beacon) === JSON.stringify(sp.bg), `the beacon sits on the canopy roof (${sp.beacon})`);
check(sp.cols.gen && sp.cols.genBack && sp.cols.genEast, 'the sets, the slot behind them and the booster corner are solid');
check(sp.kw === 16, `Generator Mk II step 1 gives 16 kW (${sp.kw})`);
// walked to: from the switchboard spot and the gate, to the fixer's and the filler's spots, never through a wall or a machine
const walks = await p.ev(() => { const v = window.__iv, P = v.P, out = [];
  for (const a of [P.boardSpot, P.frontIn, P.pump]) for (const [n, t] of [['fix', P.genFix], ['filler', P.filler]]) { const c = { o:{ position:{ x:a[0], z:a[1] } } }; v.goTo(c, ...t);
    let px = a[0], pz = a[1], bad = null; for (const [x, z] of c.path) { if (v.segBlocked(px, pz, x, z, .1)) bad = `${px.toFixed(2)},${pz.toFixed(2)} -> ${x.toFixed(2)},${z.toFixed(2)}`; px = x; pz = z; }
    out.push({ n, cut:!!c.path.cut, bad, end:+Math.hypot(px - t[0], pz - t[1]).toFixed(2), inWall:v.wallAt(t[0], t[1]) }); }
  return out; });
const wb = walks.filter(w => w.cut || w.bad || w.end > .05 || w.inWall);
check(!wb.length, `the fixer's and the filler's spots are walked to from the board, the gate and the pump (${walks.length} walks)` + (wb.length ? ': ' + JSON.stringify(wb) : ''));
// the Mk II's roof fan turns about the vertical; the booster's fan, once fitted, in the plane facing the camera
await p.ev(() => { const v = window.__iv; v.S.up.gen3 = 1; v.applyUpgradeVisuals(); });
const fans = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.gen2, f2 = m.getObjectByName('gen2_fan'), f3 = m.getObjectByName('gen3_fan'); m.updateMatrixWorld(true);
  const tip = (f, x) => f.localToWorld(new T.Vector3(...x)); const a0 = tip(f2, [.2, 0, 0]), b0 = tip(f3, [.15, 0, 0]);
  const r2 = f2.rotation.y, r3 = f3.rotation.z; f2.rotation.y += .5; f3.rotation.z += .5; m.updateMatrixWorld(true); const a1 = tip(f2, [.2, 0, 0]), b1 = tip(f3, [.15, 0, 0]); f2.rotation.y = r2; f3.rotation.z = r3;
  return { a:[+(a1.y - a0.y).toFixed(4), +a1.distanceTo(a0).toFixed(3)], b:[+(b1.z - b0.z).toFixed(4), +b1.distanceTo(b0).toFixed(3)], r2, r3 }; });
check(Math.abs(fans.a[0]) < .001 && fans.a[1] > .05, `the Mk II's roof fan turns flat under its grille (tip moved ${fans.a[1]} m, ${fans.a[0]} m up or down)`);
check(Math.abs(fans.b[0]) < .001 && fans.b[1] > .05, `the booster's fan turns behind its guard, facing the camera (tip moved ${fans.b[1]} m, ${fans.b[0]} m in depth)`);
await frame(p); await p.live(30);
const run = await p.ev(() => { const v = window.__iv, m = v.M.gen2, l = m.getObjectByName('gen2_lamp'); let k = 0; l.traverse(x => { if (x.isMesh) k = Math.max(k, x.material.emissiveIntensity || 0); });
  return { on:v.genActive(), r2:m.getObjectByName('gen2_fan').rotation.y, r3:m.getObjectByName('gen3_fan').rotation.z, lamp:+k.toFixed(2), kw:v.genKW() }; });
check(run.on && run.r2 !== fans.r2 && run.r3 !== fans.r3 && run.lamp > .5, `both sets run: the roof fan (${fans.r2.toFixed(2)} -> ${run.r2.toFixed(2)}) and the booster's fan turn (${fans.r3.toFixed(2)} -> ${run.r3.toFixed(2)}), the lamp is lit (${run.lamp})`);
check(run.kw === 22, `with the Mk III booster the yard has 22 kW (${run.kw})`);
const smoke = await p.ev(async () => { const v = window.__iv, P = v.P, T = v.THREE, near = (q, s) => q.visible && q.position.distanceTo(new T.Vector3(...s)) < .9; let a = 0, c = 0;
  for (let i = 0; i < 40; i++) { v.hold = false; await new Promise(r => setTimeout(r, 60)); v.hold = true; for (const q of v.scene.children) { if (!q.isSprite) continue; if (near(q, P.exhaust)) a++; if (near(q, P.exhaust2)) c++; } } return [a, c]; });
check(smoke[0] > 0 && smoke[1] > 0, `smoke rises from both stacks (puffs seen near the Mk II's ${smoke[0]}, the booster's ${smoke[1]})`);
// stages: Mk II (gen2), Mk III (gen3), Fuel saver (fuel)
const stage = (a, c, f) => p.ev(([a, c, f]) => { const v = window.__iv; v.S.up.gen2 = a; v.S.up.gen3 = c; v.S.up.fuel = f; v.applyUpgradeVisuals(); }, [a, c, f]);
const EXPECT = {
  '1,0,0':{ x6_tbox:true, s6_tbox:false, x3_exh:true, s3_exh:false, s2_air:false, x4_grille:true, s4_hood:false, x5_meters:true, x5_dec_meters:true, s5_module:false, s5_dec_auto:false, s7_hoods:false,
            f1_sep:false, f2_gov:false, f3_meter:false, b1_booster:false, xb2_air:false, b2_turbo:false, b3_sync:false, b3_dec_volts:false, xb4_hose:false, b4_tank:false, xb5_stack:false, b5_stack:false, gen2_lamp:true },
  '1,1,1':{ b1_booster:true, xb2_air:true, b2_turbo:false, b3_sync:false, xb4_hose:true, b4_tank:false, xb5_stack:true, b5_stack:false, gen3_fan_blades:true, f1_sep:true, f2_gov:false, f3_meter:false },
  '3,3,2':{ f1_sep:true, f2_gov:true, f3_meter:false, s2_air:true, x3_exh:false, s3_exh:true, x4_grille:true, s4_hood:false, xb2_air:false, b2_turbo:true, b3_sync:true, b3_dec_volts:true, xb4_hose:true, b4_tank:false },
  '5,5,3':{ x4_grille:false, s4_hood:true, x5_meters:false, x5_dec_meters:false, s5_module:true, s5_dec_auto:true, x6_tbox:true, s7_hoods:false, xb4_hose:false, b4_tank:true, xb5_stack:false, b5_stack:true, f2_gov:true, f3_meter:true },
  '7,5,3':{ x6_tbox:false, s6_tbox:true, s7_hoods:true, s5_module:true, s4_hood:true, s3_exh:true, s2_air:true, b5_stack:true },
  '7,0,0':{ s7_hoods:true, b1_booster:false, xb2_air:false, b5_stack:false, f1_sep:false },
};
const looks = {};
for (const k of Object.keys(EXPECT)) { const [a, c, f] = k.split(',').map(Number); await stage(a, c, f); const v = await vis(p); const bad = Object.entries(EXPECT[k]).filter(([n, want]) => v[n] !== want);
  check(!bad.length, `Mk II ${a}, Mk III ${c}, fuel saver ${f}: the right parts show` + (bad.length ? ': ' + bad.map(([n, w]) => `${n} should be ${w ? 'shown' : 'hidden'}`).join(', ') : ''));
  looks[k] = await p.ev(() => { const m = window.__iv.M.gen2; return Object.fromEntries(Object.entries(m.userData.hdM).map(([g, mat]) => [g, Object.fromEntries(Object.entries(mat.userData.hdU).filter(([n]) => !/Col$/.test(n)).map(([n, u]) => [n, +u.value.toFixed(3)]))])); });
  if (k !== '7,0,0') { await frame(p); await p.live(6); await p.screenshot({ path:path.join(outDir, `mk2_${a}_${c}_${f}.png`) }); } }
check(Object.values(looks['1,0,0']).every(u => u.uWear < .35), `the Mk II arrives in fresh green paint (wear ${Object.values(looks['1,0,0']).map(u => u.uWear)})`);
const dk = await p.ev(() => { const u = Object.values(window.__iv.M.gen2.userData.hdM)[0].userData.hdU; return { dust:'#' + u.uDustCol.value.getHexString() }; });
check(dk.dust === '#4a4640', `what settles on it is oily soot (${dk.dust})`);
const worn = await p.ev(() => { const v = window.__iv, m = v.M.gen2, u = () => Object.values(m.userData.hdM)[0].userData.hdU; v.S.cond.engine = 15; v.hdApply(m); const a = u(), r = [a.uWear.value, a.uGrime.value];
  v.S.cond.engine = 100; v.hdApply(m); const z = u(); return [r, [z.uWear.value, z.uGrime.value]]; });
check(worn[0].every((x, i) => x > worn[1][i]), `a run-down engine wears and dirties it, a service brings it back (${worn[0].map(x => x.toFixed(2))} -> ${worn[1].map(x => x.toFixed(2))})`);
await stage(7, 5, 3);
const cost = await p.ev(() => { const v = window.__iv; let calls = 0, tris = 0; v.M.gen2.traverse(o => { if (!o.isMesh) return; for (let q = o; q; q = q.parent) if (!q.visible) return; calls++; tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; });
  return { calls, tris }; });
console.log('cost', JSON.stringify(cost));
check(cost.calls <= 60, `draw calls for the Mk II and booster fully upgraded: ${cost.calls}; triangles ${cost.tris}`);
check(await shown(p, 'gen') === 0, 'after every stage none of the Mk I shows');
check(!p.errs.length, 'no errors with the HD Mk II' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
// a saved game comes back with the same set in the same place, its spots and collision as before
const saved = await p.ev(() => { const v = window.__iv; v.save(); return { fix:v.P.genFix.map(x => +x.toFixed(2)), fill:v.P.filler.map(x => +x.toFixed(2)) }; });
await p.reload({ waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
await p.ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); v.closeOffice(); });
st = await p.ev(() => { const v = window.__iv, P = v.P; return { lv:v.S.level, hd:v.isHD(v.M.gen2), up:[v.S.up.gen2, v.S.up.gen3], fix:P.genFix.map(x => +x.toFixed(2)), fill:P.filler.map(x => +x.toFixed(2)), east:v.COLKEYS().includes('genEast'), b5:(() => { const o = v.M.gen2 && v.M.gen2.getObjectByName('b5_stack'); for (let q = o; q && q !== v.M.gen2; q = q.parent) if (!q.visible) return false; return !!o; })() }; });
check(st.lv === 2 && st.hd && st.b5 && st.east && JSON.stringify(st.fix) === JSON.stringify(saved.fix) && JSON.stringify(st.fill) === JSON.stringify(saved.fill), `a saved game loads with the same HD set, stages, spots and collision (${JSON.stringify(st)})`);
// the setting swaps the Mk II in place, and back
await p.ev(() => { const v = window.__iv; v.openOffice('charter'); document.querySelector('#offBody [data-toggle="hd"]').click(); });
await p.waitForFunction('window.__iv.M.gen2 && !window.__iv.isHD(window.__iv.M.gen2)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, P = v.P, g = P.gen; return { hd:v.isHD(v.M.gen2), fill:P.filler.map(x => +x.toFixed(2)), ex2:P.exhaust2, east:v.COLKEYS().includes('genEast'), gen:v.COL ? null : null,
  beacon:P.genBeacon.map(x => +x.toFixed(2)), want:[+(g[0] + .5).toFixed(2), 1.45, +(g[1] - .55).toFixed(2)], fan:!!(v.M.gen2N && v.M.gen2N.fan), mk1:(() => { let n = 0; v.M.gen.traverse(o => { if (o.isMesh && o.visible) n++; }); return n; })() }; });
check(!st.hd && st.fan && JSON.stringify(st.fill) === JSON.stringify([4, -6.55]) && !st.ex2 && !st.east && JSON.stringify(st.beacon) === JSON.stringify(st.want) && st.mk1 === 0,
  `tapping it puts the simpler Mk II in, with the old filler, beacon and collision (${JSON.stringify(st)})`);
await p.ev(() => document.querySelector('#offBody [data-toggle="hd"]').click());
await p.waitForFunction('window.__iv.isHD(window.__iv.M.gen2)', { timeout:120000 }).catch(() => {});
st = await p.ev(() => { const v = window.__iv, m = v.M.gen2, P = v.P, T = v.THREE; m.updateMatrixWorld(true); const f = v.M.feedMesh.geometry.attributes.position;
  return { hd:v.isHD(m), at:[m.position.x, +m.position.y.toFixed(3), m.position.z], g:P.gen, east:v.COLKEYS().includes('genEast'), fix:P.genFix.map(x => +x.toFixed(2)),
    feed:+new T.Vector3(f.getX(0), f.getY(0), f.getZ(0)).distanceTo(new T.Vector3(...P.genFeed)).toFixed(3), fan:m.getObjectByName('gen2_fan') === v.M.gen2N.fan && m.getObjectByName('gen3_fan') === v.M.gen2N.fan3 }; });
check(st.hd && st.at[0] === st.g[0] && st.at[2] === st.g[1] && st.at[1] === .14 && st.east && JSON.stringify(st.fix) === JSON.stringify(saved.fix) && st.feed < .06 && st.fan,
  `tapping it again puts the HD Mk II back in the same place, with its spots, collision, cable and fans (${JSON.stringify(st)})`);
check(!p.errs.length, 'no errors switching' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 2. ?hd=0: the simpler Mk II, as before ----------------------------------------------------------------------------------------------
p = await page('?hd=0', 2);
await toL2(p); await p.ev(() => { const v = window.__iv; v.S.up.gen3 = 1; v.applyUpgradeVisuals(); }); await frame(p); await p.live(10); await p.screenshot({ path:path.join(outDir, 'old_mk2.png') });
const old = await p.ev(() => { const v = window.__iv, P = v.P, g = P.gen, m = v.M.gen2; return { hd:v.isHD(m), name:m.name, ry:+m.rotation.y.toFixed(3), x:+(m.position.x - g[0]).toFixed(2), loaded:!!v.A.generator_mk2_hd, fill:P.filler, ex2:P.exhaust2,
  gen:(() => { const c = v.COLKEYS(); return [c.includes('gen'), c.includes('genBack'), c.includes('genEast')]; })(), r0:m && v.M.gen2N.fan.rotation.y }; });
await p.live(10); const r1 = await p.ev(() => window.__iv.M.gen2N.fan.rotation.y);
check(!old.hd && old.ry === 1.571 && old.x === -.05 && !old.loaded && JSON.stringify(old.fill) === JSON.stringify([4, -6.55]) && !old.ex2 && JSON.stringify(old.gen) === '[true,true,false]' && r1 !== old.r0,
  `?hd=0 keeps the simpler Mk II end-on in Mk I's footprint, its fan turning, nothing of the HD set downloaded (${JSON.stringify(old)})`);
check(!p.errs.length, 'no errors with the simpler Mk II' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close(); await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); process.exit(fail.length ? 1 : 0);
