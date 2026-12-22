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
