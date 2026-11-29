// A scripted player used by tests and balance checks. It plays Level 1 the way a reasonably
// attentive player would and reports how long it took, so the real simulation can be compared
// with the balance model's estimate.
import { command, step, plotView, pileTotal, levelNet } from './sim.js';
import { TICK_HZ } from './world.js';

/**
 * @param attention seconds between the bot's "looks" at the game (1 = very attentive).
 */
export function playLevel1(world, s, { attention = 2, maxMinutes = 90, log = null, waterOnce = true } = {}) {
  const lookEvery = Math.max(1, Math.round(attention * TICK_HZ));
  const commands = [];
  const issue = (cmd) => {
    const r = command(world, s, cmd);
    if (r.ok) commands.push({ tick: s.tick, cmd });
    if (log && r.ok) for (const e of r.events) if (e.type === 'bought' || e.type === 'objective_done') log(`${(s.tick / TICK_HZ / 60).toFixed(2)} min  ${e.type} ${e.id || e.key}  cash ${s.cash}`);
    return r;
  };
  let watered = false;
  // Keep enough cash to replant every empty plot before buying upgrades.
  const reserve = () => 10 * world.plots.filter((p) => plotView(world, s, p.id).state === 'empty').length;
  while (!s.lvl.done && s.tick < maxMinutes * 60 * TICK_HZ) {
    if (s.tick % lookEvery === 0) {
      if (s.oldTree.state === 'mature') issue({ type: 'harvest', plot: 'old' });
      if (s.buyer.state === 'present' && pileTotal(s) > 0) issue({ type: 'sell', qty: 'all' });
      if (!s.owned.hand_trolley && s.stats.planted >= 12 && s.cash >= 40) issue({ type: 'buy', key: 'hand_trolley' });
      if (s.owned.hand_trolley && !s.owned.row2 && s.cash >= 120 + reserve()) issue({ type: 'buy', key: 'row2' });
      for (const p of world.plots) {
        const v = plotView(world, s, p.id);
        if (v.state === 'mature') issue({ type: 'harvest', plot: p.id });
        else if (v.state === 'empty' && s.cash >= 10) issue({ type: 'plant', plot: p.id });
        else if (waterOnce && !watered && v.state === 'young') { if (issue({ type: 'water', plot: p.id }).ok) watered = true; }
      }
    }
    const ev = step(world, s);
    if (log) for (const e of ev) if (e.type === 'objective_done' || e.type === 'level_complete' || e.type === 'bought') log(`${(s.tick / TICK_HZ / 60).toFixed(2)} min  ${e.type} ${e.id || ''}  cash ${s.cash}  net ${levelNet(s)}`);
  }
  return { done: s.lvl.done, minutes: s.tick / TICK_HZ / 60, commands, net: levelNet(s), cash: s.cash };
}
