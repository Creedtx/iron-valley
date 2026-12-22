# Act IV build spec: Levels 13-16

Status: **approved by the owner on 22 Dec 2026** (the eight maps, the extra land and buildings, the three timing changes, Level 15 from 14 April 1980, no offline earnings). Build 0.63 is in progress.

Pictures: `act4_overview.png`, `level13_bridge.png`, `level13_plan.png`, `level14_plan.png`, `level15_plan.png`, `level15_ironhill.png`,
`level16_airfield.png`, `level16_square.png`.
Numbers: `act4_layout.json` holds every footprint, fence, gate, door, vehicle path, work spot, WC, mess seat and free-placement zone.
The pictures and the checks both read it, and the game must be built from it.

## How the layout is checked

    node tools/plan_act4_base.mjs <url> <baseDir> <Level 12 save> -46 -30 66 34 24   # the finished Level 12 works from above
    python3 tools/plan_act4.py <baseDir>                                              # must say PLAN CLEAN
    python3 tools/plan_act4.py <baseDir> --prove                                      # breaks the plan 20 ways; all must be caught
    python3 tools/plan_act4_sums.py                                                   # can each charter be finished in its days?
    python3 tools/plan_act4_draw.py <baseDir> plans                                   # redraw after any change

Results on 22 Dec 2026: PLAN CLEAN; 20 of 20 faults caught.

It checks, for every site at every level: nothing stands in anything else or in the river; the ground each vehicle really sweeps
(trailers cut corners) is clear, on its whole way in **and** out; bends and doors are wide enough, with the load; every work spot can be walked to, with a trolley
where one is used; every worker reaches a WC and tap without stepping on a forklift lane or the test track; nobody works on a
vehicle's way; shut gates really shut; plots not open yet are closed all round; the mess seats the day crew; and 60 random legal
layouts per free-placement zone all work.

It does **not** check queues, moving traffic, faults, prices, looks or speed on a phone. Those are tested in the game.

## Decisions wanted from the owner

1. The eight maps.
2. Land and buildings the Bible does not have (table below).
3. Three timing changes (engine line, first Tarn, ford test). No charter number changes.
4. Level 15 moved one week later, to Mon 14 - Mon 21 April 1980. 7 April 1980 was Easter Monday, a bank holiday.

## Where the owner's rules replace the Bible

| Bible | Built instead |
|---|---|
| Sam Whitaker runs plant 2 "including offline" | No offline earnings. Every site earns only while the game is played |
| Workers never tire | Crew needs stay (D-31) at every site: thirst, toilet, tiredness. Nobody quits or gets hurt |
| "Staff state survives offline time" | The game stops when it is closed and carries on from the same second |

## Additions the Bible does not have

| Addition | Why |
|---|---|
| L13 strip 5.6 x 20 m west of the lab, for the shuttle | The Bible gives the shuttle no stand at plant 1. Beams are 3.6 m long and cannot leave by the forklift yard's gate; the beam truck already comes this far |
| L13 mess at plant 2, 24 seats, 48 from L14 | Day crew there is 21, 28 and 45. The plant 1 mess is 100 m away over the bridge |
| L16 mess at the airfield, 24 seats, and a crew room at the hangar, 8 seats | The hangar, tower and jet test posts were 85 s from the mess; now nobody walks more than 45 s |
| A WC and tap at every row and gate | Build rule 20: no vehicle lane between a worker and a tap or WC |
| L14 path along the river bank, 48 m, from the ford to Bridge Road | Only 6.9 m lies between our back fence and the water, too little to turn round in |
| L15 hill 16 m wider to the west, with a road right round | A 10 m low-loader cannot turn in the yard, and must not back over a railway |
| L13 heavy lorries use the west end of Mill Road | They cannot take the bend from the east without hitting a pole, and they stay clear of the works' gates |
| L15 low-loader x 2 | Tanks do not drive on public roads. With one, the last tank passes only on Monday at 13:33. One unloads while the other is on the road |
| The kiln chimney kept | Plant 2's landmark, so the player always knows which site is on screen |

## Places where the Bible disagrees with itself

