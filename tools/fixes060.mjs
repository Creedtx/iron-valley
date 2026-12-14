// Build 0.51 (HD): the Level 2 warehouse. With HD on (the default) the warehouse Big Tom's crew puts up is the HD model:
// the same place and footprint, the WAREHOUSE board on its shutter hood, the crates on its decks and the pipes on its
// cantilever arms exactly where the game stacks them, the Level 3 tool rack in its aisle with nothing of the building
// through it. Its blockwork and box-profile cladding come from the building shader (hdBldg); its racking grows with
// 'Warehouse racking' (s1 guards, s2 third cantilever column, s3 steel shelf panels for chipboard, s4 the stock board, s5 mercury-vapour
// high-bays for the battens; it is 1973). It must swap in place when the setting is tapped, come back the same from a saved game,
// and leave ?hd=0 with level2's simpler warehouse, the HD file not fetched.
//   node tools/fixes060.mjs <url> [outDir]          (phone pictures go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f60'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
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
  p.open = async () => { await p.goto(url + q, { waitUntil:'domcontentloaded', timeout:300000 }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 5', { timeout:300000 });
    await p.ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); S.tutDone = true; S.letter = true; v.evNext = 1e9; v.setWx('clear'); S.call = null; v.closeOffice(); }); };
  p.live = async n => { const f0 = await p.ev(() => { window.__iv.hold = false; return window.__iv.frames; }); const t0 = Date.now();
    while (Date.now() - t0 < 120000 && await p.ev(() => window.__iv.frames) < f0 + n) await new Promise(r => setTimeout(r, 100)); await p.ev(() => { window.__iv.hold = true; }); };
  await p.open(); return p;
}
const NODES = ['wh_hd_body', 'sign_spot', 'dec_main', 's1_guards', 's1_dec_climb', 's4_dec_board', 's2_cant', 'x3_decks', 's3_decks', 's4_board', 'x5_lights', 's5_lights'];
const PARTS = ['s1_guards', 's1_dec_climb', 's2_cant', 'x3_decks', 's3_decks', 's4_board', 's4_dec_board', 'x5_lights', 's5_lights'];
const WANT = st => ({ s1_guards:st >= 1, s1_dec_climb:st >= 1, s2_cant:st >= 2, x3_decks:st < 3, s3_decks:st >= 3, s4_board:st >= 4, s4_dec_board:st >= 4, x5_lights:st < 5, s5_lights:st >= 5 });
const vis = p => p.ev(P => { const m = window.__iv.M.wh, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(P.map(n => [n, V(n)])); }, PARTS);
// nobody about, no cards: the owner by the workshop, everyone met
const quiet = p => p.ev(() => { const v = window.__iv, S = v.S; for (const [id] of v.folk) S.met[id] = true; while (v.cardOpen) v.nextCard(); v.closeOffice(); const W = v.P.workshop; v.owner.o.position.set(W[0] + 2, 0, W[1] + 6); });
// the game's own zoom on the warehouse, or pulled back
const frame = (p, z = 1, dz = 1) => p.ev(([z, dz]) => { const v = window.__iv, W = v.P.wh; v.camZoom = z; v.camLock = [W[0], W[1] + dz]; }, [z, dz]);
const shot = async (p, name) => { await quiet(p); await p.live(14); await p.screenshot({ path:path.join(outDir, name + '.png') }); };
// the warehouse's own geometry (visible parts) against a box: how many of its vertices are inside (a solid in the way)
const CLASH = `(m, box, skipFloor) => { let n = 0; const T = window.__iv.THREE, q = new T.Vector3(); m.updateMatrixWorld(true);
  m.traverse(o => { if (!o.isMesh || o.material.name === 'IV_Decal') return; for (let a = o; a && a !== m; a = a.parent) if (!a.visible) return;
    const g = o.geometry.attributes.position; for (let i = 0; i < g.count; i++) { q.fromBufferAttribute(g, i).applyMatrix4(o.matrixWorld); if (skipFloor && q.y < .105) continue; if (box.containsPoint(q)) n++; } }); return n; }`;

// ---- 1. Level 2: the warehouse goes up; the HD model, its nodes, board, flags and shader ------------------------------------------
let p = await page('', 2);
await p.ev(async () => { const v = window.__iv, S = v.S; S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice();
  v.startWhBuild(false); v.finishWh(false); });
