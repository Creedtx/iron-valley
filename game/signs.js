// Build 0.83: one system for everything that is written into the world. Until now every part of the game drew its own board over its own thing, all of them all the time: two lines here,
// three there, one seen through because it lay in the way; and a machine's board changed its word every second. Now a part of the game only says what there is (put), and this file
// decides what is drawn. Four forms, and each of them never changes its shape:
//   a note    a small round-ended sign over something that wants the owner: a picture and at most a few words. It comes when the trouble has lasted, and stays long enough to be read
//   the card  one only: the thing the owner stands at (a price plate, a machine, a rack, a building). Name, one line, and the price or a bar. It opens when he comes close and shuts when he goes
//   a name    the people right beside him
//   a bubble  what somebody says
// put(key, html, x, y, z) takes the words as the game always wrote them: <div class="KIND STATE" data-n="words of the note" data-i="its picture"><b>title</b>line</div>
//   KIND: mtag (a thing), pad (a price plate; data-p: its price, data-f: what is paid, 0..1), fault, note (always drawn), tagw (a name), bubble
const TAG = /^<div class="([^"]*)"((?: data-[a-z]+="[^"]*")*)>/, ATT = /data-([a-z]+)="([^"]*)"/g, strip = s => s.replace(/<svg.*?<\/svg>/g, '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
export function parse(html){ const m = TAG.exec(html), cls = (m ? m[1] : 'mtag').split(' '), a = {}; if (m) for (const q of m[2].matchAll(ATT)) a[q[1]] = q[2]; const b = html.indexOf('<b>'), e = html.indexOf('</b>'), svg = /<svg.*?<\/svg>/.exec(html);
  return { kind:cls[0], st:cls.includes('bad') ? 'bad' : cls.includes('warn') ? 'warn' : cls.includes('ready') ? 'ready' : cls.includes('build') ? 'build' : '', cls, title:b < 0 ? strip(html) : strip(html.slice(b + 3, e)), line:b < 0 ? '' : strip(html.slice(e + 4)), svg:svg ? svg[0] : '', a, html }; }
