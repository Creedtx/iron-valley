"""Procedural textures in numpy: bark, leaves, end grain, soil, grass, planks, metal, fabric, rope.

Every texture tiles (where it makes sense), comes with a matching normal map from its height
field, and is generated from a seed. No photographs or third-party images are used.
Arrays are float32 RGBA in [0, 1], shape (h, w, 4), row 0 = top; to_blender() flips for Blender.
"""
import math

import numpy as np


def _rng(seed):
    return np.random.default_rng(seed)


def value_noise(w, h, cells, seed, octaves=4, persistence=0.5):
    """Tileable fractal value noise in [0, 1]."""
    r = _rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        cx, cy = cells[0] * 2 ** o, cells[1] * 2 ** o
        grid = r.random((cy, cx)).astype(np.float32)
        ys = np.linspace(0, cy, h, endpoint=False)
        xs = np.linspace(0, cx, w, endpoint=False)
        y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
        fy = ys - y0; fx = xs - x0
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        y1 = (y0 + 1) % cy; x1 = (x0 + 1) % cx
        a = grid[np.ix_(y0, x0)]; b = grid[np.ix_(y0, x1)]
        c = grid[np.ix_(y1, x0)]; d = grid[np.ix_(y1, x1)]
        top = a + (b - a) * fx[None, :]
        bot = c + (d - c) * fx[None, :]
        out += amp * (top + (bot - top) * fy[:, None])
        total += amp
        amp *= persistence
    return out / total


