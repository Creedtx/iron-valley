# The Iron Valley watchdog

A bot plays the whole game, Levels 1 to 8, from the first morning to the last charter. After every game step the
watchdog checks the yard against real-world rules and against the Master Gameplay Bible v2.0. Anything unusual (a
worker through a fence, a lorry stuck on the road, an unpaid Friday, a level that stalls) is written down with the
level, the day and the time, who it was and where.

Run it before every release, and after any change to walking, vehicles, the day's routine or the economy.

## Running it

Once per machine: `cd tools && npm install` (the watchdog uses the same libraries as the tests).

```
bash watchdog/run.sh          # Levels 1-8 in three weathers at once, about an hour
bash watchdog/run.sh 5 6      # only Levels 5-6 (earlier levels are skipped with what they leave behind)
```

Reports go to `watchdog/reports/<date>/`: `watchdog_mixed.md`, `watchdog_wet.md` and `watchdog_snow.md` to read,
the `.json` beside each for data. (The run's `.log` files stay on the machine: the repository ignores `*.log`.)

One weather at a time, by hand:

```
cd game && python3 -m http.server 8765 &
node watchdog/watchdog.mjs http://localhost:8765/ <outDir> [mixed|wet|snow] [fromLevel] [toLevel]
```

- **mixed** is the game's own weather plan (the Bible's set pieces on their days). It is the one that counts for pacing.
- **wet** (showers all day, every day) and **snow** (heavy snow all day) are stress tests: times are shown, not judged.

## What it checks

Physical rules, every step:

| Rule | Bible |
|---|---|
| Nobody walks through a wall or fence | 1.2 |
| Nobody stands inside a wall | 1.2 |
| The crew stay in the yard (the pavement in front of the fence is the way in) | 1.2 |
| Mill Road is crossed on a zebra | 1.2 |
| Nobody stands stuck on the way (20 s): the report says why, and who stood beside them | 1.2 |
| No vehicle stuck mid-route (30 s): what it was waiting for | 15.2 |
| The yard empties within two minutes of the whistle: who was still out | 3.3 |
| No issue left open five minutes: which, and where its fixer was | 13.6 |
| Nobody works an order, or loads its lorry, before the boss has briefed it (stock for the warehouse or a gate customer is fine) | 4.1 |
| A contractor is on site only for his job: on his way, building, or leaving (and gone within a minute) | 1.2 |
| Visitors and neighbours are gone when the gates shut | 3.3 |
| No game step long enough to freeze the screen (400 ms): the report says what happened in that step | 22.1 |
| No calls, walk-ins or lorries after the whistle | 3.3 / 5.1 |
| Nobody walks through a forklift (its oriented outline, parked or driving; its rider excepted) | 1.2 |
| Dock 2 never waits on pipes in stock (the lorry in, pipes in rack 2 or the warehouse, nobody carrying for 45 s) | 8 / 16.3 |
| No machine runs without its operator | 13.3 |
| No machine runs at night | 3.1 |
| No forklift moves at night | 3.1 |
| Nobody floats or sinks | 19.1 |
| No bad numbers (cash and positions are real numbers) | 22.1 |

The Bible layer:

| Rule | Bible |
|---|---|
| The clock runs a game minute a second while the yard is open | 3.1 |
| Friday 16:30: everybody paid before the gates shut | 3.3 |
| Each level opens on its Bible date; its cash goal is the Bible's | 6.1 |
| Each level takes about its planned days and minutes (mixed weather only) | 6.1 |
| The crew never above the staffing matrix; one post per worker; workers never quit | 12.1-12.3 |
| Hire prices follow the Bible's rule | 12.1 |
| Machine cycle times are the Bible's | 13.2 |
| Stock never below nothing, never over its rack | 12.3 |
| The crew takes lunch at 12:00 | 3.1 |
| Each level's weather set piece comes on its day | 17.4 |

