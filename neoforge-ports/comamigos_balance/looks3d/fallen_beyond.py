"""Coração Caído past the Nexus: one form per era, and the Manifestação Primordial (M). The heart outgrows the man: it is caged,
it feeds, it lets go of the ground, bone takes the place of flesh, it is crowned, and at last it wears what is left of him.
4 Relicário            the wings hang behind him like a long coat; a cage of bone and iron over the heart
5 Sorvedouro           the wings open: bone and dark skin; arteries run to a hollow in each palm
6 Errante              wider wings, a blade out of each forearm; he no longer touches the ground
7 Carne de Cristal     bone closes over the flesh
8 Rei Oco              the crown of thorns set in iron, no jaw left
9 Coração Primordial   ribs open like jaws, bare of all he wore but the crown, wings greater than a man; a dagger
                       afloat at his side
M Coração do Vazio     fallen_void.py: a heap of the dead round the beating heart, on its own legs, in a black mantle
usage: python fallen_beyond.py <preview dir> [stages]"""
import math

import fallen_void
import look
from beyond import BODY, HEAD, P2, Sc, T, V, cli, cut, free, pair, polar, repaint, rnd, vnoise, wing  # noqa: F401
from fallen import CY, GLOW, RAMPS, arm, bare, body, drape, fingers, flesh, head, head_over, heart, spike, sym, toes, veins  # noqa: F401
from vox2 import mx

NAMES = {4: 'Relicário', 5: 'Sorvedouro', 6: 'Errante', 7: 'Carne de Cristal', 8: 'Rei Oco', 9: 'Coração Primordial', 'M': 'Coração do Vazio'}
FACE = {'M': (0, 62, -8)}


def ring(P, R, arcs, thick=4, mat='gold', nails=(), nail=3.0):
    """A hoop in the plane of the back, thinner at the ends of each piece."""
    for a0, a1 in arcs:
        whole = a1 - a0 >= 360
        step = 28.0 / R
        for n in range(int((a1 - a0) / step) + 1):
            a = a0 + n * step
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            e = 99 if whole else min(a - a0, a1 - a)
            for k in range(thick if e > 12 else max(1, thick - 1) if e > 6 else 1):
                r = R + (k - (thick - 1) / 2) * V
                P.put(P.cell((r * c, r * s, 0.1)), mat, 3.2 + 1.5 * s + 0.6 * (k - (thick - 1) / 2), 'out')
    for a in nails:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        P.tube([(R * c, R * s, 0.2), ((R + nail) * c, (R + nail) * s, 0.2)], 0.75, 0.2, mat, (3.0, 5.6))


# ---------------------------------------------------------------------- 4 to 8
def head_(t):
    P = head(t)
    if t in (5, 6, 7):                                                   # black tears from both sockets
        sym(lambda s: [P.put(P.cell(((1.9 + 0.3 * (q % 3 == 1)) * s, -1.7 - q * V, -4.7)), 'void', 0.8, 'hug') for q in range(3)])
    if t >= 8:                                                           # the thorns were set in iron afterwards
        P.box(-4.5, 2.5, -5.0, 4.5, 4.0, 4.5, 'gold', 3.2, 'hug')
        for a in range(0, 360, 45):
            c, q = math.cos(math.radians(a + 22)), math.sin(math.radians(a + 22))
            m = 4.4 / max(abs(c), abs(q))
            P.tube([(c * m, 3.6, q * m), (c * m * 1.06, 6.2 + (t - 8), q * m * 1.06)], 0.55, 0.15, 'gold', (2.4, 6.0))
        P.glow_where(lambda p, d, m: 1 if m == 'gold' and d[1] == 0 and 3.0 <= p[1] < 3.5 and int(math.floor((p[0] - p[2]) / V)) % 5 == 0 else 0)
    return P


COAT = (6.6, 8.6, 6.2)                                                   # the wrists of the folded wings, on the body


