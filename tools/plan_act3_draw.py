# Draws the Act III plans (Levels 9-12) for approval over the real map: python3 tools/plan_act3_draw.py <baseDir> <outDir>
# The map and its scale come from tools/plan_base.mjs; every shape comes from plans/act3_layout.json (checked by tools/plan_act3.py).
import json, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); LAY = json.load(open('plans/act3_layout.json'))
BASE = Image.open(os.path.join(B, 'base.png')).convert('RGB'); M = json.load(open(os.path.join(B, 'base_rect.json'))); R0, PPM = M['R'], M['PPM']
F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf' % ('Bold' if b else 'Medium'), int(s))
INK, CREAM, GOLD = (27, 32, 18), (242, 232, 205), (232, 172, 44)
C = dict(floor=(214, 206, 188), tile=(238, 240, 240), wall=(74, 62, 52), brick=(122, 66, 46), mach=(66, 104, 128), rack=(196, 122, 40), belt=(128, 134, 140), out=(92, 150, 70), wc=(150, 178, 206), mess=(222, 190, 120), power=(214, 68, 58), light=(255, 214, 110), rail=(82, 66, 52), hut=(110, 84, 60),
    pipes=(255, 138, 40), tools=(60, 205, 235), valves=(120, 235, 90), beams=(255, 96, 90), parts=(200, 130, 255), export=(255, 222, 70), people=(255, 255, 255))
