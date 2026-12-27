"""Dracônico past the Ancestral: one form per era, and the Encarnação Primordial (M).
4 Dragão da Montanha  rock on the shoulders, heavier horns, a mace of stone on the tail
5 Senhor das Brasas   the breastplate opens over the core, cracks down the arms, the jaw lit from inside
6 Soberano dos Céus   the tail becomes a rudder
7 Coração de Magma    tempered scales, vents on the back, molten seams
8 Dragão Arcaico      branching horns, a crown of plates, great shoulder scales, half a dragon's jaw
9 Dragão Primordial   the whole head of a dragon, a mane of horn
The wings of every stage are in drac_wings.py.
usage: python drac_beyond.py <preview dir> [stages e.g. 459M]"""
import math

import drac_wings
from beyond import (P2, V, T, R, Sc, BODY, cli, cut, free, look, pair, repaint, rnd, scaly, up, vnoise, wing)
from vox2 import hx, mx, sym

DV = look.DV
RAMPS = dict(DV.RAMPS)
RAMPS.update({
    'rock': [hx(c) for c in ('#1c1b1c', '#2b2a2a', '#3d3b3a', '#524e4a', '#69635c', '#827a70', '#9d9486')],
    'temp': [hx(c) for c in ('#0c0f16', '#141a24', '#1f2734', '#2e3847', '#434f5e', '#62707d', '#8b98a2')],     # tempered in lava
    'mem': [hx(c) for c in ('#1c0809', '#2e0d0d', '#451411', '#5f1d15', '#7c2a1a', '#9a3c20', '#b8542a')],
    'mag': [hx(c) for c in ('#4a0f06', '#7a1c06', '#b23206', '#e0540c', '#f7801a', '#ffae38', '#ffdc7c')],
    'ivory': [hx(c) for c in ('#2f2720', '#4c4033', '#71614c', '#97846a', '#bca98a', '#dccdaf', '#f3e9d2')],
})
GLOW = DV.GLOW
FACE = {'M': (0, 40, -28)}
NAMES = {4: 'Dragão da Montanha', 5: 'Senhor das Brasas', 6: 'Soberano dos Céus', 7: 'Coração de Magma', 8: 'Dragão Arcaico',
         9: 'Dragão Primordial', 'M': 'Encarnação Primordial'}


def bone(t):
    return 'ivory' if t >= 8 else 'horn'


