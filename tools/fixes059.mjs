// Build 0.50 (HD): grandad's brick workshop, the first HD building. With HD on (the default) the workshop is the HD
// model: same place, the nodes the game fades (ws_roof, ws_front) and the anchors it uses (sign_spot, smoke); its own
// boarded windows, broken panes, holed roof and hanging gutter at Level 1; new windows when 'Replace the windows' is
// bought; the roof patched at Level 2. Its brick, corrugated sheet and limewash come from the building shader (hdBldg),
// which must survive the fade (the front and roof go see-through when the owner walks in) and the snow. The lit glass
// dims without the lights and brightens with the new windows. It must swap in place when the setting is tapped, come back
// the same from a saved game, and leave ?hd=0 with the simpler workshop and the game's boards, as before.
//   node tools/fixes059.mjs <url> [outDir]          (phone pictures go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f59'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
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
const NODES = ['ws_roof', 'ws_front', 'sign_spot', 'smoke', 'ws_hd_body', 'ws_glass', 'ws_glass_front', 'xw1_windows', 'w1_windows', 'xw1_front', 'w1_front', 'xr1_roof', 'r1_roof', 'xr1_gutter', 'r1_pipe'];
const PARTS = ['xw1_windows', 'w1_windows', 'xw1_front', 'w1_front', 'xr1_roof', 'r1_roof', 'xr1_gutter', 'r1_pipe'];
const vis = p => p.ev(P => { const m = window.__iv.M.workshop, V = n => { const o = m.getObjectByName(n); if (!o) return null; for (let q = o; q && q !== m; q = q.parent) if (!q.visible) return false; return true; };
  return Object.fromEntries(P.map(n => [n, V(n)])); }, PARTS);
// the whole workshop (zoom 1.75), or near: the game's own zoom (1) on the west half of the front
const frame = (p, z = 1.75, dx = 0, dz = -1.2) => p.ev(([z, dx, dz]) => { const v = window.__iv, W = v.P.workshop; v.camZoom = z; v.camLock = [W[0] + dx, W[1] + dz]; v.owner.o.position.set(W[0] + 9, 0, W[1] + 8); }, [z, dx, dz]);
const fadeTo = async (p, want) => { for (let i = 0; i < 8; i++) { await p.live(12); if (Math.abs(await p.ev(() => window.__iv.M.wsFade.a ?? 1) - want) < .02) return; } };
const shot = async (p, name) => { await p.live(14); await p.screenshot({ path:path.join(outDir, name + '.png') }); };

// ---- 1. HD by default at level 1: the HD workshop in place, its nodes, fade, sign, glass and the old look -----------------------
let p = await page('', 2);
await p.live(10);
let st = await p.ev(N => { const v = window.__iv, m = v.M.workshop, W = v.P.workshop, f = v.M.wsFade;
  return { hd:v.isHD(m), on:v.hdOn(), miss:N.filter(n => !m.getObjectByName(n)), at:[m.position.x, +m.position.y.toFixed(3), m.position.z, m.rotation.y], W,
    fade:['ws_roof', 'ws_front'].every(n => f.nodes.includes(m.getObjectByName(n))), boards:v.M.boards.length, glass:v.M.windows.map(w => w.name).sort(), simple:!!m.getObjectByName('site_workshop') }; }, NODES);
check(st.on && st.hd && !st.simple, 'HD is on by default and the workshop is the HD model');
check(st.at[0] === st.W[0] && st.at[2] === st.W[1] && st.at[1] === -.07 && st.at[3] === 0, `it stands where grandad's workshop always stood (${st.at})`);
check(!st.miss.length, 'every node and anchor the game uses is there' + (st.miss.length ? ': missing ' + st.miss : ''));
check(st.fade, 'its roof and front are the nodes that fade when the owner walks in');
check(st.boards === 0, 'the game adds no planks of its own: the HD workshop has its boards');
check(st.glass.join() === 'ws_glass,ws_glass_front', `its lit glass is what the lights drive (${st.glass})`);
let v1 = await vis(p);
check(v1.xw1_front && v1.xw1_windows && !v1.w1_front && !v1.w1_windows, 'Level 1: the old windows, boarded and broken, not the new ones');
check(v1.xr1_roof && v1.xr1_gutter && !v1.r1_roof && !v1.r1_pipe, 'Level 1: the holed roof, the hanging gutter and the short downpipe');
// the sign hangs on the HD board; the flags the shader reads are in the vertex alpha
const sg = await p.ev(() => { const v = window.__iv, T = v.THREE, m = v.M.workshop, a = m.getObjectByName('sign_spot').getWorldPosition(new T.Vector3());
  const al = new Set(); m.traverse(o => { if (!o.isMesh || !o.geometry.attributes.color || o.geometry.attributes.color.itemSize < 4) return; const c = o.geometry.attributes.color; for (let i = 0; i < c.count; i++) al.add(Math.round(c.getW(i) * 4) / 4); });
  return { d:+v.M.wsSign.position.distanceTo(a.add(new T.Vector3(0, 0, .03))).toFixed(3), al:[...al].sort() }; });
