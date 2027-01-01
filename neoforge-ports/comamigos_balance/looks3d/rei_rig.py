"""The skeleton of the King Who Was Never Set Down, of the nine who carry him and of what they carry, and the page where his movements are seen and judged
before they go to the game.
usage: python rei_rig.py <game jar> <out.html>"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import andor as A  # noqa: E402
import cavaleiro_rig as R  # noqa: E402
import covil_vol  # noqa: E402
import poco  # noqa: E402
from cavaleiro import Layers, crumbs  # noqa: E402
from cavaleiro_rig import S01, Soft, blend  # noqa: E402

HALF, JARS = 80, 8                                                               # the grid of the page: 160 across
GR = (0.0, 20.0, 0.0)                                                            # where he holds the sword, upright on its own grid
SIDES = ((1, 'L'), (-1, 'R'))
T3 = lambda q: tuple(float(a) for a in q)
EL = {'L': (33, 74, 25), 'R': (-40, 79, 25)}
WR = {k: T3(h - A.unit(h - np.array(EL[k], float)) * 3) for k, h in (('L', A.HAND_L), ('R', A.HAND_R))}
CAR = [('%s%d' % ('L' if s > 0 else 'R', i % 5), i, s, z) for i, (s, z) in enumerate(A.SPOTS) if i != A.GONE]
HANG = ((1, -35), (1, 13), (-1, -14), (-1, 36), (1, 56), (-1, 57), (1, -56), (-1, -57))


def carrier(n, i, s, z):
    """The nine: where each of them bends. The hunch of each is the one he was sculpted with."""
    hunch = np.random.default_rng(100 + i).uniform(-1, 1)
    x, step = (A.POLE + 4.6) * s, 7.0 * math.sin(i * 2.3 + 0.6)
    out = [('car' + n, None, (A.POLE * s, 46.5, z + 3.5)), ('cab' + n, None, (x + 1.6 * s, 41, z + 4 + hunch))]
    for k, q in ((1, 'a'), (-1, 'b')):
        a, f = np.array((x + 2.6 * k, 21, z - 3.5)), np.array((x + 3.2 * k, 0, z - 3 + step * k))
        out += [('th' + n + q, None, T3(a)), ('sh' + n + q, None, T3((a + f) / 2 + (0.4 * k, 1.5, 3.4))), ('ft' + n + q, None, T3(f + (0, 2.4, -0.6)))]
    return out


BONES = [  # name, parent, pivot
    ('root', None, (0, 0, 0)), ('litter', 'root', (0, 46, 0)), ('hips', None, (0, 62, -9)), ('belly', 'hips', (0, 66, -9.5)), ('chest', 'belly', (0, 77, -7)), ('neck', 'chest', (0, 97, 7)), ('head', 'neck', (0, 106, 14)), ('jaw', 'head', (0, 106, 18)),
    ('legs', 'hips', (0, 61, -6)), ('heart', 'chest', (-4.2, 86, 5)),
    *[(a + k, None, T3(p)) for s, k in SIDES for a, p in (('up', A.SH[s] + (1.5 * s, -2, 1)), ('fo', EL[k]), ('ha', WR[k]))],
    ('sword', None, GR), *[('jar%d' % i, None, ((A.POLE - 5.4 if abs(z) < 50 else A.POLE) * s, 44, z)) for i, (s, z) in enumerate(HANG)], ('alvo', None, (0, 0, 0)),
    *[b for c in CAR for b in carrier(*c)],
]
PIV = {b[0]: np.array(b[2], float) for b in BONES}
SOLID = [['hips', [-6, 62, -9], [6, 62, -9], 7.5], ['belly', [0, 66, -9.5], [0, 77, -7], 5.5], ['chest', [-3, 81, 0], [3, 81, 0], 9.5], ['chest', [-5, 91, 4], [5, 91, 4], 11.5], ['head', [0, 104, 18], [0, 113, 17], 9.5],
         ['legs', [-17, 62, 2], [17, 62, 2], 5.5], ['legs', [-12, 60, 12], [12, 60, 12], 4.0], ['litter', [-20, 48, -40], [-20, 48, 40], 3.0], ['litter', [20, 48, -40], [20, 48, 40], 3.0], ['litter', [-20, 48, 40], [20, 48, 40], 3.0], ['litter', [0, 60, -23], [0, 90, -25], 9.0],
         ['upL', [19, 90, 8], [33, 74, 25], 4.6], ['upR', [-19, 91, 8], [-40, 79, 25], 4.6], ['foL', [33, 74, 25], list(WR['L']), 4.0], ['foR', [-40, 79, 25], list(WR['R']), 4.0]]


def spine(P):
    a, b = S01(62, 69, P[:, 1]), S01(73, 80, P[:, 1])
    return [('hips', 1 - a), ('belly', a * (1 - b)), ('chest', b)]


def softs():
    Soft.all.clear()
    hang = dict(memory=0.004, drag=0.972, wind=0.55, peso=620, on=['litter'], pad=0)
    for s, n in SIDES:
        Soft('dra' + n, [[((20.6 - 0.25 * k) * s, y, z) for z in np.linspace(-41, 40, 7)] for k, y in enumerate((47, 38, 29, 19))], [['litter', 1]], 1, **hang)
    for n, z, k in (('draF', 41, 1), ('draT', -43, -1)):
        Soft(n, [[(x, y, z - 0.5 * i * k) for x in np.linspace(-20, 21, 5)] for i, y in enumerate((47, 37, 27, 17))], [['litter', 1]], 1, **hang)
    Soft('cortina', [[(x, y, z) for x in np.linspace(-18, 20, 6)] for y, z in ((126, -39.4), (108, -41.5), (90, -43.5), (72, -45.5), (54, -47), (34, -48.5))], [['litter', 1]], 1, memory=0.0035, drag=0.975, wind=1.1, peso=520, on=['litter', 'chest', 'head'], pad=1.5)
    c, a = A.FACE, np.linspace(0.12, math.pi - 0.12, 5)
    Soft('veu', [[(c[0] + (8.6 + 2.0 * t) * math.cos(q), c[1] + 7.2 - 26 * t, c[2] - 2.4 - (9.2 + 3.4 * t) * math.sin(q)) for q in a] for t in (0, 0.5, 1.0)], [['head', 1]], 1, memory=0.010, drag=0.970, wind=0.5, peso=520, on=['chest', 'upL', 'upR'], pad=1.0)


def binding(name, P):
    soft = {s.name: s for s in Soft.all}
    if name in soft:
        return soft[name].bind(P)
    if name in ('steps', 'gifts', 'canopy', 'carR2'):                             # the arms of the one who fell behind stay on the pole
        return blend(P, ('litter', 1.0))
    if name == 'belly':
        return blend(P, *spine(P))
    if name == 'neck':
        t = (P - PIV['neck']) @ A.unit(A.FACE + (0, -4, -5) - PIV['neck'])
        a, b = S01(-1, 3, t), S01(7, 11, t)
        return blend(P, ('chest', 1 - a), ('neck', a * (1 - b)), ('head', b))
    if name[:2] in ('up', 'fo'):
        k = name[2]
        d = PIV['ha' + k] - PIV['up' + k]
        a = S01(-4, 4, (P - PIV['fo' + k]) @ (d / np.linalg.norm(d)))
        return blend(P, ('up' + k, 1 - a), ('fo' + k, a))
    if name.startswith('leg') and name != 'legs':
        k = name[3:]
        h, j, f = (PIV[q + k] for q in ('th', 'sh', 'ft'))
        d = A.unit(f - h)
        a, b = S01(-2.5, 2.5, (P - j) @ d), S01(3.6, 2.0, P[:, 1])
        return blend(P, ('th' + k, 1 - a), ('sh' + k, a * (1 - b)), ('ft' + k, a * b))
    return blend(P, ({'collar': 'chest', 'crown': 'head', 'halo': 'head'}.get(name, name), 1.0))


def pins(s):
    b, w = blend(s.rest[:s.held].reshape(-1, 3), (s.hold[0][0], 1.0))
    return [[list(map(int, i)), [round(float(q), 4) for q in j]] for i, j in zip(b, w)]


def part(v, src, dst, on):
    """What hangs leaves the piece it was sculpted with."""
    a = v.parts[src]
    v.to(dst)
    b = v.parts[dst]
    c = on & (a.m > 0)
    b.m[c], b.l[c] = a.m[c], a.l[c]
    a.m[c] = 0


def build(jar, keep=None):
    A.use()
    tex = A.textures()
    at = covil_vol.ID
    lava = at['lava']
    v = A.pieces(12, 11)
    old = A.HAND_R, A.SWORD, A.TIP                                                # the sword again, upright on its own grid
    A.HAND_R, A.SWORD = np.array(GR), np.array((0, -1.0, 0))
    A.TIP = A.HAND_R - A.SWORD * 78
    w = Layers(12, 11, 53)
    A.sword(w)
    A.HAND_R, A.SWORD, A.TIP = old
    v.parts['sword'] = w.parts['sword']
    d = v.parts['drape']
    X, Y, Z = np.meshgrid(*[np.arange(n) + 0.5 for n in d.m.shape], indexing='ij')
    X, Y, Z = X + d.o[0], Y + d.o[1], Z + d.o[2]
    part(v, 'drape', 'draF', Z > 38.5)
    part(v, 'drape', 'draT', Z < -40.8)
    part(v, 'drape', 'draL', X > 0)
    part(v, 'drape', 'draR', X < 0)
    part(v, 'canopy', 'cortina', np.isin(v.parts['canopy'].m, [at[k] for k in ('cloth', 'clothd', 'linend')]) & (Z < -38.6))
    part(v, 'veil', 'veu', Y < 200)
    crumbs(v)
    R.BONES, R.IDX = BONES, {b[0]: i for i, b in enumerate(BONES)}
    alone = lambda n: n == 'sword' or n.startswith(('jar', 'car', 'cab', 'leg')) and n != 'legs'
    full = np.zeros(v.parts['chest'].m.shape, bool)
    for n, p in v.parts.items():
        if not alone(n):
            full |= p.m > 0
    whole = R.blur(np.pad(full.astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    softs()
    pal, rec = R.Palette(), []
    metal = np.isin(np.arange(len(covil_vol.MATS)), [at[m] for m in ('gold', 'goldd', 'bronze', 'edge')])
    for name, p in v.parts.items():
        if not (p.m > 0).any():
            continue
        F = R.faces(p.m)
        i = tuple(F[:, :3].T)
        mat = p.m[i].astype(int)
        own = R.blur(np.pad((p.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        dark = (own if alone(name) else np.maximum(own, 0.5 * own + 0.5 * whole))[i]
        lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
        ax = F[:, 3] // 2
        u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
        rgb, shine = tex[mat, t, u], mat == lava
        rgb = np.where(shine[:, None], rgb, rgb * lit[:, None])
        kind = np.where(shine, 3 if name == 'heart' else 2, np.where(metal[mat], 1, 0)) + (16 if name == 'heart' else 0)   # the water stays when he goes
        if keep is not None:
            keep.append((name, p, F, rgb, kind))
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = binding(name, vox + p.o + 0.5)
        G = F.copy()
        G[:, [0, 2]] += HALF - p.m.shape[0] // 2
        assert G.min() >= 0 and G[:, [0, 2]].max() < 2 * HALF, name
        rec.append(R.pack(G, pal(rgb, kind), B[back.ravel()], W[back.ravel()]))
    mine = sum(map(len, rec))
    m = np.zeros((160, 112, 160), np.int8)                                        # whoever stands before him: 1.8 blocks
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + 80:x1 + 80, y0:y1, z0 + 80:z1 + 80] = k
    F = R.faces(m)
    rec.append(R.pack(F, pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 16), *blend(F, ('alvo', 1.0))))
    hero = np.concatenate(rec)
    # the well behind, in half blocks; the bed itself is drawn by the page
    poco.use()
    tt = poco.textures(jar).reshape(len(covil_vol.MATS), -1, 3).mean(1)
    tv = poco.place()
    sh, half = tv.shade(), tv.m.shape[0] // 2
    F = R.faces(tv.m)
    i = tuple(F[:, :3].T)
    soil = np.isin(tv.m[i], [covil_vol.ID[k] for k in ('sand', 'mud', 'mudb', 'crack', 'salt', 'cut', 'stone')])
    edge = (F[:, 3] != 2) & ((F[:, 0] == 0) | (F[:, 2] == 0) | (F[:, 0] == 2 * half - 1) | (F[:, 2] == 2 * half - 1)) | (F[:, 1] == 0)
    F = F[~edge & ~(soil & (F[:, 1] < 3))]
    i = tuple(F[:, :3].T)
    f = tv.m[i].astype(int)
    lit = np.round(np.clip(sh[i] * 1.1 + 0.10 * (np.random.default_rng(1).random(len(F)) - 0.5), 0.3, 1.2) * 12) / 12
    hot = f == covil_vol.ID['lava']
    near = R.pack(F, pal(np.where(hot[:, None], (160, 255, 208), tt[f] * lit[:, None]), np.where(hot, 2, 0)))
    out = [(x, z, 1.9, 1.55, 2.0) for x, z in ((-5.2, 17.5), (5.2, 17.5), (-7.0, 25), (4.6, 26), (-9.5, 33), (1.8, 34))] + [(7.6, -8.6, 4.5, 1.55, 4.5), (-15, 3, 6.5, 2.6, 7.0), (14, -9, 6, 2.6, 6.5), (-12, 13.4, 3.2, 1.9, 3.5)]
    nodes = sum(s.rows * s.cols for s in Soft.all)
    print('faces', len(hero), 'dele', mine, 'poco', len(near), 'cores', len(pal.rows), 'ossos', len(BONES) + nodes)
    assert len(BONES) + nodes <= 256
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()
    return {'bones': [[a, b, list(map(float, q))] for a, b, q in BONES], 'solid': SOLID, 'half': HALF, 'grip': T3(A.HAND_R), 'shaft': T3(-A.SWORD), 'carro': [[n, i, s, z] for n, i, s, z in CAR], 'polo': A.POLE,
            'softs': [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all],
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(near), 'towerN': [int(q) for q in tv.m.shape], 'things': np.round(np.array(out, float) * 16, 1).tolist()}


if __name__ == '__main__':
    import pickle
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__))
    src = [os.path.join(here, f) for f in ('andor.py', 'rei_rig.py', 'poco.py', 'cavaleiro_rig.py')]
    keep = os.path.join(tempfile.gettempdir(), 'rei_rig.cache')                        # the sculpture is made again only when it changed
    stamp = [os.path.getmtime(f) for f in src]
    old = pickle.load(open(keep, 'rb')) if os.path.exists(keep) else (None, None)
    data = old[1] if old[0] == stamp else build(sys.argv[1])
    pickle.dump((stamp, data), open(keep, 'wb'))
    import sons
    page = open(os.path.join(here, 'rei_palco.html'), encoding='utf8').read()
    for f in ('motor.js', 'rei_anim.js', 'rei_palco.js', 'som_palco.js'):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, f), encoding='utf8').read())
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page.replace('/*DADOS*/', json.dumps({**data, 'sons': sons.pagina('rei')}, separators=(',', ':'))))
    print('KB', os.path.getsize(sys.argv[2]) // 1024)
