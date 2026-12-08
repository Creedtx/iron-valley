# Watchdog report (wet weather, Levels 1-8)

417509 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | BROKEN | 2 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 3 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | kept | 0 |
| A contractor is on site only for his job | 1.2 | kept | 0 |
| Visitors are gone when the gates shut | 3.3 | BROKEN | 3 |
| No game step long enough to freeze the screen | 22.1 | kept | 0 |
| No calls, walk-ins or lorries after the whistle | 3.3 / 5.1 | kept | 0 |
| No machine runs without its operator | 13.3 | kept | 0 |
| No machine runs at night | 3.1 | kept | 0 |
| No forklift moves at night | 3.1 | kept | 0 |
| Nobody floats or sinks | 19.1 | kept | 0 |
| Nobody walks through a forklift | 1.2 | kept | 0 |
| Dock 2 never waits on pipes in stock | 8 / 16.3 | BROKEN | 1 |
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

### stuck (3)
- L4 day 12 07:27 · Gus Mallory (visitor, -) at (10.2, 13.5) for 20 s, heading for (5.2, -2.2), next (5.0, 13.9) 4 pts · wall ahead solid25
- L4 day 13 07:19 · Gus Mallory (visitor, -) at (10.2, 13.4) for 20 s, heading for (-9.0, -7.2), next (5.0, 13.9) 8 pts · wall ahead solid25
- L5 day 17 15:02 · Bert (crew, toWhTake) at (18.0, -3.2) [beside Reggie:driving] for 20 s, heading for (18.8, -5.4), next (18.8, -5.4) 1 pts

### visitorAtNight (3)
- L4 day 12 16:59 · gus still in sight after the gates shut, at (10.2, 13.5)
- L4 day 13 16:59 · gus still in sight after the gates shut, at (10.2, 13.4)
- L4 day 14 16:59 · gus still in sight after the gates shut, at (10.2, 13.4)

### dock2Idle (1)
- L5 day 15 12:42 · dock 2 #46 wants 29 pipes, rack 2 has 0, the warehouse 29, and nobody has carried any for 45 s (loaders: Wilf toCartBack/unload, Bert toCartBack/unload, Pietro toCartBack/whPipes2, Harry toTruck/deliverCrates)

### throughWall (2)
- L5 day 16 09:08 · Pat (crew, toCoilBay) went through hat_pipe2 to (16.6, 22.5)
- L5 day 16 12:01 · Pat (crew, lunch) went through hat_pipe2 to (16.6, 22.5)

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (129): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (88): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000
- wholeStep / mess1 (111): wholeStep Danny (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #5 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #5 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2
- wholeStep / mess2 (84): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / forkRamp (24): wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.18 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.07 -> 15.03,2.16 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.05 -> 15.03,2.14 forkRamp #12
- wholeStep / mess3 (80): wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #4
- wholeStep / mess4 (44): wholeStep Stan (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #8 | wholeStep Stan (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #8 | wholeStep Stan (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #8 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #4
- arrive / c22 (1): arrive Pietro (dropCoil) -4.76,1.32 -> -5.00,1.60 in c22
- wholeStep / c22 (2): wholeStep Pietro (dropCoil -> dropCoil, path 0) -4.76,1.32 -> -5.00,1.60 c22 #10 | wholeStep Sheila (work -> work, path 1) -4.88,1.99 -> -5.02,1.83 c22 #9
- step / c22 (1): step Sheila (work) -4.88,1.99 -> -5.02,1.83 in c22
- wholeStep / furnace (18): wholeStep Norm (toFurnace -> furnace, path 0) -18.76,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Ted (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Norm (toFurnace -> furnace, path 0) -18.77,-8.06 -> -19.00,-9.30 furnace #23 | wholeStep Ted (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (9): wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #2 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #2 | wholeStep Vic (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #7 | wholeStep Vic (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #7
- arrive / prack (1): arrive Carlos (toBriefL) 8.09,2.85 -> 7.98,3.06 in prack
- wholeStep / prack (1): wholeStep Carlos (toBriefL -> briefL, path 0) 8.09,2.85 -> 7.98,3.06 prack #3

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced wet weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 40 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 41 game minutes (Bible target 40)
- Level 4: 38 game minutes (Bible target 40)
- Level 5: 53 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 54 game minutes (Bible target 50)
- Level 8: 47 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L1 day 3: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 13/13; L4 day 12: 13/13; L4 day 13: 11/13; L4 day 14: 13/13; L5 day 15: 15/15; L5 day 16: 17/17; L5 day 17: 16/17; L5 day 18: 17/17; L5 day 19: 17/17; L6 day 21: 17/18; L6 day 22: 17/18; L6 day 23: 15/18; L6 day 24: 17/18; L7 day 25: 19/20; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 19/20; L7 day 29: 19/20; L8 day 31: 21/23; L8 day 32: 22/23; L8 day 33: 23/24; L8 day 34: 22/25
- Issues raised: L3 die 4, powercut 7, spring 1, roller 1; L4 powercut 13; L5 powercut 13, roller 1, die 1, bearing 1; L6 svcPipe 8, svcMill2 4, svcTool 1, bearing 1, powercut 11, svcSaw 1, roller 1; L7 powercut 15, svcPipe 10, svcSaw 1, svcTool 2, svcMill2 3, roller 2, bearing 1; L8 svcSaw 2, powercut 9, svcMill2 3, svcPipe 8, svcTool 1, roller 3, bearing 1