# Act III build spec: Levels 9-12

Status: **approved by the owner on 22 Dec 2026 (the four maps, the extra Level 11 land, the bookable inspections). Level 9 is being built.**

Pictures: `act3_overview.png`, `level9_plan.png`, `level9_shed.png`, `level10_plan.png`, `level11_plan.png`, `level12_plan.png`.
Numbers: `act3_layout.json` holds every footprint, gate, lane and work spot. The pictures are drawn from it and the game must be built from it.

## How the layout is checked

    node tools/plan_base.mjs <url> <baseDir> -42 -29 66 34 28 B     # the finished Level 8 works: map + everything solid
    python3 tools/plan_act3.py <baseDir> A|B|C                      # run for all three beam store zones
    python3 tools/plan_act3_draw.py <baseDir> plans                 # redraw after any change

`plan_act3.py` must say PLAN CLEAN for A, B and C. It checks that nothing new overlaps what is there, covers a work spot or pad,
cuts off a spot that can be reached today, or stands in a lane; that the 3.6 m beams clear everything on the way to the lab;
that there are 1.2 m to walk beside the terminal forklift; that trolleys reach the shed racks; and that no work spot is under
the crane. It was tested by breaking the layout on purpose. It does not check queues, moving traffic or looks: those are
tested in the game.

## Where the owner's rules replace the Bible

| Bible | Built instead |
|---|---|
| L10 offline cap 8 hours | No offline earnings. The night shift earns only while the game is played |
| L10 workers never tire | Crew needs stay (D-31): thirst, toilet, tiredness, by day and by night. Nobody quits or gets hurt |

## Additions the Bible does not have

| Addition | Why |
|---|---|
| L9 second mess cabin, 16 seats | The mess has 26 seats; the crew cap is 31 at L9, 43 at L10, 45 at L11, 50 at L12 |
| L9, L11, L12 a WC and tap at each new building | Build rule 20: no vehicle lane between a worker and a tap or WC |
| L11 strip of field, 13 x 16 m, west of the forklift yard | No free plot is near the melt shop. Bible 14.5 lists no Level 11 land |

Seats are 42 in all from Level 9. At L12 up to 50 can be employed, so the night crew must eat at midnight and not at lunch, and
the L10 and L12 tests must show that every day worker gets a seat or a standing place.

## Targets that do not add up at Bible speeds (570 working seconds a day after lunch, 5 days)

| Charter line | One machine flat out | Needed | Way there |
|---|---|---|---|
| L9: 250 valves, 15 s each | 190 | 1.32x | Assembly speed upgrade; the first valve must come early on Monday |
| L11: 300 precision parts, 20 s each | 142 | 2.11x | Lathe precision upgrade and the night shift from L10 |

The simulator must show an average player finishing each charter within 20% of the target minutes. If upgrades do not close the
gap, ask the owner before changing a charter number. Prices for L9+ in `econ()` are placeholders and are tuned in the same runs.

## Level 9: Assembly Plant (Mon 8 - Fri 12 September 1975, $3.5M, 50 min)

- **Skip:** shed, racks, bench, east gate, second mess, WC and the coil bay's tin roof go up. Sign repainted "Iron Valley Industries".
- **Recipe:** 2 pipes + 1 tool = 1 valve, 15 s, 1 power, 1 operator (Doris Kemp). Count tags on both racks. The hint names the missing part.
- **Supply:** loaders take pipes and tools by trolley. Orders for plain pipes and tools must not starve the bench: each rack has a reserve level.
- **Conveyors:** three, on fixed anchors, 0.5 power per 10 m. Before each is laid the helper carries by hand.
- **Steel (added in the build, 22 Dec):** the merchant sends heavy coils from Level 9: 8 pipes or 12 tools a coil at the same price a pipe, lots of 4, 8 and 12; the bay holds 15; loaders move three at a time on a trolley. With light coils one 70-pipe order ate 18 coils and the bench stood waiting most of the day.
- **Days:** Mon first valve. Tue first conveyor. Wed Mr. Quill's insurance. Thu storm: roof sheet off, coil bay shut about half a day, Big Tom repairs; coils already at the mill still run. Fri Hollis Reed's valve order, pay day.
- **Choice:** insure or keep the premium. **Purchase:** storm shutters $70,000, repairs take half as long.
- **Charter:** $3.5M; 250 valves shipped; 3 conveyors; insurance taken; storm damage repaired; a full day with the bench never starved; reputation 78%.
- **Watch:** "insurance taken" must still be possible after Thursday, or a player who refuses can never finish. The storm never destroys a machine or stock.
- **Upgrades:** assembly speed, conveyor speed, intermediate racks, insurance cover.

