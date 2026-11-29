// The three.js view of the simulation. It reads state, never writes it (bible Ch. 29).
import * as THREE from '../../vendor/three.module.min.js';
import {
  PAL, mat, makeTree, makeStump, makeLogBundle, makePlot, makePerson, makeTrolley, makeShed, makeCrate,
  makeGate, makeFence, makeBackgroundTree, makeMarker, makeDrop,
} from './meshes.js';
import { stageOf } from '../sim/world.js';
import { pileTotal } from '../sim/sim.js';

const YAW = Math.PI / 4;            // 45°
const PITCH = (50 * Math.PI) / 180; // 50°
const FOV = 30;

export class View {
  constructor(canvas, world, { reducedMotion = false } = {}) {
    this.world = world;
    this.reducedMotion = reducedMotion;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(PAL.sky);
    this.scene.fog = new THREE.Fog(PAL.sky, 70, 140);
    this.camera = new THREE.PerspectiveCamera(FOV, 1, 0.5, 300);
    const m = world.map;
    this.cam = { x: 3.5, z: 2.5, dist: 50, targetDist: 48, minDist: 12, maxDist: 70 };
    this.bounds = m.bounds;
    this.particles = [];
    this.fallers = [];
    this.time = 0;
    this.buildLights();
    this.buildGround();
    this.buildStatic();
    this.buildDynamic();
    this.raycaster = new THREE.Raycaster();
    this.groundPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  }

