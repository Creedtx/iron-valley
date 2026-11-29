// Procedural low-poly models built in code (bible Ch. 23 style: flat colour, soft bevels, rounded
// readable silhouettes). The Blender pipeline replaces these later; the node names and scales here
// are the contract it must keep.
import * as THREE from '../../vendor/three.module.min.js';

export const PAL = {
  leaf: 0x62b94b, forest: 0x246b45, grass: 0x9bd65a, grassDark: 0x86c24c, sky: 0xbfe6f4, timber: 0xc88a45,
  walnut: 0x75472e, cream: 0xf3e7c9, coral: 0xf28a45, teal: 0x347e69, gold: 0xf5c542, soil: 0x8a5a33,
  soilDark: 0x6e4528, bark: 0x7a5a3a, poplar: 0x8cc152, skin: 0xc68a5e, ink: 0x2b2b2b, white: 0xffffff,
  stone: 0xb9b3a6, water: 0x69c6e8, path: 0xd8bf8f,
};

const mats = new Map();
export function mat(color, opts = {}) {
  const key = `${color}-${JSON.stringify(opts)}`;
  if (!mats.has(key)) mats.set(key, new THREE.MeshLambertMaterial({ color, flatShading: true, ...opts }));
  return mats.get(key);
}

function mesh(geo, color, { cast = true, receive = false, opts } = {}) {
  const m = new THREE.Mesh(geo, mat(color, opts));
  m.castShadow = cast; m.receiveShadow = receive;
  return m;
}

const G = {
  trunk: new THREE.CylinderGeometry(0.12, 0.18, 1, 6),
  crown: new THREE.IcosahedronGeometry(1, 1),
  stump: new THREE.CylinderGeometry(0.2, 0.24, 0.3, 7),
  log: new THREE.CylinderGeometry(0.14, 0.14, 1.1, 7),
  box: new THREE.BoxGeometry(1, 1, 1),
  sphere: new THREE.IcosahedronGeometry(1, 1),
  cone: new THREE.ConeGeometry(1, 1, 7),
  capsule: new THREE.CapsuleGeometry(0.22, 0.5, 3, 8),
  marker: new THREE.OctahedronGeometry(0.22, 0),
  wheel: new THREE.CylinderGeometry(0.18, 0.18, 0.08, 10),
};

/** Poplar (tall narrow crown). growth 0..1 scales it; stage colours shift from light to deep green. */
export function makeTree(species = 'poplar', seed = 0) {
  const g = new THREE.Group();
  g.name = `tree_${species}`;
  const trunk = mesh(G.trunk, PAL.bark); trunk.name = 'trunk';
  trunk.scale.set(1, 2.2, 1); trunk.position.y = 1.1;
  const crown = mesh(G.crown, PAL.poplar); crown.name = 'crown';
  crown.scale.set(0.75, 2.1, 0.75); crown.position.y = 3.1;
  const crown2 = mesh(G.crown, PAL.leaf); crown2.name = 'crown2';
  crown2.scale.set(0.55, 1.4, 0.55); crown2.position.set(0.18, 2.4, 0.1);
  g.add(trunk, crown, crown2);
  g.userData.sway = seed * 1.7;
  return g;
}

export function makeStump() {
  const g = new THREE.Group();
  const s = mesh(G.stump, PAL.bark); s.position.y = 0.15;
  const top = mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.02, 7), PAL.timber); top.position.y = 0.31;
  g.add(s, top);
  return g;
}

export function makeLogBundle() {
  const g = new THREE.Group();
  const pos = [[-0.15, 0.14, 0], [0.15, 0.14, 0], [0, 0.38, 0]];
  for (const [x, y, z] of pos) {
    const l = mesh(G.log, PAL.timber); l.rotation.z = Math.PI / 2; l.position.set(x * 0 + 0, y, z + x);
    l.rotation.y = Math.PI / 2;
    g.add(l);
  }
  const band = mesh(new THREE.TorusGeometry(0.33, 0.025, 4, 10), PAL.coral, { cast: false });
  band.position.y = 0.26; g.add(band);
  return g;
}

