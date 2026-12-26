# Draws the plan of the Ashford Trust's ground (Mill Road, between the offices and the airfield) for approval, to scale:
#   python3 tools/plan_trust_draw.py <baseDir> <outDir> none      (baseDir: tools/plan_act4_base.mjs with x -16..98, z 2..48)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan_act4_draw import *
import plan_act4_draw as D
COLS = {8: (232, 172, 44), 10: (92, 178, 226), 13: (214, 122, 226), 14: (120, 214, 120)}; D.NEW.update({8: COLS[8], 10: COLS[10]})
TAR, PAVE, ROOF = (66, 64, 62), (186, 178, 160), (150, 84, 60)
m = Map([4, 8, 97, 46]); m.river(); ASPH = (40, 36, 35)
# the ground: a low wall and railings along the road, a hedge round the rest
m.box([31.4, 19.5, 93.0, 40.0], (104, 132, 58, 120))
drive = [(73.5, 17.6), (73.5, 24.4), (36.5, 24.4), (36.5, 17.6)]
q = rounded(drive, 6.4, .3)[0]; m.line(q, PAVE, 7.0); m.line(q, TAR, 5.0)
m.box([28.6, 18.0, 97, 19.5], (96, 122, 48)); m.box([28.6, 14.35, 97, 18.0], ASPH); m.line([(28.6, 14.45), (97, 14.45)], (226, 218, 190), .12); m.line([(28.6, 17.95), (33.6, 17.95)], (226, 218, 190), .12); m.line([(39.4, 17.95), (70.6, 17.95)], (226, 218, 190), .12); m.line([(76.4, 17.95), (97, 17.95)], (226, 218, 190), .12); m.line([(29.4, 16.2), (97, 16.2)], (226, 218, 190), .14, 1.6)
for x in (36.5, 73.5): m.box([x - 3.5, 18.0, x + 3.5, 19.5], PAVE); m.box([x - 2.5, 17.9, x + 2.5, 19.6], TAR)
m.box([39.0, 26.9, 72.0, 29.2], PAVE); m.box([39.6, 26.6, 50.4, 29.0], TAR, (236, 206, 92), .14)          # the pavement in front of the buildings, the bus's own stand
for x in (52.2, 66.2): m.box([x, 29.0, x + 1.6, 30.2], PAVE)
for a, b in ((31.4, 33.8), (39.2, 70.8), (76.2, 93.0)): m.box([a, 19.35, b, 19.65], (150, 92, 66), INK, .04)
for b in ([31.4, 19.6, 31.9, 40.0], [92.5, 19.6, 93.0, 40.0], [31.4, 39.5, 93.0, 40.0]): m.box(b, (52, 88, 34), (36, 62, 24), .08)
def house(b, lv, rows, roof=ROOF):
    m.box([b[0] + .35, b[1] + .45, b[2] + .7, b[3] + .8], (0, 0, 0, 80)); m.box(b, FLOOR, COLS[lv], .34)
    for r in rows: m.box(r[:4], r[4], INK, .05)
