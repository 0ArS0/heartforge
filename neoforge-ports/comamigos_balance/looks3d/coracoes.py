"""The hearts the Coração Caído takes (docs/CORACOES-TOMADOS.md): each one a small solid sculpture, after the icon it has in the bag.
One drawing, 32 voxels a side, serves the hand and the chest. Being solid, it can be cut in equal slices (2, 3 or 4 hearts in one chest):
the cut shows meat, and a seam of light runs where the slices meet.
usage: python coracoes.py <preview dir> [names]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol as cv  # noqa: E402
from covil_vol import DIRS, Vol  # noqa: E402

# from dark to bright. No pink: the race's look has none (the Kraken's icon and Gaia's flowers are pink; here they are violet and cream)
RAMPS = {
    'meat': '#240406 #3c070b #590c12 #7a141a #9c1f22 #ba302b #d44a38',
    'vein': '#220408 #3d0a12 #5c111c #7d1b28 #9c2a35 #b94646 #d2715f',
    'cape': '#0d0818 #171029 #22183c #30224f #403063 #54427a #6d5a94',
    'gold': '#3a2208 #5e3a0e #875716 #b17b22 #d6a336 #efc95c #fbe89a',
    'bone': '#4a4238 #6d6254 #928571 #b5a890 #d2c8b2 #e8e1d0 #f8f4ea',
    'coal': '#0c0c0e #161619 #212125 #2f2f34 #404046 #55555c #707078',
    'ash': '#1d1c20 #2f2e33 #45434a #5f5d65 #7b7981 #99979e #b8b6bb',
    'rock': '#110d12 #1d171e #2c242c #3e343d #524650 #6a5c66 #877884',
    'fire': '#a42a08 #cc420a #ec6410 #fb8a1c #ffb032 #ffd45c #fff2a8',
    'deep': '#0e0a26 #181138 #241a4e #322566 #42337e #564596 #7060ae',
    'arm': '#221040 #35195e #4b257c #643598 #7f4ab2 #9b66c8 #ba8cdc',
    'cup': '#4c3a78 #6a5498 #8a74b6 #a894cc #c4b4de #dcd0ec #f0e8f8',
    'brass': '#2c1a0a #4a2d10 #6d4418 #925f22 #b67e32 #d3a04c #ecc87c',
    'iron': '#1a1614 #2b2521 #3f3731 #574c44 #72655a #908275 #b0a294',
    'glass': '#0a4a8a #0e6cb8 #1a92dc #3cb8f2 #74d6fc #b4ecff #ecfcff',
    'leafd': '#0c2408 #14360c #1d4a11 #286018 #357720 #458f2a #59a838',
    'leaf': '#1a3e0a #285a0e #397614 #4c921c #63ae28 #80c83c #a4de60',
    'wood': '#251608 #3a240f #523618 #6c4a24 #876132 #a37a44 #be965c',
    'petal': '#8a7a58 #a99a76 #c8ba96 #e0d5b6 #f0e8d0 #f8f4e4 #fffdf4',
    'pit': '#050407 #08060b #0b090f #0f0c14 #13101a #181420 #1e1927',
    'eye': '#5a1a9a #7426c4 #9138e6 #ac58fa #c684ff #deb2ff #f6e6ff',
    'seam': '#2c1470 #3a19a0 #4a1fd0 #6232ea #7a45ff #a88aff #e4dcff',
}
MATS = [''] + list(RAMPS)
ID = {m: i for i, m in enumerate(MATS)}
SHINE = {ID[m] for m in ('fire', 'glass', 'eye', 'seam')}
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
TABLE = np.array([[(0, 0, 0)] * 7] + [[hx(c) for c in RAMPS[m].split()] for m in MATS[1:]])
cv.ID.clear()
cv.ID.update(ID)                                                         # Vol paints by these names while this module is in use
N = 32


def fresh(seed):
    return Vol(2, 2, 1, seed=seed)


def muscle(v, mat, fibre=1.0, k=1.0, pipes=None):
    """The lopsided shape of a real heart: two chambers above, the point down and to one side; its great vessels on top."""
    grain = lambda x, y, z: fibre * np.sin((x * 0.75 + y * 0.42 + 3 * v.noise(x, y, z, 6)) * 1.5)
    f = lambda x, y, z: (((x + 5.0) / 6.2) ** 2 + ((y - 18.2) / 6.2) ** 2 + (z / 5.6) ** 2 < k) | (((x - 5.2) / 5.8) ** 2 + ((y - 17.6) / 5.8) ** 2 + (z / 5.4) ** 2 < k) \
        | ((y > 1.6) & (y < 19) & (((x - 2.6 + 0.16 * y) / (1.2 + 0.62 * np.clip(y - 1, 0, 99) ** 0.93 + 1e-6).clip(0.1, 10.6)) ** 2 + (z / (1.4 + 0.42 * np.clip(y - 1, 0, 99) ** 0.92).clip(0.1, 6.4)) ** 2 < k))
    v.where((-14, 0, -9), (14, 27, 9), f, mat, grain)
    if pipes:
        a, r = pipes, (2.7, 2.2, 1.9)
        v.tube([(-1.6, 20, -0.5), (-2.4, 26, -0.8), (1.2, 29.4, -1.2), (5.4, 26.6, -2)], r[0], r[0] * 0.8, a, (-0.6, 1.4))
        v.tube([(2.0, 20, 1.6), (4.2, 24.6, 2.0), (9.4, 26.2, 0.8)], r[1], r[1] * 0.8, a, (-0.4, 1.6))
        v.tube([(-6.6, 21, -0.5), (-7.6, 25.6, -0.8), (-7.2, 29.2, -1)], r[2], r[2] * 0.85, a, (-0.4, 1.2))
        for p, q in (((5.6, 26.4, -2), 1.3), ((9.7, 26.3, 0.8), 1.1), ((-7.2, 29.6, -1), 1.0)):
            v.ball(p, q, 'pit', -2)                                      # open at the end
    return v


def paint(v, lo, hi, f, mat, lvl=0.0):
    """Repaint what is already there, never adding to the shape."""
    b = v._box(lo, hi)
    sl, g = b
    mk = f(*g) & (v.m[sl] > 0)
    v.put(sl, mk, mat, lvl(*g) if callable(lvl) else lvl)


def skull(v, p, r, tilt=0.0, eye='pit'):
    x0, y0, z0 = p
    v.ball((x0, y0 + 0.25 * r, z0), (r, r * 0.92, r * 0.8), 'bone', 1.2)
    v.ball((x0, y0 - 0.72 * r, z0 + 0.12 * r), (r * 0.64, r * 0.5, r * 0.62), 'bone', 0.3)
    front = z0 + r * 0.3
    for s in (1, -1):
        hole = lambda x, y, z: (np.abs(x - x0 - 2 * s) < 1.1) & (np.abs(y - y0) < 1.1)
        v.cut((x0 - r, y0 - r, z0 + 0.62 * r), (x0 + r, y0 + r, z0 + r + 1), hole)
        paint(v, (x0 - r, y0 - r, front - 1), (x0 + r, y0 + r, z0 + r + 1), hole, 'pit', -3)
        if eye != 'pit':
            v.ball((x0 + 0.42 * r * s, y0 + 0.06 * r, z0 + 0.62 * r), 0.75, eye)
    paint(v, (x0 - 1, y0 - r, front), (x0 + 1, y0, z0 + r + 1), lambda x, y, z: (np.abs(x - x0) < 0.6) & (np.abs(y - y0 + 2) < 0.6), 'pit', -3)
    paint(v, (x0 - r, y0 - 1.5 * r, front), (x0 + r, y0 - 0.5 * r, z0 + r + 1), lambda x, y, z: (np.abs((x - x0) % 2 - 1) < 0.6) & (y < y0 - 3) & (y > y0 - 4.4), 'pit', -3)


# ------------------------------------------------------------------------------------------------ the first six
def vampire_baron():
    v = muscle(fresh(11), 'meat', 0.9, pipes='meat')
    for s in (1, -1):                                                    # the collar of his cape, trimmed with gold
        v.sheet([(3.0 * s, 9.0, 6.0), (8 * s, 12.6, 6.4), (13.4 * s, 20.6, 2.6)], [(3.4 * s, 4.4, 3.4), (8.8 * s, 3.8, 1.4), (13.0 * s, 8.6, -2.0)], 1.8, 'cape', 0.4, over=True)
        v.tube([(3.0 * s, 9.0, 6.4), (8 * s, 12.8, 6.8), (13.6 * s, 21.0, 2.8)], 1.05, 0.9, 'gold', (0.4, 1.6))
        v.ball((4.0 * s, 16.4, 5.0), (2.4, 1.25, 1.6), 'pit', -3)        # eyes under a heavy brow
        v.ball((4.0 * s, 16.2, 5.8), (1.5, 0.8, 1.2), 'eye', 1.0)
        v.tube([(1.0 * s, 17.4, 6.2), (4.2 * s, 18.8, 6.0), (7.4 * s, 19.6, 3.8)], 1.15, 0.7, 'meat', (0.6, 1.8))
    v.ball((0, 11.0, 5.4), (5.2, 2.9, 2.4), 'pit', -3)                   # the mouth, two fangs above and two teeth below
    for s in (1, -1):
        v.where((2 * s - 1 if s > 0 else -4, 8, 6), (4 if s > 0 else -1, 14, 9), lambda x, y, z: (np.abs(x - 3 * s) < 1) & (y > 8.6) & (y < 13.6) & ((y > 10.6) | (np.abs(x - 3.5 * s) < 0.6)) & (z < 8), 'bone', lambda x, y, z: (y - 11) * 0.5)
        v.where((-2, 8, 6), (2, 11, 8), lambda x, y, z: (np.abs(x - 1.5 * s) < 0.6) & (y > 8.4) & (y < 10) & (z < 7), 'bone', 0)
    for x, y0, y1 in ((1.4, 5.6, 0.6), (3.4, 6.4, 2.6)):                 # blood
        v.tube([(x, y0, 3.8), (x, y1, 2.6)], 0.8, 0.95, 'meat', (1.8, 2.8))
    return v


def wither():
    v = muscle(fresh(12), 'coal', 1.2, pipes='ash')
    for s, y, z in ((1, 22, 3), (-1, 14, 5.4), (1, 6.4, 3.4)):           # ribs of soot that hold it together
        paint(v, (-14, y - 4, -9), (14, y + 5, 9), lambda q, w, e: np.abs(w - y - 0.24 * q * s) < 0.9, 'ash', -0.6)
    skull(v, (-4.5, 18.5, 4.6), 4.4)
    skull(v, (5.5, 15.5, 4.4), 4.2)
    skull(v, (0.5, 7.5, 3.6), 4.2)
    return v


def ignis():
    v = fresh(13)
    muscle(v, 'fire', 0.4)
    cells = v.rng.uniform((-13, 0, -9), (13, 28, 9), (38, 3))            # plates of basalt, fire in the joints

    def plates(x, y, z):
        d = np.sort(np.stack([np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2) for a, b, c in cells]), 0)
        return d[1] - d[0] > 0.7
    paint(v, (-14, 0, -9), (14, 28, 9), lambda x, y, z: plates(x, y, z) & ~((np.abs(x + 0.2) < 1.4 + 0.08 * y) & (z > 2) & ((y < 11) | (y > 16.6))), 'rock',
          lambda x, y, z: (v.noise(x, y, z, 3) - 0.4) * 3)
    for pts, r in ([(0, 20, 1), (-0.6, 25, 1.2), (1.4, 31, 0)], 3.0), ([(-4.4, 21, 0), (-6.6, 25, 0), (-5.4, 29, -0.6)], 2.4), ([(4.4, 21, 0), (6.8, 25.4, 0), (9.6, 30, -0.6)], 2.5), \
            ([(-8.6, 18, 0), (-11.4, 21, 0), (-11.6, 25, 0)], 1.8), ([(8.8, 17.6, 0), (11.8, 20, 0), (12.8, 24.4, 0)], 1.8):
        v.tube(pts, r, 0.4, 'fire', (-1.6, 2.6), rpow=0.8)
    for s in (1, -1):
        v.tube([(0.8 * s, 14.6, 6.4), (5 * s, 17, 6.0), (9.8 * s, 20.4, 2.4)], 1.7, 1.0, 'rock', (0.8, 2.2))
        v.ball((4.6 * s, 13.8, 5.4), (2.4, 1.3, 1.6), 'pit', -3)
        v.ball((4.6 * s, 13.6, 6.2), (1.6, 0.8, 1.2), 'fire', 2.6)
        v.tube([(8.6 * s, 11, 2), (6 * s, 6, 3), (3.6 * s, 2.6, 2)], 1.4, 0.7, 'rock', (0.4, 1.4))
    return v


def kraken():
    v = muscle(fresh(14), 'deep', 1.0)

    def arm(pts, r0, r1=0.7, turn=1):
        v.tube(pts, r0, r1, 'arm', (-0.6, 1.4))
        C, T = cv.spline(pts, 2.1)
        for c, t in list(zip(C, T))[1:-2]:                               # suckers, on the side turned to the front
            r = r1 + (r0 - r1) * (1 - t)
            v.ball((c[0] + 0.45 * r * turn, c[1], c[2] + r * 0.82), 0.72, 'cup', -0.4)
    arm([(-2.4, 20, 0), (-3.2, 26, 0), (-7.0, 29.4, 0), (-10.2, 27, 0.6), (-8.6, 24.6, 1)], 2.5)
    arm([(1.6, 20, 1), (2.4, 26, 1), (5.6, 30, 0.4), (7.6, 27.6, 0.4)], 2.3)
    arm([(6, 19, 0), (10, 23, 0), (13.4, 22, 0.6), (12.6, 18.6, 1.4)], 2.1)
    arm([(-7, 18, 0), (-11.6, 20.4, 0.6), (-13.8, 16.6, 1), (-11.6, 14, 1.4)], 2.1)
    arm([(8, 17.4, 4.0), (1.6, 17.6, 6.6), (-4.4, 13.4, 6.4), (-9.0, 8.4, 3.6), (-9.6, 2.6, 1.8), (-6.8, 1.6, 2.2)], 2.6, turn=-1)
    arm([(9.4, 13, 2.6), (3.6, 12.4, 6.2), (0.8, 7.4, 5.4), (3.4, 2.8, 3.4), (7.4, 2.4, 2), (8.8, 5.2, 1.8)], 2.3)
    return v


def gear(v, p, r, teeth, d=2.0, mat='brass', turn=0.0):
    x0, y0, z0 = p

    def f(x, y, z):
        q, a = np.hypot(x - x0, y - y0), np.arctan2(y - y0, x - x0) + turn
        return (np.abs(z - z0) < d / 2) & (q > 0.32 * r) & (q < r * (1.0 + 0.24 * (np.cos(a * teeth) > 0.1)))
    paint(v, (x0 - 1.6 * r, y0 - 1.6 * r, 0), (x0 + 1.6 * r, y0 + 1.6 * r, z0 + 1), lambda x, y, z: np.hypot(x - x0, y - y0) < 1.42 * r, 'pit', 0)
    v.where((x0 - 1.3 * r, y0 - 1.3 * r, z0 - d), (x0 + 1.3 * r, y0 + 1.3 * r, z0 + d), f, mat, lambda x, y, z: 0.9 - 3.2 * (np.abs(np.hypot(x - x0, y - y0) / r - 0.62) < 0.13) + 0.8 * ((x0 - x) + (y - y0)) / r)
    v.ball((x0, y0, z0 + 0.3), 0.30 * r, 'iron', 1.5)


def cogwork():
    v = muscle(fresh(15), 'iron', 0.0)
    for lo, hi in (((-12, 1, -8), (-1, 9, 8)), ((1, 1, -8), (12, 12, 8)), ((-13, 17, -8), (-2, 26, 8)), ((2, 18, -8), (13, 26, 8))):   # plates, seams and rivets
        paint(v, lo, hi, lambda x, y, z: (x > lo[0] + 0.6) & (x < hi[0] - 0.6) & (y > lo[1] + 0.6) & (y < hi[1] - 0.6), 'brass',
              lambda x, y, z: -1.9 + (v.noise(x, y, z, 4) - 0.5) * 2 + 2.4 * (((x - lo[0]).astype(int) % 4 == 1) & ((y - lo[1]).astype(int) % 4 == 1)))
    v.tube([(-2, 20, 0), (-2.6, 25.4, 0), (-5.8, 28.4, 0), (-8.4, 27.8, 0)], 2.2, 2.2, 'iron', (0.6, 1.4), rings=5, depth=1.6)
    v.tube([(3, 20, 0), (3.4, 26, 0), (4.0, 30.4, 0)], 2.4, 2.4, 'brass', (0.4, 1.4), rings=4, depth=1.6)
    v.tube([(6.4, 19, 1), (8.6, 23.2, 1), (12.4, 23.8, 0)], 2.1, 2.3, 'brass', (0.4, 1.8), rings=4, depth=1.6)
    for p, r in (((-9.0, 27.8, 0), 1.2), ((4.0, 31, 0), 1.3), ((13, 23.8, 0), 1.2)):
        v.ball(p, r, 'pit', -3)
    gear(v, (-6.0, 18.4, 5.6), 5.0, 9)
    gear(v, (-3.4, 8.2, 5.0), 4.0, 8, turn=0.3)
    gear(v, (9.6, 8.6, 1.4), 3.2, 7)
    v.ball((5.2, 15.0, 4.6), (4.7, 4.7, 2.6), 'brass', 1.0)              # the lamp that keeps the time
    v.ball((5.2, 15.0, 6.2), (3.4, 3.4, 1.4), 'pit', -3)
    v.ball((5.2, 15.0, 6.4), (2.9, 2.9, 2.0), 'glass', 0.6)
    v.ball((4.3, 16.2, 8.0), 0.9, 'glass', 3)
    return v


def gaia():
    v = muscle(fresh(16), 'leafd', 0.6)
    r = v.rng
    f = lambda p: v.m[tuple(np.clip(np.floor((np.array(p) - v.o) / v.s).astype(int), 0, N - 1))] > 0
    for _ in range(105):                                                 # leaves laid over one another, tips down
        a, y = r.uniform(0, 2 * math.pi), r.uniform(4, 24)
        d = np.array((math.cos(a), 0, math.sin(a) * 0.8))
        q = 16.0
        while q > 0 and not f((d[0] * q, y, d[2] * q)):
            q -= 0.5
        if q <= 1:
            continue
        p, side = d * q + (0, y, 0), np.array((-d[2], 0, d[0]))
        L, w = r.uniform(3.2, 4.6), r.uniform(1.2, 1.7)
        v.fin(p + side * w + d * 0.4, p - side * w + d * 0.4, p + d * 1.2 - (0, L, 0) + side * r.uniform(-1, 1), 1.0, 'leaf' if r.random() < 0.6 else 'leafd', (r.uniform(-1.2, 1.4), 1.8))
    v.tube([(-1, 20, 0), (-1.8, 26, 0), (-5.6, 29.6, 0)], 2.0, 0.9, 'wood', (-0.4, 1.2))
    v.tube([(2, 20, 1), (3.4, 25.4, 1), (7.4, 28.8, 0)], 2.2, 1.0, 'wood', (-0.4, 1.2))
    for x, y, s in ((-6.4, 29.4, 1), (-4.0, 28.0, -1), (8.0, 28.8, 1), (5.4, 27.4, -1), (9.4, 26.6, 1)):
        v.fin((x - 1.6, y, 0.8), (x + 1.6, y, 0.8), (x + 2.6 * s, y - 4.6, 2.2), 1.2, 'leaf', (0.4, 2.2))
    v.tube([(-9.6, 21, 2.4), (-7.0, 14, 6.0), (-5.4, 8, 5.2), (-0.8, 6.6, 5.8), (4, 11.6, 6.8), (9.4, 14.6, 3)], 1.05, 0.7, 'wood', (0.4, 1.4))
    v.tube([(-0.6, 6.6, 5.8), (1.0, 2.8, 3.4)], 0.9, 0.6, 'wood', (0.4, 1.0))
    for x, y, z in ((-7.6, 20.6, 5.0), (5.6, 17.6, 6.4), (3.6, 5.4, 4.8)):
        for k in range(5):
            a = 2 * math.pi * k / 5 + 0.3
            v.ball((x + 1.9 * math.cos(a), y + 1.9 * math.sin(a), z), (1.45, 1.45, 0.9), 'petal', 1.2 - 0.9 * (math.sin(a) < 0))
        v.ball((x, y, z + 0.7), 1.0, 'gold', 1.8)
    return v


HEARTS = {'vampire_baron': vampire_baron, 'wither': wither, 'ignis': ignis, 'kraken': kraken, 'cogwork': cogwork, 'gaia': gaia}


# ------------------------------------------------------------------------------------------------ out
def colours(v):
    """(shape, colour 0-6 of its ramp) of every voxel: light, hollows and the painter's hand together."""
    s = v.shade()
    lv = np.clip(np.round((s - 0.42) * 8.2), 0, 6).astype(int)
    hot = np.isin(v.m, list(SHINE))
    lv[hot] = np.clip(np.round(2.6 + 1.1 * v.l[hot]), 0, 6).astype(int)
    return v.m.astype(int), lv


