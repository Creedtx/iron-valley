// Build 0.78: whoever moves walks (the dog, and everybody), the stray comes to the yellow circle at once, and a price plate that has opened stays until it is paid for.
// usage: node tools/bugs078.mjs <url> <out> <part> [level]    parts: stray | push | shove | seats | plates | boards     (IV_SAVES = a folder with save_l1.json ... of tools/keep_saves.mjs)
import { openWorks } from './level_base.mjs';
const [,, url, out, part = 'stray', lv0 = '2'] = process.argv, lv = +lv0;
const T = await openWorks(url, out, lv === 1 ? 'new' : `${process.env.IV_SAVES}/save_l${lv - 1}.json`, { fast:part !== 'boards' }), { ev, run, day, check, wait, p, view } = T;
if (lv > 1) await T.startAt(lv); await run(1); await ev(() => { const v = window.__iv; v.evNext = 1e9; v.setWx('clear'); v.owner.o.visible = true; });   // (a save made at night: the owner is up)
// how far the dog goes, and how much of it with legs that stand still (looks a fifth of a second apart)
const watchDog = () => ev(() => { const v = window.__iv, b = v.bolt, R = window.__dog = { m:0, slid:0, most:0, at:'', n:0, inside:0 }; if (window.__st) return; const st = window.__st = v.step; let t = 0, sw = 0, lz = null, L = null;
  v.step = dt => { st(dt); const R = window.__dog, p = b.o.position, q = b.legs.map(l => l.rotation.z); if (lz) sw += q.reduce((a, c, i) => a + Math.abs(c - lz[i]), 0) / 4; lz = q; if ((t += dt) < .2 - 1e-6) return; t = 0; R.n++;
    if (L) { const d = Math.hypot(p.x - L[0], p.z - L[1]); if (d < 1.2) { R.m += d; if (d > .05 && sw < d * 1.2) { R.slid += d; if (d > R.most) { R.most = d; R.at = `${b.mode} ${p.x.toFixed(1)},${p.z.toFixed(1)}`; } } } } L = [p.x, p.z]; sw = 0;
    const o = v.owner.o.position, h = b.o.rotation.y, k = Math.max(-.24, Math.min(.38, (o.x - p.x) * Math.cos(h) - (o.z - p.z) * Math.sin(h))); if (Math.hypot(p.x + Math.cos(h) * k - o.x, p.z - Math.sin(h) * k - o.z) < .2) R.inside++; }; });
