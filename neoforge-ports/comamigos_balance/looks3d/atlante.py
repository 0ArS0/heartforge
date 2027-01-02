"""The Weight of the Sky: the sixth guardian. A star came down on the city, and one of the giants who built its wall caught it.
They propped him with scaffolding, tied it to him with chains, hung prayers on him, and left. He never put it down.
Every piece goes on a layer of its own, so that each can move by itself later.
Space: px (16 = one block), front = +z, feet on y = 0.
usage: python atlante.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from andor import P, rag, unit  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, Noise, preview, spline  # noqa: E402

SET = ['', 'stone', 'stoned', 'moss', 'bronze', 'bronzed', 'rock', 'rockd', 'lava', 'lavad', 'wood', 'woodd', 'rope', 'cloth', 'clothd', 'iron', 'edge', 'paper']
RAMPS = {
    'stone': '#5f5c54 #77736a #8f8b80 #a6a194 #bbb6a8 #d2cdbf',
    'stoned': '#2a2926 #393733 #4a4843 #5b5852 #6d6a62 #817d74',
    'moss': '#23291a #323a24 #434c2f #56603b #6a7549 #808b5b',
    'bronze': '#3a2a17 #563f22 #735631 #8f6f42 #ab8856 #c9a873',
    'bronzed': '#16302b #20443c #2c594f #3b7063 #508878 #6ea392',
    'rock': '#0b0c12 #12141c #1a1d28 #232735 #2e3344 #3c4257',
    'rockd': '#050509 #08090e #0c0e15 #11131c #171a25 #1f2331',
    'lava': '#5fa9e8 #86c4f4 #aadbfb #cbecff #e6f7ff #ffffff',
    'lavad': '#173a63 #1f4f84 #2a67a8 #3a80c6 #5099dd #6eb2ee',
    'wood': '#2f2319 #413226 #554233 #6a5442 #806752 #977d66',
    'woodd': '#15100b #1f1811 #2c2219 #3a2d22 #493a2d #5a493a',
    'rope': '#40331f #574730 #6f5c40 #877252 #9f8966 #b6a07c',
    'cloth': '#2c0d0c #421512 #5a1f1a #722b23 #8a3a2f #a34d3f',
    'clothd': '#150606 #210a09 #300f0d #401613 #511e1a #632823',
    'iron': '#0c0d10 #15171b #1f2227 #2b2e35 #383c44 #484d57',
    'edge': '#6f737c #8a8f99 #a5aab4 #bfc4cd #d8dce3 #eff2f6',
    'paper': '#8a7f66 #a1967b #b8ad91 #cdc3a8 #ded6bf #eee8d6',
}


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update((ID['lava'], ID['lavad']))


def textures():
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        v = 0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2)
        if m in ('wood', 'woodd', 'cloth', 'clothd'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


N3 = Noise(71)
UP = 13                                                                          # how much everything above the thighs is lifted once it is made
STAR, SR = P(0, 137, -11), 37.0
SH = {1: P(27, 93, 2), -1: P(-27, 92, 2)}
EL = {1: P(52, 94, 9), -1: P(-53, 98, 6)}
HA = {s: STAR + unit(d) * (SR + 4.5) for s, d in ((1, (0.80, -0.30, 0.50)), (-1, (-0.84, -0.20, 0.46)))}
HIP = P(0, 47, -7)
CHEST = P(0, 82, 2)
HEAD = P(0, 95, 27)


def block(v, c, r, mat='stone', lvl=0.0, yaw=0.0, pitch=0.0, roll=0.0, round_=2.4, chip=0.0, seed=0):
    """A dressed stone: a box with worn corners, turned as it likes."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    a, b, g = (math.radians(q) for q in (yaw, pitch, roll))
    Y = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
    X = np.array(((1, 0, 0), (0, math.cos(b), -math.sin(b)), (0, math.sin(b), math.cos(b))))
    Z = np.array(((math.cos(g), -math.sin(g), 0), (math.sin(g), math.cos(g), 0), (0, 0, 1)))
    M = (Y @ X @ Z).T
    R = float(np.linalg.norm(r)) + 1

    def q(x, y, z):
        return [M[k][0] * (x - c[0]) + M[k][1] * (y - c[1]) + M[k][2] * (z - c[2]) for k in range(3)]

    def f(x, y, z):
        d = [np.maximum(np.abs(k) - (h - round_), 0) for k, h in zip(q(x, y, z), r)]
        w = chip * (N3(x + seed * 7, y, z, 7.0) - 0.5) if chip else 0
        return d[0] ** 2 + d[1] ** 2 + d[2] ** 2 < (round_ + w) ** 2

    def l(x, y, z):
        k = q(x, y, z)
        e = np.sort(np.stack([h - np.abs(a) for a, h in zip(k, r)]), 0)[1]        # worn light along the edges
        return lvl + 1.2 * (e < 1.5) - 0.9 * (N3(x, y, z, 9.0) > 0.62)
    v.where(c - R, c + R, f, mat, l)


