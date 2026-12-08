# Watchdog report (wet weather, Levels 1-8)

442599 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | kept | 0 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | kept | 0 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | kept | 0 |
| A contractor is on site only for his job | 1.2 | kept | 0 |
| Visitors are gone when the gates shut | 3.3 | kept | 0 |
| No game step long enough to freeze the screen | 22.1 | BROKEN | 1 |
| No calls, walk-ins or lorries after the whistle | 3.3 / 5.1 | kept | 0 |
| No machine runs without its operator | 13.3 | kept | 0 |
| No machine runs at night | 3.1 | kept | 0 |
| No forklift moves at night | 3.1 | kept | 0 |
| Nobody floats or sinks | 19.1 | kept | 0 |
| Nobody walks through a forklift | 1.2 | kept | 0 |
| Dock 2 never waits on pipes in stock | 8 / 16.3 | kept | 0 |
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

### longStep (1)
- L4 day 12 07:00 · one game step took 531 ms (a visible freeze on a phone): nothing visible changed

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (138): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (94): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000
- wholeStep / mess1 (119): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000
- wholeStep / mess2 (96): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / forkRamp (34): wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.08 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.02 -> 15.03,2.13 forkRamp #12
- wholeStep / mess3 (85): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #1 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #1 | wholeStep Ivan (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #3 | wholeStep Ivan (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #3
- wholeStep / mess4 (52): wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #12 | wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #17 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #12 | wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #17
- step / prack (1): step Alf (toBriefL) 7.36,2.89 -> 7.51,3.03 in prack
- wholeStep / prack (1): wholeStep Alf (toBriefL -> toBriefL, path 1) 7.36,2.89 -> 7.51,3.03 prack #1
- arrive / c22 (1): arrive Vic (toWh) -4.79,1.37 -> -5.00,1.60 in c22
- step / c22 (1): step Sheila (work) -4.90,2.01 -> -5.03,1.84 in c22
- wholeStep / c22 (1): wholeStep Sheila (work -> work, path 1) -4.90,2.01 -> -5.03,1.84 c22 #9
- step / c54 (1): step Ivan (toBriefL) 10.00,7.24 -> 10.21,7.13 in c54
- wholeStep / c54 (1): wholeStep Ivan (toBriefL -> toBriefL, path 1) 10.00,7.24 -> 10.21,7.13 c54 #3
- wholeStep / furnace (26): wholeStep Ted (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Mohan (toFurnace -> furnace, path 0) -18.77,-8.05 -> -19.00,-9.30 furnace #23 | wholeStep Ted (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Mohan (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23
- wholeStep / mess5 (15): wholeStep Stan (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #8 | wholeStep Stan (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #8 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #12 | wholeStep Stan (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #8

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced wet weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 40 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 45 game minutes (Bible target 40)
- Level 4: 39 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 51 game minutes (Bible target 50)
- Level 8: 68 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 15, L5 day 20, L6 day 25, L7 day 30, L8 day 35
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L1 day 3: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 7/8; L3 day 10: 8/8; L4 day 12: 12/13; L4 day 13: 13/13; L4 day 14: 13/13; L4 day 15: 13/13; L5 day 16: 14/15; L5 day 17: 15/17; L5 day 18: 17/17; L5 day 19: 17/17; L5 day 20: 16/17; L6 day 22: 17/18; L6 day 23: 17/18; L6 day 24: 17/18; L6 day 25: 17/18; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 19/20; L7 day 29: 19/20; L7 day 30: 19/20; L8 day 31: 21/23; L8 day 32: 22/23; L8 day 33: 23/24; L8 day 34: 23/25; L8 day 35: 23/25; L8 day 36: 23/25
- Issues raised: L3 die 2, powercut 10, spring 3, bearing 1, roller 1; L4 powercut 11, belt 1, die 1; L5 powercut 14, blade 1, roller 1, spring 1; L6 svcMill2 3, svcPipe 8, powercut 11, svcSaw 1, die 1; L7 powercut 11, svcMill2 4, svcPipe 10, bearing 3, svcSaw 1, svcTool 2, roller 1; L8 powercut 17, svcPipe 11, bearing 1, svcMill2 4, svcSaw 2, belt 1, svcTool 2, svcSaw2 1