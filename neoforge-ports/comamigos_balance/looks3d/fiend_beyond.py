"""Demon past the Ápice: one form per era, and the Manifestação Primordial (M).
4 Guardião das Brasas   the sanctuary goes with him: braziers of bone burning on the shoulders
5 Senhor do Pacto       the pact written in fire: runes down the arms, sealed strips at the waist, an eye on the brow
6 Arauto das Cinzas     a charred cape burning at the hem, plates of horn alight on the shoulders
7 Sangue de Enxofre     the blood boils yellow: crystals of brimstone, fire over the scalp and the tail
8 Arquidemônio          the first with wings; a crown of horns with fire inside, half a skull over the face, a mantle and chains
9 Demônio Primordial    the skull closes, the ribs open like a gate with fire behind it, greater wings
All the fire is alive (fire.py): it goes in form['fire'], never in the sculpture.
usage: python fiend_beyond.py <preview dir> [stages]"""
import math

import fiend
import fire
from beyond import (P2, Sc, T, V, cli, cut, free, pair, repaint, rnd, up, vnoise, wing)
from vox2 import hx, mx, sym


def ramp(s):
    return [hx(c) for c in s.split()]


RAMPS = dict(fiend.RAMPS)
RAMPS.update({
    'iron': ramp('#0d0b0c #191517 #282225 #3a3235 #51464a #6d6064 #8f8084'),
    'sulf': ramp('#4a3206 #6f4d09 #997010 #c4961c #e3bb33 #f5da62 #fdf2a8'),
    'skin2': ramp('#160507 #25080b #390d10 #521416 #6f1d1c #8f2a24 #ad3f30'),
    'pale': ramp('#3a3128 #5a4d3e #7e6e58 #a39276 #c5b496 #e1d3b6 #f6ecd6'),
})
GLOW = fiend.GLOW
NAMES = {4: 'Guardião das Brasas', 5: 'Senhor do Pacto', 6: 'Arauto das Cinzas', 7: 'Sangue de Enxofre', 8: 'Arquidemônio', 9: 'Demônio Primordial', 'M': 'Rei do Abismo'}
FACE = {'M': (0, 47, -8)}


HORNS = {4: 0.0, 5: 0.3, 6: 0.5, 7: 0.8, 8: 1.3, 9: 1.9}


