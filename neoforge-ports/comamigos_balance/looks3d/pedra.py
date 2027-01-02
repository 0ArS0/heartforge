"""What slept in the Stone: the slab the company thinks is the end was only an eyelid.
It has no body: slabs that obey, and one eye. The same slabs are hands, wheel, wall, jaw or spear, as it needs.
Every slab goes on a layer of its own. Space: px (16 = one block), front = +z, it floats over y = 0.
usage: python pedra.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from andor import P, unit  # noqa: E402
from atlante import show  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, Noise  # noqa: E402

SET = ['', 'obs', 'obsd', 'cut', 'gold', 'rune', 'runed', 'eye', 'iris', 'pupil']
RAMPS = {
    'obs': '#0d0a16 #151022 #1e1830 #2a2240 #393052 #4c4168',
    'obsd': '#050409 #09070f #0e0b18 #151122 #1d182e #27203c',
    'cut': '#332b4a #453b60 #5a4e79 #746795 #9386b2 #b6abd0',
    'gold': '#4a3a1a #6a5427 #8b7038 #ab8d4d #c9ab69 #e6cd92',
    'rune': '#6d5ce0 #8676ee #a295f8 #c0b6ff #ddd7ff #ffffff',
    'runed': '#2a2170 #372c8c #463aa8 #574ac2 #6a5cd8 #8073ea',
    'eye': '#d9d4f2 #e6e2f8 #f0edfb #f8f6fe #ffffff #ffffff',
    'iris': '#4a36c8 #6550e0 #8470f2 #a594fb #c9bdff #ebe6ff',
    'pupil': '#010102 #020204 #030306 #050508 #07070b #0a0a10',
}


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update(ID[m] for m in ('rune', 'runed', 'eye', 'iris'))


def textures():
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        t[i] = tones(np.clip(0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2), 0, 0.999), RAMPS[m].split())
    return t


N3 = Noise(53)
EYE = P(0, 112, 4)
GLYPHS = [int(k, 2) for k in ('111101111', '101111010', '010111101', '111010010', '110011110', '101010101', '011110011', '111100111', '100111001', '010101111')]


def turn(yaw, pitch, roll):
    a, b, g = (math.radians(q) for q in (yaw, pitch, roll))
    Y = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
    X = np.array(((1, 0, 0), (0, math.cos(b), -math.sin(b)), (0, math.sin(b), math.cos(b))))
    Z = np.array(((math.cos(g), -math.sin(g), 0), (math.sin(g), math.cos(g), 0), (0, 0, 1)))
    return Y @ X @ Z


def slab(v, c, r, M=None, rune='rune', seed=0, tip=0.0, top=0.0, band=True, size=2.0, trim=False):
    """A slab, sharp as the day it was split: sawn edges, a column of writing down the middle. tip/top: how much it narrows at the foot and at the head."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    M = np.eye(3) if M is None else M
    R = float(np.linalg.norm(r)) + 2
    q = lambda x, y, z: [M[0][k] * (x - c[0]) + M[1][k] * (y - c[1]) + M[2][k] * (z - c[2]) for k in range(3)]

    def wide(b):
        t = b / r[1]
        return 1 - tip * np.clip((-t - .45) / .55, 0, 1) - top * np.clip((t - .55) / .45, 0, 1)

    def f(x, y, z):
        a, b, d = q(x, y, z)
        w = wide(b)
        bite = (N3(x + seed * 9, y, z, 8.0) > .74) * 1.6
        return (abs(a) < r[0] * w - bite) & (abs(b) < r[1]) & (abs(d) < r[2] * (.35 + .65 * w) - bite * .6)

    def l(x, y, z):
        a, b, d = q(x, y, z)
        w = wide(b)
        e = np.sort(np.stack([r[0] * w - abs(a), r[1] - abs(b), r[2] * (.35 + .65 * w) - abs(d)]), 0)[1]
        return 2.3 * (e < 1.1) + .8 * (N3(x + b * .3, y, z, 10.0) > .6) - .3
    v.where(c - R, c + R, f, 'obs', l)
    sl = v._box(c - R, c + R)[0]
    v.where(c - R, c + R, lambda x, y, z: f(x, y, z) & (v.m[sl] == ID['obs']) & (l(x, y, z) > 2.2), 'cut', .3)
    if trim:
        v.where(c - R, c + R, lambda x, y, z: (lambda a, b, d: f(x, y, z) & (abs(abs(b) - r[1] * .82) < 1.1))(*q(x, y, z)), 'gold', .5)
    if band:
        half = min(r[0] * .55, size * 1.9)

        def writing(x, y, z):
            a, b, d = q(x, y, z)
            face = (abs(d) > r[2] * (.35 + .65 * wide(b)) - 1.9) & f(x, y, z)
            row = np.floor((b + r[1]) / (size * 4.2)).astype(int)
            i, j = np.floor(a / size + 1.5).astype(int), np.floor(((b + r[1]) / size) % 4.2).astype(int)
            g = np.array(GLYPHS)[(row * 7 + seed * 3) % len(GLYPHS)]
            return face & (abs(a) < half) & (i >= 0) & (i < 3) & (j < 3) & (((g >> (np.clip(j, 0, 2) * 3 + np.clip(i, 0, 2))) & 1) == 1) & (abs(b) < r[1] * .86)
        v.where(c - R, c + R, writing, rune)


