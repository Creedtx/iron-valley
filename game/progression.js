// Iron Valley progression: everything that grows with the company level, as data.
// The strategy doc's ladder (16 levels in four acts) lives here so every system reads one table:
// who you may hire, how far workers can train, how many steps each upgrade and piece of equipment has,
// how big and well paid the orders are, and what the washrooms must cope with.
// Levels 1 to 5 are playable; the rows for 6 to 16 are the plan the next builds fill in.

// ---------------------------------------------------------------- the ladder (strategy doc, "Levels")
export const LEVEL_TABLE = [
  null,
  // Bible v2.0 6.1 and 6.2: dates, target minutes and cash goals (VERIFY in the simulator, within 20%)
  { n:1,  act:'I',   title:'Inherited Workshop',      system:'Assign a worker; the first order',        product:'Wooden crates',            goal:3500,      minutes:30, days:3 },   // Bible $4,000 (VERIFY; 0.55)
  { n:2,  act:'I',   title:'Reopened Factory',        system:'Loaders, the lorry, the power limit',     product:'Steel pipes',              goal:10000,     minutes:30, days:3 },
  { n:3,  act:'I',   title:'Local Manufacturer',      system:'Issues and repairs; supplies; mains',     product:'Basic tools',              goal:35000,     minutes:40, days:4 },
  { n:4,  act:'I',   title:'Growing Enterprise',      system:'Supervisor zone; forklift',               product:'Second crate line',        goal:55000,     minutes:40, days:4 },
  { n:5,  act:'II',  title:'Regional Manufacturer',   system:'Pay day, weekly accounts, loans',         product:'Second pipe mill, dock 2', goal:120000,    minutes:50, days:5 },
  { n:6,  act:'II',  title:'Industrial Company',      system:'The clerk; tier 2; machine service',      product:'Tier 2 refits',            goal:250000,    minutes:40, days:4 },
  { n:7,  act:'II',  title:'Major Manufacturer',      system:'The order board',                         product:'Second supervisor zone',   goal:400000,    minutes:50, days:5 },   // Bible $600,000 (VERIFY; 0.55)
  { n:8,  act:'II',  title:'Steel Works',             system:'Rail supplies; storage limits; build zones', product:'Steel beams',           goal:1.4e6,     minutes:50, days:5 },   // Bible $1.5M (VERIFY; 0.55)
  { n:9,  act:'III', title:'Assembly Plant',          system:'Two-step recipes; conveyors',             product:'Valves',                   goal:3.5e6,     minutes:50, days:5 },
  { n:10, act:'III', title:'Night Shift',             system:'Shifts and the night shift',              product:'Tier 3 refits',            goal:8e6,       minutes:55, days:5 },
  { n:11, act:'III', title:'Quality Lab',             system:'Quality grades; premium orders',          product:'Precision parts',          goal:18e6,      minutes:50, days:5 },
  { n:12, act:'III', title:'Export Depot',            system:'Export by train; dispatch',               product:'Export containers',        goal:45e6,      minutes:50, days:5 },
  { n:13, act:'IV',  title:'Second Plant: Heavy Works', system:'A second site under a manager; defence clearance', product:'Engines, Abel bulldozer, Dunmore lorry', goal:110e6, minutes:60, days:6 },
  { n:14, act:'IV',  title:'Automated Line',          system:'Robots replace operators on one line',    product:'Armour plate, Tarn carrier', goal:260e6,   minutes:60, days:6 },
  { n:15, act:'IV',  title:'Industrial Group',        system:'Research office and paths',               product:'Big Tom crane, Ironhill tank', goal:600e6, minutes:60, days:6 },
  { n:16, act:'IV',  title:'Iron Valley Corporation', system:'Aircraft works; endless contracts',       product:'Wend, Mallory, Ashcombe, Founder', goal:null, minutes:null, days:null },
];
export const LAST_LEVEL = 16;
export const levelRow = n => LEVEL_TABLE[Math.max(1, Math.min(LAST_LEVEL, n))];

