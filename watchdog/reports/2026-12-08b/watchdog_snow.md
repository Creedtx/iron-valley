# Watchdog report (snow weather, Levels 1-8)

420144 game steps watched.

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
| No game step long enough to freeze the screen | 22.1 | kept | 0 |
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

### stuck (2)
- L5 day 16 12:21 · Wilf (crew, lunch) at (14.3, 1.1) for 20 s, heading for (-7.8, -5.1), next (14.0, 1.1) 7 pts
- L8 day 36 10:09 · Joe (crew, patrol) at (-18.3, -5.0) for 20 s, heading for (-20.2, -8.0), next (-17.1, -6.3) 3 pts

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (134): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (93): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (117): wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4
- wholeStep / mess2 (99): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.63 mess2 #-1000
- wholeStep / forkRamp (32): wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.07 -> 15.03,2.15 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.09 -> 15.03,2.17 forkRamp #12
- wholeStep / mess3 (83): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12
- wholeStep / mess4 (53): wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #2 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #12 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #12 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #2
- arrive / c22 (1): arrive Kofi (toTruck) -4.74,1.30 -> -5.00,1.60 in c22
- step / c22 (1): step Carlos (work) -4.89,1.99 -> -5.03,1.83 in c22
- wholeStep / c22 (1): wholeStep Carlos (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- step / coilBay (1): step Norm (toBriefL) 10.17,-1.57 -> 10.36,-1.71 in coilBay
- wholeStep / coilBay (2): wholeStep Norm (toBriefL -> toBriefL, path 1) 10.17,-1.57 -> 10.36,-1.71 coilBay #3 | wholeStep Norm (toBriefL -> briefL, path 0) 10.21,-1.53 -> 10.52,-1.67 coilBay #3
- arrive / coilBay (1): arrive Norm (toBriefL) 10.21,-1.53 -> 10.52,-1.67 in coilBay
- wholeStep / furnace (22): wholeStep Vic (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Ray (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Vic (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Ray (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (14): wholeStep Mohan (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #19 | wholeStep Winston (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #17 | wholeStep Mohan (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #19 | wholeStep Winston (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #17
- arrive / prack (1): arrive Norm (toBriefL) 8.04,2.85 -> 7.95,3.00 in prack
- wholeStep / prack (1): wholeStep Norm (toBriefL -> briefL, path 0) 8.04,2.85 -> 7.95,3.00 prack #3

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced snow weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 34 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 35 game minutes (Bible target 40)
- Level 4: 42 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 58 game minutes (Bible target 50)
- Level 8: 54 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 20, L6 day 25, L7 day 30, L8 day 36
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 13/13; L4 day 12: 12/13; L4 day 13: 13/13; L4 day 14: 13/13; L5 day 16: 14/15; L5 day 17: 17/17; L5 day 18: 16/17; L5 day 19: 17/17; L5 day 20: 17/17; L6 day 22: 17/18; L6 day 23: 17/18; L6 day 24: 17/18; L6 day 25: 17/18; L7 day 26: 18/20; L7 day 27: 19/20; L7 day 28: 19/20; L7 day 29: 19/20; L7 day 30: 19/20; L7 day 31: 19/20; L8 day 32: 22/23; L8 day 33: 22/23; L8 day 34: 23/24; L8 day 35: 23/25; L8 day 36: 24/25
- Issues raised: L3 die 3, powercut 10; L4 powercut 12, die 1; L5 powercut 13, bearing 1; L6 svcPipe 9, svcTool 1, svcMill2 3, powercut 11, die 1, svcSaw 1; L7 powercut 15, svcPipe 10, svcMill2 4, bearing 1, svcTool 1, svcSaw 1; L8 powercut 16, svcPipe 9, svcMill2 3, svcTool 2, svcSaw 1