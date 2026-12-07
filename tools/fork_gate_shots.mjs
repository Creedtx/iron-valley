// pictures of the Level 4 forklift delivery (build 0.41d): the low-loader at the yard's road gate, the forklift off its
// ramps, through the gateway, parked. Not a test: fixes045 checks the route.   node tools/fork_gate_shots.mjs <url> <outDir>
// (fixes045's setup, from a player's Level 4 picture: the low-loader set the new forklift down behind it by the forklift yard's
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
const shot = async (name, at, zoom = .5) => { await ev(([at, zoom]) => { const v = window.__iv; v.speed = 0; v.hold = false; v.camLock = at; v.camZoom = zoom; }, [at, zoom]); await new Promise(r => setTimeout(r, 3000)); await p.screenshot({ path:path.join(out, name + '.png') }); await ev(() => { const v = window.__iv; v.hold = true; v.speed = 1; }); };   // the clock stands still while the picture is drawn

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


const gc = (G.gate[0] + G.gate[1]) / 2, at = [gc + 2.5, 12.6];
await ev(() => { const v = window.__iv, S = v.S; v.owner.o.position.set(-17, 0, 8); v.owner.path = null; S.cash = 40000; v.buyForklift(true); v.closeOffice(); });
const until = (cond, max = 2400) => ev(([cond, max]) => { const v = window.__iv, S = v.S, f = v.fork, ok = new Function('v', 'S', 'f', 'return ' + cond);
  for (let i = 0; i < max; i++) { if (v.cardOpen) v.nextCard(); if (ok(v, S, f)) return i; v.step(.05); } return -1; }, [cond, max]);
console.log('stopped', await until("v.lowLoaders[0] && v.lowLoaders[0].st === 'unload'")); await shot('fg1_lorry_at_gate', at, 1.15);
console.log('down', await until("f.o && f.o.visible && f.o.position.y < .01 && f.o.position.z > 14.2")); await shot('fg2_off_ramps', at, 1.15);
console.log('gate', await until("f.o && f.o.position.z < 13.3")); await shot('fg3_through_gate', at, 1.15);
console.log('parked', await until("S.lv4.forkIn")); for (let i = 0; i < 6; i++) await ev(() => window.__iv.step(.05)); await shot('fg4_parked', [gc + 1.5, 12], 1.15);
console.log(errs.length ? 'page errors: ' + errs.slice(0, 3).join(' | ') : 'no page errors'); await b.close();