// ---------------------------------------------------------------- crew: hiring caps per level (index = level)
// one operator per machine; more loaders as the site grows; trades double up as plant gets bigger.
// Level Bible: the owner starts alone; mechanics (and electricians, for power cuts) join at level 3 with
// issues and repairs, supervisors at level 4 with the supervisor zone.
// Bible v2.0 12.2, the staffing matrix: the most posts of each role at each level (index = level). The total is the
// worker cap. Gus, robot cells and the contracted pilot never count. Electricians and cleaners are not in the game (12.1).
export const ROLE_CAPS = {
  operator:    [0, 1, 2, 3, 4, 5, 5, 6, 8, 9, 14, 16, 17, 25, 26, 30, 36],
  loader:      [0, 1, 2, 2, 3, 4, 4, 5, 5, 6, 8, 8, 9, 12, 12, 14, 16],
  helper:      [0, 0, 1, 2, 3, 4, 4, 5, 5, 6, 8, 8, 8, 10, 10, 10, 10],
  mechanic:    [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 6, 6, 8, 10],
  supervisor:  [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5, 6],
  forklift:    [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 6, 6, 8, 10],
  clerk:       [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 3],
  foreman:     [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 3],
  dispatcher:  [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 3],
  manager:     [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 3],
  guard:       [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 3, 4],
  driver:      [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 3],
  technician:  [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 6, 8],
  engineer:    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 6],
  electrician: Array(17).fill(0),
  cleaner:     Array(17).fill(0),
};
export const workerCap = level => Object.values(ROLE_CAPS).reduce((a, r) => a + (r[Math.max(1, Math.min(16, level))] || 0), 0);
export const roleCap = (role, level) => (ROLE_CAPS[role] || [])[Math.max(1, Math.min(LAST_LEVEL, level))] ?? 1;
// first hire is free for the starting crew; after that each hire costs more, and wages rise with the level
export const hirePrice = (role, have, level) => {
  const base = { operator:220, loader:150, helper:120, mechanic:180, supervisor:240, forklift:160, clerk:260, foreman:400, dispatcher:350, manager:900, guard:200, driver:300, engineer:700, electrician:160, cleaner:110 }[role] ?? 200;   // v2.0 12.1
  if (have === 0 && (role === 'operator' || role === 'loader')) return 0;
  return Math.round(base * Math.pow(1.35, Math.max(0, have - 1)) * Math.pow(1.25, level - 1) / 10) * 10;
};

// ---------------------------------------------------------------- crew: worker levels
// how far a worker can train is set by the company: level 1 caps at 5, every level adds 2, up to 25
export const workerLvCap = level => Math.min(25, 3 + 2 * level);
const XP0 = [0, 60, 150, 300, 520], TC0 = [0, 60, 140, 300, 600];
export const xpNext = lv => lv < XP0.length ? XP0[lv] : Math.round(XP0[4] * Math.pow(1.45, lv - 4));
export const trainCost = lv => lv < TC0.length ? TC0[lv] : Math.round(TC0[4] * Math.pow(1.6, lv - 4) / 10) * 10;
// speed from training: +15% a level up to level 5, then +7% a level (so late workers do not run away)
export const lvBonus = lv => .15 * Math.min(lv - 1, 4) + .07 * Math.max(0, lv - 5);