await quiet(p); await p.live(10);
let st = await p.ev(N => { const v = window.__iv, m = v.M.wh, W = v.P.wh;
  return { hd:v.isHD(m), on:v.hdOn(), miss:N.filter(n => !m.getObjectByName(n)), at:[m.position.x, m.position.y, m.position.z, m.rotation.y], W, simple:!!m.getObjectByName('l2_warehouse'), kind:m.userData.hdKind,
    col:v.COLKEYS().includes('wh'), roof:m.userData.roof }; }, NODES);
check(st.on && st.hd && !st.simple && st.kind === 'wh', `HD is on and the warehouse is the HD model (${st.kind})`);
check(st.at[0] === st.W[0] && st.at[2] === st.W[1] && st.at[1] === 0 && st.at[3] === 0, `it stands where the warehouse always stood (${st.at})`);
check(!st.miss.length, 'every node the game uses is there' + (st.miss.length ? ': missing ' + st.miss : ''));
check(st.col && st.roof && st.roof.length === 3, 'its footprint is solid and it still names the roof it stands for (the snow)');
const bb = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.wh, W = v.P.wh, b = new T.Box3(); m.updateMatrixWorld(true);
  m.traverse(o => { if (o.isMesh && o !== v.M.whSign) b.expandByObject(o); }); return [b.min.x - W[0], b.max.x - W[0], b.min.z - W[1], b.max.z - W[1], b.max.y].map(x => +x.toFixed(3)); });
check(bb[0] >= -2.74 && bb[1] <= 2.74 && bb[2] >= -1.74 && bb[3] <= 1.76 && bb[4] < 3.5, `within its old footprint, 5.4 x 3.4 m, under 3.5 m (${bb})`);
const sg = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.wh, a = m.getObjectByName('sign_spot').getWorldPosition(new T.Vector3()), s = v.M.whSign.getWorldPosition(new T.Vector3());
  const al = new Set(); m.traverse(o => { if (!o.isMesh || !o.geometry.attributes.color || o.geometry.attributes.color.itemSize < 4) return; const c = o.geometry.attributes.color; for (let i = 0; i < c.count; i++) al.add(Math.round(c.getW(i) * 8) / 8); });
  return { d:+s.distanceTo(a).toFixed(3), parent:v.M.whSign.parent === m, al:[...al].sort() }; });
check(sg.parent && sg.d < .01, `the WAREHOUSE board is on the shutter hood (${sg.d} m off its anchor)`);
check([0, .5, .625, .875].every(a => sg.al.includes(a)), `its faces carry the flags: paint, metal, box-profile sheet, blockwork (${sg.al})`);
const prog = await p.ev(() => { const v = window.__iv; let keys = []; v.M.wh.traverse(o => { if (o.isMesh && o.material.userData.hdWear) keys.push(o.material.customProgramCacheKey()); });
  return { keys:[...new Set(keys)], progs:v.renderer.info.programs.filter(g => /hdBldg\d/.test(g.cacheKey)).length }; });
check(prog.keys.length && prog.keys.every(k => /hdBldg\d/.test(k)) && prog.progs > 0, `the building shader draws it (${prog.keys}; ${prog.progs} program(s))`);
let v1 = await vis(p), want = WANT(0);
check(PARTS.every(n => v1[n] === want[n]), `before any racking upgrade: chipboard decks and fluorescent battens, none of the later parts (${JSON.stringify(v1)})`);
let lk = await p.ev(() => window.__iv.hdLook(window.__iv.M.wh));
check(lk.old.wear < .1 && lk.old.grime < .15, `new-built: hardly a mark on it (wear ${lk.old.wear}, grime ${lk.old.grime})`);

