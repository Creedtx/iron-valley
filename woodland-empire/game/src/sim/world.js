// The static "world": indexed design data plus the map, built once at boot.
// Everything the simulation needs to know that never changes during play lives here.
import { indexData } from '../../../src/sim/model.mjs';

export const TICK_HZ = 10;
export const DT = 1 / TICK_HZ;

export function makeWorld(RAW, MAPS, levelNo = 1) {
  const d = indexData(RAW);
  const map = MAPS.woodlot;
  const level = d.levels.levels.find((l) => l.level === levelNo);
  const plots = [];
  for (const row of map.rows) {
    row.xs.forEach((x, i) => plots.push({ id: plots.length, row: row.id, col: i, x, z: row.z, start: row.start, purchase: row.purchase || null }));
  }
  // Purchasable things in this level, keyed as the level's objectives name them.
  const shop = {};
  for (const c of level.capex) {
    if (c.id && d.vehicle[c.id]) shop[c.id] = { key: c.id, cost: d.vehicle[c.id].price, kind: 'vehicle' };
    else if (c.key) shop[c.key] = { key: c.key, cost: c.cost, kind: 'land', label: c.label };
  }
  return { d, map, level, plots, shop, e: d.economy };
}

/** Species stages in order with their start fraction (0..1). */
export function stageOf(world, progress) {
  const st = world.d.trees.growth_stages.filter((s) => s.from_pct !== null);
  let cur = st[0].stage;
  for (const s of st) if (progress * 100 >= s.from_pct) cur = s.stage;
  return cur;
}

export function seasonOf(world, tick) {
  const e = world.e;
  const day = Math.floor(tick / (e.business_day_minutes * 60 * TICK_HZ));
  const seasons = ['spring', 'summer', 'autumn', 'winter'];
  const season = seasons[Math.floor(day / e.season_length_days) % 4];
  return { day, season, growth: e.season_growth_factor[season] };
}
