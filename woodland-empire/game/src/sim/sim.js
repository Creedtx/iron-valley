// Level 1 simulation: forestry, the owner's job queue, carrying, the gate buyer, the shop and
// the level objectives. Pure and deterministic: the same commands at the same ticks always give
// the same state. No rendering, DOM, audio or wall clock in here (bible Ch. 29).
import { DT, TICK_HZ, stageOf, seasonOf } from './world.js';
import { orderPayout } from '../../../src/sim/model.mjs';

export const SALE_ROUNDING = 100; // dollars are kept in cents

export const SAVE_VERSION = 1;

export function newGame(world, seed = 1) {
  const { map, e } = world;
  return {
    v: SAVE_VERSION,
    seed,
    tick: 0,
    level: world.level.level,
    cash: e.starting_cash,
    rep: e.starting_reputation,
    stew: 0,
    owner: { x: map.owner_spawn[0], z: map.owner_spawn[1], job: null, t: 0, carry: null, dir: 0 },
    queue: [],
    plots: world.plots.map((p) => ({ id: p.id, open: p.start, sp: null, prog: 0, wStage: null, stump: 0 })),
    oldTree: { state: 'mature', stump: 0 },
    drops: [],
    nextDropId: 1,
    pile: {},
    owned: {},
    buyer: { state: 'away', t: 0 },
    lvl: { income: 0, spend: 0, startTick: 0, done: false, doneTick: null, counts: {}, bought: [] },
    stats: { planted: 0, harvested: 0, sold: 0, earned: 0, watered: 0, trips: 0 },
    flags: {},
  };
}

// ------------------------------------------------------------------ helpers
export const pileTotal = (s) => Object.values(s.pile).reduce((a, b) => a + b, 0);
export const levelNet = (s) => s.lvl.income - s.lvl.spend;
const plotDef = (world, id) => world.plots[id];
const dist = (ax, az, bx, bz) => Math.hypot(ax - bx, az - bz);
export const carryCapacity = (world, s) => (s.owned.hand_trolley ? world.d.vehicle.hand_trolley.capacity : world.e.owner.hand_carry);
/** Gate price of logs in dollars per kg (grade B, local customer). */
export const pricePerKg = (world, species) => orderPayout(world.d, { product: 'log_bundle', qty: 1, species, grade: 'B', tier: 'local' }) / world.d.species[species].bundle_kg;
/** Dollar value of one bundle (= its weight x the price per kg). */
export const unitPrice = (world, species) => orderPayout(world.d, { product: 'log_bundle', qty: 1, species, grade: 'B', tier: 'local' });
export const bundleKg = (world, species) => world.d.species[species].bundle_kg;
/** Total weight of the log pile in kg. */
export const pileKg = (world, s) => Object.entries(s.pile).reduce((a, [sp, n]) => a + n * bundleKg(world, sp), 0);

export function plotView(world, s, id) {
  const p = s.plots[id];
  if (!p.open) return { state: 'locked' };
  if (p.stump > 0) return { state: 'stump' };
  if (!p.sp) return { state: 'empty' };
  return { state: stageOf(world, p.prog), species: p.sp, progress: p.prog };
}

function targetPos(world, s, job) {
  const m = world.map;
  switch (job.k) {
    case 'plant': case 'water': case 'harvest': { const p = plotDef(world, job.plot); return [p.x, p.z]; }
    case 'harvest_old': return m.old_tree.pos;
    case 'pickup': { const dr = s.drops.find((x) => x.id === job.drop); return dr ? [dr.x, dr.z] : null; }
    case 'deliver': return m.log_pile.pos;
    case 'move': return [job.x, job.z];
    default: return null;
  }
}

