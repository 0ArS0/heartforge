"""Elfo past the Ápice: one form per era, and the Manifestação Primordial (M). As in the game, nothing is clothing: it is
marks on the skin, silver that grows, and light that floats round him, so armour still fits.
4 Vigia do Santuário   slender antlers of silver, longer ears, moon lanterns keeping watch round him
5 Tecelão do Luar      the marks turn from leaf to moon; the phases turn behind his head
6 Passo de Estrela     he walks on light: steps of moon climb round him, a comet's tail at each heel. No wings but the avatar's
7 Sangue de Prata      silver in the veins, from the throat to the hands; crystals of moon
8 Eclipse Antigo       a dark moon with its corona behind him, a third eye, moons hung from the antlers
9 Elfo Primordial      the great crescent, a mantle of night standing in the air
usage: python elf_beyond.py <preview dir> [stages]"""
import math

import elf
from beyond import (BODY, HEAD, P2, R, Sc, T, V, cli, free, pair, polar, repaint, rnd, up, vnoise)
from vox2 import mx, sym

RAMPS = dict(elf.RAMPS)
RAMPS.update({
    'night': elf.R('#050810', '#090e1c', '#0f172c', '#16213f', '#1f2e55', '#2b3f6e', '#3b548a'),
    'pearl': elf.R('#5b6a86', '#7c8ca8', '#9fb0c8', '#bfcfe2', '#dbe6f3', '#eef4fb', '#ffffff'),
})
GLOW = elf.GLOW                                                          # 1-3 green, 4-6 moon
GO, EXTRAS = elf.GO, ('sempre',)
NAMES = {4: 'Vigia do Santuário', 5: 'Tecelão do Luar', 6: 'Passo de Estrela', 7: 'Sangue de Prata', 8: 'Eclipse Antigo', 9: 'Elfo Primordial', 'M': 'Avatar da Lua'}
FACE = {'M': (0, 58, -6)}


def moonlit(P, t):
    """From the fifth stage the green of the marks is the white of the moon."""
    if t >= 5:
        repaint(P, lambda p, m, lay: {'paint': 'moon', 'vein': 'silver', 'tip': 'silver', 'gold': 'silver' if t < 8 else 'gold'}.get(m))
        P.decals = [(c, d, lv + GO if lv <= GO else lv) for c, d, lv in P.decals]
    return P


def crescent(P, at, rad, bite, off, mat='moon', thick=1, z=0.1, lvl=3.6, turn=0.0, light=(4, 6)):
    """A crescent lying in the plane of the back: a disc of rad less a disc of bite whose centre is off away (turn: degrees)."""
    ox, oy = off * math.cos(math.radians(turn)), off * math.sin(math.radians(turn))
    n = int(rad / V) + 2
    for i in range(-n, n):
        for j in range(-n, n):
            x, y = (i + 0.5) * V, (j + 0.5) * V
            d, e = math.hypot(x, y), math.hypot(x - ox, y - oy)
            if d > rad or e < bite:
                continue
            edge = min(rad - d, e - bite)
            for k in range(thick):
                c = P.cell((at[0] + x, at[1] + y, at[2] + z + k * V))
                P.put(c, mat, lvl + 1.2 * min(1.4, edge) + 0.6 * y / rad, 'out')
            if light and rad - d < 1.05:
                lv = light[1] if rad - d < 0.55 else light[0]
                P.decals.append((P.cell((at[0] + x, at[1] + y, at[2] + z)), (0, 0, -1), lv))
                P.decals.append((P.cell((at[0] + x, at[1] + y, at[2] + z + (thick - 1) * V)), (0, 0, 1), lv))


def disc(P, at, rad, lit, dark='night'):
    """One phase of the moon: lit(x / rad, y / rad) -> True on the bright side."""
    n = int(rad / V) + 2
    for i in range(-n, n):
        for j in range(-n, n):
            x, y = (i + 0.5) * V, (j + 0.5) * V
            if math.hypot(x, y) > rad:
                continue
            on = lit(x / rad, y / rad)
            c = P.cell((at[0] + x, at[1] + y, at[2]))
            P.put(c, 'moon' if on else dark, 4.6 if on else 2.4, 'out')
            if on:
                P.decals += [(c, (0, 0, -1), GO + 3), (c, (0, 0, 1), GO + 3)]


