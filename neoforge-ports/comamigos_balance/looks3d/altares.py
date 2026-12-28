"""The places of the other four lineages, as the lair is the Dracônico's (covil.py): sculptures that stand in the world.
demon   Altar do Pacto     5 Trono de Cinzas
elf     Espelho de Luar    5 Espelho da Lua
ent     Semente-Mãe        5 Árvore-Mãe
fallen  Relicário Partido  5 Trono Vazio
Each lineage has its own set of materials (at most 15: a quad keeps its material in four bits); 'lava' is always what shines.
usage: python altares.py <preview dir> [demon elf ent fallen]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from covil_vol import ID, MATS, Vol, preview, spline  # noqa: E402
from covil import chain, dais, hx, octa, smooth, tones  # noqa: E402

SETS = {
    'demon': ['', 'stone', 'brick', 'lava', 'horn', 'bone', 'gold', 'iron', 'ash', 'crim', 'wax', 'soul'],
    'elf': ['', 'stone', 'brick', 'lava', 'silver', 'bark', 'leaf', 'leafl', 'night', 'gold', 'water'],
    'ent': ['', 'stone', 'brick', 'lava', 'wood', 'woodd', 'moss', 'leaf', 'leafl', 'leafd', 'bloom', 'shroom', 'hive'],
    'fallen': ['', 'stone', 'brick', 'lava', 'bone', 'iron', 'hide', 'heart', 'flesh', 'wax', 'skin'],
}
SHINE = {'lava', 'soul'}
RAMPS = {
    'demon': {'stone': '#0f0c0e #191417 #241c20 #31272b #413438 #55454a', 'brick': '#1d0a0c #2c0f12 #3f1518 #541d1f #6d2828', 'lava': '#8a1608 #c0260a #e84a0e #ff7a1a #ffab36 #ffe08a',
              'horn': '#1a1112 #2a1a19 #3f2722 #58382e #75503f #987058', 'bone': '#4a3f33 #6b5d4a #8f7f66 #b3a387 #d3c6aa #ece3cd', 'gold': '#4a2a0a #74440f #a06718 #c88d26 #e6b445 #f8d878',
              'iron': '#141112 #231e20 #352e31 #4b4246 #675b60 #8a7c81', 'ash': '#2b2728 #3b3637 #4d4747 #615a59 #78706d #918884', 'crim': '#33080b #4c0d10 #681416 #871d1c #a62a24 #c33f30',
              'wax': '#8f7a5c #b59e7c #d2bd9b #e8d8ba #f6ecd6', 'soul': '#0a4a58 #12808c #2ab8bc #6fe4dc #d2fff6'},
    'elf': {'stone': '#5a6476 #717d90 #8a97aa #a5b2c4 #c0ccdb #dbe4ef', 'brick': '#6a7588 #8693a6 #a3b0c2 #bfcbda #d9e3ee', 'lava': '#6aa8ec #8cc2f8 #aed8ff #cfe9ff #ecf7ff #ffffff',
            'silver': '#3a4250 #566070 #768296 #98a6ba #b9c6d8 #e6eef8', 'bark': '#6a7280 #8a93a0 #a7afba #c2c9d1 #dadfe5 #f2f5f8', 'leaf': '#12303c #1a4450 #245a66 #317480 #45919a #63afb4',
            'leafl': '#3a6f86 #5490a6 #74b0c2 #98cbd8 #bfe3ea #e2f6f8', 'night': '#050810 #0b1224 #111c38 #182850 #22386c #2f4d8c', 'gold': '#6e561c #947527 #b99636 #d6b750 #ebd47a #f8ebb0', 'water': '#0a1a36 #0f274c #163764 #1f4c80 #2f699e #58a0cc'},
    'ent': {'stone': '#2b2f2f #3b403f #4d5350 #626863 #7a8078 #949a8f', 'brick': '#33382f #454b3f #5a6151 #717965 #8b937c', 'lava': '#b5620e #dc8a1c #f3b236 #fdd566 #ffeb9c #fffbe0',
            'wood': '#3a2817 #503921 #694c2d #84623b #a07b4d #bd9764', 'woodd': '#1c120a #2b1d11 #3d2a19 #513a24 #674b30 #7f5f3f', 'moss': '#1c2a10 #2a3d17 #3b5420 #4f6d2b #668839 #82a54b',
            'leaf': '#143a12 #1d5218 #286b1f #368428 #4a9d34 #66b547', 'leafl': '#2c5c16 #3f7d1e #559b28 #70b437 #90cc4c #b4e26e', 'leafd': '#0b260e #103512 #164517 #1e561d #286824 #347b2d',
            'bloom': '#b8a878 #d6c898 #ece0b8 #f8f0d4 #fffbec', 'shroom': '#5a1f18 #7c2a1e #a13a26 #c2553a #d9805e #f7e3cf', 'hive': '#6b4310 #90601a #b58128 #d6a43c #efc65c'},
    'fallen': {'stone': '#121117 #1b1a22 #26252f #33323d #43424e #565462', 'brick': '#17161d #23222b #31303b #42404c #55535f', 'lava': '#2c1470 #4a1fd0 #6a38f0 #8a64ff #b8a4ff #ece6ff',
               'bone': '#5e5447 #7f7363 #a39784 #c8bca8 #ddd4c4 #f0eadf', 'iron': '#2a2624 #3d3733 #554c45 #6f6459 #8c7f70 #ab9c89', 'hide': '#0f0c16 #191422 #261f33 #352c46 #463b5a #5b4e72',
               'heart': '#1b1130 #2b1c49 #3f2b66 #574084 #6f55a0 #8f76bd', 'flesh': '#1a1520 #28212f #382f41 #4a4054 #5f536a #776a82', 'wax': '#7d7466 #a09683 #bfb5a1 #d9d0be #eee7d8', 'skin': '#141019 #1f1926 #2c2435 #3b3146 #4b4058 #5f526c'},
}


def use(race):
    """From here on the sculptures are made of this lineage's materials."""
    MATS[:] = SETS[race]
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update(ID[m] for m in MATS if m in SHINE)


