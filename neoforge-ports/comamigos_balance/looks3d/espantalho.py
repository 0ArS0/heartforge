"""The Warden of the Harvest: the fourth guardian. A village afraid of hunger set a warden in the field and swore not to reap until he let them. He never did. The
wheat still stands, nobody is left to eat it, and one night the warden came down from his post; he brought it along on his back.
Every piece goes on a layer of its own, so that each can move by itself later.
Space: px (16 = one block), front = +z, feet on y = 0.
usage: python espantalho.py <preview dir> [one view: yaw pitch zoom]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, preview, spline  # noqa: E402

SET = ['', 'straw', 'strawd', 'wheat', 'sack', 'sackd', 'coat', 'coatd', 'patch', 'wood', 'woodd', 'rope', 'steel', 'edge', 'crow', 'iron', 'lava', 'bone']
RAMPS = {
    'straw': '#5a4420 #75592a #917136 #ac8a46 #c5a35a #dabd76',
    'strawd': '#2c2112 #3d2e18 #50401f #65522a #7a6536 #8e7843',
    'wheat': '#8a611c #a97a26 #c49434 #daad48 #ebc566 #f6dc8c',
    'sack': '#82735a #9a896c #b09f80 #c3b394 #d4c6a9 #e3d7bd',
    'sackd': '#2a231a #3b3226 #4d4233 #605341 #726450 #84755f',
    'coat': '#15161a #1f2024 #2a2b2e #363637 #434241 #52504c',
    'coatd': '#0a0a0d #101114 #17181b #1f2022 #28282a #323232',
    'patch': '#2b1210 #3c1a16 #4f241d #623026 #753d30 #874b3b',
    'wood': '#2a2019 #3b2e23 #4e3e2f #62503d #77634d #8c775f',
    'woodd': '#14100d #1f1813 #2b221b #382d24 #46392e #554639',
    'rope': '#3a2f1e #50422b #67563a #7f6b4a #96815b #ac976f',
    'steel': '#241b18 #33271f #45362b #55493d #665e55 #7a756f',
    'edge': '#6f7276 #878b90 #9fa4a9 #b7bcc0 #cdd2d5 #e4e8ea',
    'crow': '#050507 #08090c #0d0e13 #13151c #1b1e28 #262a38',
    'iron': '#08080a #0d0e10 #141518 #1c1d21 #26272c #313338',
    'lava': '#d8a23a #e8bb54 #f3d078 #fae19c #fdeebf #fffae2',
    'bone': '#5e574b #7b7262 #988e7b #b4aa94 #cec5ae #e6dfca',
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
        if m in ('straw', 'strawd', 'wheat', 'wood', 'woodd', 'coat', 'coatd', 'patch'):
            v = np.tile(smooth(i * 5)[0], (16, 1)) * 0.6 + smooth(i * 7 + 3, 1) * 0.4
        if m == 'rope':
            v = 0.5 * v + 0.5 * (((x + y) % 4) / 3)
        if m in ('sack', 'sackd'):                                                # a coarse weave
            v = 0.55 * v + 0.30 * (((x + y) % 2)) + 0.1
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


P = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) or 1)


def side(d):
    """Two directions across d."""
    a = unit(np.cross(d, (0.13, 0.2, 1) if abs(d[2]) < 0.8 else (0, 1, 0)))
    return a, unit(np.cross(d, a))


def tuft(v, rng, p, d, n, L, mat='straw', spread=0.55, fall=0.35, r=0.95):
    """Straw that comes out of a seam: a bunch of stalks from p towards d, bending down."""
    d = unit(d)
    a, b = side(d)
    for i in range(n):
        w = unit(d + a * rng.normal() * spread + b * rng.normal() * spread)
        l = L * rng.uniform(0.6, 1.25)
        v.tube([p + w * 0.4, p + w * l * 0.55, p + w * l + (0, -l * fall, 0)], r, 0.42, mat if i % 4 else 'strawd', (-0.8, 1.6))


def ear(v, p, d, L, rng):
    """An ear of wheat on its stalk, heavy at the top."""
    d = unit(d)
    q = p + d * L * 0.62 + (0, 0.4, 0)
    e = p + d * L + P(d[0] * 1.5, -0.14 * L, d[2] * 1.5)
    v.tube([p, q, e], 0.75, 0.6, 'straw', (-1.0, 0.6))
    h = unit(e - q) * 1.0 + (0, -0.25, 0)
    for k in range(4):
        v.ball(e + h * 1.7 * k, (1.45 - 0.16 * k,) * 3, 'wheat', 1.6 if k % 2 else 0.2)
    v.tube([e + h * 6, e + h * 9.5 + (rng.normal() * 0.8, 0, 0)], 0.6, 0.35, 'wheat', (0.8, 2))


def wrap(v, p, d, r, n=3, mat='rope', gap=1.55):
    """Turns of rope round a limb."""
    d = unit(d)
    p = np.asarray(p, float)
    R = r + gap * n + 2
    for k in range(n):
        c = p + d * gap * (k - (n - 1) / 2)
        v.where(c - R, c + R, lambda x, y, z: (lambda h, q: (abs(h) < 0.74) & (q < (r + 1.0) ** 2) & (q > (r - 1.4) ** 2))((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2],
                (x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2 - ((x - c[0]) * d[0] + (y - c[1]) * d[1] + (z - c[2]) * d[2]) ** 2), mat, 1.2 - 1.3 * (k % 2))


def stick(v, pts, r0, r1, rng, mat='wood', lvl=(0, 0), knots=3):
    v.tube(pts, r0, r1, mat, lvl)
    C, _ = spline(pts, 0.5)
    for i in range(knots):
        t = rng.uniform(0.15, 0.85)
        p = C[int((len(C) - 1) * t)]
        r = r0 + (r1 - r0) * t
        a = rng.uniform(0, 6.3)
        v.ball(p + (r * 0.7 * math.cos(a), 0, r * 0.7 * math.sin(a)), (r * 0.62, r * 0.8, r * 0.62), 'woodd', 0.6)


# ------------------------------------------------------------------------------------------------ what holds him up
HIP = P(0, 57, -2)
NECK = P(0, 97, 9)
BEAM = (P(-47, 103.5, 0), P(0, 97, 2), P(48, 89.0, 0))                              # the yoke hangs to his left
SHO = {1: P(27, 92.6, 1), -1: P(-27, 100.6, 1)}
BY = lambda x: 96.6 - 0.152 * x                                                  # the beam's height at x


def legs(v):
    rng = np.random.default_rng(3)
    # right: the post he was set on, sharpened to be driven into the ground
    v.to('thR')
    a, k, f = P(-5.5, 58, -2), P(-9.5, 31, 6), P(-10.5, 0, -1)
    stick(v, [a, (a + k) / 2 + (-0.8, 0, 1), k], 3.6, 2.9, rng)
    v.to('shR')
    v.ball(k, (3.4, 3.8, 3.4), 'woodd', 0.4)
    wrap(v, k, k - a, 3.0, 4)
    stick(v, [k, (k + f) / 2 + (-0.3, 0, 0.4), f + (0, 9, 0)], 3.4, 3.2, rng)
    v.tube([f + (0, 10, 0), f + (0, 0, 0)], 3.3, 0.9, 'wood', (0.6, 2.2))
    tuft(v, rng, k + (-1, 2, 1), (-0.5, -0.4, 0.9), 9, 9)
    # left: a bundle of branches, splayed into a root that grips
    v.to('thL')
    a, k, f = P(5.5, 57, -2), P(10.5, 33, 7), P(11.5, 5, -2)
    for i in range(3):
        o = P(1.6 * math.cos(i * 2.1), 0, 1.6 * math.sin(i * 2.1))
        stick(v, [a + o, (a + k) / 2 + o * 1.5 + (0.8, 0, 1), k + o], 2.2, 1.9, rng, 'woodd' if i == 1 else 'wood', knots=1)
    wrap(v, a + (k - a) * 0.5 + (0.8, 0, 1), k - a, 4.1, 3)
    v.to('shL')
    v.ball(k, (3.9, 4.0, 3.9), 'woodd', 0.2)
    for i in range(3):
        o = P(1.5 * math.cos(i * 2.1 + 1), 0, 1.5 * math.sin(i * 2.1 + 1))
        stick(v, [k + o, (k + f) / 2 + o * 1.4, f + o], 2.1, 2.0, rng, 'woodd' if i == 2 else 'wood', knots=1)
    wrap(v, k + (f - k) * 0.42, f - k, 3.9, 3)
    for i, (x, z) in enumerate(((-6, 7), (1, 10), (8, 7), (9, -3), (-3, -8), (-8, -1))):
        v.tube([f, f + (x * 0.55, -0.6, z * 0.55), f + (x, -4.2, z)], 2.2, 0.7, 'wood' if i % 2 else 'woodd', (0, 1.6))
    tuft(v, rng, k + (1, 1, 2), (0.5, -0.5, 0.9), 8, 8)


def trunk(v):
    rng = np.random.default_rng(8)
    v.to('hips')
    v.ball(HIP, (8.0, 5.0, 6.0), 'sackd', 0.2, rough=0.5)
    v.tube([(-6.5, 58, -2), (6.5, 57, -2)], 3.4, 3.4, 'woodd', (0.4, 0.4))
    for i in range(26):
        a = i * 2.4
        tuft(v, rng, HIP + (6.5 * math.cos(a), -1, 4.8 * math.sin(a)), (math.cos(a) * 0.7, -1, math.sin(a) * 0.7), 2, 9, spread=0.25, fall=0.1)
    v.to('belly')                                                                  # a sheaf of straw where the waist should be
    v.tube([(0, 57, -2), (0, 65, -5.5), (0, 73, -6)], 6.4, 5.2, 'straw', (-0.4, 0.4), mid=4.6)
    for i in range(30):
        a = i * 2.4
        y = rng.uniform(58, 64)
        q = P(5.2 * math.cos(a), y, 4.8 * math.sin(a) - 3)
        v.tube([q, q + (-0.6 * math.cos(a), 7, -1.6), q + (0.6 * math.cos(a), 14, -2.4)], 0.8, 0.5, 'straw' if i % 3 else 'strawd', (-1.2, 1.4))
    wrap(v, (0, 66, -5.4), (0, 1, -0.2), 5.2, 4)
    v.to('chest')                                                                  # ribs of bent branches round a harvest that still burns
    sp = [(0, 72, -8), (0, 82, -9), (0, 91, -6), (0, 98, 2)]
    stick(v, sp, 2.7, 2.3, rng, 'woodd')
    for i, (y, w, d, z) in enumerate(((75, 7.8, 8.0, -2), (79.6, 10.8, 10.6, -0.5), (84.2, 13.0, 12.2, 0.8), (88.8, 13.8, 12.6, 1.6), (93.2, 12.4, 11.0, 2.4))):
        for s in (1, -1):
            e = 2.0 if not (s > 0 and i in (1, 2, 3)) else 8.6                       # two of them are broken open
            v.tube([(0.8 * s, y + 1.5, z - d + 0.5), (w * 0.72 * s, y + 1.0, z - d * 0.66), (w * s, y - 0.4, z + 0.5), (w * 0.76 * s, y - 2.0, z + d * 0.74), (e * s, y - 2.6, z + d)], 1.5, 1.05, 'wood' if (i + (s > 0)) % 2 else 'woodd', (0.0, 1.6))
    v.tube([(-1, 73, 6.5), (-1.2, 80, 10.4), (-1, 88, 13.6), (-1, 93.5, 13.6)], 1.5, 1.4, 'wood', (0.6, 1.2))
    for p, d, n, L in (((8, 74, 2), (1, -0.6, 0.4), 7, 9), ((-9, 77, 3), (-1, -0.5, 0.6), 7, 9), ((-4, 73, 6), (-0.3, -1, 0.7), 8, 10), ((4, 73, 7), (0.3, -1, 0.6), 8, 11)):
        tuft(v, rng, P(*p), d, n, L)
    v.to('straw')
    v.ball((-1.5, 83, -2.5), (8.0, 10.5, 5.5), 'strawd', -0.6, rough=1.0)
    for i in range(26):
        a = i * 2.4
        q = P(6.5 * math.cos(a) - 1, rng.uniform(75, 90), 4 * math.sin(a) - 1.5)
        v.tube([q, q + (1.5 * math.cos(a), 2, 2.4 * abs(math.sin(a)) + 1), q + (2.6 * math.cos(a), 1, 4)], 0.8, 0.4, 'straw', (-1, 1))
    v.to('heart')                                                                 # the first ear they never cut, still ripe
    v.ball((4.4, 84, 4.0), (5.2, 7.0, 4.6), 'wheat', 0.4, rough=0.7)
    v.ball((5.0, 84.4, 6.0), (4.1, 5.8, 4.2), 'lava', rough=0.6)
    for k in range(7):
        a = k * 0.9
        v.tube([(4.6, 84, 5), (4.6 + 4.6 * math.cos(a), 84 + 6.4 * math.sin(a), 6.0), (4.6 + 7.0 * math.cos(a), 84 + 9.6 * math.sin(a), 4.4)], 0.9, 0.35, 'lava')


def yoke(v):
    """The arms of his cross, still on his shoulders, and the post broken behind the head."""
    rng = np.random.default_rng(12)
    v.to('beam')
    stick(v, BEAM, 3.5, 3.3, rng, 'wood', (0.4, 0.8), knots=7)
    for s in (1, -1):
        e = BEAM[2] if s > 0 else BEAM[0]
        for i in range(5):                                                        # the ends splintered
            a = i * 1.3
            q = e + (0, 2.0 * math.cos(a), 2.0 * math.sin(a))
            v.tube([q - (2 * s, 0, 0), q + ((3 + 3 * rng.random()) * s, 0.4, 0)], 1.25, 0.4, 'wood', (0.8, 2.4))
        for x in (9, 19, 40):
            q = P(x * s, BY(x * s) + 2.4, 3)
            v.tube([q, q + (0.3 * s, 3.2, 1.0)], 0.8, 0.7, 'iron', (1, 3))           # nails
            v.ball(q + (0.3 * s, 3.5, 1.1), (1.35, 0.7, 1.35), 'iron', 2.4)
    stick(v, [(1.0, 74, -12), (0.4, 96, -7.5), (-3.0, 120, -7), (-6, 136, -8)], 3.5, 3.0, rng, 'woodd', (0.2, 1.0), knots=5)
    for i in range(6):
        a = i * 1.05
        q = P(-6 + 1.7 * math.cos(a), 134, -8 + 1.7 * math.sin(a))
        v.tube([q, q + (-0.5, 4 + 4.5 * rng.random(), 0)], 1.2, 0.35, 'wood', (0.6, 2.4))
    for k in (-1, 1):                                                             # lashed crosswise
        v.tube([(4.2 * k, 101.5, 4.6), (0, 96.5, 6.2), (-4.2 * k, 91.5, 4.0)], 1.05, 1.05, 'rope', (1, 1))
        v.tube([(4.4 * k, 101.5, 4.4), (4.8 * k, 101, -6), (3 * k, 97, -11)], 1.0, 1.0, 'rope', (0.6, 0.2))
    wrap(v, (0.3, 97, -7.5), (0, 1, 0.1), 3.9, 3)
    for s in (1, -1):
        wrap(v, SHO[s], (1, -0.1, 0), 4.0, 4)


# ------------------------------------------------------------------------------------------------ the head
FACE, ROLL, BIG = P(-1.0, 107.5, 27), math.radians(13), 1.28                                # it hangs forward, and to one side


def head(v):
    rng = np.random.default_rng(5)
    c, cr, sr = FACE, math.cos(ROLL), math.sin(ROLL)
    at = lambda x, y, z: c + P(x * cr - y * sr, x * sr + y * cr, z) * BIG                 # from the face to the world
    lx = lambda x, y: (((x - c[0]) * cr + (y - c[1]) * sr) / BIG, (-(x - c[0]) * sr + (y - c[1]) * cr) / BIG)
    k = lambda *r: tuple(q * BIG for q in r)
    v.to('neck')
    v.tube([(0, 92, 2), (0, 97.5, 10), at(0.6, -6, -6)], 3.4, 2.9, 'strawd', (-0.6, 0))
    for i in range(3):
        o = P(1.8 * math.cos(i * 2.1), 0, 1.8 * math.sin(i * 2.1))
        v.tube([P(0, 92, 2) + o, P(0, 98.5, 10) + o, at(0.6, -6, -6) + o], 1.0, 0.9, 'rope', (0.4, 1.0))
    v.to('head')
    v.ball(c, k(9.4, 10.2, 9.0), 'sack', 0.2, rough=0.35)
    v.ball(at(0, 5.5, -1.5), k(8.6, 7.5, 8.4), 'sack', 0.3)
    v.ball(at(0.4, -7.0, 0.6), k(7.0, 6.4, 6.6), 'sack', -0.1, rough=0.4)
    wrap(v, at(0.6, -12.4, -1.6), at(0, 1, 0.25) - c, 5.0, 3)
    for i in range(15):                                                           # the mouth of the sack, below the rope, frayed
        a = i * 2 * math.pi / 15
        q = at(0.6 + 3.8 * math.cos(a), -14, -1.8 + 3.6 * math.sin(a))
        v.tube([q, q + (2.0 * math.cos(a), -2.4, 1.6 * math.sin(a)), q + (2.6 * math.cos(a), -3.4 - 2.2 * rng.random(), 2.0 * math.sin(a))], 1.3, 0.6, 'sack' if i % 3 else 'sackd', (-0.8, 0.8))
    lo, hi = c - (18, 24, 6), c + (18, 22, 19)
    sl = v._box(lo, hi)[0]
    box = lambda f, mat, lvl, z0=1.0: v.where(lo, hi, lambda x, y, z: (v.m[sl] > 0) & (z > c[2] + z0) & f(*lx(x, y)), mat, lvl)
    box(lambda x, y: (abs(x - 1.0 * np.sin(y * 0.42)) < 0.55) & (y > 1.5), 'sackd', -0.8)            # the seam down the forehead
    for s in (1, -1):                                                            # folds pulled towards the mouth
        for e0, e1 in (((5.6, -3.2), (9.2, -0.4)), ((6.2, -6.0), (9.4, -7.4)), ((2.0, 3.4), (4.4, 7.2))):
            box(lambda x, y: (lambda t: (t > 0) & (t < 1) & (abs(y - (e0[1] + (e1[1] - e0[1]) * t)) < 0.55))((x * s - e0[0]) / (e1[0] - e0[0])), 'sackd', -0.5)
    # two holes torn with a thumb, not at one height, falling inward; something looks out
    for s, dy, rx, ry in ((1, 2.0, 2.7, 2.1), (-1, 1.3, 3.3, 2.7)):
        q = lambda x, y, k=1.0: ((x - 4.2 * s) / (rx * k)) ** 2 + ((y - dy - 0.42 * (x * s - 4.2)) / (ry * k)) ** 2 < 1
        box(lambda x, y: q(x, y, 1.45), 'sackd', -1.2)
        v.cut(lo + (0, 0, 15), hi, lambda x, y, z: q(*lx(x, y)))
        v.where(lo + (0, 0, 12), c + (18, 22, 12.6), lambda x, y, z: q(*lx(x, y), 1.1) & (v.m[v._box(lo + (0, 0, 12), c + (18, 22, 12.6))[0]] > 0), 'iron', -2)
        v.ball(at(3.9 * s, dy - 0.2, 7.3), (1.7, 1.5, 1.8), 'lava')
    # the mouth they sewed shut: it opened, from ear to ear
    my = lambda x: -5.6 + 0.075 * x * x + 0.4 * np.sin(x * 1.5)
    gape = lambda x: 2.7 - 0.046 * x * x
    box(lambda x, y: (abs(x) < 8.0) & (abs(y - my(x)) < gape(x) + 0.75), 'sackd', -1.4, 0.0)
    v.cut(lo + (0, 0, 12), hi, lambda x, y, z: (lambda X, Y: (abs(X) < 7.4) & (abs(Y - my(X)) < gape(X)))(*lx(x, y)))
    v.where(lo + (0, 0, 9), c + (18, 22, 10.5), lambda x, y, z: (lambda X, Y: (abs(X) < 7.6) & (abs(Y - my(X)) < gape(X) + 0.3))(*lx(x, y)), 'iron', -2)
    for i in range(7):                                                            # the stitches are still there; most of them
        x = (i - 3) * 2.2
        z = 9.3 * math.sqrt(max(0.05, 1 - (x / 9.6) ** 2)) + 0.1
        y, g = float(my(np.array(x))), float(gape(np.array(x)))
        for q in (1, -1):
            v.ball(at(x, y + q * (g + 1.1), z - 0.2), 1.05, 'iron', -1)                    # the holes they pass through
        if i in (2, 5):
            v.tube([at(x, y + g + 1.0, z), at(x + 0.3, y - 0.6, z + 0.9), at(x + 0.1, y - 2.4, z + 0.6)], 0.62, 0.5, 'bone', (1.0, 1.0))
            continue
        v.tube([at(x - 0.3, y + g + 1.1, z), at(x, y, z + 0.8), at(x + 0.3, y - g - 1.1, z - 0.3)], 0.66, 0.66, 'bone', (0.6, 0.6))
    for x, y, d in ((-8.2, -1.0, (-0.8, -0.6, 0.3)), (8.4, -0.6, (0.8, -0.6, 0.3))):
        tuft(v, rng, at(x, y, 3.0), d, 5, 6.5, spread=0.35, r=0.75)
    box(lambda x, y: (abs(x - 6.4) < 2.3) & (abs(y - 7.4) < 2.0), 'patch', 0.6, 0.5)
    # the hat of whoever set him there, worn through, pushed back from the face
    v.to('hat')
    h = at(0.2, 9.2, -2.2)
    u = unit(at(0.02, 1, -0.44) - c)
    a = unit(np.cross(u, (0, 0, 1)))
    b = np.cross(a, u)
    nz = np.random.default_rng(4).uniform(-1, 1, 24)
    loc = lambda x, y, z: [(x - h[0]) * e[0] + (y - h[1]) * e[1] + (z - h[2]) * e[2] for e in (a, u, b)]

    def brim(x, y, z):
        X, Y, Z = loc(x, y, z)
        r, t = np.hypot(X, Z), np.arctan2(X, Z)
        R = 24.5 + 1.8 * np.sin(3 * t + 0.6) + 1.4 * nz[((t + math.pi) / (2 * math.pi) * 23.99).astype(int)]
        R = R - 8.5 * (np.abs(t - 1.35) < 0.16) - 5.0 * (np.abs(t + 0.75) < 0.10) - 6.0 * (np.abs(t + 2.3) < 0.13)      # bites
        k = (r / 24.5) ** 2
        return X, Y + k * (1.2 + 6.5 * np.abs(np.sin(t)) ** 1.5) + 1.2 * np.sin(5 * t) * k, Z, r, R                       # the sides sag, the front does not
    f = lambda x, y, z: (lambda X, Y, Z, r, R: (r < R) & (abs(Y) < 1.05))(*brim(x, y, z))
    lv = lambda x, y, z: (lambda X, Y, Z, r, R: 0.9 * np.sin(np.arctan2(X, Z) * 19) * (r > 12) - 0.6 * ((r % 4.6) < 1.1) + 1.4 * (r > R - 1.6))(*brim(x, y, z))
    v.where(h - 31, h + 31, f, 'strawd', lv)
    v.tube([h - u * 0.5, h + u * 5.5 - a * 0.5, h + u * 9.5 - a * 2.6 - b * 1.0], 13.2, 9.6, 'strawd', (-0.3, 0.7), rings=5, depth=0.9)      # a low crown that caved in
    v.cut(h - 20, h + 20, lambda x, y, z: (lambda X, Y, Z: (Y > 8.6 + 0.35 * X) & (np.hypot(X + 2, Z + 1) < 8.2) & (Y > 7.0))(*loc(x, y, z)))
    v.where(h - 16, h + 16, lambda x, y, z: (lambda X, Y, Z: (Y > 0.8) & (Y < 4.0) & (np.hypot(X, Z) < 13.9) & (np.hypot(X, Z) > 9))(*loc(x, y, z)), 'patch', lambda x, y, z: 0.8 * np.sin(x * 0.9))
    for i in range(14):                                                           # straw standing out of the hole
        t = rng.uniform(0, 6.28)
        q = h + u * 8.5 - a * (2.5 + 6.8 * math.cos(t)) + b * 6.8 * math.sin(t)
        v.tube([q, q + u * 4 - a * 2.0 * math.cos(t), q + u * 6.5 - a * 4.0 * math.cos(t) + b * 3 * math.sin(t)], 0.75, 0.35, 'straw', (0, 1.6))
    for i in range(18):
        t = rng.uniform(0, 6.28)
        q = h + a * 23 * math.sin(t) + b * 23 * math.cos(t) - u * (1.2 + 6.5 * abs(math.sin(t)) ** 1.5)
        v.tube([q - (a * math.sin(t) + b * math.cos(t)) * 2, q + (a * math.sin(t) + b * math.cos(t)) * 3.6 - u * 1.6], 0.7, 0.35, 'straw', (0, 1.6))


# ------------------------------------------------------------------------------------------------ the arms, the sickles and the scythe
def rag(v, rng, p, q, L, mat, wide=0.0, out=(0, 0, 0), lvl=0.0, torn=0.45):
    """A strip of cloth between p and q that falls L, torn at the hem."""
    p, q, out = (np.asarray(a, float) for a in (p, q, out))
    l0, l1 = L * rng.uniform(1 - torn, 1.05), L * rng.uniform(1 - torn, 1.05)
    w = (q - p) * wide
    s0, s1 = rng.normal() * 1.1, rng.normal() * 1.1
    v.sheet([p, p - w * 0.4 + out * 0.6 + (0, -l0 * 0.5, s0), p - w + out + (0, -l0, -s0)], [q, q + w * 0.4 + out * 0.6 + (0, -l1 * 0.5, s1), q + w + out + (0, -l1, -s1)], 1.3, mat, lvl, billow=1.4 * rng.normal(), creases=2, over=True)


def arm(v, s, el, wr):
    rng = np.random.default_rng(30 + s)
    k, sh = 'L' if s > 0 else 'R', SHO[s] + (0, -2, 0)
    el, wr = P(*el), P(*wr)
    v.to('up' + k)
    for i in range(2):
        o = P(1.3 * (1 - 2 * i), 0, 1.2 * (1 - 2 * i))
        stick(v, [sh + o, (sh + el) / 2 + o * 1.6 + (1.4 * s, 0, -0.6), el + o], 2.5, 2.1, rng, 'wood' if i else 'woodd', knots=2)
    d = unit(el - sh)
    a, b = side(d)
    for i in range(11):                                                           # the sleeve, in strips round the arm
        t = i * 2 * math.pi / 11
        o, o2 = a * math.cos(t) + b * math.sin(t), a * math.cos(t + 0.68) + b * math.sin(t + 0.68)
        L = np.linalg.norm(el - sh) * rng.uniform(0.72, 1.32)
        v.sheet([sh + o * 5.6 - d * 2, sh + o * 6.4 + d * L * 0.5, sh + o * 7.0 + d * L], [sh + o2 * 5.6 - d * 2, sh + o2 * 6.4 + d * L * 0.5, sh + o2 * 7.2 + d * (L - 3)], 1.3, 'coat' if i % 4 else 'coatd', 0.3, creases=2, over=True)
    wrap(v, sh + d * 15, d, 6.4, 2)
    v.to('fo' + k)
    v.ball(el, (3.4, 3.6, 3.4), 'woodd', 0.2)
    for i in range(3):
        o = P(1.5 * math.cos(i * 2.1), 0, 1.5 * math.sin(i * 2.1))
        stick(v, [el + o, (el + wr) / 2 + o * 1.5 + (0.9 * s, 0, 0.6), wr + o * 0.8], 2.0, 1.7, rng, 'wood' if i != 1 else 'woodd', knots=2)
    wrap(v, el + (wr - el) * 0.35 + (0.7 * s, 0, 0.4), wr - el, 4.0, 3)
    wrap(v, el + (wr - el) * 0.88, wr - el, 3.4, 4)
    tuft(v, rng, el + (2 * s, -2, 0), (s * 0.8, -1, 0.3), 9, 9)
    tuft(v, rng, wr - unit(wr - el) * 3, unit(wr - el) + P(0.2 * s, 0, 0.4), 10, 8, spread=0.7)


def sickle(v, p, d, out, L, w):
    """One finger: a reaping hook bound to the bone of the hand."""
    d, out = unit(d), unit(out)
    back = [p, p + d * L * 0.34 + out * L * 0.17, p + d * L * 0.72 + out * L * 0.10, p + d * L - out * L * 0.22]
    inn = [p + d * 0.5 - out * 0.4, p + d * L * 0.34 + out * (L * 0.17 - w), p + d * L * 0.68 + out * (L * 0.10 - w * 0.95), p + d * L - out * L * 0.215]
    v.sheet(back, inn, 1.35, 'steel', 0.4, over=True)
    mid = [q + (b - q) * 0.62 for q, b in zip(back, inn)]
    v.sheet(mid, inn, 1.7, 'edge', 0.6, over=True)
    v.tube([p - d * 3.4, p + d * 1.2], 1.35, 1.25, 'wood', (0.2, 1))


def hands(v):
    rng = np.random.default_rng(40)
    v.to('haL')
    w = P(*LEFT)
    v.ball(w + (0, -2.6, 0.6), (4.4, 4.8, 3.6), 'woodd', 0.2)
    for i, (dx, dz, L) in enumerate(((0.62, 0.10, 27), (0.24, 0.34, 32), (-0.18, 0.40, 31), (-0.60, 0.26, 25))):
        d = unit((dx, -1, dz))
        q = w + P(dx * 5.5, -5.0, dz * 5.5) + d * 3.4
        v.tube([w + (dx * 3, -2, dz * 3), q], 1.6, 1.3, 'wood', (0.4, 1))
        sickle(v, q + d * 1.6, d, unit((dx * 1.3, 0.25, 0.9)), L, 4.4)
        wrap(v, q + d * 0.6, d, 2.0, 3, gap=1.3)
    v.tube([w + (-3, -1, 0), w + (-5.6, -3.4, -1.6), w + (-5.2, -8, -1.4)], 1.5, 0.7, 'wood', (0.4, 1.6))
    v.to('haR')
    w = P(*GRIP)
    v.ball(w + (0.6, 0, -2.6), (3.8, 4.4, 3.6), 'woodd', 0.2)
    for i in range(4):
        q = w + SHAFT * (3.4 - 2.4 * i)
        v.tube([q + (1.6, 0, -3.0), q + (-2.6, 0, -2.0), q + (-3.3, 0, 1.2), q + (-0.6, 0, 3.0), q + (1.8, 0, 2.2)], 1.3, 0.9, 'wood' if i % 2 else 'woodd', (0.2, 1.6))
    v.tube([w + (2.0, 3.8, -2), w + (3.4, 4.6, 1.4), w + (1.2, 4.4, 3.4)], 1.5, 1.0, 'wood', (0.4, 1.4))


LEFT = (36, 47, 10)
GRIP, SHAFT = (-37, 53, 18), unit((-0.11, 1, -0.05))


def scythe(v):
    """He took the great scythe of the village, and bound to it the blades of all the others."""
    rng = np.random.default_rng(50)
    v.to('scythe')
    g = P(*GRIP)
    lo, hi = g - SHAFT * 49, g + SHAFT * 80
    stick(v, [lo, g - SHAFT * 20 + (0.8, 0, 1.4), g, g + SHAFT * 44 + (-0.6, 0, -1.2), hi], 2.0, 2.3, rng, 'wood', (0.2, 0.8), knots=7)
    v.ball(lo, (2.6, 3.0, 2.6), 'iron', 1.2)
    v.tube([lo, lo - SHAFT * 4.5], 1.9, 0.5, 'iron', (1, 2.6))
    for t in (-26, 25):                                                           # the two grips of a mower
        q = g + SHAFT * t
        v.tube([q, q + (1.5, 1, 7.0)], 1.5, 1.7, 'woodd', (0.4, 1.6))
        wrap(v, q, SHAFT, 2.5, 3, gap=1.35)
    n = hi - SHAFT * 4
    at = lambda x, y, z: n + P(x, y, z)                                          # the blade goes out from him, comes round, and ends in a hook
    back = [at(5, 2, 0), at(-8, 7.5, 1.0), at(-22, 7.5, 2.5), at(-34, 1, 4.0), at(-42.0, -12, 5.0), at(-44, -25, 5.5)]
    edge = [at(5, -5, 0), at(-7, -2.2, 1.0), at(-19, -2.0, 2.4), at(-28.5, -6.5, 3.8), at(-36.5, -15, 4.9), at(-43.6, -25.5, 5.5)]
    v.sheet(back, edge, 1.9, 'steel', 0.3, over=True)
    v.sheet([a + (b - a) * 0.62 for a, b in zip(back, edge)], [b + (b - a) * 0.10 for a, b in zip(back, edge)], 2.3, 'edge', 0.8, over=True)
    v.tube([b + (0, -0.4, 0) for b in back], 1.9, 0.8, 'steel', (-0.6, 1.0))             # the rib along the back
    for t in (1, 2, 3):
        v.ball(back[t] * 0.72 + edge[t] * 0.28 + (0, 0, 1.0), (1.2, 1.2, 1.2), 'iron', 2.2)
    for i, (h, L, sg) in enumerate(((-15, 14, 1), (-24, 16, -1))):                       # the blades of the others
        q = hi + SHAFT * h
        o = P(sg, 0.15, 0.1)
        bk = [q + (0, 2.0, 0), q + o * L * 0.5 + (0, 3.6, 0), q + o * L + (0, -4.5, 0)]
        ed = [q + (0, -2.6, 0), q + o * L * 0.48 + (0, -0.4, 0), q + o * L + (0, -4.9, 0)]
        v.sheet(bk, ed, 1.5, 'steel', 0.2, over=True)
        v.sheet([a + (b - a) * 0.6 for a, b in zip(bk, ed)], ed, 1.9, 'edge', 0.4, over=True)
        wrap(v, q, SHAFT, 2.9, 4, gap=1.4)
    wrap(v, n, SHAFT, 3.2, 6, gap=1.4)
    for i in range(3):                                                            # a strip of someone's red shirt
        q = n + SHAFT * (-6 - i)
        rag(v, rng, q + (1.5, 0, 1.5), q + (3.6, -0.5, 1.5), 15 - 3 * i, 'patch', out=(2.6, 0, -2 + i), torn=0.3)


# ------------------------------------------------------------------------------------------------ the coat, the wheat and the crows
def coat(v):
    rng = np.random.default_rng(60)
    v.to('cape')                                                                  # over the yoke: short, in tongues
    for i in range(15):
        x = -25 + i * 3.5
        y = BY(x) + 3.0
        for z, o, L in ((-3.4, -3.0, 25), (4.6, 2.4, 13)):
            if z > 0:
                continue
            rag(v, rng, (x - 0.4, y, z * 0.55), (x + 4.0, y - 0.4, z * 0.55), L * (1 - 0.006 * abs(x)), 'coat' if (i + (z > 0)) % 4 else 'coatd', out=(0, 0, o), lvl=0.5)
    v.to('coatB')                                                                 # the long tail of the coat
    for lay, (r, L, y) in enumerate(((11.5, 62, 88), (10.2, 50, 72), (9.0, 33, 60))):
        n = 11 - lay
        for i in range(n):
            a0, a1 = (math.pi * (0.50 + 1.0 * (i + e) / n) for e in (-0.06, 1.06))           # round the back
            p = lambda a, k: P(r * k * math.sin(a * 1.0) * 1.0, 0, 0)
            A, B = (P(-r * math.cos(a - math.pi / 2) * -1 if 0 else r * math.sin(a - math.pi), y, -r * abs(math.cos(a - math.pi)) * 0.9 - 2) for a in (a0, a1))
            A, B = P(r * math.sin(a0 - math.pi), y, -2 - 0.95 * r * math.cos(a0 - math.pi)), P(r * math.sin(a1 - math.pi), y, -2 - 0.95 * r * math.cos(a1 - math.pi))
            m = math.pi * (0.5 + (i + 0.5) / n) - math.pi
            rag(v, rng, A, B, L, ('coat', 'coat', 'patch', 'coatd')[i % 4 if lay == 1 else (i % 2) * 3 if lay == 2 else (0, 0, 3)[i % 3]], wide=0.28, out=(6.5 * math.sin(m), 0, -6.5 * math.cos(m) - 1), lvl=0.4)
    for s, n in ((1, 'L'), (-1, 'R')):                                            # the two fronts, hanging open
        v.to('coat' + n)
        for i in range(3):
            x = 15.5 - 1.6 * i
            rag(v, rng, (x * s, 93, -3 + 3.0 * i), ((x - 1.4) * s, 93, 0.4 + 3.0 * i), 66 - 9 * i, 'coat' if i % 3 else 'coatd', wide=0.3, out=(5.6 * s, 0, 3.0 - i), lvl=0.5, torn=0.42)
        rag(v, rng, (17.4 * s, 70, 1), (15.6 * s, 70, 7.0), 12, 'patch' if s > 0 else 'sackd', wide=0.05, out=(1.2 * s, 0, 0.6), lvl=0.8, torn=0.15)


def crop(v):
    """The harvest that came with him: it grows out of his back and his shoulders."""
    rng = np.random.default_rng(70)
    v.to('crop')
    for i in range(64):
        x = rng.uniform(-20, 20)
        back = rng.random()
        p = P(x, BY(x) + 1.5 - 12 * back, -4 - 6.5 * back)
        d = P(x * 0.034 + rng.normal() * 0.24, 1.15 - 0.75 * back + rng.normal() * 0.22, -0.34 - 0.55 * back + rng.normal() * 0.22)
        ear(v, p, d, rng.uniform(13, 30) * (1.1 - 0.014 * abs(x)), rng)
    for i in range(20):
        x = rng.uniform(-22, 22)
        tuft(v, rng, P(x, BY(x) + 2, -3), (x * 0.03, 0.7, -0.7), 3, 11, 'strawd', fall=0.1)


def crow(v, name, p, yaw, k=1.0, look=0.0, wings=False):
    """A crow on its perch: heavy beak, hunched."""
    v.to(name)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    A = lambda x, y, z: P(p[0] + k * (c * x + s * z), p[1] + k * y, p[2] + k * (-s * x + c * z))
    v.tube([A(0, 3.2, -4.5), A(0, 4.6, -0.5), A(0, 7.0, 3.0)], 2.6 * k, 2.7 * k, 'crow', (0, 0.5), mid=3.5 * k)
    v.tube([A(0, 3.0, -4), A(0, 0.8, -9), A(0, -1.0, -13)], 2.1 * k, 1.0 * k, 'crow', (-0.4, 1.2))
    for w in (1, -1):
        if wings:
            v.sheet([A(2 * w, 7, 2), A(9 * w, 13, 0), A(17 * w, 12, -4), A(23 * w, 7, -7)], [A(2 * w, 4, -4), A(8 * w, 6, -7), A(14 * w, 3, -10), A(20 * w, 0, -11)], 1.2, 'crow', 0.9, scallop=0.10, creases=4, over=True)
        else:
            v.tube([A(2.5 * w, 6.2, 1.5), A(3.5 * w, 4.0, -3), A(2.0 * w, 1.6, -9.5)], 2.0 * k, 0.7 * k, 'crow', (1.4, 0.4))
        v.tube([A(1.2 * w, 2.0, 0), A(1.4 * w, -0.6, 0.8)], 0.7 * k, 0.7 * k, 'iron', (1, 1))
    h = A(0.8 * look, 9.4, 4.8)
    v.ball(h, (2.6 * k,) * 3, 'crow', 0.9)
    f = unit(A(look, 9.0, 12) - h)
    v.tube([h + f * 1.8 * k, h + f * 4.6 * k, h + f * 6.8 * k + (0, -1.3 * k, 0)], 1.35 * k, 0.45 * k, 'iron', (1.6, 3.2))
    o = unit(np.cross(f, (0, 1, 0)))
    for w in (1, -1):
        v.ball(h + o * 2.1 * k * w + f * 1.3 * k + (0, 0.7, 0), (0.75 * k,) * 3, 'lava')


def flock(v):
    top = lambda x: (x, BY(x) + 4.0, 1.0)
    crow(v, 'crow0', top(19), 20, 0.95, look=3)
    crow(v, 'crow1', top(41), -35, 0.85, look=-4)
    crow(v, 'crow2', top(-16), -14, 0.9, look=-5)
    crow(v, 'crow3', top(-41), 38, 0.9, look=5)
    crow(v, 'crow4', (-7, 140, -8), 32, 0.95, look=-3)


def rattles(v):
    """What they tied to him to make a noise in the wind: pots, a bell without a tongue, bones. He is heard before he is seen."""
    for i, (x, L, kind) in enumerate(((45.5, 19, 'pot'), (38, 11, 'bones'), (-36.5, 12, 'pot'), (-44.5, 21, 'bones'), (-40.5, 8, 'cup'))):
        v.to('tin%d' % i)
        p = P(x, BY(x) - 2.6, 4.6)
        e = p + (0, -L, 0.6)
        v.tube([p + (0, 5, 0), p + (0.2, -L * 0.5, 0.8), e], 0.6, 0.6, 'rope', (0.8, 1.0))
        if kind == 'bones':
            for k in range(3):
                q = e + (0, -2.6 * k, 0)
                v.tube([q + (-2.6, 0.5 * (k - 1), 0), q + (2.6, -0.5 * (k - 1), 0)], 0.85, 0.85, 'bone', (0.6, 1.2))
                for w in (-1, 1):
                    v.ball(q + (2.7 * w, -0.5 * w * (k - 1), 0), 1.2, 'bone', 1.4)
        else:
            r, h = (3.6, 5.6) if kind == 'pot' else (2.5, 4.4)
            v.where(e - 9, e + 6, lambda x, y, z: (lambda q, t: (t > 0) & (t < h) & (q < r * (0.72 + 0.28 * np.minimum(1, t / 2))) & ((q > r - 1.5) | (t < 1.4)))(np.hypot(x - e[0], z - e[2]), e[1] - y), 'iron', lambda x, y, z: 1.0 + 1.8 * (e[1] - y > h - 1.3) - 0.8 * np.sin(x * 2))


def pieces(wide=12, high=11):
    v = Layers(wide, high, 47)
    legs(v)
    trunk(v)
    crop(v)
    coat(v)
    yoke(v)
    head(v)
    arm(v, 1, (36, 70, -6), (36, 49, 9))
    arm(v, -1, (-36, 78, -6), (-36, 54, 13.5))
    hands(v)
    scythe(v)
    rattles(v)
    flock(v)
    return v


def warden():
    v = pieces().whole()
    crumbs(v)
    return v


if __name__ == '__main__':
    from PIL import Image
    use()
    out, tex, v = sys.argv[1], textures(), warden()
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 4:
        yaw, pitch, zoom = map(float, sys.argv[2:5])
        look = tuple(map(float, sys.argv[5].split(','))) if len(sys.argv) > 5 else (0, 74, 0)
        preview(v, tex, yaw, pitch, 1100, 1100, zoom=zoom, look=look, bg=(74, 78, 92)).save(os.path.join(out, 'espantalho_1.png'))
    else:
        im = Image.new('RGB', (900 * 2, 900 * 2))
        for i, (yaw, pitch) in enumerate(((0, 4), (40, 6), (90, 4), (205, 10))):
            im.paste(preview(v, tex, yaw, pitch, 900, 900, zoom=5.3, look=(-8, 74, 0), bg=(74, 78, 92)), (900 * (i % 2), 900 * (i // 2)))
        im.save(os.path.join(out, 'espantalho.png'))
    print('voxels', int((v.m > 0).sum()))