def head(t):
    P = up(fiend.head(3))
    g = HORNS[t]
    pts = [(3.8, 2.6, 0.2), (6.4, 3.4, 0.8), (8.2 + 0.4 * g, 6.0, 0.6), (8.4 + 0.6 * g, 9.4 + 0.6 * g, -0.8), (7.0 + 0.8 * g, 12.0 + 1.4 * g, -2.8), (5.0 + 0.9 * g, 13.2 + 2.2 * g, -4.4)]
    sym(lambda s: P.tube(mx(pts, s), 1.75 + 0.14 * g, 0.25, 'hhorn', (0.6, 5.8), rings=9, rpow=0.8))
    sym(lambda s: P.tube(mx([pts[-2], ((pts[-2][0] + pts[-1][0]) / 2, (pts[-2][1] + pts[-1][1]) / 2 + 0.2, (pts[-2][2] + pts[-1][2]) / 2), pts[-1]], s), 0.62, 0.25, 'ember', (1.0, 4.6)))
    # the second pair: ram's horns curling round the ears
    c2 = [(4.0, 0.4, 1.4), (6.2, 0.6, 3.0), (7.4, -1.4, 3.2), (6.8, -3.4, 1.0), (6.2, -3.0, -1.6)]
    sym(lambda s: P.tube(mx(c2, s), 1.15 + 0.1 * g, 0.25, 'hhorn', (1.0, 6.0), rings=6))
    if t >= 5:                                                           # the eye of the pact
        for i, j, m, l in ((-1, 4, 'ember', 6), (0, 4, 'ember', 6), (-1, 5, 'ember', 5), (0, 5, 'ember', 5), (-1, 3, 'ember', 4), (0, 3, 'ember', 4),
                           (-2, 4, 'hhorn', 2), (1, 4, 'hhorn', 2), (-2, 5, 'hhorn', 2), (1, 5, 'hhorn', 2), (-1, 6, 'hhorn', 3), (0, 6, 'hhorn', 3), (-1, 2, 'hhorn', 1), (0, 2, 'hhorn', 1)):
            P.put((i, j, -9), m, l, 'hug')
            if m == 'ember':
                P.decals.append(((i, j, -9), (0, 0, -1), 3 if j == 4 else 2))
        for s in (1, -1):                                                # it weeps
            for j in range(-8, -2):
                c = P.cell(((2.1 + 0.25 * (j % 2)) * s, j * V, -4.25))
                P.put(c, 'ash', 0.4, 'hug')
                P.decals.append((c, (0, 0, -1), 2 if j > -6 else 1))
    if t >= 7:                                                           # fire running up the horns
        P.glow_where(lambda p, d, m: (2 if m == 'ember' else 1) if (m == 'ember' and p[1] > 8) or (m == 'hhorn' and p[1] > 5 and abs(vnoise(p[0] / 1.4, p[1] / 1.8, p[2] / 1.4, 71) - 0.5) < 0.07) else 0)
    if t in (7, 8):                                                      # brimstone breaks through the scalp
        for x, z, L in ((-2.6, -1.4, 3.6), (2.4, -2.4, 3.0), (2.8, 0.8, 4.4), (-1.8, 2.4, 4.0)):
            P.tube([(x, 3.8, z), (x * 1.5, 4.0 + L, z * 1.3)], 1.05, 0.2, 'sulf', (1.6, 6.0))
    if t == 9:
        cut(P, lambda p, m: p[2] < -4 and abs(p[0]) < 4.5 and -4.5 < p[1] < 3 and m in ('ash', 'crim', 'bone'))
    if t >= 8:                                                           # the skull growing over the face: the jaw first, then all of it
        for i in range(-8, 8):
            for j in range(-9, 8):
                x, y = (i + 0.5) * V, (j + 0.5) * V
                ax = abs(x)
                eye = math.hypot((ax - 2.0) / 1.45, (y + 0.45 - 0.35 * (ax - 2.0)) / 1.15) < 1
                nose = ax < 0.9 - 0.3 * (y + 2.0) and -2.4 < y < -1.0 and ax > 0.2
                teeth = -3.9 < y < -2.6
                if t == 8 and y > -1.2 and not (ax > 3.1 or y > 2.2):
                    continue
                if t == 8 and 2.2 < y < 3.1 and ax < 1.2:
                    continue
                if ax > (3.9 if y > -1 else 3.4 if y > -3 else 2.9):
                    continue
                if eye or nose:
                    if t == 9 or nose:
                        P.put((i, j, -9), 'hhorn', 0.0, 'hug')
                        if eye:
                            P.decals.append(((i, j, -9), (0, 0, -1), 3 if math.hypot(ax - 2.0, y + 0.45) < 0.8 else 2))
                    continue
                P.put((i, j, -9), 'pale', 1.8, 'hug')
                gap = teeth and i % 2 == 0
                P.put((i, j, -10), 'hhorn' if gap else 'pale', 0.6 if gap else 4.4 if teeth else 3.6 + 0.2 * y + (rnd('sk', i, j) - 0.5) * 1.3, 'hug')
        sym(lambda s: P.tube(mx([(2.6, -3.0, -4.8), (3.0, -4.6, -5.6), (2.4, -6.0, -5.8)], s), 0.55, 0.15, 'pale', (2.6, 6.0), layer='hug'))
        for a in (-58, -30, 0, 30, 58):                                  # the crown: horn and iron
            x = 4.0 * math.sin(math.radians(a))
            P.tube([(x, 3.8, -3.8 + abs(x) * 0.5), (x * 1.25, 6.4, -4.6 + abs(x) * 0.6), (x * 1.3, 8.6 + (2.4 if a == 0 else 1.0 if abs(a) == 30 else 0) + (1.0 if t == 9 else 0), -4.0 + abs(x) * 0.6)], 0.8, 0.15, 'pale' if a == 0 else 'hhorn', (1.4, 6.0))
        P.box(-4.5, 3.0, -5.0, 4.5, 4.5, -4.0, 'iron', 3.4, 'hug')
        sym(lambda s: P.box(4.0 if s > 0 else -5.0, 3.0, -5.0, 5.0 if s > 0 else -4.0, 4.5, 4.0, 'iron', 3.0, 'hug'))
        P.glow_where(lambda p, d, m: 2 if m == 'iron' and d[1] == 0 and 3.5 <= p[1] < 4.0 and int(math.floor((p[0] + p[2]) / V)) % 4 == 0 else 0)
    if t == 9:
        sym(lambda s: P.tube(mx([(4.6, 5.6, 1.0), (8.2, 9.4, 3.4), (8.8, 14.4, 6.6), (6.4, 18.2, 8.2)], s), 1.35, 0.2, 'hhorn', (0.6, 6.0), rings=8))
    return P