def textures(race):
    y, x = np.mgrid[0:16, 0:16]
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        ramp, v = RAMPS[race][m].split(), 0.6 * smooth(i * 7 + 1, 2) + 0.4 * smooth(i * 7 + 2)
        if m in ('wood', 'woodd', 'bark', 'horn'):                                # long grain; birch lines on the silver tree
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.65 + smooth(i * 7 + 3, 1) * 0.35
        if m in ('leaf', 'leafl', 'leafd', 'bloom', 'moss'):
            v = 0.35 * smooth(i * 7 + 4, 1) + 0.65 * smooth(i * 7 + 5, 0)
        if m == 'hive':
            v = np.where(y % 4 == 3, 0.05, 0.45 + 0.5 * v)
        if m in ('skin', 'hide'):
            v = 0.6 * v + 0.4 * (np.sin(x * math.pi / 4 + 0.9 * np.sin(y * math.pi / 8)) + 1) / 2
        if m in SHINE:
            v = (0.55 + 0.45 * v) if race == 'elf' else 1 - np.abs(np.sin(x * math.pi / 8 + 1.6 * np.sin(y * math.pi / 8))) * 0.55 - 0.45 * v
        c = tones(np.clip(v, 0, 0.999), ramp)
        if m == 'brick':
            row = np.where(y // 8 == 1, 8, 0)
            bx = (x + row) % 16
            c[(y % 8 == 7) | (bx == 15)] = np.array(hx(ramp[0]), float) * 0.6
            e = (y % 8 == 0) & (bx != 15)
            c[e] = c[e] * 1.2 + 6
        if m == 'bark':
            for a, b, w in ((2, 3, 4), (9, 7, 3), (5, 12, 5), (12, 14, 3)):
                c[b, a:a + w] = hx('#2c3440')
        if m == 'crim':
            c[(smooth(77) > 0.8)] = hx(ramp[0])
        t[i] = c
    return t


# ------------------------------------------------------------------------------------------------ shared pieces
def candle(v, x, z, y, h, r=2.2, fire='lava'):
    v.tube([(x, y, z), (x + 0.3, y + h, z)], r, r * 0.85, 'wax', (-0.6, 1.2))
    v.ball((x + r * 0.7, y + h * 0.7, z + r * 0.7), (1.2, 2.4, 1.2), 'wax', 1)
    v.ball((x, y + h + 2.2, z), (1.1, 2.0, 1.1), fire)


def candles(v, spots, seed=1, fire='lava'):
    """A clump of candles of different heights at each (x, z, y, how many)."""
    r = np.random.default_rng(seed)
    for x, z, y, n in spots:
        for i in range(n):
            a, d = r.random() * 6.28, 0 if i == 0 else 4 + 3.5 * r.random()
            candle(v, x + d * math.cos(a), z + d * math.sin(a), y, 13 - 2 * i + r.random() * 4 if i == 0 else 4 + r.random() * 6, 2.3 if i == 0 else 1.8, fire)


def fire(v, p, h, w, mat='lava', seed=0):
    x, y, z = p
    r = np.random.default_rng(seed)
    v.ball((x, y + w * 0.6, z), (w, w * 0.8, w), mat)
    for i in range(5):
        a, k = i * 1.26 + r.random(), (1.0, 0.62, 0.78, 0.5, 0.66)[i]
        q = (x + math.cos(a) * w * 0.5, y + w * 0.5, z + math.sin(a) * w * 0.5)
        v.tube([q, (q[0] + math.cos(a) * w * 0.3, y + h * k * 0.55, q[2] + math.sin(a) * w * 0.3), (x + math.cos(a + 0.8) * w * 0.35, y + h * k, z + math.sin(a + 0.8) * w * 0.35)], w * 0.5, 0.8, mat)


def block(v, x0, x1, y0, y1, z0, z1, mat, lvl=0.0, edge=1.4):
    """A squared stone with lit upper edges."""
    v.where((x0, y0, z0), (x1, y1, z1), lambda x, y, z: (x >= x0) & (x < x1) & (y >= y0) & (y < y1) & (z >= z0) & (z < z1), mat,
            lambda x, y, z: lvl + edge * ((y > y1 - v.s) & ((x < x0 + v.s) | (x > x1 - v.s) | (z > z1 - v.s) | (z < z0 + v.s))))


def rivers(seed, n, r0, r1, at=(0, 0), step=7, turn=0.45, fork=0.22):
    """Cracks as broken lines that run outwards and fork; -> f(x, z) = distance to the nearest one, less its width there."""
    r = np.random.default_rng(seed)
    seg, todo = [], [(math.radians(360 / n * i + 30 * r.random()), r0, None, 1.5) for i in range(n)]
    while todo:
        a, q, p, w = todo.pop()
        p = p or (at[0] + q * math.cos(a), at[1] + q * math.sin(a))
        h = a
        while q < r1 and w > 0.5:
            h = a + (r.random() - 0.5) * 2 * turn
            e = (p[0] + step * math.cos(h), p[1] + step * math.sin(h))
            seg.append((p, e, w))
            if r.random() < fork:
                todo.append((a + (0.7 if r.random() < 0.5 else -0.7), q + step, e, w * 0.75))
            p, q, w = e, q + step, w * 0.95

    def f(x, z):
        d = np.full(np.broadcast(x, z).shape, 99.0)
        for (ax, az), (bx, bz), w in seg:
            t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
            d = np.minimum(d, np.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)) - w)
        return d
    return f


def carve(v, y, f, r, mat='lava', deep=2):
    """Lines cut in the top of a floor, filled with what shines."""
    v.where((-r, y - deep, -r), (r, y, r), lambda x, yy, z: f(x, z) & (yy > y - deep) & (yy < y), mat)


# ------------------------------------------------------------------------------------------------ Demon: Trono de Cinzas
def ram(v, at, k, horns=1.0):
    """A ram's skull looking at whoever comes: long muzzle down, deep sockets, horns turned once and a half on themselves."""
    X, Y, Z = at
    P = lambda x, y, z: (X + x * k, Y + y * k, Z + z * k)
    v.tube([P(0, 3.0, -1.5), P(0, 1.6, 0.8), P(0, -1.5, 1.8)], 3.3 * k, 2.6 * k, 'bone', (0, 0.4), flat=(1.05, 1, 0.8))
    v.tube([P(0, -1, 1.8), P(0, -5.0, 3.2), P(0, -8.6, 3.8)], 2.3 * k, 1.3 * k, 'bone', (0.2, 1.0), flat=(1, 1, 0.85))
    v.ball(P(0, -8.8, 3.9), (1.7 * k, 1.1 * k, 1.2 * k), 'bone', 0.8)
    v.tube([P(0, 2, 3.0), P(0, -3, 4.3), P(0, -7, 4.9)], 0.5 * k, 0.3 * k, 'bone', (1.8, 1.8))
    for s in (1, -1):
        v.ball(P(2.0 * s, 0.4, 2.0), (1.35 * k, 1.15 * k, 1.5 * k), 'iron', -3)
        v.ball(P(2.1 * s, 0.4, 2.6), (0.8 * k, 0.6 * k, 0.9 * k), 'soul')
        v.tube([P(0.7 * s, 1.9, 3.0), P(2.2 * s, 2.1, 2.7), P(3.5 * s, 0.7, 1.4)], 0.8 * k, 0.5 * k, 'bone', (0.8, 1.6))
        v.tube([P(3.2 * s, -0.4, 1.0), P(2.8 * s, -2.4, 1.8), P(1.6 * s, -4.6, 2.8)], 0.7 * k, 0.4 * k, 'bone', (0, 1))
        v.ball(P(0.75 * s, -7.4, 4.8), (0.45 * k, 1.1 * k, 0.6 * k), 'iron', -3)
        for n in range(4):
            v.tube([P(1.3 * s, -5.4 - n * 0.9, 3.2), P(1.35 * s, -6.6 - n * 0.9, 3.5)], 0.4 * k, 0.2 * k, 'bone', (1, 2))
        pts = []
        for n in range(15):                                                       # the horn: a spiral that walks away from the head
            q = n / 14
            a, r = math.radians(150 - 500 * q), (6.6 - 4.4 * q) * horns
            pts.append(P((3.0 + 9.0 * q ** 1.15 * horns + 3.2 * math.sin(q * 3.1)) * s, 1.6 + r * math.sin(a) * 1.0 - 0.5, -3.6 - r * math.cos(a) * 0.95 - 1))
        v.tube(pts, 2.5 * k, 0.5 * k, 'horn', (-1.0, 2.4), rings=22, depth=1.2)


