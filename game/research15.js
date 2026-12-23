// LEVEL 15: THE RESEARCH OFFICE (Bible v2.0 16.7, D-26; build 0.66). Four paths of four projects. One path runs at a time; changing the
// path keeps what is finished and pauses what is half done. Every project shows what it costs and when it has paid for itself
// before it is chosen. No level, product or contract ever needs one. Plain numbers and rules only: nothing here knows the game.
export const PATHS = {
  thr:{ name:'Throughput', icon:'gear', who:'ruth', line:'More from the machines we have.', pr:[
    { t:'Faster cycles', d:'Every machine 10% quicker' },
    { t:'Conveyor speed', d:'Belts and rollers 20% quicker' },
    { t:'Assembly speed', d:'Assembly benches and both halls 15% quicker' },
    { t:'Quick changeover', d:'Orders switch with no warm-up' }] },
  rel:{ name:'Reliability', icon:'wrench', who:'ken', line:'A machine that runs is worth two that might.', pr:[
    { t:'Longer service intervals', d:'Machines wear half as fast again to a service: 50% longer between them' },
    { t:'Faster repairs', d:'Repairs 25% quicker' },
    { t:'Fewer faults', d:'30% fewer breakdowns' },
    { t:'Self-reporting machines', d:'A fault shows its lamp 30 seconds before it stops the machine' }] },
  ene:{ name:'Energy', icon:'bolt', who:'ken', line:'The cheapest unit is the one you never burn.', pr:[
    { t:'Power use', d:'Every machine draws 15% less' },
    { t:'Bigger battery bank', d:'It carries the robots for 120 seconds' },
    { t:'Cheaper diesel', d:'Diesel costs 25% less' },
    { t:'Waste-heat recovery', d:'The power station gives 20% more' }] },
  qua:{ name:'Quality', icon:'check', who:'ruth', line:'Do it once.', pr:[
    { t:'Fewer rejects', d:'Half as many parts fail inspection' },
    { t:'Grade A from standard steel', d:'Standard steel makes Grade A parts' },
    { t:'Faster acceptance tests', d:'Tests and inspections 25% quicker' },
    { t:'Precision master', d:'Every part has a chance of one grade better' }] },
};
export const KEYS = Object.keys(PATHS), POINTS = [900, 1300, 1800, 2400], COST = [6e6, 10e6, 16e6, 24e6];   // points the engineers must earn, and what the materials and the rigs cost
export const fresh = () => ({ on:'', got:{ thr:0, rel:0, ene:0, qua:0 }, done:{ thr:0, rel:0, ene:0, qua:0 }, paid:{ thr:0, rel:0, ene:0, qua:0 }, n:0, first:'', log:[] });
export function mend(R){ const f = fresh(); for (const k in f) if (R[k] === undefined || R[k] === null) R[k] = f[k]; for (const g of ['got', 'done', 'paid']) for (const k of KEYS) { const v = R[g][k]; R[g][k] = typeof v === 'number' && isFinite(v) && v >= 0 ? v : 0; }
  for (const k of KEYS) { R.done[k] = Math.min(4, Math.floor(R.done[k])); R.paid[k] = Math.min(4, Math.max(R.done[k], Math.floor(R.paid[k]))); if (R.done[k] < 4) R.got[k] = Math.min(R.got[k], POINTS[R.done[k]]); else R.got[k] = 0; }
  if (!PATHS[R.on]) R.on = ''; if (!Array.isArray(R.log)) R.log = []; R.n = KEYS.reduce((a, k) => a + R.done[k], 0); return R; }
export const has = (R, k, i) => R.done[k] >= i;                                     // is project i (1 to 4) of a path finished?
export const next = (R, k) => R.done[k] < 4 ? PATHS[k].pr[R.done[k]] : null, all = R => KEYS.every(k => R.done[k] >= 4);
export const needs = (R, k) => R.done[k] < 4 ? POINTS[R.done[k]] - R.got[k] : 0, costs = (R, k) => R.done[k] < 4 && R.paid[k] <= R.done[k] ? COST[R.done[k]] : 0;   // a project is paid for once, when it is begun
// begin or go back to a path; pay(cost, what) says whether there is money for it
export function choose(R, k, pay = () => true){ if (!next(R, k) || R.on === k) return false; const c = costs(R, k); if (c && !pay(c, next(R, k).t)) return false; if (c) R.paid[k] = R.done[k] + 1; R.on = k; R.first ||= k; return true; }
// the engineers' points go to the path that is on. A finished project hands back its card, and the path waits for the next choice
export function earn(R, points){ const k = R.on; if (!k || !(points > 0) || !next(R, k)) return null; R.got[k] += points; if (R.got[k] < POINTS[R.done[k]] - 1e-9) return null; const p = next(R, k), i = R.done[k]; R.done[k]++; R.got[k] = 0; R.n++; R.on = ''; R.log.push([k, i]); return { path:k, i, t:p.t, d:p.d }; }
// every number the works asks research for, in one place
export const effects = R => ({ cycle:has(R, 'thr', 1) ? 1.1 : 1, belt:has(R, 'thr', 2) ? 1.2 : 1, assembly:has(R, 'thr', 3) ? 1.15 : 1, warm:has(R, 'thr', 4) ? 0 : 1, wear:has(R, 'rel', 1) ? 1 / 1.5 : 1, repair:has(R, 'rel', 2) ? 1.25 : 1, fault:has(R, 'rel', 3) ? .7 : 1, early:has(R, 'rel', 4) ? 30 : 0,
  power:has(R, 'ene', 1) ? .85 : 1, battery:has(R, 'ene', 2) ? 120 : 0, diesel:has(R, 'ene', 3) ? .75 : 1, station:has(R, 'ene', 4) ? 1.2 : 1, reject:has(R, 'qua', 1) ? .5 : 1, gradeA:has(R, 'qua', 2) ? 1 : 0, test:has(R, 'qua', 3) ? 1.25 : 1, master:has(R, 'qua', 4) ? 1 : 0 });
// what a project would have been worth on a day like the last one, from the works' own books: d = { sales, service, repairs, idle, power, diesel, rejects, waits, premium }, all in dollars for one day
const WORTH = { thr:[d => d.sales * .035, d => d.sales * .02, d => d.sales * .03, d => d.sales * .008], rel:[d => d.service / 3 + d.sales * .004, d => d.repairs * .2 + d.idle * .2, d => (d.repairs + d.idle) * .3, d => d.idle * .5], ene:[d => d.power * .15 + d.sales * .003, d => d.idle * .15 + d.sales * .002, d => d.diesel * .25, d => d.power * .2 + d.sales * .003], qua:[d => d.rejects * .5, d => d.premium * .5 + d.sales * .006, d => d.waits * .25 + d.sales * .01, d => d.premium * .3 + d.sales * .008] };
export const worth = (k, i, day) => Math.max(0, WORTH[k][i](Object.assign({ sales:0, service:0, repairs:0, idle:0, power:0, diesel:0, rejects:0, waits:0, premium:0 }, day)));
export const payback = (k, i, day) => { const w = worth(k, i, day); return w > 0 ? COST[i] / w : Infinity; };   // in working days
export const sayPayback = n => !isFinite(n) || n > 250 ? 'Not on last week\'s figures' : n < 1 ? 'Within a day' : n < 1.5 ? 'About a day' : `About ${n < 10 ? Math.round(n) : Math.round(n / 5) * 5} working days`;