W = 1600; SS = 2
class Map:
    def __init__(s, r, dark=0):
        s.r = r; s.k = W / (r[2] - r[0]); s.h = int((r[3] - r[1]) * s.k)
        c = BASE.crop([int((r[0] - R0[0]) * PPM), int((r[1] - R0[1]) * PPM), int((r[2] - R0[0]) * PPM), int((r[3] - R0[1]) * PPM)]); s.im = c.resize((W * SS, s.h * SS), Image.LANCZOS)
        if dark: s.im = Image.blend(s.im, Image.new('RGB', s.im.size, (10, 16, 40)), dark)
        s.d = ImageDraw.Draw(s.im, 'RGBA'); s.items = []; s.over = []
    def p(s, x, z): return ((x - s.r[0]) * s.k * SS, (z - s.r[1]) * s.k * SS)
    def box(s, b, fill, line=None, w=.06): q = [*s.p(b[0], b[1]), *s.p(b[2], b[3])]; s.d.rectangle(q, fill=fill, outline=line, width=max(1, int(w * s.k * SS)) if line else 0)
    def ground(s, b, at=(-24.5, 5.0)):   # the forklift yard's own gravel laid over a new plot (the trees on it are felled)
        n = int(3.2 * PPM); t = BASE.crop([int((at[0] - R0[0]) * PPM), int((at[1] - R0[1]) * PPM)] * 1 + [int((at[0] - R0[0]) * PPM) + n, int((at[1] - R0[1]) * PPM) + int(3.0 * PPM)]); t = t.resize((int(3.2 * s.k * SS), int(3.0 * s.k * SS)), Image.LANCZOS)
        x0, y0 = map(int, s.p(b[0], b[1])); x1, y1 = map(int, s.p(b[2], b[3])); g = Image.new('RGB', (x1 - x0, y1 - y0))
        for i in range(0, x1 - x0, t.width):
            for j in range(0, y1 - y0, t.height): g.paste(t if (i // t.width + j // t.height) % 2 else t.transpose(Image.ROTATE_180), (i, j))
        s.im.paste(g, (x0, y0)); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def grass(s, b, at=(44, 20)):
        x0, y0 = map(int, s.p(b[0], b[1])); x1, y1 = map(int, s.p(b[2], b[3])); w, h = b[2] - b[0], b[3] - b[1]; c = BASE.crop([int((at[0] - R0[0]) * PPM), int((at[1] - R0[1]) * PPM), int((at[0] + w - R0[0]) * PPM), int((at[1] + h - R0[1]) * PPM)]).resize((x1 - x0, y1 - y0)); s.im.paste(c, (x0, y0)); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def fence(s, pts, col=(150, 96, 54)):
        s.d.line([s.p(*q) for q in pts], fill=(30, 20, 12), width=int(.26 * s.k * SS)); s.d.line([s.p(*q) for q in pts], fill=col, width=int(.16 * s.k * SS))
    def rollers(s, b):
        s.box(b, C['belt'], INK, .05); v = b[3] - b[1] > b[2] - b[0]; a, e = (b[1], b[3]) if v else (b[0], b[2]); t = a + .15
        while t < e: q = [s.p(b[0], t), s.p(b[2], t)] if v else [s.p(t, b[1]), s.p(t, b[3])]; s.d.line(q, fill=(210, 214, 218), width=max(1, int(.06 * s.k * SS))); t += .22
    def arrow(s, pts, col, w=.3, dash=False):
        q = [s.p(*a) for a in pts]; wd = w * s.k * SS
        for c, ww in ((INK, wd * 1.55), (col, wd)):
            for a, b in zip(q, q[1:]):
                n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (wd * 2.2))) if dash else 1
                for i in range(n):
                    t0, t1 = i / n, (i + (.6 if dash else 1)) / n; s.d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=c, width=int(ww))
            if not dash:
                for a in q[1:-1]: s.d.ellipse([a[0] - ww / 2, a[1] - ww / 2, a[0] + ww / 2, a[1] + ww / 2], fill=c)
            a, b = q[-2], q[-1]; an = math.atan2(b[1] - a[1], b[0] - a[0]); L = wd * (2.9 if c == INK else 2.3); tip = (b[0] + math.cos(an) * wd * 1.2, b[1] + math.sin(an) * wd * 1.2)
            s.d.polygon([tip] + [(tip[0] - math.cos(an + e) * L, tip[1] - math.sin(an + e) * L) for e in (-.55, .55)], fill=c)
    def text(s, x, z, t, size=.6, col=CREAM, bg=(20, 24, 12, 205), px=None):
        f = F((px or size * s.k) * SS); lines = t.split('\n'); w = max(s.d.textlength(l, font=f) for l in lines); h = f.size * 1.18 * len(lines); a, b = s.p(x, z)
        if bg: s.d.rounded_rectangle([a - w / 2 - f.size * .35, b - h / 2 - f.size * .16, a + w / 2 + f.size * .35, b + h / 2 + f.size * .16], f.size * .3, fill=bg)
        for i, l in enumerate(lines): s.d.text((a, b - h / 2 + f.size * 1.18 * (i + .5)), l, font=f, fill=col, anchor='mm')
    def num(s, n, x, z, label, col=GOLD): s.over.append((n, x, z, col)); s.items.append((n, label, col))
    def person(s, x, z, col=(255, 226, 80)): a, b = s.p(x, z); r = .27 * s.k * SS; s.d.ellipse([a - r * 1.25, b - r * 1.25, a + r * 1.25, b + r * 1.25], fill=INK); s.d.ellipse([a - r, b - r, a + r, b + r], fill=col)
    def container(s, b, col, open_=False):
        s.box(b, col, INK, .07); x = b[0] + .3
        while x < b[2] - .1: s.d.line([s.p(x, b[1] + .08), s.p(x, b[3] - .08)], fill=tuple(int(c * .8) for c in col), width=max(1, int(.07 * s.k * SS))); x += .38
        if open_:
            for z, e in ((b[1], -1), (b[3], 1)): s.d.line([s.p(b[0], z), s.p(b[0] - .5, z + e * .95)], fill=INK, width=int(.12 * s.k * SS))
    def track(s, x0, x1, z):
        x = x0
        while x < x1: s.box([x, z - 1.0, x + .2, z + 1.0], C['rail']); x += .62
        for dz in (-.72, .72): s.box([x0, z + dz - .05, x1, z + dz + .05], (190, 194, 198))
    def save(s, name, title, sub):
        r = 25 * SS
        for n, x, z, col in s.over:
            a, b = s.p(x, z); s.d.ellipse([a - r, b - r, a + r, b + r], fill=INK, outline=col, width=5 * SS); s.d.text((a, b + SS), str(n), font=F(27 * SS), fill=(255, 255, 255), anchor='mm')
        im = s.im.resize((W, s.h), Image.LANCZOS); d0 = ImageDraw.Draw(im); f, fb = F(27, False), F(24)
        def wrap(t, mx):
            o, l = [], ''
            for w in t.split(' '):
                if d0.textlength(l + w, font=f) > mx: o.append(l.strip()); l = ''
                l += w + ' '
            return o + [l.strip()]
        rows = [(n, wrap(t, W - 130), c) for n, t, c in s.items]; ph = 34 + sum(len(l) * 36 + 16 for _, l, _ in rows); out = Image.new('RGB', (W, 118 + s.h + ph), INK); out.paste(im, (0, 118)); d = ImageDraw.Draw(out)
        d.text((28, 20), title, font=F(42), fill=CREAM); d.text((28, 74), sub, font=F(25, False), fill=(205, 194, 160)); d.rectangle([0, 114, W, 118], fill=GOLD); d.rectangle([0, 118 + s.h, W, 122 + s.h], fill=GOLD); y = 118 + s.h + 26
        x1 = W - 28 - 5 * s.k; d.line([(x1, 96), (x1 + 5 * s.k, 96)], fill=CREAM, width=4); [d.line([(x1 + i * 5 * s.k, 88), (x1 + i * 5 * s.k, 104)], fill=CREAM, width=4) for i in (0, 1)]; d.text((x1 + 2.5 * s.k, 78), '5 metres', font=F(20), fill=CREAM, anchor='mm')
        for n, ls, c in rows:
            d.ellipse([30, y, 74, y + 44], fill=INK, outline=c, width=5); d.text((52, y + 22), str(n), font=fb, fill=(255, 255, 255), anchor='mm')
            for i, l in enumerate(ls): d.text((96, y + 5 + i * 36), l, font=f, fill=CREAM)
            y += len(ls) * 36 + 16
        out.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(OUT, name + '.png'), optimize=True); print(name, out.size)