def demon5():
    v = Vol(11, 12, 2, seed=61)
    dais(v, [(85, 0, 6), (70, 6, 12), (55, 12, 18)], stairs=15, broken=1.4, seed=2)
    star = [(46 * math.sin(math.radians(144 * i)), 46 * math.cos(math.radians(144 * i))) for i in range(6)]

    def lines(x, z):
        d = np.hypot(x, z)
        m = (np.abs(d - 48) < 1.4)
        for (ax, az), (bx, bz) in zip(star, star[1:]):
            q = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
            m |= np.hypot(x - ax - q * (bx - ax), z - az - q * (bz - az)) < 1.2
        return m
    carve(v, 18, lines, 52)
    # ash drifted against the back and the sides
    for x, z, r, h in ((-52, -36, 32, 26), (50, -42, 34, 30), (0, -62, 40, 30), (-64, 24, 18, 11), (66, 20, 17, 10)):
        v.where((x - r, 0, z - r), (x + r, 6 + h * 1.5, z + r), lambda X, Y, Z: (octa(X, Z) < 83) & (Y < 4 + h * np.clip(1 - np.hypot(X - x, Z - z) / r, 0, 1) ** 0.9 * (0.75 + 0.5 * v.noise(X, 0 * X, Z, 8)) - 2),
                lambda X, Y, Z: np.where(v.noise(X, Y, Z, 3) > 0.83, ID['lava'], ID['ash']), lambda X, Y, Z: (v.noise(X, Y, Z, 4) - 0.5) * 2, over=False)
    # the throne: a seat of burnt brick, a back like a door of iron, blades of iron above it
    block(v, -24, 24, 18, 25, -46, -2, 'stone', 0.2)
    block(v, -19, 19, 25, 41, -44, -8, 'brick', 0.2)
    block(v, -17, 17, 41, 45, -42, -7, 'crim', 0.8)
    for s in (1, -1):
        block(v, *sorted((15 * s, 23 * s)), 25, 57, -44, -8, 'brick', 0)
        block(v, *sorted((14 * s, 24 * s)), 57, 61, -45, -5, 'iron', 0.8)
        v.tube([(19 * s, 61, -8), (19 * s, 67, -4), (19 * s, 60, 1), (19 * s, 52, -3)], 4.6, 2.2, 'horn', (0, 2), rings=6)
        block(v, *sorted((17 * s, 21 * s)), 30, 50, -9, -6, 'lava', 0, 0)
    v.where((-22, 41, -48), (22, 124, -38), lambda x, y, z: (np.abs(x) < 20 - (y - 41) * 0.055) & (z > -48) & (z < -39), 'iron', lambda x, y, z: 1.0 * (np.abs(x) > 16 - (y - 41) * 0.055) - 0.2)
    v.where((-15, 48, -41), (15, 112, -36), lambda x, y, z: (np.abs(x) < 13.5 - (y - 48) * 0.04) & (z > -40) & (z < -37), 'crim', lambda x, y, z: 0.6 - 1.2 * ((x + 100) % 9 < 1.6))
    arch = lambda x, y, g: np.abs(x) < np.where(y < 128, 27 - g, np.sqrt(np.maximum(0, (66 - g) ** 2 - (y - 128) ** 2)) - 39)
    v.where((-30, 96, -50), (30, 188, -40), lambda x, y, z: arch(x, y, 0) & (y > 98) & (z > -49) & (z < -42), 'iron', lambda x, y, z: 0.4 + 1.4 * ~arch(x, y, 4))
    v.where((-30, 100, -46), (30, 188, -38), lambda x, y, z: arch(x, y, 5) & ~arch(x, y, 7.5) & (y > 102) & (z > -44) & (z < -40), 'lava')
    v.where((-30, 100, -46), (30, 188, -38), lambda x, y, z: arch(x, y, 9) & (y > 102) & (z > -44) & (z < -41), 'crim', lambda x, y, z: 0.8 - 1.4 * ((x + 100) % 9 < 1.6))
    for s, x, y, h in ((1, 27, 112, 26), (-1, 27, 112, 26), (1, 25, 146, 24), (-1, 25, 146, 24)):
        v.tube([(x * s, y, -46), ((x + 9) * s, y + h * 0.45, -46), ((x + 8) * s, y + h, -46)], 4.2, 0.8, 'iron', (0.4, 2.2))
    v.tube([(0, 176, -46), (0, 191, -46)], 3.4, 0.8, 'iron', (0.8, 2.4))
    ram(v, (0, 120, -34), 3.3)
    for s in (1, -1):                                                             # great claws of horn out of the ground, a fire held in each
        v.tube([(66 * s, 0, -30), (80 * s, 34, -32), (78 * s, 74, -26), (60 * s, 104, -14)], 9.5, 1.4, 'horn', (-1.4, 2.2), rings=13, depth=1.2)
        v.tube([(70 * s, 0, 12), (80 * s, 22, 14), (78 * s, 46, 18), (66 * s, 62, 22)], 7.5, 1.2, 'horn', (-1.4, 2.2), rings=9, depth=1.2)
        chain(v, (59 * s, 100, -14), (24 * s, 59, -10), 12, 2.6, 'iron')
        # a fire basin at each side of the stairs
        x = 34 * s
        block(v, x - 6, x + 6, 18, 23, 32, 44, 'brick', 0.4)
        v.tube([(x, 23, 38), (x, 38, 38)], 3.4, 2.6, 'iron', (0, 1), rings=4)
        v.where((x - 11, 37, 27), (x + 11, 47, 49), lambda X, Y, Z: (np.hypot(X - x, Z - 38) < 4 + (Y - 37) * 0.75) & (Y < 47), 'iron', lambda X, Y, Z: (Y - 42) * 0.25)
        fire(v, (x, 45, 38), 27, 7.5, 'lava', 3 + s)
        for n in range(3):
            q = 0.8 + n * 1.2
            v.tube([(x + 10 * math.cos(q * 2), 44, 38 + 10 * math.sin(q * 2)), (x + 13 * math.cos(q * 2), 54, 38 + 13 * math.sin(q * 2))], 1.8, 0.5, 'horn', (0, 2))
    # where the pact is sealed: a small altar with the blue fire of souls
    block(v, -9, 9, 18, 22, 14, 30, 'brick', 0.5)
    block(v, -7, 7, 22, 31, 16, 28, 'stone', 0.3)
    block(v, -10, 10, 31, 34, 13, 31, 'gold', 0.6)
    fire(v, (0, 34, 22), 19, 5.2, 'soul', 9)
    candles(v, [(-50, 24, 12, 4), (51, 26, 12, 4), (-30, 10, 18, 3), (31, 8, 18, 3), (-62, 44, 6, 3), (62, 46, 6, 3), (-24, 62, 6, 4), (25, 61, 6, 4), (-42, -8, 18, 3), (43, -10, 18, 3)], 4)
    return v