def antlers(P, t):
    g = t - 4
    k = 1 + 0.08 * g
    m = 'silver' if t < 9 else 'pearl'
    def side(s):
        P.tube(mx([(2.4, 4.0, -1.6), (4.0, 6.4, -1.0), (6.2 * k, 9.2 * k, 0.2), (6.4 * k, 13.0 * k, 0.6), (4.8 * k, 16.0 * k, -0.4)], s), 0.78 + 0.06 * g, 0.2, m, (2.6, 6.0), rings=6, ring_depth=0.7)
        for a, b, c in (((4.0, 6.4, -1.0), (3.6, 8.6, -3.0), (4.2, 11.0 * k, -4.0)), ((6.1 * k, 9.0 * k, 0.2), (8.8 * k, 10.2 * k, 1.2), (10.2 * k, 13.2 * k, 1.6)),
                        ((6.4 * k, 12.4 * k, 0.6), (8.2 * k, 14.6 * k, 0.4), (8.4 * k, 17.4 * k, -0.4)))[:2 if t < 6 else 3]:
            P.tube(mx([a, b, c], s), 0.58 + 0.04 * g, 0.18, m, (3.0, 6.0))
        if t < 6:                                                        # leaves still cling to them
            for x, y, z in ((3.6, 5.6, -1.2), (5.4, 7.8, -0.2), (6.9, 9.6, 0.6)):
                P.plate((x * s, y, z), (x * s, y + 0.9, z), ((x + 1.8) * s, y + 1.4, z + 0.6), 0.8, 'leafg', (3.0, 5.8))
        if t >= 8:                                                       # small moons hung from them
            for x, y, z in ((8.8 * k, 10.0 * k, 1.2), (6.2 * k, 8.8 * k, 0.1)):
                P.tube([(x * s, y, z), (x * s, y - 2.0, z)], 0.25, 0.25, 'silver', (3, 4))
                P.blob((x * s, y - 2.8, z), (0.85, 0.85, 0.85), 'moon', 4.6)
        P.tube(mx([(4.0, 1.8, -1.2), (4.4, 3.0, 1.0), (4.2, 3.6, 3.4)], s), 0.4, 0.3, m, (3, 5), layer='hug')
    sym(side)
    P.glow_where(lambda p, d, mt: GO + (3 if t >= 8 else 2) if (mt == m and p[1] > (13.6 if t < 7 else 11.4) * k) or (mt == 'moon' and p[1] > 5) else 0)


def head(t):
    H, E, O = elf.game_head(3)
    P = up(H)
    ln = 1.0 + 0.14 * (t - 3)
    tx, ty, tz = elf.EAR_GAME[3]
    tx, ty, tz = 4 + (tx - 4) * (1 + 0.7 * (ln - 1)), ty * (1 + 0.35 * (ln - 1)), tz * ln ** 1.6
    for s in (1, -1):                                                    # ears sweep further back; a silver edge
        P.plate((4.0 * s, 1.0, -0.2), (4.0 * s, -1.6, 0.8), (tx * s, ty, tz), 1.0, 'skin', (2.4, 3.8), layer='skin')
        E.tube([(4.4 * s, 1.1, 0.0), ((4 + (tx - 4) * 0.55) * s, 1.0 + (ty - 1) * 0.55, tz * 0.5), (tx * s, ty + 0.2, tz + 0.3)], 0.42, 0.2, 'silver', (3.4, 6.0))
        if t >= 7:
            E.blob(((4.2 + (tx - 4) * 0.35) * s, -1.2, 1.8), (0.5, 1.0, 0.5), 'moon', 4.8)
    antlers(P, t)
    if t >= 7:                                                           # silver running down the face and round the temples
        for s in (1, -1):
            elf.flat(P, -4.25, elf.line([(3.6 * s, 2.0), (3.4 * s, 0.6), (3.7 * s, -1.0), (3.0 * s, -2.4), (3.2 * s, -4.0)], 0.3), 'silver', 4.0)
            elf.flat(P, -4.25, elf.line([(0.9 * s, -2.9), (0.6 * s, -4.0)], 0.3), 'silver', 4.0)
            elf.flat(P, 4.25 * s, elf.line([(-4.0, 0.4), (-2.2, -1.4), (-2.6, -4.0)], 0.3), 'silver', 4.0, axis=0)
        P.glow_where(lambda p, d, m: GO + 2 if m == 'silver' and p[2] < -4 and d == (0, 0, -1) and p[1] < 1.9 else 0)
    if t >= 8:                                                           # the third eye: a moon standing on edge
        for j in range(0, 8):
            w = 1 if 1 < j < 6 else 0
            for i in range(-1 - w, 1 + w):
                P.put((i, j, -9), 'night', 0.6, 'hug')
        for i, j in ((-1, 2), (0, 2), (-1, 3), (0, 3), (-1, 4), (0, 4), (-1, 5), (0, 5), (-1, 1), (0, 6)):
            P.decals.append(((i, j, -9), (0, 0, -1), GO + 3))
    return moonlit(P, t), moonlit(E, t), moonlit(up(O), t)


