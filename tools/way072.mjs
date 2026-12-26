// Build 0.72: everybody takes the shortest sensible way. The way-finder's answer is held against the true shortest walk, found here on its own on a 15 cm grid of the
// same ground (a person 54 cm wide, no step on the road except on a zebra): from everywhere to everywhere, work spots and open ground alike.
// IV_SAVES=<folder with save_l<n>.json> node tools/way072.mjs <url> <out> <level> [dump]
import { openWorks } from './level_base.mjs';
import fs from 'fs';
const [url, out, lvS, dump] = process.argv.slice(2), lv = +lvS;
const T = await openWorks(url, `${out}/way${lv}`, lv > 1 ? `${process.env.IV_SAVES}/save_l${lv - 1}.json` : 'new', { fast:true }), { ev, run, check, done } = T;
await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); if (lv > 1) await T.startAt(lv); await run(4);
const R = await ev(many => {
  const v = window.__iv, P = v.P, st = .15, rad = .27; for (const k of ['truck', 'supply', 'vehTmp']) v.COL.delete(k);   // the lorries come and go: the ground is judged without them
  const gone = v.parkForks ? v.parkForks() : null, lim = v.siteBounds(), x0 = lim[0], z0 = lim[2], nx = Math.floor((lim[1] - x0) / st), nz = Math.floor((lim[3] - z0) / st), free = new Uint8Array(nx * nz).fill(1), X = i => x0 + (i + .5) * st, Z = j => z0 + (j + .5) * st;
  const mark = ([a, b, c, d], r) => { for (let j = Math.max(0, Math.floor((b - r - z0) / st) - 1); j <= Math.min(nz - 1, Math.ceil((d + r - z0) / st)); j++) for (let i = Math.max(0, Math.floor((a - r - x0) / st) - 1); i <= Math.min(nx - 1, Math.ceil((c + r - x0) / st)); i++) { const dx = Math.max(a - X(i), 0, X(i) - c), dz = Math.max(b - Z(j), 0, Z(j) - d); if (r ? dx * dx + dz * dz < r * r : dx === 0 && dz === 0) free[j * nx + i] = 0; } };
  for (const [k, b] of v.COL) if (!k.startsWith('gateShut')) mark(b, rad); for (const b of v.NAVOUT) mark(b, 0);
  const cell = (x, z) => { const i = Math.floor((x - x0) / st), j = Math.floor((z - z0) / st); let best = -1, bd = 1e9; for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) { const p = i + a, q = j + b; if (p < 0 || q < 0 || p >= nx || q >= nz || !free[q * nx + p]) continue; const d = Math.hypot(X(p) - x, Z(q) - z); if (d < bd) { bd = d; best = q * nx + p; } } return best; };
  // sixteen directions: at most 3 % longer than the straight line
  const D = []; for (const [a, b] of [[1, 0], [0, 1], [1, 1], [2, 1], [1, 2]]) for (const s of [1, -1]) for (const t of [1, -1]) { const q = [a * s, b * t]; if (!D.some(e => e[0] === q[0] && e[1] === q[1])) D.push(q); }
  const dist = new Float32Array(nx * nz);
  const flood = s => { dist.fill(1e9); const B = []; const put = (c, d) => { const k = Math.floor(d / .1); (B[k] ||= []).push(c); }; dist[s] = 0; put(s, 0);
    for (let k = 0; k < B.length; k++) { const L = B[k]; if (!L) continue; for (let q = 0; q < L.length; q++) { const c = L[q], d = dist[c]; if (Math.floor(d / .1) !== k) continue; const i = c % nx, j = (c / nx) | 0; for (const [a, b] of D) { const p = i + a, r = j + b; if (p < 0 || r < 0 || p >= nx || r >= nz) continue; const e = r * nx + p; if (!free[e]) continue;
      if (a && b && (!free[j * nx + p] && !free[r * nx + i])) continue; const nd = d + Math.hypot(a, b) * st; if (nd < dist[e] - 1e-4) { dist[e] = nd; put(e, nd); } } } B[k] = null; } };
  const home = cell(...P.frontIn); flood(home); const reach = new Uint8Array(nx * nz); for (let i = 0; i < reach.length; i++) reach[i] = dist[i] < 1e8 ? 1 : 0;
  // the places: every spot of the works' own list, and open ground every few metres
  const spots = [], add = (n, x, z) => { if (!isFinite(x) || !isFinite(z)) return; const c = cell(x, z); if (c < 0 || !reach[c]) return; x = X(c % nx); z = Z((c / nx) | 0); if ( spots.some(s => Math.hypot(s.x - x, s.z - z) < .8)) return; spots.push({ n, x, z, c }); };
  for (const k in P) { const p = P[k]; if (!Array.isArray(p)) continue; if (typeof p[0] === 'number') add(k, p[0], p.length > 2 ? p[2] : p[1]); }
  const n0 = spots.length; for (let z = z0 + .7; z < lim[3]; z += 3.1) for (let x = x0 + .7 + (Math.round(z * 10) % 7) * .3; x < lim[1]; x += 3.7) { const c = cell(x, z); if (c >= 0 && reach[c]) add('ground', X(c % nx), Z((c / nx) | 0)); }
  if (v.WAY) { v.WAY.stat.asked = 0; v.WAY.stat.all = true; } let pairs = 0, thru = 0, msWay = 0; const bad = [], walls = [], every = Math.max(1, Math.round(spots.length / many)), src = spots.filter((s, i) => i % every === 0), odd = Math.ceil(spots.length / 180);   // from some thirty places (or as many as asked) to all the others
  for (const s of src) { flood(s.c); for (const [ti, t] of spots.entries()) { if (t === s || t.n === 'ground' && ti % odd) continue; const best = dist[t.c]; if (best > 1e8 || best < 1.5) continue; pairs++; const ta = performance.now(); const w = v.findPath(s.x, s.z, t.x, t.z); msWay += performance.now() - ta; let len = 0, px = s.x, pz = s.z, hit = null; for (const [i, q] of w.entries()) { len += Math.hypot(q[0] - px, q[1] - pz); if (!hit && v.segBlocked(px, pz, q[0], q[1], .02)) hit = [px, pz, q[0], q[1], i]; px = q[0]; pz = q[1]; }
      if (hit || w.cut) { thru++; if (walls.length < 400) walls.push([s.n, s.x, s.z, t.n, t.x, t.z, hit]); }
      if (len > best * 1.1 + 1) bad.push({ by:len - best, len, best, s:[s.n, s.x, s.z], t:[t.n, t.x, t.z], w }); } }
  bad.sort((a, b) => b.by - a.by); return { ms:msWay / pairs, stat:v.WAY && { ...v.WAY.stat }, spots:spots.length, pairs, thru, walls, bad:bad.slice(0, 3000), nbad:bad.length, nav:v.NAV.length, col:[...v.COL].map(([k, b]) => [k, [...b]]), navs:v.NAV.map(n => [n.x, n.z, n.nb]), out:v.NAVOUT, lim }; }, +(process.env.WAY_N || 30));
