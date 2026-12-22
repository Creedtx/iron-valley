// Solid audit: lays a level out (as layout_lint does), then finds every visible mesh standing between knee and chest
// height that a walker could stand inside: a 5 cm cell no collision box covers (within his .27 m radius) that he can
// reach from the owner's spot. Prints those cells grouped by object; also lists trees and bushes with no trunk box.
//   node tools/solid_audit.mjs <url> [l3..l8]   (also lists the work spots in P that nobody can walk to from the owner,
//   and every walking link that runs through a gap narrower than a man)
//   env: GEN2=1 (also fits Generator Mk II, Mk III and the fuel saver, every step), MIN=n (smallest cluster shown, default 4), NOAUDIT=1, EVAL_FILE=f.js (run in the page; return an array of lines,
//        or (async()=>{...})()), SHOTS=dir AT="x,z,r;..." [TOP=1] [HIDEROOF=1] (close-ups of the given spots)
import puppeteer from 'puppeteer-core';
import fs from 'node:fs'; import path from 'node:path';
const [url, mode] = process.argv.slice(2);
const LV = /^l\d+$/.test(mode || '') ? +mode.slice(1) : 2;   // the level laid out
const b = await puppeteer.launch({ executablePath:'/usr/bin/google-chrome', protocolTimeout:600000, args:['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); await p.setViewport({ width:390, height:844, deviceScaleFactor:.5, isMobile:true, hasTouch:true });
await p.setRequestInterception(true);
p.on('request', r => { const u = r.url(), pre = 'https://cdn.jsdelivr.net/npm/three@0.170.0/';
  if (u.startsWith(pre)) return r.respond({ status:200, contentType:'text/javascript', headers:{ 'access-control-allow-origin':'*' }, body:fs.readFileSync(path.join(import.meta.dirname, 'node_modules/three', u.slice(pre.length))) });
  if (u.includes('fonts.g') || u.endsWith('favicon.ico')) return r.abort(); r.continue(); });
await p.evaluateOnNewDocument(() => { try { localStorage.clear(); } catch(e){} window.__ivLint = []; window.__ivNoBake = true; window.__ivQuiet = true; });
await p.goto(url, { waitUntil:'domcontentloaded' }); await p.waitForFunction('window.__iv && window.__iv.owner', { timeout:300000, polling:50 });
await p.evaluate(async () => { const v = window.__iv; while (v.cardOpen) v.nextCard(); await v.previewL2Layout(); v.buildKennel(); }); if (LV >= 3) await p.evaluate(async () => { const v = window.__iv; await v.loadModels(['tool_press', 'level3']); v.S.plots.north.st = 3; v.S.level = 3; v.buyField(false); v.buildLevel3(); v.finishPress(false); });
if (LV >= 4) await p.evaluate(async () => { const v = window.__iv; v.S.plots.scrap = { st:3 }; v.openScrapyard(false); v.buyForklift && v.buyForklift(false); v.S.levelUp = true; await v.startLevel(4); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.startSaw2Build(false); v.finishSaw2(false); });
if (LV >= 5) await p.evaluate(async () => { const v = window.__iv; v.S.plots.road = { st:3 }; v.finishPlot('road', false); v.S.levelUp = true; await v.startLevel(5); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.plots.shop = { st:3 }; v.finishPlot('shop', false); v.startMill2Build(false); v.finishMill2(false); });
if (LV >= 6) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(6); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l6.tarp = 1; v.finishRefit('saw', false); v.buildLevel6(); for (const id of ['canteen', 'conductor', 'changeover']) v.applyRestore(id, false); v.M.tarp || 0; });
if (mode === 'l6') await p.evaluate(() => { const v = window.__iv; if (!v.M.tarp) { v.S.l6.tarp = 1; } });
if (LV >= 7) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(7); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.applyRestore('clock', false); v.buildDockLamps(); });
if (LV >= 8) await p.evaluate(async () => { const v = window.__iv; v.S.lv3.field = true; v.S.levelUp = true; await v.startLevel(8); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l8.pad = 'A'; v.chooseStore; v.applyRestore('bus', false); });
if (LV >= 9) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(9); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const id of ['conv1', 'conv2', 'conv3', 'shutters']) v.applyRestore(id, false); });
if (LV >= 10) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(10); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l10.raise = 1; v.S.l10.towers = 4; for (let i = 0; i < 4; i++) if (!v.M.flood10[i]) v.putTower(i); v.S.l10.terms = 2; v.signRosa(); v.applyRestore('ncanteen', false); for (const k of ['saw', 'saw2', 'pipe', 'mill2', 'tool']) { v.S.l6.tier[k] = 3; v.t3Cabinet(k); } });
if (LV >= 11) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(11); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const k of ['lathep', 'calkit', 'gradea', 'rigspeed']) v.S.up[k] = 3; v.applyRestore('gallery', false); });
if (LV >= 12) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(12); v.closeOffice(); while (v.cardOpen) v.nextCard(); for (const k of ['packspeed', 'boxcrane', 'dradio']) v.S.up[k] = 3; v.applyRestore('tflood', false); v.S.l12.sub = 2; v.showSub(1); v.applyUpgradeVisuals(); });
if (LV >= 13) await p.evaluate(async () => { const v = window.__iv; v.S.levelUp = true; await v.startLevel(13); v.closeOffice(); while (v.cardOpen) v.nextCard(); v.S.l13.open = 1; for (const k of ['eline', 'shuttle', 'store13', 'track13']) v.S.up[k] = 3; v.applyRestore('sandstore', false); v.applyUpgradeVisuals(); for (let i = 0; i < 40; i++) v.step(.05); });   // Level 13: the bridge open, the shuttle's stand and racks at plant 1
// v2.0: every new purchase placed, so the checker sees its posts and cases
if (process.env.GEN2) await p.evaluate(async () => { const v = window.__iv, S = v.S; if (v.hdOn()) await v.loadModels(['generator_mk2_hd']); S.up.gen2 = 7; S.up.gen3 = 5; S.up.fuel = 3; v.applyUpgradeVisuals(); });
await p.evaluate(() => { const v = window.__iv; for (const id of ['counter', 'urn', 'awning', 'bell', 'window', 'lamps', ...(v.S.level >= 4 ? ['canopy'] : [])]) v.applyRestore(id, false); });