// ---------------------------------------------------------------- upgrades and equipment
// Every upgrade is one data row. 'tiers' says how many steps it has at each level: [level, steps added].
// Prices: the hand-set first steps, then each further step costs 'growth' times the one before.
// Effect kinds (strategy doc): speed, batch, capacity, breakdown, repair, carry, zone, power, fuel, focus, facility.
export const UPGRADES = [
  // machines
  { id:'saw',   lv:1, group:'Machines',  kind:'speed',     name:'Crate machine speed', per:'makes crates 20% faster',                     cost:[100, 250, 500], growth:1.9, icon:'saw',    tiers:[[1, 3], [3, 2], [6, 2], [10, 2], [13, 2], [16, 99]], endless:20e6, more:'5% faster' },
  { id:'pipe',  lv:2, group:'Machines',  kind:'speed',     name:'Pipe mill speed',   per:'forms pipes 20% faster',              cost:[250, 550, 1000], growth:1.9, icon:'gear',  tiers:[[2, 3], [5, 2], [6, 2], [9, 2], [13, 2]] },
  { id:'batch', lv:2, group:'Machines',  kind:'batch',     name:'Crate batch',       per:'one plank in four gives a second crate', cost:[300, 600, 1100], growth:1.8, icon:'boxes', tiers:[[2, 3], [6, 1], [12, 1]] },
  { id:'press', lv:3, group:'Machines',  kind:'speed',     name:'Tool press speed',  per:'stamps tools 20% faster',             cost:[400, 850, 1500], growth:1.9, icon:'gear',  tiers:[[3, 3], [6, 2], [9, 2], [13, 2]] },
  { id:'autofeed',lv:4, group:'Machines', kind:'speed',    name:'Auto-feed',         per:'one helper keeps two neighbouring machines fed (crate machine and pipe mill), and the machines run 5% faster', cost:[400, 800, 1600], growth:1.9, icon:'gear', tiers:[[4, 3], [8, 2], [12, 2]] },
  { id:'sturdy',lv:3, group:'Machines',  kind:'breakdown', name:'Sturdier parts',    per:'jams and worn parts 15%, 30%, then 50% rarer', cost:[350, 750, 1400], growth:1.9, icon:'wrench', tiers:[[3, 3], [7, 2], [11, 2]] },
  // power
  { id:'gen',   lv:1, group:'Power',     kind:'breakdown', name:'Generator tune-up', per:'the old generator stalls less: every 60 s, 90 s, then never',        cost:[80, 200, 400], growth:1.8, icon:'gear',    tiers:[[1, 3], [3, 2], [8, 2]] },
  { id:'surge', lv:1, group:'Power',     kind:'breakdown', name:'Surge protection',  per:'power cuts 20%, 35%, then 50% rarer',        cost:[90, 220, 450], growth:1.8, icon:'bolt',    tiers:[[1, 3], [3, 1], [6, 2], [11, 1]] },
  { id:'fuel',  lv:1, group:'Power',     kind:'fuel',      name:'Fuel saver',        per:'25% less diesel',                     cost:[70, 180, 360], growth:1.8, icon:'drop',    tiers:[[1, 3], [5, 2], [10, 2], [16, 99]], endless:10e6, more:'5% less diesel than the last' },
  { id:'gen3',  lv:4, group:'Power',     kind:'power',     name:'Generator Mk III',  per:'6 kW more: four machines at full speed', cost:[400, 800, 1600], growth:1.8, icon:'bolt', tiers:[[4, 3], [7, 2]], need:'gen2' },
  { id:'gen2',  lv:2, group:'Power',     kind:'power',     name:'Generator Mk II',   per:'step I: 16 kW instead of 10; later steps +2 kW', cost:[650, 900, 1300], growth:1.7, icon:'bolt', tiers:[[2, 3], [4, 2], [7, 2]] },
  // crew abilities (belong to the role, so hiring never loses them)
  { id:'hands', lv:1, group:'Crew',      kind:'speed',     name:'Quick hands',       per:'all staff 10% faster',                cost:[120, 300, 600], growth:1.9, icon:'hand',   tiers:[[1, 3], [4, 2], [7, 2], [10, 2], [13, 2], [16, 99]], endless:20e6, more:'2.5% faster' },
  { id:'tools', lv:1, group:'Crew',      kind:'repair',    name:'Better toolkits',   per:'repairs and servicing 30% faster',    cost:[80, 200, 420], growth:1.9, icon:'wrench',  tiers:[[1, 3], [3, 2], [7, 2], [12, 2]] },
  { id:'back',  lv:2, group:'Crew',      kind:'carry',     name:'Strong back',       per:'loaders carry one more',              cost:[220, 480, 900], growth:1.8, icon:'hand',   tiers:[[2, 3], [5, 2], [8, 2]] },
  // equipment: kit each trade works with
  { id:'ppe',   lv:1, group:'Equipment', kind:'focus',     name:'Operator safety gear', per:'operators lose focus 15% slower',   cost:[90, 220], growth:1.9, icon:'saw',          tiers:[[1, 2], [3, 1], [6, 1], [9, 1], [12, 1]] },
  { id:'meter', lv:1, group:'Equipment', kind:'repair',    name:'Electrician test meters', per:'electrical faults found and fixed 25% faster', cost:[110, 260], growth:1.9, icon:'bolt', tiers:[[1, 2], [4, 1], [8, 1], [11, 1]] },
  { id:'mop',   lv:1, group:'Equipment', kind:'facility',  name:'Cleaning kit',      per:'cleaning 30% faster',                 cost:[60, 160], growth:1.9, icon:'broom',        tiers:[[1, 2], [5, 1], [9, 1]] },
  { id:'truck2',lv:2, group:'Equipment', kind:'speed',     name:'Loader hand trucks', per:'loaders walk 10% faster loaded, to a brisk walk at most',     cost:[180, 420], growth:1.9, icon:'truck',       tiers:[[2, 2], [5, 1], [10, 1]] },
  { id:'radio', lv:4, group:'Crew',      kind:'zone',      name:'Wider zone',        per:'the supervisor\'s ring 7 m, 8 m, then 10 m across (from 6 m)', cost:[400, 800, 1600], growth:1.9, icon:'people', tiers:[[4, 3], [7, 1], [13, 1]] },
  // site and facilities
  { id:'stack', lv:1, group:'Site',      kind:'capacity',  name:'Bigger pallet',     per:'pallet holds 6 more crates',          cost:[60, 150, 350], growth:1.8, icon:'boxes',  tiers:[[1, 3], [4, 2], [8, 2], [16, 99]], endless:10e6, more:'2 more crates', part:1 / 3 },
  { id:'supply',lv:1, group:'Site',      kind:'capacity',  name:'Bigger trolley',    per:'trolley carries 4 more planks',       cost:[70, 180, 380], growth:1.8, icon:'truck',  tiers:[[1, 3], [5, 2], [9, 2]] },
  { id:'prack', lv:2, group:'Site',      kind:'capacity',  name:'Bigger pipe rack',  per:'pipe rack holds 4 more pipes',        cost:[150, 350, 700], growth:1.8, icon:'truck', tiers:[[2, 3], [4, 2], [9, 2]] },
  { id:'whcap', lv:2, group:'Site',      kind:'capacity',  name:'Warehouse racking', per:'warehouse holds 12 more crates, 6 more pipes and (from level 3) 4 more tools', cost:[250, 550, 1000], growth:1.8, icon:'boxes', tiers:[[2, 3], [5, 2], [9, 2]], need:'warehouse' },
  { id:'fork',  lv:4, group:'Site',      kind:'speed',     name:'Faster forklift',   per:'the forklift 15%, 30%, then 50% faster', cost:[400, 800, 1600], growth:1.9, icon:'truck', tiers:[[4, 3], [9, 2]] },
  // level 5 (Level Bible): steps $1,000, $2,000, $4,000
  { id:'tbatch', lv:5, group:'Machines', kind:'batch',     name:'Tool batch',        per:'a bonus tool every 5th, then 4th, then 3rd stamping', cost:[1000, 2000, 4000], growth:1.9, icon:'boxes', tiers:[[5, 3], [10, 1]] },
  { id:'tariff', lv:5, group:'Power',    kind:'bill',      name:'Bulk diesel contract', per:'the power part of each bill 5% lower', cost:[1000, 2000, 4000], growth:1.9, icon:'bolt', tiers:[[5, 3], [10, 2]] },
  { id:'multi',  lv:5, group:'Crew',     kind:'speed',     name:'Multi-skilled crew', per:'loaders and the forklift pick up and set down 25% faster', cost:[1000, 2000, 4000], growth:1.9, icon:'people', tiers:[[5, 3], [9, 1]] },
  { id:'dock',   lv:5, group:'Site',     kind:'speed',     name:'Dock crew',         per:'trucks turn round 15%, 30%, then 50% faster', cost:[1000, 2000, 4000], growth:1.9, icon:'truck', tiers:[[5, 3], [12, 1]] },
  // level 6 (Bible v2.0 18.3): the service schedule and the clerk's ledger alerts (tier 2 refits are in the Machines tab,
  // the automatic changeover is a purchase at the generator)
  { id:'schedule', lv:6, group:'Crew',  kind:'repair',    name:'Service schedule',  per:'the mechanic books each due service himself; steps II and III stretch the interval 25% and 50%', cost:[5000, 10000, 20000], growth:1.9, icon:'wrench', tiers:[[6, 3]] },
  { id:'ledger',   lv:6, group:'Site',  kind:'bill',      name:'Clerk\'s ledger alerts', per:'June warns on Thursday if Friday will be short; step II warns any day the cash dips; step III she fetches the takings at $200', cost:[5000, 10000, 20000], growth:1.9, icon:'clip', tiers:[[6, 3]] },
  { id:'changeover', lv:6, group:'Power', kind:'power', name:'Automatic changeover', per:'in a mains cut the generator takes the load by itself in 3 s; steps II and III: 2 s, then 1 s, with no cold start', cost:[5000, 10000, 20000], growth:1.9, icon:'bolt', tiers:[[6, 3]] },
  // level 7 (Bible v2.0 18.3): the order board's fourth card, the sales representative, loading lamps, zone reach
  { id:'board4',  lv:7, group:'Site',  kind:'capacity',  name:'Bigger order board', per:'a fourth card on the board; step II pins fresh cards faster and keeps them longer; step III cards pay 5% more', cost:[12000, 24000, 48000], growth:1.9, icon:'clip', tiers:[[7, 3]] },
  { id:'salesrep',lv:7, group:'Crew',  kind:'sales',     name:'Sales representative', per:'makes visits while you work: a fresh contact on the board every 8, then 6, then 4 minutes', cost:[12000, 24000, 48000], growth:1.9, icon:'people', tiers:[[7, 3]] },
  { id:'docklamps',lv:7, group:'Site', kind:'speed',     name:'Loading lamps', per:'lamps on both docks: the lorries back in on time through the fog; steps II and III: loaders 5% and 10% faster at the docks in fog and at dusk', cost:[12000, 24000, 48000], growth:1.9, icon:'bulb', tiers:[[7, 3]] },
  { id:'reach',   lv:7, group:'Crew',  kind:'zone',      name:'Zone reach', per:'each supervisor\'s ring 1.5 m, 2.5 m, then 3.5 m wider', cost:[12000, 24000, 48000], growth:1.9, icon:'people', tiers:[[7, 3]] },
  // level 8 (Bible v2.0 18.3): furnace heat, a bigger raw store, the siding extension (the fixed-price supply is Dolores's contract)
  { id:'heat',    lv:8, group:'Machines', kind:'speed', name:'Furnace heat', per:'beams 20% faster a step', cost:[30000, 60000, 120000], growth:1.9, icon:'gear', tiers:[[8, 3], [13, 2]] },
  { id:'rawstore',lv:8, group:'Site', kind:'capacity', name:'Bigger raw store', per:'each bay holds 20 t more a step', cost:[30000, 60000, 120000], growth:1.9, icon:'boxes', tiers:[[8, 3]] },
  { id:'sidingx', lv:8, group:'Site', kind:'capacity', name:'Siding extension', per:'one more wagon on every train a step (5, 6, then 7)', cost:[30000, 60000, 120000], growth:1.9, icon:'truck', tiers:[[8, 3]] },
  { id:'fixedprice', lv:8, group:'Site', kind:'bill', name:'Fixed-price supply', per:'Dolores\'s contract deepened: $4 a tonne less a step, and timber and steel 5% cheaper a step', cost:[30000, 60000, 120000], growth:1.9, icon:'coins', tiers:[[8, 3]], need:'contract' },
  // level 9 (Bible v2.0 18.3): assembly speed, conveyor speed, intermediate racks, insurance cover
  { id:'aspeed',  lv:9, group:'Machines', kind:'speed', name:'Assembly bench speed', per:'valves 20% faster a step', cost:[70000, 140000, 280000], growth:1.9, icon:'gear', tiers:[[9, 3]] },
  { id:'cspeed',  lv:9, group:'Machines', kind:'speed', name:'Conveyor speed', per:'the rollers a third faster a step', cost:[70000, 140000, 280000], growth:1.9, icon:'boxes', tiers:[[9, 3]] },
  { id:'iracks',  lv:9, group:'Site', kind:'capacity', name:'Intermediate racks', per:'the shed holds 8 more pipes, 4 more tools and 4 more valves a step', cost:[70000, 140000, 280000], growth:1.9, icon:'boxes', tiers:[[9, 3]] },
  { id:'cover',   lv:9, group:'Site', kind:'bill', name:'Insurance cover', per:'Mr. Quill pays 75%, 90%, then all of a storm\'s bill (60% to begin with)', cost:[70000, 140000, 280000], growth:1.9, icon:'clip', tiers:[[9, 3]] },
  { id:'parts', lv:3, group:'Site',      kind:'capacity',  name:'Spare-parts shelf', per:'the parts shelf holds 3 more',        cost:[200, 450, 900], growth:1.8, icon:'boxes', tiers:[[3, 3], [6, 2], [10, 2]], need:'field' },
  { id:'wc',    lv:1, group:'Facilities',kind:'facility',  name:'Washroom stalls',   per:'one more toilet stall',               cost:[180, 420], growth:1.8, icon:'people',      tiers:[[1, 2], [3, 2], [6, 2], [9, 2], [13, 2]] },
  { id:'cooler',lv:1, group:'Facilities',kind:'facility',  name:'Bigger water bottles', per:'10 more cups a bottle',            cost:[50, 130], growth:1.8, icon:'drop',         tiers:[[1, 2], [4, 1], [8, 1], [11, 1]] },
  { id:'boots', lv:1, group:'Owner',     kind:'speed',     name:'Good boots',        per:'you walk 12% faster, to a brisk walk', cost:[50, 150, 300], growth:1.8, icon:'boot',   tiers:[[1, 3], [4, 1], [8, 1], [14, 1]] },
  // level 10 (v2.0): the night shift's four
  { id:'floods',  lv:10, group:'Site', kind:'speed', name:'Floodlight array', per:'brighter lamps on every tower: the night crew makes 4% more a step', cost:[160000, 320000, 640000], growth:1.9, icon:'bulb', tiers:[[10, 3]] },
  { id:'ncrew',   lv:10, group:'Crew', kind:'speed', name:'Night crew speed', per:'the night crew makes 8% more a step', cost:[160000, 320000, 640000], growth:1.9, icon:'people', tiers:[[10, 3]] },
  { id:'overtime',lv:10, group:'Crew', kind:'speed', name:'Overtime rota', per:'a Saturday makes 10% more a step', cost:[160000, 320000, 640000], growth:1.9, icon:'clip', tiers:[[10, 3]] },
  { id:'t3kit',   lv:10, group:'Machines', kind:'bill', name:'Tier 3 refit kits', per:'tier 3 refits cost 10% less a step', cost:[160000, 320000, 640000], growth:1.9, icon:'gear', tiers:[[10, 3]] },
  // level 11 (v2.0): the quality lab's four
  { id:'lathep',  lv:11, group:'Machines', kind:'speed', name:'Lathe precision', per:'parts 20% faster a step, the tool lasts longer, and more of them grade A', cost:[360000, 720000, 1440000], growth:1.9, icon:'gear', tiers:[[11, 3], [13, 2]] },
  { id:'calkit',  lv:11, group:'Site', kind:'breakdown', name:'Calibration kit', per:'the rig holds true 35% longer and is set 4 s faster a step', cost:[360000, 720000, 1440000], growth:1.9, icon:'wrench', tiers:[[11, 3]] },
  { id:'gradea',  lv:11, group:'Site', kind:'batch', name:'Grade A steel contract', per:'no soft steel, and 12 more parts in a hundred grade A a step', cost:[360000, 720000, 1440000], growth:1.9, icon:'star', tiers:[[11, 3]] },
  { id:'rigspeed',lv:11, group:'Machines', kind:'speed', name:'Test rig speed', per:'tests 25% faster and trays that hold 4 more a step', cost:[360000, 720000, 1440000], growth:1.9, icon:'eye', tiers:[[11, 3]] },
  // level 12 (v2.0): the freight terminal's three; the second substation is a purchase of its own
  { id:'packspeed',lv:12, group:'Machines', kind:'speed', name:'Container packer speed', per:'containers fill 20% faster a step', cost:[900000, 1800000, 3600000], growth:1.9, icon:'boxes', tiers:[[12, 3]] },
  { id:'boxcrane', lv:12, group:'Machines', kind:'speed', name:'Container crane speed', per:'lifts 25% faster a step', cost:[900000, 1800000, 3600000], growth:1.9, icon:'gear', tiers:[[12, 3]] },
  { id:'dradio',   lv:12, group:'Crew', kind:'speed', name:'Dispatch radio', per:'trains called and signed away 25% quicker a step, and lorries turned round 10% faster', cost:[900000, 1800000, 3600000], growth:1.9, icon:'phone', tiers:[[12, 3]] },
  // level 13 (v2.0): plant 2's four
  { id:'eline',   lv:13, group:'Machines', kind:'speed', name:'Engine line speed', per:'engines 20% faster a step', cost:[2200000, 4400000, 8800000], growth:1.9, icon:'gear', tiers:[[13, 3]] },
  { id:'shuttle', lv:13, group:'Site', kind:'capacity', name:'Shuttle lorries', per:'a longer bed: four more things over the bridge each run', cost:[2200000, 4400000, 8800000], growth:1.9, icon:'truck', tiers:[[13, 3]] },
  { id:'store13', lv:13, group:'Site', kind:'capacity', name:'Secure store', per:'a locked cage and deeper racks at plant 2: a quarter more of everything', cost:[2200000, 4400000, 8800000], growth:1.9, icon:'boxes', tiers:[[13, 3]] },
  { id:'track13', lv:13, group:'Site', kind:'speed', name:'Test track surface', per:'a drained track: test laps run in the wet, and each step is 10% quicker round', cost:[2200000, 4400000, 8800000], growth:1.9, icon:'truck', tiers:[[13, 3]] },
  // level 14 (v2.0): the robots' four
  { id:'robotk',    lv:14, group:'Machines', kind:'speed', name:'Robot speed', per:'robots 15% faster a step, with fewer faults and quicker mending', cost:[5200000, 10400000, 20800000], growth:1.9, icon:'gear', tiers:[[14, 3]] },
  { id:'weldreach', lv:14, group:'Machines', kind:'speed', name:'Weld cell reach', per:'longer arms: hulls 20% faster a step, and the brackets inside go in with them: each Tarn 15% faster through the hall', cost:[5200000, 10400000, 20800000], growth:1.9, icon:'gear', tiers:[[14, 3]] },
  { id:'pmrolls',   lv:14, group:'Machines', kind:'speed', name:'Plate mill rolls', per:'harder rolls: plates 25% faster a step', cost:[5200000, 10400000, 20800000], growth:1.9, icon:'gear', tiers:[[14, 3]] },
  { id:'battbank',  lv:14, group:'Power', kind:'power', name:'Battery bank', per:'the robots ride out a power cut half as long again a step', cost:[5200000, 10400000, 20800000], growth:1.9, icon:'bolt', tiers:[[14, 3]] },
  // level 15 (v2.0): the industrial group's four
  { id:'press15',  lv:15, group:'Machines', kind:'speed', name:'Heavy press force', per:'frames, track sets and turrets 20% faster a step', cost:[12000000, 24000000, 48000000], growth:1.9, icon:'gear', tiers:[[15, 3]] },
  { id:'course',   lv:15, group:'Site', kind:'speed', name:'Proving ground course', per:'stone under the mud: laps 15% faster a step, and a fifth fewer thrown tracks', cost:[12000000, 24000000, 48000000], growth:1.9, icon:'truck', tiers:[[15, 3]] },
  { id:'turb15',   lv:15, group:'Power', kind:'power', name:'Power station turbines', per:'a quarter more power a step, oil that lasts a quarter longer, and a smaller bill from the grid', cost:[12000000, 24000000, 48000000], growth:1.9, icon:'bolt', tiers:[[15, 3]] },
  { id:'desks15',  lv:15, group:'Crew', kind:'speed', name:'Research desks', per:'better instruments: research 20% faster a step', cost:[12000000, 24000000, 48000000], growth:1.9, icon:'bulb', tiers:[[15, 3]] },
  // level 16 (v2.0): the airfield's three, at 2.5 times Level 15's prices; the four endless ones are further up (endless: the first price of a further step)
  { id:'jig16',    lv:16, group:'Machines', kind:'speed', name:'Airframe jig speed', per:'aircraft 20% faster through the jigs a step', cost:[30000000, 60000000, 120000000], growth:1.9, icon:'gear', tiers:[[16, 3]] },
  { id:'bay16',    lv:16, group:'Site', kind:'capacity', name:'Hangar bays', per:'one more aircraft in the hangar a step', cost:[30000000, 60000000, 120000000], growth:1.9, icon:'boxes', tiers:[[16, 3]] },
  { id:'lights16', lv:16, group:'Site', kind:'speed', name:'Runway lights', per:'aircraft fly in fog too, and everything on the runway goes 10% quicker a step', cost:[30000000, 60000000, 120000000], growth:1.9, icon:'bulb', tiers:[[16, 3]] },
];
export const upgradeById = id => UPGRADES.find(u => u.id === id);
// steps open at a company level
export const maxSteps = (u, level) => u.tiers.reduce((a, [lv, n]) => a + (lv <= level ? n : 0), 0);
// the level at which the next step after 'step' opens (null if never)
export const nextTierLevel = (u, step) => { let n = 0; for (const [lv, k] of u.tiers) { n += k; if (n > step) return lv; } return null; };
// the four endless upgrades (Bible 18.3): the steps up to Level 15 count in full; every one after that is worth a quarter of a step
// (a pallet's, a third) and costs 15% more than the one before, so that there is always a next one and never a runaway
export const endlessFrom = u => u.tiers.reduce((a, [lv, n]) => a + (lv < 16 ? n : 0), 0);
export const eff = (id, n) => { const u = upgradeById(id), b = endlessFrom(u); return n <= b ? n : b + (n - b) * (u.part || .25); };
export const fuelK = n => cut(.25, Math.min(n, 7)) * Math.pow(.95, Math.max(0, n - 7));
export const stepCost = (u, step) => u.endless && step >= endlessFrom(u) ? Math.round(u.endless * Math.pow(1.15, step - endlessFrom(u)) / 1e5) * 1e5 : step < u.cost.length ? u.cost[step] : Math.round(u.cost.at(-1) * Math.pow(u.growth, step - u.cost.length + 1) / 10) * 10;
// a reduction that stays sensible past three steps: -k per step to step 3, then 15% of what is left per step
export const cut = (k, n) => n <= 3 ? Math.max(.05, 1 - k * n) : Math.max(.05, (1 - 3 * k) * Math.pow(.85, n - 3));
export const roman = n => ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'][n] || String(n);

