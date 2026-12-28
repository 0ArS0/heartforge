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
    h, r = h * v.k, r * v.k
    v.tube([(x, y, z), (x + 0.3, y + h, z)], r, r * 0.85, 'wax', (-0.6, 1.2))
    v.ball((x + r * 0.7, y + h * 0.7, z + r * 0.7), (0.55 * r, 1.1 * r, 0.55 * r), 'wax', 1)
    v.ball((x, y + h + 2.2 * v.k, z), (1.1 * v.k, 2.0 * v.k, 1.1 * v.k), fire)


def candles(v, spots, seed=1, fire='lava'):
    """A clump of candles of different heights at each (x, z, y, how many)."""
    v.k = {3: 0.5, 5: 0.6, 7: 0.85, 11: 1.0}[v.wide]
    r = np.random.default_rng(seed)
    for x, z, y, n in spots:
        for i in range(n):
            a, d = r.random() * 6.28, 0 if i == 0 else (4 + 3.5 * r.random()) * v.k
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


def rivers(seed, n, r0, r1, at=(0, 0), step=7, turn=0.45, fork=0.22, wide=1.5):
    """Cracks as broken lines that run outwards and fork; -> f(x, z) = distance to the nearest one, less its width there."""
    r = np.random.default_rng(seed)
    seg, todo = [], [(math.radians(360 / n * i + 30 * r.random()), r0, None, 1.5) for i in range(n)]
    todo = [(a, q, p, wide) for a, q, p, _ in todo]
    while todo:
        a, q, p, w = todo.pop()
        p = p or (at[0] + q * math.cos(a), at[1] + q * math.sin(a))
        h = a
        while q < r1 and w > wide * 0.33:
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
    run = rivers(11, 6, r * 0.12, r * 1.5, (r * 0.1, r * 0.1), r * 0.22, 0.7, 0.35, max(0.55 * v.s, 0.055 * r))   # it broke from one blow, in front
    crack = lambda x, y, z: run((x - X), (y - Y)) < 0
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


# ------------------------------------------------------------------------------------------------ on the way there: forms 2 (3x3x3), 3 (5x5x5) and 4 (7x7x8)
def bowl(v, x, z, y, r, h, mat='iron', flame='lava', high=0, seed=0):
    """A dish on a foot with a fire in it."""
    v.tube([(x, y, z), (x, y + h * 0.6, z)], r * 0.42, r * 0.30, mat, (0, 1), rings=4)
    v.ball((x, y + 0.6, z), (r * 0.7, 1.6, r * 0.7), mat, 0.4)
    v.where((x - r * 1.2, y + h * 0.55, z - r * 1.2), (x + r * 1.2, y + h, z + r * 1.2), lambda X, Y, Z: (np.hypot(X - x, Z - z) < r * (0.4 + 0.6 * (Y - y - h * 0.55) / (h * 0.45))) & (Y < y + h), mat, lambda X, Y, Z: 2.0 * (Y - y - h * 0.8) / h * 2)
    fire(v, (x, y + h * 0.9, z), high or r * 2.6, r * 0.72, flame, seed)


def star(r, w, ring=1.0):
    pts = [(r * math.sin(math.radians(144 * i)), r * math.cos(math.radians(144 * i))) for i in range(6)]

    def f(x, z):
        m = np.abs(np.hypot(x, z) - r - 1.5 * w) < w * ring
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            q = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
            m |= np.hypot(x - ax - q * (bx - ax), z - az - q * (bz - az)) < w
        return m
    return f


def demon2():
    v = Vol(3, 3, 1, seed=71)
    dais(v, [(23, 0, 3), (17, 3, 6)], broken=0.6, seed=2)
    block(v, -7, 7, 6, 9, -7, 7, 'brick', 0.5)
    block(v, -5, 5, 9, 18, -5, 5, 'stone', 0.3)
    block(v, -8, 8, 18, 21, -8, 8, 'gold', 0.6)
    fire(v, (0, 21, 0), 20, 5, 'soul', 9)
    for a in (45, 135, 225, 315):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.tube([(18 * c, 3, 18 * q), (22 * c, 14, 22 * q), (20 * c, 26, 20 * q), (12 * c, 35, 12 * q)], 3.2, 0.6, 'horn', (-1, 2.2), rings=9, depth=1)
    candles(v, [(0, 19, 3, 3), (-19, 2, 3, 2), (19, -2, 3, 2)], 3)
    return v


