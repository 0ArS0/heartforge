"""Skeletons of the race forms, for the animations (anims.py, the gallery and, later, the game).
A bone = [name, parent index or -1, pivot in px (wearer's space, feet y=0, front -z, his right +x), group, label]. A bone turns
about its pivot and takes its children along; at rest nothing is turned, so pieces are stored where they stand.
The worn forms use the wearer's own bones. The incarnations are one sculpture each: split() cuts it, every voxel going
to the nearest bone (capsules along the shapes it was sculpted with), with a shared band at each joint so that no hole
opens when it bends."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vox2 import P2, V  # noqa: E402
import look  # noqa: E402

GROUPS = ('Corpo', 'Cabeça', 'Braços', 'Pernas', 'Asas', 'Cauda', 'Outros')
T, R = look.DP.T, look.DP.R


# ---- the wearer
def human(form):
    """Bones of a worn form; the tail and the wings are added when it has them."""
    B = [['raiz', -1, (0, 12, 0), 'Corpo', 'Corpo inteiro'],
         ['body', 0, (0, 12, 0), 'Corpo', 'Tronco'],
         ['head', 1, (0, 24, 0), 'Cabeça', 'Cabeça'],
         ['arm_r', 1, (5, 22, 0), 'Braços', 'Braço direito'], ['arm_l', 1, (-5, 22, 0), 'Braços', 'Braço esquerdo'],
         ['leg_r', 0, (2, 12, 0), 'Pernas', 'Perna direita'], ['leg_l', 0, (-2, 12, 0), 'Pernas', 'Perna esquerda']]
    if form['tail']:
        for k, M in enumerate(tail_rest(form['tail'])):
            B.append(['tail%d' % k, 1 if k == 0 else len(B) - 1, tuple(float(v) for v in M[:3, 3]), 'Cauda', 'Cauda %d' % (k + 1)])
    for P, M, *_ in form['moves']:
        if P.name.startswith('asa'):
            wing_bones(B, P, M, 1)
        elif P.name == 'adaga':
            B.append(['adaga', 0, tuple(float(v) for v in M[:3, 3]), 'Outros', 'Adaga'])
        elif P.name.startswith('casaco'):
            B.append([P.name, 1, tuple(float(v) for v in M[:3, 3]), 'Asas', 'Asa caída ' + ('direita' if P.name.endswith('_d') else 'esquerda')])
    return B


# ---- wings: four bones a side, as the avian wings of Fantastic Wings (Pau101 and Fuzs, MIT), hinged on the creases of the skin
FOLDS = ('ombro', 'antebraço', 'mão', 'ponta')


def wing_name(k, left):
    return 'asa%s_%s' % (k + 1 if k else '', 'e' if left else 'd')


def wing_bones(B, P, M, parent):
    """Adds the bones of a wing. The sixth entry is the frame a bone turns in: ry = the beat, about its own crease."""
    left, turn = P.name.endswith('_l'), M[:3, :3] / np.cbrt(np.linalg.det(M[:3, :3]))
    side = 'Asa esquerda' if left else 'Asa direita'
    names = [b[0] for b in B]
    if 'asas' not in names:                                              # both together: laid flat in flight by who flies upright or on four legs
        names.append('asas')
        B.append(['asas', parent, (0.0, float(M[1, 3]), float(M[2, 3])), 'Asas', 'As duas asas'])
    parent = names.index('asas')
    for k, (p, q) in enumerate(getattr(P, 'creases', [((0, 0, 0), None)])):
        y = turn[:, 1] if q is None else turn @ (np.array(p, float) - np.array(q, float))
        y = y / np.linalg.norm(y)
        z = turn[:, 2] - y * (turn[:, 2] @ y)
        z = z / np.linalg.norm(z)
        A = np.stack([np.cross(y, z), y, z], 1)
        at = tuple(float(v) for v in (M @ np.array([*p, 1.0]))[:3])
        B.append([wing_name(k, left), parent, at, 'Asas', side + (', ' + FOLDS[k] if hasattr(P, 'creases') else ''), [round(float(v), 5) for v in A.reshape(-1)]])
        parent = len(B) - 1


def wing_split(P):
    """[(bone name, part)] of a wing, cut along its creases."""
    left = P.name.endswith('_l')
    lap = 1.3 if P.name.startswith('asa_ossea') else 0.5     # the widest wings open a gap at the crease with less
    if not hasattr(P, 'creases'):
        return [(wing_name(0, left), P)]
    cells = list(P.cells)
    X = np.array([P.centre(c)[:2] for c in cells])
    s = -1 if left else 1
    dist = []                                                            # signed distance to each crease, outer side positive
    for p, q in P.creases[1:]:
        d = np.array(q[:2], float) - np.array(p[:2], float)
        n = np.array([-d[1], d[0]]) * s / np.linalg.norm(d)
        dist.append((X - np.array(p[:2])) @ n)
    own = np.zeros(len(X), int)
    for k, d in enumerate(dist):
        own = np.where((own == k) & (d > 0), k + 1, own)
    owner, out = dict(zip(cells, own.tolist())), []
    for k in range(4):
        mine = own == k
        for j in (k - 1, k):                                             # the crease itself belongs to both sides
            if 0 <= j < 3:
                mine |= (own == (j if j < k else j + 1)) & (np.abs(dist[j]) < lap)
        Q = Cut(P.name, P.half)
        Q.whole = P
        Q.cells = {c: P.cells[c] for c, m in zip(cells, mine.tolist()) if m}
        Q.decals = [d for d in P.decals if owner.get(d[0], -1) == k]
        out.append((wing_name(k, left), Q))
    return out


def tail_rest(tail):
    """Matrix of each segment at rest, as look.scene places them."""
    M, out = T(0, 18, 0) @ T(*tail['base']), []
    for k in range(tail['segments']):
        rx, ry, rz = look.tail_angles(tail['anim'], tail['segments'], k)
        M = M @ R(0, rx) @ R(1, ry) @ R(2, rz)
        out.append(M)
        M = M @ T(0, 0, tail['length'])
    return out


# ---- the incarnations, in the units they were sculpted in (half size)
def both(name, parent, pivot, group, label, caps):
    """A bone and its mirror. In parent, '*' stands for the side."""
    out = []
    for s, side, word in ((1, '_d', 'direit'), (-1, '_e', 'esquerd')):
        m = lambda p: (p[0] * s, p[1], p[2])
        out.append((name + side, parent.replace('*', side), m(pivot), group, label.replace('*', word), [([m(p) for p in pts], r) for pts, r in caps]))
    return out


DRAGON = [
    ('raiz', '', (0, 9, 1), 'Corpo', 'Corpo inteiro', []),
    ('tronco', 'raiz', (0, 9.4, 1), 'Corpo', 'Tronco', [([(0, 8.6, 8), (0, 9.6, -2)], 3.6), ([(0, 9.6, -2), (0, 9.2, -5.6)], 4.2), ([(0, 13.6, -4), (0, 12.4, 6)], 1.2)]),
    ('pescoco', 'tronco', (0, 11.4, -7.2), 'Cabeça', 'Pescoço', [([(0, 12.2, -8.2), (0, 15.4, -10.2)], 2.7)]),
    ('pescoco2', 'pescoco', (0, 15.6, -10.2), 'Cabeça', 'Pescoço, parte de cima', [([(0, 16.2, -10.4), (0, 20.2, -11.6)], 2.3)]),
    ('cabeca', 'pescoco2', (0, 21.2, -12.2), 'Cabeça', 'Cabeça', [([(0, 22.6, -13.4), (0, 22.1, -16), (0, 21.6, -21)], 1.9)]
     + [([(1.5 * s, 24.4, -13), (2.7 * s, 26.4, -11.2), (3.6 * s, 28.4, -8), (3.5 * s, 31.4, -5.6)], 1.2) for s in (1, -1)]
     + [([(4.0 * s, 28.4, -9.6), (5.6 * s, 30.8, -8.8)], .8) for s in (1, -1)] + [([(2.2 * s, 22.6, -12.6), (4.6 * s, 23.6, -8.4)], 1.3) for s in (1, -1)]),
    ('mandibula', 'cabeca', (0, 20.9, -14.2), 'Cabeça', 'Mandíbula', [([(0, 19.8, -15.4), (0, 19.0, -17.6), (0, 18.5, -20.4)], 1.05)]),
    *both('pata', 'tronco', (3.4, 9.0, -4.8), 'Pernas', 'Pata da frente *a', [([(3.6, 8.4, -4.8), (4.7, 5.4, -3.9)], 2.0), ([(5.2, 7.2, -2.8), (6.2, 8, -1.8)], .8)]),
    *both('mao', 'pata*', (4.7, 5.0, -3.9), 'Pernas', 'Mão da frente *a', [([(4.7, 4.6, -4.0), (4.5, 2.2, -5.4), (4.6, 1.0, -7.2)], 1.5)]),
    *both('coxa', 'raiz', (3.2, 8.8, 7.2), 'Pernas', 'Coxa *a', [([(3.3, 7.8, 7.3), (4.8, 5.2, 5.4)], 2.5), ([(5.4, 5.8, 4.9), (6.6, 6.4, 3.6)], .8)]),
    *both('pe', 'coxa*', (4.9, 4.8, 5.2), 'Pernas', 'Pé *o', [([(4.9, 4.4, 5.6), (4.9, 2.8, 7.8), (4.8, 1.0, 5.6)], 1.5)]),
    ('cauda1', 'raiz', (0, 8.6, 9.6), 'Cauda', 'Cauda 1', [([(0, 8.4, 11), (0, 7.6, 14)], 2.8)]),
    ('cauda2', 'cauda1', (0, 7.6, 14.2), 'Cauda', 'Cauda 2', [([(.2, 7.2, 15), (1.2, 5.0, 19.2)], 2.3)]),
    ('cauda3', 'cauda2', (1.2, 5.0, 19.4), 'Cauda', 'Cauda 3', [([(1.4, 4.8, 20), (3.5, 3.1, 24.2)], 1.8)]),
    ('cauda4', 'cauda3', (3.6, 3.0, 24.4), 'Cauda', 'Cauda 4', [([(3.8, 3.0, 24.8), (6.3, 2.6, 28.4)], 1.4)]),
    ('cauda5', 'cauda4', (6.4, 2.6, 28.6), 'Cauda', 'Ponta da cauda', [([(6.8, 2.8, 29), (9.4, 3.6, 31.6), (10.6, 4.4, 33.6)], 1.4)])]

HORN = [(1.6, 24.4, -1.6), (4.6, 26, .2), (7.4, 25.4, 2), (8.8, 27.6, 1.8), (8, 31.2, 0), (5.8, 33.4, -1.6)]
EARS = [(2, 23, -1), (4.2, 22.4, .6), (4.8, 20.4, .4), (3.8, 19.4, -1.6)]
flip = lambda pts, s: [(x * s, y, z) for x, y, z in pts]
KING = [
    ('raiz', '', (0, 11, 0), 'Corpo', 'Corpo inteiro', []),
    ('quadril', 'raiz', (0, 11.4, 0), 'Corpo', 'Quadril', [([(-1.6, 11.4, 0), (1.6, 11.4, 0)], 2.6)]),
    ('peito', 'quadril', (0, 12.8, 0), 'Corpo', 'Peito', [([(0, 14, 0), (0, 18, .6)], 3.6), ([(-3, 18.4, .6), (3, 18.4, .6)], 3.3), ([(0, 20.6, 1.8)], 2.8), ([(0, 21, 5), (0, 13, 4.4)], 1.4)]),
    ('cabeca', 'peito', (0, 21.8, .2), 'Cabeça', 'Cabeça', [([(0, 23.7, -2.6)], 2.7), ([(0, 23.1, -3.8), (0, 21.8, -8.6)], 1.7)]
     + [(flip(HORN, s), 1.4) for s in (1, -1)] + [(flip(EARS, s), .9) for s in (1, -1)] + [([(1.1 * s, 25.4, -2.6), (1.4 * s, 30, -3.4)], .8) for s in (1, -1)]),
    ('mandibula', 'cabeca', (0, 21.4, -3.2), 'Cabeça', 'Mandíbula e barba', [([(0, 20.6, -4.4), (0, 19.2, -7.4)], 1.1), ([(0, 18.6, -7.3), (0, 15.8, -6.8)], .9)]),
    *both('braco', 'peito', (5.4, 20, .4), 'Braços', 'Braço grande *o', [([(6.0, 20, .4)], 2.5), ([(6.6, 19.4, .4), (8.7, 16.8, .2)], 1.9), ([(7.4, 23.4, .8), (8.4, 26.4, 1.6)], 1), ([(9, 22, 1.2), (11.2, 23, 2)], .9)]),
    *both('antebraco', 'braco*', (8.9, 16.3, .1), 'Braços', 'Antebraço grande *o', [([(9.1, 15.6, 0), (9.6, 13.6, -.8), (9.4, 10.2, -3)], 1.9), ([(9.4, 9, -3.5), (9.6, 6, -4)], 2), ([(10.4, 13.4, 0), (12, 15.6, 1.8)], .9)]),
    *both('bracinho', 'peito', (4.4, 15.8, -.6), 'Braços', 'Braço menor *o', [([(5.2, 14.6, -1.6), (6.6, 12.6, -2.6), (7, 11.6, -5.4), (6.6, 13, -7.4)], 1.3), ([(6.4, 13.8, -7.8), (6.4, 16.2, -8)], 1.2)]),
    *both('coxa', 'raiz', (2.6, 10.4, .2), 'Pernas', 'Coxa *a', [([(3.0, 9.4, -.4), (3.7, 7.9, -1.6)], 2.4)]),
    *both('perna', 'coxa*', (3.8, 7.4, -1.7), 'Pernas', 'Perna *a', [([(3.8, 6.9, -1), (3.8, 4.8, 1.6)], 1.6)]),
    *both('casco', 'perna*', (3.8, 4.4, 1.7), 'Pernas', 'Casco *o', [([(3.8, 4.0, 1.4), (3.8, .8, -.8)], 1.4)]),
    ('tanga_f', 'quadril', (0, 11.4, -2.4), 'Outros', 'Pano da frente', [([(0, 9.6, -2.7), (.2, 2.6, -3.2)], 1.3)]),
    ('tanga_t', 'quadril', (0, 11.4, 2.6), 'Outros', 'Pano de trás', [([(0, 9.2, 3), (-.3, 2.2, 4.2)], 1)]),
    ('cauda1', 'quadril', (0, 11, 2.8), 'Cauda', 'Cauda 1', [([(.1, 10, 3.8), (.4, 8, 5.4)], 1.2)]),
    ('cauda2', 'cauda1', (.4, 8, 5.4), 'Cauda', 'Cauda 2', [([(.6, 7.4, 6), (1.6, 4.6, 8.6)], 1.2)]),
    ('cauda3', 'cauda2', (1.6, 4.6, 8.6), 'Cauda', 'Ponta da cauda', [([(2, 4.3, 9), (4.4, 3.2, 11.8), (7.6, 4.4, 14), (9, 5.4, 15.6)], 1.3)])]

GROVE = [
    ('raiz', '', (0, 8, 1.6), 'Corpo', 'Corpo inteiro', []),
    ('tronco', 'raiz', (0, 9, 1.6), 'Corpo', 'Tronco', [([(0, 8.8, 1.7), (0, 16.6, -.4)], 4.2), ([(-3.6, 17.6, .2), (3.6, 17.6, .2)], 4.3)]),
    ('copa', 'tronco', (0, 20.6, 2.2), 'Outros', 'Copa do meio', [([(0, 23, 2.6), (0, 29, 3.8)], 1.2), ([(0, 32.6, 4)], 6), ([(-3.4, 26.6, 6.8)], 3.9), ([(4.4, 25.4, 6.4)], 3.4)]),
    *both('copa_l', 'tronco', (7.4, 20.8, .2), 'Outros', 'Copa *a', [([(8, 23.4, .5), (9, 27, 1)], 1.3), ([(9, 28.8, 1)], 5), ([(12.6, 21.6, .3), (14.2, 22.6, .4)], 3), ([(7.2, 25, -2.6), (7.2, 20.6, -2.6)], .8), ([(12.7, 24, .7), (12.7, 19, .7)], .8), ([(15.6, 20.4, .4), (15.6, 16.6, .4)], .9)]),
    ('cabeca', 'tronco', (0, 19.4, -2), 'Cabeça', 'Cabeça', [([(0, 20.7, -4.2)], 3.1), ([(-1.4, 17.4, -6.7), (-1, 12.4, -6.4)], 1.3), ([(1.4, 17.4, -6.7), (1, 12.4, -6.4)], 1.3)]
     + [(flip([(2, 22.8, -2.8), (3.6, 26, -3), (6, 28.4, -4.4), (6.4, 31.4, -5.2)], s), 1) for s in (1, -1)] + [(flip([(3.2, 26.2, -3.6), (3.6, 30.4, -6)], s), .8) for s in (1, -1)]),
    *both('braco', 'tronco', (7, 18.8, -.4), 'Braços', 'Braço *o', [([(7.4, 18.4, -.5)], 3), ([(7.8, 17.6, -.7), (10, 14.2, -1.5)], 2.4)]),
    *both('antebraco', 'braco*', (10.3, 13.6, -1.8), 'Braços', 'Punho *o', [([(10.4, 12.8, -2.2), (10.6, 9.6, -3.6), (9.6, 3.8, -5.6)], 2.5), ([(9.4, 2.2, -6.6)], 3.4), ([(10.8, 9.6, -4)], 3.2)]),
    *both('perna', 'raiz', (2.6, 8.2, 1.5), 'Pernas', 'Perna *a', [([(2.6, 7.6, 1.5), (3.5, 5.6, 1.1)], 2.3)]),
    *both('pe', 'perna*', (3.6, 5.0, 1.1), 'Pernas', 'Pé de raiz *o', [([(3.6, 4.4, 1.2), (3.6, 1.4, 1.8)], 2.2), ([(3.6, .5, 1.8)], 4.2)])]

ANTLER = [(1.4, 30.6, -.8), (3, 33, -.6), (6, 35.2, .2), (7.4, 39.4, .6), (6, 43.4, 0)]
BOW = [(-10.8, 21.6, -4), (-11.6, 25.6, -5.8), (-11.4, 30.2, -5), (-11, 33.4, -2.4)]
MOON = [
    ('raiz', '', (0, 14, 0), 'Corpo', 'Corpo inteiro', []),
    ('peito', 'raiz', (0, 16, 0), 'Corpo', 'Peito', [([(0, 16.4, 0), (0, 21.4, -.2)], 2.4), ([(-2.8, 22.4, 0), (2.8, 22.4, 0)], 2), ([(-2.6, 23.4, 0), (-7.2, 24.6, .4)], 1.4), ([(2.6, 23.4, 0), (7.2, 24.6, .4)], 1.4), ([(0, 15.4, -2.4)], 1.2)]),
    ('saia', 'raiz', (0, 15.4, 0), 'Outros', 'Manto', [([(0, 14.4, 0), (0, 9.6, 0)], 3.6)]),
    ('barra', 'saia', (0, 8.8, 0), 'Outros', 'Barra do manto', [([(0, 7.4, 0), (0, 2, 0)], 5.6)]),
    ('cabeca', 'peito', (0, 24.4, -.2), 'Cabeça', 'Cabeça', [([(0, 28, .2)], 3.4)] + [(flip(ANTLER, s), 1.1) for s in (1, -1)]
     + [(flip([(6, 35.2, .2), (9, 36, .8), (11.4, 39.2, 1.2)], s), 1) for s in (1, -1)] + [(flip([(7.3, 38.4, .5), (9.8, 40.8, .4), (10.2, 44.2, 0)], s), .8) for s in (1, -1)]
     + [(flip([(3, 33, -.6), (2.4, 35.8, -1.8), (3, 38.8, -2.6)], s), .8) for s in (1, -1)] + [(flip([(2.8, 27.6, .3), (6.2, 30, 2.8)], s), 1) for s in (1, -1)] + [(flip([(9, 35, .8), (9, 32.6, .8)], s), .9) for s in (1, -1)] + [(flip([(5.2, 34, .8), (5.2, 32, .8)], s), .9) for s in (1, -1)]),
    ('capuz', 'cabeca', (0, 27, 2.4), 'Outros', 'Pontas do capuz', [([(x, 25.4, 3.1), (x * 1.2, y, 3.8)], .9) for x, y in ((-2.2, 19.6), (-.8, 17.6), (.8, 18.2), (2.2, 20))]),
    *[b for b in both('braco', 'peito', (3.6, 22.8, 0), 'Braços', 'Braço direito, da lua', [([(4.2, 22.2, 0), (5.6, 20.6, -.2), (6.5, 19.2, -1.2)], 1.2)]) if b[0].endswith('_d')],
    ('antebraco_d', 'braco_d', (6.6, 18.9, -1.6), 'Braços', 'Mão direita', [([(6.5, 18.6, -2.4), (6.2, 18, -6)], 1.1), ([(5.9, 19, -7.9)], 1.4), ([(6.2, 21, -7.4)], 1.5)]),
    ('manga_d', 'braco_d', (6.6, 18.6, -1.2), 'Outros', 'Manga direita', [([(7, 17, -.6), (7.3, 9, .8)], 1.4)]),
    ('braco_e', 'peito', (-3.6, 22.8, 0), 'Braços', 'Braço esquerdo, do arco', [([(-4.2, 22.4, -.1), (-6, 21.4, -.6), (-7.8, 20.6, -1.9)], 1.2)]),
    ('antebraco_e', 'braco_e', (-8.2, 20.4, -2.2), 'Braços', 'Antebraço esquerdo', [([(-8.6, 20.4, -2.4), (-10.2, 20.6, -3.4)], 1.1)]),
    ('manga_e', 'braco_e', (-7, 20.6, -1.4), 'Outros', 'Manga esquerda', [([(-7.2, 18.4, -.8), (-7.3, 10.4, .8)], 1.5)]),
    ('arco', 'antebraco_e', (-10.8, 20.6, -3.8), 'Outros', 'Arco', [([(-10.8, 20.6, -3.9)], 1.1), (BOW, 1), ([(x, 41.2 - y, z) for x, y, z in BOW], 1), ([(-10.9, 8.4, -2), (-10.9, 32.8, -2)], .5)]),
    ('flecha', 'arco', (-10.6, 20.6, -4), 'Outros', 'Flecha de luar', []),
    ('lua', 'peito', None, 'Outros', 'Crescente', [])]

# each piece of the Coração do Vazio is sculpted apart, about its own bone (fallen_void.PIVOT)
HEART = [
    ('raiz', '', (0, 14, 1), 'Corpo', 'Corpo inteiro', []),
    ('costelas', 'raiz', None, 'Corpo', 'Ninho de costelas', []), ('coracao', 'costelas', None, 'Corpo', 'Coração', []),
    ('cranios', 'costelas', None, 'Cabeça', 'Monte de caveiras', []), ('mascara', 'cranios', None, 'Cabeça', 'Caveira coroada', []),
    ('ossos_a', 'costelas', None, 'Pernas', 'Pernas penduradas, de fora', []), ('ossos_b', 'costelas', None, 'Pernas', 'Pernas penduradas, de dentro', []),
    ('perna_d', 'raiz', None, 'Pernas', 'Coxa direita', []), ('canela_d', 'perna_d', None, 'Pernas', 'Canela direita', []),
    ('perna_e', 'raiz', None, 'Pernas', 'Coxa esquerda', []), ('canela_e', 'perna_e', None, 'Pernas', 'Canela esquerda', []),
    ('braco_d', 'costelas', None, 'Braços', 'Braço da lâmina', []), ('antebraco_d', 'braco_d', None, 'Braços', 'Lâmina', []),
    ('braco_e', 'costelas', None, 'Braços', 'Braço esquerdo', []), ('antebraco_e', 'braco_e', None, 'Braços', 'Garra esquerda', []),
    ('manto', 'costelas', None, 'Outros', 'Manto', []), ('barra_d', 'manto', None, 'Outros', 'Manto, lado direito', []),
    ('barra_t', 'manto', None, 'Outros', 'Manto, costas', []), ('barra_e', 'manto', None, 'Outros', 'Manto, lado esquerdo', [])]

RIGS = {'dragao': DRAGON, 'rei': KING, 'bosque': GROVE, 'lua': MOON, 'coracao': HEART}
RIG_OF = {'draconico': 'dragao', 'demon': 'rei', 'ent': 'bosque', 'elfo': 'lua', 'fallen': 'coracao'}
WINGS_ON = {'dragao': 'tronco', 'rei': 'peito', 'lua': 'peito'}
WHOLE = ('dragao', 'rei', 'avatar')                             # the sculpture to cut
FREE = {'lua': 'lua', **{b[0]: b[0] for b in HEART[1:]}}   # pieces that hang from a bone of their own
BAND = 0.9                                                               # px (half size) shared on each side of a joint


def _dist(X, caps):
    best = np.full(len(X), 1e9)
    for pts, r in caps:
        for a, b in (zip(pts, pts[1:]) if len(pts) > 1 else [(pts[0], pts[0])]):
            a, b = np.array(a, float), np.array(b, float)
            ab = b - a
            t = np.clip((X - a) @ ab / max(1e-9, ab @ ab), 0, 1)[:, None]
            best = np.minimum(best, np.linalg.norm(X - a - t * ab, axis=1) - r)
    return best


class Cut(P2):
    """Some of the voxels of a sculpture, painted as in the whole."""
    whole = None

    def normal(self, c):
        return self.whole.normal(c)


def bones_of(key, form):
    """The skeleton of an incarnation, in px."""
    spec, at = RIGS[RIG_OF[key]], {}
    for P, M, *_ in form['moves']:
        name = FREE.get(P.name)
        if name:
            at[name] = tuple(float(v) for v in M[:3, 3])
    names = [b[0] for b in spec]
    B = [[n, names.index(parent) if parent else -1, at[n] if pivot is None else tuple(2.0 * v for v in pivot), group, label] for n, parent, pivot, group, label, _ in spec]
    for P, M, *_ in form['moves']:
        if P.name.startswith(('asa', 'luar')):
            wing_bones(B, P, M, names.index(WINGS_ON[RIG_OF[key]]))
    return B


def split(key, P):
    """[(bone index, part)] of the sculpture P."""
    spec = RIGS[RIG_OF[key]]
    names = [b[0] for b in spec]
    parent = [names.index(b[1]) if b[1] else -1 for b in spec]
    cells = list(P.cells)
    X = np.array([P.centre(c) for c in cells])
    D = np.stack([_dist(X, b[5]) if b[5] else np.full(len(X), 1e9) for b in spec])
    own = D.argmin(0)
    near = D.min(0)
    owner = dict(zip(cells, own.tolist()))
    out = []
    for i in range(len(spec)):
        mine = own == i
        if not mine.any():
            continue
        share = mine.copy()                                              # the band across the joints with the parent and the children
        for j in range(len(spec)):
            if j != i and (parent[i] == j or parent[j] == i):
                share |= (own == j) & (D[i] - near < BAND)
        Q = Cut(P.name, P.half)
        Q.whole = P
        Q.cells = {c: P.cells[c] for c, m in zip(cells, share.tolist()) if m}
        Q.decals = [d for d in P.decals if owner.get(d[0], -1) == i]
        out.append((i, Q))
    return out


def bone_at(key, p):
    """The bone nearest to a point in px: where a flame stands."""
    spec = RIGS[RIG_OF[key]]
    X = np.array([p], float) / 2
    return int(np.argmin([_dist(X, b[5])[0] if b[5] else 1e9 for b in spec]))


# ---- on which bone each flame of a worn form stands: the sculptures ask fire.spot for the point
def watch(fire, where):
    spot, tail_spot = fire.spot, fire.tail_spot
    key = lambda p: tuple(round(v, 4) for v in p)

    def on_bone(bone, p):
        q = spot(bone, p)
        where[key(q)] = bone
        where.setdefault(key((-q[0], *q[1:])), bone.replace('_r', '_l'))
        return q

    def on_tail(tail, p):
        q = tail_spot(tail, p)
        where[key(q)] = 'tail%d' % (tail['segments'] - 1)
        return q
    fire.spot, fire.tail_spot = on_bone, on_tail


def arrow():
    """The arrow of moonlight the Avatar da Lua shoots: only the animations show it."""
    P = P2('flecha', (0, 0, 0))
    P.tube([(-10.6, 20.6, 3.0), (-10.6, 20.6, -9.0)], 0.34, 0.34, 'moon', (5, 6))
    P.tube([(-10.6, 20.6, -8.6), (-10.6, 20.6, -11.4)], 0.95, 0.12, 'moon', (4, 6))
    for s in (1, -1):
        P.plate((-10.6, 20.6, 1.4), (-10.6, 20.6, 3.4), (-10.6 + 1.5 * s, 20.6, 4.2), 0.6, 'pearl', (3, 6))
        P.plate((-10.6, 20.6, 1.4), (-10.6, 20.6, 3.4), (-10.6, 20.6 + 1.5 * s, 4.2), 0.6, 'pearl', (3, 6))
    P.glow_where(lambda p, d, m: 6 if m == 'moon' else 0)
    return P
