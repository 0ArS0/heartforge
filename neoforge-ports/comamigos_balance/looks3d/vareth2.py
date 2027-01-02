"""Vareth, the Insatiable Heart: the same knight after his chest opened. The helm is off, the crown stayed in his skull; the left arm outgrew its steel,
the ribs came through the breastplate, the back bends under what grew on it. Drawn over the first body (vareth.py), a third larger on the page and in the world.
Space: the units of vareth.py; VEZES = px of the world for each of them.
usage: python vareth2.py <preview dir> [yaw pitch zoom x,y,z]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
import vareth as A  # noqa: E402
from cavaleiro import crumbs  # noqa: E402
from covil_vol import ID  # noqa: E402
from vareth import GRAO, P, grava, lames, skin, unit  # noqa: E402

VEZES = 4 / 3
RAMPS = {'pele': '#2c2422 #40342f #57473f #6e5b50 #857062 #9c8676', 'sujo': '#0d0909 #140e0d #1d1513 #281d1a #342622 #41302a', 'garra': '#040405 #08080a #0d0d10 #141418 #1d1d22 #292a30', 'cabelo': '#060505 #0a0808 #0f0c0b #161110 #1f1816 #2a211e'}
SH, EL, HA = {**A.SH}, {**A.EL}, {**A.HA}
SH[1], EL[1], HA[1] = P(13.0, 62.5, -2.0), P(24.0, 43.0, -7.0), P(27.0, 19.5, 2.0)      # this arm reaches the ground when he bends
CABO = A.GRIP[1] + 11.5 + 40.0                                                   # where the blade will part


def use():
    A.SET[:] = [m for m in A.SET if m not in RAMPS] + list(RAMPS)
    A.RAMPS.update(RAMPS)
    A.use()


textures = lambda: A.textures()


def frame(s):
    if s < 0:
        return A.frame(s)
    u = unit(HA[1] - EL[1] + P(1, 0, 2.5))
    n = P(-1, 0, .25)
    n = unit(n - u * (n @ u))
    return n, u, np.cross(n, u)


def fingers(s):
    if s < 0:
        return A.fingers(s)
    n, u, h = frame(1)
    at = lambda a, b, c: HA[1] + u * a + h * b + n * c
    out = []
    for i, (w, L, r) in enumerate(((-5.4, 6.6, 1.7), (-1.9, 8.2, 1.95), (1.9, 8.6, 2.0), (5.3, 7.4, 1.8))):
        out.append(('d%dL' % i, at(8.4, w, .2), at(8.4 + L, w * 1.22, .6), at(8.4 + L * 2.15, w * 1.34, 2.2), r))
    out.append(('d4L', at(2.6, 6.0, 1.2), at(6.4, 10.4, 3.0), at(13.4, 12.6, 4.8), 1.9))
    return out


def ferida(v, size=6.0, w=.022, of=('carne', 'carned'), mat='fenda1', q=0.0):
    """Cracks in the flesh where what he carries shows through."""
    n = v.noise
    grava(v, lambda x, y, z: abs(n(x + q, y * .7 + q, z + 2 * q, size) - .5) < w, mat, of, 0)


def braco(v):
    """The left arm. It did not wait for the steel to come off."""
    S, E, H = SH[1], EL[1], HA[1]
    d, e = unit(E - S), unit(H - E)
    side = unit(np.cross(d, (0, 0, 1)))
    v.to('upL')
    v.ball(S + (.5, .5, 0), (7.0, 6.6, 6.8), 'carned', .2, rough=.3)
    v.tube([S, (S + E) / 2 + side * 1.2, E], 6.4, 5.2, 'carned', (0, .3), mid=6.8)
    for a in range(6):                                                            # ropes of muscle that turn round the bone
        b = a * math.pi / 3 + .4
        q = lambda t, r, tw: S + (E - S) * t + side * math.cos(b + tw) * r + np.cross(d, side) * math.sin(b + tw) * r
        v.tube([q(-.05, 4.0, 0), q(.35, 6.4, .35), q(.7, 5.9, .7), q(1.0, 4.0, 1.0)], 1.9, 1.3, 'carne', (.3, .6))
    v.to('foL')
    v.ball(E, 5.8, 'carned', .2, rough=.3)
    v.tube([E, E + (H - E) * .45 - side * 0, H], 5.6, 4.2, 'carned', (0, .3), mid=7.2)
    f = np.cross(e, (1, 0, 0))
    f = unit(f)
    g = np.cross(e, f)
    for a in range(7):
        b = a * math.pi * 2 / 7
        q = lambda t, r, tw: E + (H - E) * t + f * math.cos(b + tw) * r + g * math.sin(b + tw) * r
        v.tube([q(-.02, 4.0, 0), q(.28, 6.9, .25), q(.62, 6.0, .55), q(1.02, 3.6, .9)], 1.8, 1.1, 'carne', (.2, .8))
    for t, L, tw in ((-.06, 11, 0), (.16, 8.5, .15), (.36, 7.0, -.1), (.55, 5.0, .1)):                     # bone that came out behind, like a saw
        q = E + (H - E) * t - P(0, 0, 1) * 4.2
        v.tube([q, q + P(1.5 * tw, .28 * L, -.55 * L), q + P(4 * tw, .86 * L, -.92 * L)], 1.7, .4, 'osso', (-1.0, 1.4), rings=4, depth=1.2)
    for p, r, mat in ((S + d * 3, 7.4, 'aco'), (S + d * 15, 6.9, 'aco'), (E + e * 12.5, 6.9, 'aco')):       # rings of his armour, burst, grown over
        ax = d if p[1] > E[1] else e
        w = lambda x, y, z: (x - p[0]) * ax[0] + (y - p[1]) * ax[1] + (z - p[2]) * ax[2]
        R = lambda x, y, z: np.sqrt(np.maximum(0, (x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2 - w(x, y, z) ** 2))
        v.to('upL' if p[1] > E[1] else 'foL')
        v.where(p - 12, p + 12, lambda x, y, z: (lambda ang: (abs(w(x, y, z)) < 2.4 + 1.3 * np.sin(ang * 5 + p[0])) & (abs(R(x, y, z) - r) < 1.0) & (np.sin(ang * 2 + p[1]) > -.45))(np.arctan2(x - p[0], z - p[2])), mat, .2)
    for part, q in (('upL', 1.0), ('foL', 4.0)):
        v.to(part)
        ferida(v, 7.0, .020, q=q)
    # the claw
    n, u, h = frame(1)
    at = lambda a, b, c: H + u * a + h * b + n * c
    v.to('haL')
    v.ball(H, 4.6, 'carned', .2)
    v.tube([at(0, 0, 0), at(5, 0, -.4), at(8.4, 0, 0)], 4.6, 5.4, 'carned', (0, .2), flat=(1, 1, 1))
    for b in (-5.0, -1.8, 1.8, 5.0):
        v.tube([at(-.5, b * .5, -2.6), at(4, b * .85, -3.6), at(8.6, b, -1.6)], 1.5, 1.7, 'carne', (.2, .9))
        v.ball(at(8.6, b * 1.02, -1.4), 2.1, 'osso', -.6)
    ferida(v, 5.0, .03, q=7)
    for name, a, b, c, r in fingers(1):
        v.to(name + 'a')
        v.ball(a, r, 'carned', .2)
        v.tube([a, b], r, r * .9, 'carne', (.2, .7))
        v.to(name + 'b')
        v.ball(b - n * .4, r * 1.05, 'osso', -.5)
        k = unit(c - b)
        v.tube([b, b + k * 2.5], r * .95, r * .9, 'carne', (.5, .2))
        v.tube([b + k * 1.5, (b + c) / 2 - n * 1.5 + k, c + n * .8], r * 1.05, .35, 'garra', (-.4, 2.6))
    v.to('foL')


def tronco(v):
    """What held him is now what hurts him."""
    v.to('chest')
    C = A.HEART
    rr = lambda x, y: np.hypot(x - C[0], (y - C[1]) * .9)
    n = v.noise
    hole = lambda x, y, z: (rr(x, y) + 3.0 * (n(x, y, z, 4.0) - .5) < 7.0) & (z > 0)
    v.cut((-10, 46, 0), (10, 67, 13), hole)                                          # the door and its bars went with the first beat
    v.where((-9, 47, -3), (9, 67, 3), lambda x, y, z: (rr(x, y) < 7.4) & (z > -.9) & (z < 1.2), 'carned', -1.5)
    grava(v, lambda x, y, z: (rr(x, y) < 8.6 + 2 * (n(x, y, z, 3) - .5)) & (rr(x, y) > 5.4) & (z > 0), 'carne', ('aco', 'acod', 'relevo', 'ouro', 'ourod'), -.3)
    grava(v, lambda x, y, z: abs(n(x + 5, y, z, 7.0) - .5) < .03, 'carned', ('aco', 'relevo'), -.4)
    for s in (1, -1):                                                            # ribs: through the plate, and round
        for i in range(4):
            y = 63.0 - 3.9 * i
            v.tube([(2.8 * s + 2.4 * s, y, 5.4 - .3 * i), ((8.4 - .3 * i) * s, y - .6, 10.6), ((6.2 - .6 * i) * s, y - 2.2, 14.6 - .5 * i), ((2.4 - .2 * i) * s, y - 3.6, 15.4 - .6 * i)], 1.25, .45, 'osso', (-1.4, 1.5), rings=5, depth=1.0)
    for i in range(3):                                                            # threads of flesh that still hold the heart
        a = i * 2.1 + .5
        v.tube([C + (6.2 * math.cos(a), 6.2 * math.sin(a), -.6), C + (4 * math.cos(a + .3), 4 * math.sin(a + .3), 2.4), C + (2 * math.cos(a), 2 * math.sin(a), 2.2)], .8, .6, 'carne', (.2, .6))
    v.to('coracao')
    v.ball(C + (0, -.4, 2.2), (4.2, 4.9, 3.6), 'sangue', -.2)
    v.ball(C + (-.6, -.6, 3.6), (2.6, 3.2, 2.8), 'lava', -.2)
    v.ball(C + (1.9, 3.3, 2.0), (2.4, 2.6, 2.3), 'lava', .4)
    v.ball(C + (-2.2, 2.6, 2.0), (1.9, 2.0, 1.9), 'sangue', .6)
    for a, b in (((-.4, 3.8, 1.4), (-1.8, 7.0, -.6)), ((2.6, 4.6, 1.4), (4.2, 7.4, -.6)), ((-3.4, -2.2, 1.6), (-6.0, -4.2, -.6))):
        v.tube([C + P(*a), C + P(*b)], 1.1, .8, 'sangue')
    v.to('chest')                                                                 # the back: it opened along the spine, and the spine kept growing
    v.where((-9, 50, -14), (9, 70, -3), lambda x, y, z: (abs(x) + 2.4 * (n(x, y, z, 3.5) - .5) * 2 < 4.4) & (z < -4.5) & (v.m[v._box((-9, 50, -14), (9, 70, -3))[0]] > 0), 'carne', -.2)
    v.ball((3.4, 64.5, -6.4), (8.0, 5.6, 5.4), 'carned', .2, rough=.35)
    ferida(v, 7.0, .018, q=3)
    for i in range(7):
        y = 69.5 - 3.4 * i
        z = -9.6 - 1.6 * math.sin(i / 6 * math.pi)
        L = (4.5, 7.5, 10, 11, 9, 6.5, 4)[i]
        v.ball((0, y, z + .6), (2.5, 1.6, 2.2), 'osso', -.4)
        v.tube([(0, y, z), (.5 * (-1) ** i, y + L * .30, z - L * .62), (.9 * (-1) ** i, y + L * .78, z - L * .95)], 1.7, .4, 'osso', (-1.2, 1.4), rings=4, depth=1.0)
    v.to('belly')
    grava(v, lambda x, y, z: n(x + 9, y, z, 5.0) > .60, 'carned', ('aco', 'acod', 'relevo'), -.4)
    ferida(v, 6.0, .03, ('carned',), 'fenda1', 2)
    for p in ('shL', 'thL'):                                                     # the left leg took some of it too
        v.to(p)
        m = lambda x, y, z: n(x + 3, y * .8, z, 6.5) > .56
        grava(v, m, 'carned', ('aco', 'acod', 'relevo', 'malha'), -.2)
        ferida(v, 6.0, .03, ('carned',), 'fenda1', 5)


def rosto(v):
    """Half of it is still somebody."""
    v.to('head')
    c = P(0, 75.0, .8)
    sk = lambda x, y, z: (x / 4.5) ** 2 + np.where(y > c[1], ((y - c[1]) / 5.4) ** 2, ((y - c[1]) / 7.0) ** 2) + ((z - c[2]) / 5.2) ** 2
    lo, hi = c - 12, c + 12
    jaw = lambda x, y, z: (abs(x + .2) < 3.5 - .16 * np.maximum(0, 72.5 - y)) & (y < 73) & (y > 67.6) & (z > -1) & (z < 5.9 - .12 * abs(x) ** 2 * .5)
    v.where(lo, hi, lambda x, y, z: (sk(x, y, z) <= 1) & (y > 69), 'pele', 0)
    v.where(lo, hi, jaw, 'pele', -.2)
    # his right half: a man of fifty, badly asleep
    v.where(lo, hi, lambda x, y, z: (abs(y - 77.1 + .10 * abs(x)) < .72) & (abs(x) < 3.9) & (abs(x) > .4) & (z > 3.6) & (z < 6.7 - .16 * x * x), 'sujo', -.4)                 # the brow
    v.tube([(-.1, 76.8, 5.6), (-.1, 74.0, 7.0)], .8, 1.05, 'pele', (.5, 1.0))
    for s in (1, -1):
        v.cut(lo, hi, lambda x, y, z: (abs(x * s - 2.15) < 1.3) & (abs(y - 75.4) < 1.0) & (z > 4.4))
        v.where(lo, hi, lambda x, y, z: (abs(x * s - 2.15) < 1.3) & (abs(y - 75.4) < 1.0) & (z > 3.2) & (z <= 4.4), 'ferro', -2)
        v.where(lo, hi, lambda x, y, z: (abs(x * s - 2.1) < .8) & (abs(y - 75.4) < .5) & (z > 4.0) & (z < 5.0), 'lava', 1.6)
        v.ball((3.1 * s, 73.2, 4.3), (1.2, .8, 1.0), 'pele', .8 if s < 0 else .2)                 # cheekbones
        v.ball((4.4 * s, 74.8, .2), (.9, 1.6, 1.1), 'pele', -.4)
    grava(v, lambda x, y, z: (z > 2.5) & (x < .4) & (abs(y - 71.3) < .45) & (abs(x) < 2.3), 'sujo', ('pele',), -1.5)                                    # a mouth that shuts
    grava(v, lambda x, y, z: (z > 1) & (y < 72.3) & (x < 0) & (v.noise(x, y, z, 1.3) > .42), 'cabelo', ('pele',), 0)                               # his beard
    # his left half: the jaw came off its hinge and went on growing
    v.cut(lo, hi, lambda x, y, z: (x > .1) & (y < 72.4) & (y > 66) & (z > -1) & (z < 9))
    v.where(lo, hi, lambda x, y, z: (x > .0) & (x < 4.0) & (y < 72.4) & (y > 68.2) & (z > 0) & (z < 4.0 - .2 * abs(x)), 'ferro', -2)
    v.tube([(4.4, 73.0, .4), (5.6, 69.6, 1.8), (4.8, 66.0, 5.4), (1.0, 64.9, 8.2)], 1.55, 1.3, 'carne', (.2, .5))
    for i in range(5):
        t = i / 4
        q = P(5.2 - 3.6 * t * t - .4 * t, 67.8 - 2.0 * t, 4.0 + 4.0 * t)
        v.fin(q + (-.5, -.2, -.5), q + (.5, -.2, .5), q + (-.2, 2.9 - .7 * (i % 2), .2), 1.1, 'osso', (.2, 1.6))
        v.fin(P(3.9 - .8 * i - .4, 72.2, 4.0 + .45 * i), P(3.9 - .8 * i + .4, 72.2, 4.0 + .45 * i), P(3.9 - .8 * i, 70.2 - .6 * (i % 2), 4.3 + .45 * i), 1.0, 'osso', (.2, 1.4))
    for a, b, d in (((3.6, 74.6, 4.4), (4.6, 71.6, 2.8), (5.0, 68.8, 2.4)), ((2.6, 74.2, 5.0), (3.4, 72.6, 4.6), (4.6, 70.6, 3.2))):                # what is left of the cheek
        v.tube([a, b, d], .7, .6, 'carne', (.4, .2))
    grava(v, lambda x, y, z: (x > .6) & (abs(v.noise(x, y, z, 4.0) - .5) < .045) & (z > -2), 'fenda1', ('pele', 'sujo'), 0)
    # hair: what the helm left
    for i in range(15):
        a = math.pi * (.5 + 1.0 * (i + .5) / 15) if i % 2 else math.pi * (.42 + 1.16 * (i + .5) / 15)
        e = P(math.sin(a + math.pi / 2 * 0), 0, math.cos(a))
        k = ((i * 7) % 5) / 5
        q = c + P(4.0 * e[0], 2.6, 4.6 * e[2] - .2)
        v.tube([q, q + e * 1.6 + P(0, -4, 0), q + e * (2.4 + k) + P(0, -9 - 3 * k, 0), q + e * (2.0 + 2 * k) + P(0, -13 - 4 * k, -.6)], 1.25, .5, 'cabelo', (.4, 1.4))
    v.where(lo, hi, lambda x, y, z: (sk(x * .95, y - .5, z * .96) <= 1.06) & (y > 78.2 - .5 * (z - 2)) & (z < 5.0), 'cabelo', .2)
    # the crown stayed on him when the helm went: a thing of its own, because one day he throws it
    v.to('coroa')
    band = lambda x, y, z: np.hypot(x / 4.9, (z - c[2]) / 5.5)
    v.where(lo, hi, lambda x, y, z: (abs(band(x, y, z) - 1) < .15) & (abs(y - 79.4 - .10 * (z - c[2]) + .5 * np.sin(x * 1.1)) < 1.0), 'ouro', .2)
    for i, h in enumerate((7.5, 2.5, 5.5, 8.0, 3.0, 6.0, 0, 4.0)):
        if h:
            a = i * math.pi / 4
            e = P(math.sin(a), 0, math.cos(a))
            q = c + P(5.0 * e[0], 4.6, 5.5 * e[2])
            sd = P(e[2], 0, -e[0])
            v.fin(q - sd * 1.7, q + sd * 1.7, q + e * 1.9 + P(0, h, 0), 1.7, 'aco' if i % 3 else 'acod', (0, 1.8))
    v.to('head')
    for a, b in (((-4.0, 78.6, 4.2), (-4.3, 73.6, 3.0)), ((4.2, 78.4, 3.6), (4.5, 74.0, 2.8))):        # and it bleeds fire
        v.tube([a, b], .55, .45, 'sangue', (.6, .2))
    v.to('neck')
    v.tube([(0, 64, -1.5), (0, 71, -.2)], 4.4, 3.6, 'pele', (-.6, 0))
    for a in range(7):
        b = -1.6 + a * .53
        v.tube([(4.4 * math.sin(b), 64.0, 4.3 * math.cos(b) - 1), (3.9 * math.sin(b + .15), 68, 3.9 * math.cos(b) - .4), (3.4 * math.sin(b), 71.4, 3.4 * math.cos(b) + .2)], .62, .5, 'sangue' if a % 2 else 'carne', (.3, .2))


def pieces():
    v = A.Fina(14, 9, 41)
    for s in (1, -1):
        A.perna(v, s)
    A.braco(v, -1)
    A.luva(v, -1)
    A.torso(v)
    A.cabeca(v)
    v.parts['elmo'] = v.parts.pop('head')                                          # the helm he tears off: whole, crown and all
    del v.parts['neck']
    A.ombros(v)
    del v.parts['ombL']
    A.panos(v)
    A.espada(v)
    A.gume(v)
    n = v.parts['chest'].noise
    for p, top in (('capa', 40), ('tabF', 22), ('tabT', 24), ('saiaL', 30), ('saiaR', 20)):                     # less cloth, and what is left is strips
        q = v.parts[p]
        on = np.argwhere(q.m > 0)
        x, y, z = ((on + .5) * q.s + q.o).T
        gone = (y < top * n(x * 1.3, y * 0, z * .4, 4.0) * 1.25 + 2) | ((n(x, y * .22, z, 2.6) > .66) & (y < top * 1.5))
        q.m[tuple(on[gone].T)] = 0
        near = ~gone & (y < top * n(x * 1.3, y * 0, z * .4, 4.0) * 1.25 + 7)
        q.m[tuple(on[near].T)] = ID['cinza']
    g = v.parts['gola']                                                           # the fur went with the left shoulder
    X = np.arange(g.m.shape[0]) * g.s + g.o[0]
    g.m[X > 3] = 0
    tronco(v)
    braco(v)
    rosto(v)
    a = v.parts['arma']                                                           # the sword: two pieces that are still one
    v.to('lasca')
    b = v.parts['lasca']
    X, Y, Z = np.meshgrid(*[(np.arange(k) + .5) * a.s + o for k, o in zip(a.m.shape, a.o)], indexing='ij')
    jag = Y > CABO + 2.2 * np.sin(X * 1.7) + 1.3 * np.sin(X * 4.1)
    b.m[jag], b.l[jag] = a.m[jag], a.l[jag]
    a.m[jag] = 0
    for p, w in (('arma', .018), ('lasca', .026)):
        v.to(p)
        grava(v, lambda x, y, z: (abs(v.noise(x, y * .8, z, 6.0) - .5) < w) & (y > A.GRIP[1] + 14), 'fenda2', ('lamina', 'gume'), 0)
        grava(v, lambda x, y, z: abs(Y_(x, y) - CABO) < 1.0, 'fenda3', ('lamina', 'gume', 'ourod'), 0)
    for p, q in (('foR', 9), ('ombR', 8), ('shR', 6), ('hips', 2), ('upR', 4)):
        v.to(p)
        grava(v, lambda x, y, z: abs(v.noise(x + q, y * .8 + q, z + 3 * q, 6.5) - .5) < .022, 'fenda1', ('aco', 'acod'), 0)
    A.sobrio(v)
    crumbs(v)
    return A.alto(v, (SH, EL, HA))


Y_ = lambda x, y: y - 2.2 * np.sin(x * 1.7) - 1.3 * np.sin(x * 4.1)


def whole():
    v = pieces()
    del v.parts['elmo']
    return v.whole()


if __name__ == '__main__':
    use()
    from atlante import show
    if len(sys.argv) > 5:
        sys.argv[5] = ','.join(str(float(q) / GRAO) for q in sys.argv[5].split(','))
    show(whole(), 'vareth2', 5.4, (5, 62, 0), textures())
