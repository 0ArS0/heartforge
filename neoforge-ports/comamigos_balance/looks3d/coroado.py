"""The Crowned of Winter: the third guardian. In the hungriest winter a village tied its names to the antlers of a beast, one ribbon for each of them, and asked
for spring. Spring did not come; the beast ate the winter instead, and carries it where its heart was.
Every piece goes on a layer of its own, so that each can move by itself later.
Space: px (16 = one block), front = +z, paws on y = 0.
usage: python coroado.py <preview dir> [one view: yaw pitch zoom]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, preview, spline  # noqa: E402

SET = ['', 'fur', 'furd', 'mane', 'maned', 'hide', 'bone', 'antler', 'velvet', 'frost', 'lava', 'iron', 'cloth', 'rope', 'wood', 'brass']
RAMPS = {
    'fur': '#1d1a19 #2b2725 #3a3532 #4a4440 #5b534d #6d645c',
    'furd': '#0f0e0f #171516 #201d1e #2a2727 #353131 #413c3b',
    'mane': '#5e5d64 #7d7c82 #9a999d #b7b6b7 #d0cfcd #e9e7e2',
    'maned': '#2c2b30 #3b3a40 #4c4b51 #5f5e63 #737276 #89888a',
    'hide': '#1a1214 #271b1d #352527 #443031 #543c3b #654a46',
    'bone': '#5e574b #7b7262 #988e7b #b4aa94 #cec5ae #e6dfca',
    'antler': '#2b2219 #3f3326 #554535 #6d5a45 #877158 #a28b6e',
    'velvet': '#241512 #351e19 #472921 #5a352a #6d4435 #815443',
    'frost': '#7f9fb5 #98b7c9 #b2ceda #cbe1e9 #e2f0f4 #f6fcfd',
    'lava': '#3f8fc4 #5fb0dd #86ccee #aee1f7 #d2f1fc #f0fbff',
    'iron': '#060709 #0a0c0f #0f1216 #15181d #1c2026 #242930',
    'cloth': '#33100f #4a1816 #61211d #782c25 #8d3a2f #a14b3c',
    'rope': '#2e2619 #433723 #5a4b31 #736142 #8d7955 #a6916b',
    'wood': '#1f1812 #2e241a #3f3224 #514130 #64523e #78644d',
    'brass': '#3a2c12 #55411b #715827 #8d7036 #a98a4a #c6a765',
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
        if m in ('fur', 'furd', 'mane', 'maned', 'wood', 'antler', 'velvet'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        if m == 'rope':
            v = 0.5 * v + 0.5 * (((x + y) % 4) / 3)
        if m in ('bone', 'frost'):
            v = 0.25 + 0.65 * v
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


P = lambda *a: np.array(a, float)


def locks(v, rng, pts, n, down, out, r, mat, lvl=(-1.2, 1.4), side=None, back=0.0, spread=0.25):
    """Long hair in locks along a line: each falls outward, then down."""
    C, _ = spline(pts, 0.5)
    for i in range(n):
        p = C[int((len(C) - 1) * (i + rng.random()) / n)]
        s = side if side else (1 if i % 2 else -1)
        o, d = out * rng.uniform(0.8, 1.2), down * rng.uniform(0.7, 1.2)
        v.tube([p, p + (o * 0.55 * s, 0.6, -back * 0.3), p + (o * s, -d * 0.5, -back * 0.7 + rng.normal() * spread * 4), p + (o * 1.05 * s, -d, -back + rng.normal() * spread * 6)], r, 0.45, mat, lvl)


# ------------------------------------------------------------------------------------------------ the trunk
RIB = [(0, 50, -14), (0, 52, 0), (0, 52, 14)]


def trunk(v):
    v.to('hips')
    n = v.noise
    v.tube([(0, 45, -38), (0, 46, -30), (0, 46, -20)], 9.5, 8.0, 'fur', (0, 0.3), flat=(0.86, 1.05, 1))
    for s in (1, -1):
        v.ball((6.4 * s, 43, -30), (5.0, 10.0, 8.0), 'fur', 0.4)
    v.to('loin')                                                                 # starved: the belly is gone, the spine shows
    v.tube([(0, 47, -24), (0, 49, -14), (0, 50, -6)], 7.0, 8.6, 'fur', (-0.2, 0.2), flat=(0.84, 0.94, 1))
    v.to('chest')
    v.tube([(0, 50, -8), (0, 50, 4), (0, 51, 16), (0, 53, 25)], 11.8, 12.4, 'fur', (0, 0.3), flat=(0.94, 1.24, 1))
    v.ball((0, 62.5, 14), (10.5, 9.5, 14), 'fur', 0.5)
    for s in (1, -1):
        v.ball((8.5 * s, 55, 17), (6.0, 11.5, 8.5), 'fur', 0.4)                       # shoulder blades
    # his left side is open to the ribs, and the winter burns inside
    hole = lambda x, y, z: (x > 1.5) & (((y - 48.5) / 10.5) ** 2 + ((z - 1.5) / 11.5) ** 2 < 1 + 0.30 * (n(x * 0, y, z, 3.0) - 0.5))
    v.cut((0, 34, -14), (16, 64, 18), hole)
    v.cut((-7, 36, -12), (9, 62, 15), lambda x, y, z: ((x - 2) / 8.5) ** 2 + ((y - 48.5) / 10.5) ** 2 + ((z - 1.5) / 11.5) ** 2 < 1)
    v.where((-9, 34, -14), (11, 64, 17), lambda x, y, z: (((x - 1) / 9.6) ** 2 + ((y - 48.5) / 12.0) ** 2 + ((z - 1.5) / 13.0) ** 2 < 1) & (((x - 2) / 8.5) ** 2 + ((y - 48.5) / 10.5) ** 2 + ((z - 1.5) / 11.5) ** 2 >= 1) & (x < 5), 'hide', -1.0, over=False)
    v.to('ribs')
    for i, z in enumerate((-8.5, -4.0, 0.5, 5.0, 9.5)):
        k = (0.80, 0.94, 1.0, 0.97, 0.88)[i]
        end = (39, 37.5, 36.5, 38.5, 37)[i] + (6 if i == 1 else 0)                  # one of them is broken
        v.tube([(1.5, 60.5, z - 1.4), (8.2 * k, 58.5, z - 0.6), (11.4 * k, 50, z + 0.8), (9.2 * k, 42, z + 2.0), (4.4, end, z + 2.8)][: 4 if i == 1 else 5], 1.25, 0.8, 'bone', (0.8, -0.4))
    v.to('heart')
    v.ball((1.5, 48.5, 2), (4.4, 5.4, 5.0), 'frost', 0.4, rough=0.9)
    v.ball((3.4, 48.8, 1.6), (4.4, 5.0, 5.2), 'lava', rough=0.8)
    for a, b, r in (((3, 52, 2), (4.5, 58, -1), 1.2), ((3, 46, 4), (4.2, 39.5, 7), 1.1), ((2, 48, 6), (5, 50, 12), 1.0), ((2, 48, -2), (5, 46, -8), 1.0)):
        v.tube([a, (np.array(a) + b) / 2 + (0.8, 0, 0), b], r, 0.3, 'lava')
    v.to('chest')
    grow = np.random.default_rng(17)
    for i in range(30):                                                           # frost grows out of the wound over the fur, in needles
        a = i * 2 * math.pi / 30 + grow.normal() * 0.06
        p, d = P(9.0 - 3.2 * max(0, -math.cos(a)), 48.5 + 10.8 * math.sin(a), 1.5 + 11.8 * math.cos(a)), P(0.25, math.sin(a), math.cos(a))
        L = grow.uniform(1.5, 4.0) + (3.0 if i % 7 == 0 else 0)
        v.tube([p - d, p + d * L], 1.5, 0.35, 'frost', (-0.6, 1.6))
    v.to('spine')
    C, _ = spline([(0, 55.5, -37), (0, 56.5, -24), (0, 60, -10), (0, 69, 3), (0, 73, 13), (0, 72, 23)], 0.5)
    for i in range(13):
        p = C[int((len(C) - 1) * i / 12)]
        h = 3.6 + 4.2 * math.exp(-((i - 9) / 3.0) ** 2)
        v.tube([p - (0, 2.5, 0), p + (0, h * 0.55, -0.9), p + (0, h, -2.3)], 1.7, 0.5, 'bone', (-0.6, 1.2), flat=(0.62, 1, 1.15))
    v.to('coat')
    rng = np.random.default_rng(6)
    locks(v, rng, [(0, 60, -12), (0, 54, -22), (0, 53, -34), (0, 50, -41)], 34, 11, 7.4, 1.7, 'fur', back=3)
    for s in (1, -1):                                                             # what is left of the coat hangs under the belly in strings
        for i in range(16):
            z = -30 + 3.5 * i
            if s > 0 and -10 < z < 14:
                continue
            y = 42 - 2.0 * math.sin((z + 30) / 52 * math.pi)
            w = 6.5 + 2.0 * math.sin((z + 30) / 52 * math.pi)
            d = rng.uniform(6, 13)
            v.tube([(w * s, y + 3, z), ((w + 0.6) * s, y - d * 0.5, z - 1), ((w - 1) * s, y - d, z - 2.5)], 1.6, 0.4, 'furd' if i % 3 else 'maned', (-0.8, 1.0))


def ruff(v):
    """The mane of a winter beast: neck and shoulders, ash white, longest under the throat."""
    rng = np.random.default_rng(12)
    v.to('neck')
    v.tube([(0, 56, 18), (0, 62, 28), (0, 68, 35), (0, 72, 40)], 9.2, 5.6, 'maned', (-0.4, 0.2), flat=(0.84, 1, 1))
    v.to('mane')
    for ring, (c, r, d, m) in enumerate((((0, 58, 14), 13.0, 18, 'maned'), ((0, 59, 20), 12.8, 20, 'mane'), ((0, 62, 25), 12.2, 19, 'mane'), ((0, 66, 30), 11.2, 17, 'mane'), ((0, 71, 35), 9.8, 13, 'mane'))):
        k = 32 - ring * 3
        for i in range(k):
            a = 2 * math.pi * (i + 0.5 * (ring % 2)) / k
            x, u = math.sin(a), math.cos(a)                                        # u: 1 on the crest, -1 under the throat
            p = P(c[0] + x * r * 0.82, c[1] + u * r * 0.86, c[2] - u * r * 0.42)
            L = d * (0.72 + 0.42 * (1 - u) / 2 + 0.22 * rng.random())
            q = p + (x * 3.0, 0.4 - 0.3 * u, -2.0 - 1.0 * u)
            e = p + (x * (5.0 + rng.random() * 2.0), -L * (0.78 if u < 0.4 else 0.45), -4.5 - 3.5 * max(0, u) + rng.normal() * 0.8)
            v.tube([p, q, (q + e) / 2 + (x * 1.2, 0, -0.4), e], 2.6 - 0.15 * ring, 0.5, m, (-1.5, 1.5))
    for i in range(12):                                                           # beard of the throat, with ice at the tips
        x = (i - 5.5) * 1.25
        d = 17 - abs(x) * 1.3 + 3 * rng.random()
        v.tube([(x, 57, 33 - abs(x) * 0.3), (x * 1.1, 52, 35), (x * 1.0, 57 - d, 33)], 2.0, 0.6, 'mane', (-1.3, 0.8))
        if i % 3 == 0:
            v.tube([(x, 57 - d + 2.0, 33.2), (x, 57 - d - 3.0, 32.8)], 0.95, 0.35, 'frost', (0, 2))


# ------------------------------------------------------------------------------------------------ the legs
def claw(v, p, d, L, r=1.25):
    d = np.array(d, float) / np.linalg.norm(d)
    v.tube([p, p + d * L * 0.55 + (0, 1.0, 0), p + d * L + (0, -1.9, 0)], r, 0.35, 'iron', (1.2, 3.4))


def legs(v, lift=True):
    rng = np.random.default_rng(3)
    for s, n in ((1, 'L'), (-1, 'R')):                                            # the arms of a bear, too long for him
        up = lift and s < 0
        sh, el, wr, paw = (P(8.5 * s, 52, 16), P(12.5 * s, 35, 12), P(12.5 * s, 15, 17), P(12.5 * s, 3.2, 20)) if not up else (P(8.5 * s, 52, 17), P(13 * s, 37, 20), P(13.5 * s, 22.5, 33), P(13.5 * s, 11.5, 39))
        v.to('upF' + n)
        v.tube([sh, (sh + el) / 2 + (1.6 * s, 0, 0), el], 7.6, 4.6, 'fur', (0.3, 0), flat=(0.84, 1, 1))
        for i in range(9):
            a = i * 0.7
            p = sh + (el - sh) * rng.uniform(0.15, 0.9) + (2.8 * s * abs(math.cos(a)), 0, 3.4 * math.sin(a))
            v.tube([p, p + (1.8 * s, -3, -1.2), p + (1.8 * s, -8 - 3 * rng.random(), -2.4)], 1.6, 0.4, 'maned' if i % 3 == 0 else 'fur', (-1, 1.2))
        v.to('loF' + n)
        v.ball(el, (4.6, 4.8, 4.8), 'fur', 0.2)
        v.tube([el, (el + wr) / 2 + (0.4 * s, 0, 0.8), wr], 4.4, 3.4, 'fur', (0, -0.3))
        back = P(0, 0, -1) if not up else P(0, -0.75, -0.66)
        for i in range(12):                                                       # feathers behind the forearm, frozen
            t = 0.06 + 0.85 * i / 11
            p = el + (wr - el) * t + back * 2.6 + ((i % 3 - 1) * 1.7, 0, 0)
            v.tube([p, p + back * 2.6 + (0, -2, 0), p + back * 2.0 + (0, -8.5 + 2 * rng.random(), 0)], 1.35, 0.4, 'maned' if i % 2 else 'furd', (-0.8, 1.2))
        if s > 0:                                                                 # an old rope round the wrist: they did try to keep him
            for k in range(3):
                v.where(wr - 8, wr + 8, lambda x, y, z: (abs(y - wr[1] - 3 - 1.5 * k) < 0.72) & (abs(np.hypot(x - wr[0], z - wr[2] + 0.8) - 4.3) < 0.9), 'rope', 1.0 - k)
            v.tube([wr + (4, 4, 0), wr + (5.4, 0, -2), wr + (5.6, -7, -1), wr + (6.4, -12, -3)], 0.9, 0.7, 'rope', (0.6, 0))
        v.to('paF' + n)
        v.ball(wr, (3.8, 3.8, 4.0), 'fur', 0.1)
        v.tube([wr, paw + (0, 0.8, -1)], 3.6, 4.2, 'furd', (0, 0.4))
        f = P(0, 0, 1) if not up else P(0, -0.58, 0.82)
        v.ball(paw + f * 1.0, (5.6, 3.2, 5.4), 'furd', 0.3)
        for i in range(4):
            o = P((i - 1.5) * 2.9, 0, -abs(i - 1.5) * 0.7)
            v.ball(paw + o + f * 4.6, (1.7, 1.9, 2.3), 'furd', 0.9)
            claw(v, paw + o + f * 6.0, f + P((i - 1.5) * 0.10, 0.02, 0), 7.0, 1.3)
    for s, n in ((1, 'L'), (-1, 'R')):                                            # behind, still a stag: hock and hoof
        z = -2.0 if s < 0 else 0.0
        hip, kn, hk, ft = P(7.0 * s, 43, -30 + z), P(9.2 * s, 27.5, -23 + z), P(8.8 * s, 15.5, -37 + z * 1.4), P(8.8 * s, 0, -33 + z * 1.4)
        v.to('upH' + n)
        v.tube([hip, (hip + kn) / 2 + (1.4 * s, 0, 1), kn], 7.8, 4.0, 'fur', (0.2, 0), flat=(0.72, 1, 1))
        for i in range(8):
            p = hip + (kn - hip) * (0.1 + 0.11 * i) + (3.6 * s, 0, -1 + 2.5 * math.sin(i * 2))
            v.tube([p, p + (1.2 * s, -3, -1.6), p + (0.8 * s, -8, -3.2)], 1.5, 0.4, 'fur' if i % 3 else 'maned', (-0.9, 1.2))
        v.to('loH' + n)
        v.ball(kn, (3.4, 3.8, 3.8), 'fur', 0.3)
        v.tube([kn, hk], 3.5, 2.3, 'furd', (0.2, 0.4))
        v.to('caH' + n)
        v.ball(hk, (2.5, 2.9, 2.9), 'furd', 0.6)
        v.tube([hk, (hk + ft) / 2 + (0, 0, 0.3), ft + (0, 4, 0)], 2.1, 1.8, 'bone', (-1.0, 0.2))      # the bone itself, the hide worn through
        for i in range(7):
            a = i * 0.9
            v.tube([ft + (1.3 * math.cos(a), 6.5, 1.3 * math.sin(a)), ft + (3.0 * math.cos(a), 1.6, 2.8 * math.sin(a) - 0.6)], 1.0, 0.5, 'maned', (-0.6, 1.2))
        for k in (1, -1):
            v.tube([ft + (1.25 * k, 3.6, -0.6), ft + (1.55 * k, 0.9, 2.4)], 1.75, 1.35, 'iron', (1, 2.4))


def tail(v):
    v.to('tail')
    C, _ = spline([(0, 50, -40), (0, 49, -50), (0, 42, -59), (0, 33, -66), (0, 28, -74)], 0.5)
    for i in range(12):                                                           # vertebrae, no flesh on them
        p = C[int((len(C) - 1) * i / 12)]
        r = 2.5 - 0.11 * i
        v.ball(p, (r, r, r * 0.8), 'bone', 0.8 if i % 2 else -0.4)
        v.tube([p, p + (0, r + 1.9, -0.8)], 0.9, 0.35, 'bone', (0, 1.2))
    rng = np.random.default_rng(9)
    for i in range(20):
        a, L = i * 2.4, rng.uniform(9, 17)
        p = C[int((len(C) - 1) * (0.72 + 0.27 * i / 19))]
        v.tube([p, p + (2.8 * math.cos(a), 1.6 * math.sin(a) - 1, -4), p + (3.6 * math.cos(a), 1.8 * math.sin(a) - L * 0.55, -L * 0.62)], 1.55, 0.4, 'mane' if i % 3 else 'maned', (-1.2, 1.4))


# ------------------------------------------------------------------------------------------------ the head and its crown
NAPE, BIG = P(0, 72, 38), 1.27                                                   # the head is drawn to the measure of a stag, then grown from the nape


class Grown:
    def __init__(self, v, c=NAPE, k=BIG):
        self.v, self.c, self.k = v, c, k

    def at(self, p):
        return self.c + (np.asarray(p, float) - self.c) * self.k

    def to(self, name):
        self.v.to(name)

    def ball(self, p, r, *a, **k):
        self.v.ball(self.at(p), tuple(np.broadcast_to(np.asarray(r, float), 3) * self.k), *a, **k)

    def tube(self, pts, r0, r1, *a, **k):
        self.v.tube([self.at(p) for p in pts], r0 * self.k, r1 * self.k, *a, **k)

    def onto(self, lo, hi, f, mat, lvl):
        lo, hi = self.at(lo), self.at(hi)
        sl = self.v._box(lo, hi)[0]
        self.v.where(lo, hi, lambda x, y, z: (self.v.m[sl] > 0) & f(*(self.c[i] + (q - self.c[i]) / self.k for i, q in enumerate((x, y, z)))), mat, lvl)


def head(v):
    v = Grown(v)
    v.to('head')
    # a stag's skull, grown to hunt: long, hollow at the eyes
    v.ball((0, 74.5, 43), (6.2, 6.2, 7.2), 'bone', 0.0)
    v.tube([(0, 75.5, 46), (0, 72.5, 54), (0, 68, 62), (0, 65, 67)], 5.0, 2.7, 'bone', (0.1, 0.6), flat=(0.88, 1, 1))
    for s in (1, -1):
        v.tube([(5.0 * s, 77.4, 43), (6.0 * s, 76.0, 48.6), (4.4 * s, 74.0, 53.6), (2.4 * s, 72.6, 56.6)], 1.8, 0.9, 'bone', (1.6, 0.8))        # brow, falling inward: he is angry
        v.tube([(5.4 * s, 71, 44), (5.0 * s, 70.0, 51), (3.0 * s, 68.4, 58)], 1.35, 0.9, 'bone', (0.6, 1.2))            # cheek
        v.ball((5.0 * s, 73.2, 50.0), (2.2, 1.7, 3.3), 'iron', -2)
        v.ball((5.6 * s, 73.1, 51.8), (1.15, 0.72, 1.25), 'lava')
        v.tube([(1.3 * s, 70.2, 60.5), (1.5 * s, 67.8, 64.8)], 1.05, 0.9, 'iron', (-2, -2))                            # nostrils
        v.tube([(5.6 * s, 77.5, 40.5), (9.6 * s, 78.5, 38.5), (13.0 * s, 75.4, 35.8)], 2.1, 0.5, 'fur', (-0.4, 1.2), flat=(1, 0.7, 1.1))    # ears
        for i, (z, L) in enumerate(((52, 2.2), (54.6, 2.6), (57.2, 2.4), (59.8, 3.0), (62.6, 7.0), (65.2, 4.2))):       # teeth he did not have as a stag
            y = 70.4 - (z - 52) * 0.40
            w = 3.9 - (z - 52) * 0.145
            v.tube([(w * s, y - 1, z), (w * s * 1.02, y - 1 - L, z + 0.5)], 1.05 if L > 5 else 0.85, 0.3, 'bone', (0.6, 2.4))
    v.onto((-3, 72, 44), (3, 84, 60), lambda x, y, z: (abs(x + 0.8 * np.sin(z * 0.9)) < 0.5) & (z > 46) & (z < 57), 'iron', -1)
    hair = np.random.default_rng(2)
    for i in range(16):                                                           # the scalp that is left, falling back into the mane
        x = (i % 8 - 3.5) * 1.5
        v.tube([(x, 80 - abs(x) * 0.35, 44 - 2 * (i > 7)), (x * 1.35, 81 - abs(x) * 0.4, 38), (x * 1.9, 75 - 2 * hair.random(), 30)], 1.7, 0.5, 'mane', (-1, 1.4))
    v.to('jaw')
    for s in (1, -1):
        v.tube([(4.2 * s, 69.5, 45.5), (3.8 * s, 64.6, 51), (2.6 * s, 60.6, 58), (1.0 * s, 59.6, 62.4)], 1.9, 1.3, 'bone', (-1.0, 0.4))
        for i, (t, L) in enumerate(((0.35, 1.9), (0.5, 2.2), (0.64, 2.0), (0.78, 2.4), (0.93, 4.4))):
            C, _ = spline([(4.2 * s, 69.5, 45.5), (3.8 * s, 64.6, 51), (2.6 * s, 60.6, 58), (1.0 * s, 59.6, 62.4)], 0.25)
            p = C[int((len(C) - 1) * t)]
            v.tube([p, p + (0.1 * s, L + 1.0, 0.5)], 0.9, 0.3, 'bone', (0.4, 2.2))
    for x, z, d in ((-2.4, 56, 4), (2.2, 58, 5.5), (0.4, 61.6, 7), (-1.2, 60.5, 4.5), (3.4, 53, 3.4)):       # ice from the jaw
        v.tube([(x, 61 + (61 - z) * 0.5, z), (x, 61 + (61 - z) * 0.5 - d, z)], 0.95, 0.3, 'frost', (0.4, 2.2))


def horn(s):
    """The beam and the tines of one antler: [points, r0, r1]."""
    b = [P(4.2 * s, 79, 42), P(12 * s, 86, 34), P(24 * s, 92, 29), P(34 * s, 101, 31), P(39 * s, 113, 37)]
    t = [[P(7 * s, 82.5, 38.5), P(10 * s, 86, 48), P(9 * s, 94, 54)], [P(14 * s, 87.5, 33), P(17 * s, 96, 38), P(15.5 * s, 106, 41)], [P(22.5 * s, 91.4, 29.4), P(25 * s, 101, 24), P(23 * s, 113, 23)],
         [P(29 * s, 96, 29.2), P(37 * s, 98, 38), P(43 * s, 104, 44)], [P(33.5 * s, 100.6, 31), P(34 * s, 110, 26), P(31 * s, 120, 25)], [P(36 * s, 105, 32.6), P(44 * s, 109, 31), P(50 * s, 116, 33)]]
    return [carried(q) for q in b], [[carried(q) for q in x] for x in t]


def carried(q):
    """The antlers ride on the grown head, a tenth larger themselves."""
    o = P(4.2 * np.sign(q[0]), 79, 42)
    return NAPE + (o - NAPE) * BIG + (np.asarray(q, float) - o) * 1.10


SNAPPED = P(-36.5, 104.5, 32)


def crown(v):
    rng = np.random.default_rng(21)
    for s, n in ((1, 'L'), (-1, 'R')):
        v.to('horn' + n)
        b, tines = horn(s)
        if s < 0:                                                                # one side of the crown is broken
            b = b[:4] + [carried(SNAPPED)]
            tines = tines[:4]
        v.ball(b[0], (4.0, 3.2, 4.0), 'antler', 0.8, rough=0.8)
        v.tube(b, 3.4, 1.1 if s > 0 else 2.1, 'antler', (-0.6, 1.4), rings=17, depth=0.9)
        for q in tines:
            v.tube(q, 2.2, 0.45, 'antler', (-0.2, 2.4))
        if s < 0:
            v.ball(carried(SNAPPED) + (-0.7, 1.1, 0.3), (1.7, 1.4, 1.7), 'bone', 1.6, rough=1.2)
        C, _ = spline(b, 0.5)
        for i in range(10):                                                       # moss and snow on the upper side
            p = C[int((len(C) - 1) * (0.10 + 0.085 * i))]
            v.ball(p + (0, 1.9, 0), (2.5, 1.1, 1.9), 'frost' if i % 3 else 'velvet', 1.2, rough=0.9)
        for i in range(6):                                                        # strips of velvet that never came off
            p = C[int((len(C) - 1) * (0.2 + 0.13 * i))]
            d = rng.uniform(3, 7)
            v.tube([p, p + (0.5, -d * 0.6, 0.3), p + (0.2, -d, -0.2)], 0.8, 0.35, 'velvet', (-0.4, 1))
    # the names: ribbons, a bell, little bones, a child's shoe of wood, each on its string
    for i, (s, t, L, kind) in enumerate(((1, 0.30, 15, 'ribbon'), (1, 0.44, 20, 'bell'), (1, 0.56, 13, 'ribbon'), (1, 0.66, 22, 'bones'), (1, 0.78, 16, 'ribbon'), (1, 0.90, 19, 'ribbon'),
                                        (-1, 0.28, 17, 'bones'), (-1, 0.42, 14, 'ribbon'), (-1, 0.55, 23, 'ribbon'), (-1, 0.70, 15, 'bell'), (-1, 0.86, 20, 'ribbon'))):
        b = horn(s)[0] if s > 0 else horn(s)[0][:4] + [carried(SNAPPED)]
        C, _ = spline(b, 0.5)
        p = C[int((len(C) - 1) * t)]
        v.to('name%d' % i)
        sway = P(0.6 * math.sin(i * 2), 0, -1.4)
        v.where(p - 4, p + 4, lambda x, y, z: (abs(np.sqrt((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2) - 2.9) < 0.75) & (abs(x - p[0]) < 1.0), 'rope', 1)
        if kind == 'ribbon':
            for k in (0, 1):
                a = p + (0.9 * k, -2, 0.5 * k)
                l = L * (1 - 0.28 * k)
                v.sheet([a + (-1.3, 0, 0), a + sway * 0.4 + (-1.9, -l * 0.5, 0.8), a + sway + (-1.0, -l, -0.5)], [a + (1.3, 0, 0), a + sway * 0.4 + (1.1, -l * 0.5, -0.8), a + sway + (1.5, -l + 2.4, 0.6)], 0.9, 'cloth', 0.6 - 1.2 * k, over=True)
        else:
            v.tube([p + (0, -2.5, 0), p + sway * 0.5 + (0, -L * 0.5, 0), p + sway + (0, -L + 4, 0)], 0.55, 0.55, 'rope', (0.6, 0.2))
            e = p + sway + (0, -L + 2, 0)
            if kind == 'bell':
                v.where(e - 5, e + 5, lambda x, y, z: (lambda r, h: (r < 1.5 + np.clip(-h, 0, 5) * 0.48 + 0.7 * (h < -4)) & (h < 1.4) & (h > -5))(np.hypot(x - e[0], z - e[2]), y - e[1]), 'brass', lambda x, y, z: 2.0 * (y - e[1] < -3.8) - 0.4)
                v.ball(e + (0, -5.4, 0), 1.0, 'iron', 1)
            else:
                for k in range(3):
                    q = e + (0, 1.8 - 3.0 * k, 0)
                    v.tube([q + (-2.3, 0.4 * (k - 1), 0), q + (2.3, -0.4 * (k - 1), 0)], 0.8, 0.8, 'bone', (0.6, 1))
                    for w in (-1, 1):
                        v.ball(q + (2.4 * w, -0.4 * w * (k - 1), 0), 1.1, 'bone', 1.4)


def wounds(v):
    """Those who came for him before: two spears and a broken blade in his back."""
    v.to('spears')
    for a, b, tipd in (((-7, 58, 2), (-25, 88, -16), 1), ((-5, 54, -14), (-20, 74, -34), 0), ((4, 64, 8), (11, 83, -3), 2)):
        a, b = P(*a), P(*b)
        v.tube([a, b], 0.95, 0.9, 'wood', (0.2, 1.0))
        if tipd == 1:
            d = b - a                                                            # what the wind left of a pennon
            v.sheet([b - d * 0.06, b - d * 0.06 + (-2, -3, -7), b - d * 0.06 + (-1, -9, -14)], [b - d * 0.34, b - d * 0.30 + (-2, -6, -6), b - d * 0.10 + (-1, -12, -13)], 1.0, 'cloth', 0.3, over=True)
        v.ball(a + (b - a) * 0.07, (1.9, 1.9, 1.9), 'frost', 1.0, rough=1.0)
    v.to('coat')
    n = v.noise
    for z, x, w in ((16, 0, 8.6), (4, -3, 7.2), (-20, 0, 6.6), (-31, 2, 6.8)):           # snow that no longer melts on him
        y = {16: 72.0, 4: 69.0, -20: 54.8, -31: 54.6}[z]
        v.ball((x, y, z), (w, 2.5, w * 0.92), 'frost', 1.4, rough=1.3)


def pieces(wide=10, high=9, lift=True):
    v = Layers(wide, high, 41)
    trunk(v)
    legs(v, lift)
    tail(v)
    ruff(v)
    head(v)
    crown(v)
    wounds(v)
    return v


def beast(lift=True):
    v = pieces(lift=lift).whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    from PIL import Image
    use()
    out, tex, v = sys.argv[1], textures(), beast()
    os.makedirs(out, exist_ok=True)
    views = ((0, 4), (40, 6), (90, 4), (215, 12))
    im = Image.new('RGB', (900 * 2, 760 * 2))
    for i, (yaw, pitch) in enumerate(views):
        im.paste(preview(v, tex, yaw, pitch, 900, 760, zoom=5.3, look=(0, 60, 0), bg=(74, 78, 92)), (900 * (i % 2), 760 * (i // 2)))
    im.save(os.path.join(out, 'coroado.png'))
    print('voxels', int((v.m > 0).sum()))
