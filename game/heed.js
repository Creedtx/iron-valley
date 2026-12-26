// Whoever drives and whoever goes on foot (build 0.72, a player: at five o'clock the owner's car and the dog went through each other).
// One question for both sides: which ground will this vehicle's whole body cover on its own way from here? The driver stops while somebody is on the
// next metres of it; and nobody with four legs steps onto it, or stays on it, while the vehicle is coming. A vehicle here is
//   { m, at(d) -> { x, z, yaw } (yaw: how its body stands), s: where it is on its way, len, L:{ front, back, half }, v: how fast, waits: it stands for the dog }
export function makeHeed({ moving, now }){
  let list = [], asked = -1; const was = new WeakMap();
  // everything that drives, once a moment, with its speed as it really goes
  function all(){ const t = now(); if (t === asked) return list; asked = t; list = moving();
    for (const e of list) { const p = e.m.position, w = was.get(e.m); if (!w) { was.set(e.m, { x:p.x, z:p.z, t, v:0 }); e.v = 0; continue; } const dt = t - w.t; if (dt > 0) { const d = Math.hypot(p.x - w.x, p.z - w.z); w.v = dt > 1 || d > 3 ? 0 : d / dt; w.x = p.x; w.z = p.z; w.t = t; } e.v = w.v; }
    return list; }
  const met = (e, d, x, z, r) => { const q = e.at(Math.min(e.len, d)), c = Math.cos(q.yaw), n = Math.sin(q.yaw), dx = x - q.x, dz = z - q.z, a = dx * c - dz * n; return a > -e.L.back - r && a < e.L.front + r && Math.abs(dx * n + dz * c) < e.L.half + r; };
  // how many metres it still goes before its body is on whoever stands at x, z (Infinity: not within the next `far` metres)
  function reach(e, x, z, r, far){ const p = e.m.position; if (Math.hypot(x - p.x, z - p.z) > far + 5) return Infinity; for (let k = 0; k <= far && e.s + k < e.len + .3; k += .3) if (met(e, e.s + k, x, z, r)) return k; return Infinity; }
  // the ground it needs soon: what it covers in the next two seconds, and never less than a car's length
  const soon = e => Math.max(3, e.v * 1.9 + 1.6);
  // one that is really coming at x, z (from: whoever is on that ground already is not kept from walking off it)
  const coming = (x, z, r) => all().find(e => e.v > .12 && reach(e, x, z, r, soon(e)) < Infinity) || null;
  // the nearest place clear of the ways of all of them, that `ok` allows
  function refuge(x, z, ok, far = 14, cost = null){ const L = all().filter(e => Math.hypot(e.m.position.x - x, e.m.position.z - z) < far + 12); let best = null, bc = 1e9;
    for (let r = .4; r <= 6.4; r += .4) { if (r > bc) break; for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8, q = [x + Math.cos(a) * r, z + Math.sin(a) * r], c = r + (cost ? cost(q) : 0); if (c >= bc || L.some(e => reach(e, q[0], q[1], .5, far) < Infinity) || !ok(q)) continue; bc = c; best = q; } }
    return best; }
  return { all, reach, soon, coming, refuge };
}
