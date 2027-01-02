"""The skeletons of the last guardians, and the page where their movements are seen and judged before they go to the game.
usage: python ultimos_rig.py <game jar> <out.html> atlante|pedra|forja|azhur"""
import importlib
import json
import math
import os
import pickle
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro_rig as R  # noqa: E402
import covil_vol  # noqa: E402
import fim  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from cavaleiro_rig import S01, Soft, blend  # noqa: E402

T3 = lambda q: tuple(float(a) for a in q)
unit = lambda q: np.asarray(q, float) / np.linalg.norm(q)
SIDES = ((1, 'L'), (-1, 'R'))


def limb(name, P, PIV, cut=3.0):
    """A limb of two pieces gives way only at the joint."""
    k = name[2]
    up, lo, end = {'up': ('up', 'fo', 'ha'), 'fo': ('up', 'fo', 'ha'), 'th': ('th', 'sh', 'ft'), 'sh': ('th', 'sh', 'ft')}[name[:2]]
    d = unit(PIV[end + k] - PIV[up + k])
    a = S01(-cut, cut, (P - PIV[lo + k]) @ d)
    return blend(P, (up + k, 1 - a), (lo + k, a))


class Atlante:
    dois = True                                                                  # two eyes
    half = 100
    titulo, obra, chao = 'O Peso do Céu', 'atlante', 32
    place, land, soil = 'city', 'skyland', ('sbrick', 'scrack', 'smoss', 'cob', 'grass', 'dirt', 'podzol', 'gravel', 'black2')
    hot = ('lava', 'lavad')
    metal = ('bronze', 'bronzed', 'edge', 'iron')
    things = [(-24, -12, 9.5, 2.1, 9), (-32, 4, 9.5, 2.1, 9), (24, -16, 10, 2.1, 9), (33, -2, 8.5, 2.1, 8), (-12, -31, 10, 2.1, 9), (10, -33, 9.5, 2.1, 9), (30, -32, 10, 2.1, 9), (-32, -30, 10, 2.1, 9), (30, 14, 8.5, 2.1, 8), (-30, 20, 8, 2.1, 8)]
    olhos, livre = ('head',), 17
    CUT = 9                                                                      # how many pieces the shell of the star breaks into

    def __init__(self):
        import atlante as A
        self.A = A
        U = np.array((0, A.UP, 0.0))
        self.star = A.STAR + U
        pv = lambda q: T3(np.asarray(q, float) + U)
        an = {1: (22, 7, 5), -1: (-25, 7, -7)}
        kn = {1: (24, 34, 12), -1: (-26, 32, 6)}
        self.bones = [('root', None, (0, 0, 0)), ('hips', None, (0, 61, -7)), ('belly', 'hips', (0, 69, -7)), ('chest', 'belly', (0, 83, -4)), ('neck', 'chest', (0, 104, 11)), ('head', 'neck', (0, 106, 22)), ('heart', 'chest', (0, 95, 12)),
                      *[(a + k, None, T3(p)) for s, k in SIDES for a, p in (('up', pv(A.SH[s])), ('fo', pv(A.EL[s])), ('ha', pv(A.HA[s])), ('th', A.HIP + (10.5 * s, 12, 0)), ('sh', kn[s]), ('ft', an[s]))],
                      ('star', None, T3(self.star)), ('chains', None, T3(self.star)), *[('casca%d' % i, None, T3(self.star)) for i in range(self.CUT)]]
        nb = np.array([unit((math.sqrt(max(0, 1 - y * y)) * math.cos(i * 2.39996), y, math.sqrt(max(0, 1 - y * y)) * math.sin(i * 2.39996))) for i in range(self.CUT) for y in [1 - 2 * (i + .5) / self.CUT]])
        self.dirs = nb
        self.pieces = self.sculpt()
        self.bones += [(f + j, None, pv(q)) for s in (1, -1) for f, a, b, c, r in A.fingers(s) for j, q in (('a', a), ('b', b))]
        for i in range(9):
            p = self.pieces.parts['lasca%d' % i]
            self.bones.append(('lasca%d' % i, None, T3(np.argwhere(p.m > 0).mean(0) + .5 + p.o)))
        self.bones.append(('alvo', None, (0, 0, 0)))
        self.solid = [['hips', [-9, 61, -7], [9, 61, -7], 13], ['belly', [0, 69, -7], [0, 82, -4], 14], ['chest', [-13, 90, -3], [13, 90, -3], 15], ['chest', [-10, 103, 0], [10, 103, 0], 13], ['head', [0, 92, 30], [0, 110, 27], 9.5],
                      *[[a + k, T3(p), T3(q), r] for s, k in SIDES for a, p, q, r in (('th', A.HIP + (10.5 * s, 12, 0), kn[s], 10.5), ('sh', kn[s], an[s], 8.5), ('up', pv(A.SH[s]), pv(A.EL[s]), 9), ('fo', pv(A.EL[s]), pv(A.HA[s]), 8))]]
        self.extra = {'astro': T3(self.star), 'raio': A.SR, 'casca': np.round(nb, 4).tolist(), 'palma': {k: [T3(q) for q in A.palm(s)] for s, k in SIDES}, 'dedos': {k: [[f[:2], pv(a), pv(b), pv(c), r] for f, a, b, c, r in A.fingers(s)] for s, k in SIDES}}

    def sculpt(self):
        A = self.A
        A.use()
        self.tex = A.textures()
        self.ids = dict(covil_vol.ID)
        v = A.pieces()
        s = v.parts['star']
        X = np.stack(np.meshgrid(*[np.arange(n) + .5 for n in s.m.shape], indexing='ij'), -1) + s.o - self.star
        rock = np.isin(s.m, [self.ids['rock'], self.ids['rockd']])
        r = np.linalg.norm(X, axis=-1)
        near = (X / np.maximum(r, 1e-6)[..., None]) @ self.dirs.T
        near = near.argmax(-1)
        for i in range(self.CUT):
            v.to('casca%d' % i)
            p, on = v.parts['casca%d' % i], rock & (near == i) & (r > 27.5)
            p.m[on], p.l[on] = s.m[on], s.l[on]
        # what is left is a ball of light: the shell hides it until it opens
        s.m[:] = 0
        s.m[r < 30.0] = self.ids['lavad']
        hot = np.minimum(abs(A.N3(*(X[..., k] + 40 for k in range(3)), 9.0) - .5), abs(A.N3(*(X[..., k] * 1.0 + 9 for k in range(3)), 14.0) - .5))
        s.m[(r < 30.0) & (hot < .075)] = self.ids['lava']
        b = v.parts['banner']
        Z = np.arange(b.m.shape[2]) + .5 + b.o[2]
        for n, on in (('estF', Z > 0), ('estT', Z <= 0)):
            v.to(n)
            q = v.parts[n]
            q.m[:, :, on], q.l[:, :, on] = b.m[:, :, on], b.l[:, :, on]
        del v.parts['banner']
        crumbs(v)
        return v

    def softs(self):
        hang = dict(memory=0.004, drag=0.972, wind=0.7, peso=640, on=['hips', 'thL', 'thR', 'shL', 'shR'], pad=1.2)
        Soft('estF', [[(x, y, z) for x in np.linspace(-13, 15, 5)] for y, z in ((63, 9), (54, 11), (45, 12), (35, 13))], [['hips', 1]], 1, **hang)
        Soft('estT', [[(x, y, z) for x in np.linspace(-15, 16, 6)] for y, z in ((65, -18), (55, -20), (45, -21.5), (34, -23))], [['hips', 1]], 1, **hang)
        for s, k in SIDES:
            Soft('cor' + k, [[(x * s, y, z)] for x, y, z in ((13, 102.5, 24.5), (14, 96, 26.3), (14.6, 90, 27), (15, 84, 26.6), (15, 78, 26))], [['chest', 1]], 1, memory=0.0, drag=0.985, wind=0.05, peso=900, on=['chest', 'belly'], pad=1.5)

    def bind(self, name, P, PIV):
        if name[:2] in ('up', 'fo', 'th', 'sh') and name[2:] in ('L', 'R'):
            return limb(name, P, PIV)
        if name == 'belly':
            a, b = S01(66, 72, P[:, 1]), S01(79, 86, P[:, 1])
            return blend(P, ('hips', 1 - a), ('belly', a * (1 - b)), ('chest', b))
        if name == 'neck':
            a, b = S01(10, 15, P[:, 2]), S01(18, 24, P[:, 2])
            return blend(P, ('chest', 1 - a), ('neck', a * (1 - b)), ('head', b))
        return blend(P, ({'collar': 'chest', 'papers': 'chest'}.get(name, name), 1.0))

    apart = staticmethod(lambda n: n if n.startswith(('star', 'casca', 'lasca', 'chains', 'est', 'cor')) else '')      # what one day is not there hides nothing
    rough = staticmethod(lambda n: n.startswith(('star', 'casca', 'lasca', 'chains')))      # broken stone: in the game, at half the detail
    alone = staticmethod(lambda n: n.startswith(('star', 'casca', 'lasca', 'chains', 'cor', 'est', 'ha', 'ft', 'd0', 'd1', 'd2', 'd3', 'd4')))
    kind = staticmethod(lambda n: 3 if n in ('star', 'heart') or n.startswith(('casca', 'lasca', 'ha', 'fo', 'up', 'd0', 'd1', 'd2', 'd3', 'd4')) else 2)