function jobValid(world, s, job) {
  switch (job.k) {
    case 'plant': { const v = plotView(world, s, job.plot); return v.state === 'empty'; }
    case 'water': { const p = s.plots[job.plot]; return p.sp && stageOf(world, p.prog) === 'young' && p.wStage !== 'young'; }
    case 'harvest': { const p = s.plots[job.plot]; return p.sp && p.prog >= 1 && !p.stump; }
    case 'harvest_old': return s.oldTree.state === 'mature';
    case 'pickup': return s.drops.some((x) => x.id === job.drop);
    default: return true;
  }
}

function refund(s, job) {
  if (job.paid) { s.cash += job.paid; s.lvl.spend -= job.paid; job.paid = 0; }
}

function count(s, key, n = 1) { s.lvl.counts[key] = (s.lvl.counts[key] || 0) + n; }

// ------------------------------------------------------------------ commands
/** Apply a player command. Returns { ok, reason?, events[] }. */
export function command(world, s, cmd) {
  const ev = [];
  const fail = (reason) => ({ ok: false, reason, events: [{ type: 'rejected', reason, cmd: cmd.type }] });
  const seedCost = (sp) => world.d.species[sp].seedling_cost;
  const queued = (k, plot) => s.queue.some((j) => j.k === k && j.plot === plot) || (s.owner.job && s.owner.job.k === k && s.owner.job.plot === plot);
  switch (cmd.type) {
    case 'plant': {
      const sp = cmd.species || 'poplar';
      if (world.d.species[sp].unlock > s.level) return fail('locked_species');
      const v = plotView(world, s, cmd.plot);
      if (v.state !== 'empty') return fail('plot_busy');
      if (queued('plant', cmd.plot)) return fail('already_queued');
      if (s.cash < seedCost(sp)) return fail('no_cash');
      s.cash -= seedCost(sp); s.lvl.spend += seedCost(sp);
      s.queue.push({ k: 'plant', plot: cmd.plot, sp, paid: seedCost(sp) });
      ev.push({ type: 'queued', k: 'plant', plot: cmd.plot, cost: seedCost(sp) });
      break;
    }
    case 'plantRow': {
      const ids = world.plots.filter((p) => p.row === cmd.row).map((p) => p.id);
      let n = 0;
      for (const id of ids) {
        const r = command(world, s, { type: 'plant', plot: id, species: cmd.species });
        if (r.ok) { n++; ev.push(...r.events); } else if (r.reason === 'no_cash') { ev.push(...r.events); break; }
      }
      if (!n) return fail('nothing_to_plant');
      break;
    }
    case 'water': {
      const p = s.plots[cmd.plot];
      if (!p.sp || stageOf(world, p.prog) !== 'young') return fail('not_young');
      if (p.wStage === 'young') return fail('already_watered');
      if (queued('water', cmd.plot)) return fail('already_queued');
      s.queue.push({ k: 'water', plot: cmd.plot });
      ev.push({ type: 'queued', k: 'water', plot: cmd.plot });
      break;
    }
    case 'harvest': {
      if (cmd.plot === 'old') {
        if (s.oldTree.state !== 'mature') return fail('not_mature');
        if (s.queue.some((j) => j.k === 'harvest_old') || s.owner.job?.k === 'harvest_old') return fail('already_queued');
        s.queue.push({ k: 'harvest_old' });
        ev.push({ type: 'queued', k: 'harvest_old' });
        break;
      }
      const p = s.plots[cmd.plot];
      if (!p.sp || p.prog < 1) return fail('not_mature');
      if (queued('harvest', cmd.plot)) return fail('already_queued');
      s.queue.push({ k: 'harvest', plot: cmd.plot });
      ev.push({ type: 'queued', k: 'harvest', plot: cmd.plot });
      break;
    }
    case 'move': {
      const b = world.map.bounds;
      const x = Math.max(b.minX, Math.min(b.maxX, cmd.x)), z = Math.max(b.minZ, Math.min(b.maxZ, cmd.z));
      for (const j of s.queue) refund(s, j);
      s.queue = [];
      if (s.owner.job && s.owner.job.k !== 'deliver' && s.owner.job.k !== 'pickup') { refund(s, s.owner.job); s.owner.job = null; s.owner.t = 0; }
      s.queue.push({ k: 'move', x, z });
      break;
    }
    case 'cancel': {
      for (const j of s.queue) refund(s, j);
      s.queue = [];
      ev.push({ type: 'cancelled' });
      break;
    }
    case 'sell': {
      if (s.buyer.state !== 'present') return fail('no_buyer');
      const sp = cmd.species || Object.keys(s.pile).find((k) => s.pile[k] > 0);
      const have = sp ? s.pile[sp] || 0 : 0;
      const qty = cmd.qty === 'all' ? have : Math.min(cmd.qty || 1, have);
      if (qty <= 0) return fail('nothing_to_sell');
      // Bilal weighs the logs and pays by the kilogram.
      const kg = qty * bundleKg(world, sp);
      const perKg = pricePerKg(world, sp);
      const amount = Math.round(kg * perKg * SALE_ROUNDING) / SALE_ROUNDING;
      s.pile[sp] -= qty;
      s.cash = Math.round((s.cash + amount) * SALE_ROUNDING) / SALE_ROUNDING;
      s.lvl.income = Math.round((s.lvl.income + amount) * SALE_ROUNDING) / SALE_ROUNDING;
      s.stats.sold += qty; s.stats.soldKg = (s.stats.soldKg || 0) + kg; s.stats.earned += amount;
      count(s, 'sell:log_bundle', qty);
      count(s, 'sell_kg:log_bundle', kg);
      ev.push({ type: 'sold', species: sp, qty, kg, perKg, amount });
      break;
    }
    case 'buy': {
      const item = world.shop[cmd.key];
      if (!item) return fail('unknown_item');
      if (s.owned[cmd.key]) return fail('owned');
      if (s.cash < item.cost) return fail('no_cash');
      s.cash -= item.cost;
      s.owned[cmd.key] = true;
      s.lvl.bought.push(cmd.key);
      if (item.kind === 'land') for (const p of world.plots) if (p.purchase === cmd.key) s.plots[p.id].open = true;
      ev.push({ type: 'bought', key: cmd.key, cost: item.cost });
      break;
    }
    case 'flag': s.flags[cmd.key] = cmd.value; break;
    default: return fail('unknown_command');
  }
  ev.push(...checkObjectives(world, s));
  return { ok: true, events: ev };
}

