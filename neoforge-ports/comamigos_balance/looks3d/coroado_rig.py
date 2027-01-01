"""The skeleton of the Crowned of Winter, and the page where his movements are seen and judged before they go to the game.
usage: python coroado_rig.py <game jar> <out.html>"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro_rig as R  # noqa: E402
import circulo  # noqa: E402
import coroado as C  # noqa: E402
import covil_vol  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from cavaleiro_rig import S01, Soft, blend  # noqa: E402
from covil_vol import spline  # noqa: E402

ICE, FOLK = 14, 9                                                                # thorns of ice that come out of the ground, people kneeling
TAIL, TT = spline([(0, 50, -40), (0, 49, -50), (0, 42, -59), (0, 33, -66), (0, 28, -74)], 0.5)
on_tail = lambda t: tuple(float(np.interp(t, TT, TAIL[:, i])) for i in range(3))
JAW = tuple(float(q) for q in C.Grown(None).at((0, 69.5, 45)))
FRONT = lambda s: (('up', (8.5 * s, 52, 16)), ('lo', (12.5 * s, 35, 12)), ('pa', (12.5 * s, 15, 17)))
HIND = lambda s: (('up', (7.0 * s, 43, -30)), ('lo', (9.2 * s, 27.5, -23)), ('pa', (8.8 * s, 15.5, -37)))
BONES = [  # name, parent, pivot
    ('root', None, (0, 0, 0)), ('loin', 'root', (0, 50, -8)), ('hips', 'loin', (0, 49, -19)), ('chest', 'loin', (0, 52, -3)),
    ('neck1', 'chest', (0, 58, 19)), ('neck2', 'neck1', (0, 66, 31)), ('head', 'neck2', (0, 72, 39)), ('jaw', 'head', JAW),
    *[(a + 'F' + n, None, p) for s, n in ((1, 'L'), (-1, 'R')) for a, p in FRONT(s)], *[(a + 'H' + n, None, p) for s, n in ((1, 'L'), (-1, 'R')) for a, p in HIND(s)],
    *[('tail%d' % i, None, on_tail(i * 0.2)) for i in range(5)], ('alvo', None, (0, 0, 0)),
    *[('gelo%d' % i, None, (0, 0, 0)) for i in range(ICE)], *[('povo%d' % i, None, (0, 0, 0)) for i in range(FOLK)],
]
PIV = {b[0]: np.array(b[2], float) for b in BONES}
SOLID = [['hips', [0, 47, -34], [0, 48, -20], 9.5], ['loin', [0, 49, -20], [0, 50, -6], 8.0], ['chest', [0, 51, -4], [0, 53, 20], 12.0], ['neck1', [0, 57, 18], [0, 66, 31], 8.0], ['neck2', [0, 66, 31], [0, 72, 39], 7.0],
         ['head', [0, 74, 42], [0, 75, 50], 8.0], ['head', [0, 74, 50], [0, 64, 71], 5.0],
         *[['upF' + n, [8.5 * s, 52, 16], [12.5 * s, 35, 12], 6.0] for s, n in ((1, 'L'), (-1, 'R'))], *[['loF' + n, [12.5 * s, 35, 12], [12.5 * s, 15, 17], 4.2] for s, n in ((1, 'L'), (-1, 'R'))],
         *[['upH' + n, [7 * s, 43, -30], [9.2 * s, 27.5, -23], 5.6] for s, n in ((1, 'L'), (-1, 'R'))], *[['loH' + n, [9.2 * s, 27.5, -23], [8.8 * s, 15.5, -37], 3.2] for s, n in ((1, 'L'), (-1, 'R'))]]


def trunk(P):
    a, b = S01(-26, -13, P[:, 2]), S01(-10, 1, P[:, 2])
    return [('hips', 1 - a), ('loin', a * (1 - b)), ('chest', b)]


NECK, NT = spline([(0, 55, 12), (0, 58, 19), (0, 66, 31), (0, 72, 39), (0, 74, 46)], 0.25)


def neck(P):
    """Across the neck: from the withers to the skull."""
    d = np.array((0, 8.0, 12.0)) / math.hypot(8, 12)
    t = (P - NECK[0]) @ d
    a, b, c = S01(3, 13, t), S01(17, 27, t), S01(27, 35, t)
    return blend(P, ('chest', 1 - a), ('neck1', a * (1 - b)), ('neck2', b * (1 - c)), ('head', c))


RINGS = [((0, 70, 35), 9.0, 0), ((0, 64.5, 28), 11.5, 0), ((0, 58, 21), 13.0, 5), ((0, 54, 15), 14.0, 15)]   # centre, radius, how far the hair hangs under the throat


def names():
    """Where each keepsake hangs, as coroado.crown put them."""
    out = []
    for i, (s, t, L) in enumerate(((1, .30, 15), (1, .44, 20), (1, .56, 13), (1, .66, 22), (1, .78, 16), (1, .90, 19), (-1, .28, 17), (-1, .42, 14), (-1, .55, 23), (-1, .70, 15), (-1, .86, 20))):
        b = C.horn(s)[0] if s > 0 else C.horn(s)[0][:4] + [C.carried(C.SNAPPED)]
        c, _ = spline(b, 0.5)
        out.append((c[int((len(c) - 1) * t)], L, (0.6 * math.sin(i * 2), 0, -1.4)))
    return out


def softs():
    Soft.all.clear()
    ring = []
    for (x, y, z), r, low in RINGS:
        ring.append([(x + r * 0.90 * math.sin(a), y + r * 0.88 * math.cos(a) - low * (1 - math.cos(a)) / 2, z - r * 0.42 * math.cos(a)) for a in np.linspace(-math.pi, math.pi, 13) + math.pi])
    Soft('ruff', ring, [['neck', 1]], 1, memory=0.030, drag=0.93, wind=0.22, peso=300, ring=True, own=True, on=['chest', 'upFL', 'upFR'], pad=1.0)
    for s, n in ((1, 'L'), (-1, 'R')):
        Soft('fringe' + n, [[((7.5 - 0.4 * r) * s, y, z) for z in np.linspace(-32, 24, 6)] for r, y in enumerate((43, 37, 29))], [['trunk', 1]], 1, memory=0.016, drag=0.955, wind=0.5, own=True, on=[], pad=0)
    for i, (p, L, sway) in enumerate(names()):
        Soft('name%d' % i, [[p + np.array(sway) * t ** 1.5 - (0, 1.5 + (L - 1.5) * t, 0)] for t in (0, .28, .52, .76, 1)], [['head', 1]], 1, memory=0.0015, drag=0.987, wind=0.9, peso=760, on=['head', 'neck1', 'neck2', 'chest', 'upFL', 'upFR'], pad=2.0)
    a, b = np.array((-7, 58, 2.0)), np.array((-25, 88, -16.0))
    d = b - a
    top = b - d * 0.14
    Soft('pennon', [[top + np.array(q)] for q in ((0, 0, 0), (-2, -3.5, -5), (-2, -6, -10), (-1, -9, -14))], [['chest', 1]], 1, memory=0.006, drag=0.98, wind=1.6, on=[], pad=0)


def binding(name, P):
    soft = {s.name: s for s in Soft.all}
    if name in soft:
        return soft[name].bind(P)
    if name == 'mane':
        return soft['ruff'].bind(P, 8)
    if name == 'neck':
        return neck(P)
    if name == 'spine':
        b, w = blend(P, *trunk(P))
        b1, w1 = neck(P)
        f = P[:, 2] > 12
        b[f], w[f] = b1[f], w1[f]
        return b, w
    if name == 'coat':
        b, w = blend(P, *trunk(P))
        for s, n in ((1, 'L'), (-1, 'R')):
            f = (P[:, 1] < 42.5) & (P[:, 0] * s > 0)
            if f.any():
                b[f], w[f] = soft['fringe' + n].bind(P[f])
        return b, w
    if name in ('hips', 'loin', 'chest'):
        return blend(P, *trunk(P))
    if name[2:3] in 'FH' and len(name) == 4:
        k = name[2:]
        h, m, e = (PIV[q + k] for q in ('up', 'lo', 'pa'))
        f = np.array((e[0], 0, e[2] + (3 if k[0] == 'F' else 4)))
        unit = lambda v: v / np.linalg.norm(v)
        a, b = S01(-3.5, 3.5, (P - m) @ unit(e - h)), S01(-3.0, 3.0, (P - e) @ unit(f - m))
        top = (S01(44, 57, P[:, 1]) * 0.8 if k[0] == 'F' else S01(35, 47, P[:, 1]) * 0.8) * (1 - a)
        return blend(P, ('chest' if k[0] == 'F' else 'hips', top), ('up' + k, (1 - a) * (1 - top)), ('lo' + k, a * (1 - b)), ('pa' + k, a * b))
    if name == 'tail':
        t = TT[np.array([np.argmin(((TAIL - p) ** 2).sum(1)) for p in P])] * 5
        i = np.clip(np.floor(t - 0.5).astype(int), 0, 3)
        f = np.clip(t - 0.5 - i, 0, 1)
        b, w = blend(P, ('tail0', 1.0), ('tail1', 0.0))
        b[:, 0], b[:, 1], w[:, 0], w[:, 1] = R.IDX['tail0'] + i, R.IDX['tail0'] + i + 1, 1 - f, f
        return b, w
    return blend(P, ({'ribs': 'chest', 'heart': 'chest', 'spears': 'chest', 'hornL': 'head', 'hornR': 'head'}.get(name, name), 1.0))


def pins(s):
    """What holds each node (every one of them when the net has own pins): four bones and their weights."""
    P = (s.rest if s.k.get('own') else s.rest[:s.held]).reshape(-1, 3)
    if s.hold[0][0] == 'neck':                                                   # by rows: the lower the ring, the more it belongs to the chest
        r = np.repeat(np.arange(s.rows), s.cols)
        b, w = blend(P, ('neck2', np.array((.8, .1, 0, 0))[r]), ('neck1', np.array((.2, .8, .45, .05))[r]), ('chest', np.array((0, .1, .55, .95))[r]))
    elif s.hold[0][0] == 'trunk':
        b, w = blend(P, *trunk(P))
    else:
        b, w = blend(P, (s.hold[0][0], 1.0))
    return [[list(map(int, i)), [round(float(q), 4) for q in j]] for i, j in zip(b, w)]


def thorns():
    """Ice that breaks out of the ground: one tall blade and the small ones at its foot."""
    v = Layers(10, 9, 5)
    v.to('gelo')
    for a, b, r in (((0, -6, 0), (1.5, 44, 3), 4.6), ((-4, -5, 1), (-11, 26, 2), 3.4), ((4, -5, -1), (12, 29, -3), 3.3), ((1, -5, 4), (3, 21, 13), 3.0), ((-1, -5, -4), (-4, 24, -11), 3.0), ((-5, -4, -4), (-13, 13, -8), 2.2), ((5, -4, 4), (11, 15, 9), 2.3)):
        a, b = np.array(a, float), np.array(b, float)
        v.tube([a * (1, 0, 1) + (0, .5, 0), (a + b) / 2 + (0, 3, 0), b], r, 0.35, 'frost', (-1.0, 2.0), flat=(1, 1, .8))
    return v.parts['gelo']


HALF = 80                                                                        # the grid of the page: 160 across


def build(jar, keep=None):
    C.use()
    tex = C.textures()
    at = covil_vol.ID
    lava, frost, brass = at['lava'], at['frost'], at['brass']
    v = C.pieces(lift=False)
    crumbs(v.parts['chest'])
    sp = v.parts['spears']                                                       # the pennon flies by itself
    flag = Layers(10, 9, 41)
    flag.to('pennon')
    p = flag.parts['pennon']
    cl = sp.m == at['cloth']
    p.m[cl], p.l[cl] = sp.m[cl], sp.l[cl]
    sp.m[cl] = 0
    v.parts['pennon'] = p
    R.BONES, R.IDX = BONES, {b[0]: i for i, b in enumerate(BONES)}
    hangs = lambda n: n.startswith('name') or n == 'pennon'
    full = np.zeros(v.parts['chest'].m.shape, bool)
    for n, p in v.parts.items():
        if not hangs(n):
            full |= p.m > 0
    whole = R.blur(np.pad(full.astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    softs()
    pal, rec = R.Palette(), []

    def painted(p, tex, world, glow, dim=None):
        F = R.faces(p.m)
        i = tuple(F[:, :3].T)
        mat = p.m[i].astype(int)
        own = R.blur(np.pad((p.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        dark = (own if dim is None else np.maximum(own, 0.5 * own + 0.5 * dim))[i]
        lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
        ax = F[:, 3] // 2
        u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
        rgb = tex[mat, t, u]
        shine = mat == lava if glow else np.zeros(len(F), bool)
        return F, np.where(shine[:, None], rgb, rgb * lit[:, None]), np.where(shine, glow, np.where(mat == frost, 4, np.where(mat == brass, 1, 0)) if glow else world)

    for name, p in v.parts.items():
        if not (p.m > 0).any():
            continue
        F, rgb, kind = painted(p, tex, 0, 3 if name == 'heart' else 2, None if hangs(name) else whole)
        kind = kind + (16 if name.startswith('name') else 0)                      # the names stay when he goes
        if keep is not None:
            keep.append((name, p, F, rgb, kind))
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = binding(name, vox + p.o + 0.5)
        G = F.copy()
        G[:, [0, 2]] += HALF - p.m.shape[0] // 2
        rec.append(R.pack(G, pal(rgb, kind), B[back.ravel()], W[back.ravel()]))
    beast = sum(map(len, rec))
    p = thorns()
    F, rgb, kind = painted(p, tex, 0, 2)
    if keep is not None:
        keep.append(('gelo0', p, F, rgb, kind))
    col = pal(rgb, np.full(len(F), 12))
    G = F.copy()
    G[:, [0, 2]] += HALF - p.m.shape[0] // 2
    rec += [R.pack(G, col, *blend(F, ('gelo%d' % i, 1.0))) for i in range(ICE)]
    m = np.zeros((160, 112, 160), np.int8)                                        # whoever stands before him: 1.8 blocks
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + 80:x1 + 80, y0:y1, z0 + 80:z1 + 80] = k
    F = R.faces(m)
    rec.append(R.pack(F, pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 16), *blend(F, ('alvo', 1.0))))
    # the people, one voxel a pixel like him
    circulo.use()
    tt = circulo.textures(jar)
    who = circulo.kneeling()
    F, rgb, _ = painted(who, tt, 8, 0)
    col = pal(rgb, np.full(len(F), 8))
    G = F.copy()
    G[:, [0, 2]] += HALF - who.m.shape[0] // 2
    rec += [R.pack(G, col, *blend(F, ('povo%d' % i, 1.0))) for i in range(FOLK)]
    hero = np.concatenate(rec)
    # the ring of stones behind, in half blocks
    firs, plant = [], circulo.fir
    circulo.fir = lambda v, x, y, z, h, r: (firs.append((x, z, h * .23 + 2.4, y + .5, h * .2)), plant(v, x, y, z, h, r))[1]
    tv = circulo.ring()
    circulo.fir = plant
    # what the page takes out of the way, whole, when it stands between him and who looks: x, z, radius of what goes, height of its foot, how wide it covers (blocks)
    out = [(16.5 * np.sin(np.radians(a)), 16.5 * np.cos(np.radians(a)), 3.4, 1.9, 2.0) for a, _, _ in circulo.STONES] + [(3.6, -17, 4.2, 1.9, 3.2), (-3.6, -17, 4.2, 1.9, 3.2), (-13, -6.5, 5.2, 1.9, 3.0)] + firs
    out += [(11.8 * np.sin(np.radians(a)), 11.8 * np.cos(np.radians(a)), .9, 1.9, 1.0) for a in (35, 130, 232, 325)]
    names = [a for a, _, _ in circulo.STONES] + [172, 188]                          # the ropes go by themselves: radius below zero
    for a, b in zip(sorted(names), sorted(names)[1:]):
        out += [(16.5 * np.sin(np.radians(a + (b - a) * t)), 16.5 * np.cos(np.radians(a + (b - a) * t)), -3.2, 1.9, 2.4) for t in (.2, .5, .8)]
    flat = tt.reshape(len(covil_vol.MATS), -1, 3).mean(1)
    sh, half = tv.shade(), tv.m.shape[0] // 2
    F = R.faces(tv.m)
    i = tuple(F[:, :3].T)
    r = np.hypot(F[:, 0] + .5 - half, F[:, 2] + .5 - half) / 2
    soil = np.isin(tv.m[i], [covil_vol.ID[k] for k in ('snow', 'pack', 'gravel', 'dirt')])
    edge = (F[:, 3] != 2) & ((F[:, 0] == 0) | (F[:, 2] == 0) | (F[:, 0] == 2 * half - 1) | (F[:, 2] == 2 * half - 1)) | (F[:, 1] == 0)
    F = F[~edge & ~(soil & (F[:, 1] < 4))]                                        # the floor itself is drawn by the page
    i = tuple(F[:, :3].T)
    f = tv.m[i].astype(int)
    lit = np.round(np.clip(sh[i] * 1.1 + 0.10 * (np.random.default_rng(1).random(len(F)) - 0.5), 0.3, 1.2) * 12) / 12
    hot = f == covil_vol.ID['lava']
    r, cloth = np.hypot(F[:, 0] + .5 - half, F[:, 2] + .5 - half) / 2, [covil_vol.ID['dark'], covil_vol.ID['wool']]
    rope = (np.isin(f, cloth) | (f == covil_vol.ID['snow']) & np.isin(tv.m[i[0], i[1] - 1, i[2]], cloth)) & (r > 14) & (r < 18.6) & (F[:, 1] > 5) & (np.hypot(F[:, 0] + .5 - half + 26, F[:, 2] + .5 - half + 13) / 2 > 5.4)
    place = R.pack(F, pal(np.where(hot[:, None], (150, 215, 255), flat[f] * lit[:, None]), np.where(hot, 2, 0) + 8 * rope))
    nodes = sum(s.rows * s.cols for s in Soft.all)
    print('faces', len(hero), 'dele', beast, 'circulo', len(place), 'cores', len(pal.rows), 'ossos', len(BONES) + nodes)
    assert len(BONES) + nodes <= 256
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()
    return {'bones': [[a, b, list(map(float, q))] for a, b, q in BONES], 'solid': SOLID, 'half': HALF,
            'softs': [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all],
            'horns': [[list(map(float, q)) for q in (C.horn(s)[0] if s > 0 else C.horn(s)[0][:4] + [C.carried(C.SNAPPED)])] for s in (1, -1)], 'tines': [list(map(float, t[-1])) for s in (1, -1) for t in C.horn(s)[1][:6 if s > 0 else 4]],
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(place), 'towerN': [int(q) for q in tv.m.shape], 'things': np.round(np.array(out, float) * 16, 1).tolist()}


if __name__ == '__main__':
    import pickle
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    src = [os.path.join(here, f) for f in ('coroado.py', 'coroado_rig.py', 'circulo.py', 'cavaleiro_rig.py')]
    keep = os.path.join(tempfile.gettempdir(), 'coroado_rig.cache')                    # the sculpture is made again only when it changed
    stamp = [os.path.getmtime(f) for f in src]
    old = pickle.load(open(keep, 'rb')) if os.path.exists(keep) else (None, None)
    data = old[1] if old[0] == stamp else build(sys.argv[1])
    pickle.dump((stamp, data), open(keep, 'wb'))
    import sons
    page = open(os.path.join(here, 'coroado_palco.html'), encoding='utf8').read()
    for f in ('motor.js', 'coroado_anim.js', 'coroado_palco.js', 'som_palco.js'):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, f), encoding='utf8').read())
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page.replace('/*DADOS*/', json.dumps({**data, 'sons': sons.pagina('coroado')}, separators=(',', ':'))))
    print('KB', os.path.getsize(sys.argv[2]) // 1024)