BED, DESK, TABLE = (232, 236, 240), (150, 104, 64), (196, 150, 96)
# Level 8: the lodge (Gus's room, the secretary, the clerk's window on the stand) and the canopy over the stand
house([40.4, 30.4, 49.6, 38.0], 8, [[41.4, 36.0, 43.6, 37.0, DESK], [46.4, 35.6, 48.4, 36.6, DESK], [44.2, 31.4, 46.2, 32.2, DESK]]); m.line([(45, 33.8), (45, 37.8)], WALL, .16); m.line([(40.6, 33.8), (49.4, 33.8)], WALL, .16)
m.box([40.0, 26.8, 50.0, 30.2], (120, 150, 160, 70), (232, 232, 220), .12)
# Level 10: the dispensary, which becomes the hospital's west wing in Level 13
house([52.0, 30.4, 59.0, 38.0], 10, [[57.2, 31.4, 58.4, 33.4, BED], [57.2, 34.6, 58.4, 36.6, BED], [53.0, 35.8, 54.8, 36.8, DESK]])
house([59.4, 29.8, 72.0, 38.9], 13, [[60.2 + i * 1.75, z, 61.2 + i * 1.75, z + 2.0, BED] for i in range(6) for z in (30.6, 36.4)] + [[64.4, 33.6, 67.2, 34.8, DESK]])
m.line([(65.7, 27.0), (65.7, 29.0)], (214, 50, 50), .5); m.line([(64.7, 28.0), (66.7, 28.0)], (214, 50, 50), .5)
# Level 14: the school and its playground, outside the drive: no wheels among the children
m.box([77.6, 20.6, 91.8, 29.2], (156, 150, 140), (236, 230, 210), .1); house([78.0, 30.2, 91.4, 38.9], 14, [[79.2 + i * 1.7, z, 80.2 + i * 1.7, z + .6, TABLE] for i in range(3) for z in (32.0, 33.4, 34.8)] + [[86.4 + i * 1.7, z, 87.4 + i * 1.7, z + .6, TABLE] for i in range(3) for z in (32.0, 33.4, 34.8)]); m.line([(84.7, 30.4), (84.7, 38.7)], WALL, .16)
for i in range(6): m.box([80 + (i % 2) * 1.0, 22.0 + i * 1.0, 81.0 + (i % 2) * 1.0, 23.0 + i * 1.0], (156, 150, 140), (240, 236, 220), .09)
m.box([76.2, 26.9, 78.4, 28.6], PAVE); m.box([71.5, 27.0, 77.0, 28.6], PAVE)
# the front green: trees, a sign, two benches
for x in (42.5, 47.0, 51.5, 60.5, 65.0, 69.0): m.tree(x, 20.9, 1.05)
for x, z in ((33.4, 29), (33.6, 34), (33.6, 37.6), (74.8, 36.8), (74.9, 32.8), (90.6, 22.0)): m.tree(x, z, 1.15)
m.box([54.4, 20.4, 57.8, 20.9], (47, 58, 34), (232, 200, 110), .1); m.text(56.1, 21.6, 'THE ASHFORD TRUST', size=.62)
def bus(x, z, h): m.rec(x, z, h, -3.9, 3.9, -1.15, 1.15, (46, 98, 74)); m.rec(x, z, h, -3.5, 3.2, -.85, .85, (232, 224, 200)); m.rec(x, z, h, 3.2, 3.75, -.95, .95, (176, 206, 216), None)
bus(45.0, 27.75, math.pi); m.veh('dunmore', 9.2, 15.25, 0, (44, 86, 140)) if 0 else None; bus(20, 15.25, 0)
Y = (255, 222, 70); m.arrow([(25, 15.25), (73.5, 15.25), (73.5, 22)], Y, .34, 3.4); m.arrow([(68, 24.4), (53, 24.4)], Y, .34); m.arrow([(36.5, 23), (36.5, 17.15), (27, 17.15)], Y, .34, 2.4)
for x, z in ((44.0, 29.5), (46.6, 29.5), (48.0, 29.5), (62.4, 28.2), (83, 25), (86, 23.6), (87.4, 26.6)): m.man(x, z, (255, 255, 255) if x > 60 else (255, 226, 80))
m.text(45, 39.0, 'Trust Lodge', size=.95); m.text(55.4, 39.0, 'Dispensary', size=.8); m.text(66.2, 39.9, 'Hospital, 12 beds', size=.95); m.text(84.7, 39.9, 'Trust School', size=.95); m.text(84.7, 27.9, 'Playground', size=.8); m.text(12, 27.6, 'Offices\' car park', size=.8); m.text(20.8, 28.1, 'Dock 2 yard', size=.8); m.text(88, 17.2, 'to Ashcombe Flats', size=.62, bg=None)
m.num(33.4, 22.6, 'LEVEL 8. The land, with its wall, hedge and drive. Gus signs the deed as chairman of the Ashford Trust.', COLS[8])
m.num(41.2, 32.4, 'LEVEL 8. The Trust Lodge: Gus\'s room, the Trust Secretary, and the transport clerk at a window on the bus stand.', COLS[8])
m.num(38.4, 27.8, 'LEVEL 8. The works bus and its covered stand. In the morning it brings the crew to the works gate, in the evening it takes them home. It turns in at the east and out at the west, so it never reverses, and its doors are always on the buildings\' side.', COLS[8])
m.num(53.2, 33.0, 'LEVEL 10. The dispensary, with a nurse and two beds, and a late bus for the night crew.', COLS[10])
m.num(62.6, 34.2, 'LEVEL 13. The Ashford Hospital for the whole valley, twelve beds. The dispensary becomes its west wing.', COLS[13])
m.num(79.2, 37.8, 'LEVEL 14. The Trust School: two classrooms by day, evening classes for the works at night. The playground lies outside the drive, so no wheels pass among the children.', COLS[14])
m.save('trust_plan', 'The Ashford Trust: the green land on Mill Road', 'Between the offices and the airfield, to scale. Nothing stands there until you pay for it.', 10)
