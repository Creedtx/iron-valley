// Woodland Empire balance model.
// A steady-state capacity model: for each level it takes the "reference build" (what a typical
// player owns by the middle of the level), works out how many logs reach the yard per minute,
// how many finished units the machines and vehicles can turn out, and what that earns after
// every running cost. It is deliberately simple and transparent so designers can read the
// numbers; it does not replace playtesting. The game's own economy code should import the
// formula helpers from here so the bible, the simulator and the game never drift apart.
// This module is browser-safe (no Node imports); file loading lives in load.mjs.
/** Index raw design data (the parsed contents of data/*.json, keyed by file stem) for lookups. Browser-safe. */
export function indexData(raw) {
  const { economy, trees, villages, vehicles, employees, machines, products, levels, events, research } = raw;
  const byId = (arr) => Object.fromEntries(arr.map((x) => [x.id, x]));
  const product = byId(products.products);
  for (const s of products.sets) {
    // A set is "packed" from finished pieces; its value is the pieces plus the set bonus.
    product[s.id] = { ...s, stage: 'set', machine: 'packing_station', inputs: s.items, out: 1,
      cycle_s: 20, isSet: true };
  }
  return {
    economy, trees, villages, vehicles, employees, machines, products, levels, events, research,
    species: byId(trees.species), village: byId(villages.villages), vehicle: byId(vehicles.vehicles),
    role: byId(employees.roles), machine: byId(machines.machines), product, road: byId(vehicles.road_upgrades),
  };
}

// ---------- formula helpers (shared with the game) ----------

export function recipeOf(d, id, alts = []) {
  const p = d.product[id];
  if (!p) throw new Error(`unknown product ${id}`);
  if (p.alt && alts.includes(id)) return { ...p, machine: p.alt.machine, out: p.alt.out, cycle_s: p.alt.cycle_s };
  return p;
}

/** Base value of one unit (poplar, grade B, local tier). Sets add their bonus on top of their pieces. */
export function baseValue(d, id) {
  const p = d.product[id];
  if (p.isSet) {
    const sum = Object.entries(p.inputs).reduce((a, [k, q]) => a + baseValue(d, k) * q, 0);
    return sum * (1 + p.set_bonus);
  }
  return p.value;
}

/** Quantity of every item consumed to make one unit of `id` (includes `id` itself = 1). */
export function needs(d, id, alts = [], qty = 1, acc = {}) {
  acc[id] = (acc[id] || 0) + qty;
  const r = recipeOf(d, id, alts);
  for (const [k, q] of Object.entries(r.inputs || {})) needs(d, k, alts, (qty * q) / r.out, acc);
  return acc;
}

/** Machine-seconds on each machine type to make one unit of `id`. */
export function machineSeconds(d, id, alts = []) {
  const n = needs(d, id, alts);
  const out = {};
  for (const [item, q] of Object.entries(n)) {
    const r = recipeOf(d, item, alts);
    if (!r.machine || !r.cycle_s) continue;
    out[r.machine] = (out[r.machine] || 0) + (q / r.out) * r.cycle_s;
  }
  return out;
}

export function tripMinutes(v, km, roadMult = 1) {
  return (2 * km) / (v.speed * roadMult) + v.load_min;
}

export function distanceBonus(e, km) {
  return Math.min(e.distance_bonus_cap, 1 + e.distance_bonus_per_km * km);
}

export function bulkDiscount(e, qty) {
  let disc = 0;
  for (const b of e.bulk_discounts) if (qty >= b.min_qty) disc = b.discount;
  return disc;
}

export function trustDiscount(e, tierId) {
  const t = e.trust_tiers.find((x) => x.id === tierId);
  return t ? t.discount : 0;
}

/** Logs are priced by weight: value of one bundle in dollars = bundle_kg x price_per_kg. */
export function logValue(d, species) {
  const s = d.species[species];
  return s.bundle_kg * s.price_per_kg;
}
export const bundleKg = (d, species) => d.species[species].bundle_kg;

