"""The skeletons of the last guardians, and the page where their movements are seen and judged before they go to the game.
usage: python ultimos_rig.py <game jar> <out.html> atlante|pedra|forja"""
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

HALF = 100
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
        for i in range(9):
            p = self.pieces.parts['lasca%d' % i]
            self.bones.append(('lasca%d' % i, None, T3(np.argwhere(p.m > 0).mean(0) + .5 + p.o)))
        self.bones.append(('alvo', None, (0, 0, 0)))
        self.solid = [['hips', [-9, 61, -7], [9, 61, -7], 13], ['belly', [0, 69, -7], [0, 82, -4], 14], ['chest', [-13, 90, -3], [13, 90, -3], 15], ['chest', [-10, 103, 0], [10, 103, 0], 13], ['head', [0, 92, 30], [0, 110, 27], 9.5],
                      *[[a + k, T3(p), T3(q), r] for s, k in SIDES for a, p, q, r in (('th', A.HIP + (10.5 * s, 12, 0), kn[s], 10.5), ('sh', kn[s], an[s], 8.5), ('up', pv(A.SH[s]), pv(A.EL[s]), 9), ('fo', pv(A.EL[s]), pv(A.HA[s]), 8))]]
        self.extra = {'astro': T3(self.star), 'raio': A.SR, 'casca': np.round(nb, 4).tolist(), 'mao': {k: T3(A.HA[s] + U) for s, k in SIDES}}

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

    alone = staticmethod(lambda n: n.startswith(('star', 'casca', 'lasca', 'chains', 'cor', 'est', 'ha', 'ft')))
    kind = staticmethod(lambda n: 3 if n in ('star', 'heart') or n.startswith(('casca', 'lasca', 'ha', 'fo', 'up')) else 2)


WHO = {'atlante': Atlante}


def build(jar, who):
    b = WHO[who]()
    v, tex = b.pieces, b.tex
    R.BONES, R.IDX = b.bones, {q[0]: i for i, q in enumerate(b.bones)}
    PIV = {q[0]: np.array(q[2], float) for q in b.bones}
    Soft.all.clear()
    b.softs()
    soft = {s.name: s for s in Soft.all}
    nets = lambda n, P: soft[n].bind(P) if n in soft else b.bind(n, P, PIV)
    full = None
    for n, p in v.parts.items():
        if not b.alone(n):
            full = p.m > 0 if full is None else full | (p.m > 0)
    whole = R.blur(np.pad(full.astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    pal, rec, count = R.Palette(), [], {}
    hot = np.isin(np.arange(64), [b.ids[m] for m in b.hot])
    metal = np.isin(np.arange(64), [b.ids[m] for m in b.metal])
    for name, p in v.parts.items():
        if not (p.m > 0).any():
            continue
        F = R.faces(p.m)
        i = tuple(F[:, :3].T)
        mat = p.m[i].astype(int)
        own = R.blur(np.pad((p.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        dark = (own if b.alone(name) else np.maximum(own, 0.5 * own + 0.5 * whole))[i]
        lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
        ax = F[:, 3] // 2
        u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
        rgb, shine = tex[mat, t, u], hot[mat]
        rgb = np.where(shine[:, None], rgb, rgb * lit[:, None])
        kind = np.where(shine, b.kind(name), np.where(metal[mat], 1, 0))
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = nets(name, vox + p.o + 0.5)
        G = F.copy()
        G[:, [0, 2]] += HALF - p.m.shape[0] // 2
        assert G.min() >= 0 and G[:, [0, 2]].max() < 2 * HALF and G[:, 1].max() < 256, name
        rec.append(R.pack(G, pal(rgb, kind), B[back.ravel()], W[back.ravel()]))
        count[name] = len(F)
    mine = sum(map(len, rec))
    m = np.zeros((2 * HALF, 64, 2 * HALF), np.int8)                              # whoever stands before it: 1.8 blocks
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + HALF:x1 + HALF, y0:y1, z0 + HALF:z1 + HALF] = k
    F = R.faces(m)
    rec.append(R.pack(F, pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 0), *blend(F, ('alvo', 1.0))))
    hero = np.concatenate(rec)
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
    eyes = []
    for n in b.olhos:
        p = v.parts[n]
        q = np.argwhere(hot[p.m.astype(int)]) + .5 + p.o
        eyes += [[n, T3(np.round(q[on].mean(0) + (0, 0, 2), 2))] for on in ((q[:, 0] > 0, q[:, 0] <= 0) if len(b.olhos) == 1 else (q[:, 0] > -999,)) if on.any()]
    nodes = sum(s.rows * s.cols for s in Soft.all)
    print('faces', mine, 'lugar', len(far), 'cores', len(pal.rows), 'ossos', len(b.bones) + nodes, {k: n for k, n in sorted(count.items(), key=lambda q: -q[1])[:8]})
    assert len(b.bones) + nodes <= 256 and len(pal.rows) < 16384
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()

    def pins(s):
        B, W = blend(s.rest[:s.held].reshape(-1, 3), (s.hold[0][0], 1.0))
        return [[list(map(int, i)), [round(float(q), 4) for q in j]] for i, j in zip(B, W)]
    return {'quem': who, 'bones': [[a, c, list(map(float, q))] for a, c, q in b.bones], 'solid': b.solid, 'half': HALF, 'olhos': eyes, **b.extra,
            'softs': [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all],
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(far), 'towerN': [int(q) for q in tv.m.shape], 'things': [[x * 16, z * 16, w * 16, (y - 2) * 16, r * 16] for x, z, r, y, w in b.things]}


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    who = sys.argv[3]
    src = [os.path.join(here, f) for f in (who + '.py', 'ultimos_rig.py', 'fim.py')]
    keep = os.path.join(tempfile.gettempdir(), who + '_rig.cache')
    stamp = [os.path.getmtime(f) for f in src]
    old = pickle.load(open(keep, 'rb')) if os.path.exists(keep) else (None, None)
    data = old[1] if old[0] == stamp else build(sys.argv[1], who)
    pickle.dump((stamp, data), open(keep, 'wb'))
    import sons
    page = open(os.path.join(here, 'ultimos_palco.html'), encoding='utf8').read().replace('TITULO', WHO[who].titulo)
    for f, g in (('motor.js', 'motor.js'), ('anim.js', who + '_anim.js'), ('ultimos_palco.js', 'ultimos_palco.js'), ('som_palco.js', 'som_palco.js')):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, g), encoding='utf8').read())
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page.replace('/*DADOS*/', json.dumps({**data, 'sons': sons.pagina(who)}, separators=(',', ':'))))
    print('KB', os.path.getsize(sys.argv[2]) // 1024)
