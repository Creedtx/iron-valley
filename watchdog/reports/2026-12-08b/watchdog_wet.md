# Watchdog report (wet weather, Levels 1-8)

458036 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | kept | 0 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 5 |
| No vehicle stuck mid-route | 15.2 | BROKEN | 2 |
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

### stuck (5)
- L7 day 28 07:47 · Frank (crew, toWhTake2) at (14.5, 12.9) [beside Pat:toCoilBay] for 20 s, heading for (20.1, -5.4), next (14.4, 11.9) 7 pts
- L7 day 28 07:47 · Pat (crew, toCoilBay) at (14.5, 12.0) [beside Frank:toWhTake2] for 20 s, heading for (9.8, -1.3), next (14.0, 10.3) 3 pts
- L7 day 28 12:22 · Harry (crew, lunch) at (14.5, 12.9) [beside Frank:lunch, Pat:lunch] for 20 s, heading for (-7.3, -5.1), next (14.4, 11.9) 9 pts
- L8 day 38 07:52 · Joe (crew, patrol) at (-18.3, -5.0) for 20 s, heading for (-20.2, -8.0), next (-17.1, -6.3) 3 pts
- L8 day 39 15:53 · Joe (crew, patrol) at (-18.3, -5.0) for 20 s, heading for (-20.2, -8.0), next (-17.1, -6.3) 3 pts

### vehicleStuck (2)
- L7 day 28 07:57 · the car (park) stopped 30 s at (16.8, 11.7), waiting for people or the gate
- L7 day 28 08:44 · the lorry (leave) stopped 30 s at (17.7, 7.4), waiting for gate

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (140): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (95): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000
- wholeStep / mess1 (117): wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #2
- wholeStep / mess2 (99): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / forkRamp (33): wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.22 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.05 -> 15.03,2.16 forkRamp #12
- wholeStep / mess3 (80): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000
- step / coilBay (3): step Alf (toBriefL) 10.95,-3.62 -> 10.80,-3.48 in coilBay | step Alf (toBriefL) 10.22,1.01 -> 10.35,0.85 in coilBay | step Alf (toBriefL) 10.24,-3.43 -> 10.35,-3.23 in coilBay
- wholeStep / coilBay (6): wholeStep Alf (toBriefL -> toBriefL, path 1) 10.95,-3.62 -> 10.80,-3.48 coilBay #1 | wholeStep Alf (toBriefL -> toBriefL, path 1) 10.22,1.01 -> 10.35,0.85 coilBay #1 | wholeStep Alf (toBriefL -> briefL, path 0) 10.96,-3.61 -> 10.85,-3.51 coilBay #1 | wholeStep Alf (toBriefL -> toBriefL, path 1) 10.24,-3.43 -> 10.35,-3.23 coilBay #1
- wholeStep / mess4 (55): wholeStep Bert (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #2
- arrive / coilBay (3): arrive Alf (toBriefL) 10.96,-3.61 -> 10.85,-3.51 in coilBay | arrive Winston (toBriefL) 10.27,-1.00 -> 10.49,-0.75 in coilBay | arrive Winston (toBriefL) 10.20,-1.04 -> 10.50,-0.90 in coilBay
- arrive / c22 (1): arrive Pietro (toSweep) -4.88,1.47 -> -5.00,1.60 in c22
- wholeStep / c22 (2): wholeStep Pietro (toSweep -> toSweep, path 0) -4.88,1.47 -> -5.00,1.60 c22 #10 | wholeStep Kofi (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- step / c22 (1): step Kofi (work) -4.89,1.99 -> -5.03,1.83 in c22
- arrive / prack (1): arrive Alf (toBriefL) 8.49,2.85 -> 8.56,3.01 in prack
- wholeStep / prack (1): wholeStep Alf (toBriefL -> briefL, path 0) 8.49,2.85 -> 8.56,3.01 prack #1
- wholeStep / furnace (26): wholeStep Les (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Vic (toFurnace -> furnace, path 0) -18.77,-8.05 -> -19.00,-9.30 furnace #23 | wholeStep Vic (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Les (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (16): wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #14 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #12 | wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #14 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #12
- wholeStep / forkKerb (1): wholeStep Reggie (driving -> driving, path 0) 14.49,1.80 -> 14.36,1.74 forkKerb #12

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced wet weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 44 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 42 game minutes (Bible target 40)
- Level 4: 42 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 57 game minutes (Bible target 50)
- Level 8: 68 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L1 day 4, L2 day 7, L3 day 11, L4 day 16, L5 day 22, L6 day 27, L7 day 32, L8 day 38
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L1 day 3: 2/2; L1 day 4: 2/2; L2 day 5: 5/5; L2 day 6: 5/5; L2 day 7: 5/5; L3 day 8: 8/8; L3 day 9: 7/8; L3 day 10: 8/8; L3 day 11: 8/8; L4 day 13: 13/13; L4 day 14: 12/13; L4 day 15: 13/13; L4 day 16: 13/13; L5 day 18: 14/15; L5 day 19: 17/17; L5 day 20: 17/17; L5 day 21: 16/17; L5 day 22: 17/17; L6 day 24: 17/18; L6 day 25: 15/18; L6 day 26: 17/18; L6 day 27: 17/18; L7 day 28: 19/20; L7 day 29: 19/20; L7 day 30: 19/20; L7 day 31: 19/20; L7 day 32: 19/20; L8 day 34: 22/23; L8 day 35: 22/23; L8 day 36: 23/24; L8 day 37: 23/25; L8 day 38: 23/25; L8 day 39: 24/25
- Issues raised: L3 die 4, powercut 11; L4 powercut 12, roller 1, spring 1; L5 bearing 1, spring 1, powercut 14, belt 1; L6 svcMill2 3, svcPipe 8, svcSaw 2, svcSaw2 1, powercut 10, roller 1, svcTool 1; L7 svcPipe 10, powercut 13, blade 1, svcMill2 4, svcTool 1, bearing 3, roller 1, svcSaw 1; L8 svcPipe 12, powercut 19, svcMill2 4, svcTool 3, spring 1, svcSaw 1, svcSaw2 1, bearing 1