/** Order payout formula used by the order board. Logs pay by weight; processed goods by species value. */
export function orderPayout(d, { product, qty, species = 'poplar', grade = 'B', tier = 'local', rush = false, km = 0, finished = false }) {
  const e = d.economy;
  const unit = product === 'log_bundle' ? logValue(d, species) : baseValue(d, product) * d.species[species].value_mult;
  return unit * qty * e.grade_multipliers[grade]
    * e.customer_tiers[tier].mult * (rush ? e.rush_multiplier : 1) * distanceBonus(e, km)
    * (finished ? 1.25 : 1);
}

/** Reputation change for a completed order. */
export function reputationDelta(e, { qty, daysLate = 0, cancelled = false, masterwork = false }) {
  const r = e.reputation;
  if (cancelled) return r.cancel;
  if (daysLate > 0) return Math.max(r.late_cap, r.late_per_day * daysLate);
  return r.on_time_base + r.per_size_step * Math.floor(qty / r.size_step_units) + (masterwork ? r.masterwork_bonus : 0);
}

function roadMultFor(d, villageOrKey, roads = []) {
  let m = 1;
  for (const id of roads) { const r = d.road[id]; if (r && r.applies.includes(villageOrKey)) m *= r.speed_mult; }
  return m;
}

// ---------- level evaluation ----------

