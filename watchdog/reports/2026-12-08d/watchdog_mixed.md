# Watchdog report (mixed weather, Levels 1-8)

404401 game steps watched.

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
| Nobody works an order before the boss has briefed it | 4.1 | kept | 0 |
| A contractor is on site only for his job | 1.2 | kept | 0 |
| Visitors are gone when the gates shut | 3.3 | kept | 0 |
| No game step long enough to freeze the screen | 22.1 | BROKEN | 1 |
| No calls, walk-ins or lorries after the whistle | 3.3 / 5.1 | BROKEN | 1 |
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
- L4 day 12 07:00 · one game step took 449 ms (a visible freeze on a phone): nothing visible changed

### afterHours (1)
- L5 day 20 16:59 · a lorry arrives after the whistle

### stuck (2)
- L7 day 29 13:09 · Bert (crew, toCoilDrop) at (10.6, -4.0) [beside Ivan:toCoilDrop] for 20 s, heading for (9.8, -1.3), next (10.0, -3.9) 2 pts
- L7 day 29 13:09 · Ivan (crew, toCoilDrop) at (10.6, -4.0) [beside Bert:toCoilDrop] for 20 s, heading for (9.8, -1.3), next (10.0, -3.9) 2 pts

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (130): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (90): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (114): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000
- wholeStep / mess2 (96): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.63 mess2 #-1000
- wholeStep / forkRamp (34): wholeStep Reggie (driving -> driving, path 0) 15.03,2.07 -> 15.03,2.16 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.02 -> 15.03,2.15 forkRamp #12
- wholeStep / mess3 (79): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12
- wholeStep / mess4 (50): wholeStep Ivan (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #10 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #4 | wholeStep Ivan (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #10 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #4
- arrive / c22 (1): arrive Ivan (waiting) -4.88,1.47 -> -5.00,1.60 in c22
- step / c22 (1): step Ron (work) -4.89,1.99 -> -5.03,1.83 in c22
- wholeStep / c22 (1): wholeStep Ron (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- step / coilBay (1): step Alf (toBriefL) 10.24,-1.90 -> 10.39,-2.11 in coilBay
- wholeStep / coilBay (1): wholeStep Alf (toBriefL -> toBriefL, path 1) 10.24,-1.90 -> 10.39,-2.11 coilBay #1
- wholeStep / furnace (22): wholeStep Jean (toFurnace -> furnace, path 0) -18.88,-8.08 -> -19.00,-9.30 furnace #23 | wholeStep Norm (toFurnace -> furnace, path 0) -21.54,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Jean (toFurnace -> furnace, path 0) -18.88,-8.07 -> -19.00,-9.30 furnace #23 | wholeStep Norm (toFurnace -> furnace, path 0) -21.70,-8.05 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (13): wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #12 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #4 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #4 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #12

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

The game's own weather plan: judged against the Bible's minutes and days.

- Level 1: 33 game minutes (Bible target 30)
- Level 2: 26 game minutes (Bible target 30)
- Level 3: 34 game minutes (Bible target 40)
- Level 4: 35 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 47 game minutes (Bible target 50)
- Level 8: 55 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29, L8 day 34
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 13/13; L4 day 12: 13/13; L4 day 13: 13/13; L4 day 14: 13/13; L5 day 15: 13/15; L5 day 16: 17/17; L5 day 17: 17/17; L5 day 18: 17/17; L5 day 19: 17/17; L6 day 21: 17/18; L6 day 22: 17/18; L6 day 23: 17/18; L6 day 24: 17/18; L7 day 25: 19/20; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 18/20; L7 day 29: 19/20; L8 day 30: 22/23; L8 day 31: 22/23; L8 day 32: 23/24; L8 day 33: 23/25; L8 day 34: 24/25
- Issues raised: L3 die 1, spring 1, powercut 11; L4 powercut 10, bearing 1; L5 powercut 13, bearing 1; L6 svcTool 1, svcMill2 4, die 1, svcPipe 8, powercut 8, svcSaw 1, bearing 1, roller 1; L7 svcTool 3, powercut 15, svcPipe 9, svcSaw 1, svcMill2 3; L8 powercut 15, svcPipe 10, bearing 1, svcMill2 4, svcSaw 2, die 1, svcTool 1, svcSaw2 1