def courses(v, pts, r0, r1, n, seed, mat='stone', flat=1.0, gap=0.0):
    """A limb laid in courses, as he laid walls: a dark core and rings of stones round it."""
    rng = np.random.default_rng(seed)
    C, T = spline(pts, 0.5)
    v.tube(pts, r0 * 0.80, r1 * 0.80, 'stoned', (-0.8, -0.4))
    for i in range(n):
        t = (i + 0.5) / n
        j = int((len(C) - 1) * t)
        d = unit(C[min(j + 3, len(C) - 1)] - C[max(j - 3, 0)])
        a = unit(np.cross(d, (0.1, 0.1, 1) if abs(d[2]) < 0.8 else (0, 1, 0)))
        b = np.cross(d, a)
        R = (r0 + (r1 - r0) * t)
        L = np.linalg.norm(C[-1] - C[0]) / n * 1.06
        m = max(5, int(round(2 * math.pi * R / 9.0)))
        off = (i % 2) * math.pi / m + rng.uniform(-0.1, 0.1)
        for k in range(m):
            if rng.random() < gap:
                continue
            g = off + 2 * math.pi * k / m
            o = a * math.cos(g) + b * math.sin(g) * flat
            tt = -a * math.sin(g) + b * math.cos(g)
            o = unit(o)
            c = C[j] + o * (R - 1.6 + rng.uniform(-0.7, 0.7))
            w = math.pi * R / m * 0.97
            M = np.stack([tt, d, o])
            lv, mt = rng.uniform(-0.7, 0.8), mat if rng.random() > 0.14 else 'stoned' if rng.random() < 0.6 else 'moss'

            def f(x, y, z, M=M, c=c, w=w, L=L):
                q = [M[h][0] * (x - c[0]) + M[h][1] * (y - c[1]) + M[h][2] * (z - c[2]) for h in range(3)]
                e = [np.maximum(np.abs(k2) - h2, 0) for k2, h2 in zip(q, (w - 1.5, L / 2 - 1.5, 1.6))]
                return e[0] ** 2 + e[1] ** 2 + e[2] ** 2 < 1.45 ** 2
            v.where(c - 9, c + 9, f, mt, lambda x, y, z, lv=lv: lv + 0.9 * (N3(x, y, z, 5.0) > 0.66))


