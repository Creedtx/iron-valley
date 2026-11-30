// The three.js view of the simulation (bible Ch. 23-24, 32). It reads state and never writes it.
// Realistic pass: Blender-generated GLB models, physically based materials, ACES tone mapping,
// an atmospheric sky that also lights the scene (PMREM environment), soft shadows, wind on trees
// and grass, skinned and animated people. Repeated things are instanced to keep draw calls low.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Sky } from 'three/addons/objects/Sky.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { stageOf } from '../sim/world.js';
import { pileTotal } from '../sim/sim.js';

const YAW = Math.PI / 4;            // 45°
const PITCH = (50 * Math.PI) / 180; // 50°
const FOV = 30;
const STAGES = ['seedling', 'young', 'growing', 'mature'];
const PILE_MAX = 36;

export const QUALITY = {
  low: { pixelRatio: 1, shadows: false, shadowSize: 0, grass: 0, background: 18 },
  medium: { pixelRatio: 1.5, shadows: true, shadowSize: 1024, grass: 4000, background: 24 },
  high: { pixelRatio: 2, shadows: true, shadowSize: 2048, grass: 10000, background: 60 },
};
export function autoQuality() {
  const mobile = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent) || Math.min(screen.width, screen.height) < 600;
  const cores = navigator.hardwareConcurrency || 4;
  const mem = navigator.deviceMemory || 4;
  if (mobile) return cores >= 8 && mem >= 6 ? 'medium' : 'low';
  return cores >= 8 ? 'high' : 'medium';
}

// Shared wind uniforms; every foliage, bark and grass material reads them.
const WIND = { uTime: { value: 0 }, uStrength: { value: 1 }, uSunView: { value: new THREE.Vector3(0, 1, 0) } };