export function makePlot(locked = false) {
  const g = new THREE.Group();
  const soil = mesh(new THREE.BoxGeometry(2.4, 0.12, 2.4), locked ? PAL.grassDark : PAL.soil, { cast: false, receive: true });
  soil.position.y = 0.04; soil.name = 'soil';
  const rim = mesh(new THREE.BoxGeometry(2.55, 0.08, 2.55), locked ? PAL.grass : PAL.soilDark, { cast: false, receive: true });
  rim.position.y = 0.0;
  g.add(rim, soil);
  // weeds on an untended plot
  const weeds = new THREE.Group(); weeds.name = 'weeds';
  for (let i = 0; i < 5; i++) {
    const w = mesh(G.cone, PAL.leaf, { cast: false });
    w.scale.set(0.12, 0.35, 0.12);
    w.position.set(-0.8 + (i * 0.41) % 1.6, 0.25, -0.7 + ((i * 0.67) % 1.4));
    weeds.add(w);
  }
  g.add(weeds);
  if (locked) {
    const sign = new THREE.Group(); sign.name = 'sign';
    const post = mesh(G.box, PAL.walnut); post.scale.set(0.08, 0.9, 0.08); post.position.y = 0.45;
    const board = mesh(G.box, PAL.cream); board.scale.set(0.7, 0.4, 0.05); board.position.y = 0.85;
    sign.add(post, board); sign.position.set(0.9, 0, 0.9); g.add(sign);
  }
  return g;
}

/** A person: body capsule, head, hat. Colours by role (bible: role-coloured uniforms). */
export function makePerson({ shirt = PAL.teal, trousers = 0x3d4a5c, hat = PAL.cream, skin = PAL.skin, cap = false } = {}) {
  const g = new THREE.Group();
  const legs = mesh(new THREE.CylinderGeometry(0.18, 0.16, 0.5, 6), trousers); legs.position.y = 0.25; legs.name = 'legs';
  const body = mesh(G.capsule, shirt); body.position.y = 0.85; body.name = 'body';
  const head = mesh(new THREE.IcosahedronGeometry(0.2, 1), skin); head.position.y = 1.42; head.name = 'head';
  const hatM = cap
    ? mesh(new THREE.CylinderGeometry(0.2, 0.21, 0.12, 8), hat)
    : mesh(new THREE.ConeGeometry(0.34, 0.18, 8), hat);
  hatM.position.y = 1.62; hatM.name = 'hat';
  const armL = mesh(new THREE.CapsuleGeometry(0.06, 0.38, 2, 5), shirt); armL.position.set(-0.27, 0.95, 0); armL.name = 'armL';
  const armR = armL.clone(); armR.position.x = 0.27; armR.name = 'armR';
  const tool = new THREE.Group(); tool.name = 'tool';
  const handle = mesh(G.box, PAL.walnut); handle.scale.set(0.05, 0.6, 0.05); handle.position.y = 0.3;
  const blade = mesh(G.box, 0xaab4bb); blade.scale.set(0.22, 0.12, 0.04); blade.position.set(0.08, 0.58, 0);
  tool.add(handle, blade); tool.position.set(0.3, 0.7, 0.15); tool.visible = false;
  const load = makeLogBundle(); load.name = 'load'; load.scale.setScalar(0.55); load.position.set(0, 1.25, -0.15); load.rotation.y = Math.PI / 2; load.visible = false;
  g.add(legs, body, head, hatM, armL, armR, tool, load);
  return g;
}

export function makeTrolley() {
  const g = new THREE.Group();
  const bed = mesh(G.box, PAL.coral); bed.scale.set(0.9, 0.12, 0.6); bed.position.y = 0.35;
  const handle = mesh(G.box, PAL.walnut); handle.scale.set(0.05, 0.05, 0.7); handle.position.set(-0.55, 0.65, 0); handle.rotation.z = 0.6;
  const w1 = mesh(G.wheel, PAL.ink); w1.rotation.x = Math.PI / 2; w1.position.set(0.25, 0.18, 0.34);
  const w2 = w1.clone(); w2.position.z = -0.34;
  const load = makeLogBundle(); load.name = 'load'; load.scale.setScalar(0.7); load.position.y = 0.42; load.visible = false;
  g.add(bed, handle, w1, w2, load);
  return g;
}

