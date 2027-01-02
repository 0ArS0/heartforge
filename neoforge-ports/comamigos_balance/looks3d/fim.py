"""The last two, each in the place where it is found: the giant that holds the star over what is left of its city, and the Gravedigger among everyone it has buried.
usage: python fim.py <game jar> <out dir> <ceu|ceu_perto|cova|cova_perto> [size]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena  # noqa: E402
import covil_vol  # noqa: E402
import torre  # noqa: E402
from covil_vol import ID, Vol  # noqa: E402

BLOCKS = {**torre.BLOCKS, 'snow': 'snow', 'deep': 'cobbled_deepslate', 'black2': 'blackstone', 'mag': 'magma', 'soul': 'soul_soil', 'mud': 'mud', 'root': 'rooted_dirt', 'bone': 'bone_block_side', 'skin': 'stripped_birch_log', 'blue': 'blue_terracotta',
          'brown': 'brown_terracotta', 'cal': 'calcite', 'candle': 'shroomlight', 'iron2': 'iron_block', 'end': 'end_stone', 'endb': 'end_stone_bricks', 'obsi': 'obsidian', 'pbrick': 'polished_blackstone_bricks', 'pcrack': 'cracked_polished_blackstone_bricks', 'white': 'quartz_block_side', 'gild': 'gilded_blackstone'}
fl = np.floor


def use():
    torre.BLOCKS = BLOCKS
    torre.use()
    covil_vol.GLOW.update((ID['candle'], ID['white']))


def textures(jar):
    t = torre.textures(jar)
    for m in ('sbrick', 'scrack', 'smoss', 'cob', 'cobm', 'tuff', 'cal', 'bone'):
        t[ID[m]] = t[ID[m]] * np.array((.66, .68, .74))
    for m, k in (('grass', (.50, .56, .58)), ('root', (.42, .38, .38)), ('dirt', (.60, .56, .56)), ('podzol', (.55, .52, .56)), ('mud', (.8, .8, .9)), ('smoss', (.72, .72, .9)), ('end', (.40, .39, .46)), ('endb', (.38, .37, .46)), ('obsi', (.8, .8, .9))):
        t[ID[m]] = t[ID[m]] * np.array(k)
    return t


def obsidilith():
    """The one that is there today, box by box as its own mod draws it, for measure."""
    v = Vol(4, 6, 1, scale=16.0, seed=3)
    b = lambda lo, hi, m, l=0.0: v.where(np.array(lo) / 16, np.array(hi) / 16, lambda x, y, z: (x * 16 > lo[0]) & (x * 16 < hi[0]) & (y * 16 > lo[1]) & (y * 16 < hi[1]) & (z * 16 > lo[2]) & (z * 16 < hi[2]), m, l)
    for lo, hi in (((-19, 0, -13), (19, 8, 13)), ((-17, 8, -11), (-10, 67, 11)), ((10, 8, -11), (17, 67, 11)), ((-11, 8, -8), (10, 65, 8)), ((-4, 8, -11), (4, 70, 11))):
        b(lo, hi, 'obsi', .5)
    for k, row in enumerate(('1000', '1010', '1000', '1010', '1000', '0000', '1111', '0001', '0010', '0100', '0000', '0110', '1001', '0010', '0100', '0000', '0010', '1110', '0010', '0010', '0000', '1010', '1000', '1010', '1000', '0000', '0100', '1110', '0000', '1111')):
        for i, c in enumerate(row):
            if c == '1':
                b((-2 + i, 64 - k * 1.8, 10), (-1 + i, 65 - k * 1.8, 12), 'white')
    return v


def flat(x, z):
    return 2.0 + 0 * x


def hall(wide=88, high=44, seed=17):
    """Where the hearts are made: a nave of black stone, pillars as thick as houses, chains, and a wall of fire at the end."""
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2
    wall = torre.pick(v, 3, size=3.0, pbrick=5, pcrack=2, black2=1.4, deep=1)

    def soil(x, y, z):
        a, c = fl(x) + .5, fl(z) + .5
        r, t = np.hypot(a, c), np.arctan2(a, c)
        ring = (abs(r - 9.5) < .7) | (abs(r - 15.5) < .7)
        gut = ((abs(a) > 11.5) & (abs(a) < 13.2)) & (abs(c) < 38) | ring & (n(a, a * 0, c, 2.0) > .36)
        return np.where(gut, ID['candle'], np.where(n(a * 1.7, a * 0, c * 1.7, 2.0) > .62, ID['pcrack'], np.where((fl(a / 3) + fl(c / 3)) % 2 == 0, ID['pbrick'], ID['black2'])))
    v.where((-h, 0, -h), (h, 3, h), lambda x, y, z: y < np.where((abs(x) > 11.5) & (abs(x) < 13.2), 1.5, 2.0), soil)
    for s in (1, -1):
        for z in (-26, -13, 0, 13):
            x = 18.5 * s
            v.where((x - 5, 0, z - 5), (x + 5, high, z + 5), lambda X, Y, Z: (np.maximum(abs(X - x), abs(Z - z)) < 2.6 + 1.4 * (Y < 4) + .8 * (Y % 9 < 1) + np.clip((Y - 27) / 3, 0, 4)) & (abs(X - x) + abs(Z - z) < 5.0 + 1.6 * (Y < 4) + .9 * (Y % 9 < 1) + np.clip((Y - 27) / 2, 0, 6)), wall, lambda X, Y, Z: .6 * (Y % 9 < 1) - .2)
            v.where((x - 5, 10, z - 5), (x + 5, 13, z + 5), lambda X, Y, Z: (np.maximum(abs(X - x), abs(Z - z)) < 3.1) & (abs(Y - 11.5) < .5), 'gild', .6)
    Z = -37.0
    v.where((-h, 0, Z - 4), (h, high, Z + 2), lambda X, Y, Q: (abs(Q - Z) < 1.6) & ~((abs(X) < 12) & (Y < 16 + 12 * np.sqrt(np.clip(1 - (X / 12) ** 2, 0, 1)))), wall)
    v.where((-16, 2, Z - 1), (16, 31, Z + 3), lambda X, Y, Q: (lambda q: (q > 1) & (q < 1.22))(np.where(Y > 16, np.sqrt((X / 12) ** 2 + ((Y - 16) / 12) ** 2), abs(X) / 12)), 'gild', .5)
    v.where((-14, 2, Z - 4), (14, 29, Z - 2), lambda X, Y, Q: (abs(X) < 13) & (Y < 9 + 12 * n(fl(X), Y * 0, Y * 0, 3.0)), 'candle')
    v.where((-14, 2, Z - 2), (14, 29, Z), lambda X, Y, Q: (abs(X) < 12) & (abs(Q - Z + 1) < .6) & ((X + 40) % 3.0 < .8), 'iron', .3)
    r0 = np.random.default_rng(2)
    for _ in range(26):                                                          # chains out of the dark above, each with its hook
        x, z, b = r0.uniform(-15, 15), r0.uniform(-32, 6), r0.uniform(15, 30)
        if abs(x) < 7 and z > -14:
            continue
        v.where((x - 1, b, z - 1), (x + 1, high, z + 1), lambda X, Y, Q: np.where(Y % 2 < 1, (abs(X - x) < .5) & (abs(Q - z) < .2), (abs(X - x) < .2) & (abs(Q - z) < .5)), 'coal', .8)
        v.where((x - 1.5, b - 2, z - 1.5), (x + 1.5, b, z + 1.5), lambda X, Y, Q: (X - x) ** 2 + (Y - b + 1) ** 2 + (Q - z) ** 2 < (.9 if _ % 3 else 1.3) ** 2, 'iron' if _ % 3 else 'wool', .5)
    return v


def endland(x, z):
    r = np.hypot(x, z)
    return 3.0 + .8 * np.sin(x * .23) * np.cos(z * .19) * (r > 9) + 1.5 * np.clip((r - 20) / 10, 0, 1)


def ends(wide=88, high=40, seed=31):
    """The far islands: pale ground, black needles, and round the middle the ring where the stone stood."""
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2
    r0 = np.random.default_rng(seed)

    def soil(x, y, z):
        a, c = fl(x) + .5, fl(z) + .5
        r = np.hypot(a, c)
        return np.where((abs(r - 10) < .8) | (abs(r - 6) < .6), ID['obsi'], np.where((r < 12) & (n(a * 2, a * 0, c * 2, 2.0) > .34), ID['endb'], ID['end']))
    v.where((-h, 0, -h), (h, 7, h), lambda x, y, z: (y < half(endland(fl(x) + .5, fl(z) + .5))) & (np.hypot(x, z) < h - 2 + 6 * (n(fl(x), x * 0, fl(z), 5.0) - .5)), soil)
    for x, z, w, H in ((-25, -20, 3, 30), (26, -26, 3.5, 36), (-12, -37, 3, 24), (36, -6, 2.6, 20), (-38, -2, 2.6, 17), (12, -40, 2.5, 33)):
        v.where((x - 5, 0, z - 5), (x + 5, H + 4, z + 5), lambda X, Y, Z: (np.hypot(fl(X) + .5 - x, fl(Z) + .5 - z) < w) & (Y < H + 4 * (n(fl(X), Y * 0, fl(Z), 1.5) - .5)), 'obsi', .6)
    for k in range(50):
        a, d, s = r0.uniform(0, 6.28), r0.uniform(13, 38), r0.uniform(.4, 1.5)
        x, z = d * math.sin(a), d * math.cos(a)
        if z > 0 and abs(x) < 9:
            continue
        g = float(half(endland(np.array(fl(x) + .5), np.array(fl(z) + .5))))
        v.ball((x, g, z), (s, s * .8, s), 'end', .2)
    return v


PLACE = {'forja': (hall, flat), 'pedra': (ends, endland), 'lado': (ends, flat)}
EYES = {'forja': ((7.0, 20.0),), 'pedra': ((7.0, 20.0),), 'lado': ((0.0, 30.0),), 'ceu': ((7.5, 24.0), (4.5, 12.0)), 'cova': ((-5.0, 15.5), (3.4, 5.0))}


def clear(where, x, z, room):
    """Nothing may stand between whoever looks and what is looked at."""
    for a in EYES[where]:
        a = np.array(a)
        t = np.clip((np.array((x, z)) @ a) / (a @ a), 0, 1.25)
        if np.hypot(x - a[0] * t, z - a[1] * t) < room:
            return True
    return False


def own(tex, k=1.0):
    """Each flame burns with the colour it is painted in."""
    c = tex.reshape(len(tex), -1, 3).mean(1) / 255
    c = c ** 2.0
    c = c / np.maximum(c.max(1, keepdims=True), 1e-3) * k
    return np.vstack([c, np.zeros((64 - len(c), 3))])


def kept(name, src, make):
    """The sculpture takes long to carve: keep it while its file does not change."""
    import hashlib
    import pickle
    f = os.path.join(sys.argv[2], name + '_' + hashlib.md5(open(src, 'rb').read()).hexdigest()[:8] + '.vol')
    if not os.path.exists(f):
        v = make()
        k = Vol(v.wide, v.high, v.px, v.scale, 1)
        k.m, k.l, k.noise, k.rng = v.m, v.l, None, None
        with open(f, 'wb') as o:
            pickle.dump(k, o)
    with open(f, 'rb') as o:
        return pickle.load(o)


def person(lamp=True):
    """Whoever came: one metre and eighty."""
    v = Vol(3, 3, 1, scale=16.0, seed=3)
    b = lambda lo, hi, m, l=0.0: v.where(np.array(lo) / 16, np.array(hi) / 16, lambda x, y, z: (x * 16 > lo[0]) & (x * 16 < hi[0]) & (y * 16 > lo[1]) & (y * 16 < hi[1]) & (z * 16 > lo[2]) & (z * 16 < hi[2]), m, l)
    b((-4, 0, -2), (-.4, 12, 2), 'brown', -.5), b((.4, 0, -2), (4, 12, 2), 'brown', -.5)
    b((-4, 12, -2), (4, 24, 2), 'iron2', -1), b((-8, 12, -2), (-4, 24, 2), 'iron2', -1.5), b((4, 12, -2), (8, 24, 2), 'iron2', -1.5)
    b((-4, 24, -4), (4, 32, 4), 'skin'), b((-4.5, 29, -4.5), (4.5, 33, 4.5), 'log', -1), b((-5, 3, -4), (5, 25, -2.6), 'wool', .3)
    b((-9, 9, 1), (-7, 13, 16), 'iron2', 1)
    return v


def skyland(x, z):
    r = np.hypot(x, z)
    return 2.0 + 1.6 * np.clip((r - 7) / 5, 0, 1) - 1.0 * np.clip((r - 16) / 14, 0, 1) + .5 * np.sin(x * .3) * np.cos(z * .27) * (r > 8)


def half(y):
    return np.round(np.asarray(y, float) * 2) / 2


def city(wide=88, high=40, seed=11):
    """A square that gave way under two feet, and the walls that were round it."""
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2
    r0 = np.random.default_rng(seed)
    wall = torre.pick(v, 3, size=4.0, sbrick=4, scrack=2.2, smoss=1.0, cob=1.2, tuff=1.0)
    course = lambda x, y, z: 0.9 * ((fl(y * 2) % 4) < 1) - .3

    def soil(x, y, z):
        a, c = fl(x) + .5, fl(z) + .5
        r, t = np.hypot(a, c), np.arctan2(a, c)
        q = n(a, a * 0, c, 3.0)
        crack = (abs(((t * 9 / (2 * math.pi) + .35 * np.sin(r * .55) + 50) % 1) - .5) < .9 / np.maximum(r, 2)) & (r < 21) & (r > 2)
        m = np.where(q > .66, ID['grass'], np.where(q > .55, ID['dirt'], np.where(q < .34, ID['cob'], ID['sbrick'])))
        m = np.where(r > 24 + 6 * (q - .5), np.where(q > .6, ID['podzol'], np.where(q < .36, ID['gravel'], ID['grass'])), m)
        return np.where(crack, ID['black2'], m)
    v.where((-h, 0, -h), (h, 8, h), lambda x, y, z: y < half(skyland(fl(x) + .5, fl(z) + .5)), soil, lambda x, y, z: 0 * x)
    gy = lambda x, z: float(half(skyland(np.array(fl(x) + .5), np.array(fl(z) + .5))))
    for k in range(70):                                                          # paving thrown up round the feet
        a, r = r0.uniform(0, 6.28), r0.uniform(8, 20)
        x, z, s = r * math.sin(a), r * math.cos(a), r0.uniform(.5, 1.5)
        if clear('ceu', x, z, 3.0):
            continue
        g = gy(x, z)
        v.where((x - 3, g - 1, z - 3), (x + 3, g + 3, z + 3), lambda X, y, q: (abs((X - x) * math.cos(a) - (q - z) * math.sin(a)) < s) & (abs((X - x) * math.sin(a) + (q - z) * math.cos(a) + .5 * (y - g)) < .7) & (y < g + s * 1.1), wall, course)
    def house(x, z, w, d, H, seed, arch=True):
        g = 1.0
        ang = 2.2 * r0.uniform(-1, 1)
        def f(X, Y, Q):
            a, b = X - x, Q - z
            shell = ((abs(a) < w) & (abs(b) < d)) & ((abs(a) > w - 1) | (abs(b) > d - 1))
            top = g + H * (.35 + .65 * np.clip(.5 + .5 * np.sin(np.arctan2(a, b) * 1.0 + ang), 0, 1)) + 3.0 * (n(fl(X), Y * 0, fl(Q), 2.0) - .5)
            u = np.where(abs(a) > w - 1, b, a)
            hole = (abs((u + 40) % 4.0 - 2.0) < .75) & (((Y - g) % 6.0 > 2.5) & ((Y - g) % 6.0 < 5.0))
            return shell & (Y < top) & ~hole
        v.where((x - w - 1, 0, z - d - 1), (x + w + 1, g + H + 4, z + d + 1), f, wall, course)
        for lv in (6.0, 12.0):
            if lv < H:
                v.where((x - w - 1, g + lv - 1, z - d - 1), (x + w + 1, g + lv + 1, z + d + 1), lambda X, Y, Q: (abs(X - x) < w) & (abs(Q - z) < d) & (abs(Y - g - lv) < .5) & (n(X, Y * 0, Q, 3.0) > .56), 'plank', -.6)
    for i, (x, z, w, d, H) in enumerate(((-24, -12, 6, 5, 20), (-32, 4, 5, 6, 13), (24, -16, 6, 6, 24), (33, -2, 5, 5, 15), (-12, -31, 7, 5, 17), (10, -33, 6, 5, 27), (30, -32, 6, 6, 18), (-32, -30, 6, 6, 26), (30, 14, 5, 5, 8), (-30, 20, 5, 4, 6))):
        house(x, z, w, d, H, i)
    for k in range(260):                                                         # rubble
        x, z = r0.uniform(-h + 2, h - 2), r0.uniform(-h + 2, h - 2)
        if math.hypot(x, z) < 9 or clear('ceu', x, z, 3.0):
            continue
        g, s = gy(x, z), r0.uniform(.4, 1.1)
        v.where((x - 2, g - .5, z - 2), (x + 2, g + 2, z + 2), lambda X, y, q: (abs(X - x) < s) & (abs(q - z) < s * .8) & (y < g + s), wall, course)
    return v, gy


def deadland(x, z):
    pit = ((np.abs(x) < 9.5) & (z < -13) & (z > -31))
    return np.where(pit, .5, 2.5 + .5 * np.sin(x * .21 + 1) * np.cos(z * .17) + 1.2 * np.clip((np.hypot(x, z) - 26) / 14, 0, 1))


def graves(wide=88, high=26, seed=29):
    """Row after row, all the same, none with a name; a candle at each that somebody still remembers. Behind him the last one, open, far too large."""
    v = Vol(wide, high, 4, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2
    r0 = np.random.default_rng(seed)

    def soil(x, y, z):
        a, c = fl(x) + .5, fl(z) + .5
        q = n(a, a * 0, c, 3.5)
        way = abs(a + 1.0 * np.sin(c * .2)) < 1.9
        m = np.where(q > .62, ID['podzol'], np.where(q < .36, ID['dirt'], ID['grass']))
        m = np.where(way & (n(a * 2, a * 0, c * 2, 1.0) > .3) & (c > -13), ID['soul'], m)
        rim = (abs(a) < 12) & (c < -11) & (c > -34)
        return np.where(rim | (y < 2), np.where(q > .5, ID['root'], ID['mud']), m)
    v.where((-h, 0, -h), (h, 6, h), lambda x, y, z: y < half(deadland(fl(x) + .5, fl(z) + .5)), soil)
    gy = lambda x, z: float(half(deadland(np.array(fl(x) + .5), np.array(fl(z) + .5))))
    for k in range(60):                                                          # the earth that came out of the last one
        s = r0.choice((-1, 1))
        x, z, r = s * r0.uniform(11, 15), r0.uniform(-31, -14), r0.uniform(1.2, 2.8)
        v.ball((x, 2.4, z), (r, r * .95, r), 'root' if k % 3 else 'mud', .2)
    lamps, rows = [], [z for z in range(-38, 40, 4)]
    stones = [(x + (.0 if i % 2 else 1.2), z) for i, z in enumerate(rows) for x in range(-41, 42, 3)]
    for i, (x, z) in enumerate(stones):
        x, z = x + r0.normal() * .22, z + r0.normal() * .2
        if abs(x) < 3.6 or (abs(x) < 17 and z < -9) or (abs(x) < 6 and -10 < z < 3) or abs(x) > h - 2 or abs(z) > h - 2 or clear('cova', x, z, 2.2):
            continue
        g, H, w, a, b = gy(x, z), r0.uniform(1.3, 2.3), r0.uniform(.55, .8), r0.normal() * .09, r0.normal() * .10
        kind, mat = r0.integers(0, 5), ('sbrick', 'tuff', 'cob', 'smoss', 'deep')[r0.integers(0, 5)]

        def f(X, Y, Q):
            u, t, q = X - x - a * (Y - g), Y - g, Q - z - b * (Y - g)
            if kind == 0:
                return ((abs(u) < .2) & (t < H + .6) | (abs(u) < .72) & (abs(t - H * .78) < .2)) & (abs(q) < .2) & (t > -.5)
            return (abs(u) < w) & (t > -.5) & (t < H - .8 * (u / w) ** 2 * (kind > 2)) & (abs(q) < .25)
        v.where((x - 1.6, g - .5, z - 1.6), (x + 1.6, g + 3.6, z + 1.6), f, mat, lambda X, Y, Q: .8 * (n(X, Y, Q, .6) - .5) - .4 * (Y < g + .4))
        v.where((x - 1, g - .5, z), (x + 1, g + .8, z + 2.6), lambda X, Y, Q: ((X - x) / .8) ** 2 + ((Q - z - 1.3) / 1.2) ** 2 + ((Y - g) / .42) ** 2 < 1, 'root' if i % 3 else 'dirt', .2)
        if r0.random() < .22:
            cx, cz = x + r0.choice((-1, 1)) * .5, z + .6
            hh = r0.uniform(.35, .7)
            v.where((cx - .5, g, cz - .5), (cx + .5, g + 1.2, cz + .5), lambda X, Y, Q: (abs(X - cx) < .13) & (abs(Q - cz) < .13) & (Y < g + hh), 'bone', .8)
            v.where((cx - .5, g, cz - .5), (cx + .5, g + 1.4, cz + .5), lambda X, Y, Q: (abs(X - cx) < .13) & (abs(Q - cz) < .13) & (Y > g + hh) & (Y < g + hh + .25), 'candle')
            lamps.append(((cx, g + hh + .35, cz + .1), (1.0, .55, .20), 1.5, .45))
    for x, z, H in ((-19, -6, 13), (21, -12, 15), (-31, -26, 14), (32, 9, 11), (-34, 14, 10), (14, -37, 16)):        # trees nobody cut
        g = gy(x, z)
        top = np.array((x + 2 * (r0.random() - .5), g + H, z + 2 * (r0.random() - .5)))
        v.tube([(x, g - 1, z), (x + .6, g + H * .5, z - .4), top], .85, .25, 'log', (-.5, .5))
        for i in range(8):
            t, a = .34 + .08 * i, r0.random() * 6.28
            b = np.array((x + (top[0] - x) * t, g + H * t, z + (top[2] - z) * t))
            L = (1.2 - t) * H * .5
            v.tube([b, b + (math.cos(a) * L * .6, L * .25, math.sin(a) * L * .6), b + (math.cos(a + .5) * L, L * .75, math.sin(a + .5) * L)], .34, .12, 'log', (-.3, .6))
    return v, gy, lamps


def above(where, aim):
    """Over the giant, the wound the star left coming down; behind the Gravedigger, a moon that does not rise any more."""
    old, m = cena.sky, np.array(aim, float) / np.linalg.norm(aim)
    side = np.cross(m, (0, 1, 0))
    side /= np.linalg.norm(side)
    up = np.cross(side, m)

    def sky(D, seed=5):
        c = old(D, seed)
        f = np.maximum(D @ m, 1e-3)
        a, b = np.round((D @ side) / f * 90) / 90, np.round((D @ up) / f * 90) / 90
        front = D @ m > .05
        if where == 'ceu':
            w = .018 + .10 * np.clip(b, 0, 2) ** 1.3
            bend = a - .10 * np.sin(b * 3.0) - .16 * b
            torn = np.exp(-(bend / (w * (1 + .35 * np.sin(b * 31)))) ** 2) * np.clip(b * 2.2, 0, 1) * front
            c = c * .75 + torn[:, None] * np.array((.10, .20, .36)) + (np.exp(-(bend / (w * .30)) ** 2) * np.clip(b * 2, 0, 1) * front)[:, None] * np.array((.40, .62, .85))
            return c + (np.exp(-np.clip(D[:, 1], 0, 1) * 6) * front)[:, None] * np.array((.018, .034, .055))
        d = np.hypot(a, b)
        c = c * .8 + (np.exp(-np.maximum(0, d - .36) * 4.5) * front)[:, None] * np.array((.060, .068, .078))
        disc = (d < .36) & front
        spots = .5 + .25 * np.sin(a * 17 + 2) * np.cos(b * 13) + .25 * np.sin(a * 7 - b * 9)
        c[disc] = (np.array((.25, .27, .28)) * (.62 + .5 * spots[disc])[:, None])
        return c
    return sky


if __name__ == '__main__':
    jar, out, what = sys.argv[1:4]
    big = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    use()
    cena.ID = dict(ID)
    cena.FAINT = .03
    tex = textures(jar)
    here = what.split('_')[0]
    near = what.endswith('perto')
    if here in PLACE:
        made, lay = PLACE[here]
        if here == 'lado':
            v = Vol(88, 4, 8, scale=16.0, seed=1)
            v.where((-44, 0, -44), (44, 3, 44), lambda x, y, z: y < 2, lambda x, y, z: np.where((fl(x) + fl(z)) % 2 == 0, ID['deep'], ID['dtile']))
        else:
            v = made()
        gy = lambda x, z: float(half(lay(np.array(fl(x) + .5), np.array(fl(z) + .5))))
        things = [cena.Thing(v, tex)]
        put = lambda a, x, z, yaw: things.append(cena.Thing(a, tex, (x, gy(x, z), z), yaw, shine=(1, 1, 1.15)))
        import importlib
        lamps, pos = [], {'forja': (('forja', 0, -2, 10),), 'pedra': (('pedra', 0, -2, 10),), 'lado': (('forja', -2.6, 0, 12), ('pedra', 12.4, 0, -8))}[here]
        man = {'forja': ((3.6, 9.0, 200),), 'pedra': ((-3.6, 9.5, 165),), 'lado': ((-16.6, 1.5, 15),)}[here]
        for x, z, yaw in man:
            put(person(), x, z, yaw)
        if here == 'pedra' or here == 'lado':
            put(obsidilith(), *{'pedra': (-10.5, 1.5, 30), 'lado': (-12.9, 0, 18)}[here])
        for n, x, z, yaw in pos:
            who = importlib.import_module(n)
            who.use()
            t = who.textures()
            g, c, sn = gy(x, z), math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            things.append(cena.Thing(kept(n, who.__file__, who.whole), t, (x, g, z), yaw, shine=own(t, .9)))
            pt = lambda a, b, d: (x + (c * a + sn * d) / 16, g + b / 16, z + (-sn * a + c * d) / 16)
            if n == 'forja':
                hot = (1.0, .46, .14)
                lamps += [(pt(0, 92, 48), hot, 14.0, .4), (pt(0, 62, 46), hot, 9.0, .3), (pt(0, 100, -12), hot, 8.0, .3), (pt(-52, 196, 52), hot, 7.0, .8), (pt(26, 206, -24), hot, 4.0, .6)]
            else:
                lamps += [(pt(0, 112, 46), (.62, .58, 1.0), 26.0, .3), (pt(83, 104, 58), (.5, .45, 1.0), 4.0, .4), (pt(-80, 50, 50), (.5, .45, 1.0), 4.0, .4)]
        view = {'forja': dict(eye=(6.4, 4.4, 18.5), look=(-.4, 7.4, 0), fov=58, mist=60.0, moon=.55, fogc=(.090, .036, .018)),
                'forja_perto': dict(eye=(-3.4, 6.6, 13.0), look=(.2, 7.8, 0), fov=52, mist=80.0, moon=.75, fogc=(.090, .036, .018)),
                'pedra': dict(eye=(5.6, 5.0, 18.5), look=(-1.4, 8.0, 0), fov=60, mist=90.0, moon=1.25, fogc=(.040, .034, .070)),
                'pedra_perto': dict(eye=(-4.6, 7.4, 12.5), look=(.4, 9.6, 0), fov=54, mist=90.0, moon=1.35, fogc=(.040, .034, .070)),
                'lado': dict(eye=(1.4, 6.0, 48.0), look=(1.4, 6.6, 0), fov=35, mist=160.0, moon=1.6, fogc=(.050, .056, .078))}[what]
        eye = np.array(view['eye'])
        if here == 'forja':
            lamps += [((0, 10, -30), (1.0, .42, .12), 420.0, 3.0), ((-12.3, 3.2, 4), (1.0, .42, .12), 9.0, .8), ((12.3, 3.2, 4), (1.0, .42, .12), 9.0, .8), (tuple(eye + (-3, 5, 1)), (1.0, .74, .52), 55.0, .2)]
            cena.sky = lambda D, seed=5: np.array((.012, .007, .006)) + np.exp(-np.abs(D[:, 1:2]) * 5) * np.array((.040, .014, .006))
        else:
            lamps.append((tuple(eye + (3, 6, 1)), (.86, .84, 1.0), 75.0 if here == 'pedra' else 260.0, .2))
            old = cena.sky
            if here == 'pedra':
                cena.sky = lambda D, seed=5: old(np.stack([D[:, 0], abs(D[:, 1]) * .8 + .2, D[:, 2]], 1), seed) * (1.2, .9, 1.3) + np.array((.016, .010, .034)) * (.5 + .5 * np.sin(np.round(D[:, 0:1] * 40) / 40 * 5 + np.round(D[:, 1:2] * 40) / 40 * 7)) + np.exp(-np.abs(D[:, 1:2]) * 5) * np.array((.040, .030, .075))
    else:
        if here == 'ceu':
            import atlante as who
            v, gy = city()
            lamps, at, yaw = [], (0, 0), 8
        else:
            import coveiro as who
            v, gy, lamps = graves()
            at, yaw = (0, -3.5), 6
        things = [cena.Thing(v, tex)]
        man = {'ceu': (3.6, 7.6, 205), 'cova': (-3.6, 5.4, 165)}[here]
        things.append(cena.Thing(person(), tex, (man[0], gy(*man[:2]), man[1]), man[2]))
        who.use()
        g = gy(*at) - .1
        t = who.textures() * (.80 if here == 'ceu' else 1)
        things.append(cena.Thing(kept(what.split('_')[0], who.__file__, who.whole), t, (at[0], g, at[1]), yaw, shine=own(t, .62 if here == 'ceu' else .8)))
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        pt = lambda x, y, z: (at[0] + (c * x + s * z) / 16, g + y / 16, at[1] + (-s * x + c * z) / 16)
        if here == 'ceu':
            cold = (.55, .78, 1.0)
            st = who.STAR + np.array((0, who.UP, 0))
            lamps += [(pt(*(st + np.array(d) * (who.SR + 9))), cold, p, .5) for d, p in (((0, -.55, .85), 9.0), ((.9, -.5, .9), 5.0), ((-.9, -.5, .9), 5.0), ((0, 1, 0), 8.0), ((0, -.9, .9), 10.0))]
            view = dict(eye=(5.4, 3.9, 14.5), look=(-.2, 7.4, 0), fov=62, mist=70.0, moon=1.0, fogc=(.050, .066, .105)) if not near else dict(eye=(4.5, 7.5, 11.5), look=(0, 11.0, 0), fov=52, mist=90.0, moon=1.0, fogc=(.050, .066, .105))
        else:
            view = dict(eye=(-5.0, 5.4, 12.5), look=(.5, 7.6, -4), fov=60, mist=70.0, moon=1.25, fogc=(.050, .060, .078)) if not near else dict(eye=(3.4, 8.2, 8.0), look=(.2, 9.4, -3.0), fov=52, mist=70.0, moon=1.25, fogc=(.050, .060, .078))
            v2 = things[-1]
            for k in range(7):                                                       # a light where each flame is
                m = who.MID['f%d' % (k + 1)] if hasattr(who, 'MID') else ID['f%d' % (k + 1)]
                w = np.argwhere(v2.m == m)
                if len(w):
                    p = (w.mean(0) + .5) * v2.cell + v2.lo
                    p = p @ v2.R.T + v2.at
                    f = np.array((.0, .3, .9 if k not in (0, 1, 2, 3, 4, 5) else .5))
                    lamps.append((tuple(p + f), tuple(v2.shine[m] / 1.0), 2.6 if k < 6 else 6.0, .5))
            eye = np.array(view['eye'])
            lamps = sorted(lamps, key=lambda l: np.linalg.norm(np.array(l[0]) - eye))[:12]
        if True:
            eye = np.array(view['eye'])
            lamps.append((tuple(eye + (4.0, 5.0, 1.0)), (.95, .80, .62), 60.0 if here == 'cova' else 38.0, .2))
        cena.sky = above(here, {'ceu': (-.35, .30, -1), 'cova': (.34, .20, -1)}[here] if not near else {'ceu': (-.3, .42, -1), 'cova': (-.5, .20, -1)}[here])
        print('made', round(time.time() - t0, 1))
    im = cena.paint(things, W=int(1280 * big), H=int(900 * big), lamps=lamps, bright=1.45, **view)
    im.save(os.path.join(out, "cena_" + what + ".png"))
    print(what, 'seconds', round(time.time() - t0, 1))
