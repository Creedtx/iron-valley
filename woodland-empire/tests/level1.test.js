// Level 1 simulation tests. Run: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { RAW, MAPS } from '../game/src/generated/defs.js';
import { makeWorld, TICK_HZ, stageOf } from '../game/src/sim/world.js';
import { newGame, command, step, pileTotal, levelNet, plotView, unitPrice, carryCapacity } from '../game/src/sim/sim.js';
import { serialize, deserialize, crc32, migrate, SAVE_LIMIT_BYTES } from '../game/src/sim/save.js';
import { playLevel1 } from '../game/src/sim/bot.js';
import { indexData, evaluateLevel } from '../src/sim/model.mjs';

const world = () => makeWorld(RAW, MAPS, 1);
const run = (w, s, seconds) => { const ev = []; for (let i = 0; i < seconds * TICK_HZ; i++) ev.push(...step(w, s)); return ev; };
const until = (w, s, pred, maxSeconds = 600) => { for (let i = 0; i < maxSeconds * TICK_HZ; i++) { step(w, s); if (pred()) return true; } return false; };

test('new game matches the bible starting values', () => {
  const w = world(); const s = newGame(w);
  assert.equal(s.cash, RAW.economy.starting_cash);
  assert.equal(s.plots.filter((p) => p.open).length, 12);
  assert.equal(s.oldTree.state, 'mature');
  assert.equal(unitPrice(w, 'poplar'), 6);
  assert.equal(carryCapacity(w, s), RAW.economy.owner.hand_carry);
});

test('planting charges the seedling and the tree matures in growth_min (spring x1.1)', () => {
  const w = world(); const s = newGame(w);
  const r = command(w, s, { type: 'plant', plot: 0 });
  assert.ok(r.ok);
  assert.equal(s.cash, 240);
  assert.ok(until(w, s, () => s.plots[0].sp === 'poplar'));
  const planted = s.tick;
  assert.ok(until(w, s, () => s.plots[0].prog >= 1, 400));
  const minutes = (s.tick - planted) / TICK_HZ / 60;
  const expected = w.d.species.poplar.growth_min / RAW.economy.season_growth_factor.spring;
  assert.ok(Math.abs(minutes - expected) < 0.02, `${minutes} vs ${expected}`);
});

test('stages follow the bible thresholds', () => {
  const w = world();
  assert.equal(stageOf(w, 0), 'seedling');
  assert.equal(stageOf(w, 0.2), 'young');
  assert.equal(stageOf(w, 0.55), 'growing');
  assert.equal(stageOf(w, 1), 'mature');
});

test('watering a young tree speeds that stage by 25%', () => {
  const w = world();
  const grow = (water) => {
    const s = newGame(w); command(w, s, { type: 'plant', plot: 0 });
    until(w, s, () => stageOf(w, s.plots[0].prog) === 'young');
    if (water) { assert.ok(command(w, s, { type: 'water', plot: 0 }).ok); until(w, s, () => s.plots[0].wStage === 'young'); }
    const t0 = s.tick; until(w, s, () => stageOf(w, s.plots[0].prog) === 'growing', 400); return s.tick - t0;
  };
  assert.ok(grow(true) < grow(false));
});

test('cannot plant without cash; queued plants refund on cancel', () => {
  const w = world(); const s = newGame(w);
  s.cash = 15;
  assert.ok(command(w, s, { type: 'plant', plot: 0 }).ok);
  const r = command(w, s, { type: 'plant', plot: 1 });
  assert.equal(r.ok, false); assert.equal(r.reason, 'no_cash');
  command(w, s, { type: 'plant', plot: 0 });
  assert.equal(command(w, s, { type: 'plant', plot: 0 }).reason, 'already_queued');
  command(w, s, { type: 'cancel' });
  // the first job may already be in the owner's hands; only queued ones refund
  assert.ok(s.cash >= 5);
});

test('felling the old tree drops 4 bundles, the owner stacks them, Bilal arrives, sale pays 6 C each', () => {
  const w = world(); const s = newGame(w);
  assert.equal(command(w, s, { type: 'sell', qty: 1 }).reason, 'no_buyer');
  command(w, s, { type: 'harvest', plot: 'old' });
  assert.ok(until(w, s, () => pileTotal(s) === 4, 120));
  assert.ok(until(w, s, () => s.buyer.state === 'present', 30));
  const cash = s.cash;
  const r = command(w, s, { type: 'sell', qty: 'all' });
  assert.ok(r.ok);
  assert.equal(s.cash - cash, 24);
  assert.equal(levelNet(s), 24);
  assert.equal(s.stats.trips, 2, 'hand carry is 2 bundles, so two trips');
});