def snout(P, L, w, full):
    """The muzzle of a dragon over the lower face: L px long. full: the upper jaw is there as well."""
    for i in range(-9, 9):
        for j in range(-10, 1):
            for k in range(-9 - int(L / V), -8):
                x, y, z = (i + 0.5) * V, (j + 0.5) * V, (k + 0.5) * V
                f = (-4.0 - z) / L                                       # 0 at the face, 1 at the tip
                half = w * (1 - 0.42 * f ** 1.4)
                lower = y < -2.6
                if lower:
                    top, low = -2.9, -4.7 + 0.9 * f
                    if abs(x) < half - 0.35 and low < y < top and f < 0.9:
                        P.put((i, j, k), 'temp' if f < 0.8 else bone(8), 2.4 + (rnd('sn', i // 2, k // 3) - 0.5) * 1.6, 'hug')
                elif full:
                    top = -0.4 - 1.0 * f ** 1.6 + (0.45 if f > 0.8 else 0)
                    if abs(x) < half and -2.3 < y < top:
                        ridge = abs(x) < 0.6 and y > top - 0.6
                        P.put((i, j, k), 'red' if ridge else 'temp', 3.1 + (0.9 if ridge else 0) + (rnd('su', i // 2, j // 2, k // 3) - 0.5) * 1.8, 'hug')
    n = int(L / 0.9)
    for q in range(n):                                                   # teeth, long ones by the tip
        z = -4.4 - q * 0.9
        f = (-4.0 - z) / L
        half = (w * (1 - 0.42 * f ** 1.4)) - 0.45
        big = 1.3 if q in (n - 1, n - 2) else 0.75
        sym(lambda s: P.tube([(half * s, -2.3, z), (half * s, -2.3 - big, z)] if full else [(half * s, -3.2, z), (half * s, -3.2 + big, z)], 0.36, 0.15, 'ivory', (4.0, 6.0), layer='hug'))
    if full:
        sym(lambda s: P.blob((w * 0.42 * s, -1.3, -3.9 - L), (0.5, 0.45, 0.5), 'mag', 4.6, 'hug'))
        P.glow_where(lambda p, d, m: 3 if m == 'mag' and p[2] < -3.9 - L + 0.3 and d[2] < 0 else 0)
    P.glow_where(lambda p, d, m: 3 if d[1] > 0 and p[2] < -4.2 and -3.4 < p[1] < -2.7 and m == 'temp' else 0)     # the fire in the throat


def head(t):
    P = up(DV.head(3))
    h = bone(t)
    if t >= 8:                                                           # clear the old crest: a crown takes its place
        cut(P, lambda p, m: m == 'red' and p[1] > 4.0)
    g = (0, 0.35, 0.35, 0.6, 1.0, 1.5)[t - 4]
    pts = [(2.6, 3.4, 0.4), (4.1, 6.0, 1.2), (5.6 + 0.3 * g, 8.6, 3.8), (5.9 + 0.5 * g, 10.6 + g, 7.4), (5.3 + 0.5 * g, 13.2 + 1.6 * g, 10.0), (4.6 + 0.5 * g, 15.4 + 2.4 * g, 10.8)]
    sym(lambda s: P.tube(mx(pts, s), 1.7 + 0.16 * g, 0.3, h, (0.8, 6.0), rings=8, rpow=0.8))
    sym(lambda s: P.tube(mx([(4.0, 0.6, 1.2), (6.0, 0.2, 3.0), (6.9, 1.2, 5.6), (6.6, 3.0, 7.6)], s), 1.05, 0.25, h, (1.2, 6.0), rings=4))
    if t == 4:                                                           # knuckles of stone over the brow
        for x, z in ((-1.6, -3.0), (0.2, -2.6), (1.8, -3.2), (-0.8, -1.0), (1.2, -0.6)):
            P.blob((x, 4.2, z), (0.9, 0.7, 0.9), 'rock', 3.4, 'hug')
    if t >= 5:                                                           # the jaw glows before the breath
        for s in (1, -1):
            for x, y, lv in ((0.25, -3.25, 3), (0.75, -3.25, 3), (1.25, -3.25, 2), (1.75, -2.75, 2), (2.25, -2.75, 2), (2.75, -2.25, 1), (3.25, -2.25, 1)):
                c = P.cell((x * s, y, -4.25))
                if t < 8:
                    P.put(c, 'obs', 0.0, 'hug')
                    P.decals.append((c, (0, 0, -1), lv))
    if t >= 6:                                                           # fins swept back along the cheeks: they cut the wind
        for k, (y, L) in enumerate(((1.8, 4.6), (-0.4, 5.4), (-2.4, 4.0))):
            sym(lambda s: P.plate((4.1 * s, y + 0.9, 0.6), (4.1 * s, y - 0.8, 0.8), ((5.6 + 0.4 * k) * s, y + 0.5, 0.8 + L), 0.9, 'red', (1.6, 5.8)))
    if t >= 7:
        P.glow_where(lambda p, d, m: 2 if m == h and p[1] > (11.6 + 2.6 * g) and rnd('ht', *[int(v / V) // 2 for v in p]) < 0.75 else 0)
    if t >= 8:
        sym(lambda s: P.tube(mx([(5.5, 8.4, 3.6), (8.0, 9.6, 3.6), (9.4, 12.4, 4.4)], s), 0.95, 0.2, h, (1.6, 6.0), rings=3))   # antlered horns
        sym(lambda s: P.tube(mx([(5.9, 10.8, 7.2), (8.2, 12.8, 8.8), (8.8, 15.6, 10.4)], s), 0.8, 0.2, h, (1.8, 6.0), rings=3))
        sym(lambda s: P.tube(mx([(5.0, 7.2, 2.4), (4.4, 9.4, 0.8), (4.6, 11.4, 0.2)], s), 0.7, 0.2, h, (2.0, 6.0)))
        for x, y, z, w in ((0, 9.6, -2.6, 1.3), (2.0, 8.4, -2.2, 1.1), (-2.0, 8.4, -2.2, 1.1), (3.6, 7.0, -1.2, 0.9), (-3.6, 7.0, -1.2, 0.9)):   # the crown
            P.plate((x - w, 3.8, -3.6 + abs(x) * 0.35), (x + w, 3.8, -3.6 + abs(x) * 0.35), (x * 1.15, y + (1.4 if t == 9 else 0), z), 1.0, 'temp', (1.8, 5.8))
        P.glow_where(lambda p, d, m: 2 if m == 'temp' and d[2] < 0 and 4.4 <= p[1] < 5.0 else 0)
        snout(P, 3.2 if t == 8 else 5.6, 3.6 if t == 8 else 3.9, t == 9)
        if t == 9:                                                       # nothing of the old face is left around the eyes
            for i in range(-8, 8):
                for j in range(-6, 8):
                    ridge = abs(i + 0.5) < 2 and j > -1
                    P.put((i, j, -9), 'red' if ridge else 'temp', 2.6 + (0.9 if ridge else 0.6 * ((j + i // 2) % 3 == 0) - 0.4) + (rnd('fc', i // 2, j // 2) - 0.5) * 1.4, 'hug', over=False)
        for s in (1, -1):                                                # eyes: the light spills past the lids
            for x, y, lv in ((0.75, -0.25, 3), (1.25, -0.75, 3), (1.75, -0.75, 3), (2.25, -0.25, 3), (1.25, -0.25, 3), (1.75, -0.25, 3), (2.75, -0.25, 3), (2.75, 0.25, 3), (3.25, 0.25, 3), (3.75, 0.75, 2)):
                c = P.cell((x * s, y, -4.25))
                P.put(c, 'obs', 0.0, 'hug')
                P.decals.append((c, (0, 0, -1), lv))
    if t == 9:                                                           # a mane of horn behind the skull
        for a in range(-70, 71, 20):
            s = math.sin(math.radians(a))
            c = math.cos(math.radians(a))
            P.tube([(3.4 * s, 3.4 * c - 0.6, 3.8), (5.0 * s, 5.0 * c - 0.4, 6.4), (6.4 * s, 6.4 * c - 0.4, 9.6)], 0.85, 0.2, h, (1.2, 6.0), rings=3)
        sym(lambda s: P.tube(mx([(3.8, -3.4, -1.0), (5.4, -4.4, 0.6), (5.8, -4.2, 3.0)], s), 0.8, 0.2, h, (1.6, 6.0)))
        P.tube([(0, -4.2, -5.6), (0, -5.6, -6.0), (0, -7.4, -5.2)], 0.7, 0.2, h, (1.6, 6.0))
    if t >= 7:
        temper(P, 1)
    return P


def temper(P, seed):
    repaint(P, lambda p, m, lay: 'temp' if m == 'obs' or (m == 'red' and lay == 'hug' and vnoise(p[0] / 3, p[1] / 3, p[2] / 3, 90 + seed) > 0.42) else None)


def body(t):
    P = up(DV.body(3))
    h = bone(t)
    if t >= 4:                                                           # the ridge: slabs of rock at first, blades later
        for k, y in enumerate((5.2, 2.6, 0.0, -2.6, -4.8)):
            tall = (3.0, 3.6, 3.2, 2.6, 2.0)[k] * (1 + 0.12 * (t - 4)) + 2.2
            P.plate((0, y + 1.4, 2), (0, y - 1.4, 2), (0, y - 0.4, 2.2 + tall), 1.6 if t == 4 else 1.0, 'rock' if t == 4 else 'red', (1.6, 5.8))
            if t in (4, 5):
                sym(lambda s: P.blob((1.7 * s, y, 2.7), (0.9, 1.0, 0.8), 'rock', 3.0 + 0.3 * k, 'hug'))
    if t >= 5:                                                           # plates of the breast, parted over the core
        cut(P, lambda p, m: p[2] < -2 and abs(p[0]) < 2.6 and -1.6 < p[1] < 5.4)
        rad = (0, 1.9, 1.9, 2.3, 2.4, 2.7)[t - 4]
        for i in range(-6, 6):
            for j in range(-3, 11):
                x, y = (i + 0.5) * V, (j + 0.5) * V
                d = math.hypot(x, (y - 2.0) * 0.86)
                if d < rad:
                    P.put((i, j, -5), 'mag', 6.2 - 1.6 * d, 'hug')
                    P.decals.append(((i, j, -5), (0, 0, -1), 3 if d < rad * 0.62 else 2))
                elif d < rad + 0.55:
                    P.put((i, j, -5), 'obs', 0.4, 'hug')
                    P.put((i, j, -6), 'brz', 4.6, 'hug')
        for y, w, dy in ((5.0, 3.9, 0.9), (2.9, 4.3, 0.2), (0.7, 4.1, -0.6), (-1.4, 3.6, -1.0)):
            sym(lambda s: P.plate((3.95 * s, y + 1.1, -2.3), (3.95 * s, y - 1.1, -2.3), ((4.0 - w * 0.62) * s, y + dy * 0.7, -3.5), 1.0, 'temp' if t >= 7 else 'obs', (2.0, 5.6), layer='hug'))
        for a in range(0, 360, 45):                                      # cracks running out from it
            q = [(rad * math.cos(math.radians(a)) * 1.2, 2 + rad * 1.2 * math.sin(math.radians(a)))]
            for n in range(4):
                q.append((q[-1][0] + 0.62 * math.cos(math.radians(a + 40 * (rnd('ck', a, n) - 0.5))), q[-1][1] + 0.62 * math.sin(math.radians(a + 40 * (rnd('ck', a, n) - 0.5)))))
            for x, y in q:
                top = [c for c in P.cells if c[0] == int(math.floor(x / V)) and c[1] == int(math.floor(y / V)) and c[2] < -4]
                if top:
                    P.decals.append((min(top, key=lambda c: c[2]), (0, 0, -1), 2 if t >= 7 else 1))
    if t >= 7:                                                           # vents between the wings and the spine: chimneys of the core
        for y, z in ((4.2, 4.6), (1.0, 4.4), (-2.0, 4.0)):
            sym(lambda s: P.tube(mx([(1.5, y - 1.0, 2.0), (1.6, y, z - 0.8), (1.7, y + 1.2, z + 0.6)], s), 0.8, 0.65, 'temp', (2.0, 4.6), rings=2))
            sym(lambda s: P.blob((1.7 * s, y + 1.4, z + 0.7), (0.6, 0.5, 0.6), 'mag', 5.0))
        P.glow_where(lambda p, d, m: 3 if m == 'mag' and p[2] > 2 else 0)
    if t >= 8:                                                           # fire down the spine; a gorget
        P.glow_where(lambda p, d, m: 2 if m == 'red' and d[0] != 0 and p[2] < 4.4 and p[2] > 2.4 and rnd('sp', int(p[1]), int(p[2] / V)) < 0.62 else 0)
        for x in (-3.2, -1.6, 0.0, 1.6, 3.2):
            P.plate((x - 0.9, 6.0, -2.2), (x + 0.9, 6.0, -2.2), (x * 1.05, 4.2 - 0.3 * (x == 0), -3.6), 0.9, 'temp', (2.4, 5.8), layer='hug')
    if t >= 7:
        temper(P, 2)
    return P


def arm(t):
    P = up(DV.arm(3))
    h = bone(t)
    if t in (4, 5):                                                      # slabs of the mountain on the shoulder
        for (x, y, z), r in (((1.4, 6.0, 0.0), (2.3, 1.5, 2.6)), ((2.7, 4.2, 0.5), (1.5, 1.8, 2.3)), ((0.4, 7.2, 0.8), (1.6, 1.1, 1.8)), ((2.6, 6.4, -1.4), (1.3, 1.1, 1.2))):
            P.blob((x, y, z), r, 'rock', 2.8 + (rnd('rk', x) - 0.5))
        for c, v in P.cells.items():
            if v[0] == 'rock':
                v[1] += 1.6 * (vnoise(c[0] / 2.5, c[1] / 1.5, c[2] / 2.5, 95) - 0.5) - (1.0 if (c[1] + c[0] // 3) % 4 == 0 else 0)
        P.tube([(2.0, 6.6, 0.4), (3.6, 9.0, 1.0), (3.9, 11.4, 2.2)], 1.05, 0.2, h, (1.4, 6.0), rings=4)
        if t == 5:
            P.glow_where(lambda p, d, m: 2 if m == 'rock' and rnd('rg', int(p[0] / V) // 2, int(p[1] / V) + int(p[0] / V) // 3, 0) < 0.9 and (int(math.floor(p[1] / V)) + int(math.floor(p[0] / V)) // 3) % 4 == 0 and d[1] == 0 else 0)
    if t >= 6:                                                           # overlapped scales, larger each time
        k0 = 1.0 + 0.12 * (t - 6)
        for n, (y, out, w, dy) in enumerate(((3.4, 4.0, 2.2, -2.0), (4.8, 4.8, 2.6, -1.0), (6.3, 5.2, 2.6, 0.8))):
            P.plate((0.6, y + 0.4, -w * k0), (0.6, y + 0.4, w * k0), (out * k0, y + dy * 0.7 + (1.4 if t >= 8 else 0), 0.6), 1.3, 'temp' if t >= 7 else 'obs', (2.2 + 0.3 * n, 5.8))
        P.tube([(2.0, 6.6, 0.4), (4.0 * k0, 9.2, 0.8), (4.4 * k0, 11.8 + 0.8 * (t - 6), 2.4)], 1.05, 0.2, h, (1.2, 6.0), rings=4)
    if t >= 8:
        P.tube([(1.2, 6.8, -1.4), (2.2, 9.4, -2.0), (2.4, 11.6, -1.4)], 0.8, 0.2, h, (1.4, 6.0))
        P.tube([(1.2, 6.8, 2.0), (2.4, 9.2, 3.4), (2.4, 11.2, 5.0)], 0.8, 0.2, h, (1.4, 6.0))
    if t >= 5:                                                           # the cracks have reached the hands
        path = [(2.0, 4.5), (0.6, 3.0), (1.1, 1.6), (0.0, 0.4), (0.6, -0.9), (-0.5, -2.2), (0.3, -3.4), (0.0, -5.2)]
        lit = {(int(math.floor((z0 + (z1 - z0) * q / 6) / V)), int(math.floor((y0 + (y1 - y0) * q / 6) / V))) for (z0, y0), (z1, y1) in zip(path, path[1:]) for q in range(7)}
        P.glow_where(lambda p, d, m: (3 if t >= 7 else 2) if d == (1, 0, 0) and p[1] < 4.6 and p[0] < 3.2 and (int(math.floor(p[2] / V)), int(math.floor(p[1] / V))) in lit else 0)
        P.glow_where(lambda p, d, m: 1 if d == (0, 0, -1) and p[1] < 1 and (int(math.floor(-p[0] / V)), int(math.floor(p[1] / V))) in lit else 0)
    if t >= 6:                                                           # claws grow with the hand
        L = 2.6 + 0.4 * (t - 6)
        for x, z in ((-1.25, -1.5), (0.0, -1.8), (1.25, -1.5), (-1.5, 0.6)):
            P.tube([(x, -5.8, z), (x * 1.1, -6.0 - L * 0.7, z - L * 0.25), (x, -6.0 - L, z - L * 0.1)], 0.62, 0.18, 'claw' if t < 8 else 'ivory', (1.2, 6.0))
    if t >= 7:
        temper(P, 3)
    return P


def leg(t):
    P = up(DV.leg(3))
    if t >= 4:
        m = 'rock' if t in (4, 5) else 'temp' if t >= 7 else 'obs'
        P.plate((-1.9, 0.2, -2.4), (1.9, 0.2, -2.4), (0, 3.2, -3.7), 1.2, m, (2.0, 5.8))
        P.plate((-1.9, -2.6, -2.4), (1.9, -2.6, -2.4), (0, 0.2, -3.6), 1.2, m, (2.0, 5.4))
    if t >= 6:                                                           # a hind foot: great toes
        L = 1.6 + 0.35 * (t - 6)
        for x in (-1.5, 0.0, 1.5):
            P.tube([(x, -5.0, -2.0), (x * 1.15, -4.9, -2.4 - L * 0.5), (x * 1.2, -5.7, -2.4 - L)], 0.75, 0.2, 'claw' if t < 8 else 'ivory', (1.2, 6.0), layer='hug')
        P.tube([(0, -3.8, 2.0), (0, -4.2, 3.2), (0, -5.6, 4.2)], 0.65, 0.2, 'claw' if t < 8 else 'ivory', (1.2, 6.0), layer='hug')
    if t >= 7:
        P.glow_where(lambda p, d, m: 2 if d == (1, 0, 0) and p[0] < 3.2 and abs(p[2] - 0.8 * math.sin(p[1] * 1.7)) < 0.3 and p[1] < 3 else 0)
        temper(P, 4)
    if t == 9:
        P.tube([(1.8, -1.0, 0.6), (3.2, 0.2, 1.6), (3.4, 2.0, 2.8)], 0.65, 0.2, 'ivory', (1.6, 6.0))
    return P


def tail(t):
    """More and thicker segments; what ends it changes with the era."""
    n, ra, rb, L = {4: (9, 2.6, 0.9, 3.1), 5: (9, 2.6, 0.9, 3.1), 6: (10, 2.5, 0.75, 3.2), 7: (10, 2.7, 0.8, 3.2), 8: (11, 2.8, 0.85, 3.3), 9: (12, 3.1, 0.9, 3.4)}[t]
    m, h, segs = 'temp' if t >= 7 else 'obs', bone(t), []
    for k in range(n):
        P = P2('tail%d' % k, (0, 0, 0))
        r0, r1 = ra + (rb - ra) * k / n, ra + (rb - ra) * (k + 1) / n
        P.tube([(0, 0, -0.5), (0, 0, L * 0.5), (0, 0, L + 0.35)], r0, r1, 'obs', (3, 3), rpow=1.0)
        for c in list(P.cells):
            x, y, z = P.centre(c)
            zi = int(math.floor((z + 100 + (0.75 if int(math.floor(x)) % 2 else 0)) / V))
            e = 1.0 if zi % 3 == 2 else -1.1 if zi % 3 == 0 else 0.0
            if y < -0.42 * r0:
                P.cells[c] = ['brz', 3.2 + e * 0.8, 'out']
            else:
                q = 0.5 * vnoise(x / 2.6, (z + k * L) / 3, y / 2.6, 5) + 0.3 * rnd('tb', k, zi // 3, int(math.floor(x)))
                P.cells[c] = [m if q < 0.52 else 'red' if q < 0.66 else 'cop', 3.0 + e, 'out']
        if k < n - 1:
            tall = (2.0 + 0.15 * (t - 4)) * (1 - 0.5 * k / n)
            P.plate((0, r0 * 0.7, 0.1), (0, r1 * 0.7, L * 0.8), (0, r1 + tall, L * 1.05), 1.4 if t == 4 else 1.0, 'rock' if t == 4 else 'red', (1.6, 5.8))
            if t >= 8:
                sym(lambda s: P.tube([(r0 * 0.7 * s, 0.3, L * 0.3), ((r0 + 1.4) * s, 0.9, L * 0.9)], 0.5, 0.15, h, (2.0, 6.0)))
            lit = 1 if t < 7 else 2
            P.glow_where(lambda p, d, mt, r1=r1: lit if (mt == 'red' and d[0] != 0 and r1 + 0.1 < p[1] < r1 + (0.6 if t < 8 else 1.2)) else 0)
            if t >= 7:
                P.glow_where(lambda p, d, mt, k=k: 1 if (d[0] != 0 and abs(p[0]) > r1 * 0.75 and abs(p[1] - 0.5 * math.sin((p[2] + k * L) * 1.3)) < 0.3) else 0)
        else:
            if t in (4, 5):                                              # a mace of stone
                P.blob((0, 0, L + 1.6), (2.5, 2.2, 2.6), 'rock', 3.0)
                for c, v in P.cells.items():
                    if v[0] == 'rock':
                        v[1] += 1.8 * (vnoise(c[0] / 2, c[1] / 2, c[2] / 2, 96) - 0.5)
                for x, y, z in ((2.4, 1.0, 0.6), (-2.4, 1.0, 0.6), (1.6, 2.4, 1.8), (-1.6, 2.4, 1.8), (0, 2.6, 0.2), (2.2, -1.2, 2.2), (-2.2, -1.2, 2.2), (0, 0.4, 3.0)):
                    P.tube([(x * 0.6, y * 0.6, L + z), (x * 1.5, y * 1.5, L + z * 1.5)], 0.7, 0.2, h, (1.8, 6.0))
                if t == 5:
                    P.glow_where(lambda p, d, mt: 2 if mt == 'rock' and vnoise(p[0] / 1.4, p[1] / 1.4, p[2] / 1.4, 97) > 0.62 else 0)
            else:                                                        # rudder: two vanes and a blade
                S = 1.0 + 0.16 * (t - 6)
                P.tube([(0, 0, L - 0.3), (0, 0.1, L + 7.0 * S)], r1 + 0.2, 0.15, h, (1.6, 6.0), rings=4)
                sym(lambda s: P.plate((0, 0, L - 2.0), (0, 0, L + 4.6 * S), (6.0 * S * s, 0.6, L + 3.4 * S), 1.0, 'mem', (1.6, 5.4)))
                sym(lambda s: P.tube([(0, 0, L - 1.6), (3.2 * S * s, 0.4, L + 0.8 * S), (6.2 * S * s, 0.7, L + 3.6 * S)], 0.55, 0.2, m, (2.4, 5.0)))
                P.plate((0, 0.2, L - 1.0), (0, 0.2, L + 4.0 * S), (0, 4.2 * S, L + 3.4 * S), 1.0, 'red', (1.6, 5.8))
                P.glow_where(lambda p, d, mt: 2 if mt == 'mem' and d[1] != 0 and abs(math.sin(abs(p[0]) * 1.1 + (p[2] - L) * 0.7)) < 0.2 else 0)
        segs.append(P)
    return segs, {'segments': n, 'length': L, 'base': DV.TAIL_BASE, 'anim': {'base': -1.0, 'curl': 0.10, 'curl_k': 0.012, 'lift': 0.55, 'sway': 1.0}}


# ---------------------------------------------------------------------------------------------- the dragon itself
def dragon():
    """Encarnação Primordial. Sculpted at half size and drawn twice as large: one voxel is one pixel of the skin."""
    P = free('dragao')
    P.tube([(0, 8.4, 8.2), (0, 9.2, 3.0), (0, 9.6, -2.4), (0, 9.8, -6.6)], 3.3, 4.1, 'obs', (3, 3), flat=(0.95, 1.0, 1))
    P.blob((0, 9.2, -4.6), (4.3, 4.6, 4.2), 'obs', 3)
    P.blob((0, 8.6, 7.2), (3.6, 3.7, 3.8), 'obs', 3)
    P.tube([(0, 10.6, -6.4), (0, 14.4, -9.8), (0, 18.6, -10.8), (0, 21.6, -13.0)], 3.0, 1.85, 'obs', (3, 3))
    P.tube([(0, 8.6, 9.0), (0, 7.6, 14.0), (1.2, 5.0, 19.4), (3.6, 3.0, 24.4), (6.4, 2.6, 28.6), (9.4, 3.6, 31.6)], 2.9, 0.5, 'obs', (3, 3), rpow=0.9)
    for s in (1, -1):                                                    # legs: thigh, shank, foot
        P.blob((3.4 * s, 8.4, -4.8), (1.9, 3.0, 2.4), 'obs', 3)
        P.tube([(3.8 * s, 8.0, -4.8), (4.7 * s, 5.0, -3.8), (4.5 * s, 2.2, -5.4), (4.5 * s, 0.9, -6.2)], 1.75, 1.05, 'obs', (3, 3))
        P.blob((3.2 * s, 7.8, 7.4), (2.2, 3.6, 3.1), 'obs', 3)
        P.tube([(3.8 * s, 7.4, 7.0), (4.9 * s, 4.8, 5.0), (4.9 * s, 2.8, 8.2), (4.8 * s, 0.9, 6.8)], 2.1, 1.05, 'obs', (3, 3))
        for z in (-6.8, 6.2):
            P.blob((4.7 * s, 0.8, z), (1.5, 0.8, 1.7), 'obs', 3)
    # the head: skull, muzzle, jaw a little open
    P.blob((0, 22.4, -14.2), (2.5, 2.1, 2.7), 'obs', 3)
    P.tube([(0, 22.1, -15.0), (0, 21.7, -18.2), (0, 21.2, -21.0)], 1.95, 1.15, 'obs', (3, 3), flat=(1, 0.78, 1))
    P.tube([(0, 20.6, -14.6), (0, 19.2, -17.4), (0, 18.6, -20.0)], 1.45, 0.75, 'obs', (3, 3), flat=(1, 0.62, 1))
    belly = lambda p: (abs(p[0]) < 1.9 and ((p[2] > -8 and p[2] < 10 and p[1] < 6.6) or (p[2] <= -8 and p[1] < 19.5 and p[2] < -9.4 - 0.26 * (p[1] - 10) - 1.0 + 0.2 * (p[1] > 17)))) \
        or (p[2] > 10 and p[1] < 7.6 - (p[2] - 10) * 0.36 and p[2] < 24 and p[1] < 6.4)
    scaly(P, ('temp', 'red', 'cop'), 1, belly)

    def deco(s):
        P.tube(mx([(1.5, 23.8, -13.0), (2.7, 26.4, -11.2), (3.6, 28.4, -8.0), (3.5, 31.4, -5.6)], s), 1.05, 0.2, 'ivory', (0.8, 6.0), rings=6)
        P.tube(mx([(3.1, 27.4, -9.6), (4.9, 28.8, -9.4), (5.6, 30.8, -8.8)], s), 0.6, 0.2, 'ivory', (1.8, 6.0))
        P.tube(mx([(2.2, 22.4, -12.6), (3.9, 22.8, -10.6), (4.7, 24.2, -8.2)], s), 0.8, 0.2, 'ivory', (1.2, 6.0), rings=3)
        P.tube(mx([(1.9, 20.8, -12.8), (3.2, 20.2, -11.0), (3.8, 20.6, -9.0)], s), 0.6, 0.2, 'ivory', (1.6, 6.0))
        P.plate((0.7 * s, 24.0, -14.8), (2.3 * s, 23.6, -14.4), (1.9 * s, 24.2, -17.4), 0.9, 'temp', (3.0, 5.4))                # brow
        for z in (-6.8, 6.2):                                            # talons
            for x in (-1.0, 0.0, 1.0):
                P.tube([((4.7 + x) * s, 0.9, z - 1.1), ((4.7 + x * 1.2) * s, 1.0, z - 2.2), ((4.7 + x * 1.25) * s, 0.3, z - 3.1)], 0.45, 0.15, 'ivory', (1.6, 6.0))
            P.tube([(4.7 * s, 0.9, z + 1.2), (4.7 * s, 0.4, z + 2.2)], 0.4, 0.15, 'ivory', (1.6, 6.0))
        for n in range(6):                                               # teeth, both rows
            z = -16.4 - 0.85 * n
            w = 1.5 - 0.13 * n
            P.tube([(w * s, 21.0 - 0.08 * n, z), (w * s, 20.1 - 0.08 * n - 0.5 * (n in (0, 4)), z)], 0.3, 0.1, 'ivory', (4.6, 6.0))
            if n < 5:
                P.tube([((w - 0.2) * s, 19.3 - 0.12 * n, z + 0.4), ((w - 0.2) * s, 20.1 - 0.12 * n, z + 0.4)], 0.28, 0.1, 'ivory', (4.6, 6.0))
        for (x, y, z), (tx, ty, tz) in (((4.3, 6.4, -4.0), (6.4, 8.0, -1.6)), ((4.6, 5.0, 5.6), (6.6, 6.4, 3.6)), ((3.8, 11.0, -5.4), (6.4, 13.2, -3.4)), ((4.0, 8.8, -7.0), (6.2, 9.8, -6.2))):
            P.tube(mx([(x, y, z), ((x + tx) / 2, (y + ty) / 2 + 0.3, (z + tz) / 2), (tx, ty, tz)], s), 0.65, 0.15, 'ivory', (1.4, 6.0))
        for n in range(3):                                               # cheek frill
            P.plate((2.0 * s, 22.6 - n, -12.4), (2.0 * s, 21.6 - n, -12.0), ((4.4 - 0.3 * n) * s, 23.0 - 1.6 * n, -8.6 + 0.4 * n), 0.9, 'red', (1.6, 5.8))
    sym(deco)
    spine = [(0, 24.2, -13.4), (0, 22.8, -10.6), (0, 20.0, -9.0), (0, 16.8, -7.6), (0, 13.8, -4.6), (0, 13.6, -1.0), (0, 12.8, 2.6), (0, 12.0, 6.2), (0, 11.2, 9.6), (0.1, 9.8, 13.0), (0.9, 8.0, 16.4),
             (2.0, 6.0, 20.0), (3.6, 4.7, 23.6), (5.6, 4.0, 27.0)]
    for n, (x, y, z) in enumerate(spine):
        big = 1.9 + 1.6 * math.sin(math.pi * min(1.0, n / 9.0)) - 0.09 * n
        back = (0.2, 0.7) if n < 4 else (0.75, 0.6)
        P.plate((x, y - 0.8 + (0.8 if n < 4 else 0), z - 1.3 if n >= 4 else z - 0.4), (x, y - 0.8 - (1.8 if n < 4 else 0), z + 1.3), (x, y + big * (0.7 if n < 4 else 1.0), z + big * back[0] + (1.4 if n < 4 else 0.4)), 1.0, 'red', (1.6, 5.8))
    P.tube([(9.4, 3.6, 31.6), (11.0, 4.6, 34.4)], 0.6, 0.15, 'ivory', (1.8, 6.0))
    P.plate((8.8, 3.6, 30.4), (10.6, 4.4, 33.4), (12.8, 3.4, 30.6), 0.9, 'mem', (1.8, 5.6))
    P.plate((8.8, 3.6, 30.4), (10.6, 4.4, 33.4), (7.8, 5.2, 34.4), 0.9, 'mem', (1.8, 5.6))
    # the core seen between the plates of the breast, and the fire that climbs the throat to the mouth
    for c in list(P.cells):
        x, y, z = P.centre(c)
        if z < -7.0 and math.hypot(x, (y - 8.6) * 0.8) < 1.8 and y < 12:
            P.cells[c][0], P.cells[c][1] = 'mag', 5.8
    P.glow_where(lambda p, d, m: (3 if math.hypot(p[0], (p[1] - 8.6) * 0.8) < 1.2 else 2) if m == 'mag' else 0)
    P.glow_where(lambda p, d, m: 2 if m == 'brz' and d[2] < 0 and p[2] < -8 and int(math.floor((p[2] - p[1]) / V)) % 3 == 0 and abs(p[0]) < 1.3 else 0)
    P.glow_where(lambda p, d, m: 1 if m == 'temp' and d[0] != 0 and -8 < p[2] < 9 and p[1] > 4 and vnoise(p[1] / 1.5, p[2] / 1.5, 3, 99) > 0.68 else 0)
    P.glow_where(lambda p, d, m: 2 if m == 'red' and d[0] != 0 and abs(p[0]) < 0.6 and rnd('ds', int(p[1]), int(p[2])) < 0.3 else 0)
    P.glow_where(lambda p, d, m: 3 if p[2] < -14.8 and abs(p[0]) < 1.2 and 18.9 < p[1] < 21.2 and d[1] != 0 and m != 'ivory' else 0)          # inside the mouth
    for s in (1, -1):
        for y, z, lv in ((22.75, -16.25, 3), (22.75, -15.75, 3), (22.75, -15.25, 3), (23.25, -15.25, 2), (22.75, -16.75, 2)):    # eyes
            xs = [c for c in P.cells if c[1] == int(y / V) and c[2] == int(math.floor(z / V)) and (c[0] + 0.5) * s > 0]
            if xs:
                c = max(xs, key=lambda c: abs(c[0] + 0.5))
                P.cells[c][0], P.cells[c][1] = 'temp', 0.0
                P.decals.append((c, (s, 0, 0), lv))
        c = max((c for c in P.cells if c[1] == int(21.75 / V) and (c[0] + 0.5) * s > 0 and abs((c[0] + 0.5) * V) < 0.9), key=lambda c: -c[2])
        P.decals.append((c, (0, 0, -1), 3))
    W = wing('asa_dragao', ((7.6, 7.4), (12.4, 15.6)), [(24.0, 25.0), (30.4, 13.4), (27.0, 1.0), (18.4, -6.6)], (1.4, -6.0), ('temp', 'mem', 'red'), r=1.05, camber=8.0, billow=1.2, claw='ivory',
             veins=lambda p, f, d: vnoise(p[0] / 3.4, p[1] / 3.4, 7, 98) * 0.5 + 0.5 * d > 0.6 and abs(math.sin(math.pi * f * 3)) < 0.2)
    M = Sc(2.0)
    return [(P, M, 'y', 0.0, 0.0)] + [(w, m, 'y', v, sw) for w, m, _, v, sw in pair(W, (2.6, 12.4, -3.6), 0.5, lean=0.04, w=0.045, swing=0.12, base=M)]


def form(t):
    if t == 'M':
        return {'parts': {}, 'tail': None, 'moves': dragon(), 'skin': 0}
    a, l = arm(t), leg(t)
    segs, info = tail(t)
    return {'parts': {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l'), 'tail': segs},
            'tail': info, 'moves': drac_wings.wings(t), 'skin': 1}


if __name__ == '__main__':
    cli('drac_beyond')
