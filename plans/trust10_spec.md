# The Ashford Trust, Level 10: the dispensary and the late bus (build 0.75)
Approved by the owner with `plans/trust_plan.png` (26 Dec 2026): dispensary $600,000, late bus $100,000, breaks restore the crew more.

## Two works (`works.js`, `own:1`: no level waits for them)
- `disp10`, needs `bus8`, Level 10: the dispensary, 7.0 x 7.6 m, x 52-59, z 30.4-38. Waiting room (NW), the nurse's room (SW), a ward with two beds (E).
  The east wall is left plain, with 2.5 m free between the beds: the hospital of Level 13 joins it there (its west wing).
- `late10`, needs `disp10` and a night crew: the late bus. What is built: five lamp standards along the drive; and a night driver.

## The late bus
- Evening: when the day crew's bus has gone out of sight, it comes back from the west with the night crew, sets them down at the works gate (the same stop
  as in the morning), and drives on to its stand. The night begins when it stands at the gate. If the road is not free in time, they come on foot, as before.
- Morning: the night crew waits across the road. The bus sets the day crew down, turns round by the Trust's drive, lets the Trust's people off, takes the
  night crew home and comes back empty when the road is quiet.
- One bus, one road, the same rules as for every vehicle (`roadYield`, `HEED`, `lorryIn`). No lorry may be the later for it: measured, not guessed.
- Effect: the night crew is home sooner and comes back rested: +3 % on the night's output (beside the canteen's 5 %, the lamps' 4 %, the training's 8 %).

## The dispensary's effect: breaks restore more
- Dinner gives 60 of 100 energy back (35 without it); a breather is half as short again and goes on to 80 (60 without it). Every site of the works, day and night.
- Nobody is ill or hurt because of the works (D-31): the nurse sees the valley: a cough, a check-up, a baby to weigh.

## People
- Ivy Tranter, district nurse (Matron from Level 13): off and on the bus with the others, at her desk, in the ward, at the cabinet; callers from the valley, two at a time at most.
- Nell Garrity, night driver.
- No red cross on anything: the emblem is protected by law. The house has a red lamp, as the doctors' houses of the time had.