# ------------------------------------------------------------------------------------------------ Elfo: Espelho da Lua
def leaves(v, p, r, mats, seed=0, n=5, flat=0.75, keep=None):
    """A clump of leaves: a few rough balls, lighter on top."""
    q = np.random.default_rng(seed)
    for i in range(n):
        o = (q.random(3) - 0.5) * r * (1.5, 0.8, 1.5) if i else np.zeros(3)
        c, R = np.array(p, float) + o, r * (1 if i == 0 else 0.55 + 0.25 * q.random())
        v.where(c - R * 1.3, c + R * 1.3, lambda x, y, z: (((x - c[0]) / R) ** 2 + ((y - c[1]) / (R * flat)) ** 2 + ((z - c[2]) / R) ** 2 <= 0.55 + 0.75 * v.noise(x, y, z, 4)) & (v.noise(x + 50, y, z, 2.6) > 0.30),
                lambda x, y, z: np.where(v.noise(x, y, z, 5) + (y - c[1]) / R * 0.35 > 0.62, ID[mats[1]], np.where((y - c[1]) / R < -0.25, ID[mats[2]], ID[mats[0]])),
                lambda x, y, z: 1.6 * (y - c[1]) / R + (v.noise(x, y, z, 2.3) - 0.5) * 2.4, over=False)


