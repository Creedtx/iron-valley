# Draws the Act IV maps (Levels 13-16) for approval, to scale, from plans/act4_layout.json and the works as built:
#   python3 tools/plan_act4_draw.py <baseDir> <outDir> [name]      (baseDir: from tools/plan_act4_base.mjs)
import sys, os, json, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from plan_act4_lib import *
B, OUT = sys.argv[1], sys.argv[2]; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True)
BASE = Image.open(os.path.join(B, 'base.png')).convert('RGB'); M = json.load(open(os.path.join(B, 'base_rect.json'))); R0, PPM = M['R'], M['PPM']
F = lambda s, b=True: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf' % ('Bold' if b else 'Medium'), max(8, int(s)))
INK, CREAM, GOLD = (27, 32, 18), (242, 232, 205), (232, 172, 44)
ROAD, WATER, FLOOR, WALL = (58, 56, 54), (74, 118, 138), (206, 199, 184), (70, 58, 48)
C = dict(mach=(62, 100, 126), rack=(188, 116, 40), wc=(140, 172, 204), mess=(206, 160, 84), power=(204, 72, 58), hut=(108, 82, 58), wall=(96, 62, 46), fence=(150, 96, 54), bay=(236, 206, 92), stand=(150, 104, 70), tank=(150, 156, 160), town=(158, 96, 72), ramp=(170, 160, 140),
    valves=(120, 235, 90), parts=(200, 130, 255), beams=(255, 96, 90), pipes=(255, 150, 50), engine=(60, 205, 235), frame=(255, 210, 70), plate=(150, 190, 255), out=(255, 255, 255), alu=(214, 232, 240), way=(255, 222, 70))