def demon3():
    v = Vol(5, 5, 1, seed=72)
    dais(v, [(39, 0, 4), (32, 4, 8)], stairs=9, broken=0.8, seed=3)
    carve(v, 8, star(24, 0.9), 30)
    block(v, -9, 9, 8, 12, -20, -6, 'brick', 0.5)
    v.tube([(0, 10, -15), (0, 44, -16)], 4.0, 3.0, 'horn', (-0.6, 0.8), rings=8)
    ram(v, (0, 52, -11), 1.75)
    block(v, -6, 6, 8, 17, 1, 11, 'stone', 0.3)
    block(v, -8, 8, 17, 19, -1, 13, 'gold', 0.6)
    fire(v, (0, 19, 6), 14, 3.6, 'soul', 9)
    for s in (1, -1):
        v.tube([(29 * s, 0, -18), (36 * s, 18, -18), (34 * s, 42, -14), (24 * s, 58, -8)], 4.6, 0.8, 'horn', (-1.4, 2.2), rings=11, depth=1.1)
        bowl(v, 25 * s, 14, 8, 5.6, 17, 'iron', 'lava', 15, 4 + s)
        chain(v, (24 * s, 56, -9), (7 * s, 30, -14), 7, 1.2, 'iron')
    candles(v, [(-13, 24, 8, 3), (14, 25, 8, 3), (-33, 0, 4, 3), (33, -2, 4, 3), (-22, -20, 8, 3), (23, -20, 8, 3)], 6)
    return v


def demon4():
    v = Vol(7, 8, 2, seed=73)
    dais(v, [(55, 0, 6), (45, 6, 12)], stairs=13, broken=1.2, seed=4)
    carve(v, 12, star(33, 1.3), 40)
    arch = lambda x, y, g: np.abs(x) < np.where(y < 74, 25 - g, np.sqrt(np.maximum(0, (54 - g) ** 2 - (y - 74) ** 2)) - 29)
    v.where((-30, 12, -40), (30, 126, -28), lambda x, y, z: arch(x, y, 0) & (y > 12) & (z > -38) & (z < -30), 'iron', lambda x, y, z: 0.4 + 1.3 * ~arch(x, y, 4))
    v.where((-30, 14, -34), (30, 126, -26), lambda x, y, z: arch(x, y, 5) & ~arch(x, y, 7.5) & (y > 16) & (z > -32) & (z < -28), 'lava')
    v.where((-30, 14, -34), (30, 126, -26), lambda x, y, z: arch(x, y, 9) & (y > 16) & (z > -32) & (z < -29), 'crim', lambda x, y, z: 0.8 - 1.4 * ((x + 100) % 9 < 1.6))
    v.tube([(0, 118, -34), (0, 127, -34)], 2.6, 0.8, 'iron', (0.8, 2.4))
    ram(v, (0, 82, -23), 2.6)
    block(v, -11, 11, 12, 16, -4, 14, 'brick', 0.5)
    block(v, -8, 8, 16, 26, -2, 12, 'stone', 0.3)
    block(v, -12, 12, 26, 29, -5, 15, 'gold', 0.6)
    fire(v, (0, 29, 5), 20, 5.4, 'soul', 9)
    for s in (1, -1):
        v.tube([(41 * s, 0, -22), (52 * s, 26, -24), (50 * s, 58, -20), (36 * s, 82, -12)], 6.6, 1.2, 'horn', (-1.4, 2.2), rings=12, depth=1.2)
        v.tube([(44 * s, 0, 10), (52 * s, 16, 12), (50 * s, 34, 16), (42 * s, 46, 20)], 5.0, 1.0, 'horn', (-1.4, 2.2), rings=8, depth=1.2)
        chain(v, (36 * s, 78, -13), (12 * s, 40, -28), 9, 2.2, 'iron')
        bowl(v, 31 * s, 24, 12, 8, 24, 'iron', 'lava', 22, 6 + s)
    candles(v, [(-18, 38, 12, 4), (19, 39, 12, 4), (-46, 28, 6, 3), (47, 30, 6, 3), (-34, -12, 12, 3), (35, -14, 12, 3)], 8)
    return v


def crescent(v, c, r, thick, mat='lava', turn=0.0, cut=0.86, off=0.42):
    """A moon standing up: the full disc less another one, moved aside."""
    X, Y, Z = c
    ca, sa = math.cos(turn), math.sin(turn)
    v.where((X - r - 1, Y - r - 1, Z - thick), (X + r + 1, Y + r + 1, Z + thick), lambda x, y, z: (np.hypot(x - X, y - Y) < r) & (np.hypot(x - X - off * r * ca, y - Y - off * r * sa) > cut * r) & (np.abs(z - Z) < thick / 2), mat, 0.8)


def pool(v, z, y, r, moon=True):
    v.where((-r - 5, y - 4, z - r - 5), (r + 5, y + 4, z + r + 5), lambda x, Y, Z: (np.hypot(x, Z - z) < r + 4) & (np.hypot(x, Z - z) > r) & (Y >= y - 4) & (Y < y + 3), 'brick', lambda x, Y, Z: 1.2 * (Y > y + 1.5))
    v.where((-r - 1, y - 4, z - r - 1), (r + 1, y + 2, z + r + 1), lambda x, Y, Z: (np.hypot(x, Z - z) <= r) & (Y >= y - 4) & (Y < y + 1),
            lambda x, Y, Z: np.where(moon & (np.hypot(x, Z - z) < r * 0.55) & (np.hypot(x - r * 0.24, Z - z + r * 0.10) > r * 0.5), ID['lava'], ID['water']), 0.8)