def elf5():
    v = Vol(11, 12, 2, seed=62)
    dais(v, [(85, 0, 4), (73, 4, 8), (61, 8, 12)], stairs=17, broken=0.7, seed=3)
    for r, y in ((84, 4), (72, 8), (60, 12)):
        v.where((-r, y - 2, -r), (r, y, r), lambda x, Y, z, r=r, y=y: (octa(x, z) <= r) & (octa(x, z) > r - 2.2) & (Y > y - 2) & (Y < y), 'silver', 1.0)
    # still water before the mirror, the moon lying in it
    v.where((-30, 8, -4), (30, 17, 56), lambda x, y, z: (np.hypot(x, z - 26) < 29) & (np.hypot(x, z - 26) > 23.5) & (y < 16), 'brick', lambda x, y, z: 1.2 * (y > 14))
    v.where((-30, 8, -4), (30, 15, 56), lambda x, y, z: (np.hypot(x, z - 26) <= 24) & (y < 13.5), lambda x, y, z: np.where((np.hypot(x, z - 27) < 13) & (np.hypot(x - 6, z - 24) > 12), ID['lava'], ID['water']), 0.8)
    C, R = np.array((0.0, 98.0, -30.0)), 45.0
    d = lambda x, y: np.hypot(x - C[0], y - C[1])
    # the mirror: night inside, a crescent, stars
    v.where((-50, 48, -36), (50, 148, -24), lambda x, y, z: (d(x, y) < R) & (np.abs(z + 31) < 3),
            lambda x, y, z: np.where((d(x, y) < 33) & (np.hypot(x - 13, y - 104) > 28.5), ID['lava'], np.where(v.noise(x * 3, y * 3, z * 0, 3.1) > 0.90, ID['lava'], np.where(v.noise(x, y, z * 0, 13) > 0.55, ID['water'], ID['night']))),
            lambda x, y, z: 0.8 - d(x, y) / R)
    ring = [(C[0] + (R + 2) * math.cos(a), C[1] + (R + 2) * math.sin(a), -30) for a in np.linspace(0, 2 * math.pi, 41)]
    v.tube(ring, 4.4, 4.4, 'silver', (0.4, 0.4), rings=40, depth=0.7)
    v.tube([(x * 1.0, y, -25.4) for x, y, _ in ring], 1.3, 1.3, 'gold', (1.4, 1.4))
    for i in range(8):                                                            # the eight faces of the moon on the frame
        a = math.radians(90 + 45 * i)
        c = np.array((C[0] + (R + 2.5) * math.cos(a), C[1] + (R + 2.5) * math.sin(a), -25.0))
        r = 7.4
        lit = math.cos(math.radians(45 * i))                                       # i = 0 full, 4 new
        side = 1 if i < 4 else -1
        v.where(c - 9, c + 9, lambda x, y, z: (np.hypot(x - c[0], y - c[1]) < r + 1.6) & (np.abs(z - c[2]) < 2.6), 'silver', 1.2)

        def face(x, y, z):
            w = np.sqrt(np.maximum(0, r * r - (y - c[1]) ** 2))
            return np.where((x - c[0]) * side > -lit * w, ID['lava'], ID['night'])
        v.where(c - 9, c + (9, 9, 9), lambda x, y, z: (np.hypot(x - c[0], y - c[1]) < r) & (np.abs(z - c[2] - 1.4) < 2.6), face, 0.4)
    for s in (1, -1):                                                             # silver boughs that rise from the stone and hold it
        v.tube([(34 * s, 11, -30), (40 * s, 30, -34), (24 * s, 46, -34), (33 * s, 63, -31)], 5.0, 2.4, 'silver', (0, 1.2), rings=9, depth=0.6)
        v.tube([(12 * s, 11, -30), (20 * s, 26, -32), (6 * s, 40, -32), (13 * s, 54, -30)], 4.2, 2.2, 'silver', (0, 1.2), rings=8, depth=0.6)
        v.tube([(26 * s, 46, -33), (40 * s, 48, -30), (46 * s, 40, -26), (41 * s, 35, -24)], 2.4, 0.8, 'silver', (0.4, 2))
        v.tube([(46 * s, 98, -34), (54 * s, 101, -37), (60 * s, 104, -39)], 3.4, 3.4, 'silver', (0.4, 0.4))
        v.tube([(33 * s, 131, -34), (42 * s, 139, -36), (50 * s, 142, -38)], 3.2, 3.2, 'silver', (0.4, 0.4))
    # two silver trees grow round it and join hands above
    for s in (1, -1):
        trunk = [(60 * s, 0, -30), (62 * s, 34, -36), (58 * s, 74, -40), (60 * s, 112, -40), (44 * s, 146, -38), (18 * s, 163, -34)]
        v.tube(trunk, 10.5, 3.0, 'bark', (-0.6, 1.2), rpow=0.8)
        v.tube([(66 * s, 0, -26), (52 * s, 30, -32), (64 * s, 62, -38), (54 * s, 96, -36), (58 * s, 124, -38)], 5.5, 2.0, 'bark', (0.4, 1.6))
        for a, b, c_ in ((76, 0, -8), (48, 0, -8), (80, 0, -46), (52, 0, -58)):
            v.tube([(60 * s, 16, -31), ((60 * s + a * s) / 2, 7, (-31 + c_) / 2), (a * s, 2, c_)], 6.0, 2.0, 'bark', (0, 0.6))
        for i, (p, q, r) in enumerate((((60, 112, -40), (74, 132, -36), 13), ((60, 92, -40), (77, 100, -28), 10.5), ((50, 138, -39), (62, 160, -44), 13), ((32, 156, -36), (38, 176, -40), 12),
                                       ((59, 74, -40), (76, 76, -52), 9.5), ((52, 136, -39), (48, 146, -60), 12), ((61, 116, -40), (72, 118, -62), 12))):
            p, q = np.array(p, float) * (s, 1, 1), np.array(q, float) * (s, 1, 1)
            v.tube([p, (p + q) / 2 + (0, 4, 0), q], 3.4, 1.4, 'bark', (0, 1.4))
            leaves(v, q + (0, 2, 0), r, ('leaf', 'leafl', 'leaf'), 20 + i + (50 if s > 0 else 0))
        # lanterns hung from the boughs
        for x, y0, y1, z in ((76, 92, 68, -26), (72, 124, 108, -32), (40, 158, 0, 0)):
            if y1 == 0:
                continue
            v.tube([(x * s, y0, z), (x * s, y1 + 8, z)], 0.9, 0.9, 'silver', (0, 1))
            v.where((x * s - 5, y1 - 5, z - 5), (x * s + 5, y1 + 9, z + 5), lambda X, Y, Z: np.abs(X - x * s) + np.abs(Z - z) < 5.6 - np.abs(Y - y1 - 1) * 0.65, 'lava')
            v.where((x * s - 5, y1 + 4, z - 5), (x * s + 5, y1 + 9, z + 5), lambda X, Y, Z: (np.abs(X - x * s) + np.abs(Z - z) < 6.0 - (Y - y1 - 4) * 1.1) & (Y > y1 + 4), 'silver', 1)
            v.where((x * s - 5, y1 - 7, z - 5), (x * s + 5, y1 - 3, z + 5), lambda X, Y, Z: (np.abs(X - x * s) + np.abs(Z - z) < 3.4) & (Y < y1 - 3), 'silver', 0.4)
        # antlers over the mirror
        beam = [(5 * s, 158, -33), (17 * s, 168, -36), (28 * s, 178, -34), (29 * s, 190, -28)]
        v.tube(beam, 3.0, 0.8, 'silver', (0.4, 2.2))
        for p, q in (((14, 165, -35), (12, 180, -30)), ((23, 173, -35), (22, 188, -36)), ((28, 180, -33), (38, 186, -32))):
            v.tube([(p[0] * s, p[1], p[2]), ((p[0] + q[0]) / 2 * s, (p[1] + q[1]) / 2 - 1, q[2]), (q[0] * s, q[1], q[2])], 2.0, 0.6, 'silver', (0.6, 2.2))
        # pillars with a light at the foot of the way
        x = 50 * s
        v.where((x - 7, 8, 38), (x + 7, 13, 52), lambda X, Y, Z: octa(X - x, Z - 45) < 6.5, 'brick', 0.6)
        v.tube([(x, 12, 45), (x, 40, 45)], 3.6, 2.8, 'stone', (0, 1), rings=5, depth=0.6)
        v.tube([(x - 6 * s, 40, 45), (x - 8 * s, 50, 45), (x, 57, 45), (x + 7 * s, 51, 45)], 1.8, 0.7, 'silver', (0.4, 2))
        v.ball((x, 48, 45), 4.6, 'lava')
    v.ball((0, 158, -31), (7, 6, 5), 'silver', 1)
    v.ball((0, 158, -26.5), (3.6, 3.6, 2.4), 'lava')
    # night flowers and grass in the joints of the stone
    r = np.random.default_rng(8)
    for _ in range(46):
        a, q = r.random() * 6.28, 62 + 22 * r.random()
        x, z = q * math.cos(a), q * math.sin(a)
        if z > 30 and abs(x) < 26:
            continue
        y = 4 if octa(np.array(x), np.array(z)) > 73 else 8
        v.tube([(x, y, z), (x + r.random() * 3 - 1.5, y + 5 + 5 * r.random(), z)], 1.2, 0.8, 'leaf', (-0.5, 1))
        if r.random() < 0.55:
            v.ball((x, y + 9, z), 2.3, 'leafl', 2)
    return v


