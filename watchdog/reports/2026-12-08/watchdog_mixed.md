# Watchdog report (mixed weather, Levels 1-8)

410492 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | BROKEN | 2 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 22 |
| No vehicle stuck mid-route | 15.2 | BROKEN | 1 |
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

### stuck (22)
- L5 day 15 16:59 · Reggie (crew, leave) at (-22.4, 9.5) for 20 s, heading for (5.5, 13.8), next (-23.4, 10.2) 8 pts
- L5 day 16 10:03 · Bert (crew, toWhTake) at (17.6, -3.3) [beside Reggie:driving] for 20 s, heading for (18.8, -5.4), next (18.8, -5.4) 1 pts
- L5 day 16 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (5.5, 13.8), next (-23.4, 10.2) 8 pts
- L5 day 17 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (4.5, 13.8), next (-23.4, 10.2) 8 pts
- L5 day 18 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (4.5, 13.8), next (-23.4, 10.2) 8 pts
- L5 day 19 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (4.5, 13.8), next (-23.4, 10.2) 8 pts
- L6 day 21 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (5.5, 13.8), next (-23.4, 10.2) 8 pts
- L6 day 22 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (5.5, 13.8), next (-23.4, 10.2) 8 pts
- L6 day 23 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (4.5, 13.8), next (-23.4, 10.2) 8 pts
- L6 day 24 16:59 · Reggie (crew, leave) at (-22.3, 9.6) for 20 s, heading for (5.5, 13.8), next (-23.4, 10.2) 8 pts

### throughWall (2)
- L5 day 16 09:02 · Ray (crew, toCoilBay) went through hat_pipe2 to (16.6, 22.5)
- L5 day 18 08:06 · Ray (crew, toCoilBay) went through hat_pipe2 to (16.6, 22.5)

### vehicleStuck (1)
- L8 day 30 07:40 · the flatbed (arrive) stopped 30 s at (-17.5, 15.3), waiting for people or the gate

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (126): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (87): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (113): wholeStep Danny (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #5 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #5 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #-1000
- wholeStep / mess2 (86): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.63 mess2 #-1000
- wholeStep / forkRamp (32): wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.04 -> 15.03,2.17 forkRamp #12
- wholeStep / mess3 (79): wholeStep Sheila (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #13 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #12 | wholeStep Sheila (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #13 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #12
- wholeStep / mess4 (44): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #1 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #1 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #4 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #1
- step / c22 (1): step Vic (work) -4.89,1.99 -> -5.03,1.83 in c22
- wholeStep / c22 (1): wholeStep Vic (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- arrive / c22 (1): arrive Frank (dropTruck2) -4.76,1.33 -> -5.00,1.60 in c22
- arrive / prack (1): arrive Pat (toBriefL) 8.52,2.84 -> 8.70,3.06 in prack
- wholeStep / prack (1): wholeStep Pat (toBriefL -> briefL, path 0) 8.52,2.84 -> 8.70,3.06 prack #3
- wholeStep / furnace (18): wholeStep Pietro (toFurnace -> furnace, path 0) -18.86,-8.06 -> -19.00,-9.30 furnace #23 | wholeStep Winston (toFurnace -> furnace, path 0) -21.51,-8.08 -> -21.40,-9.30 furnace #22 | wholeStep Pietro (toFurnace -> furnace, path 0) -18.86,-8.06 -> -19.00,-9.30 furnace #23 | wholeStep Winston (toFurnace -> furnace, path 0) -21.51,-8.08 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (11): wholeStep Pietro (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #23 | wholeStep Winston (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #22 | wholeStep Pietro (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #23 | wholeStep Winston (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #22

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

The game's own weather plan: judged against the Bible's minutes and days.

- Level 1: 33 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 35 game minutes (Bible target 40)
- Level 4: 39 game minutes (Bible target 40)
- Level 5: 55 game minutes (Bible target 50)
- Level 6: 44 game minutes (Bible target 40)
- Level 7: 51 game minutes (Bible target 50)
- Level 8: 49 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 13/13; L4 day 12: 13/13; L4 day 13: 13/13; L4 day 14: 12/13; L5 day 15: 14/15; L5 day 16: 16/17; L5 day 17: 17/17; L5 day 18: 17/17; L5 day 19: 16/17; L6 day 21: 16/18; L6 day 22: 16/18; L6 day 23: 17/18; L6 day 24: 16/18; L7 day 25: 18/20; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 19/20; L7 day 29: 19/20; L8 day 30: 22/23; L8 day 31: 22/23; L8 day 32: 23/24; L8 day 33: 24/25
- Issues raised: L3 die 1, powercut 13; L4 powercut 12, die 1; L5 powercut 15, roller 1, belt 1; L6 svcMill2 3, svcTool 1, svcPipe 8, powercut 9, svcSaw 1, die 1, roller 1; L7 svcPipe 10, powercut 13, svcMill2 4, svcTool 2, svcSaw 1, bearing 1; L8 powercut 14, svcPipe 7, svcTool 1, svcMill2 2, svcSaw 1, roller 1