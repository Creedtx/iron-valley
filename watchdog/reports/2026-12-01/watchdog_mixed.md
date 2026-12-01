# Watchdog report (mixed weather, Levels 1-8)

395788 game steps watched.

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
| No calls, walk-ins or lorries after the whistle | 3.3 / 5.1 | kept | 0 |
| No machine runs without its operator | 13.3 | kept | 0 |
| No machine runs at night | 3.1 | kept | 0 |
| No forklift moves at night | 3.1 | kept | 0 |
| Nobody floats or sinks | 19.1 | kept | 0 |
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

## Moves into or across a wall, by the code that made them

- wholeStep / c15 (96): wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.29,-1.73 -> -10.30,-2.00 c15 #1 | wholeStep Gus Mallory (undefined -> undefined, path 0) -9.08,-1.74 -> -9.10,-2.00 c15 #-1000 | wholeStep Wilf (lunch -> lunch, lunch eat, path 0) -9.61,-1.70 -> -9.70,-2.00 c15 #2 | wholeStep Alf (lunch -> lunch, lunch eat, path 0) -10.29,-1.74 -> -10.30,-2.00 c15 #1
- wholeStep / forkRamp (23): wholeStep Reggie (driving -> driving, path 0) 15.03,2.10 -> 15.03,2.17 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 14.94,2.12 -> 14.99,2.20 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 14.94,2.11 -> 14.99,2.21 forkRamp #12 | wholeStep Reggie (driving -> driving, path 0) 14.90,2.07 -> 14.94,2.16 forkRamp #12
- arrive / c22 (3): arrive Ron (work) -4.97,1.43 -> -5.23,1.58 in c22 | arrive Vic (waiting) -4.64,1.39 -> -4.77,1.58 in c22 | arrive Ted (waiting) -4.72,1.43 -> -5.00,1.60 in c22
- wholeStep / c22 (1): wholeStep Ron (work -> work, path 0) -4.97,1.43 -> -5.23,1.58 c22 #9
- wholeStep / furnace (10): wholeStep Norm (toFurnace -> furnace, path 0) -18.89,-8.08 -> -19.00,-9.30 furnace #23 | wholeStep Harry (toFurnace -> furnace, path 0) -21.51,-8.08 -> -21.40,-9.30 furnace #22 | wholeStep Harry (toFurnace -> furnace, path 0) -21.51,-8.08 -> -21.40,-9.30 furnace #22 | wholeStep Norm (toFurnace -> furnace, path 0) -18.88,-8.07 -> -19.00,-9.30 furnace #23
- wholeStep / c24 (1): wholeStep Kofi (work -> work) -5.45,-0.39 -> -0.85,4.36 c24 #13
- reverted / ? (1): reverted Ted (toRack2) 13.68,12.31 -> 14.32,12.43 wwPost13.85

## Documented deviations (on purpose, not counted)

- Level 3's cash goal is 35000 (the Bible: 24000): a pacing change written down in HANDOFF ("Goals changed from the Bible"; the Bible marks it VERIFY): $35,000 keeps Level 3 near its 40-minute target

## Pacing

The game's own weather plan: judged against the Bible's minutes and days.

- Level 1: 35 game minutes (Bible target 30)
- Level 2: 26 game minutes (Bible target 30)
- Level 3: 32 game minutes (Bible target 40)
- Level 4: 36 game minutes (Bible target 40)
- Level 5: 52 game minutes (Bible target 50)
- Level 6: 42 game minutes (Bible target 40)
- Level 7: 46 game minutes (Bible target 50)
- Level 8: 47 game minutes (Bible target 50)

## Kept records

- Pay days with everybody paid: L2 day 6, L3 day 10, L4 day 14, L5 day 19, L6 day 24, L7 day 29
- Crew at lunch at 12:15: L1 day 0: 2/2; L1 day 1: 2/2; L1 day 2: 2/2; L2 day 4: 5/5; L2 day 5: 5/5; L2 day 6: 5/5; L3 day 7: 7/8; L3 day 8: 6/8; L3 day 9: 7/8; L3 day 10: 7/8; L4 day 11: 10/13; L4 day 12: 10/13; L4 day 13: 10/13; L4 day 14: 10/13; L5 day 15: 11/15; L5 day 16: 12/17; L5 day 17: 13/17; L5 day 18: 13/17; L5 day 19: 13/17; L6 day 21: 13/18; L6 day 22: 13/18; L6 day 23: 13/18; L6 day 24: 13/18; L7 day 25: 14/20; L7 day 26: 13/20; L7 day 27: 14/20; L7 day 28: 14/20; L7 day 29: 14/20; L8 day 30: 16/23; L8 day 31: 16/23; L8 day 32: 16/24; L8 day 33: 16/25
- Issues raised: L3 die 3, bearing 1, powercut 9; L4 powercut 13, die 1; L5 roller 2, powercut 14, spring 1; L6 svcMill2 5, svcSaw 2, svcTool 2, bearing 3, powercut 10, svcPipe 3, svcSaw2 1; L7 svcMill2 4, svcPipe 6, svcTool 4, powercut 13, die 1, svcSaw 2; L8 die 1, powercut 10, svcMill2 4, svcTool 3, svcPipe 4, blade 1, svcSaw 2, svcSaw2 1