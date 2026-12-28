"""The Dracônico's lair, level by level: sculptures that stand in the world (the first level, Ninho, is the block of gen_lair.py).
2 Toca       3x3: claws of basalt close over the heart
3 Salão      5x5: the ribs of an old dragon hold it over a cross of lava
4 Fortaleza  7x7: the heart chained among spires, over a skull that pours fire
5 Trono      11x11: the whole dragon rises behind its own heart, over the hoard
and the four pieces he forges to raise it (32 voxels a side).
usage: python covil.py <preview dir> [levels, e.g. 25i; i = the pieces]
       python covil.py --export      writes assets/comamigos_balance/lair/*.bin (read by tier/LairForm) and textures/block/lair/*.png"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from covil_vol import ID, MATS, Vol, export, preview, spline  # noqa: E402

NAMES = {2: 'Toca', 3: 'Salão', 4: 'Fortaleza', 5: 'Trono'}
SIZE = {2: (3, 3, 1), 3: (5, 5, 1), 4: (7, 8, 2), 5: (11, 12, 2, 1.2)}         # wide, high (blocks), px of a voxel, scale of the drawing
B = lambda *names: np.array([ID[n] for n in names])


# ------------------------------------------------------------------------------------------------ paint
def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def tones(v, ramp):
    r = np.array([hx(c) for c in ramp], float)
    return r[np.clip((v * len(ramp)).astype(int), 0, len(ramp) - 1)]


def smooth(seed, k=1):
    a = np.random.default_rng(seed).random((16, 16))
    for _ in range(k):
        a = (a * 2 + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 6
    return (a - a.min()) / (a.max() - a.min())


def textures():
    """16x16 pixel art, one for each material; all of them repeat without a seam."""
    y, x = np.mgrid[0:16, 0:16]
    t = np.zeros((len(MATS), 16, 16, 3))
    # basalt: clumps of grey and violet, a crack here and there
    v = 0.55 * smooth(1, 2) + 0.45 * smooth(2)
    c = tones(v, ('#17141c', '#211d28', '#2c2734', '#393242', '#4a4153', '#5f5567'))
    for a, b in ((3, 1), (4, 2), (4, 3), (5, 4), (5, 5), (11, 9), (12, 10), (12, 11), (13, 12), (12, 13), (9, 14), (8, 15)):
        c[b, a] = hx('#0f0c13')
        c[(b + 1) % 16, a] = c[(b + 1) % 16, a] * 1.15
    t[ID['stone']] = c
    # cut stone: two courses of blocks with a lit upper edge
    v = 0.6 * smooth(3, 2) + 0.4 * smooth(4)
    c = tones(v * 0.8 + 0.1, ('#1d1a24', '#2a2532', '#383141', '#484052', '#5b5266'))
    row, off = y // 8, np.where(y // 8 == 1, 8, 0)
    bx = (x + off) % 16
    c[(y % 8 == 7) | (bx == 15)] = hx('#100d14')
    e = (y % 8 == 0) & (bx != 15)
    c[e] = c[e] * 1.35 + 6
    t[ID['brick']] = c
    # scales: four across, each one rounded, tucked under the row above
    lx, ly = (x + np.where(y // 4 % 2, 2, 0)) % 4, y % 4
    ident = ((x + np.where(y // 4 % 2, 2, 0)) // 4 % 4) * 7 + y // 4 * 3
    j = np.random.default_rng(5).random(64)[ident]
    lev = np.select([ly == 0, ly == 1, ly == 2], [np.where((lx == 1) | (lx == 2), 2.2, 0.8), np.where(lx == 1, 4.0, np.where(lx == 3, 2.0, 3.0)), np.where(lx == 1, 4.6, np.where(lx == 0, 2.4, 3.2))],
                    np.where((lx == 0) | (lx == 3), 0.0, 2.6))
    lev = np.clip(1.2 + lev * 0.72 + (j - 0.5) * 0.9, 0, 5.99)
    slate = np.array([hx(q) for q in ('#0d1017', '#171c27', '#232b39', '#33404f', '#4a5a69', '#6d7f8c')], float)
    ember = np.array([hx(q) for q in ('#1d090a', '#33100f', '#4f1812', '#742818', '#9c4020', '#c8642c')], float)
    t[ID['scale']] = slate[lev.astype(int)]
    t[ID['red']] = ember[lev.astype(int)]
    # bone: long grain, a few pits
    v = np.tile(smooth(6)[0], (16, 1)) * 0.6 + smooth(7, 1) * 0.4
    c = tones(v, ('#7d694f', '#9d8767', '#bda680', '#d6c39d', '#e8dabb', '#f4ecd6'))
    for a, b in ((2, 3), (9, 6), (13, 12), (6, 13)):
        c[b, a] = hx('#5c4a37')
    t[ID['bone']] = c
    # gold: hammered, bright flecks
    v = 0.5 * smooth(8) + 0.5 * smooth(9, 1)
    c = tones(v, ('#7a4a0e', '#a56a16', '#cf9222', '#ecb638', '#fbd35c', '#ffe890'))
    c[(smooth(10) > 0.93)] = hx('#fff6cc')
    t[ID['gold']] = c
    # coins lying on one another
    c = np.tile(np.array(hx('#6b400c'), float), (16, 16, 1))
    rng = np.random.default_rng(12)
    for n in range(26):
        cx, cy, tone = rng.integers(16), rng.integers(16), rng.random()
        for a in range(-2, 3):
            for b in range(-1, 2):
                if abs(a) == 2 and abs(b) == 1:
                    continue
                q = '#ffeb9a' if (b == -1 and a < 1) else '#b87a18' if b == 1 else ('#f2bd3c' if tone > 0.4 else '#dca12c')
                c[(cy + b) % 16, (cx + a) % 16] = hx(q)
    t[ID['coin']] = c
    # the skin of a wing: folds and veins
    v = 0.55 * smooth(13, 2) + 0.25 * (np.sin(x * math.pi / 4 + 0.8 * np.sin(y * math.pi / 8)) + 1) / 2 + 0.2 * smooth(14)
    c = tones(v, ('#2a0b0d', '#3d1110', '#551a14', '#702619', '#8d3820', '#aa4f2a'))
    for b in range(16):
        c[b, int(5 + 2 * math.sin(b * math.pi / 8)) % 16] = hx('#2a0b0d')
        c[b, int(12 + 1.5 * math.cos(b * math.pi / 4)) % 16] = hx('#b9592e')
    t[ID['skin']] = c
    v = 0.6 * smooth(15, 1) + 0.4 * smooth(16)
    t[ID['crust']] = tones(v, ('#150c0e', '#211214', '#301a19', '#43251f', '#5a3327', '#74462f'))
    # fire at rest, only for the preview (in the game it is the beating sheet of gen_lair.py)
    v = np.abs(np.sin(x * math.pi / 8 + 1.6 * np.sin(y * math.pi / 8))) * 0.7 + smooth(17, 1) * 0.3
    t[ID['lava']] = tones(1 - v, ('#e0560f', '#f67a18', '#ff9c2a', '#ffc04a', '#ffdf84', '#fff3bd'))
    for m, ramp in (('gemr', ('#5a0818', '#a3122a', '#e0304a', '#ff8c96')), ('gemg', ('#06401f', '#0e7a3a', '#2cbf62', '#9df5b4')), ('gemb', ('#0a2a5a', '#1550a8', '#3b8ae8', '#a8d8ff'))):
        t[ID[m]] = tones(((x // 2 + y // 2) % 4) / 4 + 0.05, ramp)
    return t


# ------------------------------------------------------------------------------------------------ pieces
def heart(v, at, r, open_, veins=(), seed=3):
    """The heart: fire inside a black shell broken in plates; open_ = how wide the cracks are, in px."""
    at = np.array(at, float)
    F = lambda x, y, z: _heart((x - at[0]) / r, (y - at[1]) / r, (z - at[2]) / r)
    lo, hi = at - r * 1.25, at + r * 1.35
    v.where(lo, hi, F, 'lava')
    sl, g = v._box(lo, hi)
    full = F(*g)
    core = full.copy()
    for ax in range(3):
        for d in (1, -1):
            core &= np.roll(full, d, ax)
    skin = np.argwhere(full & ~core)
    rng = np.random.default_rng(seed)
    P = np.stack([q[tuple(skin.T)] for q in g], -1)
    seeds = []
    for i in rng.permutation(len(P)):
        if all(np.linalg.norm(P[i] - s) > r * 0.62 for s in seeds):
            seeds.append(P[i])
    S = np.array(seeds)
    out = np.argwhere(~full & (np.roll(full, 1, 0) | np.roll(full, -1, 0) | np.roll(full, 1, 1) | np.roll(full, -1, 1) | np.roll(full, 1, 2) | np.roll(full, -1, 2)))
    for idx, lv in ((skin, -0.6), (out, 0.8)):                                    # two voxels thick, so the cracks have depth
        Q = np.stack([q[tuple(idx.T)] for q in g], -1)
        d = np.sort(np.linalg.norm(Q[:, None] - S[None], axis=-1) + 0.10 * r * v.noise(*Q.T, 3)[:, None], axis=1)
        w = d[:, 1] - d[:, 0] > open_
        j = tuple(idx[w].T)
        v.m[sl][j] = ID['crust']
        v.l[sl][j] = lv + np.clip((d[w, 1] - d[w, 0] - open_) / (0.25 * r), 0, 1.4) - 0.7
    top = at + np.array((0, r * 0.95, 0))
    v.tube([top - (0, 0.3 * r, 0), top + (0.05 * r, 0.25 * r, -0.1 * r), top + (0.3 * r, 0.55 * r, -0.2 * r)], 0.26 * r, 0.15 * r, 'crust', (0, 1), rings=4)
    v.tube([top - (0.3 * r, 0.35 * r, 0), top + (-0.45 * r, 0.2 * r, -0.1 * r), top + (-0.7 * r, 0.3 * r, -0.25 * r)], 0.17 * r, 0.10 * r, 'crust', (0, 1), rings=3)


def _heart(x, y, z):
    y = y * 1.05 + 0.10
    a = (x * 1.02) ** 2 + 1.7 * z * z + y * y - 1
    return a ** 3 - (x * 1.02) ** 2 * y ** 3 - 0.12 * z * z * y ** 3 <= 0


def octa(x, z):
    ax, az = np.abs(x), np.abs(z)
    return np.maximum(np.maximum(ax, az), (ax + az) * 0.7236)


def dais(v, steps, stairs=0, broken=1.0, seed=0):
    """Eight-sided steps of cut stone; steps = [(radius, y0, y1)]. stairs = half width of the way up at the front."""
    for r, y0, y1 in steps:
        def f(x, y, z, r=r, y0=y0, y1=y1):
            e = octa(x, z) + broken * 5 * np.maximum(0, v.noise(x + 91, y, z + seed, 7) - 0.62) * (y > y1 - 3)
            return (e <= r) & (y >= y0) & (y < y1)
        top = lambda x, y, z, r=r, y1=y1: np.where((y > y1 - v.s) & (octa(x, z) > r - 2.4), 1.8, np.where(y > y1 - v.s, 0.4, -0.2)) + (v.noise(x, y, z, 6) - 0.5)
        v.where((-r, y0, -r), (r, y1, r), f, lambda x, y, z, y1=y1, r=r: np.where((y > y1 - v.s) & (octa(x, z) < r - 3), ID['stone'], ID['brick']), top)
    if stairs:
        n = int(steps[-1][2] // 2)
        for i in range(n):
            z1, z0 = steps[0][0] + 1 - i * (steps[0][0] - steps[-1][0] + 4) / n, steps[-1][0] - 6
            v.where((-stairs, i * 2, z0), (stairs, i * 2 + 2, z1), lambda x, y, z, i=i, z1=z1: (np.abs(x) < stairs) & (z < z1) & (z > z0) & (y >= i * 2) & (y < i * 2 + 2),
                    'brick', lambda x, y, z, z1=z1: np.where(z > z1 - 2, 1.6, 0.0))


def band(v, r, y0, y1, t, mat='gold', lvl=0.6):
    v.where((-r, y0, -r), (r, y1, r), lambda x, y, z: (octa(x, z) <= r) & (octa(x, z) > r - t) & (y >= y0) & (y < y1), mat, lvl)


def rocks(v, spots, seed=0):
    """Broken blocks of basalt around the foot."""
    rng = np.random.default_rng(seed)
    for x, z, r, h in spots:
        a = rng.random() * 3
        v.where((x - r * 1.6, 0, z - r * 1.6), (x + r * 1.6, h * 1.3, z + r * 1.6), lambda X, Y, Z: np.maximum(np.abs((X - x) * math.cos(a) + (Z - z) * math.sin(a)), np.abs((Z - z) * math.cos(a) - (X - x) * math.sin(a)) * 1.25)
                + Y * r / h * 0.75 + 2 * (v.noise(X, Y, Z, 4) - 0.5) < r, 'stone', lambda X, Y, Z: 1.4 * Y / h - 0.4)


def hoard(v, x, z, r, h, y=0.0, seed=0, gems=0.03, sq=1.0):
    """A heap of coins with stones and a few cups in it."""
    rng = np.random.default_rng(seed + 40)
    H = lambda X, Z: h * np.clip(1 - np.sqrt(((X - x)) ** 2 + ((Z - z) * sq) ** 2) / r, 0, 1) ** 0.8 * (0.8 + 0.45 * v.noise(X + seed, 0 * X, Z, 5)) - 1.2
    v.where((x - r, y, z - r / sq), (x + r, y + h * 1.4, z + r / sq), lambda X, Y, Z: (Y >= y) & (Y - y < H(X, Z)), 'coin', lambda X, Y, Z: 0.9 * (Y - y) / h + (v.noise(X, Y, Z, 2.2) - 0.5) * 2.4, over=False)
    for _ in range(int(r * r * gems) + 1):
        a, d = rng.random() * 6.28, r * 0.85 * math.sqrt(rng.random())
        px, pz = x + d * math.cos(a), z + d * math.sin(a) / sq
        py = y + float(H(np.array(px), np.array(pz)))
        v.ball((px, py, pz), v.s * (0.95 + 0.5 * rng.random()), ('gemr', 'gemg', 'gemb', 'gold')[rng.integers(4)], 1.2)


def cup(v, p, k):
    x, y, z = p
    v.tube([(x, y, z), (x, y + 2.4 * k, z)], 1.5 * k, 0.6 * k, 'gold', (0, 1))
    v.ball((x, y + 4.2 * k, z), (2.0 * k, 2.2 * k, 2.0 * k), 'gold', 0.8)
    v.ball((x, y + 6.0 * k, z), (1.3 * k, 1.2 * k, 1.3 * k), 'gemr', 0)


def flame(v, p, h, w, seed=0):
    x, y, z = p
    rng = np.random.default_rng(seed)
    v.ball((x, y + w * 0.7, z), (w, w * 0.95, w), 'lava')
    for i in range(3):
        a = i * 2.1 + rng.random()
        q = (x + math.cos(a) * w * 0.45, y + w * 0.6, z + math.sin(a) * w * 0.45)
        hh = h * (1.0, 0.68, 0.5)[i]
        v.tube([q, (q[0] + math.cos(a + 1) * w * 0.4, y + hh * 0.6, q[2] + math.sin(a + 1) * w * 0.4), (x + math.cos(a) * w * 0.3, y + hh, z + math.sin(a) * w * 0.3)], w * 0.62, 0.4 * v.s, 'lava')


def brazier(v, x, z, y, h, k, seed=0):
    v.where((x - 4 * k, y, z - 4 * k), (x + 4 * k, y + 2 * k, z + 4 * k), lambda X, Y, Z: (octa(X - x, Z - z) < 3.6 * k - (Y - y) * 0.5) & (Y >= y) & (Y < y + 2 * k), 'brick', 0.5)
    v.tube([(x, y + 2 * k, z), (x, y + h * 0.75, z)], 1.7 * k, 1.3 * k, 'stone', (0, 1), rings=5, depth=0.8)
    v.where((x - 5 * k, y + h * 0.7, z - 5 * k), (x + 5 * k, y + h, z + 5 * k), lambda X, Y, Z: (octa(X - x, Z - z) < 1.6 * k + (Y - y - h * 0.7) / (h * 0.3) * 3.0 * k) & (Y < y + h) & (Y >= y + h * 0.7), 'gold', lambda X, Y, Z: (Y - y - h * 0.8) / h * 6)
    v.cut((x - 5 * k, y + h * 0.84, z - 5 * k), (x + 5 * k, y + h, z + 5 * k), lambda X, Y, Z: (octa(X - x, Z - z) < 2.9 * k) & (Y > y + h * 0.86) & (Y < y + h))
    flame(v, (x, y + h * 0.84, z), 9 * k, 2.6 * k, seed)


def frame(at, k, pitch=0.0, yaw=0.0, s=1):
    """Points of the dragon's head (its own units, muzzle to +z) to the world."""
    cp, sp, cy, sy = math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)

    def f(x, y, z):
        x, y, z = x * k * s, y * k, z * k
        y, z = y * cp - z * sp, y * sp + z * cp
        x, z = x * cy + z * sy, -x * sy + z * cy
        return (at[0] + x, at[1] + y, at[2] + z)
    return f


