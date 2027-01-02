"""The skeleton of the Warden of the Harvest, and the page where his movements are seen and judged before they go to the game.
usage: python espantalho_rig.py <game jar> <out.html>"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro_rig as R  # noqa: E402
import covil_vol  # noqa: E402
import espantalho as E  # noqa: E402
import seara  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from cavaleiro_rig import S01, Soft, blend  # noqa: E402

CROWS, HALF = 5, 80                                                              # crows on the yoke; the grid of the page: 160 across
GR = (0.0, 62.0, 0.0)                                                            # where he holds the scythe, upright on its own grid
SKULL = (1.2, 100.5, 18.0)
SIDES = ((1, 'L'), (-1, 'R'))
EL, WR = {'L': (36, 70, -6), 'R': (-36, 78, -6)}, {'L': (36, 49, 9), 'R': (-36, 54, 13.5)}
perch = lambda x: (x, float(E.BY(x)) + 4.0, 1.0)
PERCH = [perch(19), perch(41), perch(-13), perch(-29), (-7, 140, -8)]
BONES = [  # name, parent, pivot
    ('root', None, (0, 0, 0)), ('hips', 'root', (0, 57, -2)), ('belly', 'hips', (0, 62, -4)), ('chest', 'belly', (0, 72, -6)), ('neck', 'chest', (0, 94, 5)), ('head', 'neck', SKULL),
    ('crop', 'chest', (0, 95, -5)), ('heart', 'chest', (4.6, 84, 5)),
    ('thR', None, (-5.5, 58, -2)), ('shR', None, (-9.5, 31, 6)), ('thL', None, (5.5, 57, -2)), ('shL', None, (10.5, 33, 7)), ('ftL', None, (11.5, 5, -2)),
    *[(a + k, None, p) for s, k in SIDES for a, p in (('up', tuple(float(q) for q in E.SHO[s] + (0, -2, 0))), ('fo', EL[k]), ('ha', WR[k]))],
    ('scythe', None, GR), *[('crow%d' % i, None, PERCH[i]) for i in range(CROWS)], ('alvo', None, (0, 0, 0)),
    *[(n + '%d' % i, None, p) for i in range(CROWS) for n, p in (('voo', (0, 12, 0)), ('asaL', (2.5, 15.5, 0)), ('asaR', (-2.5, 15.5, 0)))],
]
PIV = {b[0]: np.array(b[2], float) for b in BONES}
SOLID = [['hips', [-5, 57, -2], [5, 57, -2], 7.0], ['belly', [0, 61, -4], [0, 71, -6], 6.5], ['chest', [-3, 79, 0], [3, 79, 0], 10.5], ['chest', [-5, 88, 1], [5, 88, 1], 12.0], ['head', [0, 101, 24], [-2, 113, 27], 11.0],
         ['chest', [-47, 103.5, 0], [-10, 98, 0], 3.4], ['chest', [10, 95, 0], [48, 89, 0], 3.4],
         ['thR', [-5.5, 56, -2], [-9.5, 31, 6], 4.0], ['shR', [-9.5, 31, 6], [-10.5, 3, -1], 3.6], ['thL', [5.5, 56, -2], [10.5, 33, 7], 5.0], ['shL', [10.5, 33, 7], [11.5, 5, -2], 4.6],
         ['upL', [27, 88, 1], [36, 70, -6], 5.6], ['upR', [-27, 96, 1], [-36, 78, -6], 5.6], ['foL', [36, 70, -6], [36, 49, 9], 4.4], ['foR', [-36, 78, -6], [-36, 54, 13.5], 4.4],
         ['scythe', [0, 9, 0], [0, 138, 0], 1.7], ['scythe', [-4, 133, 1], [-22, 133, 2.5], 2.0], ['scythe', [-22, 133, 2.5], [-40, 117, 5], 2.0]]                  # cloth and pots give way to it


def trunk(P):
    a, b = S01(57, 64, P[:, 1]), S01(67, 76, P[:, 1])
    return [('hips', 1 - a), ('belly', a * (1 - b)), ('chest', b)]


def softs():
    Soft.all.clear()
    legs, arms = ['thL', 'thR', 'shL', 'shR'], ['upL', 'upR', 'foL', 'foR']
    xs = np.linspace(-27, 29, 8)
    Soft('cape', [[(x * k, E.BY(x) + 3.4 - d, z) for x in xs] for d, z, k in ((0, -2, 1), (8, -3.4, 1.01), (16, -4.8, 1.02), (25, -6.2, 1.03))], [['chest', 1]], 1, memory=0.010, drag=0.972, wind=0.9, peso=560, on=['upL', 'upR', 'scythe'], pad=1.2)
    th, back = np.linspace(-math.pi / 2, math.pi / 2, 7), []
    for y in (88, 75, 62, 50, 38, 26):
        r = 11.2 + 6.4 * (88 - y) / 62
        back.append([(r * math.sin(a), y, -2 - 0.97 * r * math.cos(a)) for a in th])
    Soft('coatB', back, [['trunk', 1]], 1, memory=0.0075, drag=0.968, wind=0.55, peso=640, own=True, on=['hips', 'belly', 'scythe'] + legs, pad=1.6)
    for s, n in SIDES:
        Soft('coat' + n, [[((15.2 + 3.6 * d / 66 + (0.5 - 0.6 * c)) * s, 93 - d, -3.5 + 4.6 * c) for c in range(3)] for d in (0, 13, 27, 41, 54, 67)], [['trunk', 1]], 1, memory=0.0065, drag=0.968, wind=0.6, peso=640, own=True, on=['hips', 'chest', 'th' + n, 'sh' + n, 'up' + n, 'fo' + n, 'scythe'], pad=1.6)
    for i, (x, L) in enumerate(((45.5, 19), (38, 11), (-36.5, 12), (-44.5, 21), (-40.5, 8))):
        y = float(E.BY(x)) - 2.6
        Soft('tin%d' % i, [[(x, y + d, 4.6 + 0.3 * k)] for k, d in enumerate((4, -L * 0.34, -L * 0.7, -L - 4))], [['chest', 1]], 1, memory=0.0015, drag=0.988, wind=0.8, peso=780, on=arms + ['scythe'], pad=3.6)
    n = GR[1] + 76
    Soft('strip', [[(2.4 + 0.9 * k, n - 5 - 5.0 * k, 1.6 - 0.5 * k)] for k in range(4)], [['scythe', 1]], 1, memory=0.002, drag=0.984, wind=1.5, on=[], pad=0)


def binding(name, P):
    soft = {s.name: s for s in Soft.all}
    if name in soft:
        return soft[name].bind(P)
    if name in ('hips', 'belly'):
        return blend(P, *trunk(P))
    if name == 'neck':
        a, b = S01(0, 8, P[:, 2]), S01(10, 18, P[:, 2])
        return blend(P, ('chest', 1 - a), ('neck', a * (1 - b)), ('head', b))
    if name == 'shL':
        a = 1 - S01(4.4, 7.5, P[:, 1])
        return blend(P, ('shL', 1 - a), ('ftL', a))
    if name[:2] in ('up', 'fo'):                                                  # the sleeve folds with the elbow
        k = name[2]
        d = PIV['ha' + k] - PIV['up' + k]
        a = S01(-4, 5, (P - PIV['fo' + k]) @ (d / np.linalg.norm(d)))
        return blend(P, ('up' + k, 1 - a), ('fo' + k, a))
    return blend(P, ({'beam': 'chest', 'straw': 'chest', 'hat': 'head'}.get(name, name), 1.0))


def pins(s):
    P = (s.rest if s.k.get('own') else s.rest[:s.held]).reshape(-1, 3)
    b, w = blend(P, *trunk(P)) if s.hold[0][0] == 'trunk' else blend(P, (s.hold[0][0], 1.0))
    return [[list(map(int, i)), [round(float(q), 4) for q in j]] for i, j in zip(b, w)]


def build(jar, keep=None):
    E.use()
    tex = E.textures()
    at = covil_vol.ID
    lava = at['lava']
    v = E.pieces(12, 11)
    old = E.GRIP, E.SHAFT                                                         # the scythe again, upright on its own grid
    E.GRIP, E.SHAFT = GR, np.array((0, 1.0, 0))
    w = Layers(12, 11, 47)
    E.scythe(w)
    E.GRIP, E.SHAFT = old
    sc = w.parts['scythe']
    w.to('strip')                                                                 # the rag on it flies by itself
    st = w.parts['strip']
    cl = sc.m == at['patch']
    st.m[cl], st.l[cl] = sc.m[cl], sc.l[cl]
    sc.m[cl] = 0
    crumbs(sc)
    v.parts['scythe'], v.parts['strip'] = sc, st
    f = Layers(12, 11, 48)                                                        # a crow in the air: body and two wings
    E.crow(f, 'voo', (0, 8, 0), 0, 1.0, wings=True)
    body = f.parts['voo']
    X = np.arange(body.m.shape[0]) - body.m.shape[0] // 2 + 0.5
    for s, n in SIDES:
        f.to('asa' + n)
        q = f.parts['asa' + n]
        on = (body.m > 0) & (X * s > 3.6)[:, None, None]
        q.m[on], q.l[on] = body.m[on], body.l[on]
        body.m[on] = 0
    R.BONES, R.IDX = BONES, {b[0]: i for i, b in enumerate(BONES)}
    alone = lambda n: n in ('scythe', 'strip')
    full = np.zeros(v.parts['chest'].m.shape, bool)
    for n, p in v.parts.items():
        if not alone(n) and not n.startswith('tin'):
            full |= p.m > 0
    whole = R.blur(np.pad(full.astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    softs()
    pal, rec = R.Palette(), []
    metal = np.isin(np.arange(len(covil_vol.MATS)), [at[m] for m in ('steel', 'edge')])

    def painted(p, tex, world, glow, dim=None):
        F = R.skin(p)
        i = tuple(F[:, :3].T)
        mat = p.m[i].astype(int)
        own = R.blur(np.pad((p.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        dark = (own if dim is None else np.maximum(own, 0.5 * own + 0.5 * dim))[i]
        lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
        ax = F[:, 3] // 2
        u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
        rgb, shine = tex[mat, t, u], mat == lava
        return F, np.where(shine[:, None], rgb, rgb * lit[:, None]), np.where(shine, glow, np.where(metal[mat], 1, 0)) + world

    def put(name, p, F, rgb, kind):
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = binding(name, vox + p.o + 0.5)
        G = F.copy()
        G[:, [0, 2]] += HALF - p.m.shape[0] // 2
        assert G.min() >= 0 and G[:, [0, 2]].max() < 2 * HALF, name
        rec.append(R.pack(G, pal(rgb, kind), B[back.ravel()], W[back.ravel()]))

    for name, p in v.parts.items():
        if not (p.m > 0).any():
            continue
        F, rgb, kind = painted(p, tex, 16 if name == 'heart' else 0, 3 if name == 'heart' else 2, None if alone(name) or name.startswith('tin') else whole)      # the ear stays when he goes
        if keep is not None:
            keep.append((name, p, F, rgb, kind))
        put(name, p, F, rgb, kind)
    mine = sum(map(len, rec))
    for n in ('voo', 'asaL', 'asaR'):
        p = f.parts[n]
        F, rgb, kind = painted(p, tex, 16, 2)
        for i in range(CROWS):
            if keep is not None:
                keep.append((n + '%d' % i, p, F, rgb, kind))
            put(n + '%d' % i, p, F, rgb, kind)
    m = np.zeros((160, 112, 160), np.int8)                                        # whoever stands before him: 1.8 blocks
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + 80:x1 + 80, y0:y1, z0 + 80:z1 + 80] = k
    F = R.faces(m)
    rec.append(R.pack(F, pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 16), *blend(F, ('alvo', 1.0))))
    hero = np.concatenate(rec)
    # the field behind, in half blocks; the floor and the wheat are drawn by the page
    seara.use()
    tt = seara.textures(jar).reshape(len(covil_vol.MATS), -1, 3).mean(1)
    tv = seara.place()
    sh, half = tv.shade(), tv.m.shape[0] // 2
    F = R.faces(tv.m)
    i = tuple(F[:, :3].T)
    soil = np.isin(tv.m[i], [covil_vol.ID[k] for k in ('grass', 'dirt', 'farm', 'path', 'podzol')])
    edge = (F[:, 3] != 2) & ((F[:, 0] == 0) | (F[:, 2] == 0) | (F[:, 0] == 2 * half - 1) | (F[:, 2] == 2 * half - 1)) | (F[:, 1] == 0)
    near = np.hypot(F[:, 0] + .5 - half, F[:, 2] + .5 - half) < 7                   # nor the clods round the hole he came out of: they would hide his feet
    F = F[~edge & ~near & ~(soil & (F[:, 1] < 3))]
    i = tuple(F[:, :3].T)
    f = tv.m[i].astype(int)
    lit = np.round(np.clip(sh[i] * 1.1 + 0.10 * (np.random.default_rng(1).random(len(F)) - 0.5), 0.3, 1.2) * 12) / 12
    hot = f == covil_vol.ID['lava']
    place = R.pack(F, pal(np.where(hot[:, None], (255, 176, 74), tt[f] * lit[:, None]), np.where(hot, 2, 0)))
    g = np.arange(-35, 35) + .5                                                   # where the crop still stands
    gx, gz = np.meshgrid(g, g, indexing='ij')
    on = ~seara.bare(gx, gz) & (np.hypot(gx, gz) < 34) & (np.floor(gz) % 5 >= 1)
    rows = np.c_[gx[on], seara.half(seara.land(gx[on], gz[on])) - 1.5, gz[on]]
    out = [(seara.MILL[0], seara.MILL[1], 9.0, 1.55, 6.5), (12.5, -6.5, 7.5, 1.55, 3.6)] + [(x, z, 2.2, 1.55, 1.6) for x, z in ((-6.6, 12.5), (7.6, 13.0), (-8.5, 18), (10.6, 19.5), (-12.5, 8.5), (13.5, 4.5), (-13.5, -4.5), (4.5, -14.5), (-10.5, 25), (-7.5, 5.5), (-9.6, 3.2), (6.9, 8.8), (-5.6, -11.5))]
    nodes = sum(s.rows * s.cols for s in Soft.all)
    print('faces', len(hero), 'dele', mine, 'seara', len(place), 'trigo', len(rows), 'cores', len(pal.rows), 'ossos', len(BONES) + nodes)
    assert len(BONES) + nodes <= 256
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()
    return {'bones': [[a, b, list(map(float, q))] for a, b, q in BONES], 'solid': SOLID, 'half': HALF, 'grip': list(map(float, E.GRIP)), 'shaft': list(map(float, E.SHAFT)),
            'softs': [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all],
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(place), 'towerN': [int(q) for q in tv.m.shape], 'things': np.round(np.array(out, float) * 16, 1).tolist(), 'trigo': np.round(rows, 2).tolist()}


if __name__ == '__main__':
    import pickle
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    src = [os.path.join(here, f) for f in ('espantalho.py', 'espantalho_rig.py', 'seara.py', 'cavaleiro_rig.py')]
    keep = os.path.join(tempfile.gettempdir(), 'espantalho_rig.cache')                 # the sculpture is made again only when it changed
    stamp = [os.path.getmtime(f) for f in src]
    old = pickle.load(open(keep, 'rb')) if os.path.exists(keep) else (None, None)
    data = old[1] if old[0] == stamp else build(sys.argv[1])
    pickle.dump((stamp, data), open(keep, 'wb'))
    import sons
    page = open(os.path.join(here, 'espantalho_palco.html'), encoding='utf8').read()
    for f in ('motor.js', 'espantalho_anim.js', 'espantalho_foice.js', 'espantalho_palco.js', 'som_palco.js'):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, f), encoding='utf8').read())
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page.replace('/*DADOS*/', json.dumps({**data, 'sons': sons.pagina('espantalho')}, separators=(',', ':'))))
    print('KB', os.path.getsize(sys.argv[2]) // 1024)
