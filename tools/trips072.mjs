// Build 0.72: a whole working day watched, every walk of everybody on it: how far they really went against the shortest way there is, whether somebody crossed Mill Road only to
// come back over it, and at 17:00 the owner's way from dock 2's yard to the car park beside it (the player's picture), and by which gate the crew and the office staff go home.
// IV_SAVES=<folder with save_l<n>.json> node tools/trips072.mjs <url> <out> <level> [foot]   (foot: Level 8 on, an evening without the workers' bus)
import { openWorks } from './level_base.mjs';
const [url, out, lvS, foot] = process.argv.slice(2), lv = +lvS;
const T = await openWorks(url, `${out}/trips${lv}`, lv > 1 ? `${process.env.IV_SAVES}/save_l${lv - 1}.json` : 'new', { fast:true }), { ev, run, check, done } = T;
await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); if (lv > 1) await T.startAt(lv);
await ev(() => { const v = window.__iv, S = v.S, W = window.__W = { on:new Map(), long:[], back:[], n:0, home:[], own:null, slow:0 }; let last = -1;
  const len = (x, z, p) => { let d = 0; for (const q of p) { d += Math.hypot(q[0] - x, q[1] - z); x = q[0]; z = q[1]; } return d; };
  const end = (c, r) => { W.n++; const p = c.o.position, was = v.WAY ? v.WAY.stat.all : 0; if (v.WAY) v.WAY.stat.all = true; const w = v.findPath(r.x, r.z, p.x, p.z); if (v.WAY) v.WAY.stat.all = was; const best = len(r.x, r.z, w), side = z => z > 18.35 ? 1 : z < 14.05 ? -1 : 0; if (w.cut) return;
    if (r.d > best * 1.3 + 3) W.long.push([+(r.d - best).toFixed(1), r.who, r.what, +r.d.toFixed(1), +best.toFixed(1), [r.x, r.z, p.x, p.z].map(n => +n.toFixed(1)), r.t0]); if (r.cross > 1 && side(r.z) === side(p.z)) W.back.push([r.who, r.what, [r.x, r.z, p.x, p.z].map(n => +n.toFixed(1)), r.t0]); };
  window.__each = () => { const people = [...v.staffObj.entries()].map(([k, c]) => [`${c.st.name} (${c.st.role})`, c, k]).concat([...v.folk.entries()].map(([k, c]) => [k, c, k]), [['owner', v.owner, 'owner']]);
    for (const [who, c, k] of people) { const p = c.o.position, path = k === 'owner' ? c.autoPath : c.path, going = c.o.visible && ((path && path.length) || k === 'owner' && c.stepTo), goal = k === 'owner' ? path && path.length ? path[path.length - 1] : c.stepTo : c.goal; let r = W.on.get(k);
      if (r) { const m = Math.hypot(p.x - r.px, p.z - r.pz); if (m > 1.5) { W.on.delete(k); r = null; } else { r.d += m; if ((r.pz - 16.2) * (p.z - 16.2) < 0) r.cross++; r.px = p.x; r.pz = p.z; } }
      if (r && !going) { end(c, r); W.on.delete(k); r = null; }
      if (going && goal && (!r || Math.hypot(goal[0] - r.g[0], goal[1] - r.g[1]) > .5)) { if (r && k !== 'owner') W.on.delete(k); if (!r || k !== 'owner') W.on.set(k, { who, what:c.need ? c.need.kind || 'need' : c.state || c.job || (c.of && c.of.st) || '', x:p.x, z:p.z, px:p.x, pz:p.z, d:0, cross:0, g:goal.slice(), t0:Math.round(v.dayMin ? v.dayMin() : 0) }); }
    } if (last !== S.time) last = S.time; }; });