function addWind(material, { amp = 0.06, flutter = 0, height = 8, instanced = false, translucent = /leaves/i.test(material.name) } = {}) {
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = WIND.uTime;
    shader.uniforms.uStrength = WIND.uStrength;
    shader.uniforms.uSunView = WIND.uSunView;
    if (translucent) {
      // Leaves let sunlight through: faces turned away from the sun glow with their own colour.
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uSunView;')
        .replace('#include <opaque_fragment>', `
          float leafBack = max(0.0, dot(-normal, uSunView));
          outgoingLight += diffuseColor.rgb * pow(leafBack, 1.5) * 0.55;
          #include <opaque_fragment>`);
    }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uTime;\nuniform float uStrength;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        {
          vec3 base = ${instanced ? 'vec3(instanceMatrix[3][0], 0.0, instanceMatrix[3][2])' : 'vec3(modelMatrix[3][0], 0.0, modelMatrix[3][2])'};
          float phase = base.x * 0.37 + base.z * 0.21;
          float h = clamp(position.y / ${height.toFixed(1)}, 0.0, 1.5);
          float sway = sin(uTime * 1.3 + phase) * 0.6 + sin(uTime * 2.1 + phase * 1.7) * 0.4;
          transformed.x += sway * ${amp.toFixed(3)} * h * h * uStrength;
          transformed.z += cos(uTime * 1.1 + phase) * ${(amp * 0.6).toFixed(3)} * h * h * uStrength;
          ${flutter ? `transformed += normal * sin(uTime * 7.0 + position.x * 9.0 + position.y * 5.0) * ${flutter.toFixed(3)} * uStrength;` : ''}
        }`);
  };
  material.customProgramCacheKey = () => `wind-${amp}-${flutter}-${height}-${instanced}-${translucent}`;
  return material;
}

/** Instanced copy of every mesh inside a glTF node (one InstancedMesh per mesh/material). */
class InstancedModel {
  constructor(node, count, { wind = null, castShadow = true, receiveShadow = true } = {}) {
    this.group = new THREE.Group();
    this.meshes = [];
    node.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(node.matrixWorld).invert();
    node.traverse((o) => {
      if (!o.isMesh) return;
      const geo = o.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
      const m = o.material.clone();
      if (wind) addWind(m, { ...wind(m), instanced: true });
      const im = new THREE.InstancedMesh(geo, m, count);
      im.castShadow = castShadow; im.receiveShadow = receiveShadow;
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      im.count = 0;
      im.frustumCulled = false;
      this.group.add(im);
      this.meshes.push(im);
    });
    this.count = 0;
  }
  begin() { this.count = 0; }
  push(matrix) { for (const m of this.meshes) m.setMatrixAt(this.count, matrix); this.count++; }
  end() { for (const m of this.meshes) { m.count = this.count; m.instanceMatrix.needsUpdate = true; } }
}

function prepareMaterial(m) {
  if (!m) return;
  if (m.userData?.alpha_clip || /leaves|seedling/i.test(m.name) || (m.map && m.transparent)) {
    m.alphaTest = 0.5; m.transparent = false; m.side = THREE.DoubleSide; m.depthWrite = true;
  }
  if (m.map) m.map.anisotropy = 4;
}

export class View {
  constructor(canvas, world, { reducedMotion = false, quality = 'medium' } = {}) {
    this.world = world;
    this.reducedMotion = reducedMotion;
    this.qualityName = quality;
    this.q = QUALITY[quality];
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.q.pixelRatio));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.95;
    this.renderer.shadowMap.enabled = this.q.shadows;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xbcd7e6);
    this.camera = new THREE.PerspectiveCamera(FOV, 1, 0.5, 600);
    this.cam = { x: 3.5, z: 2.5, dist: 44, targetDist: 44, minDist: 10, maxDist: 75 };
    this.bounds = world.map.bounds;
    this.particles = [];
    this.fallers = [];
    this.time = 0;
    this.raycaster = new THREE.Raycaster();
    this.groundPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
    this.ready = false;
  }

  // ------------------------------------------------------------ loading
  async load(onProgress = () => {}) {
    const loader = new GLTFLoader();
    // Relative to the page, so the same code works from game/ and from the packaged bundle.
    const base = new URL('assets/', document.baseURI).href;
    const files = ['trees.glb', 'props.glb', 'owner.glb', 'buyer.glb'];
    let done = 0;
    const gl = await Promise.all(files.map((f) => loader.loadAsync(`${base}models/${f}`).then((g) => { onProgress(++done / (files.length + 2)); return g; })));
    const tl = new THREE.TextureLoader();
    const tex = async (n, srgb) => {
      const t = await tl.loadAsync(`${base}textures/${n}`);
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      return t;
    };
    const [grass, grassN, path, pathN] = await Promise.all([tex('grass.webp', true), tex('grass_n.webp'), tex('path.webp', true), tex('path_n.webp')]);
    onProgress((files.length + 1) / (files.length + 2));
    this.assets = { trees: gl[0], props: gl[1], owner: gl[2], buyer: gl[3], grass, grassN, path, pathN };
    for (const g of gl) {
      g.scene.traverse((o) => {
        if (!o.isMesh) return;
        prepareMaterial(o.material);
        o.castShadow = true; o.receiveShadow = true;
      });
    }
    this.buildSky();
    this.buildGround();
    this.buildStatic();
    this.buildDynamic();
    this.buildPeople();
    this.ready = true;
    onProgress(1);
  }

  node(gltf, name) {
    const n = gltf.scene.getObjectByName(name);
    if (!n) throw new Error(`model ${name} is missing from the asset build`);
    return n;
  }

  buildSky() {
    const sky = new Sky();
    sky.scale.setScalar(4000);
    const u = sky.material.uniforms;
    u.turbidity.value = 4; u.rayleigh.value = 1.4; u.mieCoefficient.value = 0.004; u.mieDirectionalG.value = 0.82;
    this.sunDir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - 42), THREE.MathUtils.degToRad(215));
    u.sunPosition.value.copy(this.sunDir);
    this.scene.add(sky);
    // Image-based lighting from the same sky.
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    const envScene = new THREE.Scene();
    const sky2 = new Sky();
    sky2.scale.setScalar(1000);
    for (const [k, v] of Object.entries(u)) if (sky2.material.uniforms[k]) sky2.material.uniforms[k].value = v.value?.clone ? v.value.clone() : v.value;
    envScene.add(sky2);
    this.scene.environment = pmrem.fromScene(envScene, 0.02).texture;
    this.scene.environmentIntensity = 0.55;
    this.scene.fog = new THREE.Fog(0xcfe0e6, 90, 260);
    const sun = new THREE.DirectionalLight(0xfff1dc, 2.6);
    sun.castShadow = this.q.shadows;
    if (this.q.shadows) {
      sun.shadow.mapSize.set(this.q.shadowSize, this.q.shadowSize);
      Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 26, bottom: -26, near: 5, far: 160 });
      sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
    }
    this.scene.add(sun, sun.target);
    this.scene.add(new THREE.HemisphereLight(0xdfefff, 0x5d7a3a, 0.35));
    this.sun = sun;
  }

  buildGround() {
    const a = this.assets;
    a.grass.repeat.set(70, 70); a.grassN.repeat.set(70, 70);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshStandardMaterial({ map: a.grass, normalMap: a.grassN, normalScale: new THREE.Vector2(0.6, 0.6), roughness: 1 }));
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
    this.scene.add(ground);
    const m = this.world.map;
    const pathMat = (rx, ry) => {
      const t = a.path.clone(); t.repeat.set(rx, ry); t.needsUpdate = true;
      const n = a.pathN.clone(); n.repeat.set(rx, ry); n.needsUpdate = true;
      return new THREE.MeshStandardMaterial({ map: t, normalMap: n, roughness: 1, polygonOffset: true, polygonOffsetFactor: -1 });
    };
    const [[ax, az], [bx, bz]] = m.lane;
    const len = Math.hypot(bx - ax, bz - az) + 60;
    const lane = new THREE.Mesh(new THREE.PlaneGeometry(len, 3.4), pathMat(len / 4, 1));
    lane.rotation.x = -Math.PI / 2; lane.rotation.z = -Math.atan2(bz - az, bx - ax);
    const dir = new THREE.Vector2(bx - ax, bz - az).normalize();
    lane.position.set(ax + dir.x * (len / 2 - 1), 0.02, az + dir.y * (len / 2 - 1)); lane.receiveShadow = true;
    this.scene.add(lane);
    const yard = new THREE.Mesh(new THREE.CircleGeometry(4.6, 24), pathMat(2.5, 2.5));
    yard.rotation.x = -Math.PI / 2; yard.position.set(m.log_pile.pos[0] + 1.6, 0.025, m.log_pile.pos[1] - 2.6); yard.receiveShadow = true;
    this.scene.add(yard);
    this.buildGrass();
  }

  /** Instanced grass clumps with wind, kept off the plots, yard, lane and shed. */
  buildGrass() {
    const n = this.q.grass;
    if (!n) return;
    const blades = 3, pos = [], col = [];
    for (let b = 0; b < blades; b++) {
      const a = (b / blades) * Math.PI;
      const dx = Math.cos(a) * 0.05, dz = Math.sin(a) * 0.05, h = 0.32 + b * 0.05, lean = 0.06;
      pos.push(-dx, 0, -dz, dx, 0, dz, lean * Math.cos(a + 1), h, lean * Math.sin(a + 1));
      col.push(0.035, 0.075, 0.012, 0.035, 0.075, 0.012, 0.16, 0.26, 0.05); // linear colours: dark base, light tip
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    // Normals point up so blades shade like the ground they grow from (no bright back faces).
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(pos.length / 3).fill([0, 1, 0]).flat(), 3));
    const mat = addWind(new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.9 }), { amp: 0.12, height: 0.4, instanced: true });
    const im = new THREE.InstancedMesh(geo, mat, n);
    im.receiveShadow = true;
    const m = this.world.map;
    let seed = 99;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    const blocked = (x, z) => (Math.abs(x) < 9.6 && z > -4.8 && z < 4.8)
      || Math.hypot(x - m.log_pile.pos[0] - 1.6, z - m.log_pile.pos[1] + 2.6) < 5
      || (x > m.shed.pos[0] - 2.6 && x < m.shed.pos[0] + 2.6 && z > m.shed.pos[1] - 2 && z < m.shed.pos[1] + 2)
      || (x > 10 && z > 2 && Math.abs((z - 4.5) - (x - 12) * 0.375) < 2.4);
    let i = 0;
    for (let tries = 0; i < n && tries < n * 4; tries++) {
      const r = 3 + Math.pow(rnd(), 0.8) * 42, a = rnd() * Math.PI * 2;
      const x = 2 + Math.cos(a) * r, z = Math.sin(a) * r;
      if (blocked(x, z)) continue;
      const k = 0.7 + rnd() * 0.8;
      im.setMatrixAt(i++, mtx.compose(p.set(x, 0, z), q.setFromAxisAngle(up, rnd() * Math.PI), s.set(k, k * (0.8 + rnd() * 0.5), k)));
    }
    im.count = i;
    this.scene.add(im);
  }

  buildStatic() {
    const m = this.world.map;
    const P = this.assets.props;
    const place = (name, x, z, ry = 0, s = 1) => { const o = this.node(P, name).clone(); o.position.set(x, 0, z); o.rotation.y = ry; o.scale.setScalar(s); this.scene.add(o); return o; };
    place('shed', m.shed.pos[0], m.shed.pos[1], 0);
    place('seedling_crate', m.seedling_crate.pos[0], m.seedling_crate.pos[1], 0.3);
    place('gate', m.gate.pos[0], m.gate.pos[1], -Math.PI / 2 - 0.35);
    place('weighing_scale', m.buyer_spot.pos[0] + 1.3, m.buyer_spot.pos[1] - 0.6, 0.4);
    for (let i = 0; i < 4; i++) place('village_house', 36 + i * 9, 14 + (i % 2) * 8, Math.PI + 0.35 + i * 0.1, 1);
    // Fence along the woodlot boundary (instanced 2 m segments).
    const b = m.bounds;
    const path = [[m.gate.pos[0] - 0.4, m.gate.pos[1] - 2], [b.maxX - 3, b.minZ + 2], [b.minX + 2, b.minZ + 2], [b.minX + 2, b.maxZ - 2], [m.gate.pos[0] - 1.6, b.maxZ - 2]];
    const segs = [];
    for (let i = 0; i < path.length - 1; i++) {
      const [ax, az] = path[i], [bx, bz] = path[i + 1];
      const len = Math.hypot(bx - ax, bz - az), n = Math.round(len / 2);
      for (let k = 0; k < n; k++) segs.push([ax + ((bx - ax) * k) / n, az + ((bz - az) * k) / n, -Math.atan2(bz - az, bx - ax), len / n / 2]);
    }
    const fence = new InstancedModel(this.node(P, 'fence_segment'), segs.length);
    const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
    fence.begin();
    for (const [x, z, ry, sx] of segs) fence.push(mtx.compose(new THREE.Vector3(x, 0, z), q.setFromAxisAngle(up, ry), new THREE.Vector3(sx, 1, 1)));
    fence.end();
    this.scene.add(fence.group);
    // Windbreak rows of poplars around the fields, as on real farms.
    const T = this.assets.trees;
    const bgNodes = [0, 1, 2].map((i) => new InstancedModel(this.node(T, `poplar_bg${i}`), 80, { wind: (mm) => ({ amp: 0.09, flutter: /leaves/.test(mm.name) ? 0.025 : 0, height: 9 }) }));
    let seed = 7;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    bgNodes.forEach((nd) => nd.begin());
    const rows = [[[-30, -22], [38, -22]], [[-30, -22], [-30, 26]], [[-24, 30], [8, 30]]];
    let count = 0;
    for (const [[ax, az], [bx, bz]] of rows) {
      const len = Math.hypot(bx - ax, bz - az);
      for (let d = 0; d < len && count < this.q.background; d += 3.2 + rnd() * 1.4) {
        const x = ax + ((bx - ax) * d) / len + (rnd() - 0.5), z = az + ((bz - az) * d) / len + (rnd() - 0.5);
        const s = 0.85 + rnd() * 0.35;
        bgNodes[count % 3].push(mtx.compose(new THREE.Vector3(x, 0, z), q.setFromAxisAngle(up, rnd() * 6.28), new THREE.Vector3(s, s, s)));
        count++;
      }
    }
    bgNodes.forEach((nd) => { nd.end(); this.scene.add(nd.group); });
    // Distant hills
    const hillMat = new THREE.MeshStandardMaterial({ color: 0x4f7a45, roughness: 1 });
    for (let i = 0; i < 9; i++) {
      const hill = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12), hillMat);
      const a = -Math.PI * 0.95 + i * 0.25;
      hill.scale.set(40 + (i % 3) * 12, 14 + (i % 4) * 5, 30);
      hill.position.set(Math.cos(a) * 190, -4, Math.sin(a) * 170 - 20);
      this.scene.add(hill);
    }
  }

  buildDynamic() {
    const w = this.world, T = this.assets.trees, P = this.assets.props;
    const n = w.plots.length;
    const wind = (mm) => ({ amp: 0.07, flutter: /leaves/.test(mm.name) ? 0.02 : 0, height: 7.6 });
    this.treeSets = Object.fromEntries(STAGES.map((st) => [st, new InstancedModel(this.node(T, `poplar_${st}`), n, { wind })]));
    for (const s of Object.values(this.treeSets)) this.scene.add(s.group);
    this.plots = new InstancedModel(this.node(P, 'plot'), n, { castShadow: false });
    this.scene.add(this.plots.group);
    this.stumps = new InstancedModel(this.node(P, 'stump'), n + 1);
    this.scene.add(this.stumps.group);
    this.bundles = new InstancedModel(this.node(P, 'log_bundle'), PILE_MAX + 24);
    this.scene.add(this.bundles.group);
    // "For sale" posts on plots not yet bought
    const signMat = new THREE.MeshStandardMaterial({ color: 0xf3e7c9, roughness: 0.8 });
    const postMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2e, roughness: 0.9 });
    this.signs = w.plots.map((p) => {
      const g = new THREE.Group();
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.0, 0.08), postMat); post.position.y = 0.5;
      const board = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.42, 0.04), signMat); board.position.y = 0.95;
      post.castShadow = board.castShadow = true;
      g.add(post, board); g.position.set(p.x + 0.8, 0, p.z + 0.8); g.rotation.y = 0.6;
      this.scene.add(g);
      return g;
    });
    const m = w.map;
    this.oldTree = this.node(T, 'poplar_old').clone();
    this.oldTree.position.set(m.old_tree.pos[0], 0, m.old_tree.pos[1]);
    this.oldTree.traverse((o) => { if (o.isMesh) o.material = addWind(o.material.clone(), { amp: 0.08, flutter: /leaves/.test(o.material.name) ? 0.02 : 0, height: 9.6 }); });
    this.scene.add(this.oldTree);
    this.trolley = this.node(P, 'hand_trolley').clone();
    this.trolley.visible = false;
    this.trolleyLoad = this.node(P, 'log_bundle').clone();
    this.trolleyLoad.position.set(0, 0.45, 0); this.trolleyLoad.rotation.y = Math.PI / 2; this.trolleyLoad.scale.setScalar(0.8);
    this.trolley.add(this.trolleyLoad);
    this.scene.add(this.trolley);
    // Markers: gold leaf over mature trees, water drop over thirsty young trees, FTUE ring
    const gold = new THREE.MeshStandardMaterial({ color: 0xf5c542, emissive: 0x8a6400, emissiveIntensity: 0.6, metalness: 0.3, roughness: 0.3 });
    const water = new THREE.MeshStandardMaterial({ color: 0x69c6e8, emissive: 0x1f6d8a, emissiveIntensity: 0.5, roughness: 0.1, transparent: true, opacity: 0.9 });
    this.markers = w.plots.map(() => { const mk = new THREE.Mesh(new THREE.OctahedronGeometry(0.28), gold); mk.visible = false; this.scene.add(mk); return mk; });
    this.drops = w.plots.map(() => { const d = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 8), water); d.scale.y = 1.4; d.visible = false; this.scene.add(d); return d; });
    this.oldMarker = new THREE.Mesh(new THREE.OctahedronGeometry(0.34), gold);
    this.oldMarker.position.set(m.old_tree.pos[0], 10.6, m.old_tree.pos[1]); this.scene.add(this.oldMarker);
    this.ring = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.07, 8, 48), gold);
    this.ring.rotation.x = -Math.PI / 2; this.ring.position.y = 0.15; this.ring.visible = false; this.scene.add(this.ring);
    this.scratch = { m: new THREE.Matrix4(), q: new THREE.Quaternion(), v: new THREE.Vector3(), s: new THREE.Vector3(), up: new THREE.Vector3(0, 1, 0) };
    this.prevOwner = null;
  }

  buildPeople() {
    const make = (gltf) => {
      const root = SkeletonUtils.clone(gltf.scene);
      const mixer = new THREE.AnimationMixer(root);
      const actions = {};
      for (const clip of gltf.animations) actions[clip.name] = mixer.clipAction(clip);
      // Only the big shapes cast shadows (shirt, trousers, head); hands, boots, belt and hair cards
      // add draw calls in the shadow pass without changing the shadow you can see.
      root.traverse((o) => { if (o.isMesh) { o.castShadow = /shirt|trousers|_head/.test(o.name); o.frustumCulled = false; } });
      const find = (suffix) => { let f = null; root.traverse((o) => { if (!f && o.name.endsWith(suffix)) f = o; }); return f; };
      const person = { root, mixer, actions, current: null, axe: find('_axe'), can: find('_can') };
      if (person.axe) person.axe.visible = false;
      if (person.can) person.can.visible = false;
      this.scene.add(root);
      return person;
    };
    this.owner = make(this.assets.owner);
    this.buyer = make(this.assets.buyer);
    this.buyer.root.visible = false;
    this.ownerLoad = this.node(this.assets.props, 'log_bundle').clone();
    this.ownerLoad.scale.setScalar(0.5);
    this.ownerLoad.visible = false;
    this.scene.add(this.ownerLoad);
    this.play(this.owner, 'idle');
    this.play(this.buyer, 'idle');
  }

  play(person, name, fade = 0.25) {
    if (person.current === name || !person.actions[name]) return;
    const next = person.actions[name];
    next.reset().setEffectiveWeight(1).fadeIn(fade).play();
    if (person.current) person.actions[person.current].fadeOut(fade);
    person.current = name;
    if (person.axe) person.axe.visible = name === 'chop';
    if (person.can) person.can.visible = name === 'water';
  }

  resize(w, h) {
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    const hfov = 2 * Math.atan(Math.tan((FOV * Math.PI) / 360) * this.camera.aspect);
    const fit = Math.min(95, 19 / Math.tan(hfov / 2));
    this.cam.maxDist = Math.max(75, fit + 10);
    this.cam.targetDist = this.cam.dist = Math.min(this.cam.maxDist, Math.max(44, fit));
    if (this.camera.aspect < 0.8) { this.cam.x = 1.5; this.cam.z = 0.5; }
  }

  // ------------------------------------------------------------ camera
  pan(dx, dz) { this.cam.x += dx; this.cam.z += dz; this.clampCam(); }
  zoom(factor) { this.cam.targetDist = Math.min(this.cam.maxDist, Math.max(this.cam.minDist, this.cam.targetDist * factor)); }
  focus(x, z) { this.cam.fx = x; this.cam.fz = z; }
  clampCam() { const b = this.bounds; this.cam.x = Math.min(b.maxX, Math.max(b.minX, this.cam.x)); this.cam.z = Math.min(b.maxZ, Math.max(b.minZ, this.cam.z)); }
  dragPan(dxPx, dyPx, heightPx) {
    const worldPerPx = (2 * this.cam.dist * Math.tan((FOV * Math.PI) / 360)) / heightPx;
    const rx = Math.cos(YAW), rz = -Math.sin(YAW);
    const fx = -Math.sin(YAW), fz = -Math.cos(YAW);
    this.pan((-dxPx * rx + (dyPx * fx) / Math.sin(PITCH)) * worldPerPx, (-dxPx * rz + (dyPx * fz) / Math.sin(PITCH)) * worldPerPx);
  }
  updateCamera(dt) {
    const c = this.cam;
    if (c.fx !== undefined) {
      c.x += (c.fx - c.x) * Math.min(1, dt * 3); c.z += (c.fz - c.z) * Math.min(1, dt * 3);
      if (Math.hypot(c.fx - c.x, c.fz - c.z) < 0.05) c.fx = c.fz = undefined;
    }
    c.dist += (c.targetDist - c.dist) * Math.min(1, dt * 8);
    const h = Math.sin(PITCH) * c.dist, r = Math.cos(PITCH) * c.dist;
    this.camera.position.set(c.x + Math.sin(YAW) * r, h, c.z + Math.cos(YAW) * r);
    this.camera.lookAt(c.x, 0, c.z);
    // keep the shadow frustum on what the camera sees
    if (this.sun) { this.sun.target.position.set(c.x, 0, c.z); this.sun.position.copy(this.sunDir).multiplyScalar(70).add(this.sun.target.position); }
  }
  pick(px, py, w, h) {
    const ndc = new THREE.Vector2((px / w) * 2 - 1, -(py / h) * 2 + 1);
    this.raycaster.setFromCamera(ndc, this.camera);
    const p = new THREE.Vector3();
    return this.raycaster.ray.intersectPlane(this.groundPlane, p) ? { x: p.x, z: p.z } : null;
  }
  project(x, y, z, w, h) {
    const v = new THREE.Vector3(x, y, z).project(this.camera);
    if (v.z > 1) return null;
    return { x: ((v.x + 1) / 2) * w, y: ((1 - v.y) / 2) * h, onScreen: v.x > -1 && v.x < 1 && v.y > -1 && v.y < 1 };
  }

  // ------------------------------------------------------------ effects
  burst(x, y, z, color, n = 8, spread = 1.2, up = 2) {
    if (!this.ready) return;
    if (this.reducedMotion) n = Math.ceil(n / 3);
    for (let i = 0; i < n; i++) {
      const p = new THREE.Mesh(new THREE.IcosahedronGeometry(0.05 + Math.random() * 0.05, 0), new THREE.MeshStandardMaterial({ color, roughness: 1, transparent: true }));
      p.position.set(x, y, z);
      this.scene.add(p);
      this.particles.push({ m: p, vx: (Math.random() - 0.5) * spread * 2, vy: up * (0.5 + Math.random()), vz: (Math.random() - 0.5) * spread * 2, life: 0.9 + Math.random() * 0.4 });
    }
  }
  fell(x, z, name, dir) {
    const t = this.node(this.assets.trees, name).clone();
    t.position.set(x, 0, z);
    this.scene.add(t);
    this.fallers.push({ m: t, t: 0, dir });
  }
  onEvent(e, state) {
    if (!this.ready) return;
    const w = this.world;
    const P = (id) => w.plots[id];
    switch (e.type) {
      case 'planted': { const p = P(e.plot); this.burst(p.x, 0.2, p.z, 0x6e4528, 10, 0.8, 2); break; }
      case 'watered': { const p = P(e.plot); this.burst(p.x, 1.0, p.z, 0x69c6e8, 12, 0.5, 1); break; }
      case 'felled': {
        const [x, z] = e.plot === 'old' ? w.map.old_tree.pos : [P(e.plot).x, P(e.plot).z];
        this.fell(x, z, e.plot === 'old' ? 'poplar_old' : 'poplar_mature', Math.atan2(x - state.owner.x, z - state.owner.z));
        this.burst(x, 1.0, z, 0x5f9a3a, 16, 1.6, 2.5);
        break;
      }
      case 'stacked': { const [x, z] = w.map.log_pile.pos; this.burst(x, 0.8, z, 0xd8b98a, 6, 0.6, 1.5); break; }
      case 'sold': this.play(this.buyer, 'cheer'); this.cheerUntil = this.time + 1.6; break;
      default: break;
    }
  }

  // ------------------------------------------------------------ per-frame update
  update(state, alpha, dt, ui = {}) {
    if (!this.ready) return;
    const w = this.world;
    const S = this.scratch;
    this.time += dt;
    WIND.uTime.value = this.time;
    WIND.uStrength.value = this.reducedMotion ? 0.25 : 1;
    WIND.uSunView.value.copy(this.sunDir).transformDirection(this.camera.matrixWorldInverse);
    // Trees per stage (instanced), plots, stumps, markers
    for (const s of Object.values(this.treeSets)) s.begin();
    this.plots.begin(); this.stumps.begin();
    w.plots.forEach((pd, i) => {
      const p = state.plots[i];
      this.signs[i].visible = !p.open;
      if (p.open) this.plots.push(S.m.compose(S.v.set(pd.x, 0, pd.z), S.q.identity(), S.s.set(1, 1, 1)));
      if (p.stump > 0) this.stumps.push(S.m.compose(S.v.set(pd.x, 0, pd.z), S.q.setFromAxisAngle(S.up, i), S.s.set(1, 1, 1)));
      let showMarker = false, showDrop = false;
      if (p.sp) {
        const stage = stageOf(w, p.prog);
        const span = { seedling: [0, 0.2], young: [0.2, 0.55], growing: [0.55, 1], mature: [1, 1] }[stage];
        const k = span[1] > span[0] ? (p.prog - span[0]) / (span[1] - span[0]) : 1;
        const sc = stage === 'mature' ? 1 : 0.72 + 0.28 * k;
        this.treeSets[stage].push(S.m.compose(S.v.set(pd.x, 0.06, pd.z), S.q.setFromAxisAngle(S.up, i * 1.7), S.s.set(sc, sc, sc)));
        showMarker = stage === 'mature';
        showDrop = stage === 'young' && p.wStage !== 'young';
      }
      const mk = this.markers[i];
      mk.visible = showMarker;
      if (showMarker) { mk.position.set(pd.x, 8.6 + Math.sin(this.time * 3 + i) * 0.2, pd.z); mk.rotation.y = this.time * 2; }
      const dr = this.drops[i];
      dr.visible = showDrop;
      if (showDrop) dr.position.set(pd.x, 3.0 + Math.sin(this.time * 4 + i) * 0.12, pd.z);
    });
    const ot = state.oldTree, m = w.map;
    this.oldTree.visible = ot.state === 'mature';
    this.oldMarker.visible = ot.state === 'mature';
    this.oldMarker.position.y = 10.6 + Math.sin(this.time * 3) * 0.2; this.oldMarker.rotation.y = this.time * 2;
    if (ot.state === 'stump') this.stumps.push(S.m.compose(S.v.set(m.old_tree.pos[0], 0, m.old_tree.pos[1]), S.q.identity(), S.s.set(1.4, 1.2, 1.4)));
    for (const s of Object.values(this.treeSets)) s.end();
    this.plots.end(); this.stumps.end();
    // Log bundles: pile by the shed (3 wide, 2 deep, layered) and drops under felled trees
    this.bundles.begin();
    const total = Math.min(PILE_MAX, pileTotal(state));
    for (let i = 0; i < total; i++) {
      const layer = Math.floor(i / 6), k = i % 6;
      const x = m.log_pile.pos[0] - 0.65 + (k % 3) * 0.65 + (layer % 2) * 0.1, z = m.log_pile.pos[1] - 0.65 + Math.floor(k / 3) * 1.3;
      this.bundles.push(S.m.compose(S.v.set(x, layer * 0.5, z), S.q.identity(), S.s.set(1, 1, 1)));
    }
    for (const d of state.drops) {
      const sc = 0.7 + 0.08 * Math.min(4, d.qty);
      this.bundles.push(S.m.compose(S.v.set(d.x, 0, d.z), S.q.setFromAxisAngle(S.up, d.id * 0.9), S.s.set(sc, sc, sc)));
    }
    this.bundles.end();
    // Owner: interpolated position, animation by job
    const o = state.owner;
    const prev = this.prevOwner || { x: o.x, z: o.z };
    const ox = prev.x + (o.x - prev.x) * alpha, oz = prev.z + (o.z - prev.z) * alpha;
    const R = this.owner.root;
    R.position.set(ox, 0, oz);
    let dr = o.dir - R.rotation.y; dr = Math.atan2(Math.sin(dr), Math.cos(dr));
    R.rotation.y += dr * Math.min(1, dt * 10);
    const moving = Math.hypot(o.x - prev.x, o.z - prev.z) > 0.001;
    const working = o.job && o.t > 0 ? o.job.k : null;
    const hasTrolley = !!state.owned.hand_trolley;
    let anim = 'idle';
    if (working === 'harvest' || working === 'harvest_old') anim = 'chop';
    else if (working === 'plant') anim = 'plant';
    else if (working === 'water') anim = 'water';
    else if (moving) anim = hasTrolley ? 'push' : o.carry ? 'carry' : 'walk';
    else if (o.carry && !hasTrolley) anim = 'carry';
    this.play(this.owner, anim);
    this.owner.mixer.update(anim === 'carry' && !moving ? 0 : dt);
    this.ownerLoad.visible = !!o.carry && !hasTrolley;
    if (this.ownerLoad.visible) {
      const a = R.rotation.y;
      this.ownerLoad.position.set(ox - Math.cos(a) * 0.2, 1.5, oz + Math.sin(a) * 0.2);
      this.ownerLoad.rotation.set(0, a, 0);
    }
    this.trolley.visible = hasTrolley;
    if (hasTrolley) {
      const a = R.rotation.y;
      this.trolley.position.set(ox + Math.sin(a) * 1.35, 0, oz + Math.cos(a) * 1.35);
      this.trolley.rotation.y = a + Math.PI / 2;
      this.trolleyLoad.visible = !!o.carry;
    }
    // Leo walks in, waits at the scale, waves while there are logs to sell
    const b = state.buyer, B = this.buyer.root;
    B.visible = b.state !== 'away';
    if (b.state === 'walking') {
      const k = 1 - b.t / w.e.owner.buyer_walk_s;
      B.position.set(m.buyer_enter_from[0] + (m.buyer_spot.pos[0] - m.buyer_enter_from[0]) * k, 0, m.buyer_enter_from[1] + (m.buyer_spot.pos[1] - m.buyer_enter_from[1]) * k);
      B.rotation.y = Math.atan2(m.buyer_spot.pos[0] - m.buyer_enter_from[0], m.buyer_spot.pos[1] - m.buyer_enter_from[1]);
      this.play(this.buyer, 'walk');
    } else if (b.state === 'present') {
      B.position.set(m.buyer_spot.pos[0], 0, m.buyer_spot.pos[1]);
      const want = Math.atan2(ox - m.buyer_spot.pos[0], oz - m.buyer_spot.pos[1]);
      let d2 = want - B.rotation.y; d2 = Math.atan2(Math.sin(d2), Math.cos(d2)); B.rotation.y += d2 * Math.min(1, dt * 4);
      if (!(this.cheerUntil > this.time)) this.play(this.buyer, pileTotal(state) > 0 ? 'wave' : 'idle');
    }
    this.buyer.mixer.update(dt);
    // FTUE ring
    if (ui.ring) {
      this.ring.visible = true; this.ring.position.x = ui.ring.x; this.ring.position.z = ui.ring.z;
      this.ring.scale.setScalar(1 + Math.sin(this.time * 4) * (this.reducedMotion ? 0 : 0.1));
    } else this.ring.visible = false;
    // Particles and falling trees
    for (const p of this.particles) {
      p.life -= dt; p.vy -= 6 * dt;
      p.m.position.x += p.vx * dt; p.m.position.y = Math.max(0.05, p.m.position.y + p.vy * dt); p.m.position.z += p.vz * dt;
      p.m.material.opacity = Math.max(0, Math.min(1, p.life));
    }
    this.particles = this.particles.filter((p) => { if (p.life > 0) return true; this.scene.remove(p.m); p.m.geometry.dispose(); p.m.material.dispose(); return false; });
    for (const f of this.fallers) {
      f.t += dt;
      const k = Math.min(1, f.t / 1.1);
      f.m.rotation.order = 'YXZ'; f.m.rotation.y = f.dir; f.m.rotation.x = (Math.PI / 2) * k * k;
      if (f.t > 1.4) f.m.position.y -= dt * 4;
    }
    this.fallers = this.fallers.filter((f) => { if (f.t < 2.4) return true; this.scene.remove(f.m); return false; });
    this.updateCamera(dt);
    this.renderer.render(this.scene, this.camera);
  }
  beforeTick(state) { this.prevOwner = { x: state.owner.x, z: state.owner.z }; }
  info() {
    const i = this.renderer.info;
    return { triangles: i.render.triangles, calls: i.render.calls, textures: i.memory.textures, geometries: i.memory.geometries, quality: this.qualityName };
  }
}