def dragon_head(v, at, k, pitch=0.0, yaw=0.0, jaw=0.42, fire=True, horns=1.0):
    """Skull, muzzle, open jaw, teeth, brows, horns, frills. k = px per unit; the head is some 9 units long."""
    M = frame(at, k, pitch, yaw)
    cj, sj = math.cos(jaw), math.sin(jaw)
    J = lambda x, y, z: M(x, -1.0 + (y + 1.0) * cj - (z - 0.6) * sj, 0.6 + (y + 1.0) * sj + (z - 0.6) * cj)      # the hinge at the back of the mouth
    pts = lambda f, *p: [f(*q) for q in p]
    # flesh: skull, cheeks, muzzle with a ridge, nostrils
    v.tube(pts(M, (0, 0.2, -2.0), (0, 0.9, 0.6), (0, 0.9, 2.6)), 2.5 * k, 2.15 * k, 'scale', (0, 0.4), flat=(1.02, 0.86, 1))
    v.tube(pts(M, (0, 0.7, 2.0), (0, 0.35, 5.0), (0, 0.1, 8.0)), 2.05 * k, 1.25 * k, 'scale', (0, 0.6), flat=(1, 0.66, 1))
    v.ball(M(0, 0.2, 8.1), (1.45 * k, 0.95 * k, 1.0 * k), 'scale', 0.5)
    for s in (1, -1):
        v.ball(M(1.7 * s, -0.2, 1.0), (1.15 * k, 1.5 * k, 1.7 * k), 'scale', 0.2)
        v.ball(M(0.75 * s, 0.75, 8.4), (0.55 * k, 0.5 * k, 0.6 * k), 'red', 1.0)
        v.ball(M(0.8 * s, 0.72, 9.0), 0.34 * k, 'lava')
    # the roof of the mouth, then the jaw
    if fire:
        v.tube(pts(M, (0, -0.75, 0.6), (0, -0.62, 3.6), (0, -0.5, 6.4)), 1.25 * k, 0.62 * k, 'lava', flat=(1, 0.42, 1))
    v.tube(pts(J, (0, -1.35, 0.4), (0, -1.5, 3.6), (0, -1.35, 7.2)), 1.75 * k, 0.95 * k, 'scale', (-0.4, 0.3), flat=(1, 0.5, 1))
    v.ball(J(0, -1.3, 7.3), (1.0 * k, 0.62 * k, 0.8 * k), 'scale', 0.4)
    if fire:
        v.tube(pts(J, (0, -0.8, 0.8), (0, -0.82, 3.6), (0, -0.75, 6.2)), 1.2 * k, 0.55 * k, 'lava', flat=(1, 0.4, 1))
    for s in (1, -1):                                                              # lips, teeth
        for n in range(7):
            z = 2.2 + 0.98 * n
            w = 1.72 - 0.115 * n
            big = 1.45 if n in (5, 2) else 0.95
            v.tube(pts(M, (w * s, -0.55 + 0.02 * n, z), (w * s * 1.02, -0.55 - big * 0.55, z + 0.12), (w * s * 0.95, -0.55 - big, z - 0.05)), 0.36 * k, 0.1 * k, 'bone', (1.0, 2.4))
            if n < 6:
                b2 = 1.35 if n == 5 else 0.8
                v.tube(pts(J, ((w - 0.12) * s, -1.0, z + 0.45), ((w - 0.12) * s, -1.0 + b2, z + 0.5)), 0.32 * k, 0.1 * k, 'bone', (1.0, 2.4))
        # brow over a burning eye
        v.ball(M(1.92 * s, 1.18, 2.5), (0.55 * k, 0.5 * k, 0.85 * k), 'crust', -2.5)
        v.ball(M(2.12 * s, 1.12, 2.65), (0.42 * k, 0.33 * k, 0.6 * k), 'lava')
        v.fin(M(1.5 * s, 2.0, 0.4), M(2.75 * s, 1.6, 0.9), M(1.55 * s, 1.55, 4.6), 0.75 * k, 'red', (0.4, 2.0))
        v.tube(pts(M, (1.2 * s, 1.35, 4.2), (0.95 * s, 1.0, 6.2), (0.7 * s, 0.85, 8.0)), 0.36 * k, 0.25 * k, 'red', (1, 1.6))
        # horns: the great pair, a second one, the cheek
        h = horns
        v.tube(pts(M, (1.3 * s, 1.9, -0.6), (2.5 * s, 4.0 * h, -3.2), (3.9 * s, 6.6 * h, -5.0), (4.3 * s, 9.8 * h, -4.6), (3.6 * s, 12.0 * h, -3.0)), 1.12 * k, 0.16 * k, 'bone', (-2.2, 2.4), rings=9)
        v.tube(pts(M, (2.1 * s, 1.0, -0.8), (4.0 * s, 1.7, -3.2), (5.6 * s, 3.4, -4.6), (6.2 * s, 5.2, -4.2)), 0.78 * k, 0.14 * k, 'bone', (-2.0, 2.4), rings=6)
        v.tube(pts(M, (2.2 * s, -0.8, 0.2), (3.6 * s, -1.5, -1.6), (4.4 * s, -1.2, -3.6)), 0.6 * k, 0.12 * k, 'bone', (-1.4, 2.2), rings=4)
        v.tube(pts(J, (1.5 * s, -1.6, 1.2), (2.2 * s, -2.8, 0.2), (2.4 * s, -3.6, -1.2)), 0.42 * k, 0.1 * k, 'bone', (-1, 2.2))
        for n in range(3):
            v.fin(M(2.3 * s, 0.9 - n * 0.9, -0.9), M(2.2 * s, -0.2 - n * 0.9, -0.5), M((4.6 - 0.35 * n) * s, 0.9 - 1.75 * n, -4.2 + 0.4 * n), 0.42 * k, 'skin', (-0.6, 1.6))
    for n in range(5):                                                             # the crest
        z = 2.6 - 1.25 * n
        v.fin(M(0, 1.9 + 0.1 * n, z + 0.55), M(0, 1.8 + 0.1 * n, z - 0.75), M(0, 3.0 + 0.55 * n, z - 1.7), 0.5 * k, 'red', (0, 2.0))
    v.tube(pts(J, (0, -2.0, 6.8), (0, -3.0, 6.9), (0, -3.9, 6.2)), 0.42 * k, 0.1 * k, 'bone', (-1, 2.2))
    return M, J