def body(t):
    P = up(elf.game_body(3))
    Y = [(-2.6, 4.0), (0.0, 4.6), (2.4, 3.6), (3.0, 1.2), (0.6, 0.6), (-1.8, 1.4), (-2.8, -1.2), (-0.4, -2.2), (2.2, -1.8), (1.2, -4.4), (-1.6, -4.8)]
    if t >= 5:                                                           # a constellation comes up on the chest and back
        for z in (-2.25, 2.25):
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10)):
                elf.flat(P, z, elf.line([Y[a], Y[b]], 0.24), 'silver', 3.4 if t >= 7 else 2.0)
            for n, (x, y) in enumerate(Y):
                cx, cy = (math.floor(x / V) + 0.5) * V, (math.floor(y / V) + 0.5) * V
                elf.flat(P, z, lambda u, v: abs(u - cx) + abs(v - cy) <= (0.55 if n % 4 == 1 else 0.05), 'moon', 5.0)
        P.glow_where(lambda p, d, m: (GO + 2 if m == 'moon' else GO + 1 if t >= 7 and rnd('cl', int(p[0]), int(p[1])) < 0.4 else 0) if d[2] and abs(p[2]) < 2.6 else 0)
    if t >= 7:                                                           # silver over the flanks and the collar
        for s in (1, -1):
            for y in (4.2, 2.0, -0.2, -2.4, -4.6):
                elf.flat(P, 4.25 * s, elf.line([(-2.0, y), (0.0, y - 1.0), (2.0, y)], 0.3), 'silver', 4.0, axis=0)
            P.tube([(1.0 * s, 6.2, -2.4), (3.0 * s, 6.9, -1.6), (4.2 * s, 7.2, 0.6), (3.2 * s, 7.6, 2.8)], 0.6, 0.35, 'silver', (3.0, 5.4), layer='hug')
        for x, L in ((-2.4, 3.4), (0.0, 4.6), (2.4, 3.4)):               # crystals of moon along the spine
            P.tube([(x, 3.4 - abs(x) * 0.4, 2.2), (x * 1.3, 4.6, 2.8 + L * 0.6), (x * 1.6, 4.8 + L, 3.0 + L * 0.6)], 0.8, 0.18, 'moon', (2.0, 6.0))
        P.glow_where(lambda p, d, m: GO + 2 if m == 'moon' and p[1] > 6.4 else 0)
    return moonlit(P, t)


def arm(t):
    P = up(elf.game_arm(3))
    if t >= 4:                                                           # the vein branches onto the front of the arm
        elf.flat(P, -2.25, elf.line([(1.8, 1.4), (0.4, 0.2), (0.6, -2.6), (-0.4, -4.6)], 0.26), 'vein', 3.4)
        P.glow_where(lambda p, d, m: 1 if m == 'vein' else 0)
    if t >= 7:
        for z in (2.25,):
            elf.flat(P, z, elf.line([(1.6, 3.0), (0.0, 1.0), (0.8, -1.6), (-0.6, -4.4)], 0.3), 'silver', 4.0)
        for y in (3.6, 1.6, -0.4, -2.4, -4.4):
            for s in (1, -1):
                elf.flat(P, 2.25, elf.line([(0.0, y), (1.9 * s, y + 1.4)], 0.28), 'silver', 4.0, axis=0)
        for x, z in ((-1.25, -1.4), (0.0, -1.6), (1.25, -1.4)):          # fingertips of silver
            P.tube([(x, -5.6, z), (x, -6.6, z - 0.3), (x, -7.4, z)], 0.5, 0.2, 'silver', (3.0, 6.0))
        P.tube([(2.0, -1.2, 0.0), (3.0, 0.6, 0.6), (3.2, 3.0, 1.6)], 0.6, 0.18, 'moon', (2.6, 6.0))
        P.glow_where(lambda p, d, m: GO + 2 if (m == 'moon' and p[1] > 1.6) or (m == 'silver' and d == (0, 0, -1) and rnd('sv', int(p[1])) < 0.5) else 0)
    if t >= 8:                                                           # moon crescents standing over the shoulder, off the skin
        for n, (y, L) in enumerate(((7.4, 5.0), (8.6, 6.4))):
            P.tube([(-0.6, y, -2.2 + n), (3.4 + n, y + 0.6, -0.6 + n), (3.6 + n, y + L, 0.8 + n)], 0.75, 0.18, 'silver' if n else 'moon', (2.8, 6.0))
        P.glow_where(lambda p, d, m: GO + 3 if m == 'moon' and p[1] > 9 else 0)
    return moonlit(P, t)


