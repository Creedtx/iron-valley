// Build 0.53 (HD): the people (since 0.56 only with ?hdpeople=1 in the address; the default is the old people). With them on the crew, the owner and everyone else on the works are the HD
// people (worker_hd, owner_hd): a full rig with hands and feet on a 1.76 m man and a 1.64 m woman (her own body), in
// 1973 workwear. The game fits what they do to their size: loads sit in their hands (carriedHD), seats take the HD
// sit clip (sitDY), the car and lorry drivers sit at the wheel with their feet on the pedals (driveClip), name tags rise
// over the taller heads (tagLift). ?hd=0 keeps the simpler people and never parses the HD files.
//   node tools/fixes062.mjs <url> [outDir]          (phone pictures go to outDir)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, outDir = '/tmp/f62'] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive:true });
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
// a pose read off a character after its clip has run: bone world points in the character's own frame (x left, z forward)
const POSE = `(c, clip, t) => { const v = window.__iv, T = v.THREE; c.play(clip); c.mixer.update(t); c.o.updateMatrixWorld(true);
  const at = n => { const b = c.o.getObjectByName(n); if (!b) return null; const w = b.getWorldPosition(new T.Vector3()); return c.o.worldToLocal(w).toArray(); };
  return { hips:at('hips'), head:at('head'), handL:at('handL'), handR:at('handR'), footL:at('footL'), footR:at('footR') }; }`;

// ---- 1. HD on: who is drawn with what ----------------------------------------------------------------------------------
let p = await page('?hdpeople=1', 1);
await p.ev(() => { const v = window.__iv; v.hire('operator'); v.hire('loader'); v.closeOffice(); });
await p.live(30);
let st = await p.ev(() => { const v = window.__iv, A = v.A; return { peopleHD:v.peopleHD, owner:v.owner.model, crew:[...v.staffObj.values()].map(c => c.model),
  oldParsed:!!A.worker || !!A.owner, hdParsed:!!A.worker_hd && !!A.owner_hd, tag:v.tagLift(), sit:v.sitDY(v.owner),
  clips:A.worker_hd.animations.map(a => a.name).sort().join(' '), oclips:A.owner_hd.animations.map(a => a.name).sort().join(' ') }; });
check(st.peopleHD === true && st.owner === 'owner_hd' && st.crew.length >= 2 && st.crew.every(m => m === 'worker_hd'), `HD on: the owner and the crew are the HD people (${JSON.stringify([st.owner, st.crew])})`);
check(!st.oldParsed && st.hdParsed, 'HD on: the simpler people are never parsed');
const CLIPS = 'brisk carry carry2 cheer drive fix hold idle inspect phone point sit walk work';   // 0.54 added the run and the hold (standing with a load); 0.55 the brisk walk and its carry in place of the run
check(st.clips === CLIPS && st.oclips === CLIPS, `both HD files carry the fourteen clips (${st.clips})`);
check(st.tag === .5 && st.sit === -.23, `name tags rise .5 m over HD heads, seats take the HD sit (${st.tag}, ${st.sit})`);

// ---- 2. the man and the woman ------------------------------------------------------------------------------------------
await p.ev(`window.__pose = ${POSE}`);
st = await p.ev(() => { const v = window.__iv, T = v.THREE, out = {};
  for (const [k, parts] of [['man', ['hair_short', 'hat_hard']], ['woman', ['hair_pony', 'toolbelt']]]) { const c = v.makeChar('worker', 0, -30, { parts }); const vis = {};
    c.o.traverse(m => { if (m.isSkinnedMesh) vis[m.name] = m.visible; }); const ps = window.__pose(c, 'idle', .1);
    out[k] = { fem:c.fem, scale:+c.o.scale.x.toFixed(3), body:vis.worker_body, bodyF:vis.body_f, pony:vis.hair_pony, head:+(ps.head[1] * c.o.scale.x).toFixed(3) };
    c.o.removeFromParent(); }
  return out; });
check(!st.man.fem && st.man.scale === 1 && st.man.body && !st.man.bodyF && !st.man.pony, `the man: his body, full size (${JSON.stringify(st.man)})`);
check(st.woman.fem && st.woman.scale === .93 && !st.woman.body && st.woman.bodyF && st.woman.pony, `the woman: her own body at .93, 1.64 m (${JSON.stringify(st.woman)})`);
check(st.woman.head < st.man.head - .08, `she stands shorter than he does (head ${st.woman.head} m against ${st.man.head} m)`);

// ---- 3. loads in the hands -------------------------------------------------------------------------------------------
st = await p.ev(() => { const v = window.__iv, c = v.makeChar('worker', 0, -30, { parts:['hair_short'] }), ps = window.__pose(c, 'carry', .2), cr = v.carriedHD('crate', 0), pi = v.carriedHD('pipe', 0);
  c.o.removeFromParent(); return { ps, crate:cr.toArray(), pipe:pi.toArray() }; });
{ const { handL:L, handR:R } = st.ps, mid = [(L[0] + R[0]) / 2, (L[1] + R[1]) / 2, (L[2] + R[2]) / 2], gap = Math.abs(L[0] - R[0]);
  check(gap > .26 && gap < .5 && Math.abs(mid[0]) < .05, `carrying: the hands either side of the load, ${gap.toFixed(2)} m apart`);
  check(Math.abs(mid[2] - st.crate[2]) < .12 && mid[1] > st.crate[1] - .05 && mid[1] < st.crate[1] + .3, `a crate rests in the hands (hands ${mid.map(x => x.toFixed(2))}, crate base ${st.crate.map(x => x.toFixed(2))})`);
  check(st.pipe[1] > 1 && st.pipe[1] < 1.3, `pipes ride at chest height (${st.pipe[1]})`); }

