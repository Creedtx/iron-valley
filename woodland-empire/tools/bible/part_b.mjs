// Part B: core gameplay systems. Number tables come straight from data/*.json.
import { fmt, fmt1, cap } from './lib.mjs';
import { tripMinutes, needs, baseValue, volumeOf } from '../../src/sim/model.mjs';

export function partB(doc, d) {
  const e = d.economy;
  doc.part('Part B', 'Core Systems', 'How the game works, with every number a programmer or balancer needs.');

  // ---------------------------------------------------------------- loops
  doc.h1('Core Loops');
  doc.table(['Loop', 'Time scale', 'Player does', 'Reward'], [
    ['Moment-to-moment', '5-30 s', 'Tap a tree to queue the harvest, drag a worker to a job pad, tap a truck to dispatch', 'Logs pop out, coins fly to the HUD, a worker cheers'],
    ['Session', '2-5 min', 'Clear the order board, restock from a village, place one upgrade', 'An order completes; a bar fills; one new thing on screen'],
    ['Level', '20-30 min', '4-6 milestones then a profit target', 'Transformation scene; new region or building; mentor line'],
    ['Campaign', '~7 h', '16 levels across four acts', 'From plot to national brand'],
    ['Meta', 'Weeks', 'Empire Mode contracts, new regions, Legacy, collections', 'Market share, showroom gallery, cosmetics'],
  ], [1.5, 1.1, 3.6, 2.8]);
  doc.h2('The value chain');
  doc.p('Seedling → mature tree → log bundle → clean log → rough board → dried board → planed board → component (leg, panel, frame, shelf, drawer kit) → furniture → finished and packed furniture → set → delivered order.');
  doc.p('Three connected loops feed it: **Forestry** (plant, grow, harvest, replant), **Trading** (village stock, purchase, haul, store) and **Factory** (process, assemble, finish, pack, deliver). The player starts doing everything by hand; employees and upgrades take over routine work, and the player moves up to choosing suppliers, contracts, routes, layouts and research.');

  // ---------------------------------------------------------------- world
  doc.h1('World, Map, Camera & Controls');
  doc.h2('Spaces');
  doc.table(['Space', 'Contents', 'Opens'], [
    ['Home woodlot', 'Tree plots (12 to start), nursery, tool shed, gate buyer', 'L1'],
    ['Timber yard', 'Receiving pad, storage lanes by species and grade, loading bay', 'L1 (lanes L4)'],
    ['Workshop / factory campus', 'Machine pads, buffers, sawmill hall, kiln yard, assembly hall, finishing room, warehouse, dispatch dock', 'L5 onward'],
    ['Showroom and HQ', 'Showroom corner (L12), showroom (L14), headquarters and flagship (L16)', 'L12-L16'],
    ['Valley map', 'Villages, roads, bridge, market towns; trips play as icons on a stylised map', 'L2'],
    ['National map', 'Twelve cities, depots, rail siding, market share overlay', 'L15'],
  ], [2, 5.2, 1.4]);
  doc.h2('Villages and distances');
  doc.table(['Village', 'Opens', 'Km', 'Sells', 'Asking price', 'Stock / restock', 'Elder'], d.villages.villages.map((v) => [v.name, `L${v.unlock}`, fmt1(v.km), v.species.map((s) => d.species[s].name).join(', '), `${Math.round(v.price_factor * 100)}% of market`, `${v.stock} / ${v.refresh_per_min} per min`, v.elder]), [1.6, 0.6, 0.5, 2.1, 1.1, 1.3, 2], { caption: 'Village suppliers (data/villages.json).' });
  doc.h2('Camera');
  doc.bullets([
    'Fixed three-quarter view: pitch 50°, yaw 45°, perspective FOV 30° (reads like isometric, keeps depth cues).',
    'Three zoom stops (close 12 m, yard 30 m, campus 70 m) with smooth pinch/scroll between; never below the tree canopy.',
    'Pan bounded to owned land plus a 10 m margin; bounds grow with each land purchase.',
    'Event focus: new milestones, arrivals and blocked machines may move the camera only if the player has not touched it for 3 s, and never mid-drag.',
    'Valley and national maps are separate flat screens, not a camera move, so the main scene stays cheap.',
  ]);
  doc.h2('Controls');
  doc.table(['Action', 'Touch', 'Mouse', 'Keyboard', 'Gamepad (MAY)'], [
    ['Move owner', 'Tap ground / virtual stick', 'Click ground', 'WASD / arrows', 'Left stick'],
    ['Interact', 'Tap highlighted object', 'Click', 'E / Space', 'A'],
    ['Work (plant, water, harvest)', 'Tap object (job is queued)', 'Click', 'Tab to target, Enter', 'A'],
    ['Plant a whole row', '"Plant row" button', 'Button', 'Button', 'Button'],
    ['Pan camera', 'Two-finger drag', 'Right-drag / edge', 'Q / E rotate disabled; arrows with Shift', 'Right stick'],
    ['Zoom', 'Pinch', 'Wheel', '+ / -', 'Triggers'],
    ['Assign worker', 'Drag worker to job pad, or job card', 'Drag', 'Job card (Tab to cycle)', 'Job card'],
    ['Open panel', 'HUD buttons', 'HUD buttons', '1-9', 'Shoulder buttons'],
    ['Back / close', 'X or swipe down', 'Esc / right-click', 'Esc', 'B'],
  ], [1.7, 2.2, 1.7, 1.9, 1.3]);
  doc.p('Rules: tap targets at least 44 × 44 CSS px; no precision drags (pads snap within 1.5 tiles); work is tap-to-queue, so no action needs a sustained hold (Chapter 27). The owner works through the queue; a felled tree\'s logs are stacked before the next job.');

  // ---------------------------------------------------------------- forestry
  doc.h1('Trees & Sustainable Forestry');
  doc.p('Trees are the emotional and visual heart of the early game. They are renewable assets the player plans, not a resource pile.');
  doc.table(['Species', 'Opens', 'Seedling', 'Grows in', 'Yield', 'Bundle', 'Log price', 'Value x', 'Role'], d.trees.species.map((s) => [s.name, `L${s.unlock}`, `$${s.seedling_cost}`, `${s.growth_min} min`, `${s.yield} bundles`, `${s.bundle_kg} kg`, `$${s.price_per_kg.toFixed(3)}/kg`, `x${s.value_mult}`, s.role]), [1.1, 0.6, 0.8, 0.8, 0.8, 0.7, 0.9, 0.6, 2.4], { caption: 'Tree species (data/trees.json). "Value x" multiplies the value of everything made from that species.', size: 16 });
  doc.h2('Growth');
  doc.table(['Stage', 'From', 'Presentation'], d.trees.growth_stages.map((g) => [cap(g.stage), g.from_pct === null ? 'after harvest' : `${g.from_pct}%`, g.note]), [1.4, 1.2, 6]);
  doc.bullets([
    `Growth per second = 1 / (growth_min × 60) × season factor × (1 + ${e.watering_bonus} if watered this stage) × (1 + research bonus).`,
    `Season factors: ${Object.entries(e.season_growth_factor).map(([k, v]) => `${k} ${v}`).join(', ')}. A season lasts ${e.season_length_days} business days (${e.season_length_days * e.business_day_minutes} active minutes). Winter slows growth but never stops it.`,
    'Watering is a bonus, never a chore: an unwatered tree grows at the normal rate.',
    'Trees never die, sicken or lose progress. A mature tree may be left as scenery forever.',
  ]);
  doc.h2('Harvesting');
  doc.table(['Tool', 'Seconds per tree', 'Opens'], [
    ['Hand tool (owner)', e.harvest_seconds.hand_tool, 'L1'],
    ['Woodcutter with axe', e.harvest_seconds.woodcutter_axe, 'L2'],
    ['Chainsaw', e.harvest_seconds.chainsaw, 'L8 (upgrade)'],
    ['Compact harvester', e.harvest_seconds.compact_harvester, 'Research, L11+'],
  ], [3, 2, 2]);
  doc.h2('Stewardship score (0-100)');
  doc.p('A positive score, never a punishment meter. It rises with good practice and unlocks small bonuses.');
  doc.table(['Action', 'Change'], [
    ['Replant a stump within one business day', '+1'],
    ['Plant a row mixing two or more species', '+2'],
    ['Use offcuts for secondary products (research)', '+5 once'],
    ['Water-based finish (research)', '+5 once'],
    ['Tree Planting Day event', '+5'],
    ['Leave more than 80% of plots as stumps for two business days', '-1 per day (floor at current tier)'],
  ], [6, 2]);
  doc.table(['Score', 'Benefit'], [
    ['40', 'Seedlings 5% cheaper'],
    ['60', 'Highland Grove partner tier available (teak at fixed price)'],
    ['80', '"Green Seal" badge on the brand: furniture orders x1.05'],
    ['100', 'Golden sapling cosmetic and valley-wide blossom effect'],
  ], [2, 6]);

  // ---------------------------------------------------------------- trading
  doc.h1('Village Trading & Procurement');
  doc.p('The player is a timber trader before owning a factory. Villages are a second supply line with different prices, distances and personalities.');
  doc.h2('Price rule');
  doc.p('**Timber sells by weight.** A log bundle of each species has a fixed weight (poplar 100 kg: seven 19 cm logs, 1.2 m long, 0.22 m3 at 450 kg/m3) and a market price per kg. Buyers weigh every load on a scale and pay weight × price per kg. The Blender build checks that the modelled bundle really holds the weight the data says (within 10%).');
  doc.p(`**Buy price per bundle** = bundle kg × price per kg × village price factor × (1 - bulk discount) × (1 - trust discount). Bulk discount: ${e.bulk_discounts.map((b) => `${b.discount * 100}% from ${b.min_qty} bundles`).join(', ')}. Villages sell at 62-74% of market value; hauling and time eat the rest of the margin, so trading is a steady low-margin business and processing is where the money grows.`);
  doc.h2('Supplier trust');
  doc.table(['Tier', 'Trust from', 'Discount', 'Benefit'], e.trust_tiers.map((t) => [cap(t.id), t.min, `${t.discount * 100}%`, t.benefit]), [1.5, 1.2, 1.2, 4.5]);
  doc.bullets([
    'Trust +1 per purchase of at least 10 bundles, +3 for a daily mission, +5 at the Timber Fair; never decays.',
    'Stock shows on the supplier card: quantity, species, grade, price and the next restock time. Restock is predictable, never random.',
    'Negotiation is three buttons: **Asking price**, **Bulk price** (needs Known and a vehicle of 50+ capacity), **Standing order** (needs Trusted; a buyer automates it).',
  ]);

  // ---------------------------------------------------------------- logistics
  doc.h1('Vehicles, Routes & Deliveries');
  doc.table(['Vehicle', 'Opens', 'Price', 'Capacity', 'Speed km/min', '$ per km', 'Load min', 'Driver', 'Role'], d.vehicles.vehicles.map((v) => [v.name, `L${v.unlock}`, fmt(v.price), `${v.capacity} ${v.cargo === 'volume' ? 'volume' : 'bundles'}`, v.speed ?? 'yard', v.cost_per_km, v.load_min, v.needs_driver ? 'Yes' : 'No', v.role]), [1.5, 0.6, 0.8, 1, 0.8, 0.7, 0.7, 0.6, 2.2], { caption: 'Vehicles (data/vehicles.json). Capacities are game units, not real payloads.', size: 16 });
  doc.h2('Travel time');
  const gp = d.vehicle.small_pickup, gf = d.village.greenfield;
  doc.p(`**Round trip (min)** = 2 × km ÷ (speed × road multiplier) + load time. Example: small pickup to Greenfield = 2 × ${gf.km} ÷ (${gp.speed} × 1.15) + ${gp.load_min} = ${fmt1(tripMinutes(gp, gf.km, 1.15))} active minutes.`);
  doc.table(['Road upgrade', 'Opens', 'Cost', 'Speed x', 'Applies to'], d.vehicles.road_upgrades.map((r) => [r.name, `L${r.unlock}`, fmt(r.cost), `x${r.speed_mult}`, r.applies.map((a) => d.village[a]?.name || 'Market towns').join(', ')]), [2.4, 0.7, 1, 0.8, 3.6]);
  doc.h2('Condition and service');
  const vc = e.vehicle_condition;
  doc.bullets([
    `Condition falls ${vc.wear_per_trip * 100}% per round trip. Below ${vc.slow_below * 100}% the vehicle is ${vc.slow_penalty * 100}% slower. It never breaks down, never strands cargo and is never destroyed.`,
    `Service restores 100% and costs ${vc.service_cost_pct_of_price * 100}% of the vehicle price; a mechanic does it automatically. Running service cost is modelled as ${e.service_cost_per_trip_pct * 100}% of price per trip.`,
  ]);
  doc.h2('Route play by stage');
  doc.bullets([
    '**Early (L2-L4):** the owner leads the cart or taps a vehicle and a destination. One trip at a time.',
    '**Mid (L5-L10):** drivers run recurring routes (supplier → yard, yard → customer). Route cards show trip time, cost and load.',
    '**Late (L11-L16):** fleet manager combines drops; depots shorten national routes; the rail siding delivers bulk logs on a timetable.',
  ]);
  doc.h2('Delivery flow');
  doc.numbers([
    'Order accepted; destination pinned on the map.',
    'Goods reserved in the warehouse (automatic once a warehouse manager is hired).',
    'Vehicle assigned; loaders bring goods to the bay; load bar fills.',
    'Vehicle departs with sound and dust; the trip plays on the map.',
    'Arrival stamp at the customer; on-time or late shown honestly.',
    'Payment, reputation and customer relationship update with a short celebration.',
    'Vehicle returns or continues to the next queued drop.',
  ]);

  // ---------------------------------------------------------------- workforce
  doc.h1('Employees & Management');
  doc.p(`Employees are visible people with clear jobs. Wages are paid per business day (${e.business_day_minutes} active minutes). No hunger, fatigue, bathroom, injury or morale meters.`);
  doc.table(['Role', 'Opens', 'Wage / day', 'Hire fee', 'Job', 'Work rate'], d.employees.roles.map((r) => [r.name, `L${r.unlock}`, `$${r.wage}`, `$${r.hire_cost}`, r.job, r.work_rate]), [1.6, 0.6, 0.8, 0.8, 3.2, 2.2], { caption: 'Employee roles (data/employees.json).', size: 16 });
  doc.h2('Skills and training');
  doc.table(['Skill level', 'Role bonus', 'Training cost'], d.employees.skill_levels.map((s) => [s.level, `+${s.bonus * 100}%`, s.training_cost_x_wage ? `${s.training_cost_x_wage} × daily wage` : '-']), [2, 2, 3]);
  doc.h2('Work assignment rules');
  doc.numbers([
    'Each worker has a role and a home zone. Jobs appear as glowing pads; dragging a worker onto a pad assigns them.',
    'Idle workers pick the highest-priority open job in their zone: blocked machine output > order loading > machine input > restock > tidy.',
    'Reassignment is free and instant. Experimenting is never punished.',
    'Worker states: idle, walk, work, carry, inspect, repair, celebrate. Off-screen workers simulate without animation.',
    'Worker cap per level is shown on the staff card and grows each level (Chapter 16 lists the reference crew).',
  ]);
  doc.p('Ambient life: workers wave at the owner, chat in pairs during idle moments, cheer when a big order ships, and wear role-coloured uniforms so roles read at a glance.');

  // ---------------------------------------------------------------- factory
  doc.h1('Timber Yard, Processing & Factory');
  doc.table(['Machine', 'Opens', 'Price', 'Power $/min', 'Operator', 'Pad', 'Look'], d.machines.machines.map((m) => [m.name, `L${m.unlock}`, fmt(m.price), m.power, d.role[m.operator].name, m.footprint, m.look]), [1.7, 0.6, 0.8, 0.8, 1.5, 0.6, 3], { caption: 'Machines (data/machines.json).', size: 16 });
  doc.h2('Factory rules');
  doc.bullets([
    'Machines sit on pads on a 2 m grid. Vehicle lanes are 2 tiles wide, walkways 1 tile. Pads snap; illegal spots glow red with the reason.',
    'Each machine has an input rack and an output rack (6 units each; +1 per capacity upgrade). A full output rack stops the machine.',
    'Pad ring colour shows state: green working, amber starved (no input), red blocked (output full), grey no operator. The statistics panel names the line bottleneck.',
    'Conveyors (research) let adjacent machines share racks so no loader is needed between them.',
    'Power is charged only while a machine is working.',
    'Good layouts shorten walking and loading; a bad layout is slower, never broken.',
  ]);
  doc.h2('Upgrade tracks');
  doc.table(['Track', 'Levels', 'Effect per level', 'Cost (× machine price)'], d.machines.upgrade_tracks.map((t) => [cap(t.id), t.levels, t.effect, t.cost_x_price.join(' / ')]), [1.4, 0.8, 3.6, 2.4]);

  // ---------------------------------------------------------------- products
  doc.h1('Products, Recipes & Quality');
  const rows = d.products.products.map((p) => {
    const inputs = Object.entries(p.inputs).map(([k, q]) => `${q} ${d.product[k].name.toLowerCase()}`).join(' + ') || 'harvest or purchase';
    const alt = p.alt ? `\nalt: ${d.machine[p.alt.machine].name}, ${p.alt.out} out, ${p.alt.cycle_s} s` : '';
    return [p.name, cap(p.stage), `L${p.unlock}`, inputs, p.machine ? d.machine[p.machine].name + alt : '-', p.cycle_s ? `${p.cycle_s} s` : '-', p.out, `$${p.value}`, p.volume ?? (p.per_bundle ? `${p.per_bundle}/bundle` : '-')];
  });
  doc.table(['Product', 'Stage', 'Opens', 'Inputs (per craft)', 'Machine', 'Cycle', 'Out', 'Base value', 'Volume'], rows, [1.2, 0.9, 0.6, 2.1, 1.9, 0.6, 0.5, 0.8, 0.8], { caption: 'Recipes (data/products.json). Base value is for poplar, grade B, local customer.', size: 15 });
  doc.h2('Furniture sets');
  doc.table(['Set', 'Opens', 'Contents', 'Set bonus', 'Base value'], d.products.sets.map((s) => [s.name, `L${s.unlock}`, Object.entries(s.items).map(([k, q]) => `${q} ${d.product[k].name.toLowerCase()}`).join(', '), `+${s.set_bonus * 100}%`, `$${fmt(baseValue(d, s.id))}`]), [1.6, 0.7, 3.6, 1, 1.2]);
  doc.h2('Logs per product');
  const showcase = ['crate', 'pallet', 'planed_board', 'small_table', 'basic_chair', 'dining_table', 'cabinet', 'wardrobe'];
  doc.table(['Product', 'Logs per unit (band saw)', 'Base value', 'Value per log', 'Volume'], showcase.map((id) => {
    const n = needs(d, id, ['rough_board']);
    return [d.product[id].name, fmt1(n.log_bundle), `$${fmt(baseValue(d, id))}`, `$${fmt1(baseValue(d, id) / n.log_bundle)}`, volumeOf(d, id) || '-'];
  }), [2, 2, 1.5, 1.5, 1]);
  doc.p('A raw log is worth $6; the same log as a table is worth about $70 before species, grade, tier and finish multipliers. That ladder is the long-term reason to build the factory.');
  doc.h2('Quality grades');
  doc.table(['Grade', 'Value x', 'How it is reached'], [
    ['C', `x${e.grade_multipliers.C}`, 'Mixed or wet stock, no inspector. An inspector re-works C to B before dispatch.'],
    ['B', `x${e.grade_multipliers.B}`, 'Standard. All undried boards are at most B.'],
    ['A', `x${e.grade_multipliers.A}`, 'Kiln-dried timber plus precision upgrades; a drying technician adds a 20% chance of +1 step.'],
    ['A+ (Masterwork)', `x${e.grade_multipliers['A+']}`, 'Hardwood, dried, machine-sanded, precision 3 and an inspector. Counts for the Craftsmanship Challenge.'],
  ], [1.4, 1, 6.2]);
  doc.h2('Finishing and packing');
  doc.table(['Step', 'Opens', 'Effect'], d.products.finishing.map((f) => [cap(f.id.replace('_', ' ')), `L${f.unlock}`, f.effect]), [2, 1, 5.6]);
}

