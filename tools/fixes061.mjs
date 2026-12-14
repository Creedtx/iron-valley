// Build 0.52 (HD): the loading-bay canopy. With HD on (the default) the open timber shed over the bay by the dock is the
// HD model: the same six posts on the same spots, the roof falling to the front at the same plate heights, now
// corrugated iron (a 1:9 fall is too flat for the shingles the simpler model wears) with two roof lights, a gutter and a
// downpipe; the hazard rail on the west, the boarded screen on the east with one board gone until the back yard is
// cleared. Everything a person could walk into stays inside the collision boxes the game already has; the roof still
// fades when the owner is under it. It must swap in place when the setting is tapped, come back the same from a saved
// game, and leave ?hd=0 with site's simpler canopy, the HD file not fetched.
//   node tools/fixes061.mjs <url> [outDir]          (phone pictures go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f61'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:900000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
async function page(q, dpr = 1, fresh = true){
  const p = await b.newPage(); await p.setViewport({ width:390, height:844, isMobile:true, hasTouch:true, deviceScaleFactor:dpr });
  await p.setRequestInterception(true);
  p.reqs = [];
  p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/'; p.reqs.push(u);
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
const NODES = ['cn_hd_body', 'canopy_roof', 'r1_board'];
const shown = (p, n) => p.ev(n => { const m = window.__iv.M.canopy, o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; }, n);
// nobody about, no cards: the owner by the workshop (or where asked), everyone met
const quiet = (p, at) => p.ev(at => { const v = window.__iv, S = v.S; for (const [id] of v.folk) S.met[id] = true; while (v.cardOpen) v.nextCard(); v.closeOffice();
  const W = v.P.workshop; if (at) v.owner.o.position.set(at[0], 0, at[1]); else v.owner.o.position.set(W[0] + 2, 0, W[1] + 6); }, at);
const frame = (p, z = 1, dz = 1) => p.ev(([z, dz]) => { const v = window.__iv, C = v.P.canopy; v.camZoom = z; v.camLock = [C[0], C[1] + dz]; }, [z, dz]);
const shot = async (p, name, at) => { await quiet(p, at); await p.live(14); await p.screenshot({ path:path.join(outDir, name + '.png') }); };
// the canopy's own geometry (visible parts, decals aside) as world points
const PTS = `(m, below) => { const T = window.__iv.THREE, q = new T.Vector3(), out = []; m.updateMatrixWorld(true);
  m.traverse(o => { if (!o.isMesh || o.material.name === 'IV_Decal') return; for (let a = o; a && a !== m; a = a.parent) if (!a.visible) return;
    const g = o.geometry.attributes.position; for (let i = 0; i < g.count; i++) { q.fromBufferAttribute(g, i).applyMatrix4(o.matrixWorld); if (q.y < below) out.push([q.x, q.y, q.z]); } }); return out; }`;

// ---- 1. Level 1: the HD canopy in its place; nodes, flags, shader; inside the old one's envelope ---------------------------------
let p = await page('', 2);
await quiet(p); await p.live(10);
let st = await p.ev(N => { const v = window.__iv, m = v.M.canopy, C = v.P.canopy;
  return { hd:v.isHD(m), on:v.hdOn(), miss:N.filter(n => !m.getObjectByName(n)), at:[m.position.x, m.position.y, m.position.z, m.rotation.y], C, kind:m.userData.hdKind,
    simple:!!m.getObjectByName('site_canopy') }; }, NODES);
check(st.on && st.hd && !st.simple && st.kind === 'cn', `HD is on and the canopy is the HD model (${st.kind})`);
check(st.at[0] === st.C[0] && st.at[2] === st.C[1] && st.at[1] === 0 && st.at[3] === 0, `it stands where the canopy always stood (${st.at})`);
check(!st.miss.length, 'every node the game uses is there' + (st.miss.length ? ': missing ' + st.miss : ''));
const env = await p.ev(() => { const v = window.__iv, T = v.THREE, C = v.P.canopy, box = o => { const b = new T.Box3(); o.updateMatrixWorld(true); o.traverse(x => { if (x.isMesh) b.expandByObject(x); }); return b; };
  const old = v.inst('site_canopy'); old.position.set(C[0], 0, C[1]); const a = box(old), h = box(v.M.canopy);
  const r = b => [b.min.x - C[0], b.max.x - C[0], b.min.z - C[1], b.max.z - C[1], b.max.y].map(x => +x.toFixed(2)); return { old:r(a), hd:r(h) }; });
check(env.hd[0] >= env.old[0] - .1 && env.hd[1] <= env.old[1] + .1 && env.hd[2] >= env.old[2] - .1 && env.hd[3] <= env.old[3] + .25 && env.hd[4] <= env.old[4] + .2,
  `within the simpler canopy's envelope, the gutter a little out at the front (HD ${env.hd}; old ${env.old})`);
const fl = await p.ev(() => { const v = window.__iv, al = new Set(); v.M.canopy.traverse(o => { if (!o.isMesh || !o.geometry.attributes.color || o.geometry.attributes.color.itemSize < 4) return; const c = o.geometry.attributes.color; for (let i = 0; i < c.count; i++) al.add(Math.round(c.getW(i) * 8) / 8); });
  let keys = []; v.M.canopy.traverse(o => { if (o.isMesh && o.material.userData.hdWear) keys.push(o.material.customProgramCacheKey()); });
  return { al:[...al].sort(), keys:[...new Set(keys)] }; });
check([0, .5, .75].every(a => fl.al.includes(a)), `its faces carry the flags: paint and timber, metal, corrugated sheet (${fl.al})`);
check(fl.keys.length && fl.keys.every(k => /hdBldg\d/.test(k)), `the building shader draws it (${fl.keys})`);
check(await shown(p, 'r1_board') === false, 'one board of the east screen is gone while the back yard is a tip');
let lk = await p.ev(() => window.__iv.hdLook(window.__iv.M.canopy));
check(lk.old.wear > .4 && lk.old.grime > .3, `fifty years of weather on it (wear ${lk.old.wear}, grime ${lk.old.grime})`);

// ---- 2. solid where it should be: below head height nothing of it outside the game's boxes; the lorry clears the gutter -----------
const sol = await p.ev(PT => { const v = window.__iv, pts = eval(PT)(v.M.canopy, 2.0), C = v.P.canopy;
  // the boxes the canopy build put down: six posts, the rail and the screen (game.js, the loading bay)
  const boxes = []; for (const x of [C[0] - 3.6, C[0], C[0] + 3.6]) for (const z of [C[1] - 2.8, C[1] + 2.8]) boxes.push([x - .17, z - .17, x + .17, z + .17]);
  boxes.push([C[0] - 3.75, C[1] - 2.5, C[0] - 3.6, C[1] + 2.5], [C[0] + 3.6, C[1] - 2.5, C[0] + 3.75, C[1] + 2.5]);
  const d = (x, z) => Math.min(...boxes.map(([a, b, c, e]) => Math.hypot(Math.max(a - x, 0, x - c), Math.max(b - z, 0, z - e))));
  let worst = 0, at = null; for (const [x, y, z] of pts) { if (y < .1) continue; const k = d(x, z); if (k > worst) { worst = k; at = [x - C[0], y, z - C[1]].map(t => +t.toFixed(2)); } }
  return { n:pts.length, worst:+worst.toFixed(3), at }; }, PTS);
check(sol.n > 0 && sol.worst <= .1, `below 2 m everything stands inside (or within 10 cm of) the posts' and sides' collision boxes (worst ${sol.worst} m at ${sol.at})`);
const lor = await p.ev(PT => { const v = window.__iv, T = v.THREE, t = v.M.truck, P = v.P, pts = eval(PT)(v.M.canopy, 9);
  t.updateMatrixWorld(true); const h = new T.Box3().setFromObject(t).max.y;   // the lorry in its bay: game.js TRUCK_BOX, its own height
  const bt = new T.Box3(new T.Vector3(P.truck[0] - 1.15, 0, P.truck[1] - 2.45), new T.Vector3(P.truck[0] + 1.15, h, P.truck[1] + 2.75)).expandByScalar(.05);
  let n = 0; for (const q of pts) if (bt.containsPoint(new T.Vector3(...q))) n++; return { n, box:[bt.min.x, bt.max.x, bt.min.z, bt.max.z, bt.max.y].map(x => +x.toFixed(2)) }; }, PTS);
check(lor.n === 0, `the lorry in its bay touches nothing of the canopy (${lor.n} points; lorry ${lor.box})`);
await frame(p); await shot(p, 'cn_l1');
await frame(p, 1.7, 0); await shot(p, 'cn_l1_far');

// ---- 3. under it: the roof fades as before; the board goes back once the yard is cleared ------------------------------------------
const C = await p.ev(() => window.__iv.P.canopy);
await quiet(p, [C[0] + 1, C[1]]); await p.live(40);
const fd = await p.ev(() => { const v = window.__iv, r = v.M.canopy.getObjectByName('canopy_roof'), f = v.M.fade.find(e => e.nodes.includes(r));
  let op = 1; r.traverse(o => { if (o.isMesh) op = Math.min(op, o.material.opacity ?? 1); }); return { f:!!f, a:f ? +(f.a ?? 1).toFixed(2) : null, op:+op.toFixed(2), vis:r.visible }; });
check(fd.f && (fd.op < .6 || !fd.vis), `the owner under it: its roof fades (${JSON.stringify(fd)})`);
await frame(p); await shot(p, 'cn_under', [C[0] + 1, C[1]]);
await p.ev(() => { const v = window.__iv; v.S.restored.yard = true; v.applyRestore && v.applyRestore('yard'); v.applyUpgradeVisuals(); });
await p.live(4);
check(await shown(p, 'r1_board') === true, 'the back yard cleared: a new board in the gap');
lk = await p.ev(() => window.__iv.hdLook(window.__iv.M.canopy));
check(lk.new.wear < .1 && lk.old.grime < .5, `the new board clean, the old timber a little less grimy (new wear ${lk.new.wear}, old grime ${lk.old.grime})`);
await frame(p); await shot(p, 'cn_yard');
// snow: the snow patch wraps the building shader under its own key
await p.ev(() => { const v = window.__iv; v.setWx('snow'); v.S.wx.lying = 1; });
await p.live(300);
const sn = await p.ev(() => { const v = window.__iv; const ks = new Set(); v.M.canopy.traverse(o => { if (o.isMesh && o.material.userData.hdWear) ks.add(o.material.customProgramCacheKey()); }); return [...ks]; });
check(sn.length && sn.every(k => /^snow3-.*hdBldg\d/.test(k)), `under snow its key keeps the building shader (${sn})`);
await frame(p); await shot(p, 'cn_snow');
await p.ev(() => { const v = window.__iv; v.setWx('clear'); v.S.wx.lying = 0; });
// saved and opened again: the HD canopy, the board in
await p.ev(() => window.__iv.save());
await p.open(); await quiet(p); await p.live(10);
st = await p.ev(() => { const v = window.__iv; return { hd:v.isHD(v.M.canopy) }; });
check(st.hd && await shown(p, 'r1_board') === true, 'from a saved game: the HD canopy with its new board');
// the setting: Off swaps in site's canopy (the fade follows), On swaps back
const sw = await p.ev(async () => { const v = window.__iv, S = v.S; const m0 = v.M.canopy; S.hd = false; await v.hdSwitch(); const m = v.M.canopy;
  const fadeOf = m => { const r = m.getObjectByName('canopy_roof'); return !!v.M.fade.find(e => e.nodes.includes(r)); };
  const a = { hd:v.isHD(m), simple:!!m.getObjectByName('canopy_roof') && !m.getObjectByName('cn_hd_body'), fade:fadeOf(m), gone:!m0.parent, at:m.position.distanceTo(m0.position), stale:v.M.fade.some(e => e.nodes.some(n => !n.parent || (n.parent && !n.parent.parent))) };
  S.hd = true; await v.hdSwitch(); const m2 = v.M.canopy; return { off:a, on:{ hd:v.isHD(m2), fade:fadeOf(m2), gone:!m.parent, kind:m2.userData.hdKind } }; });
check(!sw.off.hd && sw.off.simple && sw.off.fade && sw.off.gone && sw.off.at === 0, `Off: site's canopy in its place, its roof the one that fades (${JSON.stringify(sw.off)})`);
check(sw.on.hd && sw.on.fade && sw.on.gone && sw.on.kind === 'cn', 'On: the HD canopy again, its roof fading');
check(await shown(p, 'r1_board') === true, 'and its repair is applied at once');
check(!p.errs.length, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 4. ?hd=0: site's canopy, and no HD file fetched --------------------------------------------------------------------------
p = await page('?hd=0', 1);
await p.live(8);
st = await p.ev(() => { const v = window.__iv, m = v.M.canopy; return { hd:v.isHD(m), loaded:!!v.A.canopy_hd, hdBody:!!m.getObjectByName('cn_hd_body') }; });
const fetched = p.reqs.some(u => /canopy_hd/.test(u));
check(!st.hd && !st.loaded && !st.hdBody && !fetched, `?hd=0: site's canopy, the HD file not loaded (${JSON.stringify(st)}, fetched ${fetched})`);
check(!p.errs.length, 'no errors with HD off' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