def flowers(v, n, r0, r1, y, seed, skip=None):
    r = np.random.default_rng(seed)
    for _ in range(n):
        a, q = r.random() * 6.28, r0 + (r1 - r0) * r.random()
        x, z = q * math.cos(a), q * math.sin(a)
        if skip and skip(x, z):
            continue
        v.tube([(x, y, z), (x + r.random() * 2 - 1, y + 3 + 4 * r.random(), z)], 0.9, 0.7, 'leaf', (-0.5, 1))
        if r.random() < 0.6:
            v.ball((x, y + 7, z), 1.7, 'leafl', 2)


def lantern(v, x, y0, y1, z, k=1.0):
    v.tube([(x, y0, z), (x, y1 + 7 * k, z)], 0.7, 0.7, 'silver', (0, 1))
    v.where((x - 5, y1 - 5, z - 5), (x + 5, y1 + 8, z + 5), lambda X, Y, Z: np.abs(X - x) + np.abs(Z - z) < (4.6 - np.abs(Y - y1) * 0.6) * k, 'lava')
    v.where((x - 6, y1 + 2, z - 6), (x + 6, y1 + 9, z + 6), lambda X, Y, Z: (np.abs(X - x) + np.abs(Z - z) < (5.0 - (Y - y1 - 3 * k) * 1.0) * k) & (Y > y1 + 3 * k), 'silver', 1)


def elf2():
    v = Vol(3, 3, 1, seed=81)
    dais(v, [(23, 0, 3), (18, 3, 5)], broken=0.4, seed=2)
    pool(v, 4, 6, 9)
    for s in (1, -1):
        v.tube([(9 * s, 4, -11), (15 * s, 14, -13), (13 * s, 26, -12), (7 * s, 33, -11)], 2.4, 1.2, 'silver', (0, 1.6), rings=8, depth=0.5)
        v.tube([(13 * s, 24, -12), (18 * s, 29, -12), (17 * s, 36, -11)], 1.3, 0.5, 'silver', (0.4, 2))
    crescent(v, (0, 34, -11), 11, 4, turn=0.5)
    flowers(v, 16, 18, 22, 3, 5, lambda x, z: z > 14)
    return v


def elf3():
    v = Vol(5, 5, 1, seed=82)
    dais(v, [(39, 0, 3), (32, 3, 6)], stairs=10, broken=0.5, seed=3)
    pool(v, 11, 7, 13)
    for s in (1, -1):
        v.tube([(28 * s, 0, -14), (30 * s, 20, -17), (28 * s, 42, -18), (20 * s, 62, -16), (9 * s, 70, -14), (-2 * s, 72, -14)], 5.4, 2.0, 'bark', (-0.6, 1.4), rpow=0.8)
        for x, z in ((37, -4), (22, -6), (35, -26)):
            v.tube([(28 * s, 8, -15), ((28 + x) / 2 * s, 5, (-15 + z) / 2), (x * s, 1, z)], 3.0, 1.0, 'bark', (0, 0.6))
        for i, (p, q, r) in enumerate((((28, 40, -18), (35, 48, -12), 6.5), ((24, 54, -17), (31, 64, -20), 7.5), ((14, 64, -15), (17, 73, -16), 6.5), ((29, 28, -17), (36, 32, -22), 5.0))):
            p, q = np.array(p, float) * (s, 1, 1), np.array(q, float) * (s, 1, 1)
            v.tube([p, (p + q) / 2 + (0, 2, 0), q], 1.8, 0.8, 'bark', (0, 1.4))
            leaves(v, q + (0, 1, 0), r, ('leaf', 'leafl', 'leaf'), 60 + i + (20 if s > 0 else 0))
        lantern(v, 33 * s, 46, 32, -11, 0.85)
        x = 25 * s
        v.tube([(x, 5, 24), (x, 22, 24)], 2.2, 1.6, 'stone', (0, 1), rings=4, depth=0.6)
        v.ball((x, 25, 24), 3.0, 'lava')
        v.tube([(x - 4 * s, 21, 24), (x - 5 * s, 28, 24), (x, 32, 24), (x + 4 * s, 28, 24)], 1.1, 0.5, 'silver', (0.4, 2))
    crescent(v, (0, 44, -14), 16, 5, turn=0.5)
    chain(v, (0, 71, -14), (-5, 57, -14), 1, 0.9, 'silver')
    v.tube([(-26, 34, -17), (-22, 32, -15), (-15, 37, -14)], 1.8, 1.2, 'silver', (0, 1.4))
    v.tube([(27, 26, -17), (18, 24, -15), (9, 30, -14)], 1.8, 1.2, 'silver', (0, 1.4))
    flowers(v, 30, 32, 37, 3, 6, lambda x, z: z > 22 and abs(x) < 14)
    return v


