"""The Drowned Ringer: the second guardian. The water came at night and he rang until nobody was left to hear; he tore the bell from the
tower, took it on his back, and walks the marsh ringing it still, with its own clapper on a chain for a weapon.
Every piece is a function of its own and goes on a layer of its own, so that each can move by itself later.
Space: px (16 = one block), front = +z, feet on y = 0.
usage: python sineiro.py <preview dir> [zoom]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, preview, spline  # noqa: E402

SET = ['', 'bronze', 'verdi', 'bright', 'habit', 'habitd', 'skin', 'skind', 'weed', 'rope', 'wood', 'lava', 'iron', 'chain', 'barn']
RAMPS = {
    'bronze': '#1f1810 #30261a #443625 #5a4931 #736040 #8e7a54',
    'verdi': '#18302c #223f3a #2f524a #40675c #577f71 #779a89',
    'bright': '#6b4a1e #8a6328 #a97f35 #c59c48 #dcb964 #efd68c',
    'habit': '#14191c #1e262a #293439 #364349 #45545a #57676b',
    'habitd': '#0b0e10 #11161a #192024 #222b30 #2c373c #384449',
    'skin': '#3c4541 #505b55 #66726a #7e8a80 #97a296 #b1baab',
    'skind': '#232b2a #313b38 #414c48 #525e58 #66736b #7b877d',
    'weed': '#12150d #1d2213 #2b301a #3b4023 #50532f #69693f',
    'rope': '#2a2216 #3d3220 #53452c #6b5a3a #83714b #9b8960',
    'wood': '#17120e #241c15 #33281e #443629 #564636 #695745',
    'lava': '#2f9c8c #49b9a5 #6fd3bd #97e6d2 #bff4e4 #e4fff6',
    'iron': '#050607 #080a0b #0c0e10 #101316 #15191c #1a1f22',
    'chain': '#1c1f22 #2b2f34 #3d4248 #52585e #6b7177 #878d91',
    'barn': '#55564c #716f62 #8c897a #a5a192 #bcb8a8 #d2cfc0',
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
        if m in ('wood', 'weed'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        if m in ('habit', 'habitd'):
            v = 0.72 * v + 0.10 * ((x + y) % 2) + 0.18 * smooth(i * 3, 1)
        if m == 'rope':
            v = 0.5 * v + 0.5 * (((x + y) % 4) / 3)
        if m in ('bronze', 'verdi', 'bright', 'chain'):
            v = 0.2 + 0.65 * v
            v[smooth(i * 13, 0) > 0.975] = 0.10
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


def unit(a):
    a = np.array(a, float)
    return a / np.linalg.norm(a)


def chain(v, pts, size=1.0, mat='chain', first=0):
    """Links, one flat, one on edge."""
    C, T = spline(pts, 0.25)
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    step = 4.3 * size
    for i in range(int(ln[-1] / step) + 1):
        k = min(len(C) - 2, int(np.searchsorted(ln, i * step)))
        p, d = C[k], unit(C[min(len(C) - 1, k + 3)] - C[max(0, k - 3)])
        a = unit(np.cross(d, (0.3, 0.2, 1) if abs(d[2]) < 0.9 else (1, 0.2, 0)))
        b = np.cross(d, a)
        if (i + first) % 2:
            a, b = b, a

        def f(x, y, z):
            q = np.stack([x, y, z], -1) - p
            h, s, n = q @ d, q @ a, q @ b
            r = np.hypot(np.maximum(abs(h) - 1.5 * size, 0), s)
            return (r < 2.3 * size) & (r > 1.15 * size) & (abs(n) < 0.62 * size)
        v.where(p - 5 * size, p + 5 * size, f, mat, 2.4 if (i + first) % 2 else -0.6)


# ------------------------------------------------------------------------------------------------ the bell and what holds it
TOP, AX = np.array((0, 90.0, -17.0)), unit((0, 0.87, 0.49))
LIP = TOP - AX * 47
E1 = unit((1, 0, 0))
E2 = np.cross(AX, E1)
HH = (0, 2, 4, 8, 14, 22, 32, 38, 42, 45, 47)
RR = (24.0, 23.8, 21.0, 18.0, 15.6, 14.0, 13.0, 12.3, 10.6, 7.2, 2.5)


def bellspace(x, y, z):
    q = np.stack([x, y, z], -1) - LIP
    h, a, b = q @ AX, q @ E1, q @ E2
    return h, np.hypot(a, b), np.arctan2(a, b)                                    # E2 looks away from his back


def bell(v):
    v.to('bell')
    n = v.noise
    prof = lambda h: np.interp(h, HH, RR)
    lo, hi = LIP - 30, TOP + 16
    bite = lambda h, t: h < 9.5 - 30 * abs(t - 0.75) + 1.2 * np.sin(t * 40)                         # what broke away from the lip
    shell = lambda h, r, t: (h > 0) & (h < 47) & (r < prof(h)) & ((r > prof(h) - 2.6) | (h > 44)) & ~bite(h, t)

    def rust(x, y, z):
        h, r, t = bellspace(x, y, z)
        q = 0.55 * n(t * 9 + 40, h * 0.16, h * 0, 1.6) + 0.45 * n(t * 22 + 9, h * 0.30, h * 0, 1.5)        # the green runs down in streaks, the metal shows where hands and water wear it
        return np.where(q + 0.20 - 0.0065 * h > 0.40, ID['verdi'], ID['bronze'])
    v.where(lo, hi, lambda x, y, z: shell(*bellspace(x, y, z)), rust, lambda x, y, z: (lambda h, r, t: -2.4 * (r < prof(h) - 1.5) + 0.5 * np.sin(h * 0.6))(*bellspace(x, y, z)))
    for h0, w, out, l in ((1.3, 1.4, 1.3, 2.6), (8.6, 0.8, 1.3, 2.4), (11.2, 0.8, 1.1, 1.6), (24.5, 0.8, 1.2, 2.4), (33.0, 0.8, 1.2, 2.4), (41.0, 0.9, 1.2, 2.4)):    # mouldings
        v.where(lo, hi, lambda x, y, z: (lambda h, r, t: (abs(h - h0) < w) & (r < prof(h0) + out) & (r > prof(h0) - 1.2) & ~bite(h, t))(*bellspace(x, y, z)), 'verdi' if h0 > 20 and h0 < 40 else rust, l)

    def words(x, y, z):                                                          # the names of the village, cast round its shoulder
        h, r, t = bellspace(x, y, z)
        c = np.floor((t + math.pi) * 13.4 / 2.4)
        u = ((t + math.pi) * 13.4 / 2.4 - c)
        row = np.floor((h - 26.2) / 1.05)
        bit = np.sin(c * 12.9898 + row * 78.233 + np.floor(u * 2.6) * 37.7) * 43758.5453
        return (h > 26.2) & (h < 31.4) & (r < prof(h) + 0.75) & (r > prof(h) - 0.8) & (u < 0.78) & (bit - np.floor(bit) > 0.36)
    v.where(lo, hi, words, 'bronze', 2.4)

    def crack(x, y, z):
        h, r, t = bellspace(x, y, z)
        w = 0.75 + 0.35 * np.sin(h * 1.3) + 0.25 * np.sin(h * 3.1) + 0.0
        return (h > 4) & (h < 24) & (r > prof(h) - 3) & (abs((t - w) * r) < 0.95 * np.clip((24 - h) / 10, 0.45, 1))
    v.where(lo, hi, lambda x, y, z: crack(x, y, z) & (bellspace(x, y, z)[1] < prof(bellspace(x, y, z)[0]) + 1), 'iron', -2)
    rng = np.random.default_rng(8)
    for i in range(26):                                                           # barnacles, thick by the lip
        t, h = 0.2 + 4.2 * (rng.random() ** 1.3) - 2.4, 1 + 12 * rng.random() ** 2.6
        r = float(prof(h)) + 0.4
        p = LIP + AX * h + E1 * r * math.sin(t) + E2 * r * math.cos(t)
        if not bite(h, t):
            v.ball(p, 0.7 + 1.0 * rng.random(), 'barn', 1.2 * rng.random() - 0.4)
    # crown: six loops of bronze round the headstock
    for i in range(3):
        a = math.radians(60 * i + 30)
        d = E1 * math.cos(a) + E2 * math.sin(a)
        v.tube([TOP + d * 5.6 - AX * 1, TOP + d * 6.2 + AX * 5, TOP + AX * 8.6, TOP - d * 6.2 + AX * 5, TOP - d * 5.6 - AX * 1], 1.5, 1.5, 'bronze', (0.4, 0.4))


def stock(v):
    """The headstock: the beam the bell hung from, with a bit of the frame still nailed to it."""
    v.to('stock')
    c = TOP + AX * 5.4
    v.where(c - (32, 6, 6), c + (32, 6, 6), lambda x, y, z: (abs((y - c[1]) * AX[1] + (z - c[2]) * AX[2] - 0.02 * x) < 3.1) & (abs((z - c[2]) * AX[1] - (y - c[1]) * AX[2]) < 3.3)
            & (x > -27 + 2.2 * np.sin(y * 1.7 + z)) & (x < 24 + 3.5 * np.sin(z * 1.4 + y * 0.5)), 'wood', lambda x, y, z: 1.0 * np.sin(y * 1.9 + z * 0.6) - 1.2 * (abs(x) > 22))
    for x0 in (-18.5, -8.4, 8.4, 16.5):
        v.where(c - (32, 7, 7), c + (32, 7, 7), lambda x, y, z: (abs(x - x0) < 1.3) & (abs((y - c[1]) * AX[1] + (z - c[2]) * AX[2] - 0.02 * x) < 3.9) & (abs((z - c[2]) * AX[1] - (y - c[1]) * AX[2]) < 4.1), 'chain', 0.8)
        v.ball(c + AX * 4 + (x0, 0, 0), 1.0, 'chain', 2.5)
    # a strut, broken
    v.tube([c + (-23, 0, 0), c + (-27, 9, -1.5)], 2.0, 1.7, 'wood', (0, 0.6))
    v.fin(c + (-28.5, 8, -2.5), c + (-25.4, 9, -0.5), c + (-28.6, 14, -2), 2.0, 'wood', (0, 2))
    for s in (1, -1):                                                             # two posts of the frame stand on his shoulders, on pads of rolled sack
        v.tube([c + (20.5 * s, 2, 0.5), (18.5 * s, 84, -6.5), (15.5 * s, 73.0, 0.5)], 2.7, 2.9, 'wood', (0.2, -0.4))
        v.tube([c + (9 * s, -2, 1.5), c + (15 * s, -7.5, 4.2), (17.6 * s, 82, -5.5)], 1.7, 1.7, 'wood', (0.8, 0.8))
        v.tube([(8.5 * s, 74.4, 0), (15 * s, 73.2, 1.5), (22 * s, 69.5, 2.5)], 3.4, 3.2, 'rope', (0, 0), rings=6, depth=1.8)
    v.to('straps')
    for s in (1, -1):                                                             # the chains that carry it, over his shoulders to the ring on his chest
        x0 = 16.5 if s > 0 else -18.5
        chain(v, [c + (x0, -3, 2), (16.6 * s, 82.0, -3), (15.6 * s, 76.4, 9), (13.6 * s, 68.0, 20.4), (9.0 * s, 57.5, 25.2), (3.4 * s, 50.6, 25.2)], 1.75)
    v.where((-7, 40, 16), (7, 57, 30), lambda x, y, z: (abs(np.hypot(x, y - 47.6) - 4.2) < 1.3) & (abs(z - 24.6) < 1.2), 'chain', 1.8)


def clapper(v, hand=(-27.0, 22.5, 22.0)):
    """The tongue of the bell, on the chain he tore out with it. The side that strikes is worn bright."""
    v.to('chain')
    hand = np.array(hand, float)
    head = np.array((-25.0, 7.6, 44.0))
    chain(v, [hand + (0.5, 3.5, -2), hand + (0, -1.5, 2.5), (-27.5, 8, 24.5), (-29.5, 2.2, 29.0), (-28.5, 4.0, 33.0)], 1.35)
    tongue(v, head, unit(head - np.array((-28.6, 5.2, 31.0))))


def tongue(v, head, d):
    v.to('tongue')
    v.tube([head - d * 13.5, head - d * 6], 1.9, 2.9, 'bronze', (0.4, 0.8))
    v.where(head - d * 15 - 4, head - d * 15 + 4, lambda x, y, z: (lambda q: (abs(np.hypot(q[..., 1], q @ d) - 2.3) < 0.95) & (abs(q @ np.cross(d, (0, 1, 0))) < 1.0))(np.stack([x, y, z], -1) - (head - d * 14.5)), 'bronze', 1.6)
    n = v.noise
    v.where(head - 10, head + 10, lambda x, y, z: (lambda q: ((q @ d) / 8.0) ** 2 + ((q ** 2).sum(-1) - (q @ d) ** 2) / 7.5 ** 2 <= 1)(np.stack([x, y, z], -1) - head),
            lambda x, y, z: np.where(((x - head[0]) * 0.5 + (y - head[1]) * 0.55 + (z - head[2]) * 0.6) > 3.4 + 2.6 * (n(x, y, z, 3) - 0.5), ID['bright'], np.where(n(x, y, z, 4) > 0.56, ID['verdi'], ID['bronze'])), 0.3)
    v.where(head - 10, head + 12, lambda x, y, z: (lambda q: (abs(q @ d + 5.2) < 1.0) & ((q ** 2).sum(-1) - (q @ d) ** 2 < 7.0 ** 2))(np.stack([x, y, z], -1) - head), 'bronze', 1.8)
    v.tube([head + d * 6.5, head + d * 11.5], 3.0, 1.7, 'bronze', (0.2, 1.2))


# ------------------------------------------------------------------------------------------------ the man
def legs(v):
    for s in (1, -1):
        k = 'L' if s > 0 else 'R'
        fz = 5.0 if s > 0 else -3.0                                               # one foot ahead: a heavy, slow stance
        hip, knee, ank = (8.4 * s, 36, -2), (12.4 * s, 21.5, 4.5 + fz * 0.7), (13.6 * s, 7.0, fz - 1)
        v.to('th' + k)
        v.tube([hip, knee], 8.6, 6.2, 'skind', (-0.6, 0.2))
        v.to('sh' + k)
        v.ball(knee, (5.8, 6.0, 5.6), 'skin', 0.2)
        v.tube([knee, ((knee[0] + ank[0]) / 2 + 0.6 * s, 14.5, (knee[2] + ank[2]) / 2 - 2.0), ank], 5.8, 4.6, 'skin', (0, -0.2))
        for i in range(5):                                                        # wrapped in strips of cloth
            y = 8.5 + i * 2.5
            z0 = ank[2] + (knee[2] - ank[2]) * (y - 7) / 14.5 - 1.6 * math.sin(math.pi * (y - 7) / 14.5)
            v.where((13.3 * s - 8, y - 3, z0 - 8), (13.3 * s + 8, y + 3, z0 + 8), lambda x, yy, z: (np.hypot(x - 13.4 * s, z - z0) < 5.7 + 0.06 * (y - 7)) & (abs(yy - y - 0.16 * (x - 13.4 * s) * (1 if i % 2 else -1)) < 0.95), 'rope', 0.9 if i % 2 else -0.5)
        v.to('ft' + k)
        v.ball(ank, (5.0, 4.6, 5.0), 'skin', -0.2)
        v.tube([(13.6 * s, 4.4, fz - 4), (14.2 * s, 3.8, fz + 5), (14.8 * s, 2.8, fz + 11)], 4.5, 4.0, 'skin', (-0.4, 0.4), flat=(1.25, 0.9, 1))
        for i in range(4):
            x = 14.9 * s + (i - 1.5) * 2.75
            v.ball((x, 2.0, fz + 14.0 - 0.35 * (i - 1.0) ** 2), (1.5, 1.9, 2.6), 'skin', 0.9)
            v.ball((x, 2.4, fz + 16.2 - 0.35 * (i - 1.0) ** 2), (0.95, 0.9, 0.9), 'iron', 1.5)


def body(v):
    n = v.noise
    v.to('belly')
    v.tube([(0, 35, -4), (0, 42, -0.5), (0, 50, 4)], 14.5, 16.0, 'habit', (-0.6, 0), flat=(1.10, 1, 0.92))
    v.to('chest')
    v.ball((0, 57, 7.0), (20.0, 15.0, 16.0), 'habit', 0)
    v.ball((0, 66, 4), (18.5, 10.5, 14.0), 'habit', 0.3)
    for s in (1, -1):
        v.ball((15 * s, 63, 9), (9.5, 9.5, 10.5), 'habit', 0.2)
    c = ID['habit']                                                              # folds dragged down by the water
    for part in ('belly', 'chest'):
        v.to(part)
        sl, (x, y, z) = v._box((-30, 28, -20), (30, 80, 26))
        m = v.m[sl] == c
        t = np.arctan2(x, z)
        v.l[sl][m] += (2.4 * np.sin(t * 13 + 1.6 * np.sin(y * 0.13)) - 0.5)[m]
    v.to('belly')
    for y0, k in ((38.5, 0), (40.8, 1)):                                          # a rope twice round his waist, its ends hanging
        v.where((-22, y0 - 4, -24), (22, y0 + 4, 22), lambda x, y, z: (abs(np.hypot(x / 1.10, (z + 2.6) / 0.95) - 16.2) < 1.4) & (abs(y - y0 - 0.9 * np.sin(x * 0.2 + k)) < 1.25), 'rope', lambda x, y, z: 1.5 * np.sin((x + z + y) * 1.5))
    v.ball((5.5, 39.5, 13.2), (2.6, 2.4, 2.0), 'rope', 1)
    v.to('cord')
    for x1, y1 in ((7.5, 18), (3.6, 23)):
        v.tube([(5.5, 38.5, 14.2), (x1 - 0.6, 30, 17.5), (x1, y1, 18.5)], 1.05, 1.05, 'rope', (0, 0.8), rings=9, depth=1.6)
        v.ball((x1, y1, 18.5), (1.7, 2.0, 1.7), 'rope', 1.2)


def skirt(v):
    """The lower half of the habit: heavy with water, torn to strips at the hem."""
    n = v.noise
    for name, test in (('skF', lambda z: z >= -1), ('skB', lambda z: z < -1)):
        v.to(name)

        def f(x, y, z):
            t = np.arctan2(x, z + 2)
            k = np.clip((40 - y) / 26, 0, 1)
            r = np.hypot(x / (1.08 + 0.10 * k), (z + 2 - 2.5 * k) / (0.94 + 0.10 * k))
            out = 15.6 + 5.8 * k ** 0.7 + 1.1 * k * np.sin(t * 11 + 0.8)
            hem = 13 + 9 * n(t * 4 + 20, t * 0, t * 0, 1.0) + 7 * (np.abs(np.sin(t * 4.5 + 0.4)) < 0.15) + 7 * np.exp(-(t / 0.30) ** 2)
            return test(z) & (abs(r - out) < 1.0) & (y > hem) & (y < 39) & (n(x, y, z, 3.2) > 0.20 * k)
        v.where((-30, 8, -28), (30, 40, 28), f, 'habit', lambda x, y, z: 2.5 * np.sin(np.arctan2(x, z + 2) * 11 + 0.8) - 0.9 * (y < 20))
        v.where((-30, 8, -28), (30, 40, 28), lambda x, y, z: f(x, y, z) & ~f(x, y - 2.4, z) & (n(x, y, z, 5) > 0.36), 'rope', -0.6)


HEAD = np.array((0, -9, 10))


def moved(v, names, by, f):
    """Draws with the named pieces carried by a whole number of pixels."""
    for n in names:
        v.to(n)
        v.now.o = v.now.o - by
    f(v)
    for n in names:
        v.parts[n].o = v.parts[n].o + by


def mantle(v):
    """A cowl of a hood and a short cape over the shoulders, open where the chains pass."""
    n = v.noise
    v.to('chest')

    def f(x, y, z):
        t = np.arctan2(x, z - 8)
        k = np.clip((74 - y) / 18, 0, 1)
        q = (x / (13 + 15.0 * k ** 0.62)) ** 2 + ((z - 8.5) / (11.5 + 8.0 * k ** 0.62)) ** 2
        hem = 56 + 5 * n(t * 5 + 7, t * 0, t * 0, 1.0) + 4 * (np.abs(np.sin(t * 5.5)) < 0.15) - 5 * np.abs(np.sin(t)) ** 3
        return (q < 1) & (q > 0.80) & (y > hem) & (y < 75)
    v.where((-32, 46, -22), (32, 76, 34), f, 'habitd', lambda x, y, z: 2.2 * np.sin(np.arctan2(x, z - 8) * 15) + 0.9)
    v.where((-32, 46, -22), (32, 76, 34), lambda x, y, z: f(x, y, z) & ~f(x, y - 2.6, z) & (n(x, y, z, 5) > 0.34), 'bronze', 1.2)          # the band of a holy day


def hood(v):
    v.to('head')
    c = np.array((0, 71.5, 21.0))

    def g(x, y, z):
        q = (x / 10.6) ** 2 + ((y - c[1] + 0.10 * (z - c[2])) / 11.8) ** 2 + ((z - c[2]) / 13.0) ** 2
        opening = (z > c[2] + 1.5) & ((x / (7.0 - 0.10 * np.clip(y - 72, 0, 20) ** 1.2)) ** 2 + ((y - 69.5) / 9.0) ** 2 < 1)
        return (q < 1) & (q > 0.66) & ~opening
    v.where(c - 15, c + 15, g, 'habitd', lambda x, y, z: 1.4 * np.sin(np.hypot(x, y - 68) * 1.5) + 0.7)
    v.tube([(0, 81.5, 20), (0, 83.0, 12), (0.8, 81, 3.5), (1.8, 75, -2.5)], 6.2, 1.2, 'habitd', (0.4, 1.4))                        # the tail of the hood, soaked
    v.tube([(-6.0, 58.5, 27.5), (-8.3, 66, 29.5), (-6.8, 75.5, 31.5), (0, 80.6, 33.2), (6.8, 75.5, 31.5), (8.3, 66, 29.5), (6.0, 58.5, 27.5)], 1.9, 1.9, 'habit', (1.4, 1.4), rings=14, depth=0.9)
    v.tube([(-6.6, 74, 28), (0, 79.0, 29.5), (6.6, 74, 28)], 2.6, 2.6, 'habitd', (-0.6, -0.6))


def face(v):
    """What the hood lets be seen: a drowned face with its mouth open, still calling; weed grew out of it. The eyes are two lights under water."""
    v.to('head')
    c = np.array((0, 70.5, 21.6))
    v.ball(c, (6.4, 9.0, 7.0), 'skind', -1.4)
    for s in (1, -1):
        v.tube([(1.2 * s, 75.0, 28.0), (3.2 * s, 74.6, 27.6), (5.6 * s, 72.4, 25.2)], 1.3, 1.1, 'skin', (-0.6, -1.0))         # brow, falling to the sides
        v.tube([(1.9 * s, 69.2, 28.3), (4.0 * s, 69.4, 27.0), (5.8 * s, 71.0, 24.0)], 0.9, 1.0, 'skin', (-0.8, -1.2))          # cheekbone
        v.ball((3.0 * s, 71.8, 27.0), (2.2, 2.0, 2.2), 'iron', -3)
        v.ball((3.0 * s, 71.5, 28.6), (1.1, 1.0, 1.0), 'lava')
        v.tube([(3.9 * s, 68.4, 26.8), (3.7 * s, 64.0, 27.0), (2.8 * s, 60.6, 26.8)], 0.9, 1.1, 'skin', (-1.0, -1.4))          # the jaw hangs
    v.tube([(0, 74.4, 27.8), (0, 70.6, 28.6)], 0.9, 1.0, 'skin', (-0.6, -0.4))
    v.ball((0, 69.6, 28.4), (1.1, 0.9, 1.0), 'iron', -3)
    v.ball((0, 64.4, 26.4), (2.9, 4.4, 2.8), 'iron', -3)
    for x in (-1.9, -0.7, 0.6, 1.8):
        v.ball((x, 67.9, 28.0), (0.55, 0.9, 0.6), 'barn', -0.8)
    v.to('beard')
    rng = np.random.default_rng(12)
    for i in range(15):
        a = (i - 7) / 7
        x, d = 2.6 * a, (30 + 9 * rng.random()) * (1 - 0.42 * a * a)
        w = 1.0 + 1.5 * rng.random()
        v.tube([(x * 0.8, 63.8, 27.0), (x, 62.0, 29.4), (x * w, 64 - d * 0.35, 29.6 + 0.8 * rng.random()), (x * w * 1.3 + rng.normal(), 64 - d * 0.7, 27.4 + rng.random()), (x * w * 1.3 + rng.normal(), 64 - d, 24.6 + 1.6 * rng.random())], 1.35, 0.45, 'weed', (-1.2 + 1.2 * (i % 3 == 0), 1.4))


def fist(v, p, s, into, grip):
    """A hand as large as a man's chest. into = where the fingers close to, grip = along what it holds."""
    p, into, grip = np.array(p, float), unit(into), unit(grip)
    out = np.cross(grip, into)
    v.ball(p, (4.7, 4.7, 4.7), 'skin', 0.1)
    for i in range(4):
        b = p + grip * (3.6 - 2.4 * i)
        k = 1.0 if i in (1, 2) else 0.9
        v.tube([b + out * 3.0 * s + into * 0.5, b + out * 2.6 * s + into * 4.6 * k, b - out * 0.8 * s + into * 5.8 * k, b - out * 2.4 * s + into * 3.4], 1.65, 1.3, 'skin', (0.2, 1.4))
        v.ball(b + out * 2.9 * s + into * 3.4, 1.55, 'skin', 1.7)
    v.tube([p + grip * 3.6 - out * 1.5 * s, p + grip * 5.2 + into * 2.6 - out * 2.8 * s, p + grip * 3.4 + into * 5.0 - out * 3.4 * s], 1.9, 1.4, 'skin', (0.4, 1.4))


