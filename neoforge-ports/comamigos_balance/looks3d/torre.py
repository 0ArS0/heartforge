"""The Tower of the Last Flame: what the Knight without an Oath still guards. Built of whole and half blocks of the game, so the drawing is the building.
Units: blocks; the grid is half a block. Front (road, gate, door) = +z.
cena.py paints it with the textures of the game."""
import math

import numpy as np

import covil_vol
from covil_vol import ID, MATS, Vol

BLOCKS = {'dbrick': 'deepslate_bricks', 'dtile': 'deepslate_tiles', 'dcrack': 'cracked_deepslate_bricks', 'dcob': 'cobbled_deepslate', 'sbrick': 'stone_bricks', 'scrack': 'cracked_stone_bricks',
          'smoss': 'mossy_stone_bricks', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'tuff': 'tuff_bricks', 'black': 'polished_blackstone', 'grass': 'grass_block_top', 'dirt': 'coarse_dirt', 'earth': 'dirt',
          'path': 'dirt_path_top', 'gravel': 'gravel', 'log': 'dark_oak_log', 'plank': 'dark_oak_planks', 'iron': 'netherite_block', 'coal': 'coal_block', 'wool': 'red_wool', 'lava': 'shroomlight', 'copper': 'oxidized_cut_copper', 'podzol': 'podzol_top'}


def use():
    MATS[:] = ['', *BLOCKS]
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.add(ID['lava'])


def pick(v, seed, size=5.0, **share):
    """A wall of several stones: whole blocks, in patches, as an old mended wall."""
    names, w = list(share), np.cumsum(list(share.values()))
    ids = np.array([ID[n] for n in names])

    def f(x, y, z):
        a, b, c = np.floor(x), np.floor(y), np.floor(z)
        r = 0.55 * v.noise(a + seed, b, c, size) + 0.45 * v.noise(a * 7.3 + seed, b * 5.1, c * 6.7, 1.0)
        r = np.clip((r - 0.22) / 0.56, 0, 0.999) * w[-1]
        return ids[np.searchsorted(w, r, side='right').clip(0, len(ids) - 1)]
    return f


def land(x, z):
    """Height of the ground: a knoll with the tower on top, the road climbing it."""
    r = np.hypot(x, z)
    return 1.0 + 4.6 * np.exp(-(r / 17.0) ** 4) + 0.9 * np.sin(x * 0.17 + 1) * np.cos(z * 0.13) * np.clip((r - 10) / 10, 0, 1) * np.clip((34 - np.maximum(abs(x), abs(z))) / 8, 0, 1)


def road(z):
    return 4.2 * np.sin((z - 9) * 0.12) * np.clip((z - 9) / 10, 0, 1)


H0 = 5.5                                                                        # the floor of the tower


