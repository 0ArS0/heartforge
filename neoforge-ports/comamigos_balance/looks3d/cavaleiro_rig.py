"""The skeleton of the Knight without an Oath, and the page where his movements are seen and judged before they go to the game.
Rigid pieces follow one bone; flesh at the joints blends two; cape, caparison, mane, tail, plume and banner hang from nodes that the
page moves by physics (the same will run in the game).
Twice: mounted, and on foot after the horse is gone (the same man, without what belonged to the horse).
usage: python cavaleiro_rig.py <game jar> <out.html> [andante]"""
import base64
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro  # noqa: E402
import covil_vol  # noqa: E402
import torre  # noqa: E402
from covil_vol import DIRS, spline  # noqa: E402

GRIP = (0.0, 46.0, 0.0)                                                          # where the weapon is held, on its own grid
BONES = [  # name, parent, pivot
    ('root', None, (0, 0, 0)), ('body', 'root', (0, 27, 0)), ('rump', 'body', (0, 28, -5)),
    ('neck1', 'body', (0, 33, 15)), ('neck2', 'neck1', (0, 42, 21)), ('hhead', 'neck2', (0, 50, 25)), ('jaw', 'hhead', (0, 46.5, 28)),
    *[(a + k, None, p) for k, s, z in (('FL', 1, 0), ('FR', -1, 0)) for a, p in (('u', (5.2 * s, 24, 14)), ('l', (5.4 * s, 14.5, 15)), ('f', (5.4 * s, 6, 14)))],
    *[(a + k, None, p) for k, s in (('HL', 1), ('HR', -1)) for a, p in (('u', (5.6 * s, 25, -17)), ('l', (6.2 * s, 14.5, -22)), ('f', (6.2 * s, 6, -19)))],
    ('seat', 'body', (0, 36, -3)), ('torso', 'seat', (0, 40, -3)), ('chest', 'torso', (0, 46, -3)), ('head', 'chest', (0, 58, -3)),
    ('pauL', None, (9, 54, -3)), ('pauR', None, (-9, 54, -3)),
    ('upR', None, (-10.6, 52, -3)), ('foR', None, (-15.4, 43.5, -0.5)), ('haR', None, (-13.6, 42.8, 9.6)),
    ('upL', None, (10.6, 52, -3)), ('foL', None, (14.6, 43, 0)), ('haL', None, (5.4, 43, 9.4)), ('esc', None, (14.6, 43, 0)),
    ('thL', None, (5.4, 38, -2)), ('shL', None, (11.3, 33, 9.2)), ('thR', None, (-5.4, 38, -2)), ('shR', None, (-11.3, 33, 9.2)),
    ('ftL', None, (11.6, 21, 6.4)), ('ftR', None, (-11.6, 21, 6.4)),
    ('arma', None, GRIP), ('lantern', None, (-8.0, 35.5, -9.6)), ('redea', None, (5.4, 43, 9.4)), ('alvo', None, (0, 0, 0)),
]
IDX = {b[0]: i for i, b in enumerate(BONES)}
HORSE = {'body', 'rump', 'neck1', 'neck2', 'hhead', 'jaw', 'lantern', 'redea', *(a + b + c for a in 'ulf' for b in 'FH' for c in 'LR')}
ON_FOOT = False


def andante():
    """From here on, everything is of the man who lost his horse."""
    global ON_FOOT, IDX
    ON_FOOT = True
    BONES[:] = [(n, 'root' if n == 'seat' else p, q) for n, p, q in BONES if n not in HORSE]
    IDX = {b[0]: i for i, b in enumerate(BONES)}


def of_the_horse(piece):
    return piece in ('barrel', 'neck', 'mane', 'tail', 'peytral', 'crinet', 'saddle', 'lantern', 'hhead', 'jaw') or piece.startswith(('leg', 'hang', 'rein'))