export const RULE = { hold:3.5, stay:3, words:2.5, padR:1.35, thingR:2.1, tallR:4.6, nameR:2.3, names:3, still:.45 };   // seconds and metres; the tests read them here
export function makeSigns(D){
  const { THREE, cam, root, icon } = D, v = new THREE.Vector3(), items = new Map(), S = { items, band:() => 0, floor:0, near:null }, el = (cls, inner = '') => { const e = document.createElement('div'); e.className = cls; e.innerHTML = inner; root.appendChild(e); return e; };
  const card = el('scard', '<i class="ci"></i><div class="ct"><b></b><span></span></div><em></em><u><s></s></u>'), C = { key:'', x:0, y:0, on:false, i:card.children[0], t:card.children[1].children[0], l:card.children[1].children[1], p:card.children[2], u:card.children[3], b:card.children[3].children[0], was:{} };
  const say = (n, t, k) => { if (C.was[k] !== t) { C.was[k] = t; if (k === 'i') n.innerHTML = t; else n.textContent = t; } };
  let stillT = 0;
  S.begin = () => { for (const e of items.values()) e.seen = false; };
  S.put = (key, html, x, y, z) => { let e = items.get(key); if (!e) items.set(key, e = { key, html:'', p:null, el:null, on:false, t0:null, t1:-9, off:null, up:0, back:0 }); if (e.html !== html) { e.html = html; e.p = parse(html); } e.x = x; e.y = y; e.z = z; e.seen = true; return e; };
  const at = (x, y, z) => { v.set(x, y, z).project(cam); return v.z > 1 ? null : [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; };
  // the note of a thing: null, or [style, picture, words]
  const noteOf = e => { const p = e.p, a = p.a; if (p.kind === 'note') return [p.cls[1] || '', p.svg, p.title]; if (p.kind === 'fault') return [p.cls.includes('ring') ? 'blue' : p.cls.includes('diag') ? 'amber' : 'red', p.svg, p.title];
    if (p.kind === 'tagw') return p.st === 'bad' ? ['red', p.svg || icon('alert'), p.title] : null; if (p.kind !== 'mtag') return null;
    if (p.st === 'build') return ['green', icon(a.i || 'wrench'), a.n]; if (a.n && (p.st === 'bad' || p.st === 'warn')) return [p.st === 'bad' ? 'red' : 'amber', icon(a.i || 'alert'), a.n]; return null; };
  const sudden = e => e.p.kind !== 'mtag' || e.p.st === 'build';   // what is an event of its own (a fault, the telephone, a customer) is told at once; a state of a machine only when it has lasted
  // dt: seconds of play since the last call; o: { x, z, on, still } the owner; free: false while a page, a card or a film is open; band(x): how far down the boards at the top reach at x; goal: [x, z] where the guide's own sign stands: it says already what is the matter there
  S.end = (T, dt, o, free, band, floor, goal = null) => { S.band = band; S.floor = floor; S.T = T; stillT = o.still ? stillT + dt : 0;
    for (const [k, e] of items) if (!e.seen) { if (e.el) e.el.remove(); items.delete(k); }
    // ---- the card
    let best = null, bd = 1; if (free && o.on) for (const e of items.values()) { const p = e.p; if (p.kind !== 'mtag' && p.kind !== 'pad' || p.cls.includes('mute')) continue; const plate = p.kind === 'pad', R = plate ? RULE.padR : e.y >= 2.9 ? RULE.tallR : RULE.thingR; if (!plate && C.key !== e.key && stillT < RULE.still) continue; let d = Math.hypot(e.x - o.x, e.z - o.z) / R * (plate ? .7 : 1); if (C.key === e.key) d -= .22; if (d < bd) { bd = d; best = e; } }
    if (!best) { if (C.on) { C.on = false; card.classList.remove('on'); } C.key = ''; S.near = null; }
    else { const p = best.p, a = p.a, plate = p.kind === 'pad', q = at(best.x, plate ? 0 : best.y, best.z), fresh = C.key !== best.key; C.key = S.near = best.key;
      if (fresh || C.html !== best.html) { C.html = best.html; say(C.i, icon(a.i || (plate ? 'coins' : p.st === 'bad' ? 'alert' : 'gear')), 'i'); say(C.t, p.title, 't'); say(C.l, p.line, 'l'); say(C.p, a.p || '', 'p'); const f = a.f !== undefined ? +a.f : null; if (C.f !== f) { C.f = f; C.u.style.display = f === null ? 'none' : ''; C.b.style.transform = `scaleX(${f || 0})`; }
        const cl = 'scard' + (C.on ? ' on' : '') + (p.st ? ' ' + p.st : '') + (p.line ? '' : ' one'); if (card.className !== cl) card.className = cl; if (fresh || !p.st) { C.w = card.offsetWidth; C.h = card.offsetHeight; } }
      if (!C.on) { C.on = true; C.w = card.offsetWidth; C.h = card.offsetHeight; card.classList.add('on'); }
      if (q) { const x = Math.min(Math.max(q[0], C.w / 2 + 8), innerWidth - C.w / 2 - 8); let y = q[1] - (plate ? 92 : 8); const top = Math.max(band(x - C.w / 2), band(x + C.w / 2)) + 6; if (y - C.h < top) y = Math.max(top + C.h, plate ? q[1] + 44 + C.h : y); y = Math.min(y, floor - 6); C.x = x; C.y = y; card.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; } }
    // ---- the notes: what has lasted comes, what has been seen long enough goes; its words change only when the new ones have lasted too
    const set = C.on ? [[C.x, C.y, C.w / 2, C.h]] : [], L = []; for (const e of items.values()) { const p = e.p; if (p.kind === 'bubble' || p.kind === 'pad') continue; let n = noteOf(e); if (n && (C.on && C.key === e.key || goal && p.kind !== 'note' && Math.hypot(e.x - goal[0], e.z - goal[1]) < 1.7)) n = null;   // (the card, or the guide's sign, says it already)
      const key = n ? n[0] + n[2] : ''; if (!n) { e.t0 = null; if (e.note && (sudden(e) || goal || C.key === e.key || (e.off ??= T) + RULE.words < T && T - e.t1 > RULE.stay)) { e.note = null; e.off = null; } }
      else { e.off = null; if (e.want !== key) { e.want = key; if (e.t0 === null || !sudden(e)) e.t0 = T; } if (!e.note ? sudden(e) || T - e.t0 >= RULE.hold : e.nk !== key && (sudden(e) || T - e.t0 >= RULE.words)) { if (!e.note) e.t1 = T; e.note = n; e.nk = key; } }
      if (e.note) L.push(e); else if (e.role === 'note') { e.el.remove(); e.el = null; e.role = ''; } }
    L.sort((a, b) => b.z - a.z || a.x - b.x); for (const e of L) { if (e.role !== 'note') { if (e.el) e.el.remove(); e.el = el('snote'); e.role = 'note'; e.vis = true; e.shown = ''; } if (e.shown !== e.nk) { e.shown = e.nk; e.el.className = 'snote ' + e.note[0] + (e.note[2] ? '' : ' pic') + (e.vis ? '' : ' hid'); e.el.innerHTML = `${e.note[1]}${e.note[2] ? `<b>${e.note[2]}</b>` : ''}`; e.w = e.el.offsetWidth; e.h = e.el.offsetHeight; }
      place(e, e.y, set, 5); }
    // ---- the names: the nearest people, never one on another
    const N = []; if (o.on) for (const e of items.values()) if (e.p.kind === 'tagw' && !e.note) { const d = Math.hypot(e.x - o.x, e.z - o.z); if (e.p.cls.includes('far') || d < RULE.nameR + (e.role === 'name' ? .5 : 0)) N.push([e.role === 'name' && e.vis ? e.t1 - 1e9 : d, e]); }   /* who has a name on already keeps it, the longest first: the newcomer waits */ N.sort((a, b) => a[0] - b[0]); const keep = new Set(N.slice(0, RULE.names).map(q => q[1]));
    for (const e of items.values()) { if (e.p.kind !== 'tagw' || e.note) continue; if (!keep.has(e)) { if (e.role === 'name') { e.el.remove(); e.el = null; e.role = ''; } continue; } if (e.role !== 'name') { if (e.el) e.el.remove(); e.el = el('sname'); e.role = 'name'; e.vis = true; e.t1 = T; e.shown = ''; } if (e.shown !== e.p.title + e.p.a.c) { e.shown = e.p.title + e.p.a.c; e.el.innerHTML = `<i style="background:${e.p.a.c || '#c9a24a'}"></i>${e.p.title}`; e.w = e.el.offsetWidth; e.h = e.el.offsetHeight; } place(e, e.y, set, 3); }
    // ---- what is said: over the names and notes, and never one on another
    for (const e of items.values()) if (e.p.kind === 'bubble') { if (e.role !== 'bubble') { if (e.el) e.el.remove(); e.el = el('lab'); e.role = 'bubble'; e.vis = true; e.shown = ''; } if (e.shown !== e.html) { e.shown = e.html; e.el.innerHTML = e.html; e.w = e.el.firstChild.offsetWidth; e.h = e.el.firstChild.offsetHeight; } place(e, e.y, set, 5); } };
  // puts a sign where its thing is, over what already stands there (it slides, it does not jump), and out of sight under the boards at the top and the buttons at the bottom
  function place(e, y, set, tries){ const q = at(e.x, y, e.z); let vis = !!q, up = 0; if (q) { const h = e.w / 2; if (set) { let b = q[1]; for (let n = 0; n < tries; n++) { const o = set.find(o => Math.abs(o[0] - q[0]) < o[2] + h + (e.role === 'bubble' ? 10 : 2) && b > o[1] - o[3] - 2 && b - e.h < o[1] + 2); if (!o) break; b = o[1] - o[3] - 4; } up = b - q[1]; if (e.role === 'name' && (up < -26 || S.T < e.back)) vis = false; }
      e.up = e.up0 && Math.abs(up - e.up) > .5 ? e.up + (up - e.up) * (e.role === 'bubble' ? .4 : .2) : up; e.up0 = true; const Y = q[1] + e.up; if (Y - e.h < Math.max(S.band(q[0] - h), S.band(q[0] + h)) + 2 || Y > S.floor - 2 || q[0] < -h || q[0] > innerWidth + h) vis = false; e.sx = q[0]; e.sy = Y; if (vis && set) set.push([q[0], q[1] + up, h, e.h]); e.el.style.transform = `translate(${q[0].toFixed(1)}px,${Y.toFixed(1)}px)`; }
    if (e.vis !== vis) { if (e.role === 'name') { if (vis) e.t1 = S.T; else if (up < -26) e.back = S.T + RULE.stay; } e.vis = vis; e.el.classList.toggle('hid', !vis); } }
  S.clear = () => { for (const e of items.values()) if (e.el) e.el.remove(); items.clear(); };
  // for the tests: what is drawn now, [key, form, words]
  S.drawn = () => [...(C.on ? [[C.key, 'card', card.innerText.replace(/\s+/g, ' ').trim()]] : []), ...[...items.values()].filter(e => e.role && e.vis !== false).map(e => [e.key, e.role, e.el.innerText.replace(/\s+/g, ' ').trim()])];
  S.card = card; return S;
}