export function partB2(doc, d) {
  const e = d.economy;
  // ---------------------------------------------------------------- economy
  doc.h1('Economy & Formulas');
  doc.h2('Sources and sinks');
  doc.table(['Sources (money in)', 'Sinks (money out)'], [
    ['Gate sales of logs (local, grade B)', 'Seedlings'],
    ['Delivered orders (premium and distance bonus)', 'Village purchases'],
    ['Recurring contracts', 'Wages (per business day)'],
    ['Event rewards and daily missions', 'Vehicle running cost and service'],
    ['Offline earnings (capped)', 'Machine power, packaging, finishing material, drawer hardware'],
    ['', 'Purchases: land, buildings, machines, vehicles, roads, research, upgrades, cosmetics'],
  ], [1, 1]);
  doc.h2('Core constants');
  doc.kv([
    ['Starting cash / reputation', `$${e.starting_cash} / ${e.starting_reputation}`],
    ['Business day', `${e.business_day_minutes} active minutes`],
    ['Grade multipliers', Object.entries(e.grade_multipliers).map(([k, v]) => `${k} x${v}`).join(', ')],
    ['Customer tiers', Object.entries(e.customer_tiers).map(([k, v]) => `${cap(k)} x${v.mult} (L${v.unlock}+)`).join(', ')],
    ['Delivered-order premium', `x${e.delivered_order_premium}`],
    ['Distance bonus', `+${e.distance_bonus_per_km * 100}% per km, capped at x${e.distance_bonus_cap}`],
    ['Rush orders', `x${e.rush_multiplier}`],
    ['Finishing', 'x1.25 value; material cost 5% of value'],
    ['Packaging / drawer hardware', `$${e.packaging_cost_per_volume} per volume unit / $${e.hardware_cost_per_drawer_kit} per drawer kit`],
    ['Offline progress', `From L${e.offline.unlock_level}; ${e.offline.efficiency * 100}% of online net rate; capped at ${e.offline.cap_minutes} minutes`],
    ['Emergency loan', `If cash < $${e.emergency_loan.trigger_cash_below} and nothing to sell: Ustad Karim lends $${e.emergency_loan.amount}, repaid at ${e.emergency_loan.repay_pct_of_sales * 100}% of sales, no interest`],
  ]);
  doc.h2('Formulas');
  doc.code([
    'order_payout = base_value(product) x qty',
    '             x species.value_mult x grade_mult x tier_mult',
    '             x (rush ? 1.35 : 1) x (delivered ? 1.15 x distance_bonus(km) : 1)',
    '             x (finished ? 1.25 : 1)',
    'distance_bonus(km) = min(1.4, 1 + 0.004 x km)',
    'buy_price(bundle) = 6 x species.value_mult x village.price_factor',
    '                  x (1 - bulk_discount(qty)) x (1 - trust_discount(tier))',
    'trip_minutes = 2 x km / (vehicle.speed x road_mult) + vehicle.load_min',
    'machine_units_per_min = 60 / cycle_s x out x (1 + 0.15 x speed_level)',
    'growth_per_sec = 1 / (growth_min x 60) x season x (1 + 0.25 x watered)',
    'wage_per_min = wage_per_day / 5',
  ]);
  doc.p('These are implemented once, in src/sim/model.mjs, and imported by the simulator, the bible builder and (later) the game.');
  doc.h2('Inflation control');
  doc.bullets([
    'Each level\'s new purchases cost 40-70% of what the reference player earns in that level (Chapter 18), so cash never piles up unused.',
    'Order sizes and values scale with the player\'s capacity (order generator below), not with their bank balance.',
    'Late-game sinks are aspirational, not mandatory: HQ, flagship showroom, cosmetics, Legacy.',
    'Numbers display compactly (1.2K, 3.4M) so late-game values stay readable.',
  ]);

  // ---------------------------------------------------------------- orders
  doc.h1('Orders, Contracts & Reputation');
  doc.table(['Order type', 'Opens', 'Example', 'Deadline', 'Purpose'], [
    ['Gate sale', 'L1', 'Buyer collects 10 log bundles', 'None', 'Always-available cash'],
    ['Village shop order', 'L3', '30 log bundles delivered', '2 days', 'First deliveries'],
    ['Builder contract', 'L6', '200 boards in two drops', '3 days', 'Volume planning'],
    ['Recurring contract', 'L7', '40 pallets every day for 5 days', 'Daily', 'Production planning'],
    ['Quality order', 'L9', '120 A-grade dried boards', '3 days', 'Teaches grades'],
    ['Component contract', 'L11', '100 hardwood panels', '3 days', 'Component lines'],
    ['Furniture order', 'L12', '4 tables + 8 chairs', '2 days', 'Manufacturing'],
    ['Rush order', 'L6', 'Any; x1.35 pay', 'Half normal', 'Optional challenge'],
    ['Commercial account', 'L13', 'Hotel: 30 cabinets, finished', '4 days', 'Premium production'],
    ['National chain', 'L14', 'Four categories, three cities', '5 days', 'Endgame mastery'],
  ], [1.7, 0.6, 2.8, 1, 2]);
  doc.h2('Order generator');
  doc.numbers([
    'The board has 3 slots (+1 sales manager, +1 Key Accounts research). A new order arrives each business day per empty slot.',
    'Orders are drawn only from products the player can make now. 70% fit current capacity; 30% stretch it by 25-50%.',
    'Deadline = estimated production time × 2.5 + travel time (rush: × 1.25). Estimates use the same formulas as the balance model.',
    'Declining an order is free. An accepted order can be cancelled for a small reputation cost, never money.',
    'Late orders still pay in full; they cost reputation only. Nothing fails because the game was closed.',
  ]);
  doc.h2('Reputation (0-100)');
  const r = e.reputation;
  doc.p(`On time: +${r.on_time_base} plus +${r.per_size_step} per ${r.size_step_units} units ordered; masterwork bonus +${r.masterwork_bonus}. Late: ${r.late_per_day} per business day late (at most ${r.late_cap}). Cancelled: ${r.cancel}.`);
  doc.table(['Score', 'Name', 'Unlocks'], r.tiers.map((t, i) => [`${t.min}+`, t.name, ['Gate and village orders', 'Builder and recurring contracts', 'Regional retailers, quality orders', 'Commercial and national accounts', 'Household Name: billboards, best contracts, L16 goal'][i]]), [1, 2, 5]);
}
