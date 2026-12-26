// THE ASHFORD TRUST (build 0.74): the green land between the offices and the airfield, south of Mill Road. The owner buys it at
// Level 8 and gives it to the valley: the Trust Lodge with the bus stand comes first, the dispensary, the hospital and the
// school later. Gus Mallory is chairman. Here: the ground, the lodge, the people of the Trust and their day, the cards.
// The workers' bus itself is in bus.js. Nothing here reads game.js: what is shared comes in as G (kit13).

/* ================================================================= the plan (metres, z grows towards the camera) */
export const LAND = [31.4, 19.5, 93, 40], LODGE = [40.4, 30.4, 49.6, 38.0], KERB = 28.95;
export const GATE_OUT = [33.8, 39.2], GATE_IN = [70.8, 76.2];              // the gaps in the wall: the bus comes in by the east one and goes out by the west one
export const PAVE = [27.4, 18.05, 93.2, 19.4], GARDEN = [31.7, 19.2, 92.7, 39.7];   // where the owner may walk: the pavement from the day the deed is signed, the garden from the day the land is laid out
export const BUS_STAND = [41.4, 26.4, 48.6, 28.8], DOOR = [42.24, 29.3];   // the bus on its stand, and where one gets on and off
export const FAR = [92.2, 18.6];                                           // on foot: along the pavement from the east
const TREES = [[42.5, 20.9, 1.05], [47, 20.9, 1.1], [51.5, 20.9, 1], [60.5, 20.9, 1.05], [65, 20.9, 1.1], [69, 20.9, 1], [33.4, 29, 1.15], [33.6, 34, 1.05], [33.7, 37.4, 1.15], [74.8, 36.8, 1.15], [74.9, 32.8, 1.05], [90.4, 22, 1.2]];
export const SHARE = .05;

export const PEOPLE_TR = {
  edith:{ name:'Edith Lorne', role:'Trust Secretary', line:'The minutes, the money and the visiting hours. Knows every family in the valley by its chimney.', skin:'#f1c9a5', hair:'#6d5a4a', shirt:'#3f5a6e', bg:'#b4c2c4',
    look:{ parts:['hair_pony', 'clipboard'], cols:{ suit:'#3f5a6e', shirt:'#efe6da', skin:'#f1c9a5', hair:'#6d5a4a' } } },
  cyril:{ name:'Cyril Boothby', role:'Transport clerk', line:'Keeps the timetable. Has never missed a bus, and does not see why anybody should.', skin:'#e0ac85', hair:'#4a4038', hat:'#2f4a3c', shirt:'#2f4a3c', stache:true, bg:'#a9bca9',
    look:{ parts:['hat_cap', 'stache', 'hair_short', 'clipboard'], cols:{ suit:'#2f4a3c', hat:'#26382f', shirt:'#e8e2d4', skin:'#e0ac85', hair:'#4a4038', stache:'#4a4038' } } },
  merrick:{ name:'Joe Merrick', role:'Bus driver', line:'Twenty years on the valley buses. Says good morning to every one of them, by name.', skin:'#9b6a43', hair:'#2a1f19', hat:'#26382f', shirt:'#3a5a48', bg:'#b9c3a4',
    look:{ parts:['hat_cap', 'hair_short'], cols:{ suit:'#33443c', hat:'#26382f', shirt:'#e8e2d4', skin:'#9b6a43', hair:'#2a1f19' } } },
};

// what the Trust is going to have, in the order it comes
export const HOUSES = [
  { id:'trustland8', lv:8, name:'The land', price:40000, say:'The wall, the hedges, the drive and the green' },
  { id:'lodge8', lv:8, name:'Trust Lodge', price:50000, say:'A room for the chairman, the secretary and the transport clerk' },
  { id:'bus8', lv:8, name:'Workers\' bus and its stand', price:45000, say:'The crew is at work on time in any weather' },
  { id:'disp10', lv:10, name:'Dispensary and late bus', price:700000, say:'A nurse for the valley; a bus home for the night crew' },
  { id:'hosp13', lv:13, name:'Ashford Hospital, twelve beds', price:9000000, say:'For the whole valley' },
  { id:'school14', lv:14, name:'Trust School', price:18000000, say:'Mr. Alder at the head of it; training is quicker and costs less' },
];

