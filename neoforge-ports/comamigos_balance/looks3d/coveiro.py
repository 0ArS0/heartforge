"""The Gravedigger: the last one. It was his trade to lay the others down, and he would not: he kept them, one by one, and what was theirs he carries on his back.
Coins on his eyes, earth in his chest, and a candle for each of them. The seventh has nobody's name.
Every piece goes on a layer of its own, so that each can move by itself later.
Space: px (16 = one block), front = +z, feet on y = 0.
usage: python coveiro.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from andor import P, bands, rag, unit  # noqa: E402
from atlante import show  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, Noise, spline  # noqa: E402

FLAMES = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7']                              # the knight's, the ringer's, the winter's, the straw's, the king's, the star's; and the last
SET = ['', 'robe', 'robed', 'linen', 'linend', 'bone', 'boned', 'gold', 'goldd', 'soil', 'soild', 'iron', 'edge', 'wood', 'woodd', 'rope', 'skin', 'wax', 'bronze', 'rock', 'straw', 'red'] + FLAMES
RAMPS = {
    'robe': '#14141b #1c1d26 #262732 #313340 #3e404f #4d5062',
    'robed': '#07070a #0c0c11 #121219 #191a22 #21222c #2b2c38',
    'linen': '#6b6353 #837a68 #9a907c #b0a691 #c5bba6 #dad1be',
    'linend': '#2f2b23 #403b31 #524c40 #655e50 #797161 #8e8573',
    'bone': '#857b67 #a0957f #b9ae97 #cec4ad #e0d7c3 #f1eadb',
    'boned': '#332c23 #463d31 #5a4f41 #706352 #867866 #9d8f7b',
    'gold': '#5c4012 #805b1b #a47826 #c69636 #e0b553 #f4d680',
    'goldd': '#2c1f0b #42300f #5a4216 #72561f #8a6b2b #a3823c',
    'soil': '#1d140d #2a1e14 #38291c #473525 #57432f #69523b',
    'soild': '#0d0906 #150f0a #1e1610 #281d15 #33261b #3f3023',
    'iron': '#0c0d10 #15171b #1f2227 #2b2e35 #383c44 #484d57',
    'edge': '#6f737c #8a8f99 #a5aab4 #bfc4cd #d8dce3 #eff2f6',
    'wood': '#2f2319 #413226 #554233 #6a5442 #806752 #977d66',
    'woodd': '#15100b #1f1811 #2c2219 #3a2d22 #493a2d #5a493a',
    'rope': '#40331f #574730 #6f5c40 #877252 #9f8966 #b6a07c',
    'skin': '#1b1a1a #292726 #383533 #494541 #5b5651 #6f6962',
    'wax': '#8b8370 #a59c87 #bdb49e #d2cab5 #e5decb #f5f0e2',
    'bronze': '#16302b #20443c #2c594f #3b7063 #508878 #6ea392',
    'rock': '#0b0c12 #12141c #1a1d28 #232735 #2e3344 #3c4257',
    'straw': '#5c4517 #7d5f22 #9f7c30 #bd9742 #d6b35c #ebcd80',
    'red': '#2c0d0c #421512 #5a1f1a #722b23 #8a3a2f #a34d3f',
    'f1': '#d8501a #ee6c22 #ff8a34 #ffab55 #ffcc84 #ffe9bd',
    'f2': '#1f9a8a #2fb8a6 #4dd2c0 #7ce8da #b0f6ec #e0fffb',
    'f3': '#6fa8d8 #8fc2ea #b0d9f6 #cdeafc #e6f6ff #ffffff',
    'f4': '#c98a10 #e0a51e #f2c038 #fbd765 #ffea9a #fff7d2',
    'f5': '#1f9a4a #2fb860 #4dd27c #7ce8a0 #b0f6c6 #e0ffea',
    'f6': '#3a72e0 #5590f4 #7aaeff #a2caff #cae2ff #f0f7ff',
    'f7': '#b9b6ae #cfccc4 #e2dfd8 #f0eee8 #faf9f5 #ffffff',
}


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update(ID[m] for m in FLAMES)


def textures():
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        v = 0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2)
        if m in ('wood', 'woodd', 'robe', 'robed', 'red', 'straw'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


N3 = Noise(97)
SH = {1: P(21, 132, 2), -1: P(-22, 130, 4)}
EL = {1: P(36, 106, 5), -1: P(-43, 110, 12)}
HA = {1: P(33, 86, 32), -1: P(-44, 103, 41)}
HEAD = P(0, 146, 17)
PACK = P(0, 122, -19)                                                            # the earth he carries, where what was theirs is planted


def flame(v, p, k, mat, h=1.0):
    p = np.asarray(p, float)
    v.tube([p, p + (0.5 * k, 2.2 * k * h, 0), p + (-0.3 * k, 5.2 * k * h, 0.2 * k)], 1.3 * k, 0.35 * k, mat, mid=1.5 * k)


# ------------------------------------------------------------------------------------------------ himself
def robe(v):
    """Made of what he should have wrapped the dead in: black outside, linen within, and it drags."""
    rng = np.random.default_rng(2)
    v.to('hips')
    v.tube([P(0, 58, -5), P(0, 78, -5), P(0, 92, -3)], 15, 12.5, 'robed', (-0.5, 0), flat=(1.08, 1, 0.86))
    for s in (1, -1):                                                            # under it, legs like stakes
        k = 'L' if s > 0 else 'R'
        z = 9 * s
        v.to('th' + k)
        v.tube([P(7 * s, 66, -4), P(9 * s, 36, 3 + z * 0.7)], 6.0, 4.4, 'skin', (-0.6, 0))
        v.to('sh' + k)
        v.tube([P(9 * s, 36, 3 + z * 0.7), P(9.5 * s, 5, -4 + z)], 4.2, 3.0, 'skin', (-0.4, 0.4))
        bands(v, [P(9 * s, 36, 3 + z * 0.7), P(9.5 * s, 5, -4 + z)], (4.4, 3.2), 9, 'linend', seed=4 + s, miss=0.25, w=1.0)
        v.to('ft' + k)
        f = P(9.5 * s, 0, -4 + z)
        v.tube([f + (0, 3.0, -3), f + (0, 2.6, 4), f + (1.0 * s, 1.6, 11)], 3.4, 2.0, 'boned', (0, 1))
        for i in range(4):
            v.tube([f + ((i - 1.5) * 2.0, 2.0, 8), f + ((i - 1.5) * 2.9 + s, 0.8, 15)], 1.2, 0.6, 'bone', (0.4, 1.4))
    n = 22
    v.to('skirt')
    for ring, (y, r0, L, mats, out) in enumerate(((88, 12.0, 74, ('linend', 'linen', 'linend'), 9), (93, 13.4, 93, ('robed', 'robe', 'robe'), 17))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            b = a + 2 * math.pi / n * 1.25
            if ring and abs((a + math.pi) % (2 * math.pi) - math.pi) < 0.36:       # open in front
                continue
            o, o2 = P(math.sin(a) * 1.08, 0, math.cos(a) * 0.9), P(math.sin(b) * 1.08, 0, math.cos(b) * 0.9)
            back = max(0.0, -math.cos(a))
            rag(v, rng, P(0, y, -4) + o * r0, P(0, y, -4) + o2 * r0, (L + 6 * back) * rng.uniform(0.86, 1.04), mats[i % 3], wide=0.20, out=o * out + P(0, 0, -17 * back), lvl=0.5 * rng.random(), torn=0.16)
    v.to('hips')                                                                 # a belt of rope: the same that lowers coffins
    for k in range(4):
        c = P(0, 89 + 2.3 * k, -4)
        v.where(c - 20, c + 20, lambda x, y, z: (np.hypot((np.hypot(x / 1.10, (z + 4) / 0.90) - 14.3), y - c[1] - 0.6 * np.sin(x * 0.3 + k)) < 1.3), 'rope', lambda x, y, z: 1.1 * ((np.floor((x + y * 1.6 + z) / 1.7) % 2) < 1))


def chest(v):
    """A coffin with its lid off. There is only earth in it, and something the earth did not put out."""
    v.to('belly')
    v.tube([P(0, 90, -4), P(0, 101, -4), P(0, 110, -2)], 12.5, 14.5, 'robed', (-0.2, 0.3), flat=(1.12, 1, 0.84))
    v.to('chest')
    v.tube([P(0, 106, -3), P(0, 120, -1), P(0, 132, 1)], 15.0, 17.5, 'robed', (-0.3, 0.3), flat=(1.2, 1, 0.86))
    f = lambda y: np.where(y > 122, 9.6 - 0.28 * (y - 122), 9.6 - 0.16 * (122 - y))                            # the shape of a coffin, from above
    v.where((-14, 95, 4), (14, 137, 20), lambda x, y, z: (abs(x) < f(y) + 1.8) & (y > 97) & (y < 135.5) & (z > 6) & (z < 16.5), 'woodd', lambda x, y, z: 0.9 * (z > 15.2) - 0.2)
    v.cut((-14, 95, 9), (14, 137, 22), lambda x, y, z: (abs(x) < f(y) - 0.4) & (y > 99.2) & (y < 133.4))
    v.where((-12, 97, 5), (12, 136, 15), lambda x, y, z: (abs(x) < f(y)) & (y > 98.5) & (y < 134) & (z < 9.5 + 2.6 * N3(x, y, z, 5.0) + 2.5 * (y < 106)), 'soil', lambda x, y, z: 1.8 * (N3(x, y, z, 3.0) - 0.5))
    for s in (1, -1):
        for y in (104, 117, 130):                                                # nails
            v.ball((float(f(np.array(y * 1.0)) + 0.9) * s, y, 16.8), (1.1, 1.1, 0.9), 'iron', 1.4)
    v.to('heart')
    v.ball((0.5, 120.5, 12.0), (3.9, 4.8, 3.0), 'f7', rough=0.3)
    v.to('chest')
    rng = np.random.default_rng(41)
    for i in range(8):                                                           # roots hold on to it
        a = i * 0.79 + 0.3
        o = P(math.cos(a), math.sin(a), 0)
        v.tube([P(0.5, 120.5, 13.4) + o * 3.2, P(0.5, 120, 14.2) + o * (6 + 2 * rng.random()), P(0, 118, 11.5) + o * (9 + 4 * rng.random()) * P(0.72, 1.15, 1)], 0.95, 0.5, 'boned', (0.9, 0.2))
    rng = np.random.default_rng(5)
    for s in (1, -1):                                                            # mantle over the shoulders, in three falls
        for ring, (r, y, L, mat) in enumerate(((13, 137, 33, 'robe'), (11, 139, 21, 'robed'), (9, 141, 13, 'linend'))):
            for i in range(7):
                a = -0.35 + i * 0.52
                o, o2 = (P(math.cos(q) * s * 1.55, 0, -math.sin(q) * 1.0 + 0.35) for q in (a, a + 0.60))
                rag(v, rng, P(3 * s, y, 0) + o * r, P(3 * s, y, 0) + o2 * r, L * rng.uniform(0.85, 1.1), mat if (i + ring) % 4 else 'robe', wide=0.16, out=o * 4.5, lvl=0.5, torn=0.3)
        v.tube([P(4 * s, 139, 3), P(13 * s, 140.5, 1), P(24 * s, 134, 1)], 5.6, 6.8, 'robe', (0.3, 0.6))
    v.tube([P(-15, 138, 13), P(0, 133.5, 17.5), P(15, 139, 12)], 1.7, 1.7, 'rope', (0.4, 1), rings=14, depth=1.3)


def head(v):
    v.to('neck')
    v.tube([P(0, 132, 4), HEAD + (0, -6, -5)], 6.0, 5.0, 'skin', (-0.6, 0))
    bands(v, [P(0, 132, 4), HEAD + (0, -6, -5)], (6.2, 5.4), 5, 'linend', seed=3, miss=0, w=1.1)
    c = HEAD
    v.to('head')
    v.ball(c + (0, 1, -1.5), (7.6, 9.6, 7.8), 'bone', 0.1)                       # a face worn smooth: nothing on it but two coins
    v.tube([c + (0, -3, 0.8), c + (0, -9.5, 2.0)], 5.8, 3.0, 'bone', (0, 0.3), flat=(1, 1, 0.85))
    sl = lambda lo, hi: v._box(lo, hi)[0]
    lo, hi = c - (10, 14, 2), c + (10, 12, 10)
    X = lambda x: x - c[0]
    v.where(lo, hi, lambda x, y, z: (v.m[sl(lo, hi)] > 0) & (abs(X(x) - 0.9 * np.sin(y * 0.6) - 2.2) < 0.6) & (y > c[1] + 3.5), 'boned', -1)                    # one crack
    for s in (1, -1):
        v.ball(c + (3.4 * s, 1.0, 5.2), (3.3, 3.3, 1.7), 'boned', -1)
        q = c + (3.4 * s, 1.0, 6.3)
        v.where(q - 4, q + 4, lambda x, y, z: (lambda r: (r < 2.75) & (abs(z - q[2]) < 1.0))(np.hypot(x - q[0], y - q[1])), 'gold', lambda x, y, z: (lambda r: 1.4 * (r > 1.9) - 0.4 + 1.5 * (abs(x - q[0]) < 0.6) * (abs(y - q[1]) < 1.3))(np.hypot(x - q[0], y - q[1])))
        v.tube([q + (0, -2.6, 0.2), q + (0.3 * s, -7, -0.3), q + (0.2 * s, -11, -1.5)], 0.7, 0.45, 'soil', (0, 0.6))                                     # he weeps earth
    v.tube([c + (0, 0.6, 6.6), c + (0, -2.6, 7.6)], 0.9, 1.3, 'bone', (0.6, 1.2))
    v.where(lo, hi, lambda x, y, z: (v.m[sl(lo, hi)] == ID['bone']) & (abs(y - c[1] + 6.6) < 0.7) & (abs(X(x)) < 3.4), 'iron', -2)
    for i in range(4):                                                           # the mouth sewn shut
        v.tube([c + (-2.5 + 1.7 * i, -5.3, 6.5), c + (-2.2 + 1.7 * i, -7.9, 6.3)], 0.55, 0.55, 'rope', (1, 1))
    v.to('hood')                                                                 # the hood: a deep pointed arch round the mask, falling behind
    e = lambda x, y, z, g: (np.maximum(abs(X(x)) - 0.3, 0) / (11.6 - g)) ** 2 + (np.where(y > c[1], (y - c[1] + 0.22 * np.maximum(6 - abs(X(x)), 0) * -1) / (16.5 - g), (y - c[1]) / (17.0 - g))) ** 2 + ((z - c[2] + 4.5) / (13.5 - g)) ** 2
    lo, hi = c - (15, 19, 20), c + (15, 21, 12)
    v.where(lo, hi, lambda x, y, z: (e(x, y, z, 0) < 1) & ~((e(x, y, z, 2.6) < 1) & (z > c[2] - 9)) & ((z < c[2] + 5.0 - 0.16 * abs(y - c[1] - 3)) | False) & ((y > c[1] - 11) | (z < c[2] - 2)), 'robe',
            lambda x, y, z: 0.9 * np.sin(X(x) * 0.9 + y * 0.12) + 1.0 * (z > c[2] + 3.0))
    v.tube([c + (0, 14, 2), c + (0, 19, -4), c + (0, 17, -12), c + (0, 9, -18)], 3.2, 1.6, 'robe', (0.8, 0.2))
    for s in (1, -1):                                                            # its hem in linen
        v.tube([c + (0, 15.5, 5.5), c + (7.0 * s, 10, 5.0), c + (10.8 * s, 0, 4.6), c + (8.5 * s, -10, 4.0), c + (4.0 * s, -15, 3.6)], 1.25, 1.1, 'linen', (0.9, 0.2))


def arms(v):
    for s in (1, -1):
        k, rng = 'L' if s > 0 else 'R', np.random.default_rng(70 + s)
        v.to('up' + k)
        v.tube([SH[s], (SH[s] + EL[s]) / 2 + (2 * s, 0, -1), EL[s]], 7.0, 4.6, 'robe', (0, 0.5))
        for i in range(6):
            a = i * 1.05
            o = P(math.cos(a), 0, math.sin(a))
            p = EL[s] + o * 4.2 + (0, 3, 0)
            rag(v, rng, p, EL[s] + P(math.cos(a + 1.1), 0, math.sin(a + 1.1)) * 4.2 + (0, 3, 0), rng.uniform(14, 30), 'robe' if i % 3 else 'linend', wide=0.1, out=o * 2, lvl=0.5, torn=0.3)
        v.to('fo' + k)
        d = HA[s] - EL[s]
        v.tube([EL[s], EL[s] + d * 0.5 + (0, 1.5, 0), HA[s] - unit(d) * 3], 4.0, 2.7, 'skin', (0, 0.5))
        bands(v, [EL[s], EL[s] + d * 0.5 + (0, 1.5, 0), HA[s] - unit(d) * 3], (4.4, 3.3), 12, 'linen', seed=20 + s, miss=0.15, w=1.1)
        rag(v, rng, EL[s] + d * 0.6 + (-1, -2, 0), EL[s] + d * 0.85 + (1, -2, 0), 15, 'linen', wide=0.1, out=(0, 0, 0), lvl=0.4)
    # the little arms, crossed over the coffin: the ones he prays with, and they hold the seventh candle
    for s in (1, -1):
        k = 'l' if s > 0 else 'r'
        v.to('reza' + k)
        a, b, c = P(13 * s, 119, 12), P(17 * s, 106, 21), P(2.6 * s, 109.5, 25.5)
        v.tube([a, b], 3.0, 2.4, 'skin', (0, 0.3))
        v.tube([b, c], 2.3, 1.7, 'skin', (0.2, 0.7))
        bands(v, [a, b, c], (3.4, 2.1), 12, 'linend', seed=50 + s, miss=0.2, w=0.95)
        for i in range(4):
            v.tube([c + (0.6 * s, -1.6 + 1.3 * i, 0), c + (-1.2 * s, -1.4 + 1.3 * i, 2.8), c + (-2.9 * s, -1.2 + 1.3 * i, 1.6)], 0.85, 0.6, 'bone', (0.3, 1.4))
    v.to('vela')
    v.tube([P(0, 104, 26), P(0, 115.5, 26)], 2.0, 1.7, 'wax', (0, 0.9))
    for x, y in ((1.5, 111), (-1.4, 108.5), (0.4, 106.5)):
        v.ball((x, y, 27.2), (0.9, 2.0, 0.9), 'wax', 1)
    flame(v, (0, 116.5, 26), 1.25, 'f7')


AX = unit(P(-0.11, 1, -0.15))                                                     # the shaft of the spade, from the ground up


def spade(v):
    """It opened every grave of the old world. He sharpened it since; he had time."""
    v.to('spade')
    h = HA[-1]
    lo_, hi_ = h - AX * 98, h + AX * 46
    v.tube([lo_ + AX * 4, hi_], 2.0, 1.9, 'wood', (0.1, 0.8))
    for t in (-82, -58, -24, 14, 30):
        c = h + AX * t
        v.ball(c, (2.8, 1.7, 2.8), 'iron', 0.8)
    for i in range(9):
        v.ball(h + AX * (-10 + 2.4 * i), (2.5, 1.0, 2.5), 'rope', 1.0 if i % 2 else 0)
    v.tube([lo_ + P(-7, 2, 0), lo_ + P(7, 2, 0)], 2.0, 2.0, 'woodd', (0.6, 0.6))
    for s in (1, -1):
        v.tube([lo_ + AX * 11, lo_ + P(6.8 * s, 2.4, 0)], 1.5, 1.5, 'iron', (0.6, 0.8))
    b = hi_
    ax, nn = P(1, -AX[0], 0), None
    ax = unit(ax)
    nn = np.cross(ax, AX)
    L = 47.0
    q = lambda x, y, z: [(x - b[0]) * e[0] + (y - b[1]) * e[1] + (z - b[2]) * e[2] for e in (ax, AX, nn)]
    wd = lambda t: np.where(t < 30, 14.0 + 1.0 * np.sin(t * 0.10), 15.0 * np.sqrt(np.clip(1 - ((t - 30) / 17.5) ** 2, 0, 1)))                          # shoulders square, point round and keen
    lo, hi = b - 34, b + 56
    inn = lambda X, T, Z: (T > 0) & (T < L) & (abs(X) < wd(T)) & (abs(Z - 0.018 * X * X * 0.9 + 2.0) < 1.7 - 0.9 * (abs(X) / np.maximum(wd(T), 1)) ** 4)
    v.where(lo, hi, lambda x, y, z: inn(*q(x, y, z)), 'iron', lambda x, y, z: (lambda X, T, Z: 1.6 * (N3(x, y, z, 8.0) - 0.5) + 1.3 * (abs(X) < 1.6) * (T < 34))(*q(x, y, z)))
    v.where(lo, hi, lambda x, y, z: (lambda X, T, Z: inn(X, T, Z) & ((abs(X) > wd(T) - 2.3) & (T > 5) | (T > L - 4)))(*q(x, y, z)), 'edge', 0.3)
    for s in (1, -1):                                                            # where the foot goes
        v.where(lo, hi, lambda x, y, z: (lambda X, T, Z: (abs(T - 0.5) < 1.9) & (X * s > 2) & (X * s < 15.5) & (abs(Z - 0.016 * X * X + 1.5) < 2.5))(*q(x, y, z)), 'iron', 1.4)
    v.tube([b - AX * 6, b + AX * 20], 3.3, 1.2, 'iron', (1.0, 1.4))
    for i, m in enumerate(FLAMES[:6]):                                           # six marks, one for each he did not bury
        T, X0 = 11 + 8.5 * (i // 2), (6.5 if i % 2 else -6.5)
        v.where(lo, hi, lambda x, y, z: (lambda X, t, Z: inn(X, t, Z) & (((abs(X - X0) < 0.55) & (abs(t - T) < 3.1)) | ((abs(X - X0) < 1.9) & (abs(t - T - 1.4) < 0.55))))(*q(x, y, z)), m)
    v.to('haR')
    for i in range(4):
        c = h + AX * (4.4 - 2.9 * i)
        v.tube([c + (3.6, 0, -2.6), c + (-3.0, 0, -3.2), c + (-4.0, 0, 1.8), c + (-0.4, 0, 3.9), c + (2.8, 0, 2.6)], 1.55, 1.05, 'bone' if i % 2 else 'skin', (0.3, 1.5))
    v.ball(h + (2.4, 0.5, -3.4), (3.8, 5.2, 3.4), 'skin', 0.3)


def coffin(v):
    """In the left hand, by its ropes, a coffin open and the size of a man. It is not for him."""
    v.to('haL')
    h = HA[1]
    v.ball(h + (0, 2.0, -1), (4.2, 3.4, 4.4), 'skin', 0.3)
    for i in range(4):
        c = h + ((i - 1.5) * 2.5, 0, 0)
        v.tube([c + (0, 2.8, 1.5), c + (0, 1.4, 4.4), c + (0, -2.4, 3.8), c + (0, -3.0, 0.2)], 1.5, 1.0, 'bone' if i % 2 else 'skin', (0.3, 1.6))
    v.to('corda')
    top = h + (0, -1.5, 1.5)
    c = P(36, 42, 34)
    for dx, dz in ((-6, -2), (6, -2), (-5, 4), (5, 4)):
        v.tube([top, c + (dx, 24, dz)], 0.95, 0.95, 'rope', (0.6, 0.9), rings=16, depth=0.8)
    v.tube([top, top + (3, -8, 4), top + (1.5, -20, 6)], 0.95, 0.7, 'rope', (0.8, 0.9))
    v.to('caixao')
    f = lambda t: np.where(t > 11, 10.2 - 0.34 * (t - 11), 10.2 - 0.13 * (11 - t))
    lo, hi = c - (14, 30, 12), c + (14, 30, 12)
    t = lambda y: y - c[1]
    v.where(lo, hi, lambda x, y, z: (abs(x - c[0]) < f(t(y))) & (abs(t(y)) < 25) & (abs(z - c[2]) < 6.5), 'wood', lambda x, y, z: 0.9 * ((np.floor((x - c[0]) / 3.4) % 2) < 1) - 0.4)
    v.cut(c - (14, 30, 4), c + (14, 30, 14), lambda x, y, z: (abs(x - c[0]) < f(t(y)) - 1.9) & (abs(t(y)) < 22.8))
    v.where(c - (12, 24, 6), c + (12, 24, 2), lambda x, y, z: (abs(x - c[0]) < f(t(y)) - 1.9) & (abs(t(y)) < 22.8) & (z < c[2] - 2.4 + 1.6 * N3(x, y, z, 5.0)), 'linen', lambda x, y, z: 1.4 * (N3(x, y, z, 4.0) - 0.5) - 0.6)
    for y in (-17, 0, 17):
        v.where(lo, hi, lambda x, yy, z: (abs(x - c[0]) < f(t(yy)) + 0.8) & (abs(t(yy) - y) < 1.5) & (abs(z - c[2]) < 7.2) & ~((abs(x - c[0]) < f(t(yy)) - 1.8) & (z > c[2] - 4)), 'iron', 0.9)


def load(v):
    """On his back the earth of every grave he did not fill; and in it, standing like stones in a churchyard, what was theirs."""
    v.to('terra')
    rng = np.random.default_rng(8)
    v.ball(PACK, (18, 16, 11), 'soil', 0.2)
    for i in range(46):                                                          # clods
        d = unit(rng.normal(size=3) * P(1.2, 1, 0.8))
        q = PACK + d * P(18, 15, 10) + (0, 2, 0)
        k = rng.uniform(3.0, 6.5)
        v.ball(q, (k, k * 0.8, k), 'soil' if i % 3 else 'soild', rng.uniform(-0.6, 1.0), rough=0.8)
    for s in (1, -1):
        v.tube([P(8 * s, 139, 6), P(16 * s, 136, -8), P(13 * s, 118, -27), P(4 * s, 106, -22)], 1.9, 1.9, 'rope', (0.5, 0.9), rings=18, depth=1.3)
    for i in range(7):
        a = 0.4 + i * 0.42
        p = PACK + (20 * math.cos(a), -6 - 3 * rng.random(), -6)
        v.tube([p, p + (rng.normal() * 2, -8, -1), p + (rng.normal() * 3, -15 - 8 * rng.random(), 1)], 1.1, 0.4, 'boned', (0, 1))
    at = lambda a, r, z=0.0: PACK + (r * math.sin(a), 9 + r * math.cos(a), z)
    # 1. the knight's lance, and what is left of his pennon
    v.to('r1')
    a = -0.98
    v.tube([at(a, 8), at(a, 62)], 1.7, 1.4, 'woodd', (0.4, 0.9))
    v.tube([at(a, 60), at(a, 66), at(a, 82)], 3.0, 0.35, 'edge', (0, 1.4), flat=(1, 1, 0.55))
    v.ball(at(a, 60), (3.0, 3.0, 3.0), 'iron', 1)
    v.sheet([at(a, 56), at(a, 56) + (-3, -8, -3), at(a, 53) + (-1, -19, -5)], [at(a, 41), at(a, 41) + (-2, -9, -3), at(a, 42) + (0, -15, -4)], 1.4, 'red', 0.6, billow=2, creases=3, over=True)
    flame(v, at(a, 62) + (0, 2, 2.6), 1.5, 'f1')
    # 2. the bell, hung from its own beam
    v.to('r2')
    a = -0.52
    v.tube([at(a, 8, -3), at(a, 50, -3)], 2.1, 1.8, 'wood', (0.3, 0.8))
    b = at(a, 49, -3)
    v.tube([b + (-13, 1, 0), b + (7, 1.6, 0)], 1.9, 1.7, 'wood', (0.5, 0.9))
    q = b + (-9.5, -4.5, 0)
    v.tube([b + (-9.5, 1, 0), q], 1.1, 1.1, 'rope', (1, 1))
    v.where(q - (10, 17, 10), q + (10, 2, 10), lambda x, y, z: (lambda t, r: (t > 0) & (t < 14.5) & (r < 3.6 + 2.6 * (t / 14.5) + 2.4 * (np.clip(t / 14.5, 0, 1) ** 5)) & ((r > 2.0 + 2.6 * (t / 14.5) + 2.4 * (np.clip(t / 14.5, 0, 1) ** 5)) | (t < 2)))(q[1] - y, np.hypot(x - q[0], z - q[2])),
            'bronze', lambda x, y, z: 1.3 * (abs(q[1] - y - 12.6) < 0.8) + 0.9 * (abs(q[1] - y - 4) < 0.7) - 0.2)
    flame(v, q + (0, -15.5, 0), 1.7, 'f2')
    # 3. the crown of the winter
    v.to('r3')
    g = at(-0.08, 27, -2)
    v.tube([at(-0.05, 8, -2), g], 3.6, 2.6, 'bone', (0, 0.4))
    for s in (1, -1):
        pts = [g, g + (9 * s, 12, -1), g + (13 * s, 25, 0), g + (9 * s, 38, 2)]
        v.tube(pts, 2.7, 0.7, 'bone', (0.2, 1.3))
        for p0, d, L in ((pts[1], (1.0 * s, 0.35, 0.1), 10), (pts[1] + (2 * s, 6, 0), (-0.5 * s, 1, 0.3), 12), (pts[2], (1.0 * s, 0.7, 0), 9), (pts[2] + (-1 * s, 5, 0.5), (-0.8 * s, 0.9, 0.2), 8)):
            d = unit(d)
            v.tube([p0, p0 + d * L * 0.5 + (0, 1, 0), p0 + d * L + (0, 3, 0)], 1.7, 0.4, 'bone', (0.3, 1.4))
    flame(v, g + (0, 5, 1), 1.9, 'f3', 1.2)
    # 4. the scythe of the field
    v.to('r4')
    a = 0.42
    v.tube([at(a, 8, -4), at(a, 40, -4), at(a, 64, -3)], 1.8, 1.5, 'wood', (0.3, 0.9))
    e = at(a, 63, -3)
    C = [e + (-3, 0, 0), e + (9, 5, 1), e + (22, 2, 2), e + (31, -9, 2)]
    for i in range(3):
        pass
    v.tube(C, 2.6, 0.4, 'iron', (0.4, 1), flat=(1, 1, 0.5), mid=2.6)
    v.tube([c + (0, -1.8, 0) for c in C], 1.3, 0.35, 'edge', (0.8, 1.6), flat=(1, 1, 0.6), mid=1.5)
    for i in range(5):
        v.tube([e, e + (rng.normal() * 3, -6 - 3 * rng.random(), 2)], 0.7, 0.35, 'straw', (0.5, 1.4))
    v.ball(e, (2.6, 2.6, 2.6), 'rope', 0.8)
    flame(v, e + (-1, 2.5, 1.5), 1.5, 'f4')
    # 5. the king's sunrise, what was left of it
    v.to('r5')
    h = at(0.96, 37, -1)
    v.tube([at(0.9, 6, -1), h], 1.9, 1.7, 'goldd', (0.4, 1))
    for i in range(9):
        b = 0.96 - 1.5 + i * 0.375
        if i == 2:
            continue
        L = 22 if i % 2 == 0 else 16
        d, n = P(math.sin(b), math.cos(b), 0), P(math.cos(b), -math.sin(b), 0)
        v.fin(h + d * 5 - n * 2.2, h + d * 5 + n * 2.2, h + d * L, 1.9, 'gold' if i % 2 == 0 else 'goldd', (0.2, 1.8), over=True)
    v.where(h - (9, 9, 3), h + (9, 9, 3), lambda x, y, z: (abs(np.hypot(x - h[0], y - h[1]) - 6.0) < 1.7) & (abs(z - h[2]) < 1.6), 'goldd', 0.9)
    v.ball(h, (3.2, 3.2, 2.2), 'f5')
    # 6. a splinter of the star, chained so that it will not go back up
    v.to('r6')
    m = at(1.5, 37, 2)
    v.tube([at(1.3, 8, 0), at(1.45, 26, 1)], 1.6, 1.4, 'iron', (0.4, 0.8), rings=10, depth=1.3)
    for (dx, dy, dz, r) in ((0, 0, 0, 6.4), (3, 7, 1, 4.0), (-3, -6, 0, 3.6)):
        v.tube([m + (dx, dy - r * 1.3, dz), m + (dx, dy, dz), m + (dx, dy + r * 1.3, dz)], 0.6, 0.5, 'rock', (0.3, 1.2), mid=r, facets=5)
    sl = v._box(m - 15, m + 15)[0]
    v.where(m - 15, m + 15, lambda x, y, z: (v.m[sl] == ID['rock']) & (abs(N3(x, y, z, 7.0) - 0.5) < 0.05), 'f6')
    v.ball(m + (0.5, 1, 4.6), (2.4, 3.2, 2.0), 'f6')
    v.to('lapide')                                                               # and stones, with no names on them
    for x, y, z, w, hh, r in ((-14, 131, -25, 5.0, 10, -0.16), (13, 132, -26, 4.6, 9, 0.2), (1, 136, -28, 5.6, 12, 0.03)):
        c, s = math.cos(r), math.sin(r)
        v.where((x - 16, y - 16, z - 3), (x + 16, y + 20, z + 3), lambda X, Y, Z: (lambda a, b: (abs(a) < w) & (b > -8) & (b < hh - 0.16 * a * a) & (abs(Z - z) < 1.9))((X - x) * c + (Y - y) * s * -1, (X - x) * s + (Y - y) * c), 'skin', lambda X, Y, Z: 1.8 + 1.2 * (N3(X, Y, Z, 4.0) - 0.5))


def pieces(wide=14, high=14):
    v = Layers(wide, high, 83)
    load(v)
    robe(v)
    chest(v)
    arms(v)
    coffin(v)
    spade(v)
    head(v)
    return v


def whole():
    v = pieces().whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    use()
    show(whole(), 'coveiro', 3.25, (0, 98, 0), textures())
