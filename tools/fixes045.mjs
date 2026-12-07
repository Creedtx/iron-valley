// build 0.41d, from a player's Level 4 picture: the low-loader set the new forklift down behind it by the forklift yard's
// corner and the forklift drove back through the lorry and in through the yard's road fence, which was still drawn
// (static baking had swallowed the panels the road gate took out). Runs with baking on, as players have it.
//   node tools/fixes045.mjs <url> <outDir>
// 1. Level 4: before the forklift is bought the road fence is whole; bought, its gateway is open (nothing drawn in it),
//    the low-loader stops with its ramps at the gate, and the forklift's footprint never enters a box or the lorry
// 2. Level 8: the back gate and the yard gate are open (nothing drawn in them); no baked thing is left drawn after it
//    was hidden, moved or taken away (felled trees, gate panels)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive:true });
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:2400000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:900, height:900, deviceScaleFactor:1 });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){}
  // triangles actually drawn (visible meshes and static batches, degenerate ones left out) with their middle in a box
  window.__drawnIn = (x0, y0, z0, x1, y1, z1) => { const v = window.__iv, T = v.THREE, bx = new T.Box3(new T.Vector3(x0, y0, z0), new T.Vector3(x1, y1, z1)), a = new T.Vector3(), b2 = new T.Vector3(), c = new T.Vector3(), out = [];
    v.scene.updateMatrixWorld(true);
    v.scene.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh) return; for (let q = m; q; q = q.parent) if (!q.visible) return;
      const g = m.geometry, pos = g.attributes.position; if (!pos) return; if (!g.boundingBox) g.computeBoundingBox(); if (!g.boundingBox.clone().applyMatrix4(m.matrixWorld).intersectsBox(bx)) return;
      const idx = g.index, n = idx ? idx.count : pos.count; let k = 0, first = '';
      for (let i = 0; i < n; i += 3) { const i0 = idx ? idx.getX(i) : i, i1 = idx ? idx.getX(i + 1) : i + 1, i2 = idx ? idx.getX(i + 2) : i + 2;
        a.fromBufferAttribute(pos, i0).applyMatrix4(m.matrixWorld); b2.fromBufferAttribute(pos, i1).applyMatrix4(m.matrixWorld); c.fromBufferAttribute(pos, i2).applyMatrix4(m.matrixWorld);
        const cx = (a.x + b2.x + c.x) / 3, cy = (a.y + b2.y + c.y) / 3, cz = (a.z + b2.z + c.z) / 3; if (cx < x0 || cx > x1 || cy < y0 || cy > y1 || cz < z0 || cz > z1) continue;
        const area = new T.Vector3().subVectors(b2, a).cross(new T.Vector3().subVectors(c, a)).length() / 2; if (area > 1e-5) { k++; if (k === 1) first = `${cx.toFixed(2)},${cy.toFixed(2)},${cz.toFixed(2)} #${m.material && m.material.color ? m.material.color.getHexString() : '?'}`; } }
      if (k) out.push(`${m.name || (m.parent && m.parent.name) || '?'}:${k} (${first})`); });
    return out; }; });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner && window.__iv.frames > 20', { timeout:300000 });
const ev = (f, a) => p.evaluate(f, a);
const fail = []; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fail.push(what); };
const shot = async (name, at, zoom = .5) => { await ev(([at, zoom]) => { const v = window.__iv; v.camLock = at; v.camZoom = zoom; }, [at, zoom]); await new Promise(r => setTimeout(r, 2500)); await p.screenshot({ path:path.join(out, name + '.png') }); };