S01 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Soft:
    """A net of nodes: rest[row][col]; the first rows are held by bones."""
    all = []

    def __init__(self, name, rest, hold, held=1, **k):
        self.name, self.rest, self.hold, self.held, self.k = name, np.array(rest, float), hold, held, k
        self.rows, self.cols = self.rest.shape[:2]
        self.first = len(BONES) + sum(s.rows * s.cols for s in Soft.all)
        Soft.all.append(self)

    def bind(self, P, fine=14):
        """Nearest place on the net for each point -> four nodes and their weights."""
        r = np.linspace(0, self.rows - 1, (self.rows - 1) * fine + 1)
        c = np.linspace(0, self.cols - 1, max(1, (self.cols - 1) * fine + 1))
        R, C = (q.ravel() for q in np.meshgrid(r, c, indexing='ij'))
        r0, c0 = np.minimum(R.astype(int), self.rows - 2), np.minimum(C.astype(int), max(0, self.cols - 2))
        fr, fc = R - r0, C - c0
        c1 = np.minimum(c0 + 1, self.cols - 1)
        X = lambda a, b: self.rest[a, b]
        Q = X(r0, c0) * ((1 - fr) * (1 - fc))[:, None] + X(r0, c1) * ((1 - fr) * fc)[:, None] + X(r0 + 1, c0) * (fr * (1 - fc))[:, None] + X(r0 + 1, c1) * (fr * fc)[:, None]
        k = np.array([np.argmin(((Q - p) ** 2).sum(1)) for p in P])
        n = lambda a, b: self.first + a[k] * self.cols + b[k]
        return (np.stack([n(r0, c0), n(r0, c1), n(r0 + 1, c0), n(r0 + 1, c1)], 1),
                np.stack([(1 - fr) * (1 - fc), (1 - fr) * fc, fr * (1 - fc), fr * fc], 1)[k])


def blend(P, *pairs):
    """pairs = (bone, weight array): the four heaviest."""
    W = np.stack([np.broadcast_to(w, len(P)) for _, w in pairs], 1).astype(float)
    B = np.array([IDX[b] for b, _ in pairs])
    o = np.argsort(-W, 1)[:, :4]
    w, b = np.take_along_axis(W, o, 1), B[o]
    if w.shape[1] < 4:
        w = np.pad(w, ((0, 0), (0, 4 - w.shape[1])))
        b = np.pad(b, ((0, 0), (0, 4 - b.shape[1])))
    return b, w / w.sum(1, keepdims=True)


NECK, NT = spline([(0, 32, 16), (0, 41, 22), (0, 50, 25)], 0.25)


def neck_at(P):
    return NT[np.array([np.argmin(((NECK - p) ** 2)[:, 1:].sum(1)) for p in P])]


def neck(P, whole=1.0):
    t = neck_at(P)
    a, b, c = S01(0.02, 0.24, t), S01(0.36, 0.62, t), S01(0.82, 1.0, t)
    return blend(P, ('body', 1 - a), ('neck1', a * (1 - b)), ('neck2', b * (1 - c)), ('hhead', c))


def leg(k):
    front = k[0] == 'F'
    return lambda P: (lambda a, b: blend(P, ('u' + k, 1 - a), ('l' + k, a * (1 - b)), ('f' + k, b)))(1 - S01(12.4, 16.6, P[:, 1] + (0 if front else 0.3) * (P[:, 2] + 20)), 1 - S01(4.4, 7.4, P[:, 1]))


