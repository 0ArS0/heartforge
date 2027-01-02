"""The hearts the Coração Caído takes (docs/CORACOES-TOMADOS.md): each one a small solid sculpture, after the icon it has in the bag.
One drawing serves the hand and the chest. Being solid, 2, 3 or 4 of them can share one chest: each keeps
its side and they grow into one another where they meet.
usage: python coracoes.py <preview dir> [names]"""
import os
import sys

from coracao_base import *  # noqa: F401,F403
from coracao_base import _blur, _skin, cv, math, np

sin, cos, pi, hyp = np.sin, np.cos, math.pi, np.hypot


def vampire_baron():
    v = muscle(fresh(11), 'meat', 0.9, pipes='meat')
    for s in (1, -1):                                                    # the collar of his cape, lined and trimmed with gold
        folds(v, [(3.0 * s, 9.0, 6.0), (8 * s, 12.6, 6.4), (13.6 * s, 20.8, 2.6)], [(3.4 * s, 4.0, 3.2), (8.8 * s, 3.2, 1.2), (13.2 * s, 8.0, -2.2)], 1.5, 'cape', 0.2, 6, 1.1)
        halo(v, lambda: cord(v, [(2.6 * s, 8.6, 6.8), (8 * s, 12.8, 7.0), (13.8 * s, 21.4, 2.8)], (0.95, 0.75), 'gold', lambda t, x, y, z: 0.5 + 1.2 * sin(t * 90)))
        cord(v, [(3.4 * s, 4.0, 3.4), (8.8 * s, 3.2, 1.6), (13.2 * s, 8.0, -1.8)], (0.55, 0.5), 'gold', 0.4)
        v.ball((13.6 * s, 21.8, 2.6), 1.15, 'gold', 1.8)
        cord(v, [(5.4 * s, 20.4, 3.6), (8.6 * s, 23.4, 2.4), (10.6 * s, 27.6, 0.4)], (1.9, 0.4), 'meat', lambda t, x, y, z: -0.6 + 2.0 * t - 1.6 * (z > 0.5))     # ears of a bat
        v.ball((4.1 * s, 15.9, 5.2), (2.5, 1.35, 1.6), 'pit', -2)
        v.ball((4.1 * s, 15.7, 5.9), (1.6, 0.75, 1.2), 'eye', 1.0)
        v.ball((4.1 * s, 15.7, 6.9), (0.45, 0.7, 0.6), 'pit', -2)
        halo(v, lambda: cord(v, [(0.9 * s, 16.4, 6.8), (4.0 * s, 17.9, 6.9), (7.8 * s, 20.0, 4.0)], (0.95, 0.6), 'meat', lambda t, x, y, z: 1.0 + 1.2 * (y > 0.3)))
        cord(v, [(2.2 * s, 14.2, 6.9), (5.0 * s, 13.4, 6.4), (6.8 * s, 11.2, 5.2)], (0.6, 0.35), 'meat', 1.2)
    v.ball((0, 14.0, 7.0), (1.5, 1.3, 1.2), 'meat', 1.0)                 # nose turned up, two slits
    for s in (1, -1):
        cord(v, [(0.6 * s, 14.4, 8.0), (0.9 * s, 13.4, 7.8)], (0.32, 0.3), 'pit', -2)
        cord(v, [(0.4 * s, 15.2, 7.2), (1.4 * s, 16.6, 6.9)], (0.5, 0.4), 'meat', 1.4)
    v.ball((0, 10.6, 4.9), (5.0, 2.5, 2.2), 'pit', -2)
    halo(v, lambda: cord(v, [(-5.2, 11.4, 5.6), (-3, 12.9, 7.2), (0, 12.5, 7.8), (3, 12.9, 7.2), (5.2, 11.4, 5.6)], (0.75, 0.75), 'meat', lambda t, x, y, z: 0.6 + 1.0 * y))
    cord(v, [(-4.8, 10.6, 5.8), (-2.4, 8.4, 7.0), (0, 8.0, 7.2), (2.4, 8.4, 7.0), (4.8, 10.6, 5.8)], (0.7, 0.7), 'meat', lambda t, x, y, z: 0.4 + 1.0 * y)
    cord(v, [(0, 9.0, 5.6), (0.2, 9.4, 7.2)], (1.4, 0.8), 'vein', 1.4)    # tongue
    for x in np.arange(-4, 4.1, 1.0):
        k = 3.6 if abs(x) == 3 else 1.1
        cord(v, [(x, 12.4, 7.6 - 0.09 * x * x), (x * 0.98, 12.4 - k, 8.2 - 0.09 * x * x)], (0.95 if k > 2 else 0.42, 0.3), 'bone', lambda t, a, b, c: 0.6 + 1.6 * (a < 0))
        if abs(x) < 3:
            cord(v, [(x + 0.5, 8.4, 7.0 - 0.09 * x * x), (x + 0.5, 9.4, 7.1 - 0.09 * x * x)], (0.4, 0.28), 'bone', 0.6)
    for x, y, L, r in ((3.2, 8.2, 5.4, 0.55), (1.0, 7.6, 6.6, 0.75), (-2.8, 8.2, 3.6, 0.45)):
        drip(v, x, y, L, r, 'gash', 0.4)
    ring(v, (0, 4.4, 3.6), (0, 0, 1), 1.0, 0.45, 'gold', 1.4)
    v.ball((0, 4.4, 3.8), (0.8, 0.8, 0.9), 'eye', 1.4)
    return v


def wither():
    v = muscle(fresh(12), 'coal', 1.2, pipes='ash', veins='ash')
    for k, (y, s) in enumerate(((23, 1), (19.6, -1), (12.6, 1), (9.0, -1), (4.6, 1))):     # sinews of soot that hold it together
        for back in (False, True):
            halo(v, lambda: cling(v, [(-9 + 0.4 * abs(y - 16), y - 1.6 * s), (-3, y - 0.4 * s), (3, y + 0.8 * s), (9 - 0.4 * abs(y - 16), y + 1.8 * s)], 0.8, 0.6, 'ash', (-1.2, 0.2), back))
    for x, y, h, l in ((-10.6, 20, 9, 1), (11, 21, 8, -1), (-6.4, 8, 6, -1), (6.4, 6.6, 6.6, 1)):      # breath of the three heads
        flame(v, x, y, h, 'smoke', 1.05, l, 0.6, lvl=-1.6)
    halo(v, lambda: skull(v, (-4.8, 18.4, 4.4), 4.4, crack=-1), 1.6)
    halo(v, lambda: skull(v, (5.4, 15.6, 4.4), 4.1), 1.6)
    halo(v, lambda: skull(v, (0.2, 7.6, 3.6), 4.2), 1.6)
    return v


def ignis():
    v = muscle(fresh(13), 'rock', 0.0)
    shards(v, 'rock', 46, 2.6, 0.42, 'fire', 0.2, seam=0.6)
    for x, y, h, l, r, z in ((-0.4, 19.6, 11.6, 1, 3.0, 1), (-5.4, 21, 8.6, -1, 2.1, 0), (5.6, 21, 9.4, 1, 2.2, 0), (-9.4, 18.6, 8, -1, 1.5, 0), (9.6, 18, 8, 1, 1.5, 0), (-8.6, 12.0, 6, -1, 1.2, 0), (8.6, 11.6, 6, 1, 1.2, 0)):
        flame(v, x, y, h, 'fire', r, l, z, 3)
    for s in (1, -1):
        halo(v, lambda: cord(v, [(1.0 * s, 14.8, 7.0), (4.6 * s, 17.2, 6.8), (10.4 * s, 21.6, 2.2)], lambda t: 1.55 - 0.9 * t, 'rock', lambda t, x, y, z: 0.6 + 1.6 * (y > 0.3) - 1.4 * (np.abs(sin(t * 16)) < 0.18)))   # brow
        v.ball((4.5 * s, 13.8, 5.3), (2.7, 1.5, 1.6), 'pit', -2)
        v.ball((4.5 * s, 13.5, 6.0), (1.9, 0.8, 1.2), 'fire', 1.6)
        v.ball((4.5 * s, 13.5, 7.0), (0.9, 0.5, 0.6), 'fire', 3)
        for y in (10.6, 8.2, 5.8):                                       # the jaw, plate over plate
            halo(v, lambda: cling(v, [(8.6 * s - 0.35 * s * (11 - y), y + 1.6), (5.8 * s - 0.35 * s * (11 - y), y), (3.4 * s - 0.2 * s * (11 - y), y - 1.6)], 1.0, 0.5, 'rock', (0.0, 1.8)))
        crystal(v, (8.6 * s, 17, 3.6), (1.0 * s, 0.7, 0.35), 5.0, 1.5, 'rock', 0.4)
    gash = lambda x, y, z: (np.abs(x + 0.2) < 1.5 + 0.10 * (y - 2) + 0.4 * sin(y * 2.2)) & (z > 1) & (y < 11.6) & (y > 1)
    v.m[_skin(v) & gash(*grid(v))] = 0
    paint(v, *ALL, gash, 'fire', lambda x, y, z: 2.6 - 1.7 * np.abs(x + 0.2) + 0.8 * sin(y * 2 + x * 3))
    paint(v, *ALL, lambda x, y, z: (np.abs(x) < 1.0) & (z > 3) & (y > 15.4) & (y < 21), 'fire', lambda x, y, z: 2.6 - 2 * np.abs(x))
    return v


def kraken():
    v = muscle(fresh(14), 'deep', 1.0, veins='arm')
    for pts, r0, r1, t in (
            ([(-1.8, 20, -2), (-3.0, 26, -2), (-6.6, 30, -1.6), (-10.4, 28.4, -1), (-10.0, 25.4, -0.4), (-7.8, 25.8, 0)], 2.2, 0.5, 1), ([(1.6, 20, -1), (2.2, 26, -1), (5.4, 30.4, -1), (8.4, 28.6, -0.6), (7.0, 26.2, 0)], 2.1, 0.5, 1),
            ([(6, 19, 0), (10, 23.4, 0), (13.8, 22.4, 0.6), (13.4, 18.4, 1.4), (11.4, 18.6, 1.8)], 1.9, 0.5, 1), ([(-7, 18, 0), (-11.6, 21.4, 0.6), (-14.4, 17.6, 1), (-12.4, 14.6, 1.6), (-10.8, 16.2, 2)], 1.9, 0.5, 1),
            ([(-7, 11, 1), (-11.4, 10.4, 1.4), (-13.8, 6.4, 1.6), (-11.4, 3.6, 1.8), (-9.6, 5.2, 2)], 1.6, 0.45, -1), ([(7, 10, 1), (11.6, 11.4, 1.4), (14.4, 8.0, 1.8), (13.2, 4.6, 2), (11.4, 5.6, 2.2)], 1.6, 0.45, 1),
            ([(3, 6, 1), (6.4, 3.6, 2), (10, 2.6, 2.6), (11.0, 0.9, 2.6)], 1.3, 0.45, 1),
            ([(-3.4, 21, 3), (-1.4, 18.6, 6.2), (3.6, 18.8, 6.8), (8.0, 15.6, 5.4), (9.6, 11.8, 4.2)], 1.8, 0.5, 1),
            ([(8.8, 17.0, 3.8), (2.6, 16.0, 7.0), (-3.6, 13.0, 7.0), (-7.4, 8.6, 4.8), (-7.8, 3.6, 3.4), (-5.2, 1.4, 3.4), (-3.8, 3.2, 3.8)], 2.5, 0.6, -1),
            ([(9.2, 12.4, 3.0), (4.0, 12.0, 6.6), (1.0, 7.6, 6.0), (2.8, 3.0, 4.4), (6.2, 2.4, 3.8), (6.8, 5.0, 4.0)], 2.1, 0.5, 1)):
        arm(v, pts, r0, r1, 'arm', 'cup', t)
    eye(v, (-5.6, 18.4, 5.0), 1.9, 'eye', lid='deep')
    return v


def cogwork():
    v = muscle(fresh(15), 'iron', 0.0)
    for lo, hi in (((-12, 1, -9), (-1, 9, 9)), ((1, 1, -9), (12, 12, 9)), ((-13, 17, -9), (-2, 26, 9)), ((2, 18, -9), (13, 26, 9)), ((-12, 9.4, -9), (0, 16.6, 0))):   # riveted plates
        paint(v, lo, hi, lambda x, y, z: (x > lo[0] + 0.6) & (x < hi[0] - 0.6) & (y > lo[1] + 0.6) & (y < hi[1] - 0.6), 'brass', lambda x, y, z: -1.4 + (v.noise(x, y, z, 4) - 0.5) * 2.4)
    relief(v, lambda x, y, z: (np.abs(y - 9.2) < 0.35) | (np.abs(y - 17) < 0.35) | (np.abs(x - 0.4) < 0.35), 1, None, 1.2)
    for x, y in ((-6.4, 2.8), (-8, 13.4), (-10, 21.4), (2.6, 3.0), (4.4, 6), (6.4, 10.4), (10, 16.8), (8.6, 20.6), (3.4, 20.8), (0.0, 12), (-0.6, 22)):
        bolt(v, x, y, 'gold')
    P = [((-2, 20, 0), (-2.6, 25.4, 0), (-5.4, 28.4, 0), (-8.8, 28.2, 0)), ((3, 20, 0), (3.4, 26, 0), (3.8, 30.6, 0)), ((6.4, 19, 1), (8.4, 23.4, 1), (12.6, 24.2, 0))]
    for p, r, m in zip(P, (1.9, 2.1, 1.9), ('iron', 'brass', 'brass')):
        halo(v, lambda: pipe(v, p, r, r, m, (-0.4, 0.8)))
        for f in (0.35, 0.72):                                           # flanges
            C, T = cv.spline(p, 0.3)
            j = int(np.searchsorted(T, f))
            ring(v, C[j], C[j + 2] - C[j - 2], r + 0.2, 0.55, 'gold' if m == 'brass' else 'brass', 1.0)
    cord(v, [(-1.4, 21.4, 3.6), (0.4, 25, 3.0), (4.6, 24.6, 3.4), (5.4, 20.6, 4.6)], (0.6, 0.6), 'bronze', lambda t, x, y, z: 0.8 * sin(t * 60))
    C = [(9.6 + 1.1 * cos(k * 0.8), 17.4 - 0.22 * k, 3.4 + 1.1 * sin(k * 0.8)) for k in range(36)]     # a spring
    halo(v, lambda: cord(v, C, (0.42, 0.42), 'silver', -1.4))
    gear(v, (-6.2, 18.2, 5.8), 4.7, 11, spokes=6)
    gear(v, (-3.6, 8.4, 5.4), 3.7, 9, turn=0.3)
    gear(v, (7.4, 7.6, 3.6), 3.0, 8, 1.6, 'bronze', spokes=4)
    gear(v, (-10.4, 11.2, 2.6), 2.4, 8, 1.4, 'iron', spokes=4)
    halo(v, lambda: v.ball((4.6, 14.4, 4.8), (4.7, 4.7, 2.6), 'brass', 0.0))                          # the lamp that keeps the time
    ring(v, (4.6, 14.4, 6.8), (0, 0, 1), 3.7, 0.7, 'gold', 0.8)
    for k in range(8):
        a = k * pi / 4 + 0.2
        v.ball((4.6 + 3.9 * cos(a), 14.4 + 3.9 * sin(a), 7.4), 0.5, 'iron', -1.0)
    v.ball((4.6, 14.4, 6.0), (3.0, 3.0, 2.2), 'glass', 0.0)
    B = ((0, 10, 5), (9, 19, 10))
    paint(v, *B, lambda x, y, z: hyp(x - 4.6, y - 14.4) < 2.8, 'glass', lambda x, y, z: 1.2 - 0.7 * hyp(x - 4.6, y - 14.4) + 1.2 * (np.abs(hyp(x - 4.6, y - 14.4) - 2.0) < 0.3) + 1.0 * (y - 14.4 - (x - 4.6) > 1.6))
    paint(v, *B, way([(4.6, 14.4), (4.6, 16.6)], 0.3), 'iron', -2)
    paint(v, *B, way([(4.6, 14.4), (6.2, 13.4)], 0.3), 'iron', -2)
    v.ball((3.4, 15.8, 7.9), 0.62, 'glass', 4)
    return v


def flower(v, p, r, petal, heart='gold', n=6, d=(0, 0, 1), lvl=0.8):
    d = unit(d)
    e = unit(np.cross(d, (0.1, 1, 0.2)))
    w = np.cross(d, e)
    p = np.array(p, float)
    for ringk, (k, rr, up) in enumerate(((n, r, 0.25), (n, r * 0.68, 0.6))):
        for i in range(k):
            a = 2 * pi * (i + 0.5 * ringk) / k
            o, s = e * cos(a) + w * sin(a), w * cos(a) - e * sin(a)
            halo(v, lambda: leaf(v, p + o * 0.3, p + o * rr + d * rr * up, s, rr * 0.42, petal, lvl - 0.5 * ringk, 0.3, 0.42, 3.4, lambda t: np.sin(pi * np.clip(t, 0, 1) ** 1.2) ** 0.55), 0.8)
    v.ball(p + d * 0.8, r * 0.26, heart, 1.0)
    for i in range(5):
        a = 2 * pi * i / 5
        v.ball(p + d * 1.3 + (e * cos(a) + w * sin(a)) * r * 0.24, 0.42, heart, 2.4)


def foliage(v, n, mats, L=(3.0, 5.0), y=(3, 25), where=None):
    r = v.rng
    for h in np.sort(r.uniform(*y, n)):
        d, p = surface(v, r.uniform(0, 2 * pi), h)
        if p is None or where and not where(*p):
            continue
        side, l = np.array((-d[2], 0, d[0])), r.uniform(*L)
        t = p + d * 1.4 - (0, l, 0) + side * r.uniform(-1.6, 1.6)
        halo(v, lambda: leaf(v, p + d * 0.3, t, side, r.uniform(1.0, 1.6), mats[int(r.integers(len(mats)))], r.uniform(-0.6, 0.8), 0.6, 0.42), 0.7)


def vine(v, pts, r, mat='wood', thorns=True):
    halo(v, lambda: cling(v, pts, r, r * 0.7, mat, (0.2, 1.0), sink=0.0, rings=0), 1.4)
    if thorns:
        C, _ = cv.spline([(x, y, 0) for x, y in pts], 1.6)
        for i, (x, y, _) in enumerate(C[1:-1]):
            z = front(v, x, y)
            if z is not None:
                crystal(v, (x, y, z - 0.2), (0.7 if i % 2 else -0.7, 0.5, 0.7), 1.5, 0.55, mat, 1.2)


def gaia():
    v = muscle(fresh(16), 'leafd', 0.8)
    foliage(v, 170, ('leaf', 'leaf', 'leafd', 'moss'))
    for pts, r in (([(-1, 20, 0), (-1.6, 25.6, 0), (-5.0, 29.4, 0), (-8, 29.6, 0.4)], 2.0), ([(2, 20, 1), (3.2, 25.4, 1), (7.0, 28.8, 0), (10.0, 28.6, 0.2)], 2.1), ([(0.4, 21, -1), (0.8, 27, -1), (0.0, 31, -0.6)], 1.4)):
        cord(v, pts, (r, 0.6), 'wood', lambda t, x, y, z: -0.2 + 1.2 * sin(7 * np.arctan2(z, x) + 9 * t) + t)
    for x, y, z, s in ((-7.0, 30, 0.4, -1), (-4.0, 28.6, 1, -1), (-8.6, 29, 0.6, 1), (8.8, 29, 0.4, 1), (5.6, 28, 1, -1), (10.2, 28.4, 0.4, 1), (0, 30.6, 0, 1), (3, 24.6, 2.4, 1), (-1.8, 25, 1.4, -1)):
        leaf(v, (x, y, z), (x + 2.6 * s, y - 4.4, z + 1.8), (1, 0, 0.4), 1.6, 'leaf', 0.8, 0.8, 0.45)
    vine(v, [(-10, 21.6), (-7.4, 14.6), (-5.6, 8.4), (-0.8, 6.4), (4, 11.2), (9.6, 14.8)], 0.85)
    vine(v, [(9.0, 20.6), (3.0, 20.4), (-2.6, 15.4), (-1.0, 10.4), (3.0, 5.6), (2.0, 2.0)], 0.6)
    for p, r, d in (((-7.6, 20.4, 5.4), 3.3, (-0.3, 0.1, 1)), ((6.2, 17.2, 6.4), 3.4, (0.3, 0, 1)), ((3.4, 5.6, 5.0), 3.0, (0.2, -0.2, 1))):
        flower(v, p, r, 'petal', d=d)
    for x, y in ((-3.4, 11.6), (8.8, 11.4), (0.6, 21.4)):
        z = front(v, x, y)
        v.ball((x, y, z + 0.2), (0.9, 1.1, 0.9), 'petal', 0.4)
        v.ball((x, y - 0.9, z), 0.8, 'leafd', 0.6)
    for x, l in ((1.4, -3), (2.6, 2.6), (2.0, 0.2)):
        cord(v, [(2, 3, 0), (2 + l * 0.4, 1.4, 0.4), (2 + l, 0.3, 0.8)], (0.8, 0.35), 'wood', 0.4)
    return v


def abaddon():
    v = muscle(fresh(21), 'blood', 1.0, pipes='blood')
    horn(v, [(7.4, 19.6, 0), (12.2, 19.8, 1), (14.6, 24.4, 0.6), (12.8, 30.6, 0)], 2.5, rings=11)
    horn(v, [(8.6, 14.4, 1), (12.4, 13.4, 1.6), (14.4, 16.4, 1.2)], 1.3, rings=6)
    for s in (1, -1):                                                    # hide torn open along the mark, hooks at the hem
        for x, y in ((9.6, 17.4), (9.0, 13), (7.0, 9), (4.8, 5.4)):
            q = max(k for k in np.arange(1, 12, 0.5) if front(v, k * s, y) is not None)
            crystal(v, ((q - 1.6) * s, y, 0.6), (0.9 * s, -0.7, 0.3), 4.2, 0.95, 'horn', 0.4)
    L = [[(0, 17.6), (-3.6, 20.4), (-8.0, 19.2), (-9.0, 14.6), (-6.0, 9.6), (-1.0, 4.4)], [(0, 17.6), (3.6, 20.4), (8.0, 19.2), (9.0, 14.6), (6.4, 9.6), (1.6, 4.4)], arc(0, 12.6, 3.2, 0, 360, 20), [(0, 9.4), (0.2, 6.4), (0.6, 1.8)],
         [(0, 15.8), (0, 17.6)], [(-3.2, 12.6), (-6.4, 13.6)], [(3.2, 12.6), (6.6, 13.6)]]
    rune(v, L, 'lava', 0.58, 1.0, sink=True)
    rune(v, [[(0, 15.4), (2.4, 11.2), (-2.4, 11.2), (0, 15.4)]], 'lava', 0.36, 0.6)
    eye(v, (0, 12.6, 5.6), 1.4, 'lava')
    for pts in ([(-8, 19), (-10.4, 21.6)], [(8, 19), (10.4, 21.4)], [(-6, 9.6), (-7.4, 7.4)], [(6.4, 9.6), (7.6, 7.6)]):
        rune(v, [pts], 'lava', 0.35, 0.2)
    return v


def alpha_werewolf():
    v = muscle(fresh(22), 'pelt', 0.8, pipes='pelt')
    G = [[(-1.4, 20.6), (-3.2, 14.6), (-6.4, 8.4)], [(2.8, 19.6), (1.2, 13), (-2.0, 6.0)], [(6.8, 17.6), (5.2, 11.6), (2.4, 5.6)]]
    near = way(sum(G, []), 0.1, -99)
    skip = [way(g, 1.7) for g in G]
    coat(v, ['pelt'], 330, (3.0, 4.8), (0.55, 0.95), where=lambda x, y, z: not any(bool(k(np.array(x), np.array(y), np.array(z))) for k in skip), flow=0.8)
    for g in G:                                                          # claws went through: raw edge, wet inside
        for k in (1.5, 1.1):
            v.m[_skin(v) & way(g, k)(*grid(v))] = 0
        paint(v, *ALL, way(g, 1.7), 'blood', 0.8)
        paint(v, *ALL, way(g, 1.05), 'gash', lambda x, y, z: 0.6 + 1.2 * sin(y * 3.2 + x))
        paint(v, *ALL, way(g, 0.35), 'gash', 2.2)
        drip(v, g[-1][0] + 0.2, g[-1][1] + 0.4, 3.0, 0.45, 'gash', 0.6)
    moon = lambda x, y, z: (hyp(x - 9.8, y - 24.6) < 4.9) & (hyp(x - 11.9, y - 25.8) > 4.0) & (np.abs(z - 4.4) < 1.0 - 0.12 * np.abs(hyp(x - 10.4, y - 25) - 4))
    halo(v, lambda: v.where((3, 18, 0), (16, 32, 8), moon, 'silver', lambda x, y, z: 1.0 + 1.2 * (hyp(x - 9.8, y - 24.6) > 4.3) - 1.2 * (v.noise(x, y, z, 1.6) > 0.62)))
    cord(v, [(5.4, 21.0, 3.4), (6.0, 23.2, 4.2)], (0.6, 0.5), 'iron', 0.6)
    return v