  buildLights() {
    const hemi = new THREE.HemisphereLight(0xeaf6ff, 0x7aa05a, 1.25);
    const sun = new THREE.DirectionalLight(0xfff3dd, 2.1);
    sun.position.set(-18, 30, 14);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 22, bottom: -22, near: 1, far: 80 });
    sun.shadow.bias = -0.0008;
    this.scene.add(hemi, sun);
  }

  buildGround() {
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 240, 1, 1), mat(PAL.grass));
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
    this.scene.add(ground);
    // Lane from the gate to the village
    const m = this.world.map;
    const [[ax, az], [bx, bz]] = m.lane;
    const len = Math.hypot(bx - ax, bz - az) + 40;
    const lane = new THREE.Mesh(new THREE.PlaneGeometry(len, 3.2), mat(PAL.path));
    lane.rotation.x = -Math.PI / 2; lane.rotation.z = -Math.atan2(bz - az, bx - ax);
    lane.position.set(ax + (bx - ax) / 2 + 14, 0.02, az + (bz - az) / 2 + 4); lane.receiveShadow = true;
    this.scene.add(lane);
    // Yard patch around the shed and pile
    const yard = new THREE.Mesh(new THREE.CircleGeometry(4.2, 12), mat(0xd9c48f));
    yard.rotation.x = -Math.PI / 2; yard.position.set(m.log_pile.pos[0] + 1.8, 0.015, m.log_pile.pos[1] - 2.6); yard.receiveShadow = true;
    this.scene.add(yard);
  }

  buildStatic() {
    const m = this.world.map;
    const shed = makeShed(); shed.position.set(m.shed.pos[0], 0, m.shed.pos[1]); this.scene.add(shed);
    this.crate = makeCrate(); this.crate.position.set(m.seedling_crate.pos[0], 0, m.seedling_crate.pos[1]); this.scene.add(this.crate);
    const gate = makeGate(); gate.position.set(m.gate.pos[0], 0, m.gate.pos[1]); gate.rotation.y = Math.PI / 2 - 0.35; this.scene.add(gate);
    const b = m.bounds;
    this.scene.add(makeFence([[m.gate.pos[0] - 0.4, m.gate.pos[1] - 1.8], [b.maxX - 3, b.minZ + 2], [b.minX + 2, b.minZ + 2], [b.minX + 2, b.maxZ - 2], [m.gate.pos[0] - 1.6, b.maxZ - 2]]));
    // Background: hills and trees outside the plot (deterministic placement)
    let seed = 7;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 70; i++) {
      const a = rnd() * Math.PI * 2, r = 26 + rnd() * 40;
      const x = Math.cos(a) * r + 2, z = Math.sin(a) * r - 4;
      if (x > 14 && z > 2 && z < 16) continue; // keep the lane clear
      const t = makeBackgroundTree(rnd() < 0.45 ? 'pine' : rnd() < 0.5 ? 'orchard' : 'round', 0.8 + rnd() * 0.9);
      t.position.set(x, 0, z); this.scene.add(t);
    }
    for (let i = 0; i < 9; i++) {
      const hill = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), mat(i % 2 ? PAL.forest : 0x3f8a52));
      const a = -Math.PI * 0.95 + i * 0.25;
      hill.scale.set(18 + (i % 3) * 6, 8 + (i % 4) * 3, 14);
      hill.position.set(Math.cos(a) * 95, -2, Math.sin(a) * 85 - 10);
      this.scene.add(hill);
    }
    // Village roofs along the lane (Sabz Vadi)
    for (let i = 0; i < 5; i++) {
      const h = new THREE.Group();
      const w = new THREE.Mesh(new THREE.BoxGeometry(3, 2.2, 3), mat([PAL.cream, 0xf6d7a7, 0xe9f1d0][i % 3])); w.position.y = 1.1; w.castShadow = true;
      const r = new THREE.Mesh(new THREE.ConeGeometry(2.5, 1.4, 4), mat([PAL.coral, PAL.teal, 0xd9534f][i % 3])); r.position.y = 2.9; r.rotation.y = Math.PI / 4;
      h.add(w, r); h.position.set(34 + i * 5, 0, 13 + (i % 2) * 6); this.scene.add(h);
    }
  }

  buildDynamic() {
    const w = this.world;
    this.plotViews = w.plots.map((p, i) => {
      const g = new THREE.Group(); g.position.set(p.x, 0, p.z);
      const open = makePlot(false), locked = makePlot(true);
      const tree = makeTree('poplar', i); tree.visible = false;
      const stump = makeStump(); stump.visible = false;
      const marker = makeMarker(); marker.position.y = 5.4; marker.visible = false;
      const droplet = makeDrop(); droplet.position.y = 2.6; droplet.visible = false;
      g.add(open, locked, tree, stump, marker, droplet);
      this.scene.add(g);
      return { g, open, locked, tree, stump, marker, droplet, scale: 0, pop: 0, lastStage: null };
    });
    const m = w.map;
    this.oldTree = makeTree('poplar', 99); this.oldTree.scale.setScalar(1.25);
    this.oldTree.position.set(m.old_tree.pos[0], 0, m.old_tree.pos[1]); this.scene.add(this.oldTree);
    this.oldMarker = makeMarker(); this.oldMarker.position.set(m.old_tree.pos[0], 6.6, m.old_tree.pos[1]); this.scene.add(this.oldMarker);
    this.oldStump = makeStump(); this.oldStump.scale.setScalar(1.3); this.oldStump.position.copy(this.oldTree.position); this.oldStump.visible = false; this.scene.add(this.oldStump);
    this.owner = makePerson({ shirt: PAL.teal, hat: PAL.cream }); this.scene.add(this.owner);
    this.trolley = makeTrolley(); this.trolley.visible = false; this.scene.add(this.trolley);
    this.buyer = makePerson({ shirt: 0x2980b9, trousers: 0xe9e2cf, hat: 0xffffff, cap: true }); this.buyer.visible = false; this.scene.add(this.buyer);
    this.pileBundles = [];
    for (let i = 0; i < 40; i++) {
      const b = makeLogBundle(); b.visible = false;
      const layer = Math.floor(i / 8), k = i % 8;
      b.position.set(m.log_pile.pos[0] + (k % 4) * 0.62 - 0.9, layer * 0.48, m.log_pile.pos[1] + Math.floor(k / 4) * 1.15 - 0.6);
      this.scene.add(b); this.pileBundles.push(b);
    }
    this.dropViews = new Map();
    this.ring = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.08, 6, 32), mat(PAL.gold, { emissive: 0x806000 }));
    this.ring.rotation.x = -Math.PI / 2; this.ring.position.y = 0.12; this.ring.visible = false; this.scene.add(this.ring);
    this.prevOwner = null;
  }

  resize(w, h) {
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    // Fit the woodlot width on narrow (portrait) screens.
    const hfov = 2 * Math.atan(Math.tan((FOV * Math.PI) / 360) * this.camera.aspect);
    // Portrait phones cannot fit the whole woodlot; frame the plots and let the player pan.
    const fit = Math.min(95, 19 / Math.tan(hfov / 2));
    this.cam.maxDist = Math.max(70, fit + 10);
    this.cam.targetDist = this.cam.dist = Math.min(this.cam.maxDist, Math.max(50, fit));
    if (this.camera.aspect < 0.8) { this.cam.x = 1.5; this.cam.z = 0.5; }
  }

  // ------------------------------------------------------------ camera
  pan(dx, dz) { this.cam.x += dx; this.cam.z += dz; this.clampCam(); }
  zoom(factor) { this.cam.targetDist = Math.min(this.cam.maxDist, Math.max(this.cam.minDist, this.cam.targetDist * factor)); }
  focus(x, z) { this.cam.fx = x; this.cam.fz = z; }
  clampCam() { const b = this.bounds; this.cam.x = Math.min(b.maxX, Math.max(b.minX, this.cam.x)); this.cam.z = Math.min(b.maxZ, Math.max(b.minZ, this.cam.z)); }
  /** Screen-space drag (pixels) to world pan along the camera's ground axes. */
  dragPan(dxPx, dyPx, heightPx) {
    const worldPerPx = (2 * this.cam.dist * Math.tan((FOV * Math.PI) / 360)) / heightPx;
    const rx = Math.cos(YAW), rz = -Math.sin(YAW); // camera right on the ground
    const fx = -Math.sin(YAW), fz = -Math.cos(YAW); // camera forward on the ground
    this.pan((-dxPx * rx + dyPx * fx / Math.sin(PITCH)) * worldPerPx, (-dxPx * rz + dyPx * fz / Math.sin(PITCH)) * worldPerPx);
  }
  updateCamera(dt) {
    const c = this.cam;
    if (c.fx !== undefined) { c.x += (c.fx - c.x) * Math.min(1, dt * 3); c.z += (c.fz - c.z) * Math.min(1, dt * 3); if (Math.hypot(c.fx - c.x, c.fz - c.z) < 0.05) c.fx = c.fz = undefined; }
    c.dist += (c.targetDist - c.dist) * Math.min(1, dt * 8);
    // Fog follows the zoom so distant framing never hides the woodlot.
    this.scene.fog.near = c.dist + 25; this.scene.fog.far = c.dist + 110;
    const h = Math.sin(PITCH) * c.dist, r = Math.cos(PITCH) * c.dist;
    this.camera.position.set(c.x + Math.sin(YAW) * r, h, c.z + Math.cos(YAW) * r);
    this.camera.lookAt(c.x, 0, c.z);
  }

  /** Screen point (CSS px) -> ground point {x, z}. */
  pick(px, py, w, h) {
    const ndc = new THREE.Vector2((px / w) * 2 - 1, -(py / h) * 2 + 1);
    this.raycaster.setFromCamera(ndc, this.camera);
    const p = new THREE.Vector3();
    return this.raycaster.ray.intersectPlane(this.groundPlane, p) ? { x: p.x, z: p.z } : null;
  }
  /** World point -> screen (CSS px), or null if behind the camera. */
  project(x, y, z, w, h) {
    const v = new THREE.Vector3(x, y, z).project(this.camera);
    if (v.z > 1) return null;
    return { x: ((v.x + 1) / 2) * w, y: ((1 - v.y) / 2) * h, onScreen: v.x > -1 && v.x < 1 && v.y > -1 && v.y < 1 };
  }

  // ------------------------------------------------------------ effects
  burst(x, y, z, color, n = 8, spread = 1.2, up = 2) {
    if (this.reducedMotion) n = Math.ceil(n / 3);
    for (let i = 0; i < n; i++) {
      const p = new THREE.Mesh(new THREE.IcosahedronGeometry(0.08 + Math.random() * 0.06, 0), mat(color, { transparent: true }));
      p.position.set(x, y, z);
      this.scene.add(p);
      this.particles.push({ m: p, vx: (Math.random() - 0.5) * spread * 2, vy: up * (0.5 + Math.random()), vz: (Math.random() - 0.5) * spread * 2, life: 0.9 + Math.random() * 0.4 });
    }
  }
  fell(x, z, scale, dir) {
    const t = makeTree('poplar', 1); t.scale.setScalar(scale); t.position.set(x, 0, z);
    this.scene.add(t);
    this.fallers.push({ m: t, t: 0, dir });
  }

  onEvent(e, state) {
    const w = this.world;
    const P = (id) => w.plots[id];
    switch (e.type) {
      case 'planted': { const p = P(e.plot); this.burst(p.x, 0.2, p.z, PAL.soil, 10, 0.8, 2); this.plotViews[e.plot].pop = 1; break; }
      case 'watered': { const p = P(e.plot); this.burst(p.x, 1.5, p.z, PAL.water, 10, 0.6, 1); break; }
      case 'stage': this.plotViews[e.plot].pop = 1; break;
      case 'felled': {
        const [x, z] = e.plot === 'old' ? w.map.old_tree.pos : [P(e.plot).x, P(e.plot).z];
        this.fell(x, z, e.plot === 'old' ? 1.25 : 1, Math.atan2(x - state.owner.x, z - state.owner.z));
        this.burst(x, 0.6, z, PAL.leaf, 14, 1.6, 2.5);
        break;
      }
      case 'stacked': { const [x, z] = w.map.log_pile.pos; this.burst(x, 0.8, z, 0xe8c58f, 6, 0.6, 1.5); break; }
      default: break;
    }
  }

  // ------------------------------------------------------------ per-frame update
  update(state, alpha, dt, ui = {}) {
    const w = this.world;
    this.time += dt;
    const sway = this.reducedMotion ? 0 : 1;
    // Plots and trees
    w.plots.forEach((pd, i) => {
      const v = this.plotViews[i], p = state.plots[i];
      v.open.visible = p.open; v.locked.visible = !p.open;
      v.open.getObjectByName('weeds').visible = p.open && !p.sp && !p.stump && !state.stats.planted;
      v.stump.visible = p.stump > 0;
      v.tree.visible = !!p.sp;
      if (p.sp) {
        const target = 0.16 + 0.84 * Math.pow(p.prog, 0.85);
        v.scale += (target - v.scale) * Math.min(1, dt * 6);
        const popS = v.pop > 0 ? 1 + Math.sin(v.pop * Math.PI) * 0.15 : 1;
        v.pop = Math.max(0, v.pop - dt * 2.5);
        v.tree.scale.setScalar(v.scale * popS);
        v.tree.rotation.z = Math.sin(this.time * 1.3 + i) * 0.025 * sway * v.scale;
        const crown = v.tree.getObjectByName('crown');
        crown.material = mat(p.prog >= 1 ? PAL.poplar : p.prog > 0.55 ? 0x9ccc5a : 0xb7e07a);
        const stage = stageOf(w, p.prog);
        v.marker.visible = stage === 'mature';
        v.marker.position.y = 5.2 + Math.sin(this.time * 3 + i) * 0.15 * sway;
        v.marker.rotation.y = this.time * 2;
        v.droplet.visible = stage === 'young' && p.wStage !== 'young';
        v.droplet.position.y = 2.1 + Math.sin(this.time * 4 + i) * 0.12 * sway;
      } else { v.scale = 0; v.marker.visible = false; v.droplet.visible = false; }
    });
    // Old tree
    const ot = state.oldTree;
    this.oldTree.visible = ot.state === 'mature';
    this.oldMarker.visible = ot.state === 'mature';
    this.oldMarker.position.y = 6.6 + Math.sin(this.time * 3) * 0.15 * sway; this.oldMarker.rotation.y = this.time * 2;
    this.oldStump.visible = ot.state === 'stump';
    this.oldTree.rotation.z = Math.sin(this.time * 1.1) * 0.02 * sway;
    // Owner (interpolated between sim ticks)
    const o = state.owner;
    const prev = this.prevOwner || { x: o.x, z: o.z };
    const ox = prev.x + (o.x - prev.x) * alpha, oz = prev.z + (o.z - prev.z) * alpha;
    this.owner.position.set(ox, 0, oz);
    const moving = Math.hypot(o.x - prev.x, o.z - prev.z) > 0.001;
    const desired = o.dir;
    let dr = desired - this.owner.rotation.y; dr = Math.atan2(Math.sin(dr), Math.cos(dr));
    this.owner.rotation.y += dr * Math.min(1, dt * 10);
    const working = o.job && o.t > 0 && ['harvest', 'harvest_old', 'plant', 'water'].includes(o.job.k);
    const bob = moving ? Math.abs(Math.sin(this.time * 10)) * 0.08 : 0;
    this.owner.getObjectByName('body').position.y = 0.85 + bob;
    this.owner.getObjectByName('head').position.y = 1.42 + bob;
    this.owner.getObjectByName('hat').position.y = 1.62 + bob;
    const tool = this.owner.getObjectByName('tool');
    tool.visible = !!working && (o.job.k === 'harvest' || o.job.k === 'harvest_old');
    tool.rotation.x = working ? Math.sin(this.time * 12) * 0.9 : 0;
    const armR = this.owner.getObjectByName('armR');
    armR.rotation.x = working ? Math.sin(this.time * 12) * 0.9 : moving ? Math.sin(this.time * 10) * 0.5 : 0;
    this.owner.getObjectByName('armL').rotation.x = moving ? -Math.sin(this.time * 10) * 0.5 : 0;
    const hasTrolley = !!state.owned.hand_trolley;
    this.trolley.visible = hasTrolley;
    this.owner.getObjectByName('load').visible = !!o.carry && !hasTrolley;
    if (hasTrolley) {
      const back = 1.0;
      const tx = ox - Math.sin(this.owner.rotation.y) * back, tz = oz - Math.cos(this.owner.rotation.y) * back;
      this.trolley.position.set(tx, 0, tz);
      this.trolley.rotation.y = this.owner.rotation.y + Math.PI / 2;
      this.trolley.getObjectByName('load').visible = !!o.carry;
    }
    // Buyer
    const m = w.map;
    const b = state.buyer;
    this.buyer.visible = b.state !== 'away';
    if (b.state === 'walking') {
      const k = 1 - b.t / w.e.owner.buyer_walk_s;
      this.buyer.position.set(m.buyer_enter_from[0] + (m.buyer_spot.pos[0] - m.buyer_enter_from[0]) * k, 0, m.buyer_enter_from[1] + (m.buyer_spot.pos[1] - m.buyer_enter_from[1]) * k);
      this.buyer.rotation.y = Math.atan2(m.buyer_spot.pos[0] - m.buyer_enter_from[0], m.buyer_spot.pos[1] - m.buyer_enter_from[1]);
    } else if (b.state === 'present') {
      this.buyer.position.set(m.buyer_spot.pos[0], 0, m.buyer_spot.pos[1]);
      this.buyer.rotation.y = Math.atan2(ox - m.buyer_spot.pos[0], oz - m.buyer_spot.pos[1]);
      this.buyer.getObjectByName('armR').rotation.z = pileTotal(state) > 0 ? -1.2 - Math.sin(this.time * 6) * 0.4 * sway : 0;
    }
    // Pile and drops
    const total = pileTotal(state);
    this.pileBundles.forEach((pb, i) => { pb.visible = i < total; });
    const seen = new Set();
    for (const d of state.drops) {
      seen.add(d.id);
      let v = this.dropViews.get(d.id);
      if (!v) { v = makeLogBundle(); v.position.set(d.x, 0, d.z); v.rotation.y = d.id; this.scene.add(v); this.dropViews.set(d.id, v); }
      v.scale.setScalar(0.6 + 0.1 * d.qty);
    }
    for (const [id, v] of this.dropViews) if (!seen.has(id)) { this.scene.remove(v); this.dropViews.delete(id); }
    // FTUE ring
    if (ui.ring) {
      this.ring.visible = true; this.ring.position.x = ui.ring.x; this.ring.position.z = ui.ring.z;
      this.ring.scale.setScalar(1 + Math.sin(this.time * 4) * 0.12 * sway);
    } else this.ring.visible = false;
    // Particles and falling trees
    for (const p of this.particles) {
      p.life -= dt; p.vy -= 6 * dt;
      p.m.position.x += p.vx * dt; p.m.position.y = Math.max(0.05, p.m.position.y + p.vy * dt); p.m.position.z += p.vz * dt;
      p.m.material.opacity = Math.max(0, Math.min(1, p.life));
    }
    this.particles = this.particles.filter((p) => { if (p.life > 0) return true; this.scene.remove(p.m); p.m.geometry.dispose(); return false; });
    for (const f of this.fallers) {
      f.t += dt;
      const k = Math.min(1, f.t / 0.9);
      f.m.rotation.order = 'YXZ'; f.m.rotation.y = f.dir; f.m.rotation.x = (Math.PI / 2) * k * k;
      if (f.t > 1.2) f.m.position.y -= dt * 3;
    }
    this.fallers = this.fallers.filter((f) => { if (f.t < 2) return true; this.scene.remove(f.m); return false; });
    this.updateCamera(dt);
    this.renderer.render(this.scene, this.camera);
  }
  /** Call once per sim tick before step() so the owner can be interpolated. */
  beforeTick(state) { this.prevOwner = { x: state.owner.x, z: state.owner.z }; }
}