def tower(wide=72, high=62, seed=14, live=True):
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, half = v.noise, wide / 2
    fl = np.floor
    wall = pick(v, 3, dbrick=5, dcrack=2, dtile=2, sbrick=1.6, tuff=1)
    low = pick(v, 9, sbrick=3, smoss=3, scrack=1.6, cobm=1.4, dbrick=1)
    ang = lambda x, z: np.arctan2(x, z)

    # ground, in half steps
    def ground(x, y, z):
        h = np.round(land(fl(x) + 0.5, fl(z) + 0.5) * 2) / 2
        return y < h
    def soil(x, y, z):
        a, c = fl(x), fl(z)
        q = n(a, a * 0, c, 6.0)
        m = np.where(q > 0.62, ID['dirt'], np.where(q < 0.34, ID['podzol'], ID['grass']))
        m = np.where((np.hypot(a, c) < 13) & (n(a, a * 0 + 5, c, 2.0) > 0.42), ID['dirt'], m)
        d = np.abs(a + 0.5 - road(c))
        k = n(a * 3.1, a * 0 + 2, c * 2.7, 1.0)
        way = (c > 8) & (d < 2.3 + 0.9 * (k - 0.5))
        m = np.where(way, np.where(k > 0.66, ID['cobm'], np.where(k > 0.42, ID['gravel'], np.where(k > 0.25, ID['cob'], ID['path']))), m)
        return m
    v.where((-half, 0, -half), (half, 9, half), ground, soil)

    # how high the wall still stands on each side: whole at the back left, gone at the front right
    a0 = math.radians(215)

    def crest(x, z):
        a = ang(x, z)
        k = 0.5 + 0.5 * np.cos(a - a0)
        st = 20 + 27 * k ** 1.25 + 3.2 * np.sin(a * 5 + 1) + 2.0 * np.sin(a * 11)
        return H0 + fl(st)
    R = lambda y: np.where(y < H0 + 3, 8.6, np.where(y < H0 + 27, 7.6, np.where(y < H0 + 30, 8.1, 8.6)))

    def shell(x, y, z):
        a, b, c = fl(x * 2) / 2 + 0.25, fl(y * 2) / 2 + 0.25, fl(z * 2) / 2 + 0.25
        r = np.hypot(a, c)
        return (r < R(b)) & (r > R(b) - 1.9) & (b > H0 - 4) & (b < crest(a, c) + 1.5 * (n(fl(x), fl(y), fl(z), 1.0) - 0.5))
    v.where((-10, 1, -10), (10, 60, 10), shell, lambda x, y, z: np.where(y < H0 + 7 + 5 * n(x, y, z, 4), low(x, y, z), wall(x, y, z)))
    for y0 in (H0 + 3, H0 + 15, H0 + 27):                                          # string courses
        v.where((-10, y0, -10), (10, y0 + 1, 10), lambda x, y, z: (np.hypot(x, z) < R(y0 + 1.5) + 0.75) & (np.hypot(x, z) > R(y0) - 1) & (y >= y0) & (y < y0 + 1) & (y < crest(x, z) - 1), 'dtile', 0.8)
    # crown: merlons on what is left
    v.where((-11, H0 + 38, -11), (11, 60, 11), lambda x, y, z: (np.hypot(x, z) < 9.6) & (np.hypot(x, z) > 7.0) & (y > H0 + 38) & (y < H0 + 40) & (crest(x, z) > H0 + 41), wall)
    v.where((-11, H0 + 38, -11), (11, 60, 11), lambda x, y, z: (np.hypot(x, z) < 9.6) & (np.hypot(x, z) > 8.2) & (y >= H0 + 40) & (y < H0 + 43) & (crest(x, z) > H0 + 42.5) & (np.sin(ang(x, z) * 9) > -0.1), wall)
    # buttresses
    for i in range(6):
        t = math.radians(30 + 60 * i)
        d, e = np.array((math.sin(t), math.cos(t))), np.array((math.cos(t), -math.sin(t)))
        top = (17, 15, 11, 18, 19, 16)[i]
        v.where((-13, 1, -13), (13, H0 + 21, 13), lambda x, y, z: (lambda p, q: (abs(q) < 1.25) & (p > 6.5) & (p < 11.4 - np.clip((y - H0 - 1) / top, 0, 1) ** 1.6 * 4) & (y < H0 + top) & (y > 1))(x * d[0] + z * d[1], x * e[0] + z * e[1]), low)
    # slits and the door
    for i, (deg, y0) in enumerate(((60, 7), (300, 9), (180, 9), (330, 18), (30, 17), (215, 20), (265, 19), (240, 31), (195, 32), (160, 18))):
        t = math.radians(deg)
        v.cut((-10, H0 + y0, -10), (10, H0 + y0 + 6, 10), lambda x, y, z: (lambda p, q: (p > 4) & (abs(q) < 0.55 + 0.45 * (y > H0 + y0 + 1) * (y < H0 + y0 + 3.5)) & (y > H0 + y0) & (y < H0 + y0 + 4.5))(x * math.sin(t) + z * math.cos(t), x * math.cos(t) - z * math.sin(t)))
    v.where((-4, H0 - 1, 5), (4, H0 + 9, 11), lambda x, y, z: (np.hypot(x, np.maximum(0, y - H0 - 4.5)) < 3.6) & (z > 6) & (z < 10), 'dtile', 0.6)
    v.cut((-3, H0, 2), (3, H0 + 8, 12), lambda x, y, z: (np.hypot(x, np.maximum(0, y - H0 - 4.5)) < 2.1) & (y > H0))
    v.where((-5, 1, 9), (5, H0 + 0.1, 16), lambda x, y, z: (abs(x) < 3.2) & (y < H0 - fl((z - 9.5) * 1.0) * 0.5) & (z < 15), 'sbrick', 0.4)
    # inside: the pillar that carries the flame, the stair that climbs round it
    v.where((-3, 1, -3), (3, H0 + 43, 3), lambda x, y, z: (np.hypot(x, z) < 2.1 - 0.3 * ((y - H0) % 9 > 1.5)) & (y < H0 + 42), pick(v, 21, dtile=3, dbrick=3, black=2, dcrack=1))

    def stair(x, y, z):
        a = (ang(x, z) + math.pi) / (2 * math.pi)
        h = (y - H0) / 9.0 - a
        st = h - fl(h)
        turn = fl(h)
        r = np.hypot(x, z)
        gone = n(fl(x), fl(y / 2), fl(z), 3.0) > 0.60 + 0.16 * (y < H0 + 16)
        return (r < 5.9) & (r > 1.5) & (st < 0.14) & (turn >= 0) & (y < H0 + 40) & (y > H0) & ~(gone & (r > 3.4) & (y > H0 + 12))
    v.where((-6, H0, -6), (6, H0 + 41, 6), stair, pick(v, 33, dtile=3, dcob=2, dcrack=1))
    # the bowl
    yb = H0 + 42
    v.where((-6, yb - 2, -6), (6, yb + 5, 6), lambda x, y, z: (lambda r: ((r < 2.2 + (y - yb + 2) * 0.9) & (y < yb)) | ((r < 4.3) & (r > 2.9) & (y >= yb) & (y < yb + 1.5)) | ((r < 3.4) & (y >= yb) & (y < yb + 0.6)))(np.hypot(x, z)), 'iron', 0.8)
    for i in range(8):
        t = math.radians(45 * i + 22)
        v.tube([(4.0 * math.sin(t), yb, 4.0 * math.cos(t)), (4.9 * math.sin(t), yb + 2, 4.9 * math.cos(t)), (4.5 * math.sin(t), yb + 3.6, 4.5 * math.cos(t))], 0.45, 0.3, 'iron', (1, 2))
    v.ball((0, yb + 1, 0), (2.9, 1.2, 2.9), 'coal')
    rng = np.random.default_rng(3)
    v.ball((0, yb + 2.6, 0), (2.2, 1.8, 2.2), 'lava')
    for i in range(9):
        a, k = i * 0.9 + rng.random(), (1.0, 0.55, 0.78, 0.5, 0.86, 0.62, 0.7, 0.45, 0.66)[i]
        q = (1.4 * math.cos(a), yb + 1.6, 1.4 * math.sin(a))
        v.tube([q, (2.0 * math.cos(a + 0.4), yb + 2 + 3.6 * k, 2.0 * math.sin(a + 0.4)), (0.8 * math.cos(a + 1.2), yb + 2 + 7.4 * k, 0.8 * math.sin(a + 1.2))], 1.0, 0.3, 'lava')
    # what fell: a piece of the wall lying on its side, and rubble down the slope
    t = math.radians(38)
    c0 = np.array((17.0, land(17.0, 15.0), 13.0))

    def fallen(x, y, z):
        p = (x - c0[0]) * math.sin(t) + (z - c0[2]) * math.cos(t)
        q = (x - c0[0]) * math.cos(t) - (z - c0[2]) * math.sin(t)
        h = y - c0[1] + 5.0
        r = np.hypot(q, h)
        return (r < 7.6) & (r > 5.8) & (abs(p + 1.5 * n(fl(x), fl(y), fl(z), 2.0)) < 5.0 + 1.2 * np.sin(h * 1.3)) & (q > -5.6 + 1.5 * np.sin(p)) & (y > c0[1] - 1.5)
    v.where(c0 - 10, c0 + 10, fallen, wall)
    for i in range(70):
        a, d = math.radians(20 + 75 * rng.random()), 9.5 + 17 * rng.random() ** 1.4
        x, z, r = d * math.sin(a), d * math.cos(a), 0.5 + 1.3 * rng.random() ** 2
        v.where((x - 2, 0, z - 2), (x + 2, 10, z + 2), lambda X, Y, Z: (abs(X - x) < r) & (abs(Z - z) < r * (0.6 + 0.5 * (i % 2))) & (Y < land(x, z) + r * 0.9) & (Y > land(x, z) - 1), wall)
    # the gate over the road: one pillar whole with the start of an arch, the other a stump
    zg, xg = 25.0, float(road(np.array(25.0)))
    for s, h in ((-1, 9.0), (1, 4.5)):
        x0, y0 = xg + 4.4 * s, float(land(np.array(xg + 4.4 * s), np.array(zg)))
        v.where((x0 - 2, 0, zg - 2), (x0 + 2, y0 + h + 2, zg + 2), lambda x, y, z: (np.maximum(abs(x - x0), abs(z - zg)) < 1.25 + 0.5 * (y < y0 + 1.5)) & (y < y0 + h + 1.2 * (n(fl(x), fl(y), fl(z), 1.0) - 0.5) * (s > 0)), low)
        if s < 0:
            v.where((x0 - 2, y0 + h - 1, zg - 2), (x0 + 6, y0 + h + 5, zg + 2), lambda x, y, z: (lambda r: (r < 5.9) & (r > 4.4))(np.hypot(x - xg, (y - y0 - h + 0.5))) & (abs(z - zg) < 1.0) & (y > y0 + h - 1) & (x < xg - 2.2 - 0.5 * np.floor(y * 2 % 2)), 'dtile', 0.4)
            v.where((x0 - 2, y0 + h - 0.5, zg - 2), (x0 + 2, y0 + h + 1, zg + 2), lambda x, y, z: (np.maximum(abs(x - x0), abs(z - zg)) < 1.75) & (y > y0 + h - 0.5) & (y < y0 + h + 0.5), 'dtile', 1)
    # poles of the company that never came back, rags on some
    for x, z, h, rag in () if not live else ((-8.5, 20, 6.5, 1), (-11.5, 16, 5, 0), (-9.5, 27.5, 7, 1), (11.5, 24, 6, 1), (14, 28, 4, 0), (-13, 23, 5.5, 1)):
        y = float(land(np.array(x), np.array(z)))
        v.tube([(x, y - 1, z), (x + 0.25, y + h, z + 0.1)], 0.3, 0.28, 'log')
        if rag:
            v.where((x, y + h - 4, z - 1), (x + 3, y + h, z + 1), lambda X, Y, Z: (X > x + 0.2) & (X < x + 2.3) & (abs(Z - z - 0.2) < 0.3) & (Y < y + h - 0.3) & (Y > y + h - 3.3 + 2.2 * n(X * 3, X * 0, X * 0, 1.0)), 'wool', -1)
    # dead trees
    for x, z, h, k in () if not live else ((-21, 12, 11, 1), (-26, -6, 14, 2), (25, 2, 12, 3), (-17, 30, 9, 4), (28, 22, 10, 5), (20, -18, 13, 6)):
        y = float(land(np.array(x), np.array(z)))
        r = np.random.default_rng(k)
        top = (x + 2.4 * (r.random() - 0.5), y + h, z + 2.4 * (r.random() - 0.5))
        v.tube([(x, y - 1, z), (x + 0.5, y + h * 0.5, z - 0.3), top], 1.0, 0.35, 'log', (-0.5, 0.5))
        for i in range(7):
            t, a = 0.40 + 0.08 * i, r.random() * 6.28
            b = (x + (top[0] - x) * t, y + h * t, z + (top[2] - z) * t)
            L = (1.25 - t) * h * 0.55
            v.tube([b, (b[0] + math.cos(a) * L * 0.6, b[1] + L * 0.3, b[2] + math.sin(a) * L * 0.6), (b[0] + math.cos(a + 0.4) * L, b[1] + L * 0.85, b[2] + math.sin(a + 0.4) * L)], 0.45, 0.25, 'log', (-0.3, 0.6))
    return v


def textures(jar):
    """The textures of the game itself (read from the player's own copy, never written anywhere)."""
    import io
    import zipfile

    from PIL import Image
    t = np.zeros((len(MATS), 16, 16, 3))
    with zipfile.ZipFile(jar) as z:
        for m, b in BLOCKS.items():
            a = np.asarray(Image.open(io.BytesIO(z.read(f'assets/minecraft/textures/block/{b}.png'))).convert('RGB'), float)[:16]
            if m == 'grass':
                a = a * np.array((0.47, 0.56, 0.34))
            if m == 'wool':
                a = a * np.array((0.42, 0.34, 0.36))                              # faded and dirty
            t[ID[m]] = a
    return t