def coat():
    """Relicário: the wings let down to the ankles like a long coat, one piece a side on a bone of its own. All of it hangs behind the
    arms, clear of their swing; it moves with every step (anims.coat)."""
    out = []
    for s in (1, -1):
        P, W = free('casaco_d' if s > 0 else 'casaco_e'), (COAT[0] * s, *COAT[1:])
        P.tube(mx([(1.6, 3.4, 3.2), (4.4, 4.6, 5.4), COAT], s), 1.1, 0.95, 'bone', (2.4, 4.2), rings=3)
        P.blob(W, 1.35, 'bone', 3.8)
        spike(P, W, (8.4 * s, 13.8, 6.8), 0.95, root=False)
        spike(P, (5.6 * s, 5.6, 6.2), (6.0 * s, 9.8, 8.4), 0.75, root=False)
        drape(P, [[W, (9.6 * s, 2.0, 6.8), (10.6 * s, -6.0, 6.8), (9.2 * s, -15.4, 6.2)],
                  [W, (7.2 * s, 1.0, 7.6), (7.6 * s, -7.0, 8.2), (7.0 * s, -15.8, 7.8)],
                  [W, (4.4 * s, 1.0, 7.4), (3.8 * s, -7.0, 8.2), (3.2 * s, -16.0, 8.4)]],
              [W, (2.0 * s, 4.2, 5.8), (0.3 * s, -4.0, 7.2), (0.0, -15.4, 8.2)], r=0.85, scallop=0.12, billow=-0.6, torn=0.12, seed=9 + s)
        d = [int(round(v / V)) for v in W]                               # about its own wrist
        P.cells = {(c[0] - d[0], c[1] - d[1], c[2] - d[2]): v for c, v in P.cells.items()}
        out.append((P, BODY @ T(*(v * V for v in d)), 'y', 0.0, 0.0))
    return out


def wings(t):
    """Open: long fingers of bone and dark skin between them, nothing of a bird. A little wider at each era."""
    k = {5: 0.76, 6: 0.88, 7: 1.0, 8: 1.12, 9: 1.5}[t]
    S = lambda x, y: (x * k, y * k)
    drop = {5: -5.0, 6: -2.0}.get(t, 0.0)                                # the first time they hardly rise above the head
    P = wing('asa_ossea', (S(5.4, 7.0), S(9.0, 15.4 + drop)), [S(19.0, 22.6 + 1.6 * drop), S(25.0, 11.6 + drop), S(23.4, -0.6), S(16.6, -10.0), S(8.8, -13.6)], S(1.0, -8.0),
             ('bone', 'hide', 'void'), r=0.95 + 0.08 * (t - 5), scallop=0.34, camber=6.0 * k, billow=0.9, torn=0.3 if t < 9 else 0.22, claw='bone', seed=20 + t)
    return pair(P, {8: (4.2, 2.8, 4.6), 9: (4.2, 2.4, 4.4)}.get(t, (3.4, 2.8, 4.0)), {5: 0.44, 6: 0.40, 9: 0.30}.get(t, 0.36), lean=-0.02, w=0.045, swing=0.1)


def body_(t):
    P = body(3, back=False)
    cut(P, lambda p, m: m in ('heart', 'bone'))
    heart(P, 3, -6, 'hug', {4: 1.15, 5: 1.2, 6: 1.25, 7: 1.32, 8: 1.4}[t])
    for k, y in enumerate((3.2, 1.6, 0.0, -1.6)):                        # the cage, shut by hand: bone, then iron; it gives way as the heart grows
        w = 0.0 if t < 7 else 0.5 * (t - 6)
        sym(lambda s: P.tube([(3.9 * s, y + 0.2, -2.4), ((3.9 + w) * s, y + 0.1, -4.4), ((3.0 + w) * s, y - 0.3, -5.4 - w), (((1.9 if k % 2 else 1.5) + 1.4 * w) * s, y - 0.8, -5.6 - 1.4 * w)],
                             0.55, 0.3, 'gold' if k % 2 else 'bone', (2.4, 5.4)))
    for y in (5.0, 3.2, 1.4, -0.4, -2.2):                                # what is left of the spine, outside
        P.tube([(0, y, 2.4), (0, y - 0.5, 4.0)], 0.7, 0.35, 'bone', (2.6, 5.2))
    if t >= 5:                                                           # arteries leaving the chest for the arms, 
        for s in (1, -1):
            P.tube([(1.4 * s, 3.4, -3.4), (3.0 * s, 4.6, -3.4), (4.8 * s, 4.6, -2.6)], 0.85 if t == 5 else 0.62, 0.6, 'flesh', (3.0, 4.6), rings=5)
            P.tube([(1.6 * s, 0.6, -3.4), (3.4 * s, 1.6, -3.6), (4.8 * s, 3.4, -2.0)], 0.5, 0.42, 'flesh', (2.6, 4.2), rings=5)
    if t == 7:                                                           # bone closing over the flanks and the back
        repaint(P, lambda p, m, lay: 'bone' if m in ('flesh', 'void') and lay == 'hug' and (abs(p[0]) > 3.8 or p[2] > 1.8) and vnoise(p[0] / 2.6, p[1] / 3.4, p[2] / 2.6, 183) > 0.45 else None)
    return P