def softs():
    Soft.all.clear()
    # the cape, as it was sculpted: a sheet between two curves
    A, B = (spline(p, 0.5) for p in ([(-9.4, 57, -6.6), (0, 58.6, -8.6), (9.4, 57, -6.6)], [(-15, 24, -31), (-5, 20, -38), (5, 21, -38), (15, 26, -30)]))
    at = lambda c, t: np.array([np.interp(t, c[1], c[0][:, i]) for i in range(3)])
    rows, cols = 8, 6
    g = np.array([[at(A, c / (cols - 1)) * (1 - r / (rows - 1)) + at(B, c / (cols - 1)) * r / (rows - 1) for c in range(cols)] for r in range(rows)])
    Soft('cape', g, [['chest', 1]], 1, memory=0.0030, drag=0.978, wind=1.0, peso=820, teto=2)
    for side, s in (('L', 1), ('R', -1)) if not ON_FOOT else ():
        for q, z0, z1, top, out, hold in (('H', -25, -7, 38.5, 9.4, 'rump'), ('F', 8, 19, 35, 9.0, 'body')):
            ys, n = (31, 26, 21, 16, 10), 5 if q == 'H' else 3
            Soft('hang' + q + side, [[((out + (top - y) * 0.13) * s, y, z0 + (z1 - z0) * c / (n - 1)) for c in range(n)] for y in ys], [[hold, 1]], 1, memory=0.010, drag=0.975, wind=0.35)
    C, T = spline([(0, 36, 11), (0, 44, 16), (0, 53, 20), (0, 56, 25)], 0.5)
    for side, s in (('L', 1), ('R', -1)) if not ON_FOOT else ():
        top = [C[int((len(C) - 1) * c / 5)] for c in range(6)]
        Soft('mane' + side, [[p + np.array(d) * (s, 1, 1) for p in top] for d in ((1.2, 0.4, -1.0), (4.2, -4.0, -3.0), (5.0, -12.5, -3.0))], [['neck', 1]], 1, memory=0.016, drag=0.975, wind=0.6)
    if not ON_FOOT:
        Soft('tail', [[p] for p in ((0, 34, -24), (0, 32.5, -29), (0, 26.5, -31.3), (0, 20, -32), (0, 14, -31.6), (0, 8, -31))], [['rump', 1]], 2, memory=0.006, drag=0.985, wind=0.6)
    Soft('plume', [[p] for p in ((0, 71.5, -4.5), (0, 73, -9), (0, 69, -14), (0, 62, -16), (0, 54, -15.5))], [['head', 1]], 2, memory=0.016, drag=0.98, wind=0.8)
    Soft('strip', [[p] for p in ((0, 71, -1), (0, 67, -6), (0, 59, -7.5), (0, 50, -10))], [['arma', 1]], 1, memory=0.003, drag=0.985, wind=1.4)


def binding(name, P):
    soft = {s.name: s for s in Soft.all}
    one = lambda b: blend(P, (b, 1.0))
    if name.startswith('hang'):
        b, w = soft[name].bind(P)
        b1, w1 = one('rump' if name[4] == 'H' else 'body')
        up = P[:, 1] > 31
        b[up], w[up] = b1[up], w1[up]
        return b, w
    if name == 'mane':
        (bl, wl), (br, wr) = soft['maneL'].bind(P), soft['maneR'].bind(P)
        left = P[:, 0] >= 0
        return np.where(left[:, None], bl, br), np.where(left[:, None], wl, wr)
    if name in soft:
        return soft[name].bind(P)
    if name == 'barrel':
        a = 1 - S01(-13, -1, P[:, 2])
        return blend(P, ('body', 1 - a), ('rump', a))
    if name in ('neck', 'crinet'):
        return neck(P)
    if name.startswith('leg'):
        return leg(name[3:])(P)
    if name.startswith('rein'):
        t = np.clip((36 - P[:, 2]) / 27, 0, 1)
        return blend(P, ('jaw', 1 - t), ('redea', t))                                   # the hand, as long as he rides
    if name in ('shL', 'shR'):                                                       # the boot turns at the ankle
        a = S01(19.4, 22.2, P[:, 1])
        return blend(P, (name, a), ('ft' + name[2], 1 - a))
    return one({'peytral': 'body', 'saddle': 'body'}.get(name, name))


def pins(s):
    """What holds each node of the held rows: four bones and their weights."""
    P = s.rest[:s.held].reshape(-1, 3)
    b, w = neck(P) if s.hold[0][0] == 'neck' else blend(P, (s.hold[0][0], 1.0))
    return [[list(map(int, i)), [round(float(q), 4) for q in j]] for i, j in zip(b, w)]


def faces(m):
    """Every face of a voxel that looks at air: (i, j, k, dir)."""
    pad = np.pad(m, 1) > 0
    out = []
    for d, (dx, dy, dz) in enumerate(DIRS):
        nb = pad[1 + dx:pad.shape[0] - 1 + dx, 1 + dy:pad.shape[1] - 1 + dy, 1 + dz:pad.shape[2] - 1 + dz]
        q = np.argwhere((m > 0) & ~nb)
        out.append(np.c_[q, np.full(len(q), d)])
    return np.concatenate(out)


LIGHT = os.environ.get('HF_LEVE', '')                                              # the same body with the small bumps and pits smoothed away: fewer faces to draw


