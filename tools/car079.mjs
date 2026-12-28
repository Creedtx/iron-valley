// Build 0.79: the owner's car leaves the M.D.'s bay while a lorry drives along Mill Road (Level 16: whoever goes the same way may follow). They never touch, and the car is not held for long.
// usage: IV_SAVES=<folder with save_l15.json> node tools/car079.mjs <url> <outDir> <truck|truckB> [first second] [last second]   (a day has room for nine rounds: more in a second run)
import { openWorks } from './level_base.mjs';
const [,, url, out, who = 'truckB', from = '-1', to = '5'] = process.argv, T = await openWorks(url, out, `${process.env.IV_SAVES}/save_l15.json`, { fast:true }), { ev, run, day, check } = T;
await T.startAt(16); await run(1); await day(2, 60); await ev(() => { const v = window.__iv; v.evNext = 1e9; v.setWx('clear'); while (v.cardOpen) v.nextCard(); });
await ev(who => { const v = window.__iv, S = v.S, V = v[who], m = v.M[who === 'truck' ? 'truck' : 'truck2'], car = v.M.car, W = window.__C = {};
  W.step = () => { S.day.t = 60; v.step(.05); while (v.cardOpen) v.nextCard(); if (v.officeOpen) v.closeOffice(); if (v.trip && v.trip.phase === 'there') v.leaveScene(); };
  W.ready = n => { while (n-- > 0 && V.state !== 'docked') { if (S.call) v.acceptCall(); const d = who === 'truck' ? 1 : 2, c = !(d === 1 ? S.order : S.order2) && S.l7.board.find(c => c.dock === d); if (c) v.takeCard(c); W.step(); } if (V.state === 'docked') { W.o = structuredClone(who === 'truck' ? S.order : S.order2); W.at = [m.position.x, m.position.z, m.rotation.y]; } return V.state; };
  W.home = n => { while (n-- > 0 && v.trip) W.step(); return !v.trip; };
  const box = (o, L, H) => ({ c:Math.cos(o.rotation.y), s:Math.sin(o.rotation.y), x:o.position.x, z:o.position.z, hx:L, hz:H });
  W.gap = () => { const A = box(car, 2.05, .8), B = box(m, 3.2, 1.05), dx = B.x - A.x, dz = B.z - A.z, half = (q, x, z) => Math.abs(x * q.c - z * q.s) * q.hx + Math.abs(x * q.s + z * q.c) * q.hz; return Math.max(...[[A.c, -A.s], [A.s, A.c], [B.c, -B.s], [B.s, B.c]].map(([x, z]) => Math.abs(dx * x + dz * z) - half(A, x, z) - half(B, x, z))); };
  // the lorry stands loaded at its dock; it is signed off k seconds before or after the owner gets into the car
  W.go = k => { const o = structuredClone(W.o); o.ready = true; if (who === 'truck') S.order = o; else S.order2 = o; V.state = 'docked'; m.visible = true; m.position.set(W.at[0], 0, W.at[1]); m.rotation.y = W.at[2]; v.owner.stack.length = 0; v.owner.cart = null; v.owner.o.position.set(9.15, 0, 25);
    let t = 0, close = 99, out = false, held = 0, signed = false, asked = false; const c0 = Math.max(0, -k), s0 = Math.max(0, k);
    while (t < 50 && !(t > 12 + Math.abs(k) && (!v.trip || v.trip.phase === 'away') && V.state !== 'leave')) {   // (whoever wants to go the other way may have the road first)
      if (!asked && t >= c0) { asked = true; v.startTrip('visit', 'farm'); if (!v.trip) return ['no trip']; } if (!signed && t >= s0) { signed = true; who === 'truck' ? v.signOrder(v.owner) : v.signOrder2(v.owner); } W.step(); t += .05;
      const ph = v.trip && v.trip.phase; if (ph === 'out') out = true; if (asked && ph && (ph === 'wait' || ph === 'out' && car.position.z > 20)) held += .05; if (ph === 'out' && V.state === 'leave' && m.visible) close = Math.min(close, W.gap()); }
    return [null, close, held, out]; };
}, who);
const st = await ev(() => window.__C.ready(1600)); if (st !== 'docked') await ev(() => window.__C.ready(1600));
const R = []; for (let k = +from; k <= +to; k++) { await ev(() => window.__C.home(1500)); R.push([k, ...await ev(k => window.__C.go(k), k)]); console.log('  ' + (R.at(-1)[1] || `lorry ${k} s after the car: ${R.at(-1)[2].toFixed(1)} m apart, the car waited ${R.at(-1)[3].toFixed(0)} s${R.at(-1)[4] ? '' : ', NOT OUT'}`)); }
const ok = R.filter(r => !r[1]), hit = ok.filter(r => r[2] < 0);
check(ok.length === R.length && !hit.length, `Level 16: the car leaves its bay ${ok.length} times of ${R.length} while the lorry drives off, and never touches it${hit.length ? ` (TOUCHED ${hit.length} times)` : ''}`); check(ok.every(r => r[3] < 40 && r[4]), 'and it is on its way soon');
await T.done();