// ---- 2. stock: crates on the decks, pipes on the arms, nothing of the building through them -------------------------------------
await p.ev(() => { const v = window.__iv, S = v.S; S.up.whcap = 5; S.wh.c = v.whCapC(); S.wh.p = v.whCapP(); v.syncWh(); v.applyUpgradeVisuals(); });
await p.live(4);
const sk = await p.ev(CL => { const v = window.__iv, T = v.THREE, m = v.M.wh, clash = eval(CL), ray = new T.Raycaster(), down = new T.Vector3(0, -1, 0);
  const meshes = []; m.traverse(o => { if (o.isMesh && o !== v.M.whSign) meshes.push(o); }); m.updateMatrixWorld(true);
  const hitBelow = (x, y, z) => { ray.set(new T.Vector3(x, y, z), down); ray.far = 1; const h = ray.intersectObjects(meshes, false).find(h => { for (let a = h.object; a && a !== m; a = a.parent) if (!a.visible) return false; return true; }); return h ? [h.distance, h.object.name] : [9, '']; };
  const out = { crates:v.S.wh.c, pipes:v.S.wh.p, cGap:[], cOn:new Set(), cClash:0, pGap:[], pClash:0 };
  const W = v.stockWh();
  W.c.forEach((c, i) => { const q = c.getWorldPosition(new T.Vector3()); if (Math.floor(i % 40 / 20) === 0) { const [d, n] = hitBelow(q.x, q.y + .05, q.z); out.cGap.push(+(d - .05).toFixed(3)); out.cOn.add(n); }
    out.cClash += clash(m, new T.Box3().setFromObject(c).expandByScalar(-.012), false); });
  W.p.forEach((pp, i) => { const q = pp.getWorldPosition(new T.Vector3()); if (Math.floor(i / 6) < 2) for (const dx of [-.35, .35]) { const [d] = hitBelow(q.x + dx, q.y + .05, q.z); out.pGap.push(+(d - .05).toFixed(3)); }
    out.pClash += clash(m, new T.Box3().setFromObject(pp).expandByScalar(-.012), false); });
  out.cOn = [...out.cOn]; out.cMax = Math.max(...out.cGap); out.cMin = Math.min(...out.cGap); out.pMax = Math.max(...out.pGap); out.pMin = Math.min(...out.pGap); delete out.cGap; delete out.pGap; return out; }, CLASH);
check(sk.crates === 84 && sk.pipes === 42, `full at five steps: ${sk.crates} crates, ${sk.pipes} pipes`);
check(sk.cMin >= -.001 && sk.cMax < .03 && sk.cOn.every(n => /decks/.test(n)), `every crate of the first layer stands on a deck (gap ${sk.cMin}..${sk.cMax} m, on ${sk.cOn})`);
check(sk.pMin >= -.001 && sk.pMax < .03, `the first pipes of each tier lie on the arms (gap ${sk.pMin}..${sk.pMax} m)`);
check(sk.cClash === 0 && sk.pClash === 0, `nothing of the warehouse inside a crate or a pipe (${sk.cClash}, ${sk.pClash} vertices)`);
v1 = await vis(p); want = WANT(5);
check(PARTS.every(n => v1[n] === want[n]), 'five steps: guards, third column, steel panels, stock board, high-bays');
await frame(p); await shot(p, 'wh_s5_full');
// each step in turn
let steps = [];
for (let k = 0; k <= 5; k++) { await p.ev(k => { const v = window.__iv; v.S.up.whcap = k; v.applyUpgradeVisuals(); }, k); const s = await vis(p), w = WANT(k); steps.push(PARTS.every(n => s[n] === w[n])); }
check(steps.every(Boolean), `each step shows its own parts and no others (${steps})`);
await p.ev(() => { const v = window.__iv, S = v.S; S.up.whcap = 0; S.wh.c = 30; S.wh.p = 14; v.syncWh(); v.applyUpgradeVisuals(); });
await frame(p); await shot(p, 'wh_l2');
await frame(p, 1.7, 0); await shot(p, 'wh_l2_far');

// ---- 3. Level 3: the tool rack in the aisle, clear of the building; the years tell a little ---------------------------------------
await p.ev(async () => { const v = window.__iv, S = v.S; S.levelUp = true; await v.startLevel(3); while (v.cardOpen) v.nextCard(); v.closeOffice(); S.up.whcap = 2; S.wh.c = 50; S.wh.p = 26; S.wh.t = 10; v.syncWh(); v.applyUpgradeVisuals(); });
await quiet(p); await p.live(6);
const tr = await p.ev(CL => { const v = window.__iv, T = v.THREE, clash = eval(CL); if (!v.M.whTools) return null; const box = new T.Box3().setFromObject(v.M.whTools).expandByScalar(-.01);
  return { n:clash(v.M.wh, box, true), box:[box.min.x, box.max.x, box.min.z, box.max.z].map(x => +(x).toFixed(2)) }; }, CLASH);
