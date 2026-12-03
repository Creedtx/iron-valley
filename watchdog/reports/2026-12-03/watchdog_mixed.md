# Watchdog report (mixed weather, Levels 1-8)

403376 game steps watched.

| Rule | Bible | Result | Count |
|---|---|---|---|
| Nobody walks through a wall or fence | 1.2 | kept | 0 |
| Nobody stands inside a wall | 1.2 | BROKEN | 4 |
| The crew stay in the yard | 1.2 | kept | 0 |
| Mill Road is crossed on a zebra | 1.2 | kept | 0 |
| Nobody stands stuck on the way | 1.2 | kept | 0 |
| No vehicle stuck mid-route | 15.2 | kept | 0 |
| The yard empties within two minutes of the whistle | 3.3 | kept | 0 |
| No issue left open five minutes | 13.6 | kept | 0 |
| Nobody works an order before the boss has briefed it | 4.1 | kept | 0 |
| A contractor is on site only for his job | 1.2 | BROKEN | 2 |
| Visitors are gone when the gates shut | 3.3 | BROKEN | 11 |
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

### longStep (1)
- L3 day 7 15:25 · one game step took 576 ms (a visible freeze on a phone): nothing visible changed

### inWall (4)
- L5 day 15 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbN at (19.6, 20.5)
- L5 day 15 16:59 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.5)
- L5 day 16 07:03 · Ada Finch (visitor, -, walk) inside dock2kerbS at (19.6, 22.6)
- L5 day 16 07:06 · Ada Finch (visitor, -, walk) inside dock2kerbN at (19.6, 20.7)

### visitorAtNight (11)
- L5 day 16 16:59 · ada still in sight after the gates shut, at (19.6, 19.6)
- L5 day 16 16:59 · vera still in sight after the gates shut, at (17.5, 19.7)
- L5 day 17 16:59 · ada still in sight after the gates shut, at (19.6, 19.6)
- L5 day 17 16:59 · vera still in sight after the gates shut, at (17.5, 19.7)
- L5 day 18 16:59 · ada still in sight after the gates shut, at (19.6, 19.6)
- L5 day 18 16:59 · vera still in sight after the gates shut, at (17.5, 19.7)
- L5 day 19 16:59 · ada still in sight after the gates shut, at (19.6, 19.6)
- L5 day 19 16:59 · vera still in sight after the gates shut, at (17.5, 19.7)
- L5 day 20 16:59 · ada still in sight after the gates shut, at (19.6, 19.6)
- L5 day 20 16:59 · vera still in sight after the gates shut, at (17.5, 19.7)

### idleContractor (2)
- L6 day 21 09:07 · the contractor (refitBuilder) has been leaving for a minute at (-18.2, 4.4)
- L8 day 33 07:57 · the contractor (storeBuilder) has been leaving for a minute at (-9.0, -12.7)

## Moves into or across a wall, by the code that made them