| Bible | Problem | Built |
|---|---|---|
| Krane makes track sets and rotor sets, offered at L13 | Track sets start at L15, rotor sets at L16 | At L13-14 his yard makes frames for lorries and bulldozers, then track sets, then rotor sets. Same 20% of the contract's profit, still ends on any Friday |
| Krane's offer comes on the last Monday | It is also L13's strategic choice | The offer is made on Monday and works from the next contract on, in L13 or L14. Saying no is a full answer: "build the capacity yourself" |
| Vetting takes one day | The engine line must run on Monday | Sam's first crew was hired and vetted during the skip. Later hires wait one day |
| "The first Big Tom goes to work in the tank hall"; charter: 10 delivered | The works keeps cranes | 12 are built: tank hall, Ironhill, and 10 sold |
| "Shuttle moves 500 loads" | 500 lorry trips cannot fit in six days | One load is one item carried over the bridge, either way |
| 60 engines | The vehicles need only 20 | The other 40 are sold on open orders |
| Research and grandstand are optional | "2 research projects" is a charter line | The project time is short enough that any two, on any path, finish by Friday |

## Targets checked second by second

Material flow only: no walking, faults or weather. The real pacing run must still show an average player finishing within 20% of 60 minutes.

| Charter line | As the Bible has it | Proposed |
|---|---|---|
| L13: 60 engines | last Monday 15:29 | Friday 07:57: engine line opens Monday noon, not Tuesday; two more lathe speed steps |
| L13: 500 loads | last Monday 08:44 | Friday 08:21: shuttle grows 12, 16, 20, 24 items |
| L13: 10 Abels, 10 Dunmores tested | Thu 10:09, Mon 09:19 | the same |
| L14: 300 plates | Friday 09:56 | the same |
| L14: 20 Tarns | **not possible, 17 built** | Monday 08:00: first Tarn Thursday afternoon, not Friday |
| L14: 20 Tarns over the ford | **not possible one by one** on the last Monday | Monday 13:00: they swim across in fives, one batch at a time |
| L15: 12 Big Toms | Wednesday 15:34 | the same |
| L15: 10 Ironhills pass the course | Monday 13:33 | Monday 09:02: second low-loader and two hall speed steps |
| L16: ten Mallorys for the Founder | about two days of lathe work | the same |

- **Lathe:** precision parts are the one thing every level is short of. The lathe gets two more speed steps at L13, like other machines that are upgraded again later.
- **Money:** rough sums put L15 about 15% short of $600M at present prices. The L13-16 price table in `econ()` is a placeholder and is tuned in the pacing runs, not by changing a goal.
- **Power:** need stays far below supply at every site. The power station's real benefit is no more board bill, so the office must show that saving.

## How six places run on a phone

- **One world, one coordinate system.** Plant 1, plant 2, the power station, Ironhill and the airfield stand where the overview shows them. You can walk or drive over the bridge. A Sites button takes you there at once. The town square is a scene of its own, reached by car.
- **Only the site you stand in is drawn.** The others keep working with the very same code, only without animation, labels, effects or sounds, so a site gives the same results watched or not (changed on 22 Dec 2026 from a separate set of sums: the box grid of `game/boxes.js` made one step half as dear, so the real thing can run). Shared pieces (bridge, shuttle, road traffic) belong to both sides.
- **Same rules, same result.** A site that is not on screen must make the same goods and money as one that is. The test runs one hour both ways and allows 3% difference; stock must match to the item.
- **Each site loads its own models and sounds,** the first time it is needed, with the gate or the car journey covering the wait. No model over 400 KiB. No site is loaded before its level.
- **Drawing budget.** The Bible asks for under 120 draw calls a site. Plant 1 measures 372-434 today, so it already misses. New sites are built from merged walls, instanced racks and one shared set of materials: the aim is the Bible's 120, and a test fails above 200. Bringing plant 1 down is its own job, started in 0.63.
- **Save size.** The Level 12 save is 46 KiB and the limit for the last save on closing is 64 KiB. Four more levels fit only if old logs are cut to the last four weeks and racks are saved as counts. A test fails the build above 60 KiB.
- **Town map** grows south to show the bridge, plant 2 and the airfield. Trips and rumours to the old places keep their distances.
- **Office:** Sites and Defence tabs from L13, Research from L15. Each site shows a daily report card, and the cards add up to the company's own accounts to the dollar.