# ------------------------------------------------------------------------------------------------ Ent: Árvore-Mãe
def ent5():
    v = Vol(11, 12, 2, seed=63)
    H = lambda x, z: 9 * np.clip(1.15 - np.hypot(x, z) / 84, 0, 1) ** 0.7 * (0.7 + 0.6 * v.noise(x, 0 * x, z, 11)) + 1.5
    v.where((-86, 0, -86), (86, 16, 86), lambda x, y, z: (np.hypot(x, z) < 80 + 7 * v.noise(x, 0 * x, z, 9)) & (y < H(x, z)),
            lambda x, y, z: np.where(v.noise(x, y, z, 7) > 0.70, ID['woodd'], ID['moss']), lambda x, y, z: (v.noise(x, y, z, 3) - 0.5) * 2.6)
    bark = lambda w, x, y, z: np.where(v.noise(np.arctan2(z + 12, x) * 26, y * 0.22, 0 * z, 4) > 0.56, ID['wood'], ID['woodd'])
    # roots
    for i in range(11):
        a = math.radians(8 + 33 * i)
        L = 60 + 20 * ((i * 7) % 5) / 4
        q = lambda t, w=0: (math.cos(a + w) * L * t, math.sin(a + w) * L * t - 10 * (1 - t))
        p = [(*q(0.18),), (*q(0.45, 0.12),), (*q(0.75, -0.10),), (*q(1.0, 0.16),)]
        v.tube([(p[0][0], 34, p[0][1]), (p[1][0], 15, p[1][1]), (p[2][0], 9, p[2][1]), (p[3][0], 2, p[3][1])], 12, 2.4, bark, (0, 0.8))
    # trunk: a bundle of thick strands turned on themselves
    for i in range(7):
        a = i * 2 * math.pi / 7
        P = lambda t, r, y: (math.cos(a + 1.5 * t) * r + 3 * t, y, math.sin(a + 1.5 * t) * r - 12)
        v.tube([P(0, 24, 4), P(0.3, 17, 34), P(0.6, 14, 68), P(0.9, 13, 98), P(1.1, 17, 122)], 14, 9, bark, (-0.4, 0.6))
    v.tube([(0, 0, -12), (2, 60, -12), (3, 118, -13)], 22, 17, bark, 0 and 0 or (0, 0))
    # the face, old and quiet
    fz = 11.5
    for s in (1, -1):
        v.ball((10 * s, 85, fz + 1), (7.2, 5.4, 7), 'woodd', -3)
        v.ball((10 * s, 84.4, fz + 5.2), (4.4, 2.7, 3.6), 'lava')
        v.tube([(2.5 * s, 89, fz + 8), (10 * s, 94, fz + 8), (20 * s, 92, fz + 1), (26 * s, 99, fz - 8)], 4.4, 1.4, 'wood', (1.0, 2.0))
        leaves(v, (17 * s, 95, fz + 1), 5.2, ('moss', 'leafl', 'moss'), 90 + s, 3, 0.5)
        v.tube([(8 * s, 78, fz + 3), (15 * s, 76, fz + 1), (18 * s, 82, fz - 2)], 3.2, 1.6, 'wood', (0.4, 1.0))
    v.tube([(0, 91, fz + 5), (0, 82, fz + 10), (0, 74, fz + 11)], 3.0, 5.2, 'wood', (0.8, 1.8))
    v.tube([(-9, 69, fz + 2), (0, 67.5, fz + 5), (9, 69, fz + 2)], 1.7, 1.7, 'woodd', (-3, -3))
    # the hollow with the seed the whole wood came from
    v.cut((-15, 16, 0), (15, 60, 40), lambda x, y, z: (x / 13.5) ** 2 + ((y - 38) / 19) ** 2 + ((z - 18) / 19) ** 2 < 1)
    v.where((-17, 14, -10), (17, 62, 18), lambda x, y, z: ((x / 15) ** 2 + ((y - 38) / 21) ** 2 + ((z - 14) / 19) ** 2 < 1) & (z < 2), 'woodd', -2.6)
    v.ball((0, 37, 11), (8.6, 12, 8.4), 'lava')
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        v.tube([(math.cos(a) * 13, 20 if i % 2 else 57, 8 + math.sin(a) * 4), (math.cos(a) * 8.6, 32 + 4 * (i % 2), 9 + math.sin(a) * 8), (math.cos(a + 1) * 6.4, 40, 9 + math.sin(a + 1) * 7.4), (math.cos(a + 1.6) * 4, 48, 9)], 1.7, 0.9, 'wood', (0.2, 1.4))
    # a beard of moss that parts over it
    r = np.random.default_rng(3)
    for i in range(26):
        x = -17 + 34 * i / 25
        drop = (5 if abs(x) < 9 else 26 + 14 * (abs(x) - 9) / 8) + 5 * r.random()
        z = fz + 4 - 0.022 * x * x
        v.tube([(x * 0.75, 66, z), (x * 1.02, 66 - drop * 0.5, z + 2.5), (x * 1.12, 66 - drop, z + 0.5)], 2.3, 0.8, 'moss', (1.2, -0.6))
    # boughs and the crown
    boughs = [((58, 150, 6), 26), ((-60, 146, 4), 26), ((30, 164, 38), 23), ((-32, 160, 40), 23), ((40, 160, -48), 25), ((-42, 164, -46), 25), ((0, 172, -10), 29), ((2, 158, -62), 21), ((66, 128, -28), 17), ((-66, 126, -30), 17), ((56, 132, 38), 15), ((-58, 130, 38), 15)]
    for i, (q, rad) in enumerate(boughs):
        q = np.array(q, float)
        a = np.array((3 + q[0] * 0.16, 100 + (i % 3) * 7, -12 + (q[2] + 12) * 0.16))
        v.tube([a, a * 0.45 + q * 0.55 + (0, -12, 0), q], 8.5 if rad > 20 else 5.5, 2.4, bark, (0, 1))
        leaves(v, q, rad, ('leaf', 'leafl', 'leafd'), 30 + i, 6, 0.62)
    for i in range(60):                                                           # flowers and fruit of light under the crown
        q, rad = boughs[r.integers(len(boughs))]
        a = r.random() * 6.28
        x, z = q[0] + math.cos(a) * rad * 0.95, q[2] + math.sin(a) * rad * 0.95
        if i < 42:
            v.ball((x, q[1] + (r.random() - 0.2) * rad * 0.5, z), 2.6, 'bloom', 1.6)
        else:
            y = q[1] - rad * 0.45
            v.tube([(x * 0.95, y + 5, z * 0.95), (x * 0.95, y - 7, z * 0.95)], 0.9, 0.9, 'leafd', (0, 0))
            v.ball((x * 0.95, y - 9, z * 0.95), (2.7, 3.4, 2.7), 'lava')
    for i in range(20):                                                           # vines
        q, rad = boughs[r.integers(len(boughs))]
        a, L = r.random() * 6.28, 18 + 34 * r.random()
        x, z = q[0] + math.cos(a) * rad * 0.8, q[2] + math.sin(a) * rad * 0.8
        v.tube([(x, q[1] - 6, z), (x + 2, q[1] - 6 - L * 0.5, z + 1), (x, q[1] - 6 - L, z)], 1.6, 0.8, 'leaf', (-0.6, 1.0), rings=int(L / 5), depth=1.2)
    # a hive under one bough, shelves of mushroom, stones, saplings
    v.tube([(-44, 128, 12), (-44, 120, 12)], 1.2, 1.2, 'woodd')
    v.ball((-44, 111, 12), (7.6, 9.6, 7.6), 'hive', 0.4)
    v.ball((-44, 107, 19), (2.0, 2.0, 1.6), 'woodd', -3)
    for x, y, z, k in ((24, 30, 6, 7), (27, 40, 0, 5.4), (-26, 48, 2, 6.4), (-24, 24, 10, 5), (30, 62, -8, 5.5)):
        v.where((x - k, y - 2, z - k), (x + k, y + 4, z + k), lambda X, Y, Z: (np.hypot(X - x, Z - z) < k * (1 - (Y - y) * 0.13)) & (Y > y) & (Y < y + 3.4), lambda X, Y, Z: np.where(Y < y + 1.6, ID['bloom'], ID['shroom']), 0.8)
    for x, z, k in ((-58, 46, 9), (60, 40, 10), (72, -14, 8), (-74, -8, 8.5), (-46, -62, 9), (44, -66, 10), (20, 70, 6), (-20, 73, 5.5)):
        v.ball((x, k * 0.45, z), (k, k * 0.85, k * 0.9), 'stone', 0.3, rough=0.5)
        v.ball((x - 1, k * 1.0, z - 1), (k * 0.8, k * 0.35, k * 0.7), 'moss', 1)
    for i in range(34):
        a, q = r.random() * 6.28, 40 + 38 * r.random()
        x, z = q * math.cos(a), q * math.sin(a)
        y = float(H(np.array(x), np.array(z))) - 1
        v.tube([(x, y, z), (x, y + 6 + 3 * r.random(), z)], 1.1, 0.8, 'leaf', (0, 1))
        v.ball((x, y + 9, z), 2.2, ('bloom', 'shroom', 'leafl', 'bloom')[i % 4], 1.6)
    return v


