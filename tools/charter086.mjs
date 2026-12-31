// Build 0.86 (a player: "bound charter of each level with unlocked everything and upgrade everything from relative level"): two lines on the charter of every level from 1 to 15. This test
// buys everything a level has through the plates, the signs and the buttons a player uses, and looks whether the count, the page and the end of the level go with it.
// usage: node tools/charter086.mjs <url> <out> <level>     (IV_SAVES = a folder with save_l1.json ... ; Level 1 needs none)
import { openWorks } from './level_base.mjs';
const [,, url, out, lv0 = '1'] = process.argv, lv = +lv0;
const T = await openWorks(url, out, lv === 1 ? 'new' : `${process.env.IV_SAVES}/save_l${lv - 1}.json`, { fast:true }), { ev, run, day, check, p } = T;
if (lv > 1) await T.startAt(lv); await run(1);
const lines = await ev(() => { const v = window.__iv; return v.CHARTERS[v.S.level] ? v.charter().map(c => [c.id || c.k, c.text, c.goal || '']) : []; }), mine = lines.filter(q => q[2]);
if (lv === 16) { check(!mine.length, 'Level 16 has no charter to complete, so nothing is added to it'); await T.done(); }
check(mine.length === 2 && /^Unlock everything/.test(mine[0][1]) && /^Upgrade everything/.test(mine[1][1]), `Level ${lv}: the charter asks for everything unlocked and everything upgraded (${lines.map(q => q[1]).join(' · ')})`);
if (mine.length !== 2) await T.done();
const has = await ev(() => !!window.__iv.GOALS); if (!has) await T.done();
const num = () => ev(() => { const G = window.__iv.GOALS; G.fresh(); const u = G.unlock(), g = G.upgrade(); return { u:[u.n, u.need, u.left.length], g:[g.n, g.need, g.left.reduce((a, q) => a + q.max - q.own, 0)] }; });
{ const q = await num(); check(q.u[1] > 0 && q.g[1] > 0 && q.u[0] + q.u[2] === q.u[1] && q.g[0] + q.g[2] === q.g[1], `Level ${lv}: what is there and what is missing add up to what is asked for (unlock ${q.u[0]} of ${q.u[1]}, upgrade ${q.g[0]} of ${q.g[1]})`);
  // (a save of an older build may bring one of the level's own buildings along: that one counts at once)
  const own = await ev(() => { const v = window.__iv, S = v.S; return v.PADS.filter(p => (p.lv || (p.work && p.work.lv) || 1) === S.level && S.restored[p.id]).length; }); if (lv > 1) check(q.g[0] === 0 && q.u[0] === own, `Level ${lv}: the count begins with the level (${q.u[0]} and ${q.g[0]}${own ? `; the save brought ${own} along` : ''})`); }