class Pedra:
    """No body, no cloth: every slab is a bone of its own, and the same slabs are wheel, wall, spear or cage."""
    half = 112
    titulo, obra, chao = 'O que dormia na Pedra', 'pedra', 32
    place, land = 'ends', 'endland'
    hot, metal = ('rune', 'runed', 'eye', 'iris'), ('gold', 'cut')
    things = [(-25, -20, 5, 2.1, 30), (26, -26, 5.5, 2.1, 36), (-12, -37, 5, 2.1, 24), (36, -6, 4.6, 2.1, 20), (-38, -2, 4.6, 2.1, 17), (12, -40, 4.5, 2.1, 33)]
    olhos, livre, dois = ('iris',), 17, False

    def __init__(self):
        import pedra as A
        self.A = A
        A.use()
        self.tex, self.ids = A.textures(), dict(covil_vol.ID)
        v = self.pieces = A.pieces()
        i = lambda *m: [self.ids[q] for q in m]
        o = v.parts['olho']                                                      # what looks comes off what it looks from
        X = np.stack(np.meshgrid(*[np.arange(n) + .5 for n in o.m.shape], indexing='ij'), -1) + o.o - A.EYE
        front = (np.abs(X[..., 0]) < 11.6) & (np.abs(X[..., 1]) < 19.1) & ((X[..., 0] / 11.5) ** 2 + (X[..., 1] / 19.0) ** 2 < 1) & (o.m > 0)
        v.to('iris')
        p = v.parts['iris']
        skin = front & (X[..., 2] > 3)
        p.m[:, :, 1:][skin[:, :, :-1]] = o.m[:, :, :-1][skin[:, :, :-1]]
        o.m[front] = self.ids['eye']
        crumbs(v)
        c = A.EYE + (0, 2, -26)
        rot = lambda *a: A.turn(*a)
        L = []
        for k in range(16):
            n = 'roda%d' % k
            if n in v.parts:
                a, h = 2 * math.pi * (k + .5) / 16, 23 if k % 2 == 0 else 15
                L.append((n, c + np.array((math.sin(a), math.cos(a), 0)) * (60 + h), rot(0, 0, -math.degrees(a)), h))
        L += [('ponta', (0, 44, 0), rot(0, 0, 0), 27), ('ponta1', (17, 52, -4), rot(0, 0, 7), 21), ('ponta-1', (-17, 52, -4), rot(0, 0, -7), 21)]
        for s, pts in ((1, ((57, 92, 6), (68, 82, 17))), (-1, ((-57, 90, 4), (-69, 80, 15)))):
            L += [('ombro%d%d' % (s, k), q, rot(20 * s, 20, s * (48 if k == 0 else 20)), 13 - 2 * k) for k, q in enumerate(pts)]
        hands = {'R': ((83, 104, 34), (-16, -8, -10)), 'L': ((-80, 66, 42), (20, 62, 8))}
        self.bones = [('root', None, (0, 0, 0)), *[(n, None, T3(A.EYE)) for n in ('olho', 'iris', 'nuca', 'testa')], ('palpebraR', None, (20, 112, 1)), ('palpebraL', None, (-20, 112, 1)), ('aro', None, T3(c)), ('cacos', None, (0, 30, 0)), *[(n, None, T3(q)) for n, q, _, _ in L]]
        for k, (q, a) in hands.items():
            M = A.turn(*a)
            s = 1 if k == 'R' else -1
            self.bones.append(('palma' + k, None, T3(q)))
            self.bones += [('dedo%s%d' % (k, j), None, T3(np.array(q) + M @ np.array((-12 + 8 * j, 17.5, 0)))) for j in range(4)]
            self.bones.append(('polegar' + k, None, T3(np.array(q) + M @ np.array((-14.0 * s, -2, 3)))))
        self.bones.append(('alvo', None, (0, 0, 0)))
        self.solid = [['olho', [0, 84, 2], [0, 140, 2], 12], ['palpebraR', [22, 72, 0], [22, 150, 0], 13], ['palpebraL', [-22, 72, 0], [-22, 150, 0], 13], ['palmaR', [83, 95, 33], [83, 115, 33], 13], ['palmaL', [-80, 62, 34], [-80, 70, 52], 13]]
        self.extra = {'lajes': [{'n': n, 'r': np.round(np.asarray(M).ravel(), 5).tolist(), 'h': h} for n, q, M, h in L], 'eixo': T3(c), 'maos': {k: np.round(A.turn(*a).ravel(), 5).tolist() for k, (q, a) in hands.items()}, 'raio': 15}

    def softs(self):
        pass

    def bind(self, name, P, PIV):
        return blend(P, (name, 1.0))

    apart = alone = staticmethod(lambda n: n)
    rough = staticmethod(lambda n: False)
    kind = staticmethod(lambda n: 2 if n in ('olho', 'iris') else 3)