# ------------------------------------------------------------------------------------------------ Coração Caído: Trono Vazio
def heart_dead(v, at, r):
    """The heart of the one who fell: lopsided, almost black, lit only in its cracks."""
    X, Y, Z = at
    F = lambda x, y, z: ((x / 1.0 + 0.10 * y) ** 2 + (y * 0.80) ** 2 + (z * 1.12) ** 2 < 1 - 0.30 * np.clip(-y, 0, 1.3) * 0.9 + 0.10 * np.abs(x)) & (y > -1.25)
    g = lambda f: lambda x, y, z: f((x - X) / r, (y - Y) / r, (z - Z) / r)
    run = rivers(11, 6, r * 0.12, r * 1.5, (r * 0.1, r * 0.1), r * 0.22, 0.7, 0.35)   # it broke from one blow, in front
    crack = lambda x, y, z: run((x - X), (y - Y)) < 0.1
    v.where((X - r * 1.3, Y - r * 1.4, Z - r * 1.3), (X + r * 1.3, Y + r * 1.4, Z + r * 1.3), g(F), lambda x, y, z: np.where(crack(x, y, z), ID['lava'], np.where(v.noise(x, y, z, r * 0.3) > 0.8, ID['flesh'], ID['heart'])),
            lambda x, y, z: (v.noise(x, y, z, 5) - 0.4) * 2.4)
    for p, q, w in (((-0.3, 0.9), (-0.62, 1.62), 0.30), ((0.12, 1.0), (0.10, 1.85), 0.36), ((0.5, 0.8), (0.95, 1.45), 0.26)):
        v.tube([(X + p[0] * r, Y + p[1] * r, Z), (X + (p[0] + q[0]) / 2 * r, Y + (p[1] + q[1]) / 2 * r, Z + 0.1 * r), (X + q[0] * r, Y + q[1] * r, Z - 0.3 * r)], w * r, w * r * 0.8, 'flesh', (0, 1), rings=5, depth=0.8)


def hand(v, p, s, k):
    """A great hand of bone, palm down, that was the arm of the seat."""
    X, Y, Z = p
    P = lambda x, y, z: (X + x * k * s, Y + y * k, Z + z * k)
    v.ball(P(0, 0, 0), (4.6 * k, 1.7 * k, 4.2 * k), 'bone', 0)
    for i, (x, L, up_) in enumerate(((-3.6, 7.0, 1.2), (-1.3, 8.6, 1.8), (1.1, 8.2, 1.7), (3.4, 6.6, 1.1))):
        a, b, c, d = P(x, 0.4, 2.6), P(x * 1.1, up_, 2.6 + L * 0.42), P(x * 1.12, 0.2, 2.6 + L * 0.78), P(x * 1.05, -3.4, 2.6 + L * 0.92)
        for m, n in ((a, b), (b, c), (c, d)):
            v.tube([m, n], 1.0 * k, 0.8 * k, 'bone', (0.2, 0.8))
            v.ball(n, 1.25 * k, 'bone', 1.2)
        v.tube([c, d], 0.9 * k, 0.25 * k, 'bone', (0.4, 2))
    v.tube([P(-4.2, 0, 0), P(-7.2, 0.4, 2.2), P(-7.6, -2.2, 4.6)], 1.1 * k, 0.5 * k, 'bone', (0, 1.6))
    v.tube([P(0, 0, -3), P(0.4, 1.6, -9), P(0.8, 3.0, -15)], 1.5 * k, 1.8 * k, 'bone', (0, 0.4))
    v.tube([P(1.9, -0.4, -3), P(2.6, 0.8, -9), P(2.6, 2.6, -15)], 1.1 * k, 1.3 * k, 'bone', (-0.6, 0))


def let_down(v, s):
    """A wing of bone and torn skin, folded: from the shoulder up to the wrist, then the long fingers down to the floor."""
    m = lambda *p: np.array((p[0] * s, p[1], p[2]), float)
    sh, el, wr = m(12, 136, -52), m(40, 152, -60), m(56, 176, -52)
    fingers = []
    for tip, out in ((m(83, 60, -30), 13), (m(82, 28, -22), 11), (m(74, 10, -20), 8), (m(60, 9, -30), 4), (m(44, 12, -46), 0)):
        mid = (wr + tip) / 2 + m(out, 12, 2)
        fingers.append([wr, mid, tip])
    for a, b in zip(fingers, fingers[1:]):
        v.sheet(a, b, v.s * 1.1, 'skin', 0.4, -5 * s, 0.16, creases=3)
    v.sheet([wr, (wr + el) / 2, el, (el + sh) / 2, sh], [fingers[-1][2], m(38, 30, -52), m(32, 44, -56), m(24, 60, -58), m(14, 78, -58)], v.s * 1.1, 'skin', 0, 0, 0, creases=2)
    for p in fingers:
        v.tube(p, 2.3, 1.2, 'bone', (0.0, 1.0))
        v.ball(p[1], 3.0, 'bone', 1)
    v.tube([sh, (sh + el) / 2 + (0, -3, 0), el], 5.2, 4.0, 'bone', (-0.4, 0.8))
    v.tube([el, (el + wr) / 2 + m(4, 0, 0), wr], 4.2, 3.2, 'bone', (0, 1))
    v.ball(el, 5.4, 'bone', 1)
    v.ball(wr, 4.6, 'bone', 1.2)
    v.tube([wr, wr + m(3, 7, 4), wr + m(0, 12, 10)], 2.4, 0.5, 'bone', (0.6, 2.2))


