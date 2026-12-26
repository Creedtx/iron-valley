// BUILD 0.73: NOTHING STANDS IN THE VALLEY THAT THE OWNER HAS NOT PAID FOR AND SEEN BUILT.
// One list and one rule for every building, machine and piece of ground from Level 8 on. A thing on the list is first a
// plot marked out with lime and pegs, with a price board and a price plate; when the plate is paid Big Tom's men come and
// put it up; only when they are done does it stand, work, stop people and count for anything. The levels ask done(id).
// Nothing here reads game.js: what is shared comes in as G.

/* ================================================================= the list
   id     also its name in S.restored (done) and S.wk (under way: seconds worked)
   lv     the level that offers it; needs: what must stand first; when: anything else that must be so
   req    the level cannot be finished without it: the guiding arrow leads there
   box    the ground it takes; h its height; kind: hall | machine | track | yard | mast
   at     the price plate; from: where the men step onto the plot (else the plate); far: a site beyond the works' own ways
   name   as on the board; it: as in a sentence ('the furnace house'); up: what the owner is told when it stands */
export const WORKS = [
  // ---- Level 8, Steel Works
  { id:'siding8', lv:8, req:1, name:'Railway siding and raw bays', it:'the siding', price:30000, secs:45, kind:'track', line:[-46, -21.9, 2], box:[-12.4, -20.6, -1.6, -16.8], at:[-16.2, -2.9], from:[-13.05, -13.4], men:3, icon:'truck', note:'Lease the railway strip: scrap and ore come by train',
    up:'The siding is laid behind the back fence, and the scrap and ore bays stand beside it. No. 7 "Valley Belle" is on the timetable from today.' },
  { id:'melt8', lv:8, req:1, needs:['siding8'], name:'Furnace house', it:'the furnace house', price:55000, secs:70, kind:'hall', wall:'brick', h:5.2, box:[-25.0, -17.5, -15.5, -8.5], at:[-19.0, -2.9], from:[-16.4, -6.6], men:3, icon:'gear', note:'Brick walls, a tall stack, a cooling bed and the ore conveyor',
    up:'The furnace house stands, stack and all, with its cooling bed and the ore conveyor. It wants the heavy-duty supply before it can be lit.' },
  // ---- Level 9, Assembly Plant: on the old dairy plot, bought in Level 8
  { id:'shed9', lv:9, req:1, name:'Assembly shed', it:'the assembly shed', price:140000, secs:70, kind:'hall', wall:'steel', h:4.2, box:[26.8, -2.3, 37.4, 6.3], at:[22.9, 2.6], from:[25.7, -1.6], men:3, sign:[25.7, 7.0, 0], pile:[27.6, 7.4], icon:'gear', note:'A steel shed on the old dairy plot, a gate and a fence round it',
    up:'The assembly shed stands on the old dairy plot, through the new gate in the east fence. Inside it is empty: the valve bench comes next.' },
  { id:'bench9', lv:9, req:1, needs:['shed9'], name:'Valve bench and racks', it:'the valve bench', price:85000, secs:40, kind:'machine', h:1.9, box:[33.5, -2.0, 35.05, 2.2], at:[31.6, 3.0], men:2, icon:'wrench', note:'Two pipes and a tool make a valve',
    up:'The valve bench is bolted down between its two racks. Two pipes and a tool make a valve: it wants an operator.' },
  { id:'cabin9', lv:9, req:1, needs:['shed9'], name:'Mess No. 2', it:'the second mess', price:45000, secs:45, kind:'hall', wall:'wood', h:2.6, box:[28.4, 7.6, 35.2, 10.6], at:[26.6, 9.4], from:[27.5, 11.35], men:2, sign:[36.4, 9.6, 0], pile:[36.6, 11.1], icon:'cup', note:'A timber cabin with four tables for the shed\'s people',
    up:'Mess No. 2 is open: four tables and a heater, a minute from the bench.' },
  { id:'roof9', lv:9, req:1, name:'Roof over the coil bay', it:'the coil bay\'s roof', price:25000, secs:30, kind:'frame', h:2.7, box:[9.2, -4.4, 12.2, 1.9], at:[8.3, 2.7], men:2, sign:[12.9, 2.6, 0], icon:'window', note:'Tin on four posts: the steel stays dry',
    up:'The coil bay has a tin roof. The steel stays dry from now on.' },
  // ---- Level 10, Night Shift
  { id:'clock10', lv:10, req:1, name:'Clocking-on clock', it:'the clocking-on clock', price:25000, secs:20, kind:'machine', h:1.7, box:[2.25, 10.95, 3.1, 11.65], at:[3.9, 10.2], men:1, icon:'wait', note:'Days 7 till 5, nights 6 till 6: every hand on a card',
    up:'The clocking-on clock hangs by the gate, its lamp above it.' },
  ...[['by the timber stacks', [-9.55, 11.75], [-9.0, 10.7]], ['behind the workshop', [16.25, -11.4], [15.4, -10.6]], ['by the lorry gate', [23.3, 11.55], [22.3, 10.9]], ['in the forklift yard', [-25.45, 2.45], [-24.6, 3.0]]].map(([w, [x, z], at], i) => (
    { id:'tower' + (i + 1), lv:10, req:1, name:`Floodlight tower ${w}`, it:`the floodlight tower ${w}`, price:110000, secs:24, kind:'mast', h:7.4, box:[x - .4, z - .4, x + .4, z + .4], at, men:2, icon:'bulb', note:'Four towers light the yard for a night shift' })),
  // ---- Level 11, Quality Lab
  { id:'lab11', lv:11, req:1, name:'Laboratory', it:'the laboratory', price:950000, secs:75, kind:'hall', wall:'brick', h:3.6, box:[-37.6, .9, -28.6, 8.1], at:[-24.8, 5.3], from:[-27.4, 5.3], men:3, sign:[-27.6, 9.4, 0], pile:[-36.4, 10.0], icon:'gear', note:'The west strip from Abel Thorne, a gate, and four brick walls',
    up:'The laboratory stands on the west strip, whitewashed and empty. The lathe and the test rig come next.' },
  { id:'lathe11', lv:11, req:1, needs:['lab11'], name:'Precision lathe', it:'the precision lathe', price:650000, secs:40, kind:'machine', h:1.8, box:[-35.4, 1.9, -31.8, 3.2], at:[-33.6, 5.2], men:2, icon:'gear', note:'One beam makes one precision part',
    up:'The precision lathe is in and level to a hair. One beam makes one part.' },
  { id:'rig11', lv:11, req:1, needs:['lab11'], name:'Test rig and calibration bench', it:'the test rig', price:450000, secs:35, kind:'machine', h:2.2, box:[-31.2, 1.9, -29.4, 2.9], at:[-30.4, 5.2], men:2, icon:'eye', note:'Every part tested, graded and stamped',
    up:'The test rig is up and its needles stand on zero: A, B or reject, nothing leaves without a stamp.' },
  // ---- Level 12, Export Depot
  { id:'meadow12', lv:12, req:1, name:'Meadow yard and export siding', it:'the meadow yard and its siding', price:1800000, secs:60, kind:'track', line:[28.9, -20.6, 62], box:[37.6, -18.6, 60.6, -12.4], at:[31.5, -4.5], from:[31.5, -7.4], men:3, sign:[35.4, -7.0, 0], icon:'truck', note:'Lady Ashcombe lets the meadow: gravel, a gate and a siding',
    up:'The meadow is a yard: gravel, a fence, a gate behind the shed and a siding of its own along the main line.' },
  { id:'pack12', lv:12, req:1, needs:['meadow12'], name:'Goods canopy and packer', it:'the goods canopy with its packer', price:1600000, secs:50, kind:'frame', h:3.4, box:[29.7, -18.7, 37.5, -13.2], at:[31.6, -11.6], men:3, sign:[28.6, -12.7, 0], pile:[38.9, -12.0], icon:'boxes', note:'A roofed rack, and the machine that packs ten to a box',
    up:'The goods canopy is up, the packer under it: ten goods to a container.' },
  { id:'hut12', lv:12, req:1, needs:['meadow12'], name:'Dispatch hut', it:'the dispatch hut', price:400000, secs:35, kind:'hall', wall:'wood', h:2.5, box:[33.6, -11.4, 36.6, -8.8], at:[32.3, -7.4], men:2, sign:[38.4, -8.0, 0], pile:[38.6, -9.6], icon:'clip', note:'Three hooks on the wall: dock 1, dock 2, the train',
    up:'The dispatch hut has its board and three hooks: dock 1, dock 2 and the train.' },
  { id:'crane12', lv:12, req:1, needs:['meadow12'], name:'Container crane', it:'the container crane', price:2600000, secs:60, kind:'mast', h:9.6, box:[48.9, -22.4, 55.1, -12.8], at:[46.6, -10.4], stand:1, near:[46.0, -12.35], men:3, sign:[56.8, -10.6, 0], icon:'gear', note:'A gantry on rails: it lifts the boxes onto the train',
    up:'The container crane stands on its rails, chained down till you give the word.' },
];