S9, S10, S11, S12 = (LAY[k]['solid'] for k in ('9', '10', '11', '12'))
def level9(m, close=False):
    m.grass([38.0, 2.6, 39.6, 5.4], (44, 20)); m.ground([24.1, -5.9, 38, 12.0])
    b = [24.25, 9.9, 27.5, 11.3]; m.box(b, (92, 74, 52), INK); m.fence([(38, -5.9), (24.1, -5.9)]); m.fence([(38, -5.9), (38, 12), (27.6, 12)])
    m.box([23.8, -5.4, 24.25, -2.6], (150, 140, 120)); [m.box([23.75, z - .22, 24.25, z + .22], C['brick'], INK) for z in LAY['9']['gates'][0]['span']]
    m.box([26.8, -2.3, 37.4, 6.3], C['floor']); 
    for k in ('shedN', 'shedE', 'shedS1', 'shedS2', 'shedW1', 'shedW2'): m.box(S9[k], C['wall'])
    for k in ('convA', 'convB', 'convC2', 'convC1'): m.rollers(S9[k])
    m.box(S9['pipeRack'], C['rack'], INK); m.box(S9['toolRack'], C['rack'], INK); m.box(S9['bench'], C['mach'], INK); m.box(S9['valvePallet'], C['out'], INK); m.box(S9['wcEast'], C['wc'], INK); m.box([28.4, 7.6, 35.2, 10.6], C['mess'], C['wall'], .12); m.box([31.2, 7.5, 32.2, 7.8], C['mess'])
    for x in (29.35, 31.0, 32.65, 34.3): m.box([x - .35, 8.8, x + .35, 10.2], (150, 104, 60), INK, .04)
    m.person(35.5, 0); m.box([10.06, -3.72, 11.34, 1.12], (150, 156, 160, 255), INK)
def tower(m, b): m.box([b[0] - .1, b[1] - .1, b[2] + .1, b[3] + .1], (255, 226, 120), INK, .1); m.d.line([m.p(b[0], b[1]), m.p(b[2], b[3])], fill=INK, width=int(.1 * m.k * SS)); m.d.line([m.p(b[2], b[1]), m.p(b[0], b[3])], fill=INK, width=int(.1 * m.k * SS))
def level11(m):
    m.ground([-39, -3.0, -25.7, 12.9]); m.ground([-26.3, -4.4, -21.7, -2.9]); m.fence([(-39, -3), (-39, 12.9), (-26.1, 12.9)]); m.fence([(-26, 0), (-26, 4.6)]); m.fence([(-26, 7.2), (-26, 12.9)]); [m.box([-26.22, z - .22, -25.78, z + .22], C['brick'], INK) for z in (4.6, 7.2)]
    m.box([-37.6, .9, -28.6, 8.1], C['tile']); 
    x = -37.4
    while x < -28.8: m.d.line([m.p(x, 1.1), m.p(x, 7.9)], fill=(205, 212, 214), width=2); x += .6
    z = 1.1
    while z < 7.9: m.d.line([m.p(-37.4, z), m.p(-28.8, z)], fill=(205, 212, 214), width=2); z += .6
    for k in ('labN', 'labW', 'labS', 'labE1', 'labE2'): m.box(S11[k], C['wall'])
    m.box(S11['beamRack'], (150, 156, 164), INK); [m.box([-35.3, z, -31.5, z + .12], (96, 104, 112)) for z in (.05, .28, .51)]
    m.box(S11['lathe'], C['mach'], INK); m.box(S11['testRig'], (56, 130, 112), INK); m.box(S11['calibration'], (120, 96, 150), INK); m.box(S11['gallery'], (206, 168, 96), INK); m.box(S11['wcLab'], C['wc'], INK); m.box(S11['partsStand'], C['out'], INK)
    x0 = -33.8
    for c, t in (((92, 170, 80), 'A'), ((222, 178, 60), 'B'), ((200, 70, 60), 'REJECT')): m.box([x0, 7.2, x0 + 1.1, 7.85], c, INK, .04); m.text(x0 + .55, 7.52, t, .27, bg=None, col=INK); x0 += 1.15
    tower(m, S10['flood4'])
    m.person(-33.6, 3.65); m.person(-30.3, 3.35)