**Documented deviations** (on purpose, written down in `HANDOFF.md`, listed in the report but not counted): the
Level 3 cash goal ($35,000 against the Bible's $24,000, which the Bible marks VERIFY).

## Reading a report

- The table at the top: every rule, **kept** or **BROKEN** with a count.
- "What broke, first examples": up to ten of each, e.g.
  `L5 day 17 07:48 · Jean (crew, toPFeed2) at (14.8, 10.3) for 20 s, heading for (14.3, 24.4), next (14.7, 12.1) 6 pts`.
- "Moves into or across a wall, by the code that made them": the game's own trace (see below), grouped by the code
  and the box. Sitting on the bench (c15), the furnace men at their stands, the forklift driver on the ramp and a
  visitor reappearing are by design. **reverted** means the safety net in `step()` caught a move through a wall and
  took it back.
- Pacing: each level's game minutes against the Bible's target, and when each charter line was done.
- Kept records: Fridays with everybody paid, the crew at lunch at 12:15, issues raised per level.

## The game's trace hook

`window.__iv.trace = []` (the watchdog sets it) makes the game record every move that puts somebody into or across a
wall, with the code that made it: `step` (walking), `arrive` (the snap onto a spot), `squeeze` (past a person), `crowd`
(the push between people), `wholeStep` (anything else in one game step) and `reverted` (the safety net). It costs
nothing when off.

## The probes

- `node watchdog/stuck_probe.mjs <url> l4|l5|l6|l7|l8` lays out a level and, for the (from, to) pairs written at its top,
  prints the path `findPath` gives, any wall a leg crosses, and the collision boxes near the start. Edit the pairs to
  the spot a report names.
- `node watchdog/cart_probe.mjs <url> l3|l6 [nocart]` follows the owner leaving at the whistle (with a trolley, or from
  behind the trolley bay) and prints his state every five seconds.
- `node watchdog/fresh_probe.mjs <url> [shotsDir]` starts a brand-new game (empty save) and lists who stands where: on
  the first morning, a minute into Level 1, on Level 2's first morning, a minute in, and while following the pipe-mill
  contractor. Use it when a player says "after a reset, X was already there".
- `node watchdog/hitch_probe.mjs <url>` times each unlock (the action itself, then the first frame drawn after it)
  against a normal frame, and checks the fast walking-map build gives exactly the links of the slow one.

## What it has found and fixed (build 0.38-0.39, December 2026)

- Lorries looked ahead from their off-map wait spot across the whole yard and stopped for anybody on that line.
- The cooling bed stood 0.35 m off the furnace house: now a metre's walkway; the foreman's stop was on the bed.
- Walking to the car at the whistle opened the trip picker: the day book never came, June never paid the accounts.
- The mobile crane overnight in the gateway: the crew walked into the fence and Level 6 stalled for good.
- The walking map built while the gates were shut cut the yard off from the road for the whole day.
- A charter finished on a Friday sent the crew home unpaid.
- A mechanic called off a job by a break or lunch never went back to it: Level 3's "fix 5 issues" stalled.
- The car and a walker each thought the other was in the way (1.06 m apart): both waited all day.
- The forklift shuttled for ever between a full warehouse and an empty dock with its load.
- Walkers hopped thin rails and posts on long steps, snaps and squeezes; the safety net now takes any such move back.
- Lunch for a big crew piled everybody onto one spot in the west gap; Bolt kept trying a sniff he could not reach.
- Pacing: the tool press to the Bible's 8 s, Level 1's bot selling as the Bible says, Level 3's goal, Level 4's
  forklift line. The final run: every level within the Bible's minutes in the game's own weather, no rule broken.

Build 0.39b, from a player's fresh replay of Levels 1-2:

- A new order was started before the owner told anybody: the warehouse "make to stock" target counted the order the
  moment it was taken, and Gus (minding the saw while there is no operator) was told by the phone itself. Now only a
  briefed order counts, and Gus is told like any operator: the owner walks over to him. New rule: `briefFirst`.
- The farmer (Abel Thorne, Level 2) stood at the back fence all day from the first morning. He now works his field,
  comes over when the owner is near the fence, goes home at the whistle, and leaves for good once the field is sold
  (he used to walk through the tool press built on it). Rusty Pike likewise goes off into his scrapyard at the whistle.
  New rule: `visitorAtNight`.
- The pipe-mill contractor at the start of Level 2 (not reproduced on a fresh game; the likely way in): walking across
  a building pad paid into it, so a pass over the mill pad bought the mill and called Big Tom. A pad now takes money
  only while the owner stands still on it. New rule: `idleContractor`.
- The freeze at every unlock: the walking map took 0.2-0.35 s to rebuild (now about 10 ms, same links) and the new
  machine's shaders compiled on its first frame (now all compiled behind the loading screen). New rule: `longStep`.

Build 0.40, from a player's Level 4-5 play:

- People walked through the forklift: it had no body. Now its outline pushes everyone out, and a parked forklift is
  an obstacle the walkers plan round. New rule: `inForklift`.
- Dock 2's orders ran late with coils in the bay and pipes in the warehouse: the coils always went to the first pipe
  mill, and dock 2 shipped only the second mill's rack. Coils now go to the order due first, dock 2 ships from the
  warehouse, and the supervisor sends the hands. New rule: `dock2Idle`.
- The owner may now walk out of the gate to the ice-cream van at Level 4: `outsideYard` allows it while the van is
  there.

Build 0.40b, from the watchdog's Level 4-5 run and a full Level 1-8 run in the game's weather (`tools/fixes042.mjs`):

- Ada Finch and Vera stood on Ada's corner plot all night, and Priya came down to the owner's desk after the gates shut.
  Ada and Vera now walk back across the plot to her shop at the whistle and come out again in the morning; Priya goes
  home at the whistle (`visitorAtNight`).
- Once the plot was sold another way than at the office (the bot sets it), Ada and Vera stayed standing in dock 2's new
  yard and walked through its kerbs. They now leave as soon as the plot changes hands, however it does.
- Big Tom's man stood frozen where he had worked after a Level 6 refit was signed off, and after Level 8's beam store
  went up (`idleContractor`, "leaving for a minute"): nothing walked him once the job's record was cleared. He now
  walks out of the gate (`tools/fixes042b.mjs l6` and `l8`).
- A tools chest or trolley bought where somebody stood appeared on top of him, and he stood inside it (`inWall`). He now
  steps out of its way.
- The 0.4-0.7 s steps (`longStep`) were the three weathers' browsers sharing four cores (load about 8): run alone, Level
  5's slowest step in 8,000 was 44 ms, the average 0.7 ms. A Level 4-5 run starts with untrained operators, so the
  supervisor line waits for a grade 5 operator; judge pacing from a full Level 1-8 run. The full run: every level within
  the Bible's minutes (L1 36, L2 30, L3 34, L4 37, L5 52, L6 42, L7 51, L8 47 against 30/30/40/40/50/40/50/50).

Build 0.40c, from a player's Level 2 play (`tools/fixes043.mjs`):

- Big Tom stood at the warehouse plot from the moment it could be bought. He now pegs it out and goes; his man comes
  once it is paid for.
- With an order taken but not briefed, the loaders loaded the lorry the moment it backed in. Nobody loads it now until
  the order is briefed, and `briefFirst` also watches the loading.

Build 0.41, from a player's four Level 1-2 pictures (`tools/fixes044.mjs`):

- The owner could stand inside a coil at the pipe mill's feed. Coils now wait in a solid steel cradle. A registry
  (`SOLID`) keeps a box on everything that comes and goes, for as long as it stands. `tools/solid_audit.mjs` finds any
  place a walker could still stand inside something solid. Levels 2-8 are clean except the generator's filler neck.
- A loader carrying to a lorry that had gone, or was already full, walked on to the end of the dock and back. He now
  turns round and puts the goods back.
- "Bolt keeps watch" showed before Bolt had come. It now reads "The gates are locked" until he has.
- Lunch is eaten indoors in the mess, at tables that grow with the crew. The smokers go out to their corner by the
  office front. A man in his chair stands inside his table's box on purpose. The `inWall` and `height` rules already
  pass anybody whose `c.lunch` is set, and the lunch count reads the same field.

Build 0.41c: the mess has a chair for each who eats in it, carried in the day he is taken on. Everybody on the floor eats
there now, the fitters, supervisors, foreman and forklift drivers too (the clerk at her desk). The forklifts park at the
lunch whistle as at knocking-off and their drivers climb back on at 12:30, so a forklift standing in its bay over lunch
is meant. The lunch count at 12:15 (`info.lunch`) should now read the whole floor crew, less a fitter at a repair or a
driver still finishing a drop.

Build 0.41d: static baking had left removed things drawn (fence panels cut out for a gate, felled trees), so at Level 4
the new forklift seemed to drive through the forklift yard's road fence. Those are now taken out of the batches as they
go (`bakeWatch()`), and the low-loader sets the forklift down at the open gate. A "forklift through the fence" report
from before 0.41d is that ghost.

The 7 Dec run (`reports/2026-12-07/`, on 0.41d) and build 0.41e: inWall went from 4 to 55, nearly all the morning queue
on the pavement standing in the bush by the main gate (bushes are solid since 0.41). Fixed in 0.41e with Rusty's stall,
Gus at the shut, Ada and Vera across dock 2, the 12:30 long step, hard-hat posts going up on walkers and the Level 8
forklift's lane (see HANDOFF, build 0.41e). The `briefFirst` rule now counts the forklift only with its load on the way
to the lorry: before 0.41e a "forklift (cratesTruck)" report was a job name left over from the last order.

The 8 Dec run (`reports/2026-12-08/`) was on 0.41e before its last three fixes: `onRoad` 28 in snow and Gus stuck all
day were waiting places and his walk to the gate taking the long way round a pavement bush (the bushes now grow against
the fence); Reggie `stuck` at 16:59 was a forklift driver sent home through his own parked forklift; `throughWall
hat_pipe2` was Mill 2's hard-hat post in the coil bay aisle.

The second 8 Dec run (`reports/2026-12-08b/`) was on 0.41f: no walk through a wall, nobody on the road, no visitor at
the shut and Dock 2 never waiting (all four broken in the morning run). What it found is fixed in 0.41g: Joe `stuck` by
the cooling bed in every weather (the beam forklift's square box), Wilf `stuck` by the dock ramp (the same), and in the
wet Frank, Pat and Harry `stuck` at the works wicket with the car `vehicleStuck` (its step-aside sent a man across its
line). Its pacing lines show Level 8 in the wet at 68 minutes, the forklift held up by Joe.

The third 8 Dec run (`reports/2026-12-08c/`) was on 0.41g: Joe, Wilf at the dock ramp and the works wicket are gone
(no `stuck` at Levels 5-8 in wet or snow, no `vehicleStuck` there). What it found is fixed in 0.41h: in the snow, Vera
`stuck` in front of her sale board at Level 2 from day 4 and the lorry `vehicleStuck` behind her every day, so Levels 2
and 3 never finished in snow (its `lateShut` and `visitorAtNight` lines are the same stall), and the money short made
Level 4 58 minutes. Its Level 7 in snow at 77 minutes was Hollis Reed's run of three broken by late snow lorries (Level 7
alone in snow: 60 minutes on 0.41f, 58 on 0.41g). Left unexplained: Wilf 20 s at the far kerb on his way to dock 2 (Level
7, mixed) and one call at 16:59 (Level 6, snow); the `stuck` and `afterHours` lines now carry more detail for next time.
A cold start at a later level (`run.sh 7 7`) flags Ada and Vera at the unbought shop plot after the shut: in play that
plot is always bought by Level 5.

The fourth 8 Dec run (`reports/2026-12-08d/`) was on 0.41h: snow from 33 flags to 1 (Vera's stall is gone). A second run
with a trap on every call and lorry after the whistle showed the Level 7-8 "calls at 16:59" are cards taken off the
order board in the last moment of the day: tomorrow's work booked, no lorry sets off while the yard is closing. What it
found is fixed in 0.41i: the owner pushed through the mess room's fourth table by his first step off the office couch at
07:00 (Level 4), the gates shutting on Abel in his field (Level 2, snow), and a 0.4 s step on Level 4 mornings (the way
search's sight tests from the pavement). `inForklift` lines now name what the person is pressed against. Left: two crew
20 s side by side at Level 7's coil drop (once), and one Level 6 call at 16:59 that did not come back.

Known and left: walkers can wait up to 20 s while the forklift loads in the narrow passage at the coil bay corner.

The first report here (`reports/2026-12-01/`) is the run made just before the last fix (the owner's walk out at the
whistle is now bounded at 40 s, which removes its two "lateShut" lines in snow).

`reports/2026-12-03/` is the full Level 1-8 run in the game's weather made before the build 0.40b fixes above: its broken
lines (Ada and Vera after the sale, the two contractors, one long step while other tests shared the machine) are the
ones those fixes answer.