// ---- the charter's page: what is missing, what it costs or waits for, and a button that leads there
await ev(() => { const v = window.__iv, S = v.S; while (v.cardOpen) v.nextCard(); window.__rich = S.level >= 8 ? 3e9 : 3e7; S.cash = window.__rich; v.evNext = 1e9; v.setWx('clear'); for (const k in S.visits || {}) S.visits[k] = 2; v.openOffice('charter'); });
const page = await ev(() => { const B = document.getElementById('offBody'), rows = [...B.querySelectorAll('.lrow')]; return { boxes:B.querySelectorAll('.left').length, rows:rows.map(r => [r.querySelector('span').innerText, r.querySelector('em').innerText, (r.querySelector('button') || {}).innerText || '', (r.querySelector('button') || { dataset:{} }).dataset.goal || '']), low:rows.filter(r => { const b = r.querySelector('button'); return b && b.offsetHeight < 44; }).length, small:rows.filter(r => parseFloat(getComputedStyle(r.querySelector('span')).fontSize) < 14).length, wide:rows.filter(r => r.getBoundingClientRect().right > innerWidth + 1 || r.scrollWidth > r.clientWidth + 1).length }; });
check(page.boxes === 2 && page.rows.length > 1 && page.rows.every(r => r[0] && (/^\$|^Free|^Being built/.test(r[1]) || r[1].length > 5) && !/undefined|NaN|null/.test(r.join(' '))), `Level ${lv}: the charter's page lists what is missing, each with its price or what it waits for (${page.rows.map(r => `${r[0]}: ${r[1]}`).slice(0, 8).join(' · ')})`);
check(!page.low && !page.small && !page.wide, `Level ${lv}: on the phone the rows fit, the text is 14 px or more and the buttons 44 px${page.low || page.small || page.wide ? ` (too low ${page.low}, too small ${page.small}, too wide ${page.wide})` : ''}`);
{ const pad = page.rows.find(r => /^pad:/.test(r[3])); if (pad) { const q = await ev(g => { const v = window.__iv, S = v.S; document.querySelector(`#offBody [data-goal="${g}"]`).click(); const id = g.slice(4), p = v.PADS.find(q => q.id === id); S.call = null; S.faults.length = 0; S.blade = null; const w = v.walker, st = w && w.state; if (w && st === 'wait') w.state = 'out'; const o = v.objective(), s = v.guideSpot(o); if (w && st === 'wait') w.state = 'wait'; return { shut:!v.officeOpen, t:o.t, right:!!(o.at && Math.hypot(o.at[0] - p.at[0], o.at[1] - p.at[1]) < .1), sign:!!s }; }, pad[3]);
    check(q.right && q.sign, `Level ${lv}: "Show me" closes the office and the round sign leads to that plate (${pad[0]}: "${q.t}")`); }
  await ev(() => { window.__iv.closeOffice(); window.__iv.openOffice('charter'); }); const up = page.rows.find(r => r[3] === 'tab:upgrades'); if (up) { const q = await ev(() => { const v = window.__iv; document.querySelector('#offBody [data-goal="tab:upgrades"]').click(); const n = document.querySelectorAll('#offBody [data-up]').length; v.closeOffice(); return n; }); check(q > 0, `Level ${lv}: "Go to" opens the Upgrades page (${q} on it)`); } }

