# Watchdog report (snow weather, Levels 1-8)

425944 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | BROKEN | 1 |
| Nobody stands inside a wall | 1.2 | BROKEN | 37 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 3 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | BROKEN | 3 |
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

### briefFirst (3)
- L4 day 11 13:17 · loading the lorry for order #32 (Mill Road Farm) before anybody briefed it: the forklift (cratesTruck)
- L5 day 15 14:44 · loading the lorry for order #44 (Mill Road Farm) before anybody briefed it: the forklift (cratesTruck)
- L8 day 36 08:52 · loading the lorry for order #173 (Hollis Reed Wholesale) before anybody briefed it: the forklift (cratesTruck)

### inWall (37)
- L4 day 12 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 13 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 14 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 15 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L5 day 15 07:00 · Les (crew, arrive, idle) inside solid25 at (9.4, 13.4)
- L5 day 15 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbN at (19.6, 20.5)
- L5 day 15 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.5)
- L5 day 16 07:00 · Les (crew, arrive, idle) inside solid25 at (9.4, 13.4)
- L5 day 16 07:03 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.6)
- L5 day 16 07:06 · Ada Finch (visitor, -, walk) inside dock2kerbN at (19.6, 20.7)

### stuck (3)
- L4 day 12 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall
- L4 day 13 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall
- L4 day 14 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall

### visitorAtNight (5)
- L4 day 12 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L4 day 13 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L4 day 14 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L5 day 20 16:59 · gus still in sight after the gates shut, at (5.2, -2.2)
- L7 day 31 16:59 · gus still in sight after the gates shut, at (5.2, -2.2)

### throughWall (1)
- L5 day 16 15:23 · Kofi (crew, toCoilBay) went through hat_pipe2 to (16.6, 22.5)

### longStep (2)
- L7 day 29 12:30 · one game step took 506 ms (a visible freeze on a phone): nothing visible changed
- L8 day 33 12:30 · one game step took 619 ms (a visible freeze on a phone): nothing visible changed

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (135): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (93): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (118): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #4 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #-1000
- wholeStep / mess2 (100): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000
- wholeStep / stall (2): wholeStep Rusty Pike (undefined -> undefined) -19.50,11.25 -> -19.50,12.42 stall #-1016 | wholeStep Rusty Pike (undefined -> undefined) -19.50,11.26 -> -19.50,12.42 stall #-1016
- wholeStep / forkRamp (28): wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.08 -> 15.03,2.15 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.09 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.05 -> 15.03,2.14 forkRamp #12
- wholeStep / mess3 (81): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Jean (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #3 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000
- wholeStep / dock2kerbN (2): wholeStep Ada Finch (undefined -> undefined) 19.60,20.50 -> 19.60,20.55 dock2kerbN #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,20.75 -> 19.60,20.71 dock2kerbN #-1006
- wholeStep / dock2kerbS (2): wholeStep Ada Finch (undefined -> undefined) 19.60,22.42 -> 19.60,22.46 dock2kerbS #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,22.69 -> 19.60,22.64 dock2kerbS #-1006
- wholeStep / mess4 (54): wholeStep Jean (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #3 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #1 | wholeStep Jean (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #3 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #1
- step / c22 (1): step Sheila (work) -4.90,2.01 -> -5.03,1.84 in c22
- wholeStep / c22 (1): wholeStep Sheila (work -> work, path 1) -4.90,2.01 -> -5.03,1.84 c22 #9
- arrive / c22 (1): arrive Pietro (dropTruck2) -4.85,1.45 -> -5.00,1.60 in c22
- reverted / ? (1): reverted Rusty Pike (undefined) 3.47,11.93 -> 3.25,10.98 leaf0_3
- wholeStep / furnace (22): wholeStep Ray (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Carlos (toFurnace -> furnace, path 0) -18.77,-8.05 -> -19.00,-9.30 furnace #23 | wholeStep Carlos (toFurnace -> furnace, path 0) -18.77,-8.04 -> -19.00,-9.30 furnace #23 | wholeStep Ray (toFurnace -> furnace, path 0) -21.63,-8.06 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (12): wholeStep Les (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #14 | wholeStep Les (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #14 | wholeStep Kofi (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #17 | wholeStep Pietro (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #10
- wholeStep / solid28 (3): wholeStep Mohan (driving8 -> driving8, path 0) -14.80,-12.28 -> -14.80,-12.47 solid28 #25 | wholeStep Mohan (driving8 -> driving8, path 0) -14.80,-12.28 -> -14.80,-12.47 solid28 #25 | wholeStep Mohan (driving8 -> driving8, path 0) -14.80,-12.28 -> -14.80,-12.47 solid28 #25

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

Forced snow weather all day, every day (a stress test): times are shown, not judged.

- Level 1: 35 game minutes (Bible target 30)
- Level 2: 27 game minutes (Bible target 30)
- Level 3: 38 game minutes (Bible target 40)
- Level 4: 40 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 62 game minutes (Bible target 50)
- Level 8: 54 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29, L8 day 36
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 12/13; L4 day 12: 12/13; L4 day 13: 13/13; L4 day 14: 13/13; L5 day 15: 14/15; L5 day 16: 17/17; L5 day 17: 17/17; L5 day 18: 17/17; L5 day 19: 17/17; L6 day 21: 17/18; L6 day 22: 17/18; L6 day 23: 16/18; L6 day 24: 17/18; L7 day 25: 19/20; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 19/20; L7 day 29: 19/20; L7 day 30: 19/20; L8 day 32: 21/23; L8 day 33: 22/23; L8 day 34: 23/24; L8 day 35: 23/25; L8 day 36: 23/25
- Issues raised: L3 die 1, spring 2, powercut 10; L4 powercut 13, blade 1; L5 powercut 12, roller 1, die 2, bearing 1; L6 svcPipe 8, svcMill2 3, powercut 10, roller 1, svcSaw 1, bearing 1; L7 svcPipe 11, bearing 1, powercut 16, svcMill2 5, roller 2, svcSaw 1, svcTool 1, die 1; L8 svcPipe 9, powercut 12, svcTool 2, svcMill2 3, svcSaw 2, bearing 2