export function evaluateLevel(d, L) {
  const e = d.economy;
  const ref = L.reference;
  const alts = ref.alts || [];
  const roads = ref.roads || [];
  const day = e.business_day_minutes;
  const notes = [];

  // 1. Own forestry
  let ownTreesPerMin = 0;
  const streams = []; // {source, species, perMin, costPerBundle}
  for (const [sp, slots] of Object.entries(ref.own_trees || {})) {
    const s = d.species[sp];
    const treesPerMin = slots / s.growth_min;
    ownTreesPerMin += treesPerMin;
    streams.push({ source: `own ${s.name}`, species: sp, perMin: treesPerMin * s.yield,
      costPerBundle: s.seedling_cost / s.yield, kind: 'own' });
  }
  const h = ref.harvest || {};
  const hs = e.harvest_seconds;
  const harvestCap = (h.player ? 60 / (hs.hand_tool + (e.owner?.overhead_s_per_tree || 0)) : 0)
    + (h.woodcutters || 0) * 60 / hs[h.tool || 'woodcutter_axe'];
  if (ownTreesPerMin > 0 && harvestCap < ownTreesPerMin) {
    const f = harvestCap / ownTreesPerMin;
    for (const st of streams) st.perMin *= f;
    notes.push(`harvest-limited (${harvestCap.toFixed(1)} of ${ownTreesPerMin.toFixed(1)} trees/min)`);
  }

  // 2. Village purchases
  let vehicleCostPerMin = 0;
  let serviceCostPerMin = 0;
  const villageDraw = {};
  for (const b of ref.buy || []) {
    const v = d.vehicle[b.vehicle];
    const vil = d.village[b.village];
    const trip = tripMinutes(v, vil.km, roadMultFor(d, vil.id, roads));
    const haul = (b.count * v.capacity) / trip;
    villageDraw[vil.id] = (villageDraw[vil.id] || 0) + haul;
    const perMin = Math.min(haul, vil.refresh_per_min * (b.share ?? 1));
    const trips = perMin / v.capacity;
    vehicleCostPerMin += trips * 2 * vil.km * v.cost_per_km;
    serviceCostPerMin += trips * v.price * e.service_cost_per_trip_pct;
    const s = d.species[b.species];
    const price = logValue(d, b.species) * vil.price_factor
      * (1 - bulkDiscount(e, v.capacity)) * (1 - trustDiscount(e, b.trust || 'stranger'));
    streams.push({ source: `${vil.name} ${s.name} by ${v.name} x${b.count}`, species: b.species, perMin,
      costPerBundle: price, kind: 'bought', limit: haul > perMin ? 'village stock' : 'haulage' });
  }
  for (const [id, draw] of Object.entries(villageDraw)) {
    if (draw > d.village[id].refresh_per_min * 1.001) notes.push(`${d.village[id].name}: haulage ${draw.toFixed(1)}/min exceeds restock ${d.village[id].refresh_per_min}/min`);
  }
  const supply = streams.reduce((a, s) => a + s.perMin, 0);

  // 3. Processing
  const prod = ref.product;
  const procSpecies = ref.process_species || null;
  const procStreams = streams.filter((s) => !procSpecies || procSpecies.includes(s.species));
  const procSupply = procStreams.reduce((a, s) => a + s.perMin, 0);
  const n = needs(d, prod, alts);
  const logsPerUnit = n.log_bundle || 0;
  const caps = [];
  if (prod !== 'log_bundle') {
    caps.push({ what: 'log supply', units: procSupply / logsPerUnit });
    const ms = machineSeconds(d, prod, alts);
    const speed = 1 + (ref.machine_speed_level || 0) * d.machines.upgrade_tracks.find((t) => t.id === 'speed').effect_per_level;
    for (const [m, sec] of Object.entries(ms)) {
      const count = (ref.machines || {})[m] || 0;
      if (!count) throw new Error(`L${L.level}: ${prod} needs machine ${m} but the reference build has none`);
      caps.push({ what: d.machine[m].name, units: (count * 60 * speed) / sec, machine: m, sec });
    }
    for (const f of ref.finishing || []) {
      const fin = d.products.finishing.find((x) => x.id === f);
      const count = (ref.machines || {})[fin.machine] || 0;
      if (!count) throw new Error(`L${L.level}: finishing ${f} needs ${fin.machine}`);
      const pieces = d.product[prod].isSet ? Object.values(d.product[prod].inputs).reduce((a, b) => a + b, 0) : 1;
      caps.push({ what: d.machine[fin.machine].name, units: (count * 60 * speed) / (fin.cycle_s * pieces), machine: fin.machine, sec: fin.cycle_s * pieces });
    }
  } else {
    caps.push({ what: 'log supply', units: supply });
  }
  // 4. Delivery. share = fraction of output customers want delivered (delivered orders pay a premium).
  // share 1 (the default, used for furniture) makes delivery a hard limit on sales; with share < 1
  // the gate absorbs whatever the trucks cannot carry, at no premium.
  let delivery = null;
  if (ref.delivery) {
    const v = d.vehicle[ref.delivery.vehicle];
    const trip = tripMinutes(v, ref.delivery.km, ref.delivery.road_mult || 1);
    const p = d.product[prod];
    const cargoPerUnit = v.cargo === 'volume' ? volumeOf(d, prod) : 1 / (p.per_bundle || 1);
    const capUnits = (ref.delivery.count * v.capacity) / trip / cargoPerUnit;
    const share = ref.delivery.share ?? 1;
    if (share >= 1) caps.push({ what: `${v.name} x${ref.delivery.count} deliveries`, units: capUnits });
    delivery = { v, trip, cargoPerUnit, share, capUnits };
  }
  caps.sort((a, b) => a.units - b.units);
  const bottleneck = caps[0];
  const units = bottleneck.units;
  let deliveredShare = 0;
  if (delivery) {
    const delivered = Math.min(units * delivery.share, delivery.capUnits);
    deliveredShare = units > 0 ? delivered / units : 0;
    if (delivery.share < 1 && delivered < units * delivery.share - 1e-9) notes.push(`deliveries carry ${(deliveredShare * 100).toFixed(0)}% of sales (wanted ${(delivery.share * 100).toFixed(0)}%)`);
    const trips = (delivered * delivery.cargoPerUnit) / delivery.v.capacity;
    vehicleCostPerMin += trips * 2 * ref.delivery.km * delivery.v.cost_per_km;
    serviceCostPerMin += trips * delivery.v.price * e.service_cost_per_trip_pct;
  }

  // 5. Revenue
  const tier = e.customer_tiers[ref.tier || 'local'].mult;
  const grade = ref.grade_mult || 1;
  const finishMult = (ref.finishing || []).includes('spray_finish') ? 1.25 : 1;
  // Delivered orders pay a premium plus a distance bonus; the share collected at the gate pays neither.
  const dist = ref.delivery ? 1 + (e.delivered_order_premium * distanceBonus(e, ref.delivery.km) - 1) * deliveredShare : 1;
  const procLogs = prod === 'log_bundle' ? supply : units * logsPerUnit;
  const avgMult = (list, total) => list.reduce((a, s) => a + s.perMin * d.species[s.species].value_mult, 0) / (total || 1);
  const avgLog = (list, total) => list.reduce((a, s) => a + s.perMin * logValue(d, s.species), 0) / (total || 1);
  const procMult = avgMult(prod === 'log_bundle' ? streams : procStreams, prod === 'log_bundle' ? supply : procSupply);
  const unitValue = prod === 'log_bundle' ? avgLog(streams, supply) : baseValue(d, prod) * procMult;
  const productRevenue = units * unitValue * tier * grade * finishMult * dist;
  // Logs not processed are sold raw at the gate (local tier, grade B), if the level allows it.
  const surplusLogs = Math.max(0, supply - procLogs);
  const procLogValue = avgLog(prod === 'log_bundle' ? streams : procStreams, prod === 'log_bundle' ? supply : procSupply);
  const rawValue = surplusLogs > 0 ? (avgLog(streams, supply) * supply - procLogValue * procLogs) / surplusLogs : 0;
  const surplusRevenue = ref.sell_surplus_raw === false ? 0 : surplusLogs * rawValue;
  const revenue = productRevenue + surplusRevenue;

  // 6. Costs
  const materialCost = streams.reduce((a, s) => a + s.perMin * s.costPerBundle, 0);
  let wages = 0;
  for (const [r, c] of Object.entries(ref.workers || {})) wages += (c * d.role[r].wage) / day;
  let power = 0;
  for (const c of caps) if (c.machine) power += (ref.machines[c.machine] * d.machine[c.machine].power) * Math.min(1, units / c.units);
  let consumables = 0;
  if (n.drawer_kit) consumables += units * n.drawer_kit * e.hardware_cost_per_drawer_kit;
  const vol = volumeOf(d, prod);
  if (vol) consumables += units * vol * e.packaging_cost_per_volume;
  if (finishMult > 1) consumables += productRevenue * e.finishing_material_pct;
  const variableCost = materialCost + vehicleCostPerMin + serviceCostPerMin + power + consumables;
  const net = revenue - variableCost - wages;

  // 7. Time to complete
  const capex = (L.capex || []).reduce((a, c) => a + capexCost(d, c), 0);
  const times = {};
  for (const prof of ['casual', 'reference', 'optimiser']) {
    const eff = e.player_efficiency[prof];
    const netP = (revenue - variableCost) * eff - wages;
    times[prof] = L.setup_min * e.setup_time_scale[prof] + (L.target_net + capex) / Math.max(1e-6, netP);
  }
  return {
    level: L.level, name: L.name, product: d.product[prod].name, supply, units, logsPerUnit,
    bottleneck: bottleneck.what, caps, streams, revenue, productRevenue, surplusRevenue,
    costs: { material: materialCost, vehicles: vehicleCostPerMin + serviceCostPerMin, wages, power, consumables },
    net, capex, target: L.target_net, times, window: L.design_minutes, notes,
  };
}