def elf4():
    v = Vol(7, 8, 2, seed=83)
    dais(v, [(55, 0, 4), (45, 4, 8)], stairs=13, broken=0.6, seed=4)
    pool(v, 18, 10, 17)
    C, R = (0.0, 64.0, -20.0), 29.0
    d = lambda x, y: np.hypot(x - C[0], y - C[1])
    v.where((-32, 32, -25), (32, 97, -15), lambda x, y, z: (d(x, y) < R) & (np.abs(z + 20) < 2.6),
            lambda x, y, z: np.where((d(x, y) < 21) & (np.hypot(x - 9, y - 68) > 18), ID['lava'], np.where(v.noise(x * 3, y * 3, z * 0, 3.1) > 0.91, ID['lava'], np.where(v.noise(x, y, z * 0, 11) > 0.55, ID['water'], ID['night']))), lambda x, y, z: 0.8 - d(x, y) / R)
    ring = [(C[0] + (R + 1.5) * math.cos(a), C[1] + (R + 1.5) * math.sin(a), -20) for a in np.linspace(0, 2 * math.pi, 41)]
    v.tube(ring, 3.4, 3.4, 'silver', (0.4, 0.4), rings=28, depth=0.7)
    for i in range(4):                                                            # only four of the eight faces yet
        a = math.radians(90 + 90 * i)
        c = (C[0] + (R + 2) * math.cos(a), C[1] + (R + 2) * math.sin(a), -16.0)
        v.where((c[0] - 8, c[1] - 8, c[2] - 3), (c[0] + 8, c[1] + 8, c[2] + 3), lambda x, y, z: (np.hypot(x - c[0], y - c[1]) < 6.6) & (np.abs(z - c[2]) < 2), 'silver', 1.2)
        side, lit = (1 if i < 2 else -1), math.cos(math.radians(90 * i))
        v.where((c[0] - 8, c[1] - 8, c[2] - 1), (c[0] + 8, c[1] + 8, c[2] + 5), lambda x, y, z: (np.hypot(x - c[0], y - c[1]) < 5.2) & (np.abs(z - c[2] - 1.6) < 2),
                lambda x, y, z: np.where((x - c[0]) * side > -lit * np.sqrt(np.maximum(0, 27 - (y - c[1]) ** 2)), ID['lava'], ID['night']), 0.4)
    for s in (1, -1):
        v.tube([(22 * s, 7, -20), (27 * s, 20, -23), (15 * s, 30, -23), (20 * s, 41, -21)], 3.6, 1.8, 'silver', (0, 1.2), rings=9, depth=0.6)
        v.tube([(41 * s, 0, -20), (43 * s, 30, -25), (41 * s, 64, -27), (32 * s, 92, -26), (12 * s, 106, -23)], 7.6, 2.4, 'bark', (-0.6, 1.2), rpow=0.8)
        for x, z in ((52, -4), (32, -4), (52, -34), (36, -42)):
            v.tube([(41 * s, 11, -21), ((41 + x) / 2 * s, 6, (-21 + z) / 2), (x * s, 2, z)], 4.2, 1.6, 'bark', (0, 0.6))
        for i, (p, q, r) in enumerate((((41, 62, -27), (50, 72, -22), 8.6), ((38, 78, -27), (49, 92, -28), 9.6), ((24, 100, -25), (30, 114, -26), 9.0), ((42, 44, -26), (50, 48, -34), 7.0), ((36, 84, -27), (34, 92, -40), 8.0))):
            p, q = np.array(p, float) * (s, 1, 1), np.array(q, float) * (s, 1, 1)
            v.tube([p, (p + q) / 2 + (0, 3, 0), q], 2.6, 1.2, 'bark', (0, 1.4))
            leaves(v, q + (0, 1, 0), r, ('leaf', 'leafl', 'leaf'), 40 + i + (30 if s > 0 else 0))
        lantern(v, 49 * s, 68, 47, -20, 1.0)
        v.tube([(30 * s, 88, -26), (26 * s, 82, -23), (21 * s, 86, -21)], 2.0, 1.6, 'silver', (0, 1.4))
        x = 35 * s
        v.tube([(x, 7, 32), (x, 30, 32)], 3.0, 2.2, 'stone', (0, 1), rings=5, depth=0.6)
        v.ball((x, 35, 32), 3.8, 'lava')
        v.tube([(x - 5 * s, 29, 32), (x - 6 * s, 38, 32), (x, 43, 32), (x + 6 * s, 38, 32)], 1.6, 0.7, 'silver', (0.4, 2))
        v.tube([(4 * s, 103, -22), (12 * s, 112, -24), (13 * s, 122, -20)], 2.0, 0.7, 'silver', (0.4, 2.2))
        v.tube([(9 * s, 109, -23), (19 * s, 118, -23)], 1.6, 0.6, 'silver', (0.6, 2.2))
    v.ball((0, 104, -21), (5, 5, 4), 'silver', 1)
    v.ball((0, 104, -17.5), (2.8, 2.8, 2), 'lava')
    flowers(v, 40, 46, 54, 4, 7, lambda x, z: z > 30 and abs(x) < 18)
    return v


