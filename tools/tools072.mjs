// Build 0.72: every hand tool the right way round (a player's Level 7 picture: the broom's stick leaning away from the man, its head loose in front of him, like the shovel once).
// Measured on the figures themselves while they work: the head on the ground in front of the feet, the shaft leaning back to the body, both hands on the shaft; carried, it is off the
// ground; and nobody has a tool in the hands outside its job. Sweeping, snow shovelling and (Level 12) the dispatcher's flag, on both kinds of figures (?hdpeople=1).
// IV_SAVES=<folder with save_l<n>.json> node tools/tools072.mjs <url> <out> <level>
import { openWorks } from './level_base.mjs';
const [url, out, lvS] = process.argv.slice(2), lv = +lvS;
const T = await openWorks(url, `${out}/tools${lv}`, `${process.env.IV_SAVES}/save_l${lv - 1}.json`, { fast:true }), { ev, run, check, done } = T; await T.startAt(lv); await run(4);
await ev(() => { const v = window.__iv, V3 = v.owner.o.position.constructor, W = window.__W = { n:{}, bad:new Map(), was:new Map(), face:[0, 0], idle:0, slope:0 }, p = new V3(), q = new V3(), f2 = n => +n.toFixed(2);
  const bad = (k, d) => { const e = W.bad.get(k) || { n:0, d }; e.n++; if (typeof d === 'number' && d > e.d) e.d = d; W.bad.set(k, e); };
  const JOB = { broom:/^(toSweep|sweeping)$/, shovel:/^(toShovel|shovelling)$/ };
  window.__each = () => { if (v.wx) v.wx.temp = v.wx.temp; for (const c of [...v.staffObj.values()]) { if (!c.o || !c.o.visible || c.gone) continue; const t = c.tool, st = c.state, o = c.o, w = W.was.get(c); W.was.set(c, [o.position.x, o.position.z]);
      if (/^(sweeping|shovelling)$/.test(st) && !(t && t.g && t.g.parent)) { bad(`nothing in the hands while ${st}`, c.st.name); continue; } if (!t) { W.idle++; continue; }
      const job = JOB[t.kind]; if (job && !job.test(st)) { const k = c.__t = (c.__t || 0) + 1; if (k > 2) bad(`${t.kind} in the hands while ${st}`, c.st.name); } else c.__t = 0;
      if (c.__g !== t.g || c.__m !== t.mode) { c.__g = t.g; c.__m = t.mode; c.__f = 0; } if ((c.__f = (c.__f || 0) + 1) < 3) continue;   // just taken up, or held another way from this moment: set right in the same picture, after this look
      o.updateWorldMatrix(true, true); const loc = (x, y, z) => { p.set(x, y, z); t.g.localToWorld(p); const wy = p.y; q.copy(p); o.worldToLocal(q); return [q.x, wy - o.position.y, q.z, wy, p.x, p.z]; }, foot = loc(0, 0, 0), top = loc(0, 1, 0), key = `${t.kind} ${t.mode}${c.hd ? ' (lifelike)' : ''}`; W.n[key] = (W.n[key] || 0) + 1;
      if (t.mode === 'carry') { if (foot[1] < .25) bad(`${key}: it drags on the ground`, f2(foot[1])); }
      else if (t.mode === 'sweep' || t.mode === 'push') { const gy = v.groundY ? v.groundY(foot[4], foot[5]) : 0; if (Math.abs(gy - o.position.y) > .03 && Math.abs(gy - o.position.y) < .28) W.slope++; c.__gy = Math.abs(gy - o.position.y) < .28 && Math.abs(foot[3] - gy) > .06 ? (c.__gy || 0) + 1 : 0; if (c.__gy > 2) bad(`${key}: the head is not on the ground under it`, f2(foot[3] - gy));
        if (t.mode === 'sweep' && c.wait < 1.6) { if (Math.abs(gy - o.position.y) >= .28) bad(`${key}: he sweeps over an edge`, [o.position.x, o.position.z].map(f2)); const in_ = v.COL.at(foot[4], foot[5]).find(({ b, thru }) => !thru && foot[4] > b[0] && foot[4] < b[2] && foot[5] > b[1] && foot[5] < b[3]); if (in_) bad(`${key}: the broom's head is inside ${in_.k}`, [o.position.x, o.position.z].map(f2)); } if (foot[2] < .3) bad(`${key}: the head is not in front of the feet`, foot.map(f2)); if (top[2] > foot[2] - .15) bad(`${key}: the shaft leans away from the body`, [foot, top].map(e => e.map(f2))); }
      else if (t.mode === 'wave' && foot[1] < .6) bad(`${key}: the flag is not up`, f2(foot[1]));
      if (t.miss > .06) bad(`${key}: a hand is off the shaft`, t.miss);   // how far a hand is from its place on the shaft after the arm has reached for it
      for (const s of ['R', 'L']) if (t[s] && !Number.isNaN(t[s].x)) { p.copy(t[s]); o.localToWorld(p); t.g.worldToLocal(p); if (Math.hypot(p.x, p.z) > .03 || p.y < 0) bad(`${key}: the hand's place is not on the shaft`, [s, p.x, p.y, p.z].map(n => +n ? f2(n) : n)); }
      // he looks where he walks: ahead (+z of the figure) is really ahead
      if (w && t.mode === 'carry') { const dx = o.position.x - w[0], dz = o.position.z - w[1], d = Math.hypot(dx, dz), a = o.rotation.y; if (d > .03) { W.face[0]++; if ((dx * Math.sin(a) + dz * Math.cos(a)) / d > .5) W.face[1]++; } } } };
window.__sweep = () => { let k = 0; for (const c of v.staffObj.values()) if (k < 3 && ['loader', 'helper'].includes(c.st.role) && !c.gone && c.o.visible && !c.stack.length && !c.cart) { c.forceTask = null; c.forced = 'sweep'; k++; } return k; };
});
let asked = 0; for (let i = 0; i < 14; i++) { asked += await ev(() => { const v = window.__iv; v.S.cash = Math.max(v.S.cash, 3e5); while (v.cardOpen) v.nextCard(); v.setWx('clear'); return window.__sweep(); }); await run(12); }
await ev(() => window.__iv.setWx('snow')); for (let i = 0; i < 6; i++) { await run(30); await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); }
const R = await ev(() => { const W = window.__W, v = window.__iv; let loose = 0; for (const c of v.staffObj.values()) { let n = 0; c.o.traverse(m => { if (m.userData && m.userData.tool) n++; }); if (n > 1) loose++; } return { n:W.n, slope:W.slope, face:W.face, bad:[...W.bad].map(([k, e]) => `${k} x${e.n} ${JSON.stringify(e.d)}`), loose }; });
check(Object.keys(R.n).some(k => /broom sweep/.test(k) && R.n[k] > 60), `Level ${lv}: sweeping was seen (asked ${asked} times; ${JSON.stringify(R.n)}, on a slope ${R.slope})`);
if (lv >= 3) check(Object.keys(R.n).some(k => /shovel (push|throw)/.test(k)), `Level ${lv}: snow was shovelled`);   // (Level 2 has one loader, who has work all the while)
check(R.face[0] > 20 && R.face[1] > R.face[0] * .85, `Level ${lv}: who carries a tool looks where he walks (${R.face[1]} of ${R.face[0]})`);
check(!R.bad.length, `Level ${lv}: every tool is held the right way round, by its shaft, and only for its job: ${R.bad.join(' | ')}`); done();