check(sg.d < .005, `the painted name is on the sign board (${sg.d} m off its anchor)`);
check([0, .25, .5, .75, 1].every(a => sg.al.includes(a)), `its faces carry the five flags: paint, limewash, metal, sheet, brick (${sg.al})`);
const prog = await p.ev(() => { const v = window.__iv; let keys = []; v.M.workshop.traverse(o => { if (o.isMesh && o.material.userData.hdWear) keys.push(o.material.customProgramCacheKey()); });
  return { keys:[...new Set(keys)], progs:v.renderer.info.programs.filter(g => /hdBldg\d/.test(g.cacheKey)).length }; });
check(prog.keys.length && prog.keys.every(k => /hdBldg\d/.test(k)) && prog.progs > 0, `the building shader draws it (${prog.keys}; ${prog.progs} program(s))`);
// the glass glows with the lights: dim behind grime and boards, dark with the lights circuit off
const glow = () => p.ev(() => +window.__iv.M.windows[0].material.emissiveIntensity.toFixed(3));
const g0 = await glow();
check(g0 > .1 && g0 < .5, `before the new windows the glass glows dimly (${g0})`);
await frame(p); await shot(p, 'ws_l1');
await frame(p, 1, -3.2, 1.2); await shot(p, 'ws_l1_near');
// the owner walks in: the front and roof fade and keep the building shader (a clone drops onBeforeCompile)
await p.ev(() => { const v = window.__iv, W = v.P.workshop; v.owner.o.position.set(W[0] + 1, 0, W[1]); });
await fadeTo(p, 0);
const fd = await p.ev(() => { const v = window.__iv, f = v.M.wsFade, m = v.M.workshop, fr = m.getObjectByName('ws_front'); let mats = [];
  fr.traverse(o => { if (o.isMesh && o.material.userData.hdWear) mats.push(o.material); });
  return { a:f.a, vis:fr.visible, hd:mats.length > 0 && mats.every(x => typeof x.onBeforeCompile === 'function' && /hdBldg\d/.test(x.customProgramCacheKey()) && x.onBeforeCompile.toString().length > 40) }; });
check(fd.a < .05 && !fd.vis, `inside, the front and roof are faded out (a ${fd.a})`);
check(fd.hd, 'the faded copies keep the building shader');
await p.ev(() => { const v = window.__iv, W = v.P.workshop; v.owner.o.position.set(W[0] + 1, 0, W[1] - .5); v.camZoom = 1; v.camLock = [W[0] - .5, W[1] + .3]; });
await shot(p, 'ws_inside');
await p.ev(() => { const v = window.__iv, W = v.P.workshop; v.owner.o.position.set(W[0] + 9, 0, W[1] + 8); });
await fadeTo(p, 1);

// ---- 2. the new windows, then Level 2's roofers -----------------------------------------------------------------------------------
await p.ev(() => { const v = window.__iv; v.S.restored.lights = true; v.applyRestore('lights', false); v.applyRestore('windows', true); });
await p.live(6);
v1 = await vis(p);
check(!v1.xw1_front && !v1.xw1_windows && v1.w1_front && v1.w1_windows, "'Replace the windows': new frames and whole glass, the boards gone");
check(v1.xr1_roof && !v1.r1_roof, 'the roof waits for the roofers');
const g1 = await glow();
check(g1 > .85, `the new glass shows the lamps inside (${g1})`);
const off = await p.ev(async () => { const v = window.__iv; v.S.power.breakers.lights = false; await new Promise(r => setTimeout(r, 0)); return 1; });
await p.live(4); const g2 = await glow(); await p.ev(() => { window.__iv.S.power.breakers.lights = true; });
check(off && g2 < .4, `with the lights breaker off the windows go dark (${g2})`);
const lk = await p.ev(() => { const v = window.__iv, L = v.hdLook(v.M.workshop); return L; });
check(lk.new.wear < .1 && lk.old.wear > .5, `the new frames are fresh paint, the old brick and sheet stay weathered (new ${lk.new.wear}, old ${lk.old.wear})`);
await frame(p); await shot(p, 'ws_windows');
await p.ev(async () => { const v = window.__iv, S = v.S; window.__tl = []; new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => window.__tl.push(n.textContent)))).observe(document.getElementById('toasts'), { childList:true });
  S.cash = 90000; S.levelUp = true; await v.startLevel(2); while (v.cardOpen) v.nextCard(); v.closeOffice(); });
