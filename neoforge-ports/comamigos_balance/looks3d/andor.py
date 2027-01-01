"""The King Who Was Never Set Down: the fifth guardian. His people carried him dead across the desert, looking for water, and nobody would be the one to lower him.
The bearers died on their feet, and go on walking. He woke of thirst.
Every piece goes on a layer of its own, so that each can move by itself later.
Space: px (16 = one block), front = +z, feet on y = 0.
usage: python andor.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, preview, spline  # noqa: E402

SET = ['', 'linen', 'linend', 'bone', 'boned', 'gold', 'goldd', 'wood', 'woodd', 'cloth', 'clothd', 'rope', 'bronze', 'edge', 'clay', 'iron', 'lava', 'sand', 'skin']
RAMPS = {
    'linen': '#82765c #9a8d70 #b1a485 #c6ba9b #d8cdb1 #e8dfc8',
    'linend': '#3b3427 #4e4534 #625742 #776b52 #8b7e62 #9e9174',
    'bone': '#6a6150 #877c66 #a3977d #bdb195 #d4c9ae #e9e0ca',
    'boned': '#2f2920 #41392c #544a3a #695d4a #7e715b #93866d',
    'gold': '#5c4012 #805b1b #a47826 #c69636 #e0b553 #f4d680',
    'goldd': '#2c1f0b #42300f #5a4216 #72561f #8a6b2b #a3823c',
    'wood': '#33231a #473226 #5c4333 #725541 #886850 #9d7c61',
    'woodd': '#17100c #221812 #2f221a #3d2d22 #4b392b #5b4635',
    'cloth': '#191d3c #232a52 #2f3968 #3d4a7e #4f5e93 #6676a8',
    'clothd': '#0c0e1f #12152c #191d3a #212748 #2a3257 #343e67',
    'rope': '#40331f #574730 #6f5c40 #877252 #9f8966 #b6a07c',
    'bronze': '#2c2117 #413122 #584430 #6f5840 #866d51 #9c8264',
    'edge': '#8d8368 #a89d7f #c2b797 #d8ceb0 #eae2c9 #f8f3e2',
    'clay': '#2b1c11 #3d2919 #523823 #674930 #7d5c3f #947253',
    'iron': '#08080a #0d0e10 #141518 #1c1d21 #26272c #313338',
    'lava': '#1f9a63 #2fb877 #4dd291 #7ce8b0 #b0f6cf #e0fff0',
    'sand': '#8f7a50 #a68f62 #bba576 #cdb88b #ddcaa0 #ebdcb8',
    'skin': '#1f1712 #2e231b #3e3026 #4f3e31 #604d3e #725d4b',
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
        if m in ('wood', 'woodd', 'cloth', 'clothd', 'skin'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        if m in ('linen', 'linend'):
            v = np.tile(smooth(i * 5)[:, :1], (1, 16)) * 0.55 + smooth(i * 7 + 3, 1) * 0.4
        if m == 'rope':
            v = 0.5 * v + 0.5 * (((x + y) % 4) / 3)
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


P = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) or 1)
DECK = 49.0                                                                      # height of the boards
POLE = 25.0                                                                      # how far from the middle the poles run


def side(d):
    a = unit(np.cross(d, (0.13, 0.2, 1) if abs(d[2]) < 0.8 else (0, 1, 0)))
    return a, unit(np.cross(d, a))


def bands(v, pts, r, n, mat='linen', every=1.0, tilt=0.5, seed=0, w=0.95, miss=0.15):
    """Strips of linen wound round a limb, some of them gone."""
    rng = np.random.default_rng(seed + 90)
    C, T = spline(pts, 0.5)
    for i in range(n):
        if rng.random() < miss:
            continue
        j = int((len(C) - 1) * (i + 0.5) / n)
        d = unit(C[min(j + 2, len(C) - 1)] - C[max(j - 2, 0)])
        a, b = side(d)
        q = unit(d + a * tilt * (1 if i % 2 else -1) * rng.uniform(0.5, 1) + b * rng.normal() * 0.2)
        c, R = C[j], (r[0] + (r[1] - r[0]) * T[j]) * every
        v.where(c - R * 1.6 - 2, c + R * 1.6 + 2, lambda x, y, z: (lambda h, k: (abs(h) < w) & (k < (R + 0.75) ** 2) & (k > (R - 1.3) ** 2))((x - c[0]) * q[0] + (y - c[1]) * q[1] + (z - c[2]) * q[2],
                (x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2 - ((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2]) ** 2), mat, 1.4 * rng.random())


def rag(v, rng, p, q, L, mat, wide=0.0, out=(0, 0, 0), lvl=0.0, torn=0.45):
    p, q, out = (np.asarray(a, float) for a in (p, q, out))
    l0, l1 = L * rng.uniform(1 - torn, 1.05), L * rng.uniform(1 - torn, 1.05)
    w = (q - p) * wide
    s0, s1 = rng.normal() * 0.9, rng.normal() * 0.9
    v.sheet([p, p - w * 0.4 + out * 0.6 + (0, -l0 * 0.5, s0), p - w + out + (0, -l0, -s0)], [q, q + w * 0.4 + out * 0.6 + (0, -l1 * 0.5, s1), q + w + out + (0, -l1, -s1)], 1.3, mat, lvl, billow=1.2 * rng.normal(), creases=2, over=True)


# ------------------------------------------------------------------------------------------------ those who carry
SPOTS = [(1, -47), (1, -24), (1, 0), (1, 24), (1, 46), (-1, -47), (-1, -24), (-1, 0), (-1, 24), (-1, 46)]
GONE = 7                                                                         # one fell behind; his arms did not


def bearer(v, i, s, z):
    rng = np.random.default_rng(100 + i)
    x = (POLE + 4.6) * s
    hunch, turn = rng.uniform(-1, 1), rng.uniform(-1.5, 1.5)
    step = 7.0 * math.sin(i * 2.3 + 0.6)
    name = '%s%d' % ('L' if s > 0 else 'R', i % 5)
    hip, chest, neck = P(x, 22, z - 3.5), P(x + 0.6 * s, 34, z + 0.5 + hunch), P(x + 1.6 * s, 41, z + 4.0 + hunch)
    hold = [P(POLE * s, 47.5, z + 9 + hunch), P(POLE * s + 2.2 * s, 46.0, z - 1.5)]
    v.to('car' + name)
    if i != GONE:
        v.tube([hip, (hip + chest) / 2 + (0, 0, -0.6), chest], 3.5, 4.7, 'linend', (-0.6, 0.2), mid=3.1, flat=(1, 1, 0.84))
        v.tube([chest, neck], 4.7, 3.2, 'linend', (0, 0.4))
        for k in range(9):                                                       # the robe, knotted at the waist, in strips
            a = k * 2 * math.pi / 9
            o, o2 = P(math.sin(a), 0, math.cos(a)), P(math.sin(a + 0.8), 0, math.cos(a + 0.8))
            rag(v, rng, hip + o * 3.9 + (0, 2, 0), hip + o2 * 3.9 + (0, 2, 0), rng.uniform(8, 16), 'linend' if k % 3 else 'clothd', wide=0.12, out=o * 2.2, lvl=0.3)
        bands(v, [hip + (0, 2, 0), chest, neck], (3.9, 4.6), 9, seed=i, w=0.9, miss=0.3)
        h = neck + (1.4 * s, 4.6, 3.4)                                           # bowed, and no face under the veil
        v.to('cab' + name)
        v.ball(h, (4.0, 4.6, 4.4), 'linen', 0.1)
        v.tube([neck, h], 3.0, 2.8, 'linend')
        bands(v, [h + (0, -3.6, 1.0), h + (0, 0.5, 0.2), h + (0, 4.0, -1)], (3.6, 3.4), 5, seed=i + 40, tilt=0.35, w=0.9, miss=0.0)
        if i % 2 == 0:
            v.sheet([h + (-4.4, 3.2, 1), h + (-4.6, -3, 3.6), h + (-3.4, -10 - 3 * rng.random(), 4.4)], [h + (4.4, 3.2, 1), h + (4.6, -3, 3.6), h + (3.2, -8 - 4 * rng.random(), 4.6)], 1.2, 'cloth' if i % 4 else 'clothd', 0.5, billow=-2.4, creases=3, over=True)
            v.ball(h + (0, 2.6, -0.6), (4.7, 2.8, 4.7), 'cloth' if i % 4 else 'clothd', 0.5)
        v.tube([h + (-3.9, 1.6, 1.4), h + (0, 2.0, 4.6), h + (3.9, 1.6, 1.4)], 0.8, 0.8, 'goldd' if i % 3 else 'gold', (1, 1))
        v.to('car' + name)
    for k, (e, w) in enumerate(((P(x + 5.6 * s, 37.5, z + 8 + turn), hold[0]), (P(x + 4.6 * s, 39.0, z - 7), hold[1]))):
        sh = neck + (2.6 * s * (1 - 2 * k) * 0.2 + 3.6 * s, -1.5, 1 - 4 * k) if i != GONE else None
        if i != GONE:
            v.tube([sh, e], 2.3, 1.8, 'skin', (0.2, 0.4))
            bands(v, [sh, e], (2.5, 2.1), 4, seed=i * 3 + k)
        v.tube([e if i != GONE else w + (4.0 * s, -5.5, -2 + 4 * k), w + (1.8 * s, -1.0, 0)], 1.8, 1.3, 'skin', (0.3, 0.8))
        for f in range(4):                                                       # fingers that will not open
            q = w + (0, 0, (f - 1.5) * 1.5)
            v.tube([q + (3.2 * s, -1.0, 0), q + (2.0 * s, 3.1, 0), q + (-1.6 * s, 3.0, 0)], 0.85, 0.7, 'skin' if (f + i) % 3 else 'bone', (0.6, 1.4))
        if i == GONE:
            bands(v, [w + (4.0 * s, -5.5, -2 + 4 * k), w + (1.8 * s, -1, 0)], (2.0, 1.7), 2, seed=k)
            v.tube([w + (3.9 * s, -5.0, -2 + 4 * k), w + (4.6 * s, -10 - 5 * k, -3 + 4 * k)], 0.8, 0.35, 'linen', (0.4, 1))
    if i == GONE:
        return
    for k in (1, -1):
        v.to('leg%s%s' % (name, 'a' if k > 0 else 'b'))
        a = hip + (2.6 * k, -1, 0)
        f = P(x + 3.2 * k, 0, z - 3 + step * k)
        kn = (a + f) / 2 + (0.4 * k, 1.5, 3.4)
        v.tube([a, kn], 2.9, 2.2, 'skin', (-0.4, 0.2))
        v.ball(kn, (2.4, 2.4, 2.4), 'bone', 0.4)
        v.tube([kn, f + (0, 2.4, -0.6)], 2.0, 1.4, 'skin', (0, 0.4))
        bands(v, [a, kn, f + (0, 2.4, 0)], (3.0, 1.9), 8, seed=i * 5 + k, miss=0.3)
        v.tube([f + (0, 1.3, -1.4), f + (0, 1.1, 1.6), f + (0.4 * k, 0.8, 4.4)], 1.6, 1.0, 'skin' if i % 3 else 'boned', (0.3, 1.4))


# ------------------------------------------------------------------------------------------------ what they carry
def litter(v):
    rng = np.random.default_rng(7)
    v.to('litter')
    for s in (1, -1):                                                            # the poles: whole cedars, bound in gold at the ends
        v.tube([(POLE * s, 45.6, -66), (POLE * s, 46.0, 0), (POLE * s, 45.2, 66)], 2.7, 2.7, 'wood', (0.2, 0.8))
        for z in (-65, 65):
            v.tube([(POLE * s, 45.3, z - 2.4), (POLE * s, 45.3, z + 2.4)], 3.5, 3.5, 'gold', (0.4, 1))
            v.ball((POLE * s, 45.3, z + math.copysign(3.4, z)), (2.8, 2.8, 2.8), 'goldd', 1)
            for k in range(3):                                                   # a beast's teeth round the mouth
                v.tube([(POLE * s + 2 * (k - 1), 47.4, z + math.copysign(3, z)), (POLE * s + 2.8 * (k - 1), 49, z + math.copysign(7, z))], 0.9, 0.35, 'gold', (1, 2))
        for z in (-36, -12, 12, 35):
            v.where((POLE * s - 6, 40, z - 3), (POLE * s + 6, 52, z + 3), lambda x, y, zz: (abs(np.hypot(x - POLE * s, y - 45.9) - 3.2) < 0.8) & ((abs(zz - z) % 1.6) < 0.9) & (abs(zz - z) < 2.5), 'rope', 1)
    for z in (-36, -12, 12, 35):                                                 # the cross beams
        v.tube([(-POLE, 45.8, z), (POLE, 45.8, z)], 2.2, 2.2, 'woodd', (0.4, 0.4))
    v.tube([(-POLE - 3, 47.0, 47), (POLE + 3, 47.0, 47)], 2.1, 2.1, 'wood', (0.6, 0.9))             # the rail he holds on to
    v.where((-20, 46, -42), (20, 51, 40), lambda x, y, z: (abs(x) < 19.5) & (z > -41) & (z < 39) & (y > DECK - 2.4) & (y < DECK) & ((z % 6.2) > 0.9), 'wood', lambda x, y, z: 1.2 * np.sin(fl(z / 6.2) * 2.4))
    v.where((-22, 44, -44), (22, 53, 42), lambda x, y, z: (((abs(abs(x) - 20) < 1.3) & (z > -43) & (z < 41)) | ((abs(x) < 21) & ((abs(z + 42) < 1.3) | (abs(z - 40) < 1.3)))) & (y > 45.5) & (y < 51.5), 'goldd',
            lambda x, y, z: 1.6 * ((fl((x + z) / 3) % 2) < 1) * (abs(y - 48.5) < 1.6) + 1.4 * (y > 50.3) - 0.4)
    v.to('steps')                                                                # three steps to the seat, and the seat
    for k, (w, d, y0, y1) in enumerate(((16.5, 20, 49, 52), (14, 16.5, 52, 55), (11.5, 13, 55, 58))):
        v.where((-w, y0 - 1, -11 - d), (w, y1 + 1, -11 + d), lambda x, y, z: (abs(x) < w) & (abs(z + 11) < d) & (y > y0) & (y < y1), 'goldd' if k % 2 else 'woodd', lambda x, y, z: 1.8 * (y > y1 - 1) + 0.9 * ((x % 5) < 1) - 0.3)
    v.where((-13, 57, -27), (13, 104, -18), lambda x, y, z: (abs(x) < 12.2 - 0.09 * (y - 58)) & (abs(z + 22.5 + 0.06 * (y - 58)) < 1.8) & (y > 57) & (y < 98 - 0.05 * x * x), 'woodd',
            lambda x, y, z: 1.4 * (abs(x) > 10.0 - 0.09 * (y - 58)) + 0.9 * (abs(np.hypot(x, y - 82) - 7) < 0.9))
    v.to('drape')                                                                # hangings all round the deck, and their fringe of little plates
    for s in (1, -1):
        for i in range(13):
            z = -41 + 6.2 * i
            rag(v, rng, (20.6 * s, 46.5, z), (20.6 * s, 46.5, z + 6.6), rng.uniform(15, 27) * (1 if i % 4 else 0.6), 'cloth' if i % 3 else 'clothd', wide=0.02, out=(-1.5 * s, 0, 0), lvl=0.4, torn=0.25)
            if i % 2:
                v.ball((21.4 * s, 44.6, z + 3), (0.9, 1.8, 1.8), 'gold', 1.4)
    for z, k in ((41, 1), (-43, -1)):
        for i in range(7):
            x = -20 + 5.8 * i
            rag(v, rng, (x, 46.5, z), (x + 6.2, 46.5, z), rng.uniform(18, 30), 'cloth' if i % 2 else 'clothd', wide=0.02, out=(0, 0, -1.5 * k), lvl=0.4, torn=0.3)
        v.where((-9, 24, z - 3), (9, 47, z + 3), lambda x, y, zz: (abs(zz - z + 0.5 * k) < 1.5) & (abs(np.hypot(x, y - 36) - 5.2) < 0.9), 'gold', 0.8)


fl = np.floor


def jar(v, name, p, k, L):
    """Water jars, all empty, hung where he could hear them."""
    v.to(name)
    p = np.asarray(p, float)
    e = p + (0, -L, 0)
    v.tube([p, e], 0.65, 0.65, 'rope', (0.8, 1))
    R = lambda t: k * (1.9 + 2.9 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.72) - 0.6 * t)
    h = 11.5 * k
    v.where(e - (8, h + 2, 8), e + (8, 2, 8), lambda x, y, z: (lambda t, r: (t > 0) & (t < 1) & (r < R(t)) & ((r > R(t) - 1.2) | (t > 0.9)) & ~((x - e[0] > 0.5) & (abs(y - e[1] + 0.55 * h) < 1.7) & (z - e[2] > -2)))((e[1] - y) / h, np.hypot(x - e[0], z - e[2])),
            'clay', lambda x, y, z: 1.5 * ((fl(y) % 5) < 1) - 0.3)
    v.where(e - 4, e + 3, lambda x, y, z: (abs(y - e[1]) < 0.9) & (abs(np.hypot(x - e[0], z - e[2]) - 2.2 * k) < 0.9), 'clay', 1.6)


def jars(v):
    for i, (s, z, k, L) in enumerate(((1, -35, 1.0, 6), (1, 13, 0.85, 9), (-1, -14, 1.0, 7), (-1, 36, 0.9, 5), (1, 56, 0.8, 7), (-1, 57, 0.95, 9), (1, -56, 0.9, 8), (-1, -57, 0.8, 6))):
        jar(v, 'jar%d' % i, ((POLE - 5.4 if abs(z) < 50 else POLE) * s, 44, z), k, L)


def canopy(v):
    rng = np.random.default_rng(19)
    v.to('canopy')
    tops = []
    for x, z, h, lean in ((18, -38, 128, 0), (-18, -38, 124, -2), (18, -9, 122, 2), (-18, -9, 92, -4)):             # one of the four broke
        a, b = P(x, 49, z), P(x + lean, h, z - 1)
        v.tube([a, b], 1.9, 1.5, 'wood', (0.2, 0.9))
        for y in (54, 76, 98):
            if y < h - 4:
                c = a + (b - a) * (y - 49) / (h - 49)
                v.ball(c, (2.7, 1.5, 2.7), 'gold', 1)
        if h > 100:
            v.ball(b + (0, 1, 0), (2.4, 2.4, 2.4), 'gold', 1)
            v.tube([b + (0, 2, 0), b + (0, 9, 0)], 1.4, 0.35, 'gold', (1, 2.4))
        else:
            for k in range(4):
                v.tube([b - (0, 1, 0), b + (rng.normal(), 3 + 3 * rng.random(), rng.normal())], 0.9, 0.35, 'wood', (1, 2.4))
        tops.append(b)
    A, B, C = tops[0], tops[1], tops[2]
    v.sheet([A, (A + B) / 2 + (0, -5, 0), B], [C, (C + P(-10, 104, -12)) / 2 + (0, -7, 0), P(-15, 97, -14)], 1.4, 'cloth', 0.6, billow=-3, creases=6, over=True)
    for i in range(12):                                                          # the back hanging, to the deck and past it
        x = -18 + 3.1 * i
        y = 126 - 0.07 * (x + 18) * -1 - 4.5 * math.sin((x + 18) / 36 * math.pi)
        rag(v, rng, (x, y, -39.4), (x + 3.6, y, -39.4), rng.uniform(44, 92), ('cloth', 'clothd', 'cloth', 'linend')[i % 4], wide=0.10, out=(0, 0, -6 - 4 * rng.random()), lvl=0.4, torn=0.3)
    for i in range(6):
        t = (i + 0.3) / 6
        p = A + (C - A) * t
        rag(v, rng, p, p + (C - A) / 6.4, rng.uniform(10, 24), 'cloth' if i % 2 else 'clothd', wide=0.05, out=(2, 0, 0), lvl=0.5)
    for i in range(5):
        p = C + (P(-15, 97, -14) - C) * (i / 5)
        rag(v, rng, p, p + (-5.6, -3.6, -0.6), rng.uniform(6, 13), 'clothd' if i % 2 else 'cloth', wide=0.02, out=(0, 0, 1.5), lvl=0.6)


# ------------------------------------------------------------------------------------------------ the king
SH = {1: P(17.5, 92, 7), -1: P(-17.5, 93, 7)}
HAND_L, HAND_R = P(17, 50.0, 47), P(-34, 82, 53)


def king(v):
    rng = np.random.default_rng(23)
    v.to('legs')                                                                 # crossed under him since the day they sat him there
    for s in (1, -1):
        pts = [(7 * s, 61, -8), (18 * s, 62.5, 2), (16 * s, 61, 10), (-2 * s, 59.5 + s, 13)]
        v.tube(pts[:2], 5.0, 3.6, 'skin', (-0.2, 0.2))
        v.tube(pts[1:], 3.4, 2.2, 'skin', (0, 0.4))
        v.ball(pts[1], (4.0, 4.0, 4.0), 'bone', 0.3)
        bands(v, pts, (5.0, 2.4), 13, seed=3 + s, miss=0.2)
    v.sheet([(-14, 62, -6), (-12, 63, 8), (-9, 58, 17), (-7, 46, 20)], [(14, 62, -6), (12, 63, 8), (9, 58, 17), (7, 42, 20)], 1.5, 'cloth', 0.6, billow=2.0, creases=5, over=True)
    v.to('hips')
    v.ball((0, 62, -9), (10.5, 6.5, 8.0), 'linend', 0.2)
    bands(v, [(-8, 62, -9), (8, 62, -9)], (7.4, 7.4), 6, seed=8, w=1.3)
    v.to('belly')
    v.tube([(0, 62, -9), (0, 70, -10), (0, 78, -6)], 4.6, 4.4, 'boned', (-0.5, 0.5), mid=3.6)                    # nothing but the spine, wrapped
    bands(v, [(0, 63, -9.5), (0, 71, -10), (0, 78, -7)], (5.0, 5.4), 5, 'linend', seed=9, miss=0.2, w=0.9)
    bands(v, [(0, 64, -9.5), (0, 72, -10), (0, 78, -7)], (5.0, 5.2), 3, seed=11, miss=0.3, w=0.8)
    v.to('chest')
    v.tube([(0, 77, -7), (0, 86, -4.5), (0, 94, 1), (0, 98, 6)], 3.0, 2.6, 'boned', (0, 0.6))
    for i, (y, w, d, z) in enumerate(((79, 9.6, 8.4, 0), (83.6, 12.0, 10.4, 1.4), (88.2, 13.6, 11.6, 3.0), (92.6, 13.8, 11.4, 4.8), (96.2, 11.6, 9.6, 6.4))):
        for s in (1, -1):
            n = 5 if not (s < 0 and i in (1, 2)) else 4
            v.tube([(0.9 * s, y + 2.2, z - d + 0.6), (w * 0.74 * s, y + 1.6, z - d * 0.62), (w * s, y - 0.6, z + 0.8), (w * 0.74 * s, y - 2.6, z + d * 0.76), (1.8 * s, y - 3.0, z + d)][:n], 1.75, 1.2, 'bone', (0.6, -0.2))
    v.tube([(0, 76, 9), (0, 84, 12.4), (0, 93, 15.6)], 1.8, 2.4, 'bone', (0.4, 0.8), flat=(1.3, 1, 1))
    for s in (1, -1):                                                            # what is left of his winding sheet
        v.sheet([(3 * s, 100, 9), (10 * s, 93, 16.5), (13.5 * s, 84, 13), (11 * s, 76, 4)], [(12 * s, 100, 4), (15.5 * s, 92, 8.5), (15 * s, 84, 5), (11.5 * s, 77, -2)], 1.4, 'linen', 0.4, creases=5, over=True)
        v.ball(SH[s], (6.4, 6.2, 6.6), 'linen', 0.2)
        v.tube([(2 * s, 97.5, 8), (9 * s, 98.5, 8.5), SH[s]], 2.2, 2.6, 'bone', (0.2, 0.6))
        bands(v, [SH[s] - (7 * s, -2, 0), SH[s], SH[s] + (4 * s, -4, 0)], (6.8, 6.6), 5, seed=30 + s, miss=0.0, w=1.1)
        for k in range(5):                                                       # plates of gold sewn on the shoulder, like the scales of a fish
            a = (k - 2) * 0.62
            q = SH[s] + P(6.6 * s * math.cos(a), 2.6 - abs(k - 2) * 0.6, 6.8 * math.sin(a))
            v.tube([q + (-2.4 * s, 3.6, 0), q + (0.8 * s, 0, 0), q + (1.6 * s, -5.5, 0)], 2.5, 1.0, 'gold' if (k + s) % 3 else 'goldd', (1.4, 0.2), flat=(0.7, 1, 1))
    v.ball((-3, 86, -1), (7.5, 8.0, 5.0), 'iron', -2)
    v.to('heart')                                                                # the last water, sealed in glass where the heart was: they never told him
    v.ball((-4.2, 86, 5.0), (4.6, 5.8, 4.6), 'lava', rough=0.3)
    v.tube([(-4.2, 91, 5), (-3.6, 95.5, 5)], 1.9, 1.4, 'goldd', (1, 2))
    for k in range(3):
        a = k * 2.1 + 0.4
        v.tube([(-4.2, 92, 5), (-4.2 + 5.4 * math.cos(a), 86, 5 + 5.2 * math.sin(a)), (-4.2, 79.6, 5)], 0.72, 0.72, 'goldd', (1.6, 0.8))
    v.ball((-4.2, 79.6, 5), (1.8, 1.4, 1.8), 'goldd', 1)
    v.to('collar')                                                               # a wide collar of little gold plates, a third of it torn away
    for ring, (r, y) in enumerate(((9.5, 99.5), (13.2, 96.6), (16.6, 92.8))):
        m = 15 + 4 * ring
        for i in range(m):
            a = -1.75 + 3.5 * i / (m - 1)
            if ring == 2 and -0.3 < a < 0.75 or ring == 1 and 0.1 < a < 0.5:
                continue
            q = P(r * math.sin(a), y - 1.6 * math.cos(a), 6.5 + r * 0.72 * math.cos(a))
            v.tube([q + (0, 1.4, 0), q + (0.5 * math.sin(a), -2.0, 0.5 * math.cos(a))], 1.5, 1.15, ('gold', 'cloth', 'gold', 'goldd')[(i + ring) % 4], (1.4, 0.2))


def arms(v):
    for s, el, ha in ((1, P(33, 74, 25), HAND_L), (-1, P(-40, 79, 25), HAND_R)):
        k, rng = 'L' if s > 0 else 'R', np.random.default_rng(60 + s)
        v.to('up' + k)
        sh = SH[s] + (1.5 * s, -2, 1)
        for o in (P(0, 0, 0),):
            v.tube([sh, (sh + el) / 2 + (1.6 * s, 0.6, 0), el], 3.6, 2.6, 'skin', (0, 0.4))
        bands(v, [sh, (sh + el) / 2 + (1.6 * s, 0.6, 0), el], (4.3, 3.1), 11, seed=70 + s, miss=0.18, w=1.1)
        rag(v, rng, el + (-1, 1, -4), el + (1, 1, 1), 22, 'linen', wide=0.1, out=(1.0 * s, 0, -2), lvl=0.4)
        rag(v, rng, (sh + el) / 2 + (0, 1, -2), (sh + el) / 2 + (1, 1, 3), 15, 'linend', wide=0.1, out=(0, 0, -1), lvl=0.4)
        v.to('fo' + k)
        v.ball(el, (3.5, 3.5, 3.5), 'bone', 0.4)
        d = unit(ha - el)
        a, b = side(d)
        for o in (a * 1.3, -a * 1.3):                                            # the two bones of the forearm, seen through the wrapping
            v.tube([el + o, (el + ha) / 2 + o * 1.3 + (0.8 * s, 0.8, 0), ha - d * 3 + o * 0.8], 1.7, 1.4, 'bone', (0, 0.6))
        bands(v, [el, (el + ha) / 2 + (0.8 * s, 0.8, 0), ha - d * 3], (3.4, 2.9), 10, seed=80 + s, miss=0.34, w=1.1)
        for t in (0.72, 0.84):
            c = el + (ha - el) * t
            v.where(c - 7, c + 7, lambda x, y, z: (lambda h, q: (abs(h) < 1.3) & (q < 19) & (q > 7))((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2], (x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2 - ((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2]) ** 2), 'gold', 1.0)
    v.to('haL')                                                                  # hauls himself forward by the rail
    w = HAND_L
    v.ball(w + (0, 2.6, -2.4), (4.4, 2.6, 4.0), 'skin', 0.3)
    for i in range(4):
        q = w + ((i - 1.5) * 2.5, 0, 0)
        v.tube([q + (0, 3.0, -1.2), q + (0, 2.6, 3.4), q + (0, -2.4, 4.0), q + (0, -4.0, 1.2)], 1.35, 0.9, 'bone' if i % 2 else 'skin', (0.4, 1.8))
        v.tube([q + (0, -3.6, 1.6), q + (0, -5.4, -1.0)], 0.8, 0.35, 'goldd', (1, 2))
    v.tube([w + (-4, 2.4, -2.6), w + (-6.4, 0.6, 0.4), w + (-5.4, -2.6, 2)], 1.4, 0.9, 'skin', (0.4, 1.6))
    v.to('haR')
    w, u = HAND_R, SWORD
    v.ball(w + (1.0, 0.4, -2.8), (4.0, 4.4, 3.6), 'skin', 0.3)
    for i in range(4):
        q = w + u * (3.6 - 2.5 * i)
        v.tube([q + (2.6, 0, -2.6), q + (-2.6, 0, -2.4), q + (-3.5, 0, 1.4), q + (-0.4, 0, 3.2), q + (2.2, 0, 2.2)], 1.35, 0.9, 'bone' if i % 2 else 'skin', (0.3, 1.7))


SWORD = unit((0.05, 1, -0.10))                                                   # from the point to the pommel
TIP = HAND_R - SWORD * 78


def sword(v):
    """The blade of his executioner: broad, without a point, as long as a man and a half. The edge is the only thing they kept clean."""
    v.to('sword')
    w, u = HAND_R, SWORD
    v.tube([w - u * 9, w + u * 12], 1.5, 1.5, 'woodd', (0.4, 0.8))
    for i in range(9):
        c = w + u * (-7 + 2.2 * i)
        v.ball(c, (1.95, 0.8, 1.95), 'rope', 1.0 if i % 2 else 0)
    v.ball(w + u * 14.5, (3.2, 3.2, 3.2), 'gold', 1)
    v.ball(w + u * 14.5 + (0, 0, 2.6), (1.4, 1.4, 1.2), 'lava')
    g = w - u * 10.5
    v.tube([g + (-9.5, 2.6, 0), g + (-4, 0, 0), g + (4, 0, 0), g + (9.5, 2.6, 0)], 2.0, 1.9, 'gold', (1.2, 1.2))
    for s in (1, -1):
        v.ball(g + (9.8 * s, 3.0, 0), (2.3, 2.3, 2.3), 'goldd', 1.2)
    a, b = g - u * 1.5, TIP
    L = np.linalg.norm(a - b)
    ax = unit(np.cross(u, (0, 0, 1)))                                            # across the blade
    nn = np.cross(ax, u)

    def blade(x, y, z):
        q = [x - b[0], y - b[1], z - b[2]]
        return [q[0] * e[0] + q[1] * e[1] + q[2] * e[2] for e in (ax, u, nn)]
    wd = lambda t: 5.0 + 1.9 * (1 - t / L) + 0.5 * np.sin(t * 0.31) * (t < L * 0.8)
    inn = lambda X, T, N: (abs(X) < wd(T)) & (T > 0 + 0.10 * abs(X) + 1.5 * (X > 3)) & (T < L) & (abs(N) < 1.55 - 0.9 * (abs(X) / wd(T)) ** 2)
    lo, hi = np.minimum(a, b) - 12, np.maximum(a, b) + 12
    v.where(lo, hi, lambda x, y, z: inn(*blade(x, y, z)), 'bronze', lambda x, y, z: (lambda X, T, N: 0.5 - 1.8 * (abs(X) < 0.9) * (T > L * 0.25) + 0.8 * np.sin(T * 0.21))(*blade(x, y, z)))
    v.where(lo, hi, lambda x, y, z: (lambda X, T, N: inn(X, T, N) & ((abs(X) > wd(T) - 1.7) | (T < 2.4 + 0.10 * abs(X))))(*blade(x, y, z)), 'edge', 0.6)
    for k in range(6):                                                           # the count he kept, cut beside the groove and filled with gold
        T = L * (0.50 + 0.065 * k)
        v.where(lo, hi, lambda x, y, z: (lambda X, t, N: inn(X, t, N) & (abs(t - T) < 0.8) & (abs(X) > 1.5) & (abs(X) < 3.2))(*blade(x, y, z)), 'gold', 1.6)
    for s in (1, -1):                                                            # two notches
        T = L * (0.30 if s > 0 else 0.44)
        v.cut(lo, hi, lambda x, y, z: (lambda X, t, N: (abs(t - T) + 1.1 * (wd(t) - X * s) < 2.2))(*blade(x, y, z)))


FACE = P(0, 109.5, 19)


def head(v):
    """The mask they made of him, calm; and through the broken half of it, what he became."""
    rng = np.random.default_rng(77)
    c = FACE
    v.to('neck')
    v.tube([(0, 96, 7), (0, 101, 11), c + (0, -4, -5)], 3.0, 2.8, 'boned', (0, 0.4))
    bands(v, [(0, 96, 7), (0, 101, 11), c + (0, -4, -5)], (3.9, 3.7), 5, seed=77, miss=0.0, w=1.1)
    v.to('head')
    v.ball(c + (0, 2.2, -2.6), (8.2, 8.8, 8.8), 'bone', 0.1)
    v.tube([c + (0, -1, 1.2), c + (0, -5.5, 3.2)], 6.0, 4.2, 'bone', (0, -0.3), flat=(1, 1, 0.8))
    v.where(c - (9, 9, 12), c + (9, 12, 2), lambda x, y, z: (v.m[v._box(c - (9, 9, 12), c + (9, 12, 2))[0]] > 0) & (fl((y + 0.4 * z) / 2.4) % 2 < 1), 'linen', 0.5)
    X = lambda x: x - c[0]
    # the mask: the right half whole, the left broken along a crooked line
    crack = lambda y: 1.0 + 1.5 * np.sin((y - c[1]) * 0.62) + 0.9 * np.sin((y - c[1]) * 1.7)
    shell = lambda x, y, z, g=0.0: (((X(x) / (8.9 + g)) ** 2 + ((y - c[1] - 0.6) / (11.2 + g)) ** 2 + ((z - c[2] + 1.2) / (8.8 + g)) ** 2) < 1)
    lo, hi = c - (12, 14, 3), c + (12, 14, 12)
    v.where(lo, hi, lambda x, y, z: shell(x, y, z) & ~shell(x, y, z, -1.7) & (z > c[2] - 1.5) & ((X(x) < crack(y)) | (y > c[1] + 7.5 + 0.4 * np.sin(x))), 'gold', lambda x, y, z: 0.7 - 1.0 * (abs(X(x) - crack(y)) < 0.8))
    v.cut(lo + (0, 0, 3), hi, lambda x, y, z: shell(x, y, z, -1.7) & (X(x) < 0) & (z > c[2] + 5.9))
    sl = v._box(lo, hi)[0]
    on = lambda f, mat, l: v.where(lo, hi, lambda x, y, z: (v.m[sl] == ID['gold']) & f(X(x), y - c[1], z - c[2]), mat, l)
    eye = lambda x, y, k=1.0: ((x + 3.9) / (2.7 * k)) ** 2 + ((y - 0.6 + 0.10 * (x + 3.9)) / (1.15 * k)) ** 2 < 1
    on(lambda x, y, z: eye(x, y, 1.45), 'goldd', -1.2)
    on(lambda x, y, z: eye(x, y), 'iron', -2)
    v.ball(c + (-3.7, 0.5, 6.4), (1.3, 0.75, 1.0), 'lava')
    on(lambda x, y, z: (abs(y - 3.4 - 0.05 * (x + 4) ** 2 * -1) < 0.75) & (x < -0.6) & (x > -7.4), 'cloth', 0.6)            # painted brow
    on(lambda x, y, z: (abs(y + 5.0 - 0.04 * x * x) < 0.62) & (x > -3.6), 'goldd', -1.4)                       # a mouth that says nothing
    on(lambda x, y, z: (abs(x + 3.9 - 0.25 * np.sin(y)) < 0.62) & (y < -1.2) & (y > -8.2), 'cloth', 0.2)              # the line of a tear
    v.tube([c + (-0.2, 2.6, 7.2), c + (-0.2, -2.4, 9.3)], 1.0, 1.5, 'gold', (0.8, 1.6))
    # the other half: socket, teeth, the jaw let down too far
    v.ball(c + (4.1, 0.9, 4.6), (3.0, 2.7, 3.2), 'iron', -2)
    v.ball(c + (4.1, 0.9, 7.2), (1.2, 1.2, 1.3), 'lava')
    v.tube([c + (1.6, 4.4, 6.4), c + (4.6, 4.6, 6.0), c + (7.6, 2.4, 3.0)], 1.3, 1.1, 'bone', (1.2, 0.8))
    v.ball(c + (1.4, -2.0, 6.8), (1.1, 1.6, 1.6), 'iron', -2)
    for i in range(5):
        v.tube([c + (1.8 + 1.15 * i, -4.0 + 0.10 * i * i, 6.5 - 0.20 * i * i), c + (1.8 + 1.15 * i, -6.8 + 0.10 * i * i, 6.7 - 0.20 * i * i)], 0.62, 0.45, 'bone', (1.2, 2.2))
    v.to('jaw')
    for s in (1, -1):
        v.tube([c + (6.2 * s, -4.2, -0.6), c + (5.6 * s, -9.2, 2.2), c + (1.0 * s, -11.8, 5.6)], 1.7, 1.6, 'bone' if s > 0 else 'goldd', (0.2, 0.8))
    for i in range(5):
        v.tube([c + (1.4 + 0.95 * i, -10.9 + 0.22 * i, 5.4 - 0.45 * i), c + (1.4 + 0.95 * i, -8.6 + 0.22 * i, 5.6 - 0.45 * i)], 0.6, 0.4, 'bone', (1.2, 2.2))
    v.tube([c + (-0.6, -11.6, 6.0), c + (-0.8, -17, 7.6), c + (-0.4, -23.5, 9.4)], 1.7, 1.0, 'goldd', (1.4, 0.4), rings=7, depth=1.6)     # the false beard of a king
    v.to('veil')                                                                 # cloth from the crown down the nape
    for i in range(9):
        a = math.pi * (0.02 + 0.115 * i)
        o, o2 = P(8.6 * math.cos(a), 7.2, -2.4 - 9.2 * math.sin(a)), P(8.6 * math.cos(a + 0.42), 7.2, -2.4 - 9.2 * math.sin(a + 0.42))
        rag(v, rng, c + o, c + o2, rng.uniform(19, 31), 'cloth' if i % 3 else 'linen', wide=0.1, out=(2.0 * math.cos(a), 0, -3.4 * max(0.2, math.sin(a))), lvl=0.5, torn=0.3)


def crown(v):
    """A sunrise of blades behind the head; some of the rays were taken for bread."""
    c = FACE + (0, 3.0, -3)
    v.to('crown')
    v.where(c - (13, 2, 13), c + (13, 11, 13), lambda x, y, z: (lambda r: (r < 10.2) & (r > 8.2) & (y > c[1] + 3.6) & (y < c[1] + 8.0))(np.hypot(x - c[0], z - c[2])), 'gold', lambda x, y, z: 1.2 * (y > c[1] + 7) + 0.8 * ((fl(np.arctan2(x - c[0], z - c[2]) * 4) % 2) < 1) - 0.3)
    v.ball(c + (0, 6.0, 10.0), (2.4, 2.9, 1.8), 'goldd', 1.2)
    v.ball(c + (0, 6.0, 11.0), (1.5, 2.0, 1.4), 'lava')
    hub = FACE + (0, 2, -9)
    v.to('halo')
    v.where(hub - (23, 23, 3), hub + (23, 23, 3), lambda x, y, z: (lambda r, a: (abs(r - 17.0) < 1.5) & (abs(z - hub[2]) < 1.3) & (abs(a) < 2.35))(np.hypot(x - hub[0], y - hub[1]), np.arctan2(x - hub[0], y - hub[1])), 'goldd', lambda x, y, z: 1.2 * (np.hypot(x - hub[0], y - hub[1]) > 17.5))
    for i in range(15):
        a = -2.25 + 4.5 * i / 14
        if i in (4, 10, 11):
            if i != 10:
                v.tube([hub + (17 * math.sin(a), 17 * math.cos(a), 0), hub + (20 * math.sin(a), 20 * math.cos(a), 0)], 1.6, 0.9, 'goldd', (1, 2))
            continue
        L = (33 if i % 2 == 0 else 26.5) + (4 if i == 7 else 0)
        d, e = P(math.sin(a), math.cos(a), 0), P(math.cos(a), -math.sin(a), 0)
        w = 2.5 if i % 2 == 0 else 1.9
        v.fin(hub + d * 15.5 - e * w, hub + d * 15.5 + e * w, hub + d * L, 2.0, 'gold' if i % 2 == 0 else 'goldd', (0.2, 2.0), over=True)
    for s in (1, -1):
        v.tube([hub + (5 * s, -2, 1), hub + (12 * s, -12, 0)], 1.1, 1.1, 'goldd', (1, 1))
        v.tube([hub + (3 * s, 4, 1), hub + (11 * s, 12.5, 0)], 1.1, 1.1, 'goldd', (1, 1))
    v.tube([hub + (0, 0, 2), hub + (0, -14, -3), (0, 90, -2)], 1.7, 1.7, 'goldd', (1, 0.4))


def offerings(v):
    """Lamps nobody lit, bowls, the staffs of those who led the way; sand in every corner."""
    v.to('gifts')
    for x, z, r in ((14, 29, 2.8), (-13.5, 30, 3.2), (-15, 13, 2.4), (15.5, 15, 2.2)):
        v.where((x - 5, 49, z - 5), (x + 5, 55, z + 5), lambda X, y, Z: (np.hypot(X - x, Z - z) < r * (0.55 + 0.45 * (y - 49) / 3.4)) & (y > 49) & (y < 52.6) & ((np.hypot(X - x, Z - z) > r * 0.6) | (y < 50.4)), 'clay' if x > 0 else 'goldd', 0.8)
    for x, z, w in ((-8, 34, 7), (9, 22, 6), (-17, -30, 5), (16, -33, 6), (2, 36, 5)):
        v.ball((x, 49.4, z), (w, 1.9, w * 0.8), 'sand', 0.8, rough=0.8, over=False)
    for k, (x, z) in enumerate(((5, 30), (-4, 27))):                               # a skull at his feet; then another
        v.ball((x, 52, z), (2.9, 2.9, 3.2), 'bone', 0.3)
        for s in (1, -1):
            v.ball((x + 1.2 * s, 52.2, z + 2.6), (0.85, 0.95, 1.1), 'iron', -2)
    for s, z in ((1, 36), (-1, 37)):
        v.tube([(18.4 * s, 49, z), (18.8 * s, 66, z + 1)], 1.1, 0.9, 'woodd', (0.5, 1))
        q = P(18.8 * s, 69.5, z + 1)
        v.where(q - 5, q + 5, lambda x, y, zz: (lambda X, Y, Z: (np.maximum(X, Z) < 2.9) & (Y < 3.4) & ((np.maximum(X, Z) > 1.8) & ((np.minimum(X, Z) > 1.7) | (Y > 2.4)) | (Y > 2.7)))(abs(x - q[0]), abs(y - q[1]), abs(zz - q[2])), 'goldd', 1)
        v.ball(q, (1.5, 2.0, 1.5), 'lava')
        v.tube([q + (0, 3, 0), q + (0, 6.5, 0)], 1.3, 0.35, 'gold', (1, 2))


def pieces(wide=12, high=11):
    v = Layers(wide, high, 53)
    litter(v)
    jars(v)
    for i, (s, z) in enumerate(SPOTS):
        bearer(v, i, s, z)
    canopy(v)
    offerings(v)
    king(v)
    arms(v)
    crown(v)
    head(v)
    sword(v)
    return v


def carried():
    v = pieces().whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    from PIL import Image
    use()
    out, tex, v = sys.argv[1], textures(), carried()
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 4:
        yaw, pitch, zoom = map(float, sys.argv[2:5])
        look = tuple(map(float, sys.argv[5].split(','))) if len(sys.argv) > 5 else (0, 74, 0)
        preview(v, tex, yaw, pitch, 1100, 1100, zoom=zoom, look=look, bg=(74, 78, 92)).save(os.path.join(out, 'andor_1.png'))
    else:
        im = Image.new('RGB', (900 * 2, 900 * 2))
        for i, (yaw, pitch) in enumerate(((0, 4), (38, 8), (90, 4), (205, 12))):
            im.paste(preview(v, tex, yaw, pitch, 900, 900, zoom=5.0, look=(0, 70, 0), bg=(74, 78, 92)), (900 * (i % 2), 900 * (i // 2)))
        im.save(os.path.join(out, 'andor.png'))
    print('voxels', int((v.m > 0).sum()))