def amarok():
    v = muscle(fresh(23), 'snow', 0.8, pipes='snow')
    ice = lambda x, y, z: ((x - 3.2) / 5.0) ** 2 + ((y - 9.4) / 6.2) ** 2 < 1 and z > 0
    coat(v, ['snow', 'snow', 'smoke'], 330, (3.4, 5.4), (0.6, 1.0), where=lambda *p: not ice(*p), flow=0.9)
    for x, y, d, L, r in ((3.4, 13.0, (0.05, 1, 0.45), 6.0, 1.7), (0.6, 11.0, (-0.6, 0.8, 0.6), 5.0, 1.4), (6.0, 11.4, (0.7, 0.8, 0.5), 5.4, 1.5), (3.2, 9.0, (0.25, 0.7, 0.7), 5.4, 1.9), (0.8, 7.0, (-0.6, -0.4, 0.7), 4.4, 1.3), (5.8, 7.0, (0.8, -0.3, 0.6), 4.6, 1.4), (3.4, 6.4, (0.1, -1, 0.5), 5.0, 1.6), (1.6, 4.6, (-0.4, -1, 0.4), 3.6, 1.0), (5.0, 4.8, (0.6, -1, 0.4), 3.6, 1.0)):
        halo(v, lambda: crystal(v, (x, y, 2.6), d, L + 1.6, r, 'ice', -0.4), 0.9)
    cluster(v, (-7.8, 20.4, 2.0), (-0.45, 1, 0.3), 8.6, 1.7, 'ice', 4, 0.45)
    cluster(v, (9.8, 17.8, 1.0), (1, 0.6, 0.3), 5, 1.2, 'frost', 3, 0.5)
    return v


def ancient_remnant():
    v = muscle(fresh(24), 'sand', 0.0, pipes='sun')
    band = lambda x, y: np.floor((y + 0.35 * np.abs(x)) / 2.0).astype(int)
    paint(v, *ALL, lambda x, y, z: (band(x, y) % 2 == 0) & (y > 12.6), 'lapis', lambda x, y, z: 0.4 + 0.9 * (sin(x * 4.4) > 0.6))
    paint(v, *ALL, lambda x, y, z: (band(x, y) % 2 == 1) & (y > 12.6), 'sun', lambda x, y, z: 0.0 + 1.0 * (sin(x * 3.1) > 0))
    relief(v, lambda x, y, z: (((y + 0.35 * np.abs(x)) / 2.0) % 1 < 0.2) & (y > 12.6), 1, None, 0.9)
    linen = lambda t, x, y, z: 0.2 + 0.7 * sin(t * 130) + 1.0 * (np.abs(y) > 0.7) - 0.4 * (v.noise(9 * t, y, z, 1) > 0.6)
    for a, b, y, tl in ((-10.6, 10.4, 16.6, 0.2), (-10, 9.4, 13.4, -0.12), (-9, 9.4, 10.2, 0.16), (-7.6, 8, 7.2, -0.1), (-5, 6, 4.4, 0.14)):  # linen, wound one way and the other
        for back in (False, True):
            halo(v, lambda: cling(v, [(x, y + tl * x) for x in np.linspace(a, b, 6)], 1.15, 1.15, 'shell', (0.2, 0.6), back, rings=16), 1.3)
    for x, y, q in ((-9.8, 14.4, -5), (9.6, 12.0, -4.6), (-5.0, 4.0, -3.6)):  # loose ends
        leaf(v, (x, y, 2.4), (x + 0.8, y + q, 4.0), (1, 0, 0.3), 1.0, 'shell', 0.4, 0.7, 0.4, 4, lambda t: 0.9 - 0.4 * (t > 0.86), 0)
    halo(v, lambda: v.ball((4.2, 8.0, 5.8), (2.7, 3.5, 2.0), 'sun', 0.0), 1.6)                          # the scarab
    paint(v, (0, 3, 4), (9, 13, 10), lambda x, y, z: (np.abs(x - 4.2) < 0.3) & (y < 9.2), 'bronze', -2)
    paint(v, (0, 3, 4), (9, 13, 10), lambda x, y, z: np.abs(y - 9.4 + 0.12 * (x - 4.2) ** 2) < 0.35, 'bronze', -2)
    v.ball((4.2, 11.6, 6.4), (1.6, 1.0, 1.1), 'sun', 1.4)
    for s in (1, -1):
        for y, q in ((10.6, 1.6), (8.4, 0.2), (6.4, -1.8)):
            cord(v, [(4.2 + 2.2 * s, y, 6.2), (4.2 + 4.0 * s, y + q * 0.8, 6.2), (4.2 + 4.8 * s, y + q * 1.6, 5.4)], (0.5, 0.32), 'sun', 0.8)
        leaf(v, (4.2 + 1.6 * s, 9.6, 6.6), (4.2 + 6.4 * s, 15.4, 4.6), (0.6, -0.5, 0.3), 1.7, 'lapis', 0.8, 0.5, 0.42, 2.8)
    halo(v, lambda: v.ball((4.2, 14.0, 6.6), 1.3, 'hot', 1.0))
    ring(v, (-3.6, 16.0, 6.8), (0, 0, 1), 1.9, 0.6, 'sun', 0.8)
    v.ball((-3.6, 16.0, 6.4), (1.6, 1.6, 1.5), 'jade', 0.8)
    v.ball((-4.1, 16.6, 7.7), 0.5, 'jade', 4)
    return v


def ashlord():
    v = muscle(fresh(25), 'ember', 1.0, pipes='ember')
    G = [(7.0, 17.4), (3.4, 14.0), (0.6, 9.6), (-0.6, 5.4), (-0.2, 1.6)]
    skip = way(G, 2.7)
    coat(v, ['ember', 'ember', 'clay'], 260, (2.6, 4.2), (0.65, 1.05), where=lambda x, y, z: not bool(skip(np.array(x), np.array(y), np.array(z))), lvl=(-1.6, 1.2), flow=0.8)
    for k in (2.5, 2.1, 1.6):                                            # torn open to the fire
        v.m[_skin(v) & way(G, k)(*grid(v))] = 0
    paint(v, *ALL, way(G, 2.9), 'coal', 0.6)
    d = lambda x, y: np.min([hyp(x - a - t * (c - a), y - b - t * (e - b)) for (a, b), (c, e) in zip(G, G[1:]) for t in (0, 0.25, 0.5, 0.75, 1)], 0)
    paint(v, *ALL, way(G, 2.1), 'lava', lambda x, y, z: 2.2 - 1.5 * d(x, y) + 1.0 * sin(y * 2.4 + 2 * x) - 0.6 * (v.noise(x, y, z, 1.4) > 0.6))
    for a, b in (((7.0, 17.4), (9.6, 20)), ((3.4, 14), (-0.6, 15.4)), ((0.6, 9.6), (4.4, 8.4)), ((-0.2, 6), (-3.4, 7.4))):
        rune(v, [[a, ((a[0] + b[0]) / 2 + 0.4, (a[1] + b[1]) / 2 - 0.5), b]], 'lava', 0.42, 0.4)
    horn(v, [(3.6, 20, 2.4), (8.6, 23.2, 2.8), (14.4, 28.4, 1)], 1.9, rings=9, both=False)
    horn(v, [(7.8, 21.4, 2), (12, 22.0, 2.4), (15, 24.2, 1.6)], 1.2, rings=6, both=False)
    horn(v, [(5.6, 22.0, 2.4), (6.8, 26.0, 2.4), (9.0, 29.4, 1.6)], 1.2, rings=6, both=False)
    return v


def black_charro():
    v = muscle(fresh(26), 'black', 1.0, ears=False)
    disc = lambda x, y, z: y - 20.4 - 0.16 * x - 0.018 * (x * x + z * z)
    rho = lambda x, z: np.sqrt((x / 14.8) ** 2 + (z / 10.4) ** 2)
    v.where((-16, 13, -11), (16, 30, 11), lambda x, y, z: (np.abs(disc(x, y, z)) < 0.9) & (rho(x, z) < 1), 'black', lambda x, y, z: 0.4 + 0.8 * (sin(rho(x, z) * 34) > 0.3))
    v.where((-16, 13, -11), (16, 30, 11), lambda x, y, z: (np.abs(disc(x, y, z) - 0.2) < 0.75) & (np.abs(rho(x, z) - 0.975) < 0.03), 'silver', lambda x, y, z: -0.4 + 1.6 * (sin(np.arctan2(z, x) * 40) > 0))
    v.where((-16, 13, -11), (16, 30, 11), lambda x, y, z: (np.abs(disc(x, y, z) - 1.0) < 0.5) & (np.abs(rho(x, z) - 0.80 - 0.05 * sin(np.arctan2(z, x) * 14)) < 0.035), 'silver', 0.0)
    cord(v, [(0.4, 21, 0), (0.2, 24.4, 0), (-0.4, 28.4, 0), (-0.8, 31, 0)], lambda t: 5.4 - 2.0 * t - 0.8 * max(0, t - 0.8) * 5, 'black', lambda t, x, y, z: 0.4 + 0.6 * t)
    for s in (1, -1):                                                    # the pinches of the crown
        v.cut((-0.4 + 1.8 * s - 1, 25, 1.5), (-0.4 + 1.8 * s + 1, 32, 8), lambda x, y, z: hyp(x + 0.4 - 2.0 * s, (y - 29.6) * 0.45) < 0.8)
    band = lambda y0: [(x + 0.2, y0 + 0.16 * x + 0.05 * (z * z - 20) * 0.1, z) for x, z in ((-5.2, 1.6), (-3, 4.4), (0, 5.4), (3, 4.4), (5.2, 1.6))]
    halo(v, lambda: cord(v, band(22.8), (0.85, 0.85), 'silver', lambda t, x, y, z: -0.4 + 1.8 * (sin(t * 70) > 0)))
    for x, y in ((-2.4, 25.4), (0.2, 26.0), (2.6, 26.2)):
        z = front(v, x, y)
        for a in range(4):
            v.ball((x + 0.6 * cos(a * pi / 2), y + 0.6 * sin(a * pi / 2), z), 0.42, 'silver', 1.0)
    for s in (1, -1):
        v.ball((3.4 * s, 14.4, 4.6), (2.5, 1.8, 1.9), 'pit', -2)
        halo(v, lambda: cord(v, [(0.8 * s, 15.6, 6.2), (3.6 * s, 16.8, 6.4), (6.6 * s, 16.0, 4.6)], (0.8, 0.5), 'black', 1.8))
        v.ball((3.3 * s, 14.2, 5.9), (0.95, 0.62, 0.8), 'smoke', 1.4)
        v.ball((3.3 * s, 14.2, 6.6), 0.4, 'aqua', 2)
        halo(v, lambda: cord(v, [(0.2 * s, 11.2, 6.8), (2.6 * s, 10.9, 6.8), (4.8 * s, 9.6, 5.8), (6.4 * s, 11.2, 4.8)], lambda t: 0.95 * (1 - t) + 0.2, 'ash', lambda t, x, y, z: 1.0 + 1.2 * y))   # his moustache
        cord(v, [(5.4 * s, 12.6, 5.4), (4.0 * s, 9.4, 6.0), (1.4 * s, 7.6, 5.8)], (0.4, 0.3), 'black', 1.6)
    v.ball((0, 12.6, 6.4), (0.8, 1.1, 0.9), 'black', 1.4)
    folds(v, [(-9.4, 9.4, 1), (-3.4, 7.0, 5.6), (3.6, 7.0, 5.8), (9.8, 12.6, 1.8)], [(-7.6, 5.4, 1), (-3.0, 2.6, 4.2), (3.4, 2.4, 4.2), (8.4, 7.6, 1.4)], 1.1, 'coal', 1.0, 7, 1.0)
    cord(v, [(-9.4, 9.6, 1.4), (-3.4, 7.2, 6.2), (3.6, 7.2, 6.4), (9.8, 12.8, 2.2)], (0.5, 0.5), 'silver', lambda t, x, y, z: -1.4 + 1.4 * (sin(t * 90) > 0))
    for y in (5.6, 3.4):
        bolt(v, 0.6, y, 'silver')
    return v


def bone_(v, a, b, r, mat='bonew', lvl=0.0):
    a, b = np.array(a, float), np.array(b, float)
    d = unit(b - a)
    s = unit(np.cross(d, (0.2, 0.3, 1)))
    halo(v, lambda: (cord(v, [a, (a + b) / 2, b], lambda t: r * (0.75 + 0.35 * abs(2 * t - 1) ** 3), mat, lambda t, x, y, z: lvl - 0.2 + 0.6 * y - 1.4 * (np.abs(sin(t * 5 + 2 * x)) < 0.05)),
                     [v.ball(p + s * q * r * 0.75 + d * e * 0.3, r * 0.98, mat, lvl + 0.9) for p, e in ((a, -1), (b, 1)) for q in (1, -1)]))


def bonescaller():
    v = muscle(fresh(27), 'rot', 0.8)
    r = v.rng
    for i in range(34):                                                  # a nest of bones
        d, p = surface(v, r.uniform(0, 6.28), r.uniform(4, 25))
        if p is None or (d[2] > 0.3 and abs(p[0]) < 6.4 and 6 < p[1] < 23):
            continue
        t = np.array((-d[2], r.uniform(-1.1, 1.1), d[0]))
        t *= r.uniform(2.6, 4.2) / np.linalg.norm(t)
        bone_(v, p - t + d * 0.5, p + t + d * 0.5, r.uniform(0.75, 1.05), 'bonew', r.uniform(-0.8, 0.3))
    for x in (-5.8, -1.4, 2.6, 7.0):
        bone_(v, (x * 0.6, 20, 0), (x * 1.2, 29.4 - 0.3 * abs(x), 0), 1.15)
    for s in (1, -1):                                                    # ribs that close around it
        for y in (9.6, 6.6, 4.0):
            halo(v, lambda: cord(v, [(9.4 * s, y + 2, -1), (7.6 * s, y + 0.8, 4.4), (3.0 * s, y - 1.2, 6.6 - 0.1 * (10 - y) * 3)], (0.95, 0.4), 'bonew', lambda t, a, b, c: 0.6 * b))
        for x, y in ((9.2, 18.0), (7.6, 11.6)):
            v.ball((x * s, y, 3.4), 1.7, 'ecto', 0.2)
            ring(v, (x * s, y, 3.8), (0.5 * s, 0, 1), 1.9, 0.55, 'bonew', 0.2)
    halo(v, lambda: skull(v, (0, 15.8, 4.6), 5.6, 'bonew', 'ecto', crack=-1), 1.6, 2)
    horn(v, [(3.6, 20.4, 5), (5.6, 23.6, 5.4), (5.0, 26.6, 5)], 1.0, 'bonew', rings=5)
    for x, y, L in ((0, 8.6, 6.4), (1.8, 8.4, 3.6), (-1.8, 8.6, 4.4)):
        drip(v, x, y, L, 0.75, 'ecto', 0.2)
    return v


def cornelia():
    v = muscle(fresh(28), 'teal', 1.0, pipes='teal')
    r = v.rng
    for x, y, L, w in ((-10.2, 21, 10, 1.0), (-8.0, 23.6, 15, 1.2), (-5.6, 22, 11, 1.0), (-3.4, 20, 14, 0.8), (3.0, 12, 7, 0.7), (7.8, 10.6, 7, 0.8), (5.4, 9.4, 6, 0.6)):   # water that never stops running off
        zs = [front(v, x, max(2.0, y - L * k)) for k in (0, 0.3, 0.6)]
        z = [q if q is not None else 2.5 for q in zs]
        halo(v, lambda: cord(v, [(x, y, z[0]), (x * 0.99 - 0.3, y - 0.3 * L, z[1] + 0.3), (x * 0.96 + 0.2, y - 0.6 * L, z[2] + 0.5), (x * 0.96, y - L, max(z[2] - 0.4, 2))], lambda t: w * (1 - 0.45 * t) + 0.35 * (t > 0.9), 'aqua', lambda t, a, b, c: -0.8 + 0.6 * t + 1.5 * sin(t * 26 + 2 * a) * (a < 0.3) + 1.6 * (t > 0.92)))
    for x, y in ((-7, 23), (-9.6, 19.4), (-4.4, 17)):
        v.ball((x, y, (front(v, x, y) or 2) + 0.2), 0.8, 'aqua', 3)
    for x, y, q in ((6.6, 17.6, 2.0), (9.4, 15.0, 1.9), (5.4, 13.6, 1.5), (9.0, 19.4, 1.5), (3.6, 15.6, 1.1), (7.4, 11.8, 1.2), (10.4, 12.0, 1.0), (3.2, 12.0, 0.9)):   # barnacles
        z = front(v, x, y) or 0
        d = unit((x * 0.07, 0.1, 1))
        p = np.array((x, y, z))
        halo(v, lambda: cord(v, [p - d * 1.2, p + d * q * 0.9], (q * 1.15, q * 0.75), 'shell', lambda t, a, b, c: -0.6 + 1.6 * t + 1.1 * sin(9 * np.arctan2(b, a))), 1.4)
        v.ball(p + d * q * 0.95, q * 0.55, 'pit', -2)
        v.ball(p + d * q * 1.0, q * 0.26, 'teal', 1.4)
    for k in range(4):                                                   # a comb of shell in her hair
        leaf(v, (-1 + 0.4 * k, 20.6, 5.2), (-4.4 + 2.6 * k, 25.4 - 0.4 * (k - 1.5) ** 2, 6), (1, 0, 0), 1.0, 'shell', 0.6, 0.2, 0.45, 5)
    v.ball((0, 20.4, 6.2), 0.95, 'petal', 2)
    for x, y in ((0.4, 6.6), (-2.6, 10.4)):
        ring(v, (x, y, (front(v, x, y) or 3)), (0, 0, 1), 0.9, 0.3, 'aqua', 1)
    return v


def cyclops():
    v = muscle(fresh(29), 'clay', 1.1, pipes='clay')
    halo(v, lambda: eye(v, (0.5, 14.4, 5.0), 4.1, 'amber', lid='clay', wide=1.2), 1.4)
    for k, (dy, r) in enumerate(((5.6, 1.2), (7.2, 0.8))):                # the heavy brow and its folds
        halo(v, lambda: cord(v, [(-7.6 + k, 16.0 + dy * 0.55, 3.6), (-3, 14.4 + dy, 6.6 - 0.8 * k), (0.5, 13.6 + dy, 7.0 - 0.8 * k), (4, 14.4 + dy, 6.6 - 0.8 * k), (8.4 - k, 16.0 + dy * 0.55, 3.4)], (r, r), 'clay', lambda t, x, y, z: 0.4 + 1.1 * y))
    for a in (200, 215, 235, 310, 330, 345):                             # veins in the lids
        c, s = cos(math.radians(a)), sin(math.radians(a))
        cling(v, [(0.5 + 5.8 * c, 14.4 + 4.6 * s), (0.5 + 7.4 * c, 14.4 + 6.4 * s), (0.5 + 8.4 * c + 0.6, 14.4 + 8 * s)], 0.42, 0.28, 'gash', (-0.4, 0.2))
    for y, m, tl in ((4.6, 'bronze', 0.42), (2.0, 'rust', 0.42)):        # leather and buckle
        for back in (False, True):
            halo(v, lambda: cling(v, [(x, y + tl * x * (1 if not back else 0.3)) for x in np.linspace(-6, 10, 7)], 1.25, 1.25, m, (-0.2, 0.2), back), 1.4)
        for x in np.arange(-3.4, 8, 1.7):
            bolt(v, x, y + tl * x, 'gold' if m == 'bronze' else 'iron', 0.45)
    z = front(v, 2.6, 5.8) or 5
    ring(v, (2.6, 5.8, z), (0, 0, 1), 1.5, 0.5, 'gold', 1.0)
    cord(v, [(2.6, 5.8, z), (4.0, 6.4, z + 0.2)], (0.4, 0.4), 'gold', 1.4)
    rune(v, [[(-7.6, 11.6), (-6.4, 9.4), (-7.0, 7.6)]], 'blood', 0.45, 0.4, sink=True)     # an old scar, stitched
    for x, y in ((-7.0, 10.8), (-6.7, 9.0)):
        cling(v, [(x - 1.0, y + 0.3), (x + 1.0, y - 0.3)], 0.35, 0.35, 'bonew', (0.4, 0.4))
    return v


def dead_king():
    v = muscle(fresh(30), 'rot', 1.1, pipes='ash')
    paint(v, *ALL, lambda x, y, z: v.noise(x, y, z, 5) > 0.58, 'moss', lambda x, y, z: 0.6 + 1.6 * (v.noise(x, y, z, 1.2) - 0.5))
    hole = lambda x, y, z: v.noise(x + 40, y, z, 4) < 0.27
    for _ in range(3):                                                   # flesh eaten through, ribs under it
        relief(v, hole, 1, None, 0.6)
    paint(v, *ALL, lambda x, y, z: v.noise(x + 40, y, z, 4) < 0.30, 'black', -0.4)
    paint(v, *ALL, lambda x, y, z: v.noise(x + 40, y, z, 4) < 0.23, 'ecto', lambda x, y, z: -1.4 + 1.4 * sin(y * 3))
    for s in (1, -1):
        for y in (18.6, 15.4, 12.2):
            halo(v, lambda: cling(v, [(1.4 * s, y - 0.8), (5 * s, y + 0.8), ((9.6 - 0.24 * (19 - y)) * s, y + 1.6)], 0.8, 0.5, 'bone', (-1.0, 0.0)))
    halo(v, lambda: cling(v, [(0.2, 20), (0, 15), (0.4, 10)], 1.0, 0.8, 'bone', (-0.8, 0.0), rings=6))
    crown(v, 20.0, 7.4, 'iron', 7, 5.0, x=0.6, gem='ecto', tilt=-0.10)
    for x, y, h, r, l, z in ((-8.6, 18, 13, 2.0, 1, 0), (9.0, 17, 12, 1.9, -1, 0)):
        flame(v, x, y, h, 'ecto', r, l, z, 3)
    rune(v, [[(-6, 9), (-3.4, 7.4), (-2, 4.4)], [(6.6, 11), (4.4, 8.4), (4.0, 5.6)]], 'ecto', 0.4, 0.4)
    return v