def body(t):
    P = up(fiend.body(3))
    if t >= 7:                                                           # the ribs drip brimstone
        repaint(P, lambda p, m, lay: 'sulf' if m == 'crim' and vnoise(p[0] / 1.5, p[1] / 1.5, p[2] / 1.5, 72) > 0.66 else None)
    if t in (4, 5):                                                      # a collar of iron holds the braziers
        P.box(-4.5, 5.0, -3.0, 4.5, 6.5, -2.0, 'iron', 3.4, 'hug')
        P.box(-4.5, 5.0, 2.0, 4.5, 6.5, 3.0, 'iron', 3.0, 'hug')
        sym(lambda s: P.blob((2.8 * s, 5.7, -3.1), 0.7, 'pale', 4.0, 'hug'))
    if t >= 5:                                                           # the heart of the furnace, seen between the ribs
        P.blob((0, 1.9, -2.7), (1.35, 1.7, 0.9), 'ember', 5.4, 'hug')
        P.glow_where(lambda p, d, m: 3 if m == 'ember' and abs(p[0]) < 1.6 and p[2] < 0 else 0)
    for k, (y, L) in enumerate(((4.6, 3.6), (2.4, 4.4), (0.2, 4.0), (-2.0, 3.2), (-4.0, 2.4))):
        L *= 1 + 0.08 * (t - 4)
        P.tube([(0, y, 2.0), (0, y + L * 0.2, 2.0 + L * 0.7), (0, y + L * 0.8, 2.0 + L)], 0.85, 0.2, 'bone' if t < 8 else 'pale', (2.0, 6.0))
    if t >= 7:
        for (x, y), L in (((2.8, 3.4), 4.6), ((-2.4, 1.0), 4.0), ((3.0, -1.6), 3.4), ((-3.0, 4.6), 5.0), ((1.6, 5.4), 4.2), ((-3.2, -2.4), 3.0)):   # brimstone on the back
            P.tube([(x, y, 2.0), (x * 1.3, y + L * 0.6, 2.4 + L * 0.8)], 1.35, 0.2, 'sulf', (1.4, 6.0))
    if t == 5:                                                           # the pact itself: strips of old skin sealed with iron, still burning
        for n, (x, L, z) in enumerate(((-3.2, 7.4, -2.9), (3.2, 8.8, -2.9), (-3.0, 8.4, 2.9), (0.2, 10.0, 2.9), (3.2, 7.6, 2.9))):
            f = 1 if z > 0 else -1
            x0 = math.floor(x) - 1.0
            for j in range(int(L / V)):
                for i in range(4 if j < L / V - 2 else 2 if j < L / V - 1 else 1):
                    c = P.cell((x0 + (i + 0.5) * V, -4.8 - j * V, z + f * 0.04 * j))
                    P.put(c, 'pale', 2.2 + (rnd('pp', n, i, j) - 0.5) * 1.2 - 0.03 * j)
                    if 1 < j < L / V - 3 and i in (1, 2) and j % 3 and rnd('pr', n, i, j) < 0.72:
                        P.decals.append((c, (0, 0, f), 2))
            P.box(x0 - 0.5, -5.5, *((z - 0.5, x0 + 2.5, -4.0, z + 0.5)), 'iron', 3.6)
    if t == 6:                                                           # a cape burnt down to rags, the hem still alight
        for n, (x, y, z) in enumerate(((-4.0, -10.0, 5.0), (-2.0, -13.0, 5.8), (0.2, -11.4, 6.0), (2.2, -14.0, 5.8), (4.0, -9.6, 5.0))):
            P.plate((x - 1.5, 5.4, 2.8), (x + 1.5, 5.4, 2.8), (x * 1.3, y, z), 1.0, 'ash' if n % 2 else 'skin2', (3.4, 0.6))
        P.glow_where(lambda p, d, m: (2 if p[1] < -9.6 else 1) if m in ('ash', 'skin2') and p[2] > 3.6 and p[1] < -5 and rnd('bc', *p) < 0.16 + 0.1 * (-5 - p[1]) else 0)
    if t >= 8:                                                           # mantle of hide: long torn strips, chains across the chest
        for n, (x, y, z) in enumerate(((-3.4, -15.0, 6.4), (-1.7, -18.4, 7.4), (0.0, -16.4, 7.8), (1.7, -19.0, 7.4), (3.4, -14.4, 6.4))):
            P.plate((x - 1.7, 5.2, 2.8), (x + 1.7, 5.2, 2.8), (x * 1.5, y, z), 1.0, 'skin2', (1.4 + 1.6 * rnd('ma', n), 5.0))
        P.glow_where(lambda p, d, m: 1 if m == 'skin2' and p[1] < -10 and rnd('mg', *p) < 0.3 else 0)
        for s in (1, -1):
            for q in range(15):
                f = q / 14
                x, y = (3.9 - 7.0 * f) * s, 5.6 - 8.6 * f - 1.0 * math.sin(math.pi * f)
                if q % 2 == 0:
                    P.blob((x, y, -4.4), (0.62, 0.5, 0.45), 'iron', 4.2, 'hug')
                else:
                    P.blob((x, y, -4.2), (0.35, 0.6, 0.4), 'iron', 2.6, 'hug')
    if t == 9:                                                           # the ribs have opened: the gate of the abyss
        cut(P, lambda p, m: p[2] < -2.4 and abs(p[0]) < 3.4 and -3 < p[1] < 5.6)
        for i in range(-6, 6):
            for j in range(-6, 11):
                x, y = (i + 0.5) * V, (j + 0.5) * V
                d = math.hypot(x / 2.8, (y - 1.4) / 3.9)
                if d < 1:
                    P.put((i, j, -5), 'ember' if d < 0.72 else 'hhorn', 6 - 4 * d, 'hug')
                    if d < 0.72:
                        P.decals.append(((i, j, -5), (0, 0, -1), 3 if d < 0.4 else 2 if d < 0.6 else 1))
        for k, y in enumerate((4.8, 3.0, 1.2, -0.6, -2.4)):
            L = (0.9, 1.1, 1.15, 1.0, 0.8)[k]
            sym(lambda s: P.tube([(3.5 * s, y, -2.2), (5.4 * s * L, y + 0.6, -4.2), (5.6 * s * L, y + 0.2, -6.4 * L), (3.8 * s * L, y - 0.7, -7.8 * L)], 0.8, 0.2, 'pale', (2.0, 6.0)))
        sym(lambda s: P.tube(mx([(2.6, 5.8, 2.4), (4.6, 8.8, 5.0), (4.4, 12.4, 6.0)], s), 1.1, 0.2, 'pale', (1.4, 6.0), rings=4))
    return P


