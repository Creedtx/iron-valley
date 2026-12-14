"""Decal sheet for HD machines, drawn with OpenCV: plates, warnings, gauges, button legends.

One 1024 x 512 sheet per model family; every region is a rectangle (u0, v0, u1, v1) in UV space, v up, which
hdgeo.decal() maps onto a quad. The sheet is flat colour with a little wear at the plate edges, so it
palette-compresses to a few tens of KiB.
"""
import math

import numpy as np

W, H = 1024, 512


def _uv(x0, y0, x1, y1):
    """pixel rect (top-left origin) -> UV rect (v up)"""
    return (x0 / W, 1 - y1 / H, x1 / W, 1 - y0 / H)


# regions, pixels (x0, y0, x1, y1)
R = {
    "maker":    (0, 0, 320, 160),       # cream enamel maker's plate, worn
    "danger":   (320, 0, 576, 128),     # yellow DANGER plate
    "rating":   (576, 0, 800, 96),      # motor rating plate, aluminium (new motor)
    "rating_old": (800, 0, 1024, 96),   # the old motor's plate, painted over and grimy
    "tier2":    (0, 160, 320, 260),     # brass refit plate
    "stripes":  (320, 128, 576, 160),   # hazard stripes
    "gauge":    (576, 96, 704, 224),    # pressure gauge dial
    "ammeter":  (704, 96, 832, 192),    # ammeter on the button station
    "start":    (832, 96, 928, 144),    # legend plates
    "stop":     (928, 96, 1024, 144),
    "estop":    (832, 144, 1024, 192),
    "number":   (320, 160, 576, 256),   # stencilled machine number
    "scale":    (0, 260, 512, 292),     # rip fence scale (rule)
    "hands":    (512, 256, 704, 352),   # keep hands clear pictogram
    "air":      (704, 192, 832, 256),   # air line label
    "isolator": (832, 192, 1024, 256),  # isolator plate
    "hv":       (704, 256, 1024, 384),  # high-voltage warning (drawn only when the text has one)
    "name":     (0, 300, 512, 380),     # a sign-written name (drawn only when the text has one): (bg, fg, text)
}
UV = {k: _uv(*v) for k, v in R.items()}

FONT = 0  # cv2.FONT_HERSHEY_SIMPLEX
FONT_B = 2  # cv2.FONT_HERSHEY_DUPLEX


def _text(cv2, img, s, cx, cy, h, col, font=FONT_B, th=2):
    scale = cv2.getFontScaleFromHeight(font, h, th)
    (w, hh), _ = cv2.getTextSize(s, font, scale, th)
    cv2.putText(img, s, (int(cx - w / 2), int(cy + hh / 2)), font, scale, col, th, cv2.LINE_AA)