def doppelganger():
    v = muscle(fresh(31), 'dusk', 0.9, pipes='dusk')
    door = lambda k: lambda x, y, z: (z > 0) & (y > 3.4 - k) & np.where(y < 13.4, np.abs(x) < 3.6 + k, hyp(x, y - 13.4) < 3.6 + k)
    halo(v, lambda: v.where((-7, 0, 0), (7, 21, 8.6), lambda x, y, z: door(2.0)(x, y, z) & ~door(0.2)(x, y, z) & (z < 7.2 - 0.06 * x * x - 0.02 * (y - 13) ** 2), 'plum', lambda x, y, z: 0.6 + 1.2 * (sin(np.where(y < 13.4, y * 2.6, np.arctan2(y - 13.4, x) * 8)) > -0.6)), 1.6)   # carved arch
    paint(v, *ALL, lambda x, y, z: door(1.0)(x, y, z) & ~door(0.2)(x, y, z) & (z > 2), 'violet', lambda x, y, z: 1.0 + sin(y * 2 + x))
    v.cut((-5, 2, 2.6), (5, 19, 12), door(0.2))
    paint(v, *ALL, door(0.3), 'pit', -2)
    paint(v, (-5, 2, 0), (5, 19, 3), lambda x, y, z: door(0)(x, y, z) & (hyp(x, (y - 11) * 0.6) > 2.6), 'violet', lambda x, y, z: -2.4 + 0.4 * hyp(x, (y - 11) * 0.6))   # the light behind him
    v.ball((0, 14.6, 3.6), (1.35, 1.6, 1.3), 'black', 0.6)               # whoever stands in it
    folds(v, [(-2.2, 12.2, 3.4), (0, 12.8, 4.6), (2.2, 12.2, 3.4)], [(-1.9, 3.4, 3.4), (0, 3.4, 4.4), (1.9, 3.4, 3.4)], 1.6, 'black', 0.2, 6, 0.8)
    for s in (1, -1):
        v.ball((0.55 * s, 14.7, 4.9), 0.36, 'violet', 3)
        cord(v, [(2.0 * s, 11.6, 3.8), (2.6 * s, 8.6, 4.6), (2.2 * s, 6.4, 5.4)], (0.6, 0.4), 'black', 0.8)
        for x, y, h, r in ((8.6, 16, 11, 1.4), (6.6, 10.4, 9, 1.2), (4.6, 5.4, 6.6, 1.0)):
            flame(v, x * s, y, h, 'violet', r, s, 0.4, 2, -0.6)
    rune(v, [[(-9, 18), (-6.4, 16), (-6.6, 12)], [(9, 17.6), (6.6, 15), (6.8, 11)], [(0, 21), (-1.6, 19.4)], [(0, 21), (2, 19.6)]], 'violet', 0.38, 0.2)
    return v


