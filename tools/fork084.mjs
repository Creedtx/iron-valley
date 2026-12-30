// Build 0.84: the forklift at the loading dock never shuts the owner in. He loads the lorry by hand there, in a corner whose only way out is the one the forklift comes in by.
//   beside: he is on his way out, right beside it, as it rolls in: it goes on to its place (it stopped 18 cm short of it and waited for him, and he could not get past)
//   front: he stands before its forks: it waits, then backs off the way it came until he can walk out, and comes back once he has gone (its backing never began on the ramp)
// IV_SAVES=<folder with save_l<N>.json> node tools/fork084.mjs <url> <out> <level 5..16>
import { openWorks } from './level_base.mjs';
const [url, out, lv = '16'] = process.argv.slice(2), t = await openWorks(url, out, `${process.env.IV_SAVES}/save_l${lv - 1}.json`, { fast:true }), { ev, check } = t; await t.startAt(+lv); await t.day(1, 45); await t.run(2);
const scene = (kind, from) => ev(([kind, from]) => { const v = window.__iv, f = v.fork, p = v.owner.o.position, G = [15.03, 5.75], R = { kind, from }; v.hold = true; v.joy.x = v.joy.y = 0; v.evNext = 1e9; while (v.cardOpen) v.nextCard(); v.closeOffice(); v.bolt.o.position.set(-12, 0, 8);
  const alone = () => { for (const c of v.staffObj.values()) if (!c.seated && Math.hypot(c.o.position.x - 15, c.o.position.z - 6) < 4) { c.o.position.set(9.4, c.o.position.y, 1); c.path = null; } }; alone();   // (only the two of them)
  // down the ramp to its place by the lorry (the driving is the same for every load)
  f.o.position.set(15.03, f.o.position.y, from); f.o.rotation.y = -Math.PI / 2; f.state = 'toPark'; f.v = 2.4; f.backT = 0; f.heldAll = f.heldT = 0; f.trail = [{ x:15.03, z:1, r:-Math.PI / 2 }]; for (let z = 1.1; z < from; z += .1) f.trail.push({ x:15.03, z, r:-Math.PI / 2 }); f.path = [[15.03, kind === 'beside' ? 5.75 : 7.4]];   // (for `front` a little further than its place, so that it has to wait for him)
  const beside = kind === 'beside'; p.set(...(beside ? [16.02, p.y, 6.2] : [15.2, p.y, 7.7])); let arrived = null, way = 0, out = null, inside = 0, shut = 0, t = 0;
  for (; t < 24; t += .05) { const o = f.o.position, a = f.o.rotation.y, c = Math.cos(a), s = Math.sin(a), dx = p.x - o.x, dz = p.z - o.z, lx = dx * c - dz * s, lz = dx * s + dz * c; if (lx > -.98 && lx < 1.72 && Math.abs(lz) < .62) inside += .05; if (arrived === null && Math.hypot(o.x - G[0], o.z - G[1]) < .03) arrived = t;
    if (beside) { if (arrived !== null) break; v.joy.x = -1; }
    else { const l = Math.hypot(9.4 - p.x, 6.1 - p.z), w = v.findPath(p.x, p.z, 9.4, 6.1), open = !w.cut && !w.todo && !v.lorryBlocked(p.x, p.z, w[0][0], w[0][1]); if (l < .6) { out = t; break; } if (out === null && !open) shut += .05; way = open ? way + .05 : 0; const q = w[0], d = Math.hypot(q[0] - p.x, q[1] - p.z) || 1; v.joy.x = way > .2 ? (q[0] - p.x) / d : 0; v.joy.y = way > .2 ? (q[1] - p.z) / d : 0; }
    alone(); v.step(.05); }
  v.joy.x = v.joy.y = 0; if (!beside) for (let k = 0; k < 160 && f.path && f.path.length; k++) v.step(.05); v.hold = false; const r = x => x === null ? null : +x.toFixed(2);
  return Object.assign(R, { arrived:r(arrived), out:r(out), shut:r(shut), inside:r(inside), fork:[r(f.o.position.x), r(f.o.position.z), f.state], him:[r(p.x), r(p.z)]}); }, [kind, from]);
const B = []; for (const z of [5.2, 5.3, 5.4, 5.46]) B.push(await scene('beside', z)); check(B.every(b => b.arrived !== null && b.arrived < 3), `Level ${lv}: he is right beside it on his way out: it rolls on to its place by the lorry (${B.map(b => `${b.arrived} s`).join(', ')})`, B.find(b => b.arrived === null));
const f = await scene('front', 5.1); check(f.shut > 1 && f.out !== null && f.out < 14 && f.inside < .05, `Level ${lv}: he stands before its forks: it backs off the way it came and he walks out (${f.out} s, shut in for ${f.shut} s)`, f);
if (process.env.IV_ALL) console.log(JSON.stringify([...B, f]));
await t.done();
