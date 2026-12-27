"""Ent past the Ápice: one form per era, and the Manifestação Primordial (M). Leaves keep the four colours of his water.
4 Raiz Profunda        rooted: roots over the feet and forearms, stones held in the bark, moss
5 Senhor da Seiva      sap shining in the furrows of the bark and in a knot over the heart
6 Andarilho das Matas  he pulled his roots up: strides on stilts of root, a cloak of leaves, live vines swinging from him.
7 Cerne de Âmbar       heartwood turned to amber: it breaks through the shoulders, the chest, the crown
8 Ancião da Floresta   the old face of wood with a beard of moss, trees standing on the shoulders, fruit of light
9 Ent Primordial       the antlers close into one flowering canopy; leaves circle him
usage: python ent_beyond.py <preview dir> [stages]"""
import math

import ent
from beyond import (BODY, HEAD, P2, R, Sc, T, V, cli, cut, free, polar, repaint, rnd, up, vnoise)
from vox2 import mx, sym

LF = ent.LF
EXTRA = {
    'amber': ent.R('#5a2606', '#854009', '#b5620e', '#dc8a1c', '#f3b236', '#fdd566', '#fff0ac'),
    'stone': ent.R('#24272a', '#34383b', '#474c4e', '#5d6362', '#757b77', '#8f948d', '#abafa4'),
    'silverw': ent.R('#2a2722', '#403b33', '#585146', '#726a5b', '#8d8472', '#a89f8b', '#c4bca7'),
}
VARIANTS = {k: dict(v, **EXTRA) for k, v in ent.VARIANTS.items()}
RAMPS = VARIANTS['_l3']
GLOW = ent.GLOW + ent.R('#b5620e', '#f3b236', '#ffe48a')                 # 4-6: amber
A0 = 3
NAMES = {4: 'Raiz Profunda', 5: 'Senhor da Seiva', 6: 'Andarilho das Matas', 7: 'Cerne de Âmbar', 8: 'Ancião da Floresta', 9: 'Ent Primordial', 'M': 'Avatar da Floresta'}
FACE = {'M': (0, 44, -8)}


def woody(P, seed, mats=('wood', 'woodd'), only=None):
    """Bark on free-standing volumes: tall plates, furrows, moss on what looks up."""
    for c, v in P.cells.items():
        if only and v[0] not in only:
            continue
        x, y, z = P.centre(c)
        a = (c[0] + c[2]) // 2
        off = int(rnd('wo', P.name, seed, a) * 7)
        lv = (c[1] + off) % 7
        n = vnoise(x / 2.4, y / 4.0, z / 2.4, 110 + seed)
        moss = vnoise(x / 2.0, y / 2.0, z / 2.0, 120 + seed) > 0.66 and (c[0], c[1] + 1, c[2]) not in P.cells
        v[0] = 'moss' if moss else mats[0] if n + 0.3 * rnd('wp', P.name, seed, a, (c[1] + off) // 7) > 0.58 else mats[1]
        v[1] = 3.0 + (0.8 if (c[0] + c[2]) % 2 else -0.7) + (0.6 if lv >= 5 else -1.3 if lv == 0 else 0)


def sap(P, lv, dense=0.5, base=0, lim=99):
    """Light in the furrows of the bark: the bare seams between plates."""
    for c, f, u, v in list(P.shell()):
        if f in 'td' or c in P.cells or abs(P.centre(c)[1]) > lim:
            continue
        d = {'f': (0, 0, -1), 'b': (0, 0, 1), 'r': (1, 0, 0), 'l': (-1, 0, 0)}[f]
        near = sum((c[0] + a, c[1] + b, c[2] + e) in P.cells for a, b, e in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)))
        if near >= 2 and vnoise(P.centre(c)[0] / 2.5, P.centre(c)[1] / 2.5, P.centre(c)[2] / 2.5, 130) < dense:
            q = (c[0] - d[0], c[1] - d[1], c[2] - d[2])
            P.decals.append((q, d, base + lv))


