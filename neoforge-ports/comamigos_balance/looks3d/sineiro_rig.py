"""The skeleton of the Drowned Ringer, and the page where his movements are seen and judged before they go to the game.
usage: python sineiro_rig.py <game jar> <out.html>"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capela  # noqa: E402
import cavaleiro_rig as R  # noqa: E402
import covil_vol  # noqa: E402
import sineiro as S  # noqa: E402
import torre  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from cavaleiro_rig import S01, Soft, blend  # noqa: E402

LINKS, STEP = 9, 5.6                                                             # the chain: links and how far apart
STOCK = tuple(float(q) for q in S.TOP + S.AX * 5.4)
BONES = [  # name, parent, pivot
    ('root', None, (0, 0, 0)), ('body', 'root', (0, 35, -3)), ('belly', 'body', (0, 40, -2)), ('chest', 'belly', (0, 50, 2)), ('head', 'chest', (0, 66, 17)),
    *[(a + k, None, p) for k, s, fz in (('L', 1, 5.0), ('R', -1, -3.0)) for a, p in (('th', (8.4 * s, 36, -2)), ('sh', (12.4 * s, 21.5, 4.5 + fz * 0.7)), ('ft', (13.6 * s, 7.0, fz - 1)))],
    *[(a + k, None, p) for k, s, el, ha in (('L', 1, (30.5, 43.0, 9.0), (27.0, 22.0, 20.5)), ('R', -1, (-30.5, 43.5, 4.0), (-27.0, 23.5, 20.0))) for a, p in (('up', (20.5 * s, 63, 9)), ('fo', el), ('ha', ha))],
    ('bell', None, STOCK), ('tongue', None, (0, 40, 0)), ('alvo', None, (0, 0, 0)), *[('elo%d' % i, None, (0, 60 - i * STEP, 0)) for i in range(LINKS)],
]
SOLID = [['body', [-5, 33, -4], [5, 33, -4], 13.0], ['belly', [0, 43, -1], [0, 48, 1], 15.0], ['chest', [-7, 58, 6], [7, 58, 6], 15.0], ['chest', [-13, 63, 7], [13, 63, 7], 10.5], ['head', [0, 62, 29], [0, 66, 25], 10.5],
         ['thL', [8.4, 36, -2], [12.4, 21.5, 8.0], 7.0], ['thR', [-8.4, 36, -2], [-12.4, 21.5, 2.4], 7.0], ['shL', [12.4, 21.5, 8.0], [13.6, 8, 4], 5.4], ['shR', [-12.4, 21.5, 2.4], [-13.6, 8, -4], 5.4],
         ['upL', [20.5, 63, 9], [30.5, 43, 9], 7.0], ['upR', [-20.5, 63, 9], [-30.5, 43.5, 4], 7.0], ['foL', [30.5, 43, 9], [27, 22, 20.5], 5.6], ['foR', [-30.5, 43.5, 4], [-27, 23.5, 20], 6.4]]


def softs():
    Soft.all.clear()
    ys = (39, 33, 27, 20, 13)
    ring = []
    for y in ys:
        k = (40 - y) / 26
        out = 15.6 + 5.8 * k ** 0.7
        ring.append([(out * (1.08 + 0.10 * k) * math.sin(t), y, out * (0.94 + 0.10 * k) * math.cos(t) - 2 + 2.5 * k) for t in np.linspace(-math.pi, math.pi, 15)])
    Soft('saia', ring, [['body', 1]], 1, memory=0.006, drag=0.965, wind=0.25, peso=640, ring=True, on=['thL', 'thR', 'shL', 'shR'], pad=1.2)
    Soft('beard', [[(x * w, y, z) for x in (-3.0, 0, 3.0)] for y, z, w in ((55, 37.5, 0.8), (52.5, 39.6, 1), (45, 39.8, 1.6), (37, 38.6, 2.0), (29, 36.6, 2.0), (21, 34.8, 1.8))], [['head', 1]], 2, memory=0.003, drag=0.94, wind=0.5, peso=1500, on=['belly', 'chest', 'body'], pad=1.6)
    Soft('cord', [[p] for p in ((5.5, 38.5, 14.2), (5.5, 31, 17.2), (5.5, 24, 18.4), (5.5, 17, 18.5))], [['body', 1]], 1, memory=0.004, drag=0.975, wind=0.3, on=['thL', 'thR', 'body'], pad=3.0)
    for name, t in (('weedL', 1.75), ('weedR', -1.25)):
        p = S.LIP + S.AX * 1.0 + S.E1 * 24.2 * math.sin(t) + S.E2 * 24.2 * math.cos(t)
        Soft(name, [[p + (0, d, 0)] for d in (3, 0, -6, -12, -19)], [['bell', 1]], 2, memory=0.004, drag=0.98, wind=0.6, on=[], pad=0)
    for name, x in (('vineL', 21.5), ('vineR', -21.5)):
        Soft(name, [[(x, STOCK[1] + d, STOCK[2] + 4.4)] for d in (3, -2, -8, -15, -24)], [['chest', 1]], 2, memory=0.006, drag=0.98, wind=0.6, on=[], pad=0)


def binding(name, P):
    soft = {s.name: s for s in Soft.all}
    one = lambda b: blend(P, (b, 1.0))
    if name in ('skF', 'skB'):
        return soft['saia'].bind(P)
    if name in ('beard', 'cord'):
        return soft[name].bind(P)
    if name in ('weedB', 'weedS'):
        l, r = ('weedL', 'weedR') if name == 'weedB' else ('vineL', 'vineR')
        (bl, wl), (br, wr) = soft[l].bind(P), soft[r].bind(P)
        q = (P[:, 0] >= 0)[:, None]
        return np.where(q, bl, br), np.where(q, wl, wr)
    if name == 'belly':
        a, b = S01(36, 42, P[:, 1]), S01(45, 53, P[:, 1])
        return blend(P, ('body', 1 - a), ('belly', a * (1 - b)), ('chest', b))
    if name == 'chest':                                                           # the cape over the shoulders goes with the arms
        a = S01(14, 26, abs(P[:, 0])) * S01(44, 54, P[:, 1]) * (1 - S01(68, 75, P[:, 1])) * 0.60
        low = (1 - S01(42, 50, P[:, 1]))
        return blend(P, ('chest', (1 - a) * (1 - low)), ('belly', (1 - a) * low), ('upL', a * (P[:, 0] > 0)), ('upR', a * (P[:, 0] < 0)))
    if name == 'head':                                                            # the tail of the hood lies on his back
        a = S01(9, 21, P[:, 2])
        return blend(P, ('head', a), ('chest', 1 - a))
    if name[:2] in ('th', 'sh', 'ft') and len(name) == 3:
        k = name[2]
        a, b = 1 - S01(18.5, 25, P[:, 1]), 1 - S01(5.0, 9.5, P[:, 1])
        return blend(P, ('th' + k, 1 - a), ('sh' + k, a * (1 - b)), ('ft' + k, b))
    if name[:2] in ('up', 'fo'):
        el = np.array({b[0]: b[2] for b in BONES}['fo' + name[2]])
        sh, ha = (np.array({b[0]: b[2] for b in BONES}[q + name[2]]) for q in ('up', 'ha'))
        d = S.unit(ha - sh)
        a = S01(-3.5, 3.5, (P - el) @ d)
        return blend(P, ('up' + name[2], 1 - a), ('fo' + name[2], a))
    return one({'stock': 'chest', 'straps': 'chest', 'jaw': 'head'}.get(name, name))


def build(jar, keep=None):
    S.use()
    tex = S.textures()
    metal = np.isin(np.arange(len(covil_vol.MATS)), [covil_vol.ID[m] for m in ('bronze', 'verdi', 'bright', 'chain')])
    lava = covil_vol.ID['lava']
    v = S.pieces(8, 7)
    for n in ('chain', 'tongue'):
        del v.parts[n]
    crumbs(v.parts['bell'])
    R.BONES, R.IDX = BONES, {b[0]: i for i, b in enumerate(BONES)}
    for i in range(LINKS):                                                       # the chain and the tongue hang straight, each link on its own bone
        w = Layers(4, 7, 77)
        w.to('elo%d' % i)
        y = 60 - i * STEP
        S.chain(w, [(0, y, 0), (0, y - 1, 0)], 1.12, first=i)
        v.parts['elo%d' % i] = w.parts['elo%d' % i]
    w = Layers(4, 7, 77)
    S.tongue(w, np.array((0, 25.5, 0)), np.array((0, -1.0, 0)))
    v.parts['tongue'] = w.parts['tongue']
    alone = lambda n: n == 'tongue' or n.startswith('elo')
    full = np.zeros(v.parts['chest'].m.shape, bool)
    for n, p in v.parts.items():
        if not alone(n):
            full |= p.m > 0
    whole = R.blur(np.pad(full.astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    softs()
    pal, rec, count = R.Palette(), [], {}
    for name, p in v.parts.items():
        F = R.faces(p.m)
        if not len(F):
            continue
        i = tuple(F[:, :3].T)
        C = F[:, :3] + p.o + 0.5
        mat = p.m[i].astype(int)
        own = R.blur(np.pad((p.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        dark = (own if alone(name) else np.maximum(own, 0.5 * own + 0.5 * whole))[i]
        lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
        ax = F[:, 3] // 2
        u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
        rgb, glow = tex[mat, t, u], mat == lava
        col = pal(np.where(glow[:, None], rgb, rgb * lit[:, None]), np.where(glow, 2, np.where(name == 'bell', 3, np.where(metal[mat], 1, 0))))
        if keep is not None:
            keep.append((name, p, F, np.where(glow[:, None], rgb, rgb * lit[:, None]), np.where(glow, 2, np.where(name == 'bell', 3, np.where(metal[mat], 1, 0)))))
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = binding(name, vox + p.o + 0.5)
        G = F.copy()
        G[:, [0, 2]] += 64 - (p.m.shape[0] // 2)                                   # every piece on the same grid of 128
        rec.append(R.pack(G, col, B[back.ravel()], W[back.ravel()]))
        count[name] = len(F)
    m = np.zeros((128, 112, 128), np.int8)                                        # whoever stands before him: 1.8 blocks
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + 64:x1 + 64, y0:y1, z0 + 64:z1 + 64] = k
    F = R.faces(m)
    rec.append(R.pack(F, pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 0), *blend(F, ('alvo', 1.0))))
    hero = np.concatenate(rec)
    # the chapel behind, one voxel a block
    capela.use()
    tt = torre.textures(jar).reshape(len(covil_vol.MATS), -1, 3).mean(1)
    tt[covil_vol.ID['moss']] *= 0.6
    tt[covil_vol.ID['copper']] *= 0.8
    tv = capela.chapel()
    sh, n = tv.shade(), np.array(tv.n) // 2
    eight = lambda a: a.reshape(n[0], 2, n[1], 2, n[2], 2).transpose(0, 2, 4, 1, 3, 5).reshape(*n, 8)
    g, s8 = eight(tv.m), eight(sh)
    fullb = (g > 0).sum(-1)
    top = np.argmax(g > 0, -1)
    hot = (g == covil_vol.ID['lava']).any(-1)
    bm = np.where(hot, covil_vol.ID['lava'], np.where(fullb >= 3, np.take_along_axis(g, top[..., None], -1)[..., 0], 0))
    bs = np.where(g > 0, s8, 0).sum(-1) / np.maximum(fullb, 1)
    F = R.faces(bm)
    F = F[(F[:, 1] >= 2)]
    i = tuple(F[:, :3].T)
    rng = np.random.default_rng(1)
    f = bm[i].astype(int)
    lit = np.round(np.clip(bs[i] * 1.25 + 0.14 * (rng.random(len(F)) - 0.5), 0.3, 1.2) * 14) / 14
    col = pal(np.where((f == covil_vol.ID['lava'])[:, None], (255, 170, 60), tt[f] * lit[:, None]), np.where(f == covil_vol.ID['lava'], 2, 0))
    tower = R.pack(F, col)
    print('faces', len(hero), 'capela', len(tower), 'cores', len(pal.rows), 'ossos', len(BONES) + sum(s.rows * s.cols for s in Soft.all))
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()
    return {'bones': [[a, b, list(map(float, q))] for a, b, q in BONES], 'solid': SOLID, 'links': LINKS, 'step': STEP, 'sino': {'top': list(map(float, S.TOP)), 'lip': list(map(float, S.LIP)), 'ax': list(map(float, S.AX))},
            'softs': [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=R.pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all],
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(tower), 'towerN': [int(q) for q in n]}


if __name__ == '__main__':
    import pickle
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    src = [os.path.join(here, f) for f in ('sineiro.py', 'sineiro_rig.py', 'capela.py', 'cavaleiro_rig.py')]
    keep = os.path.join(tempfile.gettempdir(), 'sineiro_rig.cache')                    # the sculpture is made again only when it changed
    stamp = [os.path.getmtime(f) for f in src]
    old = pickle.load(open(keep, 'rb')) if os.path.exists(keep) else (None, None)
    data = old[1] if old[0] == stamp else build(sys.argv[1])
    pickle.dump((stamp, data), open(keep, 'wb'))
    import sons
    page = open(os.path.join(here, 'sineiro_palco.html'), encoding='utf8').read()
    for f in ('motor.js', 'sineiro_anim.js', 'sineiro_palco.js', 'som_palco.js'):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, f), encoding='utf8').read())
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page.replace('/*DADOS*/', json.dumps({**data, 'sons': sons.pagina('sineiro')}, separators=(',', ':'))))
    print('KB', os.path.getsize(sys.argv[2]) // 1024)