/* ================================================================= plates that were there before: who puts those up, and how long it takes.
   They keep their own price and place in game.js; from Level 8 on nothing drops out of the sky when it is paid. */
export const JOBS = {
  bus:{ it:'the bus shelter', secs:20, kind:'frame', box:[.3, 12.75, 2.7, 13.85], h:2.1, men:2 },
  hd:{ it:'the heavy-duty supply', secs:30, kind:'machine', box:[-29.5, -15.0, -26.3, -11.0], h:2.2, men:2, from:[-25.7, -6.4], needs:['melt8'], req:1, plot:1 },
  shutters:{ it:'the storm shutters', secs:22, kind:'men', box:[27.2, 5.9, 36.8, 6.4], h:3, men:2, needs:['shed9'] },
  conv1:{ it:'conveyor 1', secs:14, kind:'machine', box:[30.7, -1.85, 33.6, -1.35], h:.8, men:1, needs:['bench9'] },
  conv2:{ it:'conveyor 2', secs:14, kind:'machine', box:[30.7, 1.35, 33.6, 1.85], h:.8, men:1, needs:['bench9'] },
  conv3:{ it:'conveyor 3', secs:16, kind:'machine', box:[29.7, 3.75, 34.55, 4.25], h:.8, men:2, needs:['bench9'] },
  gallery:{ it:'the visitors\' gallery', secs:25, kind:'machine', box:[-37.35, 4.1, -36.05, 7.85], h:1.2, men:2, from:[-34.5, 6.0], stand:[4.1, 6.2], needs:['lab11'] },
  ncanteen:{ it:'the night canteen', secs:20, kind:'men', box:[-12.0, -8.6, -10.2, -7.9], h:2, near:[-11.4, -7.2], men:2 },
  tflood:{ it:'the terminal\'s floodlights', secs:30, kind:'mast', h:7.4, box:[43.9, -11.5, 44.8, -10.6], men:2 },
};
const byId = new Map(WORKS.map(w => [w.id, w]));
export const workOf = id => byId.get(id) || JOBS[id] || null;

