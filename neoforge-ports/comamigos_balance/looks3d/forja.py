"""The Forge of Hearts: the last of them. Every heart the company ate was made in it, and it has come for what it lent.
It has no legs: two arms as thick as towers drag the anvil it grew on, and four thin ones never stop working. What beats in its chest is the first heart.
Every piece goes on a layer of its own. Space: px (16 = one block), front = +z, ground on y = 0.
usage: python forja.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from andor import P, unit  # noqa: E402
from atlante import block, burn, chain, show  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, Noise, spline  # noqa: E402

SEALS = ['s%d' % i for i in range(1, 9)]
SET = ['', 'iron', 'irond', 'edge', 'brass', 'brassd', 'flesh', 'fleshd', 'sinew', 'ash', 'wood', 'lava', 'hot'] + SEALS
RAMPS = {
    'iron': '#17181c #22242a #2e3138 #3c4048 #4c515a #60666f',
    'irond': '#08090b #0e0f12 #15171b #1d2025 #272a30 #33373e',
    'edge': '#5d6068 #777b84 #9095a0 #aab0ba #c6cbd3 #e4e8ed',
    'brass': '#4a3214 #6b491d #8c632a #ad803c #cc9f55 #e8c680',
    'brassd': '#20150a #302010 #443018 #5a4022 #70522e #88673c',
    'flesh': '#2a0908 #400f0c #5a1712 #76211a #923025 #ae4534',
    'fleshd': '#100303 #1b0605 #290a08 #380f0c #491612 #5b1e18',
    'sinew': '#4b2018 #663026 #824436 #9c5b48 #b5755f #cb927b',
    'ash': '#4d4a48 #615d5a #76716d #8b8681 #a19b95 #b8b2ab',
    'wood': '#1d130c #2a1c12 #39281b #493525 #5b4431 #6e543e',
    'lava': '#c23c08 #e0560f #f5761d #ff9a38 #ffbe62 #ffe29c',
    'hot': '#ffb648 #ffcb6c #ffdd92 #ffebb8 #fff6dc #ffffff',
    's1': '#8b8d92 #a5a7ac #bfc1c6 #d5d7db #e8eaec #ffffff', 's2': '#d8501a #ee6c22 #ff8a34 #ffab55 #ffcc84 #ffe9bd', 's3': '#1f9a8a #2fb8a6 #4dd2c0 #7ce8da #b0f6ec #e0fffb',
    's4': '#6fa8d8 #8fc2ea #b0d9f6 #cdeafc #e6f6ff #ffffff', 's5': '#c98a10 #e0a51e #f2c038 #fbd765 #ffea9a #fff7d2', 's6': '#1f9a4a #2fb860 #4dd27c #7ce8a0 #b0f6c6 #e0ffea',
    's7': '#3a72e0 #5590f4 #7aaeff #a2caff #cae2ff #f0f7ff', 's8': '#a01410 #c0201a #dc3226 #f04c3a #fa7560 #ffb0a0',
}
fl = np.floor


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update(ID[m] for m in ['lava', 'hot'] + SEALS)


def textures():
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        v = 0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2)
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


N3 = Noise(97)
HEART = P(0, 92, 6)
SH = {1: P(43, 118, 2), -1: P(-43, 120, 2)}
EL = {1: P(80, 84, 2), -1: P(-83, 90, 6)}
HA = {1: P(68, 20, 40), -1: P(-66, 21, 46)}
MASK = P(0, 139, 25)


def ringed(v, pts, r0, r1, at, mat='iron', rim='brass', w=3.0, fat=1.16):
    """Bands of iron shrunk on to a limb, each with its rim."""
    C, _ = spline(pts, 0.5)
    for t in at:
        j = int((len(C) - 1) * t)
        d = unit(C[min(j + 3, len(C) - 1)] - C[max(j - 3, 0)])
        r = (r0 + (r1 - r0) * t) * fat

        def f(x, y, z, c=C[j], h=w, r=r):
            q = (x - c[0], y - c[1], z - c[2])
            u = q[0] * d[0] + q[1] * d[1] + q[2] * d[2]
            return (abs(u) < h) & (q[0] ** 2 + q[1] ** 2 + q[2] ** 2 - u * u < r * r)
        v.where(C[j] - r - w - 1, C[j] + r + w + 1, f, mat, 0.3)
        for s in (1, -1):
            c = C[j] + d * s * w
            v.where(c - r - 3, c + r + 3, lambda x, y, z, c=c, r=r: f(x, y, z, c, 1.0, r + .9), rim, 0.8)


def muscle(v, pts, r0, r1, seed, n=7):
    """Cords of meat twisted round iron."""
    C, T = spline(pts, 0.5)
    v.tube(pts, r0 * .82, r1 * .82, 'irond', (-.5, 0), mid=(r0 + r1) / 2 * .95)
    d = unit(C[-1] - C[0])
    a = unit(np.cross(d, (0.2, 0.1, 1)))
    b = np.cross(d, a)
    for k in range(n):
        q = []
        for t in np.linspace(0, 1, 7):
            j, g = int((len(C) - 1) * t), 2 * math.pi * k / n + 1.5 * t + seed
            R = (r0 + (r1 - r0) * t) * (.72 + .22 * math.sin(math.pi * t))
            q.append(C[j] + (a * math.cos(g) + b * math.sin(g)) * R)
        v.tube(q, r0 * .36, r1 * .36, ('flesh', 'fleshd', 'flesh', 'sinew')[k % 4], (-.5, .7))


def anvil(v):
    """What it grew on. The horn goes before, like a prow; the face still holds what runs out of the heart."""
    v.to('anvil')
    lv = lambda x, y, z: .9 * (N3(x, y, z, 8.0) > .60) - .6 * (N3(x + 9, y, z, 5.0) > .66)
    foot = lambda y: np.interp(y, (0, 9, 14, 24, 33, 38, 52), (1.0, 1.0, .74, .52, .66, 1.02, 1.02))
    v.where((-40, 0, -50), (40, 52, 40), lambda x, y, z: (abs(x) < 37 * foot(y) - .8 * (y % 9 < 1)) & (abs(z + 4) < 33 * foot(y)) & (abs(x) / (37 * foot(y)) + abs(z + 4) / (33 * foot(y)) < 1.72), 'iron', lv)
    v.tube([(0, 45, 24), (0, 45.5, 46), (0, 49, 70)], 15, 1.2, 'iron', (.2, 1.2), flat=(1.25, .62, 1), rpow=.8)
    v.where((-42, 36, -44), (42, 41, 42), lambda x, y, z: (v.m[v._box((-42, 36, -44), (42, 41, 42))[0]] > 0) & (abs(y - 38.5) < 1.6), 'brass', .5)
    v.where((-42, 9, -44), (42, 13, 42), lambda x, y, z: (v.m[v._box((-42, 9, -44), (42, 13, 42))[0]] > 0) & (abs(y - 10.5) < 1.2), 'brass', .3)
    for i in range(-3, 4):                                                       # rivets
        v.ball((i * 10.5, 5, 29.2), (2, 2, 1.6), 'brass', 1)
    v.where((-24, 50, -24), (24, 55, 30), lambda x, y, z: (x / 21) ** 2 + ((z - 3) / 22) ** 2 + .5 * (N3(x, y * 0, z, 7.0) - .5) < 1, 'lava')
    v.where((-15, 51, -14), (15, 56, 22), lambda x, y, z: ((x / 11) ** 2 + ((z - 4) / 13) ** 2 + .5 * (N3(x, y * 0, z, 6.0) - .5) < 1) & (y < 54), 'hot')
    for q, w in (([(6, 51, 20), (9, 48, 29.5), (8, 36, 30), (9, 27, 18), (8, 14, 21), (8, 5, 30), (9, 1, 32)], 2.4), ([(-10, 51, 18), (-15, 46, 30), (-14, 36, 29), (-13, 24, 18)], 1.9), ([(1, 51, 24), (0, 54, 40), (-7, 47, 50), (-8, 41, 50)], 1.9)):
        v.tube(q, w, w * .8, 'lava')


def body(v):
    """A furnace in the shape of a chest: closed behind, ribs before."""
    v.to('torso')
    v.tube([(0, 50, -8), (0, 62, -10), (0, 74, -10)], 15, 24, 'irond', (-.6, 0), flat=(1.15, 1, .9))
    for i in range(5):                                                           # the cords that hold it down to the anvil
        a = -1.2 + .6 * i
        for s in (1, -1):
            v.tube([(s * (18 + 3 * abs(a)), 78, a * 14 - 4), (s * (15 + 2 * i), 62, a * 13 - 4), (s * (21 + 2 * i), 48, a * 15 - 3)], 4.2, 3.2, ('flesh', 'fleshd', 'sinew')[i % 3], (-.3, .5))
    c, r = P(0, 96, -2), P(41, 38, 31)
    e = lambda x, y, z: np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)
    v.where(c - r - 1, c + r + 1, lambda x, y, z: (e(x, y, z) < 1) & (e(x, y, z) > .84) & ((z < -4 + .18 * abs(x)) | (y > 118)), 'irond', lambda x, y, z: .7 * (N3(x, y, z, 9.0) > .58) - .2)
    fire = lambda x, y, z: (e(x, y, z) < .80) & (e(x, y, z) > .70) & (z < -2) & (y < 106 + 16 * (N3(x, y * .3, z, 6.0) - .5))
    v.where(c - r - 1, c + r + 1, lambda x, y, z: (e(x, y, z) < .86) & (e(x, y, z) > .78) & (z < 0), 'fleshd', lambda x, y, z: 1.5 * (N3(x, y, z, 6.0) - .5))
    v.where(c - r - 1, c + r + 1, fire, 'lava')
    v.where(c - r - 1, c + r + 1, lambda x, y, z: fire(x, y, z) & (y < 88) & (abs(x) < 20), 'hot')
    for k, y in enumerate((68, 78, 88, 98, 108)):                                # ribs, and the gap they leave is its mouth
        k2 = math.sqrt(max(.1, 1 - ((y - 96) / 40) ** 2))
        for s in (1, -1):
            gap = (10, 15, 18, 18, 14)[k]
            q = [(s * 30 * k2, y + 3, -18), (s * 42 * k2, y + 2, 2), (s * 35 * k2, y - 1, 21), (s * gap, y - 6, 32 * k2 + 4)]
            v.tube(q, 4.0, 2.0, 'iron', (.1, .9), flat=(1, 1.25, 1))
            v.tube(q[-2:], 1.1, .8, 'edge', (1, 1.5), over=False)
            v.ball(q[1], (4.6, 4.8, 4.6), 'brass', .5)
    v.tube([(0, 76, -31), (0, 98, -35), (0, 120, -28), (0, 133, -10)], 6, 5, 'iron', (.2, .6), rings=9)
    for s in (1, -1):                                                            # yoke
        v.tube([(0, 128, -4), (22 * s, 129, -2), (43 * s, 120, 0)], 10, 13, 'irond', (0, .4))
        v.ball(SH[s], (19, 17, 18), 'iron', .2, rough=.25)
        for j in range(3):
            v.where(SH[s] - 24, SH[s] + 24, lambda x, y, z: (lambda d, h: (d < 1) & (d > .80) & (abs(h) < 1.3))(((x - SH[s][0]) / 20.5) ** 2 + ((y - SH[s][1]) / 18.5) ** 2 + ((z - SH[s][2]) / 19.5) ** 2, (x - SH[s][0]) * s * .55 + (y - SH[s][1]) * .83 - (-2 + 7 * j)), 'brass', .6)


def heart(v):
    """The first one. Stitched, stapled, still going."""
    v.to('coracao')
    h = HEART
    v.ball(h + (1, -2, 0), (20, 22, 17), 'flesh', .2, rough=.16)
    v.tube([h + (0, -4, 1), h + (-3, -18, 4), h + (-7, -29, 5)], 17, 4.5, 'flesh', (.2, .8))
    v.ball(h + (12, 15, 0), (11, 10, 11), 'fleshd', .6, rough=.2)
    v.ball(h + (-11, 16, 2), (10, 9, 10), 'flesh', .6, rough=.2)
    v.tube([h + (-2, 12, 3), h + (-3, 25, 2), h + (6, 31, -4), h + (14, 26, -12)], 6.5, 5.5, 'sinew', (.2, .7))
    for q, w in (([(-3, 15, 15), (1, 6, 18), (-4, -4, 18), (-3, -16, 17), (-7, -27, 10)], 2.8), ([(1, 6, 18), (10, 2, 15), (15, -8, 9)], 2.0), ([(-4, -4, 18), (-13, -2, 13), (-18, 4, 5)], 2.0), ([(-3, -14, 18), (5, -14, 16), (9, -20, 9)], 1.2), ([(10, 2, 15), (11, 12, 12)], 1.2)):
        burn(v, [h + p for p in map(np.array, q)], w, 'lava')
    burn(v, [h + (-3, 2, 18), h + (-4, -12, 18)], 1.8, 'hot')
    for y, a in ((9, .2), (1, -.2), (-8, .15), (-17, -.1)):                       # staples of brass
        c = h + (-2 + a * 4, y, 18.6 - abs(y - 2) * .09)
        v.tube([c + (-5, a * 6, -1.5), c + (0, 0, .8), c + (5, -a * 6, -1.5)], .9, .9, 'brass', (1, 1))


def pipes(v):
    """What used to be its great vessels: chimneys now."""
    for n, pts, r in (('chamine1', [(17, 126, -12), (22, 146, -18), (20, 168, -24), (25, 190, -28)], 8.5), ('chamine2', [(-15, 127, -12), (-20, 144, -19), (-24, 160, -22), (-22, 174, -26)], 7.5), ('chamine3', [(2, 128, -22), (0, 150, -32), (-4, 166, -36)], 6)):
        v.to(n)
        v.tube(pts, r, r * .82, 'irond', (0, .5))
        ringed(v, pts, r, r * .82, (.12, .45, .78), w=2.0, fat=1.12)
        a, b = P(*pts[-2]), P(*pts[-1])
        d = unit(b - a)
        for lo, hi, R, mt, lv in ((-9, 20, r * 1.25, None, 0), (-3, 0, r * 1.02, 'irond', .5), (0, 4, r * 1.20, 'brass', .6), (1.6, 3, r * .86, 'lava', 0), (1.6, 3.4, r * .48, 'hot', 0), (3, 4.2, r * .86, None, 0)):
            f = lambda x, y, z: (lambda u, q: (u >= lo) & (u < hi) & (q < R * R))((x - b[0]) * d[0] + (y - b[1]) * d[1] + (z - b[2]) * d[2], (x - b[0]) ** 2 + (y - b[1]) ** 2 + (z - b[2]) ** 2 - ((x - b[0]) * d[0] + (y - b[1]) * d[1] + (z - b[2]) * d[2]) ** 2)
            if mt is None:
                if lo == 3:
                    v.cut(b - 30, b + 30, f)
                else:
                    v.cut(b - 30, b + 30, lambda x, y, z: (x - b[0]) * d[0] + (y - b[1]) * d[1] + (z - b[2]) * d[2] > 0)
            else:
                v.where(b - 22, b + 22, f, mt, lv)


def mask(v):
    """No eyes: eight locks, one for each seal that was broken to get here."""
    v.to('cara')
    m = MASK
    v.tube([(0, 124, 2), (0, 133, 10), m + (0, -2, -9)], 9, 8, 'fleshd', (0, .4), rings=6)

    def face(x, y, z):
        u, t, q = x - m[0], y - m[1], z - m[2] + .10 * (y - m[1])
        w = np.interp(t, (-25, -18, -4, 12, 21), (3.0, 9.5, 14.5, 15.5, 10.5))
        return (abs(u) < w) & (t > -25) & (t < 21) & (q < 8 - .030 * u * u) & (q > -9)
    v.where(m - 30, m + 30, face, 'iron', lambda x, y, z: .9 * (N3(x, y, z, 7.0) > .6) + .3)
    sl = v._box(m - 30, m + 30)[0]
    v.where(m - 30, m + 30, lambda x, y, z: (v.m[sl] == ID['iron']) & (abs(x - m[0]) < 1.1) & (z > m[2]), 'edge', .7)
    v.where(m - 30, m + 30, lambda x, y, z: (v.m[sl] == ID['iron']) & ((abs(y - m[1] - 15.5) < 1.5) | (y < m[1] - 20)), 'brass', .5)
    for i in range(8):
        s, k = (1, -1)[i % 2], i // 2
        c = P(m[0] + s * (7.2 - .55 * k), m[1] + 9.5 - 7.6 * k, m[2])
        hole = lambda x, y, z, g=0.0: (((x - c[0]) ** 2 + (y - c[1] - 1.2) ** 2 < (1.9 + g) ** 2) | ((abs(x - c[0]) < .9 + g + .10 * abs(y - c[1])) & (y < c[1] + 1) & (y > c[1] - 3.6 - g)))
        v.where(c - 12, c + 12, lambda x, y, z: (v.m[v._box(c - 12, c + 12)[0]] > 0) & hole(x, y, z, 1.1) & (z > m[2] - 4), 'irond', -1)
        v.where(c - 12, c + 12, lambda x, y, z: (v.m[v._box(c - 12, c + 12)[0]] > 0) & hole(x, y, z) & (z > m[2] - 4), 's%d' % (i + 1))
    for s in (1, -1):                                                            # horns bent out of tongs
        v.tube([m + (12 * s, 15, -2), m + (23 * s, 20, -4), m + (28 * s, 33, 0), m + (21 * s, 45, 6)], 4.2, .8, 'iron', (.2, 1.4), rings=7)
        v.ball(m + (13 * s, 15, -2), 5, 'brass', .6)


def great_arms(v):
    for s, n in ((1, 'R'), (-1, 'L')):
        v.to('br' + n)
        up = [SH[s], (SH[s] + EL[s]) / 2 + (6 * s, 5, -3), EL[s]]
        muscle(v, up, 16, 13, s, 8)
        ringed(v, up, 14, 12, (.50, .80))
        v.to('an' + n)
        W = HA[s] + (0, 10, -3)
        fo = [EL[s], (EL[s] + W) / 2 + (7 * s, 2, -2), W]
        muscle(v, fo, 14, 12, s + 2, 8)
        v.ball(EL[s], (14.5, 14.5, 14.5), 'iron', .3, rough=.2)
        v.tube([EL[s] + (4 * s, 0, -8), EL[s] + (10 * s, 3, -20)], 5.5, .8, 'edge', (0, 1))
        ringed(v, fo, 15, 14, (.38, .62, .86), w=4)
        for a, b in (((0, 3, 8), (0, -2, 11)), ((6 * s, 2, 6), (7 * s, -4, 8))):
            burn(v, [EL[s] * .7 + W * .3 + a, EL[s] * .25 + W * .75 + b], 1.7)
        for k, (t, L) in enumerate(((.30, 15), (.62, 17))):                       # plates laid over the meat, as a smith would armour an ox
            m = EL[s] * (1 - t) + W * t
            dd = unit(W - EL[s])
            out = unit(P(s, .1, .25) - dd * (P(s, .1, .25) @ dd))
            sd = np.cross(dd, out)
            v.where(m - 30, m + 30, lambda x, y, z: (lambda a, b, h: (abs(a) < L) & (abs(b) < 15 - .25 * abs(a)) & (h > 11 - .030 * b * b) & (h < 17.5 - .035 * b * b))(*[(x - m[0]) * q[0] + (y - m[1]) * q[1] + (z - m[2]) * q[2] for q in (dd, sd, out)]), 'iron', lambda x, y, z: (lambda a: 1.4 * (abs(a) > L - 2.2) + .6 * (N3(x, y, z, 8.0) > .6))((x - m[0]) * dd[0] + (y - m[1]) * dd[1] + (z - m[2]) * dd[2]))
        v.to('ma' + n)
        if s > 0:                                                                # a fist to walk on
            block(v, HA[s] + (0, 0, 0), (18, 14, 15), 'iron', .2, yaw=-12, round_=4)
            for i in range(4):
                c = HA[s] + (-13.5 + 9.0 * i, 0, 16 - .7 * i)
                block(v, c + (0, -2, 0), (4.2, 11, 6), 'irond', .8, yaw=-12, round_=2.4)
                v.ball(c + (0, 9.5, .5), (4.4, 3.4, 4.8), 'brass', .7)
            block(v, HA[s] + (-20, -6, 6), (4.5, 6, 9), 'irond', .6, yaw=20)
        else:                                                                    # and the other grew into the hammer
            block(v, HA[s] + (0, 0, 4), (16, 17, 25), 'iron', .1, yaw=10, round_=3)
            for z in (-14, 21):
                block(v, HA[s] + (z * .17, 0, 4 + z), (17.4, 18.4, 2.6), 'brass', .5, yaw=10, round_=2)
            block(v, HA[s] + (4.8, 0, 31), (14, 15, 3), 'edge', -.2, yaw=10, round_=2)
            burn(v, [HA[s] + (-15, 9, 2), HA[s] + (-15, -2, 8), HA[s] + (-15, -10, 4)], 1.8)
            burn(v, [HA[s] + (-6, 17, 12), HA[s] + (4, 17, 4), HA[s] + (0, 17, -4)], 1.8)


def small_heart(v, c, k, mat='flesh', lit=True):
    for s in (1, -1):
        v.ball(c + P(2.6 * s, 2.0, 0) * k, (3.4 * k, 3.4 * k, 3.0 * k), mat, .5)
    v.tube([c + P(0, 1, 0) * k, c + P(-.6, -6.4, 0) * k], 4.0 * k, .8 * k, mat, (.3, .9))
    v.tube([c + P(.6, 3, 0) * k, c + P(1.6, 7.4, 0) * k], 1.5 * k, 1.2 * k, 'sinew' if lit else mat, (.4, .8))
    if lit:
        burn(v, [c + P(-3, 3, 3) * k, c + P(0, -1, 3.6) * k, c + P(-.4, -5, 2) * k], 1.3)


ARMS = {'t1': (P(24, 130, -14), P(64, 146, -20), P(62, 170, 12)), 't2': (P(-24, 130, -14), P(-64, 142, -18), P(-60, 164, 24)),
        't3': (P(30, 122, -12), P(66, 134, 6), P(62, 128, 50)), 't4': (P(-30, 122, -12), P(-70, 132, 6), P(-60, 118, 54))}


def thin_arms(v):
    """Four that never stop: one strikes, one holds, one pours, one opens."""
    for n, (a, b, c) in ARMS.items():
        v.to(n)
        for p, q, r in ((a, b, 5.6), (b, c, 4.6)):
            v.tube([p, (p + q) / 2, q], r * .62, r * .55, 'irond')
            d = unit(q - p)
            o = unit(np.cross(d, (0, 1, .2)))
            for s in (1, -1):
                v.tube([p + o * r * .6 * s, (p + q) / 2 + o * r * .8 * s, q + o * r * .5 * s], r * .42, r * .34, 'fleshd' if s > 0 else 'iron', (.2, .7))
            ringed(v, [p, (p + q) / 2, q], r * .8, r * .7, (.3, .7), w=1.3)
        v.ball(b, 6.2, 'brass', .4)
        v.ball(c, (5.5, 5, 5.5), 'iron', .5)
        for k in range(4):
            g = math.pi / 2 * k + .4
            e = c + P(math.cos(g) * 4.5, 1, math.sin(g) * 4.5)
            v.tube([c, e, c + P(math.cos(g) * 3, 6, math.sin(g) * 3)], 1.9, 1.3, 'irond', (.5, 1))
    c = ARMS['t1'][2]                                                            # the hammer, up
    v.to('martelo')
    u = unit(P(-.28, 1, .30))
    v.tube([c - u * 15, c + u * 34], 2.3, 2.3, 'wood', (.3, .6))
    h = c + u * 36
    block(v, h, (17, 8.5, 8.5), 'iron', .3, yaw=18, pitch=14, roll=15, round_=2)
    for s in (1, -1):
        e = h + unit(P(math.cos(.31), .26, -.31)) * s * 17
        block(v, e, (2.2, 10, 10), 'edge' if s > 0 else 'brass', .6, yaw=18, pitch=14, roll=15, round_=2)
    burn(v, [h + (-10, 1, 8.5), h + (0, 3, 9), h + (9, 1, 7)], 1.5)
    c = ARMS['t2'][2]                                                            # the tongs, and what they hold
    v.to('tenaz')
    u = unit(P(.20, .96, .26))
    o = unit(np.cross(u, (0, 0, 1)))
    for s in (1, -1):
        v.tube([c - u * 9 + o * 5 * s, c + u * 8 - o * .8 * s, c + u * 17 - o * 9 * s, c + u * 30 - o * 7.5 * s], 1.9, 1.5, 'iron', (.4, 1.3))
    v.ball(c + u * 8, 2.8, 'brass', 1)
    small_heart(v, c + u * 27, 1.7, 'lava', False)
    v.ball(c + u * 27 + (0, 1, 3.4), (3, 4.4, 2.6), 'hot')
    c = ARMS['t3'][2]                                                            # the ladle, running over
    v.to('concha')
    v.tube([c + (10, 5, -14), c, c + (-9, -3, 9)], 1.7, 1.5, 'iron', (.3, .8))
    k = c + (-13, -5, 14)
    v.where(k - 12, k + 12, lambda x, y, z: (lambda d: (d < 1) & (d > .62) & (y < k[1] + 3))(((x - k[0]) / 9) ** 2 + ((y - k[1] - 2) / 9) ** 2 + ((z - k[2]) / 9) ** 2), 'iron', .6)
    v.where(k - 12, k + 12, lambda x, y, z: ((x - k[0]) ** 2 + (z - k[2]) ** 2 < 46) & (abs(y - k[1] - 1.2) < 1.4), 'hot')
    v.tube([k + (-6, 2, 4), k + (-9, -2, 6), k + (-9, -22, 7)], 1.8, .8, 'lava')
    c = ARMS['t4'][2]                                                            # the key that opens chests
    v.to('chave')
    u = unit(P(.34, -.52, .78))
    v.tube([c - u * 18, c + u * 30], 2.1, 1.8, 'edge', (0, .8))
    e = c - u * 21
    v.where(e - 9, e + 9, lambda x, y, z: (lambda r, h: ((r - 5.5) ** 2 + h * h < 4))(np.hypot((x - e[0]) * .92 + (z - e[2]) * -.39, (y - e[1])), (x - e[0]) * .39 + (z - e[2]) * .92), 'brass', .8)
    o = unit(np.cross(u, (1, 0, 0)))
    for d, L in ((29, 11), (24, 8), (19, 11)):
        v.tube([c + u * d, c + u * d + o * L], 1.5, 1.3, 'edge', (.5, 1.5))


def train(v):
    """What it drags: the vessels that were torn out, and on chains, what is left of whoever came before."""
    rng = np.random.default_rng(5)
    for i, x in enumerate((-26, -13, 0, 14, 27)):
        v.to('veia%d' % i)
        q = [(x * .5, 84 - 6 * abs(i - 2), -24), (x * .9, 60, -48), (x * 1.3, 18, -56), (x * 1.7, 5, -74), (x * 2.1 + rng.uniform(-6, 6), 3, -96)]
        v.tube(q, 6.5, 2.2, ('flesh', 'fleshd', 'sinew')[i % 3], (-.2, .6), rings=14, depth=.8)
        ringed(v, q, 6.5, 3, (.22, .48), w=1.8, fat=1.1)
    for i, (a, b) in enumerate((((-37, 42, 12), (-41, 14, 20)), ((-36, 42, -20), (-44, 18, -28)), ((37, 42, 6), (43, 16, 12)), ((36, 42, -22), (43, 20, -30)), ((-16, 36, 31), (-19, 18, 37)), ((17, 36, 31), (20, 20, 37)))):
        v.to('preso%d' % i)
        chain(v, [a, (P(*a) + P(*b)) / 2 + (0, -2, 0), b], .55, 'iron')
        small_heart(v, P(*b) + (0, -7, 0), 1.15, 'ash', False)


GRIP = {'alabarda': 62, 'sino': 40, 'foice': 62, 'espada': 30}


def arms_of_old(v):
    """What it makes of those who came before: out of its own chest, still hot. Each stands upright at the middle, held at GRIP."""
    seam = lambda pts, w=1.3: burn(v, [P(*q) for q in pts], w, 'lava')
    v.to('alabarda')
    v.tube([(0, 6, 0), (0, 150, 0)], 3.4, 3.2, 'iron', (.6, 1.4))
    ringed(v, [P(0, 6, 0), P(0, 78, 0), P(0, 150, 0)], 2.8, 2.6, (.05, .3, .5, .8), w=2, fat=1.5)
    v.where((-4, 108, 0), (4, 162, 40), lambda x, y, z: (z > 1) & (((y - 135) / 27) ** 2 + ((z - 2) / 33) ** 2 < 1) & (((y - 135) / 15) ** 2 + ((z - 42) / 20) ** 2 > 1) & (abs(x) < 3.0 - .060 * z), lambda x, y, z: np.where(((y - 135) / 27) ** 2 + ((z - 2) / 33) ** 2 > .80, ID['hot'], np.where(((y - 135) / 27) ** 2 + ((z - 2) / 33) ** 2 > .58, ID['lava'], ID['iron'])), .8)
    v.tube([(0, 142, -2), (0, 146, -14), (0, 138, -25)], 3.6, .8, 'lava', (.2, 1))
    v.tube([(0, 148, 0), (0, 162, 0), (0, 190, 0)], 4.2, .7, 'hot', (.2, 1.2), flat=(.6, 1, 1))
    seam([(0, 120, 10), (0, 134, 18), (0, 150, 9)], 2.2)
    v.to('sino')
    v.tube([(0, 6, 0), (0, 112, 0)], 3.8, 3.6, 'iron', (.6, 1.4))
    ringed(v, [P(0, 6, 0), P(0, 56, 0), P(0, 112, 0)], 3.4, 3.2, (.06, .5, .85), w=2, fat=1.5)
    prof = lambda y: np.interp(y, (100, 104, 112, 128, 140, 148, 152), (32, 30, 24, 20, 18, 12, 4))
    v.where((-34, 100, -34), (34, 153, 34), lambda x, y, z: (np.hypot(x, z) < prof(y)) & (np.hypot(x, z) > prof(y) - 5) | (np.hypot(x, z) < prof(y)) & (y > 145), 'brass', lambda x, y, z: 1.2 * (abs(y - 107) < 2) + 1.0 * (abs(y - 132) < 1.5) + .8 * (N3(x, y, z, 8.0) > .6) - .4)
    v.where((-30, 101, -30), (30, 145, 30), lambda x, y, z: (np.hypot(x, z) < prof(y) - 4.5) & (y > 118), 'lava')
    v.ball((0, 108, 0), 8, 'hot')
    seam([(20, 104, 20), (16, 122, 14), (17, 134, 8), (9, 146, 7)], 2.0)
    v.to('foice')
    v.tube([(0, 6, 0), (0, 70, -5), (0, 150, 0)], 3.4, 3.1, 'wood', (.8, 1.6))
    ringed(v, [P(0, 6, 0), P(0, 70, -5), P(0, 150, 0)], 2.9, 2.6, (.06, .4, .9), w=2, fat=1.5)
    v.tube([(0, 148, -6), (0, 160, 14), (0, 160, 42), (0, 146, 66), (0, 122, 82)], 9, .8, 'iron', (.3, 1.2), flat=(.28, 1, 1))
    v.tube([(0, 150, 6), (0, 153, 40), (0, 140, 64), (0, 120, 81)], 2.6, .8, 'hot', (1, 1.4), flat=(.9, 1, 1))
    seam([(0, 156, 8), (0, 158, 36), (0, 147, 60)], 1.9)
    v.to('espada')
    v.tube([(0, 8, 0), (0, 46, 0)], 2.8, 2.8, 'wood', (.2, .7))
    v.ball((0, 7, 0), 5, 'brass', .6)
    v.tube([(0, 50, -20), (0, 46, 0), (0, 50, 20)], 3.4, 2.4, 'brass', (.4, 1))
    w = lambda y: np.interp(y, (48, 56, 150, 186), (7, 10, 8, .5))
    v.where((-4, 48, -12), (4, 187, 12), lambda x, y, z: (abs(z) < w(y)) & (abs(x) < 2.8 * (1 - .75 * abs(z) / np.maximum(w(y), .1)) + .5), lambda x, y, z: np.where(abs(z) > w(y) - 2.0, ID['hot'], np.where(abs(z) > w(y) - 4.2, ID['lava'], ID['iron'])), .8)
    seam([(0, 56, 0), (0, 110, 1), (0, 158, 0)], 1.7)


def pieces(wide=14, high=14):
    v = Layers(wide, high, 91)
    train(v)
    anvil(v)
    body(v)
    heart(v)
    pipes(v)
    great_arms(v)
    thin_arms(v)
    mask(v)
    return v


def whole():
    v = pieces().whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    use()
    show(whole(), 'forja', 2.9, (0, 104, 0), textures())
