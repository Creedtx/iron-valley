# Watchdog report (snow weather, Levels 1-8)

415480 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | kept | 0 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 3 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | BROKEN | 2 |
| No issue left open five minutes | 13.6 | kept | 0 |
| No calls, walk-ins or lorries after the whistle | 3.3 / 5.1 | kept | 0 |
| No machine runs without its operator | 13.3 | kept | 0 |
| No machine runs at night | 3.1 | kept | 0 |
| No forklift moves at night | 3.1 | kept | 0 |
| Nobody floats or sinks | 19.1 | kept | 0 |
| No bad numbers | 22.1 | kept | 0 |
| The clock runs a game minute a second while the yard is open | 3.1 | kept | 0 |
| Friday 16:30: everybody paid before the gates shut | 3.3 | kept | 0 |
| Each level opens on its Bible date | 6.1 | kept | 0 |
| Each level's cash goal is the Bible's | 6.1 | kept | 0 |
| Each level takes about its planned days | 6.1 | kept | 0 |
| The crew never above the staffing matrix | 12.2 | kept | 0 |
| One post per worker | 12.3 | kept | 0 |
| Workers never quit | 12.1 | kept | 0 |
| Hire prices follow the Bible's rule | 12.1 | kept | 0 |
| Machine cycle times are the Bible's | 13.2 | kept | 0 |
| Stock never below nothing, never over its rack | 12.3 | kept | 0 |
| The crew takes lunch at 12:00 | 3.1 | kept | 0 |
| Each level's weather set piece comes on its day | 17.4 | kept | 0 |

## What broke, first examples

### lateShut (2)
- L1 day 4 16:59 · the gates shut by the 120 s fail-safe; still out: the owner (walk, office) at (-0.7, 7.4); office false, card false, path 5 to (-3.1,4.1 -3.1,2.3 -6.4,-3.2 -9.0,-7.2 -9.0,-7.2), stepTo -, lock -0.050000000000000266, carrying 0, visible true
- L7 day 30 16:59 · the gates shut by the 120 s fail-safe; still out: the owner (walk, office) at (-0.9, 7.4); office false, card false, path 3 to (-6.4,-3.2 -9.0,-7.2 -9.0,-7.2), stepTo -3.1,2.3, lock -0.050000000000000266, carrying 0, visible true

### stuck (3)
- L8 day 34 07:20 · Vic (crew, arrive) at (-3.3, 13.4) for 20 s, heading for (5.0, 10.6), next (4.5, 13.4) 3 pts
- L8 day 34 12:52 · Pietro (crew, toWork) at (-13.5, 0.5) [beside Reggie:driving, Joe:patrol] for 20 s, heading for (-19.3, 4.1), next (-14.1, 0.3) 4 pts
- L8 day 34 12:52 · Joe (crew, patrol) at (-13.3, -0.0) [beside Pietro:toWork, Reggie:driving] for 20 s, heading for (-20.2, -8.0), next (-14.9, -0.8) 6 pts

## Moves into or across a wall, by the code that made them

- wholeStep / c15 (102): wholeStep Wilf (lunch -> lunch, lunch eat, path 0) -9.65,-1.67 -> -9.70,-2.00 c15 #2 | wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.27,-1.72 -> -10.30,-2.00 c15 #1 | wholeStep Gus Mallory (undefined -> undefined, path 0) -9.06,-1.73 -> -9.10,-2.00 c15 #-1000 | wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.27,-1.72 -> -10.30,-2.00 c15 #1
- wholeStep / forkRamp (23): wholeStep Reggie (driving -> driving, path 0) 15.03,2.12 -> 15.03,2.18 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.08 -> 15.03,2.14 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.13 -> 15.03,2.20 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.07 -> 15.03,2.15 forkRamp #12
- arrive / c22 (3): arrive Maureen (toUnload) -4.82,1.34 -> -5.00,1.60 in c22 | arrive Pietro (work) -4.97,1.43 -> -5.23,1.58 in c22 | arrive Winston (waiting) -4.71,1.49 -> -4.77,1.58 in c22
- wholeStep / c22 (1): wholeStep Pietro (work -> work, path 0) -4.97,1.43 -> -5.23,1.58 c22 #9
- wholeStep / furnace (10): wholeStep Ron (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Carlos (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Ron (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Carlos (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23
- wholeStep / c24 (1): wholeStep Kofi (work -> work) -4.11,1.08 -> 15.60,21.90 c24 #16

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced snow weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 42 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 36 game minutes (Bible target 40)
- Level 4: 40 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 41 game minutes (Bible target 40)
- Level 7: 50 game minutes (Bible target 50)
- Level 8: 46 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L1 day 4, L2 day 7, L3 day 11, L4 day 15, L5 day 20, L6 day 25, L7 day 30
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L1 day 3: 2/2; L1 day 4: 2/2; L2 day 5: 5/5; L2 day 6: 5/5; L2 day 7: 5/5; L3 day 8: 7/8; L3 day 9: 6/8; L3 day 10: 7/8; L3 day 11: 7/8; L4 day 12: 10/13; L4 day 13: 9/13; L4 day 14: 10/13; L4 day 15: 10/13; L5 day 16: 11/15; L5 day 17: 13/17; L5 day 18: 13/17; L5 day 19: 12/17; L5 day 20: 13/17; L6 day 22: 13/18; L6 day 23: 13/18; L6 day 24: 13/18; L6 day 25: 13/18; L7 day 26: 14/20; L7 day 27: 14/20; L7 day 28: 14/20; L7 day 29: 14/20; L7 day 30: 14/20; L8 day 31: 16/23; L8 day 32: 16/23; L8 day 33: 16/24; L8 day 34: 16/25
- Issues raised: L3 die 1, powercut 9, blade 1, spring 1; L4 powercut 12; L5 powercut 15, die 2; L6 svcMill2 5, svcSaw2 2, svcSaw 2, powercut 11, svcPipe 2, svcTool 1; L7 powercut 16, svcPipe 5, svcMill2 4, svcSaw 2, svcTool 3, bearing 1, svcSaw2 1; L8 svcPipe 5, powercut 11, svcMill2 3, svcTool 3, svcSaw 2, belt 1, die 1