def sector(k, n):
    """Which voxels belong to slice k of n, seen from the front, clockwise from the top; one voxel of seam between them."""
    q = np.arange(N) + 0.5
    x, y = np.meshgrid(q - N / 2, q - 15.0, indexing='ij')
    if n == 1:
        return np.ones((N, N, N), bool), np.zeros((N, N, N), bool)
    a0 = {2: 0.0, 3: math.pi / 2 - 2 * math.pi / 3, 4: 0.0}[n]
    ang = (math.pi / 2 - np.arctan2(y, x) - a0) % (2 * math.pi)
    who = np.minimum((ang / (2 * math.pi / n)).astype(int), n - 1)
    if n == 2:
        who = (x < 0).astype(int)
    mine = who == k
    edge = np.zeros_like(mine)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o = np.roll(np.roll(mine, dx, 0), dy, 1)
        edge |= mine & ~o
    edge[0] = edge[-1] = edge[:, 0] = edge[:, -1] = False
    return np.repeat(mine[:, :, None], N, 2), np.repeat(edge[:, :, None], N, 2)


def slices(names):
    """The hearts of one chest: [(materials, levels)], each only in its own slice. What touches the cut burns with the seam's light."""
    out = []
    for k, n in enumerate(names):
        m, lv = (a.copy() for a in colours(HEARTS[n]()))
        mine, edge = sector(k, len(names))
        m[~mine] = 0
        s = edge & (m > 0)
        deep = np.arange(N)[None, None, :]
        m[s], lv[s] = ID['seam'], np.broadcast_to(np.where(deep > 17, 4, 1), m.shape)[s]
        out.append((m, lv))
    return out


