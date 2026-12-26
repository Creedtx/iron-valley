// Build 0.66: what the valley gains at Level 15 (maps approved 22 Dec 2026: plans/level15_plan.png, plans/level15_ironhill.png).
// Ironhill Lane over the railway, the proving ground on the hill with its mud, ditch and slope, the siding with its loading ramp, the
// power station east of plant 2, and plant 2's last four halls. Everything stands where game/act4_layout.js has it. The rules are in
// level15.js; here is only the ground, what stands on it, and how high it is.
import LAY from './act4_layout.js';
import { Way, ringWay } from './sitekit.js';

export const HILL = LAY.sites.ironhill, PS = LAY.sites.power, P2 = LAY.sites.plant2;
const by = (L, id) => L.find(q => q.id === id), sm = k => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); };
export const spotH = n => (HILL.spots.find(q => q.n === n) || PS.spots.find(q => q.n === n)).at;
export const boxH = id => (by(HILL.solids, id) || by(HILL.park, id) || by(HILL.grounds, id) || by(HILL.fences, id) || by(PS.solids, id) || by(PS.halls, id) || by(PS.fences, id)).box;
export const RAIL_Z = -24, SIDE_Z = -28.2, CROSS = [-61.85, -26.8, -55.35, -21.2];   // the main line, the tanks' siding, the level crossing between its gates
// the course runs the other way round from plant 2's track: east along the south side (mud), north, west along the hill (ditch, slope), south
const R = HILL.ring.box, RR = HILL.ring.r;
export const COURSE = new Way([[-56, -56], [-56, R[3]], [R[2], R[3]], [R[2], R[1]], [R[0], R[1]], [R[0], -56]], RR), COURSE_HALF = HILL.ring.half;
const LL = HILL.lanes[0].pts; export const LANE_UP = LL.slice(0, 7), LANE_DOWN = LL.slice(6);
// where the owner may walk once the hill is ours: the lane, the crossing, the proving ground; and the power station's yard
export const OPEN15 = [[-62.4, -40, -44.5, -13], [-81.7, -83.7, 15.7, -31.2], [-54, -31.6, -47, -29.6], [11.4, 63.3, 37.7, 87.7]];

/* ------------------------------------------------------------- how high the ground is */
const MUD = boxH('mud'), DITCH = boxH('ditch'), TOP = 2.15;
export const hillY = (x, z) => TOP * sm((1 - Math.hypot((x + 34) / 19, (z + 72.5) / 11.8)) * 1.25);
const ditchK = (x, z) => sm((x - DITCH[0]) / 1.25) * sm((DITCH[2] - x) / 1.25) * sm((z + 75.9) / .8) * sm((-68.1 - z) / .8);
const mudK = (x, z) => sm((x - MUD[0]) / 2) * sm((MUD[2] - x) / 2) * sm((z - MUD[1] + .3) / 1) * sm((MUD[3] + .3 - z) / 1);
const wave = (x, z) => Math.sin(x * 1.7 + z * .6) * .5 + Math.sin(x * .8 - z * 2.1) * .3 + Math.sin(x * 3.1 + z * 2.7) * .2;
export const WET = { k:0 };                               // 0 dry, 1 Thursday's downpour: the mud is deep
const hump = (x, z) => x > -62.2 && x < -55 ? .19 * sm((3.4 - Math.abs(z - RAIL_Z)) / 1.9) : 0;   // the road's ramp over the rails
export const groundY = (x, z) => { if (z > -20) return 0; if (z > -30) return hump(x, z); return hillY(x, z) - .95 * ditchK(x, z) + mudK(x, z) * (wave(x, z) * .05 - .05 - .09 * WET.k); };
export const inMud = (x, z) => mudK(x, z) > .4, inDitch = (x, z) => ditchK(x, z) > .3;
export const sideZ = x => { const t = Math.max(0, Math.min(1, (x - 9) / 15)); return SIDE_Z + (RAIL_Z - SIDE_Z) * t * t * (3 - 2 * t); };   // the siding's curve into the main line