def ground(v, r, h, seed=0, bare=0.70):
    H = lambda x, z: h * np.clip(1.15 - np.hypot(x, z) / r, 0, 1) ** 0.7 * (0.7 + 0.6 * v.noise(x, 0 * x, z, r / 8)) + 1.5
    v.where((-r - 4, 0, -r - 4), (r + 4, h * 1.6 + 3, r + 4), lambda x, y, z: (np.hypot(x, z) < r * (0.94 + 0.08 * v.noise(x, 0 * x, z, 6))) & (y < H(x, z)),
            lambda x, y, z: np.where(v.noise(x, y, z, 6) > bare, ID['woodd'], ID['moss']), lambda x, y, z: (v.noise(x, y, z, 3) - 0.5) * 2.6)
    return H


def meadow(v, H, n, r0, r1, seed, k=1.0):
    r = np.random.default_rng(seed)
    for i in range(n):
        a, q = r.random() * 6.28, r0 + (r1 - r0) * r.random()
        x, z = q * math.cos(a), q * math.sin(a)
        y = float(H(np.array(x), np.array(z))) - 1
        v.tube([(x, y, z), (x, y + (4 + 2 * r.random()) * k, z)], 0.8 * k, 0.6 * k, 'leaf', (0, 1))
        v.ball((x, y + 6.5 * k, z), 1.6 * k, ('bloom', 'shroom', 'leafl', 'bloom')[i % 4], 1.6)


def bark_of(v, z0, k):
    return lambda w, x, y, z: np.where(v.noise(np.arctan2(z - z0, x) * k, y * 0.22, 0 * z, 4) > 0.56, ID['wood'], ID['woodd'])


def ent2():
    v = Vol(3, 3, 1, seed=91)
    H = ground(v, 23, 4)
    bark = bark_of(v, 0, 12)
    for i in range(6):                                                            # roots hold the seed; from it, a first stem with two leaves
        a = math.radians(60 * i + 15)
        c, q = math.cos(a), math.sin(a)
        v.tube([(20 * c, 2, 20 * q), (13 * c, 7, 13 * q), (8.6 * c, 14, 8.6 * q), (4 * c, 21, 4 * q)], 2.6, 1.2, bark, (0, 1))
    v.ball((0, 12, 0), (6.4, 8, 6.4), 'lava')
    v.tube([(0, 19, 0), (1, 28, 1), (-1, 36, 0)], 2.2, 1.2, 'leaf', (0, 1))
    for s, y0, L, up_, m in ((1, 29, 19, 13, 'leafl'), (-1, 31, 18, 10, 'leafl'), (1, 24, 12, 3, 'leaf'), (-1, 25, 12, 2, 'leaf')):
        mid = lambda t: y0 + up_ * np.sin(t * 2.2) / 0.81                            # it rises, then bows at the tip
        v.where((min(0, L * s), y0 - 6, -8), (max(0, L * s), y0 + 20, 8), lambda x, y, z: (x * s > 0) & (np.abs(z) < 6.6 * L / 19 * np.sin(np.pi * np.clip(x * s / L, 0, 1) ** 0.8)) & (np.abs(y - mid(x * s / L) - np.abs(z) * 0.35) < 1.2),
                m, lambda x, y, z: 1.4 - 2.2 * (np.abs(z) < 0.8) - 0.10 * np.abs(z))
    v.tube([(-1, 36, 0), (0, 42, 0)], 1.4, 0.8, 'leafl', (1, 2))
    v.ball((0, 43, 0), 2.6, 'bloom', 1.8)
    meadow(v, H, 13, 14, 21, 4, 0.8)
    return v