// Levels 1-3 quickly; the scrapyard bought, the forklift not (as fixes040)
await ev(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); const S = v.S; S.letter = true; S.tutDone = true; S.tut = 99; S.met.gus = true; S.cash = 40000; S.rep = 70; S.orderSeq = 8; S.delivered = 8; S.sales.told = true;
  v.hire('operator'); v.hire('loader'); v.closeOffice(); for (const st of S.staff) st.posted = true; v.evNext = 1e9; v.applyRestore('yard', false); S.levelUp = true;
  await v.startLevel(2); v.startMillBuild(false); v.finishMill(false); v.startWhBuild(false); v.finishWh(false); v.hire('operator'); v.hire('loader'); v.hire('helper'); v.closeOffice();
  S.plots.north = { st:3 }; v.buyField(false); S.levelUp = true; await v.startLevel(3); v.closeOffice(); v.startPressBuild(false); v.finishPress(false); v.hire('operator'); v.hire('mechanic'); v.closeOffice();
  S.plots.scrap = { st:3 }; v.openScrapyard(false); for (const st of S.staff) st.posted = true; S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard();
  S.time = v.dayNo() * v.DAY_S + 60; v.hold = true; v.step(.02); });
const G = await ev(() => { const v = window.__iv; return { gate:v.FORK_ROAD_GATE, roadZ:v.ROAD_Z, baked:v.bakedCount() }; });
const GAP = [G.gate[0] + .25, .15, 12.75, G.gate[1] - .25, 1.4, 13.25];   // inside the posts, panel height, across the fence line
const before = await ev(g => window.__drawnIn(...g), GAP);
check(G.baked > 100 && before.length > 0, `Level 4 before the forklift is bought: the static meshes are baked (${G.baked}) and the yard's road fence stands across the gateway (${before.join(', ')})`);

// 1. bought: the low-loader brings it; follow its footprint every step
const run = await ev(G => { const v = window.__iv, S = v.S, f = v.fork; v.owner.o.position.set(-17, 0, 8); v.owner.path = null; S.cash = 40000; v.buyForklift(true); v.closeOffice();
  const boxes = () => [...v.COL.entries()].filter(([k]) => !/^(fork|truck|supply|car|vehTmp)/.test(k));
  const r = { hitBox:[], hitLorry:[], steps:0, crossedZ13:[], stopX:null, body:null, maxY:0 };
  let body = null, prevZ = null;
  for (let i = 0; i < 20 * 90 && !S.lv4.forkIn; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); r.steps = i;
    const L = v.lowLoaders[0];
    if (L && L.st === 'unload' && !body) { r.stopX = +L.o.position.x.toFixed(2); const T = v.THREE, bb = new T.Box3(); L.o.updateMatrixWorld(true);
      L.o.children.forEach((c, k) => { if (c === L.load || k === L.o.children.length - 1 || (c.geometry && /Plane|Circle/.test(c.geometry.type))) return; bb.expandByObject(c); });
      body = [bb.min.x, bb.min.z, bb.max.x, bb.max.z]; r.body = body.map(n => +n.toFixed(2)); }
    if (!f.o || !f.o.visible || f.o.position.y > .01) continue;   // still on the low-loader
    const a = f.o.rotation.y, fx = Math.cos(a), fz = -Math.sin(a), nx = -fz, nz = fx, o = f.o.position, pts = [];
    for (const lx of [-.98, -.3, .4, 1.1, 1.72]) for (const lz of [-.62, 0, .62]) pts.push([o.x + lx * fx + lz * nx, o.z + lx * fz + lz * nz]);
    for (const [k, bx] of boxes()) if (pts.some(([x, z]) => x > bx[0] && x < bx[2] && z > bx[1] && z < bx[3]) && r.hitBox.length < 6) r.hitBox.push(`${k} at ${o.x.toFixed(2)},${o.z.toFixed(2)}`);
    if (body && L && L.st !== 'out' && pts.some(([x, z]) => x > body[0] && x < body[2] && z > body[1] && z < body[3]) && r.hitLorry.length < 6) r.hitLorry.push(`${o.x.toFixed(2)},${o.z.toFixed(2)} yaw ${a.toFixed(2)}`);
    if (prevZ != null && prevZ > 13 && o.z <= 13) r.crossedZ13.push(+o.x.toFixed(2)); prevZ = o.z; }
  r.forkIn = !!S.lv4.forkIn; r.at = f.o ? [+f.o.position.x.toFixed(2), +f.o.position.z.toFixed(2), +f.o.rotation.y.toFixed(2)] : null; r.park = v.P.forkPark; return r; }, G);