def eye(v):
    """It opens upright."""
    v.to('olho')
    e = EYE
    al = lambda y: np.maximum(0, 1 - (abs(y - e[1]) / 41.0) ** 1.5)
    v.where(e - (20, 42, 14), e + (20, 42, 14), lambda x, y, z: ((x - e[0]) / (15.5 * al(y) + .01)) ** 2 + ((z - e[2]) / (10 * al(y) ** .6 + .01)) ** 2 < 1, 'eye')
    sl = v._box(e - (20, 42, 14), e + (20, 42, 14))[0]
    on = lambda m, f: v.where(e - (20, 42, 14), e + (20, 42, 14), lambda x, y, z: (v.m[sl] > 0) & f(x - e[0], y - e[1]), m)
    on('rune', lambda x, y: abs(x) > 15.5 * np.maximum(0, 1 - (abs(y) / 41.0) ** 1.5) - 2.2)
    on('iris', lambda x, y: (x / 11.5) ** 2 + (y / 19.0) ** 2 < 1)
    on('eye', lambda x, y: ((x / 11.5) ** 2 + (y / 19.0) ** 2 < .86) & (np.sin(np.arctan2(y * .6, x) * 11 + np.hypot(x, y * .6)) > .62))
    on('pupil', lambda x, y: (x / 3.6) ** 2 + (y / 15.5) ** 2 < 1)


def lids(v):
    """The old stone, parted. Each half is as the company first saw it."""
    for s, n in ((1, 'R'), (-1, 'L')):
        v.to('palpebra' + n)
        for k, (dx, dy, r, ro) in enumerate(((20, 0, (7.5, 50, 15), 0), (32, -3, (6, 44, 11), 1), (41, 4, (4.5, 31, 8), 2))):
            slab(v, EYE + (s * dx, dy, -3 - 5 * k), r, turn(s * (24 + 12 * k), 0, -s * (3 + 5 * k)), seed=k + (4 if s > 0 else 8), tip=.55, top=.35 + .1 * k, trim=k == 0, rune='rune' if k == 0 else 'runed', band=k < 2, size=2.0 if k == 0 else 1.5)
    v.to('nuca')
    slab(v, EYE + (0, 0, -15), (13, 52, 4), None, seed=9, tip=.5, top=.5, rune='runed')
    v.to('testa')
    slab(v, EYE + (0, 55, -4), (8, 15, 7), turn(0, 12, 0), seed=3, tip=.75, top=.5, trim=True)
    slab(v, EYE + (0, 82, -10), (5, 11, 4.5), turn(0, 10, 0), seed=5, tip=.7, top=.9, band=False)
    for s in (1, -1):
        slab(v, EYE + (15 * s, 63, -9), (4.6, 17, 4.5), turn(0, 8, -14 * s), seed=6 + s, tip=.5, top=.9, band=False)


def wheel(v):
    """And behind it, all the seals there ever were, standing like a sun."""
    c = EYE + (0, 2, -26)
    n = 16
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        if abs(math.sin(a)) < .35 and math.cos(a) < 0 or math.cos(a) < -.80:
            continue
        v.to('roda%d' % i)
        L = 23 if i % 2 == 0 else 15
        d = P(math.sin(a), math.cos(a), 0)
        slab(v, c + d * (60 + L), (6.2 if i % 2 == 0 else 4.6, L, 3.6), turn(0, 0, -math.degrees(a)), seed=i, tip=.35, top=.85, rune='runed', band=i % 2 == 0, size=1.6)
    v.to('aro')                                                                  # the ring that keeps them
    v.where(c - (62, 62, 3), c + (62, 62, 3), lambda x, y, z: (abs(np.hypot(x - c[0], y - c[1]) - 56) < 1.9) & (abs(z - c[2]) < 1.7) & (((np.arctan2(x - c[0], y - c[1]) / (2 * math.pi) * n) % 1) > .14) & (y > c[1] - 40), 'gold', lambda x, y, z: .8 * (np.hypot(x - c[0], y - c[1]) > 56))