def arm_(t):
    P = arm(3, claws={4: 4.4, 5: 4.8, 6: 5.0, 7: 5.4, 8: 5.8}[t], thorns=False)
    if t == 7:                                                           # bone has taken the place of the flesh
        repaint(P, lambda p, m, lay: 'bone' if m in ('flesh', 'void') and lay == 'hug' and p[1] < 3.4 and vnoise(p[0] / 2.6, p[1] / 3.4, p[2] / 2.6, 181) > 0.4 else None)
    big = {4: 9.6, 5: 9.4, 6: 10.4, 7: 11.4, 8: 12.0}[t]                 # one great thorn on the shoulder, a lesser one beside it
    spike(P, (2.2, 5.8, 0.4), (5.2, big, 1.2), 1.05, root=False)
    if t in (4, 6, 7):
        spike(P, (3.0, 4.6, -0.4), (6.4, 6.8, -0.8), 0.8, root=False)
    if t in (5, 6):                                                      # the arteries go on round the arm, down to the palm
        top = 5.0
        for ph in (0.0, math.pi):
            pts = []
            for q in range(9):
                a, y = ph + q * 0.85, top - 1.35 * q
                pts.append((2.55 * math.cos(a), y, 2.55 * math.sin(a)))
            P.tube(pts, 0.55, 0.34, 'flesh', (3.4, 2.4), rings=9)
        for i in range(-3, 3):                                           # the hollow in the palm drinks light
            for k in range(-3, 3):
                if math.hypot(i + 0.5, k + 0.5) < 3:
                    P.put((i, -13, k), 'void', 0.0)
                    if math.hypot(i + 0.5, k + 0.5) < 2:
                        P.decals.append(((i, -13, k), (0, -1, 0), 3))
        P.glow_where(lambda p, d, m: 2 if m == 'flesh' and math.hypot(p[0], p[2]) > 2.6 and p[1] < 3 and int(math.floor(p[1] / V)) % 5 == 0 and d[1] == 0 else 0)
    if t >= 6:
        spike(P, (2.2, -2.4, 1.0), (5.0, 2.4, 4.0), 0.9)                 # a blade out of the forearm
    return P


def leg_(t):
    P = P2('leg', (2, 6, 2))
    P.crust(lambda x, y, z: 1.0, bare, faces='fbrld', heat=veins(3, -0.06), size=3.8, seed=24, fill='void')
    P.fill_edges()
    toes(P, {4: 2.6, 5: 2.8, 6: 3.2, 7: 3.4, 8: 3.6, 9: 4.0}[t], 0.68)
    if t == 6:                                                           # spurs at the heels: he no longer quite touches the ground
        spike(P, (0.4, -4.2, 2.2), (1.4, -0.6, 6.0), 0.75)
        P.decals += [((i, -13, k), (0, -1, 0), 2) for i in range(-3, 3) for k in range(-3, 3)]
    if t == 7:
        repaint(P, lambda p, m, lay: 'bone' if m in ('flesh', 'void') and vnoise(p[0] / 2.6, p[1] / 3.4, p[2] / 2.6, 182) > 0.4 else None)
        spike(P, (0.2, 0.8, -2.8), (0.6, 3.8, -5.0), 0.75, root=False)
    return P


# ---------------------------------------------------------------------- Primordial
def body5():
    P = P2('body', (4, 6, 2))
    P.crust(lambda x, y, z: 1.0, lambda p, r: 'flesh' if p[1] > 1.5 + 2 * r and p[2] < 2 else 'void', faces='fbrld', heat=veins(3, 0.0), size=4.2,
            seed=42, fill='void', thick=lambda p, r: 2 if p[1] > 3.4 else 1)
    P.fill_edges()
    hole = lambda x, y: (abs(x) / 3.75) ** 2.6 + (abs(y - CY) / 3.9) ** 2.6 < 1.0
    P.cells = {c: v for c, v in P.cells.items() if not (c[2] < -4 and hole((c[0] + 0.5) * V, (c[1] + 0.5) * V))}
    P.decals = [d for d in P.decals if not (d[1] == (0, 0, -1) and hole((d[0][0] + 0.5) * V, (d[0][1] + 0.5) * V))]
    for i in range(-8, 8):
        for j in range(-12, 12):
            if hole((i + 0.5) * V, (j + 0.5) * V):
                P.put((i, j, -5), 'void', 0.0, 'hug')
    heart(P, 3, -6, 'hug', 1.5)
    for (x0, y0), (x1, y1) in (((3.4, 5.0), (1.2, 4.4)), ((-3.4, 4.6), (-1.6, 3.6)), ((3.4, -0.6), (1.8, 0.4)), ((-3.4, -0.4), (-1.4, 0.8)), ((0.6, -2.0), (0.9, -0.6))):
        P.tube([(x0, y0, -2.8), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.4, -3.6), (x1, y1, -3.6)], 0.5, 0.35, 'flesh', (1.4, 3.6))
    for k, y in enumerate((3.4, 1.7, 0.0, -1.7)):                        # ribs thrown open like jaws, ahead of the chest and clear of the arms
        L = (0.95, 1.1, 1.05, 0.85)[k]
        sym(lambda s: P.tube([(3.3 * s, y, -2.3), (3.7 * s, y + 0.6, -4.2), (3.5 * s, y + 0.3, -6.0 * L), (2.1 * s, y - 0.6, -7.6 * L)], 0.62, 0.2, 'bone', (2.0, 5.8)))
    for y in (4.0, 2.4, 0.8, -0.8, -2.4, -4.0):
        P.tube([(0, y, 2.6), (0, y - 0.7, 4.8)], 0.85, 0.3, 'bone', (2.2, 5.4))
    return P