check(run.forkIn && run.at && Math.hypot(run.at[0] - run.park[0], run.at[1] - run.park[1]) < .1 && Math.abs(run.at[2] - Math.PI / 2) < .1, `the forklift comes off the low-loader and parks square in its bay (${JSON.stringify({ forkIn:run.forkIn, at:run.at, steps:run.steps })})`);
const gc = (G.gate[0] + G.gate[1]) / 2;
check(run.stopX != null && Math.abs(run.stopX - (gc + 4.7)) < .05, `the low-loader stops with the foot of its ramps in the gateway's mouth (stopped at x ${run.stopX}, gate centre ${gc})`);
check(!run.hitLorry.length, `the forklift never drives through the low-loader (${run.hitLorry.join('; ') || 'clear'}; body ${JSON.stringify(run.body)})`);
check(!run.hitBox.length, `the forklift never enters a fence, post or other box on its way in (${run.hitBox.join('; ') || 'clear'})`);
check(run.crossedZ13.length === 1 && run.crossedZ13[0] > G.gate[0] + .7 && run.crossedZ13[0] < G.gate[1] - .7, `it crosses the fence line once, through the gateway (${JSON.stringify(run.crossedZ13)})`);
const after = await ev(g => { const v = window.__iv; for (let i = 0; i < 20; i++) v.step(.05); return { drawn:window.__drawnIn(...g), ghosts:v.bakeGhosts(), unbaked:(v.M.unbaked || []).filter(n => /fence/.test(n)).length }; }, GAP);
check(!after.drawn.length && after.unbaked > 0, `bought: nothing is drawn across the road gateway any more, the panels are down (${after.drawn.join(', ') || 'clear'}; ${after.unbaked} fence panels taken out of the static batches)`);
check(!after.ghosts.length, `no baked thing is left drawn after it was hidden, moved or taken away (${after.ghosts.slice(0, 5).join(', ') || 'none'})`);
await shot('f45_gate_l4', [gc, 13.5], .55);

// 2. Level 8: the back gate and the yard gate are open; felled trees are gone
await ev(async () => { const v = window.__iv; v.camLock = null; v.hold = false; v.startSaw2Build(false); v.finishSaw2(false);
  v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false);
  v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false);
  v.S.levelUp = true; await v.startLevel(7); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.applyRestore('clock', false); v.buildDockLamps();
  v.S.lv3.field = true; v.S.levelUp = true; await v.startLevel(8); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l8.pad = 'A'; v.applyRestore('bus', false);
  for (let i = 0; i < 40; i++) { if (v.cardOpen) v.nextCard(); v.step(.05); } });
const l8 = await ev(() => { const v = window.__iv, B = v.BACK_GATE, F = v.FORK_GATE, z0 = v.SITE.z0;
  return { level:v.S.level, back:window.__drawnIn(Math.min(...B) + .25, .15, z0 - .25, Math.max(...B) - .25, 1.4, z0 + .25), yard:window.__drawnIn(Math.min(...F) + .25, .15, -4.25, Math.max(...F) - .25, 1.4, -3.75),
    ghosts:v.bakeGhosts(), trees:(v.M.unbaked || []).filter(n => /tree/.test(n)).length, fences:(v.M.unbaked || []).filter(n => /fence/.test(n)).length, B, F }; });
check(l8.level === 8 && !l8.back.length && !l8.yard.length, `Level 8: nothing is drawn across the back gate or the yard gate (${JSON.stringify({ back:l8.back, yard:l8.yard })})`);
check(!l8.ghosts.length, `Level 8: no baked thing is left drawn after it was hidden, moved or taken away (${l8.ghosts.slice(0, 5).join(', ') || 'none'}; ${l8.trees} felled trees and ${l8.fences} fence panels taken out of the static batches)`);
await shot('f45_backgate_l8', [(l8.B[0] + l8.B[1]) / 2, -12.5], .6);
await shot('f45_yardgate_l8', [(l8.F[0] + l8.F[1]) / 2, -4.5], .6);
check(!errs.length, `no page errors (${errs.slice(0, 3).join(' | ')})`);
console.log(fail.length ? `${fail.length} FAILED` : 'ALL PASS'); await b.close(); process.exit(fail.length ? 1 : 0);