def skin(p):
    """The faces of a piece; in the light version, of the piece after its surface is smoothed. What is thin, and what burns, stays as it is."""
    if LIGHT:
        for _ in range(int(LIGHT)):
            a = np.pad(p.m > 0, 2)
            n = np.round(blur(a.astype(np.float32), 1) * 27)
            big = n >= 14
            grow = lambda q: blur(q.astype(np.float32), 1) > 0.01
            far = a & ~big & ~grow(big)                                               # points, chains, plates: nothing of the smoothed body is near them
            new = (big | far | (a & grow(far)) | (np.pad(p.m, 2) == covil_vol.ID['lava']))[2:-2, 2:-2, 2:-2]
            m, src = p.m.copy(), np.pad(p.m, 1)
            for d in DIRS:                                                            # what fills a pit is of what is around it
                nb = src[1 + d[0]:src.shape[0] - 1 + d[0], 1 + d[1]:src.shape[1] - 1 + d[1], 1 + d[2]:src.shape[2] - 1 + d[2]]
                m = np.where((m == 0) & new & (nb != covil_vol.ID['lava']), nb, m)
            m[~new] = 0
            p.m = m
    return faces(p.m)


def blur(a, r):
    for ax in range(3):
        c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in range(3)]), axis=ax)
        a = (np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


class Palette:
    def __init__(self):
        self.ids, self.rows = {}, []

    def __call__(self, rgb, kind):
        """rgb 0-255 arrays, kind 0 dull 1 metal 2 shines -> indices."""
        q = np.c_[np.clip(np.round(np.asarray(rgb) / 6) * 6, 0, 255).astype(int), np.broadcast_to(kind, len(rgb)).astype(int)]
        out = np.empty(len(q), np.int32)
        for i, k in enumerate(map(tuple, q)):
            if k not in self.ids:
                self.ids[k] = len(self.rows)
                self.rows.append(k)
            out[i] = self.ids[k]
        return out


def pack(F, col, B=None, W=None):
    """13 bytes a face: x y z dir, colour (2), bones (4), weights (4) -> 14."""
    a = np.zeros((len(F), 14), np.uint8)
    a[:, :4] = F
    a[:, 4], a[:, 5] = col & 255, col >> 8
    if B is not None:
        w = np.floor(W * 255 + 0.5).astype(int)
        w[:, 0] += 255 - w.sum(1)
        a[:, 6:10], a[:, 10:14] = B, np.clip(w, 0, 255)
    return a


def build(jar, keep=None):
    """keep: a list that receives every piece as it is painted (name, grid, faces, colours, kinds), for assar.py."""
    cavaleiro.use()
    tex = cavaleiro.textures()
    metal = np.isin(np.arange(len(covil_vol.MATS)), [covil_vol.ID[m] for m in ('steel', 'steeld', 'gold', 'blade')])
    lava = covil_vol.ID['lava']
    v = cavaleiro.pieces()
    # the weapon upright on its own grid; the right rein crosses over to the hand that holds both
    w = cavaleiro.Layers(6, 7, 61)
    cavaleiro.halberd(w, GRIP, (0, 1, 0))
    v.parts['arma'], v.parts['strip'] = w.parts['arma'], w.parts['strip']
    w = cavaleiro.Layers(6, 7, 61)
    w.to('r')
    w.tube([(-3.2, 41.6, 36), (-6.6, 43, 27), (-4.4, 47.5, 17), (4.4, 44, 10)], 0.55, 0.55, 'leather', (1, 1))
    v.parts['reinR'] = w.parts['r']
    if ON_FOOT:
        for n in [n for n in v.parts if of_the_horse(n)]:
            del v.parts[n]
    whole = blur(np.pad((v.whole().m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
    softs()
    pal, rec, count = Palette(), [], {}
    for name, p in v.parts.items():
        F = skin(p)
        i = tuple(F[:, :3].T)
        C = F[:, :3] + p.o + 0.5
        mat = p.m[i].astype(int)
        own = blur(np.pad((p.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        dark = (own if name in ('arma', 'strip') else np.maximum(own, 0.5 * own + 0.5 * whole))[i]
        lit = np.round(np.clip(1.02 - 0.72 * (dark - 0.40) + 0.085 * p.l[i], 0.30, 1.35) * 12) / 12
        ax = F[:, 3] // 2
        u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
        rgb = tex[mat, t, u]
        glow = mat == lava
        col = pal(np.where(glow[:, None], rgb, rgb * lit[:, None]), np.where(glow, 2, np.where(metal[mat], 1, 0)))
        if keep is not None:
            keep.append((name, p, F, np.where(glow[:, None], rgb, rgb * lit[:, None]), np.where(glow, 2, np.where(metal[mat], 1, 0))))
        vox, back = np.unique(F[:, :3], axis=0, return_inverse=True)
        B, W = binding(name, vox + p.o + 0.5)
        rec.append(pack(F, col, B[back.ravel()], W[back.ravel()]))
        count[name] = len(F)
    # whoever stands before him, for the size: 1.8 blocks
    m = np.zeros((96, 112, 96), np.int8)
    for (x0, x1), (y0, y1), (z0, z1), k in (((-4, 4), (21, 29), (-4, 4), 1), ((-4, 4), (10, 21), (-2, 2), 2), ((-8, -4), (10, 21), (-2, 2), 1), ((4, 8), (10, 21), (-2, 2), 1), ((-4, 4), (0, 10), (-2, 2), 3)):
        m[x0 + 48:x1 + 48, y0:y1, z0 + 48:z1 + 48] = k
    F = faces(m)
    col = pal(np.array(((0, 0, 0), (150, 142, 128), (96, 104, 118), (70, 66, 74)))[m[tuple(F[:, :3].T)]], 0)
    rec.append(pack(F, col, *blend(F, ('alvo', 1.0))))
    hero = np.concatenate(rec)
    # the tower behind, one voxel a block
    torre.use()
    tt = torre.textures(jar).reshape(len(covil_vol.MATS), -1, 3).mean(1)
    tv = torre.tower()
    sh = tv.shade()
    n = np.array(tv.n) // 2
    g = tv.m.reshape(n[0], 2, n[1], 2, n[2], 2).transpose(0, 2, 4, 1, 3, 5).reshape(*n, 8)
    s8 = sh.reshape(n[0], 2, n[1], 2, n[2], 2).transpose(0, 2, 4, 1, 3, 5).reshape(*n, 8)
    full = (g > 0).sum(-1)
    top = np.argmax(g > 0, -1)
    bm = np.where(full >= 3, np.take_along_axis(g, top[..., None], -1)[..., 0], 0)
    bs = np.where(g > 0, s8, 0).sum(-1) / np.maximum(full, 1)
    F = faces(bm)
    F = F[~((F[:, 1] == 0) & (F[:, 3] == 3))]
    i = tuple(F[:, :3].T)
    rng = np.random.default_rng(1)
    f = bm[i].astype(int)
    lit = np.round(np.clip(bs[i] * 1.25 + 0.14 * (rng.random(len(F)) - 0.5), 0.3, 1.2) * 14) / 14
    col = pal(np.where((f == covil_vol.ID['lava'])[:, None], (255, 170, 60), tt[f] * lit[:, None]), np.where(f == covil_vol.ID['lava'], 2, 0))
    tower = pack(F, col)
    print('faces', len(hero), 'torre', len(tower), 'cores', len(pal.rows), 'ossos', len(BONES) + sum(s.rows * s.cols for s in Soft.all))
    soft = sum(count[k] for k in count if k in ('cape', 'mane', 'tail', 'plume', 'strip') or k.startswith('hang'))
    print('faces de pano e pelo', soft)
    b64 = lambda a: base64.b64encode(a.tobytes()).decode()
    return {'pe': ON_FOOT, 'bones': [[n, p, list(map(float, q))] for n, p, q in BONES],
            'softs': [dict(name=s.name, rows=s.rows, cols=s.cols, first=s.first, held=s.held, pins=pins(s), rest=np.round(s.rest, 3).reshape(-1, 3).tolist(), **s.k) for s in Soft.all],
            'palette': b64(np.array(pal.rows, np.uint8)), 'hero': b64(hero), 'tower': b64(tower), 'towerN': [int(q) for q in n]}


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    import sons
    if sys.argv[3:] == ['andante']:
        andante()
    data = json.dumps({**build(sys.argv[1]), 'sons': sons.pagina('andante' if ON_FOOT else 'cavaleiro')}, separators=(',', ':'))
    page = open(os.path.join(here, 'cavaleiro_palco.html'), encoding='utf8').read()
    for f in ('cavaleiro_anim.js', 'andante_anim.js', 'cavaleiro_palco.js', 'som_palco.js'):
        page = page.replace('/*' + f + '*/', open(os.path.join(here, f), encoding='utf8').read())
    page = page.replace('/*DADOS*/', data)
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page)
    print('KB', len(page) // 1024)