def arm5():
    """Bare: what is under everything he wore. Black flesh, his light in the cracks, and the hand of bone."""
    P = P2('arm', (2, 6, 2))
    P.crust(lambda x, y, z: 0.0 if y > 5.9 and x < -1.4 else 1.0, 'void', faces='fbrltd', heat=veins(3, 0.02), size=3.8, seed=43, fill='void', lvl=3.4)
    P.fill_edges()
    fingers(P, 6.4, 0.7)
    return P


# ---------------------------------------------------------------------- what floats beside the Primordial
def dagger():
    """Guard and pommel of iron, a long blade of bone, his light along the fuller.
    About its own middle, point down."""
    P = P2('adaga', (0, 0, 0))
    for j in range(-21, 5):                                              # the blade: broad shoulders, a waist, a long point
        y = (j + 0.5) * V
        f = (2.5 - y) / 13.0                                             # 0 at the guard, 1 at the point
        w = 2.1 - 0.7 * math.sin(math.pi * min(1.0, f * 1.6)) if f < 0.62 else 2.05 * (1 - f) / 0.38
        for i in range(-4, 4):
            x = abs((i + 0.5) * V)
            if x > max(0.3, w):
                continue
            for k in (-1, 0) if x < w - 0.6 else (0,):
                P.put((i, j, k), 'bone', 5.4 - 1.5 * (x < 0.6) - 1.6 * f + (rnd('ad', i, j) - 0.5) * 0.8, 'out')
            if x < 0.4 and f < 0.72 and (i == 0 or f < 0.4):
                for k in (-1, 0):                                        # a dark groove: his light over pale bone would turn pink
                    P.put((i, j, k), 'void', 0.0, 'out')
                P.decals += [((i, j, -1), (0, 0, -1), 2 if f < 0.4 else 1), ((i, j, 0), (0, 0, 1), 2 if f < 0.4 else 1)]
    ring(P, 4.2, [(205, 335)], 3)                                        # the guard, a broken hoop
    P.cells = {c: v for c, v in P.cells.items() if v[0] != 'gold'} | {(c[0], c[1] + 14, c[2] + d): [v[0], v[1] - 0.6 * d, v[2]] for c, v in P.cells.items() if v[0] == 'gold' for d in (-1, 0)}
    sym(lambda s: P.tube([(3.4 * s, 5.0, 0), (4.8 * s, 6.2, 0), (5.2 * s, 8.0, 0)], 0.75, 0.2, 'gold', (3.4, 5.8)))
    P.tube([(0, 3.0, 0), (0, 7.4, 0)], 0.75, 0.7, 'hide', (4.6, 5.4), rings=4)
    P.blob((0, 8.4, 0), (1.3, 1.2, 1.1), 'gold', 3.4)
    P.tube([(0, 9.0, 0), (0, 11.0, 0)], 0.65, 0.15, 'gold', (3.6, 5.8))
    P.blob((0, 3.2, 0), (0.9, 0.9, 1.3), 'heart', 1.0)
    P.glow_where(lambda p, d, m: 2 if m == 'heart' and d[2] else 0)
    return P


def dark(P):
    """The same dark bed under every light as in fallen.build."""
    best = {}
    for c, d, lv in P.decals:
        if c not in P.cells:
            c = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if c not in P.cells:
                P.put(c, 'void', 0.0, 'hug')
        best[(c, d)] = max(lv, best.get((c, d), 0))
    P.decals = [(c, d, lv) for (c, d), lv in best.items()]


def form(t):
    if t == 'M':
        return {'parts': {}, 'tail': None, 'moves': fallen_void.form(dark), 'skin': 0}
    a, l = arm5() if t == 9 else arm_(t), leg_(t)
    parts = {'head': head_(t), 'body': body5() if t == 9 else body_(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l'), 'head@elmo': head_over(t)}
    moves = wings(t) if t >= 5 else coat()
    if t == 9:
        moves = [(dagger(), T(15.5, 21.0, -7.0) @ Sc(1.3), 'y', 0.05, 0.4)] + moves
    for P in [*parts.values(), *(m[0] for m in moves if not m[0].name.startswith('asa'))]:
        dark(P)
    return {'parts': parts, 'tail': None, 'moves': moves, 'skin': 1}


if __name__ == '__main__':
    cli('fallen_beyond')
