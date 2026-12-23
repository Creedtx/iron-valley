// Nothing on wheels may drive through anything solid. For the level tests: watchDrive(ev) starts looking, driven(ev) says what it saw.
// At every step it lays each moving vehicle's outline, trailer and all, over the works' solid boxes (0.65: the fence's wire went on
// across the river gate, and every Tarn drove through it; no test looked).
export const watchDrive = (ev, pass = []) => ev(pass => { const v = window.__iv, X = v.L13, H = window.__through = {}, D = window.__driven = {}; window.__pass = pass;
  // how deep an outline lies in a box: the least push that would part them
  const deep = (o, a, L, b, trim) => { const f = L.front - trim, k = L.back, hl = (f + k) / 2, hw = L.half, ux = Math.cos(a), uz = -Math.sin(a), cx = o.x + ux * (f - k) / 2, cz = o.z + uz * (f - k) / 2, ex = (b[2] - b[0]) / 2, ez = (b[3] - b[1]) / 2, dx = (b[0] + b[2]) / 2 - cx, dz = (b[1] + b[3]) / 2 - cz;
    return Math.min(ex + Math.abs(ux) * hl + Math.abs(uz) * hw - Math.abs(dx), ez + Math.abs(uz) * hl + Math.abs(ux) * hw - Math.abs(dz), hl + Math.abs(ux) * ex + Math.abs(uz) * ez - Math.abs(dx * ux + dz * uz), hw + Math.abs(uz) * ex + Math.abs(ux) * ez - Math.abs(-dx * uz + dz * ux)); };
  X.ext.step.push(() => { for (const S of [X.p2, X.west, X.hill].filter(Boolean)) for (const q of S.vehicles) { if (!q.g.visible || !q.g.parent || !(q.v > .1) || !q.way || q.kind === 'bike') continue; const name = q.kind || q.why || 'car'; D[name] = 1;
    for (const [g, L] of [[q.g, q.L], ...(q.box && q.box.g.parent ? [[q.box.g, q.box.L]] : [])]) { const o = g.position, R = Math.hypot(Math.max(L.front, L.back), L.half) + .1;
      for (const [k, b] of X.G.COL) { if (b[0] > o.x + R || b[2] < o.x - R || b[1] > o.z + R || b[3] < o.z - R || X.G.WALK_THRU.test(k) || window.__pass.some(p => k.startsWith(p))) continue; const d = deep(o, g.rotation.y, L, b, name === 'fork' ? .75 : 0); if (d > .06) { const w = `${name} in ${k}`; if (!H[w] || H[w][0] < d) H[w] = [+d.toFixed(2), +o.x.toFixed(1), +o.z.toFixed(1)]; } } } } }); }, pass);
export const driven = ev => ev(() => ({ hits:Object.entries(window.__through).map(([k, [d, x, z]]) => `${k}: ${d} m at ${x}, ${z}`), seen:Object.keys(window.__driven) }));