def _bgr(hexs):
    h = hexs.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _wear(img, rect, rng, amount=0.35, col=(70, 80, 90)):
    """grime towards a plate's edges and a few scratches"""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    edge = np.clip(1 - d / (0.18 * min(w, h)), 0, 1) ** 2
    noise = rng.random((h // 8 + 1, w // 8 + 1)).astype(np.float32)
    import cv2
    noise = cv2.resize(noise, (w, h), interpolation=cv2.INTER_CUBIC)
    k = np.clip(edge * amount * (0.6 + 0.8 * noise), 0, 1)[..., None]
    sub = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (sub * (1 - k) + np.array(col, np.float32) * k).astype(np.uint8)
    # a few faint scratches, kept inside the plate
    sub = img[y0:y1, x0:x1].copy()
    lay = sub.copy()
    for _ in range(int(8 * amount)):
        a = (int(rng.integers(4, w - 4)), int(rng.integers(4, h - 4)))
        ang = rng.random() * math.pi
        L = int(rng.integers(8, 26))
        b = (int(np.clip(a[0] + math.cos(ang) * L, 2, w - 3)), int(np.clip(a[1] + math.sin(ang) * L, 2, h - 3)))
        cv2.line(lay, a, b, (190, 190, 190), 1, cv2.LINE_AA)
    img[y0:y1, x0:x1] = cv2.addWeighted(lay, 0.35, sub, 0.65, 0)


def _screws(cv2, img, rect, col=(60, 60, 60), r=6, inset=12):
    x0, y0, x1, y1 = rect
    for x in (x0 + inset, x1 - inset):
        for y in (y0 + inset, y1 - inset):
            cv2.circle(img, (x, y), r, (150, 150, 150), -1, cv2.LINE_AA)
            cv2.circle(img, (x, y), r, col, 1, cv2.LINE_AA)
            cv2.line(img, (x - r + 2, y), (x + r - 2, y), col, 2, cv2.LINE_AA)


def _dial(cv2, img, rect, label, maxv, red_from, needle, ticks=10):
    x0, y0, x1, y1 = rect
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = min(x1 - x0, y1 - y0) // 2 - 4
    cv2.rectangle(img, (x0, y0), (x1, y1), (40, 40, 40), -1)
    cv2.circle(img, (cx, cy), r, (30, 30, 30), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r - 5, (232, 238, 240), -1, cv2.LINE_AA)
    a0, a1 = math.radians(225), math.radians(-45)
    for i in range(ticks + 1):
        a = a0 + (a1 - a0) * i / ticks
        p = (cx + math.cos(a) * (r - 9), cy - math.sin(a) * (r - 9))
        q = (cx + math.cos(a) * (r - (20 if i % 2 == 0 else 15)), cy - math.sin(a) * (r - (20 if i % 2 == 0 else 15)))
        cv2.line(img, tuple(map(int, p)), tuple(map(int, q)), (30, 30, 30), 2, cv2.LINE_AA)
    ar0 = a0 + (a1 - a0) * red_from
    pts = [(cx + math.cos(a) * (r - 11), cy - math.sin(a) * (r - 11)) for a in np.linspace(ar0, a1, 12)]
    cv2.polylines(img, [np.int32(pts)], False, (40, 40, 200), 5, cv2.LINE_AA)
    _text(cv2, img, label, cx, cy + r * 0.45, max(8, r // 6), (40, 40, 40), FONT, 1)
    a = a0 + (a1 - a0) * needle
    cv2.line(img, (cx, cy), (int(cx + math.cos(a) * (r - 14)), int(cy - math.sin(a) * (r - 14))), (30, 30, 190), 3, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), 6, (30, 30, 30), -1, cv2.LINE_AA)


# what the plates say; the crate machine's by default, each model passes its own
TEXT = {
    "maker": ("CRATE LINE  TYPE CL-3", "No. 4417      1921"),
    "danger": ("KEEP HANDS", "CLEAR OF BLADE"),
    "rating": ("3 PHASE  415 V  50 Hz", "7.5 kW   2900 rpm", "TEFC  IP54  CLASS F", "No. 74-1186"),
    "rating_old": ("3 PH  400 V  50 c/s", "5 HP   2850 r.p.m.", "S.P.D.P.", "No. 51-0302"),
    "number": "M1",
    "air": ("#1f5aa6", "#ffffff", "AIR 90 PSI"),
    "gauge": ("PSI", 200, 0.75, 0.58),
    "ammeter": ("AMPS", 30, 0.8, 0.35),
    "hv": None,
}


def sheet(path, seed=7, text=None):
    """Draw the sheet, write it as PNG, return the UV rects. text: overrides for TEXT."""
    import cv2
    T = {**TEXT, **(text or {})}
    rng = np.random.default_rng(seed)
    img = np.full((H, W, 3), 128, np.uint8)

    # maker's plate: cream enamel, dark red border, the works' name in relief
    r = R["maker"]
    cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr("#d9cfb4"), -1)
    cv2.rectangle(img, (r[0] + 6, r[1] + 6), (r[2] - 7, r[3] - 7), _bgr("#7a2a20"), 4)
    mk = T.get("maker_name") or ("VALLEY MACHINE CO.", "IRON VALLEY")
    _text(cv2, img, mk[0], (r[0] + r[2]) // 2, r[1] + 42, 22, _bgr("#7a2a20"))
    _text(cv2, img, mk[1], (r[0] + r[2]) // 2, r[1] + 74, 16, _bgr("#2b2418"))
    _text(cv2, img, T["maker"][0], (r[0] + r[2]) // 2, r[1] + 102, 13, _bgr("#2b2418"), FONT, 1)
    _text(cv2, img, T["maker"][1], (r[0] + r[2]) // 2, r[1] + 128, 13, _bgr("#2b2418"), FONT, 1)
    _screws(cv2, img, r)
    _wear(img, r, rng, 0.55, (60, 70, 78))

    # DANGER plate
    r = R["danger"]
    cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr("#e8b21f"), -1)
    cv2.rectangle(img, (r[0] + 4, r[1] + 4), (r[2] - 5, r[3] - 5), (20, 20, 20), 3)
    tri = np.int32([(r[0] + 22, r[3] - 22), (r[0] + 62, r[1] + 20), (r[0] + 102, r[3] - 22)])
    cv2.fillPoly(img, [tri], (20, 20, 20), cv2.LINE_AA)
    cv2.fillPoly(img, [np.int32([(r[0] + 34, r[3] - 28), (r[0] + 62, r[1] + 34), (r[0] + 90, r[3] - 28)])], _bgr("#e8b21f"), cv2.LINE_AA)
    _text(cv2, img, "!", r[0] + 62, r[3] - 46, 28, (20, 20, 20))
    _text(cv2, img, "DANGER", r[0] + 180, r[1] + 40, 24, (20, 20, 20))
    _text(cv2, img, T["danger"][0], r[0] + 180, r[1] + 74, 14, (20, 20, 20), FONT, 2)
    _text(cv2, img, T["danger"][1], r[0] + 180, r[1] + 98, 14, (20, 20, 20), FONT, 2)
    _wear(img, r, rng, 0.3, (40, 70, 90))

    # motor rating plates: the new motor's (bright aluminium) and the old one's (painted over, grimy)
    for key, base, amt in (("rating", "#c8ccd0", 0.15), ("rating_old", "#8d8a74", 0.7)):
        r = R[key]
        cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr(base), -1)
        cv2.rectangle(img, (r[0] + 3, r[1] + 3), (r[2] - 4, r[3] - 4), (50, 50, 50), 2)
        lines = T[key]
        for i, s in enumerate(lines):
            _text(cv2, img, s, (r[0] + r[2]) // 2, r[1] + 18 + i * 20, 11, (35, 35, 35), FONT, 1)
        _screws(cv2, img, r, r=4, inset=8)
        _wear(img, r, rng, amt, (50, 60, 66))

    # brass tier 2 refit plate
    r = R["tier2"]
    cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr("#c9a24a"), -1)
    cv2.rectangle(img, (r[0] + 5, r[1] + 5), (r[2] - 6, r[3] - 6), _bgr("#7a5a22"), 3)
    _text(cv2, img, "TIER 2  REFIT", (r[0] + r[2]) // 2, r[1] + 34, 22, _bgr("#2b2418"))
    _text(cv2, img, "VALLEY MACHINE CO.  1974", (r[0] + r[2]) // 2, r[1] + 68, 13, _bgr("#2b2418"), FONT, 1)
    _screws(cv2, img, r, r=5, inset=10)

    # hazard stripes (diagonal)
    r = R["stripes"]
    tile = np.zeros((r[3] - r[1], r[2] - r[0], 3), np.uint8)
    yy, xx = np.mgrid[0:tile.shape[0], 0:tile.shape[1]]
    band = ((xx + yy) // 22) % 2 == 0
    tile[band] = _bgr("#e8b21f")
    tile[~band] = (22, 22, 22)
    img[r[1]:r[3], r[0]:r[2]] = tile
    _wear(img, r, rng, 0.4, (60, 70, 80))

    _dial(cv2, img, R["gauge"], *T["gauge"])
    _dial(cv2, img, R["ammeter"], *T["ammeter"])

    for key, col, s in (("start", "#2e7d32", "START"), ("stop", "#b3261e", "STOP")):
        r = R[key]
        cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), (30, 30, 30), -1)
        _text(cv2, img, s, (r[0] + r[2]) // 2, (r[1] + r[3]) // 2, 16, (235, 235, 235))
    r = R["estop"]
    cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr("#e8b21f"), -1)
    _text(cv2, img, "EMERGENCY STOP", (r[0] + r[2]) // 2, (r[1] + r[3]) // 2, 15, (20, 20, 20))

    # stencilled machine number on the housing side
    r = R["number"]
    nb = T.get("number_bg") or ("#5d6b3a", "#4a5630")                             # the housing's paint, and a darker shade
    img[r[1]:r[3], r[0]:r[2]] = _bgr(nb[0])
    _text(cv2, img, T["number"], (r[0] + r[2]) // 2, (r[1] + r[3]) // 2, 58, _bgr("#e9e2cf"), FONT_B, 7)
    _wear(img, r, rng, 0.5, _bgr(nb[1]))

    # fence scale: a steel rule with marks
    r = R["scale"]
    cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr("#d7dbde"), -1)
    for i in range(0, 101):
        x = r[0] + 6 + i * (r[2] - r[0] - 12) / 100
        L = 16 if i % 10 == 0 else 10 if i % 5 == 0 else 6
        cv2.line(img, (int(x), r[1]), (int(x), r[1] + L), (25, 25, 25), 1, cv2.LINE_AA)
    _wear(img, r, rng, 0.3)

    # keep-hands-clear pictogram (blue circle, white hand)
    r = R["hands"]
    cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), (240, 240, 240), -1)
    cx, cy = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2
    cv2.circle(img, (cx, cy), 44, _bgr("#1f5aa6"), -1, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy + 10), (16, 20), 0, 0, 360, (250, 250, 250), -1, cv2.LINE_AA)
    for k in range(4):
        cv2.rectangle(img, (cx - 16 + k * 9, cy - 24), (cx - 10 + k * 9, cy + 4), (250, 250, 250), -1)
    cv2.rectangle(img, (cx + 14, cy - 6), (cx + 26, cy + 10), (250, 250, 250), -1)

    for key, bg, fg, s in (("air", *T["air"]), ("isolator", "#d9cfb4", "#1b1b1b", "ISOLATOR")):
        r = R[key]
        cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr(bg), -1)
        _text(cv2, img, s, (r[0] + r[2]) // 2, (r[1] + r[3]) // 2, 18, _bgr(fg), FONT_B, 2)
        _wear(img, r, rng, 0.3)

    # high-voltage warning: yellow, a black triangle with a lightning flash
    if T["hv"]:
        r = R["hv"]
        cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr("#e8b21f"), -1)
        cv2.rectangle(img, (r[0] + 4, r[1] + 4), (r[2] - 5, r[3] - 5), (20, 20, 20), 3)
        tri = np.int32([(r[0] + 18, r[3] - 18), (r[0] + 62, r[1] + 16), (r[0] + 106, r[3] - 18)])
        cv2.fillPoly(img, [tri], (20, 20, 20), cv2.LINE_AA)
        cv2.fillPoly(img, [np.int32([(r[0] + 30, r[3] - 25), (r[0] + 62, r[1] + 30), (r[0] + 94, r[3] - 25)])], _bgr("#e8b21f"), cv2.LINE_AA)
        bolt = np.int32([(r[0] + 66, r[1] + 44), (r[0] + 52, r[1] + 80), (r[0] + 63, r[1] + 80), (r[0] + 56, r[1] + 108),
                         (r[0] + 74, r[1] + 70), (r[0] + 63, r[1] + 70), (r[0] + 70, r[1] + 44)])
        cv2.fillPoly(img, [bolt], (20, 20, 20), cv2.LINE_AA)
        for i, s in enumerate(T["hv"]):
            _text(cv2, img, s, r[0] + 215, r[1] + 34 + i * 30, 22 if i == 0 else 14, (20, 20, 20), FONT_B if i == 0 else FONT, 2)
        _wear(img, r, rng, 0.3, (40, 70, 90))

    # a name sign-written by hand (a machine's nickname on its tank): script lettering, sized to fit
    if T.get("name"):
        bg, fg, s_ = T["name"]
        r = R["name"]
        cv2.rectangle(img, r[:2], (r[2] - 1, r[3] - 1), _bgr(bg), -1)
        font, th = 6, 3                                                           # cv2.FONT_HERSHEY_SCRIPT_SIMPLEX
        h = r[3] - r[1] - 26
        while h > 10 and cv2.getTextSize(s_, font, cv2.getFontScaleFromHeight(font, h, th), th)[0][0] > r[2] - r[0] - 28:
            h -= 2
        _text(cv2, img, s_, (r[0] + r[2]) // 2, (r[1] + r[3]) // 2, h, _bgr(fg), font, th)
        _wear(img, r, rng, 0.35, _bgr(bg))

    cv2.imwrite(path, img)
    return UV