def normal_from_height(hgt, strength=2.0):
    """Tangent-space normal map (OpenGL convention, as glTF expects) from a tileable height field."""
    dx = (np.roll(hgt, -1, axis=1) - np.roll(hgt, 1, axis=1)) * strength
    dy = (np.roll(hgt, -1, axis=0) - np.roll(hgt, 1, axis=0)) * strength
    n = np.stack([-dx, dy, np.ones_like(hgt)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    rgb = n * 0.5 + 0.5
    return np.concatenate([rgb, np.ones(hgt.shape + (1,), np.float32)], axis=-1).astype(np.float32)


def rgba(rgb, alpha=None):
    a = np.ones(rgb.shape[:2] + (1,), np.float32) if alpha is None else alpha[..., None].astype(np.float32)
    return np.concatenate([np.clip(rgb, 0, 1).astype(np.float32), a], axis=-1)


def lerp_color(t, c0, c1):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t


def roughness_map(r):
    """glTF metallic-roughness texture: roughness in G, metal 0 in B."""
    z = np.zeros_like(r)
    return rgba(np.stack([z, r, z], axis=-1))


def srgb(c):
    """sRGB 0-255 tuple to 0-1 floats (textures are stored in sRGB)."""
    return tuple(x / 255 for x in c)


# ----------------------------------------------------------------------------- wood
def bark(kind='poplar', size=512, seed=1):
    """Bark: poplar = smooth grey-green with dark diamond lenticels and shallow furrows near the base."""
    w = h = size
    n1 = value_noise(w, h, (4, 16), seed, 5)
    n2 = value_noise(w, h, (16, 4), seed + 1, 3)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    # vertical furrows
    furrow = 0.5 + 0.5 * np.sin((x / w) * 2 * math.pi * 7 + n1 * 6)
    furrow = furrow ** 3
    if kind == 'poplar':
        base = lerp_color(n1 * 0.8 + n2 * 0.2, srgb((150, 148, 128)), srgb((196, 196, 176)))
        # diamond-shaped lenticels
        r = _rng(seed + 7)
        hgt = 0.6 - furrow * 0.25 + n2 * 0.15
        for _ in range(60):
            cx, cy = r.uniform(0, w), r.uniform(0, h)
            sx, sy = r.uniform(6, 16), r.uniform(3, 6)
            dxp = np.minimum(np.abs(x - cx), w - np.abs(x - cx)); dyp = np.minimum(np.abs(y - cy), h - np.abs(y - cy))
            d = dxp / sx + dyp / sy
            mask = d < 1
            base[mask] = base[mask] * 0.35 + np.array(srgb((60, 55, 48)), np.float32) * 0.65
            hgt[mask] -= 0.25 * (1 - d[mask])
        base = base * (1 - 0.35 * furrow[..., None])
    else:  # rough bark (old trees, stumps)
        base = lerp_color(n1, srgb((88, 70, 52)), srgb((140, 118, 92)))
        base = base * (0.6 + 0.4 * (1 - furrow[..., None]))
        hgt = 1 - furrow * 0.8 + n2 * 0.2
    rough = np.clip(0.75 + 0.2 * furrow - 0.1 * n2, 0, 1)
    return rgba(base), normal_from_height(hgt, 3.0), roughness_map(rough)


def end_grain(size=256, seed=2, heart=(150, 92, 52), sap=(222, 186, 132)):
    """Cut log face: growth rings, darker heartwood, a few radial checks."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = cy = size / 2
    r = np.hypot(x - cx, y - cy) / (size / 2)
    ang = np.arctan2(y - cy, x - cx)
    n = value_noise(w, h, (8, 8), seed, 3)
    rings = 0.5 + 0.5 * np.sin((r + n * 0.05) * 2 * math.pi * 14)
    col = lerp_color(np.clip(r * 1.3, 0, 1), srgb(heart), srgb(sap))
    col = col * (0.85 + 0.15 * rings[..., None])
    checks = np.zeros_like(r)
    rg = _rng(seed)
    for _ in range(5):
        a0 = rg.uniform(-math.pi, math.pi)
        checks += np.exp(-((np.angle(np.exp(1j * (ang - a0)))) ** 2) / 0.0006) * (r < 0.8) * (r > 0.15)
    col = col * (1 - 0.6 * np.clip(checks, 0, 1)[..., None])
    bark_ring = (r > 0.92)
    col[bark_ring] = np.array(srgb((92, 80, 64)), np.float32)
    hgt = rings * 0.2 - checks * 0.5
    return rgba(col), normal_from_height(hgt.astype(np.float32), 1.5)


def planks(size=512, seed=3, color=(176, 132, 88), boards=6, weathered=0.4):
    """Weathered vertical boards with grain, gaps and nail heads."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    bw = w / boards
    idx = np.floor(x / bw)
    rg = _rng(seed)
    tint = rg.uniform(0.85, 1.1, boards).astype(np.float32)
    n = value_noise(w, h, (2, 24), seed, 4)
    grain = 0.5 + 0.5 * np.sin((x / bw) * 2 * math.pi * 3 + n * 10)
    col = np.array(srgb(color), np.float32) * (0.75 + 0.25 * grain[..., None]) * tint[idx.astype(int)][..., None]
    grey = np.array(srgb((150, 146, 138)), np.float32)
    weather = value_noise(w, h, (6, 6), seed + 5, 3)[..., None] * weathered
    col = col * (1 - weather) + grey * weather
    gap = (np.mod(x, bw) < 2.5)
    col[gap] *= 0.25
    hgt = grain * 0.15 - gap * 0.8
    for b in range(boards):
        for ny in (0.12, 0.88):
            cxn, cyn = (b + 0.5) * bw, ny * h
            m = np.hypot(x - cxn, y - cyn) < 3
            col[m] = np.array(srgb((60, 60, 64)), np.float32)
    rough = np.clip(0.85 - grain * 0.1, 0, 1)
    return rgba(col), normal_from_height(hgt.astype(np.float32), 2.0), roughness_map(rough)


# ----------------------------------------------------------------------------- foliage
def _poly_mask(x, y, pts):
    """Even-odd point-in-polygon for a dense grid (pts: list of (x, y))."""
    inside = np.zeros(x.shape, bool)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        cond = ((y1 > y) != (y2 > y))
        with np.errstate(divide='ignore', invalid='ignore'):
            xint = (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1
        inside ^= cond & (x < xint)
    return inside


def leaf_shape(cx, cy, length, width, angle, kind='poplar', steps=24):
    """Outline points of one leaf. Poplar: triangular-heart (deltoid) blade with a pointed tip."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        if kind == 'poplar':
            half = width * (math.sin(math.pi * min(1, t * 1.25)) ** 0.8) * (1 - t) ** 0.35
        else:
            half = width * math.sin(math.pi * t) ** 0.9
        pts.append((t * length, half))
    outline = pts + [(p[0], -p[1]) for p in reversed(pts)]
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in outline]


def leaf_atlas(size=1024, seed=4, kind='poplar', grid=2, palette=None):
    """Atlas of leafy twig clusters (grid x grid cells) with alpha; each cell = one leaf card."""
    palette = palette or [srgb((88, 140, 52)), srgb((110, 160, 60)), srgb((74, 120, 44)), srgb((132, 170, 70))]
    w = h = size
    col = np.zeros((h, w, 3), np.float32)
    alpha = np.zeros((h, w), np.float32)
    hgt = np.zeros((h, w), np.float32)
    rg = _rng(seed)
    cell = size // grid
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for gy in range(grid):
        for gx in range(grid):
            x0, y0 = gx * cell, gy * cell
            rs, cs = slice(y0, y0 + cell), slice(x0, x0 + cell)
            lx, ly = xx[rs, cs], yy[rs, cs]
            region_col, region_a, region_h = col[rs, cs], alpha[rs, cs], hgt[rs, cs]
            # twig from bottom centre upwards
            tw_x0, tw_y0 = x0 + cell * 0.5, y0 + cell * 0.96
            tw_len = cell * 0.75
            twig_ang = -math.pi / 2 + rg.uniform(-0.25, 0.25)
            d = np.abs((lx - tw_x0) * math.sin(twig_ang) - (ly - tw_y0) * math.cos(twig_ang))
            along = (lx - tw_x0) * math.cos(twig_ang) + (ly - tw_y0) * math.sin(twig_ang)
            twig = (d < 3.2) & (along > 0) & (along < tw_len)
            region_col[twig] = srgb((92, 74, 50))
            region_a[twig] = 1
            nleaves = rg.integers(11, 15)
            order = sorted(range(nleaves), key=lambda _: rg.random())
            for k in order:
                t = 0.15 + 0.85 * (k / max(1, nleaves - 1))
                bx = tw_x0 + math.cos(twig_ang) * tw_len * t
                by = tw_y0 + math.sin(twig_ang) * tw_len * t
                side = 1 if k % 2 else -1
                ang = twig_ang + side * rg.uniform(0.35, 1.3)
                length = cell * rg.uniform(0.28, 0.36) * (1.1 - 0.3 * t)
                width = length * rg.uniform(0.42, 0.52)
                pts = leaf_shape(bx, by, length, width, ang, kind)
                m = _poly_mask(lx, ly, pts)
                base = np.array(palette[rg.integers(0, len(palette))], np.float32) * rg.uniform(0.85, 1.1)
                # midrib and veins, lighter edge, gradient along the blade
                ca, sa = math.cos(ang), math.sin(ang)
                px = (lx - bx) * ca + (ly - by) * sa
                py = -(lx - bx) * sa + (ly - by) * ca
                rib = np.abs(py) < 1.3
                vein = np.abs(np.sin(px / length * math.pi * 7 - np.abs(py) / width * 2.2)) < 0.12
                shade = 0.85 + 0.25 * (px / length)
                c = base * shade[..., None]
                c = np.where((rib | vein)[..., None], c * 1.18 + 0.04, c)
                region_col[m] = c[m]
                region_a[m] = 1
                region_h[m] = (0.5 + 0.3 * (1 - np.abs(py[m]) / width) - 0.2 * rib[m]).astype(np.float32)
    # dilate colour under transparent pixels to avoid dark fringes with mipmaps
    for _ in range(4):
        mask = alpha < 0.5
        shifted = np.maximum.reduce([np.roll(col, s, axis=a) for a in (0, 1) for s in (-1, 1)])
        col[mask] = shifted[mask]
    out = rgba(col, alpha)
    return out, normal_from_height(hgt, 2.0)


def grass(size=512, seed=5):
    """Tileable meadow grass for the ground (seen from above): blades, clover, dry patches."""
    w = h = size
    n1 = value_noise(w, h, (4, 4), seed, 5)
    n2 = value_noise(w, h, (32, 32), seed + 1, 2)
    col = lerp_color(n1, srgb((88, 132, 46)), srgb((136, 176, 70)))
    dry = np.clip((value_noise(w, h, (3, 3), seed + 2, 3) - 0.62) * 4, 0, 1)
    col = col * (1 - dry[..., None] * 0.5) + np.array(srgb((176, 168, 96)), np.float32) * dry[..., None] * 0.5
    rg = _rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    blades = np.zeros((h, w), np.float32)
    for _ in range(2400):
        cx, cy = rg.uniform(0, w), rg.uniform(0, h)
        ang = rg.uniform(0, math.pi)
        L = rg.uniform(6, 14)
        x0, y0 = int(cx), int(cy)
        for s in range(int(L)):
            px = int(x0 + math.cos(ang) * s) % w
            py = int(y0 + math.sin(ang) * s) % h
            blades[py, px] = max(blades[py, px], 1 - s / L)
    col = col * (0.82 + 0.3 * blades[..., None]) * (0.9 + 0.2 * n2[..., None])
    hgt = blades * 0.6 + n2 * 0.2
    return rgba(col), normal_from_height(hgt, 2.0)


def soil(size=512, seed=6, furrows=4):
    """Tilled soil: furrows along one axis, clods, small stones."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = value_noise(w, h, (16, 16), seed, 4)
    ridge = 0.5 + 0.5 * np.cos((y / h) * 2 * math.pi * furrows + n * 1.5)
    col = lerp_color(ridge * 0.7 + n * 0.3, srgb((72, 46, 28)), srgb((128, 88, 56)))
    rg = _rng(seed)
    hgt = ridge * 0.8 + n * 0.3
    for _ in range(90):
        cx, cy, r = rg.uniform(0, w), rg.uniform(0, h), rg.uniform(1.5, 4)
        m = np.hypot(np.minimum(np.abs(x - cx), w - np.abs(x - cx)), np.minimum(np.abs(y - cy), h - np.abs(y - cy))) < r
        col[m] = np.array(srgb((150, 140, 128)), np.float32) * rg.uniform(0.7, 1.0)
        hgt[m] += 0.4
    rough = np.clip(0.95 - ridge * 0.05, 0, 1)
    return rgba(col), normal_from_height(hgt.astype(np.float32), 2.5), roughness_map(rough)


def path(size=512, seed=7):
    """Packed dirt lane with ruts and pebbles."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = value_noise(w, h, (8, 8), seed, 5)
    col = lerp_color(n, srgb((168, 140, 100)), srgb((212, 186, 140)))
    rg = _rng(seed)
    hgt = n * 0.4
    for _ in range(300):
        cx, cy, r = rg.uniform(0, w), rg.uniform(0, h), rg.uniform(1, 3)
        m = np.hypot(x - cx, y - cy) < r
        col[m] = np.array(srgb((140, 132, 120)), np.float32) * rg.uniform(0.8, 1.1)
        hgt[m] += 0.5
    return rgba(col), normal_from_height(hgt.astype(np.float32), 2.0)


# ----------------------------------------------------------------------------- materials for people and props
def fabric(size=256, seed=8, color=(60, 120, 110)):
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    weave = 0.5 + 0.25 * np.sin(x * 1.6) + 0.25 * np.sin(y * 1.6)
    n = value_noise(w, h, (8, 8), seed, 3)
    col = np.array(srgb(color), np.float32) * (0.85 + 0.15 * weave[..., None]) * (0.92 + 0.12 * n[..., None])
    return rgba(col), normal_from_height((weave * 0.3).astype(np.float32), 1.0)


def corrugated(size=256, seed=9):
    """Galvanised corrugated sheet with rust streaks (u across corrugations)."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = value_noise(w, h, (4, 16), seed, 4)
    col = lerp_color(n, srgb((150, 156, 160)), srgb((196, 200, 204)))
    rust = np.clip((value_noise(w, h, (6, 2), seed + 1, 3) - 0.6) * 3, 0, 1) * (y / h)
    col = col * (1 - rust[..., None]) + np.array(srgb((150, 84, 46)), np.float32) * rust[..., None]
    rough = np.clip(0.35 + rust * 0.5, 0, 1)
    mr = np.stack([np.zeros_like(rough), rough, np.clip(0.8 - rust, 0, 1)], axis=-1)
    return rgba(col), rgba(mr)


def rope(size=128, seed=10):
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    twist = 0.5 + 0.5 * np.sin((x + y) / w * 2 * math.pi * 6)
    col = np.array(srgb((196, 168, 110)), np.float32) * (0.7 + 0.3 * twist[..., None])
    return rgba(col), normal_from_height((twist * 0.5).astype(np.float32), 1.5)


def to_blender(arr):
    """Flatten for bpy image.pixels (bottom row first)."""
    return np.ascontiguousarray(arr[::-1]).ravel()


# ----------------------------------------------------------------------------- people (v2)
def skin(size=512, seed=30, tone=(160, 110, 80)):
    """Skin: low-frequency mottling (redder cheeks/ears read through vertex AO), fine pore normal."""
    w = h = size
    n1 = value_noise(w, h, (6, 6), seed, 4)
    n2 = value_noise(w, h, (48, 48), seed + 1, 2)
    base = np.array(srgb(tone), np.float32)
    red = np.array(srgb((tone[0] + 18, max(0, tone[1] - 8), max(0, tone[2] - 6))), np.float32)
    col = base * (0.94 + 0.08 * n1[..., None]) * (1 - 0.25 * (n1[..., None] > 0.62)) + red * 0.25 * (n1[..., None] > 0.62)
    pores = (n2 - 0.5) * 0.6
    rough = np.clip(0.5 + 0.15 * n2, 0, 1)
    return rgba(col), normal_from_height(pores.astype(np.float32), 0.6), roughness_map(rough)


def eye(size=256, seed=31, iris=(92, 62, 36)):
    """Eyeball texture mapped with the iris at the +Y pole of a UV sphere (v = 1 at the top row)."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - y / h  # 1 at the pole
    col = np.ones((h, w, 3), np.float32) * np.array(srgb((236, 232, 224)), np.float32)
    vein = value_noise(w, h, (16, 8), seed, 3)
    col[..., 1] -= 0.06 * (vein > 0.7) * (v < 0.8)
    col[..., 2] -= 0.06 * (vein > 0.7) * (v < 0.8)
    ring = v > 0.86
    n = value_noise(w, h, (32, 4), seed + 2, 3)
    irisc = np.array(srgb(iris), np.float32) * (0.7 + 0.6 * n[..., None])
    col[ring] = irisc[ring]
    limbal = (v > 0.855) & (v < 0.87)
    col[limbal] = np.array(srgb((40, 28, 20)), np.float32)
    col[v > 0.95] = np.array(srgb((10, 8, 8)), np.float32)
    return rgba(col)


def hair(size=256, seed=32, color=(26, 20, 16)):
    """Short dark hair: fine directional strands (u across, v along the strand)."""
    w = h = size
    n = value_noise(w, h, (64, 4), seed, 3)
    col = np.array(srgb(color), np.float32) * (0.7 + 0.6 * n[..., None])
    rough = np.clip(0.45 + 0.3 * n, 0, 1)
    return rgba(col), normal_from_height((n * 0.8).astype(np.float32), 2.0), roughness_map(rough)


def cloth(size=512, seed=34, color=(226, 220, 198), folds=6, fold_strength=1.0):
    """Cotton with weave and soft vertical folds (u around the body, v down the garment)."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    weave = 0.5 + 0.25 * np.sin(x * 1.7) + 0.25 * np.sin(y * 1.7)
    n = value_noise(w, h, (folds, 2), seed, 3)
    fold = np.sin((x / w) * 2 * math.pi * folds + n * 3.0) * (0.4 + 0.6 * (y / h))
    col = np.array(srgb(color), np.float32) * (0.9 + 0.06 * weave[..., None] + 0.06 * fold[..., None] * fold_strength)
    hgt = weave * 0.08 + fold * 0.6 * fold_strength
    rough = np.clip(0.85 + 0.05 * weave, 0, 1)
    return rgba(col), normal_from_height(hgt.astype(np.float32), 2.0), roughness_map(rough)


def leather(size=256, seed=35, color=(92, 56, 32)):
    w = h = size
    n = value_noise(w, h, (24, 24), seed, 4)
    col = np.array(srgb(color), np.float32) * (0.8 + 0.4 * n[..., None])
    return rgba(col), normal_from_height((n * 0.5).astype(np.float32), 1.5)


def stone(size=256, seed=40):
    """Rough field stone (footings, steps)."""
    w = h = size
    n1 = value_noise(w, h, (6, 6), seed, 5)
    n2 = value_noise(w, h, (32, 32), seed + 1, 2)
    col = lerp_color(n1, srgb((118, 112, 102)), srgb((176, 168, 152)))
    col *= (0.85 + 0.3 * n2[..., None])
    lichen = np.clip((value_noise(w, h, (5, 5), seed + 2, 3) - 0.66) * 5, 0, 1)
    col = col * (1 - lichen[..., None] * 0.6) + np.array(srgb((150, 150, 90)), np.float32) * lichen[..., None] * 0.6
    return rgba(col), normal_from_height((n1 * 0.6 + n2 * 0.4).astype(np.float32), 3.0)


def plaster(size=512, seed=41, color=(184, 150, 112)):
    """Hand-smoothed mud plaster with straw flecks, trowel swirls and a damp band at the base."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n1 = value_noise(w, h, (8, 8), seed, 5)
    swirl = 0.5 + 0.5 * np.sin((x * 0.9 + y * 0.4) / w * 2 * math.pi * 9 + n1 * 8)
    col = np.array(srgb(color), np.float32) * (0.88 + 0.12 * n1[..., None] + 0.05 * swirl[..., None])
    rg = _rng(seed)
    for _ in range(900):
        cx, cy, L, a = rg.uniform(0, w), rg.uniform(0, h), rg.uniform(3, 9), rg.uniform(0, math.pi)
        for s in range(int(L)):
            px, py = int(cx + math.cos(a) * s) % w, int(cy + math.sin(a) * s) % h
            col[py, px] = np.array(srgb((214, 190, 120)), np.float32)
    damp = np.clip((y / h - 0.82) * 5, 0, 1)
    col *= (1 - 0.3 * damp[..., None])
    return rgba(col), normal_from_height((n1 * 0.5 + swirl * 0.2).astype(np.float32), 2.0)


# ----------------------------------------------------------------------------- workwear (v2.4)
def plaid(size=512, seed=50, base=(150, 36, 36), stripe=(40, 34, 36), accent=(210, 190, 150), repeats=6):
    """Flannel check: twill weave with overlapping warp/weft stripes (u around the body, v along)."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x / w * repeats) % 1.0, (y / h * repeats) % 1.0
    def bands(t):
        return ((t > 0.0) & (t < 0.38)).astype(np.float32), ((t > 0.62) & (t < 0.68)).astype(np.float32)
    wu, au = bands(u)
    wv, av = bands(v)
    col = np.ones((h, w, 3), np.float32) * np.array(srgb(base), np.float32)
    dark = np.clip(wu + wv, 0, 2) / 2
    col = col * (1 - 0.65 * dark[..., None]) + np.array(srgb(stripe), np.float32) * 0.65 * dark[..., None]
    acc = np.clip(au + av, 0, 1)
    col = col * (1 - 0.7 * acc[..., None]) + np.array(srgb(accent), np.float32) * 0.7 * acc[..., None]
    twill = 0.5 + 0.5 * np.sin((x + y) * 1.6)
    fuzz = value_noise(w, h, (64, 64), seed, 2)
    col *= (0.88 + 0.1 * twill[..., None] + 0.06 * fuzz[..., None])
    n = value_noise(w, h, (6, 2), seed + 1, 3)
    fold = np.sin((x / w) * 2 * math.pi * 5 + n * 3)
    return rgba(col), normal_from_height((twill * 0.15 + fold * 0.5).astype(np.float32), 2.0)


def denim(size=512, seed=51, color=(52, 74, 112), wear=0.35):
    """Indigo denim: diagonal twill, white weft flecks, lighter wear streaks and horizontal crease whiskers."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    twill = 0.5 + 0.5 * np.sin((x * 1.1 - y * 2.2))
    n1 = value_noise(w, h, (4, 24), seed, 4)
    flecks = (value_noise(w, h, (128, 128), seed + 1, 1) > 0.78).astype(np.float32)
    col = np.array(srgb(color), np.float32) * (0.82 + 0.2 * twill[..., None])
    light = np.clip((n1 - 0.55) * 3, 0, 1) * wear
    col = col * (1 - light[..., None]) + np.array(srgb((140, 160, 190)), np.float32) * light[..., None]
    col = col * (1 - 0.12 * flecks[..., None]) + 0.12 * flecks[..., None] * np.array(srgb((210, 214, 220)), np.float32)
    whisk = np.clip(np.sin(y / h * 2 * math.pi * 3 + n1 * 2) - 0.85, 0, 1) * 4
    col = col * (1 + 0.15 * whisk[..., None])
    return rgba(col), normal_from_height((twill * 0.2 + whisk * 0.3).astype(np.float32), 2.0)


def twill(size=256, seed=52, color=(176, 156, 112)):
    """Cotton twill (khaki work trousers, caps)."""
    w = h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    tw = 0.5 + 0.5 * np.sin((x - y) * 1.8)
    n = value_noise(w, h, (8, 8), seed, 3)
    col = np.array(srgb(color), np.float32) * (0.86 + 0.1 * tw[..., None] + 0.08 * n[..., None])
    return rgba(col), normal_from_height((tw * 0.2 + n * 0.3).astype(np.float32), 1.5)


def hair_strands(size=512, seed=53, color=(42, 30, 22)):
    """Hair-card atlas: clumps of tapered strands with alpha, root darker than tip (2 cells side by side)."""
    w, h = size // 2, size
    col = np.zeros((h, w * 2, 3), np.float32)
    alpha = np.zeros((h, w * 2), np.float32)
    rg = _rng(seed)
    base = np.array(srgb(color), np.float32)
    for cell in range(2):
        for _ in range(260):
            x0 = cell * w + rg.uniform(w * 0.1, w * 0.9)
            curve = rg.uniform(-0.25, 0.25)
            length = rg.uniform(0.6, 0.98) * h
            width = rg.uniform(0.8, 2.2)
            shade = rg.uniform(0.7, 1.3)
            for yy in range(int(length)):
                t = yy / length
                xc = x0 + curve * (t ** 2) * w * 0.3
                half = width * (1 - t) + 0.3
                xa, xb = int(max(cell * w, xc - half)), int(min(cell * w + w - 1, xc + half))
                for xx in range(xa, xb + 1):
                    a = max(0.0, 1 - abs(xx - xc) / (half + 0.5)) * (1 - t ** 3)
                    if a > alpha[yy, xx]:
                        alpha[yy, xx] = a
                        col[yy, xx] = base * shade * (0.85 + 0.25 * t)
    for _ in range(4):
        m = alpha < 0.3
        sh = np.maximum.reduce([np.roll(col, s, axis=a) for a in (0, 1) for s in (-1, 1)])
        col[m] = sh[m]
    return rgba(col, np.clip(alpha * 1.4, 0, 1))