export function makeShed() {
  const g = new THREE.Group();
  const walls = mesh(G.box, PAL.cream, { receive: true }); walls.scale.set(4, 2.2, 3); walls.position.y = 1.1;
  const roof = mesh(new THREE.CylinderGeometry(0.01, 2.6, 1.3, 4, 1), PAL.coral);
  roof.rotation.y = Math.PI / 4; roof.scale.set(1.12, 1, 0.85); roof.position.y = 2.85;
  const door = mesh(G.box, PAL.walnut); door.scale.set(1, 1.6, 0.05); door.position.set(0, 0.8, 1.52);
  const sign = mesh(G.box, PAL.forest); sign.scale.set(1.6, 0.35, 0.05); sign.position.set(0, 1.9, 1.53);
  g.add(walls, roof, door, sign);
  return g;
}

export function makeCrate() {
  const g = new THREE.Group();
  const c = mesh(G.box, PAL.timber); c.scale.set(1, 0.45, 0.7); c.position.y = 0.22;
  g.add(c);
  for (let i = 0; i < 6; i++) {
    const s = mesh(G.cone, PAL.leaf); s.scale.set(0.1, 0.3, 0.1);
    s.position.set(-0.35 + (i % 3) * 0.35, 0.58, i < 3 ? -0.15 : 0.15); g.add(s);
  }
  return g;
}

export function makeGate() {
  const g = new THREE.Group();
  for (const x of [-1.6, 1.6]) { const p = mesh(G.box, PAL.walnut); p.scale.set(0.2, 1.6, 0.2); p.position.set(x, 0.8, 0); g.add(p); }
  const bar = mesh(G.box, PAL.timber); bar.scale.set(3.4, 0.2, 0.12); bar.position.y = 1.45; g.add(bar);
  const name = mesh(G.box, PAL.forest); name.scale.set(1.6, 0.35, 0.06); name.position.y = 1.85; g.add(name);
  return g;
}

export function makeFence(points) {
  const g = new THREE.Group();
  for (let i = 0; i < points.length - 1; i++) {
    const [ax, az] = points[i], [bx, bz] = points[i + 1];
    const len = Math.hypot(bx - ax, bz - az);
    const n = Math.max(1, Math.round(len / 2));
    for (let k = 0; k <= n; k++) {
      const p = mesh(G.box, PAL.walnut); p.scale.set(0.14, 0.9, 0.14);
      p.position.set(ax + ((bx - ax) * k) / n, 0.45, az + ((bz - az) * k) / n); g.add(p);
    }
    for (const y of [0.35, 0.7]) {
      const r = mesh(G.box, PAL.timber); r.scale.set(len, 0.08, 0.08);
      r.position.set((ax + bx) / 2, y, (az + bz) / 2); r.rotation.y = -Math.atan2(bz - az, bx - ax); g.add(r);
    }
  }
  return g;
}

export function makeBackgroundTree(kind, s = 1) {
  const g = new THREE.Group();
  const trunk = mesh(G.trunk, PAL.bark); trunk.scale.set(1.2 * s, 1.4 * s, 1.2 * s); trunk.position.y = 0.7 * s;
  g.add(trunk);
  if (kind === 'pine') {
    for (let i = 0; i < 3; i++) { const c = mesh(G.cone, PAL.forest); c.scale.set((1.3 - i * 0.3) * s, 1.4 * s, (1.3 - i * 0.3) * s); c.position.y = (1.5 + i * 0.8) * s; g.add(c); }
  } else {
    const c = mesh(G.sphere, kind === 'orchard' ? PAL.leaf : PAL.forest); c.scale.set(1.4 * s, 1.2 * s, 1.4 * s); c.position.y = 2.2 * s; g.add(c);
  }
  return g;
}

export function makeMarker() {
  const m = mesh(G.marker, PAL.gold, { cast: false, opts: { emissive: 0x7a5a00 } });
  m.name = 'marker';
  return m;
}
export function makeDrop() {
  const m = mesh(G.sphere, PAL.water, { cast: false, opts: { transparent: true, opacity: 0.85 } });
  m.scale.set(0.12, 0.18, 0.12);
  return m;
}
export { G as GEO };