def fallen5():
    v = Vol(11, 12, 2, seed=64)
    dais(v, [(85, 0, 6), (72, 6, 12), (58, 12, 18)], stairs=15, broken=2.2, seed=5)

    run = rivers(5, 9, 20, 84, (0, -14))                                          # cracks that run from the throne to the edge
    veins = lambda x, z: run(x, z) < 0
    carve(v, 18, veins, 58)
    v.where((-86, 4, -86), (86, 12, 86), lambda x, y, z: veins(x, z) & (((y > 10) & (y < 12) & (octa(x, z) > 58)) | ((y > 4) & (y < 6) & (octa(x, z) > 72))) & (octa(x, z) < 84), 'lava')
    Z = -34
    # seat
    block(v, -23, 23, 18, 26, -46, 0, 'stone', 0.2)
    block(v, -18, 18, 26, 44, -44, -6, 'brick', 0)
    v.where((-17, 43, -42), (17, 50, -5), lambda x, y, z: (np.abs(x) < 16.5) & (y < 46 + 2.6 * np.sqrt(np.maximum(0, 1 - (x / 17) ** 2))) & (z > -42) & (z < -6), 'hide', lambda x, y, z: 1.0 + (v.noise(x, y, z, 4) - 0.5) * 2)
    v.where((-20, 44, -48), (20, 104, -36), lambda x, y, z: (np.abs(x) < 19 - 0.004 * (y - 74) ** 2) & (z > -47) & (z < -38), 'stone', lambda x, y, z: 0.8 * (np.abs(x) > 14))
    for s in (1, -1):
        block(v, *sorted((16 * s, 24 * s)), 26, 56, -44, -14, 'brick', 0)
        hand(v, (20 * s, 60, -13), -s, 1.45)
    # spine and ribs: what is left of a giant holds the heart over the empty place
    back = [(0, 18, -56), (0, 60, -58), (0, 104, -54), (0, 140, -48), (0, 162, -36)]
    v.tube(back, 6.4, 3.6, 'bone', (-0.6, 0.6))
    C, T = spline(back, 1.0)
    for i in range(17):
        q = C[int((len(C) - 1) * (0.05 + 0.055 * i))]
        v.ball(q, (8.4 - 0.18 * i, 3.0, 7.4 - 0.18 * i), 'bone', 0.7)
        v.tube([q, q + (0, 1.5, -11 + 0.3 * i)], 2.4, 0.8, 'bone', (-0.6, 1.8))
    heart_dead(v, (0, 116, -20), 23)
    for i, (t, w, low, fz) in enumerate(((0.47, 30, 78, 0), (0.60, 36, 90, 4), (0.74, 37, 106, 5), (0.88, 30, 128, 0))):
        q = C[int((len(C) - 1) * t)]
        for s in (1, -1):
            v.tube([(q[0] + 4 * s, q[1], q[2]), (w * 0.85 * s, q[1] + 5, q[2] + 7), (w * s, (q[1] + low) / 2 + 5, -24), (w * 0.88 * s, low + 7, fz - 7), (w * 0.62 * s, low + 2, fz)], 4.0, 1.0, 'bone', (-0.8, 1.9), mid=3.6, rings=7, depth=0.35)
    # what still ties the heart to the floor
    for s, pts in ((1, [(6, 104, -22), (15, 88, -30), (27, 62, -34), (31, 34, -22), (38, 19, -6), (50, 17, 14), (62, 11, 34)]), (-1, [(8, 105, -22), (17, 86, -32), (28, 58, -36), (30, 34, -26), (42, 19, -14), (56, 16, 2), (72, 9, 12)]),
                   (1, [(10, 112, -30), (30, 92, -44), (40, 52, -46), (46, 19, -36), (62, 11, -34), (78, 5, -24)]), (-1, [(10, 112, -30), (32, 90, -46), (42, 50, -48), (48, 19, -40), (60, 12, -48), (70, 6, -58)])):
        v.tube([(x * s, y, z) for x, y, z in pts], 4.0, 1.4, 'flesh', (0.4, 0.4), rings=16, depth=0.7)
    # wings let down on both sides like a mourning cloth
    for s in (1, -1):
        let_down(v, s)
    # the crown nobody wears, on the last bone of the neck
    ring = lambda q0, q1, y0, y1: lambda x, y, z: (np.hypot(x, z + 33) < q1) & (np.hypot(x, z + 33) > q0) & (y >= y0) & (y < y1)
    v.where((-14, 162, -48), (14, 170, -18), ring(9, 12.4, 163, 169), 'iron', 0.8)
    for i in range(8):
        a = math.radians(45 * i + 90)
        h = 22 if i == 0 else 16 if i % 2 == 0 else 11
        c, w = math.cos(a), math.sin(a)
        v.tube([(11 * c, 168, -33 + 11 * w), (13.6 * c, 168 + h * 0.6, -33 + 13.6 * w), (12.6 * c, 168 + h, -33 + 12.6 * w)], 2.3, 0.5, 'iron', (0.6, 2.2))
    # graves of light and bones at the foot
    candles(v, [(-48, 30, 12, 4), (49, 32, 12, 4), (-32, 22, 18, 3), (33, 20, 18, 3), (-24, 62, 6, 4), (25, 63, 6, 4), (-66, 36, 6, 3), (67, 34, 6, 3), (-60, -18, 12, 3), (61, -14, 12, 3)], 12)
    r = np.random.default_rng(6)
    for i in range(16):
        a = r.random() * 6.28
        x, z = 76 * math.cos(a), 76 * math.sin(a)
        if z > 40 and abs(x) < 30:
            continue
        b = r.random() * 3
        v.tube([(x - 6 * math.cos(b), 7, z - 6 * math.sin(b)), (x + 6 * math.cos(b), 8, z + 6 * math.sin(b))], 1.6, 1.6, 'bone', (0, 1))
        v.ball((x + 6 * math.cos(b), 8, z + 6 * math.sin(b)), 2.5, 'bone', 1)
    return v


BUILD = {'demon': {5: demon5}, 'elf': {5: elf5}, 'ent': {5: ent5}, 'fallen': {5: fallen5}}

if __name__ == '__main__':
    from PIL import Image
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for race in sys.argv[2:] or list(BUILD):
        use(race)
        tex = textures(race)
        for n, f in BUILD[race].items():
            t0 = time.time()
            v = f()
            a, b = preview(v, tex, 24, 12), preview(v, tex, -38, 26)
            im = Image.new('RGB', (a.width * 2, a.height))
            im.paste(a, (0, 0))
            im.paste(b, (a.width, 0))
            im.save(os.path.join(out, f'altar_{race}_{n}.png'))
            print(race, n, 'voxels', int((v.m > 0).sum()), 'seconds', round(time.time() - t0, 1), flush=True)
