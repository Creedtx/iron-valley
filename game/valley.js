// Build 0.63: the valley beyond the works, from Level 13. The River Wend with its banks, Bridge Road and the crossroads, the
// bridge, the shuttle's stand behind the quality lab, and plant 2's ground, fences and buildings. Everything stands where the
// approved maps have it (game/act4_layout.js, made from plans/act4_layout.json).
import LAY from './act4_layout.js';
import { Way, ringWay } from './sitekit.js';

const W = LAY.sites.west, P2 = LAY.sites.plant2, by = (L, id) => L.find(q => q.id === id);
export const box13 = id => (by(P2.solids, id) || by(P2.halls, id) || by(P2.park, id) || by(W.solids, id) || by(W.park, id) || by(P2.fences, id) || { box:null }).box;
export const spot13 = n => (P2.spots.find(q => q.n === n) || W.spots.find(q => q.n === n)).at;
export const lane13 = (id, S = P2) => S.lanes.find(q => q.id === id);
// the river's two edges at x
export function banks(x){ const B = LAY.river.banks; for (let i = 1; i < B.length; i++) { const a = B[i - 1], b = B[i]; if (x >= a[0] && x <= b[0]) { let k = (x - a[0]) / (b[0] - a[0]); k = k * k * (3 - 2 * k); return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; } } const e = x < B[0][0] ? B[0] : B[B.length - 1]; return [e[1], e[2]]; }

export const BR = { x:-48, half:2.8 };                     // Bridge Road
export const RING = P2.ring.box, RING_R = P2.ring.r;
export const UP15 = new Way([[-48, -7], [-48, -8.6], [-58.6, -19.2], [-58.6, -33]], 7);   // Ironhill Lane, from Bridge Road to the hill's gate (Level 15)
export const SHUTTLE = [[-49.6, 60], [-49.6, -15.6], [-41.7, -15.6], [-41.7, 4.4], [-46.4, 11], [-46.4, 60]], SHUTTLE2 = [[-46.4, 60], [-46.4, 90.2], [-55.4, 90.2], [-55.4, 80.4], [-49.8, 71], [-49.8, 60]];
// where the owner may walk once the bridge is open, besides plant 1's own ground: Mill Road to the crossroads, Bridge Road with the
// stand and the turning circle, the bridge, plant 2 inside its fence
export const OPEN = [[-54, 12.95, 24, 19.1], [-54, -20.4, -38.8, 40.2], [-51.45, 39.6, -43.45, 60.6], [-71.7, 60, 11.7, 131.7]];

