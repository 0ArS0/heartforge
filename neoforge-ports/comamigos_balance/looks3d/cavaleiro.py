"""The Knight without an Oath: the first guardian of the world. He swore to keep the flame of a tower until somebody came for it; nobody came.
Every piece is a function of its own (horse, tack, rider, cape, shield, halberd), so that each can move by itself later.
Space: px (16 = one block), front = +z, the horse's hooves on y = 0.
usage: python cavaleiro.py <preview dir>"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from covil_vol import ID, MATS, Vol, preview, spline  # noqa: E402
from covil import smooth, tones  # noqa: E402

SET = ['', 'steel', 'steeld', 'gold', 'cloth', 'clothd', 'coat', 'mane', 'bone', 'leather', 'wood', 'lava', 'iron', 'rust', 'blade']
RAMPS = {
    'steel': '#2b2f38 #3a404b #4b525f #5f6775 #78818f #98a1ad',
    'steeld': '#16181e #1f2229 #2a2e37 #363b46 #454b58 #565d6b',
    'gold': '#3d2a10 #5c4118 #7d5b22 #9c7630 #b99348 #d6b76c',
    'cloth': '#2a0b0e #3d1013 #541719 #6b1f1f #812a26 #963a30',
    'clothd': '#16070a #220b0e #301013 #3f1518 #4e1c1d #5d2624',
    'coat': '#0d0d11 #141419 #1b1b22 #23232b #2d2d36 #393943',
    'mane': '#1b1a1e #2a282c #3b383c #4e4a4c #65605f #7f7974',
    'bone': '#5a5142 #776c58 #958970 #b0a488 #c8bda0 #ddd4ba',
    'leather': '#1c120c #2a1b12 #3a2619 #4a3221 #5b3f2a #6d4d35',
    'wood': '#1d150f #2b2017 #3a2b1f #493727 #594431 #6a523c',
    'lava': '#b8400a #e0560f #f67a18 #ff9c2a #ffc04a #ffdf84',
    'iron': '#050506 #08080a #0b0b0e #0f0f13 #131318 #18181e',
    'rust': '#2c1710 #402114 #55301b #6b3f23 #80502e #95653d',
    'blade': '#3b424d #566070 #77828f #98a3ae #b8c1c9 #d9dfe3',
}


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.add(ID['lava'])


def textures():
    y, x = np.mgrid[0:16, 0:16]
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        v = 0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2)
        if m in ('wood', 'mane', 'coat'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        if m in ('cloth', 'clothd'):
            v = 0.72 * v + 0.10 * ((x + y) % 2) + 0.18 * smooth(i * 3, 1)
        if m in ('steel', 'steeld', 'blade'):
            v = 0.25 + 0.6 * v
            v[smooth(i * 13, 0) > 0.985] = 0.10                                     # dents and pits
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


class Layers:
    """A Vol for each piece that moves by itself: v.to(name) says where the next strokes go. Seen from outside it is one Vol."""
    def __init__(self, wide, high, seed):
        self.__dict__.update(size=(wide, high, seed), parts={}, now=None)

    def to(self, name):
        if name not in self.parts:
            w, h, seed = self.size
            self.parts[name] = Vol(w, h, 1, seed=seed)
        self.__dict__['now'] = self.parts[name]

    def __getattr__(self, k):
        return getattr(self.__dict__['now'], k)

    def whole(self):
        w, h, seed = self.size
        v = Vol(w, h, 1, seed=seed)
        for p in self.parts.values():
            on = p.m > 0
            v.m[on], v.l[on] = p.m[on], p.l[on]
        return v


# ------------------------------------------------------------------------------------------------ the horse
def leg(v, pts, r, s):
    """Thigh, cannon bone, fetlock with long feathers, hoof."""
    hip, knee, heel, foot = (np.array(p, float) for p in pts)
    v.tube([hip, (hip + knee) / 2 + (0.5 * s, 0, 0), knee], r, 2.7, 'coat', (0.2, 0.4))
    v.ball(knee, (2.8, 2.9, 2.9), 'coat', 0.8)
    v.tube([knee, heel], 2.2, 1.8, 'coat', (0.0, 0.4))
    v.tube([heel, foot + (0, 2.6, 0)], 2.1, 2.2, 'coat')
    for i in range(7):                                                            # feathers over the hoof
        a = math.radians(i * 51)
        q = heel + (1.5 * math.cos(a), 0.6, 1.5 * math.sin(a))
        v.tube([q, foot + (3.0 * math.cos(a), 1.2, 3.0 * math.sin(a) - 0.6)], 0.9, 0.5, 'mane', (-0.6, 1.2))
    v.tube([foot + (0, 2.4, 0), foot + (0, 0.2, 0.7)], 2.5, 3.1, 'iron', (1, 2))


def horse(v, paw=True):
    v.to('barrel')
    v.tube([(0, 30, -17), (0, 27.5, -6), (0, 27, 6), (0, 29.5, 15)], 8.2, 7.6, 'coat', (0, 0.3), flat=(0.95, 1, 1))
    v.ball((0, 30.0, -17), (8.6, 8.8, 8.4), 'coat', 0.2)
    v.ball((0, 29.0, 15), (7.6, 9.4, 7.2), 'coat', 0.2)
    for s in (1, -1):
        v.ball((6.2 * s, 29, -16), (4.4, 7.6, 6.4), 'coat', 0.5)
        v.ball((5.6 * s, 28, 14), (3.8, 7.6, 5.4), 'coat', 0.5)
    v.to('neck')
    v.tube([(0, 32, 16), (0, 41, 22), (0, 50, 25)], 7.2, 4.4, 'coat', (0, 0.6), flat=(0.72, 1, 1))
    v.to('legFL')
    leg(v, [(5.2, 24, 14), (5.4, 14.5, 15), (5.4, 6, 14), (5.4, 0, 15)], 4.4, 1)
    v.to('legFR')
    leg(v, [(-5.2, 25, 15), (-5.6, 18.5, 23), (-5.6, 9.5, 19), (-5.6, 4.6, 20)] if paw else [(-5.2, 24, 14), (-5.4, 14.5, 15), (-5.4, 6, 14), (-5.4, 0, 15)], 4.4, -1)      # pawing the ground
    v.to('legHL')
    leg(v, [(5.6, 25, -17), (6.2, 14.5, -22), (6.2, 6, -19), (6.2, 0, -18)], 5.6, 1)
    v.to('legHR')
    leg(v, [(-5.6, 25, -16), (-6.2, 14.5, -18), (-6.2, 6, -14), (-6.2, 0, -12.5)] if paw else [(-5.6, 25, -17), (-6.2, 14.5, -22), (-6.2, 6, -19), (-6.2, 0, -18)], 5.6, -1)
    v.to('hhead')
    # the head: dead flesh gone from the muzzle, jaw of bare bone
    v.tube([(0, 51, 25.5), (0, 48, 31), (0, 43, 36.5), (0, 39, 39.5)], 4.7, 2.5, 'bone', (-0.6, 0.6), flat=(0.82, 1, 1))
    v.to('jaw')
    v.tube([(0, 46, 27), (0, 41.5, 32), (0, 36.6, 36.5)], 2.6, 1.3, 'bone', (-1.4, 0.4), flat=(1.0, 1, 1))
    v.to('hhead')
    v.ball((0, 48.2, 26.4), (4.1, 4.6, 4.4), 'coat', 0.1)
    for s in (1, -1):
        v.ball((3.5 * s, 47.6, 31.2), (1.3, 1.8, 1.9), 'iron', -2)
        v.ball((3.7 * s, 47.6, 31.5), (0.9, 0.9, 1.0), 'lava')
        v.ball((1.7 * s, 39.8, 41.0), (0.8, 1.3, 0.8), 'iron', -2)
        v.tube([(2.2 * s, 54, 25), (2.9 * s, 57.4, 25.6), (2.5 * s, 60, 27)], 1.5, 0.4, 'coat', (0, 1.5))
        for i in range(6):                                                        # teeth
            z, y = 33.4 + i * 1.0, 42.2 - i * 0.95
            v.where((1.2 * s - 1.4, y - 1, z - 0.4), (1.2 * s + 1.4, y + 0.8, z + 0.5), lambda a, b, c: (abs(a) > 1.4) & (abs(a) < 2.5), 'bone', 1.8 if i % 2 else -0.6)
    v.to('mane')
    rng = np.random.default_rng(4)
    C, T = spline([(0, 36, 11), (0, 44, 16), (0, 53, 20), (0, 56, 25)], 0.5)
    for i in range(30):                                                           # the mane hangs on his left side, in locks
        p = C[int((len(C) - 1) * i / 29)]
        s = 1 if rng.random() < 0.72 else -1
        d = 8 + 7 * rng.random()
        v.tube([p, p + (2.6 * s, 0.5, -2.0), p + ((4.4 + rng.random()) * s, -d * 0.5, -3.0), p + ((4.6 + 1.4 * rng.random()) * s, -d, -2.0 - 2 * rng.random())], 1.5, 0.45, 'mane', (-1.2, 1.4))
    v.to('hhead')
    for i in range(3):
        v.tube([(i - 1, 55, 26), ((i - 1) * 1.6, 54, 31), ((i - 1) * 1.8, 49.5 - i % 2, 34)], 1.1, 0.4, 'mane', (-0.4, 1.6))
    v.to('tail')
    for i in range(13):
        a = i * 2.4
        x, z = 2.2 * math.cos(a), 1.6 * math.sin(a)
        v.tube([(x * 0.5, 34, -24), (x, 33, -29 + z), (x * 1.5, 22, -32 + z), (x * 1.3, 9 + 3 * (i % 3), -31 + z * 1.6)], 1.6, 0.4, 'mane', (-1.2, 1.2))


def hang(v, z0, z1, top, hem, out, seed, holes=0.0):
    """Cloth that hangs down both flanks: folds, a hem in rags, a gold band that survives in places."""
    n = v.noise

    def f(s):
        def g(x, y, z):
            q = out + (top - y) * 0.13 + 0.8 * np.sin(z * 0.85 + seed) * np.clip((top - y) / 12, 0, 1)
            rag = hem + 3.0 * n(z * 0 + seed * 3, z * 0, z, 2.6) + 5 * n(z * 0 + 9, z * 0 + seed, z, 7) - 3 * (np.abs(np.sin(z * 0.55 + seed)) < 0.16)
            over = np.sqrt(np.maximum(0, 1 - ((y - 29) / 11.0) ** 2)) * 9.4
            edge = np.where(y > 29, np.maximum(over, 0), q)
            return (abs(x * s - edge) < 0.95) & (x * s > 0) & (z >= z0) & (z <= z1) & (y > rag) & (y < top) & (n(x, y, z, 2.6) > holes * np.clip((top - y) / 14, 0, 1))
        return g

    def lvl(x, y, z):
        return 1.5 * np.sin(z * 0.85 + seed) + 0.8 - 1.2 * (y < hem + 6)
    for s in (1, -1):
        v.to('hang' + ('H' if z0 < 0 else 'F') + ('L' if s > 0 else 'R'))
        v.where((-16, 0, z0 - 1), (16, top + 1, z1 + 1), f(s), 'cloth', lvl)
        g = f(s)
        v.where((-16, 0, z0 - 1), (16, top + 1, z1 + 1), lambda x, y, z: g(x, y, z) & (((z < z0 + 1.6) | (z > z1 - 1.6)) & (n(x, y, z, 4) > 0.36)), 'gold', -0.4)


def tack(v):
    hang(v, -25, -7, 38.5, 11, 9.4, 1, 0.26)
    hang(v, 8, 19, 35, 12, 9.0, 4, 0.26)
    v.to('peytral')
    # peytral: three plates over the chest
    for i, y in enumerate((34, 29.5, 25)):
        v.where((-11, y - 3.0, 10), (11, y + 3.0, 27), lambda x, yy, z, y=y: (abs(np.hypot(x / 1.02, (z - 14)) - (9.6 - i * 0.5)) < 1.0) & (z > 14.5) & (yy > y - 2.8 + abs(x) * 0.12) & (yy < y + 2.3 + abs(x) * 0.12),
                'steeld', lambda x, yy, z, y=y: np.where(yy < y - 1.4 + abs(x) * 0.12, 2.6, -0.4))
    v.ball((0, 31, 23.8), (2.6, 2.6, 1.4), 'gold', 0.6)
    v.ball((0, 31, 24.8), (1.2, 1.2, 1.0), 'iron')                                # the seal of the oath, struck out
    v.to('crinet')
    # crinet: bands over the crest of the neck
    C, T = spline([(0, 37, 18.6), (0, 44, 23), (0, 51, 25.5)], 0.5)
    for i in range(6):
        p = C[int((len(C) - 1) * (0.06 + 0.17 * i))]
        r = 6.9 - 0.42 * i
        d = np.array((0, 0.82, 0.57))
        v.where(p - 9, p + 9, lambda x, y, z: (lambda h, q: (abs(h) < 1.5) & (abs(q - r) < 0.85) & ((z - p[2]) * 0.82 - (y - p[1]) * 0.57 > -1.5))(
            (y - p[1]) * d[1] + (z - p[2]) * d[2], np.hypot(x / 0.78, (z - p[2]) * 0.82 - (y - p[1]) * 0.57)), 'steeld', lambda x, y, z: np.where((y - p[1]) * d[1] + (z - p[2]) * d[2] > 0.5, 2.2, -0.6))
    v.to('hhead')
    # chanfron: the mask, split down one side
    v.where((-6, 38, 26), (6, 56, 44), lambda x, y, z: (lambda a, h: (h > 3.0 - 0.09 * a) & (h < 4.9 - 0.11 * a) & (abs(x) < 4.1 - 0.12 * a) & (a > -3) & (a < 13.5) & ~((x < -0.4 - 0.25 * (a - 5)) & (a > 6.5)))(
        (z - 29) * 0.62 - (y - 50) * 0.78, (y - 50) * 0.62 + (z - 29) * 0.78), 'steel', lambda x, y, z: np.where(abs(x) < 0.8, 2.6, 0.2))
    for s in (1, -1):
        v.ball((3.6 * s, 48.4, 32.4), (1.5, 1.1, 1.4), 'lava')
    v.to('saddle')
    # saddle and girth
    v.where((-10, 33, -12), (10, 45, 7), lambda x, y, z: (((y - 35.5) < 1.6) & (y > 34) & (abs(x) < 7.6) & (z > -10) & (z < 5)) | ((abs(z + 10.5) < 1.2) & (abs(x) < 6.4) & (y > 34) & (y < 43 - x * x * 0.08))
            | ((abs(z - 5.2) < 1.1) & (abs(x) < 4.4) & (y > 34) & (y < 41.5 - x * x * 0.14)), 'leather', lambda x, y, z: 2.0 * (y > 41 - x * x * 0.1))
    v.where((-10, 18, -5), (10, 36, 0), lambda x, y, z: (abs(np.hypot(x, (y - 28) * 0.98) - 9.0) < 0.9) & (abs(z + 2.5) < 1.4), 'leather', 0.4)
    # reins
    for s in (1, -1):
        v.to('rein' + ('L' if s > 0 else 'R'))
        v.tube([(3.2 * s, 41.6, 36), (6.4 * s, 41, 27), (7.0 * s, 42, 17), (5.4 * s, 43, 9.6)], 0.55, 0.55, 'leather', (1, 1))


# ------------------------------------------------------------------------------------------------ the rider
def plates(v, pts, r0, r1, n, mat='steel'):
    """A limb in lames: each band overlaps the next, with a lit lip."""
    v.tube(pts, r0, r1, mat, (0, 0), rings=n, depth=1.9)


def rider(v):
    v.to('seat')
    # skirt of mail and waist
    v.tube([(0, 35.5, -3), (0, 41, -3)], 6.6, 5.0, 'steeld', (-0.8, 0.2), rings=4, depth=1.2, flat=(1.12, 1, 0.9))
    for s in (1, -1):
        v.fin((3 * s, 40, 2.2), (9 * s, 39, -2), (9.6 * s, 29, 2.6), 1.6, 'steel', (-0.4, 1.6))            # tassets
        v.fin((6.5 * s, 40, -3), (6.5 * s, 39, -8), (10 * s, 30, -7), 1.6, 'steeld', (-0.4, 1.6))
    v.where((-9, 39, -11), (9, 43, 6), lambda x, y, z: (abs(np.hypot(x / 1.1, (z + 3) / 0.92) - 5.3) < 0.9) & (abs(y - 41) < 1.1), 'leather', 0.6)
    v.ball((0, 41, 2.3), (1.7, 1.7, 1.1), 'gold', 1.2)
    v.to('chest')
    # cuirass: a keel down the middle, a gold line at the neck, a gash never mended
    cu = lambda x, y, z: (x / (7.6 + 0.10 * (y - 48))) ** 2 + ((y - 49) / 9.2) ** 2 + ((z + 3) / (5.9 + 0.8 * np.clip(1 - abs(x) / 3, 0, 1))) ** 2
    v.where((-11, 41, -12), (11, 58.5, 8), lambda x, y, z: cu(x, y, z) <= 1, 'steel',
            lambda x, y, z: 0.1 + 2.0 * (abs(x) < 0.8) * (z > 0) - 1.8 * (abs(abs(x) - 4.4 + 0.10 * (y - 46)) < 0.55) * (z > -2) - 1.6 * (abs(y - 46.2 + abs(x) * 0.35) < 0.6) * (z > -1))
    v.where((-9, 53, -10), (9, 57, 6), lambda x, y, z: (cu(x, y, z) < 1.16) & (cu(x, y, z) > 0.8) & (abs(y - 55.2 + abs(x) * 0.18) < 0.8), 'gold', 0.4)
    v.where((-3, 43, -1), (6, 54, 6), lambda x, y, z: (cu(x, y, z) > 0.72) & (cu(x, y, z) < 1.1) & (abs(x - 2.6 + (y - 49) * 0.55) < 0.62 + 0.1 * (y - 44) * (y < 47)) & (z > -1), 'iron', -2)
    for p in ((-4.6, 47, 1.6), (5.2, 44.6, 0.9), (-2.4, 44.2, 1.9), (4.9, 52, 0.6)):
        v.ball(p, (1.5, 1.0, 1.0), 'rust', 0.4)
    # gorget and helm
    v.tube([(0, 56, -3), (0, 60, -2.6)], 5.0, 3.9, 'steeld', (-0.4, 1.6), rings=3, depth=1.6)
    v.to('head')
    hc = np.array((0, 65.2, -2.0))
    hm = lambda x, y, z: (x / 4.75) ** 2 + (np.where(y > hc[1], (y - hc[1]) / 6.3, (y - hc[1]) / 7.0)) ** 2 + ((z - hc[2]) / (5.3 + 1.1 * np.clip(1 - abs(x) / 3.2, 0, 1) * (z > hc[2]))) ** 2
    v.where(hc - 9, hc + 9, lambda x, y, z: (hm(x, y, z) <= 1) & (y > 58.6), 'steel', lambda x, y, z: 0.2 + 2.2 * (abs(x) < 0.7) - 1.5 * (abs(y - 61.2) < 0.55) * (z > -2))
    face = lambda x, y, z: (z > hc[2] + 1.2) & (hm(x, y, z) > 0.62)
    v.where(hc - 9, hc + 9, lambda x, y, z: (hm(x, y, z) <= 1.05) & face(x, y, z) & (abs(y - 65.6 - abs(x) * 0.22) < 1.05) & (abs(x) < 4.3) & (abs(x) > 0.55), 'iron', -2)
    for s in (1, -1):                                                             # two embers where the eyes were
        v.ball((1.9 * s, 65.9, 2.6), (1.0, 0.55, 1.1), 'lava')
    for i in range(2):                                                            # breaths, on one side only
        v.where(hc - 9, hc + 9, lambda x, y, z: (hm(x, y, z) <= 1.05) & face(x, y, z) & (abs(y - 60.6 - i * 2.0) < 0.45) & (x > 1.0) & (x < 3.2), 'iron', -2)
    v.where(hc - 9, hc + 9, lambda x, y, z: (hm(x, y, z) < 1.2) & (hm(x, y, z) > 0.8) & (abs(y - 67.9 - abs(x) * 0.15) < 0.55) & (z > -3.5), 'gold', 0.2)
    v.where(hc - 9, hc + 10, lambda x, y, z: (abs(x) < 0.75) & (hm(x * 0, y, z) < 1.32) & (hm(x * 0, y, z) > 0.8) & (y > 67), 'steeld', 2)             # the comb
    v.to('plume')
    for i in range(9):                                                            # what is left of the plume
        a = (i - 4) * 0.5
        k = (0, 5, 2, 7, 3, 8, 1, 6, 4)[i] / 8
        v.tube([(a * 0.3, 71.5, -4.5), (a * 0.9, 74.0 - 2.5 * k, -8 - 2 * k), (a * 1.5, 71.5 - 6 * k, -14 + 2 * k), (a * 2.0, 64 - 12 * k, -19 + 5 * k)], 1.4, 0.35, 'cloth', (-1.2, 1.6))
    # shoulders: the left one whole, in four lames; the right one broken short
    for s, n in ((1, 4), (-1, 3)):
        v.to('pau' + ('L' if s > 0 else 'R'))
        for i in range(n):
            c, r = np.array(((9.0 + 1.0 * i) * s, 55.4 - 2.5 * i, -3.0)), 5.5 - 0.42 * i
            v.where(c - 7, c + 7, lambda x, y, z: (lambda q: (q <= 1) & (q > 0.42))(((x - c[0]) / r) ** 2 + ((y - c[1]) / (r * 0.86)) ** 2 + ((z - c[2]) / (r * 1.05)) ** 2) & (y > c[1] - 1.2 - 0.3 * i) & (x * s > 3.5),
                    'steel' if i % 2 == 0 else 'steeld', lambda x, y, z: np.where(y < c[1] - 0.2 - 0.3 * i, 2.4, -0.3))
        v.ball((9.0 * s, 59.0, -3), (1.4, 1.2, 1.4), 'gold', 1)
    v.to('pauL')
    v.fin((7, 58, -3.8), (13, 56, -3.8), (12.2, 64.6, -5.6), 1.7, 'steel', (-0.5, 2.0))                     # haute-piece of the left shoulder
    # arms
    v.to('upR')
    plates(v, [(-10.6, 52, -3), (-14.2, 47.2, -3.0), (-15.4, 43.5, -0.5)], 3.2, 2.7, 4)
    v.to('foR')
    v.ball((-15.4, 43.5, -0.5), (3.1, 3.1, 3.1), 'steeld', 1)
    v.fin((-16.5, 45.5, -2), (-16.5, 41.5, -2), (-20.6, 43.6, -4.2), 1.4, 'steel', (0, 2))
    plates(v, [(-15.4, 43.5, -0.5), (-15.2, 42.6, 4), (-14.2, 42.6, 8)], 2.9, 2.5, 4)
    v.to('upL')
    plates(v, [(10.6, 52, -3), (14.0, 47, -2.6), (14.6, 43, 0)], 3.2, 2.7, 4)
    v.to('foL')
    v.ball((14.6, 43, 0), (3.1, 3.1, 3.1), 'steeld', 1)
    plates(v, [(14.6, 43, 0), (11, 42.4, 5), (6.4, 42.6, 8.6)], 2.9, 2.4, 4)
    for p, s in (((-13.6, 42.8, 9.4), -1), ((5.4, 43, 9.4), 1)):                    # gauntlets
        v.to('ha' + ('L' if s > 0 else 'R'))
        v.ball(p, (2.7, 2.5, 2.7), 'steeld', 0.6)
        for i in range(4):
            v.tube([(p[0] + 1.6 * s, p[1] + 1.8 - i * 1.25, p[2] + 0.6), (p[0] + 0.4 * s, p[1] + 1.9 - i * 1.25, p[2] + 2.7), (p[0] - 1.6 * s, p[1] + 1.8 - i * 1.25, p[2] + 2.0)], 0.85, 0.6, 'steel', (0, 1.8))
    # legs
    for s in (1, -1):
        k = 'L' if s > 0 else 'R'
        v.to('th' + k)
        plates(v, [(5.4 * s, 38, -2), (9.4 * s, 36.6, 4), (11.2 * s, 33.4, 9)], 4.3, 3.3, 4)
        v.to('sh' + k)
        v.ball((11.3 * s, 33.0, 9.4), (3.3, 3.5, 3.3), 'steel', 1.2)
        v.fin((12.8 * s, 35.4, 8), (12.8 * s, 30.8, 8), (17.0 * s, 33.4, 6), 1.4, 'steeld', (0, 2))
        plates(v, [(11.3 * s, 32, 9), (11.8 * s, 25, 6.8), (11.8 * s, 19, 6.4)], 3.2, 2.4, 3)
        v.tube([(11.3 * s, 31, 12.0), (11.8 * s, 25, 9.8), (11.8 * s, 20, 8.8)], 0.7, 0.5, 'steel', (2.6, 2.0))
        v.tube([(11.8 * s, 17.6, 4.6), (11.8 * s, 17.4, 9), (11.9 * s, 16.8, 14.6)], 2.5, 1.1, 'steeld', (0, 1.6), rings=4, depth=1.2)
        v.where((11.8 * s - 4, 13, 6), (11.8 * s + 4, 25, 11), lambda x, y, z: (abs(z - 8.6) < 0.7) & (((abs(np.hypot(x - 11.8 * s, (y - 18.4)) - 3.4) < 0.55))), 'iron', 2)
    v.to('seat')
    # tabard over the lap
    v.sheet([(-3.4, 40, 2.6), (3.4, 40, 2.6)], [(-3.8, 30.5, 9.8), (3.2, 28.5, 10.2)], 1.0, 'clothd', 0.6, billow=1.6, scallop=0.10, creases=3)


def cape(v):
    v.to('cape')
    v.sheet([(-9.4, 57, -6.6), (0, 58.6, -8.6), (9.4, 57, -6.6)], [(-15, 24, -31), (-5, 20, -38), (5, 21, -38), (15, 26, -30)], 1.3, 'cloth', 0.5, billow=-4.0, creases=7)
    n = v.noise                                                                   # rags: the hem goes in strips, moths did the rest
    c = ID['cloth']
    b = v._box((-20, 14, -46), (20, 46, -14))
    sl, (x, y, z) = b
    t = np.clip((46 - y) / 24, 0, 1)                                               # 0 at the back of the saddle, 1 at the hem
    strip = np.abs(np.sin(x * 0.52 + 0.9 * np.sin(y * 0.16))) < 0.34 * np.clip(t * 1.7 - 0.55, 0, 1)
    gone = (strip | (y < 21 + 13 * n(x, y * 0, z * 0, 2.8)) | (n(x, y, z, 3.0) > 0.86 - 0.16 * t)) & (v.m[sl] == c) & (y < 44) & (z < -21)
    v.m[sl][gone] = 0
    v.to('chest')
    v.where((-10, 54, -10), (10, 60, -4), lambda x, y, z: (abs(y - 57.6 + abs(x) * 0.13) < 1.2) & (abs(z + 7.6 - abs(x) * 0.14) < 1.5) & (abs(x) < 9.4), 'mane', lambda x, y, z: 1.5 * np.sin(x * 2.1))   # a collar of old fur


def shield(v):
    """A long shield on the left arm: the flame that was painted on it has been scratched away, and its edge is notched."""
    v.to('esc')
    o = np.array((17.6, 41.0, 2.0))

    def f(x, y, z):
        a, h = z - o[2], y - o[1]
        w = np.where(h > 2, 8.6 - 0.03 * (h - 2) ** 2, 8.6 * np.sqrt(np.clip(1 - (np.clip(2 - h, 0, None) / 19.5) ** 1.7, 0, 1)))
        broke = np.any([np.hypot(a - p, h - q) < r for p, q, r in ((-8.6, 3.0, 1.5), (8.7, -3.5, 1.2), (4.0, 12.6, 1.3))], 0)      # blows the edge took
        return a, h, w, (abs(a) < w) & (h < 12.5 - 0.02 * a * a) & (h > -18) & ~broke, x - o[0] + 0.045 * a * a + 0.008 * h * h
    lo, hi = o - (5, 20, 11), o + (3, 14, 11)
    v.where(lo, hi, lambda x, y, z: f(x, y, z)[3] & (abs(f(x, y, z)[4]) < 1.1), 'steeld', lambda x, y, z: 0.4 - 1.2 * (abs(f(x, y, z)[0]) < 0.6))
    v.where(lo, hi, lambda x, y, z: f(x, y, z)[3] & (abs(f(x, y, z)[4] - 0.3) < 1.3) & ((abs(f(x, y, z)[0]) > f(x, y, z)[2] - 1.5) | (f(x, y, z)[1] > 11 - 0.02 * f(x, y, z)[0] ** 2)), 'gold', -0.2)

    def flame(x, y, z):
        a, h, w, on, d = f(x, y, z)
        k = np.clip(1 - ((h + 2) / 8.5) ** 2, 0, 1)
        sh = abs(a - 0.9 * np.sin(h * 0.6)) < 3.4 * k * np.clip((9 - h) / 11, 0, 1)
        return on & sh & (d > 0.5) & (d < 2.2) & (abs((a + h * 0.8) % 4.6 - 2.3) > 0.75)                        # claw marks through it
    v.where(lo, hi, flame, 'gold', 1.0)
    for a, h in ((-5.6, -4), (5.6, -4), (5.8, 6), (0, -13)):
        v.ball((o[0] + 1.0 - 0.045 * a * a, o[1] + h, o[2] + a), 0.95, 'steel', 2)


def halberd(v, hand=(-13.9, 42.8, 10.6), d=(-0.24, 0.93, 0.24)):
    """Taller than the rider: a broad blade with a bite taken out of it, a spike, a beak behind."""
    v.to('arma')
    hand, d = np.array(hand, float), np.array(d, float)
    d = d / np.linalg.norm(d)
    e = np.array((0, 0, 1.0)) - d * d[2]                                          # forward, square to the shaft
    e = e / np.linalg.norm(e)
    side = np.cross(d, e)
    at = lambda h, a=0.0, x=0.0: hand + d * h + e * a + np.array((x, 0, 0))
    v.tube([at(-38), at(40)], 1.25, 1.25, 'wood', (-0.4, 0.8))
    v.tube([at(-42), at(-36)], 0.6, 1.9, 'steeld', (1, 0))
    for h in (-34.5, -7, 6, 22, 27.5):
        v.tube([at(h), at(h + 1.5)], 1.9, 1.9, 'gold' if h > 20 else 'leather', (0.8, 0.8))

    def f(x, y, z):
        q = (np.stack([x, y, z], -1) - hand)
        return q @ d, q @ e, q @ side

    def blade(x, y, z):
        h, a, w = f(x, y, z)
        h = h - 31
        body = (a > 0.5) & (np.hypot(h, a + 3.0) < 15.2) & (abs(h) < 3.0 + 0.085 * np.clip(a, 0, 20) ** 2) & (h > -13.5)       # a half moon, its horns long
        bite = np.hypot(h - 4.6, a - 11.0) < 2.3
        return body & ~bite & (abs(w) < np.where(np.hypot(h, a + 3.0) > 12.6, 0.6, 1.15))
    v.where(at(32) - 20, at(32) + 20, blade, 'blade', lambda x, y, z: (lambda h, a, w: np.where(np.hypot(h - 31, a + 3.0) > 12.8, 2.6, -1.4) - 1.6 * (np.hypot(h - 31, a - 4.4) < 1.5))(*f(x, y, z)))
    v.fin(at(29.5, -0.5), at(34.5, -0.5), at(30, -11), 2.0, 'steel', (0, 2.0))
    v.fin(at(38, -1.9), at(38, 1.9), at(54), 1.8, 'blade', (0, 2.4))
    v.ball(at(37.4), 2.3, 'gold', 0.8)
    v.to('strip')
    for i in range(3):                                                            # a strip of the old banner, tied below the blade
        v.tube([at(25, -1), at(22 - i, -5 - i), at(13 - 2 * i, -7.5), at(7 - 3 * i, -11 + i)], 1.1, 0.4, 'cloth', (-0.6, 1.4), flat=(0.7, 1, 1))


def lantern(v):
    """The lantern of the tower, tied to the saddle: long since out."""
    v.to('lantern')
    p = np.array((-11.6, 27.0, -11.0))
    v.tube([(-7.5, 36, -9.5), p + (0, 5.5, 0)], 0.5, 0.5, 'iron', (2.5, 2.5))
    v.where(p - 5, p + 7, lambda x, y, z: (lambda q, h: (abs(h + 3.5) < 0.9) & (q < 3.1) | (abs(h - 3.2) < 0.8) & (q < 3.1) | (h > 3.2) & (h < 5.4) & (q < 3.4 - (h - 3.2) * 1.1))(
        np.maximum(abs(x - p[0]), abs(z - p[2])), y - p[1]), 'gold', -0.6)
    v.where(p - 5, p + 5, lambda x, y, z: (np.maximum(abs(x - p[0]), abs(z - p[2])) < 2.7) & (np.minimum(abs(x - p[0]), abs(z - p[2])) > 1.7) & (abs(y - p[1]) < 3), 'rust', 0.4)
    v.where(p - 5, p + 5, lambda x, y, z: (np.maximum(abs(x - p[0]), abs(z - p[2])) < 1.9) & (abs(y - p[1]) < 3), 'iron', 0.5)


def crumbs(v, least=14):
    """Take away what hangs in the air: bits of rag that touch nothing."""
    left = set(map(tuple, np.argwhere(v.m > 0)))
    near = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c]
    while left:
        todo, lump = [left.pop()], []
        while todo:
            p = todo.pop()
            lump.append(p)
            for d in near:
                q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if q in left:
                    left.discard(q)
                    todo.append(q)
        if len(lump) < 400:
            for p in lump:
                v.m[p] = 0


def pieces(paw=False, wide=6, high=7):
    """Every moving piece on its own grid; at rest all four legs stand."""
    v = Layers(wide, high, 61)
    horse(v, paw)
    tack(v)
    cape(v)
    rider(v)
    lantern(v)
    shield(v)
    halberd(v)
    return v


def knight():
    v = pieces(True).whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    from PIL import Image
    use()
    out, tex, v = sys.argv[1], textures(), knight()
    os.makedirs(out, exist_ok=True)
    im = Image.new('RGB', (2400, 900))
    for i, (yaw, pitch) in enumerate(((0, 4), (42, 8), (-90, 4), (152, 12))):
        im.paste(preview(v, tex, yaw, pitch, 600, 900, zoom=7.2, look=(0, 45, 0 if i else 2), bg=(74, 78, 92)), (600 * i, 0))
    im.save(os.path.join(out, 'cavaleiro.png'))
    print('voxels', int((v.m > 0).sum()))
