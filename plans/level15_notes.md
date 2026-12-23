# Level 15 build notes (working paper, build 0.66)

Rules: Bible lines "Level 15 - Industrial Group" and 16.7; maps `level15_plan.png`, `level15_ironhill.png`; spec `act4_build_spec.md`.

## Files
- `game/research15.js` (done, tested by `tools/research15.mjs`): the four paths, points, costs, effects, payback.
- `game/level15.js`, `game/cards15.js`: hang on Levels 13 and 14 the way 14 hangs on 13 (`X.ext`, `X.HALL`, `SRC`, `DST`, `FORK`, `NODE`, `LINK`, `JOB`, `POSTS`).
- Models written, not baked: `bigtom_hd`, `ironhill_hd`, `p15halls_hd`, `p15mach_hd`, `p15power_hd`, `p15hill_hd`.

## Days (Mon 14 - Mon 21 April 1980)
Mon research office, two engineers, first path, Peg Rourke at plant 1 · Tue first Big Tom, to the tank hall · Wed track shop, turret line ·
Thu first Ironhill, the owner lowers the turret; downpour; course open from the afternoon · Fri course, a thrown track, pay day · Mon power station, first train of tanks.

## Flow
| Thing | From | Time, people | Goes to |
|---|---|---|---|
| Big Tom | engine, 6 beams, 2 parts | 75 s, vehicle hall, 3 | lift pad (-8.6, 66.4), ten-tonne lift, then over the bridge to the buyer; no. 1 stays in the tank hall, no. 2 on Ironhill |
| Tank hull | 8 plates | 60 s, robot weld cell (shared with the Tarn's hull) | tank hall |
| Turret | 4 plates, 2 parts | 45 s, turret jig, 2 | tank hall |
| Track set | 4 beams, 6 parts | 40 s, track bench, 2 | tank hall |
| Ironhill | hull, turret, tracks, 2 engines | 120 s, tank hall, 4 | low-loader, Ironhill Lane, course 40 s, ramp, flat wagons, four to a train |

## Things that must not be forgotten
- Level 14's waiting places 8 and 9 (x -10.4 and -6.9) are the lift pad: shut them in `slotOk`, and clear all waiting Tarns in the fifteen months' skip.
- The robot weld cell makes two kinds of hull: by need, never one kind while the other is short.
- Precision parts are the bottle-neck again: engines, turrets, tracks, Toms and Tarns share them. Share by need, as `X.keepG` does.
- The ring road's lock, the patches `ZN` and `JN`, `X.outQ`, `X.westQ`: every new vehicle takes them. The low-loader waits at the crossing for the train.
- No tank ever drives on a public road. Nothing can be fired; the gun has its muzzle cover on.
- Mud and thrown tracks must never stop the tenth tank passing on Monday.
- The last half metre of every walk is straight (sitekit): keep it so.
- A call to a driver is as early as the walk takes; nobody keeps a call over the night.
- Money is about 15% short of $600M on paper: tune with prices in the pacing runs, never with the goal.
