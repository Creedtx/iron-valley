# Watchdog report (mixed weather, Levels 1-8)

405198 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | BROKEN | 1 |
| Nobody stands inside a wall | 1.2 | BROKEN | 55 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | BROKEN | 1 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | BROKEN | 3 |
| A contractor is on site only for his job | 1.2 | kept | 0 |
| Visitors are gone when the gates shut | 3.3 | BROKEN | 2 |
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

### stuck (1)
- L4 day 11 16:59 · Rusty Pike (visitor, -) at (-19.5, 12.1) for 20 s, heading for (5.0, 13.9), next (-19.5, 10.6) 11 pts · wall ahead stall

### visitorAtNight (2)
- L4 day 11 16:59 · rusty still in sight after the gates shut, at (-19.5, 12.1)
- L5 day 20 16:59 · gus still in sight after the gates shut, at (5.2, -2.2)

### inWall (55)
- L4 day 12 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 13 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 14 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L4 day 15 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (9.4, 13.4)
- L5 day 15 07:00 · Les (crew, arrive, idle) inside solid25 at (9.4, 13.4)
- L5 day 15 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbN at (19.6, 20.5)
- L5 day 15 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.5)
- L5 day 16 07:00 · Les (crew, arrive, idle) inside solid25 at (9.4, 13.4)
- L5 day 16 07:00 · Gus Mallory (visitor, -, idle) inside solid25 at (10.0, 13.4)
- L5 day 16 07:03 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.6)

### briefFirst (3)
- L4 day 13 10:32 · loading the lorry for order #36 (Hartley Hardware) before anybody briefed it: the forklift (cratesTruck)
- L4 day 14 13:58 · loading the lorry for order #40 (Ashby Bottling) before anybody briefed it: the forklift (cratesTruck)
- L7 day 29 10:29 · loading the lorry for order #142 (Hollis Reed Wholesale) before anybody briefed it: the forklift (cratesTruck)

### throughWall (1)
- L5 day 16 15:53 · Sheila (crew, toCoilBay) went through hat_pipe2 to (16.6, 22.5)

### longStep (1)
- L8 day 34 12:30 · one game step took 492 ms (a visible freeze on a phone): nothing visible changed

## Moves into or across a wall, by the code that made them