def leg(t):
    P = P2('leg', (2, 6, 2))
    if t >= 4:
        elf.flat(P, 2.25, elf.line([(0.0, 5.0), (0.3, 1.0), (-0.4, -2.0), (0.0, -5.0)], 0.26), 'vein', 3.4, axis=0)
        for y in (2.4, -1.0, -3.6):
            for s in (1, -1):
                elf.flat(P, 2.25, elf.line([(0.0, y), (1.3 * s, y + 1.0)], 0.26), 'vein', 3.2, axis=0)
        P.glow_where(lambda p, d, m: 1 if m == 'vein' and d[0] else 0)
    if t >= 7:
        elf.flat(P, -2.25, elf.line([(1.6, 4.0), (0.0, 1.6), (0.8, -1.4), (-0.4, -5.0)], 0.3), 'silver', 4.0)
        elf.flat(P, -2.25, elf.leaf((0.2, -1.2), (0.2, 2.2), 0.7), 'silver', 4.4)
        P.glow_where(lambda p, d, m: GO + 1 if m == 'silver' and d == (0, 0, -1) else 0)
    if t >= 6:                                                           # a comet's tail streaming low from each heel, and a star on it
        for n, (x, y, L) in enumerate(((0.9, -5.2, 7.6), (-0.7, -4.4, 5.2))):
            P.tube([(x, y, 2.2), (x * 1.1, y + 0.2, 2.2 + L * 0.5), (x * 1.3, y + 0.9, 2.2 + L)], 0.42, 0.14, 'moon', (3.4, 6.0))
        P.box(-1.0, -5.5, -3.0, 1.0, -5.0, -2.0, 'moon', 5.0)
        P.glow_where(lambda p, d, m: GO + (3 if p[2] < 4.6 else 2 if p[2] < 7 else 1) if m == 'moon' and abs(p[2]) > 2.0 else 0)
    return moonlit(P, t)


