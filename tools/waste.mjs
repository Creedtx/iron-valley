// Build 0.69: walks for nothing. trackWaste runs in the page (SIMWASTE=1 in sim.mjs, rule069.mjs): it looks at everybody before every step and
// counts the errands that ended with nothing done, with the metres walked for them. window.__waste = { 'role state':[times, metres] }, __walks = all errands
export const trackWaste = () => { const v = window.__iv; if (v.__wasteOn) return; v.__wasteOn = true;
  const W = window.__waste = {}, A = window.__walks = { n:0, m:0 }, add = (k, m, w) => { const a = W[k] ||= [0, 0, 0]; a[0]++; a[1] += m; if (w && w.goal && Math.hypot(w.goal[0] - w.x, w.goal[1] - w.z) < 1) a[2]++; };
  // to fetch something: over once the hands are empty and the state is another one
  const FETCH = /^(toPallet|toPRack2?|toTRack|toRack2?|toWhTake2?|toPalletWh|toPRackWh|toTRackWh|toCoilBay|toUnload|toValves|toParts|supGo|shutGo|termGo|legGo|labGo|toTrolley|toLoadT)$/, TAKE = /^(take|load|supTake|shutTake|termTake|legTake|labTake)/;
  const see = () => { const S = v.S, cash = S.cashPile;
    for (const c of v.staffObj.values()) { const st = c.state || '', p = c.o.position, w = c.__w, r = c.st.role;
      if (w) { const d = Math.hypot(p.x - w.x, p.z - w.z); if (d < 2) w.m += d; w.x = p.x; w.z = p.z; const on0 = w.k === 'cash' ? st === 'toCash' : w.k === 'svc' ? st === 'toService' : st === w.st; if (on0 && c.goal) w.goal = c.goal; const got = c.stack.length + (c.tplanks ? c.tplanks.length : 0) > 0; if (got) w.got = true;
        if (w.k === 'cash' && w.cash > 0 && cash === 0) w.got = w.by = Math.hypot(p.x - v.P.cash[0], p.z - v.P.cash[1]) < 1; w.cash = cash;
        const on = w.k === 'cash' ? st === 'toCash' : w.k === 'svc' ? /ervice$/.test(st) : FETCH.test(st) || TAKE.test(st);
        if (w.k === 'svc' && st === 'service' && w.c0 == null) { w.c0 = S.cond[c.svc.what]; w.got = w.c0 < 99; }
        if (w.k === 'fetch' && on && st !== w.st && FETCH.test(st) && w.st !== 'toTrolley') { if (!w.got) add(`${r} ${w.st}`, w.m, w); else { A.n++; A.m += w.m; } c.__w = null; }
        else if (!on || c.need || c.lunch || c.party || c.pay) { if (w.got || c.need || c.lunch || c.party || c.pay || (S.day && S.day.closing)) { A.n++; A.m += w.m; } else add(`${r} ${w.st}`, w.m, w); c.__w = null; } }
      // a trolley fetched from the bay and brought back without anything ever on it
      if (c.cart || st === 'toCart') { const q = c.__k ||= { x:p.x, z:p.z, m:0, had:false }; const d = Math.hypot(p.x - q.x, p.z - q.z); if (d < 2) q.m += d; q.x = p.x; q.z = p.z; if (c.cart) q.had = true; if (c.stack.length || c.need || c.lunch || c.party || c.pay || (S.day && S.day.closing)) q.used = true; } else if (c.__k) { if (c.__k.had && !c.__k.used) add(`${r} trolley for nothing`, c.__k.m); c.__k = null; }
      if (!c.__w) { const k = st === 'toCash' ? 'cash' : st === 'toService' ? 'svc' : FETCH.test(st) && st !== 'toLoadT' ? 'fetch' : null; if (k) c.__w = { k, st, x:p.x, z:p.z, m:0, got:false, cash }; } }
    // the people from Level 13 on work through a list: go, take, go, put. A take that got nothing, and the way on with nothing
    if (v.L13 && v.L13.crew) for (const p of v.L13.crew.values()) { const a = p.act, w = p.__w ||= { a:null, m:0, x:p.x, z:p.z }; const d = Math.hypot(p.x - w.x, p.z - w.z); if (d < 2) w.m += d; w.x = p.x; w.z = p.z;
      if (a !== w.a) { const b = w.a; if (b && b.k === 'work' && !w.l0 && !p.load && p.task && !['stack', 'svc', 'tow', 'fly', 'check', 'abel', 'lap', 'tarn', 'dun', 'bike'].includes(p.task) && p.q.length && w.gm > 2) add(`${p.post} ${w.task || p.task}`, w.gm); else if (b && b.k === 'work' && !w.l0 && p.load) { A.n++; A.m += w.gm || 0; }
        if (b && b.k === 'go') w.gm = w.m; if (a && a.k === 'go') w.m = 0; w.a = a; w.l0 = p.load; w.task = p.task; } }
    // forklifts: on to the drop with nothing on the forks
    const f = v.fork; if (f && f.o) { const s = f.state; if (s !== f.__s) { if (['toDrop', 'toFeed2'].includes(s) && !f.stack.length) add(`forklift ${s} empty`, 0); f.__s = s; } } };
  const s0 = v.step; v.step = (...a) => { see(); return s0(...a); }; };
export const wasteText = (w, walks, min) => { const L = Object.entries(w).sort((a, b) => b[1][0] - a[1][0]), n = L.reduce((a, q) => a + q[1][0], 0), m = L.reduce((a, q) => a + q[1][1], 0); const e = L.reduce((a, q) => a + (q[1][2] || 0), 0); return `${n} walks for nothing (${e} of them to the very end), ${Math.round(m)} m, of ${n + walks.n} (${Math.round(min)} min): ${L.map(([k, q]) => `${k} ${q[0]}×${q[2] ? ` (${q[2]} to the end)` : ''} ${Math.round(q[1])} m`).join(' · ')}`; };
