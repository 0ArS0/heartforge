"""The Dracônico's wings, one pair for each stage: they never shrink nor go away, and each stage adds to the one before.
0 Escamado       two stubs of bone breaking the skin
1 Despertar      three short fingers, the skin still only between their roots: no flight
2 Ascendente     the skin has closed: they glide
3 Ancestral      the whole wing: it beats
4 Dragão da Montanha   slabs of rock along the arm        5 Senhor das Brasas  embers in the skin, a burning edge
6 Soberano dos Céus    a fifth finger, a second claw      7 Coração de Magma   tempered bones, molten seams
8 Dragão Arcaico       a crest of ivory, an old torn edge 9 Dragão Primordial  all of it, at its full size
Used by drac_beyond.py (4-9), by the gallery and the preview (0-3), and by the game itself (client.DragonWings)."""
import math

from beyond import pair, vnoise, wing, free
from vox2 import V, rnd

SIZE = {1: 0.50, 2: 0.76, 3: 1.05, 4: 1.14, 5: 1.23, 6: 1.34, 7: 1.45, 8: 1.58, 9: 1.74}
ELBOW, WRIST, ROOT = (7.4, 3.4), (12.0, 10.8), (1.0, -6.6)      # out before up: clear of the head and the horns
THREE = [(20.0, 17.0), (20.6, 6.0), (13.0, -4.0)]
FOUR = [(21.0, 18.4), (24.6, 8.6), (20.4, -1.6), (13.6, -8.0)]
FIVE = [(19.6, 20.6), (24.8, 13.0), (25.0, 4.4), (20.2, -3.6), (13.4, -8.8)]
SHOULDER, YAW, LEAN = (2.2, 2.6, 3.2), 0.66, 0.0


def stubs():
    """Two knuckles of bone and a first claw, where the wings will be."""
    P = free('asa_toco')
    P.tube([(-0.2, -0.6, -0.8), (0.9, 0.6, 0.6), (2.0, 2.2, 1.5)], 1.05, 0.7, 'obs', (2.2, 4.4), rings=3)
    P.tube([(2.0, 2.2, 1.5), (2.9, 3.4, 1.7), (3.2, 4.7, 1.2)], 0.72, 0.2, 'horn', (2.0, 6.0))
    P.tube([(1.9, 2.0, 1.5), (2.9, 1.5, 2.2), (3.6, 0.5, 2.4)], 0.5, 0.2, 'horn', (1.6, 5.4))
    P.blob((0.2, -0.2, -0.4), (1.3, 1.2, 0.8), 'red', 2.6)
    return P


def crest(P, t, at, bones):
    """What grows on the leading edge: rock, then ivory."""
    k, h = SIZE[t], 'ivory' if t >= 8 else 'horn'
    line = [(0.8, 0.8), bones[0], bones[1]]
    for n, f in enumerate((0.3, 0.62, 0.95, 1.25, 1.52, 1.8)):
        a, b = line[int(f)], line[int(f) + 1]
        q = f - int(f)
        x, y = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d                       # out of the wing, over the arm
        if t in (4, 5):
            w = 1.5 - 0.12 * n
            P.blob(at((x + nx * 0.5, y + ny * 0.5)), (w, w, 1.15), 'rock', 3.0 + 0.5 * (n % 2))
        if t >= 6:
            L = (1.6 + 0.55 * (t - 6)) * k * (1.0 if n % 2 else 0.72)
            P.tube([at((x, y)), at((x + nx * L * 0.6, y + ny * L * 0.6), 0.5), at((x + nx * L - 0.5, y + ny * L), 1.3)], 0.85, 0.2, h, (1.8, 6.0), rings=3)


def sculpt(t):
    k = SIZE[t]
    S = lambda p: (p[0] * k, p[1] * k)
    tips = [S(p) for p in (THREE if t == 1 else FOUR if t < 6 else FIVE)]
    bones, camber = (S(ELBOW), S(WRIST)), 6.0 * k
    lit = {3: 0.80, 4: 0.80, 5: 0.66, 6: 0.63, 7: 0.60, 8: 0.62, 9: 0.58}.get(t)
    veins = lit and (lambda p, f, d: vnoise(p[0] / 3.2, p[1] / 3.2, 7, 98) * 0.55 + 0.45 * d > lit and abs(math.sin(math.pi * f * 3)) < 0.2)
    P = wing('asa', bones, tips, S(ROOT), ('temp' if t >= 7 else 'obs', 'mem', 'red'), r=(0.62, 0.8, 0.95, 1.0, 1.02, 1.05, 1.12, 1.2, 1.32)[t - 1],
             scallop={1: 0.62, 2: 0.30}.get(t, 0.24), camber=camber, claw='ivory' if t >= 8 else 'horn', veins=veins, torn=0.16 if t == 8 else 0.0)
    U = max(p[0] for p in tips)
    at = lambda p, dz=0.0: (p[0], p[1], camber * (max(0.0, p[0]) / U) ** 1.7 + dz)
    if t >= 4:
        crest(P, t, at, bones)
    if t >= 6:                                                               # a claw at the end of every finger, a second one at the wrist
        W = bones[1]
        h = 'ivory' if t >= 8 else 'horn'
        P.tube([at(W), at((W[0] + 1.2, W[1] + 2.0), -0.4), at((W[0] + 1.0, W[1] + 3.8), -1.6)], 0.8, 0.2, h, (2.0, 6.0))
        for a in tips:
            d = math.hypot(a[0] - W[0], a[1] - W[1])
            P.tube([at(a), at((a[0] + (a[0] - W[0]) / d * 1.8, a[1] + (a[1] - W[1]) / d * 1.8), 0.3)], 0.55, 0.2, h, (3.0, 6.0))
    for c, v in P.cells.items():
        if v[0] in ('obs', 'temp'):
            q = rnd('wb', c[0] // 3, c[1] // 3)
            v[0] = 'red' if q > 0.8 else 'cop' if q < 0.08 else v[0]
    if t >= 7:                                                               # seams of lava down the bones
        for c, v in list(P.cells.items()):
            if v[0] == 'temp':
                x, y, _ = P.centre(c)
                if abs(vnoise(x / 2.4, y / 2.4, 3, 41) - 0.5) < 0.045 + 0.01 * (t - 7):
                    P.decals += [(c, (0, 0, s), 2) for s in (-1, 1) if (c[0], c[1], c[2] + s) not in P.cells]
    return P


def wings(t):
    return pair(stubs() if t == 0 else sculpt(t), (2.0, 3.2, 1.9) if t == 0 else SHOULDER, 0.3 if t == 0 else YAW, lean=LEAN)
