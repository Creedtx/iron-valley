# The Ashford Trust, Level 14: the Trust School (build 0.77)
Approved by the owner with `plans/trust_plan.png` (26 Dec 2026): two classrooms by day, evening classes for the works at night, a playground outside the drive, $18,000,000, "cheaper, quicker training".
Go-ahead on 28 Dec 2026, together with "a good name is worth up to 15 %" of 0.76, which stays.

## What was measured first (saves of the long plays, Level 13 to 16)
- One worker level costs $1,540 at worker level 6 and the works has a hundred million in the bank: a lower price alone would not be felt.
- A loader earns about 130 experience a day and needs 1,093 for the next level: eight days. Mechanics, helpers and clerks earn 0 to 60 a day: they hardly ever move up. Experience is what is short, so the evening class gives that.

## One work (`works.js`, `own:1`)
- `school14`, needs `disp10`, Level 14, $18,000,000. Ground x 78.0-91.4, z 30.4-38.0: in line with the other houses (the map drew z 30.2-38.9; so there is a way round behind it, as behind the hospital).
- In the last third of the work the playground, the path and the railings appear, one after the other.

## The house and the yard
- **Cloakroom** in the middle of the north side (x 83.4-86.0, z 30.4-32.9): front door, pegs with small coats, a door to each classroom. The bell in a turret on the roof; it swings when it rings.
- **Two classrooms**, nine desks each, facing the blackboard on the north wall: the camera reads the board, the teacher faces the camera. The board changes with the lesson. West: Mr. Alder and the older ones. East: Miss Penhale and the younger ones, a piano, a nature table.
- **Playground** x 77.6-91.8, z 20.6-28.95: hopscotch, a skipping rope, a ball, benches, a climbing frame, railings towards the drive.
- **Front path** z 28.95-30.42 goes on from the hospital to a white wicket in the east hedge (z 29.0-30.4). From there the **river path**: x 94.5 south, round the corner of the later airfield fence, along the water to the east.
  From the day the school opens everybody who comes to the Trust on foot comes that way. Reasons: no child meets a wheel; at Level 16 the pavement at x 88 to 93 becomes the lorries' road; and nobody appears out of nothing in front of an owner who stands in the playground.

## People
- **Mr. Alder**, headmaster (known from Level 16's cards), and **Miss Olwen Penhale**, teacher. Both on foot, not by bus: nothing changes in the bus's evening.
- **Twelve children**, each with a name, an age and a face; six in each class. Children are the game's own figures at two thirds to three quarters of the size, with a larger head.
- **The school day** (minutes after seven): on their way from 46 (the teachers from 34); bell 120; playtime 210-245; dinner 300-360; home 500. In rain they stay in. Opened in the middle of a day, it has its first lesson the next morning.
- **Evening class**, Monday to Thursday, eight to ten, seen during the night shift: nine of the day crew, in their own clothes, at the older ones' desks; Mr. Alder at the board with a drawing of a valve.
- Nobody is punished, nobody is late, nobody is hurt.

## Its effect on training (one place: `school.js`, asked by `game.js`)
- A level costs 40 % less.
- Nobody leaves the post for it: no half-hour at the training bench.
- Evening class: nine a night, those with the lowest level first; everybody in it is a quarter of a level further the next morning. Nobody has to be sent; one message in the morning, not nine.
- The office gets one button for everybody who is ready (my addition; it saves up to forty taps).

## What it touches
- Level 16's town project "The school roof" (Mr. Alder teaches under an umbrella): with the Trust School it is the old school, where the infants are.
- Save: a day, two flags. A finished Level 16 has 3.7 of 64 KB left; children and class are worked out from the clock, not saved.
- The hedge in the east gets a gap when the school is begun, and the trees on the river path are felled. What Level 16 plants later keeps off that ground (and off every other ground that was cleared): `W.cleared()`.