def skull(v, at, k, pitch=0.0, jaw=0.5):
    """What is left of an old one: bare bone, deep sockets, fire behind the teeth."""
    M = frame(at, k, pitch)
    cj, sj = math.cos(jaw), math.sin(jaw)
    J = lambda x, y, z: M(x, -1.0 + (y + 1.0) * cj - (z - 0.4) * sj, 0.4 + (y + 1.0) * sj + (z - 0.4) * cj)
    pts = lambda f, *p: [f(*q) for q in p]
    v.tube(pts(M, (0, 0.6, -1.8), (0, 1.0, 0.6), (0, 0.8, 2.4)), 2.5 * k, 1.9 * k, 'bone', (-0.6, 0), flat=(1.05, 0.8, 1))
    v.tube(pts(M, (0, 0.7, 2.0), (0, 0.35, 5.0), (0, 0.15, 8.2)), 1.75 * k, 1.05 * k, 'bone', (0, 0.6), flat=(1, 0.62, 1))
    v.ball(M(0, 0.15, 8.3), (1.35 * k, 0.8 * k, 0.8 * k), 'bone', 0.6)
    v.tube(pts(M, (0, -0.9, -0.6), (0, -0.7, 3.4), (0, -0.55, 6.2)), 1.2 * k, 0.6 * k, 'lava', flat=(1, 0.5, 1))
    for s in (1, -1):
        v.tube(pts(M, (2.2 * s, 0.4, -1.4), (2.75 * s, 0.1, 0.8), (1.9 * s, 0.1, 3.4)), 0.62 * k, 0.45 * k, 'bone', (-0.4, 0.8))                  # cheekbone
        v.ball(M(1.85 * s, 0.95, 2.0), (1.15 * k, 0.95 * k, 1.35 * k), 'crust', -3.0)                                                         # socket, a coal in it
        v.ball(M(2.0 * s, 0.95, 2.1), (0.72 * k, 0.55 * k, 0.8 * k), 'lava')
        v.tube(pts(M, (1.0 * s, 2.25, 0.2), (2.5 * s, 2.15, 1.4), (2.2 * s, 1.65, 3.6)), 0.55 * k, 0.3 * k, 'bone', (0.6, 1.6))                       # brow
        v.ball(M(0.62 * s, 0.75, 8.3), (0.36 * k, 0.42 * k, 0.6 * k), 'crust', -3.0)
        v.ball(M(1.15 * s, 0.55, 5.2), (0.5 * k, 0.3 * k, 0.95 * k), 'crust', -2.6)
        v.tube(pts(J, (1.75 * s, -1.0, 0.0), (1.6 * s, -1.5, 3.4), (0.75 * s, -1.45, 7.4)), 0.62 * k, 0.45 * k, 'bone', (-0.8, 0.8))              # two bars of jaw
        for n in range(8):
            z, w = 2.0 + 0.86 * n, 1.62 - 0.1 * n
            big = 1.7 if n in (6, 3) else 1.05
            v.tube(pts(M, (w * s, -0.35, z), (w * s * 1.04, -0.35 - big * 0.6, z + 0.12), (w * s, -0.35 - big, z - 0.08)), 0.36 * k, 0.1 * k, 'bone', (1.0, 2.4))
            if n < 7:
                v.tube(pts(J, ((w - 0.02) * s, -1.25, z + 0.4), ((w - 0.02) * s, -1.25 + (1.5 if n == 6 else 0.9), z + 0.45)), 0.33 * k, 0.1 * k, 'bone', (1.0, 2.4))
        v.tube(pts(M, (1.4 * s, 1.7, -1.0), (3.0 * s, 3.2, -3.0), (5.0 * s, 5.6, -3.4), (5.8 * s, 8.8, -1.6), (5.0 * s, 11.2, 0.6)), 1.1 * k, 0.16 * k, 'bone', (-2.6, 2.0), rings=9)
        v.tube(pts(M, (2.2 * s, 0.6, -1.4), (4.4 * s, 0.9, -2.6), (6.4 * s, 2.0, -2.0), (7.4 * s, 3.6, -0.4)), 0.8 * k, 0.14 * k, 'bone', (-2.4, 2.0), rings=6)
        v.tube(pts(M, (2.2 * s, -0.7, -0.8), (3.8 * s, -1.4, -1.4), (5.0 * s, -1.2, -0.4)), 0.6 * k, 0.12 * k, 'bone', (-1.8, 2.0), rings=4)
    v.ball(J(0, -1.45, 7.5), (0.95 * k, 0.5 * k, 0.6 * k), 'bone', 0.4)
    return M, J


