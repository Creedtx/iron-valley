// Hand tools (build 0.72, a player's Level 7 picture: the yard broom held the wrong way round, its stick leaning away from
// the man, its head lying loose in front of him; and the snow shovel of 0.43 slid along ahead of hands that hung at the sides).
// One rule for every long tool: a tool is one stiff piece, a head at one end of a shaft; where the job puts the head and the
// hand puts the shaft is where the tool is, and then the arms reach for the shaft, whatever the figure is doing. And a tool
// is only in somebody's hands while the job it is for goes on: anything else (tea, dinner, the whistle), and it is put away.
export function makeTools({ THREE, std, BX, CY, now, ground = () => 0 }){
  const V = () => new THREE.Vector3(), v1 = V(), v2 = V(), v3 = V(), v4 = V(), v5 = V(), hd = V(), up = V(), fw = V(), rt = V(), m4 = new THREE.Matrix4(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), q3 = new THREE.Quaternion(), HAND = new Map();
  const mesh = (g, m, x, y, z) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; return o; };
  // the figures' measures: the hands' height and how far ahead of the body, the length of a shaft, the shoulder a tool is carried on
  const FIG = { plain:{ y:.6, z:.33, len:.92, sx:.25, sy:.98 }, hd:{ y:1.02, z:.36, len:1.4, sx:.22, sy:1.56 } }, fig = c => c.hd ? FIG.hd : FIG.plain;
  const TILT = .58;   // a shaft in use leans back over the hands by this much; the heads are set on it so that they lie flat then
  // the meshes: the foot of the shaft at 0, the shaft up along y, the head ahead of it (+z)
  const MAKE = {
    broom(f){ const g = new THREE.Group(), b = new THREE.Group(), w = std('#a8794a'), br = std('#5b4630', .95), k = f.len / .92; b.rotation.x = TILT; b.add(mesh(BX(.38 * k, .05, .085), w, 0, .1, 0), mesh(BX(.37 * k, .085, .075), br, 0, .043, 0)); g.add(b, mesh(CY(.017 * k, f.len, 7), w, 0, f.len / 2 + .07, 0)); return g; },
    shovel(f){ const g = new THREE.Group(), b = new THREE.Group(), steel = std('#6b7177', .45, .7), wood = std('#8a6a44', .8), k = f.len / .92; b.rotation.x = TILT; b.scale.setScalar(k); const bl = mesh(BX(.28, .014, .27), steel, 0, .012, .135); bl.rotation.x = .06; b.add(bl, mesh(BX(.28, .06, .012), steel, 0, .032, .004), mesh(BX(.012, .045, .24), steel, -.134, .026, .13), mesh(BX(.012, .045, .24), steel, .134, .026, .13));
      const n = f.len * .92; g.add(b, mesh(CY(.016 * k, n, 7), wood, 0, n / 2 + .02, 0), mesh(BX(.12 * k, .024, .028), std('#2c2f33', .6), 0, n + .03, 0)); return g; },
    flag(f){ const g = new THREE.Group(), n = f.len * .62, cl = new THREE.Mesh(new THREE.PlaneGeometry(.38, .27, 4, 1), new THREE.MeshLambertMaterial({ color:'#2f8a45', side:THREE.DoubleSide })); cl.position.set(0, n - .15, .2); cl.rotation.y = Math.PI / 2; g.add(mesh(CY(.013, n, 6), std('#8a6a44', .8), 0, n / 2, 0), cl); return g; },
  };
  const make = (kind, c) => { const g = MAKE[kind](fig(c || {})); g.traverse(o => { o.userData.noSnow = true; }); g.userData.dyn = true; return g; };
  // the tool laid between its foot H and the way up its shaft, its head facing f
  function lay(g, f){ up.normalize(); fw.copy(f).addScaledVector(up, -f.dot(up)).normalize(); rt.crossVectors(up, fw); m4.makeBasis(rt, up, fw); g.quaternion.setFromRotationMatrix(m4); g.position.copy(hd); }
  const on = (t, s, out) => out.copy(hd).addScaledVector(up, s);   // a place on the shaft, s from the foot
  const arms = c => c.armB ||= (() => { const r = {}; c.o.traverse(b => { if (b.isBone && /^(upper_arm|forearm|hand)[LR]$/.test(b.name)) r[b.name] = b; }); return r; })();
  // the lower hand: as far down the shaft as that arm is long
  function low(c, t, top, s){ const B = arms(c), U = B.upper_armL, F = B.forearmL; on(t, s, t.L); if (!U || !F) return; c.o.updateWorldMatrix(true, true); const S = v3.setFromMatrixPosition(U.matrixWorld), E = v4.setFromMatrixPosition(F.matrixWorld), k = c.o.scale.y || 1, L = (S.distanceTo(E) + E.distanceTo(handOf(c, F, B.handL))) / k - .01; c.o.worldToLocal(S); while (s < top - .05 && t.L.distanceTo(S) > L) on(t, s += .02, t.L); }
  // the head rests on the ground that is really under it (up a ramp it lay inside the slope); over an edge it stays level
  function rest(c){ const o = c.o, k = o.scale.x || 1, s = Math.sin(o.rotation.y), n = Math.cos(o.rotation.y), dy = (ground(o.position.x + (hd.x * n + hd.z * s) * k, o.position.z + (hd.z * n - hd.x * s) * k) - o.position.y) / k; if (Math.abs(dy) < .3) hd.y += dy; }
  // the jobs: where the head is, which way the shaft runs, and where along it the hands are
  const POSE = {
    // sweeping: the top hand stays, the head swings from side to side in front of the feet
    sweep(c, f, t){ const s = Math.sin(now() * 4.6), a = v1.set(-.03, f.y + .09, f.z - .1); hd.set(.1 + s * f.len * .3, .005, a.z + Math.sqrt(Math.max(.04, .36 * f.len * f.len - s * s * .02))); rest(c); up.copy(a).sub(hd); const n = up.length(); lay(t.g, v2.set(s * .25, 0, 1)); on(t, n, t.R); low(c, t, n, n - .26 * f.len); },
    // pushed along flat on the ground, sliding a little to and fro
    push(c, f, t){ const a = v1.set(0, f.y + .06, f.z - .12), s = Math.sin(now() * 4.2) * .03; hd.set(.04, .004, a.z + a.y * Math.tan(TILT) + s); rest(c); up.copy(a).sub(hd); const n = up.length(); lay(t.g, v2.set(0, 0, 1)); on(t, n, t.R); low(c, t, n, n - .26 * f.len); },
    // the load lifted and thrown to the side
    throw(c, f, t){ const k = Math.max(0, Math.sin(now() * 7.5)), a = v1.set(-.1 + k * .07, f.y + .06, f.z - .1 - k * .06); hd.set(.04 + (t.side || 1) * k * f.len * .42, .05 + k * f.len * .42, a.z + f.len * (.62 - .12 * k)); rest(c); up.copy(a).sub(hd); const n = up.length(); lay(t.g, v2.set((t.side || 1) * k * 1.1, 0, 1)); on(t, n, t.R); low(c, t, n, n - .26 * f.len); },
    // on the way: sloped over the right shoulder, the head up behind, the hand low on the shaft in front
    carry(c, f, t){ const a = v1.set(-f.sx - .02, f.y + .08, f.z - .1), b = v2.set(-f.sx, f.sy, -.08); up.copy(a).sub(b).normalize(); hd.copy(a).addScaledVector(up, -f.len * .84); lay(t.g, v3.set(0, 1, -.2)); on(t, f.len * .84, t.R); t.L.x = NaN; },
    // the dispatcher's flag, waved over his head
    wave(c, f, t){ const s = Math.sin(now() * 5); hd.set(-.27 - s * .06, f.y + .34 * f.len / .92, .17); up.set(-.25 - s * .6, 1, .12); lay(t.g, v3.set(s >= 0 ? .2 : -.2, 0, 1)); on(t, .05, t.R); t.L.x = NaN; },
  };
  // the hand's place on the lower arm (on the lifelike figures the hand is a bone of its own)
  function handOf(c, F, hand){ if (hand) return v5.set(0, .09, 0).applyMatrix4(hand.matrixWorld); let h = HAND.get(c.model); if (!h) { h = new THREE.Vector3(0, .2, 0); c.o.traverse(m => { if (!m.isSkinnedMesh || h.n || !/body/.test(m.name) || !m.visible) return; const i = m.skeleton.bones.indexOf(F); if (i < 0) return; const p = m.geometry.attributes.position, s = m.geometry.attributes.skinIndex, w = m.geometry.attributes.skinWeight, L = [], x = new THREE.Vector3(); for (let k = 0; k < p.count; k++) { if (s.getX(k) !== i || w.getX(k) < .6) continue; L.push(x.fromBufferAttribute(p, k).applyMatrix4(m.bindMatrix).applyMatrix4(m.skeleton.boneInverses[i]).clone()); } if (L.length < 8) return; const far = Math.max(...L.map(e => e.y)), E = L.filter(e => e.y > far - .09); h.set(0, 0, 0); for (const e of E) h.add(e); h.divideScalar(E.length); h.n = E.length; }); HAND.set(c.model, h); }
    return v5.copy(h).applyMatrix4(F.matrixWorld); }
  function turn(b, from, to){ q1.setFromUnitVectors(from.normalize(), to.normalize()); b.parent.getWorldQuaternion(q2); q3.copy(q2).invert().multiply(q1).multiply(q2); b.quaternion.premultiply(q3); b.updateWorldMatrix(false, true); }
  // one arm reaches for a place (in the person's own measure): shoulder, elbow, hand; the elbow points down and out
  function reach(c, side, at){ const B = arms(c), U = B['upper_arm' + side], F = B['forearm' + side], N = B['hand' + side]; if (!U || !F) return Infinity;
    const G = v4.copy(at); c.o.localToWorld(G); const S = v1.setFromMatrixPosition(U.matrixWorld), E = v2.setFromMatrixPosition(F.matrixWorld), H = handOf(c, F, N), a = S.distanceTo(E), b = E.distanceTo(H), d = Math.min(Math.max(S.distanceTo(G), Math.abs(a - b) + .01), a + b - .004), dir = v3.copy(G).sub(S).normalize(), x = (a * a - b * b + d * d) / (2 * d), y = Math.sqrt(Math.max(0, a * a - x * x));
    const pole = hd.set(side === 'L' ? .55 : -.55, -1, -.35).transformDirection(c.o.matrixWorld); pole.addScaledVector(dir, -pole.dot(dir)).normalize(); const K = up.copy(S).addScaledVector(dir, x).addScaledVector(pole, y);
    turn(U, fw.copy(E).sub(S), rt.copy(K).sub(S)); E.setFromMatrixPosition(F.matrixWorld); const H2 = handOf(c, F, N); turn(F, fw.copy(H2).sub(E), rt.copy(G).sub(E)); return handOf(c, F, N).distanceTo(G); }
  function give(c, kind, mode = 'carry', job = null){ if (c.tool && c.tool.kind === kind) return c.tool; drop(c); const g = make(kind, c); c.o.add(g); return c.tool = { kind, g, mode, side:1, job, R:V(), L:V(), miss:0 }; }
  function drop(c){ if (c.tool) { c.tool.g.removeFromParent(); c.tool = null; } }
  // every frame after the figure has moved: the tool where the job puts it, the hands on it; put away when the job is over
  function pose(c){ const t = c.tool; if (t) { if (t.job && !t.job(c)) { drop(c); return; } if (t.g.visible === false) return; POSE[t.mode](c, fig(c), t); } const h = t || c.hands; if (!h) return; c.o.updateWorldMatrix(true, true); let m = 0; for (const s of ['R', 'L']) if (h[s] && !Number.isNaN(h[s].x)) m = Math.max(m, reach(c, s, v5.copy(h[s]).clone())); h.miss = m; }
  return { make, give, drop, pose, fig };
}
