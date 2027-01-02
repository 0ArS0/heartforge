"""HEARTFORGE, a Forja de Coracoes: the last of the three bodies of Vareth. He was never the master of the forge, he was the first thing it burned; now it wears him.
Made out of the first body (vareth.py): the same helm and crown, the same shoulder, the same red and gold cloth and the same cage of gold, grown into something that no longer needs them.
Space: px (16 = one block), front = +z, feet on y = 0, x = his left. A voxel is a pixel and a half: he is the largest of the three.
usage: python vareth3.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
import vareth as V1  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from covil_vol import ID, MATS, Vol, spline  # noqa: E402
from vareth import grava, lames, skin, volutas  # noqa: E402

GRAO, WIDE, HIGH = 1.5, 15, 10
MAIS = {'pele': '#38251d #4a3329 #5c4336 #6e5244 #826352 #967664', 'cabelo': '#131110 #1c1a18 #272421 #33302c #423e39 #544f49',
        'primor': '#7a3e08 #94500c #ab6414 #c07a1e #d09232 #e0ac54', 'fundo': '#3a0a03 #4e1004 #641706 #7c200a #962c0e #b03c14', 'escoria': '#0a0809 #100d0e #181315 #20191b #2a2123 #362b2c'}
CARNE = {'carned': '#0a0707 #0f0a09 #150e0d #1c1311 #241916 #2e201c', 'carne': '#17100e #201614 #2a1e1a #352721 #403029 #4d3b32', 'osso': '#1d1a15 #2b2720 #3b362c #4d473a #605a4a #777060'}
P = lambda *a: np.array(a, float)
unit = lambda q: np.asarray(q, float) / np.linalg.norm(q)


def use():
    V1.use()
    for m in MAIS:
        if m not in MATS:
            MATS.append(m)
        ID[m] = MATS.index(m)
    covil_vol.GLOW.update((ID['primor'], ID['fundo']))


def textures():
    from covil import smooth, tones
    old = dict(V1.RAMPS)
    V1.RAMPS.update({**MAIS, **CARNE})
    t = V1.textures()
    # flesh seen from far: long fibres, not stains
    for m in ('carne', 'carned'):
        i = MATS.index(m)
        w = 0.55 * np.tile(smooth(i * 5)[0], (16, 1)) + 0.45 * smooth(i * 7 + 3, 2)
        t[i] = tones(np.clip(w, 0, .999), V1.RAMPS[m].split())
    V1.RAMPS.clear()
    V1.RAMPS.update(old)
    return t


# ------------------------------------------------------------------------------------------------ the joints
PEL, CIN, PEI, PES, CAB = P(0, 88, -38), P(0, 106, -26), P(0, 124, -12), P(0, 166, 14), P(0, 166, 28)
HIP = {s: P(20 * s, 84, -37) for s in (1, -1)}
KNEE = {s: P(36 * s, 50, -10) for s in (1, -1)}
ANK = {s: P(33 * s, 14, -38) for s in (1, -1)}
# G the claw, D what was his sword arm, M the machine, F the thin one
ARM = {'G': (P(44, 152, 2), P(84, 110, -12), P(72, 32, 30)), 'D': (P(-44, 152, 2), P(-80, 112, -12), P(-66, 32, 26)),
       'M': (P(-30, 176, -20), P(-84, 196, -34), P(-100, 150, 12)), 'F': (P(28, 176, -22), P(66, 212, -32), P(94, 168, 14))}
HEAD_AT, HEAD_K = P(0, 172, 46), 2.7
JAW = {'C': P(0, 160, 34), 'L': P(13, 162, 34), 'R': P(-13, 162, 34)}
DOOR = {'L': P(33, 138, 10), 'R': P(-33, 138, 10)}
# the eight he stole: the first is his own, in the cage of gold; then where, and how big
HEARTS = [(P(0, 141, 20), 8.0), (P(-15, 153, 14), 5.0), (P(15, 155, 13), 5.2), (P(-16, 131, 15), 5.4), (P(15, 129, 16), 5.0), (P(54, 166, 10), 5.6), (P(0, 104, -5), 5.2), (P(16, 176, -34), 5.6)]
CHIM = [((-19, 168, -34), (-25, 194, -46), (-22, 222, -58), 8.5), ((3, 172, -44), (6, 200, -58), (3, 232, -66), 9.5), ((23, 166, -44), (34, 186, -60), (38, 206, -72), 7.5), ((-8, 158, -56), (-14, 172, -74), (-16, 190, -88), 6.5), ((14, 152, -58), (18, 166, -76), (24, 178, -90), 5.5)]
TOMADA = [P(-30, 158, -36), P(30, 154, -42), P(-24, 140, -46), P(24, 136, -48), P(-10, 174, -46), P(12, 170, -54), P(-14, 122, -44), P(14, 120, -44)]      # where the chains go in
MAO_H = P(7.5, 128, 36)                                                          # the hand he was born with


PEQUENO = {'cr': (2, 5), 'hum': (6, 6), 'primordial': (2, 3), 'mart': (6, 11), 'fornalha': (5, 9)}                       # what is not him stands by itself, on a small grid


class Tres(Layers):
    def to(self, name):
        if name not in self.parts:
            w, h, seed = self.size
            w, h = next((q for k, q in PEQUENO.items() if name.startswith(k)), (w, h))
            self.parts[name] = Vol(w, h, 1, scale=1 / GRAO, seed=seed)
        self.__dict__['now'] = self.parts[name]

    def whole(self):
        w, h, seed = self.size
        v = Vol(w, h, 1, scale=1 / GRAO, seed=seed)
        for p in self.parts.values():
            if p.m.shape == v.m.shape:
                on = p.m > 0
                v.m[on], v.l[on] = p.m[on], p.l[on]
        return v


class Lente:
    """What was drawn for the first body, drawn again k times as large, with its point a put on b."""
    def __init__(self, v, k, a, b, rename=None):
        self.__dict__.update(v=v, k=k, a=np.array(a, float), b=np.array(b, float), names=rename or {}, now=None, seen=[])

    def to(self, name):
        self.v.to(self.names.get(name, name))
        p = self.v.now
        if p not in self.seen:
            self.seen.append(p)
            p.__dict__['real'] = (p.s, p.o.copy())
            p.o, p.s = (p.o - self.b) / self.k + self.a, p.s / self.k
        self.__dict__['now'] = p

    def __getattr__(self, n):
        return getattr(self.__dict__['now'], n)

    def __enter__(self):
        return self

    def __exit__(self, *e):
        for p in self.seen:
            p.s, p.o = p.__dict__.pop('real')


def feixe(v, pts, r, n, mat='carned', alt='carne', turn=.6, fill=.72, ends=.62, lvl=(0, .6)):
    """Muscle: cords that run side by side round a core, and twist a little."""
    C, T = spline(pts, 1.0)
    D = np.gradient(C, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None]
    ref = P(0, 0, 1) if abs(D[:, 2]).mean() < .8 else P(0, 1, 0)
    A = np.cross(D, ref)
    A /= np.linalg.norm(A, axis=1)[:, None]
    B = np.cross(D, A)
    R = np.interp(T, np.linspace(0, 1, len(r)), r)
    idx = np.linspace(0, len(C) - 1, 9).astype(int)
    v.tube([C[i] for i in idx], r[0] * fill, r[-1] * fill, mat, (-1, -1), mid=max(R) * fill)
    for i in range(n):
        a = 2 * math.pi * i / n + .3
        q = [C[j] + (A[j] * math.cos(a + turn * T[j]) + B[j] * math.sin(a + turn * T[j])) * R[j] * .58 for j in idx]
        rr = np.mean(R) * (.50 + .07 * ((i * 7) % 3))
        v.tube(q, rr * ends, rr * ends, alt if i % 3 == 0 else mat, lvl, mid=rr * 1.25)


def chapa(v, c, r, cond, mat='aco', lip='relevo', th=.17, lvl=.2, lipw=1.9):
    """A plate that fits something round: a piece of shell where cond(x, y, z) > 0; its border is bright."""
    c, r = P(*c), P(*r)
    q = lambda x, y, z: np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)
    v.where(c - r - 3, c + r + 3, lambda x, y, z: (q(x, y, z) < 1) & (q(x, y, z) > 1 - th) & (cond(x, y, z) > 0), lambda x, y, z: np.where(cond(x, y, z) < lipw, ID[lip], ID[mat]), lvl)


def lasca(v, a, b, tip, th=4, mat='aco'):
    v.fin(a, b, tip, th, mat, (.1, 1.8))


# ------------------------------------------------------------------------------------------------ the pieces
def tronco(v):
    n = Vol(1, 1, 1, seed=9).noise
    v.to('hips')
    v.ball(PEL + (0, -1, 0), (25, 17, 20), 'carned', 0)
    for s in (1, -1):
        v.ball(HIP[s] + (1 * s, 4, 0), (15, 15, 16), 'carned', .2)
        # two lames of the skirt of steel he wore, one on each side, still edged in gold
        for i in range(2):
            y0 = 92 - 11 * i
            chapa(v, (0, 84, -38), (33 + 3 * i, 26, 29 + 2 * i), lambda x, y, z: np.minimum(np.minimum(y0 - y, y - y0 + 13 - 3 * (i == 0)), np.minimum((x * s - 13) * .9, 30 + z * 0 - abs(z + 40))), lip='ouro' if i else 'relevo', th=.12)
    v.to('belly')
    feixe(v, [PEL + (0, 2, 4), CIN, PEI + (0, 6, 2)], (19, 17, 25), 9, turn=.25, ends=.8)
    for i, y0 in enumerate((97, 108)):                                            # what is left of the plackart, sunk in
        chapa(v, CIN + (0, 0, -2), (30, 26, 29), lambda x, y, z: np.minimum(4.4 - abs(y - y0 - .32 * abs(x) * (i * .6 + .4)), (abs(x + 4) - 10.5) + 0 * z), th=.16, lip='ouro' if i else 'relevo')
    v.to('chest')
    c = P(0, 143, -6)
    v.ball(c, (41, 32, 35), 'carned', 0)
    v.ball((0, 160, -24), (34, 24, 26), 'carned', .1)                                 # the hump
    for s in (1, -1):
        for k, (a, b, d, r) in enumerate((((8, 172, 4), (26, 170, 4), (44, 158, 2), 11), ((18, 128, -28), (32, 142, -24), (42, 152, -6), 11), ((12, 118, 4), (34, 128, 8), (44, 146, 6), 8.5))):
            v.tube([P(a[0] * s, *a[1:]), P(b[0] * s, *b[1:]), P(d[0] * s, *d[1:])], r, r * .9, 'carne' if k == 2 else 'carned', (0, .8))
    # the furnace: a mouth in his chest, walls of iron, and at the bottom what never stopped boiling
    oval = lambda x, y: (x / 30) ** 2 + ((y - 140) / 26) ** 2
    v.cut((-34, 110, 0), (34, 170, 50), lambda x, y, z: (oval(x, y) < 1) & (z > 3 + 7 * oval(x, y)))
    v.where((-36, 108, -10), (36, 172, 30), lambda x, y, z: (oval(x, y) < 1.18) & (z > -2) & (z < 4 + 7 * oval(x, y)), 'ferro', -2)
    v.where((-30, 112, 0), (30, 130, 30), lambda x, y, z: (oval(x, y) < .95) & (y < 121 + 1.6 * np.sin(x * .33)) & (z > 2) & (z < 18 - .012 * x * x), 'sangue', .5)
    v.where((-30, 112, 0), (30, 130, 30), lambda x, y, z: (oval(x, y) < .95) & (y < 121 + 1.6 * np.sin(x * .33)) & (y > 117.6) & (z > 2) & (z < 18 - .012 * x * x) & (abs(np.sin(x * .21 + 1.1 * np.sin(z * .4))) > .55), 'lava', .8)
    v.where((-40, 104, -4), (40, 176, 40), lambda x, y, z: (oval(x, y) > 1.0) & (oval(x, y) < 1.24) & (((x - c[0]) / 41) ** 2 + ((y - c[1]) / 32) ** 2 + ((z - c[2]) / 35) ** 2 < 1.14) & (z > 4), 'acod', lambda x, y, z: 1.2 - 2.4 * (abs(np.sin(np.arctan2(x, y - 140) * 9)) < .25))      # a rim of iron, riveted
    # his breastplate did not fall off: it was split, and grew apart with him
    jag = lambda x, y, z: 5 * (n(x, y, z, 9) - .5)
    for s in (1, -1):
        chapa(v, c + (0, 0, 1), (45.5, 36, 38.5), lambda x, y, z: np.minimum(np.minimum((oval(x, y) - 1.28) * 26, (y - 146 - .35 * (x * s - 20)) + jag(x, y, z)), np.minimum(x * s - 10, z + 14)), lip='ouro', th=.10, lvl=.4)
        chapa(v, c + (0, 0, 0), (45, 35, 38), lambda x, y, z: np.minimum(np.minimum(x * s - 27, 129 - y + jag(x, y, z) + .2 * z), np.minimum(y - 113, z + 20)), th=.10)
    grava(v, lambda x, y, z: volutas(x + 20 * (x < 0), y, 17, 5.6, .8) & (z > 2) & (y > 148), 'relevo', ('aco',), .2)
    # what he wore round the throat is now a collar round all of it
    v.where((-30, 158, -12), (30, 184, 34), lambda x, y, z: (lambda R, h: (abs(R - 23 - .30 * h) < 2.3) & (h > 0) & (h < 11 - 5 * (z > 14) + 2.0 * np.sin(np.arctan2(x, z - 8) * 7)))(np.hypot(x, (z - 8) / .9), y - 165 - .35 * (8 - z)), 'aco', lambda x, y, z: .6)
    grava(v, lambda x, y, z: (y - 165 - .35 * (8 - z) > 8.2 - 5 * (z > 14) + 2.0 * np.sin(np.arctan2(x, z - 8) * 7)) & (np.hypot(x, (z - 8) / .9) > 20) & (y > 164), 'ouro', ('aco',), .6)
    # spine: a vertebra of bone, a vertebra of steel
    S, T = spline([(0, 92, -58), (0, 112, -48), (0, 134, -45), (0, 156, -50), (0, 174, -40), (0, 184, -18), (0, 184, 2)], 1.0)
    L = np.linspace(0, len(S) - 1, 15).astype(int)
    D = np.gradient(S, axis=0)
    for k, j in enumerate(L):
        p, d = S[j], unit(D[j])
        o = unit(np.cross(d, (1, 0, 0)))                                             # away from his back
        o = o if o @ (p - P(0, 140, -10)) > 0 else -o
        v.to('hips' if p[1] < 98 and k < 2 else 'belly' if k < 3 else 'chest')
        bone = k % 2 == 0
        v.ball(p, (7.5, 5.2, 6.0), 'osso' if bone else 'acod', .2)
        for s in (1, -1):
            v.fin(p + d * 3 + (4 * s, 0, 0), p - d * 3 + (4 * s, 0, 0), p + P(15 * s, 0, 0) + o * 3 - d * 3, 4, 'osso' if bone else 'aco', (0, 1.4))
        v.fin(p + d * 4, p - d * 4, p + o * ((15 if bone else 10) + 3 * (k in (7, 8, 9))) - d * 6, 4.2, 'osso' if bone else 'relevo', (0, 1.4))
    v.to('chest')
    for q in TOMADA:                                                              # where the chains went in
        o = unit(q - P(0, 142, -8))
        v.tube([q - o * 5, q + o * 3], 5.2, 5.2, 'acod', (.4, .8))
        v.tube([q + o * 1.5, q + o * 3.6], 5.8, 5.8, 'relevo', (0, .2))
        v.tube([q + o * 1, q + o * 5], 3.4, 3.4, 'ferro', (-2, -2))
    for a, b, d, r in CHIM:                                                       # chimneys: they grew, somebody hooped them
        a, b, d = P(*a), P(*b), P(*d)
        v.tube([a, b, d], r * 1.25, r * .86, 'escoria', (-.4, .8), rings=6, depth=1.6)
        for t in (.34, .66):
            m = a * (1 - t) ** 2 + 2 * b * t * (1 - t) + d * t * t
            e = unit((b - a) * (1 - t) + (d - b) * t)
            v.tube([m - e * 1.6, m + e * 1.6], r * 1.16, r * 1.14, 'acod', (1.4, 1.4))
        e = unit(d - b)
        v.tube([d - e * 5, d + e * 1.5], r * .95, r * 1.28, 'aco', (.2, 1.6))
        v.cut(d - 2 * r, d + 2 * r, lambda x, y, z: (lambda w, R: (w > -7) & (R < r * .78))((x - d[0]) * e[0] + (y - d[1]) * e[1] + (z - d[2]) * e[2], np.sqrt(np.maximum(0, (x - d[0]) ** 2 + (y - d[1]) ** 2 + (z - d[2]) ** 2 - ((x - d[0]) * e[0] + (y - d[1]) * e[1] + (z - d[2]) * e[2]) ** 2))))
        v.where(d - 2 * r, d + 2 * r, lambda x, y, z: (lambda w, R: (w > -9) & (w < -6.2) & (R < r * .80))((x - d[0]) * e[0] + (y - d[1]) * e[1] + (z - d[2]) * e[2], np.sqrt(np.maximum(0, (x - d[0]) ** 2 + (y - d[1]) ** 2 + (z - d[2]) ** 2 - ((x - d[0]) * e[0] + (y - d[1]) * e[1] + (z - d[2]) * e[2]) ** 2))), 'sangue', .6)


def costelas(v):
    """The grate: five ribs a side, bone behind and steel in front, their points crossed like fingers."""
    for s, k in ((1, 'L'), (-1, 'R')):
        v.to('porta' + k)
        for i in range(5):
            y = 161 - 10.4 * i
            w = (1, 1.08, 1.08, 1.0, .84)[i]
            a, b, d, e = P(35 * s * w, y + 3, 6), P(31 * s * w, y + 1, 26), P(16 * s * w, y - 2, 36.5), P((-3.5 if (i + (s > 0)) % 2 else 2.2) * s, y - 5.5, 38.5)
            v.tube([a, b, d, e], 3.5, 1.5, lambda t, x, yy, z: np.where(t < .52, ID['osso'], ID['aco']), (0, 1.2), mid=3.3)
            v.tube([b + (1 * s, 0, 1), d + (0, 0, 1.6)], 1.2, 1.2, 'relevo', (.6, .9))
        v.tube([(35 * s, 168, 7), (37.5 * s, 140, 9), (31 * s, 112, 7)], 3.6, 3.6, 'acod', (.5, .5))           # the hinge
        for y in (160, 140, 120):
            v.ball((37.5 * s - 1.5 * s * (abs(y - 140) > 10), y, 9), (4.6, 2.2, 4.6), 'relevo', 0)


def coracoes(v):
    for i, (c, r) in enumerate(HEARTS):
        for st, g in (('', 1.0),):                                         # shut, and full
            v.to('c%d%s' % (i, st))
            q = r * g
            v.ball(c + (0, -.1 * q, 0), (q * .86, q, q * .76), 'sangue', 0)
            v.ball(c + (.40 * q, .55 * q, .1 * q), (q * .55, q * .55, q * .5), 'sangue', .4)
            v.ball(c + (-.36 * q, .62 * q, .1 * q), (q * .50, q * .48, q * .46), 'sangue', .2)
            v.where(c - 2 * r, c + 2 * r, lambda x, y, z: (v.m[v._box(c - 2 * r, c + 2 * r)[0]] > 0) & (abs(x - c[0] - .25 * (y - c[1])) < .9) & (z > c[2]), 'lava', 1)
            if True:
                v.to('chest' if i != 6 else 'belly')
                for dx, dy in ((.3, 1), (-.35, 1)):
                    v.tube([c + P(dx * r, .9 * r, -.2 * r), c + P(dx * 1.6 * r, 1.7 * r, -.9 * r), c + P(dx * 2.0 * r, 2.0 * r, -2.2 * r)], r * .26, r * .22, 'carne', (.6, .2))
    with Lente(v, 1.75, V1.HEART, HEARTS[0][0] + (0, 0, 2), {'chest': 'chest'}) as u:      # the ring he put the first one in
        u.to('chest')
        C = V1.HEART
        rr = lambda x, y: np.hypot(x - C[0], (y - C[1]) * .94)
        u.where((-9, 48, 0), (9, 66, 9), lambda x, y, z: (abs(rr(x, y) - 6.4) < 1.0) & (abs(z - 3.2) < 1.6), 'ouro', lambda x, y, z: .6 - 1.8 * (abs(np.sin(np.arctan2(x, y - C[1]) * 6)) < .22))
    v.to('chest')
    for a, b in (((0, 152.6, 21), (0, 168, 12)), ((-11.4, 141, 21), (-29, 140, 10)), ((11.4, 141, 21), (29, 142, 10)), ((0, 129, 21), (0, 118, 12))):
        v.tube([a, b], 1.5, 1.8, 'ourod', (.6, 0))
    for i, (c, r) in enumerate(HEARTS[1:5], 1):
        v.tube([c + P(0, 0, -r * .7), c + P(0, 0, -16)], 2.4, 2.8, 'ferro', (0, 0))
    v.to('chest')                                                                 # the two that did not fit inside
    for i in (5, 7):
        c, r = HEARTS[i]
        o = unit(c - P(0, 146, -10))
        for a in range(5):
            t = a * 2 * math.pi / 5
            e = np.cross(o, (0, 0, 1))
            e = unit(e)
            f = np.cross(o, e)
            d = e * math.cos(t) + f * math.sin(t)
            v.tube([c + d * r * 1.25 - o * r * .9, c + d * r * 1.45 + o * r * .1, c + d * r * .75 + o * r * 1.15], 1.7, .8, 'osso' if a % 2 else 'aco', (0, 1.4))


def mao_humana(v):
    """The hand he was born with. It holds the bars from inside, as it did the first night."""
    v.to('maoh')
    c = MAO_H
    v.tube([c + (4, -12, -14), c + (2.4, -6, -6), c + (.4, -1.6, -1.6)], 2.7, 2.2, 'pele', (-.8, .2))
    v.tube([c + (4.6, -13.4, -15.6), c + (3.2, -8.2, -8.6)], 3.5, 3.2, 'pano', (0, .4))                    # a sleeve, of the same red
    v.ball(c, (2.7, 3.0, 1.9), 'pele', .4)
    for i, x in enumerate((-2.4, -.8, .8, 2.3)):
        v.tube([c + P(x, 2.0, 0), c + P(x * 1.15, 4.6 - .3 * abs(i - 1.5), 1.2), c + P(x * 1.15, 4.4, 3.4), c + P(x * 1.1, 2.4, 4.0)], .95, .85, 'pele', (.8, 1.2))
    v.tube([c + (-2.4, -.6, .4), c + (-4.4, 1.0, 1.8), c + (-4.2, 3.0, 2.8)], 1.0, .85, 'pele', (.8, 1.2))


def cabeca(v):
    with Lente(v, HEAD_K, (0, 75, .6), HEAD_AT) as u:
        V1.cabeca(u)
        u.to('head')
        # the visor ends where the mouth begins
        u.cut((-12, 60, -12), (12, 73.2, 14), lambda x, y, z: y < 72.6 + .10 * abs(x) - .05 * z)
        u.where((-5, 71, -5), (5, 74.5, 6), lambda x, y, z: (abs(x) < 4.2) & (y < 73.6) & (y > 71.4) & (z < 5) & (z > -4.5), 'ferro', -2)
    v.parts.pop('neck', None)
    v.to('head')
    h = HEAD_AT
    # bone has grown over the steel from below, and holds it: cheeks, a cleft nose, upper teeth like a portcullis
    for s in (1, -1):
        v.tube([h + (13.0 * s, -3, -6), h + (14.5 * s, -4.5, 3), h + (11.0 * s, -6.0, 12), h + (4.0 * s, -6.5, 19)], 3.6, 2.4, 'osso', (-.4, 1.0))
        v.tube([h + (13.4 * s, 2, -10), h + (19 * s, 6, -20), h + (24 * s, 16, -30), h + (23 * s, 27, -36)], 4.6, .9, 'osso', (-.6, 1.4), rings=6, depth=1.5)            # two horns behind the crown
        for i in range(4):
            x = (3.0, 7.4, 11.0, 13.4)[i]
            z = (19.5, 16.0, 10.0, 3.0)[i]
            L = (9.5, 15.0, 9.5, 8.0)[i]
            v.fin(h + (x * s - 2.0, -7.5, z), h + (x * s + 2.0, -7.5, z - .8), h + (x * s * .98, -7.5 - L, z + 1.2), 3.6, 'osso', (.2, 1.8))
    v.ball(h + (0, -6, 2), (11.5, 3.4, 13), 'carned', -1)
    v.to('neck')
    feixe(v, [PES + (0, -2, -6), (0, 168, 24), h + (0, -5, -10)], (17, 15, 12), 8, turn=.2, ends=.85)
    for s in (1, -1):
        v.tube([(13 * s, 170, 6), (14 * s, 170, 22), h + (11 * s, -2, -10)], 2.2, 2.0, 'acod', (.6, 1.0), rings=7, depth=1.6)
    # the jaw, in three: one that falls, two that open like shears
    v.to('mC')
    a = JAW['C']
    v.tube([a + (0, 0, 2), a + (0, -4, 18), a + (0, -4, 34)], 7.2, 4.6, 'osso', (-.6, .6), flat=(1.15, .72, 1))
    v.tube([a + (0, -3.4, 0), a + (0, -8.2, 18), a + (0, -7.8, 32)], 5.0, 3.0, 'aco', (.2, 1.2), flat=(1.3, .7, 1))
    v.fin(a + (-4, -8, 28), a + (4, -8, 28), a + (0, -19, 38), 4, 'relevo', (.2, 1.4))
    v.where(a + (-7, -3, 2), a + (7, 2, 30), lambda x, y, z: (abs(x) < 4.4) & (y > a[1] - 1.0 - .11 * (z - a[2])) & (y < a[1] + 1.4 - .11 * (z - a[2])), 'sangue', -.6)            # a tongue of slag
    for i in range(4):
        for s in (1, -1):
            z = 11 + 7.4 * i
            v.fin(a + (5.6 * s - 1.8, -1 - .08 * z, z - 1.8), a + (5.6 * s + 1.2, -1 - .08 * z, z + 1.8), a + (5.2 * s, 7.4 + (3.4 if i == 3 else 0) - .08 * z, z + 1.6), 3.2, 'osso', (.2, 1.8))
    for s, k in ((1, 'L'), (-1, 'R')):
        v.to('m' + k)
        a = JAW[k]
        q = [a + P(3 * s, 0, -2), a + P(7.5 * s, -8, 10), a + P(4.5 * s, -13, 24), a + P(-3.0 * s, -14.5, 35)]
        v.tube(q, 6.6, 2.6, 'osso', (-.6, .8), flat=(.8, 1.1, 1))
        v.tube([p + P(2.8 * s, -1.0, 0) for p in q[:3]], 5.2, 3.2, 'aco', (.3, 1.0), flat=(.8, 1.15, 1), rings=3, depth=1.7)
        v.tube([p + P(4.9 * s, .6, .6) for p in q[:3]], 1.5, 1.2, 'ouro', (.4, 1.0))                            # the gold of his visor, drawn out along it
        for i in range(5):
            t = .22 + .17 * i
            C, T = spline(q, 1.0)
            p = C[int(t * (len(C) - 1))]
            v.fin(p + (-1.6 * s, 3, -2.2), p + (-1.6 * s, 3, 2.2), p + P(-5.5 * s, 10.5 - 3 * (i % 2), 1.0), 3.4, 'osso', (.2, 1.8))
        v.fin(a + P(8.5 * s, -12, 8), a + P(8.5 * s, -8, 14), a + P(20 * s, -19, 6), 4, 'osso', (0, 1.6))


def perna(v, s):
    k = 'L' if s > 0 else 'R'
    H, K, A = HIP[s], KNEE[s], ANK[s]
    v.to('th' + k)
    feixe(v, [H, (H + K) / 2 + (3 * s, 4, 3), K], (17, 18, 11), 7, turn=.5)
    d = unit(K - H)
    # the cuisse: one big plate outside, one broken short above it
    u = unit(P(1.0 * s, .25, .55))
    w = lambda x, y, z: ((x - H[0]) * d[0] + (y - H[1]) * d[1] + (z - H[2]) * d[2])
    for lo, hi, R, lip in ((5, 20, 25.5, 'relevo'), (18, 41, 23.0, 'ouro')):
        m = H + d * (lo + hi) / 2
        chapa(v, m, (R, 22, R), lambda x, y, z: np.minimum(np.minimum(w(x, y, z) - lo, hi - w(x, y, z)), ((x - m[0]) * u[0] + (y - m[1]) * u[1] + (z - m[2]) * u[2]) - 5.5), lip=lip, th=.16)
    v.to('sh' + k)
    feixe(v, [K, (K + A) / 2 + (0, 3, -6), A], (11, 12, 7.5), 6, turn=.4)
    e = unit(A - K)
    for q, r in (((0, 0, 5), (12.5, 14.5, 12)),):                                     # the knee he had: a shield with a ridge, gold round it
        c = K + P(*q)
        v.where(c - 17, c + 17, lambda x, y, z: (lambda g: (g <= 1) & (z > c[2] + 1))(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2), 'aco', lambda x, y, z: .4 + 2.0 * (abs(x - c[0]) < 1.2))
        grava(v, lambda x, y, z: (z > c[2]) & (abs(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 - .80) < .14), 'ouro', ('aco',), .6)
        lasca(v, c + (-8, 9, 6), c + (8, 9, 6), c + (1 * s, 20, 7), 5)
    f = unit(np.cross(e, (1, 0, 0)))
    f = f if f[2] > 0 else -f
    lames(v, K + e * 13 + f * 1.5, A - e * 2 + f * 1.5, 11.0, 8.0, 2, 2.6, thick=3.0)
    v.to('ft' + k)
    v.ball(A, (9.5, 9.5, 10), 'carned', 0)
    v.tube([A + (0, -2, -4), A + (0, -6, 8), A + (1 * s, -8, 18)], 9.5, 7.0, 'aco', (.2, 1.4), rings=3, depth=1.6, flat=(1.2, .82, 1))
    for i, x in enumerate((-8.5, 0, 8.5)):
        b = A + P(x, -8, 15)
        v.tube([b, b + P(x * .25, 0, 9), b + P(x * .4, -3.0, 16)], 4.6, 3.4, 'acod', (.4, .8), flat=(1, .9, 1))
        v.tube([b + P(x * .35, 1.6, 12), b + P(x * .55, 0, 21), b + P(x * .62, -5.6, 30)], 3.4, .8, 'osso', (0, 1.6))
    v.tube([A + (0, -4, -8), A + (0, -6, -16), A + (0, -12.6, -23)], 4.2, .9, 'osso', (0, 1.5))


def dedo(v, name, a, b, c, r, mat, nail, blade=False):
    """A finger of two bones; the last one is a talon."""
    v.to(name + 'a')
    v.ball(a, r * 1.12, 'acod', .2)
    v.tube([a, (a + b) / 2, b], r, r * .86, mat, (.2, 1.0))
    v.to(name + 'b')
    v.ball(b, r * 1.02, 'relevo' if mat != 'osso' else 'acod', .2)
    m = (b + c) / 2 + P(0, .18 * np.linalg.norm(c - b), 0) * (b[1] > c[1])
    v.tube([b, m, c], r * .95, .8, nail, (0, 1.8), flat=(.72 if blade else 1, 1, 1))


def dedos(k):
    """G and D stand on them: palm to the floor, the knuckles up. -> name, base, joint, point, thickness"""
    W = ARM[k][2]
    if k == 'G':
        L = [((-13, -14, 15), (-20, -11, 31), (-25, -30.5, 47), 6.2), ((-3, -12, 19), (-4, -7, 38), (-5, -30.5, 57), 6.8), ((9, -13, 17), (15, -9, 34), (20, -30.5, 52), 6.4), ((15, -14, 5), (26, -13, 12), (35, -30.5, 24), 5.6)]
    elif k == 'D':
        L = [((11, -14, 13), (14, -11, 25), (16, -28, 36), 5.6), ((1, -13, 16), (1, -8, 30), (1, -28, 42), 6.2), ((-9, -14, 14), (-12, -10, 27), (-14, -28, 38), 5.8), ((14, -14, 2), (23, -14, 9), (27, -28, 19), 5.2)]
    else:
        L = [((-5, -7, 4), (-9, -17, 15), (-11, -40, 20), 3.2), ((3, -7, 5), (4, -17, 18), (5, -43, 24), 3.4), ((6, -6, -3), (15, -15, 0), (20, -36, 4), 3.0)]
    return [('%s%d' % (k.lower(), i), W + P(*a), W + P(*b), W + P(*c), r) for i, (a, b, c, r) in enumerate(L)]


def garra(v):
    S, E, W = ARM['G']
    v.to('upG')
    v.ball(S + (2, 2, 0), (21, 19, 20), 'carned', .1)
    feixe(v, [S, (S + E) / 2 + (4, 4, 0), E], (20, 19, 14), 8, turn=.7)
    for a, b, c in (((-8, 15, 9), (4, 17, 10), (6, 34, 16)), ((8, 14, -4), (15, 8, 4), (26, 27, 0)), ((-2, 16, -11), (9, 14, -12), (9, 31, -20))):      # the beast of his shoulder burst here: what is left are its splinters
        lasca(v, S + P(*a), S + P(*b), S + P(*c), 5)
    dd = unit(E - S)
    sd = unit(P(1, .35, .25))
    for lo, hi, R, lip in ((-6, 15, 27, 'ouro'), (12, 30, 25.5, 'relevo'), (27, 44, 23.5, 'ouro')):        # three plates of what covered him, pushed apart by what grew
        m = S + dd * (lo + hi) / 2 + sd * 1.5
        chapa(v, m, (R, R, R), lambda x, y, z: np.minimum(np.minimum((x - S[0]) * dd[0] + (y - S[1]) * dd[1] + (z - S[2]) * dd[2] - lo, hi - ((x - S[0]) * dd[0] + (y - S[1]) * dd[1] + (z - S[2]) * dd[2])), ((x - m[0]) * sd[0] + (y - m[1]) * sd[1] + (z - m[2]) * sd[2]) - 6), lip=lip, th=.15)
    v.to('foG')
    v.ball(E, 14.5, 'carned', .2)
    feixe(v, [E, E * .66 + W * .34 + (4, 4, 2), W], (15, 21, 13), 9, turn=.8)
    v.tube([E + (4, 6, -6), E + (12, 14, -22), E + (12, 30, -36)], 8, 1.4, 'osso', (-.4, 1.5), rings=6, depth=1.5)          # the elbow came through
    d = unit(W - E)
    o = unit(P(1, .1, -.25) - d * (d @ P(1, .1, -.25)))
    ff = unit(P(.35, .1, 1) - d * (d @ P(.35, .1, 1)))
    for lo, hi, R in ((.16, .44, 25.5), (.42, .70, 23.5)):                                # and two down the front of the forearm
        LL, m = np.linalg.norm(W - E), E + (W - E) * (lo + hi) / 2 + (4, 4, 2)
        tt = lambda x, y, z: ((x - E[0]) * d[0] + (y - E[1]) * d[1] + (z - E[2]) * d[2]) / LL
        chapa(v, m, (R, R + 6, R), lambda x, y, z: np.minimum(np.minimum(tt(x, y, z) - lo, hi - tt(x, y, z)) * LL, ((x - m[0]) * ff[0] + (y - m[1]) * ff[1] + (z - m[2]) * ff[2]) - 7), lip='relevo' if lo < .3 else 'ouro', th=.14)
    for i, t in enumerate((.20, .38, .56, .74)):                                     # blades down the forearm: the lames he wore, each one turned out
        b = E + (W - E) * t + o * (16 - 3 * abs(t - .4))
        v.fin(b - d * 7, b + d * 7, b + o * (17 - 2.6 * i) - d * 11, 4.5, 'aco', (.1, 1.9))
    lames(v, W - d * 17, W - d * 2, 15, 12.5, 2, 2.6, thick=3.2)
    grava(v, lambda x, y, z: abs((x - W[0]) * d[0] + (y - W[1]) * d[1] + (z - W[2]) * d[2] + 4.4) < 1.3, 'ouro', ('relevo', 'aco'), .3)
    v.to('haG')
    v.ball(W, (12.5, 11, 12.5), 'carned', 0)
    v.tube([W + (0, -2, 0), W + (1, -10, 10), W + (0, -14, 19)], 13, 12, 'carned', (0, .6), flat=(1.25, .82, 1))
    for i, x in enumerate((-12, -3, 7, 14)):
        v.tube([W + (x * .5, 7, 0), W + (x * .85, -.5, 12), W + (x, -8, 20 - 7 * (i == 3))], 3.6, 3.2, 'aco' if i % 2 else 'acod', (.6, 1.4))
    for q in dedos('G'):
        dedo(v, *q, 'acod', 'lamina')


def braco(v):
    """The sword arm: still armoured, it remembers how."""
    S, E, W = ARM['D']
    v.to('upD')
    v.ball(S, (18, 17, 18), 'acod', -.2)
    feixe(v, [S, E], (16, 13), 7, turn=.5)
    d = unit(E - S)
    lames(v, S + d * 20, E - d * 6, 15.5, 13.5, 2, 3.0, thick=3.2)
    with Lente(v, 2.35, V1.SH[-1] + (-2.0, 1.4, 0), S + (-1, 4, 0), {'ombR': 'ombD'}) as u:
        V1.ombros(type('So', (), {'to': lambda q, n: u.to(n) if n == 'ombR' else u.to('lixo'), '__getattr__': lambda q, n: getattr(u, n)})())
    v.parts.pop('lixo', None)
    # broken: the last lames are gone on one side, and something grew through
    v.to('ombD')
    v.cut((-100, 96, -40), (-20, 210, 40), lambda x, y, z: (y < 139 + .55 * (z + 2) + 3 * np.sin(z * .5)) | (((x + 62) ** 2 + (y - 166) ** 2 + (z - 9) ** 2) < 42))
    v.to('upD')
    v.tube([S + (-12, 12, 4), S + (-20, 22, 8), S + (-22, 36, 9)], 5, 1.1, 'osso', (-.4, 1.6), rings=4, depth=1.4)
    v.to('foD')
    v.ball(E, 13, 'acod', .4)
    o = unit(P(-1, .15, -.5))
    lasca(v, E + (-4, 9, -4), E + (-4, -9, -4), E + o * 31 + (0, 6, 0), 6)
    v.ball(E + (-11, 0, 0), (4, 6, 6), 'ouro', .6)
    e = unit(W - E)
    feixe(v, [E, W], (13, 11), 6, turn=.3)
    v.tube([E + e * 10, E + e * 34, W - e * 12], 15.2, 12.0, 'aco', (0, .6), mid=14.6)
    lames(v, W - e * 16, W + e * 1, 12.2, 14, 2, 3.0, thick=3.4)
    t = lambda x, y, z: (x - E[0]) * e[0] + (y - E[1]) * e[1] + (z - E[2]) * e[2]
    LL = np.linalg.norm(W - E)
    grava(v, lambda x, y, z: (abs(t(x, y, z) - 12) < 1.3) | (abs(t(x, y, z) - LL + 17) < 1.3), 'ouro', ('aco',), .6)
    grava(v, lambda x, y, z: (t(x, y, z) > 16) & (t(x, y, z) < LL - 20) & volutas(z + .3 * x, y, 15, 5.2, .85), 'relevo', ('aco',), .2)
    v.to('haD')
    v.ball(W, (11.5, 10.5, 11.5), 'acod', .2)
    v.tube([W + (0, -2, 0), W + (1, -9, 8), W + (1, -14, 16)], 12, 11.5, 'aco', (.2, 1.2), rings=4, depth=1.6, flat=(1.18, .82, 1))
    for q in dedos('D'):
        dedo(v, *q, 'aco', 'relevo')


def maquina(v):
    """The forge lent him an arm of its own: girders, a piston, a wheel with teeth, and a press for a hand."""
    S, E, W = ARM['M']

    def viga(a, b, w, h, mat='acod'):
        d = unit(b - a)
        x1 = unit(np.cross(d, (0, 0, 1)))
        y1 = np.cross(d, x1)
        L = np.linalg.norm(b - a)

        def f(x, y, z):
            q = (x - a[0], y - a[1], z - a[2])
            return tuple(sum(q[i] * e[i] for i in range(3)) for e in (d, x1, y1))
        v.where(np.minimum(a, b) - w - h, np.maximum(a, b) + w + h, lambda x, y, z: (lambda t, p, q: (t > 0) & (t < L) & (abs(p) < w) & (abs(q) < h) & ~((abs(p) < w - 3.0) & (abs(q) > h - 2.2)))(*f(x, y, z)), mat, lambda x, y, z: (lambda t, p, q: .4 + 1.0 * (abs(p) > w - 1.6) - 2.0 * ((t % 13) < 1.5))(*f(x, y, z)))
    v.to('upM')
    v.ball(S, (13, 13, 13), 'acod', 0)
    viga(S, E, 7.5, 6)
    v.tube([S + (2, 11, 6), E + (0, 11, 4)], 3.2, 3.2, 'relevo', (0, .4))                     # the piston and its sleeve
    v.tube([S + (2, 11, 6), (S + E) / 2 + (1, 11, 5)], 5.2, 5.2, 'escoria', (.8, .8), rings=3)
    v.to('foM')
    ax = unit(P(.35, 0, 1))                                                       # the wheel at his elbow
    def roda(c, R, th, teeth, m1, m2):
        v.where(c - R - 6, c + R + 6, lambda x, y, z: (lambda w, r, a: (abs(w) < th) & (r < R + 3.4 * (np.sin(a * teeth) > -.1)) & ~((r > R * .42) & (r < R * .74) & (np.sin(a * 5) > -.35)))((x - c[0]) * ax[0] + (z - c[2]) * ax[2], np.hypot((x - c[0]) * ax[2] - (z - c[2]) * ax[0], y - c[1]), np.arctan2(y - c[1], (x - c[0]) * ax[2] - (z - c[2]) * ax[0])), lambda x, y, z: np.where(np.hypot((x - c[0]) * ax[2] - (z - c[2]) * ax[0], y - c[1]) < R * .42, ID[m2], ID[m1]), lambda x, y, z: .5 * (np.hypot((x - c[0]) * ax[2] - (z - c[2]) * ax[0], y - c[1]) > R))
    roda(E + (0, 0, 9), 15, 3.2, 11, 'acod', 'ouro')
    v.ball(E, 9.5, 'acod', .4)
    viga(E, W, 7, 6)
    d = unit(W - E)
    v.tube([E + (-9, 2, 4), W - d * 9 + (-9, 0, 2)], 2.6, 2.6, 'relevo', (.2, .4))
    v.tube([E * .55 + W * .45 + (-9, 1, 3), W - d * 9 + (-9, 0, 2)], 4.4, 4.4, 'escoria', (.8, .8), rings=3)
    v.to('haM')
    v.tube([W - d * 4, W + d * 9], 12, 13.5, 'acod', (.2, 1.0), rings=3, depth=1.8)
    v.tube([W + d * 7.4, W + d * 10], 14.4, 14.4, 'aco', (1.2, 1.2))
    v.tube([W + d * 9, W + d * 11.5], 8.2, 7.4, 'sangue', (.4, .4))
    for j, (s, n) in enumerate(((1, 'mp0'), (-1, 'mp1'))):                         # the jaws of the press
        v.to(n)
        b = W + d * 8 + P(11 * s, 0, 0)
        v.ball(b, (5.5, 5.5, 8), 'relevo', 0)
        v.tube([b, b + d * 14 + P(8 * s, 0, 0), b + d * 30 + P(2 * s, 0, 0), b + d * 40 + P(-5.5 * s, 0, 0)], 7.6, 4.6, 'aco', (.2, 1.4), flat=(.85, 1, 1.35), rings=4, depth=1.6)
        for q in range(3):
            p = b + d * (18 + 8 * q) + P((4.4 - 2.6 * q) * s, 0, 0)
            v.fin(p - d * 3.4, p + d * 3.4, p + P(-8.0 * s, 0, 0), 11, 'relevo', (0, 1.2))


def fino(v):
    """The fourth is almost nothing: bone, a cord, and three knives."""
    S, E, W = ARM['F']
    v.to('upF')
    v.ball(S, (10, 10, 10), 'carned', .2)
    v.tube([S, (S + E) / 2 + (2, 4, 0), E], 6.2, 4.4, 'osso', (-.2, .6), mid=4.4)
    v.tube([S + (4, -5, 2), (S + E) / 2 + (4, -5, 1), E + (0, -4, 0)], 4.6, 2.2, 'carne', (.2, .6))
    v.to('foF')
    v.ball(E, 6.2, 'acod', .6)
    lasca(v, E + (-3, 4, 0), E + (4, 1, 0), E + (4, 22, -12), 4, 'osso')
    m = (E + W) / 2
    v.tube([E, m + (1, 2, -2), W], 4.6, 3.8, 'osso', (0, .6), mid=3.6)
    v.tube([E + (2, -2, 4), m + (5, 2, 3), W + (2, 0, 1)], 2.6, 1.7, 'carne', (.2, .6))
    d = unit(W - E)
    v.tube([W - d * 11, W - d * 3], 5.6, 6.6, 'aco', (.2, 1.4))
    v.tube([W - d * 4.6, W - d * 2.6], 7.2, 7.2, 'ouro', (.6, .6))
    v.to('haF')
    v.ball(W + (1, -3, 1), (6.6, 6.6, 6.0), 'acod', .2)
    for q in dedos('F'):
        dedo(v, *q, 'osso', 'lamina')


def panos(v):
    """The royal red: one panel in front, and what the shoulders did not let go of."""
    with Lente(v, 2.1, (0, 44, 9.6), (0, 95, -11)) as u:
        u.to('tabF')
        u.sheet([(-4.6, 44, 9.2), (0, 44, 9.9), (4.6, 44, 9.2)], [(-5.6, 9, 12.8), (0, 6, 14.2), (5.6, 9, 12.8)], 1.3, 'pano', .6, over=True)
        grava(u, lambda x, y, z: abs(abs(x) - (4.0 + (44 - y) * .028)) < .5, 'fio', ('pano',), .6)
        grava(u, lambda x, y, z: (abs(x) < 3.5) & volutas(x + 4.0, y, 8.0, 2.66, .42) & (y > 13), 'fio', ('pano',), -.3)
    for s, k in ((1, 'L'), (-1, 'R')):
        v.to('capa' + k)
        top = [(8 * s, 176, -24), (24 * s, 172, -30), (40 * s, 160, -24)]
        low = [(12 * s, 72 if s < 0 else 92, -84), (34 * s, 66 if s < 0 else 96, -84), (58 * s, 84 if s < 0 else 104, -66)]
        v.sheet(top, low, 2.6, 'pano', .4, billow=-7 * s, creases=5, over=True)
    n = Vol(1, 1, 1, seed=3).noise
    for name, y0, k in (('tabF', 22, 1), ('capaL', 96, 1.6), ('capaR', 70, 1.6)):
        v.to(name)
        on = np.argwhere(v.m > 0)
        x, y, z = ((on + .5) * v.s + v.o).T
        h = y - y0 - 30 * k * (n(x, y * .2, z, 9.0) - .35) - 10 * (n(x, y * 0, z, 19.0) - .4)
        v.m[tuple(on[h < 0].T)] = 0
        v.m[tuple(on[(h >= 0) & (h < 13 * k)].T)] = ID['cinza']
        v.m[tuple(on[(h >= 0) & (h < 2.6) & (n(x, y, z, 4.0) > .60)].T)] = ID['sangue']


def correntes(v):
    """A length of chain: three links, each one standing across the next; eight chains of six lengths for when they come out of the walls."""
    v.to('cr00')
    for i in range(8):
        for j in range(6):
            if i or j:
                v.parts['cr%d%d' % (i, j)] = v.parts['cr00']                       # all the same iron
                continue
            for q in range(3):
                elo(v, P(0, 24 + 14 * q, 0), (0, 1, 0), (1, 0, 0) if q % 2 else (0, 0, 1))


def elo(v, c, d, s, L=10.5, w=5.0, r=1.9, mat='acod'):
    d, s = unit(d), unit(s)
    v.where(c - L - 4, c + L + 4, lambda x, y, z: (lambda t, u, n: (np.hypot(np.hypot(np.maximum(abs(t) - (L - w), 0), u) - w, n) < r))(*[(x - c[0]) * e[0] + (y - c[1]) * e[1] + (z - c[2]) * e[2] for e in (d, s, np.cross(d, s))]), mat, lambda x, y, z: .8)


ARRASTA = [((-24, 140, -50), (-40, 84, -72), (-58, 30, -92), (-76, 2, -128)), ((26, 136, -52), (42, 80, -74), (52, 28, -96), (58, 2, -136)), ((-16, 90, -58), (-24, 50, -78), (-32, 14, -98), (-44, 2, -132)), ((18, 88, -58), (22, 46, -80), (20, 10, -104), (16, 2, -140))]


def arrasta(v):
    for i, pts in enumerate(ARRASTA):                                              # the ones he drags
        v.to('pende%d' % i)
        C, T = spline(pts, .5)
        ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        D = np.gradient(C, axis=0)
        for k, t in enumerate(np.arange(6, ln[-1] - 4, 14.0)):
            j = np.searchsorted(ln, t)
            d = unit(D[j])
            a = unit(np.cross(d, (1, .2, .1)))
            elo(v, C[j], d, a if k % 2 else np.cross(d, a))


def homem(v):
    """What he was. Drawn twice as large as he is, so that he can have a face: his bones halve him."""
    o = P(0, 0, 0)
    at = lambda x, y, z: o + P(x, y, z)
    v.to('humT')
    for s in (1, -1):                                                             # on his knees
        v.tube([at(6 * s, 25, -3), at(7.5 * s, 15, 9), at(8 * s, 6, 17)], 6.4, 5.0, 'couro', (0, .6))
        v.tube([at(8 * s, 5.4, 17), at(8 * s, 4.6, 3), at(8 * s, 4.4, -12)], 4.8, 4.0, 'couro', (0, .3))
        v.ball(at(8 * s, 4, -17), (4, 4, 6), 'acod', .2)
    v.tube([at(0, 22, -3), at(0, 36, 1), at(0, 50, 3)], 9.6, 10.6, 'acod', flat=(1.15, 1, .80))
    v.tube([at(0, 24, -2), at(0, 27, -1.4)], 10.6, 10.6, 'couro', (1, 1), flat=(1.12, 1, .85))
    for s in (1, -1):
        v.ball(at(12.5 * s, 50, 2), (6, 6, 6), 'acod', .4)
    v.sheet([at(-14, 54, -3), at(0, 57, -7), at(14, 54, -3)], [at(-20, 3, -20), at(0, 2, -31), at(20, 3, -20)], 2.8, 'pano', .4, billow=-2, creases=6, over=True)            # the same red
    v.sheet([at(-5, 27, 7), at(5, 27, 7)], [at(-6, 8, 15), at(6, 8, 15)], 2.6, 'pano', .5, over=True)
    grava(v, lambda x, y, z: (z > o[2] + 5) & (abs(abs(x - o[0]) - 4.6) < .9) & (y < 27), 'fio', ('pano',), .4)
    v.tube([at(-15, 51, 0), at(-10, 54.5, 1), at(0, 55.5, -4), at(10, 54.5, 1), at(15, 51, 0)], 4.6, 4.6, 'pano', (.8, .8))
    v.tube([at(-9, 54, 3), at(-3, 47, 11), at(4, 40, 12.5)], 3.2, 1.6, 'pano', (.8, .2))
    v.ball(at(9, 52.5, 7), (2.6, 2.6, 1.8), 'ouro', .8)
    v.tube([at(0, 50, 3), at(0, 58, 5)], 4.2, 3.8, 'pele', (-.6, 0))
    v.to('humH')
    c = at(0, 65, 7)
    v.ball(c, (6.0, 7.6, 6.6), 'pele', .2)
    v.where(c - 12, c + 12, lambda x, y, z: (((x - c[0]) / 7.1) ** 2 + ((y - c[1] - .6) / 8.8) ** 2 + ((z - c[2] + .8) / 7.6) ** 2 <= 1) & ((z < c[2] + 1.6 - .2 * (y - c[1])) & (y > c[1] - 9) | (y > c[1] + 4.4)), 'cabelo', lambda x, y, z: .9 * np.sin(x * 2.2))
    for s in (1, -1):
        v.tube([c + (5.6 * s, 3, 1), c + (6.6 * s, -5, 0), c + (6.2 * s, -12, -1)], 1.9, 1.2, 'cabelo', (.6, -.4))
        v.where(c - 9, c + 9, lambda x, y, z: (abs(x - c[0] - 2.6 * s) < 1.6) & (abs(y - c[1] - .8) < .8) & (z > c[2] + 4.6), 'ferro', -2)
    v.where(c - 12, c + 12, lambda x, y, z: (((x - c[0]) / 6.4) ** 2 + ((y - c[1] + 3.6) / 6.2) ** 2 + ((z - c[2] - .4) / 7.0) ** 2 <= 1) & (y < c[1] - 2.6) & (z > c[2] - 2), 'cabelo', lambda x, y, z: .3 - .9 * (abs(y - c[1] + 4) < .6))            # a beard
    for s, k in ((1, 'L'), (-1, 'R')):
        v.to('humA' + k)
        v.tube([at(12.5 * s, 50, 2), at(15.5 * s, 38, 5), at(9 * s, 31, 15)], 4.6, 3.4, 'acod', (0, .6))
        v.tube([at(10.6 * s, 32, 13), at(3.4 * s, 31.5, 19.5)], 3.9, 3.4, 'couro', (.4, .8))
        v.ball(at(2.0 * s, 31.5 + 1.5 * s, 20.5), (2.9, 2.9, 2.9), 'pele', .5)
    # the piece of the sword: grip, half a guard, a hand of blade
    g = at(0, 31.5, 20.5)
    v.to('humE')
    v.tube([g + (0, -8, 0), g + (0, 8, 0)], 1.9, 1.9, 'couro', (0, .4), rings=6)
    v.ball(g + (0, -10, 0), (3, 3.2, 2.6), 'ouro', .2)
    for s in (1, -1):
        v.tube([g + (1.5 * s, 9.5, 0), g + (8 * s, 10.5, 0), g + (13 * s, 9, 0), g + (15 * s, 13, 0)][:4 if s > 0 else 2], 2.4, 1.2, 'ouro', (.2, 1.4))
    v.where(g + (-8, 9, -4), g + (8, 36, 4), lambda x, y, z: (abs(x - g[0]) < 4.8) & (abs(z - g[2]) < 1.7) & (y > g[1] + 10) & (y < g[1] + 27 + 1.1 * (x - g[0]) + 2.4 * np.sin((x - g[0]) * 1.7)), lambda x, y, z: np.where(abs(x - g[0]) > 3.4, ID['gume'], ID['lamina']), .2)


def resto(v):
    """Things that are not him: the heart that stays, the two halves of the sword, the hammer until the hall brings its own."""
    c = P(0, 16, 0)
    v.to('primordial')
    for p, r in (((0, 0, 0), (7.4, 8.8, 6.6)), ((3.8, 5.0, .6), (4.8, 4.8, 4.4)), ((-3.4, 5.6, .6), (4.4, 4.2, 4.0))):
        v.ball(c + P(*p), r, 'primor', 0)
    v.tube([c + (1, 8, 0), c + (2, 12, -1)], 1.8, 1.4, 'ouro', (.4, 1))
    v.where(c - 12, c + 12, lambda x, y, z: (v.m[v._box(c - 12, c + 12)[0]] == ID['primor']) & (abs(np.sin((x - c[0]) * .42 + .22 * (y - c[1]))) < .13), 'lava', 1)
    # the sword, whole in the first body, drawn at twice its size (its bones halve it), and broken across the nicks
    w = Layers(1, 1, 1)
    w.__dict__['parts'] = {'arma': Vol(13, 9, 1, scale=1 / V1.GRAO, seed=41)}
    w.__dict__['now'] = w.parts['arma']
    V1.espada(w)
    p = w.parts['arma']
    x, y, z = np.meshgrid(*[(np.arange(k) + .5) * p.s + a for k, a in zip(p.n, p.o)], indexing='ij')
    low = y < V1.GRIP[1] + 11.5 + 41 + .8 * (x - V1.GRIP[0]) + 1.6 * np.sin(x * 1.9)
    for n, on in (('esp1', low), ('esp2', ~low)):
        q = Vol(13, 9, 1, scale=1 / V1.GRAO, seed=41)
        k = on & (p.m > 0)
        q.m[k], q.l[k] = p.m[k], p.l[k]
        v.parts[n] = q
    v.to('fornalha')                                                              # a mouth of the forge, when it comes up through the floor
    v.where((-30, 0, -28), (30, 132, 28), lambda x, y, z: (abs(x) + abs(z) * .5 < 27 - 3.5 * np.sin(y * .05)) & (abs(z) < 21) & (y < 126), 'acod', lambda x, y, z: .5 - 1.8 * ((y % 21) < 1.6) - 1.2 * (((x + 7 * ((y // 21) % 2)) % 14) < 1.5))
    for y0 in (38, 66, 118):
        v.where((-32, y0, -30), (32, y0 + 5, 30), lambda x, y, z: (abs(x) + abs(z) * .5 < 29.5) & (abs(z) < 23.5), 'aco', 1.0)
    v.cut((4, 72, -14), (40, 116, 18), lambda x, y, z: (y > 74) & (((z - 1) / 13) ** 2 + (np.maximum(y - 98, 0) / 14) ** 2 < 1) & (x > 8))
    v.where((2, 72, -16), (12, 116, 18), lambda x, y, z: (y > 73) & (x > 5) & (x < 9) & (((z - 1) / 13) ** 2 + (np.maximum(y - 98, 0) / 14) ** 2 < 1), 'sangue', lambda x, y, z: 1.2 - (y - 74) * .05)
    v.to('mart')
    h = P(0, 60, 0)
    v.tube([h + (0, -44, 0), h + (0, 66, 0)], 5.2, 5.2, 'acod', (0, .6), rings=8, depth=1.6)
    v.where(h + (-26, 50, -40), h + (26, 100, 40), lambda x, y, z: (lambda a, b, c: (abs(a) < 19 - .0) & (abs(b) < 17) & (abs(c) < 33) & (abs(a) + abs(b) < 30))(x - h[0], y - h[1] - 74, z - h[2]), 'acod', lambda x, y, z: .4 - 1.6 * (abs(abs(z - h[2]) - 20) < 1.4))
    for s in (1, -1):
        v.where(h + (-26, 50, -44), h + (26, 100, 44), lambda x, y, z: (lambda a, b, c: (abs(a) < 22) & (abs(b) < 20) & (abs(c * s - 32) < 6) & (abs(a) + abs(b) < 35))(x - h[0], y - h[1] - 74, z - h[2]), lambda x, y, z: np.where(abs((z - h[2]) * s - 27.5) < 1.3, ID['ouro'], ID['aco']), .6)
    v.where(h + (-26, 50, -44), h + (26, 100, 44), lambda x, y, z: (lambda a, b, c: (abs(a) < 20) & (abs(b) < 18) & (c > 36) & (c < 39.5) & (abs(a) + abs(b) < 32))(x - h[0], y - h[1] - 74, z - h[2]), 'sangue', .4)


def pieces(extra=True):
    v = Tres(WIDE, HIGH, 41)
    tronco(v)
    cabeca(v)
    costelas(v)
    for s in (1, -1):
        perna(v, s)
    garra(v)
    braco(v)
    maquina(v)
    fino(v)
    coracoes(v)
    mao_humana(v)
    panos(v)
    arrasta(v)
    V1.gume(v)
    if extra:
        correntes(v)
        homem(v)
        resto(v)
    for n in ('tabF', 'capaL', 'capaR', 'ombD', 'chest'):
        crumbs(v.parts[n])
    return v


def whole():
    v = pieces(False)
    return v.whole()


if __name__ == '__main__':
    use()
    from atlante import show
    if len(sys.argv) > 5:
        sys.argv[5] = ','.join(str(float(q) / GRAO) for q in sys.argv[5].split(','))
    show(whole(), 'vareth3', 4.0, (0, 72, 0), textures())