def wing(v, sh, elbow, wrist, tips, root, r, billow, s=1, claw=True, veins=True, mats=('scale', 'skin')):
    """Arm, fingers and the skin between them; tips from the leading edge down."""
    m = lambda p: np.array((p[0] * s, p[1], p[2]), float)
    sh, elbow, wrist, root = m(sh), m(elbow), m(wrist), m(root)
    tips = [m(t) for t in tips]
    fing = []
    for i, t in enumerate(tips):
        mid = (wrist + t) / 2 + (np.array((0, 1, 0)) * np.linalg.norm(t - wrist) * (0.13 - 0.03 * i))
        fing.append([wrist, mid, t])
    glow = (lambda t, u: (np.abs(np.sin(np.pi * u * 3 + 2.2 * t)) < 0.07) & (t < 0.62) & (t > 0.10)) if veins else None
    for i in range(len(tips) - 1):
        v.sheet(fing[i], fing[i + 1], v.s * 1.1, mats[1], 0.0, billow * s * (1 if i % 2 == 0 else 0.9), 0.20, creases=3, glow=glow)
    v.sheet([wrist, (wrist + elbow) / 2 + 1, elbow, (elbow + sh) / 2, sh], [tips[-1], tips[-1] * 0.7 + root * 0.3 + np.array((0, 5, 0)), tips[-1] * 0.4 + root * 0.6 + np.array((0, 5, 0)), root, root],
            v.s * 1.1, mats[1], -0.3, 0, 0, creases=2)
    v.tube([sh, (sh + elbow) / 2 + (0, r * 0.5, 0), elbow], r * 1.3, r, mats[0], (0, 0.5), mid=r * 1.35)
    v.tube([elbow, (elbow + wrist) / 2 - (r * 0.4 * s, 0, 0), wrist], r * 1.02, r * 0.8, mats[0], (0, 0.8))
    for i, f in enumerate(fing):
        v.tube(f, r * 0.62, r * 0.2, mats[0] if i else 'scale', (0.4, 2.2), rings=5, depth=0.7)
        v.tube([f[-1], f[-1] + (f[-1] - f[1]) * 0.10], r * 0.24, 0.4 * v.s, 'bone', (0, 2))
    v.ball(elbow, r * 1.2, mats[0], 0.6)
    v.ball(wrist, r * 1.15, mats[0], 0.8)
    v.tube([elbow, elbow + (r * 0.8 * s, r * 1.0, -r), elbow + (r * 1.0 * s, r * 2.6, -r * 1.7)], r * 0.55, 0.4 * v.s, 'bone', (-1.5, 2.4), rings=3)
    if claw:
        for a, h in ((0.0, 4.2), (1.0, 3.2)):
            v.tube([wrist, wrist + (-r * (0.2 - a) * s, r * 1.7, r * 0.6), wrist + (-r * (1.1 - 2.2 * a) * s, r * h, r * 1.5)], r * 0.62, 0.4 * v.s, 'bone', (-1.8, 2.4), rings=4)


def talon(v, wrist, foot, k, s=1, spread=1.0):
    """A foot that grips: three toes forward, one back. foot = middle of the palm."""
    x, y, z = foot
    v.tube([wrist, ((wrist[0] + x) / 2, (wrist[1] + y) / 2 + k, (wrist[2] + z) / 2), foot], 2.0 * k, 1.9 * k, 'scale', (0, 0.4))
    v.ball((x, y + 0.4 * k, z), (2.6 * k, 1.8 * k, 2.4 * k), 'scale', 0.4)
    for a in (-0.55, 0.0, 0.55):
        a *= spread
        dx, dz = math.sin(a), math.cos(a)
        p = [(x + dx * d * k, y + h * k, z + dz * d * k) for d, h in ((1.2, 0.8), (3.2, 1.7), (4.8, 0.8))]
        v.tube(p, 1.25 * k, 0.95 * k, 'scale', (0.2, 0.8), rings=4, depth=0.8)
        v.ball(p[1], 1.25 * k, 'red', 0.8)
        v.tube([p[2], (x + dx * 6.3 * k, y + 1.2 * k, z + dz * 6.3 * k), (x + dx * 7.6 * k, y - 0.9 * k, z + dz * 7.6 * k)], 0.88 * k, 0.4 * v.s, 'bone', (-1.6, 2.4), rings=4)
    v.tube([(x, y + 0.6 * k, z - 1.5 * k), (x, y + 1.0 * k, z - 3.6 * k), (x, y - 0.6 * k, z - 4.6 * k)], 0.9 * k, 0.4 * v.s, 'bone', (-1.6, 2.4))