def level12(m):
    m.grass([24.3, -22.6, 61.5, -6.0], (24, 19)) if False else None
    m.ground([29.8, -19.2, 61.5, -5.9]); m.box([29.9, -6.1, 33.1, -5.7], (150, 140, 120)); m.fence([(33.1, -5.9), (61.5, -5.9), (61.5, -19)]); m.fence([(24.1, -11.7), (29.55, -11.7), (29.55, -19.2)]); m.track(28.9, 61.0, -20.6)
    for i in range(14): t = i / 13; m.box([61 + t * 7 - .1, -20.6 - 3.4 * (t * t * (3 - 2 * t)) - .95, 61 + t * 7 + .12, -20.6 - 3.4 * (t * t * (3 - 2 * t)) + .95], C['rail'])
    m.box(S12['bufferEast'], (190, 40, 32), INK); [m.box([a - .25, -6.15, a + .25, -5.65], C['brick'], INK) for a in LAY['12']['gates'][0]['span']]
    m.box([29.8, -18.6, 37.4, -13.1], (214, 206, 188, 150), C['wall'], .1); m.box(S12['goodsRack'], C['rack'], INK); m.rollers(S12['packer']); m.container(S12['boxPacking'], (200, 92, 40), True)
    m.container(S12['stack1'], (48, 100, 150)); m.container(S12['stack2'], (170, 52, 44))
    for i, c in enumerate(((200, 92, 40), (48, 100, 150), (60, 120, 70), (170, 52, 44))): x = 31.0 + i * 6.9; m.box([x - .2, -21.7, x + 6.3, -19.5], (52, 54, 58), INK, .05); m.container([x, -21.55, x + 6.06, -19.65], c)
    m.box([37.5, -22.42, 60.5, -22.28], (120, 120, 124)); m.box([37.5, -12.97, 60.5, -12.83], (120, 120, 124))
    for x in (55.3, 58.7): m.box([x - .22, -22.6, x + .22, -12.6], (244, 190, 40, 235), INK, .05)
    m.box([55.0, -17.6, 59.0, -15.9], (244, 190, 40, 255), INK, .05); m.box(S12['hut'], C['hut'], INK); m.box(S12['wcTerminal'], C['wc'], INK); m.box(S12['substation'], (170, 176, 170), INK); [m.box([x, -10.2, x + 1.7, -8.4], C['power'], INK) for x in (48.0, 51.3)]
    m.person(35.3, -15.55); m.person(35.1, -8.1)