def dread_lich():
    v = muscle(fresh(32), 'navy', 0.8, pipes='frost')
    r = v.rng
    for a in range(0, 360, 24):                                          # ice bursting from behind the skull
        t = math.radians(a + 8)
        c, s = cos(t), sin(t)
        cluster(v, (5.4 * c, 14.8 + 6.0 * s, 0.4), (c, s, 0.3), (10.0 if s > -0.3 else 8.2) + r.uniform(-1, 1), 1.5, 'ice' if a // 24 % 2 else 'frost', 3, 0.35)
    halo(v, lambda: skull(v, (0, 14.0, 4.8), 6.0, 'pale', 'aqua', crack=1), 1.8, 2)
    for x, L in ((-2.6, 3), (-0.8, 4.4), (1.2, 3.4), (2.8, 2.4)):
        crystal(v, (x, 7.4, 6.6), (0, -1, 0.05), L, 0.62, 'frost', 0.6)
    return v


def dread_queen():
    v = muscle(fresh(33), 'navy', 0.9, veins='frost')
    H = [(0, 5), (-5.4, 11.4), (-5.6, 14.8), (-3.2, 16.6), (0, 14.6), (3.2, 16.6), (5.6, 14.8), (5.4, 11.4), (0, 5)]
    halo(v, lambda: cling(v, H, 0.8, 0.8, 'silver', (0.4, 0.4), sink=0.0), 1.6)
    inside = lambda x, y, z: (np.abs(x) < 4.6) & (y > 6 + 1.05 * np.abs(x)) & (y < 15.6 - 0.2 * np.abs(np.abs(x) - 3)) & (z > 1)
    fac = v.rng.uniform((-5, 5), (5, 17), (12, 2))
    paint(v, *ALL, inside, 'indigo', lambda x, y, z: v.rng.uniform(-0.8, 1.6, 12)[np.argmin([hyp(x - a, y - b) for a, b in fac], 0)])
    rune(v, [[(0, 13.6), (0, 7.4)], [(-2.4, 12.2), (2.4, 9.4)], [(2.4, 12.2), (-2.4, 9.4)]], 'frost', 0.36, 1.2)
    crown(v, 19.8, 9.0, 'silver', 9, 7.4, gem='ice')
    for i in range(5):
        a = pi * (0.1 + 0.2 * i)
        crystal(v, (8.0 * cos(a), 23, 6.4 * sin(a)), (0.2 * cos(a), 1, 0.1), 5, 0.8, 'ice', 0.4)
    for s in (1, -1):
        cluster(v, (8.6 * s, 14.6, 1.6), (1.0 * s, 0.9, 0.3), 6.4, 1.4, 'aqua', 4, 0.6)
        cluster(v, (5.4 * s, 6.4, 2.0), (0.9 * s, -0.5, 0.4), 6.0, 1.3, 'aqua', 4, 0.6)
    halo(v, lambda: leaf(v, (8.8, 17.0, 4.0), (3.6, 4.6, 6.4), (1, -0.4, 0.2), 1.0, 'frost', 1.6, 0.2, 0.6, 0.01, lambda t: 0.9 - 0.7 * np.clip(t - 0.75, 0, 1) * 4), 1.6)    # her blade
    cord(v, [(7.4, 17.4, 4.6), (10.0, 15.4, 4.2)], (0.6, 0.6), 'silver', 1.2)
    cord(v, [(8.8, 16.6, 4.4), (10.2, 19.4, 3.8)], (0.55, 0.5), 'indigo', 0.4)
    return v


def dwarf_king():
    v = muscle(fresh(34), 'stone', 0.5, pipes='stone')
    for y in (4.6, 8.6, 12.6, 16.6):                                     # cut in courses, as his halls
        relief(v, lambda x, y_, z: (np.abs(y_ - y - 0.1 * x) < 0.3) & (hyp(x - 1.4, y_ - 11.6) > 5.4), 1, None, 1.0)
    for x, y0, y1 in ((-7.4, 12.6, 16.6), (6.8, 12.6, 16.6), (8.6, 16.8, 20), (-3.4, 16.6, 20), (3.4, 16.8, 20), (-2.6, 4.6, 6), (4.6, 5, 7)):
        relief(v, lambda x_, y, z: (np.abs(x_ - x) < 0.3) & (y > y0) & (y < y1), 1, None, 1.0)
    halo(v, lambda: cling(v, arc(1.4, 11.6, 4.6, 0, 360, 24), 0.75, 0.75, 'bronze', (0.4, 0.4), sink=0.1), 1.6)
    rune(v, [[(1.4, 15), (1.4, 8.2)], [(1.4, 13.2), (3.8, 11)], [(1.4, 13.2), (-1.0, 11)], [(1.4, 10.4), (3.4, 8.8)], [(1.4, 10.4), (-0.6, 8.8)]], 'amber', 0.5, 0.4, sink=True)
    for k in range(8):
        a = k * pi / 4
        bolt(v, 1.4 + 4.6 * cos(a), 11.6 + 4.6 * sin(a), 'gold', 0.6)
    crown(v, 19.0, 7.4, 'bronze', 8, 5.8, x=-3.8, gem='jade', tilt=0.30)
    for s, x0 in ((1, 8.8), (-1, -8.6)):                                 # braids of his beard, ringed with gold
        for back in (0, 1):
            P = [(x0, 15.6 - 0.4 * back, 3.6), (x0 * 0.9, 11, 4.0), (x0 * 0.72, 6.4 + back, 3.4), (x0 * 0.62, 3.4 + back, 3.0)]
            halo(v, lambda: cord(v, [(x + 0.5 * back * s, y, z - back) for x, y, z in P], lambda t: 0.95 - 0.3 * t, 'bonew', lambda t, a, b, c: 0.2 + 1.4 * sin(t * 40 + 3 * a)))
        ring(v, (x0 * 0.72, 6.6, 3.4), (0.1 * s, 1, 0), 0.85, 0.5, 'gold', 1.2)
    return v


def ender_dragon():
    v = muscle(fresh(35), 'dusk', 0.6, pipes='dusk')
    scales(v, 'dusk', 2.4, 2.0, 0.6, lambda x, y, z: (y < 24))
    core = lambda x, y, z: hyp(x * 0.9, (y - 8.6) * 0.8) < 4.0 - 0.10 * (y - 8.6)
    for _ in range(3):
        v.m[_skin(v) & core(*grid(v)) & (grid(v)[2] > 0)] = 0
    paint(v, *ALL, lambda x, y, z: core(x, y, z) & (z > 0), 'violet', lambda x, y, z: 2.4 - 0.9 * hyp(x * 0.9, (y - 8.6) * 0.8) + 0.8 * sin(np.arctan2(y - 8.6, x) * 7))
    halo(v, lambda: crystal(v, (0, 3.6, 3.0), (0, 1, 0.22), 10.4, 1.9, 'violet', 1.2, 0.5), 0.6)
    for y in (21.4, 18.2, 15.0, 11.8, 8.6):                              # ribs folding over the light
        for s in (1, -1):
            k = max(0.0, (13 - y) * 0.45)
            halo(v, lambda: cord(v, [((10.6 - k) * s, y + 1.8, 0), ((7.4 - k * 0.8) * s, y + 0.9, 5.2 - 0.2 * k), ((3.0 - 0.1 * k) * s, y - 1.6, 7.0 - 0.3 * k)], (1.0, 0.45), 'orchid', lambda t, a, b, c: 0.2 + 1.2 * b), 1.6)
    halo(v, lambda: crystal(v, (4.6, 14.6, 5.4), (0.5, 1, 0.12), 10.6, 1.9, 'violet', 0.4), 1.2)
    crystal(v, (6.4, 15.6, 4.6), (1.0, 0.8, 0.2), 6.0, 1.1, 'violet', 0.0)
    horn(v, [(5.4, 22, -1), (9.4, 25.6, -1.4), (11.0, 30.6, -2.4)], 1.5, 'black', rings=8, lvl=0.8)
    for s in (1, -1):                                                    # wings, folded around it
        for k in range(3):
            leaf(v, (6.4 * s, 20 - 2.6 * k, -4.4), ((14.4 - 1.4 * k) * s, 14 - 4.0 * k, -2.0), (0.3 * s, 1, 0), 2.6, 'dusk', 0.6, 0.6, 0.5, 1.6)
            cord(v, [(6.4 * s, 20 - 2.6 * k, -4.2), (11 * s, 18.4 - 3.2 * k, -3.6), ((14.4 - 1.4 * k) * s, 14 - 4.0 * k, -1.8)], (0.7, 0.3), 'obs', 1.8)
    return v


def ender_guardian():
    v = muscle(fresh(36), 'dusk', 0.6, pipes='dusk')
    shards(v, 'dusk', 40, 1.6, 0.35, keep=lambda x, y, z: y < 22)
    halo(v, lambda: v.ball((0, 19.6, 3.8), (5.4, 3.8, 3.6), 'endb', 0.4), 1.6, 2)                      # the shell of his head
    paint(v, (-7, 14, 0), (7, 25, 9), lambda x, y, z: (np.abs(x) < 0.3) | (np.abs(y - 20.6 + 0.12 * x * x) < 0.3), 'endb', -1.8)
    for s in (1, -1):
        halo(v, lambda: cord(v, [(3.6 * s, 18.4, 5.6), (7.6 * s, 16.2, 5.0), (11.0 * s, 17.2, 2.4), (12.2 * s, 20.4, 1)], lambda t: 1.9 - 0.9 * t, 'endb', lambda t, x, y, z: 0.2 + 0.9 * y - 1.6 * (np.abs(sin(t * 12)) < 0.14)))
        halo(v, lambda: cord(v, [(7 * s, 21, 1), (9.4 * s, 22.2, 1.4), (10.2 * s, 24.6, 1)], (1.6, 1.3), 'endb', 0.2))
        ring(v, (10.2 * s, 24.8, 1), (0.2 * s, 1, 0), 1.6, 0.55, 'endb', 1.0)
        for k, (dx, dz) in enumerate(((0, 0), (1.5, 0.4), (-1.4, 0.4), (0.2, 1.4))):
            crystal(v, (10.2 * s + dx * 0.5, 24.2, 1 + dz * 0.6), (dx * 0.25, 1, dz * 0.25), 6.4 - 1.6 * (k > 0), 1.35 if k == 0 else 0.9, 'violet', 0.4)
        v.ball((3.4 * s, 14.6, 5.0), (2.0, 1.5, 1.7), 'pit', -2)
        v.ball((3.4 * s, 14.4, 5.8), (1.3, 0.9, 1.2), 'violet', 2.0)
        q = (6.2 if s > 0 else -4.4, 10.4)
        zq = front(v, *q)
        halo(v, lambda: v.ball((*q, zq), 1.3, 'violet', 0.4))
        ring(v, (*q, zq + 0.3), (0.3 * s, 0, 1), 1.6, 0.5, 'endb', -0.8)
        rune(v, [[(5.4 * s, 9.2), (2.0 * s, 8.4)], [(6 * s, 11.4), (4.4 * s, 13)], [(2.0 * s, 12), (4.8 * s, 6)]], 'violet', 0.36, 0.2)
    halo(v, lambda: crystal(v, (0, 3.4, 4.0), (0, 1, 0.16), 10.4, 1.9, 'violet', 1.4, 0.5), 1.6)
    for y in (4.6, 11.6):
        ring(v, (0, y, 4.8 + 0.1 * y * 0.5), (0, 1, 0.1), 1.8, 0.5, 'endb', -0.8)
    return v


def frostmaw():
    v = muscle(fresh(37), 'snow', 0.8)
    for x, y, d, L in ((3, 20, (0.1, 1, 0.1), 11.4), (6.6, 19.4, (0.55, 1, 0.1), 11), (8.6, 16.6, (1, 0.6, 0.2), 8), (-1.6, 20.6, (-0.25, 1, 0), 10), (-6.6, 19, (-0.8, 0.9, 0.1), 8), (4.6, 18.4, (0.3, 0.8, 0.7), 7)):
        cluster(v, (x, y, 0.6), d, L, 1.8, 'ice' if x > 0 else 'frost', 4, 0.32)
    maw = lambda x, y, z: ((x - 1.2) / 6.0) ** 2 + ((y - 8.2) / 3.4) ** 2 < 1
    coat(v, ['snow', 'snow', 'smoke'], 300, (3.0, 4.8), (0.6, 1.0), where=lambda x, y, z: not (maw(x, y, z) and z > 0), flow=0.6)
    for _ in range(4):
        v.m[_skin(v) & maw(*grid(v)) & (grid(v)[2] > 0)] = 0
    paint(v, *ALL, lambda x, y, z: maw(x, y, z) & (z > 0), 'pit', -1.4)
    v.ball((1.2, 6.8, 3.4), (3.2, 1.2, 1.8), 'deep', 1.6)
    for x in np.arange(-4.4, 7, 1.3):                                    # fangs of ice, above and below
        e = 1 - ((x - 1.2) / 6.6) ** 2
        big = abs(abs(x - 1.2) - 3.2) < 0.7
        crystal(v, (x, 8.2 + 3.6 * e, 4.0 + 2.2 * e), (0, -1, 0.1), 5.0 if big else 2.6, 1.0 if big else 0.62, 'bone', 0.4)
        crystal(v, (x + 0.6, 8.0 - 3.6 * e, 3.6 + 1.6 * e), (0, 1, 0.1), 2.2, 0.55, 'bone', 0.2)
    for s in (1, -1):
        v.ball((1.2 + 3.6 * s, 14.4, 5.4), (1.5, 1.0, 1.4), 'pit', -2)
        v.ball((1.2 + 3.6 * s, 14.3, 6.4), (0.9, 0.6, 0.8), 'ice', 2.4)

        cord(v, [(1.2 + 1.4 * s, 14.6, 7.0), (1.2 + 3.6 * s, 15.9, 7.2), (1.2 + 6.2 * s, 16.4, 5.4)], (0.9, 0.5), 'snow', 1.2)
    return v


def gauntlet():
    v = muscle(fresh(38), 'red', 1.0, pipes='red')
    halo(v, lambda: v.where((-12, 5, 0), (1, 20, 9), lambda x, y, z: ((x + 4.6) / 6.6) ** 2 + ((y - 13) / 7.0) ** 2 + (z / 6.4) ** 2 < 1, 'steel', 0.0), 1.6)
    for i in range(3):                                                   # knuckles of iron, closed over it: three plates to a finger
        for j in range(4):
            x, y = -8.0 + 3.5 * i, 18.0 - 3.5 * j - 0.4 * (i == 0)
            z = (front(v, x, y) or 4) - 0.3 + 0.9 * (j == 1)
            w, h = 1.55, 1.5 if j else 1.7
            halo(v, lambda: v.where((x - 2, y - 2, z - 2.4), (x + 2, y + 2, z + 2), lambda a, b, c: (np.abs(a - x) ** 3 / w ** 3 + np.abs(b - y) ** 3 / h ** 3 < 1) & (c < z + 1.2 - 0.22 * (a - x) ** 2 - 0.1 * (b - y) ** 2), 'steel',
                                    lambda a, b, c: 0.8 + 1.4 * ((b - y) > 0.7) - 1.0 * ((b - y) < -0.8) + 0.5 * (v.noise(a, b, c, 1.3) - 0.5)), 1.6)
            bolt(v, x, y - 0.2, 'gold' if j == 1 else 'iron', 0.42, 1.6)
            if j == 1:
                crystal(v, (x, y + 0.4, z + 0.8), (0, 0.2, 1), 2.0, 0.8, 'steel', 1.4)
    for back in (False, True):                                           # the cuff
        for y, m in ((21.2, 'steel'), (19.9, 'gold')):
            halo(v, lambda: cling(v, [(x, y - 0.05 * x) for x in np.linspace(-10.6, 1.6, 5)], 1.0 if m == 'steel' else 0.5, 1.0 if m == 'steel' else 0.5, m, (0.6, 0.6), back))
    halo(v, lambda: cord(v, [(-1.6, 9.0, 7.0), (2.4, 9.4, 7.6), (6.6, 12.0, 5.6)], (1.5, 1.2), 'steel', lambda t, a, b, c: 0.4 + 0.8 * b - 1.8 * (np.abs(sin(t * 9)) < 0.16)))
    ring(v, (5.6, 18.4, 5.4), (0.2, 0.1, 1), 3.0, 0.95, 'gold', 0.6)
    for k in range(8):
        a = k * pi / 4
        v.ball((5.6 + 3.0 * cos(a), 18.4 + 3.0 * sin(a), 6.3), 0.42, 'gold', 2)
    crystal(v, (5.6, 18.4, 3.6), (0.12, 0.08, 1), 5.0, 2.8, 'hot', 0.4, 0.5)
    for s in ((4.6, 11), (7.6, 8.4)):
        halo(v, lambda: cling(v, [(s[0] + 3, s[1] + 2.4), (s[0], s[1]), (s[0] - 2.4, s[1] - 1.4)], 0.8, 0.6, 'steel', (0.2, 0.6)))
    return v


def harbinger():
    v = muscle(fresh(39), 'steel', 0.0, pipes='steel')
    paint(v, *ALL, lambda x, y, z: (np.floor(y / 3).astype(int) % 2 == 0), 'horn', -0.6)
    relief(v, lambda x, y, z: (y / 3) % 1 < 0.14, 1, None, 1.0)
    relief(v, lambda x, y, z: (np.abs((x + 1.6 * np.floor(y / 3)) % 5) < 0.4) & (z > 0), 1, None, 1.0)
    for a in (24, 56, 90, 124, 156, 196, 226, 314, 344):                 # barrels, ringed, hot at the mouth
        c, s = cos(math.radians(a)), sin(math.radians(a))
        o = np.array((c, s, 0.12))
        p = np.array((6.4 * c, 14.6 + 6.6 * s, 0.6))
        L = 8.0 if abs(s) < 0.95 else 7.4
        halo(v, lambda: cord(v, [p, p + o * L * 0.5, p + o * L], lambda t: 1.25 + 0.25 * (sin(t * 30) > 0.4) + 0.3 * (t > 0.85), 'steel', lambda t, x, y, z: 0.4 + 0.8 * y + 0.8 * (sin(t * 30) > 0.4)))
        cord(v, [p + o * L * 0.62, p + o * L * 0.74], (1.55, 1.55), 'hot', 0.8)
        cord(v, [p + o * L, p + o * (L + 0.9)], (0.95, 0.5), 'hot', 2.2)
    halo(v, lambda: skull(v, (0, 15.0, 4.6), 5.6, 'shell', 'hot'), 1.8, 2)
    for s in (1, -1):
        halo(v, lambda: cord(v, [(5.6 * s, 18.6, 5), (6.8 * s, 14, 5.4), (4.4 * s, 9.6, 6.4)], (0.7, 0.7), 'bronze', lambda t, x, y, z: 1.0 * sin(t * 50)))    # hoses
        bolt(v, 7.6 * s, 11, 'gold')
    halo(v, lambda: cord(v, [(0, 7.8, 4.8), (0, 4.4, 4.0), (0, 0.8, 2.6)], lambda t: 1.6 - 0.8 * t + 0.25 * (sin(t * 26) > 0), 'steel', lambda t, x, y, z: 0.6 + 0.9 * (sin(t * 26) > 0)))
    rune(v, [[(-5.4, 7.4), (-3.4, 4.6)], [(5.6, 7.4), (4.4, 4.6)], [(-8.6, 13), (-7.4, 9.6)], [(8.8, 13), (8, 9.6)]], 'hot', 0.45, 0.8)
    return v


def helvar():
    v = muscle(fresh(40), 'plum', 0.9)
    flame(v, 0.2, 19.6, 12, 'violet', 3.0, 1.2, 0.6, 3)
    flame(v, 4.6, 20, 8, 'violet', 1.7, -0.8, 0.2)
    flame(v, -4.4, 20.4, 7.4, 'violet', 1.5, -1, 0.2)
    for k, (dy, r) in enumerate(((0, 4.6), (-1.6, 4.4), (-3.0, 4.0))):    # his pauldron, three lames edged with silver
        c = (7.2 + 0.4 * k, 20.6 + dy, 1.0)
        halo(v, lambda: v.where((c[0] - 6, c[1] - 1.8, -6), (c[0] + 6, c[1] + 6, 8), lambda x, y, z: ((x - c[0]) / r) ** 2 + ((y - c[1]) / (3.8 - 0.3 * k)) ** 2 + ((z - c[2]) / (r + 0.3)) ** 2 < 1, 'plum', 1.0), 1.2)
        cord(v, [(c[0] - r + 0.4, c[1] - 0.6, 3.4), (c[0], c[1] - 1.2, r + 1.2), (c[0] + r - 0.4, c[1] - 0.6, 2.6)], (0.5, 0.5), 'silver', 0.2)
    crystal(v, (8.8, 23.0, 2.0), (0.5, 1, 0.3), 4.4, 0.9, 'silver', -0.4)
    halo(v, lambda: leaf(v, (-2.2, 16.0, 7.0), (3.4, 2.4, 5.4), (1, 0.4, 0.1), 1.25, 'silver', 0.6, 0.0, 0.6, 0.01, lambda t: np.where(t < 0.8, 1.0, 1.0 - (t - 0.8) * 5)), 1.8)       # the blade left in it
    rune(v, [[(-1.4, 13.6), (0.2, 9.8), (1.8, 6.0)]], 'violet', 0.32, 1.6)
    halo(v, lambda: cord(v, [(-6.6, 13.4, 5.6), (-4.4, 14.4, 7.0), (-2.2, 16.0, 7.6), (0.4, 17.6, 7.2), (2.6, 17.8, 6.6)], lambda t: 0.7 + 0.35 * abs(2 * t - 1) ** 3, 'gold', lambda t, a, b, c: 0.4 + b))
    cord(v, [(-2.2, 16.0, 7.2), (-4.4, 21.0, 6.6)], (0.72, 0.72), 'rust', lambda t, a, b, c: 1.2 * sin(t * 34 + 3 * a))
    v.ball((-4.7, 21.8, 6.5), 1.25, 'gold', 0.8)
    v.ball((-4.7, 21.8, 7.5), 0.62, 'violet', 2)
    v.ball((-2.2, 16.0, 8.2), 0.8, 'violet', 1.8)
    rune(v, [[(-0.6, 9), (-3.0, 7.4), (-4.2, 4.8)], [(-1.8, 12.4), (-5.4, 11.4), (-7.6, 8.6)], [(2.2, 9.4), (5.6, 8.4), (6.2, 5)], [(0.6, 12), (4, 12)]], 'violet', 0.45, 0.6, sink=True)
    chain(v, [(-9.8, 17.6), (-6.4, 18.4), (-5.6, 16)], on=True, size=0.9)
    chain(v, [(2.8, 14.8), (6.4, 12.6), (9.6, 13.6)], on=True, size=0.9)
    return v


def krampus():
    v = muscle(fresh(41), 'red', 1.0)
    horn(v, [(3.8, 21.6, 1.4), (7.6, 27.4, 1.0), (13.0, 26.6, 1.4), (14.2, 20.8, 2.4), (10.4, 18.0, 3.8), (8.0, 21.0, 4.8), (9.8, 23.4, 4.8)], 2.4, 'horn', 0.4, rings=20)
    halo(v, lambda: pipe(v, [(0, 20, 1), (0.4, 25.4, 1), (2.6, 29.6, 0.6)], 2.0, 1.6, 'red'))
    halo(v, lambda: pipe(v, [(-1.4, 20, -1), (-2.4, 25.0, -1), (-3.4, 28.4, -1)], 1.3, 1.1, 'red'))
    for s in (1, -1):
        v.ball((3.8 * s, 16.2, 5.0), (2.0, 1.1, 1.5), 'pit', -2)
        v.ball((3.8 * s, 16.0, 6.0), (1.1, 0.55, 0.8), 'amber', 1.8)
        halo(v, lambda: cord(v, [(0.8 * s, 16.4, 6.9), (3.8 * s, 17.8, 6.8), (6.8 * s, 19.2, 4.8)], (0.85, 0.5), 'red', 1.4))
    for s in (1, -1):
        for back in (False, True):
            rune(v, [[(8.2 * s, 15.6), (6.6 * s, 10), (4.6 * s, 5.4)]], 'gold', 0.55, 0.4, sink=True)
    chain(v, [(-10.2, 12.4), (-5.4, 10.6), (0, 12.2), (5, 14.4), (9.6, 18.4)], on=True, size=1.15)
    chain(v, [(9.4, 8.6), (5.4, 7.4), (1.4, 9.0), (-1.4, 11.2)], on=True, size=0.95)
    P = (-4.4, 5.8, front(v, -4.4, 10.8) + 0.7)                                                 # the bell
    halo(v, lambda: cord(v, [(P[0], P[1] + 3.8, P[2]), (P[0], P[1] + 1, P[2]), (P[0], P[1] - 3.2, P[2])], lambda t: 0.9 + 1.5 * t ** 0.5 + 1.0 * max(0, t - 0.75) * 3.4, 'gold', lambda t, a, b, c: 0.2 + 1.5 * (np.abs(t - 0.3) < 0.05) + 1.5 * (np.abs(t - 0.82) < 0.05) - 1.6 * (np.abs(t - 0.72) < 0.04)), 1.6, 2)
    v.cut((P[0] - 4, P[1] - 7, P[2] - 4), (P[0] + 4, P[1] - 3.2, P[2] + 4), lambda x, y, z: (y < P[1] - 3.6) & (hyp(x - P[0], z - P[2]) < 3.6) & (y > P[1] - 6))
    v.ball((P[0], P[1] - 3.9, P[2]), 1.0, 'bronze', 0.6)
    ring(v, (P[0], P[1] + 4.6, P[2]), (0, 0, 1), 0.85, 0.42, 'gold', 1.2)
    return v


def leviathan():
    v = muscle(fresh(42), 'sea', 0.9, veins='teal')
    scales(v, 'sea', 2.2, 1.9, 0.2, lambda x, y, z: hyp(x, y - 13.4) > 5)
    for p, r, t in (([(-1.6, 20, -1), (-3.4, 26, -1), (-7.0, 29.8, -0.6), (-10.0, 28.2, 0), (-8.6, 26.4, 0.4)], 1.9, 1), ([(1.6, 20, -1), (2.8, 26.4, -1), (6.6, 30.4, -0.6), (9.8, 28.6, 0), (8.4, 26.6, 0.4)], 2.0, 1), ([(0, 21, -2), (0, 27, -2), (-0.8, 31, -1.6)], 1.4, 1),
                    ([(-6, 19, 1), (-11, 23.6, 1), (-14.4, 20, 1.4), (-12.8, 17.2, 2), (-11, 18.6, 2.4)], 1.8, 1), ([(6.6, 19, 1), (11, 24, 1), (14.6, 20, 1.2), (13.4, 16.6, 1.6), (11.4, 17.6, 2)], 1.8, 1),
                    ([(-8, 13, 2), (-12.6, 12.4, 2.4), (-14.2, 8, 2.4), (-11.6, 6.4, 2.6), (-10.6, 8.4, 2.8)], 1.6, -1), ([(7.6, 12, 2), (12, 12.4, 2.6), (14.4, 9.0, 2.6), (12.4, 6.8, 2.6), (10.8, 8.4, 2.8)], 1.6, 1),
                    ([(-5, 7.6, 3), (-8.4, 5.0, 3), (-8.6, 1.4, 3), (-6.0, 1.2, 3.4)], 1.4, -1), ([(4.4, 7.0, 3), (7.6, 4.6, 3), (8.6, 1.2, 3), (6.0, 1.0, 3.4)], 1.4, 1)):
        arm(v, p, r, 0.42, 'teal', 'shell', t)
    halo(v, lambda: eye(v, (0.2, 13.4, 4.8), 4.6, 'cyan', lid='sea', wide=1.0), 1.4)
    for k in range(9):                                                   # spines around the eye
        a = math.radians(20 + 17.5 * k)
        crystal(v, (0.2 + 6.6 * cos(a), 13.4 + 5.8 * sin(a), 4.4), (cos(a), sin(a), 0.7), 3.2, 0.7, 'teal', 0.8)
    return v


def lord_pumpkinhead():
    v = fresh(43)
    ang = lambda x, z: np.arctan2(x, np.abs(z) + 1e-6) + pi / 9
    rib = lambda x, z: np.abs(sin(ang(x, z) * 4.5))
    skin = lambda x, y, z: 0.4 + 0.9 * (1 - rib(x, z)) + 0.8 * (v.noise(x * 2.4, y * 0.5, z * 2.4, 1.6) - 0.5) - 1.6 * (rib(x, z) > 0.93)
    v.where((-14, 1, -11), (14, 25, 11), lambda x, y, z: (x / 12.6) ** 2 + ((y - 13) / 11.4) ** 2 + (z / 8.8) ** 2 < 1 - 0.13 * rib(x, z) ** 1.4, 'pump', skin)
    cord(v, [(0, 3.2, 0), (0.6, 0.6, 0)], (3.4, 0.9), 'pump', -1.0)
    eyes = lambda x, y, z: (np.abs(np.abs(x) - 4.8) < 2.9) & (y > 13.4 + 0.30 * (7.2 - np.abs(x))) & (y < 18.4 - 0.72 * np.abs(7.2 - np.abs(x)))
    nose = lambda x, y, z: (np.abs(x) < 0.4 * (13.4 - y)) & (y > 10.8) & (y < 13.4)
    mouth = lambda x, y, z: (np.abs(x) < 8.0) & (y > 4.6 + 0.075 * x * x) & (y < 8.8 + 0.055 * x * x) & ~((np.floor((x + 1) / 2).astype(int) % 2 == 0) & (np.abs(x) < 7) & (y > 7.2 + 0.055 * x * x)) & ~((np.floor(x / 2).astype(int) % 2 == 0) & (np.abs(x) < 6.6) & (y < 6.0 + 0.075 * x * x))
    face = lambda x, y, z: (eyes(x, y, z) | nose(x, y, z) | mouth(x, y, z)) & (z > 0)
    m = v.m.copy()
    for _ in range(3):
        v.m[_skin(v) & face(*grid(v))] = 0
    paint(v, *ALL, face, 'amber', lambda x, y, z: 4.0 - 0.14 * hyp(x, y - 10) + 0.9 * sin(y * 1.7 + x * 0.8))
    g = grid(v)                                                          # the cut flesh of the shell, pale
    d = face(*g)
    d = np.any([np.roll(d, s, a) for a in (0, 1) for s in (1, -1)], 0) & ~face(*g) & (g[2] > 2) & (v.m > 0)
    v.m[d], v.l[d] = ID['pump'], -2.6
    halo(v, lambda: cord(v, [(0, 23, 0), (-0.8, 27.0, 0), (2.6, 30.6, 0), (6.4, 29.6, 0.6), (6.4, 27, 1), (4.8, 27.0, 1.2)], lambda t: 2.4 - 1.9 * t ** 0.8, 'vine', lambda t, x, y, z: -0.2 + 1.4 * sin(5 * np.arctan2(z, x) + 6 * t) + t), 1.4)
    for k in range(5):
        a = 2 * pi * k / 5 + 0.5
        cord(v, [(0.8 * cos(a), 24.6, 0.8 * sin(a)), (3.2 * cos(a), 24.4, 2.4 * sin(a)), (5.4 * cos(a), 22.8, 4.6 * sin(a))], (1.1, 0.35), 'vine', 0.4)
    vine(v, [(-1, 23.4), (-6.0, 22.6), (-10.0, 18.6), (-10.6, 13.4)], 0.75, 'vine')
    vine(v, [(2, 23.4), (7.6, 22.0), (11.0, 17.6)], 0.65, 'vine')
    for a, b in (((-7.0, 23.0, 5), (-12.0, 21.0, 6.4)), ((-9.4, 19.6, 5), (-13.4, 15.6, 4.4)), ((6.4, 22.8, 5), (10.4, 24.4, 5.4)), ((9.6, 19.8, 4.4), (13.6, 17.4, 4.6)), ((-3.4, 24, 3), (-6.4, 27.4, 3))):
        halo(v, lambda: leaf(v, a, b, (0.2, 1, 0.6), 2.0, 'vine', 1.0, 0.6, 0.45, 2.4, notch=0.35))
    for x, y in ((-10.4, 12.6), (10.6, 16.6)):
        C = [(x + 0.9 * cos(k * 0.9), y - 0.32 * k, 4.4 + 0.9 * sin(k * 0.9)) for k in range(14)]
        cord(v, C, (0.4, 0.3), 'vine', 1.4)
    for x, y in ((-2.0, 19.6), (8.6, 8.4)):
        cling(v, [(x, y), (x + 1.4, y + 0.8), (x + 2.6, y + 0.2)], 0.4, 0.3, 'horn', (-1, -1))
    return v


def maledictus():
    v = muscle(fresh(44), 'black', 0.9, pipes='teal', veins='scale')
    for x, y, h, r, l, z in ((-8.4, 17, 14, 2.1, 1, 0), (8.8, 18, 12.6, 1.9, -1, 0), (-4.6, 6.4, 9, 1.4, -1, 1.6), (6.0, 5.8, 9, 1.4, 1, 1.6), (0.4, 21, 8, 1.4, 1, -2)):
        flame(v, x, y, h, 'cyan', r, l, z, 3)
    for s in (1, -1):                                                    # his plates, green with age
        for k in range(3):
            halo(v, lambda: cling(v, [((10.4 - 0.7 * k) * s, 17.0 - 3.0 * k), (7.4 * s, 15.6 - 3.0 * k), (5.4 * s, 13.6 - 3.0 * k)], 1.35, 0.9, 'scale', (-0.6, 0.8)))
            bolt(v, 8.4 * s, 16.0 - 3.0 * k, 'gold', 0.5)
    chain(v, [(9.6, 13.4), (6.0, 7.6), (1, 4.0), (-4.4, 6.4), (-8.4, 11)], on=True, size=1.1)
    chain(v, [(-9.6, 20.6), (-6.4, 21.8), (0, 22.4), (6.4, 21.8), (9.6, 20.4)], on=True, size=1.0)
    halo(v, lambda: skull(v, (-0.4, 14.6, 4.8), 5.7, 'scale', 'cyan', crack=-1), 1.8, 2)
    crown(v, 19.6, 5.6, 'bronze', 7, 3.8, x=-0.4, gem='cyan')
    return v


def maze_mother():
    v = muscle(fresh(45), 'navy', 0.9, pipes='navy')
    r = v.rng
    for h in np.sort(r.uniform(9, 25, 60)):                              # wet lumps, each with a light in it
        d, p = surface(v, r.uniform(0, 6.28), h)
        if p is not None and not (d[2] > 0.2 and abs(p[0]) < 7 and 13 < p[1] < 18):
            q = r.uniform(0.7, 1.4)
            halo(v, lambda: v.ball(p, q, 'navy', 1.0), 0.9)
            v.ball(p + d * q * 0.6, q * 0.55, 'cyan', -1.4 + q)
    for s in (1, -1):
        for x, y, w in ((4.4, 15.8, 1.9), (7.6, 17.0, 1.0), (2.2, 18.6, 0.8)):
            z = (front(v, x * s, y) or 4) - 0.2
            v.ball((x * s, y, z), (w * 1.35, w * 0.85, 1.2), 'pit', -2)
            v.ball((x * s, y - 0.1, z + 0.7), (w * 0.95, w * 0.5, 0.9), 'cyan', 1.6)
            v.ball((x * s, y - 0.1, z + 1.5), (0.3, w * 0.45, 0.4), 'pit', -2)
        cord(v, [(0.6 * s, 14.8, 6.6), (4.4 * s, 17.4, 7.0), (7.4 * s, 18.6, 4.6)], (0.8, 0.4), 'navy', 1.4)
    v.ball((0, 8.2, 4.6), (3.6, 3.0, 2.0), 'pit', -2)
    for k in range(12):                                                  # a mouth that is a ring of teeth
        a = 2 * pi * k / 12
        crystal(v, (3.3 * cos(a), 8.2 + 2.8 * sin(a), 6.0), (-cos(a), -sin(a), 0.25), 1.8, 0.5, 'bone', 0.6)
    for pts, q, t in (([(0.6, 11.6, 6.6), (5.0, 11.8, 7.4), (8.6, 8.2, 6), (7.2, 3.8, 5), (4.6, 4.4, 5.4), (5.2, 6.2, 5.8)], 1.6, 1), ([(1.6, 11.0, 6.6), (3.4, 9.0, 7.6), (3.0, 4.4, 6.4), (1.2, 1.4, 4.6)], 1.1, 1),
                      ([(8.4, 13, 2.4), (12.6, 13.0, 2.4), (14.6, 9.0, 2.8), (12.2, 6.2, 3), (10.4, 7.8, 3)], 1.5, 1), ([(6, 8, 2), (9.6, 4.2, 2.6), (11.4, 1.4, 3), (9.4, 0.9, 3.4)], 1.2, 1)):
        for s in (1, -1):
            arm(v, [(x * s, y, z) for x, y, z in pts], q, 0.42, 'indigo', 'cup', t * s)
    return v


def minotaur():
    v = muscle(fresh(46), 'rust', 1.2, pipes='rust')
    halo(v, lambda: v.where((-15, 14, -8), (0, 28, 9), lambda x, y, z: ((x + 6.4) / 6.8) ** 2 + ((y - 20.0) / 5.8) ** 2 + (z / 6.8) ** 2 < 1, 'horn', -0.2), 1.6)            # half of him is hide
    coat(v, ['pelt', 'horn'], 130, (2.4, 3.8), (0.6, 0.9), y=(15, 26), where=lambda x, y, z: x < -0.6 and ((x + 6.4) / 6.8) ** 2 + ((y - 20) / 5.8) ** 2 < 1.1)
    P = [(5.4, 6.4), (6.6, 14.6), (-3.0, 15.0), (-2.6, 5.4), (4.0, 5.2), (4.4, 12.8), (-0.8, 13.0), (-0.6, 7.4), (2.4, 7.2), (2.4, 10.8), (1.0, 10.8), (1.0, 9.0)]
    rune(v, [P], 'ember', 0.5, -1.0, sink=True)                          # the labyrinth, cut in it
    rune(v, [P[-4:]], 'hot', 0.36, 0.6)
    for x, y in ((8.2, 16.6), (-5.4, 13.4), (7.6, 9.6), (0.6, 17.2)):
        bolt(v, x, y, 'bronze', 0.6)
    horn(v, [(7.6, 20.6, 1.4), (12.4, 20.0, 2.6), (14.8, 24.4, 3), (13.0, 30.0, 2)], 2.2, 'shell', rings=10)
    z = front(v, 0.4, 18.4) or 6                                         # the ring from his nose
    halo(v, lambda: ring(v, (0.6, 18.4, z + 0.3), (0, 0.2, 1), 1.9, 0.5, 'gold', 1.0), 1.4)
    for back in (False, True):
        halo(v, lambda: cling(v, [(x, 21.6 - 0.02 * (x - 5) ** 2) for x in np.linspace(1, 10.4, 5)], 0.85, 0.85, 'bronze', (0, 0.4), back, rings=8))
    chain(v, [(9.4, 15.4), (8.4, 11.4), (9.2, 8.4)], on=True, size=0.85)
    return v


def monstrosity():
    v = muscle(fresh(47), 'maroon', 1.0, pipes='maroon')
    shards(v, 'maroon', 30, 2.0, 0.55, 'lava', 0.4, seam=0.4, keep=lambda x, y, z: y < 25)
    lines = [[(-7.6, 20.6), (-4.4, 17.6), (-1.6, 14.6), (3, 14.4), (5.2, 11.6), (6.2, 9), (4.4, 2)], [(-1.6, 14.6), (-4.8, 11.4), (-6.8, 8)], [(3, 14.4), (2.6, 18), (3.8, 22)], [(9.4, 18), (8.2, 12)]]
    rune(v, lines, 'lava', 0.8, 1.2, sink=True)
    halo(v, lambda: cord(v, [(2.4, 20, 4.4), (3.6, 24.6, 4.6), (5.6, 27.0, 3.6)], (0.8, 0.5), 'lava', lambda t, x, y, z: 0.6 + sin(t * 20)))
    for s in (1, -1):                                                    # plates of black iron he was built with
        horn(v, [(7.4, 21.4, 1), (11.4, 22.6, 1), (13.4, 27.4, 0)], 2.0, 'maroon', rings=6, lvl=1.0)
        halo(v, lambda: cling(v, [(10.2 * s, 14.4), (7.8 * s, 12.8), (6.8 * s, 9.6)], 1.5, 1.1, 'coal', (0.4, 1.6)))
        bolt(v, 8.4 * s, 13.2, 'iron', 0.7)
        crystal(v, (8.6 * s, 10, 2.4), (1.0 * s, -0.1, 0.5), 3.6, 1.0, 'coal', 1.4)
    for x, y, L in ((4.4, 3.4, 2.6), (-6.6, 8.4, 3.4), (8.2, 12.2, 3.2)):
        drip(v, x, y, L, 0.55, 'lava', 0.8)
    return v


def night_lich():
    v = muscle(fresh(48), 'pale', 1.0, pipes='pale', veins='frost')
    big = [(1, 3), (-4.8, 9.2), (-5.4, 13.4), (-2.2, 15.8), (1, 13), (4.2, 15.8), (7.6, 13.4), (7.0, 9.2), (1, 3)]
    small = [(1, 6.2), (-2.4, 10.2), (-1.9, 12.4), (1, 10), (3.9, 12.4), (4.4, 10.2), (1, 6.2)]
    inner = lambda x, y, z: (y > 4 + 1.1 * np.abs(x - 1)) & (y < 14.6) & (np.abs(x - 1) < 5.6) & (z > 0)
    paint(v, *ALL, inner, 'navy', lambda x, y, z: 0.6 + (v.noise(x, y, z, 2) - 0.5) * 2)
    halo(v, lambda: cling(v, big, 0.85, 0.85, 'aqua', (0.6, 0.6), sink=0.0), 1.6)
    halo(v, lambda: cling(v, small, 0.55, 0.55, 'aqua', (1.8, 1.8), sink=0.0), 1.2)
    for a, b in zip(big[1:8], [(-7.4, 8.4), (-8.6, 14.6), (-3.4, 19), (1, 17.4), (5.4, 19), (10, 14.8), (8.6, 8.0)]):     # script running out of the mark
        cling(v, [a, ((a[0] + b[0]) / 2 + 0.4, (a[1] + b[1]) / 2), b], 0.4, 0.3, 'aqua', (0.6, 0.6))
        v.ball((b[0], b[1], (front(v, *b) or 2)), 0.6, 'aqua', 2)
    folds(v, [(-10.4, 19.4, 1.6), (-6, 21.6, 5), (-1, 21.4, 6.2)], [(-11.4, 11.6, 1.2), (-8.4, 11.6, 4.8), (-6.4, 14.4, 6.2)], 1.0, 'navy', 0.8, 6, 1.0)       # a shred of his mantle
    cord(v, [(-10.4, 19.6, 2.0), (-6, 21.8, 5.4), (-1, 21.6, 6.6)], (0.55, 0.55), 'silver', lambda t, a, b, c: 1.2 * sin(t * 50))
    flame(v, -8.4, 19, 13, 'aqua', 2.3, 1.2, 0.6, 3)
    flame(v, 8.0, 17.4, 11, 'aqua', 1.5, -1, -0.6, 2)
    flame(v, 6.6, 5.0, 8, 'aqua', 1.6, 1, 1.4, 3)
    cluster(v, (9.0, 16, 1), (1, 0.5, 0.3), 5, 1.1, 'frost', 3, 0.5)
    return v


def obsidilith():
    v = muscle(fresh(49), 'obs', 0.0, pipes='obs')
    shards(v, 'obs', 44, 3.4, 0.4, lvl=0.6)
    X = [[(0, 18.6), (4.6, 14), (0, 9.4), (-4.6, 14), (0, 18.6)], [(0, 9.4), (0, 1)], [(4.6, 14), (6.4, 20), (10, 21)], [(-4.6, 14), (-6, 19), (-3.6, 23)], [(0, 6), (-4.4, 8)], [(0, 6), (4, 7.6)], [(4.6, 14), (8.4, 11.6)], [(-4.6, 14), (-8.6, 12)]]
    rune(v, X, 'violet', 0.62, 1.0, sink=True)
    rune(v, [arc(0, 14, 1.7, 0, 360, 16)], 'violet', 0.4, 1.4)
    v.ball((0, 14, front(v, 0, 14) - 0.2), (0.8, 0.8, 0.8), 'violet', 3)
    for x, y in ((0, 18.6), (4.6, 14), (0, 9.4), (-4.6, 14)):
        v.ball((x, y, front(v, x, y)), 0.85, 'violet', 2.6)
    for s in (1, -1):
        cluster(v, (7.6 * s, 17.6, 0), (1 * s, 0.7, 0), 8.4, 1.7, 'obs', 5, 0.55, 1.4)
        cluster(v, (5.4 * s, 8, 0), (1 * s, -0.3, 0.2), 7.4, 1.5, 'obs', 5, 0.55, 1.4)
        cluster(v, (7.4 * s, 13, 3), (1 * s, 0.2, 0.9), 4.2, 1.1, 'violet', 3, 0.5, -0.6)
    cluster(v, (0.4, 21, -1), (0, 1, 0), 10, 1.6, 'obs', 5, 0.35, 1.4)
    return v


def orchid_queen():
    v = muscle(fresh(50), 'orchid', 1.0)
    for x, h, l in ((-8, 10, -2.4), (-4.4, 12, -1.2), (-0.4, 11, 0.2), (4.0, 12, 1.4), (8.6, 9.4, 2.8)):      # petals standing behind like a crown
        halo(v, lambda: leaf(v, (x * 0.6, 17.6, -0.6 - 0.1 * abs(x)), (x + l, 19 + h, -0.4), (1, 0, 0.1), 2.6, 'dusk' if x < -1 else 'orchid', 0.8, 1.2, 0.5, 3.0), 1.2)
    for s in (1, -1):                                                    # wings of the flower
        halo(v, lambda: leaf(v, (0.6 * s, 13.6, 5.6), (11.4 * s, 17.4, 4.0), (0, 1, 0.2), 4.4, 'orchid', 0.6, 1.6, 0.5, 2.2, lambda t: np.sin(pi * t ** 0.9) ** 0.5), 1.6)
        halo(v, lambda: leaf(v, (0.8 * s, 12.4, 6.0), (8.6 * s, 6.0, 4.4), (0.4 * s, 1, 0.2), 2.5, 'orchid', 0.2, 1.0, 0.45, 2.6), 1.6)
        for k in range(5):
            v.ball((3.6 * s + 1.2 * k * s, 14.6 + 0.5 * k + (0.8 if k % 2 else -0.6), 7.4 - 0.45 * k), 0.42, 'plum', -0.8)
    halo(v, lambda: leaf(v, (0.4, 12.4, 6.6), (0.6, 1.6, 6.4), (1, 0, 0), 3.4, 'petal', 0.0, 1.4, 0.55, 2.4, lambda t: 0.35 + 0.65 * np.sin(pi * np.clip(t * 0.9 + 0.08, 0, 1)) ** 0.7), 1.8)    # the lip
    for x in (-1.4, 0.4, 2.2):
        cling(v, [(x * 0.6 + 0.2, 11), (x, 7.4), (x * 0.7 + 0.2, 4.0)], 0.42, 0.28, 'orchid', (0.4, 0.4))
    halo(v, lambda: v.ball((0.4, 14.0, 6.6), (2.1, 2.3, 1.6), 'gold', 0.2), 1.6)
    for s in (1, -1):
        cord(v, [(0.4 + 0.9 * s, 15.6, 7.4), (0.4 + 2.2 * s, 18.4, 8.2), (0.4 + 4.0 * s, 19.8, 7.6)], (0.4, 0.3), 'gold', 1.0)
        v.ball((0.4 + 4.2 * s, 19.9, 7.6), 0.75, 'amber', 1.6)
    vine(v, [(-7.4, 8.6), (-3.4, 5.0), (0.6, 2.4)], 0.65, 'vine')
    for a, b in (((-6.4, 9, 4), (-11.4, 6.6, 5)), ((5.4, 7, 4), (10.4, 5.0, 5)), ((-2.6, 4, 3), (-5.0, 0.8, 5))):
        leaf(v, a, b, (0.2, 1, 0.4), 1.6, 'vine', 1.0, 0.5, 0.45)
    return v


def sandworm():
    v = muscle(fresh(51), 'sand', 0.4, pipes='sand', ears=False)
    seg = lambda x, y, z: (y + 0.22 * x + 0.6 * sin(np.arctan2(z, x) * 2)) / 2.3
    paint(v, *ALL, lambda x, y, z: y < 27, 'sand', lambda x, y, z: -0.6 + 1.8 * (seg(x, y, z) % 1) + 0.9 * (sin(np.arctan2(z, x) * 26) > 0.4))
    relief(v, lambda x, y, z: (seg(x, y, z) % 1 < 0.22) & (y < 26), 1, None, 0.8)
    c = np.array((4.4, 17.0, 4.6))
    halo(v, lambda: cord(v, [(2.4, 15.4, -1), (3.6, 16.4, 3), c + (0.3, 0.2, 2.8)], (5.6, 6.6), 'sand', lambda t, x, y, z: 0.2 + 1.2 * sin(t * 26)), 1.6)
    for R, r, m, l in ((6.1, 1.0, 'sand', 1.4), (5.0, 0.95, 'clay', 0.8), (4.0, 0.8, 'gash', -0.6)):       # lips within lips
        ring(v, c + (0.4, 0.3, 3.4 - 0.25 * (6.1 - R)), (0.12, 0.06, 1), R, r, m, l)
    gul = lambda k: lambda x, y, z: hyp(x - c[0] - 0.4, y - c[1] - 0.3) < k + 0.30 * (z - 4)
    v.cut((-3, 10, 0.4), (13, 25, 14), gul(3.7))
    paint(v, (-3, 10, -1), (13, 25, 9), gul(4.6), 'gash', lambda x, y, z: -3.0 + 0.55 * z)
    paint(v, (-3, 10, -1), (13, 25, 2), gul(4.4), 'pit', -2)
    for R, n, L, z in ((5.1, 17, 2.4, 7.4), (4.4, 11, 1.7, 5.0)):
        for i in range(n):
            a = 2 * pi * (i + 0.5 * (n == 13)) / n
            crystal(v, c + (0.4 + R * cos(a), 0.3 + R * sin(a), z - 4.6), (-cos(a), -sin(a), 0.25), L, 0.58, 'bone', 0.4 if R > 5 else -1.6)
    for k in range(9):
        x, y = -8.6 + 0.9 * k, 21.0 - 2.1 * k
        z = front(v, x, y)
        if z is not None:
            crystal(v, (x, y, z - 0.5), (-0.6, 0.2, 0.8), 2.6, 0.7, 'horn', 1.4)
    for x, y in ((-7, 12), (-3.6, 8), (7.6, 8.6)):
        v.ball((x, y, (front(v, x, y) or 2)), 0.6, 'amber', 0.4)
    return v


def scorched_sentinel():
    v = muscle(fresh(52), 'coal', 0.4, pipes='ash')
    shards(v, 'coal', 40, 2.0, 0.62, 'lava', 1.4, seam=0.2, keep=lambda x, y, z: y < 24)
    rune(v, [[(0, 18), (0.4, 12), (-3.0, 13.6), (-5.6, 14.4), (-9, 12.6)], [(0.4, 12), (5.8, 15), (8, 20)], [(0.4, 12), (1.2, 7), (3.6, 1.6)], [(1.2, 7), (-3, 5.4)], [(5.8, 15), (9.4, 13)]], 'lava', 0.62, 1.4, sink=True)
    for x, y, h, l in ((-8.0, 19, 12, 1), (8.0, 20, 10.6, -1), (-1, 21, 9, 1)):
        flame(v, x, y, h, 'ash', 1.7, l, 0, 2, 0.4)
        flame(v, x * 0.86, y - 0.4, h * 0.4, 'lava', 1.4, -l, 1.4, 2)
    for s in (1, -1):                                                    # his shoulders of slag
        for k in range(3):
            halo(v, lambda: crystal(v, ((7.6 - 0.6 * k) * s, 17.4 - 3.4 * k, 1.6), (1.0 * s, 0.35 - 0.2 * k, 0.5), 5.4 - 0.6 * k, 1.9 - 0.2 * k, 'coal', 1.4))
    for x, y in ((0.4, 12), (5.8, 15), (-5.6, 14.4), (1.2, 7)):
        v.ball((x, y, front(v, x, y)), 0.95, 'lava', 2.8)
    for x, y, L in ((3.4, 3.4, 2.6), (-3, 5.6, 3.0)):
        drip(v, x, y, L, 0.5, 'lava', 1.0)
    return v


def sculptor():
    v = muscle(fresh(53), 'stone', 0.4, pipes='stone', ears=False)
    paint(v, *ALL, lambda x, y, z: np.abs(sin((x - y) * 2.6 + 3 * v.noise(x, y, z, 5))) < 0.12, 'stone', -1.2)              # strokes of the chisel
    halo(v, lambda: v.ball((0, 14, 3.0), (7.8, 7.8, 4.2), 'stone', 0.6), 1.6)
    spiral = [(0.55 * t * cos(t * 1.15), 14 + 0.55 * t * sin(t * 1.15)) for t in np.arange(0.4, 12.8, 0.3)]
    rune(v, [spiral], 'stone', 0.5, -2.2, sink=True)
    for k in range(20):
        a = 2 * pi * k / 20
        bolt(v, 7.6 * cos(a), 14 + 7.6 * sin(a), 'stone', 0.62, 1.8)
    moss = lambda x, y, z: v.noise(x, y, z, 5) + 0.02 * (y - 14) + 0.10 * (v.noise(x, y, z, 1.2) - 0.5) > 0.79
    paint(v, *ALL, moss, 'moss', lambda x, y, z: 0.4 + 2.4 * (v.noise(x, y, z, 0.8) - 0.5))
    ring(v, (0.6, 4.4, 4.6), (0, 0, 1), 1.9, 0.7, 'bronze', 0.8)
    crystal(v, (0.6, 4.4, 2.6), (0, 0, 1), 4.0, 1.8, 'jade', 0.6, 0.5)
    for x, y, r in ((-11, 21, 2.2), (-11.8, 14, 1.6), (-8.6, 5.4, 2.5), (10.4, 9.4, 2.2), (8.6, 3.4, 1.7), (11.6, 17, 1.4)):   # chips that hold on by roots
        for q in (0, 1):
            cord(v, [(x * 0.55, y + 0.4 + q, 1 - 2 * q), (x * 0.8, y + 0.8 - 1.4 * q, 0.6), (x, y, 0.4)], (0.6, 0.4), 'moss' if q else 'wood', lambda t, a, b, c: sin(t * 14))
        v.ball((x, y, 0.4), (r, r * 0.9, r), 'stone', 0.4, rough=0.6)
        paint(v, (x - 3, y, -3), (x + 3, y + 3, 4), lambda a, b, c: b > y + r * 0.45, 'moss', 0.8)
        rune(v, [[(x - 0.7, y - 0.6), (x, y + 0.5), (x + 0.7, y - 0.5)]], 'stone', 0.3, -2)
    for x, y in ((-5, 23), (4, 7), (-3, 7)):
        leaf(v, (x, y, (front(v, x, y) or 2)), (x + 1.4, y - 3.0, (front(v, x, y) or 2) + 1.4), (1, 0.2, 0), 0.9, 'leaf', 0.6, 0.3, 0.4)
    return v


def scylla():
    v = muscle(fresh(54), 'sea', 1.0, pipes='sea')
    scales(v, 'sea', 2.2, 1.9, 0.3, lambda x, y, z: (y < 12) | (x > 2) & (y < 24))

    def coral(p, d, L, r, n):
        p, d = np.array(p, float), unit(d)
        e = p + d * L
        cord(v, [p, (p + e) / 2 + v.rng.uniform(-0.4, 0.4, 3), e], (r, r * 0.75), 'coral', lambda t, a, b, c: -0.6 + 1.0 * t + 1.0 * (v.noise(9 * t + a, b, c, 0.5) > 0.6))
        if n:
            for s in (1, -1):
                q = d + np.array((0.75 * s * d[1], -0.55 * s * d[0], v.rng.uniform(-0.3, 0.3)))
                coral(e if s > 0 else p + d * L * 0.6, q, L * 0.72, r * 0.78, n - 1)
        else:
            v.ball(e, r * 0.95, 'coral', 2.0)
    coral((-5.4, 16.4, 4.0), (-0.5, 1, 0.15), 5.0, 1.15, 3)
    coral((-7.6, 15.4, 3.0), (-1, 0.45, 0.2), 3.6, 0.95, 2)
    rune(v, [[(7.0, 20.6), (2.6, 14.2), (5.2, 13.6), (0.6, 5.4)]], 'amber', 0.6, 1.4, sink=True)                  # her thunder
    rune(v, [[(3.6, 15.6), (0.4, 16.6)], [(5.2, 13.6), (7.8, 11.4)], [(2.6, 9.4), (-0.4, 9.6)]], 'amber', 0.33, 0.4)
    arm(v, [(9.8, 16, 1), (9.4, 10.4, 4.0), (5.4, 5.6, 5.0), (0.6, 2.0, 3.6), (-3.4, 1.4, 3.6), (-4.4, 3.6, 4)], 2.1, 0.5, 'orchid', 'shell', -1)
    arm(v, [(9.0, 12, -1), (12.4, 9.4, 0.6), (13.4, 5.0, 1.4), (11.0, 3.0, 2), (9.6, 4.8, 2.4)], 1.5, 0.42, 'orchid', 'shell', 1)
    for x, y, q in ((-6.4, 12.6, 1.4), (-3.8, 9.8, 1.2), (-8.4, 14.6, 1.1), (-2.0, 13.4, 1.0), (-4.6, 7.0, 0.9)):
        z = front(v, x, y) or 2
        d = unit((x * 0.06, 0, 1))
        p = np.array((x, y, z))
        halo(v, lambda: cord(v, [p - d, p + d * q], (q * 1.2, q * 0.75), 'shell', lambda t, a, b, c: 0.2 + 1.1 * sin(9 * np.arctan2(b, a))), 1.4)
        v.ball(p + d * q * 1.05, q * 0.5, 'pit', -2)
    for x, y in ((3.0, 23.4), (8.6, 22.4), (-1.6, 19.4)):
        v.ball((x, y, (front(v, x, y) or 2)), 0.75, 'petal', 1.6)
    return v


def sea_serpent():
    v = muscle(fresh(55), 'scale', 0.4, pipes='scale')
    scales(v, 'scale', 2.4, 2.0, 0.5)
    body = [(-5.0, 20.4, 5.2), (-9.8, 20.4, 2.2), (-11.6, 15.0, 1), (-8.4, 9.0, 4.4), (-2.0, 5.2, 5.4), (5.0, 6.0, 5.6), (10.0, 10.6, 3.4), (11.2, 16.6, 1.8), (7.4, 20.6, 4.6), (3.2, 18.6, 7.0)]
    halo(v, lambda: cord(v, body, lambda t: 0.6 + 1.5 * math.sin(pi * min(1, t * 0.75 + 0.12)) , 'kelp', lambda t, x, y, z: 0.2 + 0.9 * (sin(t * 150) > 0.2) + 0.7 * y - 1.4 * (z > 0.9) * (np.abs(y) < 0.2)), 1.8, 2)   # the serpent, coiled on it
    C, T = cv.spline(body, 0.4)
    for i in range(6, len(C) - 10, 5):                                   # its crest
        o = unit(C[i] - np.array((0, 13, -2)))
        r = 0.6 + 1.5 * math.sin(pi * min(1, T[i] * 0.75 + 0.12))
        crystal(v, C[i] + o * r * 0.7, o + (0, 0.3, 0.2), 2.2 + r * 0.5, 0.5, 'fin', 0.4)
    h = np.array(body[-1])
    halo(v, lambda: (v.ball(h, (2.3, 1.7, 2.0), 'kelp', 1.0), cord(v, [h, h + (-2.0, -0.8, 1.0), h + (-3.4, -1.4, 1.0)], (1.6, 0.9), 'kelp', 1.0)), 1.6, 2)
    cord(v, [h + (-0.6, -1.1, 2.0), h + (-2.4, -1.7, 1.9), h + (-3.8, -1.8, 1.2)], (0.35, 0.35), 'pit', -2)
    v.ball(h + (-0.6, 0.6, 1.7), 0.62, 'amber', 2.6)
    for s in (1, -1):
        leaf(v, h + (1.0, 0.4, 0.6 * s), h + (4.4, 2.6, 2.2 * s), (0, 1, 0.4), 1.4, 'fin', 1.0, 0.3, 0.4)
    for i in range(6):                                                   # the sail on his back
        a = math.radians(100 - 22 * i)
        e = np.array((3.4 + 11.0 * cos(a), 19 + 12.0 * sin(a), -1.6))
        b = math.radians(100 - 22 * (i + 1))
        f = np.array((3.4 + 11.0 * cos(b), 19 + 12.0 * sin(b), -1.6))
        if i < 5:
            v.fin(e * 0.94 + (0.2, 1, 0), f * 0.94 + (0.2, 1, 0), (3.4, 18, -1.6), 0.9, 'fin', (0.6 + 0.6 * (i % 2), -1.6))
        cord(v, [(3.4, 18, -1.6), (e + (3.4, 18, -1.6)) / 2 + (0.4, 0.4, 0.3), e], (0.8, 0.35), 'kelp', 0.8)
    return v


def tyros():
    v = muscle(fresh(56), 'red', 1.0)
    shards(v, 'red', 34, 1.8, 0.3, keep=lambda x, y, z: y < 19)
    rune(v, [[(0, 13.6), (-4.4, 16.4), (-8, 13.4), (-9, 9)], [(0, 13.6), (4.4, 16.4), (8, 13.4), (8.6, 9)], [(0, 13.6), (0.4, 7), (1.6, 1.6)], [(0.4, 7), (-4, 9), (-5.4, 6.4)], [(0.4, 7), (4.4, 9.4), (6.4, 6.8)], [(-4.4, 16.4), (-5, 19)], [(4.4, 16.4), (5, 19)]], 'lava', 0.55, 1.0, sink=True)
    v.ball((0, 13.6, front(v, 0, 13.6)), 1.3, 'lava', 2.6)
    flame(v, 0, 20, 11, 'fire', 3.2, 1, 0, 3)
    flame(v, -4.6, 20, 8, 'fire', 2.0, -1, 0)
    flame(v, 4.6, 20, 8.6, 'fire', 2.0, 1, 0)
    crown(v, 18.6, 10.2, 'sun', 11, 7.4, gem='hot')
    for s in (1, -1):
        for x, y, h, r in ((7.4, 11, 8, 1.4), (5.0, 6.4, 7.4, 1.2), (3.0, 3.2, 5, 0.9)):
            flame(v, x * s, y, h, 'lava', r, s, 0.6, 2)
        halo(v, lambda: cling(v, [(9.8 * s, 17.4), (6.0 * s, 16.0), (1.6 * s, 17.0)], 0.6, 0.6, 'sun', (0.2, 0.8), rings=10))
    return v


def umvuthi():
    v = fresh(57)
    v.ball((0, 13.4, -0.8), (8.8, 11.0, 6.0), 'ember', 0)
    for k, (r0, r1, n, z, w, ms) in enumerate(((5.6, 15.6, 17, -2.6, 2.3, ('plume', 'ember')), (5.6, 13.2, 15, -0.6, 2.1, ('sun', 'plume')), (5.6, 10.6, 13, 1.4, 1.8, ('ember', 'sun')))):       # three rings of feathers
        for i in range(n):
            a = math.radians(-62 + 304 * (i + 0.5 * (k % 2)) / (n - 0.5))
            c, s = cos(a), sin(a)
            q = r1 * (1.0 if i % 2 else 0.92)
            halo(v, lambda: leaf(v, (r0 * c, 15 + r0 * s, z), (q * c, 15 + q * s, z + 0.6), (-s, c, 0), w, ms[i % len(ms)], -0.2 * k, 0.8, 0.45, 3.0, lambda t: np.sin(pi * np.clip(t * 0.92 + 0.06, 0, 1)) ** 0.6), 1.0)
            if k == 0:
                v.ball((q * 0.88 * c, 15 + q * 0.88 * s, z + 1.0), 0.62, 'jade' if i % 2 else 'coal', 0.4)
    mask = lambda x, y, z: (np.abs(x) < 7.4 - 0.030 * (y - 15) ** 2) & (z < 6.6 - 0.05 * x * x) & (y > 1.0) & (y < 23.6)
    halo(v, lambda: v.where((-9, 1, -2), (9, 24, 9), mask, 'sun', lambda x, y, z: 0.0 + 0.6 * (v.noise(x, y, z, 1.2) - 0.5)), 1.8, 2)
    rune(v, [[(6.4 * s, 12), (5.4 * s, 9), (4.4 * s, 4)] for s in (1, -1)] + [[(3.4 * s, 11.6), (3.0 * s, 8), (2.4 * s, 3)] for s in (1, -1)], 'bronze', 0.42, -1.0, sink=True)
    rune(v, [[(1.8 * s, 20.8), (4.6 * s, 21.4), (6.0 * s, 19.4)] for s in (1, -1)] + [arc(0, 20.2, 3.2, 200, 340, 8)], 'bronze', 0.42, -1.0, sink=True)
    for s in (1, -1):
        v.ball((3.7 * s, 14.6, 5.0), (2.2, 1.5, 1.7), 'pit', -2)
        v.ball((3.7 * s, 14.4, 5.9), (1.3, 0.85, 1.0), 'aqua', 0.6)
        v.ball((3.7 * s, 14.4, 6.8), 0.42, 'pit', -2)
        halo(v, lambda: cord(v, [(0.6 * s, 16.0, 7.2), (3.8 * s, 17.2, 7.0), (7.4 * s, 18.6, 4.4)], (0.9, 0.55), 'sun', 1.2))
        cord(v, [(1.8 * s, 13.0, 6.8), (4.4 * s, 12.4, 6.6), (6.4 * s, 13.4, 5.0)], (0.45, 0.35), 'sun', 1.4)
        for y in (10.4, 8.2, 6.0):
            bolt(v, 4.4 * s, y, 'jade' if y == 8.2 else 'gold', 0.55)
    halo(v, lambda: cord(v, [(0, 17.4, 6.8), (0, 13, 8.2), (0, 8.4, 9.0), (0, 2.2, 6.4)], lambda t: 0.95 + 0.7 * math.sin(pi * min(1, t * 0.9)), 'sun', lambda t, a, b, c: 0.8 + 1.0 * (np.abs(a) < 0.25) - 1.4 * (np.abs(sin(t * 15)) < 0.16)), 1.6)
    ring(v, (0, 20.4, 6.6), (0, 0, 1), 2.1, 0.7, 'gold', 1.2)
    crystal(v, (0, 20.4, 4.2), (0, 0, 1), 5.0, 2.0, 'jade', 0.6, 0.5)
    return v


def petals(v, y0, rows, zk=0.85):
    """Rings of petals opening upward: (how many, foot, reach, height, half width, turn, stuff, light)."""
    for n, r0, r1, h, w, turn, mat, lvl in rows:
        for i in range(n):
            a = 2 * pi * i / n + turn
            c, s = cos(a), sin(a)
            p, t = np.array((r0 * c, y0, r0 * zk * s)), np.array((r1 * c, y0 + h, r1 * zk * s))
            halo(v, lambda: leaf(v, p, t, (-s, 0, c), w, mat, lvl, -1.9 if r1 > 8 else -1.1, 0.55, 1.9, lambda q: np.sin(pi * np.clip(q * 0.94 + 0.05, 0, 1) ** 1.1) ** 0.62, 1.0), 1.0)


def void_blossom():
    v = fresh(58)
    v.ball((0, 8.4, 0), (4.6, 5.6, 4.2), 'dusk', 0)
    cord(v, [(0, 5, 0), (0.4, 2.4, 0), (0.2, 0.4, 0.4)], (2.2, 0.8), 'vine', lambda t, x, y, z: sin(5 * np.arctan2(z, x) + 6 * t))
    petals(v, 5.0, ((11, 2.6, 15.0, 12.6, 3.0, 0.2, 'dusk', 0.8), (10, 2.4, 12.0, 17.0, 3.0, 0.55, 'plum', 0.6), (8, 2.2, 8.2, 21.4, 2.7, 0.25, 'orchid', 0.4)))
    petals(v, 7.0, ((6, 1.4, 4.8, 21.0, 2.0, 0.0, 'orchid', 1.0),))
    v.cut((-4, 12, 1.4), (4, 24, 16), lambda x, y, z: hyp(x, (y - 17.6) * 0.8) < 3.0)               # open in front, to show the light
    v.ball((0, 15.6, 0.4), (3.2, 4.6, 2.8), 'violet', 0.0)
    halo(v, lambda: crystal(v, (0, 12.0, 2.4), (0, 1, 0.1), 11.0, 1.9, 'violet', 2.0, 0.5), 0.4)
    for k in range(7):                                                   # stamens
        a = pi * (0.04 + 0.153 * k)
        e = (4.4 * cos(a), 16.4 + 4.4 * sin(a), 6.4)
        cord(v, [(0.6 * cos(a), 13.4, 3.2), (2.6 * cos(a), 15.4 + 1.4 * sin(a), 5.2), e], (0.38, 0.3), 'violet', 0.4)
        v.ball(e, 0.75, 'violet', 2.8)
    for k in range(5):
        a = 2 * pi * k / 5 + 0.3
        leaf(v, (1.4 * cos(a), 4.6, 1.4 * sin(a)), (9.4 * cos(a), 2.0 + 0.8 * (k % 2), 8.0 * sin(a)), (-sin(a), 0, cos(a)), 1.7, 'vine', 1.0, 0.9, 0.45, 2.4)
    return v


def warborn_aegis():
    v = muscle(fresh(59), 'bronze', 0.8, pipes='bronze')
    for s in (1, -1):
        for k in range(3):                                               # shoulder plates, one over the other
            c = ((7.0 + 0.5 * k) * s, 20.4 - 1.9 * k, 1.4)
            r = 4.7 - 0.3 * k
            halo(v, lambda: v.where((c[0] - 6, c[1] - 1.6, -5), (c[0] + 6, c[1] + 6, 8), lambda x, y, z: ((x - c[0]) / r) ** 2 + ((y - c[1]) / 3.8) ** 2 + ((z - c[2]) / r) ** 2 < 1, 'steel', 1.0), 1.2)
            cord(v, [(c[0] - r * 0.92, c[1] - 0.8, 2.6), (c[0], c[1] - 1.3, r + 1.4), (c[0] + r * 0.92, c[1] - 0.8, 2.6)], (0.5, 0.5), 'gold', 0.4)
        bolt(v, 7.0 * s, 22.0, 'gold', 0.8)
        cluster(v, (7.0 * s, 22.6, 1.4), (0.6 * s, 1, 0.2), 6.4, 1.3, 'aqua', 4, 0.4)
        cluster(v, (6.6 * s, 8.4, 2.0), (1 * s, -0.4, 0.4), 6.0, 1.3, 'aqua', 3, 0.4)
        halo(v, lambda: leaf(v, (9.6 * s, 15.8, 3.6), (-3.6 * s, 0.8, 5.0), (1, 0.6 * s, 0), 0.95, 'silver', 0.0, 0.0, 0.5, 0.01, lambda t: 0.95 - 0.8 * np.clip(t - 0.86, 0, 1) * 7), 1.4)      # two swords crossed behind the shield
        cord(v, [(8.2 * s, 16.8, 3.8), (11.0 * s, 14.2, 3.4)], (0.65, 0.65), 'gold', 0.8)
    shield = lambda k: lambda x, y, z: (np.abs(x) < 5.8 - k) & (y < 18.6 - k + 0.03 * x * x) & (y > 4.0 + 1.3 * k + 0.11 * np.abs(x) ** 2.0)
    halo(v, lambda: v.where((-7, 2, 0), (7, 21, 10), lambda x, y, z: shield(0)(x, y, z) & (z < 8.4 - 0.05 * x * x), 'steel', lambda x, y, z: 1.6 - 1.6 * shield(0.8)(x, y, z)), 1.8, 2)
    v.where((-7, 2, 0), (7, 21, 10), lambda x, y, z: shield(1.5)(x, y, z) & (z < 9.0 - 0.05 * x * x), 'bronze', lambda x, y, z: 0.4 + 0.8 * (v.noise(x * 3, y * 0.4, z, 1.4) - 0.5) - 1.4 * (np.abs(x % 2.2 - 1.1) < 0.16))
    halo(v, lambda: (cling(v, [(0, 16.6), (0, 6.6)], 0.62, 0.5, 'gold', (0.8, 0.8)), cling(v, [(-4.0, 13), (4.0, 13)], 0.62, 0.62, 'gold', (0.8, 0.8))), 1.4)
    ring(v, (0, 13, 9.2), (0, 0, 1), 1.9, 0.55, 'gold', 1.4)
    v.ball((0, 13, 9.0), (1.4, 1.4, 1.2), 'aqua', 1.6)
    for x, y in ((-5.2, 17.4), (5.2, 17.4), (-5.2, 12), (5.2, 12), (-3.4, 6.6), (3.4, 6.6), (0, 17.9), (0, 4.8)):
        bolt(v, x, y, 'gold', 0.55)
    return v


def warden():
    v = muscle(fresh(60), 'teal', 1.0, veins='cyan')
    deep = lambda x, y, z: (np.abs(x) < 6.2 - 0.12 * (16 - y)) & (y < 16.6) & (y > 3) & (z > 0)
    for _ in range(5):
        v.m[_skin(v) & deep(*grid(v))] = 0
    paint(v, *ALL, deep, 'pit', lambda x, y, z: -0.6 + 1.0 * (v.noise(x, y, z, 1.6) > 0.6))
    halo(v, lambda: cord(v, [(0, 16, 3.4), (0.2, 11, 4.0), (0.4, 6, 3.4), (0.6, 1.4, 2.2)], lambda t: 2.0 - 1.1 * t, 'cyan', lambda t, a, b, c: 1.6 - 1.4 * t + 1.1 * sin(t * 22 + 3 * a)), 0.6)      # the souls inside
    for pts in ([(0, 12, 5), (3.0, 9.4, 4.4), (4.6, 5.8, 3)], [(0, 13, 5), (-3.0, 10.4, 4.4), (-4.6, 7.0, 3)], [(0.2, 8, 4.6), (2.6, 5.4, 3.6), (2.8, 2.6, 2.6)], [(0.2, 9, 4.6), (-2.2, 6.4, 3.6), (-2.6, 3.6, 2.4)]):
        cord(v, pts, (0.7, 0.3), 'cyan', 0.8)
    for i, y in enumerate((16.8, 14.0, 11.2, 8.4, 5.8)):
        for s in (1, -1):
            halo(v, lambda: cord(v, [(1.5 * s, y - 1.4, 7.0 - 0.35 * i), ((5.6 - 0.4 * i) * s, y + 0.3, 6.6 - 0.5 * i), ((9.8 - 1.0 * i) * s, y + 2.0, 1.6)], (0.5, 0.85), 'shell', lambda t, a, b, c: 0.6 + 0.9 * b), 1.4)
    for s in (1, -1):                                                    # his feelers
        halo(v, lambda: cord(v, [(4.6 * s, 22, 0), (8.4 * s, 23.4, 0.4), (12.2 * s, 24.8, 0.2), (12.8 * s, 30.6, 0)], (1.9, 0.9), 'teal', lambda t, a, b, c: 0.6 * sin(t * 40) + t))
        for x, y, X, Y in ((8.6, 24, 8.0, 28.4), (10.6, 25, 10.4, 30.4), (12.6, 26.4, 15.2, 29.0), (12.4, 25, 15.4, 25.4)):
            cord(v, [(x * s, y, 0.2), ((x + X) / 2 * s, (y + Y) / 2 + 0.4, 0.6), (X * s, Y, 0.2)], (0.7, 0.4), 'teal', 1.0)
            v.ball((X * s, Y, 0.2), 0.8, 'cyan', 1.6)
        v.ball((12.8 * s, 30.4, 0), 1.0, 'cyan', 1.6)
    halo(v, lambda: v.ball((0, 20.4, 3.4), (4.8, 4.2, 3.8), 'sea', 0.2), 1.6)
    rune(v, [[(-3, 21.4), (-1, 19.6)], [(3, 21.4), (1, 19.6)], [(0, 23.4), (0, 20.8)], [(-2.4, 18.4), (0, 17.6), (2.4, 18.4)]], 'cyan', 0.36, 0.4)
    for x, y in ((-8.6, 19), (8.6, 18.6), (-9.6, 15.6), (9.4, 15), (-7.6, 11.6), (7.8, 11.4), (-5, 24), (5, 23.6)):
        v.ball((x, y, (front(v, x, y) or 1)), 0.75, 'cyan', 0.6)
    return v


def wroughtnaut():
    v = muscle(fresh(61), 'steel', 0.0, pipes='steel')
    helm = lambda x, y, z: ((x / 9.6) ** 2 + ((y - 14) / 10.6) ** 2 + (z / 7.2) ** 2 < 1) & (y > 1 + 0.1 * np.abs(x))
    v.where((-12, 1, -8), (12, 25, 9), helm, 'horn', lambda x, y, z: 0.2 + (v.noise(x * 0.5, y * 3, z, 2) - 0.5) * 2)
    paint(v, *ALL, lambda x, y, z: helm(x, y, z) & (v.noise(x, y, z, 3) > 0.62), 'rust', 0.2)
    for x in (-6.4, -3.2, 3.2, 6.4):                                     # plates of the visor
        relief(v, lambda a, y, z: (np.abs(a - x * (0.4 + 0.045 * y)) < 0.32) & (y < 12.4) & (z > 0), 2, None, 1.4)
    relief(v, lambda x, y, z: np.abs(y - 21 + 0.05 * x * x) < 0.3, 1, None, 1.2)
    halo(v, lambda: cord(v, [(0, 25.4, -2), (0, 22, 5.0), (0, 17, 7.8), (0, 11, 8.2), (0, 8.4, 7.4)], (1.3, 1.0), 'steel', lambda t, a, b, c: 1.4 + 0.8 * (np.abs(a) < 0.25)), 1.6)
    halo(v, lambda: cord(v, [(-9.8, 16.2, 1), (-5.4, 17.4, 6.4), (0, 17.0, 8.0), (5.4, 17.4, 6.4), (9.8, 16.2, 1)], (1.15, 1.15), 'steel', lambda t, a, b, c: 1.0 + 0.8 * b), 1.6)
    for x in (-8, -5.6, -3, 3, 5.6, 8):
        bolt(v, x, 17.2, 'gold', 0.6)
    slot = lambda x, y, z: (np.abs(np.abs(x) - 4.4) < 2.9) & (np.abs(y - 14.0 - 0.12 * (np.abs(x) - 4.4)) < 1.15)
    v.cut((-8, 12, 3.6), (8, 17, 12), slot)
    paint(v, (-8, 12, 1), (8, 17, 12), slot, 'pit', -2)
    for s in (1, -1):
        v.ball((4.0 * s, 13.9, 3.9), (1.5, 0.7, 1.0), 'hot', 1.8)
        v.ball((4.0 * s, 13.9, 4.6), (0.7, 0.4, 0.6), 'amber', 3)
        rune(v, [[(2.6 * s, 10.6), (2.2 * s, 5.4)], [(5.2 * s, 10.8), (4.4 * s, 5.8)]], 'lava', 0.6, 0.8, sink=True)     # the furnace behind the breaths
        rune(v, [[(7.2 * s, 19.6), (5.6 * s, 22.6)], [(8.4 * s, 12.4), (7.2 * s, 8)]], 'horn', 0.4, -1.6, sink=True)
        ring(v, (8.4 * s, 18.4, 1.6), (1 * s, 0, 0.3), 2.0, 0.7, 'gold', 0.4)
    horn(v, [(8, 18.4, 1.4), (12.6, 18.0, 2.4), (15.0, 23, 2.4), (13.0, 29.4, 1)], 2.3, 'shell', rings=11)
    halo(v, lambda: cling(v, [(-6.4, 5.4), (0, 3.4), (6.6, 5.4)], 0.9, 0.9, 'steel', (0.6, 0.6)), 1.4)
    return v


def yeti():
    v = muscle(fresh(62), 'snow', 0.8, pipes='snow')
    coat(v, ['snow', 'snow', 'snow', 'smoke'], 380, (3.6, 6.0), (0.6, 1.05), flow=1.2)
    for p, d, L, r in (((-7.2, 18, 2.6), (-0.6, 0.8, 0.45), 8, 1.4), ((-5.6, 17, 3), (-0.3, 1, 0.6), 7, 1.3), ((5.4, 8, 3), (0.8, 0.7, 0.6), 8, 1.5), ((2.6, 5, 3), (0.5, -0.6, 0.7), 7, 1.4), ((7, 11.6, 2.4), (1, 0.6, 0.4), 7, 1.3)):
        cluster(v, p, d, L, r, 'ice', 7, 0.6)
    for s in (1, -1):                                                    # what looks out of the fur
        v.ball((3.0 * s + 0.6, 15.6, 6.2), (1.5, 1.0, 1.4), 'pit', -2)
        v.ball((3.0 * s + 0.6, 15.5, 7.3), (0.8, 0.55, 0.7), 'ice', 2.6)
        halo(v, lambda: cord(v, [(1.0 * s + 0.6, 15.8, 7.4), (3.2 * s + 0.6, 17.2, 7.8), (6.0 * s + 0.6, 17.4, 6.2)], (1.0, 0.5), 'snow', 1.0), 1.4)
    horn(v, [(5.4, 21.4, 2.4), (8.6, 24.4, 3.4), (9.8, 28.6, 2.6)], 1.3, 'smoke', rings=7, lvl=-1.4)
    for x, L in ((-3.4, 3.2), (-1.4, 4.6), (4.4, 3)):
        crystal(v, (x, 4.6, 5), (0, -1, 0.1), L, 0.7, 'frost', 0.6)
    return v


def cavaleiro():
    """The Oathless: a heart nailed shut in his own breastplate, split by the sword he swore on; the fire of the tower is what still beats in it."""
    v = muscle(fresh(70), 'maroon', 0.9, pipes='steel', veins='black')
    plate = lambda x, y, z: (((x + 0.4) / 9.9) ** 2 + ((y - 14.6) / 8.2) ** 2 + (z / 7.4) ** 2 < 1) & (z > -1.6 - 0.1 * y) & (y > 8.0 + 0.16 * np.abs(x + 0.4))
    v.where((-12, 4, -4), (12, 25, 9), plate, 'steel', lambda x, y, z: 0.1 + 1.5 * (np.abs(x + 0.4) < 0.5) + (v.noise(x * 0.6, y * 2.4, z, 2) - 0.5) * 1.6)
    paint(v, *ALL, lambda x, y, z: plate(x, y, z) & (v.noise(x + 20, y, z, 2.6) > 0.64), 'rust', 0.2)
    for k in range(3):                                                   # the lames of the belly, one under the other, the last one torn
        y = 8.6 - 2.5 * k
        w = 7.4 - 1.7 * k
        halo(v, lambda: cling(v, [(-w, y + 1.5), (-w * 0.5, y + 0.2), (0.4 - 0.5 * k, y - 0.7), (w * 0.5, y + 0.2), (w * (0.95 if k < 2 else 0.35), y + 1.4)], 1.35 - 0.12 * k, 1.25 - 0.12 * k, 'steel', (0.2, 0.7), sink=0.2), 1.6)
    crack = [[(0.6, 20.6), (-0.8, 17.2), (1.4, 14.4), (-0.6, 11.4), (0.8, 8.6), (0.0, 4.4), (-0.4, 2.2)], [(-0.8, 17.2), (-3.8, 15.6), (-5.0, 13.0), (-7.6, 12.0)], [(1.4, 14.4), (4.4, 13.4), (5.8, 10.8)], [(-0.6, 11.4), (-3.0, 9.4)], [(0.8, 8.6), (3.4, 6.6)]]
    for w in (1.0, 0.7):
        v.m[_skin(v) & np.any([way(c, w, 1.0)(*grid(v)) for c in crack], 0)] = 0
    rune(v, crack, 'lava', 0.62, 0.9, sink=True)
    for s in (1, -1):                                                    # shoulder guards, with the gold of the order worn off
        for k in range(3):
            c, r = ((8.0 + 0.9 * k) * s, 21.2 - 2.1 * k, 1.0), 4.3 - 0.35 * k
            halo(v, lambda: v.where((c[0] - 5, c[1] - 1.4, -5), (c[0] + 5, c[1] + 5, 7), lambda x, y, z: ((x - c[0]) / r) ** 2 + ((y - c[1]) / 3.4) ** 2 + ((z - c[2]) / r) ** 2 < 1, 'steel', lambda x, y, z: 0.9 - 0.8 * (v.noise(x, y, z, 1.6) > 0.6)), 1.3)
            cord(v, [(c[0] - r * 0.9, c[1] - 0.6, 2.4), (c[0], c[1] - 1.0, r + 1.0), (c[0] + r * 0.9, c[1] - 0.6, 2.4)], (0.45, 0.45), 'gold', lambda t, a, b, e: -0.4 + 1.2 * np.sin(t * 9))
    halo(v, lambda: chain(v, [(-9.6, 18.4), (-4.0, 15.4), (1.4, 12.2), (6.4, 9.4)], 'steel', 0.92, on=True), 1.2)     # the oath, on a chain, broken
    for p in ([(6.4, 9.4, 5.0), (8.4, 7.2, 4.8), (9.0, 4.0, 4.4)],):
        chain(v, p, 'steel', 0.9)
    d = unit((-0.42, -1.0, 0.0))                                         # the sword, driven in from above and out below
    a = np.array((7.6, 27.0, 6.6))
    tip = a + d * 27
    halo(v, lambda: leaf(v, a, tip, (1, -0.42, 0), 1.75, 'silver', -0.3, 0.0, 0.62, 0.01, lambda t: 0.95 - 0.85 * np.clip(t - 0.86, 0, 1) * 7, mid=-1.6), 1.8)
    cord(v, [a + d * 4, a + d * 16], (0.34, 0.30), 'lava', 1.2)
    for q, L in ((6.0, 1.7), (11.0, 1.2), (15.5, 1.5)):                  # notches in the edge
        v.ball(a + d * q + np.array((1.9, -0.8, 0.2)) * (1 if q != 11 else -1), (0.8, 0.5 * L, 1.0), 'black', -0.6)
    e = np.array((0.92, -0.39, 0))
    halo(v, lambda: cord(v, [a - e * 4.8 + (0, 1.1, 0.2), a - e * 2.2, a, a + e * 2.2, a + e * 4.8 + (0, 1.1, 0.2)], lambda t: 0.85 + 0.35 * abs(2 * t - 1), 'gold', lambda t, x, y, z: 0.2 + y), 1.6)
    cord(v, [a - d * 0.6, a - d * 4.6], (0.72, 0.62), 'black', lambda t, x, y, z: 1.0 + 1.5 * np.sin(t * 34))
    v.ball(a - d * 5.0, (1.15, 1.15, 1.0), 'gold', 1.0)
    v.ball(a - d * 5.0 + (0, 0, 0.9), 0.55, 'lava', 2.4)
    x, y = -4.6, 15.6
    z = (front(v, x, y) or 6) + 0.3
    halo(v, lambda: v.where((x - 3, y - 3, z - 2), (x + 3, y + 3, z + 2), lambda q, w, c: (np.hypot(q - x, w - y) < 2.5) & (np.abs(c - z) < 0.75) & ~((np.abs((q - x) * 0.8 + (w - y) - 0.5 * np.sin((q - x) * 2.4)) < 0.4)), 'gold', lambda q, w, c: 0.5 + 1.2 * (np.abs(np.hypot(q - x, w - y) - 2.1) < 0.4) - 1.6 * (np.abs(q - x) < 0.4)), 1.6)
    for s, h in ((-5.4, 4.2), (-3.0, 5.4), (-6.8, 3.0)):
        flame(v, s, 22.6 if s > -6 else 21.8, h, 'lava', 1.1, 0.8, 1.2, 1, -0.2)
    return v


def sineiro():
    """The Drowned Ringer: the heart grew into the mouth of his bell, and the tongue of it is what beats. Cracked bronze, weed, barnacles, and the light from under the water."""
    v = muscle(fresh(71), 'teal', 1.0, pipes='teal', veins='aqua')
    zk, top = 0.84, 20.4
    prof = lambda y: 7.4 * np.clip((top + 1.2 - y) / 3.0, 0, 1) ** 0.5 + 1.3 + 0.16 * np.clip(17 - y, 0, 99) + 3.3 * np.clip((9.4 - y) / 5.4, 0, 1) ** 1.6      # shoulder, waist, lip
    R = lambda x, z: np.hypot(x - 0.2, z / zk)
    jag = lambda y: 1.7 + 0.16 * np.abs(y - 11) + 1.3 * (np.abs(((y * 0.42) % 1) - 0.5) * 2 - 0.5)
    bite = lambda x, y, z: (x > jag(y)) & (x < 9.6 - 0.5 * jag(y)) & (z > 0) & (y < 16.6 - 0.5 * np.abs(x - 5.0)) & (y > 6.6)          # a piece of it is gone: there the heart shows
    x, y, z = grid(v)
    out = (y < top) & (R(x, z) > prof(y) - 0.2) & ~((y > top - 1.0) & (R(x, z) < 6))
    v.m[out] = 0
    v.m[(y > 3.4) & (y < 5.6) & (R(x, z) > 3.4)] = 0
    bands = lambda y: (np.abs(y - 17.6) < 0.45) | (np.abs(y - 16.4) < 0.3) | (np.abs(y - 8.0) < 0.45) | (np.abs(y - 6.8) < 0.3) | (y < 4.6)
    furrow = lambda y: (np.abs(y - 17.0) < 0.3) | (np.abs(y - 7.4) < 0.3) | (np.abs(y - 5.0) < 0.3)
    bell = lambda x, y, z: (y > 3.6) & (y < top + 0.8) & (R(x, z) < prof(y) + 0.5 + 0.45 * bands(y)) & ((R(x, z) > prof(y) - 1.3) | (y > top - 0.9)) & ~bite(x, y, z)
    v.where((-15, 3, -13), (15, 22, 13), bell, 'bronze', lambda x, y, z: -0.2 + 1.5 * (v.noise(x, y * 1.4, z, 2.6) - 0.5) + 1.2 * bands(y) - 1.6 * furrow(y))
    green = lambda x, y, z: (R(x, z) > prof(y) - 0.8) & (y < top + 1) & (v.noise(x * 1.5, y * 0.42, z * 1.5, 2.6) + 0.018 * (12 - y) + 0.10 * furrow(y) > 0.60)
    paint(v, *ALL, lambda x, y, z: green(x, y, z) & (v.m[v._box(*ALL)[0]] == ID['bronze']), 'scale', lambda x, y, z: 0.9 + 1.8 * (v.noise(x, y, z, 1.0) - 0.5) - 1.0 * furrow(y))      # verdigris that ran down
    near = grid(v)
    lip = bite(*near)
    lip = np.any([np.roll(lip, s, a) for a in (0, 1) for s in (1, -1)], 0) & ~lip & (v.m == ID['bronze']) & (near[2] > 0)
    v.m[lip], v.l[lip] = ID['brass'], 1.6                                # where it broke the metal is still clean
    rune(v, [[(4.4, 16.4), (3.0, 18.2), (4.0, 19.8)], [(1.2, 8.4), (-1.4, 9.8), (-2.2, 12.2), (-4.2, 13.0)], [(-1.4, 9.8), (-3.4, 8.6)]], 'aqua', 0.40, 0.2, sink=True)
    for x0 in (-6.6, -3.6):                                              # letters cast around the waist
        rune(v, [[(x0 - 0.8, 13.0), (x0 - 0.8, 15.4), (x0 + 0.6, 14.8), (x0 - 0.6, 14.2)], [(x0, 14.2), (x0 + 0.8, 13.0)]], 'bronze', 0.34, -2.2, sink=True)
    for x, y, r in ((5.0, 12.4, 1.5), (4.2, 9.0, 1.0), (7.0, 10.4, 0.9)):   # what beats in there has its own light
        z = front(v, x, y)
        if z is not None:
            halo(v, lambda: v.ball((x, y, z), (r, r, 0.9), 'aqua', 1.4), 1.2)
    halo(v, lambda: cord(v, [(0.4, 7, 0), (0.8, 4.0, 1.4), (1.4, 2.4, 2.0)], (1.3, 1.2), 'steel', 0.6), 1.2)
    halo(v, lambda: v.ball((1.5, 2.1, 2.2), (3.2, 2.6, 3.0), 'steel', lambda x, y, z: 0.2 + 1.2 * (np.abs(y - 2.1) < 0.35)), 1.6)      # the tongue
    chain(v, [(-2.0, 21.8, 5.4), (-7.4, 20.2, 7.0), (-10.4, 15.6, 6.6), (-9.6, 11.0, 8.0), (-4.8, 8.6, 10.6), (0.6, 8.6, 11.0), (4.6, 7.4, 10.8), (9.4, 8.4, 8.4), (12.0, 11.6, 4.4)], 'steel', 1.15)
    for x, y, q in ((-9.0, 7.0, 1.5), (-6.4, 6.2, 1.1), (-10.4, 5.4, 1.0), (7.8, 18.6, 1.4), (5.6, 19.6, 1.0), (9.4, 5.6, 1.3), (-7.2, 18.4, 1.0)):       # barnacles: a small ribbed cone each
        z = front(v, x, y)
        if z is None:
            continue
        d, p = unit((x * 0.09, 0.25, 1)), np.array((x, y, z))
        halo(v, lambda: cord(v, [p - d * 1.0, p + d * q * 0.8], (q * 1.25, q * 0.45), 'shell', lambda t, a, b, e: -1.4 + 2.0 * t + 1.2 * sin(7 * np.arctan2(b, a))), 1.4)
        v.ball(p + d * q * 1.1, 0.34, 'black', -1)
    for x, y, L in ((-4.6, 19.8, 7), (9.0, 17.0, 8), (-12.0, 5.0, 4.2), (-5.4, 4.6, 4.0), (6.4, 4.6, 3.6), (0.4, 19.4, 4.4)):        # weed hanging from it
        z = front(v, x, y) or 2
        for k in (-0.8, 0.6):
            halo(v, lambda: cord(v, [(x + k, y, z + 0.2), (x + k * 1.9 + 0.4, y - L * 0.35, z + 0.9), (x + k * 0.6 - 0.5, y - L * 0.7, z + 1.1), (x + k * 1.6, y - L * (1 if k > 0 else 0.8), z + 1.0)], lambda t: 0.62 * (1 - 0.6 * t) + 0.12 * sin(t * 26), 'moss', lambda t, a, b, e: -2.2 + 2.0 * t), 1.0)
    for x, y, L in ((4.6, 7.0, 3.0), (-2.6, 4.4, 2.6), (11.0, 4.6, 2.2)):
        drip(v, x, y, L, 0.5, 'aqua', 0.8)
    return v


def coroado():
    """The Crowned of Winter: black pelt parted over a winter that never ended, the ribbons with the names of a village tied to its antlers."""
    v = muscle(fresh(72), 'black', 0.9, pipes='black')
    hole = lambda k: lambda x, y, z: ((x - 0.6) / (5.3 * k)) ** 2 + ((y - 11.6) / (6.4 * k)) ** 2 < 1 + 0.25 * (v.noise(x, y, z, 2.0) - 0.5)
    coat(v, ['black', 'black', 'pelt', 'steel'], 430, (3.8, 6.4), (0.6, 1.05), where=lambda x, y, z: not (hole(0.94)(x, y, z) and z > 0), flow=0.9, lvl=(-1.2, 2.3))
    for _ in range(4):
        v.m[_skin(v) & hole(0.94)(*grid(v)) & (grid(v)[2] > 0)] = 0
    paint(v, *ALL, lambda x, y, z: hole(1.0)(x, y, z) & (z > 0), 'navy', -1.0)
    for k, (x, y, d, L, r) in enumerate(((0.6, 11.0, (0.10, 0.5, 1), 7.4, 2.5), (-1.9, 9.0, (-0.55, -0.2, 1), 5.4, 1.7), (3.1, 9.4, (0.6, -0.1, 1), 5.4, 1.7), (-1.5, 13.8, (-0.5, 0.7, 1), 5.0, 1.6), (2.9, 14.0, (0.5, 0.7, 1), 5.0, 1.5), (0.7, 7.0, (0.05, -0.7, 1), 4.8, 1.5))):
        z = (front(v, x, y) or 0) - 0.8
        halo(v, lambda: crystal(v, (x, y, z), d, L, r, 'ice' if k else 'aqua', 0.3 + 0.8 * (k == 0)), 1.1)
    for s in (1, -1):                                                    # ribs closed over the winter, as fingers
        for k in range(4):
            y = 16.6 - 3.1 * k
            o = 7.6 - 0.75 * k
            halo(v, lambda: cord(v, [(0.6 + o * s, y + 1.2, 2.6), (0.6 + (o - 0.9) * s, y + 0.5, 6.6), (0.6 + (o - 3.9) * s, y - 0.5, 8.0)], lambda t: 0.95 * (1 - 0.62 * t), 'bone', lambda t, a, b, c: 0.2 + 1.0 * t + 0.7 * b), 1.5)
    ruff = [(-9.0, 18.4), (-5.4, 19.6), (0.4, 19.0), (5.8, 19.6), (9.2, 18.2)]                # the pale mane
    C, _ = cv.spline([(x, y, 0) for x, y in ruff], 0.62)
    for j in range(3):
        for i, (x, y, _z) in enumerate(C):
            z = front(v, x, y - j * 0.9)
            if z is None:
                continue
            q, w = v.rng.uniform(-0.8, 0.8), v.rng.uniform(3.4, 5.6)
            halo(v, lambda: cord(v, [(x, y + 1.4 - j * 0.9, z - 0.3), (x + q * 0.5, y - w * 0.4 - j * 0.9, z + 1.3), (x + q, y - w * (0.72 if abs(x - 0.6) < 4 else 1.0) - j * 0.9, z + 0.8)], lambda t: 0.72 * (1 - 0.75 * t), 'silver', lambda t, a, b, c: -2.2 + 2.9 * t), 0.5)
    tine = lambda P, a, b: halo(v, lambda: cord(v, P, lambda t: a + (b - a) * t, 'wood', lambda t, x, y, z: -0.2 + 2.0 * t ** 2 + 0.7 * np.sin(7 * np.arctan2(z, x)) * (t < 0.8)), 1.2)
    for s in (1, -1):                                                    # the antlers, and a tine broken on one side
        tine([(3.4 * s, 20.6, 0), (6.6 * s, 23.4, 0.6), (11.0 * s, 24.6, 1.4), (14.4 * s, 28.0, 1.2), (14.2 * s, 31.4, 0.6)], 1.55, 0.5)
        tine([(6.4 * s, 23.2, 0.6), (7.0 * s, 27.2, 1.6), (5.6 * s, 31.2, 1.8)], 1.0, 0.36)
        tine([(10.4 * s, 24.4, 1.2), (10.6 * s, 28.0, 2.0), (9.6 * s, 31.2 if s > 0 else 29.0, 2.0)], 0.95, 0.36 if s > 0 else 0.7)
        tine([(12.8 * s, 26.0, 1.2), (15.2 * s, 24.4, 2.4), (15.4 * s, 22.0, 2.8)], 0.8, 0.34)
        crystal(v, (14.2 * s, 30.2, 0.6), (-0.05 * s, 1, 0), 1.6, 0.7, 'ice', 1)
        for x, y, L in ((8.6, 23.4, 2.6), (12.0, 24.8, 2.2)):
            crystal(v, (x * s, y, 1.2), (0, -1, 0.05), L, 0.62, 'ice', 0.6)
    for x, y, L, m in ((-9.4, 24.0, 10.5, 'red'), (-12.6, 25.6, 7.4, 'maroon'), (9.2, 24.0, 8.0, 'maroon'), (11.8, 24.9, 11.0, 'red'), (6.2, 22.8, 6.0, 'red')):        # the names
        z = 2.6 + 0.05 * abs(x)
        halo(v, lambda: cord(v, [(x - 0.7, y - 0.4, 1.0), (x, y - 0.9, z), (x + 0.7, y - 0.3, 1.0)], (0.7, 0.7), m, 1.2), 1.0)
        halo(v, lambda: leaf(v, (x, y - 0.6, z), (x + 0.9 * (1 if x > 0 else -1), y - L, z + 1.4), (1, 0.05, 0.25), 1.0, m, 0.4, 0.9, 0.42, 1.6, lambda t: 0.92 - 0.5 * (t > 0.93), notch=0.1), 1.3)
    x, y, z = 0.6, 21.0, (front(v, 0.6, 21.0) or 4) + 0.6                 # the small bell of the village
    halo(v, lambda: v.where((x - 2.4, y - 2.4, z - 2.4), (x + 2.4, y + 2.4, z + 2.6), lambda a, b, c: np.hypot(a - x, c - z) < 1.0 + 0.34 * np.clip(y + 1.6 - b, 0, 9) ** 0.9 * (b > y - 1.9) - 9.0 * (b < y - 1.9) - 9.0 * (b > y + 1.5), 'brass', lambda a, b, c: 0.6 + 1.0 * (b < y - 1.3)), 1.6)
    v.ball((x, y - 2.2, z), 0.62, 'brass', -0.6)
    for x, y, r in ((-5.0, 22.6, 1.8), (5.0, 22.6, 1.7), (-9.6, 21.6, 1.4), (9.8, 21.2, 1.4), (-7.6, 13.8, 1.0), (8.2, 12.6, 1.0)):        # snow that settled and never left
        v.ball((x, y, 1.2), (r * 1.4, r * 0.6, r * 1.3), 'snow', 1.0, rough=0.5)
    for x, L in ((-3.0, 3.0), (-0.6, 4.2), (2.6, 2.8)):
        crystal(v, (x, 4.4 - 0.2 * abs(x), 3.4), (0, -1, 0.1), L, 0.66, 'ice', 0.6)
    return v


def espantalho():
    """The Watcher of the Field: a bundle of straw tied in the shape of a heart inside a sack that was mended too many times; what was sown in it took root."""
    v = muscle(fresh(73), 'sand', 0.0, pipes=None)
    sack = lambda x, y, z: (y < 20.4) & (v.noise(x + 9, y, z, 5.0) < 0.94)
    weave = lambda x, y, z: 0.5 * np.sign(np.sin(x * 3.1 + 0.3 * y)) * np.sign(np.sin(y * 3.1)) - 0.5 + 1.8 * (v.noise(x, y, z, 4.0) - 0.5)
    v.where((-15, 1, -11), (15, 27, 11), lambda x, y, z: v.m[v._box((-15, 1, -11), (15, 27, 11))[0]] > 0, 'pelt', weave)
    paint(v, *ALL, lambda x, y, z: v.noise(x + 31, y, z, 4.2) > 0.63, 'stone', lambda x, y, z: weave(x, y, z) - 0.2)          # patches of another cloth
    tear = [(2.6, 19.4), (0.4, 16.6), (2.2, 13.4), (-0.8, 10.4), (0.8, 7.2), (0.2, 4.6)]
    for w in (2.1, 1.6, 1.2):
        v.m[_skin(v) & way(tear, w, 0.5)(*grid(v))] = 0
    paint(v, *ALL, way(tear, 2.3, 0.5), 'pit', -1.5)
    rune(v, [tear], 'lava', 0.75, 0.9)
    for k in range(60):                                                  # straw that comes out of the tear
        t = v.rng.uniform(0.02, 0.98)
        i = min(int(t * 5), 4)
        x = tear[i][0] + (tear[i + 1][0] - tear[i][0]) * (t * 5 - i)
        y = tear[i][1] + (tear[i + 1][1] - tear[i][1]) * (t * 5 - i)
        s = 1 if k % 2 else -1
        z = (front(v, x + 2.4 * s, y) or 4)
        q = v.rng.uniform(1.6, 4.2)
        cord(v, [(x + 1.7 * s, y, z - 1.4), (x + 2.2 * s, y - 0.2, z + 0.4), (x + (1.9 + q) * s, y - q * v.rng.uniform(0.2, 1.1), z + v.rng.uniform(0.6, 1.9))], (0.36, 0.28), 'sun' if k % 3 else 'sand', lambda t, a, b, c: -0.8 + 1.8 * t)
    for k in range(6):                                                   # the stitches that gave way, and those that hold
        y = 18.0 - 2.5 * k
        x = float(np.interp(y, [q[1] for q in tear[::-1]], [q[0] for q in tear[::-1]]))
        za, zb = front(v, x - 3.1, y + 0.4) or 5, front(v, x + 3.1, y - 0.5) or 5
        if k in (1, 3, 4):
            halo(v, lambda: cord(v, [(x - 3.2, y + 0.5, za - 0.3), (x - 1.4, y + 0.3, za + 1.1), (x + 1.4, y - 0.2, zb + 1.1), (x + 3.2, y - 0.5, zb - 0.3)], (0.48, 0.48), 'bone', lambda t, a, b, c: -0.4 + b), 1.4)
        else:
            halo(v, lambda: cord(v, [(x - 3.2, y + 0.5, za - 0.3), (x - 2.2, y - 0.2, za + 1.2), (x - 2.6, y - 1.9, za + 1.4)], (0.46, 0.3), 'bone', -0.4), 1.2)
    for y, r, back in ((21.6, 0.62, 0), (20.6, 0.62, 0), (21.6, 0.62, 1), (20.6, 0.62, 1)):                # the rope around its neck
        halo(v, lambda: cling(v, [(-10.4, y - 1.2), (-5, y + 0.5), (0.4, y - 1.6), (5.4, y + 0.2), (10.6, y - 1.6)], r, r, 'wood', (0.0, 1.4), bool(back), rings=16), 1.5)
    for k in range(90):                                                  # the sheaf above it
        a, q = v.rng.uniform(0, 2 * pi), v.rng.uniform(0, 1) ** 0.5
        x, z = 4.6 * q * cos(a) + 0.4, 3.4 * q * sin(a)
        h = v.rng.uniform(3.0, 6.6) * (1.1 - 0.35 * q)
        ear = k % 4 == 0
        P = [(x * 0.8, 20, z * 0.8), (x * 1.15, 20 + h * 0.5, z * 1.2), (x * 1.9 + v.rng.uniform(-0.6, 0.6), 20.6 + h, z * 1.7)]
        cord(v, P, (0.42, 0.30), 'sand' if k % 3 else 'sun', lambda t, a_, b, c: -1.6 + 2.6 * t)
        if ear:
            e = np.array(P[-1])
            cord(v, [e - (0, 0.6, 0), e + (0.25 * x / 3, 2.2, 0.1)], (0.72, 0.34), 'sun', lambda t, a_, b, c: 0.2 + 1.2 * np.sin(t * 20))
    up = np.array((0.36, 1.0, 0.02))                                     # the stake it was nailed to, from below to above, and its arm
    halo(v, lambda: cord(v, [(-11.6, 3.0, -4.6), (-2, 14, -7.4), (9.6, 29.6, -4.6)], (1.25, 1.1), 'wood', lambda t, x, y, z: -0.6 + 0.9 * np.sin(5 * np.arctan2(z, x)) + 0.4 * np.sin(t * 40)), 1.0)
    halo(v, lambda: cord(v, [(-14.2, 20.4, -2.4), (-8, 18.4, -5.0), (6, 13.4, -7.0), (14.4, 11.4, -2.6)], (1.0, 0.85), 'wood', lambda t, x, y, z: -0.3 + 0.9 * np.sin(5 * np.arctan2(z, x)) + 0.4 * np.sin(t * 40)), 1.0)
    out = lambda x, y: np.hypot(x - 1.0, y - 15.2)                       # the sickle that hugs it: one circle less another
    inn = lambda x, y: np.hypot(x + 1.3, y - 17.6)
    deep = lambda x, y: 8.3 - 0.030 * (x - 2) ** 2 - 0.016 * (y - 13) ** 2
    blade = lambda x, y, z: (out(x, y) < 13.0) & (inn(x, y) > 12.4) & (y < 21.5) & (np.abs(z - deep(x, y)) < 0.75)
    halo(v, lambda: v.where((-14, 1, -2), (16, 23, 12), blade, 'steel', lambda x, y, z: 0.2 + 2.6 * (inn(x, y) < 13.1) - 1.2 * (out(x, y) > 12.4) + 1.2 * (v.noise(x, y, z, 2.2) - 0.5)), 1.8)
    paint(v, *ALL, lambda x, y, z: (v.m[v._box(*ALL)[0]] == ID['steel']) & (inn(x, y) > 13.3) & (v.noise(x, y, z, 2.0) > 0.62), 'rust', 0.8)
    halo(v, lambda: cord(v, [(13.0, 19.8, 4.6), (13.2, 23.4, 4.4), (12.0, 27.6, 3.8)], (1.0, 1.15), 'wood', lambda t, x, y, z: 0.4 + 1.0 * np.sin(t * 26)), 1.4)
    for p in ([(-5.0, 9.4), (-7.0, 7.0), (-7.8, 3.6), (-10.4, 1.2)], [(-1.4, 5.0), (-2.6, 2.6), (-2.2, 0.4)], [(2.0, 4.0), (3.8, 1.8), (6.6, 0.6)], [(6.2, 8.8), (8.6, 5.4), (9.6, 1.6)]):       # roots
        z = (front(v, *p[0]) or 3)
        halo(v, lambda: cord(v, [(x, y, z * (1 - 0.14 * i) + 0.4) for i, (x, y) in enumerate(p)], lambda t: 0.95 * (1 - 0.72 * t), 'horn', lambda t, a, b, c: 0.2 + 1.2 * b), 1.2)
    for x, y, L, s in ((-9.4, 21.4, 7.4, -1), (-7.8, 20.0, 6.0, -1), (-10.2, 19.0, 5.2, -1)):       # what the crows left
        halo(v, lambda: leaf(v, (x, y, 3.0), (x + 2.6 * s, y - L, 4.8), (1, 0.1, 0.5), 1.35, 'black', 0.9, 0.5, 0.42, 2.6, notch=0.12), 1.2)
    x, y = -6.2, 12.4                                                    # a tin that rattles
    z = (front(v, x, y) or 5) + 1.4
    halo(v, lambda: v.where((x - 3, y - 3, z - 3), (x + 3, y + 3, z + 3), lambda a, b, c: (np.hypot(a - x, c - z) < 1.75) & (np.abs(b - y) < 2.3), 'silver', lambda a, b, c: -0.6 + 1.0 * (np.sin(b * 4.4) > 0.3) - 1.4 * (v.noise(a, b, c, 1.4) > 0.62)), 1.6)
    v.where((x - 3, y + 1.6, z - 3), (x + 3, y + 3, z + 3), lambda a, b, c: np.hypot(a - x, c - z) < 1.1, 'pit', -2)
    cord(v, [(x, y + 2.2, z), (x + 0.6, y + 4.6, z - 0.4), (x + 1.6, 19.4, 5.2)], (0.32, 0.32), 'bone', -0.8)
    return v


def rei():
    """The King Who Was Never Set Down: embalmed while it still beat, sealed with gold, and dry. In the crack there is the one drop nobody gave him."""
    v = muscle(fresh(74), 'bonew', 0.9, pipes='bonew', veins='')
    crack = [[(1.6, 20.4), (-0.6, 17.4), (1.0, 14.6), (-1.0, 11.2), (0.6, 8.0), (0.4, 4.6)], [(-0.6, 17.4), (-3.6, 16.2), (-5.4, 17.6)], [(1.0, 14.6), (4.4, 15.6), (6.6, 14.4), (8.4, 15.4)], [(-1.0, 11.2), (-4.0, 10.4), (-5.6, 7.8)], [(0.6, 8.0), (3.2, 7.4), (4.6, 5.2)], [(4.4, 15.6), (5.0, 18.4)], [(-4.0, 10.4), (-6.8, 11.8)]]
    for w in (1.0, 0.72):                                                # earth that had no rain
        v.m[_skin(v) & np.any([way(c, w, 0.6)(*grid(v)) for c in crack], 0)] = 0
    for c in crack:
        paint(v, *ALL, way(c, 0.95, 0.4), 'pit', -1.4)
    strips = ((0.30, 15.6, 2.3), (-0.42, 12.0, 2.2), (0.16, 9.2, 2.1), (-0.20, 6.0, 1.9), (0.62, 12.6, 2.0), (-0.75, 16.4, 1.9), (0.10, 18.9, 1.7), (0.34, 3.6, 1.6))
    for k, (slope, y0, w) in enumerate(strips):                          # linen, strip over strip, each lying on the others
        f = v.m > 0
        air = np.any([np.roll(f, q, a) for a in range(3) for q in (1, -1)], 0)
        x, y, z = grid(v)
        d = y - y0 - slope * x * np.where(z > 0, 1, -1) - 0.5 * np.sin(x * 0.7 + k) + 0.03 * x * x
        on = (np.abs(d) < w * 0.5) & (air | bare(v)) & (np.abs(x) < 11.5) & (y < 20.6) & (v.noise(x + 7 * k, y, z, 3.2) < 0.80)
        v.m[on] = ID['bone']
        v.l[on] = (-0.5 + 1.1 * (d > w * 0.24) - 1.7 * (d < -w * 0.34) + 0.5 * np.sin(x * 2.2 + z) * 0.6 + 0.9 * (v.noise(x, y, z, 2.0) - 0.5))[on]
    paint(v, *ALL, lambda x, y, z: (v.m[v._box(*ALL)[0]] == ID['bone']) & (v.noise(x + 4, y, z, 2.6) > 0.66), 'sand', -0.6)
    hole = lambda k: lambda x, y, z: ((x - 0.4) / (2.5 * k)) ** 2 + ((y - 13.2) / (3.6 * k)) ** 2 < 1 + 0.4 * (v.noise(x, y, z, 1.6) - 0.5)
    for _ in range(7):
        v.m[_skin(v) & hole(1.0)(*grid(v)) & (grid(v)[2] > 0.5)] = 0
    paint(v, *ALL, lambda x, y, z: hole(1.12)(x, y, z) & (z > 0), 'pit', -1.5)
    z = (front(v, 0.4, 13.2) or 1) + 1.0                                 # the drop
    halo(v, lambda: v.where((-3, 9, z - 3), (4, 18, z + 3), lambda x, y, c: np.hypot(x - 0.4, c - z) < np.where(y < 12.2, np.sqrt(np.clip(2.3 - (y - 12.2) ** 2, 0, 9)), 1.52 * np.clip((15.6 - y) / 3.4, 0, 1) ** 1.3), 'aqua', lambda x, y, c: -1.0 + 2.2 * (x < 0.1) * (y > 12.2) * (y < 13.4) - 0.8 * (y < 11.4)), 1.4)
    for s, y in ((1, 16.8), (1, 10.2), (-1, 16.6), (-1, 9.8)):           # claws of gold that hold the wound open
        x = 0.4 + 3.6 * s
        za = front(v, x, y) or 5
        halo(v, lambda: cord(v, [(x + 2.6 * s, y + 0.5, za - 0.4), (x + 0.6 * s, y + 0.2, za + 1.3), (x - 1.8 * s, y - 0.1 + (13.4 - y) * 0.28, za + 0.7)], (0.95, 0.4), 'gold', lambda t, a, b, c: -0.2 + 1.2 * b), 1.4)
    halo(v, lambda: crown(v, 20.6, 8.8, 'gold', points=9, h=4.6, x=-0.2, gem='amber', zk=0.80), 1.6)
    v.m[(grid(v)[0] > 3.6) & (grid(v)[0] < 7.6) & (v.m == ID['gold']) & (grid(v)[1] > 23.4) & (grid(v)[2] > 0)] = 0        # the crown lost a point
    paint(v, *ALL, lambda x, y, z: (v.m[v._box(*ALL)[0]] == ID['gold']) & (v.noise(x, y + 9, z, 1.8) > 0.66), 'bronze', 0.3)
    for s in (1, -1):                                                    # the poles he is carried on
        halo(v, lambda: cord(v, [(12.6 * s, 7.2, 8.0), (12.9 * s, 9.0, 0), (12.6 * s, 10.8, -8.4)], (1.15, 1.15), 'wood', lambda t, x, y, z: -0.2 + 0.9 * np.sin(5 * np.arctan2(y, x)) + 0.3 * np.sin(t * 40)), 1.2)
        for z0, y0 in ((7.8, 7.3), (-8.2, 10.8)):
            v.ball((12.6 * s, y0, z0), (1.6, 1.6, 0.9), 'gold', 0.6)
        for z0, y0, y1, x1 in ((3.6, 8.1, 12.8, 8.0), (-3.0, 9.7, 13.0, 8.2)):
            halo(v, lambda: cord(v, [(13.0 * s, y0 - 1.2, z0), (14.0 * s, y0, z0), (12.4 * s, y0 + 1.6, z0), (x1 * s, y1, z0 * 0.8)], (0.7, 0.6), 'pelt', lambda t, a, b, c: 0.5 + 0.9 * np.sin(t * 44)), 1.1)
    for x, y, L in ((-3.4, 4.6, 3.8), (0.4, 2.4, 2.2), (4.8, 6.6, 5.4)):        # sand runs out of it where there should be blood
        zq = (front(v, x, y) or 2)
        halo(v, lambda: cord(v, [(x, y, zq + 0.2), (x + 0.15, y - L * 0.5, zq + 0.7), (x, max(0.3, y - L), zq + 0.6)], lambda t: 0.42 + 0.3 * t, 'sand', lambda t, a, b, c: 0.6 + 1.4 * (v.rng.random(np.shape(a)) - 0.3)), 0.9)
    for x, y, L, k in ((-9.0, 13.2, 6.6, -1), (9.2, 12.0, 5.2, 1)):       # ends of linen that came loose
        zq = front(v, x, y) or 2
        halo(v, lambda: leaf(v, (x, y, zq), (x + 2.2 * k, y - L, zq + 1.4), (1, 0.05, 0.3), 1.1, 'bone', -0.4, 0.7, 0.42, 2.2, lambda t: 0.95 - 0.5 * (t > 0.92), notch=0.1), 1.1)
    return v


def atlante():
    """The Weight of the Sky: stone that was a wall, and between its fingers the star that fell on him and that he never put down."""
    v = muscle(fresh(75), 'ash', 0.3, pipes='rock')
    shards(v, 'ash', 40, 2.6, 0.42, lvl=0.3)
    paint(v, *ALL, lambda x, y, z: v.noise(x, y, z, 3.4) > 0.70, 'moss', -0.6)
    v.ball((0, 21.6, 1.4), (7.4, 7.2, 7.0), 'black', 0.4, rough=0.5)                # the star
    cracks = [[(-5.6, 24.6), (-2.6, 22.4), (0.4, 24.0), (3.2, 21.4), (6.2, 23.0)], [(-2.6, 22.4), (-3.4, 18.6), (-1.0, 16.4)], [(3.2, 21.4), (2.0, 18.4), (4.4, 16.8)], [(0.4, 24.0), (-0.6, 27.6)], [(3.2, 21.4), (0.2, 20.2), (-2.9, 20.4)]]
    rune(v, cracks, 'glass', 0.66, 1.4, sink=True)
    for s in (1, -1):                                                    # the fingers that hold it up
        for k, (a, b, c) in enumerate((((6.6, 11.4, 5.0), (8.6, 17.0, 6.6), (5.4, 21.4, 7.9)), ((8.6, 12.4, 1.4), (10.6, 18.6, 3.0), (7.4, 24.6, 4.8)), ((8.0, 12.0, -3.2), (10.2, 19.0, -2.6), (7.2, 25.4, -0.8)))):
            f = lambda q: (q[0] * s, q[1], q[2])
            halo(v, lambda: cord(v, [f(a), f(b), f(c)], lambda t: 1.9 - 0.75 * t, 'ash', lambda t, x, y, z: 0.4 + 1.0 * np.sin(t * 15) ** 2), 1.5)
            v.ball(f(b), (1.9, 1.3, 1.9), 'gold', 0.8)
    halo(v, lambda: cord(v, [(-8.2, 9.6, 4.6), (-3.6, 8.2, 8.6), (2.4, 8.0, 8.8), (8.0, 9.8, 4.4)], (1.0, 1.0), 'gold', lambda t, x, y, z: 0.4 + 1.0 * np.sin(t * 40)), 1.5)        # what is left of his belt
    for x in (-5.4, 0.0, 5.0):
        v.ball((x, 8.3, (front(v, x, 8.3) or 8) + 0.3), (1.3, 1.3, 0.7), 'bronze', 1.4)
    for x, y, z, r in ((-12.4, 27.0, 1.0, 1.7), (12.0, 28.4, -1.0, 1.5), (-4.0, 30.2, 0.0, 1.2), (13.4, 21.0, 3.0, 1.2)):        # what it pulls stays round it
        v.ball((x, y, z), (r, r * 0.85, r), 'black', 1.0, rough=0.6)
        halo(v, lambda: cord(v, [(x, y, z), (x * 0.45, 21.6 + (y - 21.6) * 0.5, z * 0.5)], lambda t: 0.3 + 0.3 * t, 'glass', 0.2), 0.4)
    return v


def pedra():
    """What Slept in the Stone: the lid is open, and it looks."""
    v = muscle(fresh(76), 'obs', 0.0, pipes='obs')
    shards(v, 'obs', 30, 3.6, 0.5, lvl=1.0)
    lid = lambda k: lambda x, y, z: (np.abs(x) / (4.6 * k)) ** 1.5 + (np.abs(y - 12.4) / (8.4 * k)) ** 1.5 < 1
    for _ in range(5):
        v.m[_skin(v) & lid(1.0)(*grid(v)) & (grid(v)[2] > 0.5)] = 0
    paint(v, *ALL, lambda x, y, z: lid(1.15)(x, y, z) & (z > 0), 'pit', -0.8)
    z = (front(v, 0, 12.4) or 2) + 0.4
    v.where((-5, 3, z - 4), (5, 22, z + 3), lambda x, y, c: lid(0.9)(x, y, c) & (c < z + 1.9 - 0.05 * x * x - 0.03 * (y - 12.4) ** 2), 'snow', lambda x, y, c: 1.0 - 0.10 * np.abs(y - 12.4) - 0.3 * np.abs(x))        # the white of it
    paint(v, *ALL, lambda x, y, c: (c > 0) & (np.hypot(x, (y - 12.4) * 0.85) < 3.2) & lid(0.9)(x, y, c), 'violet', 1.0)
    paint(v, *ALL, lambda x, y, c: (c > 0) & (np.hypot(x, (y - 12.4) * 0.85) < 2.5) & lid(0.9)(x, y, c), 'eye', 2.0)
    paint(v, *ALL, lambda x, y, c: (c > 0) & ((x / 0.85) ** 2 + ((y - 12.4) / 2.7) ** 2 < 1), 'pit', -2.0)
    for s in (1, -1):                                                    # the slabs that were shut over it, standing off
        for y0, y1, x0, w in ((16.6, 25.6, 6.4, 1.9), (8.0, 19.0, 9.4, 1.7), (2.6, 11.0, 6.8, 1.6)):
            halo(v, lambda: v.where((x0 * s - 4, y0 - 1, -4), (x0 * s + 4, y1 + 1, 9), lambda x, y, c: (np.abs(x - s * (x0 + 0.16 * (y - y0))) < w) & (np.abs(c - 4.4 + 0.25 * np.abs(y - 12.4)) < 1.25) & (y > y0 + 0.5 * np.abs(x - x0 * s)) & (y < y1 - 0.7 * np.abs(x - x0 * s)), 'obs', lambda x, y, c: 2.0 + 1.2 * (c > 4) - 0.1 * (y1 - y)), 1.2)
            rune(v, [[(s * (x0 + 0.16 * 2.5), y0 + 2.5), (s * (x0 + 0.16 * (y1 - y0 - 2.5)), y1 - 2.5)], [(s * (x0 - 0.5), (y0 + y1) / 2), (s * (x0 + 1.9), (y0 + y1) / 2 + 1.1)]], 'violet', 0.5, 1.4, sink=True)
    halo(v, lambda: ring(v, (0, 13.8, -2.6), (0.16, 0.22, 1), 12.6, 0.85, 'gold', 0.8), 1.2)                # the ring that kept it
    for a in range(0, 360, 45):
        v.ball((12.6 * math.cos(math.radians(a)), 13.8 + 12.3 * math.sin(math.radians(a)), -2.8), (1.2, 1.2, 1.2), 'bronze', 1.2)
    return v


def forja():
    """The Forge of Hearts: the heart all the others were beaten out of. Half is flesh, half is the furnace, and it is lit."""
    v = muscle(fresh(77), 'meat', 1.0, pipes='iron', veins='vein')
    plate = lambda x, y, z: (x > 1.6 + 1.6 * np.sin(y * 0.55)) | (y < 5.0)
    paint(v, *ALL, plate, 'iron', 0.2)
    relief(v, lambda x, y, z: plate(x, y, z) & ((np.abs((y * 1.0) % 5.2 - 2.6) < 0.26) | (np.abs((x + 0.4 * y) % 6.4 - 3.2) < 0.26)))
    mouth = lambda k: lambda x, y, z: (np.abs(x - 1.0) < 4.5 * k) & (y > 7.0 - 1.0 * (k - 1)) & (y < 7.0 + 6.8 * k * np.sqrt(np.clip(1 - ((x - 1.0) / (4.6 * k)) ** 2, 0, 1)) + 1.4)
    for _ in range(6):
        v.m[_skin(v) & mouth(1.0)(*grid(v)) & (grid(v)[2] > 0.5)] = 0
    paint(v, *ALL, lambda x, y, z: mouth(1.05)(x, y, z) & (z > 0), 'lava', 0.0)
    paint(v, *ALL, lambda x, y, z: mouth(1.05)(x, y, z) & (z > 0) & (y < 9.6), 'fire', 1.8)
    for x, h in ((-1.8, 4.4), (0.8, 6.2), (3.4, 4.0)):
        v.where((x - 2, 7, 1), (x + 2, 8 + h, 8), lambda a, b, c: np.hypot(a - x - 0.5 * np.sin(b), (c - 4.4) * 0.8) < 1.5 * (1 - (b - 7) / h), 'fire', lambda a, b, c: 2.6 - 0.35 * (b - 7))
    z = (front(v, 6.8, 9) or 6)
    frame = [(-4.2, 6.8, 7.4), (-4.2, 10.6, 7.6), (-2.6, 14.0, 7.8), (1.0, 15.8, 8.0), (4.6, 14.0, 7.6), (6.2, 10.6, 7.0), (6.2, 6.8, 6.8)]
    halo(v, lambda: cord(v, frame, (1.25, 1.25), 'brass', lambda t, x, y, c: 0.4 + 0.9 * np.sin(t * 50)), 1.6)
    halo(v, lambda: cord(v, [frame[0], (1.0, 6.2, 8.4), frame[-1]], (1.1, 1.1), 'iron', 0.8), 1.3)
    for x in (-2.0, 0.0, 2.0, 4.0):
        halo(v, lambda: cord(v, [(x, 6.6, 7.8), (x, 9.6, 7.8)], (0.42, 0.42), 'steel', 0.4), 0.8)
    for s, P in ((1, [(5.0, 20.0, -1), (7.0, 25.0, -1), (7.2, 30.4, -1)]), (-1, [(-4.4, 20.4, -2), (-5.2, 24.0, -2), (-5.0, 27.2, -2)])):        # chimneys where there were veins
        pipe(v, P, 2.3, 2.0, 'iron', (0.0, 1.6), rings=3)
        v.ball(P[-1], (1.5, 0.9, 1.5), 'hot', 2.0)
    chain(v, [(-10.6, 17.6, 3.0), (-5.4, 18.0, 8.4), (0.6, 18.4, 8.2), (6.4, 17.2, 7.4), (10.4, 14.4, 2.0)], 'steel', 1.0)
    chain(v, [(-9.4, 6.4, 3.0), (-6.4, 3.6, 7.2), (-1.0, 2.6, 7.0), (4.4, 3.2, 5.6)], 'steel', 0.9)
    for x, y, m in ((-7.4, 14.0, 'aqua'), (-8.4, 10.4, 'jade'), (-6.4, 7.6, 'amber')):        # three that were not taken out of it yet
        q = (front(v, x, y) or 4)
        halo(v, lambda: v.ball((x, y, q + 0.4), (1.25, 1.35, 1.1), m, 1.4), 1.2)
    for x, y in ((8.6, 18.6), (9.6, 9.0), (7.6, 4.6), (3.6, 20.4)):
        bolt(v, x, y, 'gold')
    return v


def _candeia(full):
    """The Lamp of the Unburied: ribs closed over a phial, black iron, and around the foot one token of each of the five who were never laid to rest."""
    v = fresh(80)
    R = lambda x, z: np.hypot(x, z)
    iron = lambda x, y, z: -0.1 + 1.4 * (v.noise(x, y, z, 1.8) - 0.5)
    v.where((-10, 0, -10), (10, 5, 10), lambda x, y, z: (y > 0.4) & (R(x, z) < np.interp(y, [0.4, 1.4, 1.9, 2.4, 3.6, 4.6], [8.8, 8.8, 7.6, 7.2, 5.4, 5.6])), 'steel', lambda x, y, z: iron(x, y, z) + 1.0 * (np.abs(y - 1.2) < 0.3))
    v.where((-10, 0, -10), (10, 5, 10), lambda x, y, z: (np.abs(y - 2.0) < 0.3) & (R(x, z) < 7.9), 'gold', lambda x, y, z: -0.4 + 1.2 * np.sin(np.arctan2(z, x) * 30))
    glass = lambda y: np.interp(y, [4.4, 6.0, 9.0, 12.5, 16.0, 18.0, 19.0], [2.4, 4.4, 5.6, 5.4, 3.6, 2.2, 2.2])
    if full:                                                             # the oil, and the flame that beats in it
        v.where((-8, 4, -8), (8, 20, 8), lambda x, y, z: (y > 4.4) & (y < 13.6) & (R(x, z) < glass(y) - 0.2), 'gash', lambda x, y, z: -2.2 + 2.0 * (y / 13) + 1.8 * (y > 12.6) + 1.2 * (v.noise(x, y, z, 2.6) - 0.5))
        v.where((-8, 4, -8), (8, 20, 8), lambda x, y, z: (y > 4.4) & (y < 13.2) & (R(x, z) < glass(y)) & (v.noise(x, y * 0.6, z, 2.0) + 0.012 * y > 0.74), 'lava', lambda x, y, z: -1.2 + 1.6 * v.noise(x, y, z, 2))
        flame(v, 0, 13.2, 6.6, 'lava', 1.9, 0.5, 0, 2, 0.6)
    else:
        v.where((-8, 4, -8), (8, 20, 8), lambda x, y, z: (y > 4.4) & (y < 5.6) & (R(x, z) < glass(y) - 0.2), 'blood', -1.2)
        cord(v, [(0, 5, 0), (0.3, 9, 0.2), (0, 13.0, 0)], (0.6, 0.5), 'coal', -0.5)
        v.ball((0, 13.4, 0), 0.8, 'ember', 0.6)
    for k in range(4):                                                   # what is left of the phial: its edges
        a = pi / 4 + k * pi / 2
        cord(v, [(glass(y) * cos(a) * 1.02, y, glass(y) * sin(a) * 1.02) for y in (4.6, 6, 9, 12.5, 16, 18.4)], (0.34, 0.34), 'pale', 0.9)
    spine = [(0, 4.0, -6.0), (0, 9, -7.6), (0, 15, -6.8), (0, 19.6, -3.6), (0, 21.4, 0)]
    halo(v, lambda: cord(v, spine, lambda t: 1.15 + 0.35 * np.abs(np.sin(t * 24)), 'bone', lambda t, x, y, z: -0.4 + 1.3 * np.abs(np.sin(t * 24))), 1.2)
    for s in (1, -1):                                                    # the ribs, closed like hands
        for k, (y, w) in enumerate(((17.4, 5.2), (14.4, 6.9), (11.2, 7.5), (8.0, 7.2))):
            P = [(0.6 * s, y + 0.9, -7.0), (w * 0.72 * s, y + 1.3, -5.0), (w * s, y + 0.5, 0), (w * 0.74 * s, y - 0.7, 4.9), ((1.5 + 0.3 * k) * s, y - 1.7 + (0.7 if s > 0 else 0), 6.6)]
            halo(v, lambda: cord(v, P, lambda t: 0.92 - 0.36 * t, 'bone', lambda t, x, yy, z: -1.1 + 1.0 * t + 1.3 * yy), 1.2)
    v.where((-7, 19, -7), (7, 24, 7), lambda x, y, z: (y > 19.4) & (y < 23.4) & (R(x, z) < np.interp(y, [19.4, 20.2, 20.6, 23.4], [5.6, 5.8, 4.6, 1.5])), 'steel', lambda x, y, z: iron(x, y, z) + 1.0 * (np.abs(y - 19.9) < 0.4) - 1.6 * (np.sin(np.arctan2(z, x) * 8) > 0.86) * (y > 20.6))
    v.where((-7, 19, -7), (7, 21, 7), lambda x, y, z: (np.abs(y - 20.6) < 0.3) & (R(x, z) < 5.3), 'gold', lambda x, y, z: -0.2 + 1.2 * np.sin(np.arctan2(z, x) * 24))
    ring(v, (0, 25.6, 0), (0, 0, 1), 2.6, 0.72, 'steel', 1.0)
    chain(v, [(2.0, 27.0, 0.4), (5.4, 26.2, 2.0), (8.0, 22.8, 3.0), (8.6, 18.6, 3.6)], 'steel', 0.82)
    f = lambda a, r=8.2: np.array((r * sin(math.radians(a)), 2.6, r * cos(math.radians(a))))
    for k in range(8):                                                   # crown: the king, around the lid
        q = k * pi / 4 + pi / 8
        c = np.array((5.2 * cos(q), 20.6, 5.2 * sin(q)))
        halo(v, lambda: cord(v, [c, c + (0.5 * cos(q), 1.6, 0.5 * sin(q)), c + (0.7 * cos(q), 3.0 if k % 2 else 3.8, 0.7 * sin(q))], (0.8, 0.3), 'gold', lambda t, x, y, z: 0.2 + 1.4 * t), 1.2)
        v.ball(c + (0.4 * cos(q), 0.4, 0.4 * sin(q)), 0.6, 'gash', 1.0)
    a = f(62)                                                            # sword: the knight
    halo(v, lambda: leaf(v, a + (0, 5.0, 0.9), a + (0.3, -1.2, 1.3), (1, 0, -0.5), 0.75, 'silver', 1.0, 0, 0.45, 0.01, lambda t: 0.95 - 0.8 * np.clip(t - 0.8, 0, 1) * 5), 1.2)
    cord(v, [a + (-1.4, 5.0, 1.7), a + (1.4, 5.0, 0.3)], (0.45, 0.45), 'gold', 0.6)
    cord(v, [a + (0, 5.2, 0.9), a + (0, 7.0, 0.8)], (0.45, 0.45), 'black', 1.0)
    a = f(-62)                                                           # bell: the ringer
    halo(v, lambda: v.where(a - (3, 2, 3), a + (3, 5, 3), lambda x, y, z: (np.hypot(x - a[0], z - a[2]) < 1.1 + 0.42 * np.clip(a[1] + 2.6 - y, 0, 9) ** 0.9) & (y > a[1] - 0.6) & (y < a[1] + 3.2), 'bronze', lambda x, y, z: 0.4 + 1.2 * (y < a[1] + 0.3)), 1.4)
    paint(v, a - (3, 2, 3), a + (3, 5, 3), lambda x, y, z: (v.m[v._box(a - (3, 2, 3), a + (3, 5, 3))[0]] == ID['bronze']) & (v.noise(x, y, z, 1.3) > 0.58), 'scale', 1.0)
    a = f(132)                                                           # antler: the crowned
    for P in ([(0, -0.4, 0), (0.8, 2.6, 0.4), (0.2, 5.4, 0.2)], [(0.6, 2.0, 0.3), (2.0, 3.6, 0.2), (2.2, 5.0, 0)], [(0.3, 3.6, 0.3), (-1.2, 5.2, 0.2)]):
        halo(v, lambda: cord(v, [a + q for q in np.array(P)], (0.62, 0.3), 'wood', lambda t, x, y, z: 0.4 + 1.6 * t), 1.0)
    a = f(-132)                                                          # wheat: the watcher
    for dx, h in ((-0.9, 4.6), (0.1, 5.8), (1.0, 4.9)):
        cord(v, [a + (0, -0.4, 0), a + (dx * 0.6, h * 0.5, 0), a + (dx * 1.5, h, 0.2)], (0.36, 0.3), 'sand', 0.2)
        cord(v, [a + (dx * 1.4, h - 0.6, 0.2), a + (dx * 1.9, h + 1.8, 0.3)], (0.72, 0.34), 'sun', lambda t, x, y, z: 0.6 + 1.0 * np.sin(t * 20))
    return v


def candeia():
    return _candeia(False)


def candeia_acesa():
    return _candeia(True)


NAMES = ('vampire_baron wither ignis kraken cogwork gaia abaddon alpha_werewolf amarok ancient_remnant ashlord black_charro bonescaller cornelia cyclops dead_king doppelganger dread_lich dread_queen dwarf_king '
         'ender_dragon ender_guardian frostmaw gauntlet harbinger helvar krampus leviathan lord_pumpkinhead maledictus maze_mother minotaur monstrosity night_lich '
         'obsidilith orchid_queen sandworm scorched_sentinel sculptor scylla sea_serpent tyros umvuthi void_blossom warborn_aegis warden wroughtnaut yeti cavaleiro sineiro coroado espantalho rei atlante pedra forja').split()
HEARTS = {n: globals()[n] for n in NAMES if n in globals()}
THINGS = {'candeia': candeia, 'candeia_acesa': candeia_acesa}                # not hearts, but made and held like them



# ------------------------------------------------------------------------------------------------ out
def _spread(rgb, known, steps=12):
    """The colours of the skin carried a little way in and out of it."""
    c, k = np.where(known[..., None], rgb, 0).astype(np.float32), known.copy()
    for _ in range(steps):
        t, n = np.zeros_like(c), np.zeros(k.shape, np.float32)
        for ax in range(3):
            for d in (1, -1):
                q = np.roll(k, d, ax)
                t += np.roll(c, d, ax) * q[..., None]
                n += q
        new = ~k & (n > 0)
        c[new] = t[new] / n[new][:, None]
        k |= new
    return c


def ripple(x, y, z, size):
    """Smooth noise made only of whole numbers, so that the game (client/TakenShape.java) draws the very same border."""
    q = [np.asarray(a, float) / size for a in (x, y, z)]
    i = [np.floor(a).astype(np.int64) for a in q]
    f = [a - b for a, b in zip(q, i)]
    f = [a * a * (3 - 2 * a) for a in f]
    v, M = 0, 0xffffffff
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[0] + dx) * 374761393 + (i[1] + dy) * 668265263 + (i[2] + dz) * 1440670441) & M
                h = ((h ^ (h >> 13)) * 1274126177) & M
                w = (f[0] if dx else 1 - f[0]) * (f[1] if dy else 1 - f[1]) * (f[2] if dz else 1 - f[2])
                v = v + w * ((h ^ (h >> 16)) & M) / 4294967296.0
    return v


