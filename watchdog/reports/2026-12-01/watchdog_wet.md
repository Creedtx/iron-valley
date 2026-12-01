# Watchdog report (wet weather, Levels 1-8)

424298 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | kept | 0 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 2 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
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

### stuck (2)
- L8 day 32 10:47 · Ray (crew, toUnload) at (11.0, -4.0) [beside Pat:toCoilDrop] for 20 s, heading for (22.4, 7.1), next (12.0, -5.5) 7 pts
- L8 day 32 10:48 · Pat (crew, toCoilDrop) at (11.6, -3.6) [beside Ray:toUnload, Reggie:driving] for 20 s, heading for (9.8, -1.3), next (12.7, -5.0) 5 pts

## Moves into or across a wall, by the code that made them

- wholeStep / c15 (102): wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.27,-1.72 -> -10.30,-2.00 c15 #1 | wholeStep Gus Mallory (undefined -> undefined, path 0) -9.06,-1.73 -> -9.10,-2.00 c15 #-1000 | wholeStep Wilf (lunch -> lunch, lunch eat, path 0) -9.64,-1.72 -> -9.70,-2.00 c15 #2 | wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.27,-1.72 -> -10.30,-2.00 c15 #1
- wholeStep / forkRamp (24): wholeStep Reggie (driving -> driving, path 0) 15.03,2.12 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.12 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 14.94,2.10 -> 14.99,2.20 forkRamp #12
- arrive / c22 (3): arrive Ron (work) -4.97,1.43 -> -5.23,1.58 in c22 | arrive Les (waiting) -4.66,1.48 -> -4.77,1.58 in c22 | arrive Ray (toUnload) -4.82,1.43 -> -5.00,1.60 in c22
- wholeStep / c22 (2): wholeStep Ron (work -> work, path 0) -4.97,1.43 -> -5.23,1.58 c22 #9 | wholeStep Ted (work -> work) -9.91,-0.71 -> -0.85,4.36 c22 #13
- wholeStep / furnace (12): wholeStep Vic (toFurnace -> furnace, path 0) -18.76,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Jean (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Jean (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Vic (toFurnace -> furnace, path 0) -18.76,-8.04 -> -19.00,-9.30 furnace #23
- wholeStep / c29 (1): wholeStep Reggie (driving -> driving, path 0) -13.68,0.76 -> -13.57,0.75 c29 #12

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced wet weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 40 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 45 game minutes (Bible target 40)
- Level 4: 37 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 49 game minutes (Bible target 50)
- Level 8: 55 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 15, L5 day 20, L6 day 25, L7 day 30, L8 day 35
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 1/2; L1 day 2: 2/2; L1 day 3: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 7/8; L3 day 8: 7/8; L3 day 9: 7/8; L3 day 10: 7/8; L4 day 12: 9/13; L4 day 13: 10/13; L4 day 14: 10/13; L4 day 15: 10/13; L5 day 16: 11/15; L5 day 17: 12/17; L5 day 18: 13/17; L5 day 19: 13/17; L5 day 20: 13/17; L6 day 22: 13/18; L6 day 23: 13/18; L6 day 24: 13/18; L6 day 25: 13/18; L7 day 26: 14/20; L7 day 27: 14/20; L7 day 28: 14/20; L7 day 29: 14/20; L7 day 30: 14/20; L8 day 31: 16/23; L8 day 32: 16/23; L8 day 33: 16/24; L8 day 34: 16/25; L8 day 35: 16/25
- Issues raised: L3 die 2, powercut 12, belt 1, spring 1; L4 powercut 11; L5 powercut 15, die 1; L6 svcMill2 5, svcSaw2 2, svcSaw 2, svcTool 2, powercut 11, svcPipe 3, die 1, blade 1; L7 die 1, svcMill2 4, powercut 13, svcTool 3, bearing 1, svcPipe 5, roller 1, svcSaw 1; L8 powercut 14, svcSaw 3, svcTool 4, svcMill2 4, svcSaw2 1, svcPipe 5, blade 1, spring 1