# ------------------------------------------------------------------------------------------------ the levels
def toca():
    v = Vol(*SIZE[2], seed=21)
    dais(v, [(23, 0, 3), (20, 3, 6)], broken=1.4)
    rocks(v, [(-19, -16, 5, 9), (18, -18, 5.5, 8), (20, 15, 4, 6), (-20, 13, 3.6, 5), (3, -21, 4, 7)], 3)
    # the bowl of fire
    v.where((-14, 2, -14), (14, 10, 14), lambda x, y, z: (np.hypot(x, z) < 13.5 + 1.2 * (v.noise(x, y, z, 5) - 0.5)) & (np.hypot(x, z) > 9.6) & (y > 5) & (y < 8.6 + 1.5 * v.noise(x, 0 * y, z, 3)), 'stone', 0.8)
    v.where((-11, 3, -11), (11, 7, 11), lambda x, y, z: (np.hypot(x, z) < 10.4) & (y > 4) & (y < 6.6), 'lava')
    band(v, 20.8, 3.0, 5.0, 1.8)
    # six claws of basalt; none stands right in front, so the heart is seen
    for i in range(6):
        a = math.radians(60 * i)
        c, s = math.cos(a), math.sin(a)
        hh = 1.0 if s < 0 else 0.8
        P = lambda r, y: (c * r, y * hh + 4 * (1 - hh), s * r)
        v.ball(P(17.0, 6), (5.0, 4.4, 5.0), 'stone', 0.2, rough=0.5)
        v.tube([P(16.5, 4), P(20.6, 14), P(19.6, 25), P(14.0, 35), P(6.6, 42)], 4.4, 0.5, 'stone', (-1.0, 1.2), rings=11, depth=1.0, rpow=0.8)
        v.tube([P(17.4, 30.5), P(14.0, 35.6), P(9.6, 39.8), P(4.6, 42.6)], 3.0, 0.5, 'bone', (-1.6, 2.4), rings=5, depth=0.5)
        for r, y, t in ((20.0, 12.5, 4.1), (18.9, 27.0, 2.9)):
            v.tube([P(r, y - 0.2), P(r, y + 0.2)], t, t, 'gold', (0.5, 0.8), flat=(1, 0.3, 1))
        v.tube([P(20.4, 16), P(24.0, 19), P(23.2, 23.5)], 1.6, 0.4, 'stone', (0, 1.5))
    heart(v, (0, 22.5, 0), 11.5, 1.5)
    # what drips from it, and the first coins
    for x, z in ((-2.0, 1.0), (2.4, -1.4)):
        v.tube([(x, 14, z), (x * 1.4, 10, z * 1.6), (x * 2.2, 5, z * 2.4)], 1.4, 0.9, 'lava')
    hoard(v, -13, 17, 8, 7, 3, 1, 0.05)
    hoard(v, 16, 10, 6, 5, 3, 2, 0.05)
    return v


def salao():
    v = Vol(*SIZE[3], seed=31)
    dais(v, [(39, 0, 3), (34, 3, 6), (28, 6, 9)], stairs=9, broken=1.2)
    for r, y in ((34.8, 4), (28.8, 7)):
        band(v, r, y, y + 1.6, 1.4)
    # a cross of lava cut in the floor
    v.where((-34, 5, -34), (34, 9, 34), lambda x, y, z: ((np.abs(np.abs(x) - np.abs(z)) < 2.4 + 1.2 * (v.noise(x, y, z, 5) - 0.5)) & (np.hypot(x, z) < 33) & (np.hypot(x, z) > 12) | (np.hypot(x, z) < 13)) & (y > 4.5) & (y < 8.2)
            & (v.m[v._box((-34, 5, -34), (34, 9, 34))[0]] > 0), 'lava')
    v.cut((-15, 8, -15), (15, 9.5, 15), lambda x, y, z: (np.hypot(x, z) < 13) & (y > 8.1))
    v.cut((-34, 8, -34), (34, 9.5, 34), lambda x, y, z: (np.abs(np.abs(x) - np.abs(z)) < 2.4) & (np.hypot(x, z) < 33) & (y > 8.1))
    # the spine: out of the floor at the back, over the heart, vertebra by vertebra
    back = [(0, 4, -33), (0, 24, -35), (0, 46, -30), (0, 63, -17), (0, 71, 0), (0, 70, 13)]
    v.tube(back, 4.2, 2.0, 'bone', (-1.0, 0.5))
    C, T = spline(back, 0.5)
    for i, t in enumerate(np.linspace(0.05, 0.97, 15)):
        j = int(np.searchsorted(T, t))
        p, d = C[min(j, len(C) - 1)], C[min(j + 3, len(C) - 1)] - C[max(j - 3, 0)]
        d /= np.linalg.norm(d)
        out = np.array((0, d[2], -d[1]))                                          # away from the heart
        out = out if out @ (p - np.array((0, 34, 0))) > 0 else -out
        w = 5.6 * (1 - 0.45 * t)
        v.ball(p, (w * 1.05, w * 0.72, w * 0.72), 'bone', 0.4)
        v.tube([p, p + out * w * 1.1 + d * 1.0, p + out * w * (2.3 + 0.5 * math.sin(t * 9)) + d * 3.4 * (1 if t < 0.6 else 1.2)], w * 0.42, 0.5, 'bone', (-1.4, 2.4), rings=3)
        for s in (1, -1):
            v.tube([p, p + np.array((w * 1.7 * s, 0, 0)) + out * 0.8], w * 0.36, w * 0.2, 'bone', (-0.6, 1.4))
    # five pairs of ribs that close around it, shorter towards the front
    for i, (t, w, low, fz) in enumerate(((0.26, 25, 13, 6), (0.42, 29, 18, 14), (0.57, 29, 25, 21), (0.71, 25, 34, 26), (0.84, 19, 43, 27))):
        p = C[int(np.searchsorted(T, t))]
        for s in (1, -1):
            q = [(p[0] + 2 * s, p[1], p[2]), (w * 0.72 * s, p[1] + 1.5 + i, p[2] + 4 + i * 1.6), (w * s, (p[1] + low) / 2 + 4, (p[2] + fz) / 2 + 1), (w * 0.86 * s, low + 3, fz - 1), (w * 0.5 * s, low, fz + 5)]
            v.tube(q, 2.5, 0.5, 'bone', (-0.8, 1.6), mid=2.1, rings=9, depth=0.4)
            v.tube([np.array(q[2]) + (0, 0.3, 0), np.array(q[2]) - (0, 0.3, 0)], 3.3, 3.3, 'gold', (0.8, 0.4), flat=(1, 0.36, 1))
    # horned head-bone at the end of the spine, looking down
    heart(v, (0, 36, 0), 16.5, 2.5, seed=8)
    for a, r0 in ((0.5, 2.2), (2.4, 1.8), (4.0, 2.0), (5.4, 1.6)):                 # vessels to the floor
        x, z = math.cos(a), math.sin(a)
        v.tube([(x * 6, 27, z * 4), (x * 9, 19, z * 8), (x * 6, 13, z * 6), (x * 10, 7, z * 10)], r0, r0 * 0.7, 'crust', (0, 0.6), rings=6)
        v.tube([(x * 6.6, 26, z * 4.8), (x * 9.9, 19, z * 8.9), (x * 6.6, 13, z * 6.7)], r0 * 0.55, r0 * 0.4, 'lava')
    for x, z in ((29, 24), (-29, 24)):
        brazier(v, x, z, 3, 22, 1.45, seed=int(x + 40))
    rocks(v, [(-33, -24, 6, 13), (32, -27, 7, 16), (37, 4, 4, 6), (-37, 0, 4, 7), (22, -36, 5, 10), (-21, -37, 4.4, 8)], 5)
    hoard(v, -24, 6, 11, 9, 6, 3, 0.035)
    hoard(v, 25, 2, 10, 8, 6, 4, 0.035)
    hoard(v, 0, -24, 14, 9, 7, 5, 0.02)
    cup(v, (-21, 13, 9), 0.9)
    return v


def spire_r(r, t):
    """How wide a spire is at t of its height: a column that ends in a point."""
    return r * (1 - 0.28 * t) * np.where(t < 0.62, 1.0, 1 - 0.86 * np.clip((t - 0.62) / 0.38, 0, 1) ** 1.25)


def spire(v, x, z, r, h, lean=(0, 0), seed=0, hot=0.0):
    """A six-sided blade of basalt: facets, broken shoulders, one long seam of fire down the front."""
    a = seed * 0.7
    rng = np.random.default_rng(seed)
    turn = rng.random() * 6

    def d(X, Y, Z):
        t = np.clip(Y / h, 0, 1)
        px, pz = X - x - lean[0] * t * t, Z - z - lean[1] * t * t
        return np.maximum.reduce([np.abs(px * math.cos(a + q * math.pi / 3) + pz * math.sin(a + q * math.pi / 3)) for q in range(3)]), px, pz, t

    def f(X, Y, Z):
        q, px, pz, t = d(X, Y, Z)
        side = np.floor((np.arctan2(pz, px) + a) * 3 / math.pi)
        step = 1.0 * (np.floor(Y / 11 + side * 1.7) % 2)                          # each facet breaks at its own height
        return (q < spire_r(r, t) - step * (t < 0.9)) & (Y >= 0) & (Y < h)

    def mat(X, Y, Z):
        q, px, pz, t = d(X, Y, Z)
        path = 0.32 * r * np.sin(Y * 0.13 + turn) + 0.12 * r * np.sin(Y * 0.41)
        seam = (np.abs(px - path) < 1.5 * (1 - t / 0.72)) & (pz > 0) & (t < 0.72) & (t > 0.04)
        return np.where(seam & (hot > 0), ID['lava'], ID['stone'])

    def lvl(X, Y, Z):
        q, px, pz, t = d(X, Y, Z)
        return 2.0 * t - 1.0 + 0.8 * (np.floor((np.arctan2(pz, px) + a) * 3 / math.pi) % 2)
    m = r * 1.6
    v.where((x - m + min(0, lean[0]), 0, z - m + min(0, lean[1])), (x + m + max(0, lean[0]), h, z + m + max(0, lean[1])), f, mat, lvl)