def ent3():
    v = Vol(5, 5, 1, seed=92)
    H = ground(v, 38, 5)
    bark = bark_of(v, -3, 16)
    for i in range(8):
        a = math.radians(45 * i + 10)
        c, q = math.cos(a), math.sin(a)
        v.tube([(7 * c, 14, 7 * q - 3), (17 * c, 7, 17 * q - 2), (32 * c, 2, 32 * q)], 4.6, 1.2, bark, (0, 0.8))
    for i in range(5):
        a = i * 1.256
        P = lambda t, r, y: (math.cos(a + 1.4 * t) * r, y, math.sin(a + 1.4 * t) * r - 3)
        v.tube([P(0, 9, 3), P(0.4, 6.4, 18), P(0.8, 5.6, 34), P(1, 7, 46)], 5.2, 3.0, bark, (-0.4, 0.8))
    v.cut((-7, 8, 0), (7, 28, 20), lambda x, y, z: (x / 6) ** 2 + ((y - 18) / 9) ** 2 + ((z - 8) / 9) ** 2 < 1)
    v.ball((0, 17, 2), (4.6, 6.4, 4.6), 'lava')
    for i, (q, rad) in enumerate((((0, 62, -3), 15), ((17, 54, 4), 11), ((-17, 55, 2), 11), ((6, 55, -18), 11), ((-5, 56, 14), 10.5), ((23, 46, -10), 7), ((-23, 45, -9), 7))):
        q = np.array(q, float)
        v.tube([(q[0] * 0.2, 40, -3 + q[2] * 0.2), (q[0] * 0.6, 47, q[2] * 0.6), q], 3.0, 1.2, bark, (0, 1))
        leaves(v, q, rad, ('leaf', 'leafl', 'leafd'), 70 + i, 5, 0.7)
    r = np.random.default_rng(9)
    for i in range(14):
        a = r.random() * 6.28
        x, z = 25 * math.cos(a), 25 * math.sin(a)
        if i < 9:
            v.ball((x, 52 + 8 * r.random(), z), 1.8, 'bloom', 1.6)
        else:
            v.tube([(x * 0.7, 46, z * 0.7), (x * 0.7, 37, z * 0.7)], 0.7, 0.7, 'leafd')
            v.ball((x * 0.7, 35, z * 0.7), (2, 2.6, 2), 'lava')
    for x, z, k in ((-28, 18, 4.5), (29, 14, 5), (4, -33, 4.5)):
        v.ball((x, k * 0.6, z), (k, k * 0.9, k * 0.9), 'stone', 0.3, rough=0.5)
    for x, y, z, k in ((9, 13, 5, 3.4), (-9, 22, 2, 3)):
        v.where((x - k, y - 1, z - k), (x + k, y + 3, z + k), lambda X, Y, Z: (np.hypot(X - x, Z - z) < k * (1 - (Y - y) * 0.16)) & (Y > y) & (Y < y + 2.4), lambda X, Y, Z: np.where(Y < y + 1, ID['bloom'], ID['shroom']), 0.8)
    meadow(v, H, 24, 20, 35, 5, 0.9)
    return v


def ent4():
    v = Vol(7, 8, 2, seed=93)
    H = ground(v, 54, 7)
    bark = bark_of(v, -8, 22)
    for i in range(9):
        a = math.radians(40 * i + 12)
        c, q = math.cos(a), math.sin(a)
        v.tube([(9 * c, 24, 9 * q - 8), (22 * c, 11, 22 * q - 5), (34 * c, 6, 34 * q - 2), (47 * c, 2, 47 * q)], 7.6, 1.8, bark, (0, 0.8))
    for i in range(6):
        a = i * math.pi / 3
        P = lambda t, r, y: (math.cos(a + 1.4 * t) * r, y, math.sin(a + 1.4 * t) * r - 8)
        v.tube([P(0, 15, 3), P(0.35, 11, 24), P(0.7, 9.4, 48), P(1, 11, 74)], 9, 5.6, bark, (-0.4, 0.6))
    v.tube([(0, 0, -8), (0, 74, -8)], 13, 10, bark, (0, 0))
    f = 5.5
    for s in (1, -1):                                                             # the face is waking: eyes half shut
        v.ball((6.6 * s, 54, f), (4.8, 3.2, 5), 'woodd', -3)
        v.ball((6.6 * s, 53.2, f + 3.0), (3.0, 1.2, 2.6), 'lava')
        v.tube([(1.6 * s, 57, f + 4), (7 * s, 59.4, f + 4), (14 * s, 57, f - 2), (17 * s, 62, f - 7)], 2.8, 1.0, 'wood', (0.8, 1.8))
    v.tube([(0, 58, f + 2), (0, 51, f + 5.4), (0, 46, f + 6)], 2.0, 3.2, 'wood', (0.8, 1.8))
    v.cut((-10, 9, -2), (10, 38, 28), lambda x, y, z: (x / 9) ** 2 + ((y - 24) / 12) ** 2 + ((z - 11) / 13) ** 2 < 1)
    v.ball((0, 23, 5), (6, 8.4, 6), 'lava')
    r = np.random.default_rng(3)
    for i in range(16):
        x = -11 + 22 * i / 15
        drop = (3 if abs(x) < 6 else 15 + 8 * (abs(x) - 6) / 5) + 3 * r.random()
        v.tube([(x * 0.8, 42, f + 3 - 0.03 * x * x), (x * 1.1, 42 - drop, f + 2.5 - 0.03 * x * x)], 1.9, 0.9, 'moss', (1.2, -0.6))
    for i, (q, rad) in enumerate((((0, 106, -8), 20), ((30, 94, 2), 17), ((-31, 93, 0), 17), ((15, 98, 25), 15), ((-16, 97, 25), 15), ((18, 96, -32), 16), ((-18, 97, -31), 16), ((41, 80, -16), 10.5), ((-41, 78, -14), 10.5))):
        q = np.array(q, float)
        v.tube([(q[0] * 0.2, 64, -8 + (q[2] + 8) * 0.2), (q[0] * 0.6, 78, -8 + (q[2] + 8) * 0.6), q], 5.4, 1.8, bark, (0, 1))
        leaves(v, q, rad, ('leaf', 'leafl', 'leafd'), 80 + i, 6, 0.64)
        for k in range(4):
            a = r.random() * 6.28
            x, z = q[0] + math.cos(a) * rad * 0.85, q[2] + math.sin(a) * rad * 0.85
            if k < 2:
                v.ball((x, q[1] + 2, z), 2.2, 'bloom', 1.6)
            elif k == 2:
                v.tube([(x, q[1] - 4, z), (x + 1, q[1] - 14, z), (x, q[1] - 20 - 10 * r.random(), z)], 1.4, 0.8, 'leaf', (-0.6, 1), rings=5, depth=1.2)
            else:
                v.tube([(x * 0.95, q[1] - 4, z * 0.95), (x * 0.95, q[1] - 13, z * 0.95)], 0.8, 0.8, 'leafd')
                v.ball((x * 0.95, q[1] - 15, z * 0.95), (2.4, 3, 2.4), 'lava')
    for x, z, k in ((-40, 28, 6), (41, 24, 7), (46, -14, 5.5), (-46, -10, 6)):
        v.ball((x, k * 0.5, z), (k, k * 0.9, k * 0.9), 'stone', 0.3, rough=0.5)
        v.ball((x, k * 1.1, z), (k * 0.8, k * 0.35, k * 0.7), 'moss', 1)
    for x, y, z, k in ((15, 20, 4, 5), (-16, 32, 0, 4.4), (17, 40, -4, 4)):
        v.where((x - k, y - 1, z - k), (x + k, y + 4, z + k), lambda X, Y, Z: (np.hypot(X - x, Z - z) < k * (1 - (Y - y) * 0.14)) & (Y > y) & (Y < y + 3.6), lambda X, Y, Z: np.where(Y < y + 1.8, ID['bloom'], ID['shroom']), 0.8)
    meadow(v, H, 28, 28, 49, 6, 1.1)
    return v


