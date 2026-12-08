# Watchdog report (snow weather, Levels 1-8)

569083 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | kept | 0 |
| Nobody stands inside a wall | 1.2 | kept | 0 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 1 |
| No vehicle stuck mid-route | 15.2 | BROKEN | 1 |
| The yard empties within two minutes of the whistle | 3.3 | BROKEN | 14 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | kept | 0 |
| A contractor is on site only for his job | 1.2 | kept | 0 |
| Visitors are gone when the gates shut | 3.3 | BROKEN | 14 |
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

### stuck (1)
- L2 day 4 09:31 · Vera Lind (visitor, -) at (-8.3, 13.9) for 20 s, heading for (5.0, 13.9), next (-7.6, 10.6) 4 pts · wall ahead saleSign2

### vehicleStuck (1)
- L2 day 4 09:39 · the lorry (arrive) stopped 30 s at (-11.9, 15.3), waiting for people or the gate

### lateShut (14)
- L2 day 4 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L2 day 5 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L2 day 6 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L2 day 7 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L2 day 8 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L2 day 9 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L3 day 10 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L3 day 11 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L3 day 12 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive
- L3 day 13 16:59 · the gates shut by the 120 s fail-safe; still out: lorry arrive

### visitorAtNight (14)
- L2 day 4 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L2 day 5 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L2 day 6 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L2 day 7 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L2 day 8 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L2 day 9 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L3 day 10 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L3 day 11 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L3 day 12 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)
- L3 day 13 16:59 · vera still in sight after the gates shut, at (-8.3, 13.9)

### afterHours (1)
- L6 day 30 16:59 · a call from Kerr & Sons at 16:59

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (170): wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #-1000 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (117): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (149): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000
- wholeStep / mess2 (113): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / forkRamp (23): wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.17 forkRamp #13 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.17 forkRamp #13 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.07 -> 15.03,2.15 forkRamp #13 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.07 -> 15.03,2.15 forkRamp #13
- wholeStep / mess3 (84): wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #11 | wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #11 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #13 | wholeStep Frank (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #11
- wholeStep / mess4 (57): wholeStep Maureen (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #14 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #4 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #4 | wholeStep Maureen (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #14
- step / coilBay (1): step Alf (toBriefL) 11.13,-3.69 -> 11.00,-3.53 in coilBay
- wholeStep / coilBay (1): wholeStep Alf (toBriefL -> toBriefL, path 1) 11.13,-3.69 -> 11.00,-3.53 coilBay #1
- arrive / c22 (1): arrive Alf (patrolWait) -4.73,1.45 -> -5.00,1.60 in c22
- step / c22 (1): step Pietro (work) -4.89,1.99 -> -5.03,1.83 in c22
- wholeStep / c22 (1): wholeStep Pietro (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- arrive / prack (1): arrive Ray (toBriefL) 8.53,2.84 -> 8.70,3.06 in prack
- wholeStep / prack (1): wholeStep Ray (toBriefL -> briefL, path 0) 8.53,2.84 -> 8.70,3.06 prack #3
- wholeStep / furnace (22): wholeStep Carlos (toFurnace -> furnace, path 0) -21.63,-8.04 -> -21.40,-9.30 furnace #22 | wholeStep Les (toFurnace -> furnace, path 0) -18.77,-8.05 -> -19.00,-9.30 furnace #23 | wholeStep Les (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Carlos (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (14): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #1 | wholeStep Tommy (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #20 | wholeStep Tommy (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #20 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #1

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced snow weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 34 game minutes (Bible target 30)
- Level 2: 66 game minutes (Bible target 30), not finished
- Level 3: 88 game minutes (Bible target 40), not finished
- Level 4: 58 game minutes (Bible target 40)
- Level 5: 53 game minutes (Bible target 50)
- Level 6: 41 game minutes (Bible target 40)
- Level 7: 77 game minutes (Bible target 50)
- Level 8: 54 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 13, L4 day 21, L5 day 28, L6 day 33, L7 day 38, L8 day 46
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 1/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L2 day 7: 5/5; L2 day 8: 5/5; L2 day 9: 5/5; L3 day 10: 8/8; L3 day 11: 8/8; L3 day 12: 8/8; L3 day 13: 8/8; L3 day 14: 8/8; L3 day 15: 8/8; L3 day 16: 8/8; L4 day 18: 10/10; L4 day 19: 12/13; L4 day 20: 13/13; L4 day 21: 13/13; L4 day 22: 12/13; L4 day 23: 12/13; L5 day 24: 13/15; L5 day 25: 17/17; L5 day 26: 16/17; L5 day 27: 17/17; L5 day 28: 17/17; L6 day 30: 17/18; L6 day 31: 17/18; L6 day 32: 17/18; L6 day 33: 17/18; L7 day 34: 19/20; L7 day 35: 19/20; L7 day 36: 18/20; L7 day 37: 19/20; L7 day 38: 19/20; L7 day 39: 19/20; L7 day 40: 19/20; L8 day 42: 22/23; L8 day 43: 22/23; L8 day 44: 23/24; L8 day 45: 24/25; L8 day 46: 23/25
- Issues raised: L3 powercut 25; L4 powercut 15, die 1, spring 2, blade 1, bearing 1; L5 powercut 13, bearing 2, die 1; L6 svcPipe 8, svcMill2 4, powercut 13, svcSaw 1; L7 powercut 22, svcPipe 15, bearing 1, svcMill2 5, svcTool 2, svcSaw 1, die 1; L8 powercut 17, svcPipe 10, svcMill2 4, svcSaw 1