## Defence rules for all four levels (Bible 11)

- No combat, targets, firing, explosions, casualties or war scenes. Machines are built, tested and handed over. All names invented.
- **Contract:** fixed price, shown before signing. 20% on signing, 50% spread over the batches, 30% on the last batch. Batches of 5 lorries or carriers, 2 tanks, 1 aircraft. One contract open at L13, two at L15, three at L16.
- **Acceptance:** each unit is tested. A Grade B part sends it back for one rework cycle, and the tag says which part.
- **Late batch:** 10% less and 3 reputation. **Giving up:** 6 reputation and the unspent deposit goes back. The line never closes.
- **Security:** Respected reputation (80%), trading licence and a passed audit. A failed spot check stops new orders for one day only.
- **Test track, ford, course and runway:** gates shut before anything moves. The gate waits for anyone inside; a vehicle never starts with a person on its way.

## Level 13: Second Plant, Heavy Works (Mon 6 - Mon 13 March 1978, $110M, 60 min)

- **Skip:** ten months. The bridge is built and the old brickworks cleared: fence, gate, track, low bay, mess, drawing office, Row 2 west and the vehicle hall. The kiln grounds stay fenced off.
- **Making:** Ashford Six, 2 valves + 4 parts, 45 s, 2 operators. Frame, 4 beams, 30 s, 3 operators. Abel, engine + frame, 60 s. Dunmore, engine + 3 beams + 6 pipes, 60 s, 3 operators.
- **Shuttle:** loads what plant 2 is shortest of, gives way at the crossroads, brings sold engines back. The player can put one item first. Goods on the lorry are counted as on the lorry, never in two places.
- **Sam Whitaker:** fills posts, services machines, orders the shuttle. Asks before spending over a limit the player sets.
- **Days:** Mon mayor, ribbon, band, first crossing; engine line at noon. Tue first engine on the test stand. Wed press arrives; first Abel, which you may drive into the gravel heap. Thu Major Reece, the security walk, the river rises. Fri first Dunmore and Mickey Flynn's lap; pay day at both sites. Mon convoy takes five lorries, drivers sign with Len Barlow; Krane's offer.
- **Flood:** the low bay's river side shuts until the sandbags are laid. The shuttle still unloads at the west door, at half speed. No test laps that day. **Purchase:** sandbag store $2.2M, no slow-down.
- **Charter:** $110M; plant 2 under its manager; 60 engines; 10 Abels delivered; clearance; 10 Dunmores accepted; 500 loads; reputation 86%.
- **Upgrades:** engine line speed, shuttle lorries, secure store, test track surface; two more lathe speed steps.
- **Watch:** a failed audit can be repeated the next day, or a player who fails it could never finish. The mayor's crowd must not stand on the shuttle's way.

## Level 14: Automated Line (Mon 8 - Mon 15 January 1979, $260M, 60 min)

- **Skip:** ten months. Plate mill, robot weld cell, battery house, river gate, ford ramps and the recovery tractor go up; the mess grows to 48 seats.
- **Making:** plate, 1 beam into 2, 8 s, 2 operators. Hull, 6 plates, robot weld 40 s. Tarn, hull + engine + 4 parts, 60 s.
- **Robot cell:** takes the operator's post on the chosen line (engines, plate mill or lathe). The sign on the cell shows what it does and what still needs a person: feeding, servicing, a technician. Nobody is laid off; the freed operator picks a new post.
- **Faults:** each shows on the panel, a technician clears it, and there is always one technician who can. "No fault open at the end of a day" is checked at 17:00 and can be earned on any day.
- **Days:** Mon Dr. Cole and the crates. Tue blizzard; you guide the first weld; Tommy Pryce becomes a technician. Wed plate mill. Thu weld cell, battery bank, first Tarn in the afternoon. Fri pay day. Mon the ford: first Tarn alone with Major Reece watching, then batches of five. They climb out behind our offices and drive home along the river bank and over the bridge, giving way to the shuttle.
- **Blizzard:** lorries slow, doors blocked by snow; stock at plant 2 must last the day. **Purchase:** heated doors $5.2M.
- **Charter:** $260M; one line fully robotic; 2 technicians; 300 plates; 20 Tarns accepted; battery bank; no robot fault left open at a day's end; reputation 88%.
- **Upgrades:** robot speed, weld cell reach, plate mill rolls, battery bank.
- **Watch:** the river is only for the Tarn. Nobody else, Bolt included, can walk in from either ramp.