def cage(v, z, y0, y1, w, d, n, r, mat='bone', s_gap=0.62):
    """Pairs of ribs round something; open in front."""
    for i in range(n):
        t = i / max(1, n - 1)
        y = y0 + (y1 - y0) * t
        k = 0.78 + 0.22 * math.sin(math.pi * (0.2 + 0.7 * t))
        for s in (1, -1):
            v.tube([(1.5 * s, y + 3, z - d), (w * 0.8 * k * s, y + 5, z - d * 0.55), (w * k * s, y + 1, z), (w * 0.86 * k * s, y - 4, z + d * 0.65), (w * s_gap * k * s, y - 6, z + d)], r, r * 0.3, mat, (-0.8, 1.9), mid=r * 0.8, rings=6, depth=0.35)


def fallen2():
    v = Vol(3, 3, 1, seed=101)
    dais(v, [(23, 0, 3), (17, 3, 6)], broken=1.0, seed=2)
    run = rivers(3, 7, 7, 23, (0, 0), 4)
    carve(v, 6, lambda x, z: run(x, z) < -0.5, 16)
    v.where((-9, 6, -9), (9, 12, 9), lambda x, y, z: (octa(x, z) < 8.6 - 0.5 * (y > 10)) & (y >= 6) & (y < 12), 'brick', 0.4)
    back = [(0, 6, -10), (0, 20, -13), (0, 34, -10), (0, 43, -4)]
    v.tube(back, 2.4, 1.2, 'bone', (-0.6, 0.8))
    C, _ = spline(back, 0.5)
    for i in range(8):
        v.ball(C[int(len(C) * (0.08 + 0.12 * i))], (3.2, 1.4, 2.8), 'bone', 0.7)
    heart_dead(v, (0, 22, 0), 8.4)
    cage(v, 0, 17, 32, 12, 10, 3, 1.7)
    candles(v, [(-16, 14, 3, 3), (16, 13, 3, 2), (-19, -8, 3, 2), (18, -9, 3, 2)], 4)
    return v


def fallen3():
    v = Vol(5, 5, 1, seed=102)
    dais(v, [(39, 0, 4), (32, 4, 8)], stairs=9, broken=1.2, seed=3)
    run = rivers(6, 8, 12, 39, (0, -6), 5)
    carve(v, 8, lambda x, z: run(x, z) < -0.4, 31)
    block(v, -13, 13, 8, 11, -22, 8, 'stone', 0.4)                                 # a tomb, and out of it what was in it
    block(v, -11, 11, 11, 20, -20, 6, 'brick', 0)
    block(v, -13, 13, 20, 23, -22, 8, 'stone', 0.6)
    back = [(0, 22, -18), (0, 42, -21), (0, 58, -17), (0, 72, -9)]
    v.tube(back, 3.6, 1.8, 'bone', (-0.6, 0.8))
    C, _ = spline(back, 0.5)
    for i in range(12):
        v.ball(C[int(len(C) * (0.04 + 0.08 * i))], (4.8, 1.9, 4.0), 'bone', 0.7)
    heart_dead(v, (0, 42, -5), 12)
    cage(v, -5, 34, 59, 19, 13, 4, 2.4)
    for s in (1, -1):
        hand(v, (11 * s, 24.5, 3), -s, 0.95)
        v.tube([(5 * s, 34, -6), (10 * s, 28, -14), (16 * s, 14, -16), (24 * s, 9, -10), (33 * s, 6, -2)], 2.0, 0.8, 'flesh', (0.4, 0.4), rings=12, depth=0.6)
    candles(v, [(-26, 14, 8, 3), (26, 13, 8, 3), (-14, 24, 8, 2), (15, 25, 8, 2), (-34, -8, 4, 3), (34, -10, 4, 3), (-22, -24, 8, 3), (23, -23, 8, 3)], 5)
    return v


