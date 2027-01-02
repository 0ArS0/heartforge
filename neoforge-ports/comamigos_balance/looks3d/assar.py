"""Turns the sculpture of a guardian into what the game draws: faces joined into rectangles, one painted sheet, and the bones each corner follows.
Near: every voxel. Far and for the shadows: the same body at half the detail. The movements come from assar.js.
usage: python assar.py cavaleiro|andante|sineiro|coroado|gelo|espantalho|rei|atlante|pedra|forja <game jar> <out dir>"""
import gzip
import os
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro_rig as R  # noqa: E402

CORNERS = {0: ((1, 1, 1), (1, 0, 1), (1, 0, 0), (1, 1, 0)), 1: ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), 2: ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
           3: ((0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)), 4: ((0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 1, 1)), 5: ((1, 1, 0), (1, 0, 0), (0, 0, 0), (0, 1, 0))}


class Sheet:
    """All the paint on one sheet; equal patches share a place."""
    def __init__(self, wide):
        self.wide, self.seen, self.patches = wide, {}, []

    def put(self, rgb, kind):
        a = np.dstack([np.clip(np.round(rgb / 5) * 5, 0, 255).astype(np.uint8), kind.astype(np.uint8)])
        k = (a.shape, a.tobytes())
        if k not in self.seen:
            self.seen[k] = len(self.patches)
            self.patches.append(a)
        return self.seen[k]

    def lay(self):
        o = sorted(range(len(self.patches)), key=lambda i: (-self.patches[i].shape[0], -self.patches[i].shape[1]))
        at, x, y, row = {}, 0, 0, 0
        for i in o:
            h, w = self.patches[i].shape[:2]
            if x + w > self.wide:
                x, y, row = 0, y + row, 0
            at[i], x, row = (x, y), x + w, max(row, h)
        tall = 1
        while tall < y + row:
            tall *= 2
        im = np.zeros((tall, self.wide, 4), np.uint8)
        for i, (px, py) in at.items():
            a = self.patches[i]
            im[py:py + a.shape[0], px:px + a.shape[1]] = a
        return at, im


def rects(col, kind, most):
    """Rectangles that cover every painted cell of a layer (kind >= 0), each of one kind."""
    todo = kind >= 0
    H, W = kind.shape
    for y, x in np.argwhere(todo):
        if not todo[y, x]:
            continue
        k, w, h = kind[y, x], 1, 1
        while x + w < W and w < most and todo[y, x + w] and kind[y, x + w] == k:
            w += 1
        while y + h < H and h < most and (todo[y + h, x:x + w] & (kind[y + h, x:x + w] == k)).all():
            h += 1
        todo[y:y + h, x:x + w] = False
        yield x, y, w, h