def chain(v, a, b, sag, k, mat='gold'):
    """Links, one upright and one lying, along a hanging curve."""
    a, b = np.array(a, float), np.array(b, float)
    C, T = spline([a, (a + b) / 2 - (0, sag, 0), b], 0.5)
    n = int(np.linalg.norm(np.diff(C, axis=0), axis=1).sum() / (3.3 * k))
    side = np.cross(b - a, (0, 1, 0))
    side /= np.linalg.norm(side)
    for i in range(n):
        p, q = C[int(np.searchsorted(T, i / n))], C[min(len(C) - 1, int(np.searchsorted(T, (i + 1.25) / n)))]
        w = (side if i % 2 else np.cross(side, (q - p) / np.linalg.norm(q - p))) * 1.35 * k
        for m in (1, -1):
            v.tube([p, p * 0.75 + q * 0.25 + w * m, p * 0.25 + q * 0.75 + w * m, q], 0.72 * k, 0.72 * k, mat, (0.2, 1.0))


def tower(v, x, z, r, h, seed=0):
    """A round tower of cut stone with battlements, slits lit from inside and a fire on top."""
    f = lambda X, Y, Z: octa(X - x, Z - z)
    v.where((x - r * 1.5, 0, z - r * 1.5), (x + r * 1.5, h, z + r * 1.5), lambda X, Y, Z: f(X, Y, Z) < r * (1.18 - 0.22 * np.clip(Y / h, 0, 1)) + 2.2 * (Y < 8), 'brick', lambda X, Y, Z: 0.8 * Y / h)
    v.where((x - r * 1.6, h, z - r * 1.6), (x + r * 1.6, h + 12, z + r * 1.6), lambda X, Y, Z: (f(X, Y, Z) < r * 1.32) & (Y >= h) & (Y < h + 4), 'brick', 1.4)
    v.where((x - r * 1.6, h - 3, z - r * 1.6), (x + r * 1.6, h, z + r * 1.6), lambda X, Y, Z: (f(X, Y, Z) < r * 1.16) & (Y >= h - 3) & (Y < h), 'gold', 0.6)
    v.where((x - r * 1.6, h + 4, z - r * 1.6), (x + r * 1.6, h + 9, z + r * 1.6), lambda X, Y, Z: (f(X, Y, Z) < r * 1.32) & (f(X, Y, Z) > r * 0.9) & (Y >= h + 4) & (Y < h + 9)
            & (np.floor(np.arctan2(Z - z, X - x) * 8 / math.pi + 0.5) % 2 == 0), 'brick', 1.8)
    v.where((x - r * 1.6, h * 0.3, z - r * 1.6), (x + r * 1.6, h * 0.85, z + r * 1.6), lambda X, Y, Z: ((np.abs(X - x) < 1.2) | (np.abs(Z - z) < 1.2)) & (np.abs((Y / h - 0.3) % 0.28 - 0.14) < 0.075)
            & (v.m[v._box((x - r * 1.6, h * 0.3, z - r * 1.6), (x + r * 1.6, h * 0.85, z + r * 1.6))[0]] > 0), 'lava')
    flame(v, (x, h + 4, z), r * 1.9, r * 0.62, seed)


def fortaleza():
    v = Vol(*SIZE[4], seed=41)
    dais(v, [(55, 0, 4), (48, 4, 8), (40, 8, 14)], stairs=13, broken=1.0)
    for r, y in ((48.8, 5), (40.8, 11)):
        band(v, r, y, y + 2, 2)
    # a crown of spires, higher at the back
    crown = ((-48, -4, 7, 50, -3, 0), (-45, -21, 8, 80, -3, -2), (-34, -36, 9.5, 112, -5, -3), (-17, -46, 8, 92, -2, -2), (0, -46, 11, 126, 0, -3), (17, -46, 8, 98, 2, -2),
             (34, -36, 9.5, 118, 5, -3), (45, -21, 8, 76, 3, -2), (48, -4, 7, 46, 3, 0), (-26, -28, 5, 52, -2, 0), (26, -28, 5, 58, 2, 0))
    for i, (x, z, r, h, lx, lz) in enumerate(crown):
        spire(v, x, z, r, h, (lx, lz), seed=i, hot=1.0)
    # two towers keep the way up
    tower(v, -38, 27, 9, 44, 3)
    tower(v, 38, 27, 9, 44, 4)
    # the pedestal, the skull and what it pours
    v.where((-28, 14, -28), (28, 34, 24), lambda x, y, z: (octa(x, (z + 6) * 1.05) < 25 - (y - 14) * 0.42 + 2.4 * (v.noise(x, y, z, 8) - 0.5)) & (y >= 14) & (y < 31), 'stone', lambda x, y, z: (y - 22) * 0.10)
    v.where((-22, 28, -30), (22, 30, 20), lambda x, y, z: (octa(x, (z + 6) * 1.05) < 20.8) & (octa(x, (z + 6) * 1.05) > 17.0) & (y >= 28) & (y < 30), 'gold', 0.8)
    M, J = skull(v, (0, 45, -6), 4.6, pitch=0.12, jaw=0.52)
    v.tube([J(0, -0.6, 2.0), J(0, -0.5, 5.0), J(0, -0.4, 8.0), (0, 17, 36), (0, 13, 38)], 4.2, 5.4, 'lava', flat=(1, 0.8, 0.8))
    v.where((-18, 6, 14), (18, 15, 50), lambda x, y, z: (np.hypot(x * 0.95, (z - 33)) < 13.4) & (y >= 12) & (y < 14.1), 'lava')
    v.where((-20, 8, 14), (20, 18, 52), lambda x, y, z: (np.hypot(x * 0.95, z - 33) < 16.8) & (np.hypot(x * 0.95, z - 33) >= 13.4) & (y >= 8) & (y < 16.4 + 1.5 * (v.noise(x, y, z, 4) - 0.5)), 'brick', 1.2)
    # the heart hangs from the spires and the towers by chains, over the horns
    heart(v, (0, 88, -8), 17.0, 2.4, seed=12)
    for q, y, to, sag in ((2, 74, 92, 4), (6, 78, 92, 4), (1, 52, 82, 5), (7, 50, 82, 5)):
        x, z, r, h, lx, lz = crown[q]
        t = y / h
        c, w = np.array((x + lx * t * t, y, z + lz * t * t)), float(spire_r(r, t))
        side = 1 if x > 0 else -1
        v.where(c - (w * 1.5, 2, w * 1.5), c + (w * 1.5, 2, w * 1.5), lambda X, Y, Z: octa(X - c[0], Z - c[2]) < w * 1.13, 'gold', 0.6)
        chain(v, c + (-side * w, 0, w * 0.6), (15 * side, to, -10), sag, 1.7)
    for s in (1, -1):
        chain(v, (36 * s, 47, 25), (12 * s, 76, 0), 7, 1.6)
    for q in ((-1, 0), (1, 0)):                                                    # a harness of gold on it
        v.tube([(q[0] * 17.5, 90, -8), (q[0] * 15, 84, 2), (0, 80, 8.5)], 1.7, 1.7, 'gold', (0.4, 1.4))
        v.tube([(q[0] * 17.5, 90, -8), (q[0] * 15, 84, -16), (0, 80, -21)], 1.7, 1.7, 'gold', (0.4, 1.4))
    v.ball((0, 80, 9.5), 3.0, 'gemr', 1.0)
    hoard(v, -25, 14, 14, 15, 8, 6, 0.018)
    hoard(v, 27, 10, 13, 14, 8, 7, 0.018)
    hoard(v, 24, 47, 9, 9, 0, 8, 0.03)
    hoard(v, -25, 48, 10, 10, 0, 9, 0.03)
    cup(v, (-24, 21, 21), 1.6)
    rocks(v, [(-50, 12, 6, 12), (50, 12, 6, 10), (-52, -30, 5, 16), (52, -32, 5, 14)], 9)
    return v