await p.evaluate(() => { const v = window.__iv; v.S.lv2.mill = 2; v.finishMill(false); v.S.lv2.wh = 2; v.finishWh(false); });
// fill every stack the game shows, so each prop people can meet stands in the yard
await p.evaluate(() => { const v = window.__iv, S = v.S; S.coilFeed = 2; S.coils = Math.max(S.coils, 6); S.timber = Math.max(S.timber, 6); S.pipes = Math.max(S.pipes, 6);
  for (const f of ['syncCoilBay', 'syncPipes', 'syncCoilFeed']) try { v[f](); } catch(e){}
  if (S.level >= 3) { S.tfeed = 2; try { v.syncTFeed(); } catch(e){} } if (S.level >= 5 && S.l5) { S.l5.coil2 = 2; try { v.syncCoil2(); } catch(e){} } });
await p.evaluate(() => new Promise(r => setTimeout(r, 1500)));
const D = process.env.NOAUDIT ? (await p.evaluate(() => { window.__auditCells = []; }), []) : await p.evaluate(() => { window.__iv.rebuildNav();   /* as the game's first tick does: gate leaves at rest open get their boxes */ const v = window.__iv, T = v.THREE, cols = [...v.COL.entries()].map(([k, b]) => b), RAD = .27, lim = v.siteBounds(), CELL = .05, Y0 = +(window.__auditY0 || .12), Y1 = 1.1;
  const skip = new Set(); for (const c of [...v.staffObj.values(), ...v.folkMap.values(), v.owner, v.bolt].filter(Boolean)) if (c.o) skip.add(c.o);
  for (const x of [v.truck, v.sup, v.truckB, v.fork, v.fork8, v.fork12, v.CARs, v.crane].filter(Boolean)) for (const k of ['o', 'g', 'mesh']) if (x[k]) skip.add(x[k]);
  const seen = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
  const dist = (x, z, b) => Math.hypot(x - Math.max(b[0], Math.min(x, b[2])), z - Math.max(b[1], Math.min(z, b[3])));
  const walkable = (x, z) => x >= lim[0] && x <= lim[1] && z >= lim[2] && z <= lim[3] && cols.every(b => dist(x, z, b) >= RAD - 1e-3);
  const world = v.scene.children.find(c => c.isGroup && c.children.length > 50) || v.scene;
  // where a person can actually get to: a 10 cm grid of the yard, blocked within his radius of every box, flood-filled from the owner
  const G = .1, gx0 = lim[0], gz0 = lim[2], GW = Math.ceil((lim[1] - lim[0]) / G) + 1, GH = Math.ceil((lim[3] - lim[2]) / G) + 1, blk = new Uint8Array(GW * GH), reach = new Uint8Array(GW * GH);
  for (const b of cols) { const i0 = Math.max(0, Math.floor((b[0] - RAD - gx0) / G)), i1 = Math.min(GW - 1, Math.ceil((b[2] + RAD - gx0) / G)), j0 = Math.max(0, Math.floor((b[1] - RAD - gz0) / G)), j1 = Math.min(GH - 1, Math.ceil((b[3] + RAD - gz0) / G));
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) if (dist(gx0 + i * G, gz0 + j * G, b) < RAD - 1e-3) blk[j * GW + i] = 1; }
  { const o = v.owner.o.position, si = Math.round((o.x - gx0) / G), sj = Math.round((o.z - gz0) / G), q = [sj * GW + si]; reach[q[0]] = 1;
    while (q.length) { const c = q.pop(), i = c % GW, j = (c - i) / GW; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const a = i + di, bb = j + dj; if (a < 0 || bb < 0 || a >= GW || bb >= GH) continue; const k = bb * GW + a; if (reach[k] || blk[k]) continue; reach[k] = 1; q.push(k); } } }
  const reachable = (x, z) => { const i = Math.round((x - gx0) / G), j = Math.round((z - gz0) / G); if (i < 0 || j < 0 || i >= GW || j >= GH) return false; for (const [a, b] of [[i, j], [i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) if (a >= 0 && b >= 0 && a < GW && b < GH && reach[b * GW + a]) return true; return false; };
  // every triangle that stands between knee and chest height is laid on a 5 cm grid: a cell a walker's centre can rest in
  // (no collision box within his radius) is a place somebody walks through something solid
  const bad = new Map(), A = new T.Vector3(), B = new T.Vector3(), C = new T.Vector3();
  const mark = (x, z, nm) => { const k = Math.round(x / CELL) + ',' + Math.round(z / CELL); if (bad.has(k)) return; const cx = Math.round(x / CELL) * CELL, cz = Math.round(z / CELL) * CELL; if (walkable(cx, cz) && reachable(cx, cz)) bad.set(k, nm); else bad.set(k, null); };
  for (const root of world.children) { if (skip.has(root) || !seen(root)) continue; if (/loading_dock|ramp|zebra|road|ground|kerb|forkRamp|weeds|ivy|grass|flower|tree|bush|hedge|plinth/.test(root.name)) continue;   // soft plants (trees and bushes are checked below); a plinth is a step people stand on
    root.updateMatrixWorld(true);
    root.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || !seen(m) || /plinth/.test(m.name)) return; const g = m.geometry, pos = g.attributes.position; if (!pos) return; if (g.type === 'TubeGeometry') return; const mt = Array.isArray(m.material) ? m.material[0] : m.material; if (mt && mt.transparent && (mt.opacity < .9 || mt.depthWrite === false)) return;   // a beam of light, a shadow, a glow
      if (!g.boundingBox) g.computeBoundingBox(); const wb = g.boundingBox.clone().applyMatrix4(m.matrixWorld); if (wb.max.y < .2 && (wb.max.x - wb.min.x) * (wb.max.z - wb.min.z) < .1) return;   // a scrap of litter a man steps over
      const idx = g.index, n = idx ? idx.count : pos.count, nm = (root.name || ('?@' + root.position.x.toFixed(2) + ',' + root.position.z.toFixed(2) + (root.isMesh ? ' ' + m.geometry.type.replace('Geometry', '') + ' y' + root.position.y.toFixed(2) : ' n' + root.children.length))) + (m.name && m.name !== root.name ? '/' + m.name.slice(0, 22) : '');
      for (let i = 0; i < n; i += 3) { const ia = idx ? idx.getX(i) : i, ib = idx ? idx.getX(i + 1) : i + 1, ic = idx ? idx.getX(i + 2) : i + 2;
        A.fromBufferAttribute(pos, ia).applyMatrix4(m.matrixWorld); B.fromBufferAttribute(pos, ib).applyMatrix4(m.matrixWorld); C.fromBufferAttribute(pos, ic).applyMatrix4(m.matrixWorld);
        const ylo = Math.min(A.y, B.y, C.y), yhi = Math.max(A.y, B.y, C.y); if (yhi < Y0 || ylo > Y1 + 1.3) continue;   // (up to a dock deck's height more: tested against the floor below each point)
        const x0 = Math.min(A.x, B.x, C.x), x1 = Math.max(A.x, B.x, C.x), z0 = Math.min(A.z, B.z, C.z), z1 = Math.max(A.z, B.z, C.z); if (x1 - x0 > 12 || z1 - z0 > 12) continue;
        // sample the triangle (edges and inside) every half cell
        const L = Math.max(Math.hypot(B.x - A.x, B.z - A.z), Math.hypot(C.x - A.x, C.z - A.z), Math.hypot(C.x - B.x, C.z - B.z)), k = Math.max(1, Math.ceil(L / (CELL * .5)));
        for (let u = 0; u <= k; u++) for (let w = 0; w <= k - u; w++) { const a = u / k, b2 = w / k, c = 1 - a - b2; const px = A.x * c + B.x * a + C.x * b2, pz = A.z * c + B.z * a + C.z * b2, y = A.y * c + B.y * a + C.y * b2 - v.groundY(px, pz); if (y < Y0 - .05 || y > Y1 + .05) continue; mark(px, pz, nm); } } }); }
  // clusters of open cells, per object, on a 1 m grid
  const cl = new Map(); for (const [k, nm] of bad) { if (!nm) continue; if (k[0] === 't') continue; const [i, j] = k.split(',').map(Number), x = i * CELL, z = j * CELL, ck = nm + '@' + Math.floor(x) + ',' + Math.floor(z);
    const c = cl.get(ck) || { name:nm, n:0, x0:1e9, z0:1e9, x1:-1e9, z1:-1e9 }; c.n++; c.x0 = Math.min(c.x0, x); c.z0 = Math.min(c.z0, z); c.x1 = Math.max(c.x1, x); c.z1 = Math.max(c.z1, z); cl.set(ck, c); }
  // every tree and bush in reach has a box round its trunk
  for (const o of world.children) { if (!/^env_(tree|bush)/.test(o.name) || !seen(o)) continue; const x = o.position.x, z = o.position.z; if (x < lim[0] - .5 || x > lim[1] + .5 || z < lim[2] - .5 || z > lim[3] + .5) continue;
    if (!cols.some(b => x > b[0] && x < b[2] && z > b[1] && z < b[3])) bad.set('t' + x + ',' + z, null), (window.__noTrunk = window.__noTrunk || []).push(o.name + ' at ' + x.toFixed(1) + ',' + z.toFixed(1)); }
  // every work spot people walk to can still be reached from the owner (a spot inside a box is a machine's or a stack's own
  // place, not a walk target): a solid thing across a gateway or a passage shows here
  const inBox = (x, z) => cols.some(b => x > b[0] && x < b[2] && z > b[1] && z < b[3]);
  const reachNear = (x, z, r) => { for (let dx = -r; dx <= r + 1e-9; dx += G) for (let dz = -r; dz <= r + 1e-9; dz += G) if (reachable(x + dx, z + dz)) return true; return false; };
  window.__unreach = Object.entries(v.P).filter(([k, q]) => Array.isArray(q) && q.length === 2 && typeof q[0] === 'number' && typeof q[1] === 'number' && q[0] > lim[0] && q[0] < lim[1] && q[1] > lim[2] && q[1] < lim[3] && !inBox(q[0], q[1]) && !reachNear(q[0], q[1], .35)).map(([k, q]) => k + ' [' + q.map(x => x.toFixed(2)) + ']');
  // every link the path search may send a walker along has room for his body (allowing a step to either side). The search
  // keeps .18 m off boxes, a body needs .27: a gap between the two (a solid gate leaf half open, two boxes a hand apart)
  // passes the search and stops the man, who then walks into it for good
  const VEH = /^(truck|truck2|supply|car|vehTmp|fork|fork8|crane)/, pc = [...v.COL.entries()].filter(([k]) => !VEH.test(String(k)));
  const N = v.navGraph(), pinch = new Map();
  for (let i = 0; i < N.length; i++) for (const j of N[i].nb) { if (j < i) continue; const a = N[i], b = N[j], L = Math.hypot(b.x - a.x, b.z - a.z); if (L < .7) continue;
    const near = pc.filter(([k, q]) => q[0] < Math.max(a.x, b.x) + .7 && q[2] > Math.min(a.x, b.x) - .7 && q[1] < Math.max(a.z, b.z) + .7 && q[3] > Math.min(a.z, b.z) - .7);
    if (!near.length) continue; const free = (x, z) => near.every(([k, q]) => dist(x, z, q) >= RAD - 1e-3), ux = (b.x - a.x) / L, uz = (b.z - a.z) / L;
    for (let t = .3; t <= L - .3; t += .1) { const x = a.x + ux * t, z = a.z + uz * t; if (free(x, z)) continue; let ok = false;
      for (let o = .05; o <= .3 + 1e-9 && !ok; o += .05) ok = free(x - uz * o, z + ux * o) || free(x + uz * o, z - ux * o);
      if (!ok) { const key = (Math.round(x * 2) / 2) + ',' + (Math.round(z * 2) / 2); if (!pinch.has(key)) pinch.set(key, `[${x.toFixed(2)},${z.toFixed(2)}] between ${near.filter(([k, q]) => dist(x, z, q) < RAD).map(([k]) => k).join(' & ')}`); break; } } }
  window.__pinch = [...pinch.values()];
  window.__auditCells = [...bad].filter(([k, nm]) => nm && k[0] !== 't').map(([k]) => k.split(',').map(Number).map(q => q * CELL));
  return [...cl.values()].map(c => ({ name:c.name, n:c.n, box:[c.x0, c.z0, c.x1, c.z1].map(q => +q.toFixed(2)) })).concat((window.__noTrunk || []).map(t => ({ name:'no trunk box: ' + t, n:99, box:[] }))); });