export function volumeOf(d, id) {
  const p = d.product[id];
  if (p.isSet) return Object.entries(p.inputs).reduce((a, [k, q]) => a + volumeOf(d, k) * q, 0);
  return p.volume || 0;
}

export function capexCost(d, c) {
  if (typeof c.cost === 'number') return c.cost * (c.count || 1);
  const n = c.count || 1;
  if (d.machine[c.id]) return d.machine[c.id].price * n;
  if (d.vehicle[c.id]) return d.vehicle[c.id].price * n;
  if (d.role[c.id]) return d.role[c.id].hire_cost * n;
  if (d.road[c.id]) return d.road[c.id].cost * n;
  throw new Error(`capex: unknown id ${c.id}`);
}

export function checkLevel(r) {
  const [lo, hi] = r.window;
  const issues = [];
  if (r.net <= 0) issues.push('reference build loses money');
  if (r.times.reference < lo || r.times.reference > hi) issues.push(`reference ${r.times.reference.toFixed(1)} min outside ${lo}-${hi}`);
  if (r.times.casual > hi * 1.4) issues.push(`casual ${r.times.casual.toFixed(1)} min > ${(hi * 1.4).toFixed(0)}`);
  if (r.times.optimiser < 12) issues.push(`optimiser ${r.times.optimiser.toFixed(1)} min < 12`);
  return issues;
}