def trono():
    v = Vol(*SIZE[5], seed=51)
    dais(v, [(71, 0, 4), (62, 4, 8), (52, 8, 14), (42, 14, 20)], stairs=16, broken=1.0)
    for r, y in ((62.8, 5), (52.8, 11), (42.8, 17)):
        band(v, r, y, y + 2, 2)
    # a moat of fire in the second step
    v.where((-60, 6, -60), (60, 10, 60), lambda x, y, z: (octa(x, z) < 60) & (octa(x, z) > 54.5) & (y < 8.1) & (y >= 6) & ~((np.abs(x) < 17) & (z > 0)), 'lava')
    # ---- the body: haunches on the dais, breast upright, the neck in an S
    v.ball((0, 34, -34), (25, 21, 21), 'scale', 0)
    v.tube([(0, 30, -34), (0, 52, -31), (0, 74, -25), (0, 90, -25)], 24, 15, 'scale', (-0.3, 0.3), mid=22, flat=(1.05, 1, 0.86))
    v.tube([(0, 84, -25), (0, 100, -31), (0, 117, -30), (0, 127, -17), (0, 128, -4)], 14, 10.0, 'scale', (0, 0.4))
    for s in (1, -1):
        v.ball((22 * s, 32, -24), (13, 18, 19), 'scale', 0.2)                      # thigh
        v.ball((19 * s, 78, -24), (12, 13, 12), 'scale', 0.3)                      # shoulder
        talon(v, (27 * s, 28, -10), (31 * s, 22, 2), 2.5, s)
        # forelegs come down on either side of the heart and grip the edge of the dais
        v.tube([(21 * s, 78, -18), (34 * s, 62, -12), (35 * s, 48, -2)], 9.6, 7.0, 'scale', (0, 0.3), mid=9.4)
        v.tube([(35 * s, 48, -2), (33 * s, 36, 14), (30 * s, 28, 25)], 7.0, 5.2, 'scale', (0, 0.5))
        v.tube([(36 * s, 50, -5), (43 * s, 53, -11), (47 * s, 60, -16)], 3.4, 0.8, 'bone', (-1.8, 2.4), rings=5)
        talon(v, (31 * s, 31, 22), (29 * s, 22, 32), 3.0, s)
    # belly scutes, split open where the heart is
    def scutes(m, x, y, z):
        front = (m == ID['scale']) & (np.abs(x) < 11 - 0.02 * np.abs(y - 60)) & (z > -34) & (y > 20) & (y < 122) & ((y < 88) | (z > -40))
        nb = np.roll(m == 0, -1, 2) | np.roll(m == 0, -2, 2)                       # only what looks to the front
        k = front & nb
        row = np.floor((y - z * 0.35) / 6).astype(int)
        return np.where(k, ID['bone'], m), np.where(k, np.where((y - z * 0.35) / 6 - row > 0.66, 0.3, np.where((y - z * 0.35) / 6 - row < 0.3, -4.4, -2.2)), 0)
    v.repaint(scutes)
    # ---- the breast stands open: fire inside, ribs of gold and bone around the heart
    v.where((-21, 36, -16), (21, 84, 6), lambda x, y, z: (((x / 18.5) ** 2 + ((y - 60) / 23) ** 2) < 1) & (z > -13) & (v.m[v._box((-21, 36, -16), (21, 84, 6))[0]] > 0), 'crust', -2.5)
    v.cut((-21, 36, -10), (21, 84, 6), lambda x, y, z: (((x / 18.5) ** 2 + ((y - 60) / 23) ** 2) < 1) & (z > -9))
    v.where((-20, 38, -13), (20, 82, -8), lambda x, y, z: (((x / 15.5) ** 2 + ((y - 60) / 20) ** 2) < 1) & (v.m[v._box((-20, 38, -13), (20, 82, -8))[0]] > 0) & (v.noise(x, y, z, 6) > 0.42), 'lava')
    heart(v, (0, 60, 4), 19.5, 3.0, seed=17)
    for i, (y, w) in enumerate(((82, 17), (71, 22), (59, 23.5), (47, 21), (38, 15))):
        for s in (1, -1):
            v.tube([(w * 0.86 * s, y + 3, -15), (w * 1.12 * s, y + 1.5, -4), (w * 1.0 * s, y - 1, 10), (w * 0.62 * s, y - 3, 20 - abs(i - 2) * 1.4)], 2.9, 0.8, 'bone', (-0.6, 2.0), rings=8, depth=0.7)
            v.tube([(w * 1.12 * s, y + 1.6, -5.5), (w * 1.11 * s, y + 1.2, -1.5)], 3.5, 3.5, 'gold', (0.6, 1.0))
    # what bleeds from it into a basin on the steps
    v.tube([(0, 42, 8), (1, 34, 14), (-1, 26, 19), (0, 20, 23)], 3.4, 4.6, 'lava')
    v.where((-14, 18, 10), (14, 24, 40), lambda x, y, z: (np.hypot(x, z - 25) < 13) & (np.hypot(x, z - 25) >= 9.6) & (y >= 18) & (y < 23.5), 'gold', lambda x, y, z: np.where(y > 21.5, 1.4, -0.4))
    v.where((-14, 18, 10), (14, 24, 40), lambda x, y, z: (np.hypot(x, z - 25) < 9.6) & (y >= 18) & (y < 21.9), 'lava')
    # ---- collar of gold, spines, wings, tail
    v.tube([(0, 95, -29.3), (0, 97.5, -30.2)], 14.6, 14.4, 'gold', (0.6, 1.0), flat=(1, 0.34, 1))
    for i in range(7):
        a = math.radians(-60 + 20 * i)
        q = np.array((math.sin(a) * 14.6, 95, -29.5 + math.cos(a) * 14.6))
        v.tube([q, q + (math.sin(a) * 2, -6 - 2 * math.cos(a) ** 2, math.cos(a) * 2.4)], 1.7, 0.8, 'gold', (0.4, 1.8))
        v.ball(q + (math.sin(a) * 2, -7 - 2 * math.cos(a) ** 2, math.cos(a) * 2.6), 1.9, 'gemr' if i % 2 else 'gemb', 1.2)
    C, T = spline([(0, 40, -55), (0, 58, -51), (0, 78, -40), (0, 98, -45), (0, 119, -42), (0, 135, -27), (0, 139, -12)], 1.0)
    for i, t in enumerate(np.linspace(0.02, 0.96, 13)):
        p = C[int(np.searchsorted(T, t))]
        d = C[min(len(C) - 1, int(np.searchsorted(T, t)) + 4)] - p
        d = d / (np.linalg.norm(d) or 1)
        out = np.array((0, d[2], -d[1]))
        big = 9 + 5 * math.sin(math.pi * t)
        v.fin(p - d * 4 - out * 3, p + d * 4 - out * 3, p + out * big - d * 5, 2.6, 'red', (-0.6, 2.4))
    for s in (1, -1):
        wing(v, (17, 84, -34), (39, 108, -50), (46, 146, -50), [(71, 134, -38), (71, 96, -30), (68, 62, -26), (54, 34, -32)], (22, 40, -46), 4.8, 9, s=s)
    v.tube([(16, 26, -50), (44, 20, -52), (64, 16, -26), (65, 13, 8), (54, 10, 38), (32, 8, 58)], 11.5, 2.4, 'scale', (0, 0.5))
    C, T = spline([(16, 37, -50), (44, 29, -52), (64, 23, -26), (65, 19, 8), (54, 14, 38), (34, 11, 57)], 1.0)
    for t in np.linspace(0.08, 0.94, 14):
        p = C[int(np.searchsorted(T, t))]
        d = C[min(len(C) - 1, int(np.searchsorted(T, t)) + 4)] - p
        d = d / (np.linalg.norm(d) or 1)
        v.fin(p - d * 3 - (0, 3, 0), p + d * 3 - (0, 3, 0), p + np.array((0, 7.5 * (1 - 0.5 * t), 0)) - d * 1 + d * 5, 2.4, 'red', (-0.6, 2.4))
    v.fin((36, 5, 54), (35, 11, 58), (18, 14, 66), 3, 'bone', (-1, 2))
    v.fin((38, 8, 55), (32, 7, 61), (24, 4, 69), 3, 'bone', (-1, 2))
    v.fin((36, 9, 52), (36, 6, 58), (20, 7, 56), 3, 'bone', (-1, 2))
    # ---- the head, over everything, the mouth lit
    dragon_head(v, (0, 127, 2), 5.6, pitch=0.22, jaw=0.46, horns=0.72)
    # ---- the hoard
    hoard(v, -48, 18, 19, 20, 4, 11, 0.010)
    hoard(v, -36, 46, 15, 13, 2, 12, 0.014)
    hoard(v, 44, 26, 13, 13, 6, 13, 0.012)
    hoard(v, -58, -14, 13, 16, 4, 14, 0.012)
    hoard(v, 30, 40, 10, 8, 8, 15, 0.02)
    hoard(v, -22, 60, 9, 6, 0, 16, 0.03)
    cup(v, (-44, 27, 25), 2.0)
    cup(v, (43, 22, 32), 1.7)
    brazier(v, -50, 44, 2, 40, 2.3, seed=5)
    brazier(v, 52, 46, 2, 36, 2.1, seed=6)
    rocks(v, [(-64, -40, 7, 16), (60, -56, 7, 14), (-40, -62, 8, 18), (30, -66, 6, 10), (-66, 34, 5, 8)], 12)
    return v


