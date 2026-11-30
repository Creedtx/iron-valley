// Checks the design data for the kind of contradictions found in the v1.0 bible
// (a machine unlocking after the level that uses it, a vehicle named in a level that does not
// exist, numbered lists that carry on from the previous section...). Exit code 1 on any error.
// Usage: node tools/validate.mjs
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { needs } from '../src/sim/model.mjs';
import { loadData } from '../src/sim/load.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const d = loadData(process.env.WE_DATA || join(root, 'data'));
const errors = [];
const warn = [];
const err = (m) => errors.push(m);

const tables = {
  trees: d.species, villages: d.village, vehicles: d.vehicle, employees: d.role,
  machines: d.machine, products: d.product, roads: d.road,
};
const unlockOf = (kind, id) => (kind === 'roads' ? d.road[id]?.unlock : tables[kind][id]?.unlock);

// 1. Unique ids per table
for (const [name, arr] of Object.entries({ trees: d.trees.species, villages: d.villages.villages, vehicles: d.vehicles.vehicles, employees: d.employees.roles, machines: d.machines.machines, products: [...d.products.products, ...d.products.sets], roads: d.vehicles.road_upgrades })) {
  const seen = new Set();
  for (const x of arr) { if (seen.has(x.id)) err(`${name}: duplicate id ${x.id}`); seen.add(x.id); }
}

// 2. Every entity is announced in exactly one level's unlock list, and that level matches its unlock field
const announced = {};
for (const L of d.levels.levels) {
  for (const [kind, ids] of Object.entries(L.unlocks)) {
    if (kind === 'systems') continue;
    if (!tables[kind]) { err(`L${L.level}: unknown unlock kind ${kind}`); continue; }
    for (const id of ids) {
      if (!tables[kind][id]) { err(`L${L.level}: unlocks unknown ${kind} '${id}'`); continue; }
      const key = `${kind}:${id}`;
      if (announced[key]) err(`${key} announced in L${announced[key]} and L${L.level}`);
      announced[key] = L.level;
      if (unlockOf(kind, id) !== L.level) err(`${key}: unlock field says L${unlockOf(kind, id)} but announced in L${L.level}`);
    }
  }
}
for (const [kind, t] of Object.entries(tables)) {
  for (const id of Object.keys(t)) if (!announced[`${kind}:${id}`] && !(kind === 'products' && id === 'log_bundle')) err(`${kind}:${id} is never announced by a level`);
}

// 3. Reference builds only use what is unlocked by that level
for (const L of d.levels.levels) {
  const n = L.level;
  const r = L.reference;
  const use = (kind, id, where) => {
    const u = unlockOf(kind, id);
    if (u === undefined) err(`L${n} ${where}: unknown ${kind} '${id}'`);
    else if (u > n) err(`L${n} ${where}: uses ${kind} '${id}' that unlocks at L${u}`);
  };
  for (const sp of Object.keys(r.own_trees || {})) use('trees', sp, 'own_trees');
  for (const b of r.buy || []) {
    use('villages', b.village, 'buy'); use('vehicles', b.vehicle, 'buy'); use('trees', b.species, 'buy');
    if (d.village[b.village] && !d.village[b.village].species.includes(b.species)) err(`L${n}: ${b.village} does not sell ${b.species}`);
  }
  for (const m of Object.keys(r.machines || {})) use('machines', m, 'machines');
  for (const w of Object.keys(r.workers || {})) use('employees', w, 'workers');
  for (const rd of r.roads || []) use('roads', rd, 'roads');
  if (r.delivery) use('vehicles', r.delivery.vehicle, 'delivery');
  use('products', r.product, 'product');
  for (const item of Object.keys(needs(d, r.product, r.alts || []))) use('products', item, `recipe of ${r.product}`);
  const tier = d.economy.customer_tiers[r.tier || 'local'];
  if (!tier) err(`L${n}: unknown tier ${r.tier}`); else if (tier.unlock > n) err(`L${n}: tier ${r.tier} unlocks at L${tier.unlock}`);
  if (L.objectives && L.objectives.length !== L.milestones.length) err(`L${n}: ${L.objectives.length} objectives for ${L.milestones.length} milestones`);
  if (L.objectives) { const fin = L.objectives[L.objectives.length - 1]; if (fin.type !== 'net' || fin.qty !== L.target_net) err(`L${n}: final objective must be net ${L.target_net}`); }
  for (const c of L.capex) if (c.id) {
    const kind = Object.keys(tables).find((k) => tables[k][c.id]);
    if (!kind) err(`L${n} capex: unknown id ${c.id}`); else use(kind, c.id, 'capex');
  }
  // every machine has its operator role on staff
  for (const [m, count] of Object.entries(r.machines || {})) {
    const op = d.machine[m]?.operator;
    if (op && !(r.workers || {})[op]) err(`L${n}: ${count} x ${m} but no ${op} on staff`);
  }
  const motor = (r.buy || []).reduce((a, b) => a + (d.vehicle[b.vehicle]?.needs_driver ? b.count : 0), 0) + (r.delivery && d.vehicle[r.delivery.vehicle]?.needs_driver ? r.delivery.count : 0);
  const drivers = (r.workers || {}).driver || 0;
  if (motor > drivers) warn.push(`L${n}: ${motor} motor vehicles on routes but ${drivers} drivers (drivers double up between routes)`);
  if (L.milestones.length < 5 || L.milestones.length > 7) err(`L${n}: ${L.milestones.length} milestones (want 4-6 plus the final challenge)`);
  if (!/Final:/.test(L.milestones[L.milestones.length - 1])) err(`L${n}: last milestone must be the Final challenge`);
  const [lo, hi] = L.design_minutes;
  if (lo < 18 || hi > 30) err(`L${n}: design window ${lo}-${hi} outside the 20-30 minute promise (18 allowed for L1)`);
}