// ---- all other lines done: the level is not over as long as these two are open. Then everything is bought the way a player buys it
await ev(() => { const v = window.__iv, S = v.S; for (const c of v.charter()) if (!c.goal) S.ticks[S.level + ':' + (c.id || c.k)] = true; }); await run(2);
check(!(await ev(() => window.__iv.S.levelUp)), `Level ${lv}: with every other line done the level is not complete yet`);
await ev(() => { const S = window.__iv.S; if (S.level === 1) { S.walk.served = Math.max(1, S.walk.served || 0); S.sales.trips = Math.max(1, S.sales.trips || 0); } if (S.level === 2) S.pshipped = Math.max(S.pshipped || 0, 60); });   // the first customer served and the first trip to town: the charter's own lines ask for them, and they open two of the plates; at Level 2 the pipes shipped open the warehouse
const buy = () => ev(() => { const v = window.__iv, S = v.S, G = v.GOALS, got = []; S.cash = window.__rich; for (const f of [...S.faults]) if (f) S.faults.splice(S.faults.indexOf(f), 1);
  const tap = (tab, sel, n = 30) => { let k = 0; for (; k < n; k++) { S.cash = window.__rich; if (v.officeOpen) v.closeOffice(); v.openOffice(tab); const b = document.querySelector('#offBody ' + sel); if (!b || b.disabled) break; b.click(); while (v.cardOpen) v.nextCard(); } v.closeOffice(); return k; };
  for (const q of G.upgrade().left) if (q.open) { const n = q.id.startsWith('tier:') ? tap('plant', `[data-refit="${q.id.slice(5)}"]:not([disabled]), #offBody [data-t3="${q.id.slice(5)}"]:not([disabled])`, 1) : tap('upgrades', `[data-up="${q.id}"]`); if (n) got.push(q.id + ' x' + n); G.fresh(); if (q.id.startsWith('tier:') && n) break; }
  if (S.level === 10 && S.l10) { if (S.l10.terms && !S.l10.signed) { v.signRosa(); got.push('night agreement'); } if (S.l10.pell && !S.l10.crew) v.takeNightCrew(); }
  if (v.TR && S.level >= 8 && !v.TR.deed()) { v.TR.signDeed(); got.push('deed'); }
  for (const q of G.unlock().left) { if (!q.open || q.st) continue; const o = v.owner, stand = at => { o.o.position.set(at[0], 0, at[1]); o.stepTo = null; o.autoPath = null; o.path && (o.path.length = 0); };
    if (q.id.startsWith('plot:')) { v.openDeal ? v.openDeal(q.id.slice(5)) : 0; v.makeOffer(q.id.slice(5), 'pay'); while (v.cardOpen) v.nextCard(); v.closeOffice(); got.push(q.id); }
    else if (q.id === 'store8') { v.closeOffice(); if (tap('plant', '[data-zone]', 1)) got.push(q.id); else { v.chooseStore('A'); got.push(q.id + ' (by hand)'); } } else if (q.id === 'sub12') { if (tap('plant', '[data-l12="sub"]', 1)) got.push(q.id); }
    else if (q.id === 'dairy') { stand(v.DAIRY_PAD); for (let t = 0; t < 12 && !S.l8.plot; t += .05) { while (v.cardOpen) v.nextCard(); stand(v.DAIRY_PAD); v.step(.05); } if (S.l8.plot) got.push('dairy'); }
    else { const p = v.PADS.find(x => x.id === q.id); if (o.cart || o.stack.length) { for (const m of o.stack.splice(0)) m.removeFromParent(); o.carryType = null; } for (let t = 0; t < 9 && v.visiblePads().includes(p); t += .05) { while (v.cardOpen) v.nextCard(); S.cash = window.__rich; if (v.officeOpen) v.closeOffice(); if (t < .1 || Math.hypot(o.o.position.x - p.at[0], o.o.position.z - p.at[1]) > .5) stand(p.at); v.step(.05); } if (!v.visiblePads().includes(p)) got.push(q.id); }
    G.fresh(); }
  return got; });
const t0 = Date.now(), LIMIT = +(process.env.IV_LIMIT || 200) * 1000, bought = []; let last = '', same = 0, wd = 1;
for (let k = 0; k < 90 && Date.now() - t0 < LIMIT; k++) { bought.push(...await buy()); const q = await num(); if (!q.u[2] && !q.g[2]) break; const s = JSON.stringify(q); same = s === last ? same + 1 : 0; last = s;
  if (same >= 1) { wd = wd % 5; await ev(() => { window.__iv.S.time += 600; });   /* and a day further on: some things open on the level's third day */ await day(wd, [70, 200, 330][k % 3]); wd++; } await run(same >= 1 ? 45 : 25, 'v.S.levelUp'); if (await ev(() => window.__iv.S.levelUp)) break; }
const end = await num(), open = await ev(() => { const G = window.__iv.GOALS; return [...G.rows('unlock'), ...G.rows('upgrade')].map(r => `${r[0]} (${r[1]})`); });
check(!end.u[2] && end.u[0] === end.u[1], `Level ${lv}: everything the level has can be unlocked (${end.u[0]} of ${end.u[1]})${end.u[2] ? `. OPEN: ${open.slice(0, 8).join(', ')}` : ''}`);
check(!end.g[2] && end.g[0] === end.g[1], `Level ${lv}: everything can be upgraded (${end.g[0]} of ${end.g[1]})${end.g[2] ? `. OPEN: ${open.slice(0, 8).join(', ')}` : ''}`);
await run(6, 'v.S.levelUp'); check(await ev(() => window.__iv.S.levelUp === true), `Level ${lv}: and then the charter is complete`);
console.log(`  bought: ${bought.length} times, ${Math.round((Date.now() - t0) / 1000)} s`);
await T.done();
