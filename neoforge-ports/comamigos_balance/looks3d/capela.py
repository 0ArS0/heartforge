"""The Drowned Chapel: where the Ringer took his bell from. A village under the marsh, a nave without its roof, a belfry torn open on one side.
Built of whole and half blocks of the game, as torre.py. Units: blocks. Front (causeway, door) = +z.
usage: python capela.py <game jar> <out dir> longe|perto|costas [scale]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
import torre  # noqa: E402
from covil_vol import ID, MATS, Vol  # noqa: E402

BLOCKS = {'sbrick': 'stone_bricks', 'scrack': 'cracked_stone_bricks', 'smoss': 'mossy_stone_bricks', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'dtile': 'deepslate_tiles', 'dbrick': 'deepslate_bricks',
          'tuff': 'tuff_bricks', 'mud': 'mud', 'mudb': 'mud_bricks', 'moss': 'moss_block', 'grass': 'grass_block_top', 'dirt': 'coarse_dirt', 'podzol': 'podzol_top', 'gravel': 'gravel', 'log': 'dark_oak_log', 'plank': 'dark_oak_planks',
          'spruce': 'spruce_planks', 'copper': 'oxidized_cut_copper', 'iron': 'netherite_block', 'lava': 'shroomlight', 'leaf': 'mangrove_roots_side'}
WATER = 2.5


def use():
    torre.BLOCKS = BLOCKS
    torre.use()


def way(z):
    return 2.6 * np.sin((z - 12) * 0.13) * np.clip((z - 13) / 8, 0, 1)


def land(x, z):
    """The bed of the marsh, and the banks that stand out of it."""
    b = 1.1 + 1.5 * np.sin(x * 0.21 + 2.2) * np.cos(z * 0.17 + 0.6) + 0.9 * np.sin(x * 0.09 - z * 0.13 + 1)
    hill = 2.6 * np.exp(-((x / 11.0) ** 2 + ((z + 3) / 17.0) ** 2) ** 2)                                # the chapel stood on the only high ground
    d = np.abs(x - way(z))
    return np.where((z > 12) & (d < 2.6), np.maximum(b, 2.9 - 0.35 * d), np.maximum(np.clip(b, 0.5, 3.4), hill + 0.3))


def chapel(wide=80, high=46, seed=9, live=True):
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, half, fl = v.noise, wide / 2, np.floor
    wall = torre.pick(v, 3, sbrick=4, smoss=3, scrack=2, tuff=1, cobm=1)
    wet = torre.pick(v, 9, smoss=4, cobm=3, mudb=1, scrack=1)
    roof = torre.pick(v, 17, dtile=4, dbrick=1.5, moss=0.9)
    rough = lambda x, y, z: n(fl(x), fl(y), fl(z), 1.0) - 0.5
    body = lambda x, y, z: np.where(y < WATER + 2.5 + 2 * n(x, y * 0, z, 3), wet(x, y, z), wall(x, y, z))

    def soil(x, y, z):
        a, c = fl(x), fl(z)
        q, k = n(a, a * 0, c, 5.0), n(a * 3.1, a * 0 + 2, c * 2.7, 1.0)
        m = np.where(q > 0.60, ID['mud'], np.where(q < 0.36, ID['moss'], ID['grass']))
        m = np.where(y < WATER - 0.5, ID['mud'], m)
        d = np.abs(a + 0.5 - way(c))
        return np.where((c > 11) & (d < 2.1), np.where(k > 0.62, ID['cobm'], np.where(k > 0.40, ID['cob'], np.where(k > 0.2, ID['gravel'], ID['mud']))), m)
    v.where((-half, 0, -half), (half, 6, half), lambda x, y, z: y < np.round(land(fl(x) + 0.5, fl(z) + 0.5) * 2) / 2, soil)
    F = 3.0                                                                      # floor

    # nave: walls, buttresses, pointed windows; the roof fell in, two arches of it stay
    def nave(x, y, z):
        on = (np.maximum(abs(x) - 6.0, np.maximum(-z - 20, z - 3)) < 0) & ~((abs(x) < 5.0) & (z > -19) & (z < 4))
        gable = (z < -18.5) & (y < F + 9 + np.clip(6.5 - abs(x), 0, 9) * 1.15)
        crest = F + 9 - 5.5 * np.clip(n(fl(z) * 1.0, z * 0, x * 0 + (x > 0) * 9, 4.0) - 0.42, 0, 1) / 0.4 * (z > -17) - 2.5 * np.clip((z + 6) / 8, 0, 1) * (x > 0)
        return on & (y > 1) & ((y < crest + 1.2 * rough(x, y, z)) | gable)
    v.where((-7, 1, -21), (7, F + 18, 4), nave, body)
    for s in (1, -1):
        for z0 in (-17.5, -12.5, -7.5, -2.5):
            v.where((5 * s - 3, 1, z0 - 1), (5 * s + 3, F + 9, z0 + 1), lambda x, y, z: (abs(z - z0) < 0.95) & (x * s > 5.5) & (x * s < 8.4 - np.clip((y - F - 1) / 8, 0, 1) ** 1.4 * 2.4) & (y < F + 7.5), wet)
        for z0 in (-15, -10, -5):
            v.cut((5 * s - 2, F + 2, z0 - 2), (5 * s + 3, F + 9, z0 + 2), lambda x, y, z: (y > F + 2.4) & (abs(z - z0) < 1.05 * np.clip((F + 7.6 - y) / 2.2, 0, 1) ** 0.6))
    v.cut((-3, F + 4, -21), (3, F + 15, -18), lambda x, y, z: (np.hypot(x, y - F - 9.5) < 2.3) & (abs(x) > 0.3) & (abs(y - F - 9.5) > 0.3))                          # a round window in the far gable
    for z0, k in ((-16.5, 1.0), (-11.5, 1.0), (-6.5, 0.62)):                                # ribs of the roof
        for s in (1, -1):
            v.where((-7, F + 8, z0 - 1), (7, F + 18, z0 + 1), lambda x, y, z: (abs(z - z0) < 0.5) & (x * s > (0 if k == 1 else 2.4)) & (abs(y - F - 8.6 - (6.2 - x * s) * 1.12) < 0.75), 'log')
    for s in (1, -1):                                                             # tiles that stay
        v.where((-9, F + 6, -21), (9, F + 18, 3), lambda x, y, z: (x * s > 0) & (x * s < 7.6) & (abs(y - F - 9.3 - (6.2 - x * s) * 1.12) < 0.72) & (n(fl(x * 1.0), x * 0 + s * 4, fl(z), 3.4) > (0.50 if s > 0 else 0.40) + 0.025 * (z + 16)) & (z < -3), roof, 0.4)

    # belfry: square, four arches at the top; he tore out the front right corner
    Z, R, top = 7.5, 4.5, 23.0
    tear = lambda x, y, z: (x - 1.0) * 0.72 + (z - Z - 0.5) * 0.66 + (y - F - 16.5) * 0.42 + 2.2 * rough(x, y, z) > 2.6

    def tower(x, y, z):
        q = np.maximum(abs(x), abs(z - Z))
        return (q < R + 0.5 * (y < F + 3)) & (q > R - 1.3) & (y > 1) & (y < F + top) & ~(tear(x, y, z) & (y > F + 11))
    v.where((-6, 1, Z - 6), (6, F + top + 1, Z + 6), tower, body)
    for y0 in (F + 6, F + 13, F + 22):
        v.where((-6, y0, Z - 6), (6, y0 + 1, Z + 6), lambda x, y, z: (np.maximum(abs(x), abs(z - Z)) < R + 0.55) & (np.maximum(abs(x), abs(z - Z)) > R - 1.0) & (y >= y0) & (y < y0 + 0.9) & ~(tear(x, y, z) & (y > F + 11)), 'dtile', 0.8)
    for ax in (0, 1):
        v.cut((-6, F + 14.5, Z - 6), (6, F + 22, Z + 6), lambda x, y, z: (lambda q, p: (abs(q) < 1.9 * np.clip((F + 21.4 - y) / 2.4, 0, 1) ** 0.55) & (y > F + 14.6) & (abs(p) > 2.6))(*((x, z - Z) if ax == 0 else (z - Z, x))))
    for s in (1, -1):
        v.cut((-6, F + 7.6, Z - 6), (6, F + 12, Z + 6), lambda x, y, z: (abs(z - Z) < 0.55) & (x * s > 2.5) & (y > F + 8) & (y < F + 11.4))
    v.where((-4, F - 1, Z + 3), (4, F + 8, Z + 6), lambda x, y, z: (np.hypot(x, np.maximum(0, y - F - 3.0) * 0.8) < 2.9) & (z > Z + 3.4) & (z < Z + 5.4) & (y > 1), 'dtile', 0.5)
    v.cut((-3, F, Z + 2), (3, F + 7, Z + 7), lambda x, y, z: (np.hypot(x, np.maximum(0, y - F - 3.0) * 0.8) < 1.8) & (y > F - 0.1))
    v.cut((-3, F, Z - 6), (3, F + 7, Z - 2), lambda x, y, z: (np.hypot(x, np.maximum(0, y - F - 3.0) * 0.8) < 2.2) & (y > F - 0.1))
    v.cut((-4.9, F, 2), (4.9, F + 8, 3.4), lambda x, y, z: abs(x) < 3)
    # spire: the back half of it still stands, in slats of wood under green copper
    v.where((-6, F + top, Z - 6), (6, F + top + 15, Z + 6), lambda x, y, z: (lambda q, w: (q < w) & (q > w - 1.25) & ~(x * 0.62 + (z - Z) * 0.55 + (y - F - top) * 0.10 + 1.6 * rough(x, y, z) > 1.0))(
        np.maximum(abs(x), abs(z - Z)), 5.3 * (1 - (y - F - top) / 14.0)), torre.pick(v, 27, copper=4, dtile=1.2, plank=1.0), 0.3)
    v.tube([(-2.8, F + top + 1, Z - 2.8), (-0.3, F + top + 12, Z - 0.3)], 0.5, 0.4, 'log')
    v.tube([(-3.4, F + 19.5, Z - 0.2), (-0.4, F + 19.2, Z + 0.2)], 0.6, 0.6, 'log')                       # the stump of the headstock

    rng = np.random.default_rng(4)
    for i in range(54):                                                           # what came down with the bell
        a, d = math.radians(5 + 80 * rng.random()), 5.5 + 11 * rng.random() ** 1.5
        x, z, r = d * math.sin(a), Z + d * math.cos(a), 0.5 + 1.1 * rng.random() ** 2
        y = float(land(np.array(x), np.array(z)))
        v.where((x - 2, 0, z - 2), (x + 2, 8, z + 2), lambda X, Y, Z_: (abs(X - x) < r) & (abs(Z_ - z) < r * (0.6 + 0.5 * (i % 2))) & (Y < y + r * 0.9) & (Y > y - 1), wet)
    # candles on the step and inside: somebody still comes
    for x, z, h in ((-2.2, 14.2, 0.5), (-2.7, 13.2, 1.0), (2.4, 13.7, 0.5)):
        y = math.ceil(float(land(np.array(x), np.array(z))) * 2) / 2
        v.where((x - 1, y - 1, z - 1), (x + 1, y + 3, z + 1), lambda X, Y, Z_: (abs(X - x) < 0.3) & (abs(Z_ - z) < 0.3) & (Y > y - 1) & (Y < y + h + 0.5), 'mudb', 2)
        v.where((x - 1, y, z - 1), (x + 1, y + 3, z + 1), lambda X, Y, Z_: (abs(X - x) < 0.3) & (abs(Z_ - z) < 0.3) & (Y > y + h) & (Y < y + h + 0.5), 'lava')
    v.where((-2, F, -17), (2, F + 2, -15), lambda x, y, z: (abs(x) < 1.6) & (y < F + 1.1) & (abs(z + 16) < 0.8), 'dtile', 1)
    for x in (-1.2, 0.2, 1.2):
        v.where((x - 1, F, -17), (x + 1, F + 3, -15), lambda X, y, z: (abs(X - x) < 0.3) & (abs(z + 16) < 0.3) & (y > F + 1) & (y < F + 1.6 + 0.5 * (x > 0)), 'lava')

    # roofs of the village, standing out of the water
    for x0, z0, L, w, h, t in () if not live else ((-21, 14, 6, 4.5, 5.0, 0.18), (22, -4, 7, 5.0, 5.6, -0.10), (-25, -12, 5, 4.2, 4.0, -0.2), (25, 20, 5, 4.2, 4.4, 0.22), (-29, 29, 5, 4, 4.2, 0.1)):
        def house(x, y, z):
            a, c = x - x0, z - z0
            yy = y - t * c * 0.55
            f = h - abs(a) * 1.0
            slope = (abs(yy - 1.2 - f) < 0.8) & (abs(c) < L) & (abs(a) < w + 0.8) & (n(fl(x), fl(y * 0), fl(z), 2.4) > 0.36)
            ends = (abs(abs(c) - L + 0.9) < 0.5) & (yy < 1.2 + f) & (abs(a) < w)
            rib = (abs((c + 20) % 3 - 1.5) < 0.3) & (abs(yy - 0.6 - f) < 0.5) & (abs(a) < w + 0.4) & (abs(c) < L)
            return slope, ends, rib
        lo, hi = (x0 - 7, 0, z0 - 9), (x0 + 7, 11, z0 + 9)
        v.where(lo, hi, lambda x, y, z: house(x, y, z)[1], 'spruce', -0.5)
        v.where(lo, hi, lambda x, y, z: house(x, y, z)[2], 'log')
        v.where(lo, hi, lambda x, y, z: house(x, y, z)[0], torre.pick(v, 41, spruce=3, plank=3, moss=1.2), 0.3)
    # graves by the causeway, leaning
    for x, z, h, k in () if not live else ((-5.2, 17, 1.6, 0.14), (-7.0, 20, 1.3, -0.2), (-5.6, 23.5, 1.9, 0.08), (7.4, 21, 1.5, 0.22), (9.2, 24.5, 1.8, -0.1), (8.0, 28, 1.3, 0.1), (-8.6, 26.5, 1.4, 0.25)):
        y = float(land(np.array(x), np.array(z)))
        v.where((x - 2, 0, z - 1), (x + 2, y + h + 2, z + 1), lambda X, Y, Z_: (abs(X - x - k * (Y - y)) < 0.75) & (abs(Z_ - z) < 0.3) & (Y < max(y, 1.8) + h + 0.2 - 0.5 * (abs(X - x - k * (Y - y)) > 0.5)) & (Y > 0.5), wet)
    # mooring poles and dead trees with their roots in the water
    for x, z, h in () if not live else ((way(28) + 3.3, 28, 5.0), (way(35) - 3.1, 35, 4.0), (-14, 24, 3.6), (-15, 9, 4.2), (-16.5, 11, 3.2)):
        v.tube([(x, 0.5, z), (x + 0.3, h + 0.8, z + 0.1)], 0.32, 0.3, 'log')
    for x, z, h, k in () if not live else ((-15, 4, 12, 1), (27, 13, 13, 2), (-33, 6, 15, 3), (31, 8, 14, 4), (-13, 33, 11, 5), (14, -20, 14, 6), (-22, -26, 15, 7), (34, -20, 13, 8)):
        r = np.random.default_rng(k)
        top_ = (x + 4 * (r.random() - 0.5), 1 + h, z + 4 * (r.random() - 0.5))
        v.tube([(x, 2.5, z), (x + 0.6, h * 0.55, z - 0.4), top_], 0.85, 0.3, 'log', (-0.5, 0.5))
        for i in range(6):
            a = i * 1.05 + r.random()
            v.tube([(x, 4.2, z), (x + 1.2 * math.cos(a), 3.4, z + 1.2 * math.sin(a)), (x + 2.2 * math.cos(a), 0.5, z + 2.2 * math.sin(a))], 0.34, 0.28, 'leaf')
        for i in range(8):
            t, a = 0.42 + 0.07 * i, r.random() * 6.28
            b = (x + (top_[0] - x) * t, 1 + h * t, z + (top_[2] - z) * t)
            L = (1.25 - t) * h * 0.55
            e = (b[0] + math.cos(a + 0.4) * L, b[1] + L * 0.55, b[2] + math.sin(a + 0.4) * L)
            v.tube([b, (b[0] + math.cos(a) * L * 0.6, b[1] + L * 0.35, b[2] + math.sin(a) * L * 0.6), e], 0.42, 0.25, 'log', (-0.3, 0.6))
            if i % 2:                                                            # old man's beard
                v.tube([e, (e[0], e[1] - 1.2 - 2.0 * r.random(), e[2])], 0.28, 0.25, 'moss', (-1, 0))
    return v


if __name__ == '__main__':
    import cena
    import sineiro
    jar, out, what = sys.argv[1], sys.argv[2], sys.argv[3]
    big = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    use()
    cena.ID = dict(covil_vol.ID)
    tex = torre.textures(jar)
    tex[ID['moss']] *= np.array((0.62, 0.58, 0.60))                               # the moss of a place without sun
    tex[ID['copper']] *= np.array((0.80, 0.78, 0.80))
    ch = cena.Thing(chapel(), tex)
    sineiro.use()
    W, H = int(1280 * big), int(900 * big)
    warm = (1.0, 0.52, 0.20)
    lamps = [((-2.4, 4.7, 14.0), warm, 9.0, 0.6), ((0.4, 5.3, -15.2), warm, 34.0, 0.6)]
    gy = lambda x, z: round(float(land(np.array(math.floor(x) + 0.5), np.array(math.floor(z) + 0.5))) * 2) / 2
    fog = dict(fogc=(0.046, 0.066, 0.078), water=WATER)
    view = {
        'longe': dict(k=(8.6, 1.0, 34.0, -24), eye=(-1.5, 4.4, 58), look=(3.2, 12.6, 10), fov=54, lamps=lamps, mist=48.0, moon=0.85),
        'perto': dict(k=(0.6, gy(0.6, 22), 22, -16), eye=(-3.9, 4.3, 30.6), look=(0.0, 6.0, 21), fov=58, lamps=[*lamps, ((-8, 7.5, 33), (0.62, 0.80, 0.86), 42.0, 0.3)], mist=70.0, moon=0.7),
        'costas': dict(k=(0.5, gy(0.5, 20), 20, 172), eye=(-5.2, 5.8, 30.5), look=(0.2, 7.2, 17), fov=60, lamps=[*lamps, ((-7, 8, 31), (0.62, 0.80, 0.86), 40.0, 0.3)], mist=70.0, moon=0.7),
    }[what]
    x, y, z, yaw = view.pop('k')
    who = cena.Thing(sineiro.ringer(), sineiro.textures(), (x, y, z), yaw, shine=(0.35, 1.25, 1.05))
    im = cena.paint([ch, who], W=W, H=H, **view, **fog)
    im.save(os.path.join(out, what + '.png'))
    print(what, 'seconds', round(time.time() - t0, 1))