def arm(t):
    P = up(fiend.arm(3))
    if t in (4, 5):                                                      # brazier: a bowl of bone and iron on the shoulder
        P.blob((1.4, 6.9, 0.0), (2.7, 1.5, 2.7), 'iron', 2.8)
        cut(P, lambda p, m: m == 'iron' and p[1] > 7.2 and math.hypot(p[0] - 1.4, p[2]) < 1.9)
        for a in range(0, 360, 60):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            P.tube([(1.4 + 2.3 * c, 6.4, 2.3 * s), (1.4 + 3.2 * c, 7.8, 3.2 * s), (1.4 + 2.7 * c, 9.8, 2.7 * s)], 0.6, 0.15, 'bone', (2.0, 6.0))
        P.glow_where(lambda p, d, m: 2 if m == 'iron' and d == (0, 1, 0) and p[1] < 7.4 and math.hypot(p[0] - 1.4, p[2]) < 1.9 else 0)
    if t >= 6:                                                           # jagged plates of horn; brimstone; at last a skull
        k = 1 + 0.12 * (t - 6)
        for n, (y, out, up_) in enumerate(((3.2, 3.8, 0.6), (4.8, 5.0, 2.0), (6.2, 5.2, 4.4))):
            P.plate((0.4, y + 0.6, -2.4 * k), (0.4, y + 0.6, 2.4 * k), (out * k, y + up_, 0.4), 1.4, 'hhorn', (1.6, 6.0))
        P.tube([(1.8, 6.4, 0.4), (4.0, 9.0, 1.0), (4.0 * k, 12.4 + (t - 6), 0.6)], 1.2, 0.2, 'bone' if t < 8 else 'pale', (1.4, 6.0), rings=4)
        P.glow_where(lambda p, d, m: 1 if m == 'hhorn' and p[1] > 2 and d[1] < 0 else 0)
    if t >= 7:
        for (y, z), L in (((4.4, -1.4), 4.0), ((-0.6, 0.8), 3.4), ((-2.6, -0.6), 2.8), ((5.6, 1.6), 5.0), ((6.0, 0.2), 6.0)):
            P.tube([(1.8, y, z), (2.4 + L * 0.7, y + L * 0.8, z * 1.6)], 1.25, 0.2, 'sulf', (2.0, 6.0))
        P.glow_where(lambda p, d, m: 1 if m == 'sulf' and rnd('su', *[int(v / V) // 2 for v in p]) < 0.3 else 0)
    if t >= 5:                                                           # the pact, written down the arms
        runes = {(0, 3), (0, 2), (1, 2), (0, 1), (-1, 1), (0, 0), (0, -1), (1, -1), (0, -2), (-1, -3), (0, -3), (1, -3), (0, -5), (-1, -5), (0, -6), (0, -7), (1, -7), (-1, -8), (0, -8)}
        for c, d, f in [(c, d, f) for c, f, u, v in P.shell() if f in 'rf' for d in [{'r': (1, 0, 0), 'f': (0, 0, -1)}[f]]]:
            u = c[2] if f == 'r' else c[0]
            if (u, c[1]) in runes:
                q = c
                while (q[0] + d[0], q[1] + d[1], q[2] + d[2]) in P.cells:
                    q = (q[0] + d[0], q[1] + d[1], q[2] + d[2])
                if q not in P.cells:
                    P.put(q, 'ash', 0.4, 'hug')
                if abs(q[0]) < 7:
                    P.decals.append((q, d, 3 if t >= 7 else 2))
    if t == 9:
        P.box(-2.5, -4.5, -2.5, 2.5, -2.5, 2.5, 'iron', 3.0, 'hug')
        P.tube([(2.4, -3.4, 0.4), (3.6, -4.8, 0.6), (3.2, -7.0, 0.6), (3.6, -8.8, 0.8)], 0.5, 0.45, 'iron', (2.6, 4.6), rings=4)
    return P


def leg(t):
    P = up(fiend.leg(3))
    P.plate((-1.9, 0.4, -2.4), (1.9, 0.4, -2.4), (0.0, 3.8, -4.2), 1.2, 'bone' if t < 8 else 'pale', (2.0, 6.0))
    P.box(-2.5, -4.5, -3.0, 2.5, -3.5, 3.0, 'iron', 3.0, 'hug')
    if t >= 6:
        P.tube([(1.9, -1.0, 0.6), (3.4, 0.4, 1.8), (3.4, 2.4, 2.6)], 0.7, 0.2, 'hhorn', (1.8, 6.0))
        P.tube([(0.0, -2.0, 2.2), (0, -1.0, 4.0), (0, 0.8, 4.8)], 0.7, 0.2, 'hhorn', (1.8, 6.0))
    if t >= 7:
        P.tube([(1.8, 1.8, -0.8), (3.0, 3.4, -1.4)], 0.8, 0.2, 'sulf', (2.0, 6.0))
        P.glow_where(lambda p, d, m: 2 if d == (1, 0, 0) and p[0] < 3 and abs(p[2] - math.sin(p[1] * 1.6)) < 0.3 and m in ('ash', 'crim') else 0)
    return P


def tail(t):
    segs = [up(S) for S in fiend.tail(3)]
    last, L = segs[-1], fiend.TAIL_LEN
    k = 1 + 0.12 * (t - 4)
    for i, P in enumerate(segs[1:-1]):
        P.tube([(0, 0.6, L * 0.2), (0, 2.0 * k, L * 0.9)], 0.55, 0.15, 'bone' if t < 8 else 'pale', (2.0, 6.0))
        if t >= 5:
            P.glow_where(lambda p, d, m, i=i: 1 if m in ('crim', 'ash') and d[0] and abs(p[1] - 0.5 * math.sin((p[2] + i * L) * 1.4)) < 0.3 else 0)
    last.plate((-3.4 * k, 0, L + 1.0), (3.4 * k, 0, L + 1.0), (0, 0, L + 6.4 * k), 1.1, 'crim' if t < 7 else 'hhorn', (1.6, 6.0))
    sym(lambda s: last.tube([(2.4 * k * s, 0, L + 1.4), (4.6 * k * s, 0, L + 0.4), (5.0 * k * s, 0, L - 1.8)], 0.6, 0.15, 'hhorn', (1.8, 6.0)))
    return segs, fiend.tail_info(3)


def wings(t):
    """Only from the Arquidemônio on."""
    k = {8: 1.12, 9: 1.32}[t]
    S = lambda *p: tuple(v * k for v in p)
    P = wing('asa_demo', (S(5.2, 7.4), S(8.4, 16.2)), [S(17.0, 24.4), S(23.4, 14.0), S(22.0, 2.0), S(15.6, -8.0), S(8.6, -11.0)], S(1.0, -7.0),
             ('pale', 'skin2', 'ash'), r=0.8 + 0.08 * (t - 6), scallop=0.36, camber=5.0 * k, billow=0.6, torn=0.34 if t < 9 else 0.24, claw='bone',
             veins=lambda p, f, d: d > (0.5 if t < 9 else 0.35) and abs(vnoise(p[0] / 2.6, p[1] / 2.6, 5, 73) - 0.5) < 0.035, glow=3, seed=4)
    return pair(P, (1.9, 3.4, 2.8), 0.55, lean=-0.02)


def fires(t, tail):
    """Every flame he carries: the foot of each is where it burns."""
    B, S = fire.both, fire.spot
    F = []
    if t in (4, 5):
        F += B('arm_r', (1.5, 7.0, 0.0), 2.5, 2.5, 9.0 if t == 4 else 11.0, 1)
    if t == 5:                                                           # what the eye of the pact weeps still burns
        F += [(*S('head', (0, 2.0, -4.9)), 0.75, 0.5, 3.4, 5)]
    if t == 6:
        F += B('arm_r', (2.0, 6.8, 0.4), 2.1, 2.3, 8.6, 2)
        F += [(*S('body', p), 1.5, 0.9, h, 10 + n) for n, (p, h) in enumerate((((-4.9, -9.4, 5.4), 4.6), ((-2.2, -12.2, 6.2), 5.6), ((0.8, -10.6, 6.2), 5.0), ((3.2, -13.0, 6.0), 5.8), ((5.4, -9.0, 5.2), 4.4)))]
    if t >= 7:
        k = {7: 1.0, 8: 1.15, 9: 1.35}[t]
        F += [(*S('head', (0, 3.8, z)), 1.7 * k, 1.5, (6.4, 7.4, 6.0)[n] * k, 20 + n) for n, z in enumerate((-2.0, 0.6, 3.0))]
        F += [(*fire.tail_spot(tail, (0, 0.2, 5.4)), 1.7 * k, 1.7 * k, 5.4 * k, 25)]
    if t == 7:
        F += B('arm_r', (1.6, 6.4, 0.4), 1.4, 1.5, 4.8, 3)
    if t >= 8:
        F += [(*S('body', (x, y, 6.8)), 1.2, 0.9, 4.6, 30 + n) for n, (x, y) in enumerate(((-4.6, -14.0), (0.0, -15.6), (4.6, -13.4)))]
    if t == 9:
        F += [(*S('body', (0, -1.4, -3.6)), 2.0, 1.0, 6.6, 40)]          # behind the gate of ribs
        F += [f for a, n in ((0, 0), (72, 1), (-72, 2), (140, 3)) for f in B('leg_r', (2.3 * math.cos(math.radians(a)), -6.0, 2.3 * math.sin(math.radians(a))), 1.1, 1.1, 4.4, 50 + n)]
        F += B('arm_r', (2.0, 6.6, 0.4), 1.6, 1.7, 6.0, 4)
    return F


# ------------------------------------------------------------------------------------------------ manifestation
def king():
    """Rei do Abismo, at half size and drawn twice as large: four arms, a goat's skull, a furnace for a chest."""
    P = free('rei')
    # legs of a beast: thigh, hock, hoof
    for s in (1, -1):
        P.tube([(2.4 * s, 10.6, 0.4), (3.8 * s, 7.6, -1.8), (3.8 * s, 4.6, 1.8), (3.8 * s, 1.6, 0.0)], 2.2, 0.95, 'crim', (3, 3))
        P.blob((3.0 * s, 9.2, -0.6), (2.0, 2.8, 2.3), 'crim', 3)
    P.blob((0, 11.4, 0.2), (3.4, 2.2, 2.6), 'ash', 3)                    # hips, waist, the great chest
    P.tube([(0, 11.0, 0.2), (0, 14.0, 0.0), (0, 16.4, 0.4)], 2.7, 3.4, 'ash', (3, 3), flat=(1.05, 1, 0.8))
    P.blob((0, 18.0, 0.6), (5.4, 3.9, 3.5), 'crim', 3)
    P.blob((0, 20.4, 1.6), (4.6, 2.2, 2.8), 'ash', 3)                    # the hump of the neck
    for s in (1, -1):
        P.blob((5.8 * s, 20.0, 0.4), (2.6, 2.4, 2.5), 'ash', 3)
        P.tube([(6.4 * s, 19.6, 0.4), (8.8 * s, 16.6, 0.2), (9.6 * s, 13.6, -0.8), (9.4 * s, 10.4, -3.0)], 1.9, 1.45, 'crim', (3, 3))         # great arms
        P.blob((9.4 * s, 9.6, -3.4), (1.8, 1.6, 1.8), 'ash', 3)
        P.tube([(4.4 * s, 15.6, -0.6), (6.6 * s, 12.6, -2.6), (7.0 * s, 11.6, -5.4), (6.6 * s, 13.0, -7.4)], 1.3, 0.9, 'crim', (3, 3))         # lesser arms, raised
        P.blob((6.4 * s, 13.6, -7.8), (1.1, 1.1, 1.1), 'ash', 3)
    P.tube([(0, 11.4, 2.2), (0.4, 8.0, 5.4), (1.6, 4.6, 8.6), (4.4, 3.2, 11.8), (7.6, 4.4, 14.0)], 1.35, 0.45, 'crim', (3, 3))
    for c, v in P.cells.items():
        x, y, z = P.centre(c)
        n = vnoise(x / 2.4, y / 2.4, z / 2.4, 74)
        fur = y < 8.6 and abs(x) > 1.4 and z < 4
        v[0] = 'hhorn' if fur and n < 0.62 else 'ash' if n < 0.55 else 'crim'
        v[1] = 3.0 + (1.8 * (rnd('fu', c[0], c[2]) - 0.5) - (1.0 if c[1] % 4 == 0 else 0) if fur else 2.2 * (vnoise(x / 1.1, y / 1.1, z / 1.1, 75) - 0.5))
    # the skull
    P.blob((0, 23.6, -2.6), (2.7, 2.5, 2.8), 'pale', 3.6)
    P.tube([(0, 23.0, -3.8), (0, 22.2, -6.2), (0, 21.2, -8.4)], 2.0, 1.15, 'pale', (3.6, 4.4), flat=(1, 0.95, 1))
    P.tube([(0, 21.2, -3.4), (0, 19.9, -5.6), (0, 19.0, -7.4)], 1.4, 0.75, 'pale', (2.2, 3.0), flat=(1.05, 0.6, 1))
    P.tube([(0, 18.8, -7.2), (0, 17.2, -7.4), (0, 15.8, -6.8)], 0.8, 0.15, 'hhorn', (1.4, 4.6))      # the beard
    for s in (1, -1):
        P.tube(mx([(1.6, 24.4, -1.6), (4.6, 26.0, 0.2), (7.4, 25.4, 2.0), (8.8, 27.6, 1.8), (8.0, 31.2, 0.0), (5.8, 33.4, -1.6)], s), 1.45, 0.2, 'hhorn', (0.6, 6.0), rings=12)
        P.tube(mx([(2.0, 23.0, -1.0), (4.2, 22.4, 0.6), (4.8, 20.4, 0.4), (3.8, 19.4, -1.6)], s), 0.8, 0.2, 'hhorn', (1.0, 6.0), rings=6)
        P.tube(mx([(1.0, 25.2, -2.6), (1.6, 27.6, -2.4), (1.4, 30.0, -3.4)], s), 0.65, 0.15, 'pale', (1.8, 6.0))
        for y, z in ((24.25, -4.75), (24.25, -5.25), (23.75, -4.75), (23.75, -5.25), (23.75, -4.25), (24.25, -4.25), (23.25, -5.25), (23.25, -4.75)):    # sockets
            for x in (1.25, 1.75, 2.25):
                c = P.cell((x * s, y, z))
                if c in P.cells:
                    P.cells[c][:2] = ['hhorn', 0.0]
                    for d in ((s, 0, 0), (0, 0, -1), (0, 1, 0)):
                        if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in P.cells:
                            P.decals.append((c, d, 3))
        for n in range(4):                                               # teeth
            P.tube([(0.85 * s, 21.2 - 0.3 * n, -5.6 - 0.75 * n), (0.85 * s, 20.2 - 0.3 * n, -5.6 - 0.75 * n)], 0.28, 0.1, 'pale', (4.6, 6.0))
        # what grows on him: spikes, claws, hooves, shackles
        for (x, y, z), (tx, ty, tz), r in (((6.0, 22.0, 0.4), (8.4, 26.6, 1.6), 1.15), ((7.6, 20.6, 0.8), (11.2, 23.0, 2.0), 0.95), ((4.6, 21.8, 2.4), (5.6, 25.0, 5.2), 0.9), ((10.2, 14.2, 0.4), (12.2, 16.4, 2.2), 0.7), ((10.4, 12.2, -1.2), (12.2, 13.6, 0.6), 0.6)):
            P.tube(mx([(x, y, z), ((x + tx) / 2 + 0.3, (y + ty) / 2, (z + tz) / 2), (tx, ty, tz)], s), r, 0.15, 'pale', (1.4, 6.0), rings=3)
        for dx, dz in ((-1.1, -1.0), (0.0, -1.4), (1.1, -1.0), (-1.3, 0.6)):
            P.tube([((9.4 + dx) * s, 8.8, -3.4 + dz), ((9.4 + dx * 1.3) * s, 7.0, -4.0 + dz * 1.4), ((9.4 + dx) * s, 5.6, -3.6 + dz * 1.1)], 0.5, 0.12, 'pale', (1.2, 6.0))
        for dx in (-0.7, 0.0, 0.7):
            P.tube([((6.4 + dx) * s, 14.2, -8.2), ((6.4 + dx * 1.5) * s, 15.6, -8.4), ((6.4 + dx * 1.2) * s, 16.4, -7.6)], 0.4, 0.12, 'pale', (1.4, 6.0))
        P.box(*((3.0, 0.0, -2.0, 4.8, 1.6, 1.0) if s > 0 else (-4.8, 0.0, -2.0, -3.0, 1.6, 1.0)), 'hhorn', 3.0)
        P.tube([(3.4 * s, 0.4, -1.8), (3.3 * s, 0.3, -2.8)], 0.55, 0.35, 'hhorn', (3, 4))
        P.tube([(4.4 * s, 0.4, -1.8), (4.5 * s, 0.3, -2.8)], 0.55, 0.35, 'hhorn', (3, 4))
        for q in range(26):
            a = 2 * math.pi * q / 26
            P.blob((9.6 * s + 1.9 * math.cos(a), 12.0, -2.0 + 1.9 * math.sin(a)), (0.45, 0.8, 0.45), 'iron', 3.4)
    # the furnace: a hole in the chest behind the ribs
    front = {}
    for c in P.cells:
        x, y, z = P.centre(c)
        if z < 0 and math.hypot(x / 3.0, (y - 17.0) / 3.1) < 1 and (c[0], c[1]) not in front or z < 0 and (c[0], c[1]) in front and c[2] < front[(c[0], c[1])][2]:
            front[(c[0], c[1])] = c
    for c in front.values():
        x, y, _ = P.centre(c)
        d = math.hypot(x / 3.0, (y - 17.0) / 3.1)
        P.cells[c][:2] = ['ember', 6 - 4 * d]
        P.decals.append((c, (0, 0, -1), 3 if d < 0.5 else 2 if d < 0.8 else 1))
    for k, y in enumerate((19.6, 18.0, 16.4, 14.8)):
        sym(lambda s: P.tube([(4.4 * s, y + 0.6, -1.4), (3.4 * s, y + 0.2, -3.4 - 0.2 * (k in (0, 1))), (0.7 * s, y - 0.7, -3.9 - 0.3 * (k in (0, 1)))], 0.55, 0.3, 'pale', (2.4, 5.4)))
    for k in range(7):                                                   # spine, loincloth
        y = 21.6 - 1.7 * k
        P.tube([(0, y, 3.2 - 0.12 * k * (k > 2)), (0, y + 0.8, 5.0 - 0.2 * k), (0, y + 2.2, 6.0 - 0.3 * k)], 0.75, 0.15, 'pale', (1.4, 6.0))
    P.plate((-2.2, 11.6, -2.4), (2.2, 11.6, -2.4), (0.2, 2.4, -3.2), 0.9, 'skin2', (1.6, 4.8))
    P.plate((-2.4, 11.6, 2.6), (2.4, 11.6, 2.6), (-0.4, 2.0, 4.2), 0.9, 'skin2', (1.6, 4.8))
    P.box(-3.5, 10.8, -2.8, 3.5, 12.2, 2.9, 'iron', 3.2)
    P.blob((0, 11.5, -2.9), (1.2, 1.2, 0.7), 'pale', 4.0)
    P.plate((6.4, 4.4, 13.0), (8.4, 3.6, 13.8), (9.6, 6.4, 16.8), 0.9, 'hhorn', (2.0, 6.0))
    P.glow_where(lambda p, d, m: 1 if m in ('ash', 'crim') and p[1] > 8 and vnoise(p[0] / 1.3, p[1] / 1.3, p[2] / 1.3, 76) > 0.75 else 0)
    W = wing('asa_rei', ((5.6, 6.6), (9.4, 14.4)), [(18.0, 23.0), (24.6, 13.0), (23.6, 1.6), (17.2, -8.0), (9.0, -11.4)], (1.2, -6.4), ('pale', 'skin2', 'ash'), r=0.95, scallop=0.36, camber=6.0,
             billow=0.8, torn=0.26, claw='pale', veins=lambda p, f, d: d > 0.35 and abs(vnoise(p[0] / 2.6, p[1] / 2.6, 5, 73) - 0.5) < 0.035, glow=3, seed=6)
    M = Sc(2.0)
    return [(P, M, 'y', 0.0, 0.0)] + [(w, m, 'y', v, sw) for w, m, _, v, sw in pair(W, (2.4, 19.0, 3.4), 0.42, w=0.04, swing=0.1, base=M)]


def form(t):
    if t == 'M':
        up2 = lambda *p: tuple(2.0 * v for v in p)
        burn = [(*up2(6.4 * s, 14.6, -7.9), 3.0, 3.0, 14.0, 60 + s) for s in (1, -1)]                                          # in the lesser hands
        burn += [(*up2(0, y, z), 3.0, 3.0, h * 1.25, 62 + n) for n, (y, z, h) in enumerate(((25.4, -2.0, 11.0), (24.8, 0.6, 13.0), (22.6, 3.0, 12.0), (20.0, 4.6, 10.0)))]   # a mane
        burn += [(*up2(0, 14.6, -3.9), 3.6, 1.6, 10.0, 70), (*up2(8.6, 4.4, 14.2), 3.0, 3.0, 12.0, 71)]                        # furnace, tail
        return {'parts': {}, 'tail': None, 'moves': king(), 'skin': 0, 'fire': burn}
    a, l = arm(t), leg(t)
    segs, info = tail(t)
    return {'parts': {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l'), 'tail': segs}, 'tail': info,
            'moves': wings(t) if t >= 8 else [], 'skin': 1, 'fire': fires(t, info)}


if __name__ == '__main__':
    cli('fiend_beyond')