def tree(P, at, h, r, s=1, seed=0, fruit=False, lean=1.0):
    """A small tree standing on him."""
    x, y, z = at
    top = (x + 1.6 * s * lean, y + h, z + 0.6)
    P.tube([at, (x + 0.2 * s, y + h * 0.5, z), top], 1.05, 0.5, 'wood', (2.0, 4.4), rings=5)
    for k, (dx, dy, dz, q) in enumerate(((0, 0.8, 0, 1.0), (1.9 * s, -0.4, 0.8, 0.75), (-1.5 * s, -0.2, -0.8, 0.7), (0.4 * s, -0.3, 1.8, 0.65))):
        P.foliage((top[0] + dx * r / 2.4, top[1] + dy, top[2] + dz * r / 2.4), (r * q, r * q * 0.72, r * q), LF, seed=seed + k)
    if fruit:
        for k in range(3):
            a = 2.1 * k + seed
            q = (top[0] + r * 0.7 * math.cos(a), top[1] - r * 0.55, top[2] + r * 0.7 * math.sin(a))
            P.tube([(q[0], q[1] + 1.2, q[2]), q], 0.25, 0.25, 'woodd', (2, 3))
            P.blob((q[0], q[1] - 0.5, q[2]), (0.75, 0.85, 0.75), 'amber', 4.6)


def antlers(P, t):
    g = t - 4
    k = 1.0 + 0.09 * g
    def side(s):
        main = [(2.8, 3.8, 0.0), (4.4, 6.2, 0.6), (6.4 * k, 8.4, 0.8), (7.6 * k, 11.4 * k, 0.4), (7.4 * k, 14.6 * k, -0.6), (6.0 * k, 17.2 * k, -1.2)]
        P.tube(mx(main, s), 1.6 + 0.12 * g, 0.4, 'wood', (1.4, 4.8), rings=12, ring_depth=0.8)
        tines = [((6.2 * k, 8.2, 0.8), (9.0 * k, 8.8, 0.4), (11.2 * k, 10.8, -0.4), 0.9), ((7.5 * k, 11.2 * k, 0.4), (10.2 * k, 12.6 * k, 1.2), (11.8 * k, 15.4 * k, 1.4), 0.85),
                 ((7.4 * k, 12.4 * k, 0.2), (6.8 * k, 14.0 * k, -2.4), (7.2 * k, 16.4 * k, -4.0), 0.7), ((4.6, 6.6, 0.7), (4.8, 8.4, 3.2), (5.6, 10.8, 4.6), 0.8)]
        for n, (a, b, c, r) in enumerate(tines):
            P.tube(mx([a, b, c], s), r, 0.3, 'wood', (2.0, 5.0), rings=4, ring_depth=0.8)
            P.foliage((c[0] * s, c[1] + 0.5, c[2]), (1.7 + 0.18 * g, 1.2 + 0.1 * g, 1.7 + 0.18 * g), LF, seed=140 + n + (10 if s > 0 else 0))
        P.foliage((main[-1][0] * s, main[-1][1] + 0.6, main[-1][2]), (2.1 + 0.2 * g, 1.5 + 0.12 * g, 2.1 + 0.2 * g), LF, seed=160 + int(s))
        if t >= 8:
            for x, y, z in ((9.2 * k, 7.6, 0.4), (11.4 * k, 9.4, -0.4), (10.8 * k, 13.4 * k, 1.2)):
                P.tube([(x * s, y + 1.4, z), (x * s, y, z)], 0.25, 0.25, 'woodd', (2, 3))
                P.blob((x * s, y - 0.6, z), (0.8, 0.95, 0.8), 'amber', 4.6)
    sym(side)