## Level 15: Industrial Group (April 1980, six days, $600M, 60 min)

- **Skip:** fifteen months. Track shop, turret line, tank hall, research office, power station shell, Ironhill Lane, the level crossing and the proving ground go up. Abel Thorne has sold the hill.
- **Making:** Big Tom, engine + 6 beams + 2 parts, 75 s. Tank hull, 8 plates, 60 s robot weld. Turret, 4 plates + 2 parts, 45 s. Tracks, 4 beams + 6 parts, 40 s. Ironhill, all of these + 2 engines, 120 s, 4 operators.
- **Ironhill:** the low-loader waits for the train at the crossing. One tank on the course at a time. Mickey drives, or you do, 40 s; skipping costs nothing. A thrown track: Big Tom, 20 s.
- **Leaving:** tanks drive up the ramp and along the flat wagons, four to a train, and are chained down.
- **Research:** four paths of four projects, one at a time. Payback shown first. Changing path pauses a project, never resets it. No level, product or contract ever needs one.
- **Peg Rourke** runs plant 1 under the same limits as Sam. The owner can still do every job by hand.
- **Days:** Mon research office. Tue first Big Tom, to the tank hall. Wed track shop and turret line. Thu first Ironhill, you lower the turret; downpour. Fri proving ground, a thrown track, pay day. Mon power station opens; first train of tanks.
- **Purchase:** grandstand $12M, +1 reputation for each passed tank.
- **Charter:** $600M; research office; 2 projects; 10 Big Toms delivered; 10 Ironhills pass; power station live; reputation 90%.
- **Upgrades:** heavy press force, course, turbines, research desks.
- **Watch:** thrown tracks and mud must never stop the tenth tank passing on Monday. The spectators have their own gate and path and never cross the course.

## Level 16: Iron Valley Corporation (from Mon 2 March 1981, open-ended)

- **Skip:** eleven months. The airfield and headquarters are built. The sign becomes "Iron Valley Corporation"; name and livery come from presets.
- **Making:** jet engine, 8 Grade A parts + 2 sheets, 60 s. Mallory, 12 sheets + engine + 6 parts, 120 s. Ashcombe, 10 sheets + engine + rotor set, 100 s. Founder, 16 sheets + 2 engines + avionics, 180 s, after ten Mallorys.
- **Days:** Mon headquarters, Gus, the third letter. Tue aluminium by rail, first airframe. Wed you drop the flag; Captain Hale flies a circuit. Thu the Ashcombe hovers. Fri pay day; the endless board opens.
- **After the first week:** a new contract series every Monday from five kinds, each solvable with what is unlocked. Bronze, silver and gold for output, quality, power, uptime and delivery. Personal records. Town projects that change the square. County Show and Air Show weekends, moved a day by fog or a gale.
- **Banner:** "All 16 levels complete — contracts continue."
- **Upgrades:** the four endless ones, plus hangar bays, jig speed and runway lights in three steps each.
- **Watch:** aircraft tow and taxi with wings on, so nothing may be placed in the way: the hangar, jigs and apron are fixed. Prices grow forever, so money must be tested up to a year of play without rounding faults.

## Order of work for each level

1. Models in Blender, each under 400 KiB, looked at before use.
2. The site from `act4_layout.json`; `layout_lint`, `solid_audit` and the walking network for that site.
3. Systems, story days, charter, upgrades, accounts, sounds.
4. The level's own test: every unlock, a saved game reloaded at every step, a player who refuses every offer, a player who does nothing, and the off-screen site against the on-screen one.
5. Pacing run for time and money, then the regressions for Levels 1-12.
6. HANDOFF, Addendum, package, push, and pictures to the owner. Only then the next level.

Builds: 0.63 the sites system and the bridge, 0.64 Level 13, 0.65 Level 14, 0.66 Level 15, 0.67 Level 16. The sites system comes first and
alone, because every later level stands on it and Levels 1-12 must play exactly as before with it in.