def fused(names):
    """The hearts of one chest grown into one: (materials, rgb). Each keeps its own side, and where they meet there is no cut and no line:
    along a crooked border one shape swells or sinks into the other, and so do the colours."""
    if len(names) == 1:
        return colours(HEARTS[names[0]]())
    n, v = len(names), fresh(77)
    x, y, z = grid(v)
    x = x + 5.0 * (ripple(x, y, z, 4.5) - 0.5)
    y = y - 15.0 + 5.0 * (ripple(x + 30, y, z, 4.5) - 0.5)
    ang, r = np.arctan2(x, y), np.hypot(x, y)                             # clockwise from the top
    turn = {2: pi / 2, 3: pi / 3, 4: pi / 4}[n]
    parts = []
    for k, name in enumerate(names):
        h = HEARTS[name]()
        m, rgb = colours(h)
        away = np.abs((ang - turn - 2 * pi * k / n + pi) % (2 * pi) - pi)
        parts.append((m, _spread(rgb, bare(h)), bare(h), rgb, r * np.sin(np.clip(pi / n - away, -pi / 2, pi / 2))))
    D = np.stack([q[4] for q in parts])

    def share(soft):
        e = np.exp(np.clip((D - D.max(0)) / soft, -40, 0))
        return e / e.sum(0)
    form, tint = share(1.5), share(0.42)
    body = sum(w * _blur(np.pad((q[0] > 0).astype(np.float32), 4), 1)[4:-4, 4:-4, 4:-4] for w, q in zip(form, parts))
    who = D.argmax(0)
    own = np.choose(who, [q[0] for q in parts])
    core = tint.max(0) > 0.97
    pure = form.max(0) > 0.985                                           # far from the border nothing is touched
    solid = np.where(pure, own > 0, body > 0.5)
    rgb = sum(w[..., None] * q[1] for w, q in zip(tint, parts))
    mine = np.stack([q[3] for q in parts])
    kept = np.take_along_axis(mine, who[None, ..., None], 0)[0]
    skin = np.choose(who, [q[2] for q in parts])
    rgb = np.where((core & skin)[..., None] | (pure & (own > 0))[..., None], kept, rgb)
    m = np.where(solid, np.where(own > 0, own, ID['meat']), 0)
    rgb = np.where(solid[..., None], np.round(rgb / 6) * 6, 0)
    return m, np.clip(rgb, 0, 255).astype(np.uint8)