if (process.env.EVAL_FILE) console.log((await p.evaluate(new Function(fs.readFileSync(process.env.EVAL_FILE, 'utf8')))).join('\n'));
if (process.env.SHOTS) { fs.mkdirSync(process.env.SHOTS, { recursive:true }); const at = (process.env.AT || '').split(';').filter(Boolean).map(q => q.split(',').map(Number));
  await p.evaluate(() => { const v = window.__iv, T = v.THREE, g = new T.BoxGeometry(.045, .02, .045), m = new T.MeshBasicMaterial({ color:'#ff0030' }); for (const [x, z] of window.__auditCells) { const b = new T.Mesh(g, m); b.position.set(x, 1.15, z); v.scene.add(b); }
    const cm = new T.LineBasicMaterial({ color:'#00e0ff' }); for (const b of v.COL.values()) { const y = 1.16, pts = [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]]].map(([x, z]) => new T.Vector3(x, y, z)); v.scene.add(new T.Line(new T.BufferGeometry().setFromPoints(pts), cm)); } });
  if (process.env.HIDEROOF) await p.evaluate(() => { window.__iv.scene.traverse(o => { if (/roof|ceiling|eave|gutter/i.test(o.name) || (o.isMesh && o.material && /roof/i.test(o.material.name || ''))) o.visible = false; }); });
  for (const [i, [x, z, r]] of at.entries()) { const url64 = await p.evaluate((x, z, r, top) => { const v = window.__iv, T = v.THREE, c = new T.PerspectiveCamera(40, 1, .1, 200); if (top) { c.position.set(x, r * 2.6, z + .01); } else c.position.set(x + r * .55, r * 1.6, z + r * 1.1); c.lookAt(x, 0, z); v.renderer.setSize(700, 700, false); v.renderer.render(v.scene, c); return v.renderer.domElement.toDataURL('image/png'); }, x, z, r || 3, !!process.env.TOP);
    fs.writeFileSync(path.join(process.env.SHOTS, `spot${i}_${x}_${z}.png`), Buffer.from(url64.split(',')[1], 'base64')); } }
const U = process.env.NOAUDIT ? [] : await p.evaluate(() => window.__unreach || []);
const PN = process.env.NOAUDIT ? [] : await p.evaluate(() => window.__pinch || []);
await b.close();
D.sort((a, b) => b.n - a.n);
const min = +(process.env.MIN || 4);
for (const o of D.filter(o => o.n >= min)) console.log(`${o.name.padEnd(26)} ${String(o.n).padStart(4)} open cells in [${o.box}]`);
if (U.length) console.log(`work spots nobody can reach: ${U.join(', ')}`);
for (const q of PN) console.log(`walking link too narrow for a body at ${q}`);
console.log(`${D.filter(o => o.n >= min).length} places where somebody can stand inside a solid thing (mode ${mode || 'l2'}; ${D.filter(o => o.n < min).length} slivers under ${min} cells not shown)`);
