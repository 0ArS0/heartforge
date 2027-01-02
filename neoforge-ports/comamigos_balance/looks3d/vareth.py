"""Vareth, the First Forged: what the last guardian was. A knight five blocks tall, in the armour he was given before he needed anything else.
This is the first of his three bodies; the other two are made out of this one (vareth2.py, vareth3.py), so that whoever sees them still knows him.
Every piece goes on a layer of its own, so that each can move, break and fall by itself.
Space: px (16 = one block), front = +z, feet on y = 0, x = his left.
usage: python vareth.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, Vol, spline  # noqa: E402

# fenda* = what cracks open and burns from inside as he is hurt: plain steel until then
SET = ['', 'aco', 'acod', 'relevo', 'ouro', 'ourod', 'malha', 'pano', 'panod', 'fio', 'cinza', 'couro', 'ferro', 'lamina', 'gume', 'lava', 'sangue', 'fenda1', 'fenda2', 'fenda3', 'carne', 'carned', 'osso', 'pelo']
RAMPS = {
    'aco': '#0e1015 #13161c #191c24 #20242d #292e39 #353b48',
    'acod': '#08090c #0d0f13 #13151b #1a1d24 #23262f #2e323d',
    'relevo': '#22262e #2c313b #383f4a #47505c #586270 #6c7786',
    'ouro': '#281a09 #392510 #4b3216 #5f411e #745229 #8a6637',
    'ourod': '#150e07 #1f150b #2b1e10 #382817 #463420 #56422b',
    'malha': '#0e0f12 #16181c #1f2227 #2b2e35 #3a3e46 #4c515b',
    'pano': '#1a0406 #260608 #33090b #420d0e #521213 #631a18',
    'panod': '#0c0203 #120304 #1a0506 #230708 #2d0a0b #380e0e',
    'fio': '#20251f #2f382f #414c42 #556156 #6c796c #869384',
    'cinza': '#090708 #0f0b0b #171010 #20150f #2b1a10 #3a2010',
    'couro': '#120c09 #1c130e #281b13 #35251a #443123 #54402f',
    'ferro': '#030304 #060608 #09090c #0c0d10 #101116 #15161c',
    'lamina': '#1a1d23 #24282f #30353e #3e444f #4e5662 #606976',
    'gume': '#4a515b #5c646f #707984 #858e99 #9aa3ad #b0b8c1',
    'lava': '#a51c06 #cc2c09 #ea4711 #fb6a20 #ff9440 #ffc478',
    'sangue': '#7c1204 #a81d06 #d2330b #ee5416 #ff7d2c #ffb35a',
    'fenda1': '#ff5a18 #ff6a20 #ff7c2c #ff903c #ffa850 #ffc274',
    'fenda2': '#ff4410 #ff5416 #ff661e #ff7c2c #ff9642 #ffb464',
    'fenda3': '#ff3a0c #ff4a12 #ff5e1a #ff7828 #ff963e #ffba66',
    'carne': '#230b0b #340f0e #481513 #5e1d19 #762a22 #90402f',
    'carned': '#100607 #1a090a #260d0d #341211 #431916 #54221c',
    'osso': '#2c261d #3e372a #534a3a #695f4c #807561 #988d77',
    'pelo': '#080708 #0d0c0d #141213 #1c191a #252122 #302b2c',
}


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update(ID[q] for q in ('lava', 'sangue'))


def textures():
    y, x = np.mgrid[0:16, 0:16]
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        v = 0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2)
        if m in ('pano', 'panod', 'cinza', 'pelo'):
            v = 0.62 * smooth(i * 3, 2) + 0.20 * np.tile(smooth(i * 5)[0], (16, 1)) + 0.14 * ((x + y) % 2)
        if m == 'malha':
            v = 0.25 + 0.5 * (((x + 2 * (y // 2 % 2)) % 4 < 2) ^ (y % 2 == 0)) + 0.2 * smooth(7, 1)
        if m in ('aco', 'acod', 'lamina', 'relevo'):
            v = 0.22 + 0.58 * v
            v[smooth(i * 13, 0) > 0.985] = 0.06
        t[i] = tones(np.clip(v, 0, 0.999), RAMPS[m].split())
    return t


P = lambda *a: np.array(a, float)
unit = lambda q: np.asarray(q, float) / np.linalg.norm(q)
SIDES = ((1, 'L'), (-1, 'R'))
# the joints
HIP = {s: P(5.2 * s, 42, 0) for s in (1, -1)}
KNEE = {s: P(6.8 * s, 24.5, 2.2) for s in (1, -1)}
ANK = {s: P(7.8 * s, 6.5, -1.0) for s in (1, -1)}
SH = {s: P(11.6 * s, 63.5, -1.0) for s in (1, -1)}
EL = {s: P(16.6 * s, 49.0, -2.0) for s in (1, -1)}
HA = {s: P(18.0 * s, 35.5, 2.0) for s in (1, -1)}
NECK, HEAD = P(0, 67.5, -0.5), P(0, 70.0, 0.4)
HEART = P(0, 57.0, 3.6)                                                          # where there was one; now a cage with a door
GRIP = P(44, 20, 0)                                                              # the sword stands by itself on its own layer, point up: between the two hands
BLADE = 74
GRAO = 0.75                                                                      # a voxel, in px


class Fina(Layers):
    """The same layers with a finer grain: three quarters of a pixel. He is the smallest of his three bodies, and the one seen closest."""
    def to(self, name):
        if name not in self.parts:
            w, h, seed = self.size
            self.parts[name] = Vol(w, h, 1, scale=1 / GRAO, seed=seed)
        self.__dict__['now'] = self.parts[name]

    def whole(self):
        w, h, seed = self.size
        v = Vol(w, h, 1, scale=1 / GRAO, seed=seed)
        for p in self.parts.values():
            on = p.m > 0
            v.m[on], v.l[on] = p.m[on], p.l[on]
        return v


def volutas(u, w, c=9.0, k=3.0, cheio=.5):
    """Scrolls, as an engraver draws them: in every square a spiral, each turning against its neighbour."""
    i, j = np.floor(u / c), np.floor(w / c)
    a, b = (u / c - i - .5) * c, (w / c - j - .5) * c
    turn = np.where((i + j) % 2 == 0, 1, -1)
    r, th = np.hypot(a, b), np.arctan2(b, a * turn) + j * 1.7
    return (abs((r / k - th / (2 * math.pi)) % 1 - .5) * k < cheio) & (r < c * .56)


def skin(v):
    """What of a piece looks at air."""
    a = np.pad(v.m > 0, 1)
    full = np.ones_like(v.m, bool)
    for ax in range(3):
        for d in (1, -1):
            full &= np.roll(a, d, ax)[1:-1, 1:-1, 1:-1]
    return (v.m > 0) & ~full


def gume(v):
    """Where steel was rubbed by three hundred years of war it shines: every sharp corner of a plate."""
    for n, p in v.parts.items():
        st = p.m == ID['aco']
        if not st.any():
            continue
        a = np.pad((p.m > 0).astype(np.float32), 2)
        for ax in range(3):
            a = sum(np.roll(a, d, ax) for d in (-2, -1, 0, 1, 2)) / 5
        d = a[2:-2, 2:-2, 2:-2]
        edge = st & skin(p) & (d < .33)
        p.m[edge] = ID['relevo']
        p.l[edge] = -.6


def lames(v, a, b, r0, r1, n, flare=1.0, mat='aco', lip='relevo', thick=1.5, flat=(1, 1)):
    """A limb in lames: each one opens over the next, and its lip is bright."""
    a, b = P(*a), P(*b)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    pad = max(r0, r1) + flare + 2

    def q(x, y, z):
        w = (x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]
        R = np.sqrt(((x - a[0] - w * d[0]) / flat[0]) ** 2 + (y - a[1] - w * d[1]) ** 2 + ((z - a[2] - w * d[2]) / flat[1]) ** 2)
        t = w / L * n
        return w, R - (r0 + (r1 - r0) * w / L) - flare * (t % 1.0), t % 1.0
    on = lambda x, y, z: (lambda w, e, t: (w >= 0) & (w < L) & (e < .5) & (e > .5 - thick))(*q(x, y, z))
    step = L / n
    v.where(np.minimum(a, b) - pad, np.maximum(a, b) + pad, on,
            lambda x, y, z: np.where(q(x, y, z)[2] > 1 - 1.0 / step, ID[lip], ID[mat]), lambda x, y, z: (lambda t: .5 * t - 1.5 * (t < .22) + .3)(q(x, y, z)[2]))


def grava(v, cond, mat, of=('aco',), lvl=0.0):
    """Engrave: of what is seen of these materials, where cond(x, y, z) is true becomes mat."""
    on = np.argwhere(skin(v) & np.isin(v.m, [ID[q] for q in of]))
    if not len(on):
        return
    x, y, z = ((on + .5) * v.s + v.o).T
    c = on[cond(x, y, z)]
    v.m[tuple(c.T)] = ID[mat]
    v.l[tuple(c.T)] = lvl


def frame(s):
    """The frame of a hand hanging open: where the palm looks, where the fingers go, the side of the thumb."""
    u = unit(HA[s] - EL[s] + P(0, 0, .5))
    n = P(-s, 0, 0)
    n = unit(n - u * (n @ u))
    return n, u, np.cross(n, u) * s


def fingers(s):
    n, u, h = frame(s)
    k = 'L' if s > 0 else 'R'
    at = lambda a, b, c: HA[s] + u * a + h * b + n * c
    out = []
    for i, (w, L, r) in enumerate(((-3.0, 2.9, .92), (-1.0, 3.5, 1.05), (1.0, 3.7, 1.1), (3.0, 3.4, 1.05))):
        out.append(('d%d%s' % (i, k), at(6.3, w, .2), at(6.3 + L, w * 1.06, .35), at(6.3 + L * 1.95, w * 1.1, .8), r))
    out.append(('d4' + k, at(2.4, 3.4, .9), at(4.6, 5.3, 1.9), at(7.3, 5.9, 2.5), 1.15))
    return out


def luva(v, s):
    """Gauntlet: a mitten of lames over the back, a plate on every joint of every finger."""
    k = 'L' if s > 0 else 'R'
    n, u, h = frame(s)
    at = lambda a, b, c: HA[s] + u * a + h * b + n * c
    in_ = lambda x, y, z: tuple((x - HA[s][0]) * e[0] + (y - HA[s][1]) * e[1] + (z - HA[s][2]) * e[2] for e in (u, h, n))
    v.to('ha' + k)
    lo, hi = HA[s] - 12, HA[s] + 12
    v.ball(HA[s], 2.3, 'malha')
    v.where(lo, hi, lambda x, y, z: (lambda a, b, c: (a > .3) & (a < 6.6) & (abs(b) < 3.5 + .12 * a) & (abs(c + .1) < 1.55))(*in_(x, y, z)), 'couro', -.4)
    v.where(lo, hi, lambda x, y, z: (lambda a, b, c: (a > .4) & (a < 7.0) & (abs(b) < 4.0 + .1 * a) & (c < -.9 + .07 * b * b * .5) & (c > -2.9 + .10 * b * b))(*in_(x, y, z)), 'aco',
            lambda x, y, z: (lambda a, b, c: 1.6 - 2.6 * ((a % 2.3) < .8))(*in_(x, y, z)))
    for name, a, b, c, r in fingers(s):
        v.to('ha' + k)
        if name[1] != '4':
            v.ball(a - n * 1.0, 1.25, 'relevo', .6)
        else:
            v.ball(a, 1.6, 'acod', .2)
        v.to(name + 'a')
        v.tube([a, b], r, r * .95, 'aco', (.8, 1.4))
        v.to(name + 'b')
        v.ball(b - n * .35, r * 1.08, 'relevo', .8)
        v.tube([b, (b + c) / 2, c], r * .95, r * .55, 'aco', (1.0, 2.2))


def braco(v, s):
    k = 'L' if s > 0 else 'R'
    d = unit(EL[s] - SH[s])
    v.to('up' + k)
    v.ball(SH[s], 4.3, 'malha')
    v.tube([SH[s], EL[s]], 3.7, 3.0, 'malha')
    lames(v, SH[s] + d * 4.0, EL[s] - d * 2.6, 4.0, 3.5, 3, .9)
    e = unit(HA[s] - EL[s])
    v.to('fo' + k)
    v.ball(EL[s], 3.4, 'acod', .6)
    v.fin(EL[s] + (1.5 * s, 3.4, -1.5), EL[s] + (1.5 * s, -3.4, -1.5), EL[s] + (3.4 * s, .6, -7.2), 2.0, 'aco', (0, 2.4))      # the couter, drawn to a point
    v.fin(EL[s] + (1.5 * s, 3.0, 0), EL[s] + (1.5 * s, -3.0, 0), EL[s] + (5.8 * s, 1.6, -1.6), 1.6, 'aco', (0, 2.2))
    v.ball(EL[s] + (2.6 * s, 0, -.4), (1.3, 1.9, 1.9), 'ouro', .8)
    v.tube([EL[s] + e * 2.0, HA[s] - e * .6], 3.9, 3.0, 'aco', (0, .6))
    v.tube([HA[s] - e * 3.6, HA[s] + e * .6], 3.5, 4.3, 'aco', (.4, 1.6))                     # the cuff opens over the hand
    w = lambda x, y, z: (x - EL[s][0]) * e[0] + (y - EL[s][1]) * e[1] + (z - EL[s][2]) * e[2]
    grava(v, lambda x, y, z: abs(w(x, y, z) - 13.9) < .65, 'ouro', ('aco',), .6)
    grava(v, lambda x, y, z: (w(x, y, z) > 4.0) & (w(x, y, z) < 12.5) & (abs(z - (EL[s][2] + e[2] * w(x, y, z))) < 2.4) & volutas(z * 1.0, w(x, y, z), 5.0, 2.5, .5), 'relevo', ('aco',), .6)
    v.fin(EL[s] + e * 3.2 + (2.6 * s, 0, 0), EL[s] + e * 11.0 + (2.6 * s, 0, 0), EL[s] + e * 3.6 + (6.6 * s, 1.0, -1.0), 1.2, 'relevo', (0, 1.6))                       # a vane along the forearm
    v.to('up' + k)


def perna(v, s):
    k = 'L' if s > 0 else 'R'
    v.to('th' + k)
    d = unit(KNEE[s] - HIP[s])
    v.ball(HIP[s], 5.0, 'malha')
    v.tube([HIP[s], KNEE[s]], 4.9, 3.7, 'malha')
    lames(v, HIP[s] + d * 3 + (.4 * s, 0, .4), KNEE[s] - d * 2.4 + (.2 * s, 0, .5), 5.0, 4.0, 3, 1.0)
    t = lambda x, y, z: (x - HIP[s][0]) * d[0] + (y - HIP[s][1]) * d[1] + (z - HIP[s][2]) * d[2]
    grava(v, lambda x, y, z: (abs(t(x, y, z) - 13.6) < .7), 'ouro', ('aco',), .4)
    grava(v, lambda x, y, z: (z > 2.2) & (t(x, y, z) > 4) & (t(x, y, z) < 12.6) & volutas(x - 6 * s, y, 6.0, 3.0, .5), 'relevo', ('aco',), .5)
    v.to('sh' + k)
    K, A = KNEE[s], ANK[s]
    v.ball(K, 3.9, 'acod', .3)
    # the knee: a shield with a ridge, wings at the sides, and a lame above and below
    v.where(K - 9, K + 9, lambda x, y, z: (lambda q: (q <= 1) & (z > K[2] + .2 + .10 * (x - K[0]) ** 2))(((x - K[0]) / 4.7) ** 2 + ((y - K[1]) / 5.6) ** 2 + ((z - K[2]) / 5.4) ** 2), 'aco', lambda x, y, z: .4 + 2.4 * (abs(x - K[0]) < .6) - 1.6 * (abs(abs(y - K[1]) - 3.0) < .5))
    grava(v, lambda x, y, z: (z > K[2]) & (abs(((x - K[0]) / 4.7) ** 2 + ((y - K[1]) / 5.6) ** 2 - .78) < .16), 'ouro', ('aco',), .6)
    v.fin(K + (3.4 * s, 3.6, 1), K + (3.4 * s, -3.6, 1), K + (8.2 * s, 1.4, -2.2), 1.6, 'aco', (0, 2.2))
    v.fin(K + (-1.8, 3.6, 3.6), K + (1.8, 3.6, 3.6), K + (.4 * s, 9.2, 4.6), 1.6, 'aco', (.2, 2.4))                         # a point that guards the thigh
    e = unit(A - K)
    v.tube([K + e * 2, A], 3.5, 2.5, 'malha')
    v.tube([K + e * 3.4 + (0, 0, .5), K + e * 9 + (0, 0, -.3), A + (0, 4.4, .2)], 4.3, 3.3, 'aco', (0, .6), mid=4.3)
    lames(v, A + (0, 6.4, .1), A + (0, .4, .1), 3.0, 3.4, 2, 1.0)
    v.tube([K + e * 4 + (0, 0, 4.2), A + (0, 2, 3.4)], .8, .7, 'relevo', (1.6, 1.2))                                     # the shin's edge
    grava(v, lambda x, y, z: (y > 13.6) & (y < 20.5) & (z > -1) & volutas((x - 7.2 * s) * 1.0, y, 6.0, 3.0, .5), 'relevo', ('aco',), .4)
    grava(v, lambda x, y, z: abs(y - 13.0) < .7, 'ouro', ('aco',), .2)
    v.to('ft' + k)
    v.ball(A, 3.1, 'malha')
    v.tube([A + (0, -1.4, -3.4), A + (0, -2.6, 2), A + (.3 * s, -3.9, 7.4), A + (.5 * s, -4.9, 13.4)], 3.3, 1.0, 'aco', (.2, 1.8), rings=6, depth=1.7, flat=(1.08, .9, 1))
    v.where(A + (-5, -6.5, -7), A + (5, -3.8, 11), lambda x, y, z: (abs(x - A[0]) < 3.3 - .11 * np.maximum(0, z - 2)) & (y > 0) & (y < 2.0) & (z > A[2] - 4.6) & (z < A[2] + 10.8), 'acod')
    v.fin(A + (-1, 0, -4), A + (1, 0, -4), A + (0, 2.4, -9.2), 1.2, 'ouro', (0, 1.4))                                       # the spur


def torso(v):
    v.to('hips')
    v.where((-10, 36, -9), (10, 47, 9), lambda x, y, z: (x / 7.8) ** 2 + ((y - 41.5) / 5.4) ** 2 + (z / 6.2) ** 2 <= 1, 'malha')
    # the fauld: three lames that open downwards
    for i in range(3):
        y0, r = 44.2 - 2.9 * i, 7.3 + .9 * i
        v.where((-13, y0 - 3, -11), (13, y0 + 1, 11), lambda x, y, z: (lambda q, h: (h >= 0) & (h < 3.3) & (abs(np.hypot(x / 1.10, z / .92) - (r + .28 * h)) < 1.1))(0, y0 - y), 'aco', lambda x, y, z: 1.6 * (y0 - y > 2.2) - 1.0 * (y0 - y < .9))
    grava(v, lambda x, y, z: (y < 37.4), 'ouro', ('aco',), .5)
    v.where((-12, 43, -10), (12, 47.4, 10), lambda x, y, z: (abs(np.hypot(x / 1.08, z / .9) - 7.0) < 1.25) & (abs(y - 45.2) < 1.5), 'couro', lambda x, y, z: .9 * (abs(y - 45.2) > .9))
    for a in range(-3, 4):
        if a:
            q = a * .46
            v.ball((7.9 * math.sin(q), 45.2, 7.0 * math.cos(q)), 1.0, 'ourod', .6)
    # the buckle: a face that screams, in gold
    v.ball((0, 45.0, 7.2), (3.2, 3.6, 1.9), 'ouro', .2)
    for x in (-1.2, 1.2):
        v.ball((x, 46.0, 9.0), (.75, .8, .8), 'ferro', -1)
    v.ball((0, 43.6, 9.0), (.9, 1.3, .9), 'ferro', -1)
    for s, k in SIDES:                                                            # tassets
        v.to('tas' + k)
        v.where((4 * s - 9, 27, -8), (4 * s + 9, 41, 10), lambda x, y, z: (lambda a, r, h: (abs(a) < .78 - .035 * h) & (h > 0) & (h < 12.5 - 5.5 * (a / .8) ** 2) & (abs(r - (8.5 + .22 * h)) < 1.05))(np.arctan2(x * s, z / .92) - .95, np.hypot(x / 1.1, z / .92), 39.4 - y), 'aco',
                lambda x, y, z: .5 - 1.8 * (((39.4 - y) % 4.2) < .9))
        grava(v, lambda x, y, z: (lambda a, h: h > 10.4 - 5.5 * (a / .8) ** 2)(np.arctan2(x * s, z / .92) - .95, 39.4 - y), 'ouro', ('aco',), .6)
        grava(v, lambda x, y, z: volutas(np.arctan2(x * s, z) * 9, y, 5.0, 2.5, .5) & (y > 31), 'relevo', ('aco',), .5)
    v.to('belly')
    v.tube([(0, 44.5, 0), (0, 53, -.3)], 6.7, 7.6, 'malha', flat=(1.05, 1, .86))
    for i in range(3):                                                            # the plackart climbs to a point
        y0 = 45.6 + 2.8 * i
        h = lambda x, y: y - y0 + abs(x) * .30 - 1.2
        v.where((-12, y0 - 4, -10), (12, y0 + 8, 10), lambda x, y, z: (h(x, y) > 0) & (h(x, y) < 3.6) & (abs(np.hypot(x / 1.10, z / .90) - (6.8 + .25 * i + .30 * h(x, y))) < .95), lambda x, y, z: np.where(h(x, y) > 2.8, ID['relevo' if i < 2 else 'ouro'], ID['aco']), lambda x, y, z: .4 * h(x, y) - .9)
    v.to('chest')
    cu = lambda x, y, z: (x / (10.6 + .05 * (y - 58))) ** 2 + ((y - 58.6) / 9.6) ** 2 + ((z + .6) / (7.4 + .7 * np.clip(1 - abs(x) / 4, 0, 1))) ** 2
    v.where((-14, 50, -12), (14, 69, 12), lambda x, y, z: cu(x, y, z) <= 1, 'aco', lambda x, y, z: .2 + .7 * (y - 58) / 8)
    # the door of the chest: a round mouth, an old gold rim with teeth, and bars
    C = HEART
    rr = lambda x, y: np.hypot(x - C[0], (y - C[1]) * .94)
    v.cut((-7, 50, 0), (7, 64, 12), lambda x, y, z: (rr(x, y) < 4.7) & (z > 1.0))
    v.where((-7, 50, -2), (7, 64, 2), lambda x, y, z: (rr(x, y) < 5.0) & (z > -.5) & (z < 1.4), 'ferro', -2)
    v.where((-9, 48, 2), (9, 66, 11), lambda x, y, z: (abs(rr(x, y) - 5.7) < 1.15) & (cu(x, y, z) < 1.30) & (cu(x, y, z) > .72), 'ouro', lambda x, y, z: .6 + 1.2 * (abs(rr(x, y) - 5.7) < .6) - 1.8 * (abs(np.sin(np.arctan2(x, y - C[1]) * 6)) < .22))
    grava(v, lambda x, y, z: volutas(x + 9.0 * (x < 0), y - 2.0, 9.0, 3.0, .55) & (z > 0) & (rr(x, y) > 7.4), 'relevo', ('aco',), .7)
    grava(v, lambda x, y, z: volutas(x, y, 9.0, 3.0, .5) & (z < -3) & (abs(x) > 1.6), 'relevo', ('aco',), .2)
    grava(v, lambda x, y, z: (abs(y - 51.2 - abs(x) * .16) < .8) & (z > -4), 'ouro', ('aco', 'relevo'), .4)
    v.where((-2, 50, -11), (2, 67, -6), lambda x, y, z: (abs(x) < 1.1) & (cu(x * 0, y, z) < 1.25) & (cu(x * 0, y, z) > .8), 'relevo', lambda x, y, z: 1.2 - 2.2 * ((y % 3) < 1))      # a spine of lames
    for i in (-1, 1):                                                             # bars of the cage
        v.tube([(i * 1.9, 61.8, 6.6), (i * 2.1, 57, 8.2), (i * 1.9, 52.4, 6.8)], .62, .62, 'ourod', (1, .4))
    v.tube([(-4.9, 57.4, 6.4), (0, 57.0, 8.4), (4.9, 57.4, 6.4)], .62, .62, 'ourod', (1, 1))
    v.to('coracao')
    v.ball(C + (0, -.2, .2), (3.0, 3.5, 2.5), 'lava', 0)
    v.ball(C + (1.3, 2.3, .2), (1.7, 1.8, 1.7), 'lava', .5)
    v.tube([C + (-.4, 2.6, 0), C + (-1.4, 4.2, -.6)], .9, .6, 'lava')
    v.to('chest')
    # the gorget stands up to the chin
    v.tube([(0, 65.0, -.8), (0, 69.4, -.2)], 6.4, 5.0, 'acod', (0, .8), rings=3, depth=1.5, flat=(1.05, 1, .95))
    v.where((-9, 66, -8), (9, 73, 8), lambda x, y, z: (abs(np.hypot(x / 1.05, (z + .2) / .98) - 5.4 - .25 * (y - 67)) < .85) & (y > 67) & (y < 71.0 - 2.4 * (z > 3) * (abs(x) < 3.4) + .8 * (z < -2)), 'aco', lambda x, y, z: 1.0)
    grava(v, lambda x, y, z: (y > 69.8), 'ouro', ('aco',), .6)


def cabeca(v):
    """The helm is shut, and the crown grows out of it: nobody took one off without the other."""
    v.to('head')
    c = P(0, 75.0, .6)
    hm = lambda x, y, z: (x / (5.1 - .07 * np.maximum(0, c[1] - y))) ** 2 + np.where(y > c[1], ((y - c[1]) / 6.4) ** 2, ((y - c[1]) / 9.0) ** 2) + ((z - c[2]) / (5.6 + 2.3 * np.clip(1 - abs(x) / 4.2, 0, 1) * (z > c[2]))) ** 2
    box = (c - 11, c + 11)
    v.where(*box, lambda x, y, z: (hm(x, y, z) <= 1) & (y > 67.8 + .42 * np.maximum(0, 4 - z)), 'aco', 0)
    front = lambda x, y, z: (z > c[2] + .8) & (hm(x, y, z) > .60) & (hm(x, y, z) <= 1.02)
    shell = lambda x, y, z: (hm(x, y, z) <= 1.17) & (hm(x, y, z) > .84) & (z > c[2] + .4)
    ax = lambda x: abs(x)
    # two slits drawn upwards like a hawk's, and below them breaths cut in a fan
    v.where(*box, lambda x, y, z: front(x, y, z) & (abs(y - 75.2 - (ax(x) - 2) * .46) < .95) & (ax(x) < 4.7) & (ax(x) > .9), 'ferro', -2)
    for i in range(4):
        v.where(*box, lambda x, y, z: front(x, y, z) & (abs(y - 72.9 + i * 1.35 - ax(x) * .34) < .36) & (ax(x) > .9) & (ax(x) < 3.4 - .3 * i), 'ferro', -2)
    for s in (1, -1):
        v.ball((2.5 * s, 75.5, 5.3), (1.35, .62, 1.2), 'lava', 1.5)
        v.where(*box, lambda x, y, z: shell(x, y, z) & (abs(y - 77.1 - (x * s - 2) * .52) < .60) & (x * s > .5) & (x * s < 5.6), 'ouro', .8)                                  # brows of gold
        v.where(*box, lambda x, y, z: shell(x, y, z) & (abs(x * s - 4.1 + .10 * (74 - y)) < .55) & (y < 74.4) & (y > 67.4), 'relevo', .6)      # a rib down each cheek
        v.ball((5.2 * s, 74.6, -.6), (1.1, 2.0, 2.0), 'ourod', .6)
        v.ball((5.9 * s, 74.6, -.6), (.8, .9, .9), 'relevo', .6)
    v.where(*box, lambda x, y, z: shell(x, y, z) & (ax(x) < .55) & (y < 78.4), 'relevo', .9)                                                            # the keel of the visor
    v.fin((-1, 69.2, 7.0), (1, 69.2, 7.0), (0, 66.0, 9.2), 1.2, 'relevo', (.2, 1.2))
    grava(v, lambda x, y, z: (z < .5) & volutas(z + 3, y, 6.0, 2.5, .42), 'relevo', ('aco',), .2)
    # the crown: it is not worn, it grew: a low band of the same black steel, and thorns that lean away from his face
    band = lambda x, y, z: np.hypot(x / 5.3, (z - c[2]) / 6.0)
    v.where(c - 10, c + 12, lambda x, y, z: (abs(band(x, y, z) - 1) < .17) & (abs(y - 79.0 - .10 * (z - c[2])) < 1.1), 'acod', lambda x, y, z: .4 + 1.0 * (abs(y - 79.0) > .6))
    for i, (g, h, out, back) in enumerate(((0, 6.5, 1.6, -1.0), (26, 5.0, 2.6, -1.6), (-24, 4.2, 2.4, -1.4), (52, 8.5, 4.2, -3.0), (-50, 7.0, 4.0, -3.0), (82, 6.0, 5.6, -4.0), (-80, 9.0, 4.8, -4.4), (116, 9.5, 4.0, -5.0), (-112, 6.0, 5.0, -4.4), (150, 7.0, 2.6, -5.6), (-148, 8.5, 2.6, -6.0), (180, 6.0, .6, -6.4))):
        e = P(math.sin(math.radians(g)), 0, math.cos(math.radians(g)))
        q = c + P(4.9 * e[0], 3.4, 5.6 * e[2])
        v.tube([q, q + e * out * .5 + P(0, h * .42, back * .3), q + e * out * .8 + P(0, h * .74, back)], 1.15, .3, 'aco' if i % 3 else 'relevo', (-.2, 1.8), rings=3, depth=.9)
    v.to('neck')
    v.tube([(0, 64, -1), (0, 72, .2)], 4.0, 3.6, 'malha')


def ombros(v):
    """On the left, the head of the first thing he killed for them, in steel. On the right, seven lames and a wing that stops what comes for his neck."""
    c = SH[1] + (3.6, 2.4, .6)
    v.to('ombL')
    f = unit((.74, -.10, .66))                                                    # it looks where he looks, and a little aside
    up = unit(P(0, 1, 0) - f * f[1])
    r = np.cross(up, f)
    at = lambda a, b, q: c + f * a + r * b + up * q
    loc = lambda x, y, z: tuple((x - c[0]) * e[0] + (y - c[1]) * e[1] + (z - c[2]) * e[2] for e in (f, r, up))
    lo, hi = c - 17, c + 17
    dome = lambda a, b, q: (a / 7.0) ** 2 + (b / 6.6) ** 2 + (q / 6.2) ** 2
    v.where(lo, hi, lambda x, y, z: (lambda a, b, q: (dome(a, b, q) <= 1) & (dome(a, b, q) > .45) & (q > -4.2))(*loc(x, y, z)) & (x > 5.0), 'aco', .2)
    # the muzzle: a wedge, flat on top, split by the mouth; the jaw hangs open over the arm
    v.where(lo, hi, lambda x, y, z: (lambda a, b, q: (a > 1) & (a < 12.6) & (abs(b) < 4.6 - .24 * a) & (q < 3.9 - .24 * a) & (q > -.3 + .02 * a))(*loc(x, y, z)), 'aco', lambda x, y, z: (lambda a, b, q: .2 + 1.4 * (q > 3.2 - .24 * a))(*loc(x, y, z)))
    v.where(lo, hi, lambda x, y, z: (lambda a, b, q: (a > 1) & (a < 10.4) & (abs(b) < 4.0 - .22 * a) & (q < -3.1 - .16 * a) & (q > -5.3 - .10 * a))(*loc(x, y, z)), 'aco', .2)
    v.where(lo, hi, lambda x, y, z: (lambda a, b, q: (a > 1) & (a < 9) & (abs(b) < 3.0 - .2 * a) & (q < -.3) & (q > -3.6 - .16 * a))(*loc(x, y, z)), 'ferro', -2)
    for b in (1, -1):
        v.ball(at(5.4, 3.0 * b, 3.1), (1.9, 1.5, 1.9), 'ferro', -2)                                     # eyes, sunk under the brow
        v.ball(at(5.9, 3.3 * b, 3.0), (1.0, .9, 1.0), 'sangue', 1)
        v.fin(at(2.0, 3.6 * b, 5.0), at(8.0, 1.6 * b, 3.6), at(2.6, 5.6 * b, 7.6), 1.5, 'relevo', (.2, 1.4))
        v.ball(at(12.0, 1.0 * b, 1.0), .8, 'ferro', -2)
        v.fin(at(1.0, 5.2 * b, .6), at(-1.0, 5.2 * b, 3.4), at(-6.8, 8.2 * b, 3.0), 1.5, 'aco', (0, 2.0))                    # ears, laid back
        for i in range(4):
            v.fin(at(3.9 + 2.3 * i, (3.5 - .5 * i) * b, .2), at(5.3 + 2.3 * i, (3.3 - .5 * i) * b, .2), at(4.8 + 2.3 * i, (3.4 - .5 * i) * b, -3.4 if i == 3 else -1.9), 1.3, 'osso', (.4, 1.6))
            if i < 3:
                v.fin(at(4.2 + 2.1 * i, (3.0 - .45 * i) * b, -3.8), at(5.4 + 2.1 * i, (2.8 - .45 * i) * b, -3.9), at(4.9 + 2.1 * i, (3.0 - .45 * i) * b, -1.4 if i == 2 else -2.3), 1.2, 'osso', (.4, 1.4))
    v.tube([at(3, 0, 4.6), at(8, 0, 2.6), at(12.2, 0, 1.6)], .8, .7, 'ouro', (.4, 1.2))                          # a line of gold down the nose
    for a, b, d, q in (((1.0, 3.0, 5.0), (-3.4, 5.0, 10.4), (-1.6, 5.4, 16.0), 1.9), ((1.0, -3.0, 5.0), (-3.4, -4.6, 9.0), (-3.6, -4.0, 13.4), 1.8)):
        v.tube([at(*a), at(*b), at(*d)], q, .5, 'osso', (-.6, 1.5), rings=6, depth=1.5)
    for i in range(3):                                                            # its mane is the rest of the plate, in lames down the arm
        q, w0 = SH[1] + P(3.0 + 1.3 * i, -2.4 - 2.9 * i, 0), 6.6 - .5 * i
        v.where(q - 9, q + 9, lambda x, y, z: (lambda w: (w <= 1) & (w > .58))(((x - q[0]) / w0) ** 2 + ((y - q[1]) / (w0 * .84)) ** 2 + ((z - q[2]) / (w0 * 1.06)) ** 2) & (y > q[1] - 2.6 + .24 * abs(z)) & (x > 10.0), 'aco' if i % 2 else 'acod', lambda x, y, z: np.where(y < q[1] - 1.4 + .24 * abs(z), 2.2, 0), over=False)
        grava(v, lambda x, y, z: (abs(y - q[1] + 2.2 - .24 * abs(z)) < .5) & (x > 13), 'ouro', ('aco', 'acod'), .5) if i == 2 else None
    v.to('ombR')
    c = SH[-1] + (-2.0, 1.4, 0)
    for i in range(5):
        q, r = c + P(-1.25 * i, -2.5 * i, 0), 7.0 - .42 * i
        v.where(q - 10, q + 10, lambda x, y, z: (lambda w: (w <= 1) & (w > .60))(((x - q[0]) / r) ** 2 + ((y - q[1]) / (r * .84)) ** 2 + ((z - q[2]) / (r * 1.06)) ** 2) & (y > q[1] - 2.2 + .22 * abs(z)) & (x < -5.5), 'aco', lambda x, y, z: np.where(y < q[1] - 1.0 + .22 * abs(z), 2.2, -.2))
        grava(v, lambda x, y, z: (abs(y - q[1] + 1.9 - .22 * abs(z)) < .5) & (x < -12), 'ouro' if i == 4 else 'relevo', ('aco',), .4)
    grava(v, lambda x, y, z: volutas(z, y, 7.0, 3.0, .5) & (y > c[1]), 'relevo', ('aco',), .6)
    v.where((-18, 64, -8), (-4, 79, 9), lambda x, y, z: (lambda h, a: (h > 0) & (h < 9.5 - .16 * (z - 1) ** 2) & (abs(x + 8.8 + .20 * h - .06 * (z - 1) ** 2 * .5) < .95))(y - 68.0, 0), 'aco', lambda x, y, z: 1.2 * (y > 74) + .2)      # the haute-piece
    grava(v, lambda x, y, z: (y - 68.0 > 7.9 - .16 * (z - 1) ** 2) & (y > 69), 'ouro', ('aco',), .8)
    grava(v, lambda x, y, z: (y > 69) & volutas(z - 1, y - 68, 6.0, 3.0, .5), 'relevo', ('aco',), .4)
    for z in (-3.6, 0, 3.6):                                                      # studs
        v.ball((-14.8, 64.4, z), 1.0, 'ouro', 1)


SAIA = ((P(9.6, 42.0, 7.0), P(11.4, 41.5, 1.0), P(9.4, 41.5, -6.4)), (P(13.4, 9, 13.0), P(16.0, 7, 4.0), P(13.0, 9, -7.0)))       # the side panels: top and bottom
vao = lambda y, z: np.clip((z - (-6.4 - .6 * (41.5 - y) / 32)) / (13.4 + 6.6 * (41.5 - y) / 32), 0, 1)                            # 0 at their back edge, 1 at the front one


def panos(v):
    """What is left of a royal red: a cape down to the heels, and panels worked in gold thread."""
    v.to('tabF')
    v.sheet([(-4.6, 44, 9.2), (0, 44, 9.9), (4.6, 44, 9.2)], [(-5.6, 9, 12.8), (0, 6, 14.2), (5.6, 9, 12.8)], 1.3, 'pano', .6, creases=0, over=True)
    grava(v, lambda x, y, z: abs(abs(x) - (4.1 + (44 - y) * .028)) < .42, 'fio', ('pano',), .6)
    grava(v, lambda x, y, z: (abs(x) < 3.5) & volutas(x + 3.5, y, 7.0, 2.33, .46) & (y > 12), 'fio', ('pano',), -.1)
    v.to('tabT')
    v.sheet([(-6.0, 43.5, -8.6), (0, 43.5, -9.4), (6.0, 43.5, -8.6)], [(-7.4, 9, -12), (0, 6, -13.4), (7.4, 9, -12)], 1.3, 'panod', .6, creases=0, over=True)
    for s, k in SIDES:                                                            # long split skirts at the sides, lined dark, edged in gold
        v.to('saia' + k)
        v.sheet([SAIA[0][0] * (s, 1, 1), SAIA[0][1] * (s, 1, 1), SAIA[0][2] * (s, 1, 1)], [SAIA[1][0] * (s, 1, 1), SAIA[1][1] * (s, 1, 1), SAIA[1][2] * (s, 1, 1)], 1.3, 'pano', .4, creases=0, over=True)
        grava(v, lambda x, y, z: (lambda u: (u < .05) | (u > .94))(vao(y, z)) & (y < 41), 'fio', ('pano',), .5)
        grava(v, lambda x, y, z: volutas((vao(y, z) - .5) * 11, y, 7.0, 2.4, .46) & (y > 12) & (abs(vao(y, z) - .5) < .36), 'fio', ('pano',), -.2)
    v.to('capa')
    v.sheet([(-13.5, 65.5, -5.6), (-6, 67.0, -8.6), (0, 67.4, -9.2), (6, 67.0, -8.6), (13.5, 65.5, -5.6)], [(-17, 4, -16), (-9, 1.5, -21), (0, 1.2, -23), (9, 1.5, -21), (17, 4, -16)], 1.5, 'pano', .4, billow=-2.5, creases=9, over=True)
    n = v.noise
    for name, top in (('capa', 24), ('tabF', 17), ('tabT', 18), ('saiaL', 18), ('saiaR', 18)):                    # burnt hems, then ash, then nothing
        v.to(name)
        on = np.argwhere(v.m > 0)
        x, y, z = ((on + .5) * v.s + v.o).T
        h = y - (n(x, y * .25, z, 3.2) * 13 - 3) * (1 if name == 'capa' else .8) - 5.0 * (n(x, y * 0, z, 8.0) - .4)
        gone = h < 1.5
        v.m[tuple(on[gone].T)] = 0
        ash = (h < top * .45 + 3 * (n(x, y, z, 2.0) - .5)) & ~gone
        v.m[tuple(on[ash].T)] = ID['cinza']
        em = ash & (h < 2.6) & (n(x, y, z, 1.6) > .62)
        v.m[tuple(on[em].T)] = ID['sangue']                                        # the hem still burns, here and there
        hole = (n(x + 7, y, z, 3.4) > .80) & (y < top * 1.7) & ~gone
        v.m[tuple(on[hole].T)] = 0
    v.to('gola')                                                                  # fur on the shoulders, two clasps and a chain
    v.tube([(-12.4, 65.6, -4.6), (-7, 67.6, -7.6), (0, 68.0, -8.6), (7, 67.6, -7.6), (12.4, 65.6, -4.6)], 2.4, 2.4, 'pelo', (0, .6), rings=17, depth=1.8)


def espada(v):
    """Made for someone twice his size. He grew to deserve it, he used to say."""
    v.to('arma')
    g = GRIP
    b0 = g[1] + 11.5
    top = b0 + BLADE
    lo, hi = g - P(16, 19, 6), g + P(16, BLADE + 16, 6)
    wid = lambda y: np.where(y < b0 + 9, 4.0, np.where(y > top - 12, np.maximum(0, (top - y) / 12 * 4.3), 5.1 - .8 * (y - b0) / BLADE))
    nick = lambda x, y: ((x - g[0] - 4.6) ** 2 * 2 + (y - b0 - 41) ** 2 < 5.5) | ((x - g[0] + 4.8) ** 2 * 2 + (y - b0 - 56) ** 2 < 3.5)
    v.where(lo, hi, lambda x, y, z: (y > b0) & (y < top) & (abs(x - g[0]) < wid(y)) & (abs(z - g[2]) < 1.55 - .9 * (abs(x - g[0]) > wid(y) - 1.4)) & ~nick(x, y), 'lamina',
            lambda x, y, z: -1.2 * (abs(x - g[0]) < 1.1) * (y < top - 14))
    grava(v, lambda x, y, z: abs(x - g[0]) > wid(y) - 1.2, 'gume', ('lamina',), .4)
    v.cut(lo, hi, lambda x, y, z: (abs(x - g[0]) < 1.1) & (y > b0 + 9) & (y < top - 16) & (abs(z - g[2]) > .9))                       # the fuller, and what was written in it
    grava(v, lambda x, y, z: (abs(x - g[0]) < 1.1) & (y > b0 + 9) & (y < top - 16) & ((np.floor(y / 1.0) * 7 + np.floor(x) * 3) % 5 < 2) & (y % 5 > 1.2), 'ourod', ('lamina',), 1)
    v.where(lo, hi, lambda x, y, z: (abs(x - g[0]) < 2.6) & (abs(y - b0 - 4.5) < 5.0) & (abs(z - g[2]) < 2.1), 'acod', lambda x, y, z: .6)          # the ricasso, sleeved
    for s in (1, -1):                                                            # the guard: two wings folded down, tips back up
        v.tube([g + (1.5 * s, 10.4, 0), g + (7.5 * s, 11.6, 0), g + (12.0 * s, 9.6, 0), g + (14.2 * s, 13.4, 0)], 2.0, .6, 'ouro', (.2, 1.6), rings=5, depth=1.3)
        v.fin(g + (4 * s, 11.5, 0), g + (8.5 * s, 11.5, 0), g + (6.8 * s, 16.4, 0), 1.4, 'ourod', (.2, 1.6))
        v.ball(g + (3.9 * s, 20.6, 0), (2.4, 1.0, 1.2), 'acod', 1)                                     # lugs above it
    v.ball(g + (0, 11, 0), (3.6, 3.4, 2.7), 'ouro', .6)
    v.ball(g + (0, 11, 2.3), (1.3, 1.5, .9), 'sangue', 1)
    v.ball(g + (0, 11, -2.3), (1.3, 1.5, .9), 'sangue', 1)
    v.tube([g + (0, -9.6, 0), g + (0, 9, 0)], 1.55, 1.65, 'couro', (0, .4), rings=9, depth=1.5)
    for y in (-9.4, -.4, 8.6):
        v.tube([g + (0, y - .6, 0), g + (0, y + .6, 0)], 2.1, 2.1, 'ouro', (.8, .8))
    v.ball(g + (0, -12.6, 0), (2.6, 2.8, 2.2), 'ouro', .2)                                       # the pommel: a claw shut on a dead ember
    v.ball(g + (0, -13.0, 0), (1.9, 2.0, 2.6), 'sangue', .2)
    v.fin(g + (-1.1, -14.6, 0), g + (1.1, -14.6, 0), g + (0, -18.2, 0), 1.3, 'ouro', (.4, 1.6))


def carne(v):
    """What was under the beast: the plate did not hold it in so much as hide it."""
    v.to('carneL')
    c = SH[1]
    v.ball(c + (1.0, .4, 0), (5.6, 5.2, 5.6), 'carned', .2, rough=.35)
    for a, b, d in (((-2, 4, 3), (2.4, 4.6, 3.4), (5.6, .6, 2.6)), ((-2.4, 4.6, -1), (2.0, 5.4, -.6), (6.2, 1.0, -.8)), ((-2, 3.6, -4), (1.6, 3.8, -4.4), (5.0, -.4, -3.2)), ((0, 1, 5.2), (3, 0, 5.2), (5, -3, 3.4))):
        v.tube([c + P(*a), c + P(*b), c + P(*d)], 1.5, 1.0, 'carne', (.2, 1.0))
    for a, b, d in (((-1, 4.6, 1.2), (3.0, 4.6, 1.2), (6.4, .2, .8)), ((-.6, 3.2, 4.6), (3.6, 1.6, 4.6), (5.6, -2.0, 2.8)), ((0, 4, -3), (3.4, 3, -3.2), (6, -1, -2))):
        v.tube([c + P(*a), c + P(*b), c + P(*d)], .55, .45, 'sangue', (.4, .4))
    for a, b, d in (((-3.6, 2.8, 5.2), (-.4, 4.8, 4.6), (2.0, 7.6, 7.4)), ((-3.6, 5.2, -1.4), (-1.2, 6.2, 1.8), (1.4, 9.4, .4)), ((-3.4, 3.6, -5.2), (-.8, 5.2, -4.6), (1.2, 7.4, -7.6))):      # torn steel, still bolted to him
        v.fin(c + P(*a), c + P(*b), c + P(*d), 1.3, 'aco', (.2, 2.0))


def racha(v):
    """Where he will crack, and when: 1 the breastplate and the helm, 2 down the arms and legs, 3 every joint."""
    n = v.noise
    fio = lambda x, y, z, q, w: abs(n(x + q, y * .8 + q, z + 3 * q, 6.5) - .5) < w
    for p, q in (('chest', 1), ('head', 7), ('belly', 3)):
        v.to(p)
        grava(v, lambda x, y, z: fio(x, y, z, q, .020) & ((z > 0) | (abs(x) > 6)), 'fenda1', ('aco', 'acod', 'relevo'), 0)
    for p, q in (('foL', 2), ('upL', 5), ('thL', 4), ('shR', 6), ('foR', 9), ('ombR', 8)):
        v.to(p)
        grava(v, lambda x, y, z: fio(x, y, z, q, .020), 'fenda2', ('aco', 'acod'), 0)
    for s, k in SIDES:
        for p, c, R in (('fo', EL[s], 4.4), ('sh', KNEE[s], 5.2), ('ft', ANK[s], 4.0), ('th', HIP[s], 6.0), ('up', SH[s], 5.5)):
            v.to(p + k)
            grava(v, lambda x, y, z: (np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) < R) & (n(x, y, z, 2.6) > .52), 'fenda3', ('malha', 'acod'), 0)
    v.to('neck')
    grava(v, lambda x, y, z: n(x, y, z, 2.6) > .55, 'fenda3', ('malha',), 0)


def pieces():
    v = Fina(14, 9, 41)
    for s, _ in SIDES:
        perna(v, s)
        braco(v, s)
        luva(v, s)
    torso(v)
    cabeca(v)
    ombros(v)
    panos(v)
    espada(v)
    gume(v)
    carne(v)
    racha(v)
    trofeu(v)
    sobrio(v)
    crumbs(v)
    return alto(v)


def sobrio(v):
    """Gold is for the door of his chest. Everything else is black steel, and the silver of where it was engraved."""
    for n, p in v.parts.items():
        if n in ('chest', 'hips', 'belly', 'trofeu', 'coracao', 'coroa'):
            continue
        p.m[p.m == ID['ouro']] = ID['relevo']
        p.m[p.m == ID['ourod']] = ID['acod']
        if n == 'ombL':                                                           # horns of steel, teeth of bone
            y = (np.arange(p.m.shape[1]) + .5) * p.s + p.o[1]
            q = p.m[:, np.flatnonzero(y > SH[1][1] + 7.5)[0]:]
            q[q == ID['osso']] = ID['acod']


# ---- taller, not wider (the owner, 2027-01-02): he is drawn as he was, and then drawn out upwards. Legs most, trunk a little, arms with it; hands, head and sword as they are
_Y = np.array([(-50, -50), (6.5, 6.5), (24.5, 28.9), (42, 51.0), (47, 56.0), (62, 74.0), (200, 212)], float)
BRACO = 1.12                                                                     # arms


def Y(y):
    return np.interp(y, *_Y.T)


def deY(y):
    return np.interp(y, *_Y.T[::-1])


class Altas:
    """Where every joint is once he is drawn out. own = the arms of who is not him any more."""
    def __init__(self, own=None):
        S0, E0, H0 = own or (SH, EL, HA)
        up = lambda p: P(p[0], Y(p[1]), p[2])
        self.HIP, self.KNEE, self.ANK = ({s: up(q[s]) for s in q} for q in (HIP, KNEE, ANK))
        self.SH = {s: up(S0[s]) for s in S0}
        k = P(1, BRACO, 1)
        self.EL = {s: self.SH[s] + (E0[s] - S0[s]) * k for s in S0}
        self.HA = {s: self.EL[s] + (H0[s] - E0[s]) * k for s in S0}
        self.NECK, self.HEAD, self.HEART = up(NECK), up(HEAD), up(HEART)
        self.GRIP, self.TROFEU, self.BLADE = GRIP, TROFEU, BLADE
        self.de = (S0, E0, H0)

    def mapa(self, n):
        """Of a piece: how high each of its heights goes."""
        S0, E0, H0 = self.de
        s = 1 if n.rstrip('ab').endswith('L') else -1
        if n in ('arma', 'lasca', 'trofeu'):
            return lambda y: y
        if n[:2] == 'up':
            return lambda y: self.SH[s][1] + (y - S0[s][1]) * np.where(y < S0[s][1], BRACO, 1)
        if n[:2] == 'fo':
            return lambda y: self.EL[s][1] + (y - E0[s][1]) * np.where(y < E0[s][1], BRACO, 1)
        if n[:2] == 'ha' or n[0] == 'd' and n[1:2].isdigit():
            return lambda y: y + self.HA[s][1] - H0[s][1]
        if n[:3] == 'omb' or n in ('carneL', 'neck', 'head', 'elmo', 'coroa', 'gola'):
            return lambda y: y + 12.0
        if n == 'coracao':
            return lambda y: y + self.HEART[1] - HEART[1]
        return Y


def alto(v, own=None):
    a = Altas(own)
    for n, p in v.parts.items():
        y = (np.arange(p.m.shape[1]) + .5) * p.s + p.o[1]
        new = a.mapa(n)(y)
        i = np.round(np.interp(y, new, np.arange(len(y)), left=-1, right=-1)).astype(int)      # for each row now, the row it was
        for k in ('m', 'l'):
            q = getattr(p, k)
            w = q[:, np.maximum(i, 0)].copy()
            w[:, i < 0] = 0
            setattr(p, k, w)
    return v


TROFEU = P(0, 50, 0)


def trofeu(v):
    """The heart he takes off the anvil: metal that still remembers what it was."""
    c = TROFEU
    v.to('trofeu')
    v.ball(c + (0, 1.0, 0), (6.6, 6.2, 5.8), 'lava', -.2)
    v.ball(c + (-2.6, 4.0, 0), (4.0, 4.0, 4.0), 'lava', .3)
    v.ball(c + (2.8, 3.8, 0), (3.8, 3.8, 3.8), 'sangue', .4)
    v.tube([c + (0, 0, 0), c + (.8, -5.0, .6), c + (1.0, -9.0, .8)], 4.6, 1.2, 'lava', (0, -.6))
    v.tube([c + (-1.6, 6.0, 0), c + (-2.2, 10.0, -.6)], 1.7, 1.3, 'sangue', (.2, .8))
    v.tube([c + (2.6, 6.0, 0), c + (4.2, 9.4, .4)], 1.5, 1.1, 'lava', (.2, .8))
    grava(v, lambda x, y, z: abs(v.noise(x, y, z, 4.5) - .5) < .06, 'acod', ('lava', 'sangue'), 0)


def whole():
    v = pieces()
    del v.parts['trofeu']
    del v.parts['carneL']
    return v.whole()


if __name__ == '__main__':
    use()
    from atlante import show
    if len(sys.argv) > 5:
        sys.argv[5] = ','.join(str(float(q) / GRAO) for q in sys.argv[5].split(','))
    show(whole(), 'vareth', 5.4, (5, 62, 0), textures())