def quads(m, lv):
    """Merged faces that can be seen: [(corner, corner, direction, colour index)] in voxels."""
    code = np.where(m > 0, m * 7 + lv + 1, 0)
    pad = np.pad(m > 0, 1)
    air = np.zeros(pad.shape, bool)
    air[0] = air[-1] = air[:, 0] = air[:, -1] = air[:, :, 0] = air[:, :, -1] = True
    n = 0
    while n != (n := int(air.sum())):
        for ax in range(3):
            for d in (1, -1):
                air |= np.roll(air, d, ax) & ~pad
    out = []
    for d, D in enumerate(DIRS):
        nb = air[1 + D[0]:N + 1 + D[0], 1 + D[1]:N + 1 + D[1], 1 + D[2]:N + 1 + D[2]]
        vis, ax = np.where((m > 0) & nb, code, 0), d // 2
        for p in range(N):
            pl = np.take(vis, p, axis=ax).copy()
            if not pl.any():
                continue
            for i, j in np.argwhere(pl):
                c = pl[i, j]
                if not c:
                    continue
                w = 1
                while j + w < N and pl[i, j + w] == c:
                    w += 1
                h = 1
                while i + h < N and (pl[i + h, j:j + w] == c).all():
                    h += 1
                pl[i:i + h, j:j + w] = 0
                a, b = [i, j], [i + h, j + w]
                a.insert(ax, p + (d % 2 == 0))
                b.insert(ax, p + (d % 2 == 0))
                out.append((tuple(int(q) for q in a), tuple(int(q) for q in b), d, int(c) - 1))
    return out