def steps(t):
    """The stair he walks: small moons lying flat, climbing round him once, brighter towards the top."""
    P = free('degraus')
    n = {6: 9, 7: 9, 8: 7, 9: 7}[t]
    for i in range(n):
        a, y, r = 40 + 330 * i / n, -16.4 + 17.0 * i / (n - 1), 10.4 - 1.4 * i / n
        x, z, _ = polar(r, a)
        rad = 2.1 - 0.7 * i / n
        ux, uz = math.cos(math.radians(a)), math.sin(math.radians(a))
        for c0 in range(-5, 6):
            for c1 in range(-5, 6):
                u, w = c0 * V, c1 * V
                if math.hypot(u, w) > rad or math.hypot(u - 0.75 * ux, w - 0.75 * uz) < rad * 0.72:
                    continue                                             # a crescent, open away from him
                c = P.cell((x + u, y, z + w))
                P.put(c, 'moon', 4.0 + 2.0 * i / n)
                P.decals += [(c, (0, 1, 0), GO + (3 if i > n // 2 else 2)), (c, (0, -1, 0), GO + 1)]
        c = P.cell((x + 0.75 * ux, y + 1.2, z + 0.75 * uz))
        P.put(c, 'moon', 6)
        P.decals += [(c, d, GO + 3) for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))]
    return [(P, T(0, 17, 0), 'y', 0.012, 0.0)]


def blades(t, count=0):
    """Wings of moonlight: curved blades that never touch the back. Only the Avatar da Lua has them."""
    P = free('luar')
    k = 1.28
    tips = [((8.0, 19.0), 1.5, -3.0), ((15.6, 15.0), 1.7, -3.4), ((19.0, 6.4), 1.6, -3.2), ((16.0, -3.6), 1.35, -2.8), ((9.6, -11.0), 1.1, -2.2)]
    for n, ((x1, y1), w, bow) in enumerate(tips[:count or 5]):
        x1, y1, w = x1 * k, y1 * k, w * k ** 0.5
        L = math.hypot(x1, y1)
        ux, uy = x1 / L, y1 / L
        x0, y0 = ux * 2.6, uy * 2.6
        for q in range(int(L * 1.02 / (V * 0.7))):
            f = min(1.0, q * V * 0.7 / L)
            b = bow * math.sin(math.pi * f) * (1 if n < 3 else -1)
            cx, cy = x0 + x1 * f * 0.9 - uy * -b, y0 + y1 * f * 0.9 + ux * -b
            half = w * math.sin(math.pi * min(1.0, 0.06 + 0.94 * f)) ** 0.75 * (1 - 0.25 * f)
            for r in range(-int(half / V) - 1, int(half / V) + 2):
                if abs(r * V) > half:
                    continue
                c = P.cell((cx - uy * r * V, cy + ux * r * V, 0.6 + 3.8 * f ** 1.5))
                rim = abs(r * V) > half - 0.7
                P.put(c, 'silver' if rim else 'moon', (2.6 if rim else 1.2) + 2.6 * f, over=False)
                if abs(r) <= (1 if f > 0.12 else 0) and not rim:
                    lv = GO + (3 if f > 0.7 else 2 if f > 0.35 else 1)
                    P.decals += [(c, (0, 0, -1), lv), (c, (0, 0, 1), lv)]
    return pair(P, (2.6, 3.4, 4.6), 0.42, w=0.05, swing=0.13)


def phases(t):
    """The eight phases turning behind the head; from the eighth stage they circle an eclipse."""
    P = free('fases')
    rad = {5: 8.6, 6: 8.6, 7: 9.2, 8: 11.4, 9: 13.2}[t]
    for n in range(8):
        a = 90 - 45 * n
        x, y, _ = polar(rad, a)
        f = n / 8.0                                                      # 0 new, 0.5 full
        def lit(u, v, f=f):
            if f == 0:
                return math.hypot(u, v) > 0.74
            e = math.cos(2 * math.pi * f) * math.sqrt(max(0.0, 1 - v * v))
            return u > e if f <= 0.5 else u < -e
        disc(P, (x, y, 0.1), 1.75 if n % 4 == 0 else 1.35, lit)
        m = polar(rad, a - 22.5)
        P.blob(m, 0.4, 'silver', 4.6)
        for q in range(-3, 4):
            P.put(P.cell(polar(rad, a - 22.5 + q * 3.2, 0.1)), 'silver', 4.0)
    return [(P, HEAD @ T(0, 2.4, 7.6), 'z', -0.009, 0.0)]


def lanterns(t):
    P = free('lanternas')
    n = {4: 3, 5: 3}[t]
    for i in range(n):
        x, z, _ = polar(11.0, 360 * i / n + 20)
        y = (3.0, 7.0, 0.0)[i]
        P.blob((x, y, z), (1.25, 1.5, 1.25), 'moon', 4.4)
        P.box(round(x) - 1.5, y + 1.5, round(z) - 1.5, round(x) + 1.5, y + 2.0, round(z) + 1.5, 'silver', 4.4)
        P.box(round(x) - 1.0, y - 2.0, round(z) - 1.0, round(x) + 1.0, y - 1.5, round(z) + 1.0, 'silver', 3.4)
        P.tube([(round(x), y + 2.0, round(z)), (round(x), y + 3.8, round(z))], 0.45, 0.2, 'silver', (4, 6))
        P.tube([(round(x), y - 1.8, round(z)), (round(x), y - 4.4, round(z))], 0.35, 0.18, 'silver', (4, 5))
        for a in range(0, 360, 90):
            u, w, _ = polar(1.35, a + 45)
            P.tube([(round(x) + u, y - 1.6, round(z) + w), (round(x) + u, y + 1.6, round(z) + w)], 0.3, 0.3, 'silver', (4, 4))
    P.glow_where(lambda p, d, m: GO + 3 if m == 'moon' else 0)
    return [(P, T(0, 18, 0), 'y', 0.010, 0.0)]


def eclipse(t):
    """The dark moon: still, while the phases go round it."""
    P = free('eclipse')
    rad = 7.4 if t == 8 else 8.4
    disc(P, (0, 0, 0.1), rad, lambda u, v: math.hypot(u, v) > 0.88)
    for n in range(24):
        a = 15 * n
        L = (3.0 if n % 6 == 0 else 1.7 if n % 2 == 0 else 0.9) * (1.0 if t == 8 else 1.2)
        P.tube([polar(rad - 0.2, a, 0.2), polar(rad + L, a, 0.2)], 0.55, 0.15, 'moon', (4.0, 6.0))
    P.glow_where(lambda p, d, m: GO + 2 if m == 'moon' and math.hypot(p[0], p[1]) > rad and d[2] else 0)
    for i in range(-int(rad / V), int(rad / V)):                         # stars on the dark side
        for j in range(-int(rad / V), int(rad / V)):
            if math.hypot((i + 0.5) * V, (j + 0.5) * V) < rad * 0.84 and rnd('st', i, j) < 0.035:
                P.decals += [((i, j, 0), (0, 0, -1), GO + 1), ((i, j, 0), (0, 0, 1), GO + 1)]
    out = [(P, HEAD @ T(0, 2.4, 6.6), 'z', 0.0, 0.0)]
    if t == 9:
        C = free('crescente')
        crescent(C, (0, 0, 0), 17.6, 15.4, 3.4, 'moon', 2, turn=90, light=(4, 6))
        for a in (200, 235, 270, 305, 340):
            C.tube([polar(17.4, a, 0.4), polar(20.4 if a != 270 else 22.6, a, 0.4)], 0.8, 0.2, 'silver', (3.4, 6.0))
        out.append((C, HEAD @ T(0, 2.4, 8.8), 'z', 0.03, 0.10))
    return out


def stars(t):
    P = free('estrelas')
    for n in range({6: 8, 7: 10, 8: 12, 9: 18}[t]):
        a, r, y = 360 * rnd('sa', n), 10 + 7 * rnd('sr', n), 30 * rnd('sy', n) - 12
        x, z, _ = polar(r, a)
        L = 0.6 + 0.9 * rnd('sl', n)
        c = P.cell((x, y, z))
        for q in range(-int(L / V), int(L / V) + 1):
            P.put((c[0], c[1] + q, c[2]), 'moon', 5)
            if abs(q) <= int(L / V) // 2:
                P.put((c[0] + q, c[1], c[2]), 'moon', 5)
                P.put((c[0], c[1], c[2] + q), 'moon', 5)
    P.glow_where(lambda p, d, m: GO + 3)
    return [(P, T(0, 18, 0), 'y', -0.010, 0.0)]


def mantle():
    """Night standing in the air behind him, in panels: it never lies on the back."""
    P = free('manto')
    for n in range(5):
        x0 = (n - 2) * 3.5
        for j in range(-44, 9):
            y = j * V
            f = (4.5 - y) / 26.5
            w = 1.55 + 0.7 * f
            cx = x0 * (1 + 0.5 * f)
            low = -18.0 - (3.4, 1.0, 4.0, 0.4, 2.8)[n]
            if y < low or f < 0:
                continue
            taper = min(1.0, (y - low) / 3.4)
            for i in range(-10, 10):
                u = (i + 0.5) * V
                if abs(u) > w * taper:
                    continue
                c = P.cell((cx + u, y, 0.6 * math.cos(u) + 2.6 * f ** 1.5 + 0.12 * x0 * x0 * 0.4))
                rim = abs(u) > w * taper - 0.55
                P.put(c, 'silver' if rim else 'night', 3.6 if rim else 2.0 + 2.6 * f + (rnd('mt', c) - 0.5), over=False)
                if not rim and rnd('ms', c) < 0.03 + 0.06 * f:
                    P.decals.append((c, (0, 0, 1), GO + 2))
    return [(P, BODY @ T(0, 0, 5.6), 'y', 0.03, 0.05)]


# ------------------------------------------------------------------------------------------------ manifestation
def avatar():
    """Avatar da Lua, at half size and drawn twice as large: a tall watcher with no feet, a bow of moonlight in hand."""
    P = free('avatar')
    for j in range(2, 34):                                               # the robe of night, open in folds, fading into points
        y = j * V
        f = 1 - y / 17.0
        rx, rz = 2.2 + 4.8 * f ** 1.25, 1.7 + 3.5 * f ** 1.25
        for i in range(-20, 20):
            for k in range(-16, 18):
                x, z = (i + 0.5) * V, (k + 0.5) * V
                a = math.atan2(z / rz, x / rx)
                fold = 1 + 0.10 * f * math.sin(a * 11)
                e = math.hypot(x / rx, z / rz) / fold
                if e > 1 or e < 1 - 0.95 / min(rx, rz):
                    continue
                hem = 1.0 + 3.6 * (0.5 + 0.5 * math.sin(a * 6.0 + 0.6)) * (0.6 + 0.4 * math.sin(a * 2))
                if y < hem:
                    continue
                front = abs(a + math.pi / 2) < 0.13 + 0.05 * f
                P.put((i, j, k), 'pearl' if front else 'silver' if y < hem + 0.55 else 'night', (3.4 if front else 3.6 if y < hem + 0.55 else 2.0 + 2.2 * math.sin(a * 11) * 0.5 + 1.2 * f))
    P.tube([(0, 16.0, 0), (0, 18.6, 0), (0, 21.4, -0.2)], 1.9, 2.5, 'night', (2.4, 3.4), flat=(1, 1, 0.75))
    P.blob((0, 22.4, 0.0), (3.7, 2.2, 1.9), 'night', 3.0)
    P.tube([(0, 23.6, -0.1), (0, 25.6, -0.3)], 0.9, 0.8, 'night', (2, 2.6))
    for s in (1, -1):                                                    # the tree of the moon on the breast, wing-like shoulders
        for y, w, up_ in ((17.2, 1.5, 1.2), (18.8, 2.0, 1.5), (20.4, 2.6, 1.6)):
            P.tube([(0.1 * s, y, -2.2), (w * 0.6 * s, y + up_ * 0.5, -2.3), (w * s, y + up_, -1.9)], 0.42, 0.3, 'pearl', (4.0, 6.0))
        for n in range(3):
            P.plate((2.2 * s, 23.8 - n * 1.2, -1.5), (2.2 * s, 23.8 - n * 1.2, 1.6), ((7.4 - 0.9 * n) * s, 25.8 - 2.6 * n, 0.4), 1.0, 'silver' if n else 'pearl', (1.4 + 0.6 * n, 6.0))
    P.tube([(0, 15.8, -1.9), (0, 19.0, -2.3), (0, 22.6, -2.0)], 0.45, 0.4, 'pearl', (4.6, 6.0))
    P.blob((0, 21.8, -2.3), (0.9, 1.1, 0.7), 'moon', 5.4)
    elbow_r, hand_r = (6.6, 18.8, -1.6), (6.2, 18.0, -6.0)               # right hand open and forward, left on the bow
    P.tube([(3.6, 22.8, 0), (5.6, 20.6, -0.2), elbow_r, hand_r], 1.1, 0.6, 'night', (2.6, 4))
    P.tube([(-3.6, 22.8, 0), (-6.0, 21.4, -0.6), (-8.2, 20.4, -2.2), (-10.6, 20.6, -3.6)], 1.1, 0.6, 'night', (2.6, 4))
    for (a, b) in (((6.6, 18.9, -2.4), hand_r), ((-8.4, 20.4, -2.3), (-10.4, 20.6, -3.5))):        # bracers and hands of pearl
        P.tube([a, b], 1.05, 0.85, 'silver', (3.4, 5.0), rings=2)
    for q in range(4):
        P.tube([hand_r, (hand_r[0] - 0.9 + 0.6 * q, hand_r[1] + 0.3, hand_r[2] - 1.4), (hand_r[0] - 1.3 + 0.85 * q, hand_r[1] + 1.4, hand_r[2] - 2.2)], 0.42, 0.18, 'pearl', (4, 6))
    P.blob((-10.8, 20.6, -3.8), 0.95, 'pearl', 4.6)
    P.blob((6.2, 21.0, -7.4), 1.25, 'moon', 5.0)                         # a small moon floating over the open palm
    for s, (x, y, z), low in ((1, elbow_r, 8.4), (-1, (-7.0, 20.8, -1.4), 9.6)):   # long sleeves
        P.plate((x - 1.4, y + 0.6, z), (x + 1.6 * s, y, z - 1.6), (x + 0.8 * s, low, z + 1.6), 1.0, 'night', (2.4, 4.8))
        P.plate((x - 0.6, y + 0.4, z + 0.6), (x + 0.8 * s, y, z + 1.4), (x + 0.2 * s, low + 2, z + 2.6), 0.9, 'cloak', (2.4, 5.0))
    # the head: a hood of night, and in it a long mask of pearl with two slits of light
    P.blob((0, 28.0, 0.4), (3.0, 3.5, 2.8), 'night', 2.2)
    for x, L in ((-1.8, 9.0), (-0.6, 11.0), (0.6, 10.4), (1.8, 8.6)):
        P.tube([(x, 28.4, 2.2), (x * 1.3, 25.0, 3.2), (x * 1.6, 28.4 - L, 3.8)], 0.9, 0.3, 'night', (2.2, 4.6))
    for i in range(-6, 6):
        for j in range(48, 63):
            x, y = (i + 0.5) * V, (j + 0.5) * V
            ax = abs(x)
            w = 1.95 if y > 27.4 else 1.95 - (27.4 - y) * 0.48
            if ax > w or y > 30.7 - 0.35 * ax * ax:
                continue
            z = -2.75 + 0.22 * ax * ax
            slit = 0.4 < ax < 1.7 and abs(y - 28.0 - 0.30 * (ax - 1)) < 0.34
            tear = abs(ax - 1.25) < 0.26 and 25.6 < y < 27.6
            eye = ax < 0.5 and 28.9 < y < 30.2
            for q in range(3):
                P.put(P.cell((x, y, z + q * V)), 'pearl', 3.8 + 0.22 * (y - 27) - 0.3 * ax, 'out')
            c = P.cell((x, y, z))
            if slit or tear or eye:
                P.cells[c][:2] = ['moon' if eye else 'night', 5.0 if eye else 0.0 if slit else 3.4]
            if slit or eye:
                P.decals.append((c, (0, 0, -1), GO + 3))
            elif ax < 0.5 and 26.0 < y < 28.6:                           # the nose
                P.put((c[0], c[1], c[2] - 1), 'pearl', 4.8)
    def crown(s):
        P.plate((2.6 * s, 28.4, 0.0), (2.6 * s, 26.8, 0.6), (6.4 * s, 30.2, 3.0), 0.8, 'pearl', (2.6, 5.4))        # ears
        P.tube(mx([(1.4, 30.6, -0.8), (3.0, 33.0, -0.6), (6.0, 35.2, 0.2), (7.4, 39.4, 0.6), (6.0, 43.4, 0.0)], s), 0.85, 0.2, 'pearl', (2.0, 6.0), rings=8)
        for a, b, c, r in (((3.0, 33.0, -0.6), (2.4, 35.8, -1.8), (3.0, 38.8, -2.6), 0.6), ((6.0, 35.2, 0.2), (9.0, 36.0, 0.8), (11.4, 39.2, 1.2), 0.65), ((7.3, 38.4, 0.5), (9.8, 40.8, 0.4), (10.2, 44.2, 0.0), 0.6)):
            P.tube(mx([a, b, c], s), r, 0.18, 'pearl', (2.6, 6.0))
        for x, y, L in ((9.0, 35.8, 2.4), (5.2, 34.4, 1.8)):
            P.tube([(x * s, y, 0.8), (x * s, y - L, 0.8)], 0.2, 0.2, 'silver', (4, 4))
            P.blob((x * s, y - L - 0.6, 0.8), 0.8, 'moon', 5)
    sym(crown)
    P.tube([(-2.7, 29.6, -1.6), (0, 30.8, -2.7), (2.7, 29.6, -1.6)], 0.45, 0.45, 'gold', (4, 5.4))
    P.tube([(-2.4, 16.2, -0.8), (0, 15.4, -2.2), (2.4, 16.2, -0.8)], 0.55, 0.55, 'gold', (4, 5))
    P.blob((0, 15.4, -2.6), 0.9, 'moon', 5)
    P.glow_where(lambda p, d, m: GO + 3 if m == 'moon' and p[2] > -8.6 else 0)
    P.glow_where(lambda p, d, m: GO + 2 if m == 'night' and p[1] < 16 and rnd('rs', *p) < 0.025 + 0.045 * (1 - p[1] / 16) else GO + 1 if m == 'silver' and p[1] < 5 and d[1] == 0 else 0)
    P.glow_where(lambda p, d, m: GO + 2 if m == 'pearl' and p[1] > 40.5 else 0)
    # the bow, taller than a man, and the arrow of light held in the air before it
    B = P
    for s in (1, -1):
        B.tube([(-10.8, 20.6 + 1.0 * s, -4.0), (-11.6, 20.6 + 5.0 * s, -5.6), (-11.4, 20.6 + 9.6 * s, -4.6), (-11.0, 20.6 + 12.4 * s, -2.0), (-11.0, 20.6 + 13.4 * s, -2.8)], 0.8, 0.25, 'silver', (3.0, 6.0), rings=8)
        B.tube([(-11.4, 20.6 + 4.0 * s, -5.3), (-11.6, 20.6 + 6.2 * s, -7.0), (-11.4, 20.6 + 8.4 * s, -6.6)], 0.55, 0.16, 'moon', (4, 6))
    for q in range(-24, 25):
        c = P.cell((-10.9, 20.6 + q * V, -2.0))
        P.put(c, 'moon', 6)
        P.decals += [(c, d, GO + 2) for d in ((1, 0, 0), (-1, 0, 0), (0, 0, -1), (0, 0, 1))]
    # behind: the great crescent, the wings, the phases
    C = free('lua')
    crescent(C, (0, 0, 0), 16.2, 13.8, 3.8, 'moon', 2, turn=90, light=(4, 6))
    for a in range(180, 361, 20):
        C.tube([polar(16.0, a, 0.4), polar(18.4 + (2.2 if a == 260 or a == 280 else 0), a, 0.4)], 0.65, 0.18, 'silver', (3.4, 6.0))
    W, m0 = blades(9, 3)[0][0], Sc(2.0)
    S = free('estrelas')
    for n in range(26):
        a, r, y = 360 * rnd('va', n), 12 + 7 * rnd('vr', n), 38 * rnd('vy', n) + 1
        x, z, _ = polar(r, a)
        c = S.cell((x, y, z))
        for q in range(-(1 + n % 2), 2 + n % 2):
            S.put((c[0], c[1] + q, c[2]), 'moon', 5)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
            S.put((c[0] + d[0], c[1], c[2] + d[2]), 'moon', 5)
    S.glow_where(lambda p, d, m: GO + 3)
    return [(P, m0, 'y', 0.0, 0.0), (C, m0 @ T(0, 27.4, 5.0), 'z', 0.02, 0.06), (S, m0, 'y', -0.007, 0.0)] \
        + [(w, m, 'y', v, sw) for w, m, _, v, sw in pair(W, (3.0, 20.4, 4.4), 0.62, w=0.035, swing=0.12, base=m0, k=0.8)]


def form(t):
    if t == 'M':
        return {'parts': {}, 'tail': None, 'moves': avatar(), 'skin': 0}
    H, E, O = head(t)
    a, l = arm(t), leg(t)
    return {'parts': {'head': H, 'head@sempre': E, 'head@elmo': O, 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l')}, 'tail': None, 'skin': 1,
            'moves': (lanterns(t) if t <= 5 else []) + (phases(t) if t >= 5 else []) + (steps(t) + stars(t) if t >= 6 else []) + (eclipse(t) if t >= 8 else []) + (mantle() if t == 9 else [])}


if __name__ == '__main__':
    cli('elf_beyond')