export function makeValley(G, K){
  const { THREE, TX } = G, V = { built:false, water:[], root:null, p2:null, rise:0, riseT:0 };
  const mats = {};
  const flat = (key, tx, c = '#ffffff', extra = {}) => mats[key] ||= (() => { const t = TX[tx].clone(); t.needsUpdate = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 1); t.rotation = 0; return new THREE.MeshStandardMaterial({ color:c, roughness:1, map:t, ...extra }); })();
  const M_TAR = () => flat('tar', 'asphalt', '#ffffff'), M_GRAVEL = () => flat('gravel', 'gravel', '#b8ac9a'), M_CONC = () => flat('conc', 'concrete', '#d8d2c4'), M_GRASS = () => flat('grass', 'grass'), M_BANK = () => flat('bank', 'dirt', '#a8946f'), M_KILN = () => flat('kiln', 'dirt', '#a5674d'), M_STONE = () => flat('stone', 'concrete', '#c9c1ae');
  const line = c => G.paintMat(c);

  /* ------------------------------------------------------------- grass, banks, water */
  function ground(root){
    if (G.M.grass) G.M.grass.visible = false;
    const xs = []; for (let x = -115; x <= 125; x += 2) xs.push(x);
    const sheet = (rows, mat, uv, hole) => { const pos = [], uvs = [], idx = [], n = rows.length; for (const x of xs) for (const r of rows) { const [y, z] = r(x); pos.push(x, y, z); uvs.push(x / uv, -z / uv); }
      for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < n - 1; j++) { if (hole && hole(xs[i], j)) continue; const a = i * n + j, b = a + n; idx.push(a, a + 1, b, a + 1, b + 1, b); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; root.add(m); return m; };
    const wob = (x, k) => .28 * Math.sin(x * .9 + k) + .16 * Math.sin(x * 2.3 + k * 2);
    V.north = hill => renew('northG', root, g => { const m = sheet([() => [-.08, -110], () => [-.08, -86], () => [-.08, -30], () => [-.08, 20], x => [-.08, banks(x)[0]]], M_GRASS(), 4, hill && ((x, j) => j === 1 && x >= -83 && x < 17)); g.add(m); }); V.north(false);   // Ironhill has ground of its own from Level 15
    sheet([x => [-.08, banks(x)[1]], () => [-.08, 80], () => [-.08, 175]], M_GRASS(), 4);
    sheet([x => [-.08, banks(x)[0]], x => [-.3, banks(x)[0] + .5 + wob(x, 1)], x => [-1.7, banks(x)[0] + 2.3]], M_BANK(), 3); sheet([x => [-1.7, banks(x)[1] - 2.3], x => [-.3, banks(x)[1] - .5 + wob(x, 4)], x => [-.08, banks(x)[1]]], M_BANK(), 3);
    // the water: a dark sheet and the light on it, drifting east at two paces
    const wt = G.tex(256, 256, (g, w, h) => { const r = G.rng(77); g.fillStyle = '#3d6273'; g.fillRect(0, 0, w, h); G.blotches(g, w, h, 22, 'rgba(24,52,66,A)', r, 20, 70, true); G.blotches(g, w, h, 14, 'rgba(92,130,140,A)', r, 14, 46, true); }), lt = G.tex(512, 256, (g, w, h) => { const r = G.rng(41); g.clearRect(0, 0, w, h); g.lineCap = 'round';
      for (let i = 0; i < 90; i++) { const x = r() * w, y = r() * h, l = 10 + r() * 34, a = .1 + r() * .32; g.strokeStyle = `rgba(214,232,236,${a})`; g.lineWidth = .8 + r() * 1.6; for (const dx of [0, -w]) { const k = r() * 4; for (const dy of [0, h]) { g.beginPath(); g.moveTo(x + dx, y + dy); g.quadraticCurveTo(x + dx + l / 2, y + dy - 3 - k, x + dx + l, y + dy); g.stroke(); } } } });
    for (const t of [wt, lt]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
    const mid = x => { const b = banks(x); return [b[0] + .2, b[1] - .2]; }, w0 = sheet([x => [0, mid(x)[0]], x => [0, (mid(x)[0] + mid(x)[1]) / 2], x => [0, mid(x)[1]]], new THREE.MeshStandardMaterial({ map:wt, color:'#ffffff', roughness:.32, metalness:.05 }), 12), w1 = sheet([x => [.012, mid(x)[0]], x => [.012, mid(x)[1]]], new THREE.MeshStandardMaterial({ map:lt, transparent:true, depthWrite:false, roughness:.3 }), 9);
    w0.position.y = w1.position.y = LOW; w1.renderOrder = 1; V.wat = [w0, w1, wt, lt];
    const fm = new THREE.MeshBasicMaterial({ color:'#dfe9e6', transparent:true, opacity:.3, depthWrite:false });   // the line where the water meets the bank
    V.foam = [0, 1].map(s => { const m = sheet([x => [.016, banks(x)[s] + (s ? -1 : 1) * (.98 + wob(x, s ? 4 : 1) * .7)], x => [.016, banks(x)[s] + (s ? -1 : 1) * (1.16 + wob(x, s ? 4 : 1) * .7 + .06 * Math.sin(x * 5))]], fm, 4); if (s) m.material = fm.clone(); m.material.side = THREE.DoubleSide; m.position.y = LOW; m.receiveShadow = false; return m; });
    // Thursday's flood: a thin sheet of brown water over the river side of plant 2
    const fl = new THREE.MeshStandardMaterial({ map:lt, color:'#8d8468', transparent:true, opacity:0, depthWrite:false, roughness:.2 }), under = new THREE.MeshStandardMaterial({ color:'#6f6a52', transparent:true, opacity:0, depthWrite:false, roughness:.25 });
    V.flood = [under, fl].map((m, i) => { const q = sheet([x => [.03 + i * .006, banks(x)[1] - .4], x => [.03 + i * .006, 70], x => [.03 + i * .006, 77.35 + .3 * Math.sin(x * .8)]], m, 8); q.visible = false; q.renderOrder = 2 + i; return q; });
  }
  const LOW = -.62, HIGH = -.1;
  function water(dt, flood){ if (!V.built) return; const [w0, w1, a, b] = V.wat; V.rise += ((flood > 0 ? 1 : 0) - V.rise) * Math.min(1, dt * .12); const y = LOW + (HIGH - LOW) * V.rise, sp = 1 + V.rise * 1.6; a.offset.x -= dt * .012 * sp; b.offset.x -= dt * .05 * sp; b.offset.y = .01 * Math.sin(G.T * .4);
    w0.position.y = w1.position.y = y; for (const f of V.foam) { f.position.y = y; f.material.opacity = .3 * (1 - V.rise); } w0.material.color.setRGB(1 - .12 * V.rise, 1 - .22 * V.rise, 1 - .42 * V.rise);
    const k = Math.max(0, Math.min(1, flood)); for (const q of V.flood) q.visible = k > .01; V.flood[0].material.opacity = .42 * k; V.flood[1].material.opacity = .8 * k; }

  /* ------------------------------------------------------------- roads: all the kerbs first, then the tar, then the lines, so junctions are open */
  function road(root, list, y = -.016){
    const inside = (x, z, me, grow) => list.some((q, i) => i !== me && !q.open && (() => { const s = q.way.near(x, z), c = q.way.at(s); return Math.hypot(c.x - x, c.z - z) < q.half - grow; })());
    list.forEach((q, i) => { root.add(K.strip(q.way, q.half, y + i * .0006, M_TAR(), { uv:4 }));
      if (q.kerb !== false) for (const s of [-1, 1]) if (!q.noKerb || !q.noKerb.includes(s)) { const skip = (x, z) => inside(x, z, i, .1) || (q.skip && q.skip(x, z)); root.add(K.strip(q.way, .075, .045, M_STONE(), { side:s * (q.half + .075), skip, uv:2 })); const f = K.strip(q.way, .035, .012, line('#8f8a7c'), { side:s * (q.half - .02), skip, uv:2 }); f.position.y = -.004; root.add(f); }
      if (q.dash) for (let s = q.from || 1; s < (q.to || q.way.len) - 1; s += 3) { const a = q.way.at(s + .7); if (inside(a.x, a.z, i, -.4) || (q.skipDash && q.skipDash(a.x, a.z))) continue; root.add(K.strip(q.way, .06, y + .014, line('#e8d9a0'), { from:s, to:s + 1.4, uv:2 })); } });
  }
  const zebra = (root, x0, x1, z0, z1, along) => { if (along === 'z') for (let x = x0; x < x1 - .2; x += .9) root.add(K.rect([x, z0, x + .45, z1], .002, line('#e8e4d6'))); else for (let z = z0; z < z1 - .2; z += .95) root.add(K.rect([x0, z, x1, z + .5], .002, line('#e8e4d6'))); };

  // a piece of the valley that a later level changes: the old one goes, the new one takes its name
  function renew(name, parent, make){ const o = V[name]; if (o) { o.traverse(m => { if (m.isInstancedMesh) m.dispose(); else if (m.geometry) m.geometry.dispose(); }); o.removeFromParent(); } const g = V[name] = new THREE.Group(); g.userData.keep = true; g.name = name; parent.add(g); make(g); g.updateMatrixWorld(true); return g; }
  const dropCols = re => { for (const c of [...G.COL.keys()]) if (re.test(c)) G.COL.delete(c); };
  // plant 2's outer fence, with a gap for every gate the level has: until 0.65 the wire went on across the river gate, and the Tarns drove through it
  function secure(lv){ dropCols(/^p2:fence\d/); renew('secG', V.p2, g => { const runs = runsOf(P2.fences[0], lv); chainLink(g, runs, 2.1); colRuns(runs, 'p2:fence'); }); }
  function trackEdge(lv){ dropCols(/^p2:rail\d/); renew('edgeG', V.p2, g => trackRail(g, lv)); }
  // reeds along both banks, but none on the ford's ramps
  function reeds(lv){ const rnd = G.rng(33), list = []; for (let x = -76; x < 34; x += .7) for (const s of [0, 1]) { if (x > -53 && x < -42) continue; const a = banks(x)[s]; if (rnd() < .62) list.push([x + rnd() * .5, a + (s ? -1 : 1) * (.25 + rnd() * .5), rnd() * 6.3, .7 + rnd() * .7]); } renew('reedG', V.root, g => scatter(g, 'site_weeds', lv < 14 ? list : list.filter(q => q[0] < -1.5 || q[0] > 4.9))); }

  /* ------------------------------------------------------------- fences */
  let wire = null, post = null;
  function wireMat(){ if (wire) return wire; const t = G.tex(64, 64, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#a9b0ae'; g.lineWidth = 3.4; for (const k of [-64, 0, 64]) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + 64, 64); g.moveTo(k + 64, 0); g.lineTo(k, 64); g.stroke(); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; wire = new THREE.MeshStandardMaterial({ map:t, transparent:false, alphaTest:.42, side:THREE.DoubleSide, roughness:.6, metalness:.3 }); return wire; }
  // chain-link between posts, 2.1 m high, three strands leaning out on top; runs: [[x0, z0, x1, z1]]
  function chainLink(root, runs, h = 2.1, { strands = true, col = '#5d6b60', name = '' } = {}){
    const posts = [], pos = [], uvs = [], idx = [], rail = [], steel = G.std(col, .6, .3);
    for (const [x0, z0, x1, z1] of runs) { const len = Math.hypot(x1 - x0, z1 - z0); if (len < .05) continue; const n = Math.max(1, Math.round(len / 2.8)), dx = (x1 - x0) / len, dz = (z1 - z0) / len; for (let i = 0; i <= n; i++) posts.push([x0 + dx * len * i / n, z0 + dz * len * i / n]);
      const k = pos.length / 3; for (const [a, b] of [[x0, z0], [x1, z1]]) for (const y of [.06, h]) pos.push(a, y, b); for (const u of [0, len / .16]) for (const v of [0, h / .16]) uvs.push(u, v); idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); rail.push([x0, z0, x1, z1, len, Math.atan2(-dz, dx)]); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, wireMat()); m.castShadow = false; m.receiveShadow = false; m.name = name || 'wire'; root.add(m);
    const pg = new THREE.CylinderGeometry(.045, .045, h + .32, 8), P = new THREE.InstancedMesh(pg, steel, posts.length), o = new THREE.Object3D(); posts.forEach(([x, z], i) => { o.position.set(x, (h + .32) / 2, z); o.updateMatrix(); P.setMatrixAt(i, o.matrix); }); P.castShadow = true; P.computeBoundingSphere(); root.add(P);
    const rg = new THREE.BoxGeometry(1, .035, .035), ys = strands ? [h, h + .12, h + .24] : [h], R = new THREE.InstancedMesh(rg, steel, rail.length * ys.length); let i = 0; for (const [x0, z0, x1, z1, len, ry] of rail) ys.forEach((y, k) => { o.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); o.rotation.set(0, ry, 0); o.scale.set(len, k ? .5 : 1, k ? .5 : 1); o.updateMatrix(); R.setMatrixAt(i++, o.matrix); }); R.castShadow = true; R.computeBoundingSphere(); root.add(R); return m; }
  // the open runs of a box fence: its sides less its gates
  function runsOf(f, lv){ const [x0, z0, x1, z1] = f.box, out = []; for (const s of f.sides) { const along = s === 'N' || s === 'S', at = s === 'N' ? z0 : s === 'S' ? z1 : s === 'W' ? x0 : x1, lo = along ? x0 : z0, hi = along ? x1 : z1, gs = (f.gates || []).filter(q => q.side === s && (q.lv || 13) <= lv).map(q => q.span).sort((a, b) => a[0] - b[0]); let a = lo; for (const [g0, g1] of [...gs, [hi, hi]]) { if (g0 > a + .02) out.push(along ? [a, at, g0, at] : [at, a, at, g0]); a = Math.max(a, g1); } } return out; }
  const colRuns = (runs, id, t = .08) => runs.forEach(([a, b, c, d], i) => G.addCol([Math.min(a, c) - t, Math.min(b, d) - t, Math.max(a, c) + t, Math.max(b, d) + t], `${id}${i}`));
  // the test track's inner rail: white posts and two rails round the ring, open at the crossings
  function trackRail(root, lv){
    const f = P2.fences.find(q => q.id === 'track rail'), way = ringWay(f.box, f.round), gaps = f.gates.filter(q => (q.lv || 13) <= lv), open = (x, z) => gaps.some(q => q.side === 'N' ? Math.abs(z - f.box[1]) < .4 && x > q.span[0] && x < q.span[1] : q.side === 'S' && Math.abs(z - f.box[3]) < .4 && x > q.span[0] && x < q.span[1]);
    const seg = [], posts = []; let run = null; for (let s = 0; s <= way.len + 1e-6; s += .5) { const q = way.at(s), o = open(q.x, q.z); if (o) { if (run) { seg.push(run); run = null; } } else (run ||= []).push([q.x, q.z]); } if (run) seg.push(run);
    const white = G.std('#e4e2d8', .7), o = new THREE.Object3D(), bars = []; let n = 0; for (const r of seg) for (let i = 0; i < r.length; i += 4) { posts.push(r[i]); const b = r[Math.min(r.length - 1, i + 4)]; if (b !== r[i]) bars.push([r[i], b]); if (i + 4 >= r.length - 1) posts.push(r[r.length - 1]); }
    const PM = new THREE.InstancedMesh(new THREE.BoxGeometry(.09, .62, .09), white, posts.length); posts.forEach(([x, z], i) => { o.position.set(x, .31, z); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); o.updateMatrix(); PM.setMatrixAt(i, o.matrix); }); PM.castShadow = true; PM.computeBoundingSphere(); root.add(PM);
    const RM = new THREE.InstancedMesh(new THREE.BoxGeometry(1, .07, .04), white, bars.length * 2); for (const [a, b] of bars) for (const y of [.3, .54]) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); o.position.set((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2); o.rotation.set(0, Math.atan2(-(b[1] - a[1]), b[0] - a[0]), 0); o.scale.set(d + .02, 1, 1); o.updateMatrix(); RM.setMatrixAt(n++, o.matrix); } RM.castShadow = true; RM.computeBoundingSphere(); root.add(RM);
    // solid: long boxes on the straights, short ones round the corners
    let k = 0; for (const r of seg) { let i = 0; while (i < r.length - 1) { let j = i + 1; const str = (a, b) => Math.abs(a[0] - b[0]) < .02 || Math.abs(a[1] - b[1]) < .02; while (j < r.length - 1 && str(r[i], r[j + 1])) j++; if (j === i + 1) j = Math.min(r.length - 1, i + 2); const a = r[i], b = r[j]; G.addCol([Math.min(a[0], b[0]) - .06, Math.min(a[1], b[1]) - .06, Math.max(a[0], b[0]) + .06, Math.max(a[1], b[1]) + .06], `p2:rail${k++}`); i = j; } }
  }
  const arcOf = (cx, cz, r, a0, a1) => new Way(Array.from({ length:36 }, (_, i) => { const a = a0 + (a1 - a0) * i / 35; return [cx + Math.cos(a) * r, cz + Math.sin(a) * r]; }), .01);
  // from Level 15 Ironhill Lane leaves the turning circle to the north-west: the kerbs are open there
  function crossroads(lv){ renew('crossG', V.root, root => { const arc = arcOf, lane = (x, z) => { if (lv < 15) return false; const q = UP15.at(UP15.near(x, z)); return Math.hypot(q.x - x, q.z - z) < 2.84; };
    // Mill Road's west end, wide enough for two heavy lorries; Bridge Road; the turning circle and the stand's strip
    const mill = new Way([[-105, 16.2], [-30, 16.2]], 1), bridge = new Way([[-48, -13.2], [-48, 40.2]], 1), circle = new Way([[-45.4, -13.2 - 3.05], [-42.35, -13.2 - 3.05], [-42.35, -13.2 + 3.05], [-48.45, -13.2 + 3.05], [-48.45, -13.2 - 3.05], [-45.4, -13.2 - 3.05]], 3.04), stand = new Way([[-41.7, -12], [-41.7, 4.4], [-46.4, 11], [-46.4, 14]], 3.9);
    road(root, [{ way:mill, half:2.6, dash:true, skip:(x, z) => x > -51.2 && x < -44.8, skipDash:x => x > -52.4 && x < -43.6 }, { way:bridge, half:2.8, dash:true, from:9, skip:(x, z) => (z > 13.4 && z < 19) || (z < -7.3) || (x > -47 && z > 1.2 && z < 13.6) }, { way:stand, half:1.7, skip:(x, z) => x < -45.1 || z < -8.4 }]);
    root.add(K.patch(Array.from({ length:40 }, (_, i) => [-45.4 + Math.cos(i * Math.PI / 20) * 6.1, -13.2 + Math.sin(i * Math.PI / 20) * 6.1]), -.0145, M_TAR()));
    root.add(K.strip(arc(-45.4, -13.2, 6.18, Math.PI * .72, Math.PI * 2.23), .075, .045, M_STONE(), { uv:2, skip:lane }));
    K.merge(root); }); }
  // many copies of one of the game's own props
  function scatter(root, name, list, yOf){ const p = G.proto(name); if (!p) return; p.updateMatrixWorld(true); const o = new THREE.Object3D(), inv = p.matrixWorld.clone().invert(); p.traverse(m => { if (!m.isMesh) return; const I = new THREE.InstancedMesh(m.geometry, m.material, list.length), rel = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld); list.forEach(([x, z, r = 0, s = 1], i) => { o.position.set(x, -.06 + (yOf ? yOf(x, z) : 0), z); o.rotation.set(0, r, 0); o.scale.setScalar(s); o.updateMatrix(); I.setMatrixAt(i, new THREE.Matrix4().multiplyMatrices(o.matrix, rel)); }); I.castShadow = I.receiveShadow = true; I.computeBoundingSphere(); root.add(I); }); }

  /* ------------------------------------------------------------- the pieces, at the level's stage */
  function build(lv){
    if (V.built) return; V.built = true; const root = V.root = new THREE.Group(); root.userData.dyn = true; root.name = 'valley'; G.world.add(root); const p2 = V.p2 = new THREE.Group(); p2.userData.dyn = true; p2.name = 'plant2'; G.world.add(p2);
    ground(root);
    crossroads(lv); const arc = arcOf;
    root.add(K.patch([[-50.8, 18.8], ...Array.from({ length:12 }, (_, i) => { const a = -Math.PI / 2 + i / 11 * Math.PI / 2; return [-56.8 + Math.cos(a) * 6, 24.8 + Math.sin(a) * 6]; }), [-50.8, 24.8]], -.0142, M_TAR())); root.add(K.strip(arc(-56.8, 24.8, 5.93, -Math.PI / 2, 0), .075, .045, M_STONE(), { uv:2 }));
    zebra(root, -50.4, -45.2, 13.0, 13.55, 'z'); zebra(root, -50.4, -45.2, 18.9, 19.45, 'z');
    root.add(K.rect([-45.3, 4, -39.0, 12.9], -.03, M_GRAVEL())); root.add(K.rect([-44.55, -7, -39.05, 4], -.03, M_GRAVEL())); root.add(K.rect([-39.4, -4.2, -38.4, .2], -.028, M_GRAVEL())); root.add(K.rect([-39.4, 9.2, -38.4, 11.8], -.028, M_GRAVEL()));
    const sf = W.fences[0], sr = runsOf(sf, 13); chainLink(root, sr, 1.9, { strands:false }); colRuns(sr, 'standFence');
    for (const [x, z] of [[-44.6, 2.4], [-44.6, 12.4], [-43.6, -7], [-39.8, -7]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(.24, 2.2, .24), G.std('#e6e6e0', .7)); m.position.set(x, 1.1, z); m.castShadow = true; root.add(m); G.addCol([x - .14, z - .14, x + .14, z + .14], `standPost${x}${z}`); }
    // the bridge
    if (G.A.bridge_hd) { const b = G.A.bridge_hd.scene.clone(true); b.position.set(-47.5, 0, 50); root.add(b); V.bridge = b; G.shadows(b); }
    G.addCol([-52, 39.8, -51.7, 60.2], 'p2:parW'); G.addCol([-43.3, 39.8, -43, 60.2], 'p2:parE');
    // the banks are no place to walk: a line along the water, open where the bridge and its road are
    for (let x = -72; x < 12; x += 4) { const a = banks(x + 2); if (x + 4 <= -52 || x >= -43) { G.addCol([x, a[0] - .4, x + 4, a[0] + 3], `p2:bankN${x}`); G.addCol([x, a[1] - 3, x + 4, a[1] + .2], `p2:bankS${x}`); } }
    // the crossroads sign, telling a stranger which works is which
    { const b = by(W.solids, 'crossroads sign').box, cx = (b[0] + b[2]) / 2, cz = (b[1] + b[3]) / 2, g = new THREE.Group(); for (const z of [b[1] + .1, b[3] - .1]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.045, .045, 2.6, 8), G.std('#3c4248', .5, .5)); m.position.set(cx, 1.3, z); m.castShadow = true; g.add(m); }
      const face = G.board(G.textTex([['PLANT 1  →', 60, 54], ['↓  PLANT 2, HEAVY WORKS', 60, 118], ['MILL ROAD', 40, 170, 600]], 1024, 200, { bg:'#2b4a3a', fg:'#f0e8cf' }), 3.0, .6); face.rotation.y = Math.PI * .25; face.position.set(cx - .3, 2.1, cz); g.add(face); root.add(g); G.addCol(b, 'xSign'); }
    reeds(lv);
    scatter(root, 'env_tree_round', [[-60, 5, 1, 1.2], [-56, 27.6, 2, 1.1], [-66, 33, 0, 1.3], [-34, 27, 3, 1.25], [-22, 34.4, 1, 1.15], [-62, -9, 4, 1.2], [-61, 24, 2, 1], [-78, 66, 1, 1.4], [-76, 84, 2, 1.2], [-79, 101, 0, 1.3], [-77, 121, 3, 1.2], [18, 78, 1, 1.3], [19, 108, 2, 1.2], [16, 126, 0, 1.2]]);
    scatter(root, 'env_tree_pine', [[-64, 9, 0, 1.1], [-57.6, -3, 2, 1], [-28, 36, 1, 1.05], [-70, 26, 3, 1.15], [-80, 74, 0, 1.2], [-82, 112, 2, 1.3], [21, 92, 1, 1.2], [23, 118, 4, 1.1], [-46, 139, 1, 1.2], [-20, 140, 2, 1.3], [-66, 138, 0, 1.2]]);
    plant2(p2, lv);
    V.merged = [K.merge(root, m => m.userData.keep), K.merge(p2, m => m.userData.keep)];
  }
  function wcRow(x, z, ry, i){ const p2 = V.p2; const m = G.wcModel(); m.position.set(x, 0, z); m.rotation.y = ry; m.userData.keep = true; p2.add(m); G.hdApply(m); const s = ry ? 1 : -1, b = ry ? [x, z - 1.31, x + 1.08, z + 1.29] : [x - 1.08, z - 1.29, x, z + 1.31]; G.addCol(b, `p2:wc${i}`); const tz = z - s * 1.49; G.addCol([x + s * .55 - .31, tz - .2, x + s * .55 + .31, tz + .2], `p2:sink${i}`);
      const front = [[x + s * 1.5, z - s * .61], [x + s * 1.5, z + s * .61]], inn = [[x + s * .45, z - s * .61], [x + s * .45, z + s * .61]]; V.wc.push({ m, doors:[G.wcHinge(m, 0), G.wcHinge(m, 1)], front, inn, open:[0, 0], by:[null, null], tap:i === 3 ? [-37.35, 62.75] : [x + s * .55, z - s * 2.12], tapAt:[x + s * .55, tz], tapBy:null, guard:i === 3 }); }
  function walls(h){ const [x0, z0, x1, z1] = h.box, t = h.wall || .24; for (const s of 'NESW') { const along = s === 'N' || s === 'S', lo = along ? x0 : z0, hi = along ? x1 : z1, ds = h.doors.filter(d => d[0] === s).map(d => [d[1], d[2]]).sort((a, b) => a[0] - b[0]); let a = lo, n = 0; for (const [d0, d1] of [...ds, [hi, hi]]) { if (d0 > a + .02) { const b = along ? [a, s === 'N' ? z0 : z1 - t, d0, s === 'N' ? z0 + t : z1] : [s === 'W' ? x0 : x1 - t, a, s === 'W' ? x0 + t : x1, d0]; G.addCol(b, `p2:${h.id}${s}${n++}`); } a = d1; } } }
  function plant2(p2, lv){
    p2.add(K.rect([-72, 62, 12, 132], -.045, M_GRAVEL())); const ring = ringWay(RING, RING_R), rh = P2.ring.half;
    // the test track, the gate road, the reception yard round the chimney
    p2.add(K.strip(ring, rh, -.02, M_TAR()));
    for (const s of [-1, 1]) p2.add(K.strip(ring, .08, .03, M_STONE(), { side:s * (rh + .08), uv:2, skip:(x, z) => (z < 74.95 && z > 69.9 && x > -52.6 && x < -42.7) || (s === 1 ? false : false) || (z > 74.9 && z < 75.3 && x > -57.2 && x < -42.9) || (z > 125.6 && z < 126.2 && x > -53.9 && x < -48.1) || (z < 70.1 && x > -71 && x < -17) }));
    for (let s = 2; s < ring.len - 2; s += 3) if (![0, 1.3].some(d => { const q = ring.at(s + d); return q.z < 75.2 && ((q.x > 1.6 && q.x < 4.4) || (q.x > -45.4 && q.x < -42.4)); })) p2.add(K.strip(ring, .055, -.006, line('#efe9d4'), { from:s, to:s + 1.3 }));
    p2.add(K.rect([-52.4, 59.6, -44.6, 72], -.018, M_TAR())); p2.add(K.rect([-53.8, 74.6, -45, 87], -.0175, M_TAR())); p2.add(K.patch([[-57, 78], [-45, 78], [-45, 86], [-47, 90], [-50, 91.6], [-53.4, 91.2], [-56.6, 88]], -.017, M_TAR()));
    p2.add(K.rect([-44.4, 59.6, -42.9, 70.2], .0, M_CONC())); for (let z = 61; z < 69; z += 3) p2.add(K.rect([-48.16, z, -48.04, z + 1.4], -.004, line('#efe9d4')));
    // concrete lanes: aisle A, aisle B, the forklift's way between them
    for (const b of [[-65, 87.6, -57, 93.4], [-45, 87.8, 4.6, 93.4], [-64.6, 104.8, 4.6, 110.6], [-41, 86.6, -36.6, 105], [-43, 86.6, -28.6, 88]]) p2.add(K.rect(b, -.024, M_CONC()));
    for (const [z, x0, x1] of [[89.7, -45, -20], [91.3, -45, -20], [106.6, -57, -27], [108.2, -57, -27]]) p2.add(K.rect([x0, z - .05, x1, z + .05], -.012, line('#e3b23c')));
    zebra(p2, -44.8, -43, 70.2, 74.9, 'x'); zebra(p2, 2.2, 3.8, 70.2, 74.9, 'x');
    p2.add(K.rect([-70.6, 63, -58, 68.8], -.03, M_BANK()));
    for (const q of P2.park) if (/^handover/.test(q.id)) { const [x0, z0, x1, z1] = q.box; for (const b of [[x0 - .35, z0, x0 - .25, z1], [x1 + .25, z0, x1 + .35, z1], [x0 - .35, z0, x1 + .35, z0 + .1]]) p2.add(K.rect(b, -.01, line('#efe9d4'))); }
    // the fence that closes the whole works, the kiln grounds not yet open, the track's rail
    secure(lv);
    for (const f of P2.fences) if (f.lv === 13 && (f.until || 99) > lv && /kiln/.test(f.id)) {   /* the east ground gets its own fence in Level 14, see grow(): made here as well, one of the two lay on under Level 15's halls (0.66) */  const g = new THREE.Group(); g.userData.keep = true; g.name = f.id; p2.add(g); g.add(K.rect(f.box, -.02, M_KILN())); const r = runsOf(f, 13); chainLink(g, r, 1.7, { strands:false, col:'#7a5a44' }); colRuns(r, `p2:${/south/.test(f.id) ? 'kilnS' : 'kiln'}`); kilnRuins(g, f.box); (V.kilns ||= {})[f.id] = g; }
    trackEdge(lv);
    for (const [x, z] of [[-53.35, 62], [-44.45, 62], [-42.65, 62]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(.34, 2.6, .34), G.std('#8f4c39', .9)); m.position.set(x, 1.3, z); m.castShadow = true; p2.add(m); const c = new THREE.Mesh(new THREE.BoxGeometry(.44, .12, .44), G.std('#c9c1ae', .9)); c.position.set(x, 2.66, z); p2.add(c); G.addCol([x - .2, z - .2, x + .2, z + .2], `p2:gp${x}`); }
    { const s = G.board(G.textTex([['ASHFORD HEAVY WORKS', 76, 74], ['PLANT 2 · ALL VISITORS SIGN AT THE GUARD HUT', 36, 142, 600]], 1024, 190, { bg:'#2b4a3a', fg:'#f0e8cf' }), 5.4, 1.0), g = new THREE.Group(); g.add(s); for (const x of [-2.4, 2.4]) { const m = new THREE.Mesh(new THREE.BoxGeometry(.1, 2.6, .1), G.std('#3c4248', .5, .5)); m.position.set(x, -.75, -.06); m.castShadow = true; g.add(m); } const bk = new THREE.Mesh(new THREE.BoxGeometry(5.5, 1.08, .05), G.std('#26352c', .8)); bk.position.z = -.04; bk.castShadow = true; g.add(bk); g.position.set(-57.6, 2.05, 61.2); p2.add(g); G.addCol([-60.3, 61.05, -54.9, 61.35], 'p2:sign'); }
    // the buildings and machines
    const put = (name, key) => { const a = G.A[name]; if (!a) return null; const m = a.scene.clone(true); m.position.set(-44, 0, 90); m.userData.keep = true; p2.add(m); G.shadows(m); G.hdApply(m); m.updateMatrixWorld(true); return G.M[key] = m; };
    put('p2north_hd', 'p2n'); put('p2halls_hd', 'p2h'); put('p2mach_hd', 'p2m');
    const fade = (m, names, id, grow = 0) => { const h = by(P2.halls, id).box; if (m) G.fadeGroup(m, names, [h[0], h[1] - 1.5 - grow, h[2], h[3] + .1]); };
    fade(G.M.p2n, ['lo_roof', 'lo_south'], 'Low bay'); fade(G.M.p2n, ['me_roof', 'me_south'], 'Mess and first aid'); fade(G.M.p2n, ['dr_roof', 'dr_south'], 'Drawing office'); fade(G.M.p2h, ['el_roof', 'el_south'], 'Engine line', 1); fade(G.M.p2h, ['tc_roof', 'tc_south', 'tc_door'], 'Engine test cell', 1); fade(G.M.p2h, ['hp_roof', 'hp_south'], 'Heavy press', 1.5); fade(G.M.p2h, ['vh_roof', 'vh_south', 'vh_doorL', 'vh_doorR', 'vh_hoist'], 'Vehicle hall', 1.5);
    // walls: every hall's four sides less its doors
    for (const h of P2.halls) if ((h.lv || 13) <= lv) walls(h);
    for (const q of P2.solids) if ((q.lv || 13) <= lv && !['bay', 'mess', 'wc'].includes(q.k) && !/tested engines|sandbag|Big Tom/.test(q.id)) G.addCol(q.box, `p2:${q.id}`);   /* the tank hall's crane is solid from the day she drives in, see craneIn() */
    G.addCol([-49.35, 111.25, -46.75, 113.15], 'p2:tested engines');
    for (const x of [-26, -22.4, -18.8]) for (const z of [80.2, 83.5]) G.addCol([x - .7, z - .4, x + .7, z + .4], `p2:tbl${x}${z}`);   // the tables; the chairs are sat on
    G.addCol([-28.16, 78.95, -27.48, 82.45], 'p2:counter'); G.addCol([-13.9 - .3, 80.7, -12.6, 81.8], 'p2:board1'); G.addCol([-14.2, 83.1, -12.6, 84.2], 'p2:board2'); G.addCol([-9.7, 81, -8.3, 81.75], 'p2:samDesk'); G.addCol([-8.15, 84.2, -7.84, 85.6], 'p2:files');
    G.addCol([-53.95, 94.2, -50.6, 94.8], 'p2:elBench'); G.addCol([-33.4, 86, -32.6, 86.35], 'p2:fire'); G.addCol([-53.8, 115.8, -53.3, 116.6], 'p2:trolA'); G.addCol([-48.7, 114.9, -48.2, 115.7], 'p2:trolB');
    { const t = G.A.site ? G.proto('site_transformer') : null, b = box13('transformer, plant 2'), g = new THREE.Group(); const plinth = new THREE.Mesh(new THREE.BoxGeometry(b[2] - b[0], .14, b[3] - b[1]), G.std('#a59f92', .95)); plinth.position.set((b[0] + b[2]) / 2, .05, (b[1] + b[3]) / 2); g.add(plinth); transformer(g, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2); p2.add(g); }
    // four rows of WCs with their taps, the works' own block
    V.wc = []; [[-28.42, 84.9, 0], [-43.48, 96.3, Math.PI], [-46.48, 113.3, Math.PI], [-38.78, 64.1, Math.PI]].forEach(([x, z, ry], i) => wcRow(x, z, ry, i));
  }
  // a pad-mounted transformer: tank, cooling fins, three bushings, a lamp
  function transformer(g, x, z){ const grey = G.std('#7b8a84', .6, .3), dark = G.std('#3a3f42', .5, .5), add = (geo, mat, a, b, c, ry = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(a, b, c); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; g.add(m); return m; };
    add(new THREE.BoxGeometry(1.7, 1.35, 1.1), grey, x, .82, z); add(new THREE.BoxGeometry(1.8, .1, 1.2), dark, x, 1.54, z); for (let k = 0; k < 9; k++) for (const s of [-1, 1]) add(new THREE.BoxGeometry(.05, 1.05, .34), grey, x - .72 + k * .18, .8, z + s * .72); for (const k of [-.5, 0, .5]) { add(new THREE.CylinderGeometry(.06, .1, .5, 10), G.std('#8a5a42', .5), x + k, 1.84, z); add(new THREE.CylinderGeometry(.14, .14, .04, 12), G.std('#8a5a42', .5), x + k, 1.8, z); }
    add(new THREE.CylinderGeometry(.2, .2, 1.3, 14), grey, x, 1.9, z - .42).rotation.z = Math.PI / 2; const h = .95; for (const [a, b, w, d] of [[x, z - 1.7, 3.4, .06], [x, z + 1.7, 3.4, .06], [x - 1.7, z, .06, 3.4], [x + 1.7, z, .06, 3.4]]) for (const y of [.3, .62, h]) add(new THREE.BoxGeometry(w, .05, d), G.std('#e3b23c', .7), a, y, b);
    const s = G.board(G.textTex([['DANGER', 54, 40], ['11,000 V', 34, 84, 500]], 256, 110, { bg:'#f2c230', fg:'#1b1408' }), .7, .3); s.position.set(x, .8, z + 1.75); g.add(s); }
  // what the brickworks left: low walls, a kiln's ring, heaps of brick; cleared at Levels 14 and 15
  function kilnRuins(g, [x0, z0, x1, z1]){ const r = G.rng(Math.round(x1 * 10 + 900)), br = [G.std('#8f4c39', .95), G.std('#7f4333', .95), G.std('#96523d', .95)], w = x1 - x0, d = z1 - z0; const add = (a, y, c, sx, sy, sz, ry, m) => { const q = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), m); q.position.set(a, y, c); q.rotation.y = ry; q.castShadow = q.receiveShadow = true; g.add(q); };
    const rings = w > 20 ? [[x0 + w * .3, z0 + d * .32, 4], [x0 + w * .68, z0 + d * .66, 4.6]] : [[x0 + w * .5, z0 + d * .5, 3.2]]; for (const [cx, cz, R] of rings) for (let k = 0; k < 26; k++) { const a = k / 26 * Math.PI * 2; if (r() < .22) continue; const h = .35 + r() * 1.1; add(cx + Math.cos(a) * R, h / 2, cz + Math.sin(a) * R, .4, h, R * .25, -a, br[k % 3]); }
    for (let k = 0; k < w * d / 9; k++) { const cx = x0 + 1 + r() * (w - 2), cz = z0 + 1 + r() * (d - 2); for (let q = 0; q < 3; q++) add(cx + r() * .9, .05 + r() * .06, cz + r() * .9, .24, .11, .12, r() * 3, br[q]); }
    scatter(g, 'site_weeds', Array.from({ length:Math.round(w * d / 12) }, () => [x0 + 1 + r() * (w - 2), z0 + 1 + r() * (d - 2), r() * 6, .7 + r() * .8])); }
  // every place somebody stands at Level 13, for the tests: [name, site, [x, z]]
  /* ------------------------------------------------------------- Level 14: the kiln ground cleared, three halls more, the ford */
  const FX = 1.7, FLOAT = LOW - .42, RUN = 4.4, ease = k => k * k * (3 - 2 * k);
  const edge = () => banks(FX), fordY = z => { const [zn, zs] = edge(), d = z > (zn + zs) / 2 ? zs - z : z - zn; return d <= 0 ? 0 : Math.max(FLOAT, -.01 - d / RUN * 1.25 * ease(Math.min(1, d / 1.2))); }, fordWet = z => fordY(z) <= FLOAT + .02;
  function grow(lv){ if (lv < 14 || V.g14 || !V.built) return; const p2 = V.p2, g = V.g14 = new THREE.Group(); g.userData.dyn = true; g.name = 'plant2-14'; p2.add(g); secure(14); reeds(14); const gone = 'kiln ground, not open yet', k = (V.kilns || {})[gone]; if (k) { k.removeFromParent(); delete V.kilns[gone]; } for (const c of [...G.COL.keys()]) if (/^p2:kiln(?!S)/.test(c)) G.COL.delete(c);
    const ek = P2.fences.find(q => q.id === 'east kiln ground, not open yet'), e = new THREE.Group(); e.userData.keep = true; e.name = ek.id; p2.add(e); e.add(K.rect(ek.box, -.02, M_KILN())); const er = runsOf(ek, 14); chainLink(e, er, 1.7, { strands:false, col:'#7a5a44' }); colRuns(er, 'p2:kilnE'); kilnRuins(e, ek.box); K.merge(e); (V.kilns ||= {})[ek.id] = e;   // a batch of its own: Level 15 clears it away
    g.add(K.rect([-26, 93.2, 4.6, 105], -.03, M_GRAVEL())); for (const b of [[-22.8, 93, -18.4, 94.4], [-17.2, 104, -14.2, 105], [-6.2, 93, -3.2, 94.4], [-4.4, 104, .6, 105]]) g.add(K.rect(b, -.022, M_CONC())); for (const [z, x0, x1] of [[89.7, -20, 3.6], [91.3, -20, 3.6], [106.6, -27, 1.6], [108.2, -27, 1.6]]) g.add(K.rect([x0, z - .05, x1, z + .05], -.011, line('#e3b23c')));
    const put = (name, key) => { const a = G.A[name]; if (!a) return null; const m = a.scene.clone(true); m.position.set(-44, 0, 90); m.userData.keep = true; p2.add(m); G.shadows(m); G.hdApply(m); m.updateMatrixWorld(true); return G.M[key] = m; }; put('p14halls_hd', 'p14h'); put('p14mach_hd', 'p14m'); const h = G.M.p14h, fade = (names, id, grow2) => { const b = by(P2.halls, id).box; if (h) G.fadeGroup(h, names, [b[0], b[1] - 1.5 - grow2, b[2], b[3] + .1]); }; fade(['pm_roof', 'pm_south'], 'Plate mill', 1.5); fade(['rw_roof', 'rw_south', 'rw_doorL', 'rw_doorR'], 'Robot weld cell', 1.5); fade(['bh_roof', 'bh_south'], 'Battery house', 0);
    for (const [n, t] of [['pm_sign', 'PLATE MILL'], ['rw_sign', 'ROBOT WELD CELL'], ['bh_sign', 'BATTERIES']]) { const o = h && h.getObjectByName(n); if (!o) continue; const q = o.getWorldPosition(new THREE.Vector3()), s = G.board(G.textTex([[t, 34, 40]], 512, 60, { bg:'#1f3d5a', fg:'#f1e8d2', border:'#c9a24a', bw:5 }), n === 'bh_sign' ? 1.7 : 2.8, .33); s.position.set(q.x, q.y, q.z + .04); s.userData.keep = true; p2.add(s); const F = G.M.fade.find(f => f.nodes.some(m => m && m.name === n.replace('_sign', '_south'))); if (F) F.nodes.push(s); }
    for (const q of P2.halls) if (q.lv === 14) walls(q); for (const q of P2.solids) if (q.lv === 14 && !['mess', 'wc'].includes(q.k)) G.addCol(q.box, `p2:${q.id}`); wcRow(-11.98, 96.3, Math.PI, 4);
    if (V.table14) V.table14(); ford(g); K.merge(g); }
  // concrete ramps on both banks, red posts, the river gate, the path home, plates of ice
  function ford(g){ const [zn, zs] = edge(), ramp = (z0, z1, w) => { const pos = [], uv = [], idx = [], n = 18; for (let i = 0; i <= n; i++) { const z = z0 + (z1 - z0) * i / n, y = fordRaw(z) + .012; for (const s of [-1, 1]) { pos.push(FX + s * w, y, z); uv.push((s + 1) * w / 3, z / 3); } } for (let i = 0; i < n; i++) { const a = i * 2; if (z1 > z0) idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); else idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); q.setIndex(idx); q.computeVertexNormals(); const m = new THREE.Mesh(q, M_CONC()); m.receiveShadow = true; g.add(m); for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const a = z0 + (z1 - z0) * i / n, b = z0 + (z1 - z0) * (i + 1) / n, k = new THREE.Mesh(new THREE.BoxGeometry(.16, .16, Math.abs(b - a) + .02), M_STONE()); k.position.set(FX + s * w, fordRaw((a + b) / 2) + .06, (a + b) / 2); k.rotation.x = Math.atan2(fordRaw(a) - fordRaw(b), b - a); k.castShadow = true; g.add(k); } };
    ramp(zs + .1, zs - RUN - 1.2, 2.45); ramp(zn - .1, zn + RUN + 1.2, 2.45); g.add(K.rect([FX - 2.5, zs, FX + 2.5, 70.2], -.012, M_CONC()));
    const path = new Way([[FX, zn + .3], [FX, 34.2, 3.8], [-46.4, 34.2, 3.8], [-46.4, 39]], 3.8); g.add(K.strip(path, 1.95, -.026, M_GRAVEL(), { uv:3 }));
    const red = G.std('#c23b2a', .6), wh = G.std('#e9e6da', .7); for (const s of [-1, 1]) for (const z of [zs + .5, zs - 2.6, zn - .5, zn + 2.6]) { const y = Math.max(-1.7, z > zn && z < zs ? -1.4 : 0), p = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, 1.5 - y, 10), red); p.position.set(FX + s * 2.95, y + (1.5 - y) / 2, z); p.castShadow = true; g.add(p); const c = new THREE.Mesh(new THREE.CylinderGeometry(.075, .075, .22, 10), wh); c.position.set(FX + s * 2.95, 1.2, z); g.add(c); }
    // the river gate: two mesh leaves across the way down, shut unless a Tarn is going through; nobody walks past it either way
    V.gateL = [-1, 1].map(s => { const q = new THREE.Group(); q.userData.keep = true; q.position.set(FX + s * 2.9, 0, 62); const y = G.std('#d9a31f', .6); for (const [w, h, x, yy] of [[2.86, .07, 1.43, .16], [2.86, .07, 1.43, 1.0], [2.86, .07, 1.43, 1.84], [.07, 1.75, .04, 1.0], [.07, 1.75, 2.82, 1.0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, .06), y); b.position.set(-s * x, yy, 0); b.castShadow = true; q.add(b); } for (let i = 1; i < 14; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(.018, 1.7, .018), G.std('#5b6064', .5, .5)); b.position.set(-s * i * .2, 1.0, 0); q.add(b); } g.add(q); return q; }); G.addCol([FX - 2.95, 61.9, FX + 2.95, 62.1], 'p2:riverGate');
    const sg = G.board(G.textTex([['FORD', 60, 40], ['TEST VEHICLES ONLY', 30, 88, 600]], 420, 116, { bg:'#c23b2a', fg:'#fff6e0' }), 1.5, .42); sg.position.set(-2.1, 1.55, 62.25); g.add(sg); const sp = new THREE.Mesh(new THREE.BoxGeometry(.07, 1.6, .05), G.std('#3c4248', .5, .5)); sp.position.set(-2.1, .8, 62.2); g.add(sp); G.addCol([-2.8, 62.1, -1.4, 62.35], 'p2:fordSign');
    // ice: thin plates that drift apart when a Tarn comes through
    // frosted, cracked, a hand thick; four shapes, each drawn once for all its pieces, and none lying on another
    const r = G.rng(14), ft = G.tex(256, 256, (g, w, h) => { const q = G.rng(5); g.fillStyle = '#d9e8ed'; g.fillRect(0, 0, w, h); G.blotches(g, w, h, 26, 'rgba(255,255,255,A)', q, 18, 60, true); G.blotches(g, w, h, 16, 'rgba(120,164,180,A)', q, 10, 40, true); g.lineCap = 'round'; for (let i = 0; i < 9; i++) { let x = q() * w, y = q() * h, a = q() * 6.283; g.strokeStyle = `rgba(250,254,255,${(.35 + q() * .4).toFixed(2)})`; g.lineWidth = .8 + q() * 1.4; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 7; k++) { a += (q() - .5) * .9; x += Math.cos(a) * 16; y += Math.sin(a) * 16; g.lineTo(x, y); } g.stroke(); } }); ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(.42, .42);
    const im = new THREE.MeshStandardMaterial({ map:ft, vertexColors:true, roughness:.42, transparent:true, opacity:.93 }), shapes = [0, 1, 2, 3].map(() => { const n = 9 + Math.floor(r() * 4), sh = new THREE.Shape(), lx = .8 + r() * .5, b = r() * .5, P = []; for (let k = 0; k < n; k++) { const a = (k + r() * .7) / n * 6.283, d = .8 + r() * .28; P.push([Math.cos(a) * d * lx, Math.sin(a) * d / lx + b * .1]); } P.forEach((q, k) => (k ? sh.lineTo(...q) : sh.moveTo(...q))); const g = new THREE.ExtrudeGeometry(sh, { depth:.07, bevelEnabled:true, bevelThickness:.02, bevelSize:.03, bevelSegments:1, steps:1 }); g.rotateX(-Math.PI / 2); const N = g.attributes.normal, C = new Float32Array(N.count * 3); for (let k = 0; k < N.count; k++) { const u = N.getY(k), c = u > .9 ? [1, 1, 1] : [.5, .68, .76]; C.set(c, k * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); return g; });
    const list = []; for (let i = 0, t = 0; i < 22 && t < 400; t++) { const s = .4 + r() * .75, x = FX - 9.4 + r() * 18.8, z = i % 2 ? zs - 1.4 - r() * 6.4 : zn + 1.4 + r() * 6.4; if (list.some(q => Math.hypot(q.x - x, q.z - z) < (q.s + s) * 1.25)) continue; list.push({ x, z, s, rot:r() * 6.283, k:i % 4 }); i++; }
    const ice = V.ice = new THREE.Group(), O = new THREE.Object3D(); ice.userData.keep = true; ice.userData.list = list; const sets = shapes.map((g, k) => { const m = new THREE.InstancedMesh(g, im, list.filter(q => q.k === k).length); m.boundingSphere = new THREE.Sphere(new THREE.Vector3(FX, 0, (zn + zs) / 2), 16); m.receiveShadow = true; ice.add(m); return m; }); ice.userData.lay = () => { const n = [0, 0, 0, 0]; for (const q of list) { O.position.set(q.x, 0, q.z); O.rotation.set(0, q.rot, 0); O.scale.set(q.s, 1, q.s); O.updateMatrix(); sets[q.k].setMatrixAt(n[q.k]++, O.matrix); } for (const m of sets) m.instanceMatrix.needsUpdate = true; }; ice.userData.lay(); ice.position.y = LOW + .005; g.add(ice); }
  const fordRaw = z => { const [zn, zs] = edge(), d = z > (zn + zs) / 2 ? zs - z : z - zn; return d <= 0 ? 0 : -.01 - d / RUN * 1.25 * ease(Math.min(1, d / 1.2)); };
  const riverGate = k => { if (V.gateL) { V.gateL[0].rotation.y = -1.45 * k; V.gateL[1].rotation.y = 1.45 * k; } }, waterY = () => V.wat ? V.wat[0].position.y : LOW;
  function iceAway(x, z, dt){ if (!V.ice) return; let moved = false; for (const q of V.ice.userData.list) { const dx = q.x - x, dz = q.z - z, d = Math.hypot(dx, dz), R = 2.6 + q.s; if (d < R) { const k = (R - d) * dt * 1.8 / (d || 1); q.x += (dx || .1) * k; q.z += dz * k * .4; q.rot += dt * .3; moved = true; } } if (moved) V.ice.userData.lay(); }
  const spots = () => [...P2.spots.map(q => [q.n, 'p2', q.at, q.lv]), ...W.spots.map(q => [q.n, 'west', q.at, q.lv])].filter(q => !(q[3] > 13));
  Object.assign(V, { build, grow, crossroads, secure, trackEdge, reeds, wcRow, walls, flat, fordY, fordWet, waterY, riverGate, iceAway, spots, water, banks, runsOf, chainLink, colRuns, scatter, zebra, road, mats:{ M_TAR, M_GRAVEL, M_CONC, M_GRASS, M_BANK, M_KILN } });
  return V;
}
