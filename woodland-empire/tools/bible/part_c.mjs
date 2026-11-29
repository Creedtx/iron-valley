// Part C: progression and content.
import { fmt, fmt1, cap, COLORS } from './lib.mjs';
import { capexCost } from '../../src/sim/model.mjs';

const listUnlocks = (d, u) => {
  const out = [];
  const nm = { trees: (i) => d.species[i].name, villages: (i) => d.village[i].name, vehicles: (i) => d.vehicle[i].name, employees: (i) => d.role[i].name, machines: (i) => d.machine[i].name, products: (i) => d.product[i].name, roads: (i) => d.road[i].name };
  for (const [k, ids] of Object.entries(u)) {
    if (k === 'systems') continue;
    out.push(`${cap(k)}: ${ids.map(nm[k]).join(', ')}`);
  }
  if (u.systems) out.push(`Systems: ${u.systems.join(', ')}`);
  return out.join('\n');
};

export function partC(doc, d, bal, figDir) {
  doc.part('Part C', 'Progression & Content', 'Sixteen levels, the first ten minutes, the balance proof and everything after the campaign.');

  // ---------------------------------------------------------------- levels
  doc.h1('The Sixteen-Level Campaign');
  doc.p('Each level teaches one primary business idea, adds a limited set of supporting features and ends with a visible transformation. A level is complete when every milestone is done and the level\'s **net profit target** is reached. Net profit counts only what is earned during that level, after running costs; spending on the level\'s required purchases is the player\'s choice of timing.');
  doc.table(['Act', 'Levels', 'Player identity', 'Visual scale'], d.levels.acts.map((a) => [`${a.act} - ${a.name}`, `${a.levels[0]}-${a.levels[1]}`, a.identity, a.scale]), [1.8, 0.8, 2.6, 3.6]);
  doc.table(['Lvl', 'Name', 'Lesson', 'Main product', 'Target', 'Window', 'Model ref.'], d.levels.levels.map((L, i) => [L.level, L.name, L.core_lesson, bal[i].product, `${fmt(L.target_net)} C`, `${L.design_minutes[0]}-${L.design_minutes[1]} min`, `${fmt1(bal[i].times.reference)} min`]), [0.5, 2, 2.3, 1.3, 1.1, 1, 1], { caption: 'Campaign overview. "Model ref." is the balance model\'s completion time for a reference player.' });
  doc.h2('Level template');
  doc.numbers([
    'Opening scene (15-30 s, skippable): a character brings the opportunity.',
    'Guided objective: one clear first action, pointed at in the world.',
    'Production milestone: make or buy the required goods.',
    'Business milestone: complete an order or supplier deal.',
    'Expansion milestone: buy, build, hire or upgrade something visible.',
    'Final challenge: the level\'s net profit target.',
    'Completion: transformation scene, mentor line, next region revealed, a summary card (earned, built, hired, delivered).',
  ]);
  for (const [i, L] of d.levels.levels.entries()) {
    const r = bal[i];
    const ref = L.reference;
    const crew = Object.entries(ref.workers || {}).map(([k, v]) => `${v} ${d.role[k].name.toLowerCase()}`).join(', ') || 'Owner only';
    const capex = L.capex.map((c) => `${c.label || ((c.count || 1) > 1 ? `${c.count} × ` : '') + (d.machine[c.id]?.name || d.vehicle[c.id]?.name || d.role[c.id]?.name || d.road[c.id]?.name)} (${fmt(capexCostSafe(d, c))} C)`).join('; ');
    doc.h2(`Level ${L.level} - ${L.name}`);
    doc.p(`__${L.story}__`, { keepNext: true });
    doc.kv([
      ['Core lesson', L.core_lesson],
      ['Milestones', L.milestones.map((m, j) => `${j + 1}. ${m}`).join('\n')],
      ['Unlocks', listUnlocks(d, L.unlocks)],
      ['Required purchases', `${capex}\nTotal ${fmt(r.capex)} C`],
      ['Reference crew', crew],
      ['Model result', `Sells ${r.product.toLowerCase()} · ${fmt1(r.supply)} log bundles/min in · bottleneck: ${r.bottleneck} · revenue ${fmt(r.revenue)} C/min · net ${fmt(r.net)} C/min\nCompletion: casual ${fmt1(r.times.casual)} · reference ${fmt1(r.times.reference)} · optimiser ${fmt1(r.times.optimiser)} min (window ${L.design_minutes[0]}-${L.design_minutes[1]})`],
      ['Mentor line', `"${L.mentor_line}"`],
    ], [1.3, 5]);
  }

  // ---------------------------------------------------------------- FTUE
  doc.h1('First-Time User Experience (First 10 Minutes)');
  doc.p('The first ten minutes decide whether a YouTube viewer becomes a player. The script below is a MUST for the vertical slice. Every step is shown in the world with a pointer; text is one line.');
  doc.table(['Time', 'Beat', 'Player action', 'Success signal'], [
    ['0:00', 'Loading screen: Badshah the donkey chewing; tip line', 'None (first frame under 3 s)', 'Progress bar moves'],
    ['0:05', 'Camera drifts over Sabz Vadi to an overgrown plot', 'Tap to skip', 'Ustad Karim waves'],
    ['0:05', '"Let\'s clear this and plant." Pointer and gold ring on an empty plot', 'Tap the plot (10 C)', 'Owner walks over; seedling pops in with soil puff'],
    ['0:20', '"Plant row" button pulses after 2 plants', 'Tap Plant row (queues every empty plot in the row)', '12 seedlings planted'],
    ['0:55', 'Water a young tree (optional)', 'Tap watering can', 'Sparkle, growth ring speeds up'],
    ['1:10', 'Grandmother\'s old poplar glows gold', 'Tap the tree', 'Owner chops (8 s), tree falls softly, 4 bundles drop; owner stacks them (2 per trip by hand)'],
    ['1:20', 'Gate buyer Bilal arrives', 'Tap logs, tap buyer', 'First sale, coins fly to HUD (first reward under 90 s)'],
    ['1:40', 'Objective card introduced; shows next goal', 'Tap the card', 'Card expands with "show me"'],
    ['2:00-4:00', 'Trees mature; player harvests and sells freely', 'Harvest, sell', 'Cash passes 150 C'],
    ['4:00', 'Shop button pulses once 12 trees are planted and cash ≥ 40 C', 'Buy trolley', 'Trolley follows the owner; a whole tree (5 bundles capacity) in one trip'],
    ['5:00', 'Second tree row offered', 'Buy, plant 6 more', 'Plot visibly larger'],
    ['6:00-9:00', 'Free play towards the 550 C target; mentor tips only if idle 20 s', 'Plant, harvest, sell', 'Target bar fills'],
    ['~10:00', 'Save prompt hidden; autosave toast "Saved"', 'None', 'Player can leave with progress kept'],
  ], [0.8, 3.2, 2.4, 2.6]);
  doc.bullets([
    'No modal popup before the first harvest. No account, no permissions, no settings screen.',
    'Audio starts only after the first tap (browser rule) and respects YouTube\'s mute state.',
    'If the player does nothing for 8 s, the pointer pulses; for 20 s, Ustad Karim repeats the step in one line.',
  ]);

  // ---------------------------------------------------------------- balance
  doc.h1('Balance Model & Pacing Proof');
  doc.p('v1.0 left every number as an untested variable. v2.0 fits them with a transparent **steady-state capacity model** (src/sim/model.mjs, run by tools/simulate.mjs) so every level is provably inside its time window before a single playtest.');
  doc.h2('Method');
  doc.numbers([
    'For each level, a **reference build** describes what a typical player owns mid-level: tree slots, harvest crew, supplier routes, machines, delivery fleet, staff.',
    'Supply = own trees (slots ÷ growth time × yield, limited by harvest speed) + village routes (vehicle capacity ÷ trip time, limited by village restock).',
    'Throughput = the smallest of: log supply ÷ logs per unit, each machine type\'s capacity (machine-seconds per unit, shared across recipes), finishing capacity and delivery capacity. The smallest is the **bottleneck**.',
    'Revenue = units × base value × species × grade × tier × finish × delivery premium; unprocessed logs are sold at the gate.',
    'Costs = materials + vehicle running and service + wages + power + packaging, hardware and finish.',
    'Time = setup minutes + (target + required purchases) ÷ net per minute, for three profiles: casual (70% efficiency, 1.3× setup), reference (100%), optimiser (125%, 0.8× setup).',
    'Pass rule: reference inside the window; casual under 1.4 × the window maximum; optimiser at least 12 minutes; net per minute positive.',
  ]);
  doc.figure(`${figDir}/net_per_minute.png`, 'Net profit per active minute rises smoothly through the campaign (log scale).');
  doc.figure(`${figDir}/level_minutes.png`, 'Every level lands inside its design window for the reference player. Values are listed in the table below.');
  doc.table(['Lvl', 'Logs in /min', 'Units /min', 'Bottleneck', 'Revenue /min', 'Net /min', 'Capex', 'Target', 'Casual', 'Ref.', 'Optim.', 'Status'], bal.map((r) => [r.level, fmt1(r.supply), fmt1(r.units), r.bottleneck, fmt(r.revenue), fmt(r.net), fmt(r.capex), fmt(r.target), fmt1(r.times.casual), fmt1(r.times.reference), fmt1(r.times.optimiser), r.issues.length ? 'FAIL' : 'PASS']), [0.4, 0.7, 0.6, 2, 0.8, 0.7, 0.8, 0.8, 0.6, 0.5, 0.6, 0.6], { caption: 'Balance model output (reports/balance.json). Times in active minutes.', size: 15 });
  doc.h2('Reading the results');
  doc.bullets([
    `The reference campaign is ${fmt(bal.reduce((a, r) => a + r.times.reference, 0))} active minutes; a casual player needs about ${fmt(bal.reduce((a, r) => a + r.times.casual, 0))}.`,
    'Casual players run 27-41 minutes per level, above the 20-30 minute brief. Assist features close the gap without changing the economy: suggested next action, auto-dispatch for idle vehicles from L4, and "fix bottleneck" hints from L5. Playtests MUST measure this.',
    'Bottlenecks move through the campaign by design: log supply (L1-L4), saw bench (L5), delivery (L6, L8), machines (L7-L12), delivery fleet (L13-L16). Each is a lesson.',
    'Required purchases take 40-70% of a level\'s earnings, which keeps cash flowing into visible growth.',
  ]);
  doc.h2('Known limits of the model');
  doc.bullets([
    'Steady state only: it does not simulate the ramp inside a level. setup_min absorbs the ramp and is a guess to be measured.',
    'One main product per level; real players mix products. The order generator keeps mixes close to the reference.',
    'Player attention (walking, tapping) is folded into the efficiency profiles.',
    '**Level 1 calibration (v2.1):** the real simulation with a bot player took 31.5 minutes where the model said 19.7, because the owner walks, plants and stacks between harvests. Hand harvest was cut from 15 s to 8 s, logs are stacked before the next job, and the model now adds a measured 10 s of owner overhead per tree. The attentive bot finishes in 16-17.5 minutes, matching the model\'s optimiser profile (16.1). The same bot-calibration loop applies to every level as it is built.',
  ]);
  doc.h2('Playtest validation plan');
  doc.table(['Round', 'When', 'Players', 'Question', 'Pass'], [
    ['Paper / spreadsheet', 'Pre-production', 'Design team', 'Do the formulas match intent?', 'Model passes; designers agree'],
    ['Prototype L1', 'Week 4', '8 external', 'Is the first loop satisfying?', '7/8 finish L1; median 18-24 min'],
    ['Vertical slice L1-3', 'Week 10', '15 external', 'Trading and delivery understood?', 'Median inside window; FTUE completion ≥ 80%'],
    ['Alpha L1-8', 'Week 20', '30 external', 'Factory chain readable?', 'Median inside window; ≤ 2 stall points'],
    ['Beta L1-16', 'Week 30', '100+ (closed)', 'Full pacing and retention', 'All levels inside window ± 3 min (median)'],
  ], [1.6, 1.2, 1.2, 2.4, 2.4]);

  // ---------------------------------------------------------------- endgame
  doc.h1('Endgame: Empire Mode & Legacy');
  doc.p('Finishing Level 16 opens **Empire Mode**, an endless layer that keeps every system relevant.');
  doc.table(['Feature', 'Description', 'Why it matters'], [
    ['National market', 'Twelve cities each with demand for 4-6 furniture categories; the player\'s share grows with deliveries and quality', 'A long-term goal with a clear map'],
    ['New regions', 'Coastal Plains (bamboo and mango wood, river barges) and Northern Highlands (pine and cedar, snow roads) as second and third sites, each a compressed 4-level arc', 'Fresh puzzles with known systems'],
    ['General managers', 'Each site can run under a GM at 90% of best play while the owner works elsewhere', 'Multi-site management without micromanagement'],
    ['Empire contracts', 'Rotating weekly contracts that span sites and cities', 'Reason to return weekly'],
    ['Legacy (optional)', 'Hand a mature site to "the next generation": the site resets to Level 9 with Heritage Seeds (permanent +5% growth, +5% value per Legacy, max 5) and a plaque in the HQ', 'Prestige loop for optimisers; never required'],
    ['Steelbark', 'Accept the merger (cosmetic HQ wing, shared contracts) or stay independent (rival bids continue)', 'Story choice with no wrong answer'],
  ], [1.6, 4.6, 2.4]);

  // ---------------------------------------------------------------- live
  doc.h1('Missions, Events & Seasons');
  doc.h2('Daily missions');
  doc.p('Three missions per real day, chosen from the pool below with quantities by act. Missions never expire mid-progress and never punish a missed day.');
  doc.table(['Mission', 'Act I', 'Act II', 'Act III', 'Act IV', 'Reward'], d.events.daily_missions.map((m) => [m.text.replace('{n}', 'N'), ...m.n_by_act.map((n) => (n ? fmt(n) : '-')), m.reward]), [3, 0.8, 0.8, 0.8, 0.8, 2.4]);
  doc.h2('Events');
  doc.table(['Event', 'Opens', 'Season', 'Days', 'Effect', 'Reward'], d.events.events.map((e) => [e.name, `L${e.unlock}`, cap(e.season), e.duration, e.effect, e.reward]), [1.8, 0.6, 0.8, 0.5, 3, 2.2]);
  doc.h2('Seasons');
  doc.bullets([
    'Spring: blossom, planting visuals, growth x1.10; Blossom Festival (L15+).',
    'Summer: bright canopy, village markets, open days.',
    'Autumn: warm foliage, Timber Fair, Retail Week.',
    'Winter: morning mist, warm factory lights, growth x0.85; all production continues.',
  ]);
  doc.h2('Welcome-back report');
  doc.p('From Level 7, returning players see one card: time away (capped), goods produced, orders completed, cash earned, supplier deliveries, and the one most useful next action. Offline income is 25% of the online rate for up to 120 minutes and is always shown before it is added.');
  doc.h2('Live calendar (first 12 weeks after launch)');
  doc.table(['Week', 'Beat'], [
    ['1-2', 'Launch: Tree Planting Day (community goal across all players)'],
    ['3-4', 'Timber Fair; first Craftsmanship Challenge'],
    ['5-6', 'Furniture Expo; new showroom theme'],
    ['7-8', 'Steelbark Bid-Off weekend; truck livery pack'],
    ['9-10', 'Retail Week; Empire contract season 1'],
    ['11-12', 'Blossom Festival; Coastal Plains region teaser'],
  ], [1, 7]);

  // ---------------------------------------------------------------- research
  doc.h1('Research, Upgrades & Customisation');
  doc.p('The research desk opens at Level 10. Each project shows a physical prototype at the desk or in the factory, and unlocks something the player can see or use - never an abstract percentage alone.');
  doc.table(['Project', 'Track', 'Opens', 'Cost', 'Time', 'Requires', 'Effect'], d.research.projects.map((p) => [p.name, p.track, `L${p.unlock}`, fmt(p.cost), `${p.time_min} min`, p.requires.map((r) => d.research.projects.find((x) => x.id === r).name).join(', ') || '-', p.effect]), [1.7, 1, 0.6, 0.8, 0.6, 1.4, 2.8], { caption: 'Research projects (data/research.json).', size: 16 });
  doc.h2('Customisation');
  doc.bullets([
    'Owner look (body, skin tone, hair, outfit, hat) and name; no gendered labels.',
    'Brand studio (L14): logo from shapes and initials, two brand colours, slogan from a curated list.',
    'Liveries for carts, pickups and trucks; uniforms and hard hats; factory roof, wall and sign colours.',
    'Showroom themes (Rustic, Modern, Blossom, Heritage) and trophy plaques.',
    'Garden decorations and ornamental tree varieties.',
    'All customisation is cosmetic and earned in play.',
  ]);

  // ---------------------------------------------------------------- achievements
  doc.h1('Achievements & Collections');
  doc.table(['Achievement', 'Condition', 'Tiers'], [
    ['Green Thumb', 'Plant trees', '50 / 500 / 5,000'],
    ['Lumberjack', 'Harvest trees', '25 / 250 / 2,500'],
    ['Good Neighbour', 'Reach Partner with villages', '1 / 3 / 6'],
    ['Badshah\'s Friend', 'Donkey cart trips', '10 / 50 / 200'],
    ['Road Builder', 'Build every road upgrade', '1 / 3 / 5'],
    ['Crate Expectations', 'Make crates', '50 / 500 / 5,000'],
    ['Board Meeting', 'Cut rough boards', '1K / 10K / 100K'],
    ['Patience', 'Dry boards in kilns', '500 / 5K / 50K'],
    ['First Chair', 'Assemble a chair', '1'],
    ['Masterwork', 'Make A+ items', '1 / 25 / 250'],
    ['On the Dot', 'On-time deliveries in a row', '10 / 50 / 200'],
    ['Household Name', 'Reputation 90', '1'],
    ['Steward', 'Stewardship score', '40 / 60 / 80 / 100'],
    ['Full House', 'Hire every role', '1'],
    ['Set Designer', 'Deliver every furniture set', '3'],
    ['Empire', 'Market share in all 12 cities', '10% / 25% / 50%'],
    ['Heritage', 'Complete a Legacy', '1 / 3 / 5'],
  ], [2.2, 4, 2.4]);
  doc.p('Collections: the **Showroom Gallery** keeps one of every product ever made (with species and grade); the **Machine Hall** shows each machine type with its first-built date; the **Valley Album** saves a snapshot at each level completion.');
}

function capexCostSafe(d, c) { try { return capexCost(d, c); } catch { return 0; } }
