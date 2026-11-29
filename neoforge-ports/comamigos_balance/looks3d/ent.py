"""Ent, the walking wood: bark growing over the skin, branch antlers, a mantle of leaves, roots, thorns, and the forest
mask. Stages 0-3; the leaves change colour with the Ent's water (variants _l0 dry .. _l3 lush); the mask is an extra
piece shown while he is in a forest.
usage: python ent.py <mod assets dir | -> [preview dir]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vox2 import P2, band, sym, mx, hx, vnoise, rnd, V  # noqa: E402
import look  # noqa: E402


def R(*cs):
    return [hx(c) for c in cs]


BASE = {
    'wood': R('#1e150d', '#2f2114', '#44301d', '#5a4128', '#735534', '#8c6b43', '#a68256'),
    'woodd': R('#120c07', '#1d140c', '#2b1e12', '#3a291a', '#4b3622', '#5d442c', '#705338'),
    'moss': R('#16210e', '#223214', '#30461b', '#415c24', '#55742f', '#6c8d3c', '#86a54e'),
    'thorn': R('#0d0907', '#17100c', '#231813', '#33231b', '#463126', '#5c4233', '#755644'),
    'shroom': R('#5a1f18', '#7c2a1e', '#a13a26', '#c2553a', '#d9805e', '#ebb596', '#f7e3cf'),
}
LEAVES = {
    3: {'lf': R('#143a12', '#1d5218', '#286b1f', '#368428', '#4a9d34', '#66b547', '#8ccc63'),
        'lfl': R('#2c5c16', '#3c7a1d', '#4f9626', '#67ae33', '#84c446', '#a4d761', '#c4e887'),
        'lfd': R('#0b260e', '#103512', '#164517', '#1e561d', '#286824', '#347b2d', '#449038'),
        'bloom': R('#7a2a52', '#a03a6c', '#c45288', '#de74a6', '#eea0c4', '#f7c8dd', '#fdeaf2')},
    2: {'lf': R('#2a3d10', '#3c5516', '#516e1c', '#688725', '#829f31', '#9eb643', '#bccd62'),
        'lfl': R('#4a5a14', '#647619', '#809220', '#9cab2c', '#b7c33f', '#cfd85c', '#e3e986'),
        'lfd': R('#1c2a0c', '#283a10', '#364c15', '#465f1b', '#587223', '#6b852c', '#809938'),
        'bloom': R('#6e3a52', '#8e5069', '#ad6a83', '#c6889d', '#dba9b9', '#eac9d2', '#f6e7ea')},
    1: {'lf': R('#4a2a0c', '#693b0e', '#8a4f12', '#aa6617', '#c8811f', '#dd9f33', '#ecbf58'),
        'lfl': R('#6b3a0c', '#8f5010', '#b26a15', '#d0871d', '#e5a52d', '#f2c14c', '#f9db7c'),
        'lfd': R('#33190a', '#48240c', '#5f300f', '#783e13', '#924e18', '#aa611f', '#c07729'),
        'bloom': R('#4a3414', '#63461a', '#7d5a22', '#98702c', '#b2893c', '#c9a455', '#dec07a')},
    0: {'lf': R('#2a1f14', '#3a2b1b', '#4c3923', '#5f482c', '#735837', '#886a44', '#9d7e54'),
        'lfl': R('#3d2f1c', '#524026', '#685231', '#7f653e', '#96794d', '#ac8e5f', '#c1a476'),
        'lfd': R('#1c140d', '#281d13', '#35271a', '#433221', '#523e2a', '#614a33', '#71583d'),
        'bloom': R('#33291f', '#463829', '#594834', '#6d5940', '#816b4e', '#957e5e', '#a99270')},
}
VARIANTS = {'_l%d' % h: dict(BASE, **LEAVES[h]) for h in range(4)}
RAMPS = VARIANTS['_l3']
GLOW = R('#3a8a1a', '#6cc82c', '#a8f04a', '#e0ff9a')
LF = ('lfd', 'lf', 'lfl')


def barkmat(seed, moss=0.12):
    def f(p, r):
        n = vnoise(p[0] / 2.2 + 5, p[1] / 3.5, p[2] / 2.2 + 2, 80 + seed)
        if n * 0.6 + r * 0.4 < moss and p[1] > -5:
            return 'moss'
        return 'wood' if n * 0.5 + r * 0.5 > 0.42 else 'woodd'
    return f


def branch(P, pts, r0, r1, tuft=None, seed=0, layer='out'):
    P.tube(pts, r0, r1, 'wood', (2.0, 4.6), rings=max(2, int(len(pts) * 1.5)), ring_depth=0.8, layer=layer)
    if tuft:
        P.foliage(pts[-1], tuft, LF, layer, seed)


def antler(P, s, t):
    b = [(2.8, 4.0, -0.2), (3.6, 5.6, 0.2), (4.6, 7.2, 0.4), (5.0, 8.8, 0.0), (4.8, 10.4, -0.6), (4.2, 11.8, -0.8)]
    n = (3, 4, 5, 6)[t]
    r0 = (0.75, 0.9, 1.05, 1.2)[t]
    P.tube(mx(b[:n], s), r0, 0.4, 'wood', (2.0, 4.6), rings=n * 2, ring_depth=0.8)
    P.foliage((b[n - 1][0] * s, b[n - 1][1] + 0.6, b[n - 1][2]), 1.3 + 0.15 * t, LF, seed=10 + int(s))
    if t >= 1:                                                           # tines: outward, then one forward, one back
        branch(P, mx([b[2], (b[2][0] + 1.5, b[2][1] + 0.8, b[2][2] + 0.2), (b[2][0] + 2.4, b[2][1] + 2.0, b[2][2])], s),
               0.55, 0.3, 1.0 + 0.1 * t, seed=20 + int(s))
    if t >= 2:
        branch(P, mx([b[3], (b[3][0] - 0.2, b[3][1] + 0.6, b[3][2] - 1.4), (b[3][0] - 0.2, b[3][1] + 1.8, b[3][2] - 2.2)], s),
               0.5, 0.3, 1.0, seed=30 + int(s))
    if t >= 3:
        branch(P, mx([b[1], (b[1][0] + 1.2, b[1][1] + 0.2, b[1][2] + 1.2), (b[1][0] + 2.0, b[1][1] + 1.0, b[1][2] + 2.2)], s),
               0.5, 0.3, 0.95, seed=40 + int(s))
        branch(P, mx([b[4], (b[4][0] + 1.3, b[4][1] + 0.9, b[4][2] + 0.6), (b[4][0] + 1.9, b[4][1] + 2.1, b[4][2] + 0.8)], s),
               0.45, 0.3, 0.9, seed=50 + int(s))


def head(t):
    P = P2('head', (4, 4, 4))

    def m(x, y, z):
        ax, v = abs(x), 0.0
        if ax > 3.9:
            v = max(v, band(y, -1, 3) * band(z, -1.5, 2.5, 1.2))
            if t >= 1:
                v = max(v, band(y, -3, 4) * band(z, -2.5, 4, 1.2))
            if t >= 2:
                v = max(v, band(z, -3.2, 4, 0.8))
        if z > 3.9:
            v = max(v, band(y, -4, -1) * band(ax, 0, 2.5))
            if t >= 1:
                v = max(v, band(y, -4, 2, 1.2))
            if t >= 2:
                v = 1.0
        if y > 3.9:
            if t >= 2:
                v = max(v, band(z, 0, 4, 1.2))
            if t >= 3:
                v = max(v, band(z, -2.4, 4, 1.0))
        if z < -3.9 and t >= 3:
            v = max(v, band(y, 2.8, 4, 0.5), band(y, -4, -2.6, 0.4) * band(ax, 2.2, 4, 0.5))
        return v * (0.75 + 0.5 * vnoise(x / 2.0 + 2, y / 2.0, z / 2.0, 81))

    P.bark(m, barkmat(1, 0.1 + 0.03 * t), faces='fbrlt', seed=1)
    P.fill_edges()
    sym(lambda s: antler(P, s, t))
    spots = [((-2.6, 4.6, -1.8), 1.3), ((1.2, 4.7, 2.4), 1.5), ((-2.8, 3.2, 3.4), 1.2), ((3.0, 2.8, 3.2), 1.15),
             ((0.4, 4.9, -0.4), 1.4), ((-0.6, 4.4, 3.6), 1.3)]
    for k, (at, sz) in enumerate(spots[:2 + t + (1 if t == 3 else 0)]):   # leaves for hair
        P.foliage(at, (sz, sz * 0.75, sz), LF, seed=60 + k)
    if t >= 2:                                                           # blossom in the crown
        for k, at in enumerate([(-2.2, 5.5, -1.4), (1.6, 5.9, 2.0), (0.6, 5.9, -0.6)][:t]):
            P.blob(at, 0.55, 'bloom', 4.5)
    if t >= 1:                                                           # eyes like sap in the dark of a hollow
        lv = min(3, t)
        P.glow_skin('f', 1.5, -1, 2.5, 0, lv)
        P.glow_skin('f', -2.5, -1, -1.5, 0, lv)
    return P


def mask():
    """The forest mask: planks of old wood over the face only, a tall middle plank, a stepped brow over two hollows
    with green fire in them, moss dripping; held on by branches round the head."""
    P = P2('head', (4, 4, 4))
    P.box(-4.5, -4.0, -5.0, 4.5, 4.5, -4.0, 'woodd', 2.2)                # the dark backing
    for s in (1, -1):
        def X(a, b):
            return (a, b) if s > 0 else (-b, -a)
        x0, x1 = X(1.0, 2.5)
        P.box(x0, -4.5, -5.5, x1, 4.5, -5.0, 'wood', 3.6)                 # inner plank
        x0, x1 = X(2.5, 4.5)
        P.box(x0, -3.5, -5.5, x1, 4.0, -5.0, 'wood', 2.8)                 # outer plank (shorter)
        x0, x1 = X(1.0, 3.5)
        for c in [c for c in list(P.cells) if x0 <= (c[0] + 0.5) * V < x1 and -1.5 <= (c[1] + 0.5) * V < 0.5]:
            del P.cells[c]                                               # the socket, right through to the face
        P.box(x0, -1.5, -4.5, x1, 0.5, -4.0, 'thorn', 0.0)
        x0, x1 = X(1.0, 2.5)
        P.box(x0, 0.5, -6.0, x1, 1.5, -5.0, 'woodd', 3.4)                 # brow: low by the nose...
        x0, x1 = X(2.5, 4.5)
        P.box(x0, 1.0, -6.0, x1, 2.0, -5.0, 'woodd', 4.0)                 # ...rising to the temple
        x0, x1 = X(1.0, 3.5)
        P.box(x0, -3.0, -6.0, x1, -1.5, -5.5, 'wood', 4.4)                # cheek
        x0, x1 = X(1.0, 2.0)
        P.box(x0, -4.5, -6.0, x1, -3.0, -5.5, 'woodd', 3.2)               # jaw
        x0, x1 = X(4.0, 5.0)
        P.box(x0, 1.0, -5.0, x1, 2.0, 5.0, 'wood', 3.0)                   # the branch that ties it on
    P.box(-1.0, -5.0, -6.0, 1.0, 7.0, -5.0, 'wood', 4.2)                  # middle plank, standing above the head
    P.box(-0.5, -5.0, -6.5, 0.5, 5.5, -6.0, 'wood', 5.0)
    P.box(-5.0, 1.0, 4.0, 5.0, 2.0, 5.0, 'wood', 2.6)
    P.box(-0.5, 4.0, -5.0, 0.5, 5.0, 5.0, 'wood', 3.2)
    P.box(-0.5, 1.5, 4.0, 0.5, 4.5, 5.0, 'wood', 2.8)
    for at, r in (((0, 7.0, -5.4), (1.2, 0.6, 0.8)), ((-3.4, 4.2, -5.2), (1.0, 0.5, 0.6)), ((3.2, 2.2, -5.9), (0.9, 0.4, 0.5)),
                  ((1.8, -2.0, -5.9), (0.4, 0.9, 0.3)), ((-2.6, -1.9, -5.7), (0.35, 0.7, 0.3)), ((-0.2, -5.2, -5.9), (0.5, 0.5, 0.3))):
        P.blob(at, r, 'moss', 3.4)
    P.glow_where(lambda p, d, mat: 3 if (mat == 'thorn' and d == (0, 0, -1) and 1.5 <= abs(p[0]) < 3.0 and -1.0 <= p[1] < 0.0) else 0)
    return P


def body(t):
    P = P2('body', (4, 6, 2))

    def m(x, y, z):
        ax, v = abs(x), 0.0
        if z > 1.9:
            v = max(v, band(y, 2, 6) * band(ax, 0, 2.5), band(ax, 0, 1.0, 0.6))
            if t >= 1:
                v = max(v, band(y, -1, 6, 1.5))
            if t >= 2:
                v = 1.0
        if z < -1.9:
            if t >= 1:
                v = max(v, band(y, -6, -3.2, 0.8) * band(ax, 1.5, 4))
            if t >= 2:
                v = max(v, band(y, -6, 0.5, 1.0))
            if t >= 3:
                v = 1.0
        if ax > 3.9:
            if t >= 1:
                v = max(v, band(y, -4, 2, 1.2))
            if t >= 2:
                v = 1.0
        return v * (0.75 + 0.5 * vnoise(x / 2.0, y / 2.0 + 5, z / 2.0, 82))

    P.bark(m, barkmat(2, 0.1 + 0.04 * t), seed=2, thick=(lambda p, r: 2 if (t >= 3 and r > 0.72) else 1))
    P.fill_edges()
    if t >= 2:                                                           # a belt of roots
        P.box(-4.5, -4.5, -2.5, 4.5, -3.5, 2.5, 'woodd', 3.4, 'hug')
        for k, x in enumerate((-3.0, -0.6, 2.2)):
            P.box(x, -5.0, -3.0, x + 1.0, -3.5, -2.5, 'wood', 4.4 - 0.4 * k, 'hug')
    # mantle of leaves: a collar, the shoulders, ragged drapes down the chest and back; longer at each stage
    g = (0.55, 0.75, 0.95, 1.15)[t]
    P.foliage((0, 5.2, -2.4), (3.6, 1.1, 0.9), LF, seed=70)
    P.foliage((0, 5.2, 2.4), (3.6, 1.2, 0.9), LF, seed=71)
    for k, (x, ln) in enumerate([(-3.4, 2.6), (-2.0, 4.0), (-0.6, 2.2), (0.8, 4.6), (2.2, 3.0), (3.4, 3.8)]):
        P.foliage((x, 4.6 - ln * g * 0.5, -2.5), (0.8, ln * g * 0.55, 0.55), LF, seed=72 + k)
        P.foliage((x, 4.8 - ln * g * 0.45, 2.5), (0.8, ln * g * 0.5, 0.55), LF, seed=80 + k)
    if t >= 1:
        sym(lambda s: branch(P, mx([(2.6, 6.0, 0.4), (3.2, 7.2, 0.6), (3.4, 8.2 + 0.3 * t, 0.2)], s), 0.5, 0.3, 0.9, seed=90 + int(s)))
    if t >= 2:
        for at in ((-2.2, 4.6, -3.0), (1.6, 3.4, -3.0), (2.8, 5.0, 2.9))[:t]:
            P.blob(at, 0.55, 'bloom', 4.5)
    if t >= 3:                                                           # thorns, and brackets of fungus up one flank
        for x, y in ((-2.6, 0.6), (2.2, -0.8), (-1.0, -2.0), (2.8, 1.6)):
            P.tube([(x, y, -2.4), (x * 1.08, y + 0.3, -3.6)], 0.42, 0.15, 'thorn', (2.0, 6.0), layer='hug')
        for k, y in enumerate((1.8, 0.0, -1.6)):
            P.blob((-4.6, y, 0.6 - 0.5 * k), (0.9, 0.35, 1.0), 'shroom', 3.6)
        sym(lambda s: P.tube(mx([(3.0, 2.0, 2.2), (3.8, 3.0, 3.4)], s), 0.45, 0.15, 'thorn', (2.0, 6.0)))
    return P


def arm(t):
    P = P2('arm', (2, 6, 2))

    def m(x, y, z):
        v = 0.0
        if x > 1.9:
            v = max(v, band(y, -5, -2) * band(z, -1.5, 1.5))
            if t >= 1:
                v = max(v, band(y, -6, -0.5))
            if t >= 2:
                v = max(v, band(y, -6, 2.5))
            if t >= 3:
                v = 1.0
        if abs(z) > 1.9:
            if t >= 1:
                v = max(v, band(y, -6, -2) * band(x, -0.5, 2))
            if t >= 2:
                v = max(v, band(y, -6, -0.5, 0.8))
            if t >= 3:
                v = max(v, band(y, -6, 3.5, 1.2))
        if x < -1.9 and t >= 3:
            v = max(v, band(y, -6, -2.5, 0.8))
        return v * (0.75 + 0.5 * vnoise(x / 2.0 + 11, y / 2.0, z / 2.0, 83))

    P.bark(m, barkmat(3, 0.08 + 0.03 * t), seed=3)
    P.fill_edges()
    L = (0.5, 0.8, 1.1, 1.5)[t]
    for x, z in ((-1.25, -1.5), (0.0, -1.6), (1.25, -1.5)):               # twig fingers
        P.tube([(x, -6.0, z), (x, -6.0 - L, z - L * 0.3)], 0.42, 0.2, 'woodd', (2.0, 5.0))
    P.foliage((1.0, 5.6, 0.0), (1.9, 1.0 + 0.15 * t, 2.2), LF, seed=95)    # the mantle over the shoulder
    if t >= 1:
        P.foliage((2.2, 4.2 - 0.3 * t, 0.2), (0.7, 1.2 + 0.4 * t, 1.6), LF, seed=96)
    if t >= 2:
        branch(P, [(1.2, 0.0, 2.0), (1.6, 0.8, 3.0), (1.6, 2.0, 3.6)], 0.45, 0.3, 0.8, seed=97)
    if t >= 3:
        for y in (-1.6, -3.4):
            P.tube([(2.0, y, 0.2), (3.2, y + 0.5, 0.8)], 0.42, 0.15, 'thorn', (2.0, 6.0))
    return P


def leg(t):
    P = P2('leg', (2, 6, 2))

    def m(x, y, z):
        v = 0.0
        if x > 1.9:
            if t >= 1:
                v = max(v, band(y, -6, -1.5))
            if t >= 2:
                v = max(v, band(y, -6, 2))
            if t >= 3:
                v = 1.0
        if abs(z) > 1.9:
            if t >= 1 and z < 0:
                v = max(v, band(y, -6, -2.5) * band(x, 0, 2))
            if t >= 2:
                v = max(v, band(y, -6, 0.5, 0.8))
            if t >= 3:
                v = max(v, band(y, -6, 4, 1.2))
        if x < -1.9 and t >= 3:
            v = max(v, band(y, -6, -2, 0.8))
        return v * (0.75 + 0.5 * vnoise(x / 2.0 + 17, y / 2.0, z / 2.0, 84))

    P.bark(m, barkmat(4, 0.14 + 0.04 * t), seed=4)
    P.fill_edges()
    if t >= 2:                                                           # roots gripping the foot
        for (x, z), (dx, dz) in (((-1.4, -2.0), (-0.5, -1.4)), ((0.6, -2.0), (0.3, -1.7)), ((2.0, 0.4), (1.2, 0.3)),
                                 ((0.0, 2.0), (0.0, 1.2)))[:2 + t]:
            P.tube([(x, -4.4, z), (x + dx * 0.5, -5.4, z + dz * 0.6), (x + dx, -5.9, z + dz)], 0.5, 0.25, 'woodd', (2.0, 5.0), layer='hug')
    if t >= 3:
        P.foliage((2.3, 0.4, 0.0), (0.6, 1.0, 1.4), ('moss', 'moss', 'lf'), 'hug', seed=99)
    return P


def build(t):
    a, l = arm(t), leg(t)
    return {'head': head(t), 'head@mask': mask(), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l,
            'leg_l': l.mirrored('leg_l')}


if __name__ == '__main__':
    builds = {str(t): build(t) for t in range(4)}
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        print(look.export_look(sys.argv[1], 'ent', builds, RAMPS, GLOW, None, VARIANTS), 'models')
    if len(sys.argv) > 2:
        shots = [look.scene(builds[str(t)], RAMPS, GLOW) for t in range(4)]
        look.sheets(sys.argv[2], 'ent', shots, ['0  base', '1  Evoluido', '2  Ascendido', '3  Apice'])
        from PIL import Image
        row = [look.DP.render(look.scene(builds['3'], VARIANTS['_l%d' % h], GLOW, extras=('mask',) if h == 3 else ()), 205, 12,
                              (470, 560), 10.5, centre=(0, 20, 3)) for h in (0, 1, 2, 3)]
        im = Image.new('RGB', (470 * 4, 560))
        for i, r in enumerate(row):
            im.paste(r, (470 * i, 0))
        im.save(os.path.join(sys.argv[2], 'ent_agua.png'))
        q = look.scene(builds['2'], RAMPS, GLOW, extras=('mask',))
        im = Image.new('RGB', (1000, 620))
        im.paste(look.DP.render(q, 205, 10, (500, 620), 24, centre=(0, 27, 1)), (0, 0))
        im.paste(look.DP.render(q, 250, 8, (500, 620), 24, centre=(0, 27, 1)), (500, 0))
        im.save(os.path.join(sys.argv[2], 'ent_mascara.png'))
