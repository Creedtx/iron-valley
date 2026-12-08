# Watchdog report (snow weather, Levels 1-8)

405750 game steps watched.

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
| No game step long enough to freeze the screen | 22.1 | kept | 0 |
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

### afterHours (1)
- L6 day 23 16:59 · a call from Mill Road Farm at 16:59 (minute 600.0, dock 1, after the whistle)

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (126): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (87): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (110): wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #2
- wholeStep / mess2 (91): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / forkRamp (26): wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.16 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.08 -> 15.03,2.15 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.05 -> 15.03,2.14 forkRamp #12
- wholeStep / mess3 (78): wholeStep Ron (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #10 | wholeStep Stan (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #8 | wholeStep Stan (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #8 | wholeStep Ron (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #10
- wholeStep / mess4 (42): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #12 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #12
- arrive / coilBay (1): arrive Alf (toBriefL) 10.27,-1.18 -> 10.51,-1.16 in coilBay
- wholeStep / coilBay (2): wholeStep Alf (toBriefL -> briefL, path 0) 10.27,-1.18 -> 10.51,-1.16 coilBay #1 | wholeStep Alf (toBriefL -> toBriefL, path 1) 10.23,-3.42 -> 10.38,-3.24 coilBay #1
- arrive / c22 (1): arrive Ron (dropTruck) -4.81,1.38 -> -5.00,1.60 in c22
- step / c22 (1): step Carlos (work) -4.89,1.99 -> -5.03,1.83 in c22
- wholeStep / c22 (1): wholeStep Carlos (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- step / coilBay (1): step Alf (toBriefL) 10.23,-3.42 -> 10.38,-3.24 in coilBay
- wholeStep / furnace (18): wholeStep Norm (toFurnace -> furnace, path 0) -18.77,-8.05 -> -19.00,-9.30 furnace #23 | wholeStep Pietro (toFurnace -> furnace, path 0) -21.63,-8.04 -> -21.40,-9.30 furnace #22 | wholeStep Norm (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Pietro (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (11): wholeStep Harry (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #7 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #12 | wholeStep Harry (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #7 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #12

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced snow weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 34 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 37 game minutes (Bible target 40)
- Level 4: 42 game minutes (Bible target 40)
- Level 5: 51 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 54 game minutes (Bible target 50)
- Level 8: 46 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 20, L6 day 25, L7 day 30
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 13/13; L4 day 12: 12/13; L4 day 13: 13/13; L4 day 14: 13/13; L5 day 16: 14/15; L5 day 17: 17/17; L5 day 18: 17/17; L5 day 19: 17/17; L5 day 20: 16/17; L6 day 22: 17/18; L6 day 23: 17/18; L6 day 24: 17/18; L6 day 25: 17/18; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 18/20; L7 day 29: 19/20; L7 day 30: 19/20; L8 day 32: 22/23; L8 day 33: 22/23; L8 day 34: 23/24; L8 day 35: 24/25
- Issues raised: L3 die 2, powercut 10, spring 1; L4 powercut 10, spring 1, bearing 1; L5 powercut 11, bearing 1; L6 svcTool 1, svcMill2 3, powercut 11, svcPipe 7, svcSaw 1, roller 1, belt 1; L7 powercut 15, svcPipe 10, svcMill2 4, bearing 2, svcTool 1, die 1, svcSaw 1; L8 svcPipe 9, svcTool 1, powercut 10, svcMill2 3, bearing 1, roller 1, die 2