await p.live(6);
v1 = await vis(p);
check(!v1.xr1_roof && !v1.xr1_gutter && v1.r1_roof && v1.r1_pipe, 'Level 2: new sheets over the holes, the gutter rehung, the downpipe whole');
check(v1.w1_front && !v1.xw1_front, 'and the new windows stay');
const t2 = await p.ev(() => window.__tl.join(' | '));
check(/roofers/.test(t2), 'the Level 2 notice says the roofers have been');
await frame(p); await shot(p, 'ws_l2');
await frame(p, 1, -3.2, 1.2); await shot(p, 'ws_l2_near');
// snow: the snow patch wraps the building shader under its own key, distinct from the machines'
await p.ev(() => { const v = window.__iv; v.setWx('snow'); v.S.wx.lying = 1; });
await p.live(300);
const sn = await p.ev(() => { const v = window.__iv; const ks = new Set(); v.M.workshop.traverse(o => { if (o.isMesh && o.material.userData.hdWear) ks.add(o.material.customProgramCacheKey()); });
  const mk = new Set(); v.M.saw.traverse(o => { if (o.isMesh && o.material.userData.hdWear) mk.add(o.material.customProgramCacheKey()); }); return { ws:[...ks], saw:[...mk] }; });
check(sn.ws.length && sn.ws.every(k => /^snow3-.*hdBldg\d/.test(k)) && sn.saw.every(k => !/hdBldg\d/.test(k)), `under snow its key keeps the building shader apart from the machines' (${sn.ws} / ${sn.saw})`);
await frame(p); await shot(p, 'ws_snow');
await p.ev(() => { const v = window.__iv; v.setWx('clear'); v.S.wx.lying = 0; });
// saved and opened again: the same stages (they follow the saved restorations and level)
await p.ev(() => window.__iv.save());
await p.open(); await p.live(10);
v1 = await vis(p);
check(v1.w1_front && v1.r1_roof && !v1.xr1_roof && !v1.xw1_front, 'from a saved game the windows and roof come back as they were');
// the setting: Off swaps in the simpler workshop (with the old fade, sign and no planks, the windows being new), On swaps back
const sw = await p.ev(async () => { const v = window.__iv, S = v.S; S.hd = false; await v.hdSwitch(); const m = v.M.workshop, f = v.M.wsFade;
  const a = { hd:v.isHD(m), simple:!!m.getObjectByName('site_workshop'), fade:['ws_roof', 'ws_front'].every(n => f.nodes.includes(m.getObjectByName(n))), n:f.nodes.length, glass:v.M.windows.length };
  S.hd = true; await v.hdSwitch(); const m2 = v.M.workshop; return { off:a, on:{ hd:v.isHD(m2), fade:['ws_roof', 'ws_front'].every(n => f.nodes.includes(m2.getObjectByName(n))), n:f.nodes.length, glass:v.M.windows.length, parents:m2.parent === m.parent || !!m2.parent, old:!m.parent } }; });
check(!sw.off.hd && sw.off.simple && sw.off.fade && sw.off.glass === 0, 'Off: the simpler workshop, faded the same way');
check(sw.on.hd && sw.on.fade && sw.on.glass === 2 && sw.on.n === sw.off.n && sw.on.old, `On: the HD workshop again, in place, the fade group the same size (${sw.on.n})`);
check(!p.errs.length, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 3. ?hd=0: the simpler workshop, the game's planks, and no HD file fetched ---------------------------------------------------
p = await page('?hd=0', 1);
await p.live(8);
st = await p.ev(() => { const v = window.__iv, m = v.M.workshop; return { hd:v.isHD(m), simple:!!m.getObjectByName('site_workshop'), boards:v.M.boards.length, loaded:!!v.A.workshop_hd, glass:v.M.windows.length }; });
check(!st.hd && st.simple && st.boards === 4 && !st.loaded && st.glass === 0, `?hd=0: the simpler workshop with the game's four boarded windows, the HD file not loaded (${JSON.stringify(st)})`);
check(!p.errs.length, 'no errors with HD off' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