- wholeStep / mess0 (130): wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -7.85,-3.44 -> -7.85,-3.51 mess0 #-1000 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-4.76 -> -7.27,-4.69 mess0 #2 | wholeStep Alf (lunch -> lunch, lunch sit, path 0) -7.85,-4.76 -> -7.85,-4.69 mess0 #1
- wholeStep / c15 (90): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #-1000 | wholeStep Danny (lunch -> lunch, lunch sit, path 0) -10.30,-1.89 -> -10.30,-1.91 c15 #5
- wholeStep / mess1 (113): wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #4 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -7.27,-5.39 -> -7.27,-5.46 mess1 #2 | wholeStep Bert (lunch -> lunch, lunch sit, path 0) -7.85,-5.39 -> -7.85,-5.46 mess1 #4
- wholeStep / mess2 (96): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.69 mess2 #-1000 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-4.76 -> -9.07,-4.63 mess2 #-1000
- wholeStep / stall (3): wholeStep Rusty Pike (undefined -> undefined) -19.50,11.26 -> -19.50,12.42 stall #-1016 | wholeStep Rusty Pike (undefined -> undefined) -19.50,11.26 -> -19.50,12.42 stall #-1016 | wholeStep Rusty Pike (undefined -> undefined) -19.50,11.26 -> -19.50,12.42 stall #-1016
- wholeStep / forkRamp (32): wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.11 -> 15.03,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.06 -> 15.03,2.18 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.12 -> 15.03,2.23 forkRamp #12
- wholeStep / mess3 (77): wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12 | wholeStep Gus Mallory (undefined -> undefined, lunch sit, path 0) -9.07,-5.39 -> -9.07,-5.46 mess3 #-1000 | wholeStep Reggie (lunch -> lunch, lunch sit, path 0) -8.49,-5.39 -> -8.49,-5.46 mess3 #12
- arrive / hat (1): arrive Alf (toBrief) 0.15,4.68 -> -0.05,4.86 in hat_saw
- wholeStep / ? (1): wholeStep Alf (toBrief -> brief, path 0) 0.15,4.68 -> -0.05,4.86 hat_saw #1
- wholeStep / dock2kerbN (2): wholeStep Ada Finch (undefined -> undefined) 19.60,20.50 -> 19.60,20.55 dock2kerbN #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,20.75 -> 19.60,20.71 dock2kerbN #-1006
- wholeStep / dock2kerbS (2): wholeStep Ada Finch (undefined -> undefined) 19.60,22.41 -> 19.60,22.46 dock2kerbS #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,22.69 -> 19.60,22.64 dock2kerbS #-1006
- wholeStep / mess4 (49): wholeStep Harry (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #7 | wholeStep Sheila (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #17 | wholeStep Harry (lunch -> lunch, lunch sit, path 0) -10.29,-4.76 -> -10.29,-4.69 mess4 #7 | wholeStep Sheila (lunch -> lunch, lunch sit, path 0) -9.71,-4.76 -> -9.71,-4.69 mess4 #17
- step / c22 (1): step Ron (work) -4.89,1.99 -> -5.02,1.83 in c22
- wholeStep / c22 (1): wholeStep Ron (work -> work, path 1) -4.89,1.99 -> -5.02,1.83 c22 #9
- arrive / c22 (1): arrive Jean (dropTruck2) -4.77,1.43 -> -5.00,1.60 in c22
- reverted / ? (1): reverted Rusty Pike (undefined) 3.47,11.93 -> 3.25,10.98 leaf0_3
- wholeStep / furnace (22): wholeStep Maureen (toFurnace -> furnace, path 0) -21.54,-8.06 -> -21.40,-9.30 furnace #22 | wholeStep Carlos (toFurnace -> furnace, path 0) -18.86,-8.06 -> -19.00,-9.30 furnace #23 | wholeStep Carlos (toFurnace -> furnace, path 0) -18.89,-8.08 -> -19.00,-9.30 furnace #23 | wholeStep Maureen (toFurnace -> furnace, path 0) -21.54,-8.06 -> -21.40,-9.30 furnace #22
- wholeStep / mess5 (15): wholeStep Jean (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #10 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #2 | wholeStep Wilf (lunch -> lunch, lunch sit, path 0) -9.71,-5.39 -> -9.71,-5.46 mess5 #2 | wholeStep Jean (lunch -> lunch, lunch sit, path 0) -10.29,-5.39 -> -10.29,-5.46 mess5 #10
- wholeStep / solid28 (5): wholeStep Kofi (driving8 -> driving8, path 0) -14.80,-12.08 -> -14.80,-12.28 solid28 #25 | wholeStep Kofi (driving8 -> driving8, path 0) -14.80,-12.08 -> -14.80,-12.28 solid28 #25 | wholeStep Kofi (driving8 -> driving8, path 0) -14.80,-12.08 -> -14.80,-12.28 solid28 #25 | wholeStep Kofi (driving8 -> driving8, path 0) -14.80,-12.08 -> -14.80,-12.28 solid28 #25
- arrive / c53 (1): arrive Alf (toBriefL) 10.09,5.04 -> 10.31,5.19 in c53
- wholeStep / c53 (1): wholeStep Alf (toBriefL -> briefL, path 0) 10.09,5.04 -> 10.31,5.19 c53 #1

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

The game's own weather plan: judged against the Bible's minutes and days.

- Level 1: 32 game minutes (Bible target 30)
- Level 2: 26 game minutes (Bible target 30)
- Level 3: 35 game minutes (Bible target 40)
- Level 4: 40 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 46 game minutes (Bible target 50)
- Level 8: 55 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29, L8 day 34
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 8/8; L3 day 8: 8/8; L3 day 9: 8/8; L3 day 10: 8/8; L4 day 11: 13/13; L4 day 12: 13/13; L4 day 13: 13/13; L4 day 14: 12/13; L5 day 15: 14/15; L5 day 16: 15/15; L5 day 17: 17/17; L5 day 18: 16/17; L5 day 19: 16/17; L6 day 21: 17/18; L6 day 22: 17/18; L6 day 23: 16/18; L6 day 24: 17/18; L7 day 25: 19/20; L7 day 26: 19/20; L7 day 27: 19/20; L7 day 28: 19/20; L7 day 29: 19/20; L8 day 30: 22/23; L8 day 31: 22/23; L8 day 32: 23/24; L8 day 33: 24/25; L8 day 34: 24/25
- Issues raised: L3 die 1, powercut 11, spring 1; L4 bearing 1, powercut 10, spring 1; L5 powercut 11, roller 3, die 1; L6 svcMill2 3, svcPipe 9, svcSaw 1, powercut 12, die 1; L7 svcSaw 2, svcPipe 8, svcTool 2, powercut 14, svcMill2 3; L8 powercut 17, svcPipe 9, svcMill2 4, svcTool 2, svcSaw 2, svcSaw2 1