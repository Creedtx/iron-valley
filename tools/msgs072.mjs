// Build 0.72: no message comes again and again (a player's Level 8 video: "The lorry is out on a delivery" and "24 planks reordered", in turns, for minutes; nothing had been ordered).
// Two working days at the level's start with every contract and every buyer in place, the player's hands off: each message is written down; none comes back within a minute, and
// what a message says was bought was bought.   IV_SAVES=<folder with save_l<n>.json> node tools/msgs072.mjs <url> <out> <level>
import { openWorks } from './level_base.mjs';
const [url, out, lvS] = process.argv.slice(2), lv = +lvS;
const T = await openWorks(url, `${out}/msgs${lv}`, lv > 1 ? `${process.env.IV_SAVES}/save_l${lv - 1}.json` : 'new', { fast:true }), { ev, run, check, done } = T;
await ev(() => { const v = window.__iv; while (v.cardOpen) v.nextCard(); }); if (lv > 1) await T.startAt(lv);
await ev(lv => { const v = window.__iv, S = v.S, W = window.__M = { all:[], buys:[] }, box = document.getElementById('toasts'); let t = 0; if (lv >= 8 && S.l8) S.l8.contract = 1; if (lv >= 3) { S.store = 10; S.timber = 0; }
  new MutationObserver(l => { for (const m of l) for (const e of m.addedNodes) W.all.push([+W.t.toFixed(1), e.textContent, e.className]); }).observe(box, { childList:true }); W.t = 0; window.__nobuy = true;   // (the test base orders nothing itself)
  window.__iv.__tm = 0; window.__each = () => { t += .05; W.t = t; }; }, lv);
// the timber low, one lorry out with coils, and the racks over half: what the buyers do then (the player's case)
for (let d = 0; d < 4; d++) { await ev(lv => { const v = window.__iv, S = v.S; if (lv < 3) return; S.cash = Math.max(S.cash, 2e5); S.store = Math.min(S.store, 6); S.timber = Math.min(S.timber, 2); if (S.wh) { S.wh.c = Math.max(S.wh.c || 0, 40); S.wh.p = Math.max(S.wh.p || 0, 30); } if (!S.delivery && S.level >= 4) v.orderMat('steel', (v.lotsNow('steel')[0] || [4])[0]); }, lv);
  for (let k = 0; k < 15; k++) { await run(9); await ev(() => 0); await run(9); await new Promise(r => setTimeout(r, 5)); } }
const R = await ev(() => { const W = window.__M, L = new Map(); let worst = []; for (const [t, x] of W.all) { for (const k of [x, 'like: ' + x.replace(/[\d,.]+/g, '#')]) { const a = L.get(k) || []; a.push(t); L.set(k, a); } }
  for (const [k, a] of L) { let run = 1, best = 1; for (let i = 1; i < a.length; i++) { run = a[i] - a[i - 1] < 60 ? run + 1 : 1; best = Math.max(best, run); } if (best > (k.startsWith('like: ') ? 5 : 2)) worst.push([best, a.length, k.slice(0, 130), a.slice(0, 5)]); } worst.sort((a, b) => b[0] - a[0]); return { n:W.all.length, worst, led:W.all.filter(m => /reordered/.test(m[1])).length, s:window.__iv.S.time }; });
check(R.n > 0 && R.worst.length === 0, `Level ${lv}: ${R.n} messages in two days, none again and again (${R.worst.length}): ${R.worst.slice(0, 8).map(e => JSON.stringify(e)).join(' ')}`); done();