// ---- 4. seats and wheels ----------------------------------------------------------------------------------------------
st = await p.ev(() => { const v = window.__iv, c = v.makeChar('worker', 0, -30, { parts:['hair_short'] }), s = window.__pose(c, 'sit', .5), d = window.__pose(c, 'drive', .5); c.o.removeFromParent(); return { s, d }; });
check(Math.abs(st.s.hips[1] - .575) < .04 && Math.abs(st.s.footL[1]) < .15, `sit: hips on a 46 cm seat, feet on the floor (hips ${st.s.hips[1].toFixed(3)})`);
check(st.d.hips[1] > .28 && st.d.hips[1] < .4 && st.d.footL[2] > .5 && st.d.footL[1] > 0, `drive: hips low, feet forward on the pedals (hips ${st.d.hips[1].toFixed(3)}, foot ${st.d.footL.map(x => x.toFixed(2))})`);
await p.live(10);
st = await p.ev(() => { const v = window.__iv, T = v.THREE, car = v.M.car, d = car.userData.driver; car.visible = true; d.o.visible = true; d.mixer.update(.3); car.updateMatrixWorld(true);
  const w = n => d.o.getObjectByName(n).getWorldPosition(new T.Vector3()).y - car.position.y;
  let roof = -1; car.traverse(m => { if (!m.isMesh || m.isSkinnedMesh) return; for (let q = m; q && q !== car; q = q.parent) if (q === d.o) return; const bb = new T.Box3().setFromObject(m); if (bb.max.y > roof) roof = bb.max.y - car.position.y; });
  return { hd:d.hd, clip:d.clip, head:w('head'), hips:w('hips'), feet:Math.min(w('footL'), w('footR')), roof }; });
check(st.hd && st.clip === 'drive' && st.head + .2 * .88 < st.roof && st.feet > .05, `the car: the owner at the wheel, head under the roof and feet in the footwell (${JSON.stringify(st)})`);
st = await p.ev(() => { const v = window.__iv, T = v.THREE, t = v.M.truck; let hips = null, head = null; t.traverse(o => { if (o.isBone && o.name === 'hips' && !hips) hips = o; if (o.isBone && o.name === 'head' && !head) head = o; }); if (!hips) return null;
  t.updateMatrixWorld(true); const y = o => o.getWorldPosition(new T.Vector3()).y - t.position.y, x = t.worldToLocal(hips.getWorldPosition(new T.Vector3())).x; return { hips:y(hips), head:y(head), x }; });
check(st && st.hips > 1 && st.hips < 1.25 && st.head + .2 * .92 < 1.97 && st.x > .4 && st.x < .8, `the lorry: the driver mid-cab on its seat, under its 2 m roof (${JSON.stringify(st)})`);
// the furniture full-size people sit at: the mess tables at 0.74 m, the chairs at 0.46, the smokers' bench at 0.46
st = await p.ev(() => { const v = window.__iv, T = v.THREE, r = {}; v.scene.traverse(o => { if (o.isInstancedMesh && o.material && o.material.color) { const h = o.material.color.getHexString(); o.geometry.computeBoundingBox(); if (h === 'd9cfb4') r.table = o.geometry.boundingBox.max.y; }
    if (o.name === 'env_bench') r.bench = o.scale.y; }); return r; });
check(Math.abs(st.table - .74) < .03 && Math.abs(st.bench - 1.4) < .01, `a real canteen for full-size people: tables at ${st.table && st.table.toFixed(3)} m, the bench raised x${st.bench}`);
// ---- 5. the crew at work, a picture ------------------------------------------------------------------------------------
await p.ev(() => { const v = window.__iv, W = v.P.workshop; v.owner.o.position.set(W[0] + 2, 0, W[1] + 4); v.camZoom = .5; v.camLock = [W[0] + 2, W[1] + 3]; });
await p.live(60); await p.screenshot({ path:path.join(outDir, 'crew_hd.png') });
check(!p.errs.length, 'no errors' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await p.close();

// ---- 6. ?hd=0: the simpler people, the HD files never parsed --------------------------------------------------------------
p = await page('?hd=0', 1);
await p.live(20);
st = await p.ev(() => { const v = window.__iv, A = v.A, d = v.M.car.userData.driver; let table = 0, bench = 0; v.scene.traverse(o => { if (o.isInstancedMesh && o.material && o.material.color && o.material.color.getHexString() === 'd9cfb4') { o.geometry.computeBoundingBox(); table = +o.geometry.boundingBox.max.y.toFixed(3); } if (o.name === 'env_bench') bench = o.scale.y; });
  return { peopleHD:v.peopleHD, owner:v.owner.model, hdParsed:!!A.worker_hd || !!A.owner_hd, tag:v.tagLift(), sit:v.sitDY(v.owner), car:d.clip, table, bench }; });
check(st.peopleHD === false && st.owner === 'owner' && !st.hdParsed && st.tag === 0 && st.sit === 0 && st.car === 'sit' && Math.abs(st.table - .505) < .02 && st.bench === 1, `?hd=0: the simpler people, nothing HD parsed (${JSON.stringify(st)})`);
check(!p.errs.length, 'no errors with HD off' + (p.errs.length ? ': ' + p.errs.slice(0, 3).join(' | ') : ''));
await b.close();
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS');
process.exit(fail.length ? 1 : 0);