def arms(v):
    n = v.noise
    for s, el, ha in ((1, (30.5, 43.0, 9.0), (27.0, 22.0, 20.5)), (-1, (-30.5, 43.5, 4.0), (-27.0, 23.5, 20.0))):
        k, sh, el, ha = 'L' if s > 0 else 'R', np.array((20.5 * s, 63, 9)), np.array(el), np.array(ha)
        v.to('up' + k)
        v.ball(sh, (8.6, 8.8, 8.8), 'habit', 0.2)
        v.tube([sh, (sh + el) / 2 + (1.8 * s, 0, -0.6), el], 7.6, 5.6, 'skin', (-0.4, 0))
        v.where(np.minimum(sh, el) - 11, np.maximum(sh, el) + 11, lambda x, y, z: (lambda t: (lambda cx, cz: (np.hypot(x - cx, z - cz) < 8.8 - 1.0 * t) & (np.hypot(x - cx, z - cz) > 5.6) & (y > 51.5 + 4 * n(np.arctan2(x - cx, z - cz) * 5, y * 0, y * 0, 1.0)) & (y < 64))(
            sh[0] + (el[0] - sh[0]) * t + 1.8 * s * np.sin(np.pi * np.clip(t, 0, 1)), sh[2] + (el[2] - sh[2]) * t))((sh[1] - y) / (sh[1] - el[1])), 'habit', lambda x, y, z: 1.5 * np.sin(np.arctan2(x - 25 * s, z - 7) * 8))      # a sleeve, torn off short
        v.to('fo' + k)
        v.ball(el, (5.8, 5.8, 5.8), 'skin', 0.3)
        v.tube([el, el * 0.55 + ha * 0.45 + (1.2 * s, 0, 1.6), ha], 5.8, 4.2, 'skin', (0.1, 0.1), mid=6.4)
        d = unit(ha - el)
        a = unit(np.cross(d, (1, 0, 0)))
        b = np.cross(d, a)
        L = np.linalg.norm(ha - el)
        if s < 0:                                                                # the chain goes three times round the arm that swings
            pts = [el + d * (L * (0.30 + 0.56 * t)) + (a * math.cos(t * 15) + b * math.sin(t * 15)) * (7.1 - 1.3 * t) + np.array((1.2 * s, 0, 1.6)) * math.sin(math.pi * (0.3 + 0.56 * t)) for t in np.linspace(0, 1, 26)]
            chain(v, pts, 1.3)
        else:                                                                    # the other is wrapped, and barnacles took the elbow
            for i in range(6):
                h = L * (0.42 + 0.08 * i)
                c0 = el + d * h + np.array((1.2 * s, 0, 1.6)) * math.sin(math.pi * h / L)
                v.where(c0 - 9, c0 + 9, lambda x, y, z: (lambda q: (abs(q @ d + 0.22 * (q @ a) * (1 if i % 2 else -1)) < 1.0) & ((q ** 2).sum(-1) - (q @ d) ** 2 < (6.7 - 0.28 * i) ** 2))(np.stack([x, y, z], -1) - c0), 'rope', 1.0 if i % 2 else -0.4)
            rng = np.random.default_rng(5)
            for i in range(15):
                v.ball(el + unit(rng.normal(size=3) + (0.9 * s, 0.6, -0.6)) * 5.7, 0.9 + 1.0 * rng.random(), 'barn', 1.4 * rng.random() - 0.4)
        v.to('ha' + k)
        fist(v, ha + d * 2.5, s, (0.1 * -s, -0.72, 0.70), (-0.15 * s, 0.62, 0.72) if s < 0 else (0.25, 0.55, 0.60))


