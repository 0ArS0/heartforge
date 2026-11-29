"""Dracônico, volcanic lineage: the whole look as voxel sculptures (1 voxel = 0.5 px), one set per evolution stage
(0 Escamado, 1 Despertar, 2 Ascendente, 3 Ancestral). Per bone: 'hug' = scales lying on the skin (hidden under armour),
'out' = horns, spikes, fins, claws (always drawn), 'glow' = the furnace showing through. The tail is a chain of segments.
usage: python drac_vox.py <mod assets dir | -> [preview.png]"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxlib import Part, V, NB6, hx, vnoise, rnd  # noqa: E402

RAMPS = {
    'obs': [hx(c) for c in ('#0e0c0f', '#17141a', '#221d24', '#2e2830', '#3d353d', '#51474e', '#6b5f64')],     # basalt
    'red': [hx(c) for c in ('#200a0b', '#34100f', '#4b1713', '#662118', '#84301d', '#a34424', '#c05f2c')],     # ember scale
    'cop': [hx(c) for c in ('#3a1a10', '#532515', '#70331a', '#8f4520', '#ad5b29', '#c87535', '#e09248')],     # copper
    'brz': [hx(c) for c in ('#33241a', '#4a3423', '#64472d', '#80603a', '#9d7b49', '#b9975c', '#d6b678')],     # belly scutes
    'horn': [hx(c) for c in ('#151112', '#221b1b', '#352a27', '#4f3f37', '#72604f', '#9c8a70', '#cdbd9c')],    # horn / bone
    'claw': [hx(c) for c in ('#0b0909', '#141011', '#1f191a', '#2e2526', '#453a38', '#6a5d55', '#988a7a')],
}
GLOW = [hx(c) for c in ('#c8340a', '#f0620f', '#ff9a22', '#ffd46a')]


def band(v, lo, hi, s=1.0):
    return max(0.0, min(1.0, min(v - lo, hi - v) / s + 0.5))


def scale_mat(seed, warm=None):
    """Basalt at the heart of a patch, ember-red and copper towards its edge (the young scales) and where warm(p) says."""
    def f(p, m, r):
        core = max(0.0, min(1.0, (m - 0.5) / 0.45))
        sc = (0.42 * vnoise(p[0] / 2.6 + 3.1, p[1] / 2.6, p[2] / 2.6 + 9.7, seed) + 0.25 * (1 - core) + 0.15 * r
              + (warm(p) if warm else 0.0))
        return 'obs' if sc < 0.47 else 'red' if sc < 0.64 else 'cop'
    return f


def sym(fn):
    fn(1)
    fn(-1)


def mx(pts, s):
    return [(p[0] * s, p[1], p[2]) for p in pts]


# ---------------------------------------------------------------------------------------------------------- head
HORN = {
    0: ([(2.6, 3.6, 0.8), (3.0, 4.9, 1.3), (3.2, 5.7, 2.0)], 0.95, 0.35, 0),
    1: ([(2.6, 3.6, 0.8), (3.3, 5.4, 1.6), (3.9, 6.8, 3.4), (3.9, 7.6, 5.2)], 1.1, 0.3, 3),
    2: ([(2.6, 3.5, 0.6), (3.5, 5.6, 1.6), (4.3, 7.3, 3.8), (4.3, 8.5, 6.4), (3.9, 10.0, 8.0)], 1.3, 0.3, 5),
    3: ([(2.6, 3.5, 0.6), (3.7, 5.8, 1.6), (4.7, 7.8, 4.0), (4.7, 9.2, 7.2), (4.1, 11.2, 9.2)], 1.45, 0.3, 6),
}


def head(t):
    P = Part('head', (4, 4, 4))

    def m(x, y, z):
        ax, v = abs(x), 0.0
        if ax > 3.9:
            v = max(v, band(y, -1.2, 2.6) * band(z, -2.6, 1.0, 1.2))
            if t >= 1:
                v = max(v, band(y, -2.6, 3.6) * band(z, -3.2, 3.2, 1.2))
            if t >= 2:
                v = max(v, band(y, -4, 4, 0.5) * band(z, -3.0, 4, 1.0))
            if t >= 3:
                v = max(v, band(z, -3.4, 4, 0.6))
        if z > 3.9:
            v = max(v, band(y, -4, -1.5) * band(ax, 0, 2.5))
            if t >= 1:
                v = max(v, band(y, -4, 1.5, 1.2) * band(ax, 0, 3.4))
            if t >= 2:
                v = 1.0
        if y > 3.9:
            if t >= 1:
                v = max(v, band(z, 1.5, 4, 1.2) * band(ax, 1.5, 4))
            if t >= 2:
                v = max(v, band(z, -0.5, 4, 1.2))
            if t >= 3:
                v = max(v, band(z, -2.6, 4, 1.0))
        if z < -3.9:
            v = max(v, band(y, -3.4, -1.6, 0.3) * band(ax, 3.1, 4, 0.3))          # a few scales on the cheekbones
            if t >= 1:
                v = max(v, band(y, -3.6, -1.4, 0.4) * band(ax, 2.6, 4, 0.5) * 0.9)
            if t >= 2:
                v = max(v, band(y, 2.6, 4, 0.5) * 0.95)
            if t >= 3:
                v = max(v, band(y, -4, -2.6, 0.4) * band(ax, 1.8, 4, 0.6))
        return v * (0.72 + 0.56 * vnoise(x / 2.0 + 7, y / 2.0, z / 2.0, 1))

    P.hug(m, scale_mat(1, lambda p: 0.18 * band(abs(p[0]), 0, 1.2, 0.6) * (p[2] > 0 or p[1] > 3.9)), faces='fbrlt',
          thick=(lambda p, m_, r: 2 if (t >= 2 and (p[2] > 3.9 or (abs(p[0]) > 3.9 and p[2] > -1))) else 1))
    P.fill_edges()

    if t >= 1:                                                           # brow ridges, slanting down to the nose
        def brow(s):
            x0, x1 = (0.5, 2.0) if s > 0 else (-2.0, -0.5)
            P.box(x0, 0.5, -4.5, x1, 1.5, -4.0, 'obs', 2.6, 'hug')
            x0, x1 = (2.0, 4.5) if s > 0 else (-4.5, -2.0)
            P.box(x0, 1.0, -4.5, x1, 2.0, -4.0, 'obs', 3.2, 'hug')
            if t >= 2:
                x0, x1 = (2.5, 4.5) if s > 0 else (-4.5, -2.5)
                P.box(x0, 1.5, -5.0, x1, 2.5, -4.0, 'obs', 4.0, 'hug')
            if t >= 3:
                P.tube(mx([(3.9, 2.3, -4.3), (4.5, 3.3, -3.4), (4.7, 4.3, -2.2)], s), 0.55, 0.2, 'horn', (2.5, 5.5))
        sym(brow)
        lv = t
        P.glow_skin('f', 1, -1, 3, 0, lv)                                # embers in the eyes
        P.glow_skin('f', -3, -1, -1, 0, lv)

    pts, r0, r1, rings = HORN[t]
    sym(lambda s: P.tube(mx(pts, s), r0, r1, 'horn', (1.2, 6.0), rings=rings, rpow=0.85))
    if t == 2:
        sym(lambda s: P.tube(mx([(4.0, 0.6, 1.6), (4.9, 0.5, 2.8), (5.2, 0.9, 3.9)], s), 0.7, 0.25, 'horn', (1.8, 5.5)))
        sym(lambda s: P.tube(mx([(4.0, -2.8, 1.2), (4.8, -3.0, 2.4)], s), 0.55, 0.2, 'horn', (2.0, 5.0)))
    if t == 3:
        sym(lambda s: P.tube(mx([(4.0, 0.6, 1.4), (5.2, 0.3, 3.0), (5.8, 0.8, 5.2), (5.6, 1.9, 6.8)], s), 0.9, 0.25, 'horn',
                             (1.5, 6.0), rings=3))
        sym(lambda s: P.tube(mx([(4.0, -2.8, 1.0), (5.0, -3.1, 2.6), (5.3, -2.8, 3.8)], s), 0.65, 0.2, 'horn', (2.0, 5.5)))
        sym(lambda s: P.tube(mx([(3.9, -3.6, -0.6), (4.7, -4.0, 0.6)], s), 0.5, 0.2, 'horn', (2.0, 5.0)))

    crest = {1: [((0, 0.6, 4), (0, -1.0, 4), (0, -0.9, 4.9))],
             2: [((0, 4, 0.2), (0, 4, 1.8), (0, 5.2, 2.2)), ((0, 4, 2.0), (0, 4, 3.8), (0, 5.6, 4.4)),
                 ((0, 3.6, 4), (0, 1.6, 4), (0, 1.8, 5.4)), ((0, 1.2, 4), (0, -0.6, 4), (0, -0.6, 5.0))],
             3: [((0, 4, -1.4), (0, 4, 0.4), (0, 5.4, 0.9)), ((0, 4, 0.6), (0, 4, 2.4), (0, 6.2, 3.2)),
                 ((0, 4, 2.4), (0, 4, 4.0), (0, 6.2, 5.2)), ((0, 3.8, 4), (0, 1.8, 4), (0, 2.0, 6.0)),
                 ((0, 1.4, 4), (0, -0.6, 4), (0, -0.6, 5.6)), ((0, -1.2, 4), (0, -3.2, 4), (0, -3.4, 5.2))]}
    for a, b, tip in crest.get(t, ()):
        P.plate(a, b, tip, 1.0, 'red', (1.6, 5.6))
    if t == 3:
        def g(p, d, mat):
            if mat == 'red' and abs(p[0]) < 0.5 and d[0] != 0 and 4.5 <= p[1] < 5.0 and p[2] < 4:
                return 2                                                 # the root of the crest
            if mat == 'horn' and 4.5 <= p[1] < 5.0 and p[2] < 3:
                return 2                                                 # a ring of fire round the root of each horn
            return 0
        P.glow_where(g)
        P.glow_rims(lambda p: 1 if (rnd('hr', p) < 0.3) else 0)
    return P


# ---------------------------------------------------------------------------------------------------------- body
FINS = {
    1: [(4.6, 3.4, (3.6, 3.2)), (2.2, 1.0, (1.2, 3.1)), (-0.4, -1.6, (-1.4, 3.0))],
    2: [(5.4, 3.6, (3.4, 4.2)), (3.2, 1.4, (1.0, 4.4)), (1.0, -0.8, (-1.2, 4.0)), (-1.2, -3.0, (-3.2, 3.7)),
        (-3.4, -5.0, (-5.2, 3.4))],
    3: [(5.6, 3.4, (3.0, 5.0)), (3.2, 1.0, (0.4, 5.4)), (0.8, -1.2, (-1.8, 4.8)), (-1.4, -3.2, (-3.6, 4.2)),
        (-3.4, -5.2, (-5.6, 3.8))],
}


def body(t):
    P = Part('body', (4, 6, 2))

    def m(x, y, z):
        ax, v = abs(x), 0.0
        if z < -1.9:
            v = max(v, band(y, 4.0, 6, 0.8) * band(ax, 2.2, 4, 0.8))
            if t >= 2:                                                   # (the belly scutes are laid over the middle)
                v = max(v, band(ax, 1.2, 4, 0.4) * band(y, -1, 6, 1.2))
            if t >= 3:
                v = max(v, band(ax, 1.2, 4, 0.4))
        if z > 1.9:
            v = max(v, band(y, 3, 6) * band(ax, 0, 2.6), band(y, -6, -3.5) * band(ax, 0, 1.4, 0.8))
            if t >= 1:
                v = max(v, band(ax, 0, 1.6, 0.8), band(y, 2, 6, 1.2))
            if t >= 2:
                v = max(v, band(y, -1, 6, 1.5))
            if t >= 3:
                v = 1.0
        if ax > 3.9:
            if t >= 1:
                v = max(v, band(y, -2.5, 4.5, 1.2))
            if t >= 2:
                v = max(v, band(y, -5, 6))
            if t >= 3:
                v = 1.0
        if y > 5.9 and t >= 1:
            v = max(v, band(ax, 1.8, 4, 0.6))
        return v * (0.72 + 0.56 * vnoise(x / 2.0, y / 2.0 + 5, z / 2.0, 2))

    P.hug(m, scale_mat(2, lambda p: 0.2 * band(abs(p[0]), 0, 1.2, 0.6) * (p[2] > 0)), faces='fbrlt',
          thick=(lambda p, m_, r: 2 if (p[1] < 5.9 and (t >= 3 or (t == 2 and p[2] > 1.9 and p[1] > 0))) else 1))
    if t >= 2:                                                           # paired scutes down the chest and belly
        y0 = 0.4 if t == 2 else -5.8

        def sc(x, y, z):
            return 1.0 if (z < -1.9 and abs(x) < 2.1 and y0 < y < 5.4) else 0.0
        P.hug(sc, 'brz', faces='f', stagger=False, lvl=3.4, thick=(lambda p, m_, r: 2 if (t >= 3 and p[1] > 0.4) else 1))
        f0, f1, lv = (1.5, 4.5, 2) if t == 2 else (-4.5, 5.0, 3)         # the seam opens over the furnace
        for c in [c for c in P.cells if c[0] in (-1, 0) and c[2] < -4 and f0 <= (c[1] + 0.5) * V < f1]:
            del P.cells[c]
        P.glow_skin('f', -0.5, f0, 0.5, f1, lv)
    P.fill_edges()

    for ya, yb, (ty, tz) in FINS.get(t, ()):                             # the dorsal ridge
        P.plate((0, ya, 2), (0, yb, 2), (0, ty, tz), 1.0, 'red', (1.6, 5.8))
    if t >= 1:                                                           # the knuckles the wings grow from
        sym(lambda s: P.blob((1.9 * s, 3.2, 2.5), (0.9, 1.1, 0.8), 'horn', 3.0))
    if t >= 3:
        sym(lambda s: P.tube(mx([(4.0, -4.5, 0.5), (5.2, -4.2, 1.6)], s), 0.5, 0.2, 'horn', (2.0, 5.0)))

        def g(p, d, mat):
            if d == (0, 0, -1) and 0.5 <= abs(p[0]) < 1.5 and p[2] < -2 and 1.0 <= p[1] < 4.5 and int((p[1] + 6) / V) % 3 == 0:
                return 2                                                 # cracks running out from the seam
            if mat == 'red' and abs(p[0]) < 0.5 and d[0] != 0 and 3.0 <= p[2] < 3.5:
                return 2                                                 # heat at the root of the dorsal fins
            return 0
        P.glow_where(g)

        def under(p):                                                    # the furnace under the scales round the chest
            dd = math.dist(p, (0, 2.5, -2))
            if dd < 4.4:
                return 2 if rnd('br', p) < 0.85 else 0
            if dd < 6.5 or (p[2] > 1.9 and abs(p[0]) < 2.4):
                return 1 if rnd('br', p) < 0.55 else 0
            return 1 if rnd('br', p) < 0.18 else 0
        P.glow_rims(under)
    return P


# ---------------------------------------------------------------------------------------------------------- limbs
def arm(t):
    """Right arm: +x is the outer side, the hand is at y = -6."""
    P = Part('arm', (2, 6, 2))

    def m(x, y, z):
        v = 0.0
        if x > 1.9:
            v = max(v, band(y, -4.5, -1.5) * band(z, -1.5, 1.5))
            if t >= 1:
                v = max(v, band(y, -5.5, -0.5), band(y, 3, 6))
            if t >= 2:
                v = 1.0
        if y > 5.9 and t >= 1:
            v = max(v, band(x, -0.5, 2) if t == 1 else 1.0)
        if abs(z) > 1.9:
            if t >= 1 and z > 0:
                v = max(v, band(y, -5, -1) * band(x, 0, 2))
            if t >= 2:
                v = max(v, band(y, -5.6, -0.6, 0.8), band(y, 2.6, 6))
            if t >= 3:
                v = 1.0
        if x < -1.9 and t >= 3:
            v = max(v, band(y, -5.5, -1.5) * 0.9)
        return v * (0.72 + 0.56 * vnoise(x / 2.0 + 11, y / 2.0, z / 2.0, 3))

    P.hug(m, scale_mat(3), faces='fbrlt',
          thick=(lambda p, m_, r: 2 if (p[1] < 5.9 and p[0] > 1.9 and ((t >= 2 and -5.6 < p[1] < -1.0) or (t >= 3 and p[1] > 2.5))) else 1))
    P.fill_edges()

    L = (0.6, 1.0, 1.6, 2.3)[t]
    for x, z in ((-1.25, -1.5), (0.0, -1.6), (1.25, -1.5), (-1.5, 0.4)):   # three fingers and the thumb
        P.tube([(x, -6.0, z), (x, -6.0 - L * 0.7, z - L * 0.15), (x, -6.0 - L, z - L * 0.5)], 0.45, 0.2, 'claw', (2.0, 6.0))
    if t == 2:
        P.tube([(0.8, -0.4, 2.0), (1.0, 0.2, 3.2)], 0.55, 0.2, 'horn', (2.0, 5.5))
        P.tube([(1.4, 6.0, 0.0), (2.2, 7.4, 0.3)], 0.6, 0.2, 'horn', (2.0, 5.5))
    if t == 3:
        P.tube([(0.8, -0.6, 2.0), (1.1, 0.2, 3.4), (1.1, 1.4, 4.4)], 0.7, 0.2, 'horn', (1.8, 6.0))
        P.tube([(1.3, 6.0, 0.2), (2.4, 7.6, 0.6), (2.9, 8.6, 1.4)], 0.75, 0.2, 'horn', (1.8, 6.0))
        P.tube([(1.2, 6.0, -1.3), (2.1, 7.1, -1.7)], 0.5, 0.2, 'horn', (2.0, 5.5))
        P.tube([(1.2, 6.0, 1.5), (2.1, 7.0, 2.3)], 0.5, 0.2, 'horn', (2.0, 5.5))
        P.plate((2.5, -1.4, 0.8), (2.5, -2.8, 0.8), (4.0, -1.4, 1.9), 0.9, 'red', (1.8, 5.6))
        P.plate((2.5, -3.2, 0.8), (2.5, -4.6, 0.8), (3.8, -3.4, 1.9), 0.9, 'red', (1.8, 5.6))
        P.glow_rims(lambda p: 1 if rnd('ar', p) < (0.5 if p[1] < -1.0 else 0.2) else 0)
    return P


def leg(t):
    """Right leg: +x is the outer side, the foot is at y = -6."""
    P = Part('leg', (2, 6, 2))

    def m(x, y, z):
        v = 0.0
        if x > 1.9:
            v = max(v, band(y, -4.5, -2, 0.8) * band(z, -1, 1.5))
            if t >= 1:
                v = max(v, band(y, -5.5, -0.5))
            if t >= 2:
                v = max(v, band(y, -6, 2))
            if t >= 3:
                v = 1.0
        if z < -1.9:
            if t >= 1:
                v = max(v, band(y, -5, -1.5) * band(x, 0, 2))
            if t >= 2:
                v = max(v, band(y, -6, 0.8, 0.8))
            if t >= 3:
                v = max(v, band(y, -6, 4, 1.2))
        if z > 1.9:
            if t >= 2:
                v = max(v, band(y, -5.5, -1) * band(x, -0.5, 2))
            if t >= 3:
                v = max(v, band(y, -6, 1.5))
        if x < -1.9 and t >= 3:
            v = max(v, band(y, -5.5, -2, 0.8) * 0.9)
        return v * (0.72 + 0.56 * vnoise(x / 2.0 + 17, y / 2.0, z / 2.0, 4))

    def th(p, m_, r):
        if p[2] < -1.9 and ((t >= 2 and -0.4 < p[1] < 1.2) or (t >= 3 and -5.0 < p[1] < -1.2)):
            return 2
        return 1

    P.hug(m, scale_mat(4), faces='fbrl', thick=th)
    P.fill_edges()
    if t >= 1:
        L = (0, 0.6, 1.0, 1.5)[t]
        for x in (-1.2, 0.0, 1.2):
            P.tube([(x, -5.5, -2.0), (x, -5.7, -2.0 - L * 0.6), (x, -5.95, -2.0 - L)], 0.45, 0.2, 'claw', (2.0, 6.0), layer='hug')
    if t >= 2:
        P.plate((0, -1.2, 2), (0, -2.6, 2), (0, -2.5, 3.0 + 0.4 * (t - 2)), 1.0, 'red', (1.8, 5.6))
    if t == 3:
        P.tube([(0, -5.0, 2.0), (0, -4.6, 3.2)], 0.5, 0.2, 'claw', (2.0, 6.0), layer='hug')
        P.tube([(0, 0.6, -2.4), (0, 1.6, -3.4)], 0.55, 0.2, 'horn', (2.0, 5.5))
        P.plate((0, -3.0, 2), (0, -4.4, 2), (0, -4.3, 3.2), 1.0, 'red', (1.8, 5.6))
        P.glow_rims(lambda p: 1 if rnd('lr', p) < 0.35 else 0)
    return P


# ---------------------------------------------------------------------------------------------------------- tail
TAIL = {0: (4, 2.0, 0.9, 2.6), 1: (6, 2.1, 0.75, 2.8), 2: (8, 2.2, 0.65, 3.0), 3: (9, 2.3, 0.65, 3.1)}   # n, r0, r1, seg length
TAIL_BASE = (0.0, -4.4, 1.6)        # on the body bone, px from its centre


def tail(t):
    n, ra, rb, L = TAIL[t]
    segs = []
    for k in range(n):
        P = Part('tail%d' % k, (0, 0, 0))
        r0 = ra + (rb - ra) * k / n
        r1 = ra + (rb - ra) * (k + 1) / n
        got = P.tube([(0, 0, -0.5), (0, 0, L * 0.5), (0, 0, L + 0.35)], r0, r1, 'obs', (3, 3), rpow=1.0)
        for c in got:
            x, y, z = P.centre(c)
            r = r0 + (r1 - r0) * max(0.0, min(1.0, z / L))
            zi = int(math.floor((z + 100 + (0.75 if int(math.floor(x / 1.0)) % 2 else 0)) / V))
            edge = 1.0 if zi % 3 == 2 else -1.1 if zi % 3 == 0 else 0.0
            if y < -0.42 * r:                                            # scutes underneath
                zb = int(math.floor((z + 100) / V))
                P.cells[c] = ['brz', 3.2 + (0.9 if zb % 3 == 2 else -1.0 if zb % 3 == 0 else 0.0), 'out']
            else:
                sc = (0.42 * vnoise(x / 2.6, (z + k * L) / 3.0, y / 2.6, 5) + 0.15 * rnd('tl', k, zi // 3, int(math.floor(x)))
                      + 0.16 * band(abs(x), 0, 0.6, 0.4) * (y > 0) + 0.04)
                P.cells[c] = ['obs' if sc < 0.5 else 'red' if sc < 0.64 else 'cop', 3.0 + edge, 'out']
        if t >= 1 and k < n - 1:                                         # the dorsal ridge carries on down the tail
            h = (0, 0.8, 1.4, 1.9)[t] * (1.0 - 0.55 * k / n)
            P.plate((0, r0 * 0.7, 0.2), (0, r1 * 0.7, L * 0.72), (0, r1 + h, L * 0.98), 1.0, 'red', (1.6, 5.8))
        if k == n - 1:
            if t == 1:
                P.tube([(0, 0, L - 0.3), (0, 0.15, L + 2.6)], r1, 0.15, 'horn', (2.0, 6.0))
            if t == 2:
                P.tube([(0, 0, L - 0.3), (0, 0.2, L + 3.0)], r1, 0.15, 'horn', (2.0, 6.0))
                for s in (1, -1):
                    P.tube([(s * r1 * 0.6, 0.1, L * 0.35), (s * (r1 + 1.9), 0.7, L * 0.35 + 1.5)], 0.5, 0.15, 'horn', (2.0, 6.0))
                    P.tube([(s * r1 * 0.6, 0.1, L * 0.85), (s * (r1 + 1.4), 0.6, L * 0.85 + 1.3)], 0.45, 0.15, 'horn', (2.0, 6.0))
            if t == 3:                                                   # a blade like a spearhead
                P.tube([(0, 0, L - 0.3), (0, 0.1, L + 6.6)], r1 + 0.15, 0.15, 'horn', (1.8, 6.0))
                P.plate((0, 0.2, L - 0.6), (0, 0.2, L + 4.6), (0, 3.6, L + 2.2), 1.0, 'red', (1.6, 5.8))
                P.plate((0, -0.2, L - 0.6), (0, -0.2, L + 4.4), (0, -3.0, L + 2.0), 1.0, 'red', (1.6, 5.8))
                P.glow_where(lambda p, d, mat: 2 if (mat == 'red' and d[0] != 0 and p[2] > L and 1.0 <= abs(p[1]) < 1.5) else 0)
        if t == 3 and k < n - 1:
            P.glow_where(lambda p, d, mat, r1=r1: 1 if (mat == 'red' and d[0] != 0 and r1 + 0.1 < p[1] < r1 + 0.6) else 0)
        segs.append(P)
    return segs


def tail_angles(n, k, age=0.0, swing=0.0, speed=0.0):
    """Rotation of tail segment k (radians, x then y then z): the same sums the game does (client.DraconicClient)."""
    sp = max(0.0, min(1.0, speed * 1.4))
    tt = age / 20.0
    b0 = -1.0 if k == 0 else 0.10 + 0.012 * k
    l0 = 0.55 if k == 0 else -0.04
    rx = -(b0 + sp * l0 + math.sin(tt * 2.1 - k * 0.5) * 0.03 * (1 - sp) + math.sin(swing * 0.6662 - k * 0.4) * 0.05 * sp)
    ry = (math.sin(tt * 1.3 - k * 0.55) * (0.04 + 0.012 * k) * (1 - sp * 0.5)
          + math.sin(swing * 0.6662 - k * 0.6) * (0.06 + 0.02 * k) * sp)
    rz = math.sin(tt * 1.3 - k * 0.55) * 0.02 * k / n
    return rx, ry, rz


def build(t):
    a, l = arm(t), leg(t)
    return {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l'),
            'tail': tail(t)}


# ---------------------------------------------------------------------------------------------------------- export
QUAD = {
    (1, 0, 0): [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
    (-1, 0, 0): [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)],
    (0, 1, 0): [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
    (0, -1, 0): [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
    (0, 0, 1): [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
    (0, 0, -1): [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)],
}
PUSH = 0.06     # glowing films sit this far (px) proud of the face they light


def quads(faces, push=0.0):
    """[(4 corners in px, normal, colour)]: neighbouring faces of one colour in one plane are merged into rectangles."""
    groups = {}
    for c, d, col in faces:
        fa = [a for a in range(3) if d[a] != 0][0]
        groups.setdefault((d, c[fa], col), set()).add(c)
    out = []
    for (d, plane, col), cells in groups.items():
        fa = [a for a in range(3) if d[a] != 0][0]
        a0, a1 = [a for a in range(3) if a != fa]
        left = {(c[a0], c[a1]) for c in cells}
        while left:
            u0, v0 = min(left)
            w = 1
            while (u0 + w, v0) in left:
                w += 1
            h = 1
            while all((u0 + i, v0 + h) in left for i in range(w)):
                h += 1
            for i in range(w):
                for j in range(h):
                    left.discard((u0 + i, v0 + j))
            corners = []
            for q in QUAD[d]:
                p = [0.0, 0.0, 0.0]
                p[a0] = (u0 + q[a0] * w) * V
                p[a1] = (v0 + q[a1] * h) * V
                p[fa] = (plane + q[fa]) * V + d[fa] * push
                corners.append(tuple(p))
            out.append((corners, d, col))
    return out


def export(assets):
    mdir = os.path.join(assets, 'models/item/drac')
    os.makedirs(mdir, exist_ok=True)
    for f in os.listdir(mdir):
        os.remove(os.path.join(mdir, f))
    pal, gpal = [], []
    for ramp in RAMPS.values():
        pal += [c for c in ramp if c not in pal]
    gpal += GLOW
    names, info = [], {}

    def write(name, qs, palette, tex, mtl):
        if not qs:
            return
        with open(os.path.join(mdir, name + '.obj'), 'w') as f:
            f.write('mtllib %s.mtl\nusemtl %s\no %s\n' % (mtl, mtl, name))
            vi, vl = {}, []
            for corners, d, col in qs:
                for v in corners:
                    if v not in vi:
                        vi[v] = len(vl) + 1
                        vl.append(v)
            for v in vl:
                f.write('v %.5f %.5f %.5f\n' % (v[0] / 16, v[1] / 16, v[2] / 16))
            for i in range(len(palette)):
                f.write('vt %.5f %.5f\n' % (((i % 16) * 4 + 2) / 64, 1 - ((i // 16) * 4 + 2) / 64))
            for d in NB6:
                f.write('vn %d %d %d\n' % d)
            for corners, d, col in qs:
                f.write('f ' + ' '.join('%d/%d/%d' % (vi[v], palette.index(col) + 1, NB6.index(d) + 1) for v in corners) + '\n')
        json.dump({'loader': 'neoforge:obj', 'model': 'comamigos_balance:models/item/drac/%s.obj' % name, 'flip_v': True,
                   'automatic_culling': False, 'textures': {mtl: 'comamigos_balance:item/' + tex, 'particle': 'comamigos_balance:item/' + tex}},
                  open(os.path.join(mdir, name + '.json'), 'w'))
        names.append(name)

    for t in range(4):
        parts = build(t)
        for bone in ('head', 'body', 'arm_r', 'arm_l', 'leg_r', 'leg_l'):
            P = parts[bone]
            write('%s_%d_hug' % (bone, t), quads(P.faces('hug', RAMPS)), pal, 'drac_drac', 'drac')
            write('%s_%d_out' % (bone, t), quads(P.faces('out', RAMPS)), pal, 'drac_drac', 'drac')
            write('%s_%d_glow' % (bone, t), quads(P.glow_faces(GLOW), PUSH), gpal, 'drac_glow', 'glow')
        for k, P in enumerate(parts['tail']):
            write('tail_%d_%d' % (t, k), quads(P.faces('out', RAMPS)), pal, 'drac_drac', 'drac')
            write('tail_%d_%d_glow' % (t, k), quads(P.glow_faces(GLOW), PUSH), gpal, 'drac_glow', 'glow')
        info[str(t)] = {'segments': TAIL[t][0], 'length': TAIL[t][3]}
    open(os.path.join(mdir, 'drac.mtl'), 'w').write('newmtl drac\nKd 1 1 1\nmap_Kd #drac\n')
    open(os.path.join(mdir, 'glow.mtl'), 'w').write('newmtl glow\nKd 1 1 1\nmap_Kd #glow\n')
    from PIL import Image
    for palette, tex in ((pal, 'drac_drac'), (gpal, 'drac_glow')):
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        for i, col in enumerate(palette):
            for yy in range(4):
                for xx in range(4):
                    img.putpixel(((i % 16) * 4 + xx, (i // 16) * 4 + yy), col + (255,))
        img.save(os.path.join(assets, 'textures/item/%s.png' % tex))
    json.dump({'models': names, 'tail': info, 'tail_base': TAIL_BASE},
              open(os.path.join(assets, 'drac_manifest.json'), 'w'), indent=0)
    return names


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        ns = export(sys.argv[1])
        print(len(ns), 'models')