export function growHill(G, K, V){
  const { THREE } = G, M = V.mats, root = V.root, line = c => G.paintMat(c), std = G.std;
  // a strip along a way that lies on the ground whatever its height
  function drape(way, half, dy, mat, { from = 0, to = way.len, uv = 4, side = 0, n = 6, step = .6 } = {}){ const pos = [], uvs = [], idx = [], N = Math.max(1, Math.ceil((to - from) / step)); for (let i = 0; i <= N; i++) { const q = way.at(from + (to - from) * i / N), nx = Math.sin(q.yaw), nz = Math.cos(q.yaw); for (let j = 0; j <= n; j++) { const h = side + half * (j / n * 2 - 1), x = q.x + nx * h, z = q.z + nz * h; pos.push(x, groundY(x, z) + dy, z); uvs.push(x / uv, -z / uv); } }
    for (let i = 0; i < N; i++) for (let j = 0; j < n; j++) { const a = i * (n + 1) + j, b = a + n + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); } return mesh(pos, uvs, idx, mat); }
  function mesh(pos, uvs, idx, mat){ const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m; }
  const grid = (xs, zs, y, mat, uv = 4) => { const pos = [], uvs = [], idx = [], n = zs.length; for (const x of xs) for (const z of zs) { pos.push(x, y(x, z), z); uvs.push(x / uv, -z / uv); } for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < n - 1; j++) { const a = i * n + j, b = a + n; idx.push(a, a + 1, b, a + 1, b + 1, b); } return mesh(pos, uvs, idx, mat); };
  const range = (a, b, d) => { const o = []; for (let v = a; v < b - 1e-6; v += d) o.push(+v.toFixed(3)); o.push(b); return o; };
  const add = (g, w, h, d, m, x, y, z, ry = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.rotation.y = ry; b.castShadow = b.receiveShadow = true; g.add(b); return b; };

  /* ------------------------------------------------------------- the hill, the course */
  function ground(g){
    const xs = [...range(-83, -5, 1), ...range(-4.4, 2.8, .4), ...range(3, 17, 1)], zs = [...range(-86, -77, 1), ...range(-76.5, -67.5, .4), ...range(-67, -30, 1)];
    g.add(grid(xs, zs, (x, z) => groundY(x, z) - .08, M.M_GRASS()));
    const dirt = V.flat('course', 'dirt', '#a98a63'), chalk = line('#dcd6c2'); g.add(drape(COURSE, COURSE_HALF, .008, dirt, { uv:3 })); for (const s of [-1, 1]) g.add(drape(COURSE, .07, .022, chalk, { side:s * (COURSE_HALF + .05), n:1 }));
    // the way in from the low-loader and the way out to the ramp
    g.add(drape(new Way([[-62.4, -58.4], [-62.4, -61], [-56, -61], [-56, -55.4]], 2.8), 1.75, .002, dirt, { uv:3 })); g.add(drape(new Way([[-50, -46], [-50, -28.2], [-43.6, -28.2]], 3), 1.7, -.004, dirt, { uv:3 }));
    // two ruts, worn by every tank before this one
    const rut = std('#6f5840', 1); for (const s of [-1.05, 1.05]) g.add(drape(COURSE, .24, .018, rut, { side:s, n:1 }));
    for (const b of [[-65.4, -63, -59.4, -41.1], [-57, -41, -42, -31.3], [-41, -34.4, -4, -31.3]]) g.add(K.rect(b, -.034, M.M_GRAVEL())); g.add(K.rect([-46.6, -31.4, -37, -26.4], -.036, M.M_GRAVEL()));
    // arrows on the slope, painted on boards laid in the ground (they show the way up and over)
    const ar = line('#e2cf7a'); for (let i = 0; i < 6; i++) { const x = -24 - i * 3.9; for (const s of [-1, 1]) { const w = new Way([[x, -72 + s * 1.9], [x - 1.7, -72 + s * .05]], .1); g.add(drape(w, .07, .03, ar, { n:1, step:.3 })); } }
    // the mud: a wet dark sheet with torn edges, deep after the downpour; water in the bottom of the ditch
    const t = G.tex(512, 160, (q, w, h) => { const r = G.rng(61); q.clearRect(0, 0, w, h); for (let i = 0; i < 260; i++) { const x = 24 + r() * (w - 48), y = 14 + r() * (h - 28), d = 8 + r() * 26, e = Math.min(1, Math.min(x, w - x) / 60) * Math.min(1, Math.min(y, h - y) / 26); q.fillStyle = `rgba(${52 + r() * 22 | 0},${36 + r() * 14 | 0},${22 + r() * 10 | 0},${(.5 + r() * .5) * e})`; q.beginPath(); q.ellipse(x, y, d, d * (.45 + r() * .4), r() * .5, 0, 7); q.fill(); } for (let i = 0; i < 15; i++) {   // standing water: a few pools run together, dark with soft edges, a little sky along the far side
      const x = 56 + r() * (w - 112), y = 30 + r() * (h - 60), d = 7 + r() * 12, way = new Path2D(); let top = y; for (let k = 0; k < 4; k++) { const ex = x + (k - 1.5) * d * (.7 + r() * .4), ey = y + (r() - .5) * d * .7, e = d * (.32 + r() * .26); way.moveTo(ex + d, ey); way.ellipse(ex, ey, d * (.8 + r() * .5), e, (r() - .5) * .5, 0, 7); top = Math.min(top, ey - e); }
      q.save(); q.shadowColor = 'rgba(38,28,20,.8)'; q.shadowBlur = 6; q.fillStyle = 'rgba(50,43,35,.62)'; q.fill(way); q.restore(); q.save(); q.clip(way); const sky = q.createLinearGradient(0, top, 0, y + d * .5); sky.addColorStop(0, 'rgba(142,150,148,.42)'); sky.addColorStop(1, 'rgba(120,122,114,.08)'); q.fillStyle = sky; q.fillRect(x - d * 5, top - 2, d * 10, d * 3); q.restore(); } });
    const mm = V.mudM = new THREE.MeshStandardMaterial({ map:t, transparent:true, roughness:.5, metalness:.04, depthWrite:false }), [x0, z0, x1, z1] = MUD, mx = range(x0 - .6, x1 + .6, .6), mz = range(z0 + .1, z1 - .1, .5); const md = grid(mx, mz, (x, z) => groundY(x, z) + .03, mm); { const u = md.geometry.attributes.uv, p = md.geometry.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, (p.getX(i) - x0 + .6) / (x1 - x0 + 1.2), 1 - (p.getZ(i) - z0) / (z1 - z0)); } md.renderOrder = 1; md.userData.keep = true; g.add(md); V.mud = md;
    const wt = new THREE.Mesh(new THREE.PlaneGeometry(DITCH[2] - DITCH[0] - .6, 7.2), new THREE.MeshStandardMaterial({ color:'#4b5146', roughness:.15, metalness:.1, transparent:true, opacity:.86 })); wt.rotation.x = -Math.PI / 2; wt.position.set((DITCH[0] + DITCH[2]) / 2, -.6, -72); wt.userData.keep = true; g.add(wt); V.ditchW = wt; }

  /* ------------------------------------------------------------- the lane, the railway, the crossing */
  function lane(g){
    const up = new Way([[-48, -7], [-48, -8.6], [-58.6, -19.2], [-58.6, -33]], 7), loop = new Way([[-60, -30], [-60, -36], [-78.6, -42], [-78.6, -60], [-62.4, -60], [-62.4, -40], [-57.2, -30]], 8), xr = (x, z) => z > -27.4 && z < -20.6;
    V.road(g, [{ way:up, half:2.8, dash:true, from:2, skip:(x, z) => xr(x, z) || Math.hypot(x + 45.4, z + 13.2) < 6.12 || (x > -51.2 && z > -9.2), skipDash:(x, z) => xr(x, z) }, { way:loop, half:2.1, skip:(x, z) => z > -33.4 }]);
    // up and over the rails: planks between them, tar to both sides
    const ys = range(-27.6, -20.4, .3), xs = [-61.5, -58.6, -55.7]; g.add(grid(xs, ys, (x, z) => .19 * sm((3.4 - Math.abs(z - RAIL_Z)) / 1.9) - .014, M.M_TAR())); const wd = std('#5b4632', .95); for (const [a, b] of [[-24.6, -23.4], [-25.7, -24.85], [-23.15, -22.3]]) for (let x = -61.4; x < -55.9; x += 1.45) add(g, 1.4, .06, b - a, wd, x + .72, .19, (a + b) / 2);
    // where a trailer's back wheels cut the corner on the way down
    g.add(K.rect([-69, -43.2, -64.4, -39.8], -.0165, M.M_TAR()));
    // white stop lines at both gates
    for (const z of [-28.3, -19.7]) g.add(K.rect([z < -25 ? -58.5 : -61.3, z - .13, z < -25 ? -55.8 : -58.7, z + .13], .001, line('#efe9d4')));
    const steel = std('#5a5f63', .55, .5), wood = std('#4a3a2a', .9), O = new THREE.Object3D(), inst = (geo, mat, list) => { const m = new THREE.InstancedMesh(geo, mat, list.length); list.forEach(([x, y, z, ry, sx = 1], i) => { O.position.set(x, y, z); O.rotation.set(0, ry, 0); O.scale.set(sx, 1, 1); O.updateMatrix(); m.setMatrixAt(i, O.matrix); }); m.castShadow = true; m.receiveShadow = true; m.computeBoundingSphere(); g.add(m); };
    // the main line goes on west beyond the works' own siding; the same rails the game laid at Level 1
    const p = G.proto('site_rail'); if (p) { const S = new K.Stock(g, p, 11, i => [-49 - i * 6, 0, RAIL_Z]); S.set(11); }
    const sl = [], rl = [], ang = (a, b) => -Math.atan2(sideZ(b) - sideZ(a), b - a); for (let x = -38.4; x < 23.4; x += .7) sl.push([x, .05, sideZ(x), ang(x - .3, x + .3)]); for (let x = -38.6; x < 23.6; x += x < 8 ? 6 : 1) { const b = Math.min(23.8, x + (x < 8 ? 6 : 1)); for (const s of [-.72, .72]) rl.push([(x + b) / 2, .16, (sideZ(x) + sideZ(b)) / 2 + s, ang(x, b), Math.hypot(b - x, sideZ(b) - sideZ(x)) + .02]); } inst(new THREE.BoxGeometry(.18, .1, 2), wood, sl); inst(new THREE.BoxGeometry(1, .12, .08), steel, rl);
    g.add(K.strip(new Way([[-39, SIDE_Z], [9, SIDE_Z]], 1), 1.45, -.05, V.flat('ballast', 'gravel', '#8f887c'), { uv:2 })); g.add(K.strip(new Way([[-112, RAIL_Z], [-46, RAIL_Z]], 1), 1.45, -.052, V.flat('ballast', 'gravel', '#8f887c'), { uv:2 })); }
  // gates: across the road for a train, across the line for everything else (k 1 = shut to the road)
  function gates(k){ if (!V.xg) return; V.xg[0].rotation.y = Math.PI / 2 * (1 - k); V.xg[1].rotation.y = Math.PI + Math.PI / 2 * (1 - k); }
  function crossing(){ const src = G.A.p15hill_hd.scene, take = n => { const o = src.getObjectByName(n); if (!o) return new THREE.Group(); const c = o.clone(true); c.visible = true; c.position.set(0, 0, 0); c.rotation.set(0, 0, 0); c.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); return c; };
    V.xg = [[CROSS[0], CROSS[3]], [CROSS[2], CROSS[1]]].map(([x, z]) => { const gate = take('xg_gate'); gate.position.set(x, 0, z); V.hill.add(gate); return gate; });
    for (const [x, z] of [[CROSS[0], CROSS[3]], [CROSS[2], CROSS[1]]]) { const p = std('#e9e6da', .7); add(V.hill, .24, 2.25, .24, p, x, 1.12, z); add(V.hill, .3, .1, .3, p, x, 2.3, z); G.addCol([x - .16, z - .16, x + .16, z + .16], `hill:gatepost${x}`); }
    V.xl = [[CROSS[0], CROSS[3] + .2], [CROSS[2], CROSS[1] - .2]].map(([x, z]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(.09, 12, 10), new THREE.MeshBasicMaterial({ color:'#ff4a30' })); m.position.set(x, 1.95, z); V.hill.add(m); return m; });
    gates(0); }

  /* ------------------------------------------------------------- what stands on the hill */
  function fences(g){ const f = HILL.fences[0], runs = V.runsOf(f, 15); V.chainLink(g, runs, 2.1); V.colRuns(runs, 'hill:fence'); const c = HILL.fences[1], cr = V.runsOf(c, 15), white = std('#e4e2d8', .7), O = new THREE.Object3D(), P = [], B = [];
    for (const [a, b, c2, d] of cr) { const len = Math.hypot(c2 - a, d - b), n = Math.max(1, Math.round(len / 2)); for (let i = 0; i <= n; i++) P.push([a + (c2 - a) * i / n, b + (d - b) * i / n]); B.push([(a + c2) / 2, (b + d) / 2, len, Math.atan2(-(d - b), c2 - a)]); }
    const pm = new THREE.InstancedMesh(new THREE.BoxGeometry(.09, 1, .09), white, P.length), bm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, .07, .045), white, B.length * 2); P.forEach(([x, z], i) => { O.position.set(x, .5, z); O.rotation.set(0, 0, 0); O.scale.set(1, 1, 1); O.updateMatrix(); pm.setMatrixAt(i, O.matrix); }); B.forEach(([x, z, len, ry], i) => [.52, .92].forEach((y, k) => { O.position.set(x, y, z); O.rotation.set(0, ry, 0); O.scale.set(len, 1, 1); O.updateMatrix(); bm.setMatrixAt(i * 2 + k, O.matrix); })); for (const m of [pm, bm]) { m.castShadow = true; m.computeBoundingSphere(); g.add(m); } V.colRuns(cr, 'hill:crowd');
    const s = G.board(G.textTex([['IRONHILL', 84, 70], ['PROVING GROUND · KEEP TO THE GRAVEL', 40, 142, 600]], 1024, 190, { bg:'#2b4a3a', fg:'#f0e8cf' }), 4.2, .78), h = new THREE.Group(); h.add(s); for (const x of [-1.8, 1.8]) add(h, .1, 2.3, .1, std('#3c4248', .5, .5), x, -.7, -.06); add(h, 4.3, .86, .05, std('#26352c', .8), 0, 0, -.04); h.position.set(-66.4, 1.85, -30.6); g.add(h); G.addCol([-68.6, -30.8, -64.2, -30.5], 'hill:sign'); }
  function hillModels(){ const a = G.A.p15hill_hd; if (!a) return; const m = a.scene.clone(true); m.position.set(-27, 0, -37); m.userData.keep = true; V.hill.add(m); G.shadows(m); G.hdApply(m); m.updateMatrixWorld(true); G.M.p15hill = m; for (const n of ['fw_wagon', 'fw_chain', 'xg_gate', 'xg_post', 'xg_lamp']) { const o = m.getObjectByName(n); if (o) o.visible = false; }
    const hb = boxH('test hut'); G.fadeGroup(m, ['hu_roof'], [hb[0] - .4, hb[1] - 1.2, hb[2] + .4, hb[3] + .1]); const s = m.getObjectByName('hu_sign'); if (s) { const q = s.getWorldPosition(new THREE.Vector3()), b = G.board(G.textTex([['TEST HUT', 40, 34]], 240, 60, { bg:'#1f3d5a', fg:'#f1e8d2', border:'#c9a24a', bw:5 }), .9, .24); b.rotation.y = Math.PI; b.position.set(q.x, q.y, q.z - .08); V.hill.add(b); }
    for (const id of ['test hut', 'end-loading ramp']) G.addCol(boxH(id), `hill:${id}`); V.wcH = []; const wc = (x, z, i) => { const w = G.wcModel(); w.position.set(x, 0, z); w.rotation.y = Math.PI; V.hill.add(w); G.hdApply(w); G.addCol([x, z - 1.31, x + 1.08, z + 1.29], `hill:wc${i}`); const tz = z - 1.49; G.addCol([x + .55 - .31, tz - .2, x + .55 + .31, tz + .2], `hill:sink${i}`); V.wcH.push({ m:w, doors:[G.wcHinge(w, 0), G.wcHinge(w, 1)], front:[[x + 1.5, z - .61], [x + 1.5, z + .61]], inn:[[x + .45, z - .61], [x + .45, z + .61]], open:[0, 0], by:[null, null], tap:[x + .55, z - 2.12], tapAt:[x + .55, tz], tapBy:null }); }; wc(-9.4, -34.4, 0); wc(-46, -35.8, 1); }
  // the stand: only once it is bought; the way to it, and its places
  function stand(on){ const m = G.M.p15hill, o = m && m.getObjectByName('gs_stand'); if (o) o.visible = on; const id = 'hill:grandstand'; if (on && !G.COL.has(id)) G.addCol(boxH('grandstand'), id); else if (!on) G.COL.delete(id); V.standOn = on; }
  const seats = () => { const m = G.M.p15hill, out = []; if (!m) return out; for (const k of 'ABCD') { const o = m.getObjectByName('gs_row' + k); if (!o) continue; const q = o.getWorldPosition(new THREE.Vector3()); for (let i = 0; i < 17; i++) out.push([q.x + .6 + i * 1.12, q.y, q.z]); } return out; };

  /* ------------------------------------------------------------- the power station, plant 2's last halls */
  function power(){ const p2 = V.p2, g = V.pw = new THREE.Group(); g.userData.keep = true; g.name = 'power'; p2.add(g); const f = PS.fences[0], runs = V.runsOf(f, 15); g.add(K.rect(f.box, -.045, M.M_GRAVEL())); V.chainLink(g, runs, 2.1); V.colRuns(runs, 'p2:pwFence');
    // tar from the test track through the fence to the filler, the short way in front of the hall
    g.add(K.rect([10.8, 65.7, 30.6, 69.5], -.017, M.M_TAR())); g.add(K.rect([13, 69.4, 17, 80.8], -.0165, M.M_TAR())); g.add(K.rect([2.4, 66.4, 11, 72], -.0175, M.M_TAR())); for (const [a, b, c, d] of [[12, 65.6, 30.6, 65.72], [17, 69.4, 30.6, 69.52]]) g.add(K.rect([a, b, c, d], .03, M.M_CONC()));
    const a = G.A.p15power_hd; if (a) { const m = a.scene.clone(true); m.position.set(26, 0, 76); m.userData.keep = true; g.add(m); G.shadows(m); G.hdApply(m); m.updateMatrixWorld(true); G.M.p15pw = m; for (const n of ['tn_body', 'tn_wheels']) { const o = m.getObjectByName(n); if (o) o.visible = false; } const b = boxH('Turbine hall'); G.fadeGroup(m, ['pw_roof', 'pw_south'], [b[0], b[1] - 2.2, b[2], b[3] + .1]); sign(m, 'pw_sign', 'POWER STATION', 3.4, ['pw_south']); }
    V.walls(PS.halls[0]); for (const q of PS.solids) G.addCol(q.box, `p2:${q.id}`);
    // over the river to plant 1: three wires that sag between the pylon and the poles by Bridge Road
    const y = 9.2, A = [35.2, y, 65.4], B = [-40, 7.6, 37]; for (const s of [-.8, 0, .8]) { const pts = []; for (let i = 0; i <= 40; i++) { const k = i / 40; pts.push(new THREE.Vector3(A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k - Math.sin(k * Math.PI) * 2.2, A[2] + (B[2] - A[2]) * k + s)); } const w = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color:'#23262a' })); w.userData.keep = true; w.userData.work = 'power15'; g.add(w); }
    { const p = new THREE.Group(), q = std('#6b5a44', .9); add(p, .22, 8, .22, q, 0, 4, 0); add(p, .14, .14, 2.4, q, 0, 7.5, 0); p.position.set(-40, 0, 37); g.add(p); G.addCol([-40.2, 36.8, -39.8, 37.2], 'p2:wirePole'); } K.merge(g, o => o.userData.keep && o !== g); }
  function sign(m, node, text, w, fadeWith){ const o = m.getObjectByName(node); if (!o) return; const q = o.getWorldPosition(new THREE.Vector3()), s = G.board(G.textTex([[text, 34, 40]], 512, 60, { bg:'#1f3d5a', fg:'#f1e8d2', border:'#c9a24a', bw:5 }), w, .33); s.position.set(q.x, q.y, q.z + .04); s.userData.keep = true; V.p2.add(s); const F = G.M.fade.find(f => f.nodes.some(n => n && fadeWith.includes(n.name))); if (F) F.nodes.push(s); }
  function halls(){ const p2 = V.p2, g = new THREE.Group(); g.name = 'plant2-15'; p2.add(g); for (const k of Object.keys(V.kilns || {})) { V.kilns[k].removeFromParent(); delete V.kilns[k]; } for (const c of [...G.COL.keys()]) if (/^p2:kiln/.test(c)) G.COL.delete(c);
    g.add(K.rect([-43, 110.4, 4.6, 124.6], -.03, M.M_GRAVEL())); for (const b of [[-39.8, 110.2, -35, 111.3], [-27.6, 110.2, -24, 111.3], [-15.4, 110.2, -10.6, 111.3], [-12.5, 122.7, -6.5, 126], [-5.7, 122.7, -.7, 126]]) g.add(K.rect(b, -.022, M.M_CONC()));
    // the lift pad by the river side: concrete, a yellow edge, the block's own square
    const L = P2.grounds.find(q => /lift-test/.test(q.id)).box; g.add(K.rect(L, -.014, M.M_CONC())); for (const [a, b, c, d] of [[L[0], L[1], L[2], L[1] + .14], [L[0], L[3] - .14, L[2], L[3]], [L[0], L[1], L[0] + .14, L[3]], [L[2] - .14, L[1], L[2], L[3]]]) g.add(K.rect([a, b, c, d], -.002, line('#e3b23c')));
    const put = (name, key) => { const a = G.A[name]; if (!a) return null; const m = a.scene.clone(true); m.position.set(-44, 0, 90); m.userData.keep = true; p2.add(m); G.shadows(m); G.hdApply(m); m.updateMatrixWorld(true); return G.M[key] = m; }; const h = put('p15halls_hd', 'p15h'); put('p15mach_hd', 'p15m');
    if (h) for (const [k, id, t, grow] of [['tk', 'Track shop', 'TRACK SHOP', 1.5], ['tu', 'Turret line', 'TURRET LINE', 1.5], ['th', 'Tank hall', 'TANK HALL', 1.5], ['ro', 'Research office', 'RESEARCH', 0]]) { const b = P2.halls.find(q => q.id === id).box, names = [`${k}_roof`, `${k}_south`, ...(k === 'th' ? ['th_doorL', 'th_doorR', 'th_doorC'] : [])]; G.fadeGroup(h, names, [b[0], b[1] - 1.5 - grow, b[2], b[3] + .1]); sign(h, `${k}_sign`, t, k === 'ro' ? 2.2 : 2.8, [`${k}_south`]); }
    for (const q of P2.halls) if (q.lv === 15) V.walls(q); for (const q of P2.solids) if (q.lv === 15 && q.k !== 'wc' && q.k !== 'bay' && !/Big Tom/.test(q.id)) G.addCol(q.box, `p2:${q.id}`); V.wcRow(-20.98, 113.3, Math.PI, 5); K.merge(g); }

  if (V.g15) return; V.crossroads(15); V.secure(15); V.trackEdge(15);
  const H = V.hill = new THREE.Group(); H.userData.dyn = true; H.name = 'ironhill'; G.world.add(H); V.north(true); const g = new THREE.Group(); H.add(g); V.g15 = g; ground(g); lane(g); fences(g);
  const rnd = G.rng(88), tufts = []; for (let i = 0; i < 260; i++) { const x = -81 + rnd() * 96, z = -83 + rnd() * 50, s = COURSE.near(x, z), c = COURSE.at(s); if (Math.hypot(c.x - x, c.z - z) < 4.2 || (z > -42 && x > -58 && x < -3) || (x < -58 && z > -64) || (x > -66 && x < -52 && z < -40)) continue; tufts.push([x, z, rnd() * 6.3, .6 + rnd() * .7]); } V.scatter(g, 'site_weeds', tufts, groundY);
  V.scatter(g, 'env_tree_round', [[-88, -50, 1, 1.3], [-90, -70, 2, 1.2], [-70, -90, 0, 1.3], [-46, -94, 3, 1.2], [-20, -92, 1, 1.25], [6, -92, 2, 1.1], [22, -66, 0, 1.2], [21, -44, 3, 1.1], [-70, -27, 1, 1]], groundY); V.scatter(g, 'env_tree_pine', [[-86, -38, 0, 1.2], [-88, -88, 2, 1.3], [-60, -92, 1, 1.2], [-34, -96, 0, 1.3], [-8, -95, 3, 1.2], [20, -84, 1, 1.3], [24, -54, 2, 1.15], [-76, -20, 0, 1.1], [-68, -16, 2, 1]], groundY);
  hillModels(); crossing(); stand(false); halls(); power(); H.updateMatrixWorld(true); K.merge(g, m => m.userData.keep);
  Object.assign(V, { gates15:gates, stand15:stand, seats15:seats, groundY });
}