class Forja:
    """An anvil dragged by two arms. Four thin ones work without ever stopping; what it forges comes out of its own chest."""
    half = 112
    titulo, obra, chao = 'A Forja de Corações', 'forja', 32
    place, land = 'hall', 'flat'
    hot, metal = ('lava', 'hot', *['s%d' % (i + 1) for i in range(8)]), ('edge', 'brass', 'iron')
    things = [*[(18.5 * s, z, 7.5, 2.1, 44) for s in (1, -1) for z in (-26, -13, 0, 13)], (0, -37, 14, 2.1, 30)]
    olhos, livre, dois = ('cara',), 13, True

    def __init__(self):
        import forja as A
        self.A = A
        A.use()
        self.tex, self.ids = A.textures(), dict(covil_vol.ID)
        v = self.pieces = A.pieces()
        A.arms_of_old(v)
        crumbs(v)
        W = {s: A.HA[s] + (0, 10, -3) for s in (1, -1)}
        self.bones = [('root', None, (0, 0, 0)), ('base', None, (0, 0, -4)), ('torso', 'base', (0, 56, -8)), ('cara', 'torso', (0, 126, 4)), ('coracao', None, T3(A.HEART)),
                      *[(a + k, None, T3(p)) for s, k in ((1, 'R'), (-1, 'L')) for a, p in (('br', A.SH[s]), ('an', A.EL[s]), ('ma', W[s]))],
                      *[(n + k, None, T3(p)) for n, q in A.ARMS.items() for k, p in zip(('a', 'b', 'c'), q)], *[(n, None, (0, g, 0)) for n, g in A.GRIP.items()], ('alvo', None, (0, 0, 0))]
        self.solid = [['base', [0, 22, -24], [0, 22, 14], 29], ['base', [0, 46, 26], [0, 48, 60], 9], ['torso', [0, 86, -6], [0, 110, -5], 31], ['cara', [0, 122, 20], [0, 152, 18], 13],
                      *[[a + k, T3(p), T3(q), r] for s, k in ((1, 'R'), (-1, 'L')) for a, p, q, r in (('br', A.SH[s], A.EL[s], 15), ('an', A.EL[s], W[s], 14))]]
        self.extra = {'armas': {n: g for n, g in A.GRIP.items()}, 'punho': {k: T3(A.HA[s] - W[s]) for s, k in ((1, 'R'), (-1, 'L'))}, 'raio': 18}

    def softs(self):
        for i, x in enumerate((-26, -13, 0, 14, 27)):
            q = np.array([(x * .5, 84 - 6 * abs(i - 2), -24), (x * .9, 60, -48), (x * 1.3, 18, -56), (x * 1.7, 5, -74), (x * 2.1, 3, -96)], float)
            from cavaleiro import spline
            C, _ = spline([np.array(k) for k in q], 0.5)
            pts = [C[int(t * (len(C) - 1))] for t in np.linspace(0, 1, 9)]
            Soft('veia%d' % i, [[T3(p)] for p in pts], [['torso', 1]], 2, memory=0.002, drag=0.955, wind=0.05, peso=760, on=['base'], pad=5)
        for i, (a, b) in enumerate((((-37, 42, 12), (-41, 14, 20)), ((-36, 42, -20), (-44, 18, -28)), ((37, 42, 6), (43, 16, 12)), ((36, 42, -22), (43, 20, -30)), ((-16, 36, 31), (-19, 18, 37)), ((17, 36, 31), (20, 20, 37)))):
            a, b = np.array(a, float), np.array(b, float)
            pts = [a + (b + (0, -9, 0) - a) * t for t in np.linspace(0, 1, 5)]
            Soft('preso%d' % i, [[T3(p)] for p in pts], [['base', 1]], 1, memory=0.0, drag=0.985, wind=0.05, peso=900, on=['base'], pad=3)

    def bind(self, name, P, PIV):
        if name in ('t1', 't2', 't3', 't4'):
            a, b, c = (PIV[name + k] for k in 'abc')
            d, e = unit(c - a), S01(-4, 4, (P - c) @ unit(c - b) + 5)
            w = S01(-3, 3, (P - b) @ d)
            return blend(P, (name + 'a', 1 - w), (name + 'b', w * (1 - e)), (name + 'c', w * e))
        if name in ('brR', 'brL', 'anR', 'anL'):
            k = name[2]
            w = S01(-4, 4, (P - PIV['an' + k]) @ unit(PIV['ma' + k] - PIV['br' + k])) if name[:2] == 'an' else np.zeros(len(P))
            return blend(P, ('br' + k, 1 - w), ('an' + k, w))
        if name.startswith('chamine'):
            return blend(P, ('torso', 1.0))
        return blend(P, ({'anvil': 'base', 'martelo': 't1c', 'tenaz': 't2c', 'concha': 't3c', 'chave': 't4c'}.get(name, name), 1.0))

    rough = staticmethod(lambda n: n in ('anvil', 't1', 't2', 't3', 't4', 'brR', 'brL', 'anR', 'anL', 'martelo', 'sino') or n.startswith(('veia', 'preso', 'chamine')))
    apart = staticmethod(lambda n: n if n in ('alabarda', 'sino', 'foice', 'espada', 'coracao', 'martelo', 'tenaz', 'concha', 'chave') or n.startswith(('veia', 'preso')) else '')
    alone = staticmethod(lambda n: n not in ('torso', 'anvil', 'coracao', 'cara'))
    kind = staticmethod(lambda n: 2 if n == 'cara' else 3)