def burn(v, pts, w, mat='lava'):
    """Where the light of it got into him."""
    lo, hi = np.min(pts, 0) - 7, np.max(pts, 0) + 7
    C, _ = spline(pts, 0.7)
    sl = v._box(lo, hi)[0]

    def f(x, y, z):
        d = np.full(np.broadcast(x, y, z).shape, 1e9)
        for c in C:
            d = np.minimum(d, (x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2)
        return (v.m[sl] > 0) & (d < w * w)
    v.where(lo, hi, f, mat)


def chain(v, pts, k=1.0, mat='iron'):
    """Links as thick as an arm."""
    C, _ = spline(pts, 0.5)
    L, i, flip = 4.6 * k, 0, 0
    D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    while i * L < D[-1]:
        j = min(int(np.searchsorted(D, i * L)), len(C) - 2)
        c, d = C[j], unit(C[j + 1] - C[j])
        a = unit(np.cross(d, (0.2, 1, 0.1) if abs(d[1]) < 0.8 else (1, 0, 0)))
        b = np.cross(d, a)
        if flip:
            a, b = b, a

        def f(x, y, z):
            u = (x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2]
            p = (x - c[0]) * a[0] + (y - c[1]) * a[1] + (z - c[2]) * a[2]
            q = (x - c[0]) * b[0] + (y - c[1]) * b[1] + (z - c[2]) * b[2]
            e = np.hypot(np.maximum(abs(u) - 1.7 * k, 0), p) - 1.9 * k
            return e * e + q * q < (1.0 * k) ** 2
        v.where(c - 5 * k, c + 5 * k, f, mat, 1.0 if flip else 0.1)
        i, flip = i + 1, 1 - flip


# ------------------------------------------------------------------------------------------------ what he holds
def star(v):
    v.to('star')
    c, lo, hi = STAR, STAR - SR - 7, STAR + SR + 7
    rng = np.random.default_rng(5)
    nb = rng.normal(size=(24, 3))
    nb /= np.linalg.norm(nb, axis=1)[:, None]                                    # broken into facets, like flint
    off = rng.uniform(0.80, 1.02, 24) * SR

    def dist(x, y, z):
        X, Y, Z = x - c[0], y - c[1], z - c[2]
        d = np.sqrt(X * X + Y * Y + Z * Z) - SR * 1.02
        for n, o in zip(nb, off):
            d = np.maximum(d, X * n[0] + Y * n[1] + Z * n[2] - o)
        return d + 2.6 * (N3(x, y, z, 11.0) - 0.5)
    # the cracks: where two sheets of noise cross
    crack = lambda x, y, z: np.minimum(abs(N3(x + 90, y * 0.9, z, 21.0) - 0.5), abs(N3(x, y + 50, z + 30, 15.0) - 0.47) * 1.5)
    v.where(lo, hi, lambda x, y, z: dist(x, y, z) < -5.5, 'lavad', 0)
    v.where(lo, hi, lambda x, y, z: (lambda d, k: (d < 0) & ((k > 0.030) | (d < -3.4)) & (d > -6.5))(dist(x, y, z), crack(x, y, z)), 'rock', lambda x, y, z: 1.5 * (N3(x, y, z, 6.0) - 0.45) + 1.0 * (crack(x, y, z) < 0.055))
    v.where(lo, hi, lambda x, y, z: (lambda d, k: (d < -1.2) & (d > -6.5) & (k <= 0.030))(dist(x, y, z), crack(x, y, z)), 'lava', 0)
    v.where(lo, hi, lambda x, y, z: (dist(x, y, z) < 0) & (dist(x, y, z) > -1.6) & (N3(x, y, z, 8.0) > 0.60) & (crack(x, y, z) > 0.03), 'rockd', 0)
    # the wound on its brow: the side it fell with, open to the light inside
    w = c + unit((0.50, 0.30, 0.81)) * SR
    v.cut(w - 22, w + 22, lambda x, y, z: ((x - w[0]) ** 2 + (y - w[1]) ** 2 + (z - w[2]) ** 2) < (15.0 + 7 * (N3(x, y, z, 6.0) - 0.5)) ** 2)
    v.where(w - 26, w + 26, lambda x, y, z: (dist(x, y, z) < -2.5) & (((x - w[0]) ** 2 + (y - w[1]) ** 2 + (z - w[2]) ** 2) < 21 ** 2) & (((x - w[0]) ** 2 + (y - w[1]) ** 2 + (z - w[2]) ** 2) > 14.0 ** 2), 'lava', 0)
    for i in range(9):                                                            # splinters that never finished falling: they turn round it
        a = i * 2.4 + 0.5
        d = P(math.cos(a) * 1.0, 0.25 + 0.55 * math.sin(i * 1.7), math.sin(a) * 1.0)
        q = c + unit(d) * (SR + 8 + 4 * rng.random())
        v.to('lasca%d' % i)
        e = unit(rng.normal(size=3))
        k = rng.uniform(2.0, 3.8)
        v.tube([q - e * k * 1.9, q, q + e * k * 1.9], 0.5, 0.5, 'rock', (0.4, 1.2), mid=k, facets=4)
        v.ball(q, (k * 0.42,) * 3, 'lava')


def bindings(v):
    """The chains they threw over it so that it would stay with him."""
    v.to('chains')
    for t, tilt in ((0.0, 0.10), (1.15, -0.2), (-1.15, 0.24)):
        pts = []
        for i in range(25):
            a = -2.55 + 5.1 * i / 24
            o = P(math.sin(a) * math.cos(t) , math.cos(a), math.sin(a) * math.sin(t) + tilt * math.cos(a))
            pts.append(STAR + unit(o) * (SR + 1.2))
        chain(v, pts, 1.12)
    for s in (1, -1):                                                             # two that gave way long ago hang from the collar
        v.to('cor' + ('L' if s > 0 else 'R'))
        chain(v, [P(13 * s, 89.5, 24.5), P(14.5 * s, 79, 27), P(15 * s, 66 if s > 0 else 71, 26)], 0.9)


# ------------------------------------------------------------------------------------------------ himself
def legs(v):
    for s, kn, an in ((1, P(24, 34, 12), P(22, 7, 5)), (-1, P(-26, 32, 6), P(-25, 7, -7))):
        k = 'L' if s > 0 else 'R'
        v.to('th' + k)
        h = HIP + (10.5 * s, UP - 1, 0)
        courses(v, [h, (h + kn) / 2 + (2.5 * s, 1.5, 2.5), kn], 12.2, 8.8, 5, 20 + s)
        v.to('sh' + k)
        courses(v, [kn, (kn + an) / 2 + (1.0 * s, 0, -2), an], 9.4, 7.0, 5, 30 + s)
        block(v, kn + (1.0 * s, 1, 6.5), (6.6, 6.2, 4.6), 'bronze', 0.3, yaw=14 * s, pitch=-10, round_=3.4)                     # bronze over the knee, as on the gates
        v.ball(kn + (1.5 * s, 1, 11.2), (2.2, 2.2, 1.4), 'bronzed', 0.8)
        for q in (0.35, 0.7):
            c = kn + (an - kn) * q
            v.where(c - 13, c + 13, lambda x, y, z: (abs(y - c[1]) < 1.3) & (abs(np.hypot(x - c[0], z - c[2]) - 9.2 + 1.6 * q) < 1.4), 'rope', lambda x, y, z: 0.8 * ((np.floor((x + y + z) / 1.6) % 2) < 1))
        if s < 0:                                                                # a prop of the scaffold, still tied to his shin
            v.tube([an + (-10, -6, 5), kn + (-11, 6, 2), kn + (-9, 18, -2)], 1.9, 1.7, 'wood', (0, 0.8))
            v.tube([an + (-13, 6, 9), kn + (-8, -2, -6)], 1.3, 1.3, 'woodd', (0.4, 0.8))
        v.to('ft' + k)
        f = P(an[0] + 1.5 * s, 0, an[2])
        block(v, f + (0, 4.2, 1), (9.4, 4.8, 9.0), 'stone', 0, yaw=12 * s, chip=1.6, seed=3)
        for i in range(3):
            block(v, f + ((i - 1) * 5.6 + 1.6 * s, 3.0, 11.5 - 1.4 * abs(i - 1)), (2.9, 3.3, 4.6), 'stone', 0.4, yaw=12 * s + 7 * (i - 1), chip=1.0, seed=i)
        v.ball(f + (-4, 7.6, -4), (6, 2.2, 5), 'moss', 0.6, rough=1.2, over=False)


def hips(v):
    v.to('hips')
    v.ball(HIP + (0, 1, 0), (16, 9.5, 12), 'stoned', -0.3)
    for i in range(9):
        a = math.radians(-160 + 40 * i)
        o = P(math.sin(a), 0, math.cos(a))
        block(v, HIP + (o[0] * 15.5, 1.5, o[2] * 11.5), (5.2, 5.4, 2.6), 'stone', 0.2 * (i % 3) - 0.3, yaw=math.degrees(a), chip=1.0, seed=i)
    c = HIP + (0, 8.4, 0.4)                                                      # a belt cut from the city's gate
    v.where(c - (22, 4, 18), c + (22, 4, 18), lambda x, y, z: (lambda r: (r < 1.12) & (r > 0.86) & (abs(y - c[1]) < 3.1))(np.hypot(x / 18.2, (z - c[2]) / 14.2)), 'bronze', lambda x, y, z: 0.9 * (abs(y - c[1]) > 2.1) - 0.5 + 1.1 * ((np.floor(np.arctan2(x, z - c[2]) * 9) % 3) < 1))
    block(v, c + (0, -1, 15), (6.4, 7.0, 2.6), 'bronze', 0.4, round_=2.6)
    v.where(c + (-5, -6, 15), c + (5, 5, 19.5), lambda x, y, z: (abs(np.hypot(x, y - c[1] + 1) - 3.4) < 0.9), 'bronzed', 1.2)
    v.to('banner')                                                               # the banner of a city that is not there
    rng = np.random.default_rng(8)
    for i in range(5):
        x = -11.5 + 4.7 * i
        rag(v, rng, (x, 50, 9.0 - abs(x) * 0.12), (x + 5.2, 50, 9.0 - abs(x + 5) * 0.12), rng.uniform(25, 36), 'cloth' if i % 2 else 'clothd', wide=0.04, out=(0, 0, 3.0), lvl=0.5, torn=0.3)
    for i in range(6):
        x = -14 + 4.9 * i
        rag(v, rng, (x, 52, -18), (x + 5.4, 52, -18), rng.uniform(26, 40), 'clothd' if i % 2 else 'cloth', wide=0.05, out=(0, 0, -4.0), lvl=0.3, torn=0.35)


def torso(v):
    v.to('belly')
    courses(v, [HIP + (0, 7, 0), P(0, 62, -6), P(0, 71, -3)], 11.5, 15.0, 2, 41, flat=0.84)
    burn(v, [P(3, 54, 7), P(5, 60, 8), P(2, 66, 11), P(4, 74, 15)], 1.3)
    v.to('chest')
    v.tube([P(0, 69, -4), CHEST, P(0, 93, 5)], 16, 17, 'stoned', (-0.6, -0.3), flat=(1.25, 1, 0.9))
    rng = np.random.default_rng(12)
    for s in (1, -1):
        for (x, y, z, w, h, d, yw, pt) in ((8.6, 88, 20.5, 8.4, 7.6, 4.0, 16, -18), (9.2, 75.5, 17.0, 7.6, 5.0, 3.8, 20, 6), (20.5, 82, 12, 4.6, 8.0, 7.5, 8, 0), (18.5, 70.5, 8, 4.4, 5.4, 7.0, 8, 0),
                                           (9.0, 90, -14, 8.6, 7.6, 4.2, 180, 8), (9.0, 76, -16.5, 8.2, 6.0, 4.0, 180, -4), (22.0, 84, -5, 4.4, 9.0, 7.4, 8, 0)):
            block(v, (x * s, y, z), (w, h, d), 'stone' if rng.random() > 0.12 else 'stoned', rng.uniform(-0.5, 0.5), yaw=yw * s, pitch=pt, round_=3.0, chip=2.0, seed=int(x + y))
    v.cut((-14, 74, 12), (16, 97, 30), lambda x, y, z: abs(x - 1.5 * np.sin(y * 0.5) + 0.5) < 1.5)                  # he split down the middle, slowly
    v.to('heart')
    v.ball((0, 82, 12.5), (4.6, 8.6, 5.0), 'lava', rough=0.5)
    v.to('chest')
    for s in (1, -1):
        burn(v, [P(2 * s, 86, 22), P(9 * s, 91, 23), P(16 * s, 93, 18), P(24 * s, 97, 8)], 1.25)
        burn(v, [P(1.5 * s, 78, 20), P(8 * s, 74, 20), P(14 * s, 76, 18)], 1.0, 'lavad')
    # the yoke: timbers from the scaffold, strapped on so that his neck would hold
    for s in (1, -1):
        v.tube([P(5 * s, 101.5, -20), P(21 * s, 100.5, -13), P(33 * s, 101, -7)], 2.6, 2.3, 'wood', (0.2, 0.8))
        v.tube([P(12 * s, 62, -19), P(13 * s, 84, -23), P(11 * s, 106, -25)], 2.2, 1.9, 'wood', (0, 0.9))
        v.tube([P(11 * s, 106, -25), P(11.5 * s, 111, -26)], 1.9, 0.6, 'wood', (1, 2.2))
    for y in (70, 84, 97):
        v.tube([P(-15, y, -23.5), P(15, y + 1.5, -23.5)], 1.6, 1.6, 'woodd', (0.5, 0.9))
        for s in (1, -1):
            v.ball((12.5 * s, y + 0.8, -23.5), (3.0, 2.0, 3.0), 'rope', 0.8)
    v.ball((-16, 99, 6), (8, 2.6, 8), 'moss', 0.5, rough=1.2, over=False)
    v.ball((19, 98, 3), (7, 2.2, 7), 'moss', 0.5, rough=1.2, over=False)
    v.to('collar')
    c = P(0, 92, 16)
    v.where(c - (22, 8, 22), c + (22, 8, 14), lambda x, y, z: (lambda r: (abs(r - 1) < 0.13) & (abs(y - c[1] + 0.34 * (z - c[2])) < 2.7))(np.hypot(x / 17.5, (z - c[2] + 4) / 15.5)), 'bronze', lambda x, y, z: 1.0 * (abs(y - c[1] + 0.34 * (z - c[2])) > 1.8) - 0.4)
    for s in (1, -1):
        v.ball((13 * s, 89.5, 23.5), (2.8, 2.8, 2.2), 'bronzed', 0.8)


def prayers(v):
    """Slips of paper tied to him by those who stayed a little longer."""
    rng = np.random.default_rng(33)
    v.to('papers')
    for p, n in ((P(-15, 88, 21.5), 4), (P(-22, 79, 19), 3), (P(21, 76, 19.5), 3)):
        for i in range(n):
            q = p + (i * 2.9, rng.uniform(-1.5, 1.5), 0)
            v.sheet([q, q + (rng.normal() * 0.4, -5, 1.0), q + (rng.normal(), -rng.uniform(8, 13), 0.6)], [q + (2.2, 0, 0), q + (2.2, -5, 1.0), q + (2.2, -rng.uniform(8, 13), 0.6)], 1.1, 'paper', 0.3, over=True)
            v.ball(q + (1.1, -4, 1.5), (0.7, 1.3, 0.8), 'cloth', 0)


def arms(v):
    for s in (1, -1):
        k = 'L' if s > 0 else 'R'
        v.to('up' + k)
        v.ball(SH[s], (11.5, 10.5, 11), 'stoned', -0.3)
        for i in range(5):                                                       # the shoulder: a capstone, and bronze over it
            a = (i - 2) * 0.72
            block(v, SH[s] + (7.4 * s * math.cos(a), 3.0 - 1.6 * abs(i - 2) * 0.5, 9.0 * math.sin(a)), (4.6, 7.0, 4.4), 'stone', 0.3 * (i % 2), yaw=math.degrees(a) * -s, roll=-16 * s, chip=1.4, seed=i)
        courses(v, [SH[s] + (4 * s, 1, 0), (SH[s] + EL[s]) / 2 + (0, -1.5, 1), EL[s]], 9.6, 8.0, 3, 50 + s)
        v.to('fo' + k)
        block(v, EL[s] + (3.2 * s, -2, 0), (5.6, 6.6, 6.6), 'stone', 0.5, roll=18 * s, round_=3.4, chip=1.5)
        courses(v, [EL[s], (EL[s] + HA[s]) / 2 + (3.0 * s, 0, 1), HA[s] + (0.5 * s, -4, 0)], 9.0, 7.0, 4, 60 + s)
        c, d = EL[s] + (HA[s] - EL[s]) * 0.72 + (1.2 * s, 0, 0.3), unit(HA[s] - EL[s])
        v.where(c - 14, c + 14, lambda x, y, z: (lambda h, q: (abs(h) < 4.4) & (q < 9.3 ** 2) & (q > 6.6 ** 2))((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2], (x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2 - ((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2]) ** 2),
                'bronze', lambda x, y, z: (lambda h: 1.1 * (abs(h) > 3.3) - 0.4)((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2]))
        burn(v, [HA[s] + (0, 0, 7), HA[s] + (3 * s, -9, 8), EL[s] + (-4 * s, 12, 8), EL[s] + (-3 * s, 2, 9)], 1.5)
        burn(v, [HA[s] + (4 * s, -2, 5), HA[s] + (7 * s, -12, 4), EL[s] + (4 * s, 9, 8)], 1.1, 'lavad')
        v.to('up' + k)
        burn(v, [EL[s] + (-4 * s, 2, 9), (SH[s] + EL[s]) / 2 + (0, 2, 10), SH[s] + (2 * s, 3, 11)], 1.2, 'lavad')
        v.to('ha' + k)
        hand(v, s)


def palm(s):
    """The frame of a hand: where the palm looks (at the star), where the fingers go, and the side of the thumb."""
    n = unit(STAR - HA[s])
    up = unit(P(0, 1, 0) - n * n[1])
    return n, up, np.cross(n, up) * s


FINGER = ((0.43, 2.55, 0.02), (0.49, 2.95, 0.0), (0.51, 3.05, 0.0), (0.47, 2.9, 0.01))      # little, ring, middle, index: how far round the star it reaches, how thick, how low it starts


def fingers(s):
    """Every finger: its name, the knuckle, the joint, the tip and how thick it is. They lie against the star."""
    n, up, th = palm(s)
    k = 'L' if s > 0 else 'R'
    on = lambda a, b, h: STAR + unit(-n * math.cos(a) * math.cos(b) + up * math.sin(a) + th * math.sin(b) * math.cos(a)) * (SR + h)
    out = []
    for i, (far, r, low) in enumerate(FINGER):
        g = (i - 1.5) * 0.140
        out.append(('d%d' % i + k, on(0.155 - low, g, 4.0), on(0.155 + (far - 0.155) * 0.52, g * 1.10, 4.8), on(far, g * 1.16, 3.2), r))
    out.append(('d4' + k, on(-0.06, 0.20, 3.6), on(0.045, 0.37, 4.6), on(0.17, 0.45, 3.4), 3.2))
    return out


def hand(v, s):
    """A mason's hand in dressed stone. Each finger is two stones, and closes."""
    k = 'L' if s > 0 else 'R'
    n, up, th = palm(s)
    at = lambda a, b, c: HA[s] + up * a + th * b + n * c
    F = fingers(s)
    v.to('ha' + k)
    v.ball(at(-1.5, 0, -0.6), (6.3, 6.3, 6.3), 'stoned', 0)
    slab = lambda X, a, b, c, ra, rb, rc, round_: (lambda q: np.maximum(abs(q[0]) - (ra - round_), 0) ** 2 + np.maximum(abs(q[1]) - (rb - round_), 0) ** 2 + np.maximum(abs(q[2]) - (rc - round_), 0) ** 2 < round_ ** 2)([sum((X[i] - HA[s][i]) * e[i] for i in range(3)) - o for e, o in ((up, a), (th, b), (n, c))])
    for (a, b, c, ra, rb, rc), mat, lvl in (((1.0, 0.2, -0.2, 5.6, 7.3, 3.5), 'stone', 0.2), ((3.2, -3.8, -2.6, 3.6, 3.3, 2.6), 'stone', 0.7), ((3.4, 3.3, -2.7, 3.8, 3.5, 2.6), 'stone', 0.5), ((-2.6, 4.4, 0.8, 3.6, 3.4, 3.4), 'stone', 0.1)):
        v.where(HA[s] - 14, HA[s] + 14, lambda x, y, z: slab((x, y, z), a, b, c, ra, rb, rc, 1.8), mat, lvl)
    v.where(HA[s] - 14, HA[s] + 14, lambda x, y, z: slab((x, y, z), 3.3, -0.3, -4.9, 4.2, 0.55, 1.4, 0.5), 'stoned', -0.4)      # the seam between two stones
    burn(v, [at(-3, -5, -2.5), at(0, -1, -4.6), at(4.5, 0.5, -5.0)], 0.9, 'lavad')
    for name, a, b, c, r in F:
        v.to('ha' + k)
        if name[1] != '4':
            v.ball(a - n * 0.3, r + 0.35, 'stoned', 0.5)                         # the knuckle stays with the palm
        v.to(name + 'a')
        d, e = unit(b - a), unit(c - b)
        v.ball(a, r - 0.25, 'stoned', -0.2)
        v.tube([a + d * 1.0, (a + b) / 2, b - d * 0.5], r, r - 0.1, 'stone', (0.3, 0.8), facets=4)
        v.to(name + 'b')
        v.ball(b, r - 0.05, 'stoned', 0.3)
        v.tube([b + e * 0.9, (b + c) / 2, c], r - 0.15, r - 0.75, 'stone', (0.6, 0.3), facets=4)
        v.ball(c, r - 0.55, 'stoned', -0.5)                                         # what was sunk in the star came out burnt


def head(v):
    """Bowed as far as it goes. The face was carved by his own people: they gave him a calm one."""
    c = HEAD
    v.to('neck')
    courses(v, [P(0, 90, 10), P(0, 92, 18), c + (0, 1, -4)], 8.5, 7.5, 2, 71)
    v.to('head')
    a = math.radians(9)                                                         # bowed
    ca, sa = math.cos(a), math.sin(a)
    L = lambda x, y, z: (x - c[0], (y - c[1]) * ca + (z - c[2]) * sa, -(y - c[1]) * sa + (z - c[2]) * ca)
    lo, hi = c - 18, c + 18
    W = lambda X, Y, Z: c + P(X, Y * ca - Z * sa, Y * sa + Z * ca)

    def on(f, mat, lvl=0.0, over=True):
        v.where(lo, hi, lambda x, y, z: f(*L(x, y, z)), mat, lvl, over)
    jaw = lambda Y: 8.6 - 0.030 * np.maximum(-Y, 0) ** 1.9
    on(lambda X, Y, Z: (np.maximum(abs(X) - (jaw(Y) - 3), 0) ** 2 + np.maximum(abs(Z + 1) - 6.4, 0) ** 2 + np.maximum(abs(Y) - 8.4, 0) ** 2) < 9.5, 'stone', lambda x, y, z: 0.5 - 1.2 * (N3(x, y, z, 6.0) > 0.66))
    sl = v._box(lo, hi)[0]
    cut = lambda f: v.cut(lo, hi, lambda x, y, z: f(*L(x, y, z)))
    for s in (1, -1):
        cut(lambda X, Y, Z: (((X * s - 3.9) / 2.9) ** 2 + ((Y - 0.8 + 0.18 * (X * s - 3.9)) / 1.7) ** 2 < 1) & (Z > 5.4))                      # eyes
        on(lambda X, Y, Z: (((X * s - 3.9) / 2.3) ** 2 + ((Y - 0.6 + 0.18 * (X * s - 3.9)) / 1.0) ** 2 < 1) & (abs(Z - 5.0) < 1.2), 'lava')
        on(lambda X, Y, Z: (abs(Y - 3.9 + 0.22 * (X * s - 3.4)) < 1.35) & (X * s > 0.4) & (X * s < 8.2) & (Z > 6) & (Z < 9.9), 'stone', 1.2)           # brow
        v.tube([W(4.0 * s, -1.2, 8.2), W(4.6 * s, -5, 8.4), W(4.2 * s, -9, 7.6)], 0.75, 0.6, 'lavad')                                       # it runs out of his eyes
    v.tube([W(0, 3.4, 8.0), W(0, -3.0, 10.6)], 1.3, 2.1, 'stone', (1.0, 1.6), facets=4)
    cut(lambda X, Y, Z: (abs(Y + 5.6 - 0.02 * X * X) < 0.7) & (abs(X) < 4.0) & (Z > 7.4))
    for i in range(7):                                                           # a beard laid in courses too
        x = (i - 3) * 2.6
        n = 4 - abs(i - 3) // 2
        for j in range(n):
            block(v, W(x, -9.0 - 4.0 * j, 6.4 - 0.35 * abs(x) + 0.6 * j), (1.5, 2.3, 3.4), 'stone' if (i + j) % 4 else 'stoned', 0.5 - 0.3 * j, pitch=9, round_=0.9)
    v.ball(W(0, 9.0, -1.5), (9.0, 5.2, 9.2), 'stone', 0.2, rough=0.4)
    # a crown of little towers: the wall he built
    on(lambda X, Y, Z: (abs(np.hypot(X / 1.0, (Z + 1) / 1.05) - 9.6) < 1.5) & (abs(Y - 8.0) < 2.3), 'bronze', lambda x, y, z: 0.3)
    for i in range(10):
        g = 2 * math.pi * i / 10 + 0.31
        if i in (3, 7):
            continue
        q = (9.8 * math.sin(g), 11.4, -1 + 10.2 * math.cos(g))
        block(v, W(*q), (1.9, 2.9, 1.7), 'bronze', 0.5, yaw=math.degrees(g), pitch=9, round_=0.7)
    v.ball(W(-4, 9.5, -3), (5, 2.0, 5), 'moss', 0.5, rough=1.0, over=False)


def pieces(wide=12, high=13):
    v = Layers(wide, high, 61)
    star(v)
    bindings(v)
    legs(v)
    hips(v)
    torso(v)
    arms(v)
    prayers(v)
    head(v)
    for n, p in v.parts.items():                                                 # he stands on long legs
        if n[:2] not in ('th', 'sh', 'ft'):
            for q in (p.m, p.l):
                q[:, UP:] = q[:, :-UP].copy()
                q[:, :UP] = 0
    return v


def whole():
    v = pieces().whole()
    crumbs(v)
    return v


def show(v, name, size, look, tex=None):
    from PIL import Image
    out, tex = sys.argv[1], textures() if tex is None else tex
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 4:
        yaw, pitch, zoom = map(float, sys.argv[2:5])
        look = tuple(map(float, sys.argv[5].split(','))) if len(sys.argv) > 5 else look
        preview(v, tex, yaw, pitch, 1000, 1000, zoom=zoom, look=look, bg=(74, 78, 92)).save(os.path.join(out, name + '_1.png'))
    else:
        im = Image.new('RGB', (1500, 1500))
        for i, (yaw, pitch) in enumerate(((0, 3), (38, 6), (90, 3), (205, 10))):
            im.paste(preview(v, tex, yaw, pitch, 750, 750, zoom=size, look=look, bg=(74, 78, 92)), (750 * (i % 2), 750 * (i // 2)))
        im.save(os.path.join(out, name + '.png'))
    print('voxels', int((v.m > 0).sum()))


if __name__ == '__main__':
    use()
    show(whole(), 'atlante', 3.45, (0, 92, 0))