def corners(a, b, d):
    ax = d // 2
    u, w = [q for q in range(3) if q != ax]
    p = [list(a) for _ in range(4)]
    p[1][u], p[2][u], p[2][w], p[3][w] = b[u], b[u], b[w], b[w]
    return [tuple(q) for q in p]


def look_at(sets, yaw=20, pitch=8, W=420, H=440, zoom=12.0, bg=(38, 38, 46)):
    """Picture of one or more (m, lv), every voxel face painted flat: what the game will draw, before its light."""
    from PIL import Image
    zb, im = np.full(W * H, -1e9), np.tile(np.array(bg, float), (W * H, 1))
    ya, pi = math.radians(yaw), math.radians(pitch)
    k = int(zoom * 1.35) + 1
    sub = (np.arange(k) + 0.5) / k
    for m, lv in sets:
        pad = np.pad(m, 1)
        for d, D in enumerate(DIRS):
            n = (D[0] * math.cos(ya) - D[2] * math.sin(ya), D[1], D[0] * math.sin(ya) + D[2] * math.cos(ya))
            if n[1] * math.sin(pi) + n[2] * math.cos(pi) <= 0:
                continue
            c = np.argwhere((m > 0) & (pad[1 + D[0]:N + 1 + D[0], 1 + D[1]:N + 1 + D[1], 1 + D[2]:N + 1 + D[2]] == 0))
            if not len(c):
                continue
            t = tuple(c.T)
            f = np.where(np.isin(m[t], list(SHINE)), 1.0, (0.86, 0.78, 1.0, 0.62, 0.96, 0.7)[d])
            col = TABLE[m[t], lv[t]] * f[:, None]
            ax = d // 2
            u, w = [q for q in range(3) if q != ax]
            for su in sub:
                for sw in sub:
                    p = c.astype(float)
                    p[:, u] += su
                    p[:, w] += sw
                    p[:, ax] += d % 2 == 0
                    x, y, z = (p - (16, 15.5, 16)).T
                    X, Z = x * math.cos(ya) - z * math.sin(ya), x * math.sin(ya) + z * math.cos(ya)
                    Y, dep = y * math.cos(pi) - Z * math.sin(pi), Z * math.cos(pi) + y * math.sin(pi)
                    i, j = (W / 2 + X * zoom).astype(int), (H / 2 - Y * zoom).astype(int)
                    ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
                    key, q, cc = (j * W + i)[ok], dep[ok], col[ok]
                    o = np.argsort(q, kind='stable')
                    key, q, cc = key[o], q[o], cc[o]
                    s = q > zb[key]
                    zb[key[s]], im[key[s]] = q[s], cc[s]
    return Image.fromarray(np.clip(im, 0, 255).reshape(H, W, 3).astype('uint8'))


if __name__ == '__main__':
    from PIL import Image
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(HEARTS)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/resources/assets/comamigos_balance/textures/item')
    im = Image.new('RGB', (420 * len(names), 440 * 2 + 200), (38, 38, 46))
    for i, n in enumerate(names):
        c = colours(HEARTS[n]())
        ic = Image.open(os.path.join(here, n + '_heart.png')).convert('RGBA').resize((192, 192), 0)
        im.paste(ic, (420 * i + 114, 4), ic)
        im.paste(look_at([c], -22), (420 * i, 200))
        im.paste(look_at([c], 150), (420 * i, 640))
        print(n, 'faces', len(quads(*c)))
    im.save(os.path.join(out, 'coracoes.png'))
