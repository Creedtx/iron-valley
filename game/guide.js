// Build 0.83: the one way the game shows where to go (a player's video, 29 Dec 2026: a small flat arrow at his feet, a round one at the edge of the screen and a brown one over the
// goal, three signs for one job). Now there are two things and no more:
//   the way   a strip of light on the ground from his feet along the real walking way; broad chevrons run along it to the goal. It lies on the ground like paint: people walk over it,
//             it climbs the ramps, and where a wall or a machine stands in front of it it shows through faintly
//   the pin   one round sign with the job's picture. It stands over the goal; while the goal is off the screen it waits at the edge, its tip turned to where the goal is
// Neither is ever small print: no words. Red instead of the works' colour for what is urgent. What leads where is not decided here (objective, guideSpot, footWay in game.js)
export function makeGuide(D){
  const { THREE, scene, cam, groundY } = D, G = { shown:0, len:0, on:false, COL:['#1f8fff', '#ffffff'] };
  const HW = .32, GAP = .3, MAX = 13.6, N = Math.ceil(MAX / GAP) + 2;   // half its width, a sample every 30 cm, how far ahead it is drawn
  const pos = new Float32Array(N * 2 * 3), dat = new Float32Array(N * 2 * 3), idx = []; for (let i = 0; i < N - 1; i++) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); geo.setAttribute('dat', new THREE.BufferAttribute(dat, 3).setUsage(THREE.DynamicDrawUsage)); geo.setIndex(idx);
  const uni = { uT:{ value:0 }, uA:{ value:0 }, uCol:{ value:new THREE.Color() }, uIn:{ value:new THREE.Color() } };
  const mat = (depthFunc, k) => new THREE.ShaderMaterial({ transparent:true, depthWrite:false, depthFunc, side:THREE.DoubleSide, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-8, uniforms:{ ...uni, uK:{ value:k } },
    vertexShader:'attribute vec3 dat; varying vec3 v; void main(){ v = dat; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    // v.x: metres to the goal, v.y: across (-1..1), v.z: metres from his feet
    fragmentShader:`uniform float uT, uA, uK; uniform vec3 uCol, uIn; varying vec3 v;
      float sm(float a, float b, float x){ return smoothstep(a, b, x); }
      void main(){ float e = abs(v.y), w = fwidth(v.x) + .012, m = mod(v.x - e * .26 + uT * 1.2, .8);            // the chevrons run towards the goal, and point there too: the tip (the middle, e = 0) is nearer to it than the ends
        float ch = sm(.0, w * 1.5, m) * (1. - sm(.2 - w, .2 + w * .5, m)) * (1. - sm(.56, .64, e));
        float side = 1. - sm(.88, .99, e), rim = sm(.74, .81, e) * side;
        float ends = sm(.45, .95, v.z) * (1. - sm(9.5, 13.2, v.z)) * sm(.5, .9, v.x);
        float a = side * mix(.8, .95, max(ch, rim)); vec3 c = mix(uCol, uIn, max(ch, rim));
        gl_FragColor = vec4(c, a * ends * uA * uK); if (gl_FragColor.a < .004) discard;
        #include <colorspace_fragment>
      }` });
  const top = new THREE.Mesh(geo, mat(THREE.LessEqualDepth, 1)), thru = new THREE.Mesh(geo, mat(THREE.GreaterDepth, .2)); for (const m of [thru, top]) { m.frustumCulled = false; m.renderOrder = 6; m.visible = false; scene.add(m); } G.mesh = top;
  G.colour = (edge, core) => { uni.uCol.value.set(edge); uni.uIn.value.set(core); };
  // the corners of the way, rounded over half a metre: he does not walk like a chess piece either
  function round(L){ const R = [L[0]]; for (let i = 1; i < L.length - 1; i++) { const a = L[i - 1], b = L[i], c = L[i + 1], u = Math.hypot(b[0] - a[0], b[1] - a[1]), w = Math.hypot(c[0] - b[0], c[1] - b[1]); if (u < .05 || w < .05) continue; const d = Math.min(.5, u * .45, w * .45), p = [b[0] + (a[0] - b[0]) * d / u, b[1] + (a[1] - b[1]) * d / u], q = [b[0] + (c[0] - b[0]) * d / w, b[1] + (c[1] - b[1]) * d / w];
      for (const t of [0, .25, .5, .75, 1]) { const s = 1 - t; R.push([s * s * p[0] + 2 * s * t * b[0] + t * t * q[0], s * s * p[1] + 2 * s * t * b[1] + t * t * q[1]]); } } R.push(L[L.length - 1]); return R; }
  // way: points from his feet to the goal (null: none), dt: seconds
  G.way = (way, dt, t) => { const want = way && way.length > 1 ? 1 : 0; G.shown += (want - G.shown) * Math.min(1, dt * (want ? 9 : 14)); if (G.shown < .01) G.shown = 0; uni.uA.value = G.shown; uni.uT.value = t; top.visible = thru.visible = G.shown > 0; G.on = !!want; if (!want) return;
    const L = round(way), cum = [0]; for (let i = 1; i < L.length; i++) cum.push(cum[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1])); const len = G.len = cum[cum.length - 1]; let k = 0, n = 0; const at = s => { while (k < L.length - 2 && cum[k + 1] < s) k++; const d = cum[k + 1] - cum[k] || 1, f = (s - cum[k]) / d; return [L[k][0] + (L[k + 1][0] - L[k][0]) * f, L[k][1] + (L[k + 1][1] - L[k][1]) * f]; }, P = [];
    // samples at fixed places counted from the goal, so that nothing swims while he walks
    const end = Math.min(len, MAX), first = (len % GAP), S = [0]; for (let s = first < .02 ? first + GAP : first; s <= end + .001 && S.length < N; s += GAP) S.push(Math.min(s, len)); for (const s of S) P.push([...at(s), s]);
    for (let i = 0; i < P.length; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], q = Math.hypot(dx, dz) || 1, nx = -dz / q * HW, nz = dx / q * HW, y = groundY(P[i][0], P[i][1]) + .05; for (const e of [-1, 1]) { const o = (i * 2 + (e > 0 ? 1 : 0)) * 3; pos[o] = P[i][0] + nx * e; pos[o + 1] = y; pos[o + 2] = P[i][1] + nz * e; dat[o] = len - P[i][2]; dat[o + 1] = e; dat[o + 2] = P[i][2]; } n++; }
    geo.setDrawRange(0, Math.max(0, n - 1) * 6); geo.attributes.position.needsUpdate = geo.attributes.dat.needsUpdate = true; };
  // a place to stand that has no ring of its own: a ring of light in the same colour (null: none)
  const spot = new THREE.Mesh(new THREE.RingGeometry(.52, .62, 48), new THREE.MeshBasicMaterial({ transparent:true, depthWrite:false, toneMapped:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-8 })); spot.rotation.x = -Math.PI / 2; spot.renderOrder = 6; spot.visible = false; scene.add(spot); G.ring = spot;
  G.spot = (at, t) => { spot.visible = !!at; if (!at) return; const k = .5 + .5 * Math.sin(t * 3.4); spot.position.set(at[0], groundY(at[0], at[1]) + .04, at[1]); spot.scale.setScalar(1 + k * .06); spot.material.color.copy(uni.uCol.value); spot.material.opacity = .65 + k * .35; };
  /* ---------------------------------------------------------------- the pin */
  const el = D.pin, body = el && el.querySelector('.pb'), tip = el && el.querySelector('.pt'), pic = el && el.querySelector('.pi'), P = G.pin = { on:false, x:0, y:0, a:Math.PI / 2, ic:'', edge:false };
  // w: { x, y, a, edge } on the screen: the point the tip touches (over the goal) or the middle of the sign (at the edge), a: where the tip looks. ic: the picture. null: no pin
  G.pinAt = (w, ic, alert, dt) => { if (!el) return; if (!w) { if (P.on) { P.on = false; el.classList.remove('on'); } return; }
    const R = 30, x = w.edge ? w.x : w.x - Math.cos(w.a) * R, y = w.edge ? w.y : w.y - Math.sin(w.a) * R, jump = !P.on || Math.hypot(x - P.x, y - P.y) > 260, k = jump ? 1 : Math.min(1, dt * (w.edge || P.edge ? 10 : 24)), da = Math.atan2(Math.sin(w.a - P.a), Math.cos(w.a - P.a));
    P.x += (x - P.x) * k; P.y += (y - P.y) * k; P.a += da * (jump ? 1 : Math.min(1, dt * 12)); el.style.transform = `translate(${P.x.toFixed(1)}px,${P.y.toFixed(1)}px)`; tip.style.transform = `rotate(${P.a.toFixed(3)}rad)`;
    if (ic !== P.ic) { P.ic = ic; pic.innerHTML = D.icon(ic, 'currentColor', 2.3); } if (P.edge !== !!w.edge || jump) { P.edge = !!w.edge; el.classList.toggle('edge', P.edge); } if (P.alert !== !!alert) { P.alert = !!alert; el.classList.toggle('alert', P.alert); } if (!P.on) { P.on = true; el.hidden = false; void body.offsetWidth; el.classList.add('on'); } };
  return G;
}
