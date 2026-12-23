// The container crane's rule (Level 12), walked through every arrangement of boxes there can be: whatever the packer, the night crew and
// the timetable do, the order's boxes must all end up on the wagons, and no two arrangements may be swapped for ever.
//   node tools/crane_check.mjs [game.js]
import fs from 'node:fs';
const src = fs.readFileSync(process.argv[2] || 'game/game.js', 'utf8'), cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); if (i < 0 || j < 0) throw new Error('not found: ' + a); return src.slice(i, j); };
const code = [cut('const freeWagon = ', '\n'), cut('const topped = ', '\n'), cut('function nextLift(){', 'function craneBlock(){'), cut('function nightCrane12(){', '\n')].join('\n');
const make = new Function('G', `let S = null; const tr12 = G.tr, boxOf = at => S.l12.box.find(b => b.at === at) || null; ${code}\nreturn { set:s => { S = s; }, nextLift, nightCrane12 };`), G = { tr:{ st:'away' } }, R = make(G);
// a state: what stands in each place (e empty, s sealed for the order), is the train here, how many boxes the order wants
const AT = ['a0', 'a1', 'b0', 'b1', 'p', 'w0', 'w1', 'w2'], key = s => s.at + (s.here ? 'H' : 'A') + s.need, load = s => { G.tr.st = s.here ? 'here' : 'away'; R.set({ l12:{ lifted:1, go:1, box:[...s.at].map((c, i) => c === '.' ? null : { n:i, st:c, o:c === 's' ? 7 : 0, g:c === 's' ? 'cccccccccc' : '', at:AT[i] }).filter(Boolean) }, order3:{ id:7, boxes:s.need } }); };
const put = (at, i, c) => at.slice(0, i) + c + at.slice(i + 1), sealed = s => [...s.at].filter(c => c === 's').length, aboard = s => [...s.at.slice(5)].filter(c => c === 's').length;
const lift = s => { load(s); const j = R.nextLift(); if (!j) return null; const a = AT.indexOf(j.b.at), b = AT.indexOf(j.to); if (s.at[b] !== '.') throw new Error(`${key(s)}: set down in a place that is taken (${j.to})`); if (/[ab]1/.test(j.to) && put(s.at, a, '.')[b - 1] === '.') throw new Error(`${key(s)}: set down in the air (${j.to})`); if (/[ab]0/.test(j.b.at) && s.at[a + 1] !== '.') throw new Error(`${key(s)}: a box pulled from under another (${j.b.at})`); if (/^w/.test(j.to) && !s.here) throw new Error(`${key(s)}: onto a train that is not here`); return { ...s, at:put(put(s.at, a, '.'), b, s.at[a]) }; };
const pack = s => s.at[4] === 'e' && sealed(s) < s.need ? { ...s, at:put(s.at, 4, 's') } : null, arrive = s => !s.here && sealed(s) >= 1 ? { ...s, here:true, at:s.at.slice(0, 5) + 'e'.repeat(s.need) + '.'.repeat(3 - s.need) } : null;
const night = s => { load(s); let hit = null; const box = [...s.at], st = { l12:{ lifted:1, go:1, lifts:0, box:box.map((c, i) => c === '.' ? null : { n:i, st:c, o:0, g:'', at:AT[i] }).filter(Boolean) }, order3:{ id:7, boxes:s.need } }; R.set(st); if (R.nightCrane12()) { const at = [...'........']; for (const b of st.l12.box) at[AT.indexOf(b.at)] = b.st; hit = { ...s, at:at.join('') }; } return hit; };
const done = s => s.here && aboard(s) === s.need && ![...s.at.slice(5)].includes('e');
let bad = 0, longest = 0; const seen = new Map(), todo = [];
const add = (s, how, from) => { const k = key(s); if (!seen.has(k)) { seen.set(k, { how, from }); todo.push(s); } };
const path = k => { const o = []; while (k) { const q = seen.get(k); o.unshift(`${q.how}: ${k}`); k = q.from; } return o.join('\n    '); };
for (const need of [1, 2, 3]) add({ at:'e.ee....', here:false, need }, 'start', '');
// and whatever a morning after the night shift, or an older save that was mended, may begin with: every way to set down the terminal's three boxes,
// with the train away, or with its own boxes besides (Build 0.66)
const every = (need, here) => { const go = (at, i) => { if (i === 8) { const n = [...at].filter(c => c !== '.').length; if (n === 3 + (here ? need : 0) && sealed({ at }) <= need && !(at[0] === '.' && at[1] !== '.') && !(at[2] === '.' && at[3] !== '.')) add({ at, here, need }, 'any morning', ''); return; } for (const c of i > 4 && !here ? '.' : '.es') go(at + c, i + 1); }; go('', 0); };
for (const need of [1, 2, 3]) for (const here of [false, true]) every(need, here);
while (todo.length) { const s = todo.pop(), k = key(s);
  if (done(s)) { for (const need of [1, 2, 3]) add({ at:s.at.slice(0, 5) + '...', here:false, need }, 'the train goes, a new order', k); continue; }
  for (const [f, how] of [[lift, 'lift'], [pack, 'pack'], [arrive, 'train'], [night, 'night']]) { const n = f(s); if (n) add(n, how, k); }
  // from here on nothing but the crane, the packer and one train: it must come to an end with every box aboard
  let q = s, n = 0; const been = new Set(); for (;;) { if (done(q)) break; const kk = key(q); if (been.has(kk) || n++ > 60) { bad++; if (bad < 4) console.log(`FAIL goes round for ever\n    ${path(k)}\n    … ${kk}`); break; } been.add(kk); const m = lift(q) || pack(q) || arrive(q); if (!m) { bad++; if (bad < 4) console.log(`FAIL stands still\n    ${path(k)}\n    … ${kk}`); break; } q = m; } longest = Math.max(longest, n); }
console.log(`${seen.size} arrangements, the longest way out ${longest} steps`); console.log(bad ? `${bad} FAILED` : 'PASS every one of them ends with the order aboard'); process.exit(bad ? 1 : 0);