class Vareth1:
    """A man in armour, five blocks tall, and a sword that is longer than he is: it is the sword that moves, and the hands go with it."""
    half, titulo, obra, chao = 112, 'Vareth, o Primeiro Forjado', 'vareth1', 32
    arena = 'catedral'
    place, land = 'hall', 'flat'
    hot = ('lava', 'sangue', 'fenda1', 'fenda2', 'fenda3')
    metal = ('aco', 'acod', 'relevo', 'ouro', 'ourod', 'lamina', 'gume')
    fendas = {'fenda1': 5, 'fenda2': 6, 'fenda3': 7}
    things = [*[(18.5 * s, z, 7.5, 2.1, 44) for s in (1, -1) for z in (-26, -13, 0, 13)], (0, -37, 14, 2.1, 30)]
    olhos, livre, dois = ('head',), 13, True
    anim = ('vareth_corpo.js', 'vareth_gestos.js', 'vareth1_anim.js', 'vareth_palco.js')

    def __init__(self):
        import vareth as A
        self.A = A
        A.use()
        self.tex, self.ids, self.escala = A.textures(), dict(covil_vol.ID), A.GRAO
        self.pieces = A.pieces()
        F, A, U = A, A.Altas(), lambda x, y, z: (x, round(float(F.Y(y)), 3), z)       # drawn out upwards: joints from there, and every height written here through U
        J = lambda *q: [(a + k, None, T3(p[s])) for s, k in SIDES for a, p in q]
        self.bones = [('root', None, (0, 0, 0)), ('hips', None, U(0, 43, 0)), ('belly', 'hips', U(0, 47, 0)), ('chest', 'belly', U(0, 54, -.5)), ('neck', 'chest', T3(A.NECK)), ('head', 'neck', T3(A.HEAD)), ('coracao', 'chest', T3(A.HEART)),
                      *J(('up', A.SH), ('fo', A.EL), ('ha', A.HA), ('th', A.HIP), ('sh', A.KNEE), ('ft', A.ANK), ('omb', A.SH)), *[('tas' + k, None, U(8.0 * s, 40.0, 1.0)) for s, k in SIDES], ('carneL', None, T3(A.SH[1])), ('arma', None, T3(A.GRIP)), ('trofeu', None, T3(A.TROFEU)),
                      *[(f + j, None, T3(q)) for s in (1, -1) for f, a, b, c, r in self.dedos(F, A, s) for j, q in (('a', a), ('b', b))], ('alvo', None, (0, 0, 0))]
        q = lambda a: T3(np.asarray(a, float))
        self.solid = [['hips', [-3, 50, 0], [3, 50, 0], 8], ['belly', [0, 55, 0], [0, 62, 0], 7.6], ['chest', [-5, 69, -.6], [5, 69, -.6], 8.6], ['chest', [-11, 75, -1], [11, 75, -1], 6.5], ['head', [0, 86, 1], [0, 88, 1], 6.4],
                      *[[a + k, q(p[s]), q(r[s]), w] for s, k in SIDES for a, p, r, w in (('th', A.HIP, A.KNEE, 5.6), ('sh', A.KNEE, A.ANK, 4.6), ('up', A.SH, A.EL, 4.6), ('fo', A.EL, A.HA, 4.2))]]
        self.extra = {'escala': F.GRAO, 'punho': T3(A.GRIP), 'lamina': [11.5, 11.5 + A.BLADE], 'raio': 4, 'palma': {k: [q(e) for e in F.frame(s)] for s, k in SIDES}, 'dedos': {k: [[f[:2], q(a), q(b), q(c), r] for f, a, b, c, r in self.dedos(F, A, s)] for s, k in SIDES}}

    @staticmethod
    def dedos(F, A, s):
        d = A.HA[s] - A.de[2][s]                                                 # the hands are as they were: only higher
        return [(f, a + d, b + d, c + d, r) for f, a, b, c, r in F.fingers(s)]

    def softs(self):
        V = self.A
        net = lambda top, low, rows: [[(lambda q: T3((q[0], float(V.Y(q[1])), q[2])))(np.array(a, float) + (np.array(b, float) - a) * t) for a, b in zip(top, low)] for t in np.linspace(0, 1, rows)]
        pano = dict(memory=0.003, drag=0.968, wind=0.8, peso=620, pad=1.2)
        legs = ['thL', 'thR', 'shL', 'shR', 'hips']
        Soft('tabF', net([(-4.6, 44, 9.2), (0, 44, 9.9), (4.6, 44, 9.2)], [(-5.6, 7, 12.9), (0, 6, 14.2), (5.6, 7, 12.9)], 7), [['hips', 1]], 1, on=legs, **pano)
        Soft('tabT', net([(-6, 43.5, -8.6), (0, 43.5, -9.4), (6, 43.5, -8.6)], [(-7.4, 7, -12.2), (0, 6, -13.4), (7.4, 7, -12.2)], 6), [['hips', 1]], 1, on=legs, **pano)
        for s, k in SIDES:
            Soft('saia' + k, net(*[[tuple(p * (s, 1, 1)) for p in q] for q in V.SAIA], 6), [['hips', 1]], 1, on=legs, **pano)
        A = [(-13.5, 65.5, -5.6), (-7.5, 66.8, -8.2), (-2.6, 67.3, -9.1), (2.6, 67.3, -9.1), (7.5, 66.8, -8.2), (13.5, 65.5, -5.6)]
        B = [(-17, 3, -16), (-10.5, 2, -20.4), (-3.7, 1.4, -22.8), (3.7, 1.4, -22.8), (10.5, 2, -20.4), (17, 3, -16)]
        Soft('capa', net(A, B, 9), [['chest', 1]], 1, on=['chest', 'hips', 'belly', 'thL', 'thR', 'shL', 'shR', 'upL', 'upR', 'foL', 'foR'], **{**pano, 'wind': 1.0, 'drag': 0.975, 'pad': 2.0})

    def bind(self, name, P, PIV):
        if name[:2] in ('up', 'fo', 'th', 'sh') and name[2:] in ('L', 'R'):
            return limb(name, P, PIV, 2.0) if name[:2] in ('up', 'th') else blend(P, (name, 1.0))
        y = self.A.deY(P[:, 1])
        if name == 'belly':
            a, b = S01(44.5, 48, y), S01(51, 55, y)
            return blend(P, ('hips', 1 - a), ('belly', a * (1 - b)), ('chest', b))
        if name == 'neck':
            a, b = S01(64.5, 67, y), S01(69.5, 72, y)
            return blend(P, ('chest', 1 - a), ('neck', a * (1 - b)), ('head', b))
        return blend(P, ({'gola': 'chest'}.get(name, name), 1.0))

    rough = staticmethod(lambda n: False)
    apart = staticmethod(lambda n: n if n in ('arma', 'ombL', 'carneL', 'trofeu') or n.startswith(('tab', 'saia', 'capa')) else '')
    alone = staticmethod(lambda n: n in ('arma', 'carneL', 'head', 'trofeu') or n.startswith(('tab', 'saia', 'capa', 'd0', 'd1', 'd2', 'd3', 'd4', 'ha', 'ft')))
    kind = staticmethod(lambda n: 2 if n == 'head' else 3)


class Vareth2(Vareth1):
    """The same man, a third larger, one arm that is not his any more. Drawn in the units of the first body; what leaves here is in px of the world."""
    obra, titulo = 'vareth2', 'Vareth, o Coração Insaciável'
    fendas = {'fenda1': 5, 'fenda2': 6, 'fenda3': 7}
    anim = ('vareth_corpo.js', 'vareth_gestos.js', 'vareth2_anim.js', 'vareth_palco.js')

    def __init__(self):
        import vareth as A
        import vareth2 as V2
        self.A, self.vezes = A, V2.VEZES
        V2.use()
        self.tex, self.ids, self.escala = V2.textures(), dict(covil_vol.ID), A.GRAO
        self.pieces = V2.pieces()
        F, A, U = A, A.Altas((V2.SH, V2.EL, V2.HA)), lambda x, y, z: (x, round(float(F.Y(y)), 3), z)       # drawn out upwards: joints from there, and every height written here through U
        q = lambda a: T3(np.asarray(a, float))
        J = lambda *w: [(a + k, None, T3(p[s])) for s, k in SIDES for a, p in w]
        self.bones = [('root', None, (0, 0, 0)), ('hips', None, U(0, 43, 0)), ('belly', 'hips', U(0, 47, 0)), ('chest', 'belly', U(0, 54, -.5)), ('neck', 'chest', T3(A.NECK)), ('head', 'neck', T3(A.HEAD)), ('elmo', None, (0, 87, 1)), ('coroa', None, (0, 91, 1)), ('coracao', 'chest', T3(A.HEART)),
                      *J(('up', A.SH), ('fo', A.EL), ('ha', A.HA), ('th', A.HIP), ('sh', A.KNEE), ('ft', A.ANK), ('omb', A.SH)), *[('tas' + k, None, U(8.0 * s, 40.0, 1.0)) for s, k in SIDES], ('arma', None, T3(A.GRIP)), ('lasca', None, (A.GRIP[0], V2.CABO + 17, 0)),
                      *[(f + j, None, T3(w)) for s in (1, -1) for f, a, b, c, r in self.dedos(V2, A, s) for j, w in (('a', a), ('b', b))], ('alvo', None, (0, 0, 0))]
        self.solid = [['hips', [-3, 50, 0], [3, 50, 0], 8], ['belly', [0, 55, 0], [0, 62, 0], 7.6], ['chest', [-5, 69, -.6], [5, 69, -.6], 8.6], ['chest', [-11, 75, -1], [11, 75, -1], 6.5], ['head', [0, 86, 1], [0, 88, 1], 6.4],
                      *[[a + k, q(p[s]), q(r[s]), w if s < 0 or a in ('th', 'sh') else g] for s, k in SIDES for a, p, r, w, g in (('th', A.HIP, A.KNEE, 5.6, 0), ('sh', A.KNEE, A.ANK, 4.6, 0), ('up', A.SH, A.EL, 4.6, 7.4), ('fo', A.EL, A.HA, 4.2, 6.8))]]
        self.extra = {'escala': F.GRAO * self.vezes, 'punho': T3(A.GRIP), 'lamina': [11.5, 11.5 + A.BLADE], 'raio': 5, 'grosso': {'L': 6.4, 'R': 4.0}, 'palma': {k: [q(e) for e in V2.frame(s)] for s, k in SIDES}, 'dedos': {k: [[f[:2], q(a), q(b), q(c), r] for f, a, b, c, r in self.dedos(V2, A, s)] for s, k in SIDES}}

    def softs(self):
        super().softs()
        for i, (x, y, z, b) in enumerate(((27, 40, -2, 'foL'), (21, 58, 1, 'upL'), (5, 58, 9, 'chest'))):       # blood that burns, in strings
            Soft('fio%d' % i, [[(x, y - 3.0 * j, z)] for j in range(5)], [[b, 1]], 1, memory=0.0, drag=0.965, wind=0.2, peso=700, on=[], pad=0)

    def bind(self, name, P, PIV):
        if name in ('upL', 'foL', 'haL'):
            return blend(P, (name, 1.0))
        return super().bind(name, P, PIV)

    apart = staticmethod(lambda n: n if n in ('arma', 'lasca', 'elmo', 'coroa') or n.startswith(('tab', 'saia', 'capa', 'fio')) else '')
    alone = staticmethod(lambda n: n in ('arma', 'lasca', 'elmo', 'coroa', 'head') or n.startswith(('tab', 'saia', 'capa', 'fio', 'd0', 'd1', 'd2', 'd3', 'd4', 'ha', 'ft')))