- wholeStep / c15 (96): wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.29,-1.73 -> -10.30,-2.00 c15 #1 | wholeStep Gus Mallory (undefined -> undefined, path 0) -9.08,-1.74 -> -9.10,-2.00 c15 #-1000 | wholeStep Wilf (lunch -> lunch, lunch eat, path 0) -9.61,-1.70 -> -9.70,-2.00 c15 #2 | wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.29,-1.74 -> -10.30,-2.00 c15 #1
- wholeStep / forkRamp (21): wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 14.78,2.10 -> 14.79,2.13 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 14.90,2.06 -> 14.94,2.15 forkRamp #12
- step / coilBay (2): step Alf (toBriefL) 10.27,-3.20 -> 10.38,-3.03 in coilBay | step Alf (toBriefL) 10.16,-1.06 -> 10.36,-0.95 in coilBay
- wholeStep / coilBay (2): wholeStep Alf (toBriefL -> toBriefL, path 1) 10.27,-3.20 -> 10.38,-3.03 coilBay #1 | wholeStep Alf (toBriefL -> toBriefL, path 1) 10.16,-1.06 -> 10.36,-0.95 coilBay #1
- wholeStep / dock2kerbN (2): wholeStep Ada Finch (undefined -> undefined) 19.60,20.50 -> 19.60,20.55 dock2kerbN #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,20.75 -> 19.60,20.71 dock2kerbN #-1006
- wholeStep / dock2kerbS (2): wholeStep Ada Finch (undefined -> undefined) 19.60,22.41 -> 19.60,22.45 dock2kerbS #-1006 | wholeStep Ada Finch (undefined -> undefined) 19.60,22.69 -> 19.60,22.64 dock2kerbS #-1006
- arrive / c22 (3): arrive Sheila (work) -4.97,1.43 -> -5.23,1.58 in c22 | arrive Mohan (waiting) -4.66,1.39 -> -4.77,1.58 in c22 | arrive Pietro (toCoilDrop) -4.86,1.45 -> -5.00,1.60 in c22
- wholeStep / c22 (1): wholeStep Sheila (work -> work, path 0) -4.97,1.43 -> -5.23,1.58 c22 #9
- arrive / prack (2): arrive Carlos (toBriefL) 8.47,2.87 -> 8.70,3.06 in prack | arrive Alf (toBriefL) 8.20,2.74 -> 8.23,3.10 in prack
- wholeStep / prack (2): wholeStep Carlos (toBriefL -> briefL, path 0) 8.47,2.87 -> 8.70,3.06 prack #3 | wholeStep Alf (toBriefL -> briefL, path 0) 8.20,2.74 -> 8.23,3.10 prack #1
- wholeStep / furnace (10): wholeStep Winston (toFurnace -> furnace, path 0) -18.88,-8.07 -> -19.00,-9.30 furnace #23 | wholeStep Vic (toFurnace -> furnace, path 0) -21.51,-8.08 -> -21.40,-9.30 furnace #22 | wholeStep Vic (toFurnace -> furnace, path 0) -21.51,-8.08 -> -21.40,-9.30 furnace #22 | wholeStep Winston (toFurnace -> furnace, path 0) -18.88,-8.07 -> -19.00,-9.30 furnace #23
- reverted / ? (1): reverted Ron (toPFeed2) 13.63,12.32 -> 14.32,12.43 wwPost13.85

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

The game's own weather plan: judged against the Bible's minutes and days.

- Level 1: 36 game minutes (Bible target 30)
- Level 2: 30 game minutes (Bible target 30)
- Level 3: 34 game minutes (Bible target 40)
- Level 4: 37 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 51 game minutes (Bible target 50)
- Level 8: 47 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 7/8; L3 day 8: 7/8; L3 day 9: 7/8; L3 day 10: 7/8; L4 day 11: 10/13; L4 day 12: 10/13; L4 day 13: 10/13; L4 day 14: 10/13; L5 day 15: 11/15; L5 day 16: 13/17; L5 day 17: 13/17; L5 day 18: 13/17; L5 day 19: 13/17; L6 day 21: 13/18; L6 day 22: 13/18; L6 day 23: 13/18; L6 day 24: 13/18; L7 day 25: 14/20; L7 day 26: 14/20; L7 day 27: 14/20; L7 day 28: 14/20; L7 day 29: 14/20; L8 day 30: 16/23; L8 day 31: 16/23; L8 day 32: 16/24; L8 day 33: 16/25
- Issues raised: L3 die 2, powercut 11; L4 powercut 12; L5 powercut 16; L6 svcPipe 9, svcMill2 4, powercut 9, svcSaw 1; L7 powercut 14, svcSaw 2, svcPipe 9, svcMill2 4, svcTool 2, die 1, bearing 1; L8 svcPipe 9, powercut 12, svcMill2 3, svcTool 2, belt 1, svcSaw 1