def halve(F, col, kind, m, thin):
    """The piece at half the detail: -> faces (in coarse cells), colours, kinds."""
    n = [(q + 1) // 2 * 2 for q in m.shape]
    g = np.zeros(n, bool)
    g[:m.shape[0], :m.shape[1], :m.shape[2]] = m > 0
    c = g.reshape(n[0] // 2, 2, n[1] // 2, 2, n[2] // 2, 2).sum((1, 3, 5)) >= (1 if thin else 3)
    f = R.faces(c)
    key = lambda q: (q[:, 0] * 4096 + q[:, 1]) * 4096 + q[:, 2]
    ks, back = np.unique(key(F[:, :3] // 2), return_inverse=True)
    back = back.ravel()
    mean = np.stack([np.bincount(back, col[:, i]) for i in range(3)], 1) / np.bincount(back)[:, None]
    kd = np.zeros(len(ks), int)
    np.maximum.at(kd, back, kind)
    near = np.clip(np.searchsorted(ks, key(f[:, :3])), 0, len(ks) - 1)
    return f, mean[near], kd[near]


def bury(pieces):
    """Leaves out the faces that lie deep under other pieces: nobody ever sees them, however he bends."""
    lo = np.min([p.o for _, p, *_ in pieces], 0).astype(int) - 3
    hi = np.max([p.o + np.array(p.m.shape) for _, p, *_ in pieces], 0).astype(int) + 3
    g = np.zeros(hi - lo, bool)
    at = lambda p: tuple(slice(int(o - q), int(o - q) + n) for o, q, n in zip(p.o, lo, p.m.shape))
    for name, p, *_ in pieces:
        if not name.startswith(('elo', 'tongue', 'arma', 'strip', 'bell', 'name', 'pennon', 'mane', 'gelo', 'scythe', 'tin', 'sword', 'dra', 'cortina', 'veu')):
            g[at(p)] |= p.m > 0
    for ax in range(3):                                                             # two cells of flesh on every side
        g = np.logical_and.reduce([np.roll(g, k, ax) for k in (-2, -1, 0, 1, 2)])
    out, was, now = [], 0, 0
    for name, p, F, col, kind in pieces:
        c = F[:, :3] + np.array(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))[F[:, 3]] + p.o.astype(int) - lo
        ok = ~g[tuple(c.T)] | name.startswith(('elo', 'tongue', 'arma', 'strip', 'bell', 'name', 'pennon', 'mane', 'gelo', 'scythe', 'tin', 'sword', 'dra', 'cortina', 'veu'))
        was, now = was + len(F), now + int(ok.sum())
        out.append((name, p, F[ok], col[ok], kind[ok]))
    print('faces', was, '->', now)
    return out


def bake(pieces, bind, index, sheet, half, soft, rough=lambda n: False):
    hard, loose = {}, []
    for name, p, F, col, kind in pieces:
        s = 1
        was = sum(map(len, hard.values())), len(loose)
        if half or rough(name):
            thin = (p.m > 0).sum() < 900
            F, col, kind = halve(F, col, kind, p.m, thin)
            s = 2
        for d in range(6):
            q = F[:, 3] == d
            ax = d // 2
            a1, a2 = ((2, 1), (0, 2), (0, 1))[ax]                                   # across, down
            for lay in np.unique(F[q, ax]):
                i = np.flatnonzero(q & (F[:, ax] == lay))
                u, v = F[i, a1], F[i, a2]
                u0, v0 = u.min(), v.min()
                K = np.full((v.max() - v0 + 1, u.max() - u0 + 1), -1)
                C = np.zeros((*K.shape, 3))
                K[v - v0, u - u0], C[v - v0, u - u0] = kind[i], col[i]
                stack = [r for r in rects(C, K, 16 // s)]
                while stack:
                    x, y, w, h = stack.pop()
                    lo = np.zeros(3)
                    lo[ax], lo[a1], lo[a2] = lay, x + u0, y + v0
                    size = np.ones(3)
                    size[a1], size[a2] = w, h
                    P = (lo + size * np.array(CORNERS[d])) * s + p.o
                    B, W = bind(name, P - np.array(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))[d] * 0.5)
                    one = (W[:, 0] > 0.985).all() and (B[:, 0] == B[0, 0]).all() and B[0, 0] < soft
                    if not one and max(w, h) * s > 3:                                 # what bends is cut small
                        if w >= h:
                            stack += [(x, y, w // 2, h), (x + w // 2, y, w - w // 2, h)]
                        else:
                            stack += [(x, y, w, h // 2), (x, y + h // 2, w, h - h // 2)]
                        continue
                    k = K[y, x]
                    t = sheet.put(C[y:y + h, x:x + w], np.full((h, w), k))
                    uv = [((c[a1]) * w, (c[a2]) * h) for c in CORNERS[d]]
                    rec = (P, t, uv, int(k), d, B, W)
                    if one:
                        hard.setdefault((index[int(B[0, 0])], d), []).append(rec)
                    else:
                        loose.append(rec)
        if not half and sum(map(len, hard.values())) + len(loose) - sum(was) > 1500:
            print('  ', name, sum(map(len, hard.values())) - was[0], len(loose) - was[1])
    return hard, loose


def write(out, hard, loose, at, index):
    U = lambda t, uv: b''.join(struct.pack('>HH', at[t][0] + int(a), at[t][1] + int(b)) for a, b in uv)
    X = lambda P: struct.pack('>12h', *np.round(P * 4).astype(int).ravel())
    out.append(struct.pack('>H', len(hard)))
    for (b, d), q in sorted(hard.items()):
        out.append(struct.pack('>BBI', b, d, len(q)))
        for P, t, uv, k, *_ in q:
            out.append(struct.pack('>B', k) + X(P) + U(t, uv))
    out.append(struct.pack('>I', len(loose)))
    for P, t, uv, k, d, B, W in loose:
        w = np.floor(W * 255 + 0.5).astype(int)
        w[:, 0] += 255 - w.sum(1)
        out.append(struct.pack('>BB', k, d) + X(P) + U(t, uv) + bytes(index[int(b)] if q else 0 for bs, ws in zip(B, w) for b, q in zip(bs, ws)) + bytes(np.clip(w, 0, 255).astype(np.uint8).ravel()))


if __name__ == '__main__':
    who, jar, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    pieces = []
    if who == 'andante':
        R.andante()
    if who == 'sineiro':
        import sineiro_rig as Q
        Q.build(jar, pieces)
        bind = Q.binding
    elif who in ('coroado', 'gelo'):                                               # him, and the thorn of ice he calls out of the ground
        import coroado_rig as Q
        Q.build(jar, pieces)
        bind = Q.binding
        pieces = [(n, p, F, col, np.where(k & 16, 3, np.array((0, 1, 2, 2, 0))[k & 7])) for n, p, F, col, k in pieces if (n == 'gelo0') == (who == 'gelo')]
    elif who in ('espantalho', 'rei'):
        Q = __import__(who + '_rig')
        Q.build(jar, pieces)
        bind = Q.binding
        pieces = [(n, p, F, col, np.where(k & 16, 3, k & 7)) for n, p, F, col, k in pieces]
    elif who in ('atlante', 'pedra', 'forja'):
        import ultimos_rig as Q
        bind = Q.pieces(jar, who, pieces)
    else:
        R.build(jar, pieces)
        bind = R.binding
    if who in ('espantalho', 'rei'):                                               # what one day is not there hides nothing: each of them by itself
        whole = lambda n: n if n.startswith(('crow', 'voo', 'asa', 'jar')) or n == 'litter' else n[-2:] if n.startswith(('car', 'cab', 'leg')) and n != 'legs' else ''
    if who in ('atlante', 'pedra', 'forja'):
        whole = Q.WHO[who].apart
    if who in ('espantalho', 'rei', 'atlante', 'pedra', 'forja'):
        pieces = [q for g in sorted({whole(n) for n, *_ in pieces}) for q in bury([t for t in pieces if whole(t[0]) == g])]
    elif who != 'gelo':
        pieces = bury(pieces)
    names = [b[0] for b in R.BONES]
    kept = [i for i, n in enumerate(names) if (n == 'gelo0' if who == 'gelo' else n not in ('root', 'alvo') and not n.startswith(('gelo', 'povo')))]
    nodes = 0 if who == 'gelo' else sum(s.rows * s.cols for s in R.Soft.all)
    index = {i: k for k, i in enumerate(kept)} | {len(names) + i: len(kept) + i for i in range(nodes)}
    sheet = Sheet(512)
    near, far = (bake(pieces, bind, index, sheet, h, len(names), Q.WHO[who].rough if who in ('atlante', 'pedra', 'forja') else lambda n: False) for h in (False, True))
    at, im = sheet.lay()
    rest = [b''.join((struct.pack('>2s', b'M2'), struct.pack('>HH', im.shape[1], im.shape[0])))]
    for hard, loose in (near, far):
        write(rest, hard, loose, at, index)
        print('retangulos', sum(map(len, hard.values())), 'moles', len(loose))
    with open(os.path.join(out, who + '.mesh'), 'wb') as f:
        f.write(gzip.compress(b''.join(rest), 9))
    k = im[..., 3]
    used = im.copy()
    used[..., 3] = 255
    Image.fromarray(used).save(os.path.join(out, who + '.png'), optimize=True)
    s = np.zeros_like(im)                                                          # for shaders that read it: what is metal, what burns
    s[..., 0], s[..., 1], s[..., 3] = np.where((k == 1) | (k == 3), 120, 20), np.where((k == 1) | (k == 3), 40, 8), np.where(k == 2, 254, 255)
    Image.fromarray(s).save(os.path.join(out, who + '_s.png'), optimize=True)
    print(who, 'folha', im.shape[1], im.shape[0], 'KB', *(os.path.getsize(os.path.join(out, who + e)) // 1024 for e in ('.mesh', '.png', '_s.png')))
