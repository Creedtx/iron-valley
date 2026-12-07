# Watchdog report (wet weather, Levels 1-8)

455880 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | BROKEN | 1 |
| Nobody stands inside a wall | 1.2 | BROKEN | 58 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 4 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | BROKEN | 2 |
| A contractor is on site only for his job | 1.2 | kept | 0 |
| Visitors are gone when the gates shut | 3.3 | BROKEN | 5 |
| No game step long enough to freeze the screen | 22.1 | BROKEN | 2 |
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

### inWall (58)
- L4 day 14 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 15 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 16 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 17 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 18 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L5 day 18 07:00 · Pietro (crew, arrive, idle) inside solid25 at (9.4, 13.4)
- L5 day 18 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbN at (19.6, 20.5)
- L5 day 18 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.5)
- L5 day 19 07:00 · Pietro (crew, arrive, idle) inside solid25 at (9.4, 13.4)
- L5 day 19 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (10.0, 13.4)

### stuck (4)
- L4 day 14 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall
- L4 day 15 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall
- L4 day 16 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall
- L4 day 17 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall

### visitorAtNight (5)
- L4 day 14 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L4 day 15 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L4 day 16 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L4 day 17 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L6 day 26 16:59 · gus still in sight after the gates shut, at (3.5, -0.3)

### throughWall (1)
- L4 day 16 08:54 · Alf (crew, brief) went through hat_saw to (-0.5, 4.9)

### briefFirst (2)
- L4 day 16 12:14 · loading the lorry for order #44 (Mill Road Farm) before anybody briefed it: the forklift (cratesTruck)
- L7 day 32 09:45 · loading the lorry for order #145 (Hollis Reed Wholesale) before anybody briefed it: the forklift (cratesTruck)

### longStep (2)
- L8 day 34 12:30 · one game step took 486 ms (a visible freeze on a phone): nothing visible changed
- L8 day 36 12:30 · one game step took 693 ms (a visible freeze on a phone): nothing visible changed

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (140): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (95): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000
- wholeStep / mess1 (117): wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #4
- wholeStep / mess2 (95): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / forkRamp (31): wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.19 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.22 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.05 -> 15.03,2.16 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.05 -> 15.03,2.17 forkRamp #12
- wholeStep / stall (2): wholeStep Rusty Pike (undefined -> undefined) -19.50,11.25 -> -19.50,12.42 stall #-1016 | wholeStep Rusty Pike (undefined -> undefined) -19.45,11.17 -> -19.50,12.42 stall #-1016
- wholeStep / mess3 (83): wholeStep Ted (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #10 | wholeStep Ted (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #10 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12 | wholeStep Ted (lunch -> lunch, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #10
- wholeStep / dock2kerbN (2): wholeStep Ada Finch (undefined -> undefined) 19.60,20.50 -> 19.60,20.55 dock2kerbN #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,20.75 -> 19.60,20.71 dock2kerbN #-1006
- wholeStep / dock2kerbS (2): wholeStep Ada Finch (undefined -> undefined) 19.60,22.44 -> 19.60,22.48 dock2kerbS #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,22.69 -> 19.60,22.64 dock2kerbS #-1006
- wholeStep / mess4 (49): wholeStep Pietro (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #14 | wholeStep Pietro (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #14 | wholeStep Ted (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #10 | wholeStep Ted (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #10
- step / c22 (1): step Harry (work) -4.89,1.99 -> -5.03,1.83 in c22
- wholeStep / c22 (1): wholeStep Harry (work -> work, path 1) -4.89,1.99 -> -5.03,1.83 c22 #9
- arrive / c22 (1): arrive Ted (toUnload) -4.84,1.41 -> -5.00,1.60 in c22
- arrive / c79 (1): arrive Alf (toBriefL) -5.92,4.81 -> -6.06,4.60 in c79
- wholeStep / c79 (1): wholeStep Alf (toBriefL -> briefL, path 0) -5.92,4.81 -> -6.06,4.60 c79 #1
- wholeStep / furnace (22): wholeStep Ray (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Maureen (toFurnace -> furnace, path 0) -18.77,-8.06 -> -19.00,-9.30 furnace #23 | wholeStep Ray (toFurnace -> furnace, path 0) -21.63,-8.05 -> -21.40,-9.30 furnace #22 | wholeStep Maureen (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23
- wholeStep / mess5 (15): wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #12 | wholeStep Maureen (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #23 | wholeStep Maureen (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #23 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #12
- wholeStep / solid28 (4): wholeStep Carlos (driving8 -> driving8, path 0) -14.80,-12.27 -> -14.80,-12.47 solid28 #25 | wholeStep Carlos (driving8 -> driving8, path 0) -14.80,-12.28 -> -14.80,-12.47 solid28 #25 | wholeStep Carlos (driving8 -> driving8, path 0) -14.80,-12.28 -> -14.80,-12.47 solid28 #25 | wholeStep Carlos (driving8 -> driving8, path 0) -14.80,-12.28 -> -14.80,-12.47 solid28 #25

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced wet weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 45 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 44 game minutes (Bible target 40)
- Level 4: 53 game minutes (Bible target 40)
- Level 5: 53 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 55 game minutes (Bible target 50)
- Level 8: 55 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L1 day 4, L2 day 7, L3 day 11, L4 day 16, L5 day 22, L6 day 27, L7 day 32, L8 day 38
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L1 day 3: 2/2; L1 day 4: 2/2; L2 day 5: 5/5; L2 day 6: 5/5; L2 day 7: 5/5; L3 day 8: 8/8; L3 day 9: 7/8; L3 day 10: 8/8; L3 day 11: 8/8; L4 day 13: 12/13; L4 day 14: 13/13; L4 day 15: 13/13; L4 day 16: 12/13; L4 day 17: 13/13; L5 day 18: 14/15; L5 day 19: 17/17; L5 day 20: 17/17; L5 day 21: 16/17; L5 day 22: 17/17; L6 day 24: 17/18; L6 day 25: 17/18; L6 day 26: 17/18; L6 day 27: 17/18; L7 day 28: 18/20; L7 day 29: 19/20; L7 day 30: 19/20; L7 day 31: 19/20; L7 day 32: 19/20; L8 day 34: 22/23; L8 day 35: 22/23; L8 day 36: 23/24; L8 day 37: 24/25; L8 day 38: 23/25
- Issues raised: L3 die 3, powercut 11, bearing 1; L4 powercut 14, blade 1, spring 1; L5 powercut 16, roller 2; L6 svcTool 1, svcMill2 3, powercut 11, svcPipe 7, svcSaw 1, bearing 1; L7 powercut 15, svcMill2 4, svcTool 2, svcPipe 9, svcSaw 1, roller 1, belt 1; L8 svcPipe 10, powercut 11, svcMill2 4, die 1, svcSaw 2, svcTool 1, blade 1, svcSaw2 1