BUILD = {2: toca, 3: salao, 4: fortaleza, 5: trono}


# ------------------------------------------------------------------------------------------------ the pieces a dragon forges for his lair (32 voxels a side)
def claws():
    v = Vol(2, 2, 1, seed=51)
    v.where((-12, 0, -12), (12, 5, 12), lambda x, y, z: (octa(x, z) < 10.5 - 0.6 * (y > 3)) & (octa(x, z) > 5.5), 'stone', 0.4)
    v.where((-12, 1, -12), (12, 3, 12), lambda x, y, z: (octa(x, z) < 11.2) & (octa(x, z) > 9) & (y >= 1) & (y < 2.8), 'gold', 0.8)
    for i in range(3):
        a = math.radians(30 + 120 * i)
        P = lambda q, y: (math.cos(a) * q, y, math.sin(a) * q)
        v.tube([P(8.4, 2), P(11.6, 11), P(9.6, 20), P(4.0, 27)], 3.4, 1.0, 'stone', (-0.8, 1.2), rings=7, depth=0.7)
        v.tube([P(10.6, 17), P(7.6, 23), P(1.6, 29.6)], 2.6, 0.5, 'bone', (-1.2, 2.4), rings=4, depth=0.4)
        v.tube([P(10.9, 14.4), P(10.9, 15)], 3.1, 3.1, 'gold', (0.6, 0.8), flat=(1, 0.36, 1))
    v.ball((0, 4, 0), (5.4, 2.6, 5.4), 'lava')
    return v


def ribs():
    v = Vol(2, 2, 1, seed=52)
    back = [(0, 2, -9), (0, 12, -11), (0, 22, -8), (0, 29, -1)]
    v.tube(back, 2.6, 1.8, 'bone', (-0.8, 0.6))
    C, T = spline(back, 0.5)
    for i, (t, w, low, fz) in enumerate(((0.12, 9, 2, 6), (0.42, 12.4, 8, 10), (0.72, 11, 15, 11))):
        p = C[int(np.searchsorted(T, t))]
        v.ball(p, (3.6, 2.4, 3.0), 'bone', 0.6)
        v.tube([p, p + (0, 1.0, -4.6)], 1.3, 0.5, 'bone', (-0.6, 2.2))
        for s in (1, -1):
            v.tube([(p[0] + s, p[1], p[2]), (w * 0.8 * s, p[1] + 1.6, p[2] + 3), (w * s, (p[1] + low) / 2 + 2, (p[2] + fz) / 2), (w * 0.8 * s, low + 2, fz - 1), (w * 0.35 * s, low, fz + 2)],
                   1.8, 0.6, 'bone', (-0.8, 1.8), mid=1.5, rings=6, depth=0.4)
            q = (w * s, (p[1] + low) / 2 + 2, (p[2] + fz) / 2)
            v.tube([q, (q[0], q[1] + 0.3, q[2])], 2.3, 2.3, 'gold', (0.8, 0.4), flat=(1, 0.42, 1))
    return v


def chained():
    v = Vol(2, 2, 1, seed=53)
    skull(v, (0, 12.5, -3.5), 1.72, pitch=0.10, jaw=0.40)
    v.tube([(-6.6, 11, 2), (-3, 14.4, 4.6), (3, 14.4, 4.6), (6.6, 11, 2)], 0.8, 0.8, 'gold', (0.4, 1.0))
    for s in (1, -1):
        chain(v, (6.4 * s, 10, 1), (11.5 * s, 1.6, 5), 1, 0.95)
    return v


def crown():
    v = Vol(2, 2, 1, seed=54)
    ring = lambda q0, q1, y0, y1: lambda x, y, z: (np.hypot(x, z * 1.08) < q1) & (np.hypot(x, z * 1.08) > q0) & (y >= y0) & (y < y1)
    v.where((-13, 0, -13), (13, 8, 13), ring(8.4, 11.0, 1, 7), 'gold', 0.2)
    for y in (1, 6):
        v.where((-13, y, -13), (13, y + 1, 13), ring(8.2, 12.0, y, y + 1), 'gold', 1.4)
    for i in range(10):
        a = math.radians(36 * i + 18)
        c, s = math.cos(a) * 10.2, math.sin(a) * 9.6
        big = 9.0 if s > 0 else 6.5
        v.tube([(c, 6, s), (c * 1.10, 6 + big * 0.55, s * 1.10), (c * 1.04, 6 + big, s * 1.04)], 1.9, 0.5, 'gold', (0.4, 1.8))
        v.ball((c * 1.12, 4, s * 1.12), 1.3, ('gemr', 'gemb', 'gemg')[i % 3], 1.2)
    for s in (1, -1):                                                              # the horns of the one who wears it
        v.tube([(9 * s, 4, -3), (13.4 * s, 9, -5), (14.0 * s, 18, -5), (9.6 * s, 26, -1), (6.4 * s, 30, 3)], 2.4, 0.4, 'bone', (-1.6, 2.4), rings=8, depth=0.5)
    v.ball((0, 11, 11.0), (2.6, 3.6, 2.0), 'crust', 0.4)                            # a small ember at the brow
    v.ball((0, 11, 12.0), (1.6, 2.4, 1.8), 'lava')
    return v


ITEMS = {'lair_claws': claws, 'lair_ribs': ribs, 'lair_skull': chained, 'lair_crown': crown}


if __name__ == '__main__':
    from PIL import Image
    out, what = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '2345i'
    tex = textures()
    if out == '--export':
        import json
        res = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'comamigos_balance')
        for m in MATS[1:]:
            t = tex[ID[m]]
            path = os.path.join(res, 'textures', 'block', 'lair', m + '.png')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if m == 'lava':                                                        # two beats and a rest, as the heart of gen_lair.py
                lit = t.mean(2)
                ramp = np.array([hx(q) for q in ('#b8400a', '#e0560f', '#f67a18', '#ff9c2a', '#ffc04a', '#ffdf84', '#fff3bd')], float)
                rank = np.unique(lit, return_inverse=True)[1].reshape(16, 16)
                fr = []
                for f in range(16):
                    q = f / 16
                    beat = max(math.exp(-((q - 0.12) / 0.07) ** 2), 0.7 * math.exp(-((q - 0.34) / 0.08) ** 2))
                    fr.append(ramp[np.clip(np.round(rank * 0.95 + 1.5 * beat), 0, 6).astype(int)])
                t = np.concatenate(fr)
                with open(path + '.mcmeta', 'w', encoding='utf8', newline='\n') as f:
                    json.dump({'animation': {'frametime': 2, 'interpolate': True}}, f)
            Image.fromarray(np.clip(t, 0, 255).astype('uint8')).save(path)
        for n in SIZE:
            export(BUILD[n](), os.path.join(res, 'lair', f'{n}.bin'))
        for name, f in ITEMS.items():
            export(f(), os.path.join(res, 'lair', name + '.bin'))
        sys.exit()
    os.makedirs(out, exist_ok=True)
    if 'i' in what:
        im = Image.new('RGB', (1600, 420))
        for i, f in enumerate(ITEMS.values()):
            im.paste(preview(f(), tex, 28, 20, 400, 420), (400 * i, 0))
        im.save(os.path.join(out, 'pecas.png'))
    for n in [int(c) for c in what if c.isdigit()]:
        t0 = time.time()
        v = BUILD[n]()
        a, b = preview(v, tex, 28, 14), preview(v, tex, -35, 24)
        im = Image.new('RGB', (a.width * 2, a.height))
        im.paste(a, (0, 0))
        im.paste(b, (a.width, 0))
        im.save(os.path.join(out, f'covil_{n}.png'))
        print(NAMES[n], 'voxels', int((v.m > 0).sum()), 'seconds', round(time.time() - t0, 1), flush=True)
