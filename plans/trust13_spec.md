# The Ashford Trust, Level 13: the Ashford Hospital (build 0.76)
Approved by the owner with `plans/trust_plan.png` (26 Dec 2026): hospital with 12 beds, $9,000,000, better reputation; the dispensary becomes its west wing. Started on 27 Dec 2026.

## One work (`works.js`, `own:1`: no level waits for it)
- `hosp13`, needs `disp10`, Level 13, $9,000,000. Ground: x 59.0-72.6, z 30.4-38.0, wall to wall with the dispensary (x 52-59). The map drew it 12.6 x 9.1 m with a gap of 0.4 m;
  it is 13.6 x 7.6 m: the same depth as its wing, so Big Tom's men and the owner can still walk behind it (the hedge begins at z 39.3).
- The dispensary's east wall gets a doorway (z 33.75-34.85) that is bricked up (`td_plug`) until the hospital stands. Both roofs open together when the owner is in either house.

## Rooms
- **The ward**, x 59.2-69.45: six beds along the north wall, six along the south wall, heads to the wall, a locker by each. In the middle Matron's table; a round day table for whoever is up.
- **Entrance hall** (NE): the front door with a ramp and a small porch, a bench, a wheelchair, the board that says who gave the house. **Nursery** (SE): two cots, scales, a low chair, a frieze of animals.
- No red cross on anything. No operating theatre, no blood, nobody in pain: people in bed sleep, read, knit or eat soup.

## People
- **Ivy Lockett becomes Matron** (table in the ward). **Dr. Anand Rao** takes the nurse's room in the west wing and sees the callers. **Bridie Nolan**, ward nurse by day; **Clem Hesketh**, night nurse:
  on foot before five, all night at Matron's table with the lamp lit, home in the morning when Bridie is there.
- Doctor and ward nurse come and go with the Trust's bus. They go to it from 16:00 on, so the bus never waits for them.
- **The doctor's round** at ten: doctor, Matron and nurse go from bed to bed.
- **Patients:** eight people of the valley, each with a face of their own, no one twice. A caller the doctor wants to keep walks through to a free bed; after a day or so the same person gets up, walks out by the front
  door and goes home. Five to eight beds of the twelve are taken. Nobody is there because of the works (D-31).
- **Visiting hours** two to half past three: up to three visitors, each at the foot of a bed that is taken.
- **The first child** born in the valley for thirty years: a card, once, some days after the opening, and a baby in the cot from then on.

## Its effect: a better name
- Reputation +5 on the day it opens; +1 for every patient who goes home well, two a day at the most.
- *A good name is worth more:* every price counts reputation as 0.9 + rep / 500; with the hospital 0.9 + rep / 400 (at 100 %: 1.15 instead of 1.10). One function, `nameK()`, for every site.
  This part is new: by Level 13 many works are at 100 % already, and there the approved effect alone would show nothing.

## What it touches
- Level 16's town project "A wing for the hospital" said "Twelve beds, and nowhere to put them": it becomes the house where people get their strength back.
- The save: twelve small numbers more (a finished Level 16 takes 55.5 of 64 KB). The pace of Levels 13 to 16; the evening's boarding of the bus.