def floods(m, ks, pool=True):
    if pool:
        g = Image.new('L', m.im.size, 0); gd = ImageDraw.Draw(g)
        for b, r in ks: a, z = m.p((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); rr = r * m.k * SS; gd.ellipse([a - rr, z - rr, a + rr, z + rr], fill=150)
        g = g.filter(ImageFilter.GaussianBlur(5.5 * m.k * SS / 2)); return g
# ------------------------------------------------------------------------------------------------ Level 9, the yard
m = Map([3, -20.5, 39.5, 13.4]); level9(m)
m.arrow([(8.6, 4.75), (12.1, 4.2), (12.1, -3.25), (24.2, -3.25), (25.7, -.6), (28.2, -.5)], C['pipes']); m.arrow([(11.8, -14.2), (13.8, -12.6), (13.8, -5.2), (15.2, -3.75), (23.8, -3.75), (25.2, .3), (28.2, .45)], C['tools']); m.arrow([(27.7, 3.3), (25.3, 1.0), (24.5, -2.75), (15.2, -2.75), (15.05, 2.6)], C['valves'])
m.text(32.2, 2.75, 'ASSEMBLY SHED', .62); m.text(31.8, 8.2, 'MESS CABIN', .45); m.text(18.7, -7.7, 'warehouse', .5); m.text(14, -17.6, 'tool press', .5); m.text(6.4, 2.0, 'pipe mill', .5); m.text(19.4, 1.4, 'lorry bays', .5); m.text(27.5, -9.0, 'water tower', .5)
m.num(1, 24.0, -6.7, 'New gate in the east fence, 2.8 m clear, onto the old dairy plot you bought at Level 8.')
m.num(2, 36.3, -1.4, 'Assembly shed (11 x 8.6 m), put up in the five-month skip. Doris Kemp makes valves: 2 pipes + 1 tool each, 15 seconds.', C['mach'])
m.num(3, 9.0, 6.0, 'Pipes go by trolley from the pipe rack to the shed (orange).', C['pipes'])
m.num(4, 11.0, -13.0, 'Tools go by trolley from the tool press to the shed (blue).', C['tools'])
m.num(5, 16.4, 2.6, 'Finished valves go back to the lorry dock (green).', C['valves'])
m.num(6, 11.9, .6, 'Coil bay gets a tin roof in the skip. Thursday\'s storm blows a sheet off: the bay shuts for half a day until Big Tom\'s men mend it.', C['power'])
m.num(7, 25.2, 5.9, 'A second WC and drinking tap (the same lean-to as the workshop\'s).', C['wc'])
m.num(8, 34.4, 11.3, 'A second mess cabin with 16 seats. The old mess has 26 and the crew can now grow to 31.', C['mess'])
m.save('level9_plan', 'Level 9: Assembly Plant', 'September 1975. The old dairy plot becomes the assembly shed.')
# ------------------------------------------------------------------------------------------------ Level 9, inside the shed
m = Map([23.4, -6.6, 38.6, 11.6]); level9(m)
for a, b in (((30.8, -1.6), (33.3, -1.6)), ((30.8, 1.6), (33.3, 1.6)), ((34.3, 2.4), (34.3, 3.6)), ((33.8, 4.0), (30.0, 4.0))): m.arrow([a, b], (255, 255, 255), .1)
m.arrow([(24.6, -4.0), (25.4, -.2), (28.0, 0)], C['people'], .13, True); m.arrow([(32.4, 7.0), (35.6, 6.9), (35.6, 5.1), (35.7, 1.4)], C['people'], .13, True)
m.text(29.5, -1.6, 'PIPES', .36); m.text(29.5, 1.6, 'TOOLS', .36); m.text(34.3, .05, 'BENCH', .34); m.text(29.0, 4.0, 'VALVES', .3); m.text(36.3, -.75, 'Doris', .32); m.text(31.8, 8.25, 'MESS: 16 SEATS', .36); m.text(26.3, 3.7, 'WC', .34)
m.num(1, 26.1, .1, 'Goods door, 2.6 m wide. Trolleys turn in the middle aisle (2.4 m) and unload at the two labelled racks.')
m.num(2, 32.1, -.75, 'Conveyor 1: pipes roll to the bench. You lay it on Tuesday. Until then the helper carries them.', C['pipes'])
m.num(3, 32.1, .8, 'Conveyor 2: tools roll to the bench.', C['tools'])
m.num(4, 32.1, 4.95, 'Conveyor 3: finished valves roll back to the pallet by the door.', C['valves'])
m.num(5, 36.65, .9, 'Doris stands behind the bench, facing the door.', C['mach'])
m.num(6, 35.6, 5.55, 'Small side door, so nobody has to climb over a conveyor to get to dinner.')
m.save('level9_shed', 'Level 9: inside the assembly shed', 'The roof fades when you walk in, like the melt shop.')
# ------------------------------------------------------------------------------------------------ Level 10
R = [-27.5, -21.5, 39.5, 31.2]; m = Map(R, .0); level9(m); day = m.im.copy(); night = Image.blend(day, Image.new('RGB', day.size, (8, 14, 42)), .66); ks = [(S10['flood1'], 17), (S10['flood2'], 16), (S10['flood3'], 17), (S10['flood4'], 15), ([31.6, 2, 32.6, 2], 7), ([5, 25, 5, 25], 5), ([19, 21, 19, 21], 6)]; glow = floods(m, ks)
warm = Image.blend(day, Image.new('RGB', day.size, (255, 214, 140)), .12); m.im = Image.composite(warm, night, glow.point(lambda v: min(255, int(v * 1.9)))); m.d = ImageDraw.Draw(m.im, 'RGBA')
for k in ('flood1', 'flood2', 'flood3', 'flood4'): tower(m, S10[k])
m.box([2.3, 10.95, 3.05, 11.65], C['rack'], INK)
for i, k in enumerate((('flood1', 0, -1.9), ('flood2', 1.9, .2), ('flood3', -1.9, 0), ('flood4', 0, 2.0))): b = S10[k[0]]; m.num(i + 1, (b[0] + b[2]) / 2 + k[1], (b[1] + b[3]) / 2 + k[2], ['Floodlight tower by the timber stacks: the main yard.', 'Floodlight tower behind the warehouse: back yard and tool press.', 'Floodlight tower by the lorry bays: the dock.', 'Floodlight tower in the forklift yard. The four beams overlap over the machines, and every tower stands clear of the lanes and gates.'][i], C['light'])
m.num(5, 1.2, 10.9, 'Clocking-in clock by the main gate. At 17:00 the day crew clock off and the Pellings clock on.', C['rack'])
m.num(6, -8.8, -7.3, 'Night canteen ($160,000) in the workshop mess: Ma Pelling\'s hot meal at midnight.', C['mess'])
m.num(7, -4.6, 24.4, 'In the offices: you sign Rosa Delgado\'s shift agreement at your desk. The shift board (day or night crew for each line, with output and cost) hangs in the corridor.', C['people'])
m.num(8, -.5, 5.0, 'Tier 3 refits: 25% faster. The same machines on the same pads, so nothing moves.', C['mach'])
m.save('level10_plan', 'Level 10: Night Shift', 'April 1976. No new land. The same works, lit up and running at night.')
# ------------------------------------------------------------------------------------------------ Level 11
m = Map([-40.5, -10.4, -11.5, 14.2]); level11(m)
[(m.box([x - 1.75, z - 1.05, x + 1.75, z + 1.05], (255, 220, 120, 60), (255, 220, 120), .08), m.text(x, z, 'STORE ' + k, .36)) for k, x, z in (('B', -22.9, .5), ('C', -31.0, -5.2))]
m.arrow([(-20.2, -4.9), (-20.2, -2.6), (-25.2, -2.6), (-28.6, -2.15), (-33.4, -2.15), (-33.4, -.6)], C['beams'], .26); m.arrow([(-29.4, 5.7), (-26.6, 5.7), (-25.35, 6.9)], C['parts'], .2); m.arrow([(-24.3, 8.1), (-20.2, 7.6), (-16.6, 7.0), (-15, 5.1), (-15, .4)], C['parts'], .26)
m.text(-33.6, 2.55, 'LATHE', .44); m.text(-30.3, 2.4, 'TEST RIG', .3); m.text(-36.7, 6.2, 'GALLERY', .27); m.text(-28.1, 2.9, 'WC', .34); m.text(-20.2, -9.4, 'melt shop', .6); m.text(-19, 1.3, 'crate machine 2', .4)
m.num(1, -38.2, 11.6, 'New land: a 13 x 16 m strip of Abel Thorne\'s field beside the forklift yard, bought through Vera Lind. The Bible does not list this plot.')
m.num(2, -32.0, 5.2, 'Quality lab (9 x 7.2 m, white tiles), 9 m from the melt shop. Beams come from there, and rejects go back to the furnace.', C['tile'])
m.num(3, -27.2, -3.6, 'The beam truck brings beams to the rack on the lab\'s north wall (red). 4.1 m of fence comes down so the long beams touch nothing. It works wherever you put your beam store (B and C shown; A is behind the workshop).', C['beams'])
m.num(4, -34.7, 4.0, 'Lathe: 1 beam makes 1 precision part in 20 seconds. The test rig then stamps it Grade A, Grade B or Reject, always with the reason.', C['mach'])
m.num(5, -36.95, 3.9, 'Calibration bench: resetting the rig takes 15 seconds.', (170, 140, 210))
m.num(6, -38.3, 6.2, 'Visitors\' gallery ($360,000): Mr. Whitlow watches from here. +2 more reputation when you pass.', C['mess'])
m.num(7, -24.0, 9.6, 'The yard forklift collects finished parts from the stand at the new gate (purple) and takes them to the dock.', C['parts'])
m.num(8, -27.2, .5, 'The lab\'s own WC and tap, so its crew cross no vehicle lane to reach one.', C['wc'])
m.save('level11_plan', 'Level 11: Quality Lab', 'October 1976. The lab goes on the west side, near the melt shop.')
# ------------------------------------------------------------------------------------------------ Level 12
m = Map([22.5, -27.0, 65.5, -1.2]); level9(m); level12(m)
m.arrow([(22.9, -4.45), (31.0, -4.45), (31.0, -13.9)], C['export'], .28); m.arrow([(41.0, -18.3), (41.0, -19.4)], C['export'], .24)
[tower(m, S12[k]) for k in ('flood5', 'flood6')]
m.text(31.5, -16.4, 'GOODS', .42); m.text(35.3, -16.7, 'PACKER', .42); m.text(40.6, -16.7, 'BEING PACKED', .42); m.text(48.3, -16.7, 'STACK (2 high)', .46); m.text(56.0, -14.5, 'CRANE', .5); m.text(35.1, -10.1, 'HANK', .46); m.text(50.5, -11.7, 'SUBSTATION 2', .42); m.text(27.5, -9.0, 'water tower', .46); m.text(32.0, .2, 'assembly shed (Level 9)', .5); m.text(45, -24, 'MAIN LINE', .5); m.text(37.1, -10, 'WC', .3)
m.num(1, 63.3, -8.2, 'Ashcombe Meadow, leased from Lady Ashcombe. Nothing stands on it and nobody goes there until the lease is signed.')
m.num(2, 34.2, -5.0, 'The forklift lane runs on from the Level 9 gate to the terminal (yellow), with at least 1.2 m to walk beside it all the way.', C['export'])
m.num(3, 34.0, -18.0, 'Packing canopy: ten goods roll into each container with its doors open, so you see them stack up.', C['mach'])
m.num(4, 58.9, -18.4, 'Container crane on rails. It lifts full boxes onto the train. Nobody works under it, and it stops if you walk below.', C['light'])
m.num(5, 30.2, -22.4, 'Export siding, with its points in the east, so it never blocks the raw-steel siding in the west.', C['beams'])
m.num(6, 39.6, -8.3, 'Hank Odell\'s hut: the dispatch hooks on the wall, one card per lorry and train, and his radio. Its own WC and tap.', C['wc'])
m.num(7, 55.4, -9.3, 'Second substation (+80 power), behind its own fence.', C['power'])
m.num(8, 43.3, -11.0, 'Terminal floodlights ($900,000): containers load through the night shift.', C['light'])
m.save('level12_plan', 'Level 12: Export Depot', 'April 1977. The freight terminal, north of the assembly shed, beside the railway.')
# ------------------------------------------------------------------------------------------------ the whole works at the end of Act III
m = Map([-41, -28, 65.5, 33]); level9(m); level11(m); level12(m); [tower(m, b) for b in [S10[k] for k in ('flood1', 'flood2', 'flood3', 'flood4')] + [S12['flood5'], S12['flood6']]]
for x, z, t in ((-20, -13, 'melt shop'), (-5, -6.5, 'workshop'), (14, -17.8, 'tool press'), (18.7, -7.7, 'warehouse'), (-2, 26, 'offices'), (20, 24.6, 'pipe mill 2 + dock 2'), (-9, 9, 'timber'), (0, 2.6, 'crate + pipe machines')): m.text(x, z, t, 1.05, bg=(20, 24, 12, 170))
for n, x, z, t, c in ((9, 32, 2, 'Level 9: assembly shed, second mess and WC, on the dairy plot.', C['mach']), (10, -9.5, 13.6, 'Level 10: floodlights and the night shift, over the whole works.', C['light']), (11, -33, 4.5, 'Level 11: quality lab, near the melt shop.', C['tile']), (12, 45, -13.4, 'Level 12: freight terminal on Ashcombe Meadow.', C['export'])): m.num(n, x, z, t, c)
m.save('act3_overview', 'Iron Valley at the end of Act III', 'Steel on the west side, assembly and export on the east. The yard you know stays where it is.')