// ------------------------------------------------------------------ tick
export function step(world, s) {
  const ev = [];
  s.tick += 1;
  const season = seasonOf(world, s.tick);
  // Forestry
  for (const p of s.plots) {
    if (p.stump > 0) { p.stump -= DT; if (p.stump <= 0) { p.stump = 0; ev.push({ type: 'stump_cleared', plot: p.id }); } continue; }
    if (!p.sp || p.prog >= 1) continue;
    const sp = world.d.species[p.sp];
    const before = stageOf(world, p.prog);
    const watered = p.wStage && p.wStage === before ? 1 + world.e.watering_bonus : 1;
    p.prog = Math.min(1, p.prog + (DT / (sp.growth_min * 60)) * season.growth * watered);
    const after = stageOf(world, p.prog);
    if (after !== before) ev.push({ type: 'stage', plot: p.id, stage: after });
  }
  if (s.oldTree.state === 'stump') { s.oldTree.stump -= DT; if (s.oldTree.stump <= 0) s.oldTree.state = 'gone'; }
  // Gate buyer walks in once there is something to sell
  if (s.buyer.state === 'away' && pileTotal(s) > 0) { s.buyer.state = 'walking'; s.buyer.t = world.e.owner.buyer_walk_s; ev.push({ type: 'buyer_walking' }); }
  if (s.buyer.state === 'walking') { s.buyer.t -= DT; if (s.buyer.t <= 0) { s.buyer.state = 'present'; ev.push({ type: 'buyer_arrived' }); } }
  // Owner
  ev.push(...ownerStep(world, s));
  ev.push(...checkObjectives(world, s));
  return ev;
}