if (part === 'stray') {
  await day(3, 292); await run(25, "v.bolt.mode === 'stray'"); await watchDog(); await run(1);
  check(await ev(() => window.__iv.bolt.mode === 'stray' && window.__iv.M.rings.stray.g.visible), 'Thursday lunch: the stray at the gate, and his place beside him');
  // a timber lorry is on its way: he sits by the pillar, out of the gateway
  await ev(() => { const v = window.__iv; window.__nobuy = 1; v.owner.o.position.set(4.3, 0, 8.6); v.S.store = 4; v.S.delivery = { qty:24, left:24, onLorry:24 }; v.sup.t = 0; });
  await run(70, "v.bolt.aside && Math.hypot(v.bolt.o.position.x - v.STRAY_AT[0], v.bolt.o.position.z - v.STRAY_AT[1]) > 2.5"); await run(4, "(v.bolt.gs ?? v.bolt.sp) < .1");
  const a = await ev(() => { const b = window.__iv.bolt; return { aside:!!b.aside, x:b.o.position.x, sup:window.__iv.sup.state }; }); check(a.aside && a.x > 6.5, `a lorry on its way: he waits by the pillar (x ${a.x.toFixed(1)}, the lorry ${a.sup})`);
  // the owner walks to the circle and stops on it
  const t = await ev(() => { const v = window.__iv; v.keys.add('s'); let n = 0; v.hold = true; while (n < 200 && Math.hypot(v.owner.o.position.x - v.STRAY_RING[0], v.owner.o.position.z - v.STRAY_RING[1]) > .3) { v.step(.05); n++; } v.keys.clear(); window.__dog.m = window.__dog.slid = 0; let s = 0; while (s < 40 && !(v.cardOpen && v.bolt.mode === 'meet')) { if (v.cardOpen) v.nextCard(); v.step(.05); s += .05; } const b = v.bolt.o.position, o = v.owner.o.position; return { s, d:Math.hypot(b.x - o.x, b.z - o.z), sup:v.sup.state, open:v.cardOpen && v.bolt.mode === 'meet' }; });
  check(t.open && t.s < 4.5, `the owner on the circle: he comes at once, lorry or not (the card after ${t.s.toFixed(1)} s, the lorry ${t.sup})`); check(t.d < 1.7, `and he is with the owner when the card opens (${t.d.toFixed(2)} m)`);
  const d = await ev(() => window.__dog); check(d.m > 1.5 && d.slid < .1, `he walks there on his legs (${d.m.toFixed(1)} m, ${d.slid.toFixed(2)} m of it without them${d.at ? ', ' + d.at : ''})`);
  await run(12, 'S.bolt.joined'); check(await ev(() => window.__iv.S.bolt.joined), 'he is fed, and joins the works');
} else if (part === 'push') {
  // the owner as in the player's video: to and fro round the dog, at him, a stop now and then
  await ev(() => { const v = window.__iv; v.S.bolt = { joined:true, at:0 }; }); await day(1, 120); await run(4); await watchDog();
  await ev(() => { const v = window.__iv; let nk = 0, seed = 11; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648; window.__dog.m = window.__dog.slid = window.__dog.inside = window.__dog.n = 0;
    window.__each = () => { if (v.T < nk || v.cardOpen) return; nk = v.T + .25 + rnd() * .9; v.keys.clear(); if (rnd() > .8) return; const b = v.bolt.o.position, o = v.owner.o.position, to = rnd() < .6 ? [b.x - o.x, b.z - o.z] : [rnd() - .5, rnd() - .5]; if (Math.abs(to[0]) > .2) v.keys.add(to[0] > 0 ? 'd' : 'a'); if (Math.abs(to[1]) > .2) v.keys.add(to[1] > 0 ? 's' : 'w'); }; });
  await run(70); const d = await ev(() => { window.__each = null; window.__iv.keys.clear(); return window.__dog; });
  check(d.m > 20 && d.slid < d.m * .02, `the owner walks at the dog for 70 s: he goes on his legs (${d.m.toFixed(0)} m, ${d.slid.toFixed(1)} m of it pushed along${d.at ? ', most ' + d.at : ''})`); check(d.inside < d.n * .05, `and he is not inside the owner (${d.inside} of ${d.n} looks)`);
} else if (part === 'shove') {
  // everybody on the site who stands there is moved a metre, sideways, back and forth: they take steps, and go on with what they did
  await day(1, 120); await run(3);
  const r = await ev(() => { const v = window.__iv, G = new Set(['walk', 'carry', 'brisk', 'carry2']), REST = new Set(['idle', 'hold', 'inspect', 'point', 'phone', 'work', 'fix']); v.hold = true; const out = [], ch = v.mixers.map(m => m.__c).filter(c => c && c.o && c.o.visible && c.o.parent && c.action && REST.has(c.clip) && !c.seated && !c.seated8 && !c.riding && !c.far);
    const tick = v.gaits || (() => {});
    for (const c of ch.slice(0, 40)) { const clip0 = c.clip, x0 = c.o.position.x; let ok = 0, n = 0;
      for (let i = 0; i < 14; i++) { const go = c.o.position.x - x0 < .4; if (go) c.o.position.x += .06; tick(c, .05); if (i > 3 && go) { n++; if (G.has(c.clip)) ok++; } }
      for (let i = 0; i < 12; i++) tick(c, .05); out.push([c.st ? c.st.role : c.folk || c.model, clip0, ok, n, c.clip === clip0, c.clip]); c.o.position.x = x0; for (let i = 0; i < 12; i++) tick(c, .05); }
    return out; });
  const bad = r.filter(q => q[2] < q[3] || !q[4]); check(r.length > 3 && !bad.length, `${r.length} people who stand there are moved: each takes steps and goes on with what they did${bad.length ? ': not ' + bad.slice(0, 5).map(q => q.join(' ')).join(' | ') : ''}`);
} else if (part === 'seats') {
  // dinner: everybody goes to a chair, sits down and gets up again. Nobody is drawn half a metre on in one go
  const r = { n:0, hops:[], m:0 }; for (const [wd, m, secs] of [[1, 299, 16], [1, 336, 26]]) { await day(wd, m); await run(.2);
    const q = await ev(() => { const v = window.__iv, R = window.__hop = { n:0, m:0, hops:[] }, last = new Map(), at = v.drawnAt || (c => c.o.position.toArray()); window.__each = () => { if (v.cardOpen) return; for (const m of v.mixers) { const c = m.__c; if (!c || !c.o || !c.o.visible || c.far || c.seated || c.seated8 || c.riding) { last.delete(m); continue; } const p = at(c), L = last.get(m); last.set(m, [...p, c.o.parent, c.clip]); if (!L || L[3] !== c.o.parent) continue; const d = Math.hypot(p[0] - L[0], p[2] - L[2]); if (d > 1.15) continue; R.n++; R.m += d; /* a brisk step, .12 m, on top of the way up from a chair, .09 m, is no jump; the chairs were .46 m and more */ if (d > .25 || Math.abs(p[1] - L[1]) > .15) R.hops.push(`${c.st ? c.st.role || c.st.name : c.folk || 'visitor'} ${d.toFixed(2)} m, ${L[4]} to ${c.clip}`); } }; });
    await run(secs); const w = await ev(() => { window.__each = null; return window.__hop; }); r.n += w.n; r.m += w.m; r.hops.push(...w.hops); }
  check(r.m > 20 && r.hops.length <= 1, `Level ${lv}, dinner: nobody jumps into a chair or out of it (${r.m.toFixed(0)} m walked, ${r.hops.length} jumps${r.hops.length ? ': ' + r.hops.slice(0, 5).join(' | ') : ''})`);
} else if (part === 'plates') {
  // every plate that can be bought is on show from the moment it opens until it is paid for, whatever else opens in the meantime
  const r = await ev(() => { const v = window.__iv, S = v.S, shown = new Set(), gone = [], hidden = []; v.hold = true; let most = 0; S.cash = 0;
    const look = why => { const L = v.visiblePads().map(p => p.id); most = Math.max(most, L.length); for (const id of shown) if (!L.includes(id) && !S.restored[id] && !(v.W.on && v.W.on(id))) { gone.push(id + ' after ' + why); shown.delete(id); } for (const id of L) shown.add(id);
      for (const p of v.PADS) if (!S.restored[p.id] && p.after(S) && v.W.open(p) && !L.includes(p.id) && !['mill', 'wh', 'press', 'saw2', 'mill2'].includes(p.id) && !hidden.includes(p.id)) hidden.push(p.id); };
    look('the start'); for (let i = 1; i <= 4; i++) { if (S.level === 1) { S.delivered = i; if (i > 2) { S.walk = { ...S.walk, served:1 }; S.sales = { ...S.sales, trips:i - 2 }; } } else S.delivered++; for (let k = 0; k < 20; k++) v.step(.05); look('delivery ' + i); }
    for (let n = 0; n < 30; n++) { const L = v.visiblePads().filter(p => !p.work); if (!L.length) break; const q = L[(n * 7) % L.length]; v.applyRestore(q.id, false); look('buying ' + q.id); }
    return { most, gone, hidden, left:v.visiblePads().map(p => p.id) }; });
  check(!r.gone.length, `Level ${lv}: no plate goes before it is bought (${r.most} at most at a time)${r.gone.length ? ': ' + r.gone.slice(0, 6).join(', ') : ''}`);
  check(!r.hidden.length, `and every plate that is open is on show${r.hidden.length ? ', but not ' + r.hidden.join(', ') : ''}`);
  const q = await ev(() => { const v = window.__iv, out = [], after = (a, b) => String(b.after).includes('restored.' + a.id) || ['furnace melt8', 'offices clock'].includes(a.id + ' ' + b.id), chain = (a, b) => after(a, b) || after(b, a), P = v.PADS; for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const a = P[i], b = P[j], d = Math.max(Math.abs(a.at[0] - b.at[0]), Math.abs(a.at[1] - b.at[1])); if (d < 1.4 && !chain(a, b)) out.push(`${a.id} / ${b.id} ${d.toFixed(2)} m`); } return out; });
  check(!q.length, 'no two plates in one place' + (q.length ? ': ' + q.join(', ') : ''));
  // and none lies where the owner has to stand for something else (he pays by standing still on a plate): the rings, the shovel, the ices, the outlets of the machines
  const w = await ev(() => { const v = window.__iv, pts = [], out = [], own = /^(hatch PAY_AT|shed9 DAIRY_PAD|mill2 (pop2|mill2Fix|the ring of f\d+))$/, crew = /sweep|priya|fork|Build/i;   /* a plate and what its own purchase puts there: never both */ for (const k in v.P) if (Array.isArray(v.P[k]) && v.P[k].length === 2 && typeof v.P[k][0] === 'number' && !crew.test(k)) pts.push([v.P[k][0], v.P[k][1], k]);
    for (const k in v.M.rings || {}) pts.push([v.M.rings[k].g.position.x, v.M.rings[k].g.position.z, 'the ring of ' + k]); for (const k of Object.keys(v)) { if (!/^[A-Z_0-9]+$/.test(k)) continue; const q = v[k]; if (Array.isArray(q) && q.length === 2 && q.every(c => typeof c === 'number')) pts.push([...q, k]); }
    for (const p of v.PADS) for (const q of pts) { const d = Math.hypot(p.at[0] - q[0], p.at[1] - q[1]); if (d < .9 && !own.test(p.id + ' ' + q[2])) out.push(`${p.id} / ${q[2]} ${d.toFixed(2)} m`); } return out; });
  check(!w.length, 'none lies where the owner stands for something else' + (w.length ? ': ' + w.join(', ') : ''));
} else if (part === 'boards') {
  // on a phone, beside each price plate: what is drawn there, the card, the notes, the names and what is said, covers nothing else of it
  await p.setViewport({ width:390, height:844, deviceScaleFactor:1 }); const bad = []; let n = 0; const at = await ev(() => { const v = window.__iv; const S = v.S; v.hold = false; S.cash = 1e6; if (S.level === 1) { S.delivered = 3; S.walk = { ...S.walk, served:1 }; S.sales = { ...S.sales, trips:1 }; } return v.visiblePads().map(p => [p.at[0], p.at[1], p.id]); });
  for (const [x, z, id] of at.filter((q, i) => at.length < 9 || i % 2 === 0)) { const clear = () => p.evaluate(() => { const v = window.__iv; let k = 0; while (v.cardOpen && k++ < 9) v.nextCard(); window.__f0 = v.frames; }); await clear(); /* (a story card lies over all of it, and nothing was looked at) */ await ev(([x, z]) => { const v = window.__iv; v.camLock = [x + 1.2, z + .4]; v.camZoom = 1; const o = v.owner; o.stepTo = null; o.autoPath = null; o.o.visible = true; o.o.position.set(x + .95, 0, z + .75); /* (0.83: a sign opens beside him) */ window.__f0 = v.frames; }, [x, z]); await p.waitForFunction('window.__iv.frames > window.__f0 + 45', { timeout:60000 }); if (await p.evaluate(() => window.__iv.cardOpen)) { await clear(); await p.waitForFunction('window.__iv.frames > window.__f0 + 25', { timeout:60000 }); }
    const look = () => p.evaluate(id => { const L = [...document.querySelectorAll('#labels > *')].filter(e => !e.classList.contains('hid') && !e.classList.contains('flab') && !(e.classList.contains('scard') && !e.classList.contains('on'))).map(e => e.classList.contains('lab') ? e.firstChild : e).map(e => [e.className.split(' ')[0], e.innerText.split('\n')[0], e.getBoundingClientRect()]).filter(q => q[2].right > 0 && q[2].left < innerWidth && q[2].bottom > 0 && q[2].top < innerHeight), out = [];
      for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i][2], b = L[j][2], w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (w > 3 && h > 3) out.push(`${L[i][1]} x ${L[j][1]} ${w.toFixed(0)}x${h.toFixed(0)}`); }
      return { out, n:L.length }; }, id), one = await look(); await p.evaluate(() => { window.__f0 = window.__iv.frames; }); await p.waitForFunction('window.__iv.frames > window.__f0 + 12', { timeout:60000 }); const two = await look(), key = o => o.replace(/ \d+x\d+$/, ''), r = { n:two.n, out:two.out.filter(o => one.out.some(q => key(q) === key(o))) };   /* (what is said slides aside within half a second) */ n += r.n; for (const o of r.out) bad.push(`at ${id}: ${o}`); if (process.env.IV_PIC) await p.screenshot({ path:`${out}/l${lv}_${id}.png` }); }
  check(n && !bad.length, `Level ${lv}: ${n} boards and signs looked at, none over another${bad.length ? ': ' + bad.slice(0, 6).join(' | ') : ''}`);
}
await T.done();