def oldface(P, full):
    """The face of wood: brow, nose and cheeks of old bark; the beard hangs from it. full: nothing else is left."""
    for i in range(-9, 9):
        for j in range(-8, 9):
            x, y = (i + 0.5) * V, (j + 0.5) * V
            ax = abs(x)
            eye = math.hypot((ax - 2.1) / 1.25, (y + 0.3 - 0.25 * (ax - 2.1)) / 0.85) < 1
            if eye:
                P.put((i, j, -9), 'thorn', 0.0, 'hug')
                P.decals.append(((i, j, -9), (0, 0, -1), 3 if math.hypot(ax - 2.1, y + 0.3) < 0.75 else 2))
                continue
            if not full and y < -1.4 and ax < 2.4 and y > -2.8:
                continue
            row = (j + int(rnd('of', i // 2) * 6)) % 6
            P.put((i, j, -9), 'woodd', 2.0, 'hug')
            P.put((i, j, -10), 'silverw' if rnd('og', i // 2, j // 6) < 0.6 else 'wood', 3.0 + (0.8 if i % 2 else -0.6) - (1.4 if row == 0 else 0) + 0.15 * y, 'hug')
    P.box(-1.0, -1.8, -6.0, 1.0, 1.6, -5.0, 'silverw', 4.0, 'hug')
    P.box(-0.5, -2.0, -6.5, 0.5, 0.4, -6.0, 'silverw', 4.8, 'hug')
    for s in (1, -1):                                                    # heavy brows
        P.tube([(0.8 * s, 0.9, -5.6), (2.6 * s, 1.7, -5.9), (4.8 * s, 2.7, -4.6)], 0.8, 0.45, 'silverw', (4.0, 4.8), layer='hug')
        P.tube([(3.4 * s, -1.6, -5.2), (2.4 * s, -2.2, -5.5), (1.2 * s, -2.2, -5.4)], 0.55, 0.4, 'silverw', (4.4, 3.6), layer='hug')
    L = 5.5 if not full else 8.5
    for n in range(-6, 7):                                               # beard
        x = n * 0.62
        e = L * (1 - 0.45 * (abs(n) / 6) ** 1.4) * (0.8 + 0.3 * rnd('bd', n))
        P.tube([(x, -2.6, -4.7), (x * 0.95, -3.6 - e * 0.4, -5.6), (x * 0.7, -3.2 - e, -5.0)], 0.62, 0.25, 'moss' if n % 3 else 'lf', (2.4 + 1.4 * (n % 2), 5.2))


def head(t):
    P = up(ent.head(3))
    antlers(P, t)
    if t >= 5:
        sap(P, 2, 0.45, lim=3.6)
        P.glow_where(lambda p, d, m: 1 if m == 'wood' and p[1] > 5 and rnd('sa', int(math.floor(p[1] / V)) // 3, int(p[0] / V) // 2) < 0.1 else 0)
    if t >= 7:                                                           # shards of amber in the crown
        for a in range(-75, 76, 25):
            s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
            h = 3.6 + 1.8 * c + 0.5 * (t - 7)
            P.tube([(3.4 * s, 3.8, -3.2 * c + 0.2), (4.2 * s, 4.4 + h * 0.5, -3.8 * c), (4.6 * s, 4.4 + h, -3.6 * c + 0.4)], 0.95, 0.2, 'amber', (1.4, 6.0))
    if t >= 8:
        oldface(P, t == 9)
    if t == 9:                                                           # the canopy closes over him
        for n in range(17):
            a = 360 * n / 17
            r = 8.4 + 2.2 * rnd('cn', n)
            x, z, _ = polar(r, a)
            y = 17.4 + 2.4 * rnd('cy', n) - 0.02 * x * x
            P.foliage((x, y, z * 0.62), (3.6, 2.1, 3.1), LF, seed=200 + n)
            if n % 2 == 0:
                P.blob((x * 1.12, y + 1.6, z * 0.72), 0.75, 'bloom', 4.6)
        for x, z in ((0, 0), (-4.2, 1.0), (4.2, 0.4), (0, 3.6), (0.4, -3.4)):
            P.foliage((x, 20.4 - 0.1 * abs(x), z), (3.8, 2.4, 3.4), LF, seed=220 + int(x * 3 + z))
        for x, y, z in ((-2.0, 22.6, -2.0), (3.0, 22.4, 1.6), (0.4, 23.0, 0.4), (-5.4, 20.8, -1.6), (5.8, 20.6, -1.8), (-4.0, 22.0, 2.6), (2.2, 20.4, -5.4), (-1.6, 19.8, -5.8)):
            P.blob((x, y, z), 0.85, 'bloom', 4.8)
        for x, z, L in ((-9.0, -2.4, 5.5), (-6.4, -4.4, 4.0), (9.2, -2.0, 6.0), (6.6, -4.6, 3.6), (8.6, 3.6, 7.0), (-8.6, 4.0, 6.4), (0.0, 6.6, 6.0)):   # what hangs from it
            for q in range(int(L / 1.1)):
                P.blob((x + 0.3 * math.sin(q), 16.0 - 1.1 * q, z), (0.5, 0.6, 0.5), LF[q % 3], 3.6)
            P.blob((x, 16.2 - L, z), (0.7, 0.85, 0.7), 'amber', 4.8)
    if t >= 7:
        P.glow_where(lambda p, d, m: A0 + (2 if p[1] > 6 else 1) if m == 'amber' and (d[1] or rnd('am', *[int(v / V) // 2 for v in p]) < 0.4) else 0)
    return P


def body(t):
    P = up(ent.body(3))
    if t == 4:
        for (x, y, z), r in (((-2.4, 3.2, 2.8), (1.6, 1.3, 1.2)), ((1.8, 0.6, 2.8), (1.9, 1.5, 1.3)), ((-1.4, -2.4, 2.6), (1.5, 1.1, 1.0)), ((2.6, 3.8, -2.7), (1.1, 0.9, 0.8))):
            P.blob((x, y, z), r, 'stone', 2.8, 'hug')
            P.blob((x, y + r[1] * 0.8, z), (r[0] * 0.8, 0.45, r[2] * 0.8), 'moss', 4.0, 'hug')
    for s in (1, -1):                                                    # roots clasping the trunk
        P.tube([(4.2 * s, 2.6, 1.6), (4.6 * s, 0.2, -0.6), (3.6 * s, -2.0, -2.8), (1.0 * s, -3.4, -3.0)], 0.75, 0.4, 'wood', (2.6, 4.4), layer='hug')
        P.tube([(4.4 * s, -1.0, 1.8), (4.6 * s, -3.0, -0.8), (3.0 * s, -5.0, -2.8)], 0.7, 0.35, 'woodd', (2.8, 4.6), layer='hug')
    if t >= 5:                                                           # the knot over the heart
        cut(P, lambda p, m: p[2] < -2 and math.hypot(p[0], p[1] - 2.0) < 2.3)
        M = 'amber' if t >= 7 else 'lfl'
        for i in range(-6, 6):
            for j in range(-2, 11):
                x, y = (i + 0.5) * V, (j + 0.5) * V
                d = math.hypot(x, (y - 2.0) * 0.9)
                if d < 1.6:
                    P.put((i, j, -5), M, 5.6 - 1.5 * d, 'hug')
                    P.decals.append(((i, j, -5), (0, 0, -1), (A0 if t >= 7 else 0) + (3 if d < 0.9 else 2)))
                elif d < 2.7:
                    P.put((i, j, -5), 'wood', 2.4, 'hug')
                    P.put((i, j, -6), 'wood' if int(math.degrees(math.atan2(y - 2, x)) // 30) % 2 else 'woodd', 4.2 - 0.8 * abs(d - 2.1), 'hug')
        sap(P, 2, 0.62)
    if t >= 6:                                                           # cloak of leaves, long strips with vines between
        L = 1.0 + 0.1 * (t - 6)
        for n in range(7):
            x = (n - 3) * 1.45
            y1 = -11.5 * L - 3.0 * rnd('ck', n)
            for q in range(9):
                f = q / 8
                P.foliage((x * (1 + 0.5 * f), 5.0 + (y1 - 5.0) * f, 3.0 + 3.4 * f ** 1.3), (1.05, 1.35, 0.75), LF, seed=240 + n * 9 + q)
        for x, y1 in ((-4.4, -9.0), (4.2, -12.0), (0.6, -16.5)):
            P.tube([(x * 0.8, 4.0, 3.4), (x, -3.0, 5.4), (x * 1.3, y1, 7.0)], 0.4, 0.3, 'woodd', (2.4, 3.8))
            P.blob((x * 1.3, y1 - 0.4, 7.0), 0.75, 'bloom', 4.6)
    if t >= 7:
        for (x, y), L in (((2.6, 4.4), 4.4), ((-2.8, 3.0), 3.8), ((3.0, 0.4), 3.0), ((-2.4, 5.6), 4.0)):
            P.tube([(x, y, 2.2), (x * 1.5, y + L * 0.8, 3.4 + L * 0.5)], 1.2, 0.2, 'amber', (1.4, 6.0))
        for x, y in ((-3.0, 4.2), (3.0, -0.6), (-2.8, -1.8)):
            P.tube([(x, y, -2.2), (x * 1.25, y + 1.4, -3.8)], 0.8, 0.2, 'amber', (2.0, 6.0), layer='hug')
        P.glow_where(lambda p, d, m: A0 + 1 if m == 'amber' and (p[2] > 2 or abs(p[0]) > 2.4) and rnd('am', *[int(v / V) // 2 for v in p]) < 0.35 else 0)
    if t >= 8:                                                           # a yoke of old wood across the shoulders
        P.tube([(-5.6, 6.8, 1.4), (-2.0, 7.6, 2.6), (2.0, 7.6, 2.6), (5.6, 6.8, 1.4)], 1.5, 1.5, 'silverw', (3, 3), rings=6)
    return P


def arm(t):
    P = up(ent.arm(3))
    P.bark(lambda x, y, z: 1.0 if y > 2.0 and x > -1.9 else 0.0, ent.barkmat(3, 0.17), seed=7)        # the shirt no longer shows by the shoulder
    P.fill_edges()
    L = 1.8 + 0.3 * (t - 4)
    for x, z in ((-1.3, -1.5), (0.0, -1.8), (1.3, -1.5), (-1.5, 0.8)):    # root fingers
        P.tube([(x, -5.8, z), (x * 1.2, -6.0 - L * 0.6, z - 0.6), (x * 0.9, -6.0 - L, z + 0.1)], 0.65, 0.22, 'wood', (2.0, 5.0))
    for a, b, c, d in (((2.0, 3.0, 1.6), (2.8, 0.6, -0.4), (2.4, -1.6, -2.2), (0.6, -3.0, -2.7)), ((2.0, 0.0, 2.0), (2.8, -2.0, 0.4), (2.4, -4.0, -1.6), (0.4, -5.2, -2.6))):
        P.tube([a, b, c, d], 0.7, 0.35, 'woodd', (2.8, 4.6))
    if t == 4 or t == 5:                                                 # a boulder with moss on the shoulder
        P.blob((1.6, 6.4, 0.2), (2.9, 2.0, 2.8), 'stone', 2.6)
        for c, v in P.cells.items():
            if v[0] == 'stone':
                n = vnoise(c[0] / 2.4, c[1] / 2.0, c[2] / 2.4, 131)
                v[1] += 2.4 * (n - 0.5)
                if (c[0], c[1] + 1, c[2]) not in P.cells and n > 0.42:
                    v[0], v[1] = 'moss', v[1] + 0.6
        P.foliage((2.4, 8.4, 0.6), (1.3, 1.0, 1.3), LF, seed=300)
    if t >= 5:
        sap(P, 2, 0.6)
    if t in (6, 7):                                                      # broad leaves lying over the shoulder, tips down
        for n, (y, z) in enumerate(((6.0, -1.4), (6.4, 0.4), (5.8, 2.0))):
            P.tube([(0.8, y, z), (2.6, y + 0.9, z * 1.3), (4.2, y - 2.4, z * 1.6)], 0.55, 0.25, 'wood', (2.4, 4.4))
            for q in range(6):
                f = 0.25 + 0.15 * q
                P.foliage((0.8 + 3.4 * f, y + 2.6 * f * (1 - f) + 0.5 - 2.4 * f * f, z * (1 + 0.6 * f)), (0.9, 0.55, 1.25 - 0.1 * q), LF, seed=310 + n * 6 + q)
    if t >= 7:
        for (y, z), L2 in (((5.4, -1.2), 4.6), ((5.8, 1.2), 5.4), ((-0.8, 0.6), 3.0), ((-2.8, -0.6), 2.4)):
            P.tube([(1.6, y, z), (2.2 + L2 * 0.6, y + L2 * 0.85, z * 1.5)], 1.2, 0.2, 'amber', (1.4, 6.0))
        P.glow_where(lambda p, d, m: A0 + 1 if m == 'amber' and rnd('am', *[int(v / V) // 2 for v in p]) < 0.4 else 0)
    if t >= 8:                                                           # a tree of its own on each shoulder
        P.blob((1.8, 6.2, 0.4), (3.1, 1.8, 2.9), 'wood', 3)
        tree(P, (2.0, 7.0, 0.6), 5.4 if t == 8 else 7.4, 2.9 if t == 8 else 3.5, 1, 330, True)
        for a in range(0, 360, 60):
            P.tube([(1.8 + 1.2 * math.cos(math.radians(a)), 7.4, 0.4 + 1.2 * math.sin(math.radians(a))), (1.8 + 3.0 * math.cos(math.radians(a)), 6.2, 0.4 + 2.8 * math.sin(math.radians(a))),
                    (1.8 + 3.4 * math.cos(math.radians(a)), 4.0, 0.4 + 3.0 * math.sin(math.radians(a)))], 0.55, 0.3, 'woodd', (3.4, 2.4))
    return P


def leg(t):
    P = up(ent.leg(3))
    k = 1 + 0.1 * (t - 4)
    if t != 6:                                                           # rooted; the wanderer pulls them up
        for a in range(0, 360, 45):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            if c < -0.4:
                continue
            e = (2.0 + 1.3 * rnd('rl', a)) * k
            P.tube([(1.6 * c, -2.6, 1.6 * s), (2.6 * c, -4.6, 2.6 * s), ((2.4 + e) * c, -5.7, (2.4 + e) * s)], 0.85, 0.3, 'wood' if a % 90 else 'woodd', (2.4, 4.6))
    else:
        for a in (-60, -5, 50, 115):                                     # stilts of living root, arched like a runner's
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            P.tube([(1.7 * c, 1.6, 1.7 * s), (3.5 * c, 0.2, 3.5 * s), (3.7 * c, -2.8, 3.7 * s), (2.9 * c, -5.7, 2.9 * s)], 0.8, 0.45, 'wood', (2.6, 4.6), rings=3, ring_depth=0.8)
            P.tube([(2.9 * c, -5.6, 2.9 * s), (4.6 * c, -5.8, 4.6 * s)], 0.55, 0.3, 'woodd', (3.0, 4.6))
        P.foliage((1.0, -0.6, 2.8), (1.6, 1.3, 1.0), LF, seed=350)
    P.foliage((1.0, 1.4, 0.0), (1.7, 1.3, 2.4), ('moss', 'moss', 'lf') if t < 6 else LF, seed=352)
    if t >= 5:
        sap(P, 2, 0.6)
    if t >= 7:
        P.tube([(1.8, 0.4, -0.8), (3.4, 2.6, -1.6)], 0.95, 0.2, 'amber', (1.6, 6.0))
        P.tube([(0.6, -0.4, -2.0), (0.8, 1.4, -3.8)], 0.85, 0.2, 'amber', (1.6, 6.0))
        P.glow_where(lambda p, d, m: A0 + 1 if m == 'amber' and rnd('am', *[int(v / V) // 2 for v in p]) < 0.4 else 0)
    return P


def lianas(t):
    """What carries him: live vines swinging from the shoulders and the antlers, never a wing."""
    out = []
    for n, (x, y, z, L) in enumerate(((6.6, 27.0, 1.8, 13.0), (4.6, 26.0, 3.2, 17.0), (7.0, 26.2, -1.6, 9.0))[:2 if t == 6 else 3]):
        for s in (1, -1):
            P = free('cipo')
            for q in range(int(L / V)):
                f = q * V / L
                c = P.cell((0.7 * math.sin(3.1 * f + n) * s, -q * V, 0.9 * f * f + 0.6 * math.sin(4 * f + n)))
                for a, b in ((0, 0), (1, 0), (0, 1)) if f < 0.7 else ((0, 0),):
                    P.put((c[0] + a, c[1], c[2] + b), 'woodd' if (q // 3) % 2 else 'wood', 3.6)
                if q % 4 == 1:
                    P.foliage((c[0] * V + (0.8 if q % 8 == 1 else -0.8), c[1] * V, c[2] * V), (0.85, 0.6, 0.8), LF, seed=500 + 40 * n + q)
            P.blob((0.7 * math.sin(3.1 + n) * s, -L, 0.9 + 0.6 * math.sin(4 + n)), (0.75, 0.9, 0.75), 'bloom' if t < 7 else 'amber', 4.6)
            out.append((P, T(x * s, y, z), 'z', (0.05 + 0.008 * n) * s, 0.10))
    return out


def drift(t):
    P = free('deriva')
    for n in range(26):
        a, r, y = 360 * rnd('da', n), 11 + 8 * rnd('dr', n), 34 * rnd('dy', n) - 14
        x, z, _ = polar(r, a)
        m = 'bloom' if n % 4 == 0 else LF[n % 3]
        P.box(round(x * 2) / 2, round(y * 2) / 2, round(z * 2) / 2, round(x * 2) / 2 + 1.0, round(y * 2) / 2 + 0.5, round(z * 2) / 2 + (1.5 if n % 2 else 1.0), m, 4.0)
    return [(P, T(0, 18, 0), 'y', 0.011, 0.0)]


# ------------------------------------------------------------------------------------------------ manifestation
def avatar():
    """Avatar da Floresta, at half size and drawn twice as large: a walking grove leaning on its fists."""
    P = free('avatar')
    P.tube([(0, 7.6, 1.8), (0, 11.6, 1.0), (0, 16.6, -0.6)], 3.6, 5.6, 'wood', (3, 3), flat=(1.05, 1, 0.85))          # trunk
    P.blob((0, 17.6, 0.2), (6.6, 4.4, 4.6), 'wood', 3)
    for s in (1, -1):
        P.tube([(2.2 * s, 8.4, 1.6), (3.6 * s, 5.2, 1.0), (3.6 * s, 1.0, 1.8)], 2.4, 1.9, 'wood', (3, 3))               # legs
        P.blob((7.0 * s, 18.6, -0.4), (3.0, 3.0, 3.2), 'wood', 3)
        P.tube([(7.4 * s, 18.0, -0.6), (10.2 * s, 14.0, -1.6), (10.6 * s, 9.6, -3.6), (9.6 * s, 3.8, -5.6)], 2.5, 2.2, 'wood', (3, 3))   # arms down to the ground
        P.blob((9.4 * s, 2.6, -6.2), (2.6, 2.3, 2.8), 'wood', 3)
        for dx, dz in ((-1.6, -2.0), (0.0, -2.5), (1.6, -1.8), (-2.2, 0.4)):
            P.tube([((9.4 + dx) * s, 2.6, -6.2 + dz), ((9.4 + dx * 1.5) * s, 1.8, -6.2 + dz * 1.7), ((9.4 + dx * 1.6) * s, 0.4, -6.2 + dz * 2.0)], 0.9, 0.35, 'wood', (3, 3))
        for a in range(-150, 180, 45):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            P.tube([((3.6 + 1.4 * c) * s, 1.8, 1.8 + 1.4 * q), ((3.6 + 2.6 * c) * s, 0.8, 1.8 + 2.6 * q), ((3.6 + 4.0 * c) * s, 0.35, 1.8 + 4.0 * q)], 0.8, 0.25, 'wood', (3, 3))
    P.blob((0, 20.4, -3.6), (3.2, 3.2, 3.0), 'wood', 3)                   # head sunk between the shoulders
    woody(P, 9)
    # face: a mask of silver wood, hollow eyes, moss for a beard
    face = {}
    for c in P.cells:
        x, y, z = P.centre(c)
        if z < -3 and math.hypot(x / 3.1, (y - 20.4) / 3.1) < 1 and (c[:2] not in face or c[2] < face[c[:2]][2]):
            face[c[:2]] = c
    for c in face.values():
        x, y, _ = P.centre(c)
        ax = abs(x)
        if math.hypot((ax - 1.45) / 0.95, (y - 20.9 - 0.3 * (ax - 1.45)) / 0.75) < 1:
            P.cells[c][:2] = ['thorn', 0.0]
            P.decals += [(c, d, 3) for d in ((0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0)) if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in P.cells]
        elif ax < 1.5 and 18.4 < y < 19.1:
            P.cells[c][:2] = ['thorn', 0.0]
            P.decals.append((c, (0, 0, -1), 1))
        else:
            P.cells[c][:2] = ['silverw', 3.4 + (0.8 if c[0] % 2 else -0.8)]
            P.put((c[0], c[1], c[2] - 1), 'silverw', 3.8 + (0.7 if c[0] % 2 else -0.7) + 0.2 * (y - 20)) if ax < 0.6 and 19.2 < y < 22.6 else None
    for s in (1, -1):
        P.tube([(0.5 * s, 21.6, -7.0), (1.8 * s, 22.2, -6.8), (3.2 * s, 23.0, -5.4)], 0.65, 0.3, 'silverw', (4.4, 4.0))
    for n in range(-5, 6):
        e = 6.0 * (1 - 0.5 * abs(n) / 5) * (0.8 + 0.4 * rnd('ab', n))
        P.tube([(n * 0.55, 18.2, -6.2 + 0.06 * n * n), (n * 0.55, 17.4 - e * 0.4, -7.0), (n * 0.42, 17.6 - e, -6.4)], 0.55, 0.22, 'moss' if n % 3 else 'lf', (2.4 + 1.2 * (n % 2), 5.0))
    # the heart of amber in a hollow of the chest
    front = {}
    for c in P.cells:
        x, y, z = P.centre(c)
        if z < 0 and P.cells[c][0] in ('wood', 'woodd', 'moss') and math.hypot(x / 2.0, (y - 12.0) / 2.6) < 1 and (c[:2] not in front or c[2] < front[c[:2]][2]):
            front[c[:2]] = c
    for c in front.values():
        x, y, _ = P.centre(c)
        d = math.hypot(x / 2.0, (y - 12.0) / 2.6)
        P.cells[c][:2] = ['amber', 6 - 3 * d]
        P.decals.append((c, (0, 0, -1), A0 + (3 if d < 0.55 else 2 if d < 0.85 else 1)))
    P.glow_where(lambda p, d, m: 2 if m == 'woodd' and d[1] == 0 and abs(vnoise(p[0] / 2.2, p[1] / 3.4, p[2] / 2.2, 132) - 0.5) < 0.028 else 0)
    # the grove on the back and the shoulders
    def crown(x, y, z, r, seed, trunk=None):
        if trunk:
            P.tube([trunk, ((trunk[0] + x) / 2 + 0.5, (trunk[1] + y) / 2, (trunk[2] + z) / 2), (x, y, z)], 1.4, 0.7, 'wood', (2.0, 4.0), rings=6)
        for k, (dx, dy, dz, q) in enumerate(((0, 0.5, 0, 1.0), (0.9, -0.2, 0.3, 0.72), (-0.9, -0.1, 0.2, 0.72), (0.1, -0.3, -0.9, 0.68), (-0.1, -0.2, 0.9, 0.7), (0.4, 0.8, 0.2, 0.6))):
            P.foliage((x + dx * r, y + dy * r, z + dz * r), (r * q, r * q * 0.66, r * q), LF, seed=seed + k)
    for s in (1, -1):
        crown(9.0 * s, 28.6, 1.0, 4.6, 400 + 10 * s, (7.4 * s, 20.6, 0.2))
        crown(14.2 * s, 22.4, 0.4, 2.8, 420 + 10 * s, (8.8 * s, 19.4, 0.0))
        P.foliage((10.8 * s, 9.6, -4.0), (3.0, 1.2, 2.6), LF, seed=470 + s)
        P.tube([(2.0 * s, 22.8, -2.8), (3.6 * s, 26.0, -3.0), (6.0 * s, 28.4, -4.4), (6.4 * s, 31.4, -5.2)], 1.0, 0.3, 'wood', (2.0, 5.0), rings=6)       # its own antlers
        P.tube([(3.4 * s, 25.6, -3.0), (3.0 * s, 28.2, -5.0), (3.6 * s, 30.4, -6.0)], 0.7, 0.25, 'wood', (2.0, 5.0))
    crown(0, 32.4, 4.0, 5.6, 440, (0, 20.8, 2.2))
    crown(-3.4, 26.4, 6.8, 3.4, 450, (-1.4, 19.4, 3.4))
    crown(4.4, 25.2, 6.4, 3.0, 460, (2.0, 18.4, 3.6))
    for n in range(22):
        a, r = 360 * rnd('fb', n), 5.0 * rnd('fc', n)
        cx, cy, cz = ((0, 35.0, 4.0), (9.0, 30.6, 1.0), (-9.0, 30.6, 1.0))[n % 3]
        x, z, _ = polar(r, a)
        P.blob((cx + x, cy - 0.06 * r * r, cz + z), 0.7, 'bloom', 4.8)
    for x, y, z, L in ((7.0, 25.0, -2.6, 3.0), (-7.4, 25.0, -2.4, 4.0), (12.6, 24.8, 0.6, 5.0), (-12.8, 24.4, 0.8, 3.6), (-2.6, 28.4, -0.8, 1.6), (3.0, 28.0, -0.8, 1.4), (15.6, 20.4, 0.4, 3.0), (-15.6, 20.4, 0.4, 3.4)):
        for q in range(int(L / 0.9)):
            P.blob((x, y - 0.9 * q, z), (0.4, 0.5, 0.4), LF[q % 3], 3.4)
        P.blob((x, y - L - 0.3, z), (0.8, 0.95, 0.8), 'amber', 5.0)
    P.glow_where(lambda p, d, m: A0 + 2 if m == 'amber' and p[1] > 14 else 0)
    for (x, y, z), r in (((-5.4, 21.4, -2.2), 1.3), ((6.0, 21.6, 1.6), 1.6), ((10.8, 12.0, -1.4), 1.2), ((-3.6, 6.6, -1.4), 1.2)):
        P.blob((x, y, z), (r, r * 0.8, r), 'stone', 3.2)
    D = free('deriva')
    for n in range(30):
        a, r, y = 360 * rnd('va', n), 15 + 8 * rnd('vr', n), 34 * rnd('vy', n) + 1
        x, z, _ = polar(r, a)
        q = [round(v * 2) / 2 for v in (x, y, z)]
        D.box(*q, q[0] + 0.5 + 0.5 * (n % 2), q[1] + 0.5, q[2] + 1.0, 'bloom' if n % 4 == 0 else LF[n % 3], 4.0)
    M = Sc(2.0)
    return [(P, M, 'y', 0.0, 0.0), (D, M, 'y', 0.008, 0.0)]


def form(t):
    if t == 'M':
        return {'parts': {}, 'tail': None, 'moves': avatar(), 'skin': 0}
    a, l = arm(t), leg(t)
    return {'parts': {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l')}, 'tail': None,
            'moves': (lianas(t) if t >= 6 else []) + (drift(t) if t == 9 else []), 'skin': 1}


if __name__ == '__main__':
    cli('ent_beyond')