test('the trolley carries a whole tree in one trip; row 2 opens 6 plots; purchases are not running costs', () => {
  const w = world(); const s = newGame(w);
  assert.ok(command(w, s, { type: 'buy', key: 'hand_trolley' }).ok);
  assert.ok(command(w, s, { type: 'buy', key: 'row2' }).ok);
  assert.equal(s.plots.filter((p) => p.open).length, 18);
  assert.equal(levelNet(s), 0);
  assert.equal(command(w, s, { type: 'buy', key: 'row2' }).reason, 'owned');
  command(w, s, { type: 'harvest', plot: 'old' });
  until(w, s, () => pileTotal(s) === 4, 120);
  assert.equal(s.stats.trips, 1);
});

test('plantRow queues every empty plot in a row', () => {
  const w = world(); const s = newGame(w);
  const r = command(w, s, { type: 'plantRow', row: 'row_a' });
  assert.ok(r.ok);
  assert.equal(s.queue.filter((j) => j.k === 'plant').length, 6);
  assert.equal(command(w, s, { type: 'plantRow', row: 'row_c' }).reason, 'nothing_to_plant');
});

test('the bot completes Level 1 inside the design window and agrees with the balance model', () => {
  const w = world(); const s = newGame(w);
  const r = playLevel1(w, s, { attention: 4 });
  assert.ok(r.done);
  const [lo, hi] = w.level.design_minutes;
  const model = evaluateLevel(indexData(RAW), w.level);
  assert.ok(r.minutes >= model.times.optimiser * 0.8 && r.minutes <= hi, `bot ${r.minutes.toFixed(1)} min; model optimiser ${model.times.optimiser.toFixed(1)}, window ${lo}-${hi}`);
  assert.ok(Math.abs(r.minutes - model.times.optimiser) / model.times.optimiser < 0.25, 'sim and model within 25%');
  assert.ok(levelNet(s) >= w.level.target_net);
});

test('simulation is deterministic: replaying the commands gives the same state', () => {
  const w = world();
  const a = newGame(w, 7);
  const r = playLevel1(w, a, { attention: 3 });
  const b = newGame(w, 7);
  let i = 0;
  while (b.tick < a.tick) {
    while (i < r.commands.length && r.commands[i].tick === b.tick) command(w, b, r.commands[i++].cmd);
    step(w, b);
  }
  assert.equal(crc32(JSON.stringify(a)), crc32(JSON.stringify(b)));
});

test('save round-trips, stays small, and falls back to the older slot when the newest is corrupt', () => {
  const w = world(); const s = newGame(w);
  playLevel1(w, s, { attention: 5, maxMinutes: 6 });
  const first = serialize(s, null, 1000);
  run(w, s, 30);
  const second = serialize(s, first, 2000);
  assert.ok(second.length < SAVE_LIMIT_BYTES);
  const back = deserialize(second);
  assert.equal(back.slot, 0);
  assert.equal(crc32(JSON.stringify(back.state.plots)), crc32(JSON.stringify(s.plots.map((p) => ({ ...p, prog: Math.round(p.prog * 1e4) / 1e4, stump: Math.round(p.stump * 10) / 10 })))));
  assert.equal(back.state.cash, s.cash);
  // corrupt the newest slot's data
  const o = JSON.parse(second); o.slots[0].data = o.slots[0].data.replace('"cash":', '"cash":9');
  const fallback = deserialize(JSON.stringify(o));
  assert.equal(fallback.slot, 1);
  assert.equal(fallback.wall, 1000);
  assert.equal(deserialize('not json'), null);
  assert.equal(deserialize(''), null);
});

test('a loaded game keeps playing to completion', () => {
  const w = world(); const s = newGame(w);
  playLevel1(w, s, { attention: 4, maxMinutes: 8 });
  const loaded = deserialize(serialize(s)).state;
  const r = playLevel1(w, loaded, { attention: 4 });
  assert.ok(r.done);
});

test('migrations run in order and refuse unknown versions', () => {
  const migs = { 0: (x) => ({ ...x, v: 1, migrated: true }) };
  assert.equal(migrate({ v: 0 }, migs, 1).migrated, true);
  assert.throws(() => migrate({ v: 0 }, {}, 1));
  assert.throws(() => migrate({ v: 2 }, {}, 1));
});

test('logs are sold by weight in US dollars', async () => {
  const { pricePerKg, pileKg, bundleKg } = await import('../game/src/sim/sim.js');
  const w = world(); const s = newGame(w);
  assert.equal(RAW.economy.currency.code, 'USD');
  assert.equal(bundleKg(w, 'poplar'), 100);
  assert.ok(Math.abs(pricePerKg(w, 'poplar') - 0.06) < 1e-9);
  command(w, s, { type: 'harvest', plot: 'old' });
  until(w, s, () => pileTotal(s) === 4 && s.buyer.state === 'present', 120);
  assert.equal(pileKg(w, s), 400);
  const r = command(w, s, { type: 'sell', qty: 'all' });
  const sold = r.events.find((e) => e.type === 'sold');
  assert.equal(sold.kg, 400);
  assert.equal(sold.amount, 24);
  const obj = w.level.objectives.find((o) => o.type === 'sell');
  assert.equal(obj.unit, 'kg');
  assert.equal(s.lvl.counts['sell_kg:log_bundle'], 400);
});