def fallen4():
    v = Vol(7, 8, 2, seed=103)
    dais(v, [(55, 0, 6), (45, 6, 12)], stairs=13, broken=1.8, seed=4)
    run = rivers(7, 9, 16, 55, (0, -8), 6)
    carve(v, 12, lambda x, z: run(x, z) < 0, 44)
    block(v, -17, 17, 12, 17, -26, 6, 'stone', 0.4)
    back = [(0, 14, -32), (0, 48, -36), (0, 82, -31), (0, 106, -20)]
    v.tube(back, 5.0, 2.6, 'bone', (-0.6, 0.6))
    C, _ = spline(back, 1.0)
    for i in range(13):
        q = C[int((len(C) - 1) * (0.04 + 0.075 * i))]
        v.ball(q, (6.6, 2.6, 5.8), 'bone', 0.7)
        v.tube([q, q + (0, 1, -7)], 1.8, 0.8, 'bone', (-0.6, 1.8))
    heart_dead(v, (0, 66, -10), 17)
    cage(v, -10, 50, 92, 28, 18, 4, 3.4, s_gap=0.66)
    for s in (1, -1):                                                             # the wings begin: bare bone, no skin yet
        m = lambda *p: np.array((p[0] * s, p[1], p[2]), float)
        wr = m(37, 116, -34)
        v.tube([m(8, 88, -33), m(24, 96, -40), wr], 3.6, 2.6, 'bone', (-0.4, 1))
        v.ball(wr, 3.6, 'bone', 1.2)
        for tip, out in ((m(53, 46, -20), 9), (m(51, 22, -14), 7), (m(43, 13, -18), 3)):
            v.tube([wr, (wr + tip) / 2 + m(out, 8, 1), tip], 2.2, 1.0, 'bone', (0.2, 1.4))
        hand(v, (15 * s, 19, 2), -s, 1.2)
        v.tube([(7 * s, 54, -12), (14 * s, 40, -24), (20 * s, 20, -26), (30 * s, 13, -16), (42 * s, 11, -4), (52 * s, 5, 8)], 3.0, 1.2, 'flesh', (0.4, 0.4), rings=14, depth=0.6)
    candles(v, [(-34, 24, 12, 4), (35, 23, 12, 4), (-18, 38, 12, 3), (19, 39, 12, 3), (-49, 16, 6, 3), (49, 14, 6, 3)], 7)
    return v


NAMES = {'demon': {2: 'Pira', 3: 'Círculo', 4: 'Santuário', 5: 'Trono de Cinzas'}, 'elf': {2: 'Fonte', 3: 'Arco', 4: 'Observatório', 5: 'Espelho da Lua'},
         'ent': {2: 'Broto', 3: 'Árvore Jovem', 4: 'Ancião', 5: 'Árvore-Mãe'}, 'fallen': {2: 'Urna', 3: 'Tumba', 4: 'Capela', 5: 'Trono Vazio'}}
BUILD = {'demon': {2: demon2, 3: demon3, 4: demon4, 5: demon5}, 'elf': {2: elf2, 3: elf3, 4: elf4, 5: elf5}, 'ent': {2: ent2, 3: ent3, 4: ent4, 5: ent5}, 'fallen': {2: fallen2, 3: fallen3, 4: fallen4, 5: fallen5}}

if __name__ == '__main__':
    from PIL import Image
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    only = [int(a) for a in sys.argv[2:] if a.isdigit()]
    for race in [a for a in sys.argv[2:] if not a.isdigit()] or list(BUILD):
        use(race)
        tex = textures(race)
        row = Image.new('RGB', (1900, 620))
        for n, f in BUILD[race].items():
            if only and n not in only:
                continue
            t0 = time.time()
            v = f()
            a, b = preview(v, tex, 24, 12), preview(v, tex, -38, 26)
            im = Image.new('RGB', (a.width * 2, a.height))
            im.paste(a, (0, 0))
            im.paste(b, (a.width, 0))
            im.save(os.path.join(out, f'altar_{race}_{n}.png'))
            row.paste(preview(v, tex, 24, 14, 475, 620), (475 * (n - 2), 0))
            print(race, n, 'voxels', int((v.m > 0).sum()), 'seconds', round(time.time() - t0, 1), flush=True)
        if not only:
            row.save(os.path.join(out, f'linha_{race}.png'))
