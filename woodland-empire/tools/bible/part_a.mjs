// Front matter and Part A: strategy, vision, audience, narrative.
import { fmt, COLORS } from './lib.mjs';

export function frontMatter(doc, d, bal, meta) {
  doc.h1u('Document Control');
  doc.kv([
    ['Document', 'Woodland Empire - Game Design Bible (GDD)'],
    ['Version', `${meta.version} (${meta.status})`],
    ['Date', meta.date],
    ['Supersedes', 'Version 1.0 - "Advanced Game Design Bible", 21 sections (kept in docs/reference/ for traceability)'],
    ['Platform', 'YouTube Playables (primary), mobile and desktop web (secondary)'],
    ['Source of truth', 'Design data in woodland-empire/data/*.json. Every number table in this document is generated from that data by tools/build_bible.mjs; edit the data, not the tables.'],
    ['Implementation', 'Level 1 playable: woodland-empire/game (three.js, deterministic 10 Hz simulation, EN/UR/HI). Verified by unit tests (tests/), a bot playthrough against the balance model, and headless browser checks including the Playables lifecycle (tools/e2e_level1.mjs).'],
    ['Validation', `tools/validate.mjs: design data OK. tools/simulate.mjs: ${bal.filter((r) => !r.issues.length).length}/${bal.length} levels inside their pacing window.`],
    ['Audience', 'Game design, engineering, art, audio, QA, production and stakeholders'],
    ['Classification', 'Internal - pre-production design document'],
  ]);
  doc.h2('Revision history');
  doc.table(['Version', 'Date', 'Summary'], [
    ['1.0', '-', 'First-pass concept bible: pillars, 16-level outline, systems overview, art and technical principles. Prices, rates and timings left as untested proposals.'],
    ['2.0', '2026-11-29', 'Enterprise revision: full gap analysis of v1.0 and every inconsistency fixed; narrative and cast; complete numeric economy (prices, wages, throughput, recipes, formulas); per-level specifications with targets; balance model with pacing proof; FTUE script; endgame (Empire Mode, Legacy); research tree; achievements; accessibility, localisation, analytics, architecture, save integrity, performance budgets; Playables lifecycle; team, roadmap, QA, risk, compliance and governance.'],
    [meta.version, meta.date, 'Level 1 implemented (woodland-empire/game). Changes found by building and playtesting it with a bot: hand harvest 15 s → 8 s; owner overhead (walking, planting, stacking) of 10 s per tree added to the balance model, calibrated from the simulation; Level 1 target 550 → 450 C; work is tap-to-queue instead of hold-to-work; a felled tree\'s logs are stacked before the next queued job; FTUE and layout updated to match the build.'],
  ], [1, 1.2, 7]);
  doc.h2('How to read this document');
  doc.bullets([
    '**MUST / SHOULD / MAY** are used as in RFC 2119. A MUST is an acceptance criterion; a SHOULD needs a written reason to skip; a MAY is optional.',
    '**C** is the in-game currency (Coins). **Business day** = 5 active minutes. **Bundle** = the cargo unit for logs and boards. **Volume** = the cargo unit for furniture.',
    'Numbers are **proposed starting values fitted to the balance model** (Chapter 18). They are internally consistent and pass the pacing checks, but they MUST be confirmed in playtests before release.',
    'Each chapter ends in concrete rules. Where something is undecided it is listed in Chapter 41 (Open decisions) with an owner and a deadline.',
  ]);
}

export function contents(doc) {
  // Static contents list (renders in every viewer; Word's navigation pane also works from the headings).
  doc.pageBreak();
  doc.h1u('Contents');
  const items = doc.tocPlan.filter((t) => t.text !== 'Contents' && t.text !== 'Document Control');
  for (const it of items) doc.p(it.level === 0 ? `**${it.text}**` : `      ${it.text}`, { run: { size: it.level === 0 ? 21 : 19, color: it.level === 0 ? COLORS.green : COLORS.ink } });
}

