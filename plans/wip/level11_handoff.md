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
  workday, night, fixes029, 033, 039c, 042, 044, 050, 066-069, sales_trip, car_sweep.