class Azhur:
    """The eye and what it is the eye of. Nothing is carved where it stands: every piece has a box of its own, and what hangs (chains, nerves, arms) is a string of nodes."""
    half = 128
    titulo, obra, chao = 'O Olho do Abismo', 'azhur', 32
    sonha = 'vareth1'                                                            # who is in what it remembers: him, his bones and his own movements (azhur_memoria.js)
    dentro = ('Memoria', ('motor.js', 'ultimos_motor.js', 'vareth_corpo.js', 'vareth_gestos.js', 'vareth1_anim.js', 'azhur_memoria.js'))
    place, land = 'azhur_abismo', 'flat'
    hot, metal = (), ('ferro', 'ferroc')
    things = [(-35, -24, 5.5, 2.1, 34), (37, -20, 5, 2.1, 30), (-12, -39, 5, 2.1, 36), (16, -40, 5, 2.1, 30), (-38, 6, 4.5, 2.1, 20), (39, 8, 4.5, 2.1, 15)]
    olhos, livre, dois = (), 17, False

    def __init__(self):
        import azhur as A
        self.A = A
        fim.azhur_abismo = A.abyss
        A.use()
        self.tex, self.ids = A.textures(), dict(covil_vol.ID)
        self.hot = A.LUZ
        self.tipos = np.zeros(64, int)
        for m, k in A.TIPO.items():
            self.tipos[self.ids[m]] = k
        v = self.pieces = A.pieces()
        e = T3(A.E)
        mid = lambda n: T3(np.round(np.argwhere(v.parts[n].m > 0).mean(0) * v.parts[n].px + v.parts[n].o))
        foot = lambda n: (lambda q: (q[0], 0.0, q[2]))(mid(n))
        V = A.VU
        aneis = ['anel%s%d' % (k, h) for k in 'ABC' for h in (0, 1)]
        self.bones = [('root', None, (0, 0, 0)), *[(n, None, e) for n in ('olho', 'globo', 'capR', 'capL', *[a + k for a in ('irisA', 'irisB', 'irisC') for k in 'RL'], 'palS', 'palI', 'selo', *aneis, 'presaA0', 'presaA1', 'manR', 'manL')],
                      *[('olhinho%d' % i, None, T3(A.tail_rest(i)[0] + (0, 0, 9))) for i in range(6)], *[('gota%d' % i, None, mid('gota%d' % i)) for i in range(3)], *[('poca%d' % i, None, (-84.0 + 84 * i, 0, 60.0)) for i in range(3)],
                      *[q for s, k in ((1, 'R'), (-1, 'L')) for q in (('palma' + k, None, T3(A.MAO[s])), *[(n, None, T3(p)) for n, p, *_ in A.finger_points(s)])],
                      ('vulto', None, T3(V)), ('vpeito', None, T3(V - (0, 40, 4))), *[('solta%d' % i, None, mid('solta%d' % i)) for i in range(8)],
                      *[q for x, i in A.GENTE for q in (('gente%d' % i, None, (float(x), 0.0, 40.0)), ('arma%d' % i, None, (x + 5.5, 20.0, 40.0)), *[('perna%s%d' % (k, i), None, (x + 2.2 * s, 10.0, 40.0)) for s, k in SIDES])], ('alvo', None, (0, 0, 0))]
        self.solid = [['olho', [e[0], e[1], e[2]], [e[0], e[1], e[2] + .1], 50]]
        fios = {}
        for n, R0, r in (*[('corr%d' % i, A.chain_rest(i), np.full(10, 5.0)) for i in range(4)], *[('ten%d' % i, A.tent_rest(i), A.tent_r(i, np.linspace(0, 1, A.TN))) for i in range(6)], ('tronco', A.trunk_rest(), A.trunk_r(np.linspace(0, 1, 8))),
                         *[('rabo%d' % i, A.tail_rest(i), np.array((4, 2.6, 1.4))) for i in range(6)], *[('braco' + k, A.arm_rest(s), np.full(14, 10.0)) for s, k in ((1, 'R'), (-1, 'L'))]):
            fios[n] = (R0, r)
        self.fios = fios
        side = lambda n: {'corr': (0, 1, 0), 'tenX': (0, 0, 1), 'tron': (0, 0, 1), 'rabo': (1, 0, 0), 'brac': (1, 0, 0)}['tenX' if n.startswith('ten') else n[:4]]
        eix = {k: [np.round(q, 6).tolist() for q in A.ring(k)] for k in 'ABC'}
        self.extra = {'E': e, 'fios': {n: {'lado': side(n), 'r': np.round(r, 2).tolist()} for n, (_, r) in fios.items()}, 'eixos': eix, 'RA': A.RA, 'RB': A.RB, 'ancoras': [T3(q) for q in A.ANCORAS], 'raio': 15,
                      'dedos': {n: [T3(d), L] for s in (1, -1) for n, p, L, r, d in A.finger_points(s)}, 'globos': [[*e, A.RO], *[[*T3(A.tail_rest(i)[0] + (0, 0, 9)), 8.6] for i in range(6)]]}

    def softs(self):
        for n, (R0, _) in self.fios.items():
            Soft(n, [[T3(p)] for p in R0], [['root', 1]], 1, memory=0, drag=.98, wind=0, peso=0, on=[], pad=0)

    def bind(self, name, P, PIV):
        return blend(P, (name.split('_')[0], 1.0))

    apart = alone = staticmethod(lambda n: n.split('_')[0])
    rough = staticmethod(lambda n: False)                                         # what can be rough was already carved so
    kind = staticmethod(lambda n: 3)