def _one(a):
    n, cell = a
    c = colours(HEARTS[n]())
    return n, look_at([c], -20, 8, cell, cell, cell / 34.0), len(quads(*c, painted=False))


def sheet(names, path, cols=5, cell=400, pool=None):
    """Each heart beside its icon."""
    from PIL import Image, ImageDraw
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/resources/assets/comamigos_balance/textures/item')
    rows = -(-len(names) // cols)
    im = Image.new('RGB', (cell * cols, (cell + 30) * rows), (38, 38, 46))
    for i, (n, pic, faces) in enumerate((pool.imap if pool else map)(_one, [(n, cell) for n in names])):
        x, y = i % cols * cell, i // cols * (cell + 30)
        im.paste(pic, (x, y + 26))
        ic = Image.open(os.path.join(here, n + '_heart.png')).convert('RGBA').resize((64, 64), 0)
        im.paste(ic, (x + cell - 66, y + 2), ic)
        ImageDraw.Draw(im).text((x + 8, y + 8), f'{n}  {faces}', fill=(235, 225, 205))
    im.save(path)


if __name__ == '__main__':
    from multiprocessing import Pool
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(HEARTS)
    with Pool(4) as pool:                                                # leaves the rest of the machine to whoever is playing
        for k in range(0, len(names), 10):
            sheet(names[k:k + 10], os.path.join(out, f'{"prova" if sys.argv[2:] else "coracoes"}_{k // 10}.png'), pool=pool)