function ownerStep(world, s) {
  const ev = [];
  const o = s.owner;
  const A = world.e.owner.action_s;
  if (!o.job) {
    while (s.queue.length && !o.job) {
      const j = s.queue.shift();
      if (jobValid(world, s, j)) o.job = j; else { refund(s, j); ev.push({ type: 'job_skipped', k: j.k }); }
    }
    if (!o.job && o.carry) o.job = { k: 'deliver' };
    if (!o.job && s.drops.length) {
      // Auto-haul: nearest drop first.
      const dr = [...s.drops].sort((a, b) => dist(o.x, o.z, a.x, a.z) - dist(o.x, o.z, b.x, b.z))[0];
      o.job = { k: 'pickup', drop: dr.id, auto: true };
    }
    o.t = 0;
    if (!o.job) return ev;
  }
  const job = o.job;
  if (!jobValid(world, s, job)) { refund(s, job); o.job = null; o.t = 0; return ev; }
  const tgt = targetPos(world, s, job);
  if (!tgt) { o.job = null; return ev; }
  const dd = dist(o.x, o.z, tgt[0], tgt[1]);
  const reach = job.k === 'move' ? 0.05 : world.map.reach_m;
  if (dd > reach) {
    const stepLen = Math.min(dd - reach * 0.9, world.map.owner_speed_mps * DT);
    o.dir = Math.atan2(tgt[0] - o.x, tgt[1] - o.z);
    o.x += ((tgt[0] - o.x) / dd) * stepLen;
    o.z += ((tgt[1] - o.z) / dd) * stepLen;
    o.walking = true;
    return ev;
  }
  o.walking = false;
  if (job.k === 'move') { o.job = null; return ev; }
  const duration = { plant: A.plant, water: A.water, harvest: world.e.harvest_seconds.hand_tool, harvest_old: world.e.harvest_seconds.hand_tool, pickup: A.pickup, deliver: A.drop }[job.k];
  if (o.t === 0) ev.push({ type: 'work_start', k: job.k, plot: job.plot });
  o.t += DT;
  if (o.t + 1e-9 < duration) return ev;
  // Job complete
  o.t = 0;
  o.job = null;
  switch (job.k) {
    case 'plant': {
      const p = s.plots[job.plot];
      p.sp = job.sp; p.prog = 0; p.wStage = null;
      s.stats.planted++; count(s, `plant:${job.sp}`);
      ev.push({ type: 'planted', plot: job.plot, species: job.sp });
      break;
    }
    case 'water': {
      const p = s.plots[job.plot];
      p.wStage = stageOf(world, p.prog);
      s.stats.watered++; count(s, 'water');
      ev.push({ type: 'watered', plot: job.plot });
      break;
    }
    case 'harvest': case 'harvest_old': {
      let sp, x, z;
      if (job.k === 'harvest') {
        const p = s.plots[job.plot];
        sp = p.sp; x = plotDef(world, job.plot).x; z = plotDef(world, job.plot).z;
        p.sp = null; p.prog = 0; p.wStage = null; p.stump = world.e.owner.stump_s;
      } else {
        sp = world.map.old_tree.species; [x, z] = world.map.old_tree.pos;
        s.oldTree.state = 'stump'; s.oldTree.stump = world.e.owner.stump_s;
      }
      const qty = world.d.species[sp].yield;
      const dropId = s.nextDropId++;
      s.drops.push({ id: dropId, x: x + 0.9, z: z + 0.6, sp, qty });
      // The owner stacks a felled tree's logs before the next queued job, so logs never sit
      // on the ground while the queue keeps the owner busy.
      s.queue.unshift({ k: 'pickup', drop: dropId, auto: true, haul: dropId });
      s.stats.harvested++; count(s, 'harvest');
      ev.push({ type: 'felled', plot: job.k === 'harvest' ? job.plot : 'old', species: sp, qty });
      break;
    }
    case 'pickup': {
      const dr = s.drops.find((x) => x.id === job.drop);
      const capacity = carryCapacity(world, s);
      const have = o.carry ? o.carry.qty : 0;
      if (o.carry && o.carry.sp !== dr.sp) { o.job = { k: 'deliver' }; break; }
      const take = Math.min(capacity - have, dr.qty);
      dr.qty -= take;
      o.carry = { sp: dr.sp, qty: have + take };
      if (dr.qty <= 0) s.drops = s.drops.filter((x) => x.id !== dr.id);
      ev.push({ type: 'picked', qty: take });
      // Top up from another drop of the same species if there is room, else go to the pile.
      if (o.carry.qty < capacity && s.drops.some((x) => x.sp === o.carry.sp)) {
        const next = [...s.drops].filter((x) => x.sp === o.carry.sp).sort((a, b) => dist(o.x, o.z, a.x, a.z) - dist(o.x, o.z, b.x, b.z))[0];
        o.job = { k: 'pickup', drop: next.id, auto: true, haul: job.haul };
      } else o.job = { k: 'deliver', haul: job.haul };
      break;
    }
    case 'deliver': {
      if (o.carry) {
        s.pile[o.carry.sp] = (s.pile[o.carry.sp] || 0) + o.carry.qty;
        ev.push({ type: 'stacked', species: o.carry.sp, qty: o.carry.qty });
        s.stats.trips++;
        o.carry = null;
      }
      // Keep hauling the same felled tree until its logs are all stacked.
      if (job.haul && s.drops.some((x) => x.id === job.haul)) o.job = { k: 'pickup', drop: job.haul, auto: true, haul: job.haul };
      break;
    }
    default: break;
  }
  return ev;
}