const f1 = n => (+n).toFixed(1), at = q => `${q[0]} ${f1(q[1])},${f1(q[2])}`, seen = [];
for (const b of R.bad) { if (seen.length >= 6) break; if (seen.some(o => Math.hypot(o.s[1] - b.s[1], o.s[2] - b.s[2]) + Math.hypot(o.t[1] - b.t[1], o.t[2] - b.t[2]) < 9)) continue; seen.push(b); }
check(R.nbad === 0, `Level ${lv}: nobody goes a long way round (${R.pairs} walks between ${R.spots} places, ${R.nbad} more than a tenth and a metre over the shortest): ${seen.map(b => `${at(b.s)} to ${at(b.t)}: ${f1(b.len)} m, could be ${f1(b.best)}`).join(' | ')}`);
check(R.thru === 0, `Level ${lv}: there is a way to every place, and none goes through a wall (${R.thru} do): ${R.walls.slice(0, 5).map(w => `${w[0]} ${f1(w[1])},${f1(w[2])} to ${w[3]} ${f1(w[4])},${f1(w[5])}${w[6] ? ` through something from ${w[6].slice(0, 4).map(f1).join(',')}` : ''}`).join(' | ')}`);
console.log(`way search: ${R.ms.toFixed(3)} ms a walk`, JSON.stringify(R.stat));
console.log('the ground:', JSON.stringify(R.lim));
if (dump) fs.writeFileSync(`${out}/way${lv}.json`, JSON.stringify(R)); done();