// 4. Recipes: machine and inputs unlock no later than the product
for (const p of Object.values(d.product)) {
  if (p.machine && d.machine[p.machine] && d.machine[p.machine].unlock > p.unlock) err(`product ${p.id} (L${p.unlock}) needs ${p.machine} (L${d.machine[p.machine].unlock})`);
  if (p.machine && !d.machine[p.machine]) err(`product ${p.id}: unknown machine ${p.machine}`);
  for (const k of Object.keys(p.inputs || {})) {
    if (!d.product[k]) err(`product ${p.id}: unknown input ${k}`);
    else if (d.product[k].unlock > p.unlock) err(`product ${p.id} (L${p.unlock}) uses ${k} (L${d.product[k].unlock})`);
  }
}
for (const m of d.machines.machines) if (!d.role[m.operator]) err(`machine ${m.id}: unknown operator role ${m.operator}`);
for (const m of d.machines.machines) if (d.role[m.operator].unlock > m.unlock) err(`machine ${m.id} (L${m.unlock}) staffed by ${m.operator} (L${d.role[m.operator].unlock})`);

// 5. Villages, events, research
for (const s of d.trees.species) {
  if (!(s.bundle_kg > 0 && s.price_per_kg > 0)) err(`tree ${s.id}: needs bundle_kg and price_per_kg (logs sell by weight)`);
  else if (Math.abs(s.bundle_kg * s.price_per_kg - 6 * s.value_mult) > 0.05) err(`tree ${s.id}: bundle value ${(s.bundle_kg * s.price_per_kg).toFixed(2)} USD drifts from 6 x value_mult`);
}
for (const v of d.villages.villages) for (const sp of v.species) {
  if (!d.species[sp]) err(`village ${v.id}: unknown species ${sp}`);
}
for (const ev of d.events.events) if (ev.unlock < 1 || ev.unlock > 16) err(`event ${ev.id}: unlock ${ev.unlock}`);
const proj = Object.fromEntries(d.research.projects.map((p) => [p.id, p]));
for (const p of d.research.projects) {
  if (p.unlock < 10) err(`research ${p.id}: research desk opens at L10`);
  for (const r of p.requires) {
    if (!proj[r]) err(`research ${p.id}: unknown prerequisite ${r}`);
    else if (proj[r].unlock > p.unlock) err(`research ${p.id} (L${p.unlock}) requires ${r} (L${proj[r].unlock})`);
  }
}

for (const w of warn) console.log('warning: ' + w);
for (const e of errors) console.log('ERROR: ' + e);
console.log(errors.length ? `${errors.length} error(s)` : `Design data OK (${Object.values(tables).reduce((a, t) => a + Object.keys(t).length, 0)} entities, ${d.levels.levels.length} levels, ${warn.length} warning(s))`);
process.exit(errors.length ? 1 : 0);