## Level 10: Night Shift (Mon 5 - Fri 9 April 1976, $8M, 55 min)

- **Skip:** none of the buildings change. Towers go up on Monday in play. Beams must overlap over the pipe and crate machines.
- **Night:** at 17:00 choose "Walk the night shift" (3 minutes of play, then the rest behind the day book) or "Go home". Needs the agreement signed.
- **Handover:** day crew clock off, the Pellings clock on; nobody is on both shifts. A machine stopped mid-cycle keeps its work.
- **Money:** +25% night pay on its own line. The day book shows night output and cost. Both ways of spending the night must pay the same for the same crew.
- **Shift board:** day or night crew for each line, output and cost side by side. Friday: Saturday overtime.
- **Power:** floodlights on the mains; the generator covers them in a cut.
- **Purchase:** night canteen $160,000, night crew +5%. **Choice:** night shift or Saturday overtime.
- **Charter:** $8M; agreement signed; 3 night shifts; 3 machines at tier 3; a new 24-hour output record; reputation 80%.
- **Upgrades:** floodlight array, night crew speed, overtime rota, tier 3 refit.

## Level 11: Quality Lab (Mon 4 - Fri 8 October 1976, $18M, 50 min)

- **Skip:** the strip is bought and the lab, fence gap, gate, parts stand, WC and beam rack go up.
- **Making:** lathe 1 beam, 20 s, 1 power, 1 operator. Test rig 5 s, 1 power, 1 operator: Grade A, B or Reject.
- **Quality is never random without a reason:** worn tool, uncalibrated rig, poor steel or new operator, shown on the tag. The rig shows the reject range. Recalibrating takes 15 s.
- **Rejects:** reworked (one extra cycle) or back to the furnace at 50% scrap.
- **Orders:** premium orders take Grade A only and pay double.
- **Inspections:** Mr. Whitlow, twice a week, 60 s warning; checks open issues, power, unpaid bills. Pass +4; fail -4 and back next day.
- **Choice:** Grade A steel contract or calibration kit. **Purchase:** visitors' gallery $360,000, +2 more on a pass.
- **Charter:** $18M; 300 parts shipped; 10 premium orders; 3 inspections passed; under 5% rejects for a whole day; reputation 82%.
- **Watch:** the charter needs three passes, but the first visit is on Thursday and the week has five days. Proposal: after the first visit the player can ring Mr. Whitlow and book the next one, at most one a day.
- **Upgrades:** lathe precision, calibration kit, Grade A steel, test rig speed.

## Level 12: Export Depot (Mon 4 - Fri 8 April 1977, $45M, 50 min)

- **Skip:** Ashcombe Meadow is leased; terminal, siding, gate, hut and WC go up. The lease is its own line in the accounts.
- **Packing:** 10 goods to a container, 10 s, 1 power, 1 operator, doors open. Full boxes are sealed, numbered and stacked.
- **Crane:** lifts sealed boxes to the train. It stops for anyone below and in Tuesday's gale (one hour).
- **Export orders:** by train, 1.5x pay, 1.5x deadline. Three orders open at once.
- **Dispatch:** Hank Odell's hooks hold one card per lorry or train; the player may move one card to the top. Every container can be traced on them.
- **Days:** Mon first lift. Tue first container, Hank starts, gale. Wed three orders, first export train, second substation (+80). Thu MV Dunmore Star sails on the town map. Fri payment by telex, Act III ends.
- **Choice:** export or home orders in the three slots. **Purchase:** terminal floodlights $900,000, loading through the night shift.
- **Charter:** $45M; terminal built; dispatcher hired; 12 containers exported; second substation live; three orders open at once and all delivered, 5 times; reputation 84%.
- **Upgrades:** packer speed, container crane, dispatcher radio, second substation.

## Order of work for each level

1. Models in Blender, each under 400 KiB, looked at before use.
2. Layout and walking network from `act3_layout.json`; `layout_lint` and `solid_audit` modes for the level.
3. Systems, story days, charter, upgrades and accounts.
4. The level's own test, including unlocks, a saved game reloaded at every step, and a player who refuses every offer.
5. Simulator run for time and money, then the full regressions for Levels 1-8.
6. HANDOFF, Addendum, package, push, and pictures to the owner. Only then the next level.

Builds: 0.59 Level 9, 0.60 Level 10, 0.61 Level 11, 0.62 Level 12.
