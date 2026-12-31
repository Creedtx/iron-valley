# Handover: where Iron Valley stands (31 Dec 2026, build 0.86: the round sign calls the owner only to a job that needs him and that nobody of the crew does; the charter of every level from 1 to 15 also asks for everything unlocked and everything upgraded, and a level may take as long as it takes; no ring, circle or spot on the ground at any level, a sign with words or the thing's own card says what a place is for; one round blue marker alone shows where to go; one system for everything that guides and names: four forms of a sign, prices painted on their plates, boards at the top half as high; the arrow at the owner's feet leads the real way to the next job, also with full hands, and a text that explains is shown once and never again; nobody is held up on their way and every vehicle's body is solid, moving or parked; a board that says "stand here" goes away while the owner stands there; rings and arrows only where there is something to do now; whoever moves walks, price plates stay until they are paid for; the Ashford Trust is complete: its land, the Trust Lodge and the workers' bus from Level 8, the dispensary and the late bus from Level 10, the hospital from Level 13, the Trust School from Level 14; nothing stands in the valley that the owner has not paid for and seen built; no vehicle drives through anything, everybody takes the shortest sensible way, tools held by the shaft, messages once; a machine that is not running stands still; the dog never sticks, rain stops at every roof, material at half stock; all 16 levels are built)

Read this first when continuing in a new session.

## Before building Levels 9-16
Read the Bible Addendum (https://claude.ai/artifact/HRZiBVHUvRCSEDexVex18G): **Build rules for Levels 9-16** (20 rules,
each with the Level 1-8 bug that taught it and the check that proves it) and **Release checks for every new level**
(eight, in order). A bug that comes back twice becomes a new row there.

**Act III (Levels 9-12): the owner approved the four maps, the extra Level 11 land and the bookable inspections on
22 Dec 2026. Act III is complete: Levels 9 (build 0.59), 10 (0.60), 11 (0.61) and 12 (0.62) are built. Next is Act IV, Levels 13 to 16: the maps and `plans/act4_build_spec.md` were approved by the owner on 22 Dec 2026; builds 0.63 (sites and the bridge), 0.64 (Level 13), 0.65 (Level 14), 0.66 (Level 15) and 0.67 (Level 16) are built: the whole story of 16 levels stands. Checks: `tools/plan_act4.py` (also `--prove`), `tools/plan_act4_sums.py`; redraw with `tools/plan_act4_draw.py`.** Read `plans/act3_build_spec.md` first. The build reads its numbers from `plans/act3_layout.json`; after any change run `tools/plan_act3.py` for all three
beam store zones (A, B, C) and redraw with `tools/plan_act3_draw.py`.

## First job in the new session
1. The code is on GitHub: `Creedtx/iron-valley` (public), branch `claude/iron-valley-github-setup-yn6f5j`
   (the default branch). Work and push there.
2. Every push of game changes must also rebuild `dist/phone` (`node tools/package.mjs`): the user plays the phone
   copy through Termux (`cd ~/iron-valley && git pull; cd dist/phone && python -m http.server 8080`).
3. `cd tools && npm install` (three 0.170.0, puppeteer-core, esbuild, eslint, @fontsource fonts).

## What the game is
Iron Valley: Factory Rising, a 1973 idle factory game in three.js for YouTube Playables. The user owns a master
Gameplay Bible, now a Claude Doc at v1.4 (https://claude.ai/artifact/N96Ctn22YPsAps1dRZiAPd) and concept images for levels 1-4; the game must follow them, period-correct for 1973.
A Claude Doc "Iron Valley — Bible Addendum: Gus, Supplies and the Farewell" records every rule added since:
https://claude.ai/artifact/HRZiBVHUvRCSEDexVex18G

## Where things are
| Path | What |
|---|---|
| `game/` | The game as published to the preview artifact (index.html has no <head>: the artifact host wraps it) |
| `game/game.js` | All game code (~4,700 lines); `game/progression.js` levels, upgrades, roles |
| `game/works.js` | What the owner pays for and sees built, Levels 8 to 16 (0.73): the list (`WORKS`, `JOBS`), plots, price boards, the men, the cover over what is not there yet. A new building is a line here. |
| `game/trust.js`, `game/bus.js` | The Ashford Trust (0.74, 0.75): its ground, the lodge, the dispensary, its people, deed and Finance page; the workers' bus with its day, its stops and the queue at its door |
| `game/way.js`, `heed.js`, `tools.js` | How everybody finds a way; whoever drives and whoever walks; tools in the hand (0.72). `boxes.js`: everything solid. Rules for the whole game live here: a new vehicle, tool or thing in the way is added to them, never given a rule of its own |
| `blender/` | Blender Python that generates every model (`python3 build.py --only <module>`), `assets/*.py` |
| `models/*.glb` | Built models; `python3 tools/pack_viewer.py && cp viewer/models.js game/models.js` packs them for the artifact |
| `tools/package.mjs` | Lints, then builds `dist/playables/` (YouTube Playables) and `dist/phone/` (offline phone copy) |
| `dist/phone/` | Offline copy the user runs on the phone from Termux (`python -m http.server 8080`) |
| `tools/ws.sh <test.mjs> <url> ...` | Runs a headless-Chrome test with its own server on :8765 serving `game/` |
| `tools/layout_lint.mjs` | Checks every placed object against keep-clear zones (ramp, dock, bays, gates, lane, work spots) |
| `tools/solid_audit.mjs` | Finds every place a walker could stand inside something solid (5 cm grid at body height); `col_near.mjs` lists the boxes and spots near a point |

Preview artifact (the user plays this): https://claude.ai/artifact/Bgy9pgXzhBNAiqxpS8oXGe
Publish = copy game/{game.js,index.html,progression.js,models.js} to preview/ and publish preview/index.html with
those three files. The preview runs levels 1-4 on the "wide yard" (PREVIEW = true, MAX_LEVEL 4).

## Next: "The Ashford Trust" (the owner's idea; taken up again 26 Dec 2026)
A Trust hospital, a Trust school and a bus for the workers, run by office staff. **Decided by the owner:** step by step from Level 8; on the green land between the offices and the airfield; a fixed price to build and a share of the profit to run; Gus is chairman.
- **The map** (`plans/trust_plan.png`, drawn by `tools/plan_trust_draw.py`), the prices, the 5 % share and the effects are **approved by the owner (26 Dec 2026)**; Level 8's part is build 0.74, Level 10's build 0.75; the hospital (13) and the school (14) follow when the owner says so. Ground x 31.4 to 93, z 19.4 to 40, south of Mill Road; a drive loop in at x 73.5, out at x 36.5. Level 8: Trust Lodge and bus stand; 10: dispensary and late bus; 13: hospital with 12 beds; 14: Trust School.
- **Approved:** land about $40,000, lodge $50,000, bus $45,000; dispensary $600,000, late bus $100,000; hospital $9 million; school $18 million; 5 % of each week's profit, nothing in a week without one. Bus: the crew on time in any weather; dispensary: breaks restore more; hospital: reputation; school: quicker, cheaper training.
- A Trust Secretary, a Matron and a transport clerk are new; Mr. Alder is headmaster; Harold and Margaret help from the office. Nobody is hurt at work (D-31), no punishment when money is short, no daily chores, the bus follows the lorries' road rules (`HEED`), every building is a work of `works.js`.
- Mill Road is drawn only to x 75 before Level 16: draw it further east first. A Level 16 save already takes about 58 of 64 KB: make room first.

## Build 0.86: the sign only for a job that is his; the charter asks for everything (tests: `IV_SAVES=<folder with save_l1..l15.json> node tools/calls086.mjs <url> <outDir> <level>` and `tools/charter086.mjs <url> <outDir> <level>`; Level 1 needs no save)
The player, with a picture of 0.85 (Level 2, the operator at the crate machine, the loader feeding it, the round sign at the planks: "Lend a hand"): "indicator for wrong/unknown locations still there ... why unknown jobs come like where no need but indicator show us to go there"; and "u must bound charter of each level with unlocked everything and upgrade everything from relative level". Later the same day: "no problem if level complete beyond the time limit, no restrictions for time limit now".
- **Rule: the line and the round sign call the owner only to a job that waits for him and that nobody on the payroll does.** Who else does it stands in one table, `CREW_DOES` (`game.js`): blade (mechanic), load and bench (loaders), delivery note and looking after people and machines (supervisor). A line asks `mine('<job>')`. **A new line with a place needs a reason in the list `HIS` of `calls086`,** or the test fails; the test also lets every works run with a full crew and an owner who does nothing.
- **Measured on 0.85 with an owner who stands still:** the blunt blade called him for 323 to 751 s of a level on Levels 4 to 16, with a mechanic on the payroll. Now a blunt blade is the mechanic's job (`serviceTarget`, `fitBlade`), he takes about three seconds over it, however good he is, so that one sees it, and the saw stands meanwhile. Without a mechanic it is the owner's as before.
- **Loading** calls him only when the loaders cannot carry it in time any more (`lateLoad`, from `planFor`), and the line says so.
- **Gone from the line, still there at the thing itself:** feed planks (the machine's card says "If you like to help"), take a trolley, the ice-cream van, Ma Pelling's mug, Ironhill's test lap, sandbags, robot crates, the first Abel. What he may do is told there; what he has to do is told in the line.
- **To the car for new work** (Levels 1 and 2) only for the very first trip, or when the phone will not ring for a minute or more (`callGap() - callT`).
- **A customer's goods are fetched from one place** (`gateSrc`, remembered in `walker.src`): the sign jumped between the pallet and the warehouse.
- **The charter:** two more lines on Levels 1 to 15, "Unlock everything at this level" and "Upgrade everything at this level", from `goals.js`. They count from the very lists the game sells from (`PADS`, `PLOTS`, `UPGRADES`, `REFIT`, dairy plot, beam store, second substation, Trust buildings), so **whatever a later build adds is asked for by itself**. Every level counts from 0 (`S.goal`); what an older save left out on earlier levels is asked for as well. Not asked for: staff, training, research, adverts, and the fixed-price supply without Dolores Marsh's contract. Level 16 has no charter.
- The charter's page lists what is missing (six rows and "and N more"), each with its price or what it waits for ("After the counter bell"), and a button: "Show me" leads the round sign to that plate (`goalPick`, before any plate the level recommends), "Go to" opens the page. The line in the picture names the next improvement he can well afford, but not while a machine the level is about waits for its money.
- **A name comes up only when its place has been free for a moment** (`RULE.free` in `signs.js`): in a crowd one flashed up for a single picture. The card carries no `call` class any more (that is the small sign's).
- **No time limit on a level any more** (the owner, 31 Dec 2026): `sim.mjs` checks that a level can be completed and only tells how long it took. The goals and prices are as they were.
- `sim.mjs` buys everything now (small plates, all refits, Trust) and hires as soon as it can pay; it does not feed planks any more. Its times from a works with nothing left over: Level 1 35 minutes, 2 26, 3 74, 4 42, 5 67, 6 38, 7 49, 8 62, 9 50, 10 60, 11 72, 12 55, 13 80, 14 67, 15 73 (the Bible reckoned with 30, 30, 40, 40, 50, 40, 50, 50, 50, 55, 50, 55, 60, 60, 60). Level 3 is long because the steps of surge, tools, fuel and supply moved there from Level 1 sell for $57,530 on a goal of $35,000; Level 11 waits for Mr. Whitlow's inspections. In none of the fifteen plays did the sign lead to something the crew does.
- **State at release** (31 Dec 2026): 434 checks on Levels 1 to 16 (`calls086`, `charter086`, `signs083`, `rings085` and `pin084` on every level and all the older ones), 426 passed at once. The eight misses: a card with a stray class at dock 2 and a name that flashed up (`signs083` 14 and 15, both real, repaired); four older checks that asked for calls that are gone on purpose or counted the charter's lines (`fixes040` ice-cream van, `level11 c` rig, `level14 a` robot crates, `level9 a` bench); `calls086 6` (its own scene); `bugs078 boards 1` (a story card lay over the picture; it closes cards now). On the final code the first 122 again, all passed, and the adapted ones. `calls086` fails on 0.85 at Levels 1, 3 and 5, `charter086` at 2 and 9. Long plays of all fifteen levels with a charter, clean, no vehicle helped out of a jam. Film test 114 of 114. The phone copy ran with six saves and no errors. Lint clean.

## Build 0.85: no ring on the ground, at any level (test: `IV_SAVES=<folder with save_l1..l15.json> node tools/rings085.mjs <url> <outDir> <level>`; Level 1 needs no save)
The player, with three pictures of 0.83 and 0.84, for the fourth time (0.78, 0.79, 0.82 before): "on many places some wrong circle rings show us which totally unknown and don't have job that rings, look carefully, systematically and comprehensively where we get that bug". The builds before only corrected **when** a ring lit up. The bug was the ring itself: a circle has no words.
- **Measured on 0.84, long plays of all 16 levels:** the ring at the car was lit 47,300 s, round the stray dog 44,700, at Rusty's stall 42,000, at the two order boards 59,700, at Gus's desk 23,500; the photograph's ring 40 s each time, with its message long gone and nobody lined up. The three in the pictures: a ring of light at a bare work stand (feed planks, park the trolley) and the photograph's.
- **Rule: nothing round lies on the ground, whatever happens there.** `M.ring(id, x, z)` makes a *place* (an empty group and a switch), it draws nothing; `prog.userData.f` is how far the job there has come. What a place is for is said in one of these ways, and never by a shape alone:
  1. the next step: the round marker, its tip on the very spot;
  2. something calls him (dog, ice van, wages, wagons to sign for, a robot to unpack): a note **with words** over the thing (`RING[id].n`, shown at once, gone after 40 s when read, back within five metres);
  3. something that is just there (car, stall, order board, zones, Gus's desk): its card opens when he comes near (`say`, `line`, `p`);
  4. a job that takes a moment: the round sign over his head fills up (`holdNow`, `GUIDE.pinAt({f})`, `#pin.hold`).
- **A new place needs a line in `RING`** (`game.js`) with its words; `rings085` fails on a place without words, on any `RingGeometry` in the code but the clock's rim, the rainbow and the helicopter's pad, and on any flat ring or disc lying near the ground. No sign without a word either ("!" over a visitor is "Say hello" now).
- **Beside it is enough.** Without a ring nobody stands on the exact spot, so every place works from `NEAR_M` = 0.9 m while he stands still (it was 0.55 to 0.75). The desk opens at once at 0.6 m and beside it when he stops there, and again only after he has been away. **Two places close together: the nearer one is meant** (`nearestPlace`; Level 8: signing for the wagons and zone A are 1.4 m apart, the zone's page came up instead). A work stand (crate machine, feed) still wants 0.6 m, for there he *works*.
- **The photograph takes itself** (`milestonePhoto`, `updatePhoto`): the crew looks up wherever they are, "Cheese!", a flash, the picture hangs in the office. No place, no waiting, nothing left over (old saves drop `S.photo.until`).
- **A supervisor's reach** is shown by "+15%" over each worker in it, not by a circle (`showZone`). The phone rings on the desk without circles in the air. Rain makes wet dots, not little rings. The painted circle on the school's playground is gone; hopscotch stays.
- Don't bring back: `ringPics`, `ringGoal`, `GUIDE.spot`, `deskRings`, `zoneRing`, `PHOTO_AT`. The names `M.rings`, `ringOn`, `ringsOn` stayed (the later levels and the tests use them); they are places now. `DOOR_COL` and the colours in `M.ring(...)` have no effect any more.
- `marks079 rings` now stands 0.7 m beside every place and wants something to happen; it found the desk and Gus's desk too narrow.
- **What ends or sends something wants him to have come to it** (`n.came` at the night clock): at the change of shifts he stands half a metre from the clock, and with the wider reach the night was over as it began (`trust077 evening`).
- **While he is at something its card is away** (`placeSign`: `holdNow`), or "The delivery note" flashed up for 0.8 s; and no button of the screen is lit then (`officeMark`): one mark at a time.
- **A card steps out of the way of the round sign**: a little to the side, else over it, only then under it, where it lay on the owner and his car (`signs.js`).
- The guide sends him to the order board only when an order hangs there (found by a long play of 0.84 at Level 15: valve pallet full, board empty).
- **State at release** (30 Dec 2026): 402 checks on Levels 1 to 16 (`rings085`, `pin084`, `signs083` on every level and all the older ones), 397 passed at once. The five misses: the night clock, the flashing card and the two marks at a time (all three real, described above), `marks079 here 1` (asked for the old ring of light) and `walk081 posts 14` (a story card came up in the middle: nothing moves while a card is open; the test closes it now). On the final code 267 checks of everything that has to do with signs, places, the evening and walking, all passed. Long plays, clean: Level 4 in 45 minutes, Level 13 in 71; Level 8 in 61 (the slow one of its two humps, see 0.74; 0.84 has 61 with the same save). Film test 114 of 114. The phone copy ran with six saves and no errors. `rings085` fails on 0.84 with 18 to 23 different rings and discs on the ground at Levels 1 and 4.

## Build 0.84: no strip on the ground, the round marker alone leads (tests: `IV_SAVES=<folder with save_l1..l15.json> node tools/pin084.mjs <url> <outDir> <level>`, `tools/fork084.mjs <url> <outDir> <level 5..16>`; Level 1 needs no save)
The player, with a picture of 0.83: "now better, now just remove that strip line, i don't want this line, because we already have icon circle arrow which already identify direction".
- **The strip is gone on all levels** (mesh, shader, `GUIDE.way`, chevrons). What is said below in 0.83 about the way on the ground no longer holds; do not bring it back. What is left: the marker (`#pin`), and the ring of light at a bare work stand. `signs083` compares the picture with and without a job: nothing on the ground may differ.
- **So the marker has to be enough by itself. The rule:** it stands over the job when the job and the whole way to it are in the picture (`pinOver`: with a gate outside the picture the way out comes first; 40 pixels of play and 0.7 s, so it does not jump back and forth). Else it waits at the edge, and **its tip looks along ground he can walk on now** (`wayAim`: the furthest point of the way, nine metres at most, that he can reach in a straight line with his shoulders free, 0.26 m; right by a corner `foot.a`). As he comes round the corner it slides on with him. The first try, the marker where the way leaves the picture, sent him against a fence.
- **`GUIDE.path` is the whole way**, over every gateway (`L13.via`), not only to the next one.
- **`pin084` plays somebody who knows nothing but the picture:** at the edge he walks blindly where the tip looks, over the job he goes there. Led wrong, standing, a long way round, marker out of the picture: all of it fails. The eye looks down aslant, so a direction in the picture is not the same direction on the ground.
- **The camera showed the way too late** when he walked home from Plant 2: he went up under the boards at the top without seeing the bridge (`camBox` in `level13.js` has a piece for the bridge now).
- **No second sign on the goal while the marker waits at the edge** (`SIGNS.end` gets `guideTo.at` whenever there is a guide): "Blunt blade" flashed for 0.1 s.
- **A rough answer never takes the place of a good way** (`footWay`: `foot.good`, `foot.rough`): `w.todo` (no search left in this moment) and `w.cut` (no way this moment) are a straight line through the wall. It was kept for five seconds; now the good way stays and it is asked again at once.
- **The forklift shut the owner in at dock 1** (found by `pin084 16`, in 0.83 and before as well): it rolls down the ramp to the lorry while he is loading there, and he stands in a corner whose only way out it fills. (1) It stopped 18 cm short of its place, for he counted as "in front" while he pushed past its side: **who stands beside the body, between tail and forks, is not in its way when it goes straight** (`forkYield`, `forkMove`). (2) Its backing off after six seconds never began on the ramp, for the ramp's own box counted as a wall behind it: **it goes back the way it came** (`forkTrail`, `forkRetrace`: its last six metres, the points of its way included), after three seconds when it stands in the owner's only way out.
- **A test that depends on luck proves nothing:** which job the forklift was on when `pin084` came by changed from run to run (one failure in three, then eight passes on code that was still wrong). `fork084` sets the scene itself; 0.83 fails both its parts at every level.
- **State at release** (30 Dec 2026), all on the final code: 386 checks on Levels 1 to 16 (`pin084` and `signs083` on every level, `fork084` on 5, 8, 12, 16, `marks079 edge` on 1, 3, 5, 9, 13, 16, and the 360 older ones), 382 passed at once. The four misses: `signs083` at 6 and 11 (its own control: he still sat in the car, a card came up in the middle), `guide082 way` at 5 (he waited 4.1 s while the forklift unloaded twelve crates in the only gap: that time is no longer counted, everything else is), `l12i` out of time under load (passes with 1900 s). Repeated, all four pass. Long plays, clean, no vehicle helped out of a jam: Level 5: 50 minutes; Level 8: 47, 49, 50, 60, 60 (0.83: 47, 48; the two humps are old, see 0.74); Level 13: 70. Film test 114 of 114. Lint clean.

## Build 0.83: one way, one marker, four signs, half the boards (test: `IV_SAVES=<folder with save_l1..l15.json> node tools/signs083.mjs <url> <outDir> <level>`; Level 1 needs no save)
The player, with a video of 0.82 at Level 1: "totally un-professional ... I don't want small yellow arrows which look pathetic, also look gate pad for trade, different types label show ... do it systematically and comprehensively, full authority". Measured on 0.82 with the new test: the boards at the top took 41 to 45 % of a phone's height, 39 different signs lay under them at Level 5, a machine's board changed its words several times in four seconds, one price plate showed as a big board, a small one and a round picture.
- **Rule: blue is the next step, and nothing else is blue; red is trouble, and nothing else is red** (`alert:'bad'` in a line of the objective: a fault, something that has run out, a customer about to go; `alert:true` is only "comes first" and stays blue). Rings: yellow something to do, cream a door, green money, blue the one the way leads to (`GOAL_COL`).
- **`game/guide.js`: one way, one marker.** (The strip and `wayEdge` were taken out in 0.84.) A blue strip on the ground from his feet round everything in the way to the job (`GUIDE.way`, the points come from `footWay`, the 0.82 search is unchanged), and one round marker with a picture over the job (`GUIDE.pinAt`, `#pin`). If the job is off the screen the marker stands where the way itself leaves the screen (`wayEdge`). A bare work stand gets a ring of light (`GUIDE.spot`). A job behind a button of the screen lights that button (`.lit`, `officeMark`). **Never two marks for one job**: a place wins over a button. At the thing itself the marker goes, its card is open then. The old arrows (`guideFoot`, `guideTab`, `guideEdge`, `callEdge`, the chevrons `trail`) are gone.
- **`game/signs.js`: everything that is written into the world goes through one file.** A part of the game says what there is (`lab(key, html, x, y, z)`, best with `thing(title, line, {st, n, i, f})`, `noteTag`, `nameTag`), `signs.js` decides what is drawn. Four forms, and none of them ever changes its shape: a **note** (small round-ended sign: a picture and two words at most; only when something wants him, and only when it has lasted 3.5 s; it stays 3 s at least), **the card** (one only: the thing he stands at; name, one line, price or bar), a **name** (the three nearest people within 2.3 m), a **bubble** (what is said). The numbers are in `RULE`. Nothing is put on anything else, on the marker, under the boards at the top or under the buttons. A new sign needs `data-n` (the note's words) only if it is worth calling him from afar.
- **A machine's word is steady** (`steady`): it changes when the new state has lasted two seconds; "Broken" at once.
- **Price plates are painted** (`padTex`, `padDraw`): picture and price on the plate itself, it fills with green while he pays. No board hangs over it any more; name and what it is good for are on the card when he comes within two metres.
- **The boards at the top** (one block at the end of the style in `index.html`): level and money on one board, a row of small chips (day and time, reputation, crew, target), the line, small slips for the orders with a bar for the time left. 25 % of a phone's height, 27 % with three orders and the telephone ringing: the telephone's slip takes the place of the line (or of the slips, if something urgent stands there), so a call never pushes the boards down. On a wide screen the boards are on the left and the orders on the right (`bandAt(x)` says how far down they reach at a place). `bandAt`, not a fixed number, is what new code asks. The power has a chip only while something is wrong with it.
- **The pictures (`ICON_PATHS`)** for saw, spanner, cog, pipe, roller, key and telephone are drawn anew; the telephone was a mobile of today.
- (Gone with the strip in 0.84.) **The chevrons on the way pointed back at the owner** while they ran towards the job (one sign in the shader of `guide.js`: the tip has to be nearer to the goal than the ends). Seen only in the pictures of the first lessons. `signs083` now reads tip and movement from the picture itself.
- **A line of the objective must not hang on something that comes and goes by the second.** "Lend a hand: feed planks" at Level 1 asked for a running saw, and the saw stops each time its in-feed runs empty, which is just when a hand is wanted: line, way and marker blinked. It now asks whether somebody is at the saw. Measured on Levels 1 to 12: what still changes there is a real event (telephone, last piece taken).
- **`GUIDE` leads to the next gateway, `v.guideTo` is the job itself.** The tests ask `guideTo`.
- **A test can pass because it looks at nothing:** `marks079 arrows` looked for the old 3D arrow, found none and called everything "no arrow". After a thing is taken out of the game, search the tests for its name.
- **Cards and pages in the same look.** The story cards (people, offers, calendar, town map, tenders) were the last dark grey boards of the first builds. They are one family now: a cream page in the works' green frame, Roboto Slab, second button green, first button gold (one block at the end of the style in `index.html`; the old variables `--f-body`, `--f-display`, `--steel-*`, `--chalk` are set anew on `.sheet.story`, so a new card needs nothing). A letter, the Courier, the certificate and the day book stay papers of their own; the bank's letter (`eldon5`) and Grandad's second (`letter2`) are letters now. "SKIP" is gone: it did the same as the one button below it, and lay over the heading of the very first card. Office pages, level card and list of places have the same type; "Needs you" has one form on every page; in the line list only trouble is red, "Idle" is not.
- **Level 16 has no goal in dollars, and what is reckoned from the goal fell back to an early level's sum**: the calendar paid $480 on its third day (Level 15: $12 million), the chalkboard $140 a job, the bank lent $36,000 at most. `payBase()` takes Level 15's goal there. Never write `GOAL_OF[S.level] || n` again.
- **`tools/cards083.mjs <url> <outDir> <1|5|12|16>`** opens 72 cards one after the other and reads them: words on words, faint words (contrast under 4), wider than the card, small buttons, "undefined", one look. 0.82 fails at each of the levels. Fonts must have loaded before it measures (it waits for them).
- **Somebody with a name looks the same every time** (`ofName(name, list, salt)`): the buyers on the cards and the named customers at the gate got skin, hair and shirt by lot at each start. (Mind `>>> 0` after `^` in JavaScript: the first try gave a negative index and grey faces; `cards083` now looks for faces without a colour.)
- **State at release** (29 Dec 2026): 360 older and new checks on Levels 1 to 16, then 93 guide, sign and Level 16 checks, 51 on the guide's final code, 113 after the cards and pages, 30 after the faces. Misses: tests that looked for the removed arrow or explaining texts (adapted on purpose, run again), `l12i` and `l15n` out of time under load (pass with more time), `l15d` (the wagon's chains: the check waits 40 s) once, then four passes on the same code; `l9d` (Mess No. 2's roof at dinner), several times, on 0.82 too: the test's own fault, it looked at the roof before a frame had been drawn and with the owner 7 m from the door; it now lets frames pass, looks from the door step and also checks that the roof comes back (4 of 4 under load). Long plays: Levels 3, 5, 9, 12, 14: 42, 50, 54, 56, 67 minutes, Level 16 150 minutes, all clean. Six saves in the phone copy. The film test: 114 of 114.
- **How to test it:** `signs083` puts the owner at 7 to 11 places of a level on a 393 x 752 page, with the page's clock going by the frame and nothing drawn in 3D, and looks at every frame: height of the boards, number of markers and cards, forms, overlaps, flashing, words that change, plates. 0.82 fails seven of its checks at Level 5. `marks079 edge` and `here`, `guide082 office` and `reach`, `bugs078 boards` look at the new parts now.

## Build 0.82: the arrow leads, the words come once (test: `IV_SAVES=<folder with save_l1..l15.json> node tools/guide082.mjs <url> <outDir> <hands|way|round|reach|once|said|sight|office> <level>`; Level 1 needs no save)
The player, after 0.81: "many text, like put here, load lorry, again and again ... for one time like demo is ok but no need regular, just accurate direction arrow i want instead, where is job, where's is next". This replaces the 0.79 rule "every ring has a board that says what it is for".
- **Rule: a text that explains is a lesson.** It is there until he has done it once, or has had it within 8 m for twelve seconds (`LESSON_S`), and then never again (`S.taught`, kept in the save). An older save has the lessons of the levels below its own learnt (`LESSON_LV`, `oldLessons`). Prices, amounts, what is wrong and who somebody is are no lessons: they stay. How a new one is written: `how(key, words, spot)` for a part of a sign, `tip(key, words, class)` for a whole message, `once(key, words)` for the part of a message that explains. A board with "stand here" in it needs nothing, `lab()` knows it by these words.
- **What stays is a picture:** every ring has one in it (`ringPicOf`; `ic` in `RING`, or `RING_IC` for the later levels' rings; a new ring without one gets a hand). A ring in a room is hidden by the wall in front of it: its picture floats over it as a small round badge (`INDOOR`). Only the nearest price plate, or the one the arrow leads to, shows its line of small print (`noteOf`).
- **Rule: with full hands the arrow leads to where these goods go** (`carryTo`): a customer who waits for them, the lorry at dock 1 or 2 that takes them, the terminal's rack, the bench, the lab; if their lorry is on its way, to the dock to wait; if nobody wants them, back to where they came from. On 0.81 there was no arrow at Level 1 with crates in the hands, and at Level 8 it led to a price plate. The line at the top always says what the arrow shows. An empty trolley leads to its bay. A new kind of goods needs its line in `carryTo` and `goodsName`.
- **Rule: with empty hands it also leads to goods that lie ready and nobody brings** (`fetchLine`): without loaders at once, with loaders after ten seconds beside a waiting lorry.
- **Rule: the arrow lies at his feet and shows the way he can walk** (`footArrow`, `guideFoot`), round machines, through gates, never across a corner. Red for what is urgent. The round arrow at the screen's edge goes only while the way really runs in that direction (`foot.bear`).
- **The owner has a way search of his own for this** (`ownerWay`, `WAYO`): over all the ground he may walk on (`ownOpen`: the works, `L13.OPEN`, the Trust), which `findPath` has not laid out outside the works; and without the gaps under 54 cm, which the crew squeeze through and he, steered by hand, does not. New ground needs its rectangle in `X.OPEN` and nothing else. He may be led over a road only where there is no way without it. It is asked again only with a reason (left the way, something stands in it, five seconds): a long search costs 6 ms here and four times that on a phone.
- **`L13.via` gives only the bridge, the hill's gate, the airfield's road** as steps between the parts of the valley. The fixed points through the lab yard are gone; they were a detour, and the arrow pointed at the yard's fence. A gateway he has come to counts as passed until he is 5 m from it (`foot.past`): the arrow turned in circles on it.
- **Whatever stands on wheels is in the way, on every site** (`ownThings` in `WAYO`, `bodyBetween(..., true)`): the arrow goes round parked bulldozers, lorries and site forklifts too. Without it he stood against one on the hill road for ten seconds (1 of 38 walks at Level 16).
- **Right against a lorry he is led aside and past it** (`shut` in `footArrow`, `BODY_R`). The way search found the short step aside, but a way point nearer than 0.6 m counts as passed if the next one is open, and "open" looked at walls only, not at vehicles: he slid along the bumper for 2.3 s. Body, planning and checking now use one distance (`BODY_R`, 16 cm). Test: `guide082 … round <13 to 16>` puts him against every vehicle that stands (34 of 92 failed before).
- **A line that waits says so** (`wait:1`: the lorry on its way, a customer still coming in): `marks079 arrows` then stands there with the goods until they leave his hands, three minutes at most. A new line that waits needs `wait:1`.
- **A vehicle that stops in the way for a moment** does not turn the arrow round: three seconds of patience if the way round is 3 m longer (`foot.wait`).
- **Rule: nothing hides the arrow.** It is drawn in front of walls and machines, lies further off when it points away from the viewer (his own body hid it), and a board, a sign or a name over it is seen through (`labsThin`).
- **Rule: an urgent job frees his hands** (`backLine`, `freeLine`, `backNow`). A customer with money at the gate wants crates, he holds a pipe, the pipe's lorry is not in yet: the arrow leads to the pipe rack and he puts it down there, though the lorry still wants it. On 0.81 there was no arrow and no way to put it down. He does not pick it up again in the same breath (`owner.putAt`), unless it is wanted from there now. A line with `back` leads to where the goods go back.
- **A job behind another button** (`o.btn`): the level card at the top when the charter is complete (`btn:'lvl'`), the places button (`btn:'sitesBtn', place:'square'`: that place is marked in the open menu). A new line that sends him to a button needs `tab:` or `btn:`, or it has no arrow at all: `at:null` alone is only for lines that wait or look.
- **Rule: off the edge first, then round it** (`detourRound`, `offEdge`, `c.edgeT`). A wall is checked 3 cm in, so a crowd can press somebody onto the outer 3 cm of a post, a pier or a desk. From there every way to a corner starts inside the box: there was none, each step was refused, and he stood for 7.7 s until the third watchdog (the lamp post at the bus stop, and 115 of 352 such spots at Level 15 on 0.81). Now he steps straight off it on the side that has room (0.2 m, never under 0.12 m: nearer than a pace counts as reached and he never moves), and from there his way is looked up anew; twice at one thing within 8 s is enough, then `stepOut` after 0.8 s. Test: `tools/walk081.mjs … posts <level>`.
- **Rule: who goes first is settled at the kerb, once** (`carKerb`, `inLane`, `carFirst`). The owner's car waits at its line for whoever has his nose on the road already; once it is over the line, whoever is still in a yard waits the second it needs. Before (0.79 to 0.81), a lorry that left its dock in that very second made the car stop with its nose in the lane, 18 cm into the lorry. `car079` with starts between the whole seconds (`truck 0.75 5`, `truckB 0.5 5`): 0.9 m or more now.
- **The bus has the road when the one-way rule begins** (`roads16`). The moment the last building of Level 16 stood, Mill Road was driven one way at a time from then on; lorries and the owner's car that were just on it were dealt with, the bus was forgotten. Coming in from the west it had no booking (`MR.on`), both lorries set off for home, and everybody stood till the evening (older than 0.82, once in a game at most; found by the long play). Test: `walk081 … switch 16`. A new rule of the road has to ask: who is on it at this moment?
- **A job for the office** has a small arrow over the button at the bottom (`officeArrow`, `#guideTab`), and that button opens the right page (`officeTab`, `tabWant`). A line for the office gives `tab:` or is known by `obTab`.
- **A test hook that always said "nothing there" is worse than none:** `__iv.bodyNow` took the size of a vehicle for a number, so it never named one. Try a new hook once on something that is there.
- **Changed in older tests, on purpose:** `marks079` rings takes the picture for the word; here starts with nothing learnt; plates knows a line for a plate by `v.guideTo.k`, since "stand on its plate" is not said any more.
- **State at release** (29 Dec 2026): 346 checks on Levels 1 to 16 (`guide082`, `walk081`, `marks079` and the older sets), 344 passed at once; of the two misses one was a real fault (the arrow into a lorry's bumper), one the test's own; both repaired and run again. After those repairs the 147 arrow, ring and word checks once more, and after the road repair, which touches Level 16 alone, 39 checks of Level 16: all passed. Long plays: Levels 3, 5, 9, 12, 14: 39, 49, 53, 53, 67 minutes, all clean; Level 16 twice, 150 minutes each, clean (its first play had found the forgotten bus). The film test (114). The phone copy with six saves, and `guide082` hands and once at Level 5, way at Level 12 against the phone copy itself.

## Build 0.81: nobody is held up on their way, nobody goes through a vehicle (test: `IV_SAVES=<folder with save_l1..l15.json> node tools/walk081.mjs <url> <outDir> <day|front|body|cross|posts|switch> <level>`; Level 1 needs no save)
The two faults left open by 0.80 (somebody held up near the melt shop at Level 8, the dog under a lorry at Level 12), looked for on all 16 levels. On 0.80 the watchdog (`S.unstuck`) had to free 37 people in one working day over Levels 4 to 16. Now: none, and nobody treads on the spot for 1.5 s.
- **Rule: a push by the crowd never throws anybody back from where he is walking** (`separate`, `nudge`, `elbow`). It used `collide`, which keeps people 27 cm from a wall, while ways pass a corner at 15: two at a corner touched and both were put back every step. A nudge never takes anybody nearer to a wall than he was, and no further.
- **Rule: whoever meets somebody swings past their shoulder** (`swing`), to the left unless the other is there already. The push only pressed them straight back (two with shovels on one strip of snow, a man with a load behind the fitter). A way point that lies in the space of somebody who is on his way too counts as passed.
- **Rule: no push takes anybody nearer to a vehicle, nor down to the kerb of the far pavement** (`offBody`, `toKerb` in `nudge`), and none takes anybody back up from the road he is crossing (`offKerb`). The line for the works bus is on the pavement right beside it: swinging past the one in front led into the end of the waiting bus.
- **Rule: whoever goes along one pavement goes round a vehicle on that pavement** (`ownSide`), never over Mill Road and back. From the kerb beside the bus the planner led them back to the gate (`trips072` 11 and 16).
- **Rule: a vehicle that stands and waits for somebody lets them pass right by it** (`letsGo`, `bodyLen` in `vehInWay`): its body and a shoulder count, at its front and back too, and at once. June's way led 38 cm in front of the bus, 48 were asked for: refused, sent round, back to the gate and out again every six seconds, the bus waiting for her for ten minutes with the owner's car behind it (`live072` 16). Nearer still than that: a step along its nose, over, and on (`pastNose`). `walk081 cross`: 9 to 12 s on 0.80, 1.8 now.
- **Rule: a point in the middle of a way is never inside something that stands** (`underStill` in `repathAround`): only the two ends may be (a driver climbs on). With a way point under a bus that had just stopped people trod on the spot against its side.
- **Rule: a forklift's body on the way is seen before the step** (`pressed`, the branch `vw.f` in `walk`): past it at once with a shoulder turned (`c.slimT`, 10 cm in place of 27) if it stands and there is room; else a way round it as it stands; else he steps aside. A gate post behind him counts too.
- **Rule: `walk()` alone moves the legs.** Foreman, inspectors, Vera: `else c.play('walk')` after `walk(c, dt)` made them tread on the spot whenever it had told them to wait. Never write that.
- **June** gets up round the end of her desk, whoever calls her (`deskOut`); the whistle sent her at the wall behind her chair, eight seconds every evening.
- **Rule: every vehicle's body is solid, on its way or parked** (`bodies()`, `inBody`, `bodyBetween`, `bodiesSolid`): the owner, the crew, visitors, the dog. `HEED.all()` holds only what is on a way of its own. Parked bulldozers, Dunmores, site forklifts, the tug, everything on the hill were on no list: the owner walked through them and the dog sat inside them, Levels 13 to 16. A new vehicle needs `g` and `L` and a place in its site's `vehicles`, nothing else.
- **`L13.hill` is the site itself.** `L13.hill.site` does not exist, so nothing on the hill was ever on the list.
- **The push off a body** is as quick as whoever walks into it (it was 12 cm a step: at 20 pictures a second the dog came through a lorry), off by the side that lets him walk on, never into a wall.
- **The dog on the later sites** (`siteWay`, `roundBodies` in `dogPath`): he takes the site's own ways (`nav`), and a leg that runs into something on wheels goes round its corners on any ground. A refuge (`dogHeed`) is never on the other side of the body he flees from. His last resort (`dogSlips`) is counted, as before.
- **An error nobody saw:** a site vehicle that arrived in the very moment the dog looked at it had no way any more (`way.at` of null). The step was cut short, the game ran on.
- **Two old tests were wrong, not the game:** the lorry of `dog070` scenes was moved by hand, so nothing knew it was coming (in front of real ones he was never under it); it is the real supply lorry in its real bay now. Its forklift was held on the spot in the middle of a job, wanted to drive on at every step, right through the dog's place, and he kept out of its way for good (7 of 48 on 0.81, 8 of 48 on 0.80); it stands now, as the name of the scene says (1 of 72: a forklift that turns on the spot for ever).
- **State at release** (29 Dec 2026), all on the final code: `walk081` day on Levels 1 to 16, front on 3, 5, 8, 9, 11, 13 to 16, body on 13 to 16, cross on 8, 11, 12, 13, 15, 16 (0.80 fails day at 8, 12, 16, front at 14, body at 13 and 16, cross at 14 and 16); 165 of 165 older tests; long plays at Levels 3, 5, 9, 12, 14, 16: 39, 49, 55, 54, 67 minutes, Level 16 clean; the film test (114); six saves in the phone copy. `marks079` rings and here on 13 to 16 ran on a build a few hours earlier (the owner's own walking has not changed since). `level12 i` and `m` wait 90 s for the night shift instead of 60: it begins when the foreman is on the bus, 50 to 61 s after the whistle.
- **Known:** `dog070` scenes: beside a forklift that turns on the spot for ever the dog slips through once in some 70 (3 s of patience, then his last resort). `level15 d` missed once in 5 ("and chained down", 40 s for the riggers), cause not found, not seen again.

## Build 0.80: whoever stands there is not told to stand there (test: `IV_SAVES=<folder with save_l1..l15.json> node tools/marks079.mjs <url> <outDir> here <level>`; Level 1 also plays day one of a new game)

- **From a player's video, Level 1, day one:** he ran the crate machine himself and "Run the machine / Stand here" lay over him the whole time. A fault of 0.79: the board over the arrow's stand was kept on while he stood there (`guideHere`).
- **One rule, in one place:** `lab()` asks `standsThere(key, x, z)` for every board whose words hold "stand here" (any letter case). A price-type board (`.pad`) is not drawn at all while he stands there; any other sign keeps its news and loses only the words "stand here". It is back .35 m past the ring's edge, so it cannot flicker. The place is the board's own ring, the arrow's stand (`gstand`), `P.genFix` for the generator, or else the nearest ring that is on within 2.2 m. A new board needs nothing of its own: write "stand here" and the rule holds.
- **The board stands behind its spot**, not over it (`gstand`, all rings, Rusty's stall, plots for sale), and the arrow floats a little higher over a spot with a board: before, the board hid the white spot it spoke of.
- **Speech bubbles stay under the plates at the top** (`#labels{isolation:isolate}`): since 0.78 a bubble has z-index 2 so that it lies over the boards, and without the isolation it lay over the cash plate too (seen in the same video).
- **Known then, settled in 0.81:** `fixes069` (Level 8, seven minutes) now and then reports a watchdog step-over near the melt shop: 3 of 17 runs on 0.79, 2 of 6 on 0.80. Places: the way to the WC (Danny, Stan, Sheila at -12.6..-13.6, -4.3..-6.2) and Joe's round at -18.4, -5.5 (to -19.0, -4.5). Somebody is held up there for some seconds until the watchdog lets them through. `dog070` scenes at Level 12 missed once in 6 on 0.80 ("a lorry backs in, a wall on his side": under it for .7 s of an allowed .3) and not in 5 runs on 0.79; this build changed only what is drawn (`lab`, the arrow's height, one style line), so it is chance traffic there too.
- **State at release** (28 Dec 2026): `marks079 here` on Levels 1 to 16 and day one of a new game (0.79 fails it at Levels 1, 3 and 8, as it should); rings, arrows, plates, edge again on 1, 3, 8, 13, 16; 163 of 165 older tests, the two misses are those above; the film test.

## Build 0.79: a ring only where there is something to do, an arrow only to a job that can be done now (tests: `IV_SAVES=<folder with save_l1..l15.json> node tools/marks079.mjs <url> <outDir> <rings|arrows|hands|edge|plates|ways> <level>`; `node tools/car079.mjs <url> <outDir> <truck|truckB> <from> <to>`)
The player: "some yellow rings or circle showing anonymous like where no need", and "also direction arrow same issue ... calibration issue", all levels.
- **Rule: a ring on the ground is there only while standing in it does something, and a board over it says what.** One table for all of them, `RING` in game.js: `on` (when), `say` (its board; null where the place has a board of its own), `door`. `ringsOut()` puts out, before every step, each ring that has no `on`: the job that wants it lights it again in the same step, so a ring can never outlive its job. `syncRings()` at the end of the step does the table. A ring made by a later level's own file sets itself on and names itself (`r.say`, `r.door`). None while the owner is away, asleep or in the film.
- **Colours:** yellow, something for you to do now; blue, a door that is open whenever you like (it turns yellow while the arrow leads there); red, broken; amber at a machine, a service; green, money. The words in the messages name the same colours. The painted circle in the school's yard was yellow too: it is chalk white now.
- **Rule: the arrow leads only to a job that can be done now, and to the exact place.** `guideSpot(o)` is the one place that decides: a ring that is on within .35 m, a price plate that is on show within .35 m (only if the rest of its price is there), a person, a named work stand (`stand:'Feed planks'`), or a road to drive (`go:true`). Anything else: no arrow, and `__iv.guideMiss` says why. A line of the job list that only waits or looks has `at:null`. Never write coordinates of a plate or a ring into an objective: `padAt(id)`.
- **The arrow at the edge of the screen** (`edgeWay`) is worked out along the ground from where the owner is; it used to be the projected point, which is mirrored when the job lies behind the camera (20 of 249 places wrong at Level 3). It keeps below the messages on the left and the order cards on the right (`edgeTops`). The phone's own arrow uses the same.
- **The way to another site** (`via` in level13.js and level16.js): which side of the river and of Mill Road the owner is on decides the next gateway, and a gateway lies on the far side, so the arrow goes on once it is reached. From Level 13 the arrow for the offices, the order board, the ice-cream van and the Trust led west to the bridge.
- **Rule: hands full of something else** (`handsFirst`, `HANDS`): a line that sends the owner to take up goods, or to work or mend a machine, says first what becomes of what he carries, and the arrow leads there: back on its rack, onto the lorry, the trolley into its bay; no arrow while the lorry it is for is not in. With both arms full (two crates by hand) a gate customer is handed those first. The bench's line leads to the warehouse when the rack is empty.
- **Repairs:** a shovel in the hand is put down by itself; with goods in the hands one message says why nothing happens (the ring was there and did nothing).
- **Rule: the car waits with its nose short of the kerb** (`carKerb`) while anything comes along Mill Road there. Level 16 only: whoever goes the same way may follow, and a lorry from dock 2 drove into the car as it swung out of its bay (`sweep072` saw it once in many runs, in 0.78 as well; `car079` shows it every time: signed off two seconds after the owner gets in).
- **Long plays** (`tools/sim.mjs`) now look once a second whether the line of the job list leads to a real place.
- **Three tests were wrong, not the game** (each measured first): `dog070` scenes, the pen: he makes room for the crew and walks back (`bolt.asideTo`), that is not running about; `trust077` evening: the game runs on while a picture is taken, so whoever walked then seemed to jump; `marks079` edge from Level 13: the arrow points at the next gateway, not at the job beyond it.
- **State at release** (28 Dec 2026): `marks079`: all six parts, rings, arrows, hands and plates on Levels 1 to 16, edge on 1, 2, 3, 5, 8, 10, 13, 14, 16, ways on 13 to 16; on 0.78 they fail, as they should. `car079` both docks. 118 older tests once and 69 again on the final code. Long plays at Levels 3, 5, 9, 12, 14, 16: 42, 50, 49, 55, 67 minutes, Level 16 eight days, all clean. The film test and six saves in the phone copy.

## Build 0.78: whoever moves walks, and a plate that is open stays (test: `IV_SAVES=<folder with save_l1..l15.json> node tools/bugs078.mjs <url> <outDir> <stray|push|shove|seats|plates|boards> [level]`; Level 1 needs no save)
A player's video of Level 2 (the stray at the gate, the owner walking into the dog) and a picture of Level 1 (the car's price plate comes and goes).
- **Rule: legs follow the ground that is covered, whatever moved the body.** Not the speed some routine meant to walk. For the dog `boltGround()` measures how far he really went since the last step; sitting and lying are for a dog that is still (`!run`), in every mode. For people `gaitTick` did this since 0.54, but only for somebody who was asked to walk: `shoveTick()` now gives steps to whoever stands there (`AT_REST`) and is moved by somebody else, forwards or backwards, and then they go on with what they did. Measured on 0.77: a quarter to a third of all the ground the dog covered near the owner was without legs, 13.7 of 40 m; now 0.
- **The dog steps aside** (`boltAside`): somebody walks at him, he trots out of their line before they reach him; between them and a wall he goes round behind them. `boltSpace` (the push) is the last resort: the whole length of him, never quicker than he can run with his own steps in it, turning the way he goes. `boltTurn`/`boltFace`: no turning in a blink, and his feet move when he turns.
- **The stray** (`boltStray`): the owner on the yellow circle, and he comes at once, on his feet, wherever he is; the card opens when he is there. He used to wait by the pillar until no lorry was *on its way* any more, while the lorry waited in front of the gateway for the owner to leave the circle: 22.9 s in the test, now 2.1 s. By the pillar he still waits while anything drives through and nobody calls him.
- **Rule: nobody jumps.** Whoever is put a step further in one go (down on a chair, up from the bench, off the forklift: .46 to 1.0 m in one frame, everywhere) is drawn on the way there: `hopTick()` at the end of every step, `hopsIn()`/`hopsOut()` round the drawing. The game's own positions are untouched. `__iv.drawnAt(c)` is where somebody is drawn.
- **Rule: a price plate that is open stays until it is paid for** (`visiblePads()`). Only three of the optional ones were shown, the newest level first, so every new one put an old one out. The Bible sets no limit. At Level 14 up to 18 are on show in a works where nothing optional was bought.
- **Plates have their own ground:** no two within 1.4 m, none on a collider, none within .9 m of a place where the owner stands for something else (standing still on a plate pays). Moved: `paint`, `windows`, `window`, `conductor`, `canteen`/`ncanteen`, `chains`, `offices`/`clock` (they lay where the ices are bought), `roof9` (it lay at the pipe machine's outlet). A new plate has to pass part `plates`.
- **Boards of the plates** (`boardsApart()`): none covers another or a machine's sign, and none is cut off by the edge of the screen while its plate is well in view. The same order always, whatever gives way moves up softly.
- **A test's time jump:** `startAt()` with a save made at night leaves the owner asleep, so invisible: the dog ignores somebody who is not there. In play the owner wakes in the morning.
- **Never** use a regular expression with a bare `.` in `sed` on game.js: `s|e.s = |` changed 56 names. Python `str.replace` with `assert count == 1`.
- **State at release** (28 Dec 2026): `bugs078`: stray 2, 3; push 2, 6, 10, 14, 16; shove 2, 5, 9, 14, 16; seats 3, 5, 8, 10, 13, 16; plates 1 to 16; boards 1, 2, 5, 10, 16. On 0.77 the parts stray, push, shove, seats and plates fail, as they should. Again on the final code: `dog070` on seven levels, `works073` 8, 11, 14, 16 and old, `reach`, `newgame_check`, the tests of Levels 3 and 4, `fixes029/039c/040/068`, `v2_act1`. The level tests 9 to 15, the Trust sets, `live072` 1 to 16 and `trips072` ran on the build a few plate positions, the dog's top speed and the boards' order earlier. The film test (114 checks) and six phone checks. Long plays, minutes for the charter: L3 42, L5 50, L9 59 (limit 60), L12 57, L14 67 (limit 72); Level 16 has no charter goal, eight days without a standstill.

## Build 0.77: the Ashford Trust, fourth part: the Trust School (test: `IV_SAVES=<folder with save_l13..l15.json> node tools/trust077.mjs <url> <outDir> <build|up|day|rain|evening|home|effect|foot|trees|corner|load|old> [level]`)
From the approved map; `plans/trust14_spec.md` holds the numbers. One more work of `works.js`, `own:1`: `school14`, Level 14, $18,000,000, after the dispensary. With it the Trust's map is complete.
- **The house** is `school_hd` (walls, roof, bell turret, what stands in it), `class_hd` holds one desk (drawn eighteen times) and what stands in the yard. The game's side is `game/school.js`: `makeSchool()` gives `SC`, which `trust.js` calls. The boards, the child's drawing and the painted lines of the yard are drawn by the game.
- **Who is there:** Mr. Alder (headmaster; Level 16's cards knew him already) and Olwen Penhale, both on foot; twelve children (`KIDS`), the game's own figures at two thirds to three quarters of the size with a larger head (the mixer loop scales the head after the clip, `__c.kid`).
- **The day** (`BELL`, minutes after seven): on their way from 46, bell 120, playtime 210 to 245, dinner 300 to 360, home 500. In rain they stay in. Hopscotch, a rope, a ball, a bench. Where a child is follows from the clock; nothing of it is saved. The first lesson is on the morning after the opening.
- **The river path:** from the day the school stands everybody who comes to the Trust on foot comes through the wicket in the east hedge (`SC.start`, `SC.into`, `SC.away`), not along the pavement: no child meets a wheel, and at Level 16 that pavement is the lorries' road.
- **Its effect** (`schooled()`, `trainCost()`, `trainAll()` in game.js): a level costs 40 % less, nobody goes to the training bench for it, the staff page has one button for everybody who is ready. **Evening class**, Monday to Thursday, 20:00 to 22:00: nine of the day crew, the lowest level first, a quarter of a level each, given in the morning (`morning()`) with one message for all. It is held when the owner goes home at five, too.
- **`HOOK.<id>.round(f)`** (works.js): the ground round a house grows with the work where a house has one of its own. Kind `hall` never called `grow`.
- **Rule: cleared ground stays cleared.** `X.fell` took away the trees that stood there when a work began; what a later level planted (Level 16: 32 trees) knew nothing of it, and one stood in the middle of the river path. Now `scatter()` in `valley.js` asks `W.cleared()`. A work may name more ground than its box: `clear`. Test: part `trees`.
- **An instanced mesh that is moved out of the way and back** needs its own bounding sphere: three.js works it out once, from where the pieces were at that moment. The desks were not drawn at all until they had one.
- **Five o'clock:** while the last lorry is being loaded `dayNo()` is already tomorrow's and `S.day.n` still today's. Whatever is given "in the morning" has to wait for `S.day.n`; the evening class was paid out before it was held.
- **Rule: nobody sticks at the corner of a standing vehicle** (`vehInWay`, `walk` in game.js; bus, lorries, shuttle, at every level). The way round it is planned 1.48 m from its middle line, a step was refused closer than 1.60 m: whoever a crowd pushed onto that strip at a corner stood there for good. Winston did, at Level 10, in 0.76 as well (about every second time the game was opened again at 16:52): the bus waited its 58 seconds and left without them, and a lorry waited in its bay for the road all that time. Now, after a second in front of a standing vehicle, its body and a shoulder count, and nobody "lets the bus go by" while it stands at its stop. Test: part `corner` (42 places; five of them for good before).
- **Rule: who has to wait for somebody gives back the junction he booked** (`X.pullOut` in level13.js, used by the shuttle's two ways out, Levels 13 to 16). The shuttle booked the mouth of Bridge Road as it rolled up to its line; a low-loader came down the lane beside it in the same second; the shuttle waited for the low-loader, the low-loader for the junction, for good, with the lorries and three Dunmores behind them. In 0.76 as well; a long play found it (it stops at "long errand … for its turn": `jn` names who holds the junction, `veh` where everybody stands). Test: `tools/level15.mjs`, part `s` (eight moments, a tenth of a second apart: the shuttle can have booked and still have to stop for only .35 s).
- **Rule: goods nobody takes after the whistle are laid back** (`stuckHand`, `layBack`, called by `closingStep`; everybody, every level). "Finish what is in hand first" had no end: whoever stood before a full place or a stopped machine at five stood there until the gates shut, and the bus left without them. Now ten seconds without a step and without getting rid of any of it, and it goes back where it belongs. In the lab the tester's twelve seconds before full trays (0.67) count by the clock (`T`), not by tries .4 s apart: they were minutes, in the middle of the day too. Tests: `level11.mjs` part `h`; `trust074.mjs days` names whoever is missing on the bus. Found by one Friday in eight at Level 12, in 0.76 as well.
- **Rule: a booked turn stays booked** (`X.nextTaken` in level13.js, `driveTarn` in level14.js; plant 2's ring road, Levels 14 to 16). While the convoy, the ford or the Major has the ring road the hall may send a machine out on its west side; that took the booking away from a low-loader at the barrier, and others went first: once a hundred minutes, with the county's lorry behind her (0.66 to 0.76 as well, seldom). Now no machine leaves the hall past somebody who has the next turn. Test: `level15.mjs` part `t`. *Tried and taken out again:* "who has waited longest goes first". A low-loader keeps the ring for 73 s, the tanker for 18: it only moved the long wait to the tanker (115 s). `SIMST60=1` makes the long play write down every stand of a minute with the last holders of the ring road.
- **Watch for clocks that count only their own tries:** `x += dt` in a branch that also sets `c.wait`.
- **The evening bus waits for whoever is still at work,** not only for those on their way to it (it left after seven quiet seconds, and a loader who had taken his hand truck back to its place walked home, about one evening in thirty at Level 16). From 52 s after the whistle it waits only for somebody already coming over the road, and at 64 s it goes in any case (`BUS.LATEST`; it was 58, and it shut its door on a forklift driver two steps away from it, two evenings in ten at Level 14). The other clocks of the evening go by the same number: who is still on the way home is taken off the map 2 s after it, the night crew takes over 4 s after it. Test: `trust074.mjs busy 8|14|16` (each case fails on the code before it).
- **The road watch's limits come from the rules, not from a guess:** in the evening the westward lane is the bus's from minute 572 until it leaves, at the latest 64 s after the whistle, so a lorry that is ready then waits in its bay for up to about 99 s (measured: 87 s for a bus that left at 52). `road_watch.mjs` gives only that case 110 s, and from the moment the bus is out of the way 45 s, however the lorry has rolled since. Proved with three evenings: the longest wait the rules allow (silent), a bus held a minute longer (reported), a lorry that stays in its bay after the bus (reported).
- **A test must be seen to fail.** `until(secs, cond)` gives back the time it took, never "no": two checks of `level15.mjs` (`if (!await until(…))`) could not fail, one of them since 0.67. They use `got(secs, cond)` now. Run every new test on the old build first; if it passes there, the test or the explanation is wrong.
- **A test that fails only sometimes:** run it several times on the last release too, side by side, before calling it new or chance. `trust074 open 10` gave the same answer twice and then the other one, in both builds; a trace of the last half minute showed the cause at once.
- **Tests:** `day()` may turn the clock back on the same day, which never happens in the game: children who have gone home do not come twice. Use `next()` first.
- **The long play at Level 9 is the robot's pace, not the game's:** one supply lorry is on the road there nine tenths of the time. The robot sent it for four coils when it had a little money; plays took 62 to 82 minutes (limit 60). It waits now for a load of eight at least: 53, 55, 55 minutes. Goal, limit and game are untouched.
- **Pictures at night in a test:** one lamp (`M.furnLight`) follows the view and needs some seconds of drawn frames to get there. A picture taken straight after putting the owner somewhere shows a dark room that is lit in play.
- **State at release** (28 Dec 2026): `trust077` all twelve parts at Level 14, evening at 16; `trust076`, `trust075`, `trust074` (days 8 to 16, and `busy` at 8, 10, 12, 14, 16); every part of the level tests 9 to 16 and the older sets; `live072` 8 to 16, `trips072`; 24 evenings at Level 14 written down one by one, nobody on foot; the film test. Long plays, minutes for the charter: L9 53, 55, 55; L10 clean; L12 55; L13 68; L14 66 and 67; L15 67 and 67 (limit 72); L16 without a standstill. The save of Level 16 is 60,300 to 61,500 characters of 65,536: about four thousand are free, so make room before anything else is saved.

## Build 0.76: the Ashford Trust, third part: the hospital (test: `IV_SAVES=<folder with save_l7..l15.json> node tools/trust076.mjs <url> <outDir> <build|up|ward|weeks|evening|gate|effect|load|old> [level]`)
From the approved map; `plans/trust13_spec.md` holds the numbers. One more work of `works.js`, `own:1`: `hosp13`, Level 13, $9,000,000, after the dispensary.
- **The house** is two files, because one was over the limit of 400 KiB: `hosp_hd` (walls, roof, what stands in it) and `ward_hd` (one bed of each row, drawn six times; eight people in bed; the baby). `house3()` in `trust.js` puts them up. The dispensary is its west wing: `td_plug` (bricks in the doorway) is shown until the hospital stands, `tr:disp4` (the wall) gives way to `tr:link`, both roofs open together (`HOUSE`). People in the file never lie *in* the bed that is repeated: its baked shadow had the shape of a sleeper in every empty bed.
- **Who is there:** Ivy Lockett is Matron from the day it opens (`IVY`/`MATRON`), Dr. Anand Rao sees the callers in her old room (`DOC()`), Bridie Nolan is ward nurse, all three by bus; Clem Hesketh is night nurse, on foot, from 17:00 till one of the others is in (`night()`), and is not counted as one who has to leave (`allOff`). They set off for the bus from minute 543, so that it does not wait for them.
- **Patients** (`T().pt = { face:[bed, since] }`, minutes of the works' days): eight of the eleven faces of the valley can stay; a caller the doctor keeps walks through to a bed and becomes the matching piece of `ward_hd`; after 430 to 790 minutes the same person gets up, may sit down to a game of draughts, and goes home by the front door. At most eight beds are taken, three or four at least from the second morning on. The round is at 10:00 (minute 180 to 236), visitors from 14:00 to 15:30, three at the most. The first child (`T().baby`): third day or later, once.
- **Its effect:** reputation +5 at the opening, +1 for whoever goes home well, twice a day at the most, and *a good name is worth more*: `nameK()` in game.js is the only place that turns reputation into price (0.9 + rep/500; with the hospital rep/400, so 1.15 instead of 1.10 at 100 %). The last part is new: many works are at 100 % by Level 13 and would have seen nothing of "better reputation".
- **Rule for everybody's walking** (`Person.walk`, sitekit.js): *no stepping aside into a wall, from a tight spot either*. Whoever stood close against something (closer than the paths keep) was pushed further into it while making room for somebody: a visitor backed into a bed.
- **Rule for everybody at the sites** (`aside`, `waits` in sitekit.js; `G.over`, `G.covers`, `G.refuge` in game.js): *whoever stands on the ground a vehicle is about to cover, and would not be off it in two steps, steps clear and lets it pass*, then goes on. The works bus turned in at the Trust's gate, stopped for somebody coming out, they stopped for the bus, and after three seconds they squeezed through its corner (13 of 138 timings; it was so in 0.75 already). Test: part `gate`.
- The shovel left the hands a moment too late for its own test (0.15 s idle; once in a day at Level 13).
- **Tests:** in the quick runs nothing is drawn and no roof moves; a check on a fade has to take a picture first and ask for real numbers (`undefined < .1` is false, but `null < .1` is true, and JSON turns one into the other). `day()` sets the weekday and the hour, never the next day: use `next()` for whatever needs a night in between. `startAt(16)` buys everything there is, the Trust's houses too. `sim.mjs` with `SIMTRUST=1` plays a level with the deed signed and buys the Trust's houses as it goes.
- The town's project "A wing for the hospital" (Level 16) is now the house where people get their strength back: twelve beds are there already.
- **Starting saves of the level tests:** they were written for `l9/run20` (Level 10), `l10/sim9` (11), `l11` (12), `l13/sim29` (14) in the scratchpad of the building sessions. From another save (the 0.69 set) a few checks stumble without a fault in the game, and it was so in 0.75.1 as well: level11 b and f (a big order is still at the dock when theirs should come), level9 a (a cash customer at the gate, who wants what the test keeps empty, holds the top line). Make sure of the cause before believing it; three checks really counted wrongly and are corrected: level14 k (a Tarn just being driven out), level10 b (pipes in the hands after a reload), trust074 `days` (the late bus still under way when the clock jumped to the evening). `level16.mjs` marks the Trust's own cards as read, or the first child's card comes up where a check waits for its own.
- **trust075, part `lorry`:** one morning is not like the other: three mornings gave 19 to 55 s with the late bus and 29 to 42 s without it, in 0.75.1 and in 0.76. Over the limit it measures three more and takes the average; the limits are the same.
- **State at release:** all parts of `trust076` on Level 13, and its gate, ward, evening, build, effect and old parts at Level 14 or 16; `trust075` (14 parts) and `trust074` (Levels 8 to 16); the older sets (`works073`, `way072`, `sweep072`, `still071`, `queue072`, `rain070`, `msgs072`, `stock070`, `tools072`, `beds070`, `dog070`, `crane072`); every part of the level tests 9 to 16; `beside072` 10 to 16, `live072` 8 to 16, `trips072`. Twelve long plays, minutes for the charter, with the Trust bought as it goes / without it: L8 – / 48, L10 54 / –, L13 66 and 68 / 69, L14 67 / 71, L15 67 and 73 / 67 and 71 (limit 72: one play a minute over; every build since 0.67 gave 66 to 75, and the owner has decided that the goals stay), L16 eight days without a standstill. The save of Level 16 is 60,300 characters of 64 KB (0.67 to 0.75: 56,800 to 61,200); the Trust takes less than 600 of them. Four to five thousand are free: the school must not need many.

## Build 0.75.1 (27 Dec 2026): the dispensary after a level-up
From Level 9 to 10 in one sitting the dispensary was paid for, built and not seen: its model (`disp_hd`, loaded with Level 10) was looked for once, when the lodge was put up at Level 8. Now `model()` in `trust.js` looks for a later level's model until it is there.
**Rule:** whatever comes with a later level has to be tested by *changing the level in the running game* (`startLevel`), not only with a save loaded at that level. Test: `trust075 up 9`.

## Build 0.75: the Ashford Trust, second part: the dispensary and the late bus (test: `IV_SAVES=<folder with save_l7..l15.json> node tools/trust075.mjs <url> <outDir> <build|home|walk|nurse|effect|load|foot|lorry|drive|dawn|pave|old> [level]`)
From the approved map, prices and effects (`plans/trust10_spec.md` holds the numbers). Two more works of `works.js` after the bus, both `own:1`: `disp10` $600,000 and, once Level 10's night shift is signed, `late10` $100,000.
- **The dispensary** (`disp_hd`, `house2()` in `trust.js`): waiting room, nurse's room, a ward with two beds; red lamp over the door (never a red cross: a protected emblem). Ivy Lockett, district nurse, comes on the bus, has her round of chores, and sees callers from the valley, two at the most at a time, none from half an hour before noon. The hospital (Level 13) grows out of it: it is to become the west wing.
- **Its effect is one table** (`NURSE` in `progression.js` over `NEEDS`; everybody reads `NEED`, the sites through `G.needs`): dinner restores 60 instead of 35, a sit-down 6.5 minutes instead of 10, standing 9 instead of 14, a breather ends at 80 instead of 60; and *whoever is fresh (70 % or more) works 4 % quicker*. The last part is new: the approved effect alone hardly showed, as the crew is tired only 2 to 4 % of the time.
- **The late bus** (`B.late`, `bus.js`): the same bus, driven by Nell Garrity, blind LATE BUS. After the whistle it takes the day crew home, comes back from the west with the night crew (`in`, `stopN`), goes to its stand; in the morning, when it has set down the day crew and been to its stand, it takes them home (`B.riders`) and comes back empty (`B.back`). The night begins when it stands at the gate; output of the night × 1.03. Five lamps along the drive come with it. If the road is not free within 26 s (Level 16: 40 s) they come on foot, as before.
- **Order of the evening:** day crew's bus, the owner's car, the late bus. (With the late bus first the owner sat in the car for up to 90 s; now the evening is as long as in 0.74 at Level 16, 83 to 100 s, and about 15 s longer at Level 10, 69 to 74 s.)
- **Rules for the road that this step taught, for every vehicle:**
  1. *Two vehicles never set out at the same moment* (`lorryIn`): one that set off this very moment counts as on the road. (A lorry and the bus started from the west one on top of the other; the lorry then stood "arriving" for eighteen minutes and the works stopped. It happened in 6 of 10 long plays of Level 10 with the Trust, and could happen to two lorries before.)
  2. *Whoever asked for the road and got it keeps it until they are past* (Level 16, `roadTick`): the bus lost its booking while it was still on the Trust's drive, the shuttle took the road, and both stood nose to nose for the day.
  3. *Nobody waits in a lane that another has to turn across*: the shuttle from the airfield stops east of the Trust's drive while the bus is coming in (`busIn`), and the bus does not set out while the shuttle is between the drive and the works (`shuttleHome`).
  4. *A lorry leaving to the west changes lanes over 18 m, not 10* (Level 16): its corner reached z 18.57 over the pavement, where the riders stand at 18.58; now 18.31.
  5. *Persons of a site mind whatever drives by the road's rules too* (`G.comes` in `held`, `sitekit.js`): somebody at the bus stand walked 11 cm into its side.
  6. *Whoever stands beside a vehicle, not before it, does not hold it up*, unless its body really comes over them (`K.Vehicle.room`, `sitekit.js`; `roadYield` has had this rule since 0.72). People are kept 1.35 m from the shuttle's middle line, it waited for anybody within 1.38 m: the owner, half over the works zebra, and the shuttle stood side by side for five minutes (once in seven plays of Level 16). Test: `tools/beside072.mjs … 16`, ten set-up scenes; the old code fails six of them.
- **A third jet engine survives a reload** (`mend16`): with two waiting and one in somebody's hands on the way to the test cell, the third was gone after loading, and its aluminium with it.
- **Before a long job nobody can leave, whoever has not enough left for it drinks first** (`X.fitFor(p, thirst, toilet)`, `level13.js`; Captain Hale before every flight, `air16.js`). With the owner far from the flag her first flight takes 153 minutes and costs 38 of 100; she set off with 38 and came down with nothing. Test: `level16.mjs`, part h, first scene.
- **Nobody introduces themselves to an owner who is not there.** Nell Garrity's card came up in the evening at the gate, with the owner already driven home; now she comes by day, as soon as the late bus is paid for (`trust.js`, `once('nell')`), and at the gate only for an owner who stays for the night. Tests that keep cards open (`keep(true)`) have to answer it: the game stands still behind a card.
- **Roofs count from the moment the view arrives somewhere** (`roofsNear`: a jump of more than 40 m makes the list at once, not at the next round of four seconds): after the drive to the square it rained through the headquarters' roof. `works073.mjs` waits for the fade on the way there (it runs on the real clock) and looks at every place's halls; it had left the headquarters out most of the time.
- **A Tarn is taken out of the way** (`makeWay`/`driveOver` in level14.js, after `shutIn()` has been true for 12 s and no order can send her to the ford): Mickey or Walter drives her round the ring to a free place (`X.moving === 'over'`, the ring's lock `dun`). Before, a single Tarn in the bay the next Dunmore needed, with no Tarn order open, shut the hall for 70 minutes (a Level 15 play: 132 minutes instead of 71). No free place: a message once a day. Test: level14.mjs part e.
- **A vehicle that waits is solid** (`G.stands` for the sites' people, `held`/`round` in sitekit.js: round all the corners it takes, not only the nearest), and **nothing sets off with somebody at its nose** (`atNose` in `whoAhead`): somebody at the Trust walked against the waiting works bus, and it drove off through them.
- **Until the whistle has closed the day it is five o'clock** (`dayMin`): in the one step between the last minute and the whistle everybody who asked was told "minute 0" of the next day. The works bus, still in the west, took it for the morning and set off; it was then in the way of itself as the late bus, and the night crew came on foot (3 of 57 evenings at Level 16; now 0 of 39).
- **Mill Road is empty at seven** (`roadDawn`, called by `commute` before the bus is set down at the gate): the clock goes from night to morning in one step, and whoever is on the road then has driven on. At Level 16 the shuttle, coming home late, stood nose to nose with the morning's bus until noon. Test: trust075, part `dawn`.
- **No vehicle's way leads over a pavement but where a drive crosses it** (trust075, part `pave`, measures all of them): the shuttle's way home from the airfield (`WD`, level16.js) changed lanes beside the Trust's land and went 88 cm over its pavement, through who walked there; it changes lanes inside the airfield's gate now. The kerb at the bus's way out is rounded, for its back wheels.
- **Nobody walks into the side of a vehicle that is passing** (`held`, sitekit.js: whoever is late looks 1.5 m ahead instead of not at all). Test: part `drive`, 216 scenes on the Trust's drive.
- The evening does not wait for the night crew's second forklift any more (up to 24 s): it is at work.
- **`tools/road_watch.mjs`** (`trackRoad`) reports every vehicle that stands on the road for 45 s, with everything else on it at that moment; `sim.mjs` (all long plays) and `trust075` always use it.
- **State at release:** all parts of `trust075` on Levels 10 to 16; every part of the level tests 9 to 16 and the older sets; goals 8 to 16; `works073`; `live072` 1 to 16 (8 to 16 again on the final code, Level 16 twice more); `trips072` 8 to 16; `beside072` 10 to 16; long plays, minutes for the charter: L8 61 (limit 60; 0.74 gave 47 to 61, 52 to 53 or 60 to 61 depending on one steel train), L9 50, L10 53, L11 48, L12 55, L13 70, L15 66, 71 and 75 (limit 72; every build since 0.67 gave 67 to 75), L16 without a standstill; the save of a finished Level 16 is 55.5 of 64 KB. The goals were left as they are, by the owner's decision. Before a long test on the final code, ask of every new failure: is a card open while `__keep` holds it (Nell calls at Level 10 and later; `startAt` marks her as met)? And: did the test put a vehicle down where another one already had the way?

## Build 0.74: the Ashford Trust, first part: the land, the Trust Lodge and the workers' bus (test: `IV_SAVES=<folder with save_l7..l15.json> node tools/trust074.mjs <url> <outDir> <build|days|late|open|walk|rain|share|load|names|old> [level]`)
Approved by the owner (26 Dec 2026) with the map `plans/trust_plan.png`, the prices, the 5 % share and the effects. Levels 10 (dispensary, late bus), 13 (hospital) and 14 (school) follow at their own level.
- **Code:** `game/trust.js` (`makeTrust`: ground, lodge, people, cards, Finance page) and `game/bus.js` (`makeBus`: the bus and its day); wiring in `game.js` before "grandad's car" (`buildTrust`, `commute`, `trustShare`). The site kit is made on demand by `kit13()` and shared with Level 13. Models `trust_hd` (`tl_*`, `tr_sign`; its origin is world (45, 34)) and `bus_hd`.
- **Start:** Level 8, once the siding is paid for (above Level 8: one morning after loading): Gus brings the deed. "Not now" leaves it on the Finance page. Then three works in `WORKS`, one after the other: `trustland8` $40,000, `lodge8` $50,000, `bus8` $45,000. They are `own:1`: the level never waits for them, they are in no charter line and not counted by `W.ready`. An older save gets none of them for free.
- **The bus's day** (`B.state`): `stopN` at the gate at seven, the crew steps off one by one; `east` on to its stand; `stand`; from 16:20 `board` (the Trust's people), `ask` (waits for the road), `west`; `stopS` across the road from the gate, there before the whistle; when everybody is in, or 52 s after the whistle (58 if somebody is just coming over the road), `gone`; `away`. Loaded in the middle of any of these, the day goes on.
- **A state sets everything it needs itself, whichever way it was reached** (`to('stopS')`). (Opened between 16:50 and five, the game put the bus at its stop, but only the drive there opened its door and began the count to the first one on: nobody ever got in. The old reload test asked only whether everybody was at work the next morning; part `open` now counts who gets home, for seven moments.) *Whoever asks the bus first wakes it* (`wake`), and *an evening that is opened again begins again at the whistle* (`eveningAgain`): the whole crew is back in the yard then.
- **It is a road vehicle like every other** (`HEED`, `roadYield`, `otherVehicles`, `gateFree`, `whoAhead`). It drives against the lorries' direction, so the road is its own while it does:
  1. From `board` on no new lorry sets out for the works; a loaded one waits in its bay (`busHolds`) while the bus asks and drives, and leaves to the east while the bus stands at its stop, which lies west of the gateway.
  2. *A lorry that waits in its bay has not set off* (`rolling`): the gateway is free. (It held the gateway, the bus stopped for the gateway, and the lorry waited for the bus: both for good.)
  3. *Nobody waits where the bus has to pass.* The evening's line runs from the bus door back towards the zebra and ends before it; when it is full, the rest wait on the pavement by the gate (`B.packed`). The stop lies six metres west of the crossing, so that the line has room (17) and the tail of the bus leaves the zebra free.
  4. *In a queue, whoever stands nearer the door is in front* (`order`), and whoever comes joins its end: nobody has to pass anybody. (By the order of coming, one from the far end became first, could not get past the others, and 26 of 44 stood there till the night took them away. The test had asked only "nobody on foot"; it now counts every single one at the whistle.)
  5. *Passengers see their own bus coming and wait at the kerb till it stands* (`B.near`). *A crowd never pushes anybody off the pavement onto the road* (`offKerb`, for everybody everywhere).
  6. A vehicle let through at a crossing by courtesy has four seconds to get over it (`goT`); a held-up bus is walked round like a lorry. The night crew wait till the bus has gone (64 s instead of 45).
  7. `samplePath` refuses a straight piece with more than two points. (The bus's way ended at the third: it stood 45 m short of its stop, and the crew got on "it" at the kerb. The test asked only for the word `stopS`; it now asks where the bus is.)
- **Lateness** (`lateBy`, Level 8 on, weather only): on foot five minutes in rain, hail, fog and gale, ten in snow and ice; the shelter at the gate ($30,000; until 0.73 it had no effect whatever) takes five off; by bus never. The day card says how the crew came. The night crew comes on foot until the late bus (Level 10).
- **The share** (`trustShare`, in `closeWeek`): 5 % of the week's profit = takings since last Friday less pay, accounts and materials (`RUN_COST` names the ledger lines that count; buildings, upgrades and loans do not). Nothing in a loss week, never more than the cash allows, never a penalty. Its own line in the accounts, the ledger, the Finance page and Gus's card. **A new running cost = its ledger name in `RUN_COST`.**
- **People:** Gus (chairman; not there on the days he visits the works), Edith Lorne (Trust Secretary), Cyril Boothby (transport clerk), Joe Merrick (driver): persons of the site `trust`, at their desks by day, dinner together at noon, home on the bus. The works' crew never goes there; the owner may from the day the deed is signed. When the whistle goes with the owner on the Trust's ground, they are back at the crossing.
- Mill Road is drawn to x 130 as soon as the Trust has its land (`X.far`), until Level 16's airfield draws that part itself.
- **No step walks through the whole valley** (`world.getObjectByName` in a step function: 5,000 objects, 40 % more computing time; part `names` counts them). What a module wants to know, it is told (`G.airfield()`).
- **A way ends on ground the person can stand on** (`sitekit.js`, `finish`): straight to the goal only when that line is clear, otherwise first to the free square beside it and then the last half step. (Level 13: the test driver came from due north along a parked trolley, 0.8 m short of his place the ground was closed to him, and the new way was the same line again.) `tools/goals074.mjs` tries every goal of two working days from 16 directions.
- Somebody idle in the snow puts the shovel down after a tenth of a second (it is kept only between two stints).
- **The dog, held up by somebody in a narrow door** (`boltStep`): his legs follow the ground he really covers, measured from one step to the next (whoever stands in his way pushes him back *after* his own step, so within the step nothing is to be seen); only a step he really tried counts (`bolt.was`; at a bend of his way he takes none). *Only the legs* (`bolt.sp`), never his real speed (`bolt.v`): braked as well he fell 16 m behind the owner at the bends, and beside the owner he never quite got to his place and squeezed through eight times (`trust074 walk`, `dog070` Level 11 seed 8). And his clock for "no headway" goes on while the goal moves: with the owner walking away it used to start again three times a second. Part `door` of `dog070.mjs` sets up the meeting in every narrow door, from both sides.
- **Whoever goes on foot keeps clear of the whole vehicle, its mirrors too** (`BUS_ALL` in the list for `HEED`; `BUS_L`, the body, is what stops the bus for people and vehicles). The bus's rule width was 1.12 m, its mirrors reach 1.28: twice in 48 plays a worker waiting at the kerb was brushed 6 cm deep. `live072` now compares every Mill Road vehicle's rule width with its real outline. (In the plants the low loader's cab is .8 m longer in front and 12 cm wider than its rule, `level13.js` `lowLoader`: nobody has ever been touched by it; look there first if somebody is.)
- `trips072.mjs` knows the bus: whoever walks goes home on their own side of the road, whoever rides crosses once at the most and does not come back; `foot` as a fourth word plays an evening without the bus.
- **Level 8's play time has two humps, in 0.73 as in 0.74:** 48 to 53 or 60 to 61 minutes (five runs each: 48, 53, 60, 60, 60 and 47, 49, 52, 61, 61), as the last beams make one steel train or the next one. Not the Trust, and the goals stay as the owner wants them.
- **State at release** (27 Dec 2026): `trust074` clean in all parts on Levels 8 to 16 and on old saves; `goals074` on Levels 8 to 16; `dog070` with the door part, 30 of 30 runs (Levels 2 to 16); `live072` 34 of 34 plays; all parts of Levels 9 to 16, the older tests, the 0.70 to 0.73 sets and the film test (114 checks). Long play from Level 8 to 16 with the Trust bought by the robot, no jam, nobody stuck: 61 (see above), 51, 51, 42, 53, 69, 70, 72 minutes and Level 16's week.
- **Not proven:** once, on Level 16, in the part `late`, the bus stood 51 s behind a vehicle and only the night crew rode. The day had been jumped in the middle of the night change; it has not come back in more than 20 evenings since, and the long play reports every jam longer than six seconds. If a player tells of a bus that does not come: start there.

## Build 0.73: nothing stands in the valley that the owner has not paid for and seen built (test: `IV_SAVES=<folder with save_l7..l15.json> node tools/works073.mjs <url> <outDir> <8..16|old>`)
The owner (26 Dec 2026): from the furnace on "many buildings, machines, tools [were] already installed even [though] I didn't unlock [them] through prices ... I want because the user will engage with all things and feel they do it; set globally rules everywhere".
- **One list, one rule** (`game/works.js`, `WORKS` and `JOBS`): 47 buildings, machines and pieces of ground of Levels 8 to 16, and the older plates (bus shelter, shutters, conveyors, gallery, stands ...). Each is first a plot marked with lime and pegs, with a price board and a plate; when the plate is paid, Big Tom's men walk in and put it up;
  only then does it stand, work, stop people and count. The levels ask `W.done(id)`, `W.ready(lv)`. **A new building = one line in `WORKS`** (needs, price, seconds, ground, plate, men) and, if it is part of a level's model, its ground is covered until then (`makeCover`, `cutOut`, `userData.work`).
- **Levels 13 to 16 have two stages:** the *ground* is laid out with the first work, everything unpaid covered (`layOut` in `game.js`); the level *opens* (people, days, contracts) when `W.ready(lv)`. Its days count from the day it opened (`X.firstDay`: the next morning if later than 14:30), and every text that names a weekday asks `CAL`, never a fixed name.
- **Prices** (new, chosen by the builder from what an average player carries into each level; none changes a charter target): Level 8 $85,000 · 9 $295,000 · 10 $465,000 (the clock and four floodlight towers) · 11 $2.05 million · 12 $6.4 million · 13 $20.1 million · 14 $34 million · 15 $100 million · 16 $305 million. Every level can be paid from what is carried over, so nobody waits before he can begin.
- **The same rule in the shop** (`STANDS` in `game.js`): an improvement is on offer once the thing it improves stands; until then the page says what it waits for. (Runway lights were sold for a meadow: the long-play robot spent $510 million on Level 16's before it had a hall.) A new upgrade gets a line there.
- **Trees** on a plot are felled when the men begin (`G.fell`). **Loose parts and lamps** of machines (`LOOSE`), **unbought upgrades** (`fitLab11`, `fitDepot12`) and the walls of things not there (container bays, second substation, gallery) come with their building, not with the ground.
- **Old saves keep everything they have** (`W.load`: whatever level was finished counts as built): the rule shows from the next level on, or in a new game.
- **What grows under the men's hands is a roof** (found by `rain070`, Level 11): the roof finder read a washroom put up in that very frame at the middle of the valley, saw it "move" to its place and struck it off for good: rain, hail and snow fell through it. `findRoofs` works out every position first, and whenever something new stands (`rebuildNav` sets `M.roofAgain`, about three times a day) what "moves" is learned anew.
- **State at release** (26 Dec 2026): `works073` clean on Levels 8 to 16 and on a finished game (each level from its real start: plots empty, plates reachable, paid, built by men, the page loaded again halfway, the rain stopped by every new roof); long play from Level 8 to 16, paying at the plates, clean: 48, 53, 52, 46, 52, 71, 67, 72 game minutes and Level 16's week; every building of a level stands 2 to 4 minutes after it begins; all parts of Levels 9 to 16, the older tests, the 0.70, 0.71 and 0.72 sets and the film test pass.
- **Can be left unpaid:** Mess No. 2, the coil bay's roof (Level 9) and the clocking-on clock (Level 10) are in no charter line. Who finishes the level without them finds their plates waiting on the next one: nothing is given away. From Level 13 on a level only opens when all of its works stand.
- **For tests:** `__iv.startLevel(n)` still builds everything of the level at once (`W.all`) so that the older tests start where they did; set `window.__works = 1` before it to begin as the player does. `sim.mjs` always plays that way and pays at the plates.

## Build 0.72: whoever drives and whoever walks; tools in the hand; messages once (tests, all `IV_SAVES=<folder with save_l<n>.json> node tools/<test>.mjs <url> <outDir> <level>`: `sweep072`, `live072`, `queue072`, `way072`, `beside072`, `trips072`, `tools072`, `msgs072`, and `crane072` without a level)
The owner's five bugs (26 Dec 2026): two messages on the left flashing in turns; the broom held the wrong way round "like the shovel"; the car and the dog through each other at five o'clock; the supply lorry and dock 2's lorry through wall and pillar on the way out;
the owner (and the crew) crossing Mill Road twice to a car park next door. "I want globally set rules, like realistic approaches."
- **Vehicles, the laws** (`roadPaths`, `roadYield`, `gateFree` in `game.js`, `game/heed.js`):
  1. *A vehicle turns round its rear axle*, on arcs it can steer, and its whole body stays clear of everything solid. `sweep072` moves every body along every way over two days against every box and every other vehicle (it first proves that it sees a lorry in a pillar). Every lorry comes from the west and leaves to the east (Level 16: both by the west); one vehicle at a time in the turning ground.
     Found on the way: lorries driving through each other, the refit crane through the gate pillar, the car through the wicket's long leaf. For it, dock 2's gateway is as wide as its corner post allows, the works wicket has a pair of short leaves, and the car's place in the yard (Levels 1 to 5) is 40 cm further west: a person passes it on every side.
  2. *One question for both sides* (`HEED`): which ground will this vehicle's whole body cover on its own way from here? The driver stops while anybody stands on the next metres of it; nobody steps onto it while the vehicle is coming; whoever stands idle on it goes to the nearest clear place. Whoever stands *beside* the body holds nobody up unless the tail really swings over them
     (people are kept 1.40 m from a lorry's centre line and the old rule stopped it at 1.45: the owner walked up to a passing lorry and both stood there for good, Level 7, every second run).
  3. *Bodies are solid* for everybody (`bodiesSolid`, `forkBodies`), the export depot's forklift (Level 12) too: it had been left out of the list.
  4. *Whatever has stopped for .6 s is walked round* (`vehiclesStill`, the same outlines as the parked forklifts, `FORK_STILL`): every way over the road used to lead straight through a lorry waiting in the queue. Right beside something the margin shrinks to where one stands; the thing itself never opens (the owner was led through his parked car).
  5. *Out of the way means out of the line it goes in*, not of the one its body points in: a forklift about to turn towards the dog waited for him, and he stood clear beside it, for forty seconds.
  6. *People first, the dog last:* a lorry the owner stood in front of said it waited for the dog whenever he trotted past its nose; he went back, set out again, and so on for ever (`queue072`, last part).
  7. *Five o'clock:* while the owner sits in the car, the dog does not follow him (`boltSeeOff`): he sits clear of its whole way and looks after it.
- **Ways** (`game/way.js`): the net's way when it is a good one, else the shortest on the ground itself, a person 54 cm wide, no step on the road except on a zebra. Everybody asks `findPath`; at most three searches a moment, the rest get the net's way marked `todo` and ask again as soon as there is a search left. What it costs: a leg is held only against things near it (`nearLeg`), and who merely compares distances (`wayLen`) asks for a guess, not for a search; before that, Level 16 stood still for up to 0.2 s at a time. A way is remembered by the exact place *and turn* of whatever stands about, and looked at again before it is handed out: the way from before a forklift turned led through its corner, and the dog sat there "shut in" for eight seconds (`beside072`, last part). Whoever is shut in asks again every second. `way072`: from everywhere to everywhere, none more than a tenth and a metre longer than the shortest there is; `trips072`: the walks the owner named, as walked.
- **Hand tools** (`game/tools.js`): a tool is one stiff piece, a head on a shaft; the job says where the head and the hands are, and the arms reach for the shaft, whatever the figure does. The head rests on the ground that is really under it (up a ramp it lay in the slope), he sweeps where there is floor in front of him, and a tool is only in the hands while its job goes on. **A new tool = a mesh in `MAKE` and a hold in `POSE`.**
- **Messages** (`toast`): the same words stand once, are not said again just after they have gone, and never a third time in two and a half minutes, unless the player has just touched the screen. The cause behind the video: the timber contract and the buyers ordered again and again while the lorry was out; whoever buys without the owner asks `onWay` first.
- **State at release** (26 Dec 2026): the 0.72 set clean on Levels 1 to 16 (`live072`, `sweep072`, `way072` 16 each, `trips072` 2 to 16, `beside072` 4 to 16, `queue072` 5 to 16, `tools072`, `msgs072`, `crane072`, and `dog070` twice on each level), each of these tests failing on the 0.71 code or on the copy before its fix;
  `still071` clean (21 runs, now with a real Level 1); all older tests, all parts of Levels 9 to 16, the 0.70 tests; the long play of Levels 1 to 16 without a jam twice (Level 11 in 38 and in 58 minutes, the known swing; the others within their limits); the film test (114 checks). The computing time of a step is what it was in 0.71 (Levels 8, 12, 16).
- **Older tests that were at fault, not the game:** `fixes035` (the car's box fills the slot between car and fence), Level 16 part f (it laid the *middle* of a lorry on the line its rear axle runs on; it now uses the real body and allows 4 cm instead of up to 1 m), `beds070` (it ordered crates and tools at dock 2, which ships pipes only, so that order was never done),
  `dog070` (sitting clear of a lorry that backs in between him and the owner counted as being held up; and a lorry stood in one of its scenes that was not solid, so that whoever of the crew brushed past pushed him under it), `sweep072` itself (it kept the width of the Big Tom with its legs out for the road).

## Build 0.71: a machine that is not running stands still (test: `IV_SAVES=<folder with save_l1..l15.json> [IV_SAVE16=<a save late in Level 16>] node tools/still071.mjs <url> <outDir> <level>[p|f]`)
The owner's words: "timber are not available but some time machine showing crates animation on machine upper side without any orders or running machine ... check globally with all machines".
- **What it was:** the crate machine's compressor stands on its far side, the upper side on the screen, and topped itself up for 2.5 seconds in every 9 whenever there was power. Meant as life in the yard, read as a machine working on nothing. The owner is right: gone.
- **The law, at `ON_MACHINE` in `game/game.js`:**
  1. *One word says whether a machine runs* (`sawOn`, `pipeOn`, `toolOn`, `mill2On`, ... ; `run.xx` in the later halls), and all that moves, sparks, smokes, glows or sounds follows it. Both pipe mills, the tool press and the second crate machine drew (and made!) goods by a word of their own,
     `canRun`: they went on making pipes and crates while the mechanic serviced them or a refit was on.
  2. *What moves runs on the machine's own time*, not on `T` (`own()` in `level13.js`, `Y.wcT`, `Y.tbT`): it stops where it is and goes on from there. The Level 13 press's ram followed the world's clock and its thump the work, so sound and blow did not belong together; both follow the work now. The plate mill (Level 14) went on
     sparking and smoking when it stopped in the middle of a plate; now the plate goes dark on the rollers.
  3. *Every copy starts empty*: what is on a machine only while it works on it is hidden in the loaded model itself. A fresh copy used to show plank, half-made crate and finished crate until its first step: on the crane, on the low-loader, in the headquarters' lobby (Level 16), and behind any card open after loading.
- The research tapes (Level 15) turn only with power and somebody at the desks; the mechanic's lathe only with power; a broken machine sparks only with power. The test cell's fan (Level 13) had never turned: the model has no `ts_fan`, so a turning one is built in code and shows while an engine runs.
- **The test** watches every part of 24 machines at every step through work, no material and no orders, a power cut in the middle of the work, a service and nobody there. It fails if a part moves, comes or goes once a machine has not run for 6 seconds, and it must also have seen the machines at work with their parts moving.
  `13p` to `16p` put the owner at plant 2, `16f` at the airfield (those halls are only drawn while the owner is near). **A new machine = one line in its table, and its goods' names in `ON_MACHINE`.** In this game a worker's thirst and bladder run from 100 down to 0: 0 is urgent.
- **Level 11's play time swings between 37 and 79 game minutes, and that is luck, not this build** (three runs each from one save: 0.70 47, 58, 38; 0.71 37, 57, 47). The charter wants three inspections passed in a row, one visit a day. A power cut lasts up to 30 seconds and comes about every three minutes at the most
  (always a cut when no machine is running), so about one visit in seven meets one at the switchboard, fails, and the count starts again. `tools/sim.mjs` now prints every visit with what failed (`SIMDBG=1`). The owner was asked at the release of 0.71 and decided (26 Dec 2026): the inspector's rule stays as it is.
- **State at release** (25 Dec 2026): `still071` clean on Levels 1 to 16 and at plant 2 and the airfield (21 runs; all 24 machines seen at work and at rest; the 0.70 code fails it), the older tests, all parts of Levels 9 to 16, the 0.70 tests (stock, beds, rain, dog), the film test (114 checks), long play Levels 1 to 16 without a jam.
  In that long play Level 11 took 79 minutes (limit 60, see above) and Level 13 73 (limit 72); from one save Level 13 took 68, 68, 69 on 0.70 and 72, 68, 68 on 0.71: chance as well. Two tests were at fault, not the game: Level 15 part j counted a lorry Peg had booked before the owner came back; `rain070` took a parked tank for a roof.

## Build 0.70: the dog never sticks, rain stops at every roof, material at half stock, never 33 of 32 (tests: `dog070`, `rain070`, `stock070`, `beds070`, all `IV_SAVES=<folder with save_l<n>.json> node tools/<test>.mjs <url> <outDir> <level>`)
The owner's words: "many times struck on many paths ... completely solve that struck issue ... globally"; "when rain come, then rain pass canopy and rooftop's"; "when warehouse stock have any good down to 50% then related production material will be available from buy".
- **One walk for the dog everywhere** (`boltStep`, `dogPath`, `dogTo`, `boltFollow`, `boltDodge` in `game/game.js`). He used to have a walk of his own for each occasion (following, patrol, kennel, bench, night), each with its own
  way of sticking. Now there is one: he goes by the owner's footprints while he sees them (`dogSees`), else asks the crew's way finder, whose crew-only strips do not count for him (`navFree`). What had held him, each found by the test and each now a rule:
  1. *A way through something shut.* A way point in the middle of a gateway lies **inside** the gate when that is shut, and "ends inside" was allowed: 130 of 716 way points on Level 10 let him through a shut gate. Only where he stands and where he goes may be inside something.
  2. *A forklift that is not driving but still turning* was no obstacle to the way finder (it waits for .6 s of standing still), only to his body. For him it is solid as soon as it moves slower than 15 cm/s (`w.slow`), looked at ahead (`forkInLeg`), and right beside it the margin
     shrinks instead of falling away (`forkBlocks`).
  3. *Stepping aside decided anew every frame*: with a wall on his side he went to and fro in front of a lorry backing in (106 turns in 8 s, under it for 4 s). One decision, kept for .7 s, content with the room there is.
  4. *Beside the owner he is there*, whatever loop the last footprints make; also with a stopped lorry between them. Shut in he goes as near as he can and sits; no running to and fro.
  5. *Sitting* he is kept out of things too (something may be built where he is).
  Three watches (round one spot 3 s, no headway, no way at all) end in `dogSlips`, the last resort: he squeezes through for a moment, counted in `S.dogSlip` so that a test sees it.
  The test (`walk,places,scenes`, minutes, seed) walks him behind an owner over all levels, tries **every way point** with a gate and a forklift standing on it, and plays 24 scenes, the owner's video among them. `IV_TRACE=1` is the recorder: it writes down the last four seconds before
  every squeeze or treading on the spot, with everything near him. **Use it first; without it each of these causes took several blind runs.**
- **What falls stops at whatever is overhead** (`findRoofs`, `skyTop`, `underRoof`; rain, hail, snow, splashes). **No list of names:** everything solid over 1.7 m that stands still counts, read as a height map (25 cm) from its own triangles;
  what turns out to move (vehicles, crane, containers) is taken off for good. The first version knew roofs by name and size and passed its test: the test's view never left the owner, because a pinned camera only counts when a frame is drawn. With the
  view really there, gatehouses, control tower, transformer yard and the eaves of the big halls leaked. **A test must prove that it looked: it now also counts how much rain came over the roofs of each place, and compares every covered spot.**
  Drops are held against the roof all the way down (the wind carries them in under an eave). In front of the floor of a building that is drawn open nothing falls (`beforeOpen`). Costs about 0.2 ms a frame.
- **The buying rule** (`GOODS70`, `MATS70`, `matOpen`, `lotsNow`, `noOrder`, `orderMat`): each good has one line: where it is kept, how much fits, what it is made of (crates: timber; pipes, tools, valves: coils; beams, graded parts: scrap and ore).
  At half its rack or less its material is open: it can always be ordered, also while the lorry is out with something else (`S.delivQ`, it comes next), also on account, and when no lot fits just the room that is left is sold. Only a full bay says no.
  The Stock page shows it at the top with a button; once a day per good a message says so (`watchHalf`), if there is too little in the works to fill the rack again. Above half everything is bought as before. Peg, the night refill, objectives and warnings count what is on the way with
  `onWay(kind)`. The aluminium of Level 16 orders itself at half as well. **A new good = a new line in `GOODS70`.** Timber and steel stay free on Levels 1 and 2.
- **Never more on a lorry than was ordered** (`BED70`, `bedFull`: one gate for every good, both docks, whoever loads). Dock 1 asked only whether the whole order was ready, so while crates were missing a 33rd pipe went on (the owner and Gus; the crew asked first). A save with too much
  aboard used to lose the whole load when it was opened; now only what is too much goes back on the rack (`trimBeds`).
- **State at release:** `dog070` 60 of 60 runs clean (Levels 2 to 16, four seeds), `stock070` and `beds070` on Levels 3 to 16, `rain070` on Levels 2 to 16, all parts of Levels 9 to 16, the older tests and the film test (114 checks) pass. Long play in game minutes, Levels 1 to 15:
  33, 29, 40, 45, 53, 43, 51, 48, 55, 57, 46, 56, 68, 71, 72. Levels 13 to 15 sit at the upper edge (limit 72): anything that slows the works shows there first.

## Build 0.69: one rule for everybody (test: `IV_SAVES=<folder with save_l1..l14.json> node tools/rule069.mjs <url> <outDir> <parts>`, parts cash every last lists sites feed books queue tag laws7 laws11 laws14)
The owner's words: "when owner collected cash, still clerk going to collect cash ... make rules globally, because we can't make separate rules for each one".
- **The errand rule (law A: nobody walks for nothing).** Every walk that has a job at its end is a line in one table, `ERRANDS` (`game/game.js`): where it is
  (`at`), what lies there (`have`), what is wanted (`want`), what one trip takes (`cap`), what a machine is just finishing (`made`). `ON_ERRAND` says
  which walking state belongs to which line. One watcher (`errandWatch`) asks four times a second, for everybody on the way: is it still there, is it still
  wanted, after what others who are nearer will take? Twice no = `dropErrand`: turn round at once and look for the next job. The same table is asked
  before anybody sets off (`errandFor`), so chooser and watcher never disagree. **A new job = a new line in the table, never a check of its own.** Walks of
  another kind stand in `OVER` (no goods, but it can be over), `REROUTE` (goods in hand, another place takes them), `POST_WALK` and `OWN_EYE`
  (own check every step). Part `lists` reads the source and fails if a walking state is in none of them.
- **A job belongs to somebody without a gap** (`errandOf`, `cartJob`, `byTrolley`, `tripCap`; part `last`). The first version of the rule had a hole of one step: a loader who had just
  taken the trolley was 'idle' until his next step, the next free man took the job in that instant, the first one brought the trolley back, and so on. With every
  loader free and one load at goods-in it lay there for an hour, no steel lorry could come and the works stood (Level 6 not finished in 88 minutes; the long play run
  found it, the short measurements did not). Now the trolley in hand counts as being on the job, the job it was fetched for stands as long as it still needs
  somebody, and what one trip takes is reckoned with the trolley that is there to be fetched. **A claim must hold from the choice to the last piece; test it with everybody free.**
- **From Level 13 on** (`sitekit.js`): `p.go(x, z, need)`; `need` is the question. Whoever arrives and finds nothing in hand gives up the job (`giveUp`). Bookings
  (`X.booked`, `X.book`) are counted from the people themselves, so none can stay behind when somebody drops a job (`resCr`, `toJ`, `resO`, `bagN` are gone).
- **Queues follow the same rule** (`queueTail`; part `queue`): on the way to the toilet or the tap one goes to the back of the queue as it is now. The place used to be the
  one free at setting off, so after dinner five of six walked past the queue to its head and had to turn round in an alley one man wide (the now and then "stuck" of `fixes069`, 0.68 as well).
- **Measured** with `tools/waste.mjs` (`SIMWASTE=1 tools/sim.mjs`), 12 minutes a level, Levels 4 to 15: 477 walks for nothing, 12.9 km, in 0.68; 167 walks, 2.0 km, now, and
  only about one in nine of them reaches the end. What is left is a real change on the way (the owner or a machine was quicker).
- **Three more laws, measured in the same run** (`tools/laws.mjs`, `SIMLAWS=1 tools/sim.mjs`): goods neither appear nor vanish; goods change place only in
  somebody's hands, on a belt, a truck or a hook; nobody leaps; every penny has a line in the ledger. What they found, all put right:
  - half of the works' payments had no line (timber, steel, hiring, training, upgrades, land, adverts ...). `ledger` and `dayLedger` (one line a day
    for things that repeat) now stand at each of them, with the name of who paid or took it; `booked` adds them up for the test;
  - **the names in the ledger turned into "null" after a page was loaded again** (the save blanks every `by`, meant for people at work on a job; dated lines keep theirs);
  - planks got from the stock room to the machine's rack by themselves when the owner stood at the in-feed; coils and planks that found no room went from
    goods-in into the store by themselves after a minute (now `d.over`: the loaders carry them in and stack them in the aisle);
  - Plant 2's sandbags grew on the wall without anybody carrying one: they are on the trolleys now (`bag13`).
- **Timber and steel stay free on Levels 1 and 2** (the owner's rule of build 0.17): the supplier keeps stock room and rack full, so nobody has to carry planks there.
- **The owner is never lost behind a roof** (`behindRoof`, `roofShade`): a roof lifts when the owner is under it, but the camera looks down from the south, so
  north of a building it covered the owner completely (38 m² behind the office, 49 behind the melt shop, 97 behind the aircraft works, Plant 2's sandbags). There
  the owner has a name tag like the crew.
- **Display:** the round arrow at the screen's edge keeps clear of the message strip.
- **Pace, one long play from Level 1 to Level 15 on the final code:** 36, 30, 42, 43, 52, 40, 51, 47, 51, 51, 38, 51, 73, 68, 72 minutes for targets 30, 30, 40, 40, 50, 40, 50, 50, 50, 55, 50, 55,
  60, 60, 60 (±20%). Level 11 (38) and Level 15 (72, the limit) stand outside or at the edge as in 0.68; whether their targets change is the owner's decision, not answered yet.
  Level 13 stands near its upper limit in both builds: from one save 0.68 took 68 and 71, 0.69 took 71 and 68; in the long plays 0.69 took 66 and 73 (limit 72). Level 9 from one save: 71 in 0.68, 53 now.
- **Tests put right:** `player068` part `zebra` clears goods-in for its next lorry (the test keeps the steel bay full, and since `d.over` a full bay is emptied by hand, which takes minutes).

## Build 0.68: eight bugs from the owner's play on the phone (test: `IV_SAVES=<folder with save_l3..l7.json> node tools/player068.mjs <url> <outDir> <parts>`, parts crane dock2 steel own2 sup card tab ice gus gus2 hud back zebra; `IV_PICS=1` pictures)
The name `fixes068.mjs` belongs to build 0.58 (the offices). Look with `ls tools` before naming a new test.
- **Dock 2 without a second pipe mill:** pipes made at mill 1 for a dock 2 order stay on mill 1's own rack and go straight to the lorry at dock 2
  (`plan68`, `hold2P`, `S.l5.rack2`, `syncRack2`). Only what does not fit on the rack while the lorry is away goes to the warehouse.
- **Supervisors plan by need and deadline** (`plan68`, for every level): what each order still lacks, minus what is in hands and on the way, the
  order with the nearest deadline first. They know at the moment of signing that the owner has signed. Nobody fetches goods for a complete order.
  With a lorry at a dock and its goods lying ready, nobody puts stock away: every free pair of hands loads (one man used to walk 70 minutes a trip
  while the others tidied; from Level 9 a full rack that would stop its machine is cleared first).
- **One queue for steel** (`coilQueue`, `coilTurn`, `coilWants`; test part `steel`). Up to Level 8 steel is the real limit: one supplier lorry at a
  time, 8 coils a load, 85 to 140 s a trip, planks by the same lorry. Each machine's helper used to take the next coil for the own machine, so
  dock 2's 29 pipes left after 750 s of 292 while the press made stock. Now: orders before stock; an order with less than 40 s in hand
  (`hot`) has the coils it needs kept for it; otherwise the emptiest machine first. What mill 1 has in hand for dock 2 is not asked for again
  at mill 2. Loaders bring the coil while a machine's own helper is away (`helperOff`). Steel or planks lying at goods-in while an order waits for them are
  carried in first by two hands (`inUrgent`): the next lorry cannot come before.
- **The estimate is honest** (`planFor`): it counts the wait for steel (`steelT`) and the dinner hour. The supervisor's warning says whether to order
  steel or that it is on its way. A rush of 26 pipes in 180 s with an empty rack cannot be done by anybody: the card can be declined.
- **Level 9, the assembly bench comes first** for steel, plain pipe and the shed racks (`bench`, `keep9P`, `low9`, `shedTopUp` at seven tenths): since dock 2
  loads faster the bench ran empty and the charter's "fed" line came an hour late.
- **Level 13+, a full test stand:** whoever brings an engine and finds the stand and the rack behind it full takes it back to the line
  (`noRoom`; part q of `level13.mjs`; one man stood there 200 s until his drink ran out). Peg orders planks and steel by turns when both are short (`lastLot`).
- **Plant 2's pipes come straight from the first mill's rack** when the warehouse has none (`shutRack`, `c.tr` in `shutStep`): dock 2 takes the pipes as they come
  out, so none got as far as the warehouse and plant 2 had no pipe for seven hours (part k of `level13.mjs`). Nothing is taken from an order short of time.
  The bench holds back 12 pipes at the mill, not all its rack wants (`keep9P`): loaders stood idle beside 24 of them.
- **Works zebra, lorries coming in** (`near2` in `roadYield`): a lorry stopped for somebody at the kerb even with its nose already over the stripes, and the nose was in
  that person's way: both waited (Level 16: four minutes, with three vehicles behind). Nose over the edge = it goes on, as lorries going out have done since 0.67.
  `player068.mjs zebra` puts the lorry there at the moment a helper with a coil steps to the kerb (a window of 40 cm).
- **Level 15, the weld cell**: a finished hull stops the cell, so the south truck lifts it out before the tank hall gets a second set of tracks or turrets
  (`pieces()` in `level15.js`, part r of `level15.mjs`). Until 0.68 a Tarn's hull could stand there for up to nine hours while the tanks waited for hulls.
- **Pace of the test player over the release run (Levels 4 to 16)**: 45, 50, 37, 56, 47, 52, 51, 38, 52, 67, 67, 74 minutes. Two are outside the charter's 20%, and both were in 0.67:
  Level 11 takes 37 to 46 (target 50; 39 on 0.67 from the same save), Level 15 takes 67 to 75 (target 60). The targets are the owner's to change: ask first.
- **Level 16, a helicopter on tow at five o'clock** (`drawn` in `air16.js`; part o of `level16.mjs`): `Q.airDay` forgot the flight while the tractor was
  drawing her out. She stood on the pad with nobody's name on her and nothing flew until the page was loaded again (one of the 15-day runs, days 8 to 14). The
  long-run player now also reports a flight state without an aircraft.
- **The long-run player** (`tools/sim.mjs`) buys planks when the saws stand, not steel every time; `SIMCAP=<minutes>` stops a level early, `SIMDBG`
  prints every order with its limit and the time it took. Tarns are counted as built or proven, because they are proven in fives.
- **The owner loads dock 2 by the rules of dock 1:** from the rack, the warehouse, either mill, the crate racks.
- **The order card** counts only the lorry that belongs to the order ("16 / 10" was the last lorry driving off).
- **Back from another tab:** `letGo()` drops the joystick and keys, a new finger always takes the stick, sound resumes, a visible page is never
  taken for a hidden one; a lost WebGL picture (Android takes it from tabs in the background) is waited for, then the page loads itself again from the save (`glWait`, `#wake`).
- **The ice-cream van (Level 4):** the owner carries the tray, walks up to each worker, hands a cornet over, the worker eats it on the spot.
  Trolley holders too. What is left after 100 s or at the whistle is put by (`iceRound`, `treatStep`).
- **The crate machine's exchange:** the crane waits for the hail 20 s at the most, nothing hangs on the hook meanwhile, the lifts clear the canopy.
  **The freeze** was a light entering and leaving the scene: every shader is built again each time. Lights are made once and dimmed to 0, never
  added, removed or hidden during play (Level 14's two lights as well: `lamp14`).
- **Gus's farewell** (`FW`, `farewell`, `fwStage`): the morning's news, the call, everybody puts goods and trolleys back, forklift parked, the owner
  comes along by himself (his goods go back too), order clocks stand still, bunting, cake, song, his words, three cheers, the present, grandad's toolbox, the walk to
  the gate between two lines of the crew, then the whistle. It survives a page loaded again in the middle and every card put away.
- **An order given up, or a rush lorry that would not wait:** the valves and the graded parts on it come back too (`unloadBed`; part back, `IV_SAVE11=<Level 11 save>`).
- **Older faults found by the older tests:** the works wicket had no bar at night once dock 2's gates stood (`M.frontShut` was overwritten); Bolt trotted
  past an owner who had turned round, on to the end of his footsteps (`boltFollow`).
- **Tests that compare two runs start both from the same saved state** (Level 10 b, Level 11 e: the walked night was played on live, the other from a
  reload at the whistle, so the loaders' last armfuls differed). Money is compared to the dollar, with what the morning's stores cost.
- **Display:** the charter's line shortens its figures or drops "Charter" where it does not fit (`progFit`); messages move down with the
  guide's line at once; in a crowd only name tags that do not cover each other are shown.

## Build 0.67: Level 16, Iron Valley Corporation (test: `IV_SAVE15=<Level 15 save> node tools/level16.mjs <url> [outDir] [parts a-o]`; pacing `SIMSAVE=<Level 15 save> SIMDAYS=15 tools/sim.mjs <url> <outDir> 16 16`; rules alone `node tools/endless16.mjs`)
From Monday 2 March 1981, with no charter and no end (Bible 18.7): the last level of the story. Same spec and maps as Levels 13 to 15.
- **Files:** `game/level16.js` (the airfield's people, stocks, orders, the aluminium train, the shuttle's round), `game/air16.js` (the tractor, the
  hangar, every flight), `game/square16.js` (the headquarters, the town, the weekend shows, the contract board), `game/endless16.js` (series,
  medals, records, shows, legacy: plain numbers and rules, no three.js), `game/cards16.js`, `game/valley16.js` (the ground and the buildings);
  models `mallory_hd`, `ashcombe_hd`, `founder_hd`, `p16halls_hd`, `p16hangar_hd`, `p16mach_hd`, `p16hq_hd`, `p16town_hd`.
- **The first week:** Monday the ribbon on the square (grandad's last letter), at noon the airfield's gate; Tuesday aluminium and the first
  order; Wednesday Captain Hale, two Ashcombes, the first flight (the owner drops the flag, the camera goes along); Thursday the second jig;
  Friday the contract board. After ten Mallorys flown away the Founder jet may be built.
- **Every engine, airframe, rotor set and order is counted** (`ledger` in the test) over any reload.
- **Mill Road is one lane wide** where the shuttle to the airfield meets the lorries, the steel lorry and the car: `MR` in game.js. Whoever wants the
  narrow part asks `roadAsk`; cars and lorries of one direction may follow each other, nobody enters against them, whoever waits longest comes
  next. The turning into plant 2 (`X.jnTake`) is never booked over the head of a vehicle in front. A lorry stops short of the zebra by its own
  nose. Test part f, `drive_through.mjs`.
- **Seen from the camera only:** the camera always looks north and down, so a building that stands still has no back, no ends and no
  underside on its flat pieces (`World.seen` in `blender/ivlib/world.py`), which took a fifth off the three largest models. Never use it on
  anything that turns.
- **Junction rule:** a vehicle that holds a junction (`G.holdsWay`) and is blocked for more than 60 s by a standing one passes it (`through` in
  `Vehicle.step`). It is a last resort and is written to `G.jams`; every level test and the pacing run fail when that list is not empty. The two
  real causes are solved: the shuttle's wait line at its stand is calculated from its corners (`X.clearLine`), nobody pulls out in front of a
  low-loader coming down (`X.downLane`), nobody books a junction over the head of a vehicle in front of him (`take` in `patch`), and whatever is on
  Mill Road when Level 16 starts is known to the road rule (`roads16`).
- **Three standstills only the three-week players found** (each stopped the airfield or plant 2 for good): five beams aboard the shuttle and a rack
  the night had filled to the brim (`roomU`: after 40 s it goes on top; the night leaves room for what is aboard); a helicopter pushed into the bay
  before a Founder whose pilot was climbing in (`freeBay`, `goesNext`, `TW.b`; test part e); two Founders in the jigs and the engines always to
  jig 1 (`Q.waitJ`: whoever has waited longest; test part e). `tools/sim.mjs` now fails when an aircraft stays in one state for 240 s.
- **Three rare old faults the regression runs found** (all in older levels, all fixed in general): the gates shut 40 s after the whistle with somebody
  still at a job, five seconds before the night crew clocked on, and the night made nothing (Level 10; the gates now wait while `C.ns.st` is `wait`;
  test part c); a Tarn sent out of the hall announced herself (`X.outQ`) only 1.5 s later, a low-loader took the ring road in between, drove round
  behind her, and each waited for the other for good (Level 14/15; test part e of Level 14); the low-loader for the first Ironhill came before the
  turret was down, held the ring road for two minutes and went home empty (`Y.tankEta` now counts the hang; test part c of Level 15).
- **The car's way home:** its last metre lies on the works zebra (XC2 = 14.45, the car stops at 13.4). With its nose over the edge it drives on
  (`near2`), or it and whoever steps on wait for each other (three minutes, day 82 of a run). It starts at the road's west end (`carHomeward`),
  not where its mesh stood last: opened again in the night it used to give way to everybody between its parking place and the road.
- **Junction and lane together (`X.both`):** whoever goes on up the lane (shuttle home, low-loader or crane to Ironhill) waits at z 28, before the
  junction, and gets `jn` and `ln15` together or neither. Never let anything wait between z -6 and 12 on that road: the tail of a low-loader
  coming down sweeps 1.1 m over it. The way up runs at x -49.7. Test: part n of `tools/level15.mjs`, eleven moments for each of the two.
- **Thirst and the toilet:** below 18 a drink comes before dinner; whoever needs both goes to the toilet first and drinks at its tap; a wait far
  from the taps ends while there is enough left for the walk (22 at the test cell: the walk costs 12).
- **Nothing at plant 2 stands still for good** (0.66 had this fault; a player reached it when a Dunmore contract was open together with a Tarn contract
  in Level 15 or 16). A finished machine in the hall with no place outside shuts the hall for everybody. The Tarns waited for the fifth, and the fifth
  was the one in the hall. `shutIn()` in level14.js sees that for a Tarn, a Dunmore and an Abel; after 12 s the Tarns that are there go to the ford,
  however few. And a new tank contract counted tanks that had passed on the last one and still stood on the wagons (`made` 10, `ok` 8 for good):
  it counts `unpassed()` now, and `recount()` puts saves right. Test: part q of `tools/level15.mjs`; `tools/sim.mjs` watches that every open army
  contract gets on (40 minutes at most), because "no department stands dead" had only watched the old works. That check found one more: the weld
  cell made a third tank hull while the tank hall already held two, the hull lay in the cell for half an hour, and the Tarns got no hulls
  (`X.hullKind`: a tank's hull only while the hall has a place for it).
- **Who gets plant 2's hall (`X.nextHall`, `army`):** the first dozen Big Toms went before everything, and four army lorries once stood in the bays for
  forty minutes waiting for the fifth. The army fetches five and pays for five, so the machine that makes five full is built next; otherwise every
  fourth machine is the army's while a contract is open. `Y.row` counts the Big Toms in a row (not saved, a reload starts at 0).
- **The oil tanker's turn (`gives`):** it let every machine at the ring's west side go first and stood for a hundred seconds; now for 40 at most.
- **A man at a lorry's corner (`letPast`):** the lorry stops for whoever is within 1.45 m of its middle line, but he may not come nearer than 1.65 m
  to a standing one, so at its corner neither could go on (all levels with traffic on Mill Road; it stood all morning, six days out of ten, once
  the owner's car waited behind the lorry). Whoever a vehicle waits for and who cannot get round it steps just out of the strip it will sweep and
  stands there for 1.5 s. Test: part n of `tools/level16.mjs`. When a run jams, `tools/sim.mjs` now says whom each lorry waits for (`waitsFor`).
- **The owner's drive in at seven** asks for Mill Road like every other drive (`trip.phase = 'home'`, then `roadIn`). It drove in without, and stood
  nose to nose with the shuttle coming home from the airfield. Test: last lines of part f of `tools/level16.mjs`.
- **An offer is made once, whatever triggers it:** Doris Kemp asked for the training bench twice when the timer at the start of Level 9 went off after
  she had already asked (1 in 10, since 0.59). The offer sets `S.l9.doris` before anything can ask again. Test: part c of `tools/level9.mjs`.
- **Contract series ask only for what can be made now** (`endless16.js`): `E.ago` counts the days a thing was not made (3 days: not offered), `Q.owed(t)`
  is what open contracts still want, `swap` only takes things made within two days with something owed, and `settle()` changes an order that has become
  impossible when it opens. A series once asked for tanks for eight days after the last tank contract had run out. Test: `node tools/endless16.mjs`.
- **Darkness:** lamps of the new sites ask `G.darkK()` (`M.duskK`, `updateDusk`), not `M.lampK`, which only lives once the old yard lamps are mended.
- **Grade A parts are shared by three:** customers' lorries, plant 2's engine line and the airfield. `Q.keepA()` is what the lorries leave on the
  lab's shelf for the airfield (up to three crates of eight); part cards are sized by `freeA()`. `dry()` sends the shuttle when the jet shop is
  short, however full the jigs' rack is. Without this the first Mallory came on Thursday instead of Wednesday.
- **Measured (two automatic players, 15 days each):** first Mallory flies on Wednesday, 31 and 29 aircraft built, first Founder on day 10 and 11, no
  aircraft order late, save 59.5K of 64K characters, 1,170-1,190 goods a day, 12.1-12.4 kWh per hundred goods (medal limits `MEDALS` in endless16.js).
- **Evening:** `evening()` in valley16.js: lit front windows and lamplight before the doors, two draw calls, only when it is dark, out while the
  owner stands inside a hall.
- **Endless upgrades** (crate machine, fuel saver, quick hands, bigger pallet): every step past Level 15 counts for a quarter (a third for
  the pallet) and costs 15% more than the last (`PG.eff`, `PG.stepCost`). Read them through `upE(id)`, never `S.up[id]`. People stay at a
  walk: 2.4 m/s at most, on every site.

## Build 0.66: Level 15, the Industrial Group (test: `IV_SAVE14=<Level 14 save> node tools/level15.mjs <url> [outDir] [parts a-r]`; pacing `SIMSAVE=<Level 14 save> tools/sim.mjs <url> <outDir> 15 15`)
Monday 14 to Monday 21 April 1980, $600M, 60 minutes. Same spec and maps as Levels 13 and 14.
- **Files:** `game/level15.js` (the plant's part), `game/hill15.js` (Ironhill, the low-loaders, the course, the tank train), `game/valley15.js`
  (the ground and the buildings), `game/cards15.js`, `game/research15.js` (the research tree, plain numbers and rules only); models
  `bigtom_hd`, `ironhill_hd`, `p15halls_hd`, `p15mach_hd`, `p15power_hd`, `p15hill_hd`.
- **What it adds:** Prof. Aldous's research office (four paths of four projects, one at a time, payback shown before the choice, never
  needed), the Big Tom crane, the track shop, the turret line, the tank hall, Ironhill behind the railway with two low-loaders, a level
  crossing and a test course, the tank train, Peg Rourke in charge of plant 1 while the owner is away, our own power station.
- **Every crane, hull, turret, set of tracks and tank is counted** (`ledger` in the test), over any reload.
- **Dates:** Tuesday the first Big Toms, Wednesday track shop and turret line, Thursday the tank hall and the first Ironhill (the owner lowers her
  turret), Monday 21 the power station and the tenth tank.
- **Who gets the steel** (`X.ext.first`, `X.ext.press`, `X.keepG`): tracks while the tanks have fewer than two sets in hand, then the next
  crane, bulldozers' frames only from a rack of 20 beams or more. The south forklift brings the tank hall its pieces before any hull for a
  Tarn (`pieces`). The vehicle hall is kept free for a Tarn only when her hull is there (`X.keepHall`).
- **The ring road** (`X.turn(who, ok)` in level13.js): whoever asks books the next turn; the booking falls when anything but the others'
  turns is in the way, and when nobody has asked for three seconds. `X.inFront(v)`: nobody takes a turn past somebody who already stands
  there. Whoever holds a stretch drives on and asks for nothing more. Nobody drives out across the bridge road unless there is room on the
  far side (`farFull` in level14.js). No Tarn parks on the ring's west side once tanks are built.
- **The engine test cell** (Levels 13 to 15): its door stays open for anybody on the way in, an engine on the stand is tested before the
  stand is serviced, and no trolley is left inside. Until 0.66 the stand could stay dead for a whole day.
- **The export depot ran dry in every build from 0.62 on.** The night shift puts back a copy of the works at seven (`restore10`), but the
  trains are real: a train that left in the night came back as full boxes without a train, and one that came in the night lost its empties.
  In time two boxes stood in one place, or there was none, and no export train could be loaded again; in the pacing runs from Level 13 on
  that was nearly always so. Now the copy is matched with what the trains took and brought (`nightTrains12`), and an older save is mended on
  loading (`mend12`). `level12.mjs` part i; `crane_check.mjs` now begins with every way the boxes can stand on a morning (1,469).
- **`tools/sim.mjs` ends every level with "no department stands dead"** (25 minutes without a crate, a pipe, a beam, a train ...) and "no order
  lies about at four times its deadline". The depot above had stood still for three levels and no test had said so.
- **The same things stand there after a reload** (part a): every group and every solid thing, compared. It found the east kiln ground built
  twice and a solid block where the tank hall's crane was not yet.
- **At 360 px nothing runs over an edge**: every card and every office page was measured; the rules are at `.sheet.story>*` in index.html.
- **The bicycle, the low-loader and its tank** could block each other for good at the ring road: the rider had looked whether the road was
  free, walked to the bicycle and set off without looking again. Now a rider looks again when mounting (`BIKE_OK`, `bikeRoad`) and gets off
  when held up for long (`offBike`). `level15.mjs` part p builds that very morning.
- **Peg Rourke and Dolores Marsh both order.** Peg buys only while the owner is away from plant 1; Dolores's contract of Level 8 sends planks
  whenever the stock falls below the reorder line. A test of one must not count the other's order.
- **`Y.rate()` counts the engineers on the staff**, not those at a desk (the office reckons with it). They come over the bridge at seven and sit
  down about 45 seconds later.
- **Checked:** Level 15 parts a–p, Level 14 parts a–k, m, n, Level 13 parts a–p and Level 12 parts a–i, all passed (Level 12's part i needs more than 420 s when other browsers run: give it 900). The older tests again: sales_trip, level3 to level8, night, workday, car_sweep and the fixes tests, all passed. `layout_lint` and `solid_audit` on Levels 13 to 15 without a new remark; `crane_check` on 1,469 mornings. Against 0.65, six saves of Levels 8 to 12 play the same for 4,000 steps. Pacing: Level 12 53 minutes, 13 67, 14 68, 15 69 (limit 72). The packaged phone copy starts a new game, a Level 14 and a Level 15 save with no error and nothing fetched from outside. The opening film test: 113 checks, all passed.

## Build 0.65: Level 14, the Automated Line (test: `IV_SAVE13=<Level 13 save> node tools/level14.mjs <url> [outDir] [parts a-k,m,n]`; pacing `SIMSAVE=<Level 13 save> tools/sim.mjs <url> <outDir> 14 14`)
Monday 8 to Monday 15 January 1979, $260M, 60 minutes. Same spec and maps as Level 13.
- **Files:** `game/level14.js` (the level), `game/cards14.js` (its cards); models `tarn_hd`, `p14mach_hd`, `p14halls_hd`. Level 14
  hangs on Level 13's sockets (`X.ext`, `X.taken`, `X.noTender`, `X.standIn`, `X.buildK`, `X.keepHall`, `X.keepG`, `X.fordDue`,
  `X.outQ`, `X.westQ`): Level 13 without Level 14 never sees them.
- **What it adds:** Dr. Cole's robots (the engine line, the plate mill or the lab's lathe: the player's choice), two technicians and their
  faults, the plate mill, the weld cell, the battery bank, the Tarn carrier and the ford. Nobody is laid off: whoever a robot
  frees gets other work. A robot never replaces a whole job (Tommy Pryce, the pendant, the fault lamp).
- **Every plate, hull and Tarn is counted** (`ledger` in the test), over any reload.
- **Tarns wait** in the five handover bays, on three gravel places, on the bulldozers' spots and, from Friday when all those are full,
  nose to tail on the west side of the test track (`SLOTS`, places 11 to 14, `slotAt`). While any stands there no bulldozer and no
  low-loader is started (`X.westQ`), and the contract cannot be given up. Never on a ford day.
- **The ford** (`ford`, `muster`, `launch`): the first Tarn swims alone and comes home over the bridge under its own lock (`solo`);
  then fives. The next run's drivers walk over while one swims (`Y.pre`, a list). Tarns from the track go first.
- **Who goes first on the ring road:** the solo Tarn at the gate (`atGate`), then a new Tarn out of the hall (`first`), then the next run.
- **The hall never waits for its driver:** Mickey or Walter, whoever is nearer, is called as early as the walk takes (`early`).
- **Every jam the pacing runs found is a test** in parts k and m.
- **The last half metre of a walk is walked straight** (`sitekit.js`, `walk`): somebody standing on or beside a work spot used to hold
  the walker off it, who then circled it for good on a slow phone (about one approach in ten). Levels 1 to 12 already had this rule.
  Part k makes 2,400 approaches to an occupied spot.
- **Level 13, the last Monday:** a lap and the bicycle home take Mickey 93 s, the hall needs 57 s for a lorry, so every finished lorry
  stood there for half a minute, and longer over dinner; Level 13 ran at 69 to 74 minutes against a limit of 72. Now Walter takes a lorry
  round whenever Mickey is on the far side or eating (`lapDriver`), the two never eat at the same time, and a call passes on when the
  one called goes on a break. `level13.mjs` part m; the limit was not touched.
- **The ring road is shared (Level 13 too).** One lock used to let everybody round it one at a time. Measured: it was taken for about
  1,600 of 2,000 seconds and the hall stood still behind it (the county's low-loader 12 visits of 49 s, a lap 57 s, a bulldozer 36 s).
  Everybody drives round it the same way, so they may follow one another: the low-loader comes in behind a lap or a bulldozer
  (`followIn`), the next machine leaves the hall while the low-loader loads or the convoy drives out (`behind`), and whoever is second
  waits at a line on the west side (`westLine`, `WAIT_Z`) and has the ring next (`X.nextUp`). The low-loader is not rung for when a
  machine is about to come out. Level 14's Tarns keep their own rules. Any new vehicle: take the lock with `lockTrack`, never read
  `X.lock` alone. `level13.mjs` part o, which also lays every vehicle's outline over every other one (`watchTouch`).
- **What a big order is short of is never sold or spent on something else while it runs.** The shared road made the hall faster, and
  that starved the Tarns: about 20% more bulldozers early in the week and six to ten engines sold during the Board's order, each with
  four precision parts in it (a Tarn takes eight in all), so the parts rack was empty from Thursday and one timed run in three missed
  Monday's last crossing (73 minutes against 72). Now up to six engines wait at the hall and only the rest is sold (`X.hallEng`), and no
  bulldozer is begun with fewer than three engines or in front of a hull that is under a minute away (`X.keepHall`). Part k test ten.
  Level 15's tanks take two engines each: they need the same care.
- **In the morning, whoever has the farthest to walk is through plant 2's gate first** (they came in by roster number, the hall last).
- **Nothing drives through anything solid** (`tools/drive_through.mjs`, part n of both levels): it found the river gate's wire across the
  open gate, the low-loader's trailer on the rail in the bends, and bulldozers turning through the fence. All three fixed.
- **An old bug found by the pacing runs:** a worker on the way to put a hand cart away could have it put away for them (dinner, a
  drink); the next step failed and stopped the whole crew of plant 1 (`cartArrive`). Fixed; part o checks it.
- **Tests that count seconds of a machine must leave out seconds of a robot's fault:** faults come at random (part c failed one time in ten).
- **Checked:** `level14.mjs` parts a to k, m, n and `level13.mjs` parts a to o on the final code; pacing nine runs of Level 14 at 66 to 71
  minutes (limit 72; one of the nine finished just after Monday), six of Level 13 at 67 to 72, all without page errors or anybody away;
  Levels 3 to 12, workday, night, sales trip, car sweep and the older fixes; `layout_lint l14` and `solid_audit l14` list exactly what
  they list for Level 13; `prologue.mjs all` alone, 114 checks. `level3` and `workday` run in real time; since build 0.68 they draw only for their pictures (4 to 5 minutes each).
- `SIMWHY=1` on `tools/sim.mjs` now also lists every job of the vehicle hall, every visit of the low-loader and every evening, step by step.

## Build 0.64: Level 13, the second plant (test: `IV_SAVE12=<Level 12 save> node tools/level13.mjs <url> [outDir] [parts a-o]`; pacing `SIMSAVE=<Level 12 save> tools/sim.mjs <url> <outDir> 13 13`)
Monday 6 to Monday 13 March 1978, $110M, 60 minutes. Spec `plans/act4_build_spec.md`, maps approved 22 Dec 2026.
- **Files:** `game/sitekit.js` (paths, people, vehicles and stock for any extra site), `game/valley.js` (the bridge, the
  river, plant 2's ground and buildings), `game/level13.js` (the level), `game/cards13.js` (its cards). `game.js` builds them
  only from Level 13 on (`site13()`), so Levels 1 to 12 play as before (`same_play`, six saves).
- **Two plants, one shuttle.** Plant 1 sends valves, parts, pipes and beams; plant 2 makes engines, presses frames and builds
  the Abel bulldozer and the Dunmore lorry. Every piece is counted (`ledger` in the test): nothing is made or lost by a reload.
  What to carry next is `wantOf`/`urgency`; beams are ordered by what the press and the hall each still lack (`beamWant`).
  Plant 1 keeps some steel and parts back when plant 2 runs dry (`reserve`), and the night shift's spare goods fill plant 2's
  shelves (`nightTo`).
- **The ring road takes one heavy vehicle at a time** (`X.lock`), the low bay's crossing and the mouth of Bridge Road are
  one-at-a-time patches (`ZN`, `JN`). Anything new that drives there must take them. The works bicycle only rides along.
- **The hall** (`HALL`, `next`): turn and turn about, Dunmores first once the army has been; none while its five bays are full.
- **The army's morning** (`X.army`): from Monday, with five in the bays, nothing new goes out until the convoy has come.
- **Whoever stands where a vehicle must go steps aside** after twelve seconds and goes back when it is past (`sitekit.js`).
- **For later levels:** `X.ext` (carry, fork, step, label, objective, auto, dead, day, sold) and the tables `X.HALL`, `SRC`,
  `DST`, `NODE`, `LINK`, `JOB`, `POSTS`.
- **Found by the tests:** the tenth lorry backing in met an army driver standing in its bay, and neither ever moved again;
  the shuttle and the low-loader met nose to nose at Mill Road; six beams at a press with nothing to press counted as stock,
  so no more steel came for the hall. Each has its own test now (parts f, i and l). The forklift driver slid home still
  sitting; now drivers get down first, and the day does not close until plant 2 is empty too (`L13.gone()`). The works
  bicycle stood in plant 1's yard until plant 2 was first seen (the solid audit; part a).
- **The layout lint has one known note:** plant 2's shuttle racks stand in Level 11's "way round the lab" zone, as on the
  approved map; there is still a way round.
- **The ring road and the low-loader:** nobody rings for the county's low-loader while a machine has the ring road, and while it is on its way in (`llDue()`) the hall keeps its next machine. Before this it could stand across the lane at plant 2's gate for up to 50 s. `tools/level13.mjs` part i keeps the 45 s limit and prints the day's longest wait and who held the road.
- **Checked:** the level's own test, parts a to l, on the final code; the tests of Levels 3 to 12 and the older fixes on the
  code just before the low-loader rule (which only Level 13 runs); `same_play` on six saves of Levels 8 to 12, 4000 steps
  each, identical to 0.62; layout lint and solid audit (nothing new but the racks above); a normal load with full drawing.
  Pacing, a simulated player who never helps: 70, 69 and 72 minutes before the low-loader rule, 72, 71 and 72 with it, against
  a limit of 72. **There is no room left:** anything that slows plant 2 needs a new pacing run. The opening film (`prologue.mjs`, 114
  checks), and part a again on the packaged phone copy.

## Build 0.62: Level 12, the Export Depot (test: `IV_SAVE11=<Level 11 save> node tools/level12.mjs <url> [outDir] [parts a-h]`; pacing `SIMSAVE=<Level 11 save> tools/sim.mjs <url> <outDir> 12 12`)
Monday 18 to Friday 22 April 1977 (Friday 8 April was Good Friday), $45M, 55 minutes. Spec `plans/act3_build_spec.md`, map `plans/level12_plan.png`.
- **The meadow** between the assembly shed and the railway, let by Lady Ashcombe at $60,000 a week (`LEASE12`, Friday's
  accounts). Through `MEADOW_GATE`: the canopy with the goods rack and the packer, the dispatch hut with Hank Odell's hooks,
  the gantry crane, the container stacks, the siding, the second substation and the fourth WC block (`WC_FRONT` 6, 7).
- **A container is only ever moved, never made or lost** (`S.l12.box`, each with its place `at`): three live at the terminal,
  and the train brings an empty for every full one it takes. A reload can never lose or double one: a lift under way starts
  again, a train coming in is found in the siding, one that was signed has gone.
- **The third order** (`S.order3`, `exportSpec`, `signExport`): exactly ten goods to a box. Its slim ticket is under the lorries'
  (`#ticket3`, `trainSay`). Whichever card has the least time is first, or the one the owner puts on top (`top12`).
- **The terminal's forklift** (`fork12`, `LANE12`) shares one lane with the yard's: each waits outside while the other is in
  (`yardForkIn`, `fork12In`). Valves always go by hand, from the shed's pallet (`termTask`).
- **The crane** (`updateCrane12`) stops for anybody below, for a gale (Tuesday afternoon) and for lightning.
- **The night** packs for the train too, once the terminal's own floodlights are bought (`nightPack12`, board line `x`).
- **The crane's rule** (`nextLift`) never leaves a box buried: an empty set down on a sealed container once kept the train in
  the siding for good. `node tools/crane_check.mjs game/game.js` walks every arrangement there can be; run it after any change
  to `nextLift`, `nightCrane12` or the places a box can stand.
- **Prices** at Level 12 are 11.5 times the base (`econ`), from the simulator.
- **Found by the tests:** signing or reloading with the crane in mid-lift could lose a container (`trainGone12`, and the train
  waits while anything on a wagon is not sealed); the crane's beams had gaps one could walk through; reel, buffer stops and the
  gap by the shed had no boxes; the second substation is an hour's work from the moment the men arrive, not from the order.
- **Checked:** `level12.mjs` parts a to h; `crane_check` 165 arrangements; pacing 52 minutes from the real end of Level 11
  (55 wanted, 44-66 allowed), money done at 48, nine trains, no page errors; `layout_lint l12` (the terminal's forklift in its own
  lane, the crane rail over the track's edge) and `solid_audit l12` (nine slivers: the hut's step, the fence, 5 cm at the crane's
  beam); draws 372 at the most (Level 10 on the same spots: 381); level3-8, 9 (a, b, d), 10 (a, b, d), 11 (a-g), workday, night,
  fixes029, 033, 039c, 042, 044, 050, 066-069, sales_trip, car_sweep, prologue (113 checks).

## Build 0.61: Level 11, the Quality Lab (test: `IV_SAVE10=<Level 10 save> node tools/level11.mjs <url> [outDir] [parts a-g]`; pacing `SIMSAVE=<Level 10 save> tools/sim.mjs <url> <outDir> 11 11`)
Monday 4 to Friday 8 October 1976, $18M, 50 minutes. Spec `plans/act3_build_spec.md`, map `plans/level11_plan.png`.
- **The strip:** 13 x 16 m of Abel Thorne's field through a new gate (`LAB_GATE`) in the forklift yard's west fence. The lab
  (`blender/assets/lab_hd.py`), a parts stand by the gate, a beam rack on the lab's north wall that the beam truck fills
  (`LAB_L`), a low timber rail along the north edge, and the third WC block on the lab's east wall (`WC_FRONT` 4, 5).
- **Parts:** one beam makes one part: lathe 20 s, rig 5 s, stamp A, B or reject (`updateLevel11`, `latheReason`, `rigReason`).
  Nothing about a grade is luck: the steel, the tool, the rig's calibration and the hands decide it (`WHY11`), and a
  reject's tag names the one to blame.
- **On the way out:** the lab's helper carries good parts to the stand, the yard forklift takes them to dock 1
  (`fork.dest`), or a loader's trolley when nobody drives. Ordinary orders take Grade B first, premium ones only A.
- **Inspections:** Mr. Whitlow is rung for (office, Machines), one visit a day from Tuesday. With a first visit on Thursday
  three passes could not fit into the level.
- **Night board:** a fifth line, Parts, sold ungraded by the trunk lorry when the stand is full.
- **The office's order cards** use their full width (`.offer .kv`), and a level's name takes its own line on a phone's plate
  instead of being cut off (`#lvl .t`), measured at 360, 412 and 900 px.
- **The wall order board** holds six cards (two rows of three) from five cards on (`boardN`, `boardTex`).
- **Pace:** 47 minutes from the real end of Level 10 (50 wanted, 40-60 allowed); money done at 34, the 300 parts at 37, the
  third pass at 43. No charter target changed.
- **Found by the tests:** a part the owner laid in the tray jumped straight back into the hands (`owner.labPut`); the sink, the
  swarf bin, the filing cabinets and the gallery's step had no boxes, and the mechanic's work spot was on the bin; the walking
  point by the parked forklift ran through its side.
- **For whoever writes a test:** a crewman taken out of the staff list by hand must be off his vehicle first. A forklift left
  across the head of the dock's ramp stops every loader for good, which cannot happen in the game (a driver only gets down in
  the bay). It cost three false trails.
- **Checked:** `level11.mjs` parts a to g; pacing above, no page errors, nobody away for two minutes; `layout_lint l11` and
  `solid_audit l11` nothing of the lab's (five 5 cm slivers at the old north fence); level3-8, 9 (a, b, d), 10 (a, b, d),
  workday, night, fixes029, 033, 039c, 042, 044, 050, 066-069, sales_trip, car_sweep, prologue (113 checks); draws 344 at the most
  (Level 10 on the same spots: 381).

## Build 0.60: Level 10, the Night Shift (test: `IV_SAVE9=<Level 9 save> node tools/level10.mjs <url> [outDir] [parts a,b,c,d]`; pacing `SIMSAVE=<Level 9 save> tools/sim.mjs <url> <outDir> 10 10`)
Monday 5 to Friday 9 April 1976, $8M, 55 minutes. Spec `plans/act3_build_spec.md`. All of it follows `updateLevel9` in `game.js`.
- **The week:** Monday Big Tom raises four floodlight towers and Rosa Delgado of the General Workers brings her terms (a
  quarter over the day rate, a hot meal, nobody on both shifts). Tuesday the Pellings and theirs sign on: a night crew of
  its own (five operators, two loaders, two helpers, a fitter, a forklift driver), so the day posts never move. Thursday the
  makers' price list for tier 3. Friday the choice of Saturday overtime.
- **The evening** (`S.day.closing.ns`, `nightGate`, `nightTick`, `NIGHT_S`, `WALK10`): at the whistle the owner walks the
  night (three minutes, 18:00 to 02:00), goes home, or shuts the works. The day crew go off shift whole (`handOver`, `offShift`)
  and come back whole (`handBack`).
- **What a night makes is one sum** (`nightOut`, `LINES10[k].out`), the same walked or at home. The stock is put back to
  the handover (`snap10`, `restore10`) and the sum goes in (`shiftBook`): the warehouse first, the rest on the trunk lorry
  at 70% of the trade price. It earns only while the game is played.
- **The shift board** (office, Staff; and on the corridor wall): each line on or off, five operators to share. Its last row is
  the stores order: the night crew leave the stock room and the coil bay full for the morning, at the usual price (`fill10`).
- **Look:** `NL10` and `updateNightLight` (sky, moon, a roaming flood lamp), `#night10` the dark round the edge of the picture.
- **Prices:** `econ` 7.0 at Level 10 (4.95 at Level 9). The days are bound by one supply lorry at a time.
- **Found by the tests:** a night operator's machine pace slowed his walk too; pipes in a loader's hands were counted twice
  after a reload; the day foreman's rule sent an idle night operator to a machine that was off the board (four crates from
  nowhere); a tier 3 cabinet on the crate machine waited for a crane that never came (`craneRefit`); Friday's night and
  Saturday go on next Friday's account (`payNext`). Those with the longest walk down tools first for supper (`supperSoon`).
- **The simulator** starts a level on the next morning, as the game does. Started on the same day, the ore train had
  "already come" and the melt shop stood idle.
- **Older faults Level 10 brought out, all fixed here:**
  - A loader (or the day's packer of the lorry) caught by the dinner whistle with a job half done stood by the lorry after
    the hour: the job is now picked up again where it was left.
  - Nobody ever serviced the assembly bench: its condition ran to 0% and it stayed about 15% slow for good. The mechanic has
    it on the round now (`P.benchFix`, `what:'bench'`), and every new machine has to be put on that list.
  - The floodlight beams stood in the fog like slabs with a hard edge, and shone on in a power cut: they are brightest where
    one looks through the middle and fade to nothing at the edge (`beamMat10`), and go dark with the power.
  - The order ticket (top right) knew nothing of valves, so a valve order read "Covered: waiting for the truck". It lists
    them, how many are made, and what the bench waits for. A new product has to be added to the ticket too.
  - On a phone the row of small chips under the level plate ran off the right edge at night, at dinner and on pay day (the
    breakdown count was cut off): no date beside a word there (`dayClock`), and the chips sit closer. Measured at 360, 390, 412.
- **Checked:** `level10.mjs` parts a, b, c, d; pacing from the real end of Level 9: 49 min (55 wanted, 44-66 allowed), no page
  errors; `solid_audit l10` clean; draws 378 at the most by day, 337 by night (Level 9: 324; the four towers and the night
  crew); level3-9, workday, night, fixes029, 033, 039c, 042, 044, 050, 066-069, sales_trip, car_sweep, prologue (113 checks).
  `sales_trip.mjs` now watches the car on every step: it drove home inside one long burst and was "never seen".

## Build 0.59: Level 9, the Assembly Plant (test: `node tools/level9.mjs <url> [outDir] [parts a,b,c,d]`; pacing `tools/sim.mjs <url> <outDir> 9 9`)
Monday 8 to Friday 12 September 1975, $3.5M, 50 minutes. Spec `plans/act3_build_spec.md`, map `plans/act3_layout.json`.
- **The plot:** the old dairy field east of the works, through a new gate in the east fence. The assembly shed
  (`blender/assets/assembly_hd.py`), Mess No. 2 (`cabin9_hd.py`), a second WC block and a tin roof on the coil bay
  (`level9.py`). The roofs lift when the owner is inside, and at dinner Mess No. 2's lifts from its door step.
- **Valves:** two pipes and a tool, 15 s, at the bench (`benchOp`, `benchReason`, `RACK9`, `LEGS`). Doris Kemp walks in on
  the Monday. Parts go by hand in the shed until the three conveyors are laid (`conv1..3`), then on the rollers.
- **Charter:** $3.5M, 250 valves shipped, 3 conveyors, insurance (Mr. Quill), the storm repaired, a full day with the
  bench never starved, reputation 78%. Thursday's storm shuts the coil bay until Big Tom has mended it.
- **The full day** adds up 7.5 hours at the bench (`FULL9`, `L.ran`), overnight too; a wait for parts of more than 8 s runs
  it back five times as fast. By calendar day, or set back to nothing, it hung on luck: one late steel lorry cost a day
  (pacing runs of 53 to 66 minutes with nothing else changed).
- **Steel:** heavy coils from Level 9 (`coilP()` 8 pipes, `coilT()` 12 tools; before that 4 and 6), lots of 4, 8 and 12,
  a bay of 15, three coils to a trolley (`CART_COILS`). Loaders fill the shed's racks before the lorries while a rack is
  under half (`shedTopUp`); the second mill leaves a short coil for the first (`mill2Waits`, 40 s at most).
- **Older faults Level 9 brought out, all fixed here:**
  - The queue at the yard WC could jam for good. The beam truck counted people *behind the alley fence* as in its way,
    stopped, and asked them aside again and again. A vehicle now stops only for people on its own side of a wall
    (`wallCrossKey` in `updateFork8` and `forkYield`); after three asks running he goes on his way (`askFree`); the lane by
    the WC is one person wide, so the next man lets the last one out (`wcLaneBusy`); no leg of an errand lasts past 90 s.
  - A worker loaded from a save could stand inside a rail for good: starting places are counted per role (`homeOf`), and
    whoever is inside something solid is put on clear ground with a way on (`roomAt`, `stepOut`, `c.outStep`).
  - A booked order never started if the player kept taking board cards (`promised`).
  - The new plot's front corner was open on the plan, and the crew cut in past the transformer: fenced across.
  - A belt with a count on the rack but no model to pick up waited for good: it now puts the rack right (`updateBelts`).
- **Checked:** `level9.mjs` parts a, b, c, d; pacing from a real Level 8 save 50 and 52 min; `layout_lint l9` nothing new,
  `solid_audit l9` 0; draws no more than Level 8 (324 at the most in the yard, 188 in the shed); level3-8, workday, night,
  fixes029, 033, 039c, 042, 044, 050, 066-069, sales_trip, car_sweep, prologue (113 checks). Tests that waited in real time (sales_trip) or looked
  a moment too late (fixes029's dog) failed on a busy machine: count in the game's own seconds (`v.step`).

## Build 0.58: the 13-bug sweep, the Mill Road offices, the walk-in melt shop (tests: `node tools/fixes067.mjs`, `fixes068.mjs`, `fixes069.mjs` `<url> [outDir]`)
The user sent screenshots and videos with thirteen bugs ("fix all issues systematically and comprehensively"); options
chosen on the plans: offices "option 2, buy a plot in Level 5 and give the full construction contract to Tom", plan 1,
cost 1, paid staff; the melt shop plan 1 (`plans/melt_shop_plan.png`).
- **Bugs 1-6, 8, 10, 12, 13** (commits 3fe0872, 58fe432, 2dcd8f5, 5288f29; test fixes067): the owner cannot run, feed or
  mend a machine with the trolley or a load in his hands (1); the trolley's bed is solid at posts, kerbs, the ramp's
  sides and deck edges (2, 6); Ada's corner plot (dock 2, its ramp, the fence) is built only once bought, with no dock 2
  calls or snow work before (3); the crate machine's sawdust heap no longer sits as a dark box on the operator's spot
  (4); whoever holds a forklift up steps right out of its way, the supervisor signs by the lorry's side, spots beside a
  worker keep out of the forklift lanes (5, 10); headlamps and wipers only while an engine runs (8); a coil used up in
  mid-air stays gone at mill 2 (12); pavement shrubs, nav islands, Bolt off the verge, Ada's back gate (13).
- **Bugs 9 and 11: the works offices across Mill Road** (`blender/assets/office_hd.py`, 291.8 KiB, 10,382 tris; test
  fixes068). Level 5: Abel Thorne's field opposite the main gate is bought (wall and railings, path, car park), then Big
  Tom's contract ($12,000, `OF_PRICE`) puts up a single-storey 1970s block in four stages (slab, frame, walls, roof and
  glass). Level 6 moves in: Priya at the front desk, June in the general office, Harold Whitcombe (accounts), Margaret
  Ellis (personnel) and Kevin Doyle (the office boy) on the payroll (`OF_SAL`, Friday's accounts); the owner's desk in
  the MD's office, the car in the MD's bay; grandad's office corner becomes a workshop bay; the canteen is a servery in
  the mess; the order board hangs in the corridor (Level 7). Office chairs are solid; the wages line keeps its head.
- **Bug 7: the walk-in melt shop** (`blender/assets/melt_shop_hd.py`, 226.6 KiB, 8,370 tris, 9 draws; test fixes069).
  The Level 8 furnace house is a steel-framed melt shop (x -25..-15.5, z -17.5..-8.5, brick dado, corrugated sheet,
  ridge monitor) the owner walks into by the walkway door at the south-east corner (`FURN_DOOR` -16.6): a tilting
  electric arc furnace (`ms_tilt`, rockers, three electrodes on the mast `ms_elec`), the ladle on its transfer car
  (`ms_ladle`, `ms_tip`), the caster and the roller table out through the south wall to the cooling bed, the glazed
  pulpit (glass in game), the overhead crane, the stack, the charging belt, the fume duct and the bus duct from the
  11 kV plinth. A heat (`msTarget`, one `FURN_T`): electrodes down, the arc and its light, up; the furnace tilts to tap
  into the ladle; the car runs to the caster and the ladle tips; the strand glows out to the bed. The first hand sits at
  the pulpit console (`MS_OPS[0]`), the second stands on the slag-door platform (`MS_OPS[1]`, `msY` .45); both go in and
  out by their own steps (`msOp`, `msLeave`: out the way they came, whatever they leave for). Joe watches from the
  walkway (`MS.joe`). The roof and south wall fade when the owner is inside (`MS.fade`). Colliders: the hot zone behind
  the railing ('furnace'), `msPulpit`, `msE`, `msS1`, `msS2`, `msTable`, `msStack` (up to the wall). Without the model
  the old brick box stands as before.
- **The stand-offs round it** (found by a seven-minute Level 8 watch with and without the melt shop: the same in both):
  at the lunch whistle the furnace hands walk out through the fork gate past the cooling bed, the one way out of the
  compound, and the beam truck backing out of the bed met them in that 1.9 m strip. Tommy, asked out of its way, was sent
  to a spot behind it he could only reach through it, and stood in its line for 12 s; the next man walked round it into
  its way. Fixed in general: a give-way spot is never reached through the vehicle (`pastBody`) and preferably leaves its
  route rather than running along it; a worker still in its way after stepping aside is asked again; while a forklift is
  held up, everyone else keeps its moving margin (they wait for it, never walk round it into its lane), and the beam
  truck's margin runs 2.7 m the way it travels; the beam truck starts no run from 25 minutes before the lunch whistle
  to 10 after (`fork8Quiet`). Before: the furnace hands never sat down to eat; after: both eat in the mess by 12:14,
  the truck's longest wait on anybody 1.6 s.
- **The WC alley** (x -13.9..-12.0 between the fence and the workshop): the men's queue head stood at the mouth of the
  0.8 m strip beside the WC and every queue spot was a way point, so people were routed through men standing in line
  (about twenty watchdog step-overs in seven minutes at Level 8). Now the men's line (`WC_Q[0]`, five places) stands
  tight to the fence from z -6.75, the sink's line (`TAP_Q`) tight to the wall, the women's line off the back-gate path,
  a walking lane (`ALLEY`) runs down the middle, queue spots are no longer way points, and joiners and the watchdog's
  re-plan walk the lane (`qPath`, `goQ`). None since.
- **Pacing** (`SIMSTATES=1 node tools/sim.mjs <url> <out> [from] [to]`, game minutes): the sim now buys the Mill Road
  field and signs Big Tom's contract at Level 5 with $6,000 in hand after each (`NOOF=1`: never). A full chain 1-8
  before that (offices never signed, so Level 5 could not finish): L1 33, L2 30, L3 39, L4 44, L6 44, L7 57, L8 52; two
  chains 1-5 with the offices: 33/33, 29/30, 38/42, 40/46, **L5 54/53** (offices signed at min 21/27). All inside ±20%.
  A run started at Level 4 or 5 has no supervisor from Level 4 and is not comparable (L5 alone: 69 without the offices,
  72 with).
- **Level 1, found by the release run** (prologue and workday tests):
  - *The walk to the phone.* A set route (the night's walk home, a test's walk) no longer counts as standing still
    (`ownerStill`). The prologue's walk to the office took the trolley whose handle it passed 0.5 m from; the trolley,
    solid since this build, then wedged beside the crate machine, and the first crate came 250 s after the film. Now 27 s.
    A player on the stick never had this: walking with the stick was never "still".
  - *Dinner with a trolley.* A loader still at the pallet when dinner calls puts the crates back on it and parks the
    trolley (`lunchStep`); one already on his way finishes the run. The lead before the whistle counts the leg to the
    bay (`lunchLead`). Before, a loader loading at 11:59 went to the lorry, back to the bay, and reached the mess at 12:30.
  - *A standing owner on a corner.* A way point on the way (not the end) that the owner, or a man at his post, stands
    on counts as passed once the walker is close and the next leg is clear (`pointTaken` in `walk`). The crowd push
    never moves those two, so the walker could not reach the point and the watchdog sent him back to it for good
    (Wilf and his trolley at the pallet's corner after dinner, 26 step-overs and counting).
- Tests: fixes069 (new, 16): the shop and its parts, colliders, glass, the walk in by the door, the hot zone behind the
  railing, the fade; both hands at their posts; a heat (arc, tilt, ladle run, tip, stream, strand); a seven-minute
  watch over the dinner hour (both eat in the mess, the beam truck parked while they go and come back, nobody through a
  wall, the truck's longest wait 1.6 s, no watchdog step-overs round the compound or the alley, Joe at his walkway
  stop); the WC alley's lines and lane; pictures (`ms_walkway`, `ms_outside`). fixes044: the smokers read once between
  12:19 and 12:21 (a one-second step could pass 12:20 by). workday: the owner parks in any empty space, and a
  trolley parked in passing is not taken again by the second hop (the test's hops stand still between them).
  prologue: the title scene is counted before the tap (it hands over to scene 1 the frame after, so the old check was
  a race). Regressions on the final code: prologue (all modes, 112 checks: the one miss was that race; play mode
  rerun alone after the test fix, all scenes 0-8, first crate 26.6 s), workday, night, fixes029, fixes033,
  fixes039c, fixes042, fixes044, fixes050, fixes066, fixes067, fixes068, fixes069, level3, level4, level5, level6,
  level7 and level8 (all clean; one level6 run caught Rusty's first-meeting card in the Friday close and missed the
  accounts card; reruns on this code and on the code before the Level 1 fixes were both clean), car_sweep (yard and
  office modes, clear), sales_trip, layout_lint l8 (nothing new), solid_audit l8 (0).
  `needs_check.mjs` is obsolete (the cooler, stalls and cleaners went with Bible v2.0; fixes066 is the welfare test).

## Build 0.57: the works WCs in grandad's lean-to; thirst, the toilet and tiredness back (tests: `node tools/fixes066.mjs <url> [outDir]`)
The user, choosing option 1 of `plans/toilet_plan.png`: "do it systematically and comprehensively; also I noticed why
crew's thirsty and tired has skip, I really not told in any time and also I forget to restore".
- **Decision D-31 (16 Dec 2026, the owner's call): worker needs are back.** Bible v2.0 12.1 (CANON) had removed
  "cleaners, electricians, washrooms, water and worker needs"; the owner wants thirst, the toilet and tiredness back.
  What stays from 12.1: workers never quit or get hurt, and there is no cleaner or electrician to hire. Water is a free
  mains tap on the lean-to, not bottles to buy. The furnacemen (a can of water at the furnace), the clerk (tea at her
  desk), the forklift drivers and Gus have no trips. Written into the Bible Addendum on 22 Dec 2026 (the owner's
  go-ahead), with the build rules for Levels 9-16 and the release checks for every new level.
- **The lean-to** (`blender/assets/wc_hd.py`, HD, 114.8 KiB, 2,557 tris, 5 draws; the simple one is `fac_wc_leanto` in
  `facilities.py`, 23.3 KiB): grandad's brick lean-to on the workshop's west gable, in the alley by the west fence,
  x -13.0..-12.0, z -10.5..-7.92 (`WC_AT`, the model's origin). **Moved 1.8 m north of the plan** along the same gable so it
  no longer covers the gable window. Corrugated roof falling west (shader flag .375: ribs along x), gutter and
  downpipe, a soil-vent pipe, a bulkhead lamp (`wc_lamp`, lit with the yard lamps). Two ledged-and-braced doors on the
  alley, GENTS to the south (z -8.6), LADIES to the north (z -9.82) (the Factories Act 1961 wanted separate
  conveniences), each with its enamel plate and a VACANT / ENGAGED bolt; a Belfast sink under the DRINKING WATER tap on
  the south end, W.C. over it, NOW WASH YOUR HANDS PLEASE between the doors. The plates are canvas textures
  (`wcPlates`, `WC_TEX`), the same on both models. Colliders `wc`, `wcSink`, `wcPipe`; `P.wc` (the upgrade marker's spot)
  is the alley between the doors.
- **Doors on hinges:** the HD export puts each moving node at its leaf's bbox centre with a uniform scale (the doors:
  scale 0.87), so a pivot set in Blender is lost. `wcHinge` wraps each door in a runtime group on its hinge line (the
  north jamb, `WC_HINGE`); the door eases open to -1.4 rad (`wcDoor`), out into the alley, and the plates ride on the
  group. Measured: shut, the leaves sit in their openings (x -13.05..-12.94); open, the free edge reaches x -13.67.
- **The rates** (`PG.NEEDS`, clock minutes): thirst full to empty in 6 h 40 of work (x1.5 in a heat wave, x1.15 in
  summer, x.9 in winter, x.85 when stood waiting), the bladder in 9 h, energy in 8 h of work at an operator's rate
  (loaders x1.3, helpers x1.2, supervisors x.6, the foreman x.5); energy comes back in 4 h of waiting and 35 points with
  dinner (as they sit down with their tea; eating then refills 4 a minute, as since 0.41). Below 40% energy they work
  and walk slower (`tiredK`, to 0.92 at empty); at empty, a breather: the nearest free seat within 9 m, else standing,
  to 60%. A trip starts below 30 thirst / 25 bladder; nobody sets off in the last
  20 min before dinner or the whistle unless under 8; going for one need they see to the other if it is under 60. Tea
  with dinner fills thirst; after eating, a call at the WCs if the bladder is under 70 and there are 12 min of dinner left.
- **The trip:** to the back of the queue (the men along the fence, the women at the north end of the alley; one at the
  tap, the rest a step back: `queueStep` is fair), the door opens (latch), out of sight inside with ENGAGED on the bolt,
  the flush, out, hands washed at the sink, a drink if wanted, back to work. Operators go between pieces; loaders and
  helpers when idle or waiting, a loader with the trolley taking it back to the bay first; a desperate one leaves the
  walk in to dinner.
- **A held pose wears off.** `c.lock` (a man holding a pose for a moment: the "small joy" jokes every quiet 70 s, the
  photograph's "Cheese!", a supervisor's briefing) was only ever counted down for the owner and Gus, so a crewman who
  told a joke kept it for good, and `canPause` (which waits for it) never let him go to the WCs or the tap again. It
  now wears off in the crew loop. The fixes066 tests found it (a parched loader at dinner who never went).
- **Operators tire too.** `workingHard` counted an operator as working only while his machine was cutting; the crate
  machine stands between pieces, waiting on planks or for the pallet to be cleared (in a probe it ran a quarter of the
  time), and the rest of the time he recovered at the resting rate, so operators ended every day fresh (the sim's new
  `welfare:` line: operator energy averaging 99-100%, lowest 80-97%, while loaders averaged 61-83%). Minding a stopped
  machine now tires at half rate (`workingHard` returns 1, .5 or 0); thirst stays at the waiting rate there (with it at
  the working rate, chain i, operators' trips nearly doubled, and an operator's trip stops his machine). Operators now
  average 83-88% energy over a level, lowest 58-70%: "Getting tired" by the whistle, never slowed.
- **A breather really happens.** `breakDue` wanted energy at exactly 0, but the moment a run-down loader stood waiting the
  waiting rate lifted him off 0 before the check, so nobody ever took one (the sim's `rest 0` everywhere, with loaders at
  0% in Levels 5-6). Running down to 0 now sets `st.worn`, which a breather (back to 60%), dinner or the morning clears;
  fixes066 checks the real path (worked to 0, a moment's wait, still a breather).
- **Slacking stays off.** In 0.55-0.56 the switched-off welfare code held every worker's focus at 100, so nobody went
  "on the phone"; with the needs back that hold went, and operators and helpers slacked 15% of Level 4 (a supervisor's
  trip took his ring away). Bible v2.0 has no slacking (the ring makes the crew inside 15% quicker), so `updateFocus`
  now keeps focus full. The old drains it used (`needsDrain`) are gone.
- **UI:** staff cards and the office show Energy, Thirst and Toilet bars (`needRows`, `needBars`); statuses ("Queueing for
  the Gents", "Having a drink of water", "Worn out: a breather"); the WCs' card (who is in, the queue, today's count);
  a label over the lean-to when somebody queues or the owner is near; sounds `latch`, `flush`, `water`; a one-time toast
  the first time somebody goes.
- **Layout:** `layout_lint` (l3) and `solid_audit` show nothing new (the lean-to's origin is out of `P`, so it is no longer
  a "work spot nobody can reach").
- **Pacing** (`SIMSTATES=1 node tools/sim.mjs`, game minutes, target ±20%, all with slacking off): a, b the first rates;
  c, d, e the final rates; f, g, h with the held pose wearing off; i with operators tiring at a stopped machine and thirsty
  there at the working rate; l, m with thirst there at the waiting rate; **n, o the build as shipped** (breathers really
  happen):

  | Level | target | 0.55 | a | b | c | d | e | f | g | h | i | l | m | **n** | **o** |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | 1 | 30 (24-36) | 31, 32 | 41 | 35 | 33 | 33 | 42 | 32 | 35 | 32 | 42 | 33 | 32 | 36 | 33 |
  | 2 | 30 (24-36) | 28, 30 | 30 | 30 | 29 | 32 | 32 | 30 | 29 | 30 | 30 | 31 | 27 | 31 | 29 |
  | 3 | 40 (32-48) | 39, 40 | 39 | 37 | 40 | 38 | 39 | 41 | 39 | 38 | 41 | 37 | 40 | 37 | 40 |
  | 4 | 40 (32-48) | 45, 43 | 44 | 42 | 46 | 42 | 43 | 42 | 48 | 43 | 50 | 42 | 41 | 42 | 44 |
  | 5 | 50 (40-60) | 47, 49 | 47 | 52 | 46 | 47 | 50 | 53 | 49 | 53 | 48 | 48 | 52 | 47 | 51 |
  | 6 | 40 (32-48) | 43, 40 | 45 | 44 | 41 | 46 | 45 | 47 | 44 | 45 | 43 | 44 | 48 | 47 | 46 |
  | 7 | 50 (40-60) | 55, 60 | 56 | 53 | 64 | 55 | 49 | 54 | 56 | 59 | 60 | 60 | 54 | 58 | 55 |
  | 8 | 50 (40-60) | 66, 47 | 50 | 47 | 54 | 46 | 53 | 53 | 52 | 51 | 49 | 45 | 59 | 54 | 53 |

  n and o: all 16 inside the band (L1 36 in n at its edge); f, g, h, l and m likewise. Two chains stopped early with
  slacking still on (before the `updateFocus` fix): L1 36 and 32, L4 53 and 66, L5 53 and 54. With the first rates (energy
  empty in 5 h, thirst 5 h 30, bladder 8 h) L1 ran 41 and 35; hence the final rates. Outside the band: L7 64 in c; L1 42 in
  e and i, both with the same milestones (money@40, crates@34) and the same time split as the 32-minute runs (operator
  at work 83-86%, at the WCs 3%), a known L1 tail (0.55: "40 once in nine runs"); two lone L1 runs with `SIMDBG` gave 35
  and 33; and L4 50 in i, which l, m, n and o (41-44) do not repeat. Welfare in n and o: operators average 83-88% energy
  per level (lowest 58-70%), loaders 62-85% (lowest 0% in Levels 5-7, under 40% for up to 19% of the time in Levels
  5-6, where they carry most); one breather in n's Level 5 (a loader run down near dinner or the whistle is set right
  by dinner or the morning instead).
- Tests: fixes066 (new, 30): the lean-to, colliders, reachability of the doors, tap and all 16 queue spots; the doors'
  geometry and swing; a drink; the GENTS and the LADIES; held on before dinner; tiredness and a breather; a whole Level
  1 day from a real morning (the clock waits at the whistle until a day has closed, so the test steps through the
  knock-off and the night first; trips, time away, tea, worn down to 30% before dinner and +35 back); a queue of three
  at Level 2; HD off and on; the cards, the office; pictures
  (`wc_yard`, `wc_door`, `wc_tap`, `wc_game`). The sim's `SIMSTATES=1` output gains a `welfare:` line per level (each role's
  lowest and average energy, the share of time under 40%, and its WC, drink and breather trips); `SIMDBG` adds the weather
  and the crates made and shipped. Regressions on the final code: fixes062 (18), fixes063 (28), fixes064 (18),
  fixes065 (15), fixes044 (20), v2_act1 (45, clean), fixes034 (18), fixes038 (6), level8 (23, clean), prologue all (113).

## Build 0.56: the old people back, everything else HD; the toilets planned (tests: `node tools/fixes065.mjs <url> [outDir]`)
The user, after 0.55: "I quit off for people improvement, I want back my old characters instead of that's characters,
others all keep same as HD which I have; also I can't see toilets in the map".
- The people are the old ones again (`worker`, `owner`, as in 0.52) whatever the HD setting says; the machines and
  buildings stay HD. `hdName` no longer swaps the people, so `worker_hd` and `owner_hd` are never loaded or parsed;
  `?hdpeople=1` in the address still shows the HD people (the HD people's code is all kept, behind `hdPeopleQ()`),
  and fixes062, fixes063 and fixes064 now open with it. With the old people every 0.53 fit goes back by itself:
  name tags (`tagLift` 0), seats (`sitDY` 0), the mess and the smokers' bench at their old sizes, drivers sit (`sit`).
  Settings: "HD machines (the crate machines, pipe mills, tool press, generators, the workshop, warehouse and canopy)".
- They walk at the 0.55 pace (a new hand 1.4 m/s, the owner 1.5, a brisk 2.4 at most), their legs turning in the same
  ratio as in 0.52 (`sp / 2.2` for the crew, `/ 2.72` for the owner): the old people unchanged, only slower. Measured:
  the old walk has four keys a cycle and the low foot moves forward against the body (a stylised cycle), so no rate
  plants a foot, forwards or backwards (probed both); the user asked for no more work on the people, so it is left
  exactly as it was.
- Toilets: none is placed (WELFARE has been false since the needs loop left the 1973 game, and the old block stood
  where the timber and the smokers' bench are now). The plan for approval is `plans/toilet_plan.png`
  (`tools/plan_wc.mjs`): (1, recommended) a lean-to on the workshop's west gable in the alley by the west fence
  (x -13.0..-12.0, z -8.7..-6.0), two WCs, GENTS and LADIES (the Factories Act 1961 wanted separate conveniences),
  a basin, a vent pipe, doors facing the fence with 0.9 m clear past them (the alley is the Level 8 back-gate path);
  (3, alternative) a free-standing block behind the generator (x 3.0..5.6, z -10.8..-8.8). The crew would use it at
  lunch and before knocking off, so the pace stays. Not built until the user chooses; then an HD model (lean-to,
  under the 400 KiB cap), its collider, `layout_lint`, the lunch and knock-off visits, a test.
- Tests: fixes065 (new, 15): HD machines with the old people, the HD files never parsed, old sizes; a new loader
  1.39 m/s, trained 2.38, the walk rate at the 0.52 ratio; the owner 1.47 m/s (2.28 in the best boots); Settings
  text; 80 s of Level 2 with nobody over 1.5 m/s; `?hdpeople=1` still the HD people; pictures. Regressions:
  prologue all (113), fixes062 (18), fixes063 (28), fixes064 (18), fixes044 (20), v2_act1 (45, clean), fixes034
  (18), fixes038 (6), level8 (23, clean), all pass; the pacing simulator Levels 1-2 in 31 and 29 min (target 30).

## Build 0.55: people walk; no freeze going in or out; fewer draws (tests: `node tools/fixes064.mjs <url> [outDir] [phone url]`, fixes063)
The user (two phone videos, Level 2, Samsung Chrome, the phone copy): the people run instead of walking; the frame rate
glitches; going into or out of a building freezes or slows. Big bugs.
- The freeze going in and out, at the root: three's `Material.clone()` drops `onBeforeCompile` and
  `customProgramCacheKey`, so every copy of a material (a machine's lamp turned red or green, a wall turned see-through)
  wanted a plain shader of its own, built at load but never drawn; the first time it was drawn the game waited on it
  (2-6 s in the test browser walking into the workshop, where a lamp on the wall first comes into view). A patch at the
  top of game.js copies both hooks (the copies also keep the snow now). `warmUploads` then draws the whole scene once at
  load and behind the level card (hidden parts shown, nothing culled, clipped to one pixel), and once more with the
  walls' and roofs' see-through copies in, so no texture, buffer or shader is first used in play. The fade is timed
  (`FADE_S` .35 s, `updateFade(dt)`), not 0.08 a frame (0.8 s at 15 fps). Worst frame in and out: 17 ms.
- Fewer draws: the sun's shadow box fits the view (`fitShadow`, seen along the sun's rays with casters up to 9 m:
  34.8 x 22 m, map 1874 x 1183, where it was 38 x 38 m at 2048 x 2048; the same texel size, snapped, no shimmer; the opening
  film keeps the square, `shadowSquare`); every person's skinned parts are culled by one sphere round the body in any pose
  (they were never culled, so everyone on the site was drawn twice a frame, seen or not). About 607 -> 460 draws a frame
  in the Level 2 test view.
- `?fps=1` shows the frame meter on the phone copy too (frames a second, slowest frame, hitches, draws, triangles).
  Ask the user to open the phone copy with `?fps=1` and send the numbers.
- Walking (`CREW_V` 1.4 m/s, `OWNER_V` 1.5, `WALK_MAX` 2.4): the crew walk at 1.4 m/s; training speeds the work as
  before (`crewSpeed`) but the feet only up to a brisk walk (`walkK`: half the extra rate, at most 2.4 m/s); the owner
  walks at 1.5 m/s, the boots (+12% a step) and the walking skill (+10%) to 2.4 at most; the hand trucks too stop at
  2.4. In 0.54 the owner ran at 3.4 m/s (7.1 with the boots) and a trained crew at up to 5.7.
- The clips (`gait_hd.py`): the walk 1.4 m/s, 32 frames at 30 fps (112 steps a minute, a 1.49 m stride), upright, heel strike to toe-off, stance
  62%; the run is gone, a brisk walk in its place (1.95 m/s, 26 frames: 138 steps a minute; stance 15/26 so toe-off falls on a frame: off a
  frame the toe slipped 1.3 m/s); `carry2` the brisk walk with a load. Toes slip at most 0.07 m/s, no scuffs. 14 clips;
  worker_hd 378.0 KiB, owner_hd 250.1 KiB. `gaitTick` turns a walk brisk only when the pace stays over 1.72 m/s for
  0.3 s (back under 1.58): the crowd's push between two people made one-frame spikes.
- Pacing: at a walk the yard ships less, and Levels 3-8 ran long. `SIMSTATES=1 node tools/sim.mjs ...` now prints where
  each role's time goes (walking or not, by state). What it showed and what changed:
  - Level 6 from a cold start (`sim.mjs url out 6 6`) never finishes, in 0.54 too (680 of 900 crates in 88 min): its
    "900 crates shipped in all" counts from Level 1. Judge Levels 5-8 on full chains only.
  - The saws starved: loaders carried the supplier's planks 33 m from goods-in to the stock room four to six at a time.
    Now a loader takes a trolley from the bay for it (`CART_PLANKS` 12, flat on the deck, three across), and three
    loaders work the supplier's lorry once there are four (two before).
  - Level 1 loader trolley carries six crates (it was four).
  - Level 7's five loaders (the Bible's cap) are flat out (82% of their time walking): steel coils one at a time, and a
    coil fills a trolley's deck, so no trolley helps there.
  - Hand trucks (`truck2`, +10% a step loaded) stop at the brisk walk too (a trained loader with both reached 2.65 m/s).
  - Goals (Bible VERIFY values, each commented where it lives, and in `GOAL_OF`, which also scales the login and chalk
    bonuses): Level 1 $3,500 (Bible $4,000), Level 7 $400,000 (Bible $600,000: about $8,200 a minute at a walk, $480,000
    took 51-59 min and $450,000 56-64), Level 8 $1,400,000 (Bible $1.5M: a works that walks comes to Level 8 poorer; 55-59
    min). Level 3 stays at $35,000, Level 4's forklift at 100, Level 6 at 900 crates.
- Lunch: a second of play is a minute on the clock, so at a walk the mess is 10-20 clock minutes from the far posts and
  the crew arrived at 12:15-12:18 and the smokers never got out. Each one now sets off in time to sit down at the
  whistle (`lunchSoon`, `lunchLead`: the straight distance to the mess, +30% for the way round, at 1.4 m/s, at most 12 min) and keeps going once started;
  the half hour away is the same, earlier. Gus too.
- Measured: two full L1-8 chains of the final build (`SIMSTATES=1 node tools/sim.mjs <url> <out>`), game minutes, with a
  0.54 chain beside them:

  | Level | Target (±20%) | 0.54 | 0.55 chain 1 | 0.55 chain 2 |
  |---|---|---|---|---|
  | 1 | 30 (24-36) | 32 | 31 | 32 |
  | 2 | 30 (24-36) | 25 | 28 | 30 |
  | 3 | 40 (32-48) | 36 | 39 | 40 |
  | 4 | 40 (32-48) | 37 | 45 | 43 |
  | 5 | 50 (40-60) | 47 | 47 | 49 |
  | 6 | 40 (32-48) | 42 | 43 | 40 |
  | 7 | 50 (40-60) | 56 | 55 | 60 |
  | 8 | 50 (40-60) | 51 | **66** | 47 |

  Chain 1's Level 8 waited on its beams (150 shipped at min 62; 43-51 in the eight other chains, 0.54's at 48): beams
  leave by train, up to twenty a wagon, and one late train is ten minutes; nothing in 0.55 touches the furnace, the beams
  or the trains. Level 1 took 40 min once in nine runs at $3,500 (both lines late, the time spent as in the others: the orders'
  luck); the others 30-33.
- Tests: fixes064 (new, 18): warm at load; in and out of the workshop twice with GL hooked (no program first used, no GL
  call over 50 ms, nothing new uploaded); the fade at 10 fps; the shadow box; people culled; a new loader 1.38 m/s, a
  trained one brisk at 2.36; the owner 1.47, in the best boots with the skill 2.28; 80 s of Level 2 nobody over 1.55 m/s
  over a second; the phone copy's `?fps=1` meter. fixes063 (28) now expects the walk and the brisk walk (no run);
  fixes062 (18) fourteen clips; fixes044 (20) starts at 11:46 so the crew can set off; v2_act1 (45), level7 (24) and
  level8 (23) check the new goals.
- Regressions on the final build: prologue all (113), fixes062 (18), fixes063 (28), fixes064 (18), fixes034 (18),
  fixes038 (6), all pass; during the build, after the last change each touched: fixes044 (20), v2_act1 (45, clean),
  level7 (24, clean), level8 (23, clean); check_bundle every MUST (SHOULDs: game.js 872 KiB, three.js 565 KiB); the lint
  in package.mjs clean. No placement changed, so layout_lint was not needed.
- Not changed: the HD on/off switch in Settings (the user asked why it is there; the question whether to remove it is
  open). The simulator moves the owner by hand, so it does not feel the owner's slower walk: a real player at Levels 1-2,
  where the owner works, will take longer than the table says.

## Build 0.54: the HD people walk, run and stand properly; no hitch going indoors (test: `node tools/fixes063.mjs <url> [outDir]`)
The user: the people did not walk or run smoothly, were not fully on the ground, and the game stuck a little going
into a building.
- Going in: the faded walls' see-through shaders are compiled at load (`warmFades`, again on the snow tick: a faded
  copy is `fadeClone`, which keeps the snow and wear shader hooks a plain clone dropped) and the phone's desk rings
  are made at load. Walking into the workshop now builds 0 new shaders (it built 6).
- `blender/assets/gait_hd.py` (new, plain Python: `python3 blender/assets/gait_hd.py` prints the numbers): the walk
  (2.2 m/s, 22 frames) and the run (3.4 m/s, 21 frames, a flight phase) solved frame by frame and keyed on every
  frame. The hip joints move on at the gait's speed (with the hips' bob, roll and turn); each foot rolls heel to toe
  on the boot's real sole (`set_sole`: people_hd measures the sole's outline on the mesh it builds) without slipping;
  2-bone IK on the rig's own rest legs (the knee sits a little forward, the ankle 2.6 cm back); the swing leaves the
  floor at the toe's own speed and lands nearly still. The hips' height is the highest that keeps the stance knee bent.
- `people_hd.py`: the boot is stiff (`w_boot`: everything below the ankle turns with the foot; before, the heel went
  with the shin); the gait clips' thighs are `planted` (their angles are their whole turn, so the hips roll and turn
  above a planted foot instead of dragging it sideways); a grounding pass puts every key on the floor by the body's
  real lowest point and `settle` lifts any in-between frame that would sink (the cheer had sunk 2.9 cm between keys);
  a new `hold` clip (standing with a load, the carry's arms); the run. 13 clips; worker_hd 367.5 KiB, owner_hd 239.7.
  `build.py`/`export.py`/`optimize.mjs`: `frame_step` 1 for these models, then `--resample` drops the redundant keys.
- Game: `gaitTick` measures how fast each HD person really moves and turns their legs at that pace (`gaitRate`,
  .12-2.4), whoever moves them; above 2.9 m/s the walk becomes the run (back under 2.6), the stride's phase kept. Asked
  to walk but not getting anywhere (a wall, a crowd, waiting with a crate), they stand: idle, or `hold` with a load;
  they walk on as soon as they move. HD people turn at most 6.5 rad/s (the owner 10): corners no longer swing a
  planted foot round in a blink. Footsteps follow the HD walk's strikes (`footAt`).
- Measured on the skinned boots in the game: a sole on the floor moves under 0.05 m/s (median) walking a path, as a
  passer-by at 1.1 m/s, a woman at 1.8 and the owner running; the old walk skated at 0.4-1 m/s. Every standing clip's
  lowest point is within 3 mm of the floor.
- Still true: turning a sharp corner turns the body about its middle, so the foot then on the floor turns with it
  (slower now); a true pivot on the planted foot would need foot IK in the game.
- fixes063: no shaders going in, out, or at the phone; every clip on the floor (man and woman), the run in flight, the
  cheer and sit; soles planted (a path, a passer-by, a woman, the owner running, a crate carried, the owner on a route
  moved by the game's own step); full stick runs, the phase kept into the run, a route walks at its pace, against a wall he stands,
  footsteps; `?hd=0` as before. fixes062 now expects 13 clips; fixes034 reads the footstep phases from `footAt`.
- Regressions: fixes063 (28), fixes062, fixes034, fixes044 (21) and fixes038 (7) pass; check_bundle passes every MUST
  (the two size SHOULDs as before). prologue.mjs `all` alone: play (all 9 scenes, first crate 16.1 s after the film,
  replay) and skips 0-6 passed, then it lost its tab in the scene 7 skip run, as in 0.48 and 0.52; skips 7 and 8 and the
  old-game checks passed alone (`tools/_probe_pro8.mjs late`).

## Build 0.53: HD people (test: `node tools/fixes062.mjs <url> [outDir]`)
- `blender/assets/people_hd.py` (the rig, the clips, the bodies, the clothes), `worker_hd.py`, `owner_hd.py` ->
  `models/worker_hd.glb` (344 KiB, 19,320 triangles, 13 draw calls) and `models/owner_hd.glb` (216 KiB, 9,178, 2):
  a full rig (hips, spine, chest, neck, head, shoulders, arms, forearms, hands, thighs, shins, feet; the old bone names
  where both have the bone) on a 1.76 m man and a woman's own body (`body_f`, drawn at .93: 1.64 m). 1973 workwear: bib
  overalls over shirts with the sleeves rolled, an orange vest as railway and road gangs wore from the 1960s, a hard
  hat or a flat cap, ear defenders, a tool belt, a clipboard, a spanner; the owner in a tie, a waistcoat with a watch chain and a handlebar moustache. Eleven clips:
  idle, walk (2.2 m/s at timeScale 1), carry, work, fix, sit (a 0.46 m seat), cheer, inspect, point, phone (taking it
  easy) and `drive` (new: hips 0.33 m over the cab floor, the feet forward on the pedals, hands at ten to two).
  Renders (not in git): `renders/worker_hd_roles.png`, `worker_hd_clips.png`, `owner_hd.png`.
- Game: `personModel()` picks worker_hd / owner_hd for everyone made with `makeChar` (crew, owner, Gus, folk, the
  inspector, walk-ins, the ice-cream man) when HD is on, and pins that choice at the first character made: the
  people do not swap when the setting is tapped, they change at the next start (the Settings line says so). The HD
  people skip the machines' wear shader (`hdPrep`). With HD on the simpler people are never parsed (`check_bundle`
  counts worker.glb and owner.glb as later files); `?hd=0` keeps them and never parses the HD files.
- Fitted to full-size people: `carriedHD()` puts loads in the carry pose's hands (a crate's base at 1.0 m, 0.36 m out;
  pipes and planks at the chest); the jerry can hangs from `handL` (`HD_CAN_Y`), cornets from `handR`; name tags and
  float texts rise .5 m (`tagLift`); seats built for the simpler sit take `sitDY` (-.23); the ice-cream man stands on
  the van floor (`ICE_MAN_HD`). The mess is a real canteen for them (tables 0.74 m, chairs 0.46: `MESS_K_HD` 1.5) and
  the smokers' bench a real bench (0.46: `BENCH_K_HD` 1.4). Drivers play `driveClip()`: the owner in the car at .88
  (the car is a .85 model of a 1.4 m saloon: his head clears the roof, his feet stay above the sill), the lorry driver
  mid-cab at .92 (`LORRY_HD`: the cab runs x .35-1.35, the old sitter's spot at 1.42 was in the windscreen). From the
  game's high camera the lorry driver is now mostly under his cab roof, as a real one would be.
- First download 4,266 KiB (was 3,969), everything 6,275 KiB; every MUST rule passes.
- fixes062 (18 checks): who is drawn with what, nothing old parsed with HD on, the eleven clips in both files, the man and the
  woman (her body, her scale, shorter), the carry pose's hands round a crate, sit and drive heights, the car driver
  under the roof with his feet above the sill, the lorry driver mid-cab under the roof, the canteen and bench heights,
  a picture of the crew at work, no errors; `?hd=0` the simpler people, furniture and drivers.
- Checked by picture (scratchpad, not in git): the crew beside the workshop at real scale, crates and pipes carried,
  the cornet in the owner's hand, the ice-cream man at his hatch (old and new side by side), the car and lorry
  drivers from the side, the front and the game camera (and an X-ray of the cab), the forklift driver on his seat, the
  crew at lunch in the mess, the opening film's nine scenes.
- Regressions: fixes044 (lunch: every place in the mess reached, the smokers, the forklift driver eats and climbs back
  on) and fixes038 (the ice-cream van, a cornet in every hand, the forklift parks and its driver goes home) pass;
  prologue.mjs play alone: all 9 scenes, 20 lines, the first crate 16.1 s after the film (one earlier run missed scene
  0 at 3x speed, a sampling race; the re-run saw every scene).
- Next: whatever the user picks; the HD switch question (keep or drop the Settings toggle) is still open.

## Build 0.52: HD buildings, the loading-bay canopy (test: `node tools/fixes061.mjs <url> [outDir]`)
- `blender/assets/canopy_hd.py` -> `models/canopy_hd.glb`: the open timber shed over the bay by the dock, in place of
  site's `site_canopy` with HD on. Same six post spots (7.2 x 5.6 m centres) and plate heights (front 3.28, back 3.88
  underside). 200 mm sawn posts in cast-iron shoes on concrete pads, wall plates with iron straps, knee braces, tie
  beams; 13 rafters and 8 battens; galvanised corrugated sheets in two rows with two GRP roof lights (shingles on a
  1:9 fall would leak), bargeboards, fascia, a cast-iron half-round gutter to the front and a downpipe down the east
  front post to a gully. West: a hazard-striped timber rail on stubs; east: a boarded screen on two rails, one board
  gone. An enamel shade lamp on a bracket under the front plate, its cable and switch on the east post.
  137 KiB (cap 300), 2,218 triangles after 199 hidden faces were culled, 3 draw calls, atlas 99% used. The roof sheets
  run 30 mm past both verges (the first bake's ran 75 mm past the east one; fixes061 caught it). Render (not in git):
  `renders/canopy_hd.png`.
- Everything below head height sits inside the collision boxes the game already had (six posts, the two sides), or
  within 5 cm of them (the worst: the top of a rail stub on the west side); the downpipe hugs the east front post. The
  lorry in its bay (TRUCK_BOX, 2.1 m high) touches nothing of it.
- `canopy_roof` (rafters, battens, sheets, verges, gutter and the swan neck) is the node that fades, as before; the
  downpipe stays.
- Stage part: `r1_board` (a fresh deal board in the screen's gap) follows `S.restored.yard`, line `r` (the back yard
  is cleared by the pad, or at Level 2's start at the latest). Its look: old timber and iron at wear .6, grime .5 and
  dust .4, a little less once the yard is cleared; the new board clean.
- Game: `cnModel()`, `swapCanopy()` (the setting swaps it in place; the fade entry `M.cnFade` is re-pointed at the
  new roof), `M.canopy` in `hdMachines()`, `HD_KIND.cn`. `canopy_hd.glb` is a Level 1 model, so it is in the first
  download: first download 3,969 KiB (was 3,831), everything 5,712 KiB; check_bundle passes every MUST rule.
- fixes061 (21 checks): in place, nodes, inside the simpler canopy's envelope, flags and shader, the missing
  board, the weathered look; below 2 m nothing outside the collision boxes; the lorry in its bay clear of it; the roof
  fades with the owner under it; the yard cleared brings the board; snow key; a saved game; Off/On swap with the fade
  re-pointed; `?hd=0` keeps site's canopy and never fetches the HD file.
- layout_lint (Level 1-2): one new note, `dock deck <- Scene at [19.5,1.6]` (0.15 m2): the canopy's bounding box now
  reaches 16 cm further over the corner of the dock deck than the shingles did. That is the gutter and the sheets'
  front edge, 3.4 m up; the deck is 0.95 m high, so a person on it clears the gutter's underside by about 0.67 m.
- Regressions: fixes057, 058, 059 and 060 pass; prologue.mjs play alone: all 9 scenes, 20 lines, the first crate 16.1 s
  after the film, replay (its aerial shot shows the new roof; the pigeons perch on it by raycast, as before).
  fixes054-056 (the pipe mill, the tool press) passed on 0.51 and the canopy is not near them.
- Next: HD people (done in 0.53).

## Build 0.51: HD buildings, the Level 2 warehouse (test: `node tools/fixes060.mjs <url> [outDir]`)
- `blender/assets/warehouse_hd.py` -> `models/warehouse_hd.glb`: the steel-framed store Big Tom's crew puts up at the
  back of the yard, in place of level2's `l2_warehouse` with HD on. Same footprint (5.4 x 3.4 m on a 100 mm slab) and
  the same crate and pipe positions (game.js `whCratePos` / `whPipePos`). Two portal frames (152 UC columns, mono-pitch
  I rafters falling 300 mm to the back, bolted haunches), eaves beams, cold-rolled purlins; the roof sheets left off as
  on every building the camera looks into (the game still knows the roof it stands for, for the snow). Dense concrete
  blockwork to 1.2 m, box-profile cladding above on sheeting rails, the backing coat inside. A face-fixed roller
  shutter: hood (the WAREHOUSE board hangs on it at `sign_spot`), guides, bottom rail, handles, hand chain. Inside:
  galvanised pallet racking with orange beams and 18 mm chipboard decks, the aisle for the Level 3 tool rack, a
  cantilever pipe rack (anthracite, yellow stops), a fire point (water and CO2 extinguishers), the lighting isolator
  and conduit, a sack truck; LOAD NOTICE / FIRE POINT plates. It is 1973: no LEDs, no wire-mesh decking.
  249 KiB (cap 400), 4,928 triangles after 912 hidden faces were culled, 11 draw calls, atlas 96% used.
  Renders (not in git): `renders/warehouse_hd_s0.png`, `renders/warehouse_hd_s5.png`.
- Stages follow 'Warehouse racking' (`S.up.whcap`): `s1_` upright protectors, a row-end barrier, door bollards and a
  DO NOT CLIMB plate; `s2_` a third cantilever column; `x3_`/`s3_` chipboard decks -> galvanised steel shelf panels;
  `s4_` a chalk stock board on the back wall ("Stock in hand"); `x5_`/`s5_` twin 5 ft fluorescent battens ->
  mercury-vapour high-bays in spun reflectors. The steel panels are five across (one under each column of crates) and
  the high-bays' lamps hang 7 cm over the top layer of crates on the top shelf: the first bake had both wrong, and
  fixes060 caught them (a seam under a crate column, the lamps inside the top crates).
- The building shader takes two more flags: vertex alpha .875 blockwork (stretcher bond 450 x 225, struck joints,
  per-block shade) and .625 box profile (a trapezoid rib every 200 mm as a turned normal, faded where it would shimmer).
  The rib direction now follows the face (end walls run along z), so corrugation on a gable reads right too.
  Cache key `hdBldg2` (fixes059 now matches `hdBldg\d`). Flag table: 1 brick, .875 blockwork, .75 corrugated, .625 box
  profile, .5 metal, .25 limewash, 0 paint/timber; .375 and .125 are free.
- `HD_KIND` entries may now carry `look()`: the warehouse is new-built at Level 2 (old wear .04) and weathers a little
  each level after (to .35 at most); the newer racking parts stay cleaner.
- Game: `whModel()`, `swapWh()` (the HD setting swaps it in place; the board moves across; `dyn` and `roof` are kept),
  `finishWh` hangs the board as `M.whSign`; `M.wh` is in `hdMachines()`. `warehouse_hd.glb` is a Level 2 model
  (check_bundle's later list now names it): first download 3,831 KiB, everything 5,574 KiB; every MUST rule passes
  (the two SHOULD notes as before).
- fixes060 (26 checks): in place and in footprint, nodes, board on its anchor, the four flags, the shader; full
  stock at five steps (84 crates, 42 pipes) with the first layer of crates on the decks, the first pipes on the arms and
  nothing of the building inside either; each step's parts; the Level 3 tool rack clear; the Level 8 look; snow key;
  a saved game; Off/On swap; `?hd=0` keeps level2's warehouse and never fetches the HD file.
- Regressions: fixes054, 055, 056, 057, 058 and 059 pass; check_bundle passes; layout_lint (l3) shows only the notes
  recorded for 0.50 (the workshop's bounding box at the pay hatch, queue and desk spots; dock deck boxes; gate posts)
  and nothing of the warehouse (its preview layout does not build one). With three browsers in software rendering two
  tests flaked on load, not on the change: fixes057 hit puppeteer's default 30 s page load (fixes060 now allows 300 s,
  as its own waits do) and fixes056 saw no spanners stamped in its window; both pass run two at a time. The game's
  :8765 server was stopped once by the background time limit mid-run: restart it if tests stall on loading.
- The toilet block is not placed in the 1973 game (`WELFARE = false`, no stalls), so it gets no HD model.
- Next: the loading-bay canopy (0.52), then HD people.

## Build 0.50: HD buildings, grandad's workshop (test: `node tools/fixes059.mjs <url> [outDir]`)
- `blender/assets/workshop_hd.py` -> `models/workshop_hd.glb`: grandad's 1921 brick workshop, 14 x 8 m, 4 m to the
  eaves, as the first HD building. Engineering-blue plinth, stone sills and lintels, a riveted RSJ over the double
  doors (ledged and braced, folded back), the painted sign board, cast-iron gutters and downpipes, a brick chimney
  with oversailing sooty courses and two pots, a water butt and two crates. Roof: steel angle trusses, timber
  purlins, galvanised corrugated sheets in two rows with three GRP roof lights, ridge roll, bargeboards. Inside:
  limewash over a dark green painted dado, a fireplace and hearth, stone sills, the back windows lit.
  286 KiB (cap 400), 6,662 triangles after 1,023 hidden faces were culled, 13 draw calls, atlas 96% used.
  Renders (not in git): `renders/workshop_hd_l1.png`, `renders/workshop_hd_restored.png` (flags shown as paint).
- Faces say what they are in the vertex alpha (set from extra material slots in `before_export`): 1 brick, .75
  corrugated sheet, .5 bare metal, .25 limewash, 0 paint/timber/stone. A building's atlas is about 3 cm to the texel,
  so it bakes only occlusion, wear and grime; the game's building shader (`hdBldg`, cache key `hdBldg1`) draws the
  rest: brick from `TX.brickHD` (English garden-wall bond, a 1024 x 512 canvas tiled in world metres on the face's
  own plane, divided by its mean colour so the wall keeps the model's colour), the 76 mm corrugation as a turned
  normal (faded where it would shimmer), zinc that goes dull with white rust, red rust streaking down the slope
  (per sheet), limewash flaking back to brick, grime streaks down the walls and green at the foot of the brick.
  `diffuseColor.a = opacity` at its end: the vertex alpha is a flag, not transparency.
- Stage parts: `w1_`/`xw1_` follow `S.restored.windows` (boarded, rotten frames and broken panes -> new cream steel
  frames and whole glass); `r1_`/`xr1_` follow `S.level >= 2` (holed roof, a slipped sheet, the east gutter hanging
  and the downpipe short -> new sheets, the gutter rehung, the downpipe whole). The Level 2 notice says so.
  `HD_KIND.ws.lines` takes functions for these; `hdApply`'s line letters are now `[bfwr]`. Its look: old brick and
  sheet at wear .62 (grime and dust drop a little with each restoration kept up), new parts at .05.
- Nodes the game uses: `ws_roof`, `ws_front` (they fade when the owner walks in), `ws_glass`, `ws_glass_front`
  (the lit glass: dim behind grime and boards, brighter with the new windows, dark with the lights breaker off),
  `sign_spot` (the painted name), `smoke` (the chimney).
- Game: `wsModel()`, `wsGlass()`, `swapWorkshop()` (the HD setting swaps it in place with its fade, sign, glass and
  boards), `wsBoards()` (the game's planks, only for the simpler workshop). Two fixes found on the way: a fade copy of a
  material lost `onBeforeCompile` (now copied for HD materials), and the snow's program key now names the shader under
  the snow, so the building and machine shaders no longer share one. The brick texture sits outside `userData`: a
  material clone copies `userData` as JSON, canvas and all.
- `bake_hd(normal_radius, grain)`: buildings take broader edges (0.03) and no wood grain.
- `workshop_hd.glb` is a Level 1 model, so it is in the first download: first download 3,828 KiB (was 3,535),
  everything 5,323 KiB; check_bundle passes every MUST rule (the two SHOULD notes, game.js and three.js size, as before).
- layout_lint (Level 1-2 layout), HD against `?hd=0`: the only workshop differences are the pay hatch and queue spots
  touching the model's bounding box a little more (0.46 / 0.26 m2): that is the gutter and eaves 3.9 m up; below head
  height the nearest part (the folded door leaves) is 0.3 m from the line. The work-spot notes are the HD crate
  machine's, as before.
- fixes059 (29 checks): HD by default, in place, nodes and anchors, the fade nodes and no game planks; L1 stages; the
  sign on its anchor; the five flags; the building shader compiles; glass glow dim/bright/dark; inside: faded with
  the shader kept; new windows; Level 2 roofers and the notice; snow key; a saved game comes back the same; Off/On
  swap; `?hd=0` keeps the simpler workshop and its four boards and never fetches the HD file.
- Regressions: fixes048 l6, 052 l4, 053, 054, 055, 056, 057 and 058 pass; prologue.mjs play alone: all 9 scenes, 20 lines, first crate 16.2 s after the film, replay.
  fixes052 l5's zebra check (the car pulls out while four cross) failed twice with three browsers going, and failed
  the same way on build 0.49 (no trip in its 'out' phase when the test looked); run alone it passes on 0.50 (car
  through in 15 s, crew across in 9.9 s). fixes059 once caught the owner-inside fade at 0.28 under the same load: it
  now waits for the fade to finish instead of a fixed 40 frames.
- Next: more HD buildings (the Level 2 warehouse, the yard canopy, the toilet block), then HD people.

## Build 0.49: HD machines, Generator Mk II and the Mk III booster (test: `node tools/fixes058.mjs <url> [outDir]`)
- `blender/assets/generator_mk2_hd.py` -> `models/generator_mk2_hd.glb`: the Level 2 Mk II as a 1973 canopied set (green
  `#3e6b45`): a four-cylinder diesel and a 20 kVA alternator in a steel canopy on a base frame that is also its fuel
  tank, standing along the old plinth with its doors and control panel to the camera. Radiator fan under a roof grille
  (it can be seen turning), silencer and tail pipe on the roof, filler, fuel gauge and output terminal box on the base.
  The Mk III booster (blue `#2f5d8a`, Level 4) is in the same file: a small air-cooled set end-on at the plinth's east
  end, its fan behind a round guard to the camera, its own stack, cabled to the Mk II. It replaces level2.py's
  `l2_gen_mk2` box and the boxes the game stacked beside it for the Mk III (both still used with HD off).
  325 KiB (cap 400), 11,912 triangles after 839 hidden faces were culled, 30 draw calls, atlas 94% used.
  Renders (not in git): `renders/generator_mk2_hd_s1, s3, s5b3, s7b5.png` (Mk II step, then booster step).
- Three upgrade lines: `sN_`/`xN_` follow the Mk II (`S.up.gen2`, steps 1-7: 2 cyclone pre-cleaner, 3 residential
  silencer, 4 raised discharge hood, 5 auto-start module and AUTO START plate in place of the meters, 6 bigger terminal
  box with an isolator, 7 acoustic hoods over the louvres); `bN_`/`xbN_` the Mk III (`S.up.gen3`, 1-5: 1 the set with
  a hose from the Mk II's tank, 2 turbo and dry air cleaner, 3 synchronising panel, 4 its own day tank, 5 a silencer);
  `fN_` the Fuel saver (1 water separator, 2 governor speed controller, 3 fuel flow meter). The game now reads every
  line letter from `HD_KIND[kind].lines` (`gen: { f:'fuel' }`, `gen2: { b:'gen3', f:'fuel' }`); the whole booster
  hangs under the `b1_booster` empty, so its `xbN_` parts wait for step 1. `HD_KIND.gen2.fresh = 1`: it arrives newly
  painted.
- Moving nodes: `gen2_fan` (empty, turned with `rotation.y`), `gen3_fan` (empty, `rotation.z`, in the camera plane),
  `gen2_lamp`. Anchors: `fix_spot`, `filler_spot`, `smoke`, `smoke2`, `feed_spot`, `alt_spot`, `beacon_spot`,
  `issue_anchor`.
- Game: `placeGen2()` puts in the HD set (rotation 0 on the plinth top) or the simpler one, then `genSpots()`,
  `genFeed()` and `genCols()`. `genSpots()` reads the Mk II's anchors when it is up: `P.genFix` and `P.filler` move to
  the plinth's front strip (the old filler was behind the new set), `P.fillerFace` is where the filler looks,
  `P.exhaust2` is the booster's stack (smoke from both once the booster runs), and the beacon moves onto the canopy
  roof (`P.genBeacon`, `M.genBeacon`). `genCols()` keys the generator's boxes: with the HD Mk II, `gen` (the set along
  the plinth), `genBack` (the slot behind it) and `genEast` (the booster's corner); otherwise Mk I's two boxes. The
  cable leaves the gland under the base lip and runs along the plinth's front edge. The HD toggle swaps the Mk II in
  place (spots, cable, collision and beacon follow). The old add-on boxes for the Mk II steps and the Mk III are
  skipped while the HD Mk II is up. `HD_ONLY` keeps `generator_mk2` out of the download list with HD off.
- `tools/layout_lint.mjs <url> <mode> gen2` also fits the Mk II, Mk III and fuel saver at every step.
  The checker now boxes only the meshes that show (it used to count an HD machine's hidden stage parts and the hidden
  Mk I under the Mk II). `tools/solid_audit.mjs` takes `GEN2=1` for the same.
- A weed clump from the 0.19 "lived-in yard" stood on the plinth's front-west corner, where the Mk II's filler is: it
  now grows at the plinth's west foot.
- Cost fully upgraded, in view: 22 draw calls, 10,412 triangles. `generator_mk2_hd.glb` is fetched with Level 2 (not
  in the first download): first download 3,535 KiB, everything 5,030 KiB; check_bundle passes every MUST rule.
- fixes058 (39 checks): HD by default at Level 2, on the plinth top and square; nodes and anchors; no Mk I shows; the
  fixer and the filler on the front strip and walked to from the board, the gate and the pump; the filler faces the
  tank; smoke from both stacks; cable from the gland; beacon on the roof; collision keys; 16 kW then 22 kW; the roof
  fan turns flat and the booster's fan in the camera plane, both turn when running, lamp lit; stage parts at
  (1,0,0) (1,1,1) (3,3,2) (5,5,3) (7,5,3) (7,0,0); fresh paint, soot dust, wear follows condition; draw calls; a saved
  game comes back the same; Off/On swap with the old filler, beacon and collision and back; `?hd=0` keeps the simpler
  Mk II end-on and never fetches the HD file.
- layout_lint `l2 gen2` and `l4 gen2`, HD against `?hd=0`: the generator's only note is the fixer's spot square
  against the Mk II's front lip (0.14 m2; its collision box keeps walkers 0.38 m off); the other differences are the
  HD crate machine's and tool press's, as before.
- Regressions: fixes048 l6, 052 l4/l5, 053, 054, 055, 057 and prologue.mjs pass. With three browsers going, the film
  once stood still in scene 6 (the gates) and fixes056 once missed the spanner count again; both passed run alone
  (prologue play: all 9 scenes, 20 lines, first crate 16 s after the film, replay). prologue.mjs `all` lost its tab
  in the scene 8 skip run as in 0.48; skips in scenes 0-7 passed in it, and scene 8 and the old-game checks passed
  alone (`tools/_probe_pro8.mjs`, git-excluded). Keep to three browsers or fewer, and run prologue.mjs on its own.
- The background web server on :8765 stops at the 2-hour limit of a background command: restart it
  (`cd game && python3 -m http.server 8765`) when a test reports ERR_CONNECTION_REFUSED.

## Build 0.48: HD machines, the Mk I generator "Old Faithful" (test: `node tools/fixes057.mjs <url> [outDir]`)
- `blender/assets/generator_hd.py` -> `models/generator_hd.glb`: a 1948 two-cylinder, water-cooled, slow-speed oil engine
  (red, `#8e3328`) driving a 12.5 kVA alternator in line behind it. The crankshaft runs front to back, so the big
  flywheel faces the camera. Around it: the thermosyphon cooling tank (galvanised, cone roof, gauge glass, hot and cold
  pipes), the injection pump and governor, the exhaust manifold up to a stack stayed to the back wall, a fuel tank on
  a stand, and a control panel on angle legs (volts, amps, frequency, hour meter, main switch, outgoing cable gland).
  289 KiB (cap 400), 10,528 triangles after 783 hidden faces were culled, 19 draw calls, atlas 89% used.
  Renders (not in git): `python3 build.py --only generator_hd` writes `renders/generator_hd_s0..s3.png`.
  A build with `--out <dir>` needs a `tools` link in that folder (`ln -sfn <repo>/tools <dir>/tools`), or the
  optimiser step fails.
- Two upgrade lines drive it, so there is a new name prefix: `fN_` / `xfN_` follow `HD_KIND[kind].up2` (the
  generator's is `S.up.fuel`), as `sN_` / `xN_` follow `up` (`S.up.gen`). Mk I is only seen in Level 1 and early
  Level 2 (Mk II replaces it), so the model has steps 1-3 of each line:
  tune-up 0 a rag over the intake / 1 oil-bath air cleaner; 0-1 rusty stack with a tin-can cap and a rag bandage /
  2 flexible section, silencer, tailpipe and rain flap, and a mesh guard over the flywheel; 0-2 taped hoses, a small
  rusty tray and an oily rag / 3 new hoses with clips and a galvanised drip tray. Fuel saver 0 rubber hose and a
  drip tin / 1 copper line and a glass sediment bowl; 0-1 the old olive tank / 2 a galvanised day tank with sight
  glass, vent and filter; 3 a fuel meter.
- No tier 2 for the generator: the livery stays red. `HD_KIND.gen.fresh = 3` makes tune-up 3 read as freshly painted
  (wear and grime drop) without changing colour; `lamp:false` keeps the panel lamp at every step. Soot dust `#4a4640`.
- Moving nodes: `flywheel` (an EMPTY at the crankshaft with the `flywheel_wheel` mesh as its child, turned with
  `rotation.z` in the camera plane) and `status_lamp`. Anchors: `fix_spot`, `issue_anchor`, `smoke` (stack outlet),
  `crank_spot` (starting dog on the flywheel hub), `feed_spot` (panel cable gland), `alt_spot` (alternator terminals).
- Game: `genAsset()` picks the HD or old model; `genSpots()` sets `P.genFix`, `P.exhaust`, `P.genCrank`, `P.genAlt`
  and `P.genFeed` from the anchors (old values without HD); `genFeed()` lays the feed cable from the gland to the
  switchboard; `genTurn(a)` turns either flywheel. The HD toggle swaps the model in place and relays the cable. The
  old add-on parts for tune-up and fuel saver are skipped while the HD Mk I is up.
- Opening film, scene 7: Gus's spot and both camera cuts move with the new crank (`P.genCrank` minus the old handle
  place). Checked by screenshots: Gus cranks at the hub and the wheel turns.
- Cost fully upgraded, in view: 12 draw calls, 7,706 triangles. The first download now carries `generator_hd.glb`; the
  old `generator.glb` is fetched only if HD is turned off. First download 3,533 KiB (was 3,280), everything 4,703 KiB;
  check_bundle passes every MUST rule.
- fixes057 (33 checks): on by default and the old model not fetched, Off/On swap in place with the old exhaust and
  back, smoke anchor = `P.exhaust`, cable relaid from the gland; nodes and anchors, flywheel in its plane with the
  crank on the axle, running turns it and lights the lamp, stage parts for (0,0) (1,1) (2,2) (3,3) (3,0) (0,3),
  fresh paint at 3, soot dust, wear follows condition, draw calls, Mk II hides the whole Mk I; `?hd=0` old flywheel.
- layout_lint (L2, HD and `?hd=0`): the generator gives the same notes as the old model (`genFix` 0.09 m2).
- Regressions: fixes048 l6, 052 l4/l5, 053, 054, 055, 056 and prologue.mjs (play, replay, skip in every scene, old
  game) all pass. Run at most three browsers at once: with three going, fixes056's "spanners are stamped" check once
  missed the count (the press ran; it passed alone), and prologue.mjs once lost its tab in the scene 8 skip run
  (scene 8 and the old-game checks then passed alone).

## Build 0.47: HD machines, the tool press (test: `node tools/fixes056.mjs <url> [outDir]`)
- `blender/assets/tool_press_hd.py` -> `models/tool_press_hd.glb`: a 25-ton OBI C-frame power press (orange, `#b8632a`) fed
  from a coil reel through a straightener. 314 KiB (cap 400), 9,293 triangles after 620 hidden faces were culled,
  38 draw calls, atlas 90% used. Renders (not in git): `python3 build.py --only tool_press_hd` writes `renders/tool_press_hd_{s0,s2,s4,s6,t2}.png`.
- Stages follow `S.up.press` (0-6) like the other HD machines:
  0 as found: open motor and flat leather belt, positive-key clutch with foot treadle and band brake, hitch feed driven by
  a cam bar on the slide, mesh gate, plain table, strap brake on the reel, oil can / 1 TEFC motor on a hinged base, three
  V-belts, belt guard / 2 air clutch-brake, rotary cam switch, FRL unit and dual valve, two-hand station / 3 servo roll
  feed / 4 light curtains and a belt conveyor / 5 powered reel (gearbox, motor, chain guard) and auto-lube / 6 monitor
  box and stack light. Tier 2 (`tierOf('tool')`): maker's plate and the blue-grey livery.
- Moving nodes: `tcoil`, `tstrip`, `ram`, `flywheel`, `tool_out`, `status_lamp`, `beacon`, `s6_lamp_r/a/g`; anchors
  `op_spot`, `out_spot`, `issue_anchor` (same places as the old press) and the new `die_spot` (sparks come from it).
- `tstrip` is an EMPTY pivot at the straightener's entry roll with the strip mesh as its child. `pressStrip()` turns and
  stretches it every frame so the strip leaves the coil on its rim as the coil runs down.
  Gotcha: gltfpack moves a mesh node's origin to suit its quantisation grid when the mesh is not symmetric (the old
  press's ram sits at y 1.2425, not 1.18). A node the game turns must be symmetric about its axis or an empty with a
  mesh child; empties keep their origin.
- Old bug fixed for both presses: the flywheel faces the camera but was spun with `rotation.y` (it swung like a door);
  it now turns with `rotation.z`.
- The wear shader's livery tone was keyed to the olive paint; it now divides by `uLivRef` (each kind's own paint from
  `HD_KIND[kind].paint`), so the orange press wears as evenly as the olive machines. Cache key `hdWear2`.
- `hd.py` previews take `liv_ref` / `dust_col`; `hdgeo.py` gained `HDPart.ring()` (annular rings: flywheel rim, coil).
- `layout_lint.mjs` loaded the old press by name and so never saw the HD one; it now loads `tool_press_hd` when HD is
  on. L3 and L5: the press adds nothing new (the known `top` work spot overlap is 0.12 m2 with HD, 0.14 m2 old).
- Cost at step 6, tier 2, in view: 25 draw calls, 7,226 triangles (old press 10 and 2,316). Everything downloaded is now
  4,413 KiB; the first download is unchanged (3,280 KiB: the press is fetched with Level 3).
- fixes056 (33 checks): on by default, Off/On swap in place, nodes and anchors, flywheel in its plane, coil runs down,
  strip on the rim at full and half coil, ram strokes, spanners made, die sparks, stage parts 0-6, wear new vs old,
  dust colour, stack light, tier 2, draw calls; `?hd=0` gives the old press with its flywheel fixed.
- fixes052's phone order-card check now waits (up to 8 s) for the cards to be drawn: on a busy machine the frame loop
  had not drawn them in 0.9 s. Regressions: fixes048 l6, 052 l4/l5, 053, 054, 055 all pass.

## Build 0.46: HD machines on by default (the user's go-ahead, 14 Dec)
- `hdOn()` is on unless the player turned it off (`S.hd === false`); `?hd=0` / `?hd=1` still override. The Settings toggle
  sets `S.hd = !hdOn()` (a plain flip would have left an unset value on). Old saves come up in HD.
- Only one look downloads: `lvNames(lv)` maps each machine model to its HD version when HD is on (`hdName()`), so with HD
  on the simpler `saw_bench` / `pipe_machine` are never fetched; turning HD off fetches them then (`hdSwitch()`).
- First download 3,279 KiB (was 2,984: the HD crate machine instead of the simpler one); everything 4,098 KiB.
- fixes054 / fixes055 now check "on by default", that the simpler models are not downloaded, and Off then On again.
  With HD on by default every other test runs the HD machines: fixes048 l6, 049, 050 l2, 051, 052 l4/l5, 053 all pass.

## Build 0.45: HD machines, the pipe mills (test: `node tools/fixes055.mjs <url> [outDir]`)
The user said "now move on next" after the crate machine pilot: the pipe mill is the second HD machine. It was off unless the
player turned it on (the same "HD machines" setting, `?hd=1` / `?hd=0`); 0.46 makes HD the default.
- **Model**: `blender/assets/pipe_machine_hd.py`, a small works tube mill laid out as a real one is: the coil on an
  uncoiler, an entry guide, three forming stands that bend the strip from a shallow trough to a nearly closed C (each
  stand's top and bottom rolls profiled to that section, open drive gears behind), the weld and squeeze rolls, a scarfer
  (its chip curls off the bead), a sizing stand, the cut-off and the run-out; behind it the main motor, the line shaft and
  a bevel box per stand, the welder and the control cabinet; a push-button station by the entry. Same footprint, moving
  nodes and anchors as `pipe_machine` (`op_spot`, `out_spot`, `issue_anchor`, the coil, `pipe_out`, `status_lamp`,
  `beacon`) plus `weld_spot`, where the game's weld sparks now come from. The game turns every roll the same way; the
  top rolls are built turned half round, so all of them run with the strip and the gears mesh. Upgrade steps
  (`S.up.pipe`): 0 a drip can and bucket, a strap brake on the uncoiler, the old open motor, low-frequency welding
  (copper wheels, an oil-filled transformer), a hand-lever abrasive cut-off with grit and offcuts; 1 coolant tank, pump,
  spray header and hood; 2 a TEFC main motor and a powered uncoiler; 3 an HF welder (cabinet, work head, induction coil,
  impeder); 4 a flying saw and yellow guards over the gears and shaft; 5 a side-roll stand and a Turk's head;
  6 a mesh guard by the coil, a pull-cord stop wire, an eddy-current tester, the stack light. Tier 2: the makers' plate
  and the new paint, as on the crate machine.
- **Decal sheet** (`blender/ivlib/decals.py`): `sheet(path, seed, text={...})` takes each machine's own wording (maker,
  ratings, number, the coolant label, dial ranges) and an HV warning plate; the crate machine's sheet is unchanged.
- **Hidden faces** (`cull_hidden()` in `blender/ivlib/hd.py`, opted in with `"cull"` in the model's `hd` meta): before
  the atlas is made, every face that no camera above the floor can see goes (inside other parts, pressed against them,
  flat undersides resting on something). Upgrade parts are tested against the always-there body and themselves only, so
  nothing an upgrade covers goes missing at the stages without it; moving parts lose only what they enclose themselves.
  Overhangs keep their undersides (the game's shadow map draws back faces). On the mill it drops 747 of 6,809 faces;
  renders with and without it match to the pixel (one pixel in 810,000 differed). Fewer vertices, and the atlas spends its
  texels on faces that show. With it, and the smallest fasteners gone (a few pixels each at the closest zoom), the first
  bake's 444 KiB (25,532 vertices) came down to 397.4 KiB (20,056). The crate machine does not use it yet (unchanged).
- **Game**: `HD_MODELS` / `hdNames()` say which HD model replaces which; `HD_KIND` says what drives each kind (upgrade line,
  condition, tier, the colour of what settles on it: sawdust on the crate machine, grit and scale on the mill).
  `hdMachines()` covers both mills; `millNodes()` collects every roll (8 on the HD mill, 3 on the old), the coil, the pipe,
  the lamps and the weld point; `hdLamp()` lights the stack light on any HD machine; the setting swaps the mills in place too.
  Mill 2 (Level 5) is the same model on its base and follows its own tier 2 refit.
- **Cost**: `pipe_machine_hd.glb` 397.4 KiB (the old model 35.5 KiB), fetched only when HD is on, so the first download is
  unchanged (2,984 KiB; everything 4,098 KiB). Maps 384 px (mask 69 KiB, normal 47 KiB, plates 31 KiB). In view at step 6,
  tier 2: 34 draw calls (old 9), 12,190 triangles (old 2,080). `game/models.js` (the artifact build) is 3.1 MB with both
  HD machines inside.
- `layout_lint` at l2 and l5 with `?hd=1`: nothing new for either mill (the HD crate machines' entries are the 0.44 ones:
  `op`, `sawFix`, `pallet` against the crate machine's wider box, `saw2Fix` and `feed2Ring` at Level 5).
- `previewL2Layout()` (the tests' shortcut to Level 2) now loads the HD mill too when HD is on.
- fixes055 needs every card closed after the Level 2 set-up: the game stands still while a card shows.
- Next, if the user approves: the tool press, then the generator, then the buildings and people; and making HD the default.

## Build 0.44: HD machines pilot, the crate machine (test: `node tools/fixes054.mjs <url> [outDir]`)
The user asked for much more realistic machines, especially as they upgrade. This is the pilot on one machine. **It is off
unless the player turns it on** (office, Charter tab, Settings: "HD machines", or `?hd=1` / `?hd=0` in the address). Nothing
replaces the current look until the user approves it.
- **Model**: `blender/assets/saw_bench_hd.py` (built with `blender/ivlib/hdgeo.py`: angle iron, channel, tubes, hoses, belts
  round real pulleys, bolts, mesh panels, sawdust heaps). Same line, same moving nodes and anchors as `saw_bench`, so every
  walker, effect and badge lines up. Its parts follow the upgrades: `sN_` shows from step N, `xN_` only below it, `t2_`/`xt2_`
  follow the tier 2 refit. 0: open belts, worn 24-tooth blade, old open motor, a plywood board over the drive, the cyclone's
  hose loose and its bag split, a sawdust heap. 1: new belts, a TCT blade. 2: a blue TEFC motor, a yellow mesh guard.
  3: the power feeder. 4: the duct and drum (the heap goes). 5: the twin nailer. 6: the walkway rail, an e-stop pull cord
  and a stack light (red, amber, green: the lens for the machine's state lights).
- **Bake** (`blender/ivlib/hd.py`): one UV atlas; Cycles bakes at 2048 (occlusion in two passes so the old and new parts do
  not shade each other, edge wear, grime, a normal map with bevelled edges and wood grain); OpenCV cleans and packs them to
  a mask (R occlusion, G wear, B grime) and a normal map. Vertex alpha says what each face is (1 livery paint, .5 metal,
  0 other paint), so the whole machine is one material and about 27 draw calls (the old model: 30).
- **Shader** (`hdWear()` in game.js): chipped paint, rust, grime and sawdust drawn from the mask plus world-space noise, by
  condition (`S.cond.saw`: a service cleans it), upgrade step (the extraction takes the dust away) and tier (the makers'
  1974 blue-grey `HD_LIVERY`, clean). New parts wear on their own, starting clean. Thresholds were set from the atlas's
  own percentiles: a kept-up old machine chips on about 4% of its surface, a run-down one about 10%. The Blender previews
  draw the same recipe.
- **Snow**: `snowPatch()` used to replace every material's shader hook; it now keeps the HD hook and adds the snow on top
  (a reserved word, `patch`, also broke the first shader: GLSL ES 3 reserves it).
- No reflection map on the HD materials: it lit them with sky light the rest of the yard does not get.
- **Cost**: `saw_bench_hd.glb` 397.7 KiB (the old model 103 KiB), fetched only when HD is on, so Level 1's first download
  is unchanged (2,984 KiB). Maps 384 px (mask 66 KiB, normal 48 KiB, plates 26 KiB): 1024 px cost 230 KiB more and looked
  the same on the phone at the closest zoom. In view at step 6, tier 2: 34 draw calls (old 30), 12,200 triangles (old 6,144),
  about 3.6 MB of video memory for the three maps. `game/models.js` (the artifact build) grows to 2.6 MB with it inside.
- `layout_lint ... l1` with `?hd=1`: the same list as before, except `sawFix` overlaps the machine's box by 0.59 m² (0.14 with
  the old model). That is the rubber mat on the floor widening the box; nothing of the HD machine stands at body height
  within reach of the spot (checked on its vertices).
- `tools/optimize.mjs --hd mask normal` attaches the maps as WebP (EXT_texture_webp); `--px-*`, `--q-*`, `--uv-bits`,
  `--pos-bits`. `tools/check_bundle.mjs` counts the HD file as a later download.
- Next, if the user approves: the same for the pipe machine, the tool press, the generator, then the buildings and people.

## Build 0.43b: Level 6's tier 2 refits could not be found (a player's report; test: `node tools/fixes053.mjs <url> [outDir]`)
- `refitHtml()` (the tier 2 refits and the service book) was written with Level 6 but never put in a tab: the objective said
  "Choose a machine for its tier 2 refit (office, Machines)" and the Machines tab had no refits, nor the Book buttons. The tests
  all called `orderRefit()`/`bookService()` directly. It is now in the Machines tab, outlined while the objective asks for it
  (`.dept.need`). fixes053 does it all by tapping, on a phone-sized screen.
- `obTab(o)`: the office tab an objective is done in (from its text: Machines, Upgrades, Stock, Staff/Hire/Promote, the
  phone). The red banner is then a button (`#obj.tap`, with a ›) that opens the office there; the Needs-you card's button
  reads "Take me there" and turns to that tab (on it, "Show me" scrolls to the marked panel); walking in at the desk opens
  that tab. Before, "Show me" closed the office and pointed back at the desk.

## Build 0.43: eight bugs from a player's Level 4 and 5 play on the phone (test: `node tools/fixes052.mjs <url> l4|l5`)
1. **Road frontage across Mill Road.** The plot is south of the road, so its sale board (`PLOTS.road.sign` [22.4, 18.75])
   and the "site work" banner stand there, and it has no ring inside our fence (`ring:null, office:true`): the offer is made
   in the office (Town tab, `data-deal`). Big Tom's man (`plotBuilder()`) is set down on the far verge (`from`) and works at
   `work`; at Level 4 the site work gravels and pegs the plot itself (`M.roadGravel`), hidden at Level 5.
2. **Level 5's corner plot goods gate.** `GATE5` [13.95, 16.95]: two heavy steel leaves, 2.6 m between the posts (was a
   0.6 m wicket). Mill 2 moved back (`P.mill2` [15.5, 22.0]) with a clear apron; its coil spot, rack and fix spot moved with it.
   Pipes carried by hand turn lengthwise onto the shoulder through any tight gap, everywhere (`pipeTurns()`, looking 0.3 and
   0.9 m ahead). layout_lint has new L5 zones: 'plot goods gate', 'mill 2 apron', 'works zebra'.
   Mill 2's hard-hat post: `hatSpot()` also tries a ring 1.5 m out and, if no place is clear of the way points, the farthest.
3. **Order cards on a phone.** They start below every HUD panel that reaches into their column (`rightColTop()`): on a phone
   the chip row (clock, crew, Jobs, issues) wraps under the cash panel and the cards used to cover its right end.
4. **The supervisor always takes the order.** The new order is planned again from the facts every time they are between jobs
   (not heard -> to the owner or Gus; heard but not briefed -> to the operator; no operator -> the supervisor starts it), so a
   break, the lunch whistle or a chat after hearing it can no longer leave it "met" but never briefed. A supervisor being
   shown their post hears it at once; the owner can walk up and hand it over; within 2.6 m they talk across when they cannot
   get closer. The HUD says when the supervisor is on a break (`supOrderNote()`, `supOrderShort()`).
5. **The forklift with a load nobody wants** (its order went out without it, warehouse full) waits 6 s at the ramp foot, then
   sets the crates back on saw 2's pallet (planks back in the store): states `toPutBack`/`putBack`. Every forklift state has a
   label now (it said "Driving" for any state it did not know).
6. **Snow shovelling that shows.** A real shovel (blade flat on the ground 0.6 m ahead, shaft back up to the hands, D-grip:
   `shovelMesh()`/`poseShovel()`). The yard's snow has a cleared map (`CLR`, 2 cells a metre, a DataTexture the yard ground's
   snow shader reads): a blade takes the snow off a 1 m strip and each bladeful is thrown to the lane's edge, where it heaps
   up (`heaps`, melting with the snow). Lanes are the real routes (gate-dock, gate-workshop, workshop-dock, dock-warehouse,
   the car's bay, dock 2) cut into 4 m stints (`snowLanes()`); a loader or helper with nothing else to do takes one
   (`loaderTask` -> 'shovel', states `toShovel`/`shovelling`), a real job always first. The owner clears wherever they push a shovel.
   Hard snowfall covers the lanes again. The yard no longer clears by itself (`S.wx.cleared` is now the lanes' cleared share).
7. **The owner loads dock 2's lorry by hand** (pipes, at `P.drop2`), and picks pipes up at mill 2's rack for it.
8. **The car and the works zebra.** The car waited for walkers on the zebra while they waited for the car. Now whoever a
   vehicle is waiting for never waits for it (`V.yieldFor`, `waitsOn()`), a stream of walkers cannot starve it (after 4 s the
   ones still on the kerb let it by: `kerbCourtesy()`), and `carGiveWay()` never sends a walker off the zebra into the road.

Regression for 0.43: everything passes (fixes038b and fixes039 now walk to mill 2's new apron and coil stand). Pacing, two
full L1-8 chains: L1 31/31, L2 26/26, L3 36/36, L4 36/40, L5 49/44, L6 42/42, L7 45/60, L8 52/48 game minutes (one
earlier chain had L3 at 30, under the 32 floor; Level 3 alone ran 47 and 48).

## Build 0.42a: a finished charter always opens the next level (a player's report: Level 3 did not open after Level 2)
- The charter was checked only on certain events (a lorry signed off, the takings collected, a hire, a build finished). A
  line can also tick over on the daily target's bonus, a chalkboard job, the login calendar, a part-paid gate customer or a
  change in reputation, none of which checked it: the charter then showed 8 of 8 with no level card until some later event.
  `stepInner()` now runs `checkCharter()` every game second as well (`chartT`).
- The level opens the morning after the early whistle through `openLevel(n)`: if the new level's models fail to load (a
  dropped connection on a phone) it tries again after 4 s, up to three times, then keeps the level booked (`S.nextLevel`)
  for the next morning instead of losing it.
- Test: `node tools/fixes051.mjs <url>` (fails on 0.41i/0.42 at the target bonus, passes on 0.42a).

## Build 0.42: the opening film, "The Keys" (script approved: `plans/prologue_script.md`)
A new game opens on a short film played in the game's own yard (no video file): the PROLOGUE section of `game.js`,
just before CAMERA. Test: `node tools/prologue.mjs <url> <outdir> [play|skip|old|all]`.
- How it runs: `proStart()` builds the set (`proBuild()`: sky dome, hills, river and bridges, the town, trees, mist, the bus,
  chain and padlock, Gus's crate and tea, ivy, the dust sheet, pigeons, the office photograph, calendars, blinds, the drawer
  with keys, toffee tin and envelope, the starting handle), hides the crew and vehicles, and plays `proScenes()` (scenes 0-8
  as scripted) on its own clock `PRO.t` with a perspective camera `PRO.cam`. `step()` hands the frame to `proStep()` and the
  view to `proView()` while `PRO` is set; the works does not run, nothing is saved (`save()` returns), and `proDark()`
  keeps the power off until Old Faithful starts in scene 7. The letter card opens in scene 5 and the film waits for it.
- The end (played out, or SKIP / Esc at any moment) is one state: `proApply()` (S.letter, S.met.gus, S.prologue = 1),
  `proSwap()` (the real owner at (.55, 5.55) by the crate machine, Gus walks back to P.gus, both gates open), `proDone()`
  (the set disposed, the game's light, fog and camera back, `save()`); `newCall()` runs in `proApply()`, so the phone is
  already ringing as the HUD fades in. The set is built by `proBuildSafe()`: a build that fails part-way is taken down whole
  and the game falls back to the old opening (a half-built set once broke every step of the film). The last shot
  pulls back into the game's own camera (`proHandoff()`, 2.6 s) while the bars slide away and the HUD fades in; the first
  hint reads "Answer the phone in the workshop office" (TUT[0]).
- Sound and music are procedural (WebAudio) through the film's own bus: the bus, chain, gate groan and clank, pigeons, drawer,
  calendar tear, the crank's ratchet, coughs, kick and roar, the lamps' ticks, the phone; an original 8-bar theme in D at 70 bpm
  (music box and pad, lifting to a cornet tune with bass on the bar where the gates clank open).
- Who sees it: a new game only (`!S.letter`). Old saves never do. Automated browsers (navigator.webdriver) keep the old
  opening (the letter card) unless `?prologue` or `localStorage.ivPrologue = 'force'`; `ivPrologue = 'off'` or `?noprologue`
  turns it off. It can be watched again from More > Settings > Opening film (nothing in the game changes; SKIP returns).
- Running time: about 2 min 40 s left to play (20 lines at reading pace; the letter card pauses it). A tap finishes the line
  being typed, a second tap moves on; SKIP or Esc ends it at once.
- Framing: every shot was checked in portrait (300x650) and landscape (640x296) frames; on a short landscape screen the
  newspaper is laid out wide (CSS `@media (max-height:520px) and (min-aspect-ratio:4/3)`). Cameras keep clear of the verge
  pine at (-6, 21), the desk lamp (-8.54, 1.06, -8.51) and the walkers' paths. The phone is at (-9.45, .84, -8.37) on the
  desk; the film lays its own handset over it (two cups and a grip in glossy black, with a painted shine, since no light in
  the office reaches a black phone), which rattles while it rings; the insert opens three-quarter on and pushes in on it.
- The far set's hand-built meshes (the hill ring and the river strip) are wound to face up; both use the default front side,
  so a mesh wound the other way is invisible from above and shows only its undersides (it once left a pale band of hill
  backs in the sky and trees floating in the mist). Check a new hand-built mesh from a high camera and a low one, with the
  fog off.

## Done in build 0.20b (fixes from phone play, whole-game audit)
- Gate customers: when the pallet or pipe rack is empty, the owner (and Gus) serve from the warehouse stock
  (`gateSrc`); the objective line points there. A customer still waiting at 17:00 pays for what was handed over.
- The end of the day waits for the car: gates shut and the day book opens only once the car is parked and no lorry is
  in a gateway; no lorry comes in after the knocking-off whistle; trips that cannot be back by 17:00 are greyed out
  (`tooLate`, one game second = 1.25 clock minutes, so a trip's away time in minutes is its `min`).
- `tools/audit.mjs <url> [days]`: plays days fast with the game's own `step()` (no rendering) at levels 1-3 and
  records people inside collision boxes, jumps, vehicles through people, stock that appears or vanishes, bad counts,
  stuck workers, machines running unmanned or at lunch, the day book with the car out. Run it after logic changes.
  Its fixes: the production watchdog no longer teleports operators (it pulled Walt off the lunch bench onto the saw);
  a lorry leaving without its load returns tools too and un-counts the shipped goods (`unloadBed`); Gus puts pipes
  back on the pipe rack; the crew queue in two files inside the gateway (not through the open gate leaves); the car
  stops for people ahead and waits short of the main gate's mouth; hires and gate customers do not step out while the
  car passes the gate; the timber trolley parks clear of the scrap bins (it sat inside one). Lorries give way on the road the same
  way (`roadYield`, shared with the car). The coil bay re-lays itself if its count and its coils ever disagree.
- Tests that set stock counts directly must call the matching sync (`syncCoilBay`, `syncWh`, `syncPallet`) or the
  workers reach for meshes that are not there. Headless tests run slowly: when one fails, check it in game time
  (`__iv.hold = true` then `__iv.step(.05)` in a loop, as audit.mjs and fixes020.mjs do) before calling it a bug.
- `tools/fixes020.mjs`: the warehouse gate sale and the car at 17:00.

## Bible v1.5 and v1.6 (23 Nov 2026): read before building
- v1.5 (the user's PDF, 71 pages): 10-minute day, calendar 1973-1981, Friday pay and weekly accounts, 16 levels in
  four Acts, Defence Works from Level 13, weather (17 kinds), Playables compliance layer, decision log.
- v1.6 (Claude Doc, https://claude.ai/artifact/D95UzZSKrLDS8CVwttkM19) adds: gap study of v1.5 vs build 0.21b,
  real physics numbers (2 pipes by hand, forklift ramp 7.6 m at 1 in 8 and 2.2 m/s, 1 power unit = 5 kW),
  every interaction, 24 logic rules (L-01..L-24) for the audit, valley lore, and Phase 0 in 12 steps.
- Section 8 of v1.6 holds 8 decisions (V-01..V-08) awaiting the user's Approved before Phase 0 starts.
  Phase 0 step 1: one GameClock (600 s day, real dates, Fridays, level start dates).

## Bible v2.0 (24 Nov 2026): the only Bible now
The user's PDF `uploads/bible_v2.0.pdf` (106 pages, "Master Gameplay Bible v2.0") replaces v1.4, v1.5 and v1.6. Follow it
alone; keep what is built; add what v2.0 asks of Levels 1-4 (Act I). Levels 5+ wait for the user's go-ahead (show a map first).

## Act II build plan (Levels 5-8), maps APPROVED by the user 24 Nov 2026 (plans/level5..8_plan.png)
Build one level at a time to Bible v2.0 section 8, each tested (calendar, v2_act1, audit, a new levelN test) before the next.
Coordinates (x east, z south; Mill Road z 14.4-17.6, north lane 15.3 = eastbound, south lane 17.1 = westbound):
- L5: office block across Mill Road opposite the main gate, x -4..5, z 18.8..25.4, door facing the camera (south), a path
  round its east end from the zebra crossing (x 4.2..5.8 over the road, Belisha beacons; NAVOUT keeps walkers to it).
  Ada's corner plot x 13.5..28, fence moved south to z ~26 for the lorry. Dock 2 = the dock-1 model (raised side dock with
  ramp) at Dk2 [24.0, 22.0]: deck x 23..25 z 19.5..24.5, ramp x 18.5..23 z 20..21.6 (groundY must take a list of docks);
  lorry 2 parks at ~[26.25, 22.05] cab north, arriving westbound on the south lane and reversing south through the plot's
  road gate (x 24.6..27.6). Mill 2 pad ~[16.0, 21.0]; pipe rack 2 ~[17.6, 23.2] by the ramp foot; coil rack 2 ~[14.2, 23];
  dock-2 orders are pipe orders loaded by hand/trolley from rack 2 (Wilf Dunn, dock crew chief); coils for mill 2 come
  across the zebra from the coil bay. No bank building (Eldon is on the town map/Finance tab).
  v2.0 money at L5: Friday 16:30 packets paid from cash at the hatch; the weekly accounts card after the whistle (power
  30% lower on mains, diesel burnt, Gus's pension $35, loan instalment); one week's grace then -2 rep a week; never closes
  the works. Loans up to 30% of the goal, 110% over the next 5 Fridays, one at a time (Eldon, Thursday). Replace the old
  6-minute BILL_EVERY bills. Weather: heavy snow Monday (crew shovel; owner can grab a shovel), frost mornings, snow at
  Gus's goodbye. Gus asks ~40 s in Monday; party Friday 17:00. Charter: $120K, mill 2 running, dock 2 + lorry 2 used,
  two orders delivered the same day x5, first weekly accounts paid, farewell held, rep 68%.
- L6: June's clerk's window (office block), mobile crane through the main gate (stands x 1..5, z 5.6..9.4) swaps the
  crate machine for tier 2; grandad's machine under a tarpaulin at x 15.8..17.6, z -11.4..-9.8; canteen x -12..-6,
  z 19.2..24.4; lightning conductor on the workshop chimney; auto changeover; trophy cabinet; service tags; inspector.
- L7: order board on the office block; clock tower on it; second supervisor ring; siding survey pegs along z -21.
- L8: siding along z -21.3 from the west (x -34) to a buffer at x 6; raw-store bays x -11..4, z -18.4..-14.6; furnace
  house x -25..-15.5, z -17.5..-8.5 (south door into the forklift yard); 11 kV plinth x -29.5..-26.3, z -15..-11; beam
  store build zone spots A [-10,-11.4] B [-22.9,0.5] C [10.6,-18.9]; gates in the back fence (x -14..-11) and the forklift
  yard's north fence; the old dairy plot x 24.6..38, z -5.5..12 (Krane bids, countdown); bus shelter x .2..2.8, z 12.7..13.9.

## The whole-game watchdog (`watchdog/`, after build 0.38; read `watchdog/README.md`)
`bash watchdog/run.sh` (three weathers, reports in `watchdog/reports/<date>/`), or `node watchdog/watchdog.mjs <url> <outDir> [mixed|wet|snow] [fromLevel] [toLevel]`: the pacing bot plays the levels while a
wrapper round `step()` checks every step against physical rules and the Bible (walls, fences, the road and zebras,
stuck walkers and vehicles, after-hours, machines without operators or at night, forklifts after the gates shut,
heights, numbers; the clock, pay day, level dates and goals, staffing caps, one post, never quit, hire prices, cycles,
stock, lunch, each level's weather set piece). It writes `watchdog_<wx>.md` / `.json`. Levels before `fromLevel` are
skipped as the tests do; from `fromLevel` on a level opens the player's way (the whistle, the night, 07:00 next day).
A stuck walker's report says why (next point in a box, a wall ahead, gates shut, held). Documented deviations from the
Bible (the L3 $30,000 goal) are listed apart and not counted. Three weathers in parallel take about an hour.
`watchdog/stuck_probe.mjs <url> l4|l6|l8` prints findPath's legs and the boxes near a stuck spot.
Fixed from its findings: a called lorry was looking ahead from its off-map wait spot (40, -45) across the whole yard and
stopped for anybody on that line (`drive()` now puts it on its route first); the cooling bed stood 0.35 m off the
furnace house (now `BED` leaves a metre's walkway; the beam forklift's A/C routes turn clear); the foreman's furnace
stop was on the bed (now at the furnace door); snaps through posts (`wallBetween`); forklifts moving after the gates
shut (`yardEmpty` waits for them, the 120 s fail-safe parks them); a machine counted as run by an operator 13 m away
(`handOn` distance); arriving forklift drivers skipping the gate hold; walk-ins stopping completely in the rain.
Second round (its wet run stalled from Level 6 on): while the mobile crane stands in the main gateway the crew queue at
the works wicket and walk in by the zebra (`wayIn(k)`, used by clock-in, Gus, new hires and `findPath`'s fallback from
the pavement); the walking map is built without the shut gates' bars (`rebuildNav`), since a map built at night or on a
level-up morning cut the yard off from the road and frontage; a charter done on a Friday before 16:30 waits for the pay
packets and the usual whistle (`charterWhistle`, the level-up button's code, also used by the watchdog); the gates never
shut on a forklift still driving to its park; no car trips after the whistle (walking to the car to go home opened the
trip picker, the day book never came, June never settled the accounts); the L4 forklift line is 100 crates.
More rules: the yard empties within two minutes of the whistle (`lateShut` names who was still out), no issue open five
minutes (`faultOpen`), issues raised per level in the report. `tools/fixes039.mjs` covers the crane morning.
The owner still holding a trolley a minute after the whistle has it wheeled into its bay (the bot could leave him jammed).
Third full run (all three weathers): every level finished, no freezes, no page errors; pay day, weather set pieces,
dates, caps, lunch and hire prices all kept.
Third round (the user: tune the rare walking glitches, tool press to the Bible's 8 s):
- Tool press `TOOL_CYCLE = 8` (Bible 13.2), a tool $100 (was $70 at 4 s), order deadlines 13 s a tool. The watchdog's
  cycles rule is kept; Level 3 runs 31-35 minutes.
- Walking: arrival snaps, crowd pushes and every step are checked along their whole length (`wallCrossKey`): nobody
  hops a rail end or a post; `collide()` resolves touching boxes (three passes); two walkers face to face give way
  (`giveWay`, the lower crew number steps aside); the car (`carGiveWay`) and the forklift ask people in their line to step
  aside; the beam forklift no longer pushes people 1.8 m; supervisor and sweeper spots are on open floor (`freeSpot`);
  21 standing lunch places for a big crew, none in the west gap.
- A mechanic called off a job (a break, lunch, the night) goes back to it: the job stayed his and nobody else could take
  it (the watchdog's Level 3 'fix 5 issues' and Level 6 inspector stalls).
- People and vehicles never wait on each other for good: whoever steps out of the forklift's or the car's line waits
  there (`path[i].hold` -> `c.pauseUntil`); a forklift held 6 s in all, by one person after another, backs off 1.3 m
  slowly, looking behind (`fork.backT`); the owner leaving at knock-off whose small step is blocked asks the way again.
- The kerb rule (`carLane`): while the car backs into its spot or pulls out of the yard nobody steps into the strip it
  will sweep (the works wicket opens onto its lane); they wait at the edge, anybody already in it walks on.
- The car and the walkers use one rule: the car stops only for somebody in its swept path (1.0 m from its centre line,
  `roadYield` half .75); walkers treat a car that is parking or pulling out as moving while it pauses and keep clear
  of it (before, a walker standing 1.06 m from it was 'outside' to himself and 'in the way' to the car: both waited
  all day). `tools/fixes039b.mjs` backs the car in while two crew cross its lane: it parks in seconds.
- `giveWay` is only for a walker coming the other way (a pay-hatch queue is not met face to face).
- Level 3's goal is $35,000 (the watchdog's fixes had brought it down to 28-31 minutes): 34-38 minutes now.
- A pedestrian at a zebra keeps the right of way over the car (`onZebra`); the kerb rule is for the yard only.
- The forklift with a load never shuttles between a full warehouse and an empty dock: it waits at the foot of the ramp
  (`toHold`), and at the whistle sets the load back (yard pallet, or the stock room for planks) and parks.
- A walking leg that runs through a wall (a walker pushed off the line by the crowd at the gate) is planned again at
  once (`c.legT`, at most once a second); the 'squeeze past a person' checks the whole 30 cm and where it ends.
- The owner leaving at knock-off asks the way again when he is no nearer in 3 s (a trolley parked across it).
- Bolt gives up a sniff after 6 s (somebody in the way of the smell) and sits by the owner again.
- The safety net in `step()`: after every step, a short move (15 cm to 1 m) that went through a wall or a post, or into
  one on the way somewhere else, is taken back whatever code made it (the trace calls it 'reverted'). It caught the
  last wicket-post crossings (0.65 m through the post in one step; the mover itself was never pinned down).
- The owner following a route skips a point he makes no headway to for 0.8 s (a parked trolley's box against it);
  his knock-off walk is bounded at 40 s (then he is there, and off for the night at once: never seen to jump).
- Bots re-book the trading licence after a failed inspection, as a player would.
- Known: walkers can wait up to 20 s while the forklift loads in the narrow passage at the coil bay corner (it clears).
- Bots (`sim.mjs`, `watchdog.mjs`): at Level 1 the objective line points to the car with no work on the books (Bible
  5.5), so after 20 s waiting for the phone the bot drives into town and sells; Level 1 runs 29-35 minutes. At Level 2
  it waits for the phone (its orders lean to the pipe the charter wants: trips there made Level 2 slower).
- Watchdog pacing (minutes, days) is judged in the game's own weather only; forced all-day rain or snow is a stress
  test. Its old 0.15 s clock readings were its own (the level-up wait did not clear the last reading).
- Test hook `window.__iv.trace = []`: every move into or across a wall, by the code that made it (walk steps, arrival,
  squeeze, crowd, whole steps); the watchdog reports them by site. The ones left are by design (sitting on the bench,
  the furnace men at their stands, the forklift driver on the ramp, a visitor reappearing).
Fourth round (the user's fresh replay of Levels 1-2 after a reset; test `tools/fixes039c.mjs`):
- Briefing first (Bible 4.1): the warehouse's make-to-stock target counted a new order the moment it was taken, so the
  operator cut it before the owner told him (`briefedNeed` in `stockLeftC/P/T`). Gus minding the saw (no operator) was
  told by the phone itself: now `acceptCall` leaves the order unbriefed when `gusOnSaw()`, the objective line says
  "Tell Gus", and the owner walking up to him (1.9 m, any job) briefs it. Gus answering the phone himself still briefs.
- Abel Thorne (Bible L2 cast: in the North field) stood at the back fence all day. `updateAbel` gives him a working day
  round his bales (`ABEL_WORK`), over to the fence when the owner comes within 5 m of it, home at the whistle, back in
  the morning, and gone for good once the field is sold (`S.plots.north.st >= 1`; he used to walk through the press).
  `updateRusty`: Rusty Pike goes off into his scrapyard (or off the side of his stall) at the whistle. `folkGo` is the
  neighbours' straight walk over their own ground.
- Pads pay in only while the owner stands still on them (`ownerStill()`, no route, no step): a walk across the
  pipe-mill pad by the crate machine used to buy the mill and call Big Tom (the likeliest cause of "a contractor there
  from the start of Level 2"; not reproduced on a fresh game).
- The freeze at unlocks: `buildNav` tested every link against every box (0.2-0.35 s); now a flat padded box list with a
  bounding-box prefilter (`linkBlocked`, same links, about 10 ms). `warmShaders` compiles one of every model behind the
  loading screen, so a new machine's first frame does not stall.
- Folk are met where they stand now as well as where they first stood (Abel comes to the fence from his field).
- The town visit card froze the game 1-2 s: the portrait was read back from a GPU canvas (`toDataURL`); portraits
  now draw on a CPU canvas (`willReadFrequently`). The watchdog's `longStep` names the browser calls in a slow step.
- `tools/gus_party.mjs` times out on its first wait, before and after this round (stale; not in the suite).
- Watchdog rules added: `briefFirst`, `idleContractor`, `visitorAtNight`, `longStep` (a step over 400 ms, with what
  changed in it); the bot briefs 8 s after taking an order, as a player walks over. Probes: `watchdog/fresh_probe.mjs`
  (who stands where in a brand-new game), `watchdog/hitch_probe.mjs` (each unlock's cost and the first frame after it).
Fifth round (the user's L4/L5 play: forklift, ice-cream van, dock 2; tests `tools/fixes040.mjs` (L4), `tools/fixes041.mjs` (L5)):
- The Level 4 forklift is bought, never just there (Bible L4 "Unlocks: forklift"): a pad at its bay in the forklift
  yard (`FORK_PRICE` $2,500, `buyForklift`, `forkOwned()`), then the low-loader brings it; no driver can be hired until
  then (`capOf('forklift')` is 0). Tests that skip to Level 4 call `v.buyForklift(false)` after `openScrapyard`.
- Nobody walks through a forklift (`forkBodies`): its outline is an oriented box (`FORK_FOOT`, `forkLocal`,
  `pushOffFork`); anybody but its rider and the driver climbing on is pushed out of it every step, and one standing
  still 0.6 s becomes a box the path search walks round (`FORK_STILL` in `lorryBlocked`).
- The ice-cream van (L4 heat wave) is a 1973 Bedford CF conversion, a Blender model like the rest of the kit:
  `l4_ice_van` in `blender/assets/level4.py` (two-tone cream and raspberry body with the serving hatch cut back into it
  and the van's inside behind it, counter, soft-ice machine, cone tube, striped awning, chrome grille, lamps and
  bumpers, the roof 99 and chime horn; wheel nodes `wheel_fl/fr/rl/rr` that the game rolls; anchors `man_spot`,
  `hatch_spot`). `buildIceVan` clones it and paints on the lettering (dairy panels, price board, lolly pictures, ICES,
  MIND THAT CHILD, plates) and puts the van man at `man_spot`. It parks on the far verge opposite the main gate
  (`ICE_PARK`), hatch on the kerb side. While it is there the owner may walk out of the gate, over the road at the
  gateway's crossing and round to the hatch (`iceRoamOn`, `iceClamp`: the yard plus `ICE_ROAM`; never off the kerb
  while a vehicle is passing, `roadBusyAtGate`). He pays at the hatch ring (`ICE_AT`), carries the tray (`iceTray`),
  and the crew get a cornet each as he comes in; the 5% starts then (`iceK`). The lorries stop for anybody in the
  gateway's crossing (`roadYield`, z up to 18.9). The guide points there (`iceHint`).
- Dock 2 no longer starves: steel coils go to the machine whose order is due first (`coilWants`, `coilTask`; an empty
  in-feed before a second coil; stock-only work waits). Before, the first mill always came first and the second mill
  last. Dock 2 ships warehouse pipes too (`avail2`, loader task `whPipes2`, states `toWhTake2`/`takeWh2`, `wh2Need`).
- The supervisor runs the floor's stock (`supSend`): sends a hand with a coil to the most urgent machine (not only the
  second mill) and one to the warehouse for dock 2, and warns the owner as soon as the coils will not cover the open
  orders (`steelShort`, once per order pair a day). She does not order steel herself: Bible 16.3 keeps automatic
  reorder for Dolores's contract at Level 8.
- Dock 2's lorry gate is a works gate: 2.1 m steel palisade leaves (`heavyLeaf`), unequal so the short one folds back
  clear of the dock's corner, both clear of the lorry; a DOCK 2 GOODS IN board. The pine on Ada's corner was baked
  into the static mesh, so "felling" it at Level 5 left it standing in the lorry bay: it is now kept out of the bake.
- Watchdog rules added: `inForklift`, `dock2Idle`; the owner out at the ice-cream van is not `outsideYard`.

Sixth round (watchdog runs and the user's L2 phone play; tests `tools/fixes042.mjs` (L5), `tools/fixes042b.mjs l6|l8`,
`tools/fixes043.mjs` (L2-L4)):

- Ada and Vera walk back across Ada's plot to her shop at the whistle and out again in the morning
  (`updateCornerFolk`), and leave once the plot is sold however it changes hands; Priya goes home at the whistle.
- A tools chest or trolley bought where somebody stands: he steps out of its way (`applyUpgradeVisuals`).
- Big Tom's man walks out of the gate after a Level 6 refit is signed off and after Level 8's beam store goes up (he stood
  frozen: `updateRefits` returned once the refit record was cleared; the store's caller stopped once it stood).
- Big Tom no longer waits at the Level 2 warehouse plot before it is paid for: the plot is pegged out with its sign and
  pad, and his man comes once it is paid (`startWhBuild`). (`P.tomL2` is no longer used.)
- The customer's lorry may back in before the owner has briefed its order, but nobody loads it until he has:
  `lorryOrder()` (dock 1 docked, order open and briefed) gates the loaders' crates/pipes/tools and warehouse jobs, Gus's
  carrying and every forklift lorry decision. The owner's own hands still count as a briefing. Dock 2's orders have no
  briefing by design (announced on the call; the supervisor runs dock 2). The watchdog's `briefFirst` now also flags
  loading the lorry for an unbriefed order.

Seventh round, build 0.41 (the user's four L1-L2 pictures; test `tools/fixes044.mjs` (L2), probe `tools/lunch_probe.mjs`):

- **Nothing solid can be walked through.** The owner stood inside a coil at the pipe mill's feed.
  - A machine's next coils stand in a steel cradle (`coilCradle`: chocks and end stops), and the cradle is solid with or
    without coils in it (pipe mill `pfeed`, press `tfeed`, mill 2 `coil2`).
  - Things that come and go are in a registry (`SOLID`, `solidReg(o, kind, key, opt)`). A box is held only while the
    thing stands: sale boards, trees and bushes (a trunk box), the timber trolley in its park, hard-hat posts and the
    tally board. `solidProps()` runs in every `rebuildNav()`. A box that appears pushes out anybody standing in it and
    re-plans walks through it (`solidAppeared`).
  - Open gate leaves are boxed in short lengths along the leaf (`leaf<i>_<k>`).
  - Raised floors (`STEPS`: the generator plinth, mill 2's base) stand people on top.
  - Boxes that were missing or too small:
    - mill 2's box had slipped into a comment
    - saw 2's box now covers the whole bench
    - the saw's in-feed rollers (`sawInfeed`)
    - the transformer conduit
    - the forklift ramp's kerb (`forkKerb`; the forklift's lane corner moved south of the ramp toe, `LANE4`)
    - L8's conveyor belt where it runs below head height, and its legs
    - the timetable board
  - The changeover cabinet moved off the generator's fix spot.
  - Fence panels across a new gateway are cut back to the gate post, or come down (`openGap`).
  - Hard-hat posts stand a walkway's width off every box and spot (`hatSpot`).
  - `tools/solid_audit.mjs` lays every visible triangle between knee and chest height on a 5 cm grid and lists the cells a
    walker could reach and stand in. Levels 2-8 are clean except the generator's filler neck (meant: you lean over it).
- **Loaders turn back.** Somebody carrying to a lorry that has left, is fully loaded, or is covered by the loads of those
  nearer the drop turns round (`lorryWants`, `turnBack`, `S.turnBacks`). The goods go back where they came from, or into
  the warehouse. The forklift does the same.
- **Night line.** It says "Bolt keeps watch" only once Bolt has come (`nightWatch()`); before that, "The gates are locked".
- **Lunch indoors: the mess and the smokers' corner.** The old 21 standing places by the workshop are gone.
  - The west end of the workshop is the mess: formica tables of four with tubular chairs (`buildMess`, instanced).
    - `MESS_UNITS` gives six tables in two rows, with an aisle behind every chair and the way to the desk kept clear.
    - The room starts with one table. One is carried in for every four who eat (operators, loaders, helpers and Gus;
      `messEaters()`), with a toast. The count never shrinks (`S.messN`). (0.41c: a chair at a time, below.)
    - Each man keeps his own chair while it is free (`st.messSeat`). He steps out to the aisle before he walks
      (`leaveSeat`).
    - At lunch the workshop roof lifts from the door step, so the camera sees the room (`M.wsFade`).
  - Four in ten are smokers, always the same men (`isSmoker`, by name); Gus has his pipe.
    - Between 12:11 and 12:25 a smoker who has eaten takes his tea out to the bench by the office front.
    - There is a sand bucket and a SMOKING AREA plate, with three seats on the bench and three standing places (`SEATS`
      kind `smoke`).
  - The talk goes round every 3-6 s at a table or in the corner (`updateLunchTalk`): the old days, the valley, family,
    and the day's news (pay Friday, the weather, the order). The other man answers, then it pauses while Gus tells a
    tale.
  - `S.lunchTalks` counts the talks. `window.__iv` exports `SEATS`, `MESS_UNITS`, `messTables`, `messEaters`, `syncMess`,
    `isSmoker` and `lunchTalk`.
- **Lint** (`layout_lint`):
  - It records every placement, so its two lists stay in step. Before, one empty placement shifted the index and
    hidden panels were still listed.
  - It runs with static baking off (`__ivNoBake`), so hidden or removed objects can be told apart, and it measures
    objects where they stand at the end.
  - A zone's own things include its own collision boxes (`OWN`: the trolley in its park, the coil in mill 2's cradle,
    saw 2's bench at its operator's spot).
  - Trees are checked by their trunk box (the crowns hang above head height).
- To check anything a person might walk through: `MIN=3 node tools/solid_audit.mjs <url> l4|l6|l8`, and `layout_lint`.

Build 0.41b (same pictures, after the regression):

- The frontage wicket and the works wicket open square to the fence (they stopped at 72 degrees, and with open leaves
  solid that left 0.39 m of a 0.70 m opening). A leaf is boxed the moment it comes to rest open and unboxed as it starts
  to swing shut (`leafBoxes()`, called from `updateGates`).
- Gaps the walk graph took but a body (0.54 m) could not pass are closed or widened: the timber rack moved 0.25 m west
  (`P.timber`), and two filler boxes, `genBack` behind the generator and `xfGap` by the transformer.
- `solid_audit` also lists work spots in `P` nobody can reach from the owner, and every walking link that runs through a
  gap narrower than a body (vehicles left out). It rebuilds the walk graph first, as the game's first tick does.

Build 0.41c (the user: "chairs and tables bound with unlock throughout, according to needs"):

- **A chair for everybody who eats, carried in the day he is taken on.** `messEaters()` counts `S.staff` whose role eats
  in the mess (`eatsInMess`: everybody but the clerk, who has her sandwiches at her desk) and Gus until he retires.
  - `messWant()` = that count, never fewer than one, never fewer than before (`S.messC`; a 0.41 save gets `messN * 4`).
  - A table comes with the first chair that has no table (four to a table, six tables), then a chair at the head of each
    of the two tables by the door: 26 places. Level 8's floor at most: 7 operators, 2 supervisors, 5 loaders, 4 helpers,
    3 fitters, 2 forklift drivers and the foreman, 24, and Gus if the farewell was never held.
  - `SEATS` is in the order the chairs come: at each table the two on the aisle side first (the wall lane and the way
    to the desk stay wide), then the two across; the head chairs last. The instanced chairs simply show the first
    `messChairs()`.
  - Each table's box is only as deep as the chairs it has (`messBox(u, n)`); a box that grows does not push out the man
    sitting at it (`solidAppeared(b, skip)`). The walk graph takes only the places behind chairs that are there.
  - A toast for each chair or table carried in; the office's Staff tab says how many tables and chairs the mess has.
- **Spacing:** rows at z -4.10 and -6.05, chairs' backs 0.65 m from a table's middle, seats 0.46 m. A 0.65 m lane by the
  front wall, a 0.65 m aisle, 0.60 m past the end of the office partition (the second row had pinched it to 0.50 m).
- **Who eats:** operators, loaders, helpers, supervisors, fitters, the foreman and forklift drivers. A fitter finishes
  the repair in hand and a new supervisor being led to his post comes when he is free (`LUNCH_BUSY`).
  - Forklifts stand down at the lunch whistle as at knocking-off (`forkStandDown()`): an empty one turns for its bay, a
    loaded one finishes its drop, and parked the driver climbs down ("Parked up. Dinner time.") and goes in. At 12:30 he
    climbs back on. The same for the beam forklift.
- `fixes044` checks the chairs (three, then six with the second table's box on its aisle side only, then eight with a
  fitter and a supervisor and none for a clerk), the 26-place room (room for a body all the way to every place and the
  desk), and Level 4's forklift parking for lunch and the driver back on at 12:30.

Build 0.41d (the user: the low-loader set the new Level 4 forklift down by the forklift yard's corner and it drove
"through the fence"; `tools/fixes045.mjs`, pictures `tools/fork_gate_shots.mjs`):

- **The fence it went through was a ghost.** `bakeStatic()` merges every still mesh into `static_batch` meshes at load.
  `openGap()` then hid the panels across the yard's road gate, but their triangles stayed in the batch, so the player
  saw a whole fence and the forklift drove through it. The same at Level 8's back gate and yard gate, and for every
  felled tree.
  - The bake now keeps a registry (`BAKED`): each root remembers which vertex range of which batch is its own and where
    it stood. `unbake(root)` collapses those vertices and gives the meshes back to the scene. `bakeWatch()` (every
    0.7 s with the mess check) unbakes anything hidden, moved, taken off the scene or under a hidden parent.
    `bakeGhosts()` lists any left; the tests call it.
  - `openGap()` unbakes a fence before measuring it (a baked root's box was empty, so no panel was ever found) and
    clears the weeds, grass and nettles standing in the new gateway.
  - Lint, `solid_audit` and the old screenshots run with `__ivNoBake`, so they could not see it. `fixes045` runs baked,
    as players have it, and counts the triangles actually drawn in each gateway.
- **The delivery itself.** The low-loader now stops with the foot of its ramps 4.7 m past the road gate's middle
  (`forkLowLoader`). The forklift rolls off forwards onto the road, turns on the spot to face the gate, drives in square
  through the middle of the gateway and parks in its bay. It turns before it moves (never sideways through a post), and
  it waits and toots for anybody in its way; after 3 s a crewman steps aside.
- The gas-bottle cage stood in the road gate's mouth; it is now along the yard's west fence at (-25.45, 9.7).
- Found by the regression: at Level 5 Gus's farewell (16:38) took the crew out of the pay line half paid. The farewell
  now lets the line at the hatch finish (`payQueueBusy()`), to 16:42 at the latest so it is over by the whistle;
  anybody still unpaid gets his packet at the gate. `level5` checks the wages paid (`S.l5.wagesPaid`), not the cash
  (a sale during the pay run had made it fail).
- Found by the regression: the works wicket (Level 5 on) was cut beside a pavement bush, solid since 0.41, that reached
  0.3 m across its mouth and the zebra's landing; the morning crew's waiting places were inside it and the crowd pushed
  a man into the gap between it and the fence (`fixes039`). `openGap`'s clearing is now `clearMouth(x0, x1, z)`, used for
  the wicket too; a cleared bush gives up its box at once (`solidProps()`).
- The timber trolley loads a plank from the count even when the drawn stack is short (a test set `S.store` straight and
  the release then threw on an empty place: `fixes040`).
- Watch for: one sim run of build 0.41c stalled at Levels 2-3 with the owner's car trip stuck in its `wait` phase and the
  lorry held at `arrive` (each waiting on the other at the gate); the regression's full sim once left Level 6 at $13.6K.
  Neither came back in five runs of 0.41d (Levels 1-3 three times, 1-6, and 1-8: all eight levels on target). The sim's debug line (`SIMDBG=1`) now
  shows the trip phase (`tp`), the car (`car`) and the gate holder (`gh`), so a repeat says which side holds the gate.

Build 0.41e (the 7 Dec watchdog, `watchdog/reports/2026-12-07/`, run on 0.41d; test `tools/fixes046.mjs <url> l1|l4|l5|l8`):

- **The morning queue stood in a bush** (inWall 4 → 55, nearly all of it this). The places to wait on the pavement ran
  at a fixed spacing from the gateway, and the bush at (9.6, 13.4), solid since 0.41, was on two of them. `kerbQueue()`
  skips any place with something solid in it for the next one along, and `kerbWalk()` takes the walk along the pavement
  round each thing in the way in turn (two bushes in a row east of the gate; a plot's sale sign at Level 8). Used by
  `gateQueue` and both ways in (`wayIn`).
- **Rusty Pike stuck behind his Level 4 stall at 17:00.** The strip between the stall and the front fence was 0.3 m
  (a body needs 0.54), so he stood squeezed and his way out ran through the stall. The stall now stands 0.45 m further
  into the yard (`P.stall` z 11.25, its ring 10.15) and he comes and goes round its east end (`stallSide`,
  `rustyHome`). Level 4 layout lint unchanged.
- **Gus in the yard when the gates shut** (Levels 5-7). A retired Gus walking out after his farewell, or dropped by, was
  not waited for. `gusOnSite()` holds the gates; a visit ends at the whistle and none starts after 16:00; the 2-minute
  fail-safe sends him off.
- **Ada and Vera walked through dock 2.** Their walk home crossed Ada's corner in a straight line, through the ramp's
  kerbs and the second pipe rack. They walk the walking map now (`goTo`/`walk`, 60 s fail-safe), and the gates wait for
  any neighbour still walking off (`folkLeaving()`: Rusty, Ada, Vera).
- **12:30 froze a phone** (0.5-0.7 s at Levels 7-8). The whole crew leaving the mess each called `nearestVisible`, which
  ran the sight test on far way points before near ones. It sorts by distance and stops at the first in sight: the same
  answer; the 12:30 step fell from 112 ms to 7 ms here (`tools/_probe_lunch.mjs`-style profile).
- **Hard-hat posts appeared on walkers** (`throughWall hat_pipe2`, `hat_saw`): a post going up under somebody pushed
  them out the far side. `hatSpot()` skips places within 0.8 m of anyone and waits if none is clear.
- **The Level 8 forklift drove through the bush at (-14.7, -12.8)** on its way to pad A. `clearLane(route, .85)` clears
  bushes and nettles from a vehicle's lane (grass stays) when the forklift is put on its route.
- `briefFirst` for the forklift was a stale label: it never put crates on an unbriefed lorry (it checks at the ramp and
  at the drop and turns for the warehouse or waits). Its job now reads `cratesWh` when it turns for the warehouse, and
  the watchdog counts the forklift only with its load on the way to the lorry.
- Found by the regression (level5 failed 1 run in 3, on 0.41d too): the line at the wages hatch went by who was called
  first, so a man walking over from the far end of the works held the hatch while those standing at it waited; by the
  farewell (16:42 at the latest) one packet was out. The line goes by arrival now (`c.pay.here`): those standing in it
  in the order they got there, then those still walking over. Anyone left is paid at the gate at 17:00, as before.

Then the 8 Dec watchdog (`watchdog/reports/2026-12-08/`, run on 0.41e before these three) found what the queue fix had
moved, and these went into 0.41e too:

- **The bushes on the front pavement** (1.6 x 1.1 m, solid since 0.41) stood in mid-pavement and left less than a
  body's width. Places to wait past one took their walk round it out onto the road edge (`onRoad` in snow), and a
  retired Gus set down past it walked straight through it to the gate and stood stuck all day. They grow against the
  front fence now, narrow side out, with a metre of pavement clear, and `findPath`'s legs from outside to the main
  gateway go round anything on the pavement (`kerbLeg`, as the queue does).
- **A forklift driver climbing down at 17:00** (Reggie, Levels 5-8, `stuck` every evening) was sent home by the way
  point on the far side of his own parked forklift, which is not in `COL`, and stood pushed against it. A walk's first
  way point must not be across a standing forklift or lorry (`nearestVisible` checks `lorryBlocked` first).
- **Mill 2's hard-hat post** stood in the aisle Ray walked to the coil bay (`throughWall hat_pipe2`). Posts stand at
  least 0.9 m from the walking routes' way points; fixes046 checks this first.

Build 0.41f (found by the 8 Dec regression; test `tools/fixes047.mjs <url> l1|l4|l5|l8`):

- **A customer at the main gate walked 15-18 m for a hatch 4.6 m inside it** (the old build too). The workday test caught
  it only because the saw had already cut his crates by the time he reached the hatch. The open leaves stand at 69 degrees,
  leaning into the gateway, boxed as a staircase of small boxes; the way point nearest the pavement stood in the pocket
  beside the right-hand leaf, and every link out of it ran deep into the yard (to (0.8, 7.6) and back). The way out ran to
  the same point. Three changes to the route search, for every walk in the game:
  - a walk sets off for the best of up to four way points in sight, each counted at its distance, and may arrive by any of
    up to four that can see the goal (`startsFrom`; the A* guess is now the distance to the goal itself);
  - from the first way point that can see the goal it walks straight there, not on to the way point nearest it and back;
  - a way point placed 0.12 m from a box leaves it at that clearance for the first 0.35 m of each link (`HUG`); links were
    tested at 0.18 from their first step, so a point beside a box reached only places whose way ran straight off it.
  The customer now walks 6 m in and 6 m out through the middle of the gateway. Over every pair of work spots (probe
  `tools/_probe_paths.mjs`, not committed): detours of 3 m or more cut by 37% (Level 1), 30% (4), 22% (5) and 27% (8),
  Level 5's 312 unreachable pairs all reachable, no leg through a wall. The 12:30 step is no slower.
- **One sight test through the route search.** Found by the regression on the first 0.41f (fixes037): Bolt running to
  welcome the owner home went to and fro beside a lamp post at Level 4 and never reached him. Each new plan (every 0.4 s)
  picked its start among the way points in sight at 0.12 m, but the smoothing that skips a way point behind the walker
  tested the next one at 0.15 m, and the post stood 0.13 m from that line, so every plan sent him back to the point he had
  just passed. The start and far-end smoothing and findPath's first test (the goal in plain sight) all use 0.12 m now, as
  the way points at either end always have. Bolt reaches the owner in 4.4 s.
- `fixes047` checks the gate customer's way in and out (Levels 1, 4, 5, 8), that no planned walk between the work spots
  crosses a wall, and walks a sample of routes asking the way again every 0.8 m: each must arrive within 1.3 times the
  distance first planned. That check fails on the build before the smoothing fix, at Bolt's lamp post.
- `workday`'s "the saw starts for the customer at the gate" counts the crates cut while he walks in (the saw starts as he
  is seen coming, by design).
- Two test races found by the full regression on 0.41f, both in the tests, not the game (each passes on the build before
  0.41f too):
  - `level6`'s automatic changeover check read any power cut in progress: a natural cut that began in the 3 s before it
    made the changeover look slow. It clears existing cuts first and prints what it found (`cut0:`).
  - `fixes029` rang its "office hours" call while the knock-off evening still ran; a game frame between test steps rightly
    hung up on it (seen once under load). It now lets the evening finish and rings at 16:20 the next day. Its 16:40 check
    passed only because the run helper had already answered the call; it now rings a fresh call at 16:41 and steps the
    game directly.

Build 0.41g (found by the watchdog run on 0.41f, `watchdog/reports/2026-12-08b/`; test `tools/fixes048.mjs <url> l6|l8`):

- **Joe and the beam forklift waited on each other at the cooling bed** (Level 8, all three weathers; it slowed the wet
  run's Level 8 to 68 minutes). A forklift that has stood 0.6 s is an obstacle for the way search (`FORK_STILL`), but it
  was its square box: turned at an angle the box was far larger than the forklift, so a man pushed off its body was still
  "inside" it, and every leg from inside counted as free, the one straight through the forklift too. A leg may also end
  inside (its driver climbing on), so way points inside it were still offered, and 0.41f's choice of four starting points
  made that likelier. Joe was sent to a point in the forklift, pushed off its body every frame, and the forklift stood
  waiting for him in its lane. Now the standing forklift is its own turned outline, 0.22 m round (a walker is pushed off
  to 0.27), for legs and for way points (`inForkFoot`, `segHitsFork`, `navOk`). On the build before, three 20-minute
  Level 8 runs gave Joe 3 stops; after, none. While the forklift stands in the lane north of the bed, the way out of
  that corner is round the bed, which is right: the buildings close it to the north-east.
- **The car backing in and two crew through the works wicket waited on each other all morning** (Level 7, wet). The
  car's give-way (`carGiveWay`) asks people in its line to step aside; for the man beside its back corner the step back
  through the wicket was blocked (by its post, at 0.15 m), so he was sent across the car's line, a step walkers may not
  take while it backs in. The car's step-aside now keeps to the walker's own side and tries 1.3 m and 0.9 m (0.1 m
  clearance) before giving up; forklifts keep the old rule. Staged, the car parks in 4-7 s and both are at work in about
  20 s, never on the road (the build before: both stood 90 s).
- Wilf's 20 s at lunch beside the dock ramp in the Level 5 snow run was the same standing-forklift way point.

Build 0.41h (found by the watchdog run on 0.41g, `watchdog/reports/2026-12-08c/`; test `tools/fixes049.mjs <url>`):

- **Vera stood in front of her sale board for two levels, and the lorry waited on her every day** (Level 2, snow; Levels
  2 and 3 never finished: 0 of 100 pipes, 0 of 50 tools, and the money short at Level 4 made it 58 minutes). The board's
  box runs 2 cm from her walking line (z 13.78-13.88 against 13.9). From in front of it nothing is in sight at the 0.12 m
  test (the pavement has no way points; the yard's are behind the front fence), so a re-asked way fell back on the
  nearest way point unseen, behind the fence: she walked into the board and stayed. The lorry stops for anybody within
  1.45 m of its line, which takes in the edge of the pavement. Now a walk from such a spot to somewhere else in front of
  the front fence goes along the pavement, round whatever stands on it (`findPath`, `kerbLeg`). Staged from eight spots
  in front of the board: the build before froze her at five to eight of them (and the lorry behind her waited the full
  90 s in snow); now she is at the gateway in 6-7 s from each, and the lorry docks. What first pushed her back in front
  of the board was not found (a staged sweep of lorry timings never did it); the fix does not depend on it.
- The watchdog's `stuck` lines now say when a vehicle holds the walker (and whether it is the car's kerb rule) or he is
  pausing after a step-aside, and an `afterHours` call says its dock, minute and source. Two lines from the 0.41g run
  stay unexplained: Wilf 20 s at the far kerb on his way to dock 2 (Level 7, mixed; one pause, not a deadlock) and one
  call at 16:59 (Level 6, snow; every call source checks office hours, and a staged afternoon gave none after 16:40).
- The snow Level 7 at 77 minutes was Hollis Reed's three-in-a-row broken by late snow lorries, not a regression: Level 7
  alone in snow took 60 minutes on 0.41f and 58 on 0.41g. A cold start at Level 7 (`watchdog/run.sh 7 7`) flags Ada and
  Vera at the shop plot after the shut: the skip never buys that plot, which Level 5's second mill needs in play.

Checked on 0.41h (`watchdog/reports/2026-12-08d/`, then a second run with a trap on every late call and lorry): snow went
from 33 flags to 1, every level on pace but Level 1 in the wet (40 minutes, known). The full regression passed except
`sim` (Level 4 at 31 minutes in the chained run, one under the band; ~40 chained runs on disk range 35-43, 0.41g's
watchdog had 32 and 58, and Level 4 alone took 46, 48 and 49: a fast run, the forklift line done at minute 27) and
`fixes049`, whose staging line a comment had swallowed (fixed, passes).

- The "calls at 16:59" seen at Levels 7-8 are the bot taking cards off the order board in the last moment of the day
  (`takeCard` has no office-hours check, and accepts at once). That is tomorrow's work booked, nothing more: neither
  lorry sets off while the yard is closing (`!closingTime()`), and the order clock holds through the closing. Left as
  is. The one at Level 6 (no board there) did not come back in three replays of Levels 5-6 or in the trapped full run.

Build 0.41i (from the 8 Dec runs on 0.41h; test `tools/fixes050.mjs <url> l2|l4`):

- **The owner walked through a mess table at 07:00** (Level 4, snow). Up off the office couch he is sent a step into the
  room, 1.2 m straight on: once the crew is big enough for the mess room's fourth table, that step ended inside it and
  he was pushed through. The step now goes to the first of a few spots round the couch that is clear (`nightMorning`).
  The build before sends him into the table every such morning.
- **The gates shut on Abel in his field** (Level 2, snow, twice). At the whistle he walks home across his field to his
  own gate; the shut waited for the neighbours walking off (Rusty, Ada, Vera) but not for him, and with the owner on the
  office couch (no drive home) it came 2-3 s before he was in. He counts now (`folkLeaving`), and the 120 s fail-safe
  sends him home with the others.
- **A 0.4 s step on Level 4 mornings** (every weather). The crew clocking in ask their way from the pavement, where no
  way point is in sight, and every way point's sight line was tested three times over (`nearestVisible`'s three passes)
  against every box in the yard at each sample (`segBlocked`). Now one pass, and only the boxes a segment's extent can
  touch: the same answers (20,000 random segments each at Levels 2 and 4, against the old test), the 07:00 step 40-70 ms
  where it was 120-165 ms in the same staging, and the way search faster everywhere.
- The watchdog's `inForklift` line now names what the person is pressed against (Bert inside the outline at Level 7's
  warehouse front, once in nine weather runs: the forklift's push and a box's push meeting in a gap too narrow for him).
- Left: two crew 20 s side by side at Level 7's coil drop (once; two walkers started on one spot separate and arrive in
  a staged test); a cold start at Level 5 makes Level 6 take 73-85 minutes (its "900 crates shipped in all" counts from
  Level 1).
- Full regression on 0.41i: every script passes. `workday` failed twice ("the day book opens once the yard is empty")
  and 0.41f failed it the same way beside it: with other browsers drawing on the machine the game ran at under one
  frame a second, and the test's 150 s of real time was 18 s of the closing. Alone it passes (49 checks). The check
  now waits on the game's own clock after the whistle (the gates shut by 120 s, the book 2.2 s later), so a busy
  machine no longer fails it.

## Done in build 0.38 (the user's L4/L5 play; tests `fixes038.mjs` (L4), `fixes038b.mjs` (L5))
- **One office (the user's choice):**
  - No office block across Mill Road (`buildOfficeBlock` is no longer called).
  - On Level 5's first morning Big Tom's crew builds an upper floor on the works office (`startWingBuild` / `finishWing`,
    40 s, scaffolding, `S.l5.wing` 0/1/2). The floor is `buildOfficeWing` / `WING`: brick on the office walls, through
    the roof, windows, a parapet, the "OFFICES" sign; the chimney rises through it.
  - Priya works up there. When the owner is at his desk she is down beside it (`P.priya`), and the accounts are paid at
    the desk.
  - Eldon calls at the works office. The Level 7 clock tower now stands on the new floor's roof.
  - Old saves at L5+ get the floor straight away.
- **Forklift ramp** (L4): a steel yard ramp on the same footprint: diamond-plate deck and cleats, yellow stringers, a
  handrail, braced legs, lip and toe plates with chevrons. The L4 start toast says Big Tom built it.
- **Forklifts at the whistle:**
  - `forkTask` gives no new job; an empty forklift turns for its bay.
  - Parked, the driver climbs down and goes home: the staff dispatch now runs `closingStep` for an unseated forklift
    driver (it never did).
  - The same for the beam forklift (`fork8`).
- **Ice-cream van** (L4 heat day):
  - It drives in, parks on the far verge, and the camera's bounds reach it while it is there.
  - The owner pays at the ring inside the gate. The van man (`M.iceMan`, traffic yields to him) crosses on the zebra
    with a tray, and the crew and owner get a cornet on the right forearm (`handCornets`).
  - He walks back and the van drives off. The van has a sign, an awning and a counter.
- **L5 frontage:**
  - The plot is concrete hardstanding with kerbs (shovelled like the yard: `userData.frontagePad`).
  - The second mill is bolted to a concrete base with a yellow keep-clear line (raised 0.16 m).
  - Gate leaves hang in the frontage wicket and the lorry gate and open and shut with the main gate (`M.gateLeaves`,
    `M.frontShut` bars).
  - The works wicket in the main front fence (`WW`, `frontFenceW` rebuilt) faces the plot's wicket across a second
    zebra (`buildWorksCrossing`, `XC2`). There is a NAVOUT gap, and walkers have a walkway down the east side of the
    car spot (`NAVOUT[0]` now starts at x 15). Vehicles yield on it (`roadYield`).
  - Coil runs to the second mill go that way.
- **Supervisor and the frontage:**
  - Workers by the second mill count as hers.
  - Every fifth round she looks over the frontage (`MILL2_WATCH`).
  - When the mill runs short (`mill2Short`) she sends the nearest free loader or helper (`coilRunner`, `forceTask` =
    `coils2`). With the coil bay empty she tells the owner to order steel, once a day.
- **Async compile on level-up removed:** `renderer.compileAsync` threw on objects removed while it polled (the sim's
  page error). The level-up compile is now the plain synchronous one, behind the card.
- **Test fixes:**
  - `level5` waits for the new floor at the end (waiting early let a 40-crate order in and broke the pair check).
  - `layout_lint` no longer lists `officeDoor`.
  - The office-door checks became desk checks.
  - `fixes020` (the car trip and the gate customer), whose four failures were the test lagging the game, not game bugs:
    - Vera's card (0.29) paused it, so the customer was never served and stood in the gateway, holding the car. The test
      now marks Vera met.
    - Its car and gate checks now follow the 0.33 evening: the visit returns and parks, the owner drives home, then the
      gates shut, and he drives in again in the morning.
    - It also exits 1 on a failure now; it always exited 0 before.

## Done in build 0.37 (the fence holds; Bolt's body and habits; tests `fixes037.mjs`, `dog_shots.mjs`)
**The bug:** at L4, Ivan (the supervisor) walked through the front fence onto the road to take a new order from the owner,
who was out in the car. There were three faults behind it:
- **Who gives the order:** the crew walked to the owner wherever he was. While the car drives, the hidden owner rides
  with it on the road.
  - Now `ownerOnSite()` (visible, no trip, inside `siteBounds`) gates every walk to the owner: the supervisor's meet,
    `updateFollow`, and new hires led to a post.
  - With the owner away, `orderFrom()` gives Gus, who took the call at the phone ("Phone call: ..." / "Thanks, Gus").
    With neither, the supervisor waits in the yard.
- **The path finder:** a target no way point could see (the road has none) got a straight last leg from the nearest
  point, through the fence. Now that target gives a `cut` path to the nearest reachable point; `walk()` waits there and
  asks again.
- **Walking:** `walk()` never checked walls. Now a step into a wall or fence from outside one is refused (`wallAt`,
  counted in `S.wallStops`). Vehicles, the trolley spaces, the tarp and the pallet stack are not walls (`WALK_THRU`).

**Bolt** (`boltAnim`, rewritten):
- **Gaits** (walk / trot / gallop with hysteresis, `GAITS`) set the stride, duty factor and leg phase offsets; the leg
  swing is timed to ground speed, so a planted paw slides under 30%. Gait changes blend over 0.25 s.
- **Leg roots** ride with the body's height and pitch, so lying down puts the legs on the ground (they used to stick out
  at hip height).
- **Body:**
  - pitches with acceleration and banks into turns
  - bobs twice a stride at the trot and rocks at the gallop
  - breathes while sitting or lying
- **Head** is steadied against the rock and turns to `boltLook()`: the owner when stopped, a lorry he barks at, a
  passer-by; it scans on the night round and gives a curious tilt now and then.
- **Ears** prick when alert, bounce with the trot and lay back at the gallop.
- **Tail and habits:** the tail wags by `bolt.mood`, streams out at the gallop and lifts when alert; sitting, he
  scratches and yawns now and then.
- **Welcome:** the owner back from a drive or the morning arrival (`boltGreet`): he runs to him, barks once and is up on
  his hind legs about 2 s.
- **Space:** `boltSpace` keeps him a body's width from the crew, visitors and owner.

**Tracks in the snow** (`TRACKS`, one 200-instance mesh, built in the warm-up): the owner's boots on each footfall and
Bolt's paws on each strike. Prints shrink away over a minute, never appear under a roof or in a shovelled yard, and go
when the snow does.

## Done in build 0.36 (Bolt follows in real time; test `fixes036.mjs`)
The user saw Bolt walk on to wherever the owner had turned round before coming back: he replayed the whole trail.
- **The trail is the way the owner ended up going (`boltTrail`).** When the owner comes back within 0.45 m of a point
  he walked earlier (there and back, or a loop), everything after that point is wiped.
- **Short cuts (`boltFollow`):** a footprint that is a short clear straight run from Bolt, but much further along the
  trail (more than 2.2x plus 1.2 m), becomes his next point. A normal corner never qualifies, so he still goes round
  corners on the owner's own line (0.10 m off it in `fixes029`).
- **Pace:**
  - His path is the next ~2 m of footprints, so he only eases up when he is really arriving. Before, he braked towards
    each 30 cm footprint and lagged 3-4 m behind.
  - His speed is at least the owner's walking speed (from the owner's smoothed velocity).
  - Result: about 1.5 m behind at walking pace, with no stop-start.
- **Tests:** `fixes029`'s line check is now measured only while the owner walks; once the owner stands still, Bolt's
  sniff-about is allowed.

## Done in build 0.35 (grandad's car; the walkers' shudder; tests `fixes035.mjs`, `car_shots.mjs`)
- **The shudder:** 0.34's last quality step drew the shadow map every other frame on a slow phone. Every walker's
  shadow then lagged a step on alternate frames, so people seemed to shake back and forth. It is removed; shadows are
  drawn every frame again.
- **Grandad's car** is now built in three.js (`buildCar`); Blender isn't in the cloud box, and `env_car` in models.js is
  no longer used. It is an original 1970s four-door saloon, left-hand drive (the owner gets in on the -z side):
  - **Body:** burgundy clear-coat paint and a cream vinyl roof. The glasshouse leans in, with flush pillars and a broad
    C pillar.
  - **Chrome:** wrap-round bumpers with overriders, a grille, four round headlamps, swage, sill and waist strips, arch
    lips, a small wing mirror on each wing, domed hubcaps.
  - **Plates and interior:** old black-and-silver plates "VLY 921". Inside: seats, a wood dash, the wheel on the left,
    grandad's flat cap on the parcel shelf.
  - **Reflections:** chrome, glass and paint reflect a small sky-over-yard cube map (`carEnv`); there is no scene
    environment.
  - **Draw cost:** merged by material to about 45 meshes. The beam meshes have empty bounding boxes so they never
    count in the collider (the car's footprint is 4.1 x 1.7 m).
  - **Motion (`updateCarFx`, from the car's actual movement):**
    - wheels roll; the fronts steer on the bicycle model
    - the nose dips braking and lifts pulling away, and the body leans in bends
    - the driver's door opens and shuts as the owner gets in or out (`carDoorBusy` holds the 'wait' phase), with a
      dark doorway showing when it is open
    - the owner sits at the wheel while the car is out
    - lamps: head (with additive beams, shown by `updateHeadlights`), tail, brake, reverse, indicators
    - wipers run in rain or snow; the exhaust puffs, white when it's cold
    - a petrol engine voice (`car` in SOUNDS)
  - **Signwriting:** the boards are on the rear doors, 1.0 x 0.22.

## Done in build 0.34 (sound and smoothness; test `fixes034.mjs`)
The user reset and played from Level 1 and found the sound out of step and the play not smooth. A profile showed the
JS was cheap and the stalls were shaders compiled mid-play.
- **Shaders compiled during loading** (`warmShaders`): the particle pool is filled, the snow patch goes on every
  material from the start, then `renderer.compile` (three r170 walks hidden objects too). It runs again after each
  level-up (`compileAsync` there). New meshes (crew hired, machines built) take the snow patch within 4 s whatever the
  weather (`updateSnow`), so the first snowfall never recompiles. L2 profile: 18 -> 20 programs during play before,
  now all built at load with none added in play.
- **No lights switched in mid-play.** The milestone photo flash is a CSS screen wash (`screenFlash`). The furnace
  light is created in `buildLevel8`, before the warm-up.
- **Snow mask:** the roof loop in the snow shader only runs where snow would show (`k > 0`).
- ~~Shadow fallback (half-rate shadows)~~: removed in 0.35, it made walkers shudder.
- **Audio:**
  - Noise bursts are cut from the one shared noise buffer (no per-sound allocation).
  - Voices silent for 4 s on the audio clock are stopped and rebuilt when heard again (`NO_VOICE` ticks them while
    stopped). This also covers a story card left open.
  - The master bus ends in a limiter (no clipping crackle).
  - Any first tap wakes the audio, not just the joystick.
  - `sfxAt` checks `audioAllowed` first.
- **New running sounds:** the second saw and second mill, dock 2's lorry (`lorryTick` takes a mesh), both forklifts
  and the shunting loco (`vehTick`), and the furnace roar.
- **In step:**
  - Footsteps land on the walk clip's foot-plants (`FOOT_AT` = .42/.91, measured on the rig as the body's lowest
    points), two a cycle.
  - The saw's cutting note and its bite follow the blade in the plank (`CUT_AT`); the old bite played as the crate
    rolled out.
  - On a route (out of the car, the night round) the owner's legs now walk at his real pace; before, he glided in
    the idle or inspect pose.

## Fix after 0.33: the phone copy stuck at 29% on loading
- `three.js` was loaded under a fixed name while `game.js` was version-stamped: Chrome on the phone kept its cached
  three.js, and the new game.js (which uses THREE.Vector4, CapsuleGeometry, TorusGeometry) failed to link, so the
  loading bar stopped where its creep ends (29%). `tools/package.mjs` now imports `three.js?v=<hash of its contents>`
  in both bundles, so a new engine file is always fetched.

## Done in build 0.33 (the user's phone play, Levels 1-5; tests `reach.mjs`, `fixes033.mjs`, `night.mjs`)
- Bought land in view: the camera's limits come from `siteBounds()` (Ada's corner plot across Mill Road was walkable
  but off camera). `tools/reach.mjs` checks every ring, pad, plot sign, person and build zone at Levels 1-8 is inside
  the bounds and reachable on foot; it moved the L7 clock pad inside and extends the bounds when the beam store is
  built at zone C (and the camera while the zones are being chosen).
- Snow under roofs: `findRoofs()` collects roofs from the scene (elevated slabs whose up-facing area fills their
  footprint: no cables, merged fittings, trees or vehicles); cutaway models declare theirs (`userData.roof`, the
  warehouse). The snow shader leaves anything under a roof, below its eave, clear.
- Office at phone width: staff cards, upgrade rows, section headers and value tables use named grid slots; long
  statuses go under the title; the Needs-you card is full on Orders and one line elsewhere; nine tabs make two rows.
- Trolley bay: each space has its own collider (`syncCartCols`) only while a trolley stands in it; the counter-bell
  pad stands at the counter.
- Bolt: momentum and turning limits, stuck recovery (re-plan, then a step aside into open ground, `boltFree`),
  body-width clearance on his footprint line; beside an idle owner he sits, sniffs round and lies down.
- The evening (`nightRoutine`): after the whistle nobody picks up new work (the owner too), a docked lorry switches
  off and stays at the dock, loading resumes at 07:00; the owner parks a trolley, then drives home in grandad's car
  (a `trip` of kind 'night') or sleeps on the office couch on a bad night (heavy snow, a storm, no car); the gates shut
  once the owner is off; Bolt walks a round of the yard all night (`boltPatrol`); in the morning the owner drives in
  and parks or comes out of the office (`nightMorning`); a save opened mid-night is restored (`restoreNight`).
- A car waiting at its spot to set off no longer makes an arriving lorry stop for it (they waited on each other).

## Done in build 0.32 (`tools/fixes032.mjs`)
- The phone copy never paused in the background: `tools/package.mjs` copied the Playables bundle (built with
  `__PLAYABLES__` true, which strips the Page Visibility code) to `dist/phone`. The phone copy now gets its own
  game.js built with `__PLAYABLES__` false, and the build fails if the phone copy lacks the pause or the Playables
  bundle contains the Page Visibility API. In another app or with the screen off (`pageHidden`) the frame loop stands
  still, the clock does not count the time away, and `audioAllowed()` is false so no sound effect can wake the
  suspended audio (they used to resume it).
- The guide arrow and its pulsing ring hide while the owner stands on the spot doing the job (`guideHere`, within
  0.6 m; they come back past 0.95 m, so the ring's edge does not flicker).

## Done in build 0.31 (from the user's phone screenshots)
- Messages (toasts) stack top left directly under the objective banner (`placeToasts`), sized to stay clear of the
  cards down the right (the incoming call, the order slips) and above the round phone button; never mid-screen.
- The incoming-call slip was see-through (a later rule's `background-image:none` wiped its gradient): now a solid
  paper slip with a shadow.
- The lorry drive's gravel now runs from pillar to pillar of the widened two-dock gateway (the right pillar stood
  on grass).

## Done in build 0.30 (the user's call: no work while the game is closed)
- Removed the "While you were away" envelope (offline overtime pay) completely: `awayEnvelope`, its card, the
  "Long nights" owner skill (it only lengthened the envelope; points already spent are refunded on load) and the
  planned Level 10 "Offline earnings cap" upgrade. A save with an envelope still queued simply drops it. Do not add
  offline earnings back: the works does nothing while the game is closed. The login calendar stays.

## Done in build 0.29 (from the user's phone play at Level 2; `tools/fixes029.mjs` checks every item)
- Office hours for the phone (`officeHours`): calls ring 07:00-16:40 only; not after the knocking-off whistle, not in
  the last twenty minutes (no lorry could come), not during Gus's farewell. A caller still on the line then hangs up
  and rings back in the morning. Dock 2's line follows the same rule.
- Vera Lind no longer stands at the roadside all Level 2 waiting to be found (`updateVeraVisit`): she walks up the
  verge, pins up her land board left of the gate (Bible 2.1), comes in through the gate to the owner wherever they
  are, introduces herself (land opens at Level 3), and walks back out. Her board stays by the road.
- Abel Thorne now leans on his side of the back fence (`P.abelL2`): before, his "!" badge could never be reached.
- Trolleys: the bay's four spaces are shared (`slotFree`, `parkSlotNear`, `cartBack`/`cartArrive`): the owner and the
  loaders park a trolley in any empty space, not only the one it came from.
- Bolt: a new model (capsule body, white chest and socks, darker saddle, muzzle and nose, one ear up and one flopped,
  red collar, two-part legs, a curled white-tipped tail, panting tongue). He follows the owner's own footsteps
  (`boltTrail`/`boltFollow`: a trail of points 30 cm apart; round obstacles by the path finder when the line is
  blocked). His place: a kennel by Old Faithful (`KENNEL`, name board, tartan blanket, water bowl, collider), where
  he naps. The story: at Thursday lunch a thin stray comes along the kerb and sits in the open gateway (`STRAY_AT`;
  he ducks inside by the west post while a vehicle comes through); the owner goes to the ring just inside the gate
  (`STRAY_RING`), the card "A stray at the gate", half a sandwich on the ground, he eats, he is Bolt, and Gus builds
  the kennel.
- Machine tags: "Stopped: no operator" reads Idle (it said Broken); a full warehouse reads Blocked. The coil-bay
  label shows aisle overflow as "6/6 +4 in the aisle".

## Done in build 0.28 (second Bible v2.0 audit: the pacing simulator, Bible 23 / QA-04)
- `tools/sim.mjs <url> <out> [from] [to]` plays each level with an average bot and times its charter against the
  Bible's minutes (±20%). The bot plays like a player: phone calls (bulk on alternate calls when the stock allows), gate
  customers served from stock, the plank feed at Levels 1-2, supplies by the biggest lot that fits (steel first when
  the bay runs low), spare parts, service-book bookings, upgrades (power first when short; the raw store at L8),
  training, hiring to the caps, each level's own actions. `SIMDBG=1` prints a state line per game minute.
  Run one level alone with `from = to` (earlier levels are skipped with their leftovers: lanes, Mk II, mains, licence,
  a full stock room) or the whole chain with 1 8. Two sims can share the machine on ports 8765 and 8766.
- Real game bugs the simulator found and fixed:
  - Buying Tool press speed, Sturdier parts, Warehouse racking or the Spare-parts shelf threw (no spark position).
  - The trolley claim (`trolleyBy`) was only released at the end of a restock trip: lunch, knock-off, pay day or
    training left it held for good and the crate machine starved with a full stock room (`trolleyWatch`).
  - Goods-in could never drain once returned planks filled the stock room, and the one delivery slot blocked steel for
    the rest of the game (a softlock at L7): after a minute the last goods are stacked in the aisle; the wrong-timber
    re-delivery waits for room.
  - Level 8's clean day compared the train day with the next morning (knock-off runs after the roll-over): it could
    never count. Level 2's orders leaned to pipes only until 20 were shipped, not the charter's 100.
  - Knock-off could hold the day for ever: the crew walking out round a lorry coming in through the gateway waited on
    each other ("never shut on somebody walking out" had no limit). After a minute they leave by the wicket door; after
    two the gates shut whatever is still moving. The simulator stops with FROZEN if the clock ever stands for 2 minutes.
- Economy tuning (Bible VERIFY values, set by the simulator; each one is commented where it lives):
  - Order sizes grow with the works (`econ().qty` 1.25, 2.2, 2.6 at L3-5, held at 2.6 after: timber and steel come one
    supplier lorry at a time); steel goods (pipes, tools) grow half as fast as crates. Level 2 pipe orders 4-12.
  - Prices: Act I unchanged (1.1 a level); Act II pays industrial prices, 3.0 / 3.0 / 4.5 at Levels 6 / 7 / 8.
  - Goals changed from the Bible: L3 $35,000 (Bible $24,000 VERIFY; $30,000 until build 0.39), L4 forklift 100 crates (200; 120 until the forklift knocked off at the whistle), L6 900 crates shipped in
    all (2,000). Services are due after 80 cycles (crate machines) or 60 (Bible "about 200, VERIFY"); the L6 inspector
    fails a machine at twice its interval.
  - From Level 4 the forklift brings warehouse crates to the lorry by the pallet (loaders no longer carry them).
- Measured (two full L1-8 chains, game minutes against the Bible's targets): see the latest run in the commit message.
  The Bible asks for a median and 10th-90th percentile over many seeded runs (23.3) and the efficient, inefficient and
  exploit bots (23.1): only the average bot exists so far.
- Also: wiper blades on the lorries' windscreens in rain and snow, chains on the tyres once bought and the snow lies;
  canonical state words on the machine tags; the office's Plant tab.

## Done in build 0.27 (Bible v2.0 gap audit for Levels 1-8: plans/gap_audit_v2.md)
- A line-by-line audit of the whole Bible against the code found 62 gaps, most of them in the cross-cutting chapters
  (2 cast, 3 time, 5 orders, 12 people, 13 machines, 14 land, 15 rail and rivals, 16 managing, 17 weather, 18 economy,
  19 feel, 20 UI). The list, with what was done, is plans/gap_audit_v2.md; tools/gaps.mjs checks the main ones.
- Read that file before starting Act III so the same chapters are covered for Levels 9-12.

## Done in build 0.26 (Level 8: Steel Works, Bible v2.0, plans/level8_plan.png) — Act II complete
- Opens Monday 7 April 1975 (5 days). Charter (`CHARTER8`): $1.5M earned, the furnace lit, 150 beams shipped, 4 trains
  unloaded, a foreman, a full day with no stockout and no overflow (`cleanDays`, counted at the whistle by `l8DayEnd`),
  the plot next door, reputation 76%. `MAX_LEVEL` is 8: Level 9 says "next build".
- `buildLevel8()`: the siding (`SIDING_Z` -21.9, from the main line's turnout at x -52..-46 to a buffer at x 2: moved from
  the plan's x 6, which ran into the North field fence); raw-store bays beside the siding (`BAYS`, limits painted on their
  back walls, `rawCap` 40 t, +20 per Bigger raw store; moved up to the siding so wagons can tip into them); the furnace
  house (`FURN`, stack, door south onto the cooling bed `BED`); a belt conveyor from the bays into it; the fenced 11 kV
  plinth (`PLINTH`, transformer shown once the heavy-duty supply is live); gates opened in the back fence west of the
  workshop (`BACK_GATE`) and in the forklift yard's north fence (`FORK_GATE`) with `openGap()`; trees in the way felled.
- The train (`rail`, `buildTrain`, `updateTrain`, `TIMETABLE`): No. 7 "Valley Belle" pushes 4 wagons (5 with the
  Siding extension) in; the owner signs at `SIGN_RING` (by the bays); each wagon is shunted over its bay and tipped; a
  wagon a full bay cannot take goes back part-full (overflow). Raw is billed per train (market $55/t, Dolores's contract
  $44/t); the spot price ($82/t, `buyRaw`, Machines tab) is always on offer. Beams in the store and on the bed leave on
  the empty wagons (`BEAM_PRICE`, shipped count).
- The furnace (`updateFurnace`): needs the heavy-duty supply pad ($25,000, +40 kW on the mains) and "Light the furnace"
  ($2,000), two operators (`st.mach = 'furnace'`, `FURN_OPS`, operator cap +2), raw in the bays, room on the cooling bed
  (12). A beam every 12 s (Furnace heat +20% a step); beams glow and grey; smoke from the stack, steam off the roof in rain.
  The second letter is found when it is lit.
- The beam store: Thursday the three build zones are marked (`PADS8`: A behind the back fence by the bays, B in the
  forklift yard, C west of the furnace house: moved from the North field, which the beam forklift cannot reach);
  $15,000, Big Tom builds it; the forklift cap becomes 2 and the second driver runs the beam forklift (`fork8`,
  `fork8Driver`, `fork8Route`) from the bed to the store.
- Joe Brennan, foreman (role `foreman`, Wednesday): fills empty posts, books every due service, patrols; Gus hands him
  the whistle. Hurry the clock: hold the HUD clock with a foreman and nothing needing the owner (`hurryOk`): x2.
- Victor Krane bids for the old dairy plot (`DAIRY`) on Thursday: five minutes to buy at `DAIRY_PAD` ($150,000), else he
  has it for five minutes and it returns at 20% more. Friday: the train is 150 min late unless the spot price is paid;
  Dolores Marsh offers her fixed-price contract. Bus shelter $30,000 at the gate. Weather: Wednesday's downpour.
- Tests: `tools/level8.mjs`, `tools/layout_lint.mjs <url> l8`.

## Done in build 0.25 (Level 7: Major Manufacturer, Bible v2.0, plans/level7_plan.png)
- Opens Monday 7 October 1974 (5 days). Charter (`CHARTER7`): $600K earned, 12 orders off the board, Hollis Reed a
  regular, two supervisor zones (`zonesLive`), 15 on time, the siding approved, reputation 74%.
- The order board (`S.l7.board`, `makeCard`, `refillBoard`, `takeCard`, `boardHtml`, `buildBoard`, `boardTex`): from
  Level 7 the phone stops ringing for either dock; three cards (four with Bigger order board) on the office block's front
  wall, west of the porch, with their own ring (`BOARD_RING`, opens Orders). Each card: client, goods, dock, pay,
  deadline, estimated profit (materials, wages, power: `cardCost`, says "estimate"), machine hours (`cardHours`, real
  rates incl. tier 2), whether it fits this week (`cardFits`). Taking one snaps it off; a new one is pinned ~4 s later;
  cards unclaimed for 900 s are withdrawn. Dock 2's pipe work and Hollis's wholesale work each keep a place.
  `l7Delivered` (in `signOrder` / `signOrder2`) counts board orders and Hollis's run of on-time orders (3 = regular,
  +20% on his cards). Friday: the big Hollis order. Sales representative upgrade: a fresh contact card every ~480 s.
- People: Hollis Reed (Tuesday, pins his own card), Tommy Pryce (Monday card; one operator a machine, so he starts when an
  operator's post opens, e.g. a promotion: `S.l7.tommyWait`), Cyrus Bell (Thursday).
- Second supervisor zone: supervisors carry their own post (`st.post`; the first still mirrors `S.lv4.post`),
  `zoneCentres()` drives focus, a second ring is drawn; promote up to the level cap; Move post per supervisor.
- Siding survey (`updateSiding`): Thursday from 09:30 Cyrus waits at the North field's back fence (`SURVEY_RING`); with
  the owner there he walks the strip behind it pegging six pegs (`PEGS`, z -22.2, x 6 to -34); the application goes in;
  approval (`siding` 3, +2 rep) the next day at 11:00. The gale (WX `gale`) blows on Thursday.
- Clock tower $12,000 on the office roof (`buildClockTower`, hands show the game time, +0.1 phone interest). Upgrades:
  Bigger order board, Sales representative, Loading lamps (`buildDockLamps`: no fog delay for lorries), Zone reach (+1.5 m).
- Autumn: leaf piles and blowing leaves (`updateLeaves`); Bolt dives into a pile.
- Every story card with a person on it now gets the speech-bubble style (Gus's farewell cards at L5 were plain before).
- Tests: `tools/level7.mjs`, `tools/layout_lint.mjs <url> l7`.

## Done in build 0.24 (Level 6: Industrial Company, Bible v2.0, plans/level6_plan.png)
- Opens Tuesday 16 April 1974 (4 days). Charter (`CHARTER6`): $250K earned, clerk hired, 3 machines tier 2, 5 preventive
  services, the factory inspector passed, weekly accounts paid on time, 2,000 crates shipped in all, reputation 70%.
- June Finch (role `clerk`, `ROLE.clerk`, `updateClerk`): free with Ada's sweetener (`S.perks.freeClerk`). Her kiosk
  (`buildBooth`, `BOOTH`, `P_JUNE`) stands against the office front east of the porch; she crosses the zebra to fetch the
  dock takings (>= $400, or before the whistle), sets off for the wages hatch at 16:24 on Friday and hands out the
  packets (`clerkAtHatch` in `payStep`), and after the whistle pays the weekly accounts (`juneSettle`): short of cash she
  holds them and says so. Every payment goes in her ledger (`ledger()`, `ledgerHtml`, Finance tab). The trophy cabinet
  in her kiosk appears on Friday. The pay queue is five places long now (`PAY_Q`).
- Tier 2 refits (`REFIT`, `orderRefit`, `finishRefit`, `tierK`, `tierBadge`): +25%, one job at a time, Machines tab.
  The crate machine is swapped by the mobile crane (`buildCrane`, `updateCrane`, `craneLift`): the makers' flatbed waits
  in the far lane of Mill Road (`FLAT_AT`), the 6.4 m crane turns in square between the open gate leaves (`CRANE_AT`,
  2.4 m clear) and stops short of the lane canopy; lift 1 sets grandad's machine end-on inside the front fence
  (`CRANE_SET`), lift 2 the new one onto the pad (thud, camera shake), lift 3 grandad's onto the flatbed. Hail stops the
  lift; on the first lift the forecast hail arrives on cue. Grandad's machine ends under a tarpaulin in the yard's
  back-right corner (`TARP`, `M.tarp6`; the plan's spot was inside the warehouse racking). Others: Big Tom's crew in place.
- Service book (`SVC_AT`, `machCycle`, `svcPost`, `svcDone`, FAULTS `svc*`): about 200 cycles (150 for pipes and tools),
  then an amber tag and an oil can (`syncSvcTags`), 3x the fault chance; services are non-blocking fault records (amber
  ring), the mechanic 8 s when booked (`bookService`) or always with the Service schedule upgrade, the owner 16 s by
  hand; one spare part; the machine stands while it is opened up (`l6Run`). Old condition servicing stops for machines.
- Thursday: Mr Hollins, the factory inspector (`INSPECT6`, `updateInspector6`): guards, lanes, the service book (at
  June's window), the wiring; pass +2 rep, fail and he is back next morning.
- Purchases: lightning conductor $5,000 (storm cuts back to normal), works canteen $5,000 across Mill Road (crew +3%
  after 12:30, `CANTEEN`), automatic changeover $4,000 from Thursday (`cutDark`: a mains cut is 20 s dark without it,
  3 s with it). Upgrades: Service schedule $3,000, Clerk's ledger alerts $2,000 (Thursday warning).
- Weather: WX `hail` (pellets that bounce, settle a minute, crew shelter 15 s, clatter), the L6 plan with showers and
  Wednesday's hail; the wireless no longer says "drizzle" twice, nor calls snow a heat wave.
- Tests: `tools/level6.mjs` (26 checks), `tools/layout_lint.mjs <url> l6`.

## Done in build 0.23 (Level 5: Regional Manufacturer, Bible v2.0, plans/level5_plan.png)
- Opens Monday 14 January 1974 (5 days). Charter (`CHARTER5`): $120K earned, mill 2 running, dock 2 used, two orders out
  the same day x5, the first weekly accounts paid, Gus's farewell held, reputation 68%.
- `buildLevel5()`: Ada's corner plot `CORNER` re-fenced with a wicket and a lorry gate; dock 2 (`DK2`, `LDOCK.more`, colliders
  `dock2*`), the white lorry (`truckB`, `ARRIVE2`/`LEAVE2`) loaded by hand from rack 2 (loader task `pipes2`); the office
  block across Mill Road (`buildOfficeBlock`) and the zebra (`buildZebra`, NAVOUT keeps walkers on it; the north beacon
  stands west of the works gate). The pine on the corner (`M.cornerTree`) is felled. `fenceRun` cuts short stubs to size.
- Money: Friday 16:30 pay packets now come out of cash; the weekly accounts card after the whistle (`weekAccounts`,
  `closeWeek`, `payAccounts`, `accountsHtml`): wages, power (30% less on the mains), diesel (`meterDiesel`), Gus's $35
  pension, the loan instalment; one week's grace, then -2 rep a week (never closes the works). Loans (`takeLoan`): up to
  30% of the goal, 110% back over five Fridays, one at a time.
- Gus: asked on Monday, party on Friday at 17:00 (`S.gus.partyDue`); the clock waits at 16:59 while the party runs; the
  farewell card always resolves (put away without a gift, it comes back; the brass clock is free).
- Snow (WX `snow`, `heavysnow`, `frost`): flakes, lying snow on upward faces (`snowPatch`, `SNOW_U`), slower walking and
  vehicles, icy mornings. Heavy snow on Monday morning.
- Tests: `tools/level5.mjs` (19 checks), `tools/layout_lint.mjs <url> l5` (dock 2, lorry bay and gate, zebra, mill 2 spots).

## Done in build 0.22 (Bible v2.0, Act I re-fit)
- One clock (v2.0 3): a working day is 600 s (one game minute a second), lunch 12:00-12:30 (30 s). The calendar counts
  working days from Monday 2 April 1973 (`CAL0`, `wdOf`, `calDay`, `dateOf`, `weekday`, `isFriday`); `S.cal.off` maps play
  days to calendar days. Levels open on their dates (`LV_START`: L2 Wed 18 Apr, L3 Tue 5 Jun, L4 Tue 7 Aug 1973, L5 Mon 14
  Jan 1974). Deadlines read as weekday and clock ("due Wed 12:00", `dueAt`, `hrsOf`). Saves from the 8-minute day migrate
  (v8: same day number, the hour stretched by 1.25, time stamps moved with it).
- Level change: with the charter done, "Open level N" blows the whistle early (`S.nextLevel`, `knockOff`), the day book
  offers "turn the calendar", then the skip card tears the office calendar's pages to the new date (`skipHtml`,
  `SKIP_BUILT`) and the Courier prints the finished level's v2.0 headline (`HEADLINES`). Gates open at 07:00 on day one.
- Friday pay day (3.3): 16:30, the wages hatch on the workshop front (`PAY_AT`, `buildHatch`), the crew queue three at a
  time (`PAY_Q`, `payStep`), the owner in the ring hands each packet (envelope flies, cap tipped); grandad's estate pays on
  Levels 1-4 (`estatePays`); anyone unpaid gets it at the gate (`payAtGate`). Friday's day book closes the week (`weekHtml`).
- Charters (7): L1 7 lines, L2 8, L3 9, L4 8, each with its own `id` (ticks keyed `level:id`). Goals 4K/10K/24K/55K;
  upgrades of Levels 3-4 cost 2/4/8% of the goal; plots 10-20% of the goal; land only from Level 3 (North field lv 3).
- Staffing matrix (12.2) in `progression.js` `ROLE_CAPS` (+ `workerCap`). One helper per machine (`helperOf`: crate
  machine, pipe mill, tool press); loaders leave coil runs to a coil helper (`coilHelper`); auto-feed lets the crate helper
  also feed the mill. Named crew (2.3, `CREW_CAST`): Alf Pryce, Wilf Dunn, Bert Coombes, Danny Moss, Stan Kowalczyk,
  Reggie Platt; others from the v2.0 pools (`crewName`, `st.sur`). Old saves keep their names.
- Weather (17, `WX`, `wxPlan`, `updateWeather`, `applyWeather`): clear, overcast, drizzle, shower, fog, heat wave,
  thunderstorm; set pieces per level (L1 Tue shower, L2 Thu shower + rainbow, L3 Wed fog, L4 Thu heat wave + ice-cream van,
  Fri storm), seasonal weather after. Effects: shower crew -10% and no walk-ins; drizzle stops walk-ins unless the gate
  awning; fog lorries +15 min; heat Old Faithful -10%; storm power cuts x3, lightning and thunder by distance. Forecast at
  07:00 (wireless toast), the office barometer (tap = tomorrow), "Weather tomorrow" in the day book. `startRain()` and
  `__iv.setWx(k)` force weather in tests.
- Bolt (2.1): arrives at Level 2 Thursday lunch, follows the owner, sits, naps in the pocket by Old Faithful (`BOLT_NAP`),
  shade in a heat wave, barks at lorries, shakes after rain; vehicles stop for him and he sidesteps any moving vehicle
  (`boltDodge`, clear side first).
- Yard purchases (18.4): gate awning (L2 $200), yard lamps (L3 $480), counter bell (L3 $250, patience 160 s), shop window
  (L4 $500, walk-ins every 45-90 s), loading-lane canopy (L4 $1,100, loaders not slowed by rain). Ice-cream van in the
  heat wave ($10, crew +5% for the day).
- Chalkboard (18.6, D-04) from Level 3 replaces the daily target: three jobs a day on the workshop wall (`CHALK`), a bonus
  each, +2 rep for all three. Wrong timber (L3 Thursday + rare): send back a day or run at 80%. Blunt blade on L3 Thursday.
- Returns (removed in 0.30, the user does not want it): "While you were away" envelope from L2 (50% of normal takings x staffed share, 2 h cap, `S.seenAt`); login
  calendar from L3 (7 real days). Each level names its strategic choice (`CHOICE`). Letter: v2.0 words, Walter Ashford.
  Signs: "Iron Valley Workshop · Est. 1921" (`signName`).
- Works Board HUD (20, D-01): olive painted plates with cream pinstripe and brass rivets, Roboto Slab / Alfa Slab One /
  Roboto Mono / Special Elite (bundled in package.mjs), rolling drum cash counter (`drums`), reputation dial (`repDial`),
  date on the clock, cream objective strip with a red-oxide arrow, the order sign on two chains, the clipboard office with
  typewriter text and DONE stamps. Playables: no page-visibility listeners and no FPS meter in that build.
- Tests: `tools/calendar.mjs` (calendar, pay day, level dates, migration) and `tools/v2_act1.mjs` (42 Act I checks);
  `tools/v2_shots.mjs` and `tools/hud_shot.mjs` take pictures; `tools/spot_shot.mjs` and `tools/col_dump.mjs` help place
  things; layout_lint checks the new purchases, the pay queue, the ice-cream ring and Bolt's spots.

## Done in build 0.21b (from phone play: a stand-off at the gate, level 2 marked out in stages)
- The car home from a trip and a loaded lorry leaving no longer stand nose to nose: `roadYield` follows another
  vehicle with a small pad only when that vehicle is itself waiting for the gate held by this one (`still`), so the
  holder of the gate always gets through and the other follows.
- Level 2 floor markings come with what they mark (`syncL2Marks`): the pipe machine's outline when it is paid for;
  the loading lane and both bays are a purchase, the new pad "Mark out the loading lane and bays" ($120, by the
  dock, once the pipe machine is built, `applyRestore('lanes')`); the warehouse plot and Big Tom appear only when
  the warehouse can be built, and go once it is paid for (Tom no longer stands in the yard from the start).
- Forklift: it never parks across the loaders' way on the deck. With nothing to load into it waits at the foot of
  the ramp (`P.forkHold`, states toHold/hold); a route does not start by nosing forward to a node it is already at;
  a person who has held it up for 3 s steps 1.8 m out of its line (`forkGiveWay`); people already inside a moving
  vehicle's margin may only step out of it (`vehInWay`); standing, it is walked round by its own outline.
- `AUDIT_ONLY4=1 node tools/audit.mjs <url> <days>` passes quickly through levels 1-3 and plays level 4.

## Done in build 0.21 (level 4: Growing Enterprise, plans/level4_plan.png)
- The old scrapyard (x -26..-14, z -4..13, bought from Rusty in the level 3 charter) is the forklift yard: gravel, Rusty's
  parts stall by the road ($30 a part), the forklift's bay and gas cage, the second crate machine (pad at P.saw2 area).
  At level 4 the west fence beside the stock room (westGap, scrapGate, westFenceA) and the crate bin at the workshop
  corner (M.northBin) go.
- Forklift (`fork`): timber from the stock room's west face (P.forkStore) to the second machine's in-feed from its north
  side (P.forkFeed2, clear of the operator); crates from pallet 2 along the marked lane `LANE4` (painted edge lines:
  along the workshop front at z -0.45, north of the coil bay at z -4.45, down x 13.4) up the forklift ramp
  (`FORK_RAMP`, LDOCK.fork, groundY) onto the deck's north end (P.forkDock) and into the lorry; it backs down; a branch
  serves the warehouse (P.forkWh). `laneRoute` follows the lane between the yards. Nobody walks up the ramp ('forkRamp').
- Right of way, everywhere: vehicles stop for people ahead (`forkYield`, `roadYield` incl. the yard and reversing); people
  wait for a moving vehicle and walk round / step aside from a stopped one (`vehInWay`, `stepAside`); the forklift does
  not turn on the spot with anybody within 1.75 m (`forkSwingClear`). `NAVOUT`: no walking routes across the lorries'
  turning ground south of bays 1-2; goods-in is reached through the canopy. Paths avoid parked and arriving lorries
  (`lorryBlocked`, `repathAround`). No route: the walker waits (`path.cut`), never crosses a wall; the watchdog squeezes
  past people 30 cm at a time.
- Crew and walk-ins leave at the gate mouth (P.frontOut z 13.9), not on the road. Supervisor never sends anyone to work at
  lunch or knocking-off. Road-frontage notice inside the fence (PLOTS.road ring 23.35, 11.0).
- Tests: `tools/level4.mjs` (21 checks, game time), audit.mjs plays levels 1-4 (3 days each: clean), layout_lint `l4`.

## Done in build 0.20e (from phone play at level 3)
- No electrician can be hired (Bible 4.1), so the mechanic does the electrical work: he services the wiring and
  switchboard (the most worn item first, wiring included) and takes breaker, junction-box, alternator and power-cut
  jobs (`fixerOf`, `myTrade`). Before this nobody serviced the wiring and the trading licence could never pass.
- Knocking-off: the crew leave through the middle of the gateway two abreast (`gateQueue`); with more than six on the
  payroll the last ones used to walk through the front fence beside the posts.
- audit.mjs now catches walking through thin walls (fences, posts) and runs level 3 with a full crew;
  `tools/trails.mjs <url> <out>` draws everyone's routes at closing and in the morning.

## Done in build 0.20 (level 3, Bible v1.3)
- Level 3 in the North field (bought from Abel via Vera on level 2): tool press pad at `P.tpress`, coil in-feed,
  fitter spot, tool rack. Valley Garage (new buyer), Hartley Hardware and Kerr & Sons order tools.
- Deliveries come by flatbed into bay 2 and unload onto a goods-in stack (`P.goodsIn`, where the rust heap was);
  loaders carry timber to the old west stock room and steel to the coil bay. Free timber/steel ends at level 3.
- Bible fixes: no blunt-blade event on levels 1-2 (Bible 4.5: no machine issues there); licence no longer asks for
  operator safety gear (that upgrade was removed); the INSPECT checks are fire, guards, mechanic and parts.
- Tests: `tools/level3.mjs`, `tools/car_sweep.mjs` (car path vs every collision box), plan map `plans/level3_plan.png`.

## Done in build 0.19
- Small crew: level 1 has one loader and no machine helper; the owner hands planks to the saw (feed x1.25) and
  carries crates (2 by hand, 3+ needs a trolley from the trolley bay). Helper from level 2 when the mill is ready.
- Sales: the owner's car in the lane by the front fence; the car door opens a town map (8 buyers with drive times,
  book orders, accounts from 55% rep) and adverts (courier, poster, Friday show, sign). Gus runs the works while the
  owner is away (signs lorries, serves the gate, answers the phone). Car reverses into its spot like the lorries.
- Daily target chip, order terms (regular / rush x1.3 pay / bulk x2), tea urn, trade counter, signwriting on the car,
  rain and the rival yard as small events on levels 1-2. Gates shut at night; the crew waits for the gate to stop.
- Fixes: carried goods in the arms (not on the head); trolleys from the bay; audio stops in the background;
  crowd push no longer clamps workers through walls. Tests: owner_work, extras, sales_trip, gate_traffic.

## Done in build 0.18
- The working day: HUD clock (Mon-Fri from Monday 2 April 1973), 07:00-17:00 = 480 s of play. Shift whistle at 07:00;
  lunch whistle at 12:00 (operators, loaders, helpers and Gus sit on the bench by the workshop till 12:30; fitters
  stay on call; the owner can run the machines); knocking-off whistle at 17:00 opens the day book card (made,
  shipped, gate trade, reputation, takings, best day so far, a Gus line). No whistles or card during the tutorial.
- Walk-in customers at the main gate (`P.trade`, beside the west gate post): crates on level 1, pipes too from
  level 2. The owner fetches and hands over (even with loaders hired); 25% over the order rate, tip within 35 s,
  rep +1; unserved for 90 s they walk off (rep -1), part-served they pay for what they got.
- Tests: `tools/workday.mjs` (18 checks, all pass). `tools/ws.sh` now runs from any checkout. `day1.mjs` and
  `soak.mjs` were already stale before 0.18 (headless timing; the soak never closes the letter card).
- The user has the GitHub repo now: branch `claude/iron-valley-github-setup-yn6f5j` (no `main` yet).

## Done in build 0.17
- Wide yard level 1 and level 2 laid out from the concept images; level 2: olive pipe machine on its pad, coil bay,
  loading lane, bay 2 with a widened truck gate, warehouse plot in the cleared back yard, Vera/Abel/Big Tom placed.
- Side-loading concrete dock with a concrete ramp (not stairs); the signing circle sits on the deck.
- Mains transformer on the board's pole outside the east fence; opens at level 3; generator becomes backup.
- Gus Mallory works on the crew from day two; retires at level 5 (party, gifts, $150/month pension).
- Timber and steel free on levels 1-2 only; machine helper role feeds the crate machine.
- Positional sound (machines, generator, lorries by distance from the owner); FPS meter in the preview.
- Ratings 10% (as found) to 100% (top of the game).

## User preferences learned the hard way
- Real-world logic and practice for everything (a ramp, not stairs; nothing placed where people walk).
- Run `tools/layout_lint.mjs` after any placement change.
- The user rejected the performance changes (tiled batching, lighter shadows); keep the look, find other gains.
- Show the map before building a new level; the user approves layouts first.

## Next, in the user's order of interest
1. Make levels 1-2 less boring. Done in 0.18: the working day and walk-in customers (the user's pick). Still on the
   list: order choices with time pressure (rush/bulk/regular, the driver leaves if late); something to buy every
   1-2 minutes that appears on the map (roller conveyor to the lane, second pallet, lights, tea urn); helping
   speeds things; level 2 power choices you can see.
2. Level 3 on the wide yard (show the map first). Then levels 4-5, then replace the live game (game_live_0.15 is not
   in git; the live build is the older layout).
3. HUD style: the user never picked A/B/C on the HUD Styles page; the office panel still does not satisfy them.