// ---------------------------------------------------------------- orders: size and price grow with the level
// about 2.5x the money goal per level (doc); orders grow ~20% and pay ~10% more per level from level 3
// order size and price by level. Sizes grow with the works (more lines, docks and a reputation that wins bigger
// accounts): v2.0 23 simulator, the average bot left the lines idle most of the day on Act I sizes at Levels 3-8.
// From Level 5 a lorry load stops growing (timber and steel arrive one supplier lorry at a time); money grows by price
export const econ = level => ({ qty:level <= 2 ? 1 : level === 3 ? 1.25 : Math.min(2.6, 1 + .4 * (level - 1)), price:level <= 2 ? 1 : level <= 5 ? Math.pow(1.1, level - 2) : level <= 8 ? [3.0, 3.0, 4.5][level - 6] : level === 9 ? 4.95 : level <= 12 ? [7, 7.7, 11.5][level - 10] : 11.5 * Math.pow(1.1, level - 12) });   // Act II pays industrial prices: 3.0, 3.0, 4.5 at Levels 6-8; a works that runs round the clock 7.0 from Level 10 (simulator)

// ---------------------------------------------------------------- facilities: what the crew needs
// welfare (0.57, decision D-31: the owner's call over Bible 12.1): clock minutes (a second of play). Full to empty: thirst
// in 6 h 40 of work (x1.5 in a heat wave, x1.15 summer, x.9 winter; x.85 when stood waiting), the bladder in 9 h, energy
// in 8 h of work at an operator's rate (loaders x1.3, supervisors x.6), so a full day leaves them tired at the whistle,
// not by dinner; it comes back in 4 h of waiting, and dinner (sat down with a mug of tea) gives dinnerEnergy back. A trip
// starts below urgent / urgentWC (held in the last 20 min before dinner and the whistle unless under desperate); topUp:
// seen to on the same trip. A breather sits (sitMins to full) or stands (standMins) to `breather`. lunchWC: after dinner
// if the bladder is under it. Measured with two full L1-8 chains of the pacing simulator (HANDOFF, build 0.57).
export const NEEDS = { thirstMins:400, bladderMins:540, urgent:30, urgentWC:25, desperate:8, topUp:60, lunchWC:70, drinkBladder:12,
  drinkMins:1.5, washMins:1.2, wcMins:3, energyMins:480, restMins:240, dinnerEnergy:35, sitMins:10, standMins:14, breather:60, fresh:70, freshK:1 };
// with the Trust's dispensary (Level 10, build 0.75): a hot dinner, feet up and the nurse's eye on them. Dinner gives more back; a breather is shorter and lasts longer,
// and whoever is fresh (NEEDS.fresh and more) works 4 % quicker. Measured (0.75): the crew is tired only 2 to 4 % of the time, so without the last it would have changed next to nothing
export const NURSE = { dinnerEnergy:60, sitMins:6.5, standMins:9, breather:80, freshK:1.04 };