class Vareth3:
    """What the forge made out of him: two legs, four arms and no two alike, on all fours because of what he weighs. The two great arms carry him; the other two do the harm."""
    half, titulo, obra, chao = 120, 'HEARTFORGE', 'vareth3', 32
    place, land = 'hall', 'flat'
    hot = ('lava', 'sangue', 'fenda1', 'fenda2', 'fenda3', 'primor', 'fundo')
    metal = ('aco', 'acod', 'relevo', 'ouro', 'ourod', 'lamina', 'gume')
    arena = 'catedral'
    things = Vareth1.things
    olhos, livre, dois = ('head',), 20, True
    anim = ('vareth3_anim.js', 'vareth3_palco.js')
    fica = ('hum', 'primordial', 'esp', 'porta', 'head', 'mC', 'mL', 'mR', 'foD', 'haD', 'd', 'mart')                 # what does not go to ashes with the rest

    def __init__(self):
        import vareth3 as A
        self.A = A
        A.use()
        self.tex, self.ids, self.escala = A.textures(), dict(covil_vol.ID), A.GRAO
        self.pieces = A.pieces()
        q = lambda a: T3(np.asarray(a, float))
        o = np.zeros(3)
        self.bones = [('root', None, (0, 0, 0)), ('hips', None, q(A.PEL)), ('belly', None, q(A.CIN)), ('chest', None, q(A.PEI)), ('neck', None, q(A.PES)), ('head', None, q(A.CAB)), *[('m' + k, None, q(A.JAW[k])) for k in 'CLR'],
                      *[('porta' + k, None, q(A.DOOR[k])) for k in 'LR'], *[('c%d' % i, None, q(c)) for i, (c, r) in enumerate(A.HEARTS)], ('maoh', None, q(A.MAO_H + (4, -12, -14))),
                      *[(a + k, None, q(p[s])) for s, k in SIDES for a, p in (('th', A.HIP), ('sh', A.KNEE), ('ft', A.ANK))], *[(a + k, None, q(A.ARM[k][i])) for k in 'GDMF' for i, a in enumerate(('up', 'fo', 'ha'))], ('ombD', None, q(A.ARM['D'][0])),
                      *[(n + j, None, q(c)) for k in 'GDF' for n, a, b, e, r in A.dedos(k) for j, c in (('a', a), ('b', b))], *[(n, None, q(A.ARM['M'][2] + unit(A.ARM['M'][2] - A.ARM['M'][1]) * 8 + (11 * s, 0, 0))) for n, s in (('mp0', 1), ('mp1', -1))],
                      *[('cr%d%d' % (i, j), None, (0, 38.0, 0)) for i in range(8) for j in range(6)], ('humT', None, q(o)), ('humH', None, q(o + (0, 57, 5))), *[('humA' + k, None, q(o + (12.5 * s, 50, 2))) for s, k in SIDES], ('humE', None, q(o + (0, 31.5, 20.5))),
                      ('primordial', None, (0, 16, 0)), ('esp1', None, q(2 * np.array(A.V1.GRIP, float))), ('esp2', None, q(2 * np.array(A.V1.GRIP, float) + (0, 105, 0))), ('mart', None, (0, 30, 0)), ('fornalha', None, (0, 0, 0)), ('alvo', None, (0, 0, 0))]
        c = lambda b, p, r, w: [b, q(p), q(r), w]
        self.solid = [c('hips', (-9, 88, -38), (9, 88, -38), 17), c('belly', (0, 100, -30), (0, 112, -22), 18), c('chest', (-13, 145, -8), (13, 145, -8), 30), c('chest', (0, 160, -24), (0, 158, -30), 24), c('head', (0, 172, 36), (0, 170, 54), 15),
                      *[c('th' + k, A.HIP[s], A.KNEE[s], 13) for s, k in SIDES], *[c('sh' + k, A.KNEE[s], A.ANK[s], 9) for s, k in SIDES],
                      *[c(a + k, A.ARM[k][i], A.ARM[k][i + 1], r[i]) for k, r in (('G', (18, 17)), ('D', (14, 13)), ('M', (9, 9)), ('F', (5, 4))) for i, a in enumerate(('up', 'fo'))]]
        self.extra = {'escala': A.GRAO, 'raio': 14, 'bracos': {k: [q(e) for e in A.ARM[k]] for k in 'GDMF'}, 'dedos': {k: [[n, q(a), q(b), q(e), r] for n, a, b, e, r in A.dedos(k)] for k in 'GDF'}, 'coracoes': [[q(e), r] for e, r in A.HEARTS],
                      'tomada': [q(e) for e in A.TOMADA], 'chamine': [[q(b), q(d), r] for a, b, d, r in A.CHIM], 'homem': q(o)}

    def softs(self):
        A = self.A
        net = lambda top, low, rows: [[T3(np.array(a, float) + (np.array(b, float) - a) * t) for a, b in zip(top, low)] for t in np.linspace(0, 1, rows)]
        pano = dict(memory=0.003, drag=0.975, wind=1.0, peso=560, pad=2)
        legs = ['thL', 'thR', 'shL', 'shR', 'hips']
        f = lambda x, y, z: ((x) * 2.1, (y - 44) * 2.1 + 95, (z - 9.6) * 2.1 - 11)
        Soft('tabF', net([f(-5, 44, 9.2), f(0, 44, 9.9), f(5, 44, 9.2)], [f(-5.8, 8, 12.8), f(0, 6, 14.2), f(5.8, 8, 12.8)], 7), [['hips', 1]], 1, on=legs, **pano)
        for s, k in SIDES:
            Soft('capa' + k, net([(8 * s, 176, -24), (24 * s, 172, -30), (40 * s, 160, -24)], [(12 * s, 72 if s < 0 else 92, -84), (34 * s, 66 if s < 0 else 96, -84), (58 * s, 84 if s < 0 else 104, -66)], 7), [['chest', 1]], 2, on=['chest', 'hips', 'belly', 'thL', 'thR'], **{**pano, 'pad': 3})
        for i, pts in enumerate(A.ARRASTA):                                       # chains, and they weigh
            C, _ = covil_vol.spline([np.array(k, float) for k in pts], 0.5)
            ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
            Soft('pende%d' % i, [[T3(C[min(len(C) - 1, int(np.searchsorted(ln, t * ln[-1])))])] for t in np.linspace(0, 1, 10)], [['chest' if i < 2 else 'hips', 1]], 1, memory=0.0, drag=0.988, wind=0.04, peso=900, on=['hips', 'belly', 'thL', 'thR', 'shL', 'shR'], pad=5)

    def bind(self, name, P, PIV):
        if name[:2] in ('up', 'fo', 'th', 'sh') and name[2:] in tuple('GDMFLR'):
            return limb(name, P, PIV, {'G': 7.0, 'F': 2.0, 'M': .1}.get(name[2], 5.0)) if name[:2] in ('up', 'th') else blend(P, (name, 1.0))
        if name == 'belly':
            d = (P - self.A.PEL) @ unit(self.A.PEI - self.A.PEL)
            a, b = S01(2, 14, d), S01(26, 38, d)
            return blend(P, ('hips', 1 - a), ('belly', a * (1 - b)), ('chest', b))
        if name == 'neck':
            a, b = S01(4, 16, P[:, 2]), S01(26, 36, P[:, 2])
            return blend(P, ('chest', 1 - a), ('neck', a * (1 - b)), ('head', b))
        return blend(P, (name, 1.0))

    rough = staticmethod(lambda n: False)
    apart = staticmethod(lambda n: n if n.startswith(('pende', 'cr', 'esp', 'mart', 'fornalha', 'primordial', 'tab', 'capa')) else '')
    alone = staticmethod(lambda n: n not in ('hips', 'belly', 'chest', 'neck', 'upG', 'upD', 'thL', 'thR', 'portaL', 'portaR'))
    kind = staticmethod(lambda n: 2 if n == 'head' else 3)


WHO = {'atlante': Atlante, 'pedra': Pedra, 'forja': Forja, 'vareth1': Vareth1, 'vareth2': Vareth2, 'vareth3': Vareth3, 'azhur': Azhur}