NEW = {13: (232, 172, 44), 14: (92, 178, 226), 15: (214, 122, 226), 16: (120, 214, 120)}
W, SS = 1600, 2
def crop(at, w, h): return BASE.crop([int((at[0] - R0[0]) * PPM), int((at[1] - R0[1]) * PPM), int((at[0] + w - R0[0]) * PPM), int((at[1] + h - R0[1]) * PPM)])
class Map:
    def __init__(s, r, works=True):
        s.r = r; s.k = W / (r[2] - r[0]); s.h = int((r[3] - r[1]) * s.k); s.im = Image.new('RGB', (W * SS, s.h * SS), (74, 96, 34)); s.items, s.over = [], []; s.fill([r[0], r[1], r[2], r[3]], (40, -3), 13, 12)
        if works:
            a, b = s.p(R0[0], R0[1]), s.p(R0[2], R0[3]); w = BASE.resize((int(b[0] - a[0]), int(b[1] - a[1])), Image.LANCZOS); s.im.paste(w, (int(a[0]), int(a[1])))
        s.d = ImageDraw.Draw(s.im, 'RGBA')
    def p(s, x, z): return ((x - s.r[0]) * s.k * SS, (z - s.r[1]) * s.k * SS)
    def w(s, m): return max(1, int(m * s.k * SS))
    def fill(s, b, at, w, h, mask=None):   # ground from the game itself, laid like tiles, every other one turned
        t = crop(at, w, h).resize((max(4, s.w(w)), max(4, s.w(h))), Image.LANCZOS); v = [t, t.transpose(Image.ROTATE_180), t.transpose(Image.FLIP_LEFT_RIGHT), t.transpose(Image.FLIP_TOP_BOTTOM)]; x0, y0 = map(int, s.p(b[0], b[1])); x1, y1 = map(int, s.p(b[2], b[3])); g = Image.new('RGB', (max(1, x1 - x0), max(1, y1 - y0)))
        for i, x in enumerate(range(0, x1 - x0, t.width)):
            for j, y in enumerate(range(0, y1 - y0, t.height)): g.paste(v[(i + 2 * j) % 4], (x, y))
        s.im.paste(g, (x0, y0), mask); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def gravel(s, b): s.fill(b, (-24.8, -2.6), 3.6, 3.4)
    def box(s, b, fill, line=None, w=.08): s.d.rectangle([*s.p(b[0], b[1]), *s.p(b[2], b[3])], fill=fill, outline=line, width=s.w(w) if line else 0)
    def poly(s, pts, fill, line=None, w=.08):
        q = [s.p(*a) for a in pts]; s.d.polygon(q, fill=fill)
        if line: s.d.line(q + [q[0], q[1]], fill=line, width=s.w(w), joint='curve')
    def line(s, pts, col, w, dash=0):
        q = [s.p(*a[:2]) for a in pts]
        if not dash:
            s.d.line(q, fill=col, width=s.w(w), joint='curve')
            if w > .8:   # a wide band: fill the little wedges at each joint
                R = s.w(w) / 2 - 1
                for o, a, b in zip(q, q[1:], q[2:]):
                    if abs((a[0] - o[0]) * (b[1] - a[1]) - (a[1] - o[1]) * (b[0] - a[0])) > 1e-3 * (math.dist(o, a) * math.dist(a, b) + 1e-9): s.d.ellipse([a[0] - R, a[1] - R, a[0] + R, a[1] + R], fill=col)
            return
        on_, left = True, dash * s.k * SS; cur = q[0]
        for a in q[1:]:
            while True:
                L = math.dist(cur, a)
                if L <= left or L < 1e-6:
                    if on_: s.d.line([cur, a], fill=col, width=s.w(w))
                    left -= L; cur = a; break
                k = left / L; m = (cur[0] + (a[0] - cur[0]) * k, cur[1] + (a[1] - cur[1]) * k)
                if on_: s.d.line([cur, m], fill=col, width=s.w(w))
                cur, on_, left = m, not on_, dash * s.k * SS
    def road(s, pts, w, r=4, marks=True): s.roads([(pts, w, r, marks)])
    def roads(s, rs):   # all the kerbs, then all the tar, then the lines, so junctions are open
        rs = [(rounded(p, r, .5)[0], w, m) for p, w, r, m in rs]
        for q, w, m in rs: s.line(q, (196, 188, 168), w + .5)
        for q, w, m in rs: s.line(q, ROAD, w)
        for q, w, m in rs:
            if m: s.line(q if m is True else [a for a in q if not any(b[0] < a[0] < b[2] and b[1] < a[1] < b[3] for b in m)], (226, 218, 190), .14, 1.6)
    def river(s):
        x0, x1 = s.r[0] - 1, s.r[2] + 1; xs = [x0 + (x1 - x0) * i / 240 for i in range(241)]; n = [(x, banks(x)[0]) for x in xs]; b = [(x, banks(x)[1]) for x in xs]
        s.poly([(x, z - 1.3) for x, z in n] + [(x, z + 1.3) for x, z in b[::-1]], (150, 136, 96)); s.poly(n + b[::-1], (66, 106, 124)); s.poly([(x, z + 1.6) for x, z in n] + [(x, z - 1.6) for x, z in b[::-1]], (52, 90, 112)); rnd = random.Random(4)
        for _ in range(int((x1 - x0) * 2.4)):
            x = rnd.uniform(x0, x1); a, c = banks(x); z = rnd.uniform(a + .8, c - .8); L = rnd.uniform(.8, 2.6); s.line([(x, z), (x + L * .5, z + .1), (x + L, z)], (126, 166, 180, 120), .09)
    def rail(s, pts, r=20):
        q, _ = rounded(pts, r, .62)
        s.line(q, (120, 106, 88), 2.9)
        for x, z, h in q: s.poly([(x + math.cos(h) * a - math.sin(h) * b, z + math.sin(h) * a + math.cos(h) * b) for a, b in ((-.1, -1), (.1, -1), (.1, 1), (-.1, 1))], (76, 56, 40))
        for o in (-.72, .72): s.line([(x - math.sin(h) * o, z + math.cos(h) * o) for x, z, h in q], (196, 200, 204), .12)
    def fence(s, b, col=C['fence'], low=False):
        if low: s.box(b, (240, 236, 220)); return
        s.box([b[0] - .06, b[1] - .06, b[2] + .06, b[3] + .06], (30, 20, 12)); s.box(b, col)
    def rollers(s, b):
        s.box(b, (128, 134, 140), INK, .05); v = b[3] - b[1] > b[2] - b[0]; t = (b[1] if v else b[0]) + .2
        while t < (b[3] if v else b[2]) - .05: s.line([(b[0], t), (b[2], t)] if v else [(t, b[1]), (t, b[3])], (206, 210, 214), .07); t += .3
    def arrow(s, pts, col, w=.34, r=1.2, dash=False):
        q = [a[:2] for a in rounded(pts, r, .15)[0]]; h = math.atan2(q[-1][1] - q[-4][1], q[-1][0] - q[-4][0]) if len(q) > 4 else math.atan2(pts[-1][1] - pts[0][1], pts[-1][0] - pts[0][0]); cut = max(2, len(q) - int(w * 1.6 / .15))
        for c, ww, L in ((INK, w * 1.6, w * 2.7), (col, w, w * 2.1)):
            s.line(q[:cut], c, ww, 1.1 if dash else 0); e = pts[-1]; s.d.polygon([s.p(e[0] + math.cos(h) * (.05 if c == INK else -.03), e[1] + math.sin(h) * (.05 if c == INK else -.03))] + [s.p(e[0] - math.cos(h + a) * L, e[1] - math.sin(h + a) * L) for a in (-.5, .5)], fill=c)
    def text(s, x, z, t, size=.6, col=CREAM, bg=(20, 24, 12, 205), px=None, rot=0):
        f = F((px or size * s.k) * SS); ls = t.split('\n'); w = max(s.d.textlength(l, font=f) for l in ls); h = f.size * 1.2 * len(ls); a, b = s.p(x, z); a = min(max(a, w / 2 + f.size * .6), W * SS - w / 2 - f.size * .6)
        if rot:
            im = Image.new('RGBA', (int(w + f.size), int(h + f.size * .4)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.text((im.width / 2, f.size * .2 + f.size * 1.2 * (i + .5)), l, font=f, fill=col, anchor='mm') for i, l in enumerate(ls)]; im = im.rotate(rot, expand=True, resample=Image.BICUBIC); s.im.paste(im, (int(a - im.width / 2), int(b - im.height / 2)), im); s.d = ImageDraw.Draw(s.im, 'RGBA'); return
        if bg: s.d.rounded_rectangle([a - w / 2 - f.size * .4, b - h / 2 - f.size * .14, a + w / 2 + f.size * .4, b + h / 2 + f.size * .14], f.size * .3, fill=bg)
        for i, l in enumerate(ls): s.d.text((a, b - h / 2 + f.size * 1.2 * (i + .5)), l, font=f, fill=col, anchor='mm')
    def num(s, x, z, label, col=GOLD): n = len(s.items) + 1; s.over.append((n, x, z, col)); s.items.append((n, label, col))
    def man(s, x, z, col=(255, 226, 80)): a, b = s.p(x, z); r = max(.3 * s.k, 4.2) * SS; s.d.ellipse([a - r * 1.3, b - r * 1.3, a + r * 1.3, b + r * 1.3], fill=INK); s.d.ellipse([a - r, b - r, a + r, b + r], fill=col)
    def shape(s, x, z, h, pts, fill, line=INK, w=.07): c, n = math.cos(h), math.sin(h); s.poly([(x + c * a - n * b, z + n * a + c * b) for a, b in pts], fill, line, w)
    def rec(s, x, z, h, l0, l1, w0, w1, fill, line=INK, w=.07): s.shape(x, z, h, [(l0, w0), (l1, w0), (l1, w1), (l0, w1)], fill, line, w)
    def disc(s, x, z, h, a, b, r, fill, line=INK, w=.07): px, pz = x + math.cos(h) * a - math.sin(h) * b, z + math.sin(h) * a + math.cos(h) * b; q, t = s.p(px, pz); R = r * s.k * SS; s.d.ellipse([q - R, t - R, q + R, t + R], fill=fill, outline=line, width=s.w(w) if line else 0)
    def splay(s, x, z, dx, dz, r=6):   # a kerb corner cut back in a curve: tar between the corner and the arc
        a = [(x + dx * (r - r * math.cos(t * math.pi / 40)), z + dz * (r - r * math.sin(t * math.pi / 40))) for t in range(21)]; s.poly([(x - dx * .4, z - dz * .4), (x - dx * .4, z + dz * r)] + a + [(x + dx * r, z - dz * .4)], ROAD); s.line(a, (196, 188, 168), .25)
    def veh(s, k, x, z, h, col=None, boom=None, reach=4.4):   # seen from above, nose along h
        if k in ('shuttle', 'dunmore'):
            c = col or ((44, 86, 140) if k == 'shuttle' else (92, 104, 62)); l = 2.6 if k == 'shuttle' else 2.8
            if k == 'dunmore': [s.rec(x, z, h, a - .42, a + .42, e * 1.2 - .14, e * 1.2 + .14, (24, 24, 24), None) for a in (1.7, -.9, -2.0) for e in (-1, 1)]
            s.rec(x, z, h, -l, l - 1.7, -1.12, 1.12, (150, 112, 74) if k == 'shuttle' else (112, 122, 78)); [s.line([(x + math.cos(h) * a - math.sin(h) * b, z + math.sin(h) * a + math.cos(h) * b) for b in (-1.05, 1.05)], (0, 0, 0, 90), .06) for a in (-l + .7, -l + 1.4, -l + 2.1, -l + 2.8)]
            s.rec(x, z, h, l - 1.6, l, -1.1, 1.1, c); s.rec(x, z, h, l - .8, l - .45, -.9, .9, (176, 206, 216), None)
        elif k == 'fork': s.rec(x, z, h, .75, 1.6, -.42, -.24, (180, 184, 188)); s.rec(x, z, h, .75, 1.6, .24, .42, (180, 184, 188)); s.rec(x, z, h, -1.1, .75, -.6, .6, (240, 176, 38)); s.rec(x, z, h, -.5, .4, -.42, .42, (52, 52, 50))
        elif k == 'abel': [s.rec(x, z, h, -1.6, 1.5, e * 1.0 - .28, e * 1.0 + .28, (46, 44, 42)) for e in (-1, 1)]; s.rec(x, z, h, -1.4, 1.3, -.7, .7, (238, 178, 40)); s.rec(x, z, h, -1.1, .1, -.55, .55, (70, 66, 58)); s.rec(x, z, h, 1.65, 1.95, -1.35, 1.35, (206, 146, 28))
        elif k == 'tarn': s.shape(x, z, h, [(-2.3, -1.2), (1.6, -1.2), (2.4, -.6), (2.4, .6), (1.6, 1.2), (-2.3, 1.2)], (88, 106, 74)); [s.rec(x, z, h, a - .4, a + .4, e * 1.22 - .14, e * 1.22 + .14, (24, 24, 24), None) for a in (-1.6, -.5, .6, 1.5) for e in (-1, 1)]; s.rec(x, z, h, -1.9, .2, -.8, .8, (108, 126, 90)); s.disc(x, z, h, .9, -.45, .3, (70, 86, 60)); s.disc(x, z, h, .9, .45, .3, (70, 86, 60))
        elif k == 'bigtom': s.rec(x, z, h, -3.3, 3.3, -1.2, 1.2, (232, 152, 36)); [s.rec(x, z, h, a - .4, a + .4, e * 1.25 - .14, e * 1.25 + .14, (24, 24, 24), None) for a in (-2.4, -1.3, 1.4, 2.4) for e in (-1, 1)]; q = h if boom is None else boom; s.rec(x, z, q, -1.1, 1.0, -.9, .9, (196, 120, 24)); s.rec(x, z, q, -.6, reach, -.26, .26, (250, 214, 90)); s.disc(x, z, q, reach, 0, .28, (60, 60, 60))
        elif k == 'ironhill': [s.rec(x, z, h, -2.7, 2.7, e * 1.12 - .34, e * 1.12 + .34, (50, 50, 44)) for e in (-1, 1)]; s.rec(x, z, h, -2.5, 2.5, -.9, .9, (104, 112, 72)); s.shape(x, z, h, [(-1.2, -.95), (.5, -.95), (1.1, -.45), (1.1, .45), (.5, .95), (-1.2, .95)], (124, 132, 88))
        elif k == 'lowloader': s.rec(x, z, h, -6.0, .6, -1.25, 1.25, (120, 116, 108)); s.rec(x, z, h, .9, 3.6, -1.25, 1.25, (168, 52, 40)); s.rec(x, z, h, 2.6, 3.1, -1.0, 1.0, (176, 206, 216), None)
        elif k == 'tanker': s.rec(x, z, h, -3.2, 1.4, -1.15, 1.15, (188, 194, 198)); [s.rec(x, z, h, a, a + .12, -1.1, 1.1, (120, 126, 130), None) for a in (-2.2, -.9, .4)]; s.rec(x, z, h, 1.6, 3.2, -1.1, 1.1, (168, 52, 40)); s.rec(x, z, h, 2.4, 2.75, -.9, .9, (176, 206, 216), None)
        elif k == 'car': s.rec(x, z, h, -2, 2, -.8, .8, col or (60, 66, 58)); s.rec(x, z, h, -.9, .7, -.65, .65, (170, 200, 210), None); s.rec(x, z, h, -.6, .4, -.7, .7, col or (60, 66, 58), None)
        elif k == 'mallory': s.shape(x, z, h, [(-3.6, -.35), (2.6, -.45), (4.2, 0), (2.6, .45), (-3.6, .35)], (226, 230, 232)); s.shape(x, z, h, [(.9, -.4), (-.9, -4.0), (-1.7, -4.0), (-1.3, -.4)], (206, 60, 48)); s.shape(x, z, h, [(.9, .4), (-.9, 4.0), (-1.7, 4.0), (-1.3, .4)], (206, 60, 48)); s.shape(x, z, h, [(-2.8, 0), (-3.7, -1.6), (-4.1, -1.6), (-3.9, 0), (-4.1, 1.6), (-3.7, 1.6)], (206, 60, 48)); s.rec(x, z, h, 1.0, 2.6, -.26, .26, (80, 110, 130))
        elif k == 'founder': s.shape(x, z, h, [(-4.6, -.6), (2.6, -.5), (6.0, 0), (2.6, .5), (-4.6, .6)], (150, 160, 168)); s.shape(x, z, h, [(1.6, -.5), (-3.0, -3.5), (-4.2, -3.5), (-4.0, -.5)], (120, 130, 140)); s.shape(x, z, h, [(1.6, .5), (-3.0, 3.5), (-4.2, 3.5), (-4.0, .5)], (120, 130, 140)); s.rec(x, z, h, 2.0, 3.8, -.28, .28, (60, 84, 100))
        elif k == 'heli':
            s.shape(x, z, h, [(-.6, -.18), (-5.2, -.12), (-5.2, .12), (-.6, .18)], (60, 96, 150)); s.shape(x, z, h, [(-1.4, -.9), (1.2, -.9), (2.2, 0), (1.2, .9), (-1.4, .9)], (60, 96, 150)); s.rec(x, z, h, .9, 1.7, -.5, .5, (176, 206, 216), None); s.rec(x, z, h, -5.4, -4.8, -.7, .7, (40, 60, 90)); q, t = s.p(x, z); R = 4.4 * s.k * SS; s.d.ellipse([q - R, t - R, q + R, t + R], outline=(240, 240, 240, 130), width=s.w(.08))
            for a in (.5, 2.07): s.line([(x + math.cos(h + a) * 4.4, z + math.sin(h + a) * 4.4), (x - math.cos(h + a) * 4.4, z - math.sin(h + a) * 4.4)], (30, 30, 30), .22)
        elif k == 'wagon': s.rec(x, z, h, -4.1, 4.1, -1.2, 1.2, (110, 88, 66)); [s.line([(x + math.cos(h) * a - math.sin(h) * b, z + math.sin(h) * a + math.cos(h) * b) for b in (-1.1, 1.1)], (70, 54, 40), .1) for a in (-3, -1.5, 0, 1.5, 3)]
    def tree(s, x, z, r=1.5): q, t = s.p(x, z); R = r * s.k * SS; s.d.ellipse([q - R * .8, t - R * .7, q + R * 1.25, t + R * 1.3], fill=(20, 30, 10, 90)); s.d.ellipse([q - R, t - R, q + R, t + R], fill=(44, 74, 28)); s.d.ellipse([q - R * .7, t - R * .8, q + R * .45, t + R * .35], fill=(66, 102, 40))
    def hall(s, h, lv, col=None, floor=FLOOR):
        b = h['box']; edge = NEW[h['lv']] if h['lv'] == lv else WALL; s.box([b[0] + .25, b[1] + .3, b[2] + .5, b[3] + .55], (0, 0, 0, 60)); s.box(b, floor)
        for i in range(1, int((b[2] - b[0]) / 2)): s.line([(b[0] + 2 * i, b[1]), (b[0] + 2 * i, b[3])], (120, 112, 98, 60), .05)
        for i in range(1, int((b[3] - b[1]) / 2)): s.line([(b[0], b[1] + 2 * i), (b[2], b[1] + 2 * i)], (120, 112, 98, 60), .05)
        for n, w in hall_boxes(h): s.box([w[0] - .1, w[1] - .1, w[2] + .1, w[3] + .1], INK)
        for n, w in hall_boxes(h): s.box(w, edge)
        for d in h['doors']:
            q = side_box(b, d[0], (.08, .28)); ax = 0 if d[0] in 'NS' else 1; q = list(q); q[ax], q[ax + 2] = d[1], d[2]; s.box(q, (240, 196, 60, 210))
    def save(s, name, title, sub, scale=10):
        r = 23 * SS
        for n, x, z, col in s.over:
            a, b = s.p(x, z); a, b = min(max(a, r + 8), W * SS - r - 8), min(max(b, r + 8), s.h * SS - r - 8); s.d.ellipse([a - r, b - r, a + r, b + r], fill=INK, outline=col, width=5 * SS); s.d.text((a, b + SS), str(n), font=F(25 * SS), fill=(255, 255, 255), anchor='mm')
        im = s.im.resize((W, s.h), Image.LANCZOS); d0 = ImageDraw.Draw(im); f, fb = F(27, False), F(23)
        def wrap(t, mx):
            o, l = [], ''
            for w in t.split(' '):
                if d0.textlength(l + w, font=f) > mx: o.append(l.strip()); l = ''
                l += w + ' '
            return o + [l.strip()]
        rows = [(n, wrap(t, W - 130), c) for n, t, c in s.items]; ph = 34 + sum(len(l) * 36 + 15 for _, l, _ in rows); out = Image.new('RGB', (W, 118 + s.h + ph), INK); out.paste(im, (0, 118)); d = ImageDraw.Draw(out)
        d.text((28, 20), title, font=F(42), fill=CREAM); d.text((28, 74), sub, font=F(25, False), fill=(205, 194, 160)); d.rectangle([0, 114, W, 118], fill=GOLD); d.rectangle([0, 118 + s.h, W, 122 + s.h], fill=GOLD); y = 118 + s.h + 26
        x1 = W - 28 - scale * s.k; d.line([(x1, 98), (x1 + scale * s.k, 98)], fill=CREAM, width=4); [d.line([(x1 + i * scale * s.k, 90), (x1 + i * scale * s.k, 106)], fill=CREAM, width=4) for i in (0, 1)]; d.text((x1 + scale / 2 * s.k, 80), f'{scale} metres', font=F(20), fill=CREAM, anchor='mm')
        for n, ls, c in rows:
            d.ellipse([30, y, 74, y + 44], fill=INK, outline=c, width=5); d.text((52, y + 22), str(n), font=fb, fill=(255, 255, 255), anchor='mm')
            for i, l in enumerate(ls): d.text((96, y + 5 + i * 36), l, font=f, fill=CREAM)
            y += len(ls) * 36 + 15
        keys = list(NEW.values()) + [v for v in C.values()] + [GOLD, CREAM, INK, (255, 255, 255), (44, 86, 140), (92, 104, 62), (112, 122, 78), (238, 178, 40), (232, 152, 36), (226, 230, 232), (206, 60, 48), (60, 96, 150), (214, 70, 58), (90, 130, 190), (120, 170, 100), (255, 226, 80), (120, 170, 255), (120, 230, 230), (255, 170, 90), (255, 140, 120)]; keys = list(dict.fromkeys(keys)); rest = out.quantize(256 - len(keys), method=Image.Quantize.MEDIANCUT).getpalette()[:3 * (256 - len(keys))]; pal = Image.new('P', (1, 1)); pal.putpalette(sum((list(c) for c in keys), []) + rest)
        out.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(OUT, name + '.png'), optimize=True); print(name, out.size, os.path.getsize(os.path.join(OUT, name + '.png')) // 1024, 'KiB')
def ring(m, g, fill=ROAD, edge=(226, 218, 190), marks=True):
    q, _ = rounded(ring_pts(g), g['r'], .4); q = q[:-1] + q[:4]; m.line(q, (190, 182, 160), 2 * g['half'] + .5); m.line(q, fill, 2 * g['half'])
    if marks: m.line(q, edge, .13, 2.2)
def ground_of(m, sid, lv, items=True, people=True, parks=True):   # everything in one site at a level
    S = SITES[sid]
    for h in S['halls']:
        if on(h, lv): m.hall(h, lv)
    for q in S['solids']:
        if not on(q, lv) or q['k'] in ('none', 'fence'): continue
        b, k = q['box'], q['k']; hi = q['lv'] == lv
        if not q.get('in') and k not in ('bay',): m.box([b[0] + .15, b[1] + .2, b[2] + .3, b[3] + .35], (0, 0, 0, 70))
        if k == 'bay': m.box(b, (0, 0, 0, 0), C['bay'], .16); [m.line([(b[0] + .3, z), (b[2] - .3, z)], (120, 110, 90), .16) for z in (b[1] + 1, (b[1] + b[3]) / 2, b[3] - 1)]
        elif k == 'mess': m.box(b, C['mess'], INK, .07); m.line([(b[0], (b[1] + b[3]) / 2), (b[2], (b[1] + b[3]) / 2)], (90, 60, 30), .1)
        else: m.box(b, C.get(k, (120, 110, 90)), NEW[q['lv']] if hi else INK, .1)
    for f in S['fences']:
        if on(f, lv):
            if 'not open yet' in f['id']:
                b = f['box']; m.gravel(b); m.box(b, (96, 62, 44, 120)); rnd = random.Random(5)
                for _ in range(int((b[2] - b[0]) * (b[3] - b[1]) / 5)): x, z = rnd.uniform(b[0] + .6, b[2] - .9), rnd.uniform(b[1] + .6, b[3] - .7); m.box([x, z, x + rnd.uniform(.3, .7), z + .3], (150, 84, 58))
            if f.get('round') and f.get('low'):
                x0, z0, x1, z1 = f['box']; R = f['round']
                for cx, cz, a0 in ((x0 + R, z0 + R, 180), (x1 - R, z0 + R, 270), (x1 - R, z1 - R, 0), (x0 + R, z1 - R, 90)): m.line([(cx + R * math.cos(math.radians(a0 + t * 3)), cz + R * math.sin(math.radians(a0 + t * 3))) for t in range(31)], (240, 236, 220), .1)
            for n, b in fence_boxes(f, lv):
                if f.get('round') and f.get('low') and 'c' in n.split(' ')[-1]: continue
                m.fence(b, NEW[f['lv']] if f['lv'] == lv and not f.get('low') and 'not open' not in f['id'] else C['fence'], f.get('low'))
    if parks:
        for q in S.get('park', []):
            if on(q, lv): b = q['box']; v = b[3] - b[1] > b[2] - b[0]; m.veh('mallory' if q['k'] == 'plane' else q['k'], (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, math.pi / 2 if v else 0)
    if people:
        for q in S['spots']:
            if on(q, lv) and q['role'] not in ('all',): m.man(*q['at'], {'guard': (120, 170, 255), 'queue': (255, 255, 255), 'visitor': (255, 255, 255), 'owner': (255, 255, 255), 'technician': (120, 230, 230), 'engineer': (120, 230, 230), 'manager': (255, 170, 90), 'driver': (255, 140, 120), 'pilot': (255, 140, 120)}.get(q['role'], (255, 226, 80)))
def outside(m):   # river, bridge, roads and railway round the works
    m.river()
def bridge_road(m, north=-15.6, more=()):
    m.roads(list(more) + [([(-48, north), (-48, 60.4)], 5.6, 4, [[-60, 13.2, -36, 19.2]])]); d = [-51.8, 40, -43.4, 60]; m.box([-44.4, 60, -42.9, 62.6], (170, 164, 150)); m.box([d[0] + .6, d[1] + .3, d[2] + .9, d[3] + .3], (0, 0, 0, 90)); m.box(d, (170, 164, 150), INK, .1); m.box([-51.2, 40, -45.0, 60], ROAD); m.line([(-48.1, 40), (-48.1, 60)], (226, 218, 190), .14, 1.6)
    for z in (40, 50, 60): m.line([(-51.8, z), (-43.4, z)], (232, 226, 206), .2)
    for x in (-51.85, -43.25): m.box([x - .16, 40, x + .16, 60], (98, 70, 54), INK, .05)
def plant2_ground(m, lv):
    m.gravel([-72, 62, 12, 132]); m.box([-52.4, 60, -44.6, 72], ROAD); m.box([-44.4, 60, -42.9, 70.2], (170, 164, 150)); ring(m, SITES['plant2']['ring']); m.box([-52.4, 69, -44.6, 72], ROAD); m.box([-53.8, 75.6, -45.0, 87], ROAD); m.poly([(x, z) for x, z in ((-57.0, 78), (-45, 78), (-45, 86), (-47, 90), (-50, 91.6), (-53.4, 91.2), (-56.6, 88))], ROAD); m.box([-65, 87.6, -57, 93.4], (150, 142, 124)); m.box([-45, 87.8, 4.6, 93.4], (150, 142, 124)); m.box([-64.6, 104.8, 4.6, 110.6], (150, 142, 124)); m.box([-41.0, 86.6, -36.6, 105], (150, 142, 124))
    for z in (90.5, 107.4):
        for o in (-.8, .8): m.line([(-45 if z < 100 else -57, z + o), (-4 if z < 100 and lv > 13 else -20 if lv > 13 or z < 100 else -27, z + o)], (240, 196, 60), .1)
    for x0, x1, z in ((-44.8, -43.0, 72.5), (2.2, 3.8, 72.5)):
        for i in range(5): m.box([x0, 70.2 + i, x1, 70.7 + i], (232, 228, 214))
P2 = SITES['plant2']; H = {h['id']: h['box'] for S in SITES.values() for h in S['halls']}
def label(m, lv, names, size=.95):
    for k, t in names:
        b = H.get(k); m.text((b[0] + b[2]) / 2, b[3] - size * (.95 + .6 * t.count('\n')), t, size=size)
def overview():
    m = Map([-92, -92, 236, 142]); outside(m); m.rail([(-92, -24), (236, -24)]); bridge_road(m, -9, [([(-92, 16.2), (98, 16.2)], 5.2, 4, [[-52, 13, -44, 20]]), ([(-48, -4), (-48, -9), (-58.6, -18.5), (-58.6, -32)], 5.6, 6, True)])
    m.gravel([-44.6, -7, -39, 12.9]); plant2_ground(m, 15); ground_of(m, 'plant2', 15, people=False); m.gravel([12, 63, 38, 88]); ground_of(m, 'power', 15, people=False); ironhill_ground(m); ground_of(m, 'ironhill', 15, people=False); airfield_ground(m); ground_of(m, 'airfield', 16, people=False); m.line(rounded([(1.7, 40), (1.7, 34.2), (-46, 34.2)], 3.8, .3)[0], (150, 142, 124), 3.4)
    rnd = random.Random(9); keep = [f['box'] for S in SITES.values() if not S.get('own') for f in S['fences']] + [[-46, -30, 66, 34], [-62, -90, -44, 64], [-92, 12, 240, 21], [-92, -29, 240, -19]]
    for _ in range(420):
        x, z = rnd.uniform(-90, 234), rnd.uniform(-90, 140); a, c = banks(x)
        if a - 4 < z < c + 4 or any(b[0] - 3 < x < b[2] + 3 and b[1] - 3 < z < b[3] + 3 for b in keep): continue
        m.tree(x, z, rnd.uniform(1.3, 2.4))
    big = dict(size=5, px=25); m.text(12, 1, 'PLANT 1: the works today', **big); m.text(-30, 97, 'PLANT 2: Heavy Works\nthe old brickworks', **big); m.text(-25, -60, 'IRONHILL\nproving ground', **big); m.text(161, 9, 'ASHCOMBE FLATS\nthe airfield', **big); m.text(66, 90, 'Power station', px=21); m.line([(47, 90), (38, 82)], CREAM, .5); m.text(150, 65, 'RIVER WEND', px=22, bg=None, col=(196, 220, 226)); m.text(78, 21.6, 'MILL ROAD', px=17, bg=None); m.text(66, -28.6, 'MAIN RAILWAY', px=17, bg=None)
    # the town square, by car
    x0, z0 = 78, 96; m.box([x0 - 1.4, z0 - 1.4, x0 + 65.4, z0 + 44], INK, GOLD, .6); square(m, x0, z0); m.text(x0 + 32, z0 + 40.4, 'THE TOWN SQUARE, by car', px=20)
    m.num(-41.5, -14, 'The shuttle lorry\'s stand, behind the quality lab (Level 13): valves, precision parts, beams and pipes are loaded here.', NEW[13]); m.num(-48, 36, 'Bridge Road and the new bridge over the Wend (Level 13), straight across Mill Road from the shuttle\'s stand.', NEW[13])
    m.num(-64, 116, 'Plant 2 inside its secure fence, with the test track running right round it (Level 13).', NEW[13]); m.num(1.7, 49, 'The river ford behind the offices, where the Tarn carrier swims (Level 14).', NEW[14]); m.num(24, 92, 'Our own power station, next to plant 2 (Level 15).', NEW[15])
    m.num(-66, -19, 'Ironhill Lane and a level crossing over the railway, up to the proving ground (Level 15). Finished tanks leave from its own railway ramp.', NEW[15]); m.num(100, 3, 'The aircraft works, hangar, control tower and runway (Level 16). Mill Road simply carries on to its gate.', NEW[16]); m.num(x0 + 4, z0 + 4, 'Headquarters on the town square, with the statue of Walter Ashford (Level 16).', NEW[16])
    m.save('act4_overview', 'Act IV: the whole valley, Levels 13 to 16', 'Everything to one scale. Coloured rings show the level: gold 13, blue 14, violet 15, green 16', 50)
def bridge():
    m = Map([-70, -21, -4, 64]); outside(m); m.rail([(-76, -24), (0, -24)]); m.gravel([-44.55, -7, -39.1, 12.8]); m.disc(-45.4, -13.2, 0, 0, 0, 6.35, (196, 188, 168), None); bridge_road(m, -10, [([(-41.7, -13), (-41.7, 4.4), (-47.0, 12.0)], 3.4, 4, False), ([(-72, 16.2), (-30, 16.2)], 5.2, 4, [[-52, 13, -44, 20]])]); m.disc(-45.4, -13.2, 0, 0, 0, 6.1, ROAD, None)
    a, b = m.p(-39.6, -4.4), m.p(-26, 13.1); w = BASE.crop([int((-39.6 + 46) * PPM), int((-4.4 + 30) * PPM), int(20 * PPM), int((13.1 + 30) * PPM)]).resize((int(b[0] - a[0]), int(b[1] - a[1])), Image.LANCZOS); m.im.paste(w, (int(a[0]), int(a[1]))); m.d = ImageDraw.Draw(m.im, 'RGBA')
    m.gravel([-39.4, -4.2, -38.6, 0.2]); m.gravel([-39.4, 9.2, -38.6, 11.8]); m.gravel([-74, 62, 0, 66]); m.box([-52.4, 60, -44.6, 66], ROAD); m.box([-44.4, 60, -42.9, 66], (170, 164, 150)); ground_of(m, 'west', 13)
    for n, b in fence_boxes(P2['fences'][0], 13): m.fence(b, NEW[13])
    m.splay(-50.8, 18.8, -1, 1)
    for i in range(6): m.box([-50.4 + i * .9, 13.0, -49.95 + i * .9, 13.6], (232, 228, 214)); m.box([-50.4 + i * .9, 18.9, -49.95 + i * .9, 19.5], (232, 228, 214))
    m.arrow([(-49.7, 38), (-49.7, 22)], C['way'], .5); m.arrow([(-49.7, 8), (-49.7, -14), (-45.6, -18), (-41.9, -14), (-41.7, -7.6)], C['way'], .5, 3.6); m.arrow([(-43.8, 6.8), (-46.4, 10.6), (-46.4, 27)], C['way'], .5, 3); m.arrow([(-30.4, -2.05), (-38.4, -2.05)], C['beams'], .42); m.arrow([(-24.9, 9.9), (-39.8, 10.4), (-39.8, 0.4)], C['parts'], .36, 1); m.veh('fork', -31.6, -2.05, math.pi)
    m.veh('shuttle', -46.6, 46, math.pi / 2); m.veh('car', -58, 17.4, math.pi, (150, 52, 44)); rnd = random.Random(3)
    for x, z in ((-60, 5), (-64, -8), (-56, 28), (-66, 34), (-34, 27), (-28, 36), (-20, 26), (-22, 37), (-62, 24)): m.tree(x, z, rnd.uniform(1.3, 1.9))
    for i in range(7): m.man(-41.6 + (i % 4) * 1.1, 33.4 + (i // 4) * 1.3, (214, 70, 58))
    m.line([(-51.2, 38.6), (-45.0, 38.6)], (214, 50, 50), .22); m.text(-33.2, 4.6, 'Quality lab', size=.85); m.text(-20, -14.5, 'Melt shop', size=.85); m.text(-20.4, 6.6, 'Forklift yard', size=.85); m.text(-64, 14.9, 'MILL ROAD', size=.9, bg=None); m.text(-20, 49.6, 'RIVER WEND', size=1.3, bg=None, col=(196, 220, 226)); m.text(-55.2, 30, 'BRIDGE\nROAD', size=.9, bg=None); m.text(-9, 26.5, 'Our offices', size=.85); m.text(-60.5, 63.2, 'PLANT 2', size=.95)
    m.num(-43.9, -1.4, 'The shuttle lorry\'s stand. It comes over the bridge, turns round at the top, and stops here facing home. Fenced, with its own gates.', NEW[13]); m.num(-36.6, -3.1, 'Beams: the beam truck comes past the lab as it does now, on through a new gate, and lays them straight on the lorry\'s side.'); m.num(-32.6, 10.9, 'Valves, pipes and precision parts: two new racks along the lab\'s south wall, then by trolley through a hand gate. No lane is crossed.')
    m.num(-52.6, 11, 'The crossroads. The shuttle stops and gives way to every lorry and car on Mill Road.', NEW[13]); m.num(-53.4, 50, 'The bridge: two lanes, a footpath on its east side, and three steel joints that rumble as the lorry crosses.', NEW[13]); m.num(-37.4, 35.6, 'Monday\'s opening: the mayor, a ribbon across the road, and the town band on the grass.'); m.num(-53.6, 60.6, 'Plant 2\'s gate. Walk over the bridge, or drive, to switch works. The camera and the crew list change to that site.', NEW[13])
    m.num(-58.6, 21.4, 'Heavy lorries for plant 2 come and go by the west end of Mill Road, so they never pass the works\' gates. This corner is cut back for them.', NEW[13])
    m.save('level13_bridge', 'Level 13: the shuttle, the crossroads and the bridge', 'Mon 6 to Mon 13 March 1978 · the west side of the works you have now', 10)
def plan13():
    m = Map([-75, 57, 15, 134.5], False); outside(m); bridge_road(m); plant2_ground(m, 13); m.gravel([-70.6, 63, -58, 68.8]); ground_of(m, 'plant2', 13)
    b = [-67.5, 64, -61, 67.8]; [m.disc((b[0] + b[2]) / 2 + random.Random(i).uniform(-2.2, 2.2), 66 + random.Random(i + 40).uniform(-1, 1), 0, 0, 0, .8, (150 + i % 3 * 12, 140 + i % 3 * 10, 118), None) for i in range(16)]; m.veh('abel', -59.7, 66, math.pi)
    m.disc(-51, 80.6, 0, 0, 0, 1.0, (120, 66, 46)); m.disc(-51, 80.6, 0, 0, 0, .5, (34, 28, 24)); m.rollers([-53.4, 97.4, -47.2, 99.6]); [m.box([x, 97.8, x + 1.1, 99.2], (60, 150, 170), INK, .07) for x in (-52.8, -50.8, -48.8)]; m.box([-62.0, 97.6, -60.4, 99.2], (60, 150, 170), INK, .07); m.box([-32.6, 100.2, -30.6, 101.8], (238, 178, 40), INK, .08); m.veh('dunmore', -51, 117.3, math.pi / 2); m.veh('dunmore', -30, 126.4 + 2.1, math.pi, (120, 60, 44)); m.veh('fork', -38.8, 94.6, math.pi / 2)
    m.arrow([(-44.2, 81.8), (-35, 81.8)], C['way'], .34); m.arrow([(-38.2, 83.4), (-38.2, 89.8), (-44.6, 89.8), (-44.6, 93.2)], C['parts'], .34); m.arrow([(-37.4, 90.2), (-30.9, 90.2), (-30.9, 96)], C['beams'], .34); m.arrow([(-54.8, 102.4), (-56, 102.4), (-56, 105.4), (-61.1, 105.4), (-61.1, 101)], C['engine'], .34); m.arrow([(-60.2, 104.4), (-60.2, 107.4), (-48, 107.4), (-48, 111)], C['engine'], .34); m.arrow([(-27.3, 101.8), (-27.3, 107.4), (-55.5, 107.4), (-55.5, 113.4)], C['frame'], .34)
    m.arrow([(-46.5, 64), (-46.5, 77.4)], C['way'], .4); m.arrow([(-49.0, 90.2), (-54.8, 89.6), (-55.4, 82), (-50.2, 73), (-49.9, 65)], C['way'], .4, 3.5); m.arrow([(-51, 121), (-51, 128.5), (-58.5, 128.5)], C['out'], .5, 4); m.arrow([(-68.5, 104), (-68.5, 90)], C['out'], .5); m.arrow([(-12, 72.5), (0, 72.5)], C['out'], .5)
    label(m, 13, [('Low bay', 'Low bay (stores)'), ('Drawing office', 'Drawing\noffice'), ('Mess and first aid', 'Mess, 24 seats'), ('Engine test cell', 'Test cell'), ('Engine line', 'Engine line'), ('Heavy press', 'Heavy press'), ('Vehicle hall', 'Vehicle hall')]); m.text(-10.5, 108.5, 'Old kilns: opens at\nLevels 14 and 15', size=1.05); m.text(-25, 71.2, 'TEST TRACK', size=1.0, bg=None); m.text(-18, 59.2, 'RIVER WEND', size=1.1, bg=None, col=(196, 220, 226))
    m.num(-49.0, 61.6, 'The gate. Len Barlow lifts the barrier; staff show a pass at the small gate beside it. The fence closes the whole works.', NEW[13]); m.num(-45.2, 85.8, 'The shuttle stops here and is unloaded into the low bay, then drives round the old kiln chimney and home. The chimney is plant 2\'s landmark.', NEW[13]); m.num(-34, 76.7, 'The river side. On Thursday the Wend rises to the low bay\'s doors and the crew lays sandbags. The sandbag store ($2.2M) keeps the bay open.'); m.num(-55.7, 98, 'Engine line and test cell. Two valves and four precision parts make an Ashford Six; each engine runs behind the blast wall before it is used.'); m.num(-34.8, 95.8, 'The heavy press makes frames from beams: three operators.')
    m.num(-47.6, 121.6, 'Vehicle hall: the Abel bulldozer and the Dunmore lorry are built in the marked bay and drive out onto the track.'); m.num(7.2, 98, 'The test track, right round the works. Its gates shut while a vehicle runs, and everyone\'s work, tap, WC and dinner are inside it.', NEW[13]); m.num(-11.4, 66, 'Handover park: five Dunmores wait for the army convoy. Their drivers sign at the guard hut.'); m.num(-66.2, 69.6, 'Gravel ground: you drive the first Abel here and push the heap.'); m.num(-6.8, 82.2, 'The locked drawing office and Sam Whitaker\'s desk. The major\'s security walk ends here.'); m.num(-59.4, 79.4, 'Plant 2\'s own transformer, 60 more power.')
    m.save('level13_plan', 'Level 13: Second Plant, Heavy Works', 'Mon 6 to Mon 13 March 1978 · roofs off · dots are work spots · arrows show how things move', 10)
def plan14():
    m = Map([-75, 30, 15, 134.5]); outside(m); bridge_road(m); plant2_ground(m, 14); m.box([-0.8, 56.4, 4.2, 70], (150, 142, 124)); m.line(rounded([(1.7, 42.4), (1.7, 34.2), (-47, 34.2)], 3.8, .2)[0], (150, 142, 124), 4.2); m.box([-51.0, 31, -45.2, 39], ROAD); m.line([(-48, 31), (-48, 39.6)], (226, 218, 190), .14, 1.6); ground_of(m, 'plant2', 14)
    m.disc(-51, 80.6, 0, 0, 0, 1.0, (120, 66, 46)); m.disc(-51, 80.6, 0, 0, 0, .5, (34, 28, 24)); m.rollers([-53.4, 97.4, -47.2, 99.6]); m.rollers([-23.6, 98.4, -15.8, 100.8]); m.box([-20.6, 98.2, -19.0, 101.0], (62, 100, 126), INK, .1); [m.box([-18.4 + i * 1.2, 99.0, -17.5 + i * 1.2, 100.2], (255, 128, 40)) for i in range(2)]; m.veh('tarn', -1.9, 99.6, 0)
    for x, z, a in ((-4.2, 98.4, .8), (0.6, 98.4, 2.3)): m.disc(x, z, 0, 0, 0, .42, (240, 130, 30)); m.line([(x, z), (x + math.cos(a) * 1.3, z + math.sin(a) * 1.0)], (240, 130, 30), .3)
    m.veh('tarn', -51, 117.3, math.pi / 2); [m.line([(1.7 + e * (1.2 + t * .28), 46.8 + t * 1.0) for t in range(k, 9)], (216, 232, 238, 200 - 40 * k), .2) for e in (-1, 1) for k in (0, 2)]; [m.line([(1.7 - .5 - i * .25, 51.4 + i * 1.1), (1.7 + .5 + i * .25, 51.4 + i * 1.1)], (216, 232, 238, 170 - i * 30), .14) for i in range(4)]
    m.veh('tarn', 1.7, 48.5, -math.pi / 2); m.veh('abel', 8, 64, math.pi / 2)
    for x in (-1.1, 4.5):
        for z in (39.0, 41.4, 57.6, 60.6): m.disc(x, z, 0, 0, 0, .3, (220, 50, 44))
    m.arrow([(-37.4, 90.4), (-20.6, 90.4), (-20.6, 95.2)], C['beams'], .34); m.arrow([(-13.6, 101.4), (-13.6, 103.0), (-10.4, 103.0), (-8.9, 101), (-8.9, 92), (-4.7, 92), (-4.7, 96)], C['plate'], .34); m.arrow([(-1.9, 102.4), (-1.9, 107.4), (-55.5, 107.4), (-55.5, 113)], C['frame'], .34); m.arrow([(-51, 121), (-51, 128.5), (-59, 128.5)], C['out'], .5, 4); m.arrow([(-10, 72.5), (1.7, 72.5), (1.7, 58)], C['out'], .5, 4); m.arrow([(1.7, 45), (1.7, 34.2), (-18, 34.2)], C['out'], .5, 3.8); m.arrow([(-30, 34.2), (-46.4, 34.2), (-46.4, 39.6)], C['out'], .5, 3.8); m.veh('tarn', -23.6, 34.2, math.pi)
    label(m, 14, [('Low bay', 'Low bay'), ('Mess and first aid', 'Mess, now 48 seats'), ('Engine line', 'Engine line'), ('Heavy press', 'Heavy press'), ('Vehicle hall', 'Vehicle hall'), ('Plate mill', 'Plate mill'), ('Robot weld cell', 'Robot weld cell'), ('Battery house', 'Batteries'), ('Drawing office', 'Drawing\noffice'), ('Engine test cell', 'Test cell')]); m.text(-10.5, 117, 'Old kilns: opens at Level 15', size=1.05); m.text(-30, 50, 'RIVER WEND', size=1.4, bg=None, col=(196, 220, 226)); m.text(-1, 31.3, 'Our offices are just behind', size=.8)
    m.num(-13.6, 96.2, 'The plate mill: one beam in, two glowing armour plates out. Two operators.', NEW[14]); m.num(2.2, 95.6, 'The robot weld cell. Two arms weld the Tarn\'s hull inside a fence; nobody can walk in while they move. A technician stands at the panel.', NEW[14]); m.num(-53.2, 95.4, 'Your choice: which line goes robotic first, the engines, the plate mill or the parts lathe. The map shows the operator it frees and the feeding it does not.'); m.num(-57.6, 116.4, 'The first Tarn: a hull, an engine and four precision parts. Heated doors ($5.2M) keep the snow out of the hall.')
    m.num(-58.6, 82.0, 'The battery house keeps the robots running for 60 seconds in a power cut.', NEW[14]); m.num(-3.9, 66.6, 'The river gate. The Tarn drives down the marked ramp into the icy water.', NEW[14]); m.num(7.4, 47, 'The ford. The Tarns swim across in fives and climb out behind our offices, where Major Reece signs. Red posts mark the way.', NEW[14]); m.num(-36, 36.8, 'Home again by a new path along the river bank and over the bridge. There is no room to turn round behind the offices.', NEW[14]); m.num(10.6, 67.2, 'A recovery tractor stands by with its winch for every crossing.', NEW[14])
    m.save('level14_plan', 'Level 14: Automated Line', 'Mon 8 to Mon 15 January 1979 · blue is new · roofs off', 10)
def plan15():
    m = Map([-75, 57, 41, 134.5], False); outside(m); bridge_road(m); plant2_ground(m, 15); m.gravel([12, 63, 38, 88]); m.box([-0.8, 56.4, 4.2, 70], (150, 142, 124)); m.box([-12.6, 63, -4.6, 69], (170, 164, 150), GOLD, .12); m.roads([([(4.6, 67.6), (29.5, 67.6)], 3, 3, False), ([(15, 67.6), (15, 81)], 3, 3, False)]); ground_of(m, 'plant2', 15); ground_of(m, 'power', 15)
    m.disc(-51, 80.6, 0, 0, 0, 1.0, (120, 66, 46)); m.disc(-51, 80.6, 0, 0, 0, .5, (34, 28, 24)); m.disc(33, 84.3, 0, 0, 0, 2.3, (206, 210, 212)); m.disc(33, 84.3, 0, 0, 0, .3, (120, 120, 120)); [m.box([21 + i * 2.6, z, 23 + i * 2.6, z + 2], (92, 140, 168), INK, .08) for i in range(4) for z in (72.6, 76.8)]
    m.veh('ironhill', -9.5, 116.9, math.pi / 2); m.veh('bigtom', -3.6, 116.7, math.pi / 2, boom=math.pi, reach=5.9); m.veh('bigtom', -51, 117.3, math.pi / 2); m.veh('bigtom', -8.6, 66.3, -math.pi / 2, boom=0); m.veh('tanker', 15, 77, -math.pi / 2); m.veh('ironhill', -30, 128.5, math.pi); [m.rec(-37.3, 117.6 + e, 0, -2.2, 2.2, -.3, .3, (50, 50, 44)) for e in (-.55, .55)]; m.disc(-26, 117.7, 0, 0, 0, 1.0, (124, 132, 88)); m.disc(-15.3, 117.8, 0, 0, 0, .9, (124, 132, 88)); m.disc(-15.3, 120.2, 0, 0, 0, .9, (124, 132, 88)); [m.box([-6.8 + i * 1.9, 80.55, -5.6 + i * 1.9, 81.25], (232, 226, 200), INK, .06) for i in range(4)]
    m.arrow([(-38.2, 100), (-38.2, 107.2), (-37.4, 113.4)], C['beams'], .34); m.arrow([(-15.7, 102), (-15.7, 106.6), (-25.8, 106.6), (-25.8, 113.4)], C['plate'], .34); m.arrow([(-1.9, 102.4), (-1.9, 108), (-12.2, 108), (-12.2, 113.6)], C['frame'], .34); m.arrow([(-26.8, 114.6), (-26.8, 109.2), (-13.8, 109.2), (-13.8, 113.6)], C['frame'], .34); m.arrow([(-9.5, 120.6), (-9.5, 128.5), (-22, 128.5)], C['out'], .5, 4); m.line([(35.2, 65.4), (35.2, 56)], C['power'], .3)
    label(m, 15, [('Low bay', 'Low bay'), ('Mess and first aid', 'Mess'), ('Engine line', 'Engines'), ('Heavy press', 'Heavy press'), ('Vehicle hall', 'Vehicle hall'), ('Plate mill', 'Plate mill'), ('Robot weld cell', 'Robot weld'), ('Track shop', 'Track shop'), ('Turret line', 'Turret line'), ('Tank hall', 'Tank hall'), ('Research office', 'Research'), ('Drawing office', 'Drawing\noffice'), ('Turbine hall', 'Turbine hall'), ('Engine test cell', 'Test cell')], 1.05)
    m.num(3.2, 79.4, 'The research office, joined to the drawing office: the works\' first desktop computers, Professor Aldous, Ruth Achebe and Ken Ishida.', NEW[15]); m.num(-60.6, 121.4, 'The vehicle hall now builds the Big Tom crane. The first one goes straight to work in the tank hall.'); m.num(-3.0, 64.2, 'Lift-test pad: every new Big Tom lifts a ten-tonne block here before it drives away.', NEW[15]); m.num(-33.2, 112.6, 'The track shop: four beams and six precision parts make a set of tracks.', NEW[15]); m.num(-22.8, 112.6, 'The turret line: four plates and two precision parts make a turret.', NEW[15])
    m.num(2.4, 121.8, 'The tank hall. You hold to lower the turret onto the hull with the crane. Hull, turret, tracks and two engines make one Ironhill.', NEW[15]); m.num(-20, 125.2, 'A finished tank goes round to the gate on a low-loader, over the bridge and up to Ironhill to be tested.'); m.num(27, 64.8, 'The power station: two turbines, 200 more power for every site. Oil comes by tanker. Nobody has to stand by; a mechanic calls.', NEW[15]); m.num(38.0, 60.4, 'The line over the river to plant 1.', NEW[15])
    m.save('level15_plan', 'Level 15: Industrial Group, plant 2 complete', 'Six days in April 1980 · violet is new · roofs off', 10)
def ironhill_ground(m):
    S = SITES['ironhill']; g = S['ring']; m.box([-82, -84, 16, -31], (104, 112, 58, 90))
    for k, (rx, rz) in enumerate(((27, 11.5), (22, 9), (16, 6.5), (10, 4))): a, b = m.p(-34, -72.6); m.d.ellipse([a - rx * m.k * SS, b - rz * m.k * SS, a + rx * m.k * SS, b + rz * m.k * SS], fill=(118 + k * 12, 122 + k * 9, 66 + k * 8, 130))
    ring(m, g, (138, 112, 78), marks=False); m.rail([(-37.8, -28.2), (6, -28.2), (22, -24), (30, -24)], 24)
    for q in S['grounds']:
        b = q['box']
        if q['id'] == 'mud': [m.disc(random.Random(i).uniform(b[0], b[2]), random.Random(i + 90).uniform(b[1] + .8, b[3] - .8), 0, 0, 0, random.Random(i + 7).uniform(.6, 1.5), (84 + i % 3 * 9, 62 + i % 3 * 7, 40), None) for i in range(60)]
        if q['id'] == 'ditch': m.box(b, (64, 48, 32), INK, .1); m.box([b[0] + 1.2, b[1], b[2] - 1.2, b[3]], (52, 72, 78))
        if q['id'] == 'slope': [m.line([(b[0] + 4.4 + i * 4, b[1] + .6), (b[0] + 2 + i * 4, (b[1] + b[3]) / 2), (b[0] + 4.4 + i * 4, b[3] - .6)], (236, 214, 150), .3) for i in range(6)]
    m.gravel([-65.4, -63, -59.2, -41]); m.gravel([-57, -41, -42, -31.2]); q = [a[:2] for a in rounded(S['lanes'][0]['pts'], 8, .5)[0] if a[1] < -33]; m.roads([(q, 4.2, .1, False)]); m.poly([(-62.2, -34.4), (-55, -34.4), (-55, -32), (-55.8, -27.2), (-61.4, -27.2), (-62.2, -32)], ROAD); [m.line([(x, -34.4), (x, -32), (y, -27.2)], (196, 188, 168), .25) for x, y in ((-62.2, -61.4), (-55, -55.8))]; m.gravel([-41, -34.4, -4, -31.2])
def ironhill():
    m = Map([-86, -88, 20, -17]); m.rail([(-110, -24), (40, -24)]); m.road([(-48, -4), (-48, -9), (-58.6, -18.5), (-58.6, -32)], 5.6, 6); ironhill_ground(m); ground_of(m, 'ironhill', 15)
    for z in (-26.6, -21.4): m.line([(-61.8, z), (-55.4, z)], (232, 60, 50), .3); m.line([(-60.6, z), (-59.4, z)], (240, 240, 240), .3); m.line([(-58.2, z), (-57, z)], (240, 240, 240), .3)
    m.box([-44, -29.6, -38, -26.8], (170, 160, 140), INK, .12); [m.line([(-43.4 + i, -29.4), (-43.4 + i, -27)], (120, 110, 96), .1) for i in range(6)]
    b = [-37, -39.6, -17, -34.6]; [m.box([b[0], b[1] + i * 1.25, b[2], b[1] + i * 1.25 + 1.0], (166 + i * 8, 120 + i * 6, 82 + i * 4), INK, .06) for i in range(4)]; rnd = random.Random(2); [m.man(rnd.uniform(-36.4, -17.6), b[1] + rnd.randrange(4) * 1.25 + .5, rnd.choice([(214, 70, 58), (90, 130, 190), (240, 220, 160), (120, 170, 100)])) for _ in range(44)]
    m.veh('ironhill', -24, -47, 0); m.veh('ironhill', -33.5, -28.2, 0); m.veh('ironhill', -24.7, -28.2, 0); m.veh('ironhill', -30, -72, math.pi); m.veh('bigtom', -11.3, -59.75, math.pi, boom=math.pi + .7)
    m.arrow([(-44, -47), (-37, -47)], C['out'], .6); m.arrow([(-8, -47), (3, -47)], C['out'], .6); m.arrow([(10, -55), (10, -64)], C['out'], .6); m.arrow([(-10, -72), (-19, -72)], C['out'], .6); m.arrow([(-56, -64), (-56, -56)], C['out'], .6); m.arrow([(-50, -44), (-50, -28.3), (-45, -28.3)], C['way'], .6, 3); m.arrow([(-60, -19.5), (-60, -36), (-78.6, -42), (-78.6, -52)], C['way'], .6, 8); m.arrow([(-78.6, -55), (-78.6, -60), (-62.4, -60), (-62.4, -55.4)], C['way'], .6, 6); m.arrow([(-62.4, -42), (-62.4, -40), (-57.2, -30), (-57.2, -19)], C['way'], .6, 6)
    m.text(-34, -80.6, 'IRONHILL', size=1.6, bg=None); m.text(-23, -50, 'Mud', size=1.1); m.text(-.8, -76.8, 'Ditch', size=1.1); m.text(-42, -76.6, 'Slope', size=1.1); m.text(2, -22, 'MAIN RAILWAY', size=1.0, bg=None); m.text(-15, -41.0, 'Crowd rail', size=.8, bg=None)
    m.num(-64.6, -23.4, 'The level crossing. Its gates close for every train, and the low-loader waits.', NEW[15]); m.num(-67.6, -49, 'The low-loader drives right round, so it never has to back over the railway. The tank rolls off here, straight onto the course.', NEW[15]); m.num(-47, -50.6, 'Start and finish. Mickey Flynn drives; you may take one tank round yourself, about 40 seconds. You can always skip it.', NEW[15]); m.num(-18, -44.4, 'Mud first. After Thursday\'s downpour it is deep.', NEW[15]); m.num(13.2, -58, 'Then the ditch, and the long slope over the hill.', NEW[15]); m.num(-5, -56.6, 'A track can come off on the slope. Big Tom lifts the tank back onto it: 20 seconds, nothing is lost.', NEW[15]); m.num(-39, -37, 'The grandstand ($12M). The town watches from behind a rail, on a path of its own.', NEW[15]); m.num(-5.6, -34, 'Test hut, tap and WC. A second WC stands by the start.', NEW[15]); m.num(-46.6, -25.6, 'The loading ramp. Tanks drive up it and along the flat wagons, and are chained down.', NEW[15]); m.num(-18, -80.6, 'Tanks are only ever driven here. Nothing is fired, and nothing is a target.', NEW[15])
    m.save('level15_ironhill', 'Level 15: the proving ground on Ironhill', 'Behind the North field, over the railway · bought from Abel Thorne', 10)
def airfield_ground(m):
    S = SITES['airfield']; m.box([96, -19, 226, 44], (112, 128, 62, 60)); m.gravel([97, -18.6, 121, 12]); m.gravel([157, -18, 171, 6]); m.gravel([199, -18, 225.6, 6.4]); m.road([(92, 16.2), (126, 16.2)], 6.4, marks=False); m.rail([(92, -24), (100, -21.8), (132, -21.8)], 14)
    m.poly([(124, 6), (206, 6), (206, 25.4), (124, 25.4)], (150, 150, 146)); [m.line([(x, 6.2), (x, 25.2)], (120, 120, 116), .08) for x in range(130, 206, 6)]; m.box([192.6, 25, 201.4, 32], (150, 150, 146)); m.box([102, 31.4, 222, 41.4], (70, 70, 70), (232, 228, 214), .22); m.line([(108, 36.4), (216, 36.4)], (232, 228, 214), .32, 5)
    for x in (103, 218.2): [m.box([x, 32.4 + i * 1.45, x + 2.8, 33.2 + i * 1.45], (232, 228, 214)) for i in range(6)]
    for x in range(104, 223, 8): m.disc(x, 30.8, 0, 0, 0, .34, (255, 226, 130)); m.disc(x, 42.0, 0, 0, 0, .34, (255, 226, 130))
    q, t = m.p(214, 17); R = 5.4 * m.k * SS; m.d.ellipse([q - R, t - R, q + R, t + R], fill=(120, 120, 118), outline=(255, 222, 70), width=m.w(.35)); m.line(rounded([(126, 14.6), (196.9, 14.6), (196.9, 36.4), (184, 36.4)], 6, .3)[0], (255, 222, 70), .18)
def airfield():
    m = Map([91, -28, 231, 48]); outside(m); m.rail([(80, -24), (240, -24)]); airfield_ground(m); ground_of(m, 'airfield', 16); m.veh('mallory', 132.6, -4.4, math.pi / 2); m.veh('heli', 147.6, -4.4, math.pi / 2); m.veh('founder', 192, -4, math.pi / 2); m.veh('mallory', 148, 36.4, math.pi); m.veh('mallory', 185, 13.4, math.pi / 2)
    b = [104.4, 22.4, 119.4, 26.6]; [m.box([b[0], b[1] + i * 1.05, b[2], b[1] + i * 1.05 + .85], (166 + i * 8, 120 + i * 6, 82 + i * 4), INK, .06) for i in range(4)]
    m.arrow([(110.2, -20), (110.2, -4.6)], C['alu'], .5); m.arrow([(110.2, -7.9), (119.4, -7.9), (119.4, -2.5), (124, -2.5), (125.6, -12)], C['engine'], .5); m.arrow([(132.6, 1), (132.6, 14.6), (176, 14.6)], C['out'], .6, 5); m.arrow([(197, 22), (197, 36.4), (180, 36.4)], C['out'], .6, 5); m.arrow([(170, 36.4), (157, 36.4)], C['out'], .6); m.arrow([(88, 14.6), (117.4, 14.6)], C['way'], .5); m.arrow([(124.6, 14.6), (135, 14.6), (135, 23), (127, 23), (122.6, 17.8), (112, 17.8)], C['way'], .4, 3.9)
    label(m, 16, [('Aluminium store', 'Aluminium'), ('Jet engine shop', 'Jet engines'), ('Airfield mess', 'Mess, 24'), ('Aircraft works', 'Aircraft works'), ('Avionics bay', 'Avionics'), ('Hangar', 'Hangar'), ('Jet test cell', 'Jet test'), ('Hangar crew room', 'Crew room')], 1.3); m.text(206.5, 3, 'Tower', size=1.1); m.text(130, 45.6, 'RIVER WEND', size=1.4, bg=None, col=(196, 220, 226)) if banks(130)[0] < 47 else None; m.text(214, 23.6, 'Hover spot', size=1.1, bg=None); m.text(125, 38.9, 'RUNWAY', size=1.5, bg=None)
    m.num(94, 12, 'Mill Road ends at the airfield gate. The shuttle brings precision parts from plant 1.', NEW[16]); m.num(117.4, -20.4, 'Aluminium comes by rail, off the main line and straight into the store.', NEW[16]); m.num(115.4, -4.8, 'The Wend jet engine: eight Grade A parts and two sheets.', NEW[16]); m.num(140, -11.6, 'The aircraft works: two jigs. The Mallory trainer first, then the Ashcombe helicopter; the Founder after ten Mallorys.', NEW[16]); m.num(163, -7.4, 'The avionics bay, kept clean, for one engineer.', NEW[16]); m.num(174, 3.2, 'The hangar. Two more bays can be bought.', NEW[16]); m.num(211.4, -18, 'Jets are run up here behind a blast wall, as far from the houses as it can be.', NEW[16]); m.num(209.4, 28, 'The windsock and your flag: you drop it, and Captain Hale takes off.', NEW[16]); m.num(219, 29.4, 'The runway, with lights down both sides.', NEW[16]); m.num(102.6, 28.6, 'The air-show stand, behind its own rail, by the gate.', NEW[16]); m.num(219.4, 9.6, 'The helicopter\'s first hover, clear of every building.', NEW[16]); m.num(201.8, -16.4, 'A small crew room with eight seats, so the men at the hangar, tower and jet test need not walk to the far mess.', NEW[16])
    m.save('level16_airfield', 'Level 16: the aircraft works on Ashcombe Flats', 'From Mon 2 March 1981 · along Mill Road, east of the works · roofs off', 10)
def square(m, ox=0, oz=0):
    S = SITES['square']; o = lambda b: [b[0] + ox, b[1] + oz, b[2] + ox, b[3] + oz]; m.box(o([0, 0, 64, 42]), (134, 124, 108)); m.box(o([14, 15, 50, 34]), (182, 170, 148)); [m.line([(ox + 14 + i * 3, oz + 15), (ox + 14 + i * 3, oz + 34)], (150, 138, 118), .1) for i in range(13)]; [m.line([(ox + 14, oz + 15 + i * 3), (ox + 50, oz + 15 + i * 3)], (150, 138, 118), .1) for i in range(7)]
    m.box(o([0, 34.4, 64, 39.4]), ROAD); m.line([(ox, oz + 36.9), (ox + 64, oz + 36.9)], (226, 218, 190), .16, 1.8); q = rounded([(ox + 32, oz + 18), (ox + 42, oz + 18), (ox + 42, oz + 30), (ox + 22, oz + 30), (ox + 22, oz + 18), (ox + 32, oz + 18)], 3)[0]; m.poly([a[:2] for a in q], (92, 122, 52)); m.disc(ox + 32, oz + 22.5, 0, 0, 0, 3.4, (182, 170, 148), None)
    for q in S['solids']:
        b = o(q['box'])
        if q.get('in') or b[3] > oz + 42 and ox: continue
        m.box([b[0] + .3, b[1] + .4, b[2] + .6, b[3] + .7], (0, 0, 0, 80)); m.box(b, C.get(q['k'], WALL), INK, .14)
        if q['k'] == 'town': m.line([(b[0] + .4, (b[1] + b[3]) / 2), (b[2] - .4, (b[1] + b[3]) / 2)] if b[2] - b[0] > b[3] - b[1] else [((b[0] + b[2]) / 2, b[1] + .4), ((b[0] + b[2]) / 2, b[3] - .4)], (112, 62, 46), .3)
    h = dict(S['halls'][0]); h['box'] = o(h['box']); h['doors'] = [[d[0], d[1] + ox, d[2] + ox] for d in h['doors']]; m.hall(h, 16, floor=(222, 212, 190))
    for x, z in ((17, 18), (17, 31), (47, 18.4), (47, 31), (24.4, 28), (39.6, 28.4)): m.tree(ox + x, oz + z, 1.5)
def town():
    m = Map([0, 0, 64, 49], False); m.box([0, 0, 64, 49], (134, 124, 108)); square(m); S = SITES['square']
    m.box([22, 4.4, 25.6, 6.4], C['mach'], GOLD, .12); m.box([35.4, 5, 39.4, 6], C['rack'], INK, .1); m.disc(32, 22.5, 0, 0, 0, .7, (150, 130, 80)); m.disc(43.5, 24, 0, 0, 0, 2.2, (150, 60, 50)); m.veh('car', 19.3, 32.6, 0, (120, 40, 60)); m.veh('car', 44, 35.7, math.pi, (60, 96, 130)); rnd = random.Random(6); [m.man(rnd.uniform(26, 39), rnd.uniform(14.6, 17.6), rnd.choice([(214, 70, 58), (90, 130, 190), (240, 220, 160), (120, 170, 100)])) for _ in range(16)]; [m.man(42.4 + i * .8, 23.2 + (i % 2) * 1.2, (255, 214, 90)) for i in range(4)]
    m.line([(28.6, 14.2), (35.4, 14.2)], (214, 50, 50), .22); [m.man(*q['at'], (255, 255, 255)) for q in S['spots'][:3]]; m.text(32, 9.6, 'IRON VALLEY CORPORATION', size=.95); m.text(7, 16, 'Town hall', size=.9); m.text(57, 9, 'Valley Courier', size=.8); m.text(57, 22.5, 'School', size=.9); m.text(32, 44, 'Shops, the bakery and Valley Grocers', size=.9); m.text(9, 35.5, 'TO MILL ROAD AND THE WORKS', size=.75, bg=None)
    m.num(27, 13.6, 'Headquarters opens on Monday 2 March 1981. Gus cuts the ribbon.', NEW[16]); m.num(23.8, 3.2, 'The lobby: grandad\'s first crate machine, restored, and the collection of plaques, photos and models.', NEW[16]); m.num(40.6, 5.6, 'The contract board. A new series every Monday, for as long as you like to play.', NEW[16]); m.num(32, 27, 'The statue of Walter Ashford. Gus hands over grandad\'s last letter beside it.', NEW[16]); m.num(48.4, 24, 'The bandstand, the school roof, the bridge lamps and the hospital wing are town projects, built from what the works makes.', NEW[16]); m.num(15.6, 32.8, 'You come by car, as on a sales trip. The flypast goes over here.', NEW[16])
    m.save('level16_square', 'Level 16: Headquarters on the town square', 'A place of its own, reached by car', 5)
for n, f in (('overview', overview), ('bridge', bridge), ('13', plan13), ('14', plan14), ('15', plan15), ('ironhill', ironhill), ('airfield', airfield), ('square', town)):
    if not ONLY or n in ONLY.split(','): f()