// what lies wholly in the boxes (seen from above; a floor that runs on past them stays) cut out of a model's meshes as pieces of their own, which can be hidden and shown: several machines are often one mesh
export function cutOut(THREE, root, boxes){ const out = [], v = new THREE.Vector3(), todo = []; root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh && o.geometry.index) todo.push(o); });
  for (const o of todo) { const geo = o.geometry, ix = geo.index, pos = geo.attributes.position, A = [], B = []; for (let i = 0; i < ix.count; i += 3) { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(pos, ix.getX(i + k)).applyMatrix4(o.matrixWorld); a = Math.min(a, v.x); b = Math.min(b, v.z); c = Math.max(c, v.x); d = Math.max(d, v.z); } (boxes.some(q => a > q[0] && c < q[2] && b > q[1] && d < q[3]) ? A : B).push(ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)); }
    if (!A.length) continue; if (!B.length) { if (o.visible) out.push(o); continue; }
    const part = list => { const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(list); g.boundingBox = geo.boundingBox; g.boundingSphere = geo.boundingSphere; return g; }, q = new THREE.Mesh(part(A), o.material); q.name = o.name + '_cut'; q.castShadow = o.castShadow; q.receiveShadow = o.receiveShadow; Object.assign(q.userData, o.userData); o.geometry = part(B); o.add(q); out.push(q); }
  return out; }