def seen(p):
    """The faces of a piece that look at air; what its neighbours cover for good (tapa) is not air."""
    if getattr(p, 'tapa', None) is None:
        return R.faces(p.m)
    pad, out = np.pad((p.m > 0) | p.tapa, 1), []
    for d, (dx, dy, dz) in enumerate(R.DIRS):
        nb = pad[1 + dx:pad.shape[0] - 1 + dx, 1 + dy:pad.shape[1] - 1 + dy, 1 + dz:pad.shape[2] - 1 + dz]
        q = np.argwhere((p.m > 0) & ~nb)
        out.append(np.c_[q, np.full(len(q), d)])
    return np.concatenate(out)


def paint(b, name, p, whole, hot, metal):
    """Every face of a piece with its colour and what it is (1 metal, 2 and 3 what burns)."""
    F = seen(p)
    i = tuple(F[:, :3].T)
    mat = p.m[i].astype(int)
    own = getattr(p, 'escuro', None)                                             # the shade it had when it was whole
    if own is None:
        on = p.m > 0                                                             # only where there is something of it
        box = tuple(slice(max(0, q[0] - 1), q[-1] + 2) for q in (np.flatnonzero(on.any(a)) for a in ((1, 2), (0, 2), (0, 1))))
        own = np.zeros(p.m.shape, np.float32)
        own[box] = R.blur(np.pad(on[box].astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    dark = (own[i] if b.alone(name) else np.maximum(own[i], 0.5 * own[i] + 0.5 * whole[i]))
    lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
    ax = F[:, 3] // 2
    u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
    rgb, shine = b.tex[mat, t, u], hot[mat]
    rgb = np.where(shine[:, None], rgb, rgb * lit[:, None])
    kind = np.where(shine, b.kind(name), np.where(metal[mat], 1, 0))
    for m, k in getattr(b, 'fendas', {}).items():
        kind = np.where(mat == b.ids[m], k, kind)
    if hasattr(b, 'tipos') and (b.tipos[mat] == 7).any():                        # light in the shape of somebody: not a colour, but where his edges are (r), what the light finds (g) and who he is (b)
        q = np.pad((p.m > 0).astype(np.float32), 1)
        q = sum(np.roll(q, (x, y, z), (0, 1, 2)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1))[1:-1, 1:-1, 1:-1][i] / 27
        h = 3 if p.px == 1 else 2                                                # of somebody made of plates only the ends and the rims burn, not every step of a curve
        far = R.blur(np.pad((p.m > 0).astype(np.float32), 3), h)[3:-3, 3:-3, 3:-3][i]
        edge = np.where(mat == b.ids['memk'], np.clip((.47 - far) / .26, 0, 1) * np.clip((.72 - q) / .2, 0, 1), np.clip((.64 - q) / .24, 0, 1))
        rgb = np.round(np.stack((edge, np.clip((.95 - dark) * 1.4, 0, 1), np.select([mat == b.ids['memk'], mat == b.ids['memf']], [.5, 1.0], 0.0)), 1) * 15) * 17
    if name.startswith(getattr(b, 'fica', '-')):
        kind = kind + 8
    return F, rgb, b.tipos[mat] if hasattr(b, 'tipos') else kind


def ready(who):
    """The guardian, his bones in place: -> him, how each corner follows them, and the whole of what shades itself."""
    b = WHO[who]()
    R.BONES, R.IDX = b.bones, {q[0]: i for i, q in enumerate(b.bones)}
    PIV = {q[0]: np.array(q[2], float) for q in b.bones}
    Soft.all.clear()
    b.softs()
    soft = {s.name: s for s in Soft.all}
    full = None
    for n, p in b.pieces.parts.items():
        if not b.alone(n):
            full = p.m > 0 if full is None else full | (p.m > 0)
    full = next(iter(b.pieces.parts.values())).m < 0 if full is None else full
    whole = R.blur(np.pad(full.astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    return b, lambda n, P: soft[n].bind(P) if n in soft else b.bind(n, P, PIV), whole, *(np.isin(np.arange(64), [b.ids[m] for m in q]) for q in (b.hot, b.metal))


def pieces(jar, who, out):
    """For assar.py: what the game draws of him."""
    b, nets, whole, hot, metal = ready(who)
    out += [(n, p, *paint(b, n, p, whole, hot, metal)) for n, p in b.pieces.parts.items() if (p.m > 0).any()]
    R.Soft = Soft
    return nets


def panos():
    """The nets of whoever was made ready last, as motor.js wants them."""
    def pins(s):
        B, W = blend(s.rest[:s.held].reshape(-1, 3), (s.hold[0][0], 1.0))
        return [[list(map(int, i)), [round(float(q), 4) for q in j]] for i, j in zip(B, W)]
    return [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all]


def sonho(who, fora=('carneL', 'trofeu', 'coracao')):
    """Another guardian as he is remembered: every cube of his and every bone, and the shape only. Before ready(): it leaves his bones behind."""
    from types import SimpleNamespace as N
    b, nets, *_ = ready(who)
    import azhur as Z
    out, fogo = [], {'head': ('sangue', 'lava'), 'arma': ('sangue',), 'ombL': ('sangue',)}
    Q = N(alone=lambda n: True, kind=lambda n: 7, ids={'memk': 1, 'memf': 2}, tipos=np.full(64, 7), tex=np.zeros((64, 16, 16, 3)))
    for n, p in b.pieces.parts.items():
        if n in fora or not (p.m > 0).any():
            continue
        m = (p.m > 0).astype(np.int8)
        m[np.isin(p.m, [b.ids[q] for q in fogo.get(n, ())])] = 2
        F, rgb, kind = paint(Q, n, N(m=m, l=p.l, px=p.px, o=p.o), None, np.ones(64, bool), np.zeros(64, bool))
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = nets(n, (vox + 0.5) * p.px * b.escala + p.o)
        G = F.copy()
        G[:, [0, 2]] += b.half - p.m.shape[0] // 2
        out.append((G, rgb, kind, B[back.ravel()], W[back.ravel()]))
    nodes = sum(s.rows * s.cols for s in Soft.all)
    assert len(b.bones) + nodes <= 256
    return out, {'bones': [[a, c, list(map(float, q))] for a, c, q in b.bones], 'solid': b.solid, 'half': b.half, **b.extra, 'softs': panos()}


def build(jar, who):
    lembra = guarda('sonho_' + WHO[who].sonha, (WHO[who].sonha.rstrip('123') + '.py', 'ultimos_rig.py'), lambda: sonho(WHO[who].sonha)) if hasattr(WHO[who], 'sonha') else None
    b, nets, whole, hot, metal = ready(who)
    HALF, v, grain = b.half, b.pieces, getattr(b, 'escala', 1)
    pal, rec, count = R.Palette(), [], {}
    for name, p in v.parts.items():
        if not (p.m > 0).any():
            continue
        F, rgb, kind = paint(b, name, p, whole, hot, metal)
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = nets(name, (vox + 0.5) * p.px * grain + p.o)
        G = F.copy()
        if grain == 1:
            G[:, :3] = F[:, :3] * p.px + np.round(p.o + (HALF, 0, HALF)).astype(int)
        else:                                                                   # cut finer than a px: the net counts cubes, not px
            G[:, [0, 2]] += HALF - p.m.shape[0] // 2
        G[:, 3] += 8 * (p.px == 2)                                              # big stone is made of bigger cubes
        assert G.min() >= 0 and G[:, [0, 2]].max() < 2 * HALF and G[:, 1].max() < 256, name
        rec.append(R.pack(G, pal(rgb, kind), B[back.ravel()], W[back.ravel()]))
        count[name] = len(F)
    mine = sum(map(len, rec))
    m = np.zeros((2 * HALF, 64, 2 * HALF), np.int8)                              # whoever stands before it: 1.8 blocks
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + HALF:x1 + HALF, y0:y1, z0 + HALF:z1 + HALF] = k
    if grain != 1:
        at = [np.clip(((np.arange(n) + .5 - c) * grain + c).astype(int), 0, n - 1) for n, c in zip(m.shape, (HALF, 0, HALF))]
        m = m[np.ix_(*at)]
    F = R.faces(m)
    rec.append(R.pack(F, pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 0), *blend(F, ('alvo', 1.0))))
    hero = np.concatenate(rec)
    more = {}
    if lembra:
        parts, dados = lembra
        q = np.concatenate([R.pack(G, pal(rgb, kind), B, W) for G, rgb, kind, B, W in parts])
        print('lembrado', len(q))
        more['outro'] = {**dados, 'hero': R.base64.b64encode(q.tobytes()).decode()}
    if getattr(b, 'arena', None):                                                # a place with a machine in it: half of it moves (catedral.py, catedral.js)
        far, size, things, arena = importlib.import_module(b.arena).dados(R, pal)
        return page(b, who, hero, far, size, things, pal, mine, count, arena=arena)
    fim.use()
    tt = fim.textures(jar).reshape(len(covil_vol.MATS), -1, 3).mean(1)
    setattr(fim, b.land, lambda x, z: 2.0 + 0 * x)
    made = getattr(fim, b.place)()
    tv = made[0] if isinstance(made, tuple) else made
    sh, half = tv.shade(), tv.m.shape[0] // 2
    F = R.faces(tv.m)
    i = tuple(F[:, :3].T)
    edge = (F[:, 3] != 2) & ((F[:, 0] == 0) | (F[:, 2] == 0) | (F[:, 0] == 2 * half - 1) | (F[:, 2] == 2 * half - 1)) | (F[:, 1] == 0) | (F[:, 3] == 2) & (F[:, 1] == tv.m.shape[1] - 1)
    near = (np.hypot(F[:, 0] - half + .5, F[:, 2] - half + .5) < 2 * b.livre) & (F[:, 1] < 14)      # nothing to trip on where he walks
    F = F[~edge & (F[:, 1] >= 4) & ~near]
    i = tuple(F[:, :3].T)
    f = tv.m[i].astype(int)
    lit = np.round(np.clip(sh[i] * 1.1 + 0.10 * (np.random.default_rng(1).random(len(F)) - 0.5), 0.3, 1.2) * 12) / 12
    fire = np.isin(f, [covil_vol.ID['candle'], covil_vol.ID['lava']])
    far = R.pack(F, pal(np.where(fire[:, None], (255, 176, 84), tt[f] * lit[:, None]), np.where(fire, 2, 0)))
    return page(b, who, hero, far, tv.m.shape, [[x * 16, z * 16, w * 16, (y - 2) * 16, r * 16] for x, z, r, y, w in b.things], pal, mine, count, **more)


def page(b, who, hero, far, size, things, pal, mine, count, **more):
    grain = getattr(b, 'escala', 1)
    HALF, v, hot = b.half, b.pieces, np.isin(np.arange(64), [b.ids[m] for m in b.hot])
    eyes = []
    for n in b.olhos:
        p = v.parts[n]
        q = (np.argwhere(hot[p.m.astype(int)]) + .5) * grain + p.o
        eyes += [[n, T3(np.round(q[on].mean(0) + (0, 0, 2), 2))] for on in ((q[:, 0] > 0, q[:, 0] <= 0) if b.dois else (q[:, 0] > -999,)) if on.any()]
    nodes = sum(s.rows * s.cols for s in Soft.all)
    print('faces', mine, 'lugar', len(far), 'cores', len(pal.rows), 'ossos', len(b.bones) + nodes, {k: n for k, n in sorted(count.items(), key=lambda q: -q[1])[:int(os.environ.get("TUDO", 8))]})
    assert len(b.bones) + nodes <= 256 and len(pal.rows) < 16384
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()

    k = getattr(b, 'vezes', 1)                                                       # drawn in one size, seen in another
    if k != 1:
        up = lambda q: [float(a) * k for a in q]
        b.bones = [(a, c, up(q)) for a, c, q in b.bones]
        b.solid = [[n, up(p), up(q), r * k] for n, p, q, r in b.solid]
        eyes = [[n, up(q)] for n, q in eyes]
        for s in Soft.all:
            s.rest = s.rest * k
        b.extra = {**b.extra, 'vezes': k, 'punho': up(b.extra['punho']), 'lamina': up(b.extra['lamina']), 'dedos': {n: [[f, up(a), up(c), up(d), r * k] for f, a, c, d, r in L] for n, L in b.extra['dedos'].items()}}
    return {'quem': who, **({'anim': b.anim} if hasattr(b, 'anim') else {}), 'bones': [[a, c, list(map(float, q))] for a, c, q in b.bones], 'solid': b.solid, 'half': HALF, 'olhos': eyes, **b.extra,
            'softs': panos(),
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(far), 'towerN': [int(q) for q in size], 'things': things, **more}


def guarda(nome, arquivos, faz):
    """What takes long to carve, kept until one of its files changes."""
    here = os.path.dirname(os.path.abspath(__file__))
    f, stamp = os.path.join(tempfile.gettempdir(), nome + '_rig.cache'), [(q, os.path.getmtime(os.path.join(here, q))) for q in arquivos]
    try:
        old = pickle.load(open(f, 'rb'))
    except (OSError, EOFError, pickle.UnpicklingError):
        old = (None, None)
    if old[0] != stamp:
        old = (stamp, faz())
        pickle.dump(old, open(f, 'wb'))
    return old[1]


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    who = sys.argv[3]
    src = [os.path.join(here, f) for f in (getattr(WHO[who], 'sonha', who).rstrip('123') + '.py', who.rstrip('123') + '.py', who + '.py', 'ultimos_rig.py', 'fim.py', 'catedral.py') if os.path.exists(os.path.join(here, f))]
    keep = os.path.join(tempfile.gettempdir(), who + '_rig.cache')
    stamp = [os.path.getmtime(f) for f in src]
    old = pickle.load(open(keep, 'rb')) if os.path.exists(keep) else (None, None)
    data = old[1] if old[0] == stamp else build(sys.argv[1], who)
    pickle.dump((stamp, data), open(keep, 'wb'))
    import sons
    page = open(os.path.join(here, 'ultimos_palco.html'), encoding='utf8').read().replace('TITULO', WHO[who].titulo)
    junta = lambda fs: '\n'.join(open(os.path.join(here, g), encoding='utf8').read() for g in fs)
    dentro = 'const %s = (() => {\n%s\n})();\n' % (WHO[who].dentro[0], junta(WHO[who].dentro[1])) if hasattr(WHO[who], 'dentro') else ''      # the other one's scripts, in a room of their own
    page = page.replace('/*anim.js*/', dentro + junta(getattr(WHO[who], 'anim', (who + '_anim.js',))))
    for f, g in (('arena.js', getattr(WHO[who], 'arena', '') + '.js'), ('motor.js', 'motor.js'), ('ultimos_motor.js', 'ultimos_motor.js'), ('ultimos_palco.js', 'ultimos_palco.js'), ('som_palco.js', 'som_palco.js')):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, g), encoding='utf8').read() if g != '.js' else '')
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page.replace('/*DADOS*/', json.dumps({**data, 'sons': sons.pagina(who)}, separators=(',', ':'))))
    print('KB', os.path.getsize(sys.argv[2]) // 1024)