export function partA(doc, d, bal) {
  const total = bal.reduce((a, r) => a + r.times.reference, 0);
  doc.part('Part A', 'Strategy & Vision', 'Why this game, for whom, and what it must feel like. Read this part first.');

  doc.h1('Executive Summary');
  doc.p('**Woodland Empire - From Forest to Furniture** is a colourful, hands-on business simulation for YouTube Playables. The player inherits a small overgrown plot in the fictional green valley of **Sabz Vadi**, plants trees, trades timber with neighbouring villages, moves it with donkey carts and trucks, builds a sawmill and a furniture factory, and grows the company into a national brand.');
  doc.kv([
    ['Genre', 'Approachable tycoon / production-chain simulation with light farming and logistics'],
    ['Core fantasy', '"I started with twelve seedlings and a borrowed saw. Now my furniture is in homes across the country."'],
    ['Session shape', '2-4 minute micro-sessions always make progress; 20-30 minute levels; 16 levels; endless Empire Mode afterwards'],
    ['Campaign length', `About ${Math.round(total / 60 * 10) / 10} hours of active play for a reference player (${Math.round(total)} minutes, balance model)`],
    ['Platform', 'YouTube Playables (touch first, mouse and keyboard supported), offline-capable web build'],
    ['Differentiators', 'Living, renewable forest; physical visible logistics; a full value chain from seed to boxed wardrobe; a warm South-Asian-inspired setting rarely seen in the genre'],
    ['Tone', 'Bright, kind, proud. No punishing fail states, no welfare meters, no permanent losses'],
    ['Business model', 'To be confirmed with the platform (Chapter 40). Design rule: no system depends on monetisation'],
  ]);
  doc.h2('What this version delivers');
  doc.bullets([
    'A complete, **numerically specified** economy: 7 tree species, 7 villages, 8 vehicles, 5 road upgrades, 16 employee roles, 14 machines, 22 products and 3 furniture sets, all as data.',
    'A **balance model** that proves every level lands in its 20-30 minute window for a reference player, with casual and optimiser profiles, and flags the bottleneck of each level.',
    'Per-level specifications: story beat, lesson, milestones with quantities, unlocks, required purchases and the final profit target.',
    'Every v1.0 contradiction resolved (Chapter 2), and a validator that stops them coming back.',
    'Production-grade chapters on architecture, Playables integration, save integrity, performance budgets, analytics, QA, risk, compliance and team.',
  ]);
  doc.callout('Decision requested', [
    'Approve v2.0 as the baseline for pre-production. The open decisions in Chapter 41 (business model, final title check, localisation scope, art style test) are needed before the vertical slice gate.',
  ], COLORS.honey, 'FBF3E8');

  doc.h1('What Changed From v1.0 (Gap Analysis)');
  doc.p('Version 1.0 was a strong concept document. Reviewed against what a team needs to build, balance, test and ship the game, it had the gaps below. Each row names the gap and where this version closes it.');
  doc.table(['#', 'Gap in v1.0', 'Impact', 'Resolution in v2.0'], [
    ['1', 'No numbers: prices, wages, growth times, throughput and level targets were "balance variables"', 'Engineering cannot build, QA cannot test, pacing unknown', 'Full data set (Ch. 8-15) fitted by a balance model; 16/16 levels pass (Ch. 18)'],
    ['2', 'No recipes with quantities (bill of materials)', 'Factory chain could not be implemented', 'Every product has inputs, outputs, machine and cycle time (Ch. 13)'],
    ['3', 'No story, characters or tone guide', 'Levels felt like a checklist; no emotional hook', 'Setting, cast, story beats per level, dialogue rules (Ch. 5)'],
    ['4', 'No first-time user experience', 'Highest-risk 10 minutes unspecified', 'Second-by-second FTUE script (Ch. 17)'],
    ['5', 'No formulas for orders, reputation, trust, travel time', 'Systems could be built inconsistently', 'Formula sheet (Ch. 14, Appendix C), shared code in src/sim/model.mjs'],
    ['6', 'No endgame after Level 16', 'Retention ends with the campaign', 'Empire Mode, new regions, Legacy (Ch. 19)'],
    ['7', 'Monetisation, legal and child-audience compliance absent', 'Launch risk on a platform with young viewers', 'Chapters 39-40'],
    ['8', 'Accessibility limited to five bullets', 'Excludes players; platform risk', 'Full accessibility spec (Ch. 27)'],
    ['9', 'No localisation plan', 'English-only by default; setting invites Urdu and Hindi players', 'Language roadmap, RTL rules (Ch. 28)'],
    ['10', 'Technical design was principles only', 'No architecture, lifecycle, save format or budgets', 'Ch. 29-33 with numbers and the Playables lifecycle'],
    ['11', 'Analytics listed ideas, no taxonomy or KPI targets', 'Cannot measure success', 'Event taxonomy and KPI targets (Ch. 34)'],
    ['12', 'Roadmap had phases but no durations, team or gates', 'Cannot plan or staff', 'Team, RACI, 36-week roadmap with gates (Ch. 35-36)'],
    ['13', 'Risk register without likelihood, impact or owner', 'Risks cannot be managed', 'Scored register with owners and triggers (Ch. 38)'],
    ['14', 'No QA plan, device matrix or severity scale', 'Quality bar undefined', 'Ch. 37'],
    ['15', 'Achievements, research tree and customisation only listed', 'Long-term goals vague', 'Ch. 21-22 with costs, prerequisites and rewards'],
  ], [0.4, 3, 2.4, 3.2], { caption: 'v1.0 gaps and where they are closed.' });
  doc.h2('Contradictions inside v1.0, now fixed');
  doc.p('The validator (tools/validate.mjs) was written to catch exactly these. It now runs clean on the v2.0 data.');
  doc.table(['v1.0 statement', 'Conflict', 'v2.0 ruling'], [
    ['Donkey cart unlocks at Level 1', 'First village (Greenfield) and the cart route only appear in Level 2', 'Donkey cart unlocks at Level 2 with Greenfield'],
    ['Level 7 adds a "medium flatbed"', 'No such vehicle; the table has a mini flatbed (L5) and a medium cargo truck (L8)', 'Level 7 adds a second mini flatbed; medium cargo truck stays at Level 8'],
    ['Level 11 lists "joinery benches"', 'Machine table unlocks joinery at Level 12', 'Joinery bench unlocks at Level 11 with the CNC router (frames and shelves need it)'],
    ['Level 12 "package and dispatch"', 'Packing station unlocks at Level 15', 'Packing station unlocks at Level 12; the automatic pallet wrapper is the Level 15 upgrade'],
    ['Level 14 "build finishing room"', 'Spray/polish booth unlocks at Level 15', 'Sanding machine and finishing booth unlock at Level 14'],
    ['Level 13 adds "larger timber truck"', 'Large timber truck already unlocked at Level 11', 'Level 13 adds a second large timber truck and the Highland route'],
    ['Walnut tree unlocks at Level 9', 'Walnut Crossing only opens at Level 10; L9 says "preview"', 'Level 9 previews walnut; walnut trees and village unlock together at Level 10'],
    ['Level 16 "30 min+"', 'Breaks the 20-30 minute promise', 'Level 16 targets 27-30 minutes; open-ended play moves to Empire Mode'],
    ['Numbered lists 6-12 and 13-19', 'Lists continued numbering from earlier sections (formatting fault)', 'Every list restarts at 1'],
    ['"Sawmill operator" unlocks at L6', 'Level 5 already needs operators for the debarker and saw bench', 'Role renamed "Machine operator", unlocks at Level 5'],
  ], [2.4, 3.6, 3.6], { caption: 'Internal contradictions in v1.0.' });

  doc.h1('Vision, Pillars & Success Measures');
  doc.p('**Vision statement:** a cosy, proud business game where every decision is visible in the world - plant a tree and the valley gets greener; buy a truck and it drives past your gate; win a national contract and your logo appears on billboards.');
  doc.table(['Pillar', 'Player promise', 'Design test', 'Measure (target)'], [
    ['Grow a living business', 'Trees, stockpiles, buildings and the map visibly grow', 'Does this level change what the player sees?', 'Every level adds at least one new building, vehicle or region on screen'],
    ['Hands-on ownership', 'The owner walks the yard and does real tasks', 'Can the action be understood by looking?', '90% of first-session players complete a harvest without help text'],
    ['Buy, move, make, sell', 'Procurement, transport, processing and sales connect', 'Does each decision affect another system?', 'Every level has a named bottleneck the player can fix (Ch. 18)'],
    ['Village to national scale', 'Start local, end serving cities', 'Does every level widen the business?', 'Map radius grows from 0 to 40 km; customer tier rises local to national'],
    ['Colourful satisfaction', 'Greenery, warm timber, lively workers', 'Is the scene inviting and readable on a phone?', 'Readability test: 8/10 testers name the 5 main objects in a screenshot'],
    ['Fair progression', 'Short sessions always pay; nothing is taken away', 'Can the player leave without being punished?', 'Zero permanent losses; offline progress capped and shown'],
  ], [1.6, 2.2, 2.2, 2.8]);
  doc.h2('Design guardrails (MUST)');
  doc.bullets([
    'No energy bar, no timers that block basic actions, no forced waiting.',
    'No permanent loss of land, workers, vehicles or machines - from events, debt, neglect or missed log-ins.',
    'No hunger, fatigue, injury or welfare meters on employees.',
    'No bankruptcy: cash cannot block progress (emergency loan, Chapter 14).',
    'No constant tapping: one-tap commands that queue work, optional hold-to-repeat, and auto-haul.',
    'No streak punishment: missing a day loses nothing already earned.',
    'Inventory always readable: species, quantity, grade, capacity, destination.',
  ]);

  doc.h1('Audience & Market Positioning');
  doc.h2('Player personas');
  doc.table(['Persona', 'Who', 'Wants', 'Design answer'], [
    ['Sana, the snacker', 'Plays in 3-minute gaps on a phone while watching YouTube', 'Instant progress, no reading', 'Objective card, tap-to-queue work, offline summary, big tap targets'],
    ['Imran, the builder', 'Enjoys watching a business grow; plays 20-40 minutes', 'Satisfying expansion, visible scale', 'Level transformations, showroom collection, brand editor'],
    ['Leila, the optimiser', 'Factory-game veteran; spreadsheets for fun', 'Bottlenecks, ratios, efficiency', 'Statistics panel, machine time-sharing, research, Empire leagues'],
    ['Family co-viewer', 'Parent and child playing together', 'Kind tone, nothing scary', 'No violence, no gambling, gentle humour, readable icons'],
  ], [1.4, 2.4, 2, 3]);
  doc.h2('Positioning');
  doc.bullets([
    'Against **idle tycoons**: Woodland Empire is hands-on and spatial; idle income only arrives after automation and is capped.',
    'Against **farming sims**: farming is the first link of a supply chain, not the whole game.',
    'Against **factory builders**: no logistics puzzles that punish; mobile-friendly pads instead of free-form belts.',
    'The setting - a green South-Asian-inspired valley with donkey carts, village elders and family workshops - is distinctive and warm. It MUST be respectful and specific, never caricature (Chapter 5).',
  ]);

  doc.h1('Narrative, World & Cast');
  doc.h2('Setting');
  doc.p('**Sabz Vadi** ("green valley") is a fictional river valley of orchards, terraced hills and small villages linked by dirt lanes. Its furniture trade has faded since the big factories in the city took over. The player returns to the family plot and, with the help of a retired carpenter, brings the craft back - first to the valley, then to the country.');
  doc.h2('Story arc by act');
  doc.table(['Act', 'Levels', 'Story beat', 'Emotional note'], d.levels.acts.map((a) => [`${a.act} - ${a.name}`, `${a.levels[0]}-${a.levels[1]}`, {
    I: 'A borrowed saw, twelve seedlings and a stubborn donkey. Neighbours start to trust the newcomer.',
    II: 'The workshop becomes a sawmill. Builders and market towns rely on the yard. The first real crew.',
    III: 'Quality matters. The first chair. The mentor sits in it and nods.',
    IV: 'A friendly rival, a national chain, a brand. The valley becomes known for its furniture again.',
  }[a.act], { I: 'Hope', II: 'Pride in work', III: 'Craft', IV: 'Legacy' }[a.act]]), [1.6, 0.8, 5, 1.4]);
  doc.h2('Cast');
  doc.table(['Character', 'Role', 'Personality / function'], [
    ['The Owner (player)', 'Protagonist', 'Customisable look and name. Dialogue is written in second person and never assumes gender.'],
    ['Ustad Karim', 'Mentor, retired carpenter', 'Warm, dry humour. Delivers tutorials as advice. One "mentor line" per level.'],
    ['Badshah', 'The donkey (mascot)', 'Stubborn, loveable, sits down when overloaded. Appears on the app icon and loading screen.'],
    ...d.villages.villages.map((v) => [v.elder, `${v.name} supplier`, v.personality]),
    ['Bilal', 'Village shopkeeper', 'First customer; returns in later levels with bigger orders.'],
    ['Steelbark Furnishings', 'Friendly rival (from L14)', 'Big-city competitor. Bids on the same contracts; proposes a merger in L16 (player may decline). Never a villain.'],
  ], [2, 2.2, 5]);
  doc.h2('Dialogue and writing rules');
  doc.bullets([
    'At most two lines of 60 characters per bubble; never more than three bubbles in a row.',
    'Every line is skippable; no dialogue blocks input for more than 5 seconds.',
    'Plain, warm English that localises well: no idioms that depend on wordplay, no slang.',
    'Names, food, clothing and architecture are drawn respectfully from the region; a cultural reviewer signs off before beta (Chapter 39).',
    'Humour comes from situations (the donkey, the rival, the first wobbly chair), never from people\'s accents or poverty.',
  ]);
  doc.p(`Mentor lines by level: ${d.levels.levels.map((l) => `L${l.level} "${l.mentor_line}"`).join('  ')}`, { run: { size: 18, color: COLORS.ink2 } });
}