def weeds(v):
    """Weed that hangs from the lip of the bell, from the beam and from a shoulder."""
    rng = np.random.default_rng(21)
    v.to('weedB')
    for i in range(11):
        t = (-1.25 if i < 6 else 1.75) + 0.28 * rng.normal()
        p = LIP + AX * 1.0 + E1 * 23.6 * math.sin(t) + E2 * 23.6 * math.cos(t)
        d = 6 + 13 * rng.random() ** 1.5
        v.tube([p + AX * (3 + 4 * rng.random()) - (E1 * math.sin(t) + E2 * math.cos(t)) * 1.5, p + (E1 * math.sin(t) + E2 * math.cos(t)) * 0.8, p + (0, -d * 0.5, 0), p + (rng.normal() * 0.8, -d, rng.normal() * 0.8)], 1.25, 0.45, 'weed', (-0.6, 1.3))
    v.to('weedS')
    c = TOP + AX * 5.4
    for i in range(8):
        x, d = -25 + 7 * rng.random() if i < 5 else 19 + 5 * rng.random(), 8 + 13 * rng.random()
        v.tube([c + (x, 3, 2.5), c + (x, -2, 4.6), c + (x + 0.5, -2 - d * 0.5, 4.4), c + (x + rng.normal() * 0.8, -3 - d, 3.6)], 1.3, 0.45, 'weed', (-0.6, 1.3))


def pieces(wide=8, high=7):
    v = Layers(wide, high, 77)
    legs(v)
    body(v)
    skirt(v)
    arms(v)
    mantle(v)
    moved(v, ('head', 'beard'), HEAD, lambda v: (face(v), hood(v)))
    bell(v)
    stock(v)
    clapper(v)
    weeds(v)
    return v


def ringer():
    v = pieces().whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    from PIL import Image
    use()
    out, tex, v = sys.argv[1], textures(), ringer()
    os.makedirs(out, exist_ok=True)
    im = Image.new('RGB', (2800, 900))
    for i, (yaw, pitch) in enumerate(((0, 4), (38, 8), (-90, 4), (150, 10))):
        im.paste(preview(v, tex, yaw, pitch, 700, 900, zoom=6.4, look=(0, 52, -4), bg=(74, 78, 92)), (700 * i, 0))
    im.save(os.path.join(out, 'sineiro.png'))
    print('voxels', int((v.m > 0).sum()))