await run(300); const mid = await ev(() => { const s = window.__iv.WAY ? { ...window.__iv.WAY.stat } : null; if (s) delete s.lost; return s; });
// 17:00 with the owner in dock 2's yard
const left = await ev(() => 600 - (window.__iv.S.time % 600)); await run(Math.max(0, left - 6)); if (foot) await ev(() => { window.__iv.BUS.go('away'); });
if (lv >= 6) await ev(() => { const v = window.__iv; v.owner.autoPath = null; v.owner.stepTo = null; if (!v.trip) v.owner.o.visible = true;   /* (a save made in the night opens with the owner still asleep) */ window.__W.was = [v.owner.o.visible, !!v.trip, v.wx && v.wx.kind, v.S.time % 600]; v.owner.o.position.set(20, 0, 21); window.__W.dock2 = true; });
await ev(() => { const v = window.__iv, W = window.__W, e0 = window.__each, L = new Map(); W.own = { d:0, cross:0, from:[v.owner.o.position.x, v.owner.o.position.z] }; let px = v.owner.o.position.x, pz = v.owner.o.position.z;
  window.__each = () => { e0(); const o = v.owner.o; if (o.visible && !W.own.gone) { const p = o.position, m = Math.hypot(p.x - px, p.z - pz); if (m < 1.5) W.own.d += m; if ((pz - 16.2) * (p.z - 16.2) < 0) W.own.cross++; px = p.x; pz = p.z; } else if (!o.visible && v.S.day && v.S.day.closing) W.own.gone = [px, pz];
    if (!(v.S.day && v.S.day.closing)) return; for (const [k, c] of [...v.staffObj].concat([...v.folk])) { const who = c.st ? `${c.st.name} (${c.st.role})` : k, r = L.get(k); if (!r) L.set(k, { who, z0:c.o.position.z, z:c.o.position.z, cross:0, vis:c.o.visible }); else { const off = c.leaving || c.job === 'home' || (c.of && ['out', 'rise'].includes(c.of.st)); if (off && c.bus) r.bus = 1; if (off && c.o.visible && (r.z - 16.2) * (c.o.position.z - 16.2) < 0) r.cross++; r.z = c.o.position.z; r.x = c.o.position.x; } } W.home = [...L.values()].filter(r => r.vis); }; });
await run(75);
const R = await ev(() => { const W = window.__W, v = window.__iv; const best = W.dock2 ? v.findPath(W.own.from[0], W.own.from[1], ...v.P.carDoor) : null; return { n:W.n, long:W.long.sort((a, b) => b[0] - a[0]), back:W.back, home:W.home.map(r => [r.who, +r.z0.toFixed(1), r.cross, +(r.x || 0).toFixed(1), +r.z.toFixed(1), r.bus || 0]), own:W.own, dock2:W.dock2, was:W.was, best:best && best.length, night:v.S.day.closing && v.S.day.closing.night }; });
console.log('way search in five hours:', JSON.stringify(mid));
const s2 = a => a.slice(0, 7).map(e => JSON.stringify(e)).join(' ');
check(R.n > 50 && R.long.length <= R.n * .01, `Level ${lv}: ${R.n} walks in a day, ${R.long.length} of them clearly longer than they need be: ${s2(R.long)}`);
check(R.back.length === 0, `Level ${lv}: nobody crosses Mill Road only to come back over it (${R.back.length}): ${s2(R.back)}`);
// on foot they stay on their own side; the workers' bus (0.74) stands across the road from the gate: whoever takes it from the works crosses once, whoever is over there already does not
const ride = R.home.filter(r => r[5]), walk = R.home.filter(r => !r[5]), x = walk.filter(r => r[2] > 0), y = ride.filter(r => r[2] > (r[1] > 17.7 ? 0 : r[1] > 14.3 ? 2 : 1) || r[4] < 17.5);   /* (on the crossing itself when the whistle goes: a step back and on) */ check(x.length === 0, `Level ${lv}: at 17:00 everybody who walks goes home on the side of the road they are on (${walk.length} people): ${s2(x)}`);
if (lv >= 8) check(foot ? !ride.length : ride.length > 10 && !y.length, `Level ${lv}: ${ride.length} take the bus and cross the road once for it at the most, and nobody comes back: ${s2(y)}`);
if (R.dock2) check(R.own.cross === 0 && R.own.d > 8 && R.own.d < 30 && R.own.gone, `Level ${lv}: the owner walks from dock 2's yard to the car beside it without crossing the road: ${R.own.d.toFixed(1)} m, over the road ${R.own.cross} times, ${JSON.stringify([R.night, R.was])}`);
done();