// ------------------------------------------------------------------ objectives
export function objectiveProgress(world, s, obj) {
  const c = s.lvl.counts;
  switch (obj.type) {
    case 'plant': return Math.min(obj.qty, c[`plant:${obj.species}`] || 0);
    case 'water': return Math.min(obj.qty, c.water || 0);
    case 'harvest': return Math.min(obj.qty, c.harvest || 0);
    case 'sell': return Math.min(obj.qty, c[`${obj.unit === 'kg' ? 'sell_kg' : 'sell'}:${obj.item}`] || 0);
    case 'buy': return obj.keys.filter((k) => s.owned[k]).length;
    case 'net': return Math.max(0, Math.min(obj.qty, levelNet(s)));
    default: return 0;
  }
}
export const objectiveTarget = (obj) => (obj.type === 'buy' ? obj.keys.length : obj.qty);
export const objectiveDone = (world, s, obj) => objectiveProgress(world, s, obj) >= objectiveTarget(obj);

/** The objective the card should show: first required one not yet done. */
export function currentObjective(world, s) {
  return world.level.objectives.find((o) => !o.optional && !objectiveDone(world, s, o)) || null;
}

function checkObjectives(world, s) {
  const ev = [];
  s.lvl.doneObj = s.lvl.doneObj || {};
  for (const o of world.level.objectives) {
    if (!s.lvl.doneObj[o.id] && objectiveDone(world, s, o)) {
      s.lvl.doneObj[o.id] = s.tick;
      ev.push({ type: 'objective_done', id: o.id, optional: !!o.optional });
    }
  }
  if (!s.lvl.done && world.level.objectives.every((o) => o.optional || s.lvl.doneObj[o.id])) {
    s.lvl.done = true; s.lvl.doneTick = s.tick; s.lvl.doneNet = levelNet(s);
    ev.push({ type: 'level_complete', level: s.level, minutes: (s.tick - s.lvl.startTick) / TICK_HZ / 60 });
  }
  return ev;
}