def hand(v, s, c, M, curl, n):
    """A hand of stone that no arm holds. M: its own axes (fingers along +y, palm to +z)."""
    at = lambda a, b, d: np.asarray(c, float) + M @ P(a, b, d)
    v.to('palma' + n)
    slab(v, at(0, 0, 0), (15.5, 16, 5.5), M, seed=20 + s, tip=.35, size=2.6, trim=True)
    v.ball(at(0, 1, 5.5), (4.0, 4.0, 1.9), 'gold', .8)
    v.ball(at(0, 1, 6.6), (2.6, 2.6, 1.8), 'rune')
    for i in range(4):
        v.to('dedo%s%d' % (n, i))
        o, g = P(-12 + 8 * i, 18.5 + (1.5, 4, 3.5, 0)[i], 0), 0.0
        side = math.radians((-12 + 8 * i) * -.9)
        for k, L in enumerate((9.5, 8.0, 7.5)):
            g += curl[i] * (.55 + .35 * k)
            d = P(-math.sin(side) * math.cos(g), math.cos(side) * math.cos(g), math.sin(g))
            m = o + d * (L / 2 + 1.4) * 1.0
            F = M @ turn(0, math.degrees(g), math.degrees(side))
            slab(v, at(*m), (3.5 - .35 * k, L * .58, 3.3 - .3 * k), F, seed=30 + i * 3 + k, tip=.1, top=.95 if k == 2 else .12, band=False)
            o = o + d * (L + 2.4)
    v.to('polegar' + n)
    for k, (p, L, r) in enumerate((((-19 * s, 1, 4), 8, 38), ((-26.5 * s, 11, 7), 7.5, 24))):
        slab(v, at(*p), (3.7 - .4 * k, L * .8, 3.6 - .3 * k), M @ turn(0, 14, r * s), seed=50 + k, top=.9 * k, band=False)


def arms(v):
    hand(v, 1, P(83, 104, 34), turn(-16, -8, -10), (.10, .05, .10, .22), 'R')    # one raised, open: stop
    hand(v, -1, P(-80, 66, 42), turn(20, 62, 8) @ np.eye(3), (.42, .36, .40, .50), 'L')   # one held out over whoever is under it
    for s, pts in ((1, ((57, 92, 6), (68, 82, 17))), (-1, ((-57, 90, 4), (-69, 80, 15)))):
        for k, p in enumerate(pts):
            v.to('ombro%d%d' % (s, k))
            slab(v, p, (6.5 - 1.2 * k, 13 - 2 * k, 5), turn(20 * s, 20, s * (48 if k == 0 else 20)), seed=60 + k + s, tip=.6, top=.5, band=False)


def below(v):
    """What it has instead of legs: points."""
    v.to('ponta')
    slab(v, (0, 44, 0), (9, 27, 8), None, seed=70, tip=.95, top=.3, trim=True)
    for s in (1, -1):
        v.to('ponta%d' % s)
        slab(v, (17 * s, 52, -4), (6, 21, 6), turn(0, 0, 7 * s), seed=72 + s, tip=.95, top=.5, rune='runed', size=1.5)
        slab(v, (31 * s, 62, -9), (4.4, 15, 4.4), turn(0, 0, 13 * s), seed=75 + s, tip=.95, top=.6, band=False)
    v.to('cacos')
    r = np.random.default_rng(4)
    for k in range(20):
        a, d = r.uniform(0, 6.28), r.uniform(26, 78)
        slab(v, (d * math.cos(a), r.uniform(8, 50) * (.4 + .6 * d / 78), d * math.sin(a) * .7), (r.uniform(1.2, 2.8), r.uniform(2.5, 6), r.uniform(1.2, 2.4)), turn(r.uniform(0, 360), r.uniform(-25, 25), r.uniform(-25, 25)), seed=k, tip=.8, top=.6, band=False)


def pieces(wide=14, high=14):
    v = Layers(wide, high, 67)
    wheel(v)
    lids(v)
    eye(v)
    below(v)
    arms(v)
    return v


def whole():
    return pieces().whole()


if __name__ == '__main__':
    use()
    show(whole(), 'pedra', 3.15, (0, 104, 0), textures())