check(tr && tr.n === 0, `the Level 3 tool rack stands in the aisle with nothing of the building through it (${tr && tr.n} vertices; ${tr && tr.box})`);
await frame(p); await shot(p, 'wh_l3');
lk = await p.ev(() => { const v = window.__iv; v.S.level = 8; const L = v.hdLook(v.M.wh); v.S.level = 3; return L; });
check(lk.old.wear > .2 && lk.old.wear <= .35 && lk.new.wear < .1, `by Level 8 the years show a little, the newer parts less (old ${lk.old.wear}, new ${lk.new.wear})`);
// snow: the snow patch wraps the building shader under its own key
await p.ev(() => { const v = window.__iv; v.setWx('snow'); v.S.wx.lying = 1; });
await p.live(300);
const sn = await p.ev(() => { const v = window.__iv; const ks = new Set(); v.M.wh.traverse(o => { if (o.isMesh && o.material.userData.hdWear) ks.add(o.material.customProgramCacheKey()); }); return [...ks]; });
check(sn.length && sn.every(k => /^snow3-.*hdBldg\d/.test(k)), `under snow its key keeps the building shader (${sn})`);
await frame(p); await shot(p, 'wh_snow');
await p.ev(() => { const v = window.__iv; v.setWx('clear'); v.S.wx.lying = 0; });
// saved and opened again: the HD warehouse with the same stages
await p.ev(() => window.__iv.save());
await p.open(); await quiet(p); await p.live(10);
st = await p.ev(() => { const v = window.__iv; return { hd:v.isHD(v.M.wh), sign:!!(v.M.whSign && v.M.whSign.parent === v.M.wh) }; });
v1 = await vis(p); want = WANT(2);
check(st.hd && st.sign && PARTS.every(n => v1[n] === want[n]), 'from a saved game: the HD warehouse, its board, the racking as bought');
// the setting: Off swaps in level2's warehouse (the board with it), On swaps back
const sw = await p.ev(async () => { const v = window.__iv, S = v.S; const m0 = v.M.wh; S.hd = false; await v.hdSwitch(); const m = v.M.wh;
  const a = { hd:v.isHD(m), simple:!!m.getObjectByName('l2_warehouse'), sign:v.M.whSign.parent === m, gone:!m0.parent, roof:!!m.userData.roof, at:m.position.distanceTo(m0.position) };
  S.hd = true; await v.hdSwitch(); const m2 = v.M.wh; return { off:a, on:{ hd:v.isHD(m2), sign:v.M.whSign.parent === m2, gone:!m.parent, roof:!!m2.userData.roof, kind:m2.userData.hdKind } }; });
check(!sw.off.hd && sw.off.simple && sw.off.sign && sw.off.gone && sw.off.roof && sw.off.at === 0, `Off: level2's warehouse in its place, the board moved across (${JSON.stringify(sw.off)})`);
check(sw.on.hd && sw.on.sign && sw.on.gone && sw.on.roof && sw.on.kind === 'wh', 'On: the HD warehouse again');
v1 = await vis(p);
check(PARTS.every(n => v1[n] === want[n]), 'and its racking stages are applied at once');
check(!p.errs.length, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 4. ?hd=0: level2's warehouse, and no HD file fetched -----------------------------------------------------------------------
p = await page('?hd=0', 1);
await p.ev(async () => { const v = window.__iv, S = v.S; S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); v.startWhBuild(false); v.finishWh(false); });
await p.live(8);
st = await p.ev(() => { const v = window.__iv, m = v.M.wh; return { hd:v.isHD(m), simple:!!m.getObjectByName('l2_warehouse'), loaded:!!v.A.warehouse_hd, sign:v.M.whSign.parent === m }; });
check(!st.hd && st.simple && !st.loaded && st.sign, `?hd=0: level2's warehouse with its board, the HD file not loaded (${JSON.stringify(st)})`);
check(!p.errs.length, 'no errors with HD off' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