/* ================================================================= the works themselves */
export function makeWorks(G){
  const { THREE } = G, S = () => G.S, sites = new Map(), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), HOOK = {}, X = { HOOK };
  const all = () => G.PADS.filter(p => p.work), pad = id => G.PADS.find(p => p.id === id);
  // every line of the list becomes a price plate among the others
  for (const w of WORKS) G.PADS.push({ id:w.id, label:w.name, price:w.price, at:w.at, icon:w.icon || 'gear', note:w.note, lv:w.lv, work:w, after:s => s.level >= w.lv && (!w.when || w.when(s)) });
  for (const p of G.PADS) if (JOBS[p.id] && !p.work) { const w = p.work = Object.assign(JOBS[p.id], { id:p.id, lv:p.lv, at:p.at, name:p.label, price:p.price }); w.it = w.it || p.label.toLowerCase(); }
  const done = X.done = id => !!S().restored[id], going = X.going = id => S().wk[id] !== undefined && !done(id), ready = p => (p.work.needs || []).every(done);
  // may the plate be shown: its level, what must stand first, and nobody at work on it yet
  X.open = p => !p.work || (ready(p) && !going(p.id));
  const paid = p => S().padPaid[p.id] || 0, frac = id => clamp((S().wk[id] || 0) / workOf(id).secs, 0, 1); X.frac = frac;
  // a save from before the rule keeps all it has: everything its levels had put up counts as paid and built
  X.old = (s, had) => { if (had) { for (const k in s.wk) if (!workOf(k) || s.restored[k]) delete s.wk[k]; return; } s.wk = {}; for (const w of WORKS) if (w.lv <= s.level && !(HOOK[w.id] && HOOK[w.id].had && !HOOK[w.id].had(s))) s.restored[w.id] = true; };

  /* ------------------------------------------------------------- what is seen: pegs and a board, then scaffold and men */
  const mat = () => X.m || (X.m = { lime:new THREE.MeshBasicMaterial({ color:'#eee9dc', transparent:true, opacity:.8, depthWrite:false }), peg:G.std('#8a6a45', .9), cap:G.std('#d9622b', .7), pole:G.std('#8d9499', .5, .5), plank:G.std('#a5814f', .9), brick:G.std('#7a4632', .92), steel:G.std('#71808a', .6, .35), wood:G.std('#8a6440', .9), sheet:G.std('#4d6152', .95), conc:G.std('#a7a198', .95), sand:G.std('#b79a63', 1), dark:G.std('#33373a', .7, .3) });
  const Bx = () => X.b || (X.b = new THREE.BoxGeometry(1, 1, 1));
  const cube = (g, m, w, h, d, x, y, z, ry = 0) => { const q = new THREE.Mesh(Bx(), m); q.scale.set(w, h, d); q.position.set(x, y, z); q.rotation.y = ry; q.castShadow = q.receiveShadow = true; g.add(q); return q; };
  // many bars of one sort in one drawing, in the order they go up: count says how many are there yet
  const bars = (g, m, list) => { const im = new THREE.InstancedMesh(Bx(), m, Math.max(1, list.length)), M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); list.forEach(([w, h, d, x, y, z, rx = 0, ry = 0, rz = 0], i) => { M4.compose(new THREE.Vector3(x, y, z), q.setFromEuler(e.set(rx, ry, rz)), new THREE.Vector3(w, h, d)); im.setMatrixAt(i, M4); }); im.userData.n = list.length; im.frustumCulled = false; im.castShadow = true; g.add(im); return im; };
  const group = () => { const g = new THREE.Group(); g.userData.dyn = true; G.world.add(g); return g; };
  const boardAt = w => w.sign || [w.box[0] + .9, w.box[3] + .12, 0];
  function plot(p){ const w = p.work, g = group(), m = mat(), [x0, z0, x1, z1] = w.box, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, line = (W, D, x, z) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(W, D), m.lime); q.rotation.x = -Math.PI / 2; q.position.set(x, .03, z); q.renderOrder = 1; g.add(q); };
    if (w.kind !== 'mast' || w.near) { line(x1 - x0, .1, cx, z0); line(x1 - x0, .1, cx, z1); line(.1, z1 - z0, x0, cz); line(.1, z1 - z0, x1, cz); }
    for (const [x, z] of w.kind === 'mast' && !w.near ? [[cx, cz]] : [[x0, z0], [x1, z0], [x0, z1], [x1, z1]]) { cube(g, m.peg, .07, .5, .07, x, .25, z); cube(g, m.cap, .085, .12, .085, x, .47, z); }
    const [bx, bz, ry] = boardAt(w), s = new THREE.Group(); s.position.set(bx, 0, bz); s.rotation.y = ry; for (const x of [-.85, .85]) cube(s, m.peg, .08, 1.2, .08, x, .6, 0);
    const f = G.board(G.textTex([[p.label.toUpperCase(), p.label.length > 22 ? 25 : 33, 36], [`TO BE BUILT · ${G.fmt(p.price)}`, 25, 78, 600], ['PAY AT THE PLATE · BIG TOM & SONS', 17, 112, 500]], 420, 132, { bg:'#f1e8d2', fg:'#2b2118', border:'#8a3b1b', bw:6 }), 2.2, .69); f.position.set(0, 1.14, .05); f.rotation.x = -.5; s.add(f); cube(s, m.peg, 2.26, .74, .04, 0, 1.12, .02).rotation.x = -.5; g.add(s); return g; }

  /* the site at work. Each kind has its own look, all of it grows with the share of the work that is done */
  const LOOK = {
    hall(g, w){ const m = mat(), [x0, z0, x1, z1] = w.box, h = w.h || 4, W = x1 - x0, D = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, poles = [], planks = [], o = .42, nx = Math.max(2, Math.round(W / 2.3)), nz = Math.max(2, Math.round(D / 2.3)), lifts = Math.max(1, Math.round(h / 1.9)), ly = h / lifts;
      for (let k = 0; k < lifts; k++) { const y = ly * (k + .5); for (let i = 0; i <= nx; i++) for (const z of [z0 - o, z1 + o]) poles.push([.055, ly, .055, x0 - o + (W + 2 * o) * i / nx, y, z]); for (let i = 1; i < nz; i++) for (const x of [x0 - o, x1 + o]) poles.push([.055, ly, .055, x, y, z0 - o + (D + 2 * o) * i / nz]);
        const t = ly * (k + 1); for (const z of [z0 - o, z1 + o]) { poles.push([W + 2 * o, .045, .045, cx, t, z]); planks.push([W + 2 * o, .04, .34, cx, t - .06, z + (z < cz ? .16 : -.16)]); } for (const x of [x0 - o, x1 + o]) { poles.push([.045, .045, D + 2 * o, x, t, cz]); planks.push([.34, .04, D + 2 * o, x + (x < cx ? .16 : -.16), t - .06, cz]); } }
      const P = bars(g, m.pole, poles), B = bars(g, m.plank, planks), wm = m[w.wall || 'steel'], walls = [[W, .2, cx, z0 + .1], [W, .2, cx, z1 - .1], [.2, D, x0 + .1, cz], [.2, D, x1 - .1, cz]].map(([a, d, x, z]) => cube(g, wm, a, 1, d, x, .5, z)), slab = cube(g, m.conc, W, .06, D, cx, .03, cz);
      const nb = Math.max(2, Math.round(W / 2.6)), beams = []; for (let i = 0; i <= nb; i++) beams.push([.12, .16, D, x0 + .15 + (W - .3) * i / nb, h + .02, cz]); const R = bars(g, m.steel, beams);
      return f => { slab.scale.z = D * clamp(f / .12, .05, 1); const s = clamp((f - .06) / .5, 0, 1), y = clamp((f - .14) / .56, .01, 1) * h; P.count = Math.ceil(poles.length * s); B.count = Math.ceil(planks.length * s); for (const q of walls) { q.scale.y = y; q.position.y = y / 2; } R.count = Math.ceil(beams.length * clamp((f - .68) / .28, 0, 1)); }; },
    machine(g, w){ const m = mat(), [x0, z0, x1, z1] = w.box, h = w.h || 2, W = x1 - x0, D = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, crate = new THREE.Group(); g.add(crate); crate.position.set(cx, 0, cz); const cw = Math.max(.9, W * .82), cd = Math.max(.8, D * .82), sides = [];
      cube(g, m.conc, W, .05, D, cx, .025, cz); for (const [a, d, x, z] of [[cw, .06, 0, cd / 2], [cw, .06, 0, -cd / 2], [.06, cd, cw / 2, 0], [.06, cd, -cw / 2, 0]]) sides.push(cube(crate, m.wood, a, h * .86, d, x, h * .43 + .08, z)); const lid = cube(crate, m.plank, cw + .1, .06, cd + .1, 0, h * .86 + .1, 0);
      const cover = cube(g, m.sheet, W * .72, h * .8, D * .72, cx, h * .4 + .06, cz), legs = []; for (const s of [-1, 1]) for (const d of [-1, 1]) legs.push([.07, h + 1.1, .07, cx + s * (W / 2 + .1), (h + 1.1) / 2, cz + d * .32, d * -.24, 0, 0]); legs.push([W + .5, .12, .1, cx, h + 1.05, cz]); const F = bars(g, m.pole, legs), hook = cube(g, m.dark, .16, .22, .16, cx, h + .8, cz), rope = cube(g, m.dark, .025, .5, .025, cx, h + .9, cz);
      return f => { const open = clamp((f - .3) / .12, 0, 1); F.count = f > .06 ? legs.length : 0; hook.visible = rope.visible = f > .1; const dip = .35 + .3 * Math.sin(G.T * .8); hook.position.y = h + .95 - dip; rope.scale.y = dip; rope.position.y = h + 1.02 - dip / 2; lid.visible = f < .3; crate.visible = open < 1; for (const q of sides) { q.scale.y = h * .86 * (1 - open) + .01; q.position.y = q.scale.y / 2 + .08; } cover.visible = f > .3; }; },
    track(g, w){ const m = mat(), [a, z, b] = w.line, sl = [], ra = []; for (let x = a; x < b; x += .7) sl.push([.18, .1, 2, x, .05, z]); for (let x = a; x < b; x += 3) for (const d of [-.72, .72]) ra.push([Math.min(3, b - x), .12, .08, x + Math.min(3, b - x) / 2, .16, z + d]); const A = bars(g, m.wood, sl), B = bars(g, m.steel, ra); let c = null;
      if (w.box) { const [x0, z0, x1, z1] = w.box; c = cube(g, m.conc, x1 - x0, .07, z1 - z0, (x0 + x1) / 2, .035, (z0 + z1) / 2); c.userData.d = z1 - z0; }
      return f => { A.count = Math.ceil(sl.length * clamp(f / .55, 0, 1)); B.count = Math.ceil(ra.length * clamp((f - .2) / .6, 0, 1)); if (c) c.scale.z = c.userData.d * clamp((f - .3) / .6, .02, 1); }; },
    yard(g, w){ const m = mat(), [x0, z0, x1, z1] = w.box, W = x1 - x0, D = z1 - z0, st = cube(g, m.conc, W, .02, D, (x0 + x1) / 2, .012, (z0 + z1) / 2), heap = new THREE.Mesh(new THREE.ConeGeometry(1.3, 1.1, 9), m.conc); heap.castShadow = true; heap.position.set(x1 - 2, .5, z1 - 1.6); g.add(heap);
      return f => { st.scale.x = W * clamp(f, .03, 1); st.position.x = x0 + st.scale.x / 2; const k = 1 - .7 * f; heap.scale.setScalar(k); heap.position.y = .55 * k; }; },
    // a tower or a crane goes up by itself, bolt by bolt: the level draws it (HOOK.grow)
    mast(g, w){ return f => { const H = HOOK[w.id]; if (H && H.grow) H.grow(clamp((f - .04) / .92, 0, 1)); }; },
    men(){ return () => {}; },
    // posts, rails and rafters, nothing between them: a canopy, a shelter
    frame(g, w){ const m = mat(), [x0, z0, x1, z1] = w.box, h = w.h || 2.6, W = x1 - x0, D = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, nx = Math.max(1, Math.round(W / 3)), a = []; for (let i = 0; i <= nx; i++) for (const z of [z0, z1]) a.push([.09, h, .09, x0 + W * i / nx, h / 2, z]); for (const z of [z0, z1]) a.push([W, .09, .09, cx, h, z]); for (let i = 0, n = Math.max(2, Math.round(W / 1.1)); i <= n; i++) a.push([.08, .1, D, x0 + W * i / n, h + .08, cz]); const P = bars(g, m.pole, a), n = Math.max(2, Math.round(W / .9)), b = []; for (let i = 0; i < n; i++) b.push([W / n - .02, .03, D, x0 + W * (i + .5) / n, h + .16, cz]); const Q = bars(g, m.steel, b); return f => { P.count = Math.ceil(a.length * clamp(f / .6, 0, 1)); Q.count = Math.floor(b.length * clamp((f - .6) / .38, 0, 1)); }; } };
  // bricks, planks, sand and a mixer at the foot of the job: they are used up as it goes
  function stores(g, w){ const m = mat(), [x, z] = w.pile || [w.box[2] - 1.1, w.box[3] + 1.25], q = new THREE.Group(); q.position.set(x, 0, z); g.add(q); const a = cube(q, w.wall === 'brick' ? m.brick : m.plank, .9, .6, .6, 0, .3, 0), b = cube(q, m.pole, 1.9, .16, .3, -1.6, .1, .1), s = new THREE.Mesh(new THREE.ConeGeometry(.5, .45, 9), m.sand); s.position.set(.95, .2, .1); s.castShadow = true; q.add(s); return f => { const k = 1 - .85 * f; a.scale.y = .6 * k; a.position.y = .3 * k; b.scale.y = .16 * k + .01; s.scale.setScalar(k + .02); }; }

  /* ------------------------------------------------------------- the men: from the gate on foot (or out of the works van beyond the river), then round the plot */
  const NAMES = ['Big Tom\'s foreman', 'Builder', 'Builder', 'Builder'], HATS = ['#e8ecec', '#f2c230', '#f2c230', '#f2c230'], SUITS = ['#4a4238', '#6b4a2a', '#4f5a3a', '#3d4a58'];
  const edge = (w, s) => { const o = .72, [x0, z0, x1, z1] = [w.box[0] - o, w.box[1] - o, w.box[2] + o, w.box[3] + o], W = x1 - x0, D = z1 - z0, L = 2 * (W + D); let t = ((s % L) + L) % L; if (t < W) return [x0 + t, z1]; t -= W; if (t < D) return [x1, z1 - t]; t -= D; if (t < W) return [x1 - t, z0]; t -= W; return [x0, z0 + t]; };
  const len = w => 2 * (w.box[2] - w.box[0] + w.box[3] - w.box[1] + 4 * .72);
  const backT = w => w.kind === 'mast' || w.near ? 2 : Math.min(w.secs * .3, 3 + len(w) / 2 / 1.35 * .8);   // how long before the end they start back
  const spots = w => { const W = w.box[2] - w.box[0] + 1.44, D = w.box[3] - w.box[1] + 1.44; return w.stand || [.22, .5, .8].map(f => W * f).concat(D > 4 ? [W + D * .3] : []); };   // along the side towards the camera, and one round the corner
  function man(j, i){ const c = G.makeChar('worker', ...(j.w.far ? j.w.from || j.w.at : G.gate()), { parts:i ? ['hat_hard', 'vest', 'toolbelt', 'hair_short', ...(i === 1 ? ['beard'] : [])] : ['hat_hard', 'vest', 'hair_short', 'stache'], cols:{ suit:SUITS[i], hat:HATS[i], vest:'#e5772b', skin:['#e0ac85', '#c68c5f', '#f1c9a5', '#9b6a43'][i], hair:['#4b3424', '#2a1f19', '#a8522a', '#1a1a1a'][i], shirt:'#d8d2c2' } });
    c.st = { id:-300 - sites.size * 10 - i, name:NAMES[i], role:'contractor', lv:1, energy:100, focus:100 }; c.wk = { i, st:'come', s:0, t:0, k:i }; if (!j.w.far) G.goTo(c, ...(j.w.from || j.w.at)); else c.wk.wait = i * .9; return c; }
  const V = 1.35, step = (c, x, z, dt) => { const p = c.o.position, dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz); if (d < V * dt + .02) { p.set(x, 0, z); return true; } p.x += dx / d * V * dt; p.z += dz / d * V * dt; c.faceTo([x, z], dt); c.play('walk'); return false; };
  // along the plot's edge to the place k.s, the shorter way round; true when there
  function round(w, c, dt){ const k = c.wk, L = len(w), p = c.o.position; if (k.cur === undefined) { let bd = 1e9; for (let s = 0; s < L; s += .3) { const [x, z] = edge(w, s), d = Math.hypot(x - p.x, z - p.z); if (d < bd) { bd = d; k.cur = s; } } } let d = k.s - k.cur; if (d > L / 2) d -= L; if (d < -L / 2) d += L; const m = V * dt; if (Math.abs(d) <= m) { if (!k.there) p.set(edge(w, k.s)[0], 0, edge(w, k.s)[1]); if (k.st !== 'back') k.cur = undefined; else { k.cur = k.s; k.there = 1; } return true; }
    k.cur += Math.sign(d) * m; const [x, z] = edge(w, k.cur); c.faceTo([x + (x - p.x) * 20, z + (z - p.z) * 20], dt); p.set(x, 0, z); c.play('walk'); return false; }
  function run(j, c, dt){ const w = j.w, k = c.wk, at = w.from || w.at;
    if (k.st === 'come') { if (k.wait > 0) { k.wait -= dt; return; } if (!w.far && (k.t += dt) < 40 && !G.walk(c, dt)) return; if (!w.far && k.t >= 40) c.path = null; k.st = 'plot'; const S0 = spots(w); k.s = S0[k.i % S0.length]; }
    if (k.st === 'plot') { if (w.kind === 'mast' || w.near) { k.st = 'work'; k.t = 0; return; } if (step(c, ...edge(w, k.s), dt)) { k.st = 'work'; k.t = 0; } return; }
    if (k.st === 'work') { const [x, z] = w.kind === 'mast' || w.near ? w.near || at : edge(w, k.s); if (w.near && Math.hypot(c.o.position.x - x, c.o.position.z - z) > .05 + k.i) { step(c, x + k.i * .8, z, dt); if (Math.abs(c.o.position.x - x - k.i * .8) > .06) return; }
      const cx = clamp(c.o.position.x, w.box[0], w.box[2]), cz = clamp(c.o.position.z, w.box[1], w.box[3]); c.faceTo(k.i ? [cx, cz] : [(w.box[0] + w.box[2]) / 2, (w.box[1] + w.box[3]) / 2], dt); c.play(k.i ? 'fix' : 'inspect', 1.05); k.t += dt;
      if (k.i && Math.random() < dt * 2.2) G.spark(cx + (Math.random() - .5) * .6, .4 + Math.random() * 1.1, cz); if (Math.random() < dt * .8) G.sfxAt('clank', cx, cz, .3);
      if (k.t > 9 + 3 * k.i && w.kind !== 'mast' && !w.near) { k.t = 0; const S0 = spots(w); k.k++; k.s = S0[(k.i + k.k * (sites.size ? 1 : 1)) % S0.length]; k.st = 'round'; } return; }
    if (k.st === 'round') { if (round(w, c, dt)) k.st = 'work'; return; }
    // nearly done: tools down, round the plot and back to where they came onto it, so nobody is in the way when it opens
    if (k.st === 'back') { const [bx, bz] = [at[0] + k.i * .6, at[1]]; if (w.kind === 'mast' || w.near) { k.st = 'ready'; return; } if (k.to === undefined) { let bd = 1e9; const L = len(w); for (let s = 0; s < L; s += .3) { const [x, z] = edge(w, s), d = Math.hypot(x - bx, z - bz); if (d < bd) { bd = d; k.to = s; } } k.s = k.to; } if (round(w, c, dt)) { if (step(c, bx, bz, dt)) k.st = 'ready'; } return; }
    if (k.st === 'ready') { c.faceTo([(w.box[0] + w.box[2]) / 2, (w.box[1] + w.box[3]) / 2], dt); c.play('idle'); return; }
    if (k.st === 'cheer') { c.play('cheer'); if ((k.t += dt) > 1.5) { k.st = 'off'; k.cur = undefined; } return; }
    if (k.st === 'off') { if (!step(c, ...at, dt)) return; k.st = 'home'; if (!w.far) G.goHome(c); k.t = 0; return; }
    if (k.st === 'home') { if (w.far || (k.t += dt) > 60 || G.walk(c, dt)) { G.dropChar(c); k.st = 'gone'; } } }

  /* ------------------------------------------------------------- pay, build, open */
  // the last coin is on the plate: the ground is opened (the level's own first step), the board comes down and the men are sent for
  X.start = (id, quiet) => { const p = pad(id), w = p.work; if (done(id) || going(id)) return; S().wk[id] = 0; drop(id, 'plot'); if (HOOK[id] && HOOK[id].start) HOOK[id].start(true);
    if (!quiet) { G.toast(`Paid. ${w.far ? 'Big Tom\'s van is on its way' : 'Big Tom\'s men are on their way'}: ${w.it} will take them ${mins(w.secs)}.`, 'good'); G.sfx('buy'); for (let i = 0; i < 8; i++) G.puff(p.at[0] + (Math.random() - .5) * 1.6, p.at[1] + (Math.random() - .5) * 1.6, '#d8d2c4'); G.save(); } };
  const mins = s => s < 50 ? 'under an hour' : s < 75 ? 'about an hour' : `about ${Math.round(s / 60 * 2) / 2} hours`.replace('.5', ' and a half').replace('1 and a half hours', 'an hour and a half');   // a second of the game is a minute of the day
  function drop(id, what){ const j = sites.get(id); if (!j) return; if (j[what]) { j[what].removeFromParent(); j[what].traverse(o => { if (o.isInstancedMesh) o.dispose(); }); j[what] = null; } }
  X.finish = (id, fx = true) => { const p = pad(id), w = p.work, j = sites.get(id); if (done(id)) return; delete S().wk[id]; drop(id, 'plot'); drop(id, 'site'); G.COL.delete('site:' + id); G.applyRestore(id, fx && !byId.has(id)); if (HOOK[id] && HOOK[id].done) HOOK[id].done(fx); G.settle();
    if (j) for (const c of j.men) { c.wk.st = ['work', 'round', 'ready'].includes(c.wk.st) ? 'cheer' : c.wk.st === 'gone' ? 'gone' : 'off'; c.wk.t = 0; }
    if (fx) { const [x0, z0, x1, z1] = w.box; for (let i = 0; i < 22; i++) G.puff(x0 + Math.random() * (x1 - x0), z1 + (Math.random() - .3) * .8, '#d8d2c4'); G.sfx('level', .6); G.buzz(40); if (w.up) G.toast(w.up, 'gold'); G.checkCharter(); G.save(); if (G.closed) G.closed(id); } };
  // everything at once, without the men: the tests' way, and how a level's works are looked at on their own
  X.all = lv => { let n = 1; while (n) { n = 0; for (const p of all()) if (p.lv <= lv && byId.has(p.id) && !done(p.id) && ready(p)) { S().padPaid[p.id] = p.price; if (!going(p.id)) { S().wk[p.id] = 0; if (HOOK[p.id] && HOOK[p.id].start) HOOK[p.id].start(false); } X.finish(p.id, false); n++; } } };
  // a loaded save: what is under way goes on where it stopped, the ground open as it was
  X.load = () => { for (const id in S().wk) if (going(id) && HOOK[id] && HOOK[id].start) HOOK[id].start(false); };

  let tick = 0;
  X.step = dt => { if ((tick -= dt) <= 0) { tick = .5; for (const p of all()) { const on = (byId.has(p.id) || p.work.plot) && !done(p.id) && !going(p.id) && S().tutDone && p.after(S()) && ready(p) && p.work.kind !== 'none', j = sites.get(p.id); if (on && !(j && j.plot)) sites.set(p.id, Object.assign(j || { w:p.work, men:[] }, { plot:plot(p) })); else if (!on && j && j.plot) drop(p.id, 'plot'); } }
    for (const id in S().wk) if (!done(id) && workOf(id)) { let j = sites.get(id); if (!j) sites.set(id, j = { w:workOf(id), men:[] }); const w = j.w;
      if (!j.site) { j.site = group(); const m = mat(); void m; j.look = (LOOK[w.kind] || LOOK.hall)(j.site, w); j.use = w.kind === 'hall' ? stores(j.site, w) : null; if (w.kind === 'hall' || w.kind === 'machine') { const b = w.box.slice(); G.addCol(b, 'site:' + id); G.solidAppeared(b, c => c.wk); G.settle(); } }
      if (!j.men.length) { const busy = [...sites.values()].reduce((n, q) => n + q.men.filter(c => c.wk.st !== 'gone').length, 0), n = Math.max(1, Math.min(w.men || 2, 8 - busy)); for (let i = 0; i < n; i++) j.men.push(man(j, i)); j.t0 = 0; }
      j.t0 += dt; const at = j.men.filter(c => ['work', 'round', 'back', 'ready'].includes(c.wk.st)).length; if (at || j.t0 > 45) S().wk[id] += dt; const f = frac(id); if (w.secs - S().wk[id] < backT(w)) for (const c of j.men) if (c.wk.st === 'work' || c.wk.st === 'round') { c.wk.st = 'back'; c.wk.cur = undefined; } j.look(f); if (j.use) j.use(f); if (f >= 1) X.finish(id, true); }
    for (const [id, j] of sites) { for (const c of j.men) if (c.wk.st !== 'gone') run(j, c, dt); if (j.men.length && j.men.every(c => c.wk.st === 'gone')) { j.men = []; if (!j.plot && !going(id)) sites.delete(id); } } };

  /* ------------------------------------------------------------- what the owner is told */
  const need = () => all().filter(p => p.work.req && !done(p.id) && p.lv <= S().level && ready(p) && p.after(S()));
  // the next thing the level cannot do without: pay for it, or save for it
  X.objective = () => { for (const p of need()) { if (going(p.id)) continue; const left = p.price - paid(p), can = S().cash >= left; return { t:can ? `Pay for ${p.work.it}: stand on its plate (${G.fmt(left)})` : `Next to build: ${p.work.it}. It costs ${G.fmt(left)}, you have ${G.fmt(S().cash)}`, at:p.at, alert:can, work:p.id }; } return null; };
  X.waiting = () => { for (const p of need()) if (going(p.id)) return { t:`Big Tom's men are at work on ${p.work.it}: ${Math.floor(frac(p.id) * 100)}%`, at:p.at, work:p.id }; return null; };
  X.labels = lab => { for (const id in S().wk) if (going(id) && workOf(id)) { const w = workOf(id); lab('wk' + id, `<div class="mtag"><b>${w.name}</b>Being built · ${Math.floor(frac(id) * 100)}%</div>`, (w.box[0] + w.box[2]) / 2, (w.h || 1.6) + .9, w.box[3]); } };
  X.missing = lv => WORKS.filter(w => w.lv <= (lv || S().level) && !done(w.id));
  X.sites = sites; return X;
}