export function makeTrust(G, K){
  const { THREE } = G, S = () => G.S, X = { on:false, folkL:[] }, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), rnd = (a, b) => a + Math.random() * (b - a), done = id => !!S().restored[id];
  const T = () => S().trust ||= {}, deed = () => T().deed !== undefined, m1 = n => n >= 1e6 ? `$${+(n / 1e6).toFixed(1)}M` : G.fmt(n);
  X.deed = deed; X.has = done;

  /* ------------------------------------------------------------- materials, and boxes whose pattern is laid by the metre */
  const mats = {}, flat = (key, tx, c, extra = {}) => mats[key] ||= (() => { const t = G.TX[tx].clone(); t.needsUpdate = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 1); t.rotation = 0; return new THREE.MeshStandardMaterial({ color:c, roughness:1, map:t, ...extra }); })();
  // paving slabs, and dressed stone for kerbs, copings and caps
  const own = (key, draw, c = '#ffffff') => mats[key] ||= (() => { const t = G.tex(256, 256, draw); t.wrapS = t.wrapT = THREE.RepeatWrapping; return new THREE.MeshStandardMaterial({ color:c, roughness:1, map:t }); })();
  const grain = (g, w, h, seed, n, a) => { const r = G.rng(seed); for (let i = 0; i < n; i++) { g.fillStyle = r() < .5 ? `rgba(40,34,26,${a * r()})` : `rgba(255,248,232,${a * r()})`; const s = 1 + r() * 2.2; g.fillRect(r() * w, r() * h, s, s); } };
  const slabs = () => own('slab', (g, w, h) => { const r = G.rng(5), k = w / 3; for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { const v = Math.round(150 + r() * 22); g.fillStyle = `rgb(${v},${v - 6},${v - 17})`; const x = ((i + (j % 2) * .5) % 4 - .5) * k; for (const d of [0, 4 * k * .75, -4 * k * .75]) g.fillRect(x + d, j * k, k, k); } grain(g, w, h, 9, 2600, .16); g.strokeStyle = 'rgba(58,50,40,.62)'; g.lineWidth = 2.6; for (let j = 0; j < 3; j++) { g.beginPath(); g.moveTo(0, j * k + 1.3); g.lineTo(w, j * k + 1.3); g.stroke(); for (let i = 0; i < 3; i++) { const x = (i + (j % 2) * .5) * k + 1.3; g.beginPath(); g.moveTo(x, j * k); g.lineTo(x, j * k + k); g.stroke(); } } });
  const dressed = () => own('stone', (g, w, h) => { g.fillStyle = '#b7af9d'; g.fillRect(0, 0, w, h); grain(g, w, h, 21, 5200, .17); });
  const back = (m, k) => { m.polygonOffset = true; m.polygonOffsetFactor = k; m.polygonOffsetUnits = k * 2; return m; };
  function bx(w, h, d, x, y, z, uv = 1.6){ const g = new THREE.BoxGeometry(w, h, d), p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv; g.translate(x, y, z); for (let i = 0; i < p.count; i++) { const a = Math.abs(n.getX(i)) > .5 ? p.getZ(i) : p.getX(i), b = Math.abs(n.getY(i)) > .5 ? p.getZ(i) : p.getY(i); u.setXY(i, a / uv, b / uv); } return g; }
  // pieces of one thing in one drawing, in the order they go up; show(f) draws the first part of them
  function pieces(list, mat, parent = X.root, cast = true){ const n = list.length, g = G.mergeGeometries(list, false), per = g.index.count / n, m = new THREE.Mesh(g, mat); m.castShadow = cast; m.receiveShadow = true; parent.add(m); return f => { const k = clamp(Math.ceil(n * f), 0, n); m.visible = k > 0; g.setDrawRange(0, per * k); }; }
  function hedge(){   // clipped hedges: boxes a metre long, their faces pushed in and out by a hand's breadth, leaves on them
    const leaf = G.tex(256, 256, (g, w, h) => { const r = G.rng(31), C = ['#2c4a22', '#35592a', '#3f6a30', '#4a7638', '#26401d', '#56823f']; g.fillStyle = '#243d1b'; g.fillRect(0, 0, w, h); for (let i = 0; i < 2600; i++) { const x = r() * w, y = r() * h, a = r() * 6.3, l = 3 + r() * 5; g.fillStyle = C[Math.floor(r() * C.length)]; for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) { if (x + dx < -12 || x + dx > w + 12 || y + dy < -12 || y + dy > h + 12) continue; g.beginPath(); g.ellipse(x + dx, y + dy, l, l * .48, a, 0, 6.3); g.fill(); } } });
    leaf.wrapS = leaf.wrapT = THREE.RepeatWrapping; const mat = new THREE.MeshStandardMaterial({ map:leaf, roughness:.95 }), out = [], H = 1.35, bump = (x, y, z) => .05 * Math.sin(x * 5.3 + y * 3.1) + .045 * Math.sin(z * 6.1 - y * 4.3 + x) + .03 * Math.sin(x * 13 + z * 11);
    const run = (x0, z0, x1, z1) => { const alongX = x1 - x0 > z1 - z0, L = alongX ? x1 - x0 : z1 - z0, n = Math.max(1, Math.round(L)); for (let i = 0; i < n; i++) { const w = alongX ? L / n : x1 - x0, d = alongX ? z1 - z0 : L / n, cx = alongX ? x0 + w * (i + .5) : (x0 + x1) / 2, cz = alongX ? (z0 + z1) / 2 : z0 + d * (i + .5), g = new THREE.BoxGeometry(w, H, d, alongX ? 3 : 2, 4, alongX ? 2 : 3); g.translate(cx, H / 2, cz);
        const p = g.attributes.position, q = g.attributes.normal, u = g.attributes.uv, f = q.clone(); for (let k = 0; k < p.count; k++) { const x = p.getX(k), y = p.getY(k), z = p.getZ(k), b = bump(x, y, z) * (y > .05 ? 1 : .3), top = y > H - .01, ex = alongX ? 0 : Math.sign(x - cx), ez = alongX ? Math.sign(z - cz) : 0; u.setXY(k, (Math.abs(f.getX(k)) > .5 ? z : x) / 1.7, (Math.abs(f.getY(k)) > .5 ? z : y) / 1.7); p.setXYZ(k, x + ex * (b - (top ? .06 : 0)), y + (top ? b * .7 : 0), z + ez * (b - (top ? .06 : 0))); } g.computeVertexNormals(); out.push(g); } };
    run(31.4, 20.0, 32.1, 40); run(32.1, 39.35, 92.3, 40); run(92.3, 20.0, 93, 40); return pieces(out, mat); }

  /* ------------------------------------------------------------- the ground: lawn, drive, pavements, wall, hedges, trees. f: how much of it is done */
  const spl = pts => new THREE.SplineCurve(pts.map(p => new THREE.Vector2(...p))).getPoints(28).map(v => [v.x, v.y]);
  const WEST = spl([[33.8, 19.7], [34.5, 20.9], [35.0, 22.4], [35.8, 24.4], [37.0, 26.3], [38.6, 27.9], [40.6, 28.95]]), EAST = spl([[67.6, 28.95], [70.2, 28.75], [72.3, 28.0], [74.1, 26.6], [75.4, 24.8], [76.1, 22.8], [76.2, 19.7]]);
  const INNER = [...spl([[70.8, 19.7], [70.5, 21.3], [69.2, 22.7], [66.4, 23.7], [62, 24.6], [57, 25.4], [51, 25.9]]), ...spl([[46, 25.9], [43.2, 25.4], [41.5, 24.2], [40.3, 22.4], [39.5, 20.7], [39.2, 19.7]])];
  function ground(){ if (X.land) return X.land; const root = X.root, out = [], g0 = new THREE.Group(); root.add(g0);
    // the lawn, mown up and down: light and dark by turns
    const lawnM = back(flat('lawn', 'grass', '#ffffff', { vertexColors:true }), 2), pos = [], uv = [], col = [], idx = [], W = 1.54, n = Math.round((LAND[2] - LAND[0]) / W); for (let i = 0; i < n; i++) { const x = LAND[0] + (LAND[2] - LAND[0]) * i / n, x1 = LAND[0] + (LAND[2] - LAND[0]) * (i + 1) / n, c = i % 2 ? [1.02, 1.12, .98] : [1.18, 1.26, 1.06], k = i * 4; for (const [a, b] of [[x, 19.5], [x, 40], [x1, 40], [x1, 19.5]]) { pos.push(a, -.052, b); uv.push(a / 4, -b / 4); col.push(...c); } idx.push(k, k + 1, k + 2, k, k + 2, k + 3); }
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); lg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); lg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); lg.setIndex(idx); lg.computeVertexNormals(); const lawn = new THREE.Mesh(lg, lawnM); lawn.receiveShadow = true; g0.add(lawn); out.push([0, .3, f => { lawn.visible = f > 0; lg.setDrawRange(0, 6 * Math.ceil(n * f)); }]);
    // the drive: tar with a kerb of stone on both sides, wide where the bus swings round
    const tar = back(flat('tar', 'asphalt', '#ffffff'), 1), stone = dressed(), slab = back(slabs(), 1), drive = new THREE.Group(); g0.add(drive);
    drive.add(K.patch([[33.8, 18.02], ...WEST, ...EAST, [76.2, 18.02], [70.8, 18.02], ...INNER, [39.2, 18.02]], -.02, tar)); for (const p of [[[33.8, 18.2], ...WEST, ...EAST, [76.2, 18.2]], [[70.8, 18.2], ...INNER, [39.2, 18.2]]]) drive.add(K.strip(new K.Way(p, .05), .07, .045, stone, { side:0 }));
    drive.position.z = 18; for (const m of drive.children) m.position.z = -18; out.push([.25, .6, f => { drive.visible = f > 0; drive.scale.z = Math.max(.02, f); }]);
    // the stand's bay, painted; and the arrows of the one-way drive
    const paint = new THREE.Group(); drive.add(paint); paint.position.z = -18; { const y = G.paintMat('#e3b23c'), w = G.paintMat('#ece6d6'), bar = (a, b, c, d, m) => { const L = Math.hypot(c - a, d - b), q = new THREE.Mesh(new THREE.PlaneGeometry(.16, L), m); q.rotation.set(-Math.PI / 2, 0, -Math.atan2(c - a, -(d - b))); q.position.set((a + c) / 2, .006, (b + d) / 2); q.renderOrder = 5; paint.add(q); }; X.bay = paint; bar(40.6, 26.2, 49.4, 26.2, y); bar(40.6, 26.2, 40.6, 28.8, y); bar(49.4, 26.2, 49.4, 28.8, y); for (const [x, z, dx, dz] of [[73.5, 20.6, 0, 1], [60.5, 26.6, -1, .1], [37.0, 22.4, -.2, -1]]) { const l = Math.hypot(dx, dz), a = [dx / l, dz / l], s = [-a[1], a[0]]; bar(x - a[0] * 1.1, z - a[1] * 1.1, x + a[0] * .9, z + a[1] * .9, w); for (const k of [-1, 1]) bar(x + a[0], z + a[1], x + a[0] * .35 + s[0] * .42 * k, z + a[1] * .35 + s[1] * .42 * k, w); } }
    // the pavements: along Mill Road, and in front of the houses
    const pv = [[27.4, 18.1, 33.8, 19.34], [39.2, 18.1, 70.8, 19.34], [76.2, 18.1, 93.2, 19.34]].map(b => K.rect(b, -.012, slab, 2)), pf = K.rect([40.0, KERB, 67.6, 30.42], -.012, slab, 2); const kr = K.strip(new K.Way([[27.4, 18.1], [33.8, 18.1]], .05), .06, .03, stone), kr2 = K.strip(new K.Way([[39.2, 18.1], [70.8, 18.1]], .05), .06, .03, stone), kr3 = K.strip(new K.Way([[76.2, 18.1], [93.2, 18.1]], .05), .06, .03, stone); for (const m of [...pv, pf, kr, kr2, kr3]) g0.add(m); out.push([.1, .5, f => { [...pv, kr, kr2, kr3].forEach((m, i) => { m.visible = f > (i % 3) / 3; }); pf.visible = f > .9; }]);
    // the low wall along the road, with stone on it and a ball on every pier
    const brick = flat('brick', 'brick', '#c98a68'), wall = [], cope = [], pier = [], cap = [], ball = []; for (const [a, b] of [[31.4, GATE_OUT[0]], [GATE_OUT[1], GATE_IN[0]], [GATE_IN[1], 93]]) { const k = Math.max(1, Math.round((b - a) / 1.6)), w = (b - a) / k; for (let i = 0; i < k; i++) { const x = a + w * (i + .5); wall.push(bx(w, .56, .24, x, .28, 19.5)); cope.push(bx(w + .01, .08, .34, x, .6, 19.5)); } }
    for (const x of [31.62, 33.58, 39.42, 54.95, 70.58, 76.42, 92.78]) { pier.push(bx(.46, 1.12, .46, x, .56, 19.5)); cap.push(bx(.58, .1, .58, x, 1.17, 19.5)); const s = new THREE.SphereGeometry(.17, 14, 10); s.translate(x, 1.37, 19.5); ball.push(s); }
    const parts = [pieces(wall, brick), pieces(pier, brick), pieces(cope, stone), pieces(cap, stone), pieces(ball, stone)]; out.push([.3, .72, f => parts.slice(0, 2).forEach(p => p(f))], [.4, .8, f => parts.slice(2).forEach(p => p(f))]);
    out.push([.5, .9, hedge()]);
    // the trees go in last
    const tp = G.proto('env_tree_round'); if (tp) { const tg = new THREE.Group(); tg.name = 'trust_trees'; root.add(tg); const st = new K.Stock(tg, tp, TREES.length, i => [TREES[i][0], -.03, TREES[i][1], i * 2.4, TREES[i][2]]); out.push([.65, .98, f => st.set(Math.ceil(TREES.length * f))]); }
    // Mill Road goes on past the edge of the old map (Level 16's valley brings its own)
    const far = X.far = new THREE.Group(); root.add(far); far.add(K.rect([75, 14.25, 130, 18.15], -.02, tar)); { const c = K.strip(new K.Way([[75, 14.4], [130, 14.4]], .05), .06, .005, stone), d = K.strip(new K.Way([[93.2, 18.0], [130, 18.0]], .05), .06, .005, stone); far.add(c, d); const w = G.paintMat('#e8d9a0'); for (let x = 74; x < 129; x += 3) { const q = new THREE.Mesh(new THREE.PlaneGeometry(.25, 1.5), w); q.rotation.set(-Math.PI / 2, 0, Math.PI / 2); q.position.set(x, .006, 16.2); far.add(q); } K.merge(far); }
    X.land = f => { for (const [a, b, g] of out) g(clamp((f - a) / (b - a), 0, 1)); X.landF = f; if (X.sign) X.sign.visible = f > .86; }; return X.land; }
  const cols = (id, list) => list.forEach((b, i) => X.site.addCol(b, `tr:${id}${i}`));
  function landSolid(){ if (X.landIn) return; X.landIn = true;
    cols('wall', [[31.4, 19.36, GATE_OUT[0], 19.64], [GATE_OUT[1], 19.36, GATE_IN[0], 19.64], [GATE_IN[1], 19.36, 93, 19.64]]); cols('hedge', [[31.3, 19.64, 32.15, 40.1], [32.15, 39.3, 92.25, 40.1], [92.25, 19.64, 93.1, 40.1]]); cols('tree', TREES.map(([x, z]) => [x - .2, z - .2, x + .2, z + .2])); cols('sign', [[54.3, 20.32, 57.9, 21.13]]); }

  /* ------------------------------------------------------------- the lodge and the stand: one model, its parts shown as they are paid for */
  function model(){ if (X.m || !G.A.trust_hd) return X.m; const m = X.m = G.A.trust_hd.scene.clone(true); m.position.set(45, 0, 34); X.root.add(m); G.hdApply(m); const n = X.n = {}; for (const k of ['tl_base', 'tl_lit', 'tl_south', 'tl_roof', 'tl_stand', 'tl_canopy', 'tr_sign']) { n[k] = m.getObjectByName(k); if (n[k]) n[k].visible = false; } X.sign = n.tr_sign; m.updateMatrixWorld(true);
    G.fadeGroup(m, ['tl_roof', 'tl_south', 'tl_canopy'], [LODGE[0], LODGE[1], LODGE[2], LODGE[3] - .1]); const at = k => { const o = m.getObjectByName(k); return o ? o.getWorldPosition(new THREE.Vector3()) : null; }, put = (k, tex, w, h, dz = .012) => { const p = at(k); if (!p) return null; const b = G.board(tex, w, h); b.position.set(p.x, p.y, p.z + dz); X.root.add(b); return b; }, on = (o, b) => { if (b && o) o.attach(b); };
    const s = put('tr_name', G.textTex([['THE ASHFORD TRUST', 84, 76], ['FOR THE VALLEY AND ITS PEOPLE', 44, 160, 500], ['Chairman: A. Mallory', 32, 214, 400]], 860, 250, { bg:'#1f4a38', fg:'#f1e8d2' }), 2.9, .84); on(X.sign, s);
    const name = G.board(G.textTex([['TRUST LODGE', 60, 50]], 640, 96, { bg:'#1f4a38', fg:'#f1e8d2', border:'#c9a24a', bw:5 }), 2.3, .345); name.position.set(45, 2.78, 38.44); X.root.add(name); on(n.tl_roof, name);   /* on the front of the eave: under it nobody would see it from the garden */
    const fl = put('tl_flag', G.textTex([['BUS', 86, 66]], 200, 132, { bg:'#1f4a38', fg:'#f1e8d2' }), .54, .36, .025); on(n.tl_stand, fl);
    const c = at('tl_clock'); if (c && n.tl_roof) { const face = new THREE.Group(); face.position.set(c.x, c.y, c.z + .02); const dark = G.std('#1d1d1c', .5), hand = (l, w) => { const h = new THREE.Mesh(new THREE.BoxGeometry(w, l, .012), dark), p = new THREE.Group(); h.position.y = l * .42; p.add(h); face.add(p); return p; }; for (let i = 0; i < 12; i++) { const q = new THREE.Mesh(new THREE.BoxGeometry(.016, i % 3 ? .035 : .06, .008), dark), a = i * Math.PI / 6; q.position.set(Math.sin(a) * .23, Math.cos(a) * .23, 0); q.rotation.z = -a; face.add(q); } X.hands = [hand(.15, .028), hand(.22, .018)]; X.root.add(face); on(n.tl_roof, face); }
    X.smokeAt = at('tl_smoke'); return m; }
  const vis = (k, v) => { const o = X.n && X.n[k]; if (o && o.visible !== v) o.visible = v; };
  function show(){ if (!model()) return; const L = done('lodge8'), B = done('bus8'); for (const k of ['tl_base', 'tl_lit', 'tl_south', 'tl_roof']) if (X.shown !== `${L}${B}`) vis(k, L); if (X.shown !== `${L}${B}`) { vis('tl_stand', B); vis('tl_canopy', B); } X.shown = `${L}${B}`; if (X.bay) X.bay.visible = B; X.sign.visible = (X.landF || 0) > .86; }
  function lodgeSolid(){ if (X.lodgeIn) return; X.lodgeIn = true;
    cols('lodge', [[40.4, 30.4, 47.7, 30.62], [48.7, 30.4, 49.6, 30.62], [40.4, 37.78, 49.6, 38], [40.4, 30.4, 40.62, 38], [49.38, 30.4, 49.6, 38], [45.14, 30.6, 45.26, 32.9], [45.14, 33.7, 45.26, 37.8], [40.6, 34.14, 43.7, 34.26], [44.5, 34.14, 46.3, 34.26], [47.1, 34.14, 49.4, 34.26], [41.84, 36.45, 41.96, 36.85], [41.84, 37.5, 41.96, 37.8], [40.6, 36.45, 41.96, 36.55]]);
    cols('fit', [[47.75, 32.45, 49.25, 33.15], [45.26, 30.62, 45.82, 31.74], [45.95, 30.62, 47.0, 31.0], [46.8, 35.85, 48.4, 36.55], [47.28, 35.1, 47.92, 35.66], [46.76, 37.02, 47.14, 37.4], [48.11, 37.02, 48.49, 37.4], [48.95, 35.15, 49.4, 36.9], [45.26, 34.95, 45.58, 36.65], [45.6, 37.1, 46.22, 37.78], [42.8, 30.62, 45.0, 31.08], [40.62, 32.3, 41.42, 33.7], [42.2, 33.78, 43.4, 34.14], [42.65, 35.55, 44.25, 36.55], [40.62, 34.26, 42.54, 34.75], [40.62, 36.95, 41.2, 37.45], ...[[43.05, 35.25], [43.85, 35.25], [43.05, 36.85], [43.85, 36.85]].map(([x, z]) => [x - .18, z - .18, x + .18, z + .18])]); }
  function standSolid(){ if (X.standIn) return; X.standIn = true; cols('stand', [...[40.35, 43.2, 46.6, 49.65].map(x => [x - .07, 29.13, x + .07, 29.27]), [45.2, 29.94, 47.0, 30.32], [39.4, 29.3, 39.5, 29.4], [47.1, 30.0, 47.4, 30.3]]); }

  /* ------------------------------------------------------------- as far as it has got */
  // from the day the deed is signed the site is there: its ground, its ways, and whoever works on it
  X.open = () => { if (X.on || !G.world) return X.on; X.on = true; const root = X.root = new THREE.Group(); root.name = 'trust'; root.userData.dyn = true; G.world.add(root); X.site = new K.Site('trust', { box:[27.4, 17.9, 93.4, 40.3], root, slow:[[[33.4, 18, 39.6, 22], 2], [[70.4, 18, 76.6, 22], 2], [[35.4, 19.6, 76.4, 28.7], 2]], home:FAR, gate:FAR });
    G.ring('trust8', 46.18, 36.2, '#e8ab2c', .4); G.M.rings.trust8.g.visible = false; model(); if (done('trustland8')) { ground()(1); landSolid(); } else ground()(0); if (done('lodge8')) lodgeSolid(); if (done('bus8')) standSolid(); show(); return true; };
  X.sync = () => { if (!deed()) return; X.open(); if (done('trustland8')) { ground()(1); landSolid(); } if (done('lodge8')) lodgeSolid(); if (done('bus8')) standSolid(); show(); X.site.dirty = true; };
  X.grow = f => { X.open(); ground()(f); };
  X.sign = null; X.signDeed = () => { if (deed()) return; T().deed = G.dayNo(); T().w0 = S().earned || 0; T().mat = 0; delete T().no; X.open(); X.sync(); };
  // the ground the owner may walk on, and what the camera may show of it
  X.rects = () => !deed() ? [] : done('trustland8') ? [PAVE, GARDEN] : [PAVE];
  X.here = p => deed() && p.x > 28.2 && p.x < 93.4 && p.z > 17.9 && p.z < 40;
  X.inLodge = p => done('lodge8') && p.x > LODGE[0] && p.x < LODGE[2] && p.z > LODGE[1] && p.z < LODGE[3];
  X.bound = (p, home) => { const R = [[home[0], home[2], home[1], home[3]], ...X.rects()]; if (R.some(b => p.x >= b[0] && p.x <= b[2] && p.z >= b[1] && p.z <= b[3])) return; let best = null, bd = 1e9; for (const b of R) { const x = clamp(p.x, b[0], b[2]), z = clamp(p.z, b[1], b[3]), d = Math.hypot(x - p.x, z - p.z); if (d < bd) { bd = d; best = [x, z]; } } p.x = best[0]; p.z = best[1]; };
  X.camBox = p => X.here(p) ? [12, 97, 12.4, 42.4] : null;

  /* ------------------------------------------------------------- the people of the Trust */
  const DESK = { edith:{ st:[48.05, 33.72], at:[48.5, 33.62, Math.PI] }, cyril:{ st:[42.25, 33.25], at:[41.85, 33.0, -Math.PI / 2] }, gus:{ st:[46.95, 35.2], at:[47.6, 35.41, 0], h:.52 }, merrick:{ st:[42.8, 33.45], at:[42.8, 33.92, Math.PI] } }, TABLE = { edith:[43.85, 35.25, 0, 43.85, 34.9], cyril:[43.05, 35.25, 0, 43.05, 34.95], gus:[43.85, 36.85, Math.PI, 44.35, 37.15], merrick:[43.05, 36.85, Math.PI, 42.6, 37.15] };
  const LINES = { edith:['The matron at Hollin asks if we are taking visitors yet. I said: ask me in a year.', 'Mrs. Hobday brought a cake. It is under the blotter.', 'I have put the minutes on your desk, Mr. Mallory. Under the pipe.', 'Good morning. Wipe your feet, please, whoever you are.'], cyril:['Seven o\'clock means seven o\'clock.', 'She went out on the minute. She always does.', 'Rain by dinner. The bus does not mind.', 'I have put a new timetable up. It is the same as the old one.'], gus:['Your grandad would have grumbled at the price, and paid it.', 'A doctor in the valley. I never thought to see it.', 'I sit down for a living now, boss.', 'Come and see what they have drawn for us.'], merrick:['They sing on Fridays, you know.', 'She pulls well, for her age. So do I.', 'Mind the step.', 'I have had her radiator off twice. Never again, I said. Twice.'] };
  const P = X.people = {}, look = id => { const q = G.lookOf(id) || {}; return { parts:q.parts, cols:q.cols }; };
  const person = id => { if (P[id]) return P[id]; const p = new K.Person(X.site, { id:'tr_' + id, key:id, name:G.nameOf(id), role:'trust', n:[100, 100, 100] }, ...FAR, { ...look(id), think }); p.id = id; p.show(false); p.day = 'off'; P[id] = p; return p; };
  const team = () => done('lodge8') ? ['edith', 'cyril', 'gus', ...(done('bus8') ? ['merrick'] : [])] : [];
  X.folk = () => X.on ? X.site.people.filter(p => p.c.o.visible).map(p => p.c) : [];
  const sit = (p, at, st, h, t, say) => { p.do(p.go(...st), { k:'sit', at, h, f:(q, dt) => (q.act.s = (q.act.s || 0) + dt) > t || q.day === 'go' }, say && { k:'call', f:() => p.say(say) }); };
  const stand = (p, x, z, fx, fz, clip, t, say) => p.do(p.go(x, z), { k:'face', x:fx, z:fz }, say && { k:'call', f:() => p.say(say, 3.2) }, { k:'until', clip, face:[fx, fz], f:(q, dt) => (q.act.s = (q.act.s || 0) + dt) > t || q.day === 'go' });
  const DO = {
    edith:[p => stand(p, 46.2, 31.45, 45.5, 31.3, 'inspect', 5), p => stand(p, 45.75, 32.35, 45.2, 32.35, 'inspect', 4), p => stand(p, 41.7, 35.1, 41.7, 34.4, 'work', 4), p => stand(p, 46.2, 35.7, 47.6, 35.6, 'point', 4, 'Your two o\'clock is here, Mr. Mallory.')],
    cyril:[p => stand(p, 43.6, 31.45, 43.6, 30, 'inspect', 7), p => stand(p, 44.72, 31.5, 45.2, 31.2, 'work', 3), p => stand(p, 41.95, 32.6, 40.9, 32.75, 'phone', 6, 'Trust transport, Boothby speaking.'), p => done('bus8') ? stand(p, 42.5, 29.75, 42.5, 31, 'inspect', 5) : stand(p, 43.6, 31.45, 43.6, 30, 'inspect', 5)],
    gus:[p => stand(p, 48.62, 36.05, 49.3, 36.05, 'idle', 9), p => stand(p, 45.95, 36.82, 45.9, 37.6, 'point', 5), p => stand(p, 45.95, 35.8, 45.3, 35.8, 'inspect', 5), p => stand(p, 53.2, 29.7, 56, 24, 'idle', 12, 'Look at that grass.')],
    merrick:[p => stand(p, 40.95, 27.6, 42, 27.6, 'work', 7), p => stand(p, 49.05, 27.6, 48, 27.6, 'fix', 7), p => stand(p, 43.9, 31.6, 43.6, 30.6, 'idle', 5, 'Two sugars, Cyril.'), p => stand(p, 41.7, 35.1, 41.7, 34.4, 'work', 4)] };
  // whoever has nothing to do: at the desk most of the time, now and then something else; dinner together at noon
  function think(p){ if (p.day !== 'in') return; const id = p.id, m = G.dayMin(), D = DESK[id], T0 = TABLE[id]; p.n = (p.n || 0) + 1;
    if (m >= 300 && m < 330) { sit(p, T0.slice(0, 3), T0.slice(3), .46, 331 - m); return; }
    if (p.n % 2) sit(p, D.at, D.st, D.h || .46, rnd(22, 40)); else DO[id][Math.floor(Math.random() * DO[id].length)](p); if (Math.random() < .3 && X.inLodge(G.owner.o.position)) p.do({ k:'call', f:() => p.say(G.pick(LINES[id])) }); }
  const busOn = () => done('bus8') && G.bus && G.bus.on && !G.bus.come;
  // they come: off the bus, one after another, or on foot along the pavement; and go the same way
  X.arrive = (id, k, byBus) => { const p = person(id); if (id === 'gus' && G.gusBusy()) return; p.drop(); p.day = 'come'; p.show(true); if (byBus) { p.put(DOOR[0], DOOR[1], Math.PI); } else p.put(FAR[0] - k * .9, FAR[1], -Math.PI / 2); p.wait = byBus ? 0 : k * 2.2; const D = DESK[id]; p.do(p.go(...D.st), { k:'call', f:() => { if (p.day === 'come') p.day = 'in'; } }); };
  X.atDesk = () => { for (const id of team()) { const p = person(id); if (id === 'gus' && G.gusBusy()) continue; p.drop(); p.day = 'in'; p.show(true).put(...DESK[id].st, 0); } };
  const off = p => { p.drop(); p.day = 'off'; p.show(false); p.put(...FAR); };
  // who still has to get on before the bus leaves; the driver goes last
  X.toBus = () => { let n = 0; for (const id of team()) { const p = P[id]; if (!p || p.day === 'off' || p.day === 'aboard') continue; n++; if (p.day !== 'go') { p.day = 'go'; p.wait = 0; if (p.act && ['go', 'work', 'face'].includes(p.act.k)) p.drop(); else p.q.length = 0; p.do(p.go(DOOR[0], DOOR[1]), { k:'call', f:() => { p.day = 'aboard'; p.show(false); G.sfxAt('tap', ...DOOR, .4); } }); } } return n; };
  X.offBus = driver => { let k = 0; const l = team().filter(id => !P[id] || ['off', 'aboard'].includes(P[id].day)); for (const id of l) { if (id === 'merrick' && !driver) continue; const at = k++; X.landing = X.landing || []; X.landing.push([id, at]); } X.landT = 0; };
  X.allOff = () => { for (const id in P) off(P[id]); };
  function day(dt){ if (!X.on) return; const L = team(), clo = S().day && S().day.closing, m = G.dayMin(), n = G.dayNo();
    if (X.landing && X.landing.length && (X.landT -= dt) <= 0) { X.landT = 1.1; X.arrive(X.landing.shift()[0], 0, true); }
    if (clo) { if (busOn()) { if (clo.shut) X.allOff(); } else for (const id of L) { const p = P[id]; if (!p || p.day === 'off') continue; if (clo.shut) { off(p); continue; } walkOff(p); } X.dayN = -1; return; }
    if (!S().tutDone || !L.length) return;
    if (X.dayN !== n) { const first = X.dayN === undefined; X.dayN = n; X.foot = []; if (!busOn()) { if (first && m > 25) X.atDesk(); else if (m < 500) X.foot = L.slice(); } else if (first && m > 25 && G.bus.home()) X.atDesk(); }
    // somebody new, or the lodge opened in the middle of the day: on foot
    if (X.foot && X.foot.length && (X.footT = (X.footT || 0) - dt) <= 0) { X.footT = 1.6; X.arrive(X.foot.shift(), 0, false); }
    if (!busOn() && m > 583) for (const id of L) if (P[id] && P[id].day === 'in') walkOff(P[id]);
    // Gus is one man: while he looks in at the works he is not in his chair
    const g = P.gus; if (g && G.gusBusy()) { if (g.day !== 'off') off(g); g.out = true; } else if (g && g.out && m < 560 && !X.here(G.owner.o.position)) { g.out = false; g.drop(); g.day = 'in'; g.show(true).put(...DESK.gus.st, 0); }
    if (g && !P.gus.c.o.visible && g.day === 'off' && m < 560 && !G.gusBusy() && !g.out && !(X.foot || []).includes('gus') && !(X.landing || []).length && (!busOn() || G.bus.home())) X.arrive('gus', 0, false); }
  function walkOff(p){ if (p.day === 'off' || p.day === 'go') return; p.day = 'go'; if (p.act && ['go', 'work', 'face'].includes(p.act.k)) p.drop(); else p.q.length = 0; p.do(p.go(...FAR), { k:'call', f:() => off(p) }); }

  /* ------------------------------------------------------------- the chairman's desk, the deed, the small things */
  const once = (k, f) => { const s = T().told ||= {}; if (s[k]) return; s[k] = 1; f(); };
  function rings(dt){ const r = G.M.rings.trust8; if (!r) return; const on = done('lodge8') && P.gus && P.gus.day === 'in', o = G.owner.o.position, near = on && Math.hypot(o.x - r.x, o.z - r.z) < .55; r.g.visible = !!on; if (!near) { X.held = 0; X.armed = true; r.prog.visible = false; return; } if (!X.armed || G.cardOpen() || !G.ownerStill()) { X.held = 0; r.prog.visible = false; return; } X.held = (X.held || 0) + dt; r.prog.visible = true; G.setArc(r, X.held / .7); if (X.held > .7) { X.armed = false; X.held = 0; r.prog.visible = false; G.story({ kind:'trusthouse' }); } }
  X.step = dt => { const s = S(); if (!X.on) { ask(dt); return; } ask(dt); day(dt); X.site.step(dt); rings(dt); show();
    if (X.hands) { const m = 420 + G.dayMin(), a = m / 60 * Math.PI / 6, b = m % 60 * Math.PI / 30; X.hands[0].rotation.z = -a; X.hands[1].rotation.z = -b; }
    if (X.smokeAt && done('lodge8') && G.cold() && P.edith && P.edith.day === 'in' && (X.smT = (X.smT || 0) - dt) <= 0) { X.smT = .4; G.smoke(X.smokeAt.x, X.smokeAt.y, X.smokeAt.z, '#c9c7c2'); }
    if (done('lodge8') && !G.cardOpen() && !s.day.closing) { const o = G.owner.o.position; if (X.inLodge(o) && P.edith && P.edith.day === 'in') once('edith', () => G.story({ kind:'trustedith' })); } };
  // Gus asks once, at Level 8, when the morning's first rush is over; after "not now" the deed lies in the office (Finance)
  let askT = 0; function ask(dt){ const s = S(), t = T(); if (s.level < 8 || deed() || t.no || !s.tutDone || (s.day && s.day.closing) || G.cardOpen() || !G.ready8()) { askT = 0; return; } const m = G.dayMin(); if (m < 45 || m > 520 || (m >= 300 && m < 330)) return; if ((askT += dt) > 6) { askT = -30; G.story({ kind:'trustdeed' }); } }

  /* ------------------------------------------------------------- cards and pages */
  const say = (t, i = 0) => `<div class="say"${i ? ` style="animation-delay:${i * .45}s"` : ''}>${t}</div>`, kv = rows => `<div class="kv">${rows.map(([a, b]) => `<span>${a}</span><span>${b}</span>`).join('')}</div>`, who = (id, sub) => G.who(id, sub), ok = t => G.next(t);
  const list = () => HOUSES.map(h => [h.name, done(h.id) ? 'Stands' : S().level < h.lv ? `From Level ${h.lv}` : X.going(h.id) ? 'Being built' : m1(h.price - (S().padPaid[h.id] || 0))]);
  X.going = id => !!(G.works && G.works.going && G.works.going(id));
  const CARD = {
    trustdeed:B => { B.innerHTML = `${who('gus', 'Retired, in his good coat, with a roll of paper under one arm')}${say('"Your grandad had a drawer he never showed anybody. This was in it: the meadow past the offices, a doctor\'s house, and a bus. He wrote the name on top himself. The Ashford Trust."')}${say('"A works should give the valley something back, boss. You pay for the houses as you can. Five dollars in every hundred of the profit keeps them running, and in a bad week nothing. I will sit in the chair, if you will have me."', 1)}
      ${kv([['The land, wall, hedge and drive', G.fmt(40000)], ['Trust Lodge', G.fmt(50000)], ['Workers\' bus and its stand', G.fmt(45000)], ['Later', 'Dispensary, hospital, school'], ['Running it', '5% of each week\'s profit, never in a loss week']])}<button class="btn primary" data-deed type="button" style="width:100%;margin-top:10px;min-height:44px">Sign the deed</button><button class="btn" data-later type="button" style="width:100%;margin-top:6px;min-height:40px">Not now</button>`;
      B.querySelector('[data-deed]').onclick = () => { sign(); G.nextCard(); }; B.querySelector('[data-later]').onclick = () => { T().no = 1; G.save(); G.toast('The deed lies in the office, on the Finance page. Gus is in no hurry.', ''); G.nextCard(); }; },
    trustedith:B => { S().met.edith = true; S().met.cyril = true; B.innerHTML = `${who('edith', 'Trust Secretary, behind the front desk')}${say('"Edith Lorne. I kept the parish books for eleven years, and nobody ever read them. Mr. Mallory reads mine every morning. Out loud."')}${say('"He is through there, with his feet on the fender. Mr. Boothby has the window on the stand: he has a timetable and no bus, and he will tell you about it."', 1)}${kv([['Gus Mallory', 'Chairman, the room at the back'], ['Cyril Boothby', 'Transport clerk'], ['Next', done('bus8') ? 'The dispensary, at Level 10' : `The bus and its stand, ${G.fmt(45000)}`]])}${ok('Good morning, Miss Lorne')}`; },
    trustbus:B => { S().met.merrick = true; B.innerHTML = `${who('merrick', 'Bus driver, wiping his hands')}${say('"Joe Merrick. I drove the Hollin bus till they stopped it. She is from the same shed: a coat of paint, a new clutch, and she knows every bend in the valley."')}${say('"I bring them for seven, whatever is falling out of the sky, and at five I am at the gate. Twenty-odd seats and a strap for the tall ones."', 1)}${kv([['Morning', 'The crew steps off at the works gate at 07:00'], ['Evening', 'The bus waits across the road at 17:00'], ['The night crew', 'On foot until the late bus (Level 10)']])}${ok('Mind the step, Joe')}`; },
    trusthouse:B => { const t = T(), c = S().day && S().day.came; B.innerHTML = `${who('gus', 'Chairman of the Ashford Trust')}${say(`"${G.pick(LINES.gus)}"`)}${kv([...list(), ['Given to the Trust so far', G.fmt(t.sh || 0)], ['Last Friday\'s share', t.wk === undefined ? 'The first on Friday' : t.wk ? `${G.fmt(t.wk)}, 5% of ${G.fmt(t.wp)}` : 'Nothing: no profit that week'], ...(c ? [['The crew this morning', X.cameSay(c)]] : [])])}${ok('Back to work')}`; },
  };
  function sign(){ X.signDeed(); G.sfx('stamp'); G.toast('Signed. The Ashford Trust has its first page. The meadow lies east along Mill Road, past the offices: its price plate is on the pavement.', 'gold'); G.save(); G.render(); }
  X.card = (kind, B) => { if (!CARD[kind]) return false; CARD[kind](B); return true; };
  // "by 07:06, on foot in the rain": how the crew came this morning
  X.cameSay = c => `${c.by === 'bus' ? 'By bus' : 'On foot'}, ${c.m ? `at work by 07:${String(c.m).padStart(2, '0')}${c.wx ? ` (${c.wx})` : ''}` : 'on time'}`;
  // the page in the office (Finance)
  X.finance = icon => { const s = S(), t = T(); if (s.level < 8) return ''; const h = (a, b, body) => `<div class="dept"><div class="dept-h"><span class="ic">${icon}</span><div><b>The Ashford Trust</b><small>${a}</small></div><span class="cap${b === 'Signed' ? ' ok' : ''}">${b}</span></div>${body}</div>`;
    if (!deed()) return h('Land and houses for the valley. Gus Mallory in the chair.', 'Deed ready', `${kv([['The land, the lodge and the bus', G.fmt(135000)], ['Running it', '5% of each week\'s profit, never in a loss week']])}<div style="padding:0 11px 11px"><button class="btn primary" type="button" data-trustdeed style="width:100%;min-height:42px">Read the deed</button></div>`);
    return h('Chairman: Gus Mallory', 'Signed', kv([...list(), ['Given so far', G.fmt(t.sh || 0)], ['Last Friday\'s share', t.wk === undefined ? 'The first on Friday' : t.wk ? G.fmt(t.wk) : 'Nothing: no profit that week']])); };
  X.wire = B => { const b = B.querySelector('[data-trustdeed]'); if (b) b.onclick = () => { G.closeOffice(); G.story({ kind:'trustdeed' }); }; };
  X.labels = lab => { if (!X.on) return; const o = G.owner.o.position; if (!X.here(o)) return; for (const id in P) { const p = P[id], q = p.c.o.position; if (!p.c.o.visible) continue; const y = 2.0 + (G.tagLift ? G.tagLift(p.c) : 0); if (p.c.say && p.c.say.until > G.T) lab('btr' + id, `<div class="bubble">${p.c.say.text}</div>`, q.x, y + .35, q.z); else if (Math.hypot(q.x - o.x, q.z - o.z) < 5.5) lab('ttr' + id, `<div class="tagw"><span class="lv" style="background:#8fbf9a;color:#1b1408">${G.nameOf(id).split(' ')[0].toUpperCase()}</span><span>${G.roleOf(id)}</span></div>`, q.x, y, q.z); }
    if (done('lodge8') && !X.inLodge(o)) lab('trlodge', '<div class="mtag"><b>Trust Lodge</b>The Ashford Trust</div>', 45, 4.6, LODGE[3]); };
  return X;
}
