"""Voxel sculpting for player-attached parts (1 voxel = 0.5 px), painted like pixel art.
A Part is one bone: the bone's own box is solid (never drawn), everything sculpted sits outside it.
Space: px, origin at the centre of the bone box, y up, front = -z, +x = the player's right."""
import math
import random

import numpy as np

V = 0.5
NB6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
NB26 = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
LIGHT = (-0.42, 0.74, -0.52)
_n = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _n for v in LIGHT)

_rng = random.Random(11)
_h = {}


def rnd(*k):
    if k not in _h:
        _h[k] = _rng.random()
    return _h[k]


def vnoise(x, y, z=0.0, seed=0):
    x0, y0, z0 = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - x0, y - y0, z - z0
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    v = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                v += w * rnd('n', seed, x0 + dx, y0 + dy, z0 + dz)
    return v


def hx(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def catmull(pts, n):
    """Points along a Catmull-Rom spline through pts: [(t in 0..1 by arc length, (x, y, z))]."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for s in range(len(pts) - 1):
        p0, p1, p2, p3 = P[s], P[s + 1], P[s + 2], P[s + 3]
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * ((2 * p1[a]) + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in range(3)))
    out.append(tuple(pts[-1]))
    L = [0.0]
    for a, b in zip(out, out[1:]):
        L.append(L[-1] + math.dist(a, b))
    tot = L[-1] or 1.0
    return [(l / tot, p) for l, p in zip(L, out)], tot


DIR = {'f': (0, 0, -1), 'b': (0, 0, 1), 'r': (1, 0, 0), 'l': (-1, 0, 0), 't': (0, 1, 0), 'd': (0, -1, 0)}


class Part:
    def __init__(self, name, half):
        self.name, self.half = name, half
        self.n = tuple(int(round(a / V)) for a in half)
        self.cells = {}      # (i, j, k) -> [material, level (float), layer]
        self.decals = []     # (cell, direction, glow level 0-3)
        self.rims = []       # (voxel, point): the lower lip of each scale on the sides, for heat showing underneath

    def inside(self, c):
        return all(-self.n[a] <= c[a] < self.n[a] for a in range(3))

    @staticmethod
    def centre(c):
        return tuple((c[a] + 0.5) * V for a in range(3))

    @staticmethod
    def cell(p):
        return tuple(int(math.floor(p[a] / V)) for a in range(3))

    def put(self, c, mat, lvl=3.0, layer='out', over=True):
        if self.inside(c) or (not over and c in self.cells):
            return
        self.cells[c] = [mat, lvl, layer]

    # ------------------------------------------------------------------ scales that hug the bone
    def shell(self):
        nx, ny, nz = self.n
        Wx, Wz = 2 * nx, 2 * nz
        for j in range(-ny, ny):
            v = j + ny
            for i in range(-nx, nx):
                yield (i, j, -nz - 1), 'f', i + nx, v
                yield (i, j, nz), 'b', Wx + Wz + (nx - 1 - i), v
            for k in range(-nz, nz):
                yield (nx, j, k), 'r', Wx + (k + nz), v
                yield (-nx - 1, j, k), 'l', 2 * Wx + Wz + (nz - 1 - k), v
        for i in range(-nx, nx):
            for k in range(-nz, nz):
                yield (i, ny, k), 't', i + nx, k + nz
                yield (i, -ny - 1, k), 'd', i + nx, k + nz

    def hug(self, mask, mat, faces='fbrl', cw=4, rh=3, thick=None, seed=0, lvl=3.0, stagger=True, style='scale'):
        """Overlapping scales lying on the bone: whole scales appear where mask(x, y, z) > 0.5.
        style 'scale': each one painted as a rounded scale tucked under the row above; thick 2 = raised like shingles.
        style 'plate': plain rectangular plates (belly scutes); thick 2 = the whole plate twice as proud."""
        groups = {}
        for c, f, u, v in self.shell():
            if f not in faces:
                continue
            g = f if f in 'td' else 's'
            row = v // rh
            off = (cw // 2) if (stagger and row % 2) else 0
            groups.setdefault((g, row, (u + off) // cw), []).append((c, f, (u + off) % cw, v % rh, u))
        chosen = {}
        for key, lst in groups.items():
            p = tuple(sum(self.centre(c)[a] for c, *_ in lst) / len(lst) for a in range(3))
            by = {}                                  # a scale that wraps a corner belongs to the face that wants it most
            for c, f, *_ in lst:
                by.setdefault(f, []).append(mask(*self.centre(c)))
            m = max(sum(v) / len(v) for v in by.values())
            if m > 0.5:
                r = rnd('cell', self.name, seed, key)
                chosen[key] = (lst, m, p, r, mat(p, m, r) if callable(mat) else mat, thick(p, m, r) if thick else 1)
        TOP, MID = (-0.4, 1.1, 1.0, -0.5), (0.4, 0.7, 0.2, -0.7)
        for key, (lst, m, p, r, mt, th) in chosen.items():
            g, row, col = key
            for c, f, lu, lv, u in lst:
                d = DIR[f]
                up = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                jit = (r - 0.5) * 0.7
                if style == 'plate' or cw != 4 or rh != 3:
                    s = (1.0 if lv == rh - 1 else -1.1 if lv == 0 else 0.0) + (0.7 if lu == 0 else -0.7 if lu == cw - 1 else 0.0)
                    for t in range(th):
                        self.put((c[0] + d[0] * t, c[1] + d[1] * t, c[2] + d[2] * t), mt, lvl + s + jit + 0.5 * t, 'hug')
                    continue
                if lv == 0 and lu in (0, cw - 1):                     # lower corners: the scale below shows through
                    off2 = (cw // 2) if (stagger and (row - 1) % 2) else 0
                    below = chosen.get((g, row - 1, (u + off2) // cw))
                    if below:
                        self.put(c, below[4], lvl + 0.9 + (below[3] - 0.5) * 0.9, 'hug')
                    continue
                if lv == 2:
                    self.put(c, mt, lvl + TOP[lu] + jit - (0.8 if th > 1 else 0.0), 'hug')
                    if th > 1 and lu in (1, 2) and g == 's':
                        self.rims.append((c, d, self.centre(c)))      # tucked under the scale above: heat shows here
                elif lv == 1:
                    self.put(c, mt, lvl + MID[lu] + jit, 'hug')
                    if th > 1:
                        self.put(up, mt, lvl + MID[lu] + jit + 0.6, 'hug')
                else:
                    self.put(c, mt, lvl - 1.7 + jit, 'hug')
                    if th > 1:
                        self.put(up, mt, lvl - 0.7 + jit, 'hug')

    def fill_edges(self):
        """Closes the notch left along the bone's edges where two scaled faces meet."""
        nx, ny, nz = self.n
        lo, hi = (-nx - 1, -ny - 1, -nz - 1), (nx, ny, nz)
        add = {}
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                for k in range(lo[2], hi[2] + 1):
                    c = (i, j, k)
                    out = [a for a in range(3) if c[a] == lo[a] or c[a] == hi[a]]
                    if len(out) != 2 or c in self.cells:
                        continue
                    nb = []
                    for a in out:
                        q = list(c)
                        q[a] += 1 if c[a] == lo[a] else -1
                        nb.append(tuple(q))
                    if all(q in self.cells and self.cells[q][2] == 'hug' for q in nb):
                        m = self.cells[nb[0]]
                        add[c] = [m[0], m[1] - 0.8, 'hug']
        self.cells.update(add)

    # ------------------------------------------------------------------ things that stick out
    def tube(self, pts, r0, r1, mat, lvl=(2.0, 5.0), rings=0, rpow=1.0, layer='out', flat=(1, 1, 1), ring_depth=1.2):
        """Tapering horn/spike/tail along a spline. flat = per-axis squash of the cross-section."""
        sm, tot = catmull(pts, max(8, int(12 * max(1.0, math.dist(pts[0], pts[-1])))))
        # Every voxel near the spline keeps its closest sample (the first, on a tie), in the order the samples reach it: the
        # noise is drawn in that order, so it must not change.
        ts, ps = np.array([t for t, _ in sm]), np.array([p for _, p in sm], float)
        rs = np.array([r1 + (r0 - r1) * (1 - t) ** rpow for t, _ in sm])
        c0 = np.floor(ps / V).astype(int)
        cs, ds, order, who = [], [], [], []
        reach = np.ceil(rs / V).astype(int) + 1
        width = (2 * int(reach.max()) + 1) ** 3 + 1
        for R in np.unique(reach):
            at = np.nonzero(reach == R)[0]
            g = np.arange(-R, R + 1)
            off = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
            for part in np.array_split(at, max(1, len(at) * len(off) // 400000)):
                c = c0[part][:, None, :] + off[None]
                e = ((c + 0.5) * V - ps[part][:, None, :]) / np.array(flat, float)
                d = np.sqrt(e[..., 0] ** 2 + e[..., 1] ** 2 + e[..., 2] ** 2) / np.maximum(rs[part], 1e-6)[:, None]
                a, b = np.nonzero(d <= 1.0)
                cs.append(c[a, b])
                ds.append(d[a, b])
                order.append(part[a] * width + 1 + b)
                who.append(part[a])
        n = np.arange(len(ps))
        cs, ds = np.concatenate(cs + [c0]), np.concatenate(ds + [np.zeros(len(n))])
        order, who = np.concatenate(order + [n * width]), np.concatenate(who + [n])
        lo = cs.min(0)
        size = cs.max(0) - lo + 1
        key = ((cs - lo) * np.array([size[1] * size[2], size[2], 1])).sum(1)
        near = np.lexsort((order, ds, key))
        near = near[np.r_[True, np.diff(key[near]) > 0]]
        first = np.lexsort((order, key))
        first = order[first[np.r_[True, np.diff(key[first]) > 0]]]
        near = near[np.argsort(first)]
        best = {tuple(c): (t, d) for c, t, d in zip(cs[near].tolist(), ts[who[near]].tolist(), ds[near].tolist())}
        for c, (t, d) in best.items():
            l = lvl[0] + (lvl[1] - lvl[0]) * t
            if rings and int(t * rings * 2) % 2 == 1 and t < 0.86:
                l -= ring_depth
            self.put(c, mat, l, layer)
        return best

    def plate(self, a, b, tip, th, mat, lvl=(2.0, 5.0), layer='out'):
        """Flat triangular fin: base a-b, point at tip, th px thick."""
        ab = [b[e] - a[e] for e in range(3)]
        at = [tip[e] - a[e] for e in range(3)]
        nrm = (ab[1] * at[2] - ab[2] * at[1], ab[2] * at[0] - ab[0] * at[2], ab[0] * at[1] - ab[1] * at[0])
        ln = math.sqrt(sum(v * v for v in nrm)) or 1.0
        nrm = tuple(v / ln for v in nrm)
        d00, d01, d11 = sum(x * x for x in ab), sum(x * y for x, y in zip(ab, at)), sum(x * x for x in at)
        den = d00 * d11 - d01 * d01 or 1.0
        lo = [int(math.floor(min(a[e], b[e], tip[e]) / V)) - 2 for e in range(3)]
        hi = [int(math.floor(max(a[e], b[e], tip[e]) / V)) + 2 for e in range(3)]
        for i in range(lo[0], hi[0] + 1):
            for j in range(lo[1], hi[1] + 1):
                for k in range(lo[2], hi[2] + 1):
                    q = self.centre((i, j, k))
                    w = [q[e] - a[e] for e in range(3)]
                    if abs(sum(w[e] * nrm[e] for e in range(3))) > th / 2:
                        continue
                    d20, d21 = sum(x * y for x, y in zip(w, ab)), sum(x * y for x, y in zip(w, at))
                    vv = (d11 * d20 - d01 * d21) / den
                    ww = (d00 * d21 - d01 * d20) / den
                    if vv >= -0.06 and ww >= -0.06 and vv + ww <= 1.06:
                        self.put((i, j, k), mat, lvl[0] + (lvl[1] - lvl[0]) * max(0.0, min(1.0, ww)), layer)

    def blob(self, p, r, mat, lvl=3.0, layer='out'):
        r = r if isinstance(r, (tuple, list)) else (r, r, r)
        c0 = self.cell(p)
        R = [int(math.ceil(x / V)) + 1 for x in r]
        for a in range(-R[0], R[0] + 1):
            for b in range(-R[1], R[1] + 1):
                for cc in range(-R[2], R[2] + 1):
                    c = (c0[0] + a, c0[1] + b, c0[2] + cc)
                    q = self.centre(c)
                    if sum(((q[e] - p[e]) / r[e]) ** 2 for e in range(3)) <= 1.0:
                        self.put(c, mat, lvl + 1.2 * (q[1] - p[1]) / r[1], layer)

    def box(self, x0, y0, z0, x1, y1, z1, mat, lvl=3.0, layer='out'):
        for i in range(int(round(x0 / V)), int(round(x1 / V))):
            for j in range(int(round(y0 / V)), int(round(y1 / V))):
                for k in range(int(round(z0 / V)), int(round(z1 / V))):
                    self.put((i, j, k), mat, lvl, layer)

    # ------------------------------------------------------------------ glow
    def glow_where(self, pred):
        """Glowing film over every exposed face of the sculpted voxels where pred(point, dir, material) gives 1-3."""
        occ = self.cells
        for c in list(occ):
            for d in NB6:
                q = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if q in occ or self.inside(q):
                    continue
                lv = pred(self.centre(c), d, occ[c][0])
                if lv:
                    self.decals.append((c, d, 3 if lv is True else lv))

    def glow_rims(self, pred):
        """Heat between shingled scales (the strip tucked under the scale above) where pred(point) gives a level 0-3."""
        for c, d, p in self.rims:
            lv = pred(p)
            q = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if lv and c in self.cells and q not in self.cells:
                self.decals.append((c, d, lv))

    def glow_skin(self, face, x0, y0, x1, y1, level=3):
        """Glowing film straight on the bone's own face (e.g. the eyes): rectangle in that face's two axes, px."""
        d = DIR[face]
        ax = [a for a in range(3) if d[a] == 0]
        fa = [a for a in range(3) if d[a] != 0][0]
        for u in range(int(round(x0 / V)), int(round(x1 / V))):
            for v in range(int(round(y0 / V)), int(round(y1 / V))):
                c = [0, 0, 0]
                c[ax[0]], c[ax[1]] = u, v
                c[fa] = self.n[fa] - 1 if d[fa] > 0 else -self.n[fa]
                self.decals.append((tuple(c), d, level))

    # ------------------------------------------------------------------ meshing
    def normal(self, c):
        n = [0.0, 0.0, 0.0]
        for d in NB26:
            q = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            if q in self.cells or self.inside(q):
                for a in range(3):
                    n[a] -= d[a]
        l = math.sqrt(sum(v * v for v in n))
        return tuple(v / l for v in n) if l > 1e-6 else (0.0, 0.0, 0.0)

    def faces(self, layer, ramps):
        out = []
        for c, (mat, lvl, lay) in self.cells.items():
            if lay != layer:
                continue
            n = self.normal(c)
            sh = 1.5 * sum(n[a] * LIGHT[a] for a in range(3)) + (rnd('d', self.name, c) - 0.5) * (0.3 if lay == 'hug' else 0.6)
            ramp = ramps[mat]
            for d in NB6:
                q = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if self.inside(q):
                    continue
                if q in self.cells and (self.cells[q][2] == lay or lay == 'hug'):
                    continue
                fl = lvl + sh + (0.5 if d == (0, 1, 0) else -0.9 if d == (0, -1, 0) else 0.0)
                out.append((c, d, ramp[max(0, min(len(ramp) - 1, int(round(fl))))]))
        return out

    def glow_faces(self, ramp):
        return [(c, d, ramp[max(0, min(len(ramp) - 1, int(lv)))]) for c, d, lv in self.decals]

    def mirrored(self, name):
        m = Part(name, self.half)
        m.cells = {(-c[0] - 1, c[1], c[2]): list(v) for c, v in self.cells.items()}
        m.decals = [((-c[0] - 1, c[1], c[2]), (-d[0], d[1], d[2]), lv) for c, d, lv in self.decals]
        m.rims = [((-c[0] - 1, c[1], c[2]), (-d[0], d[1], d[2]), (-p[0], p[1], p[2])) for c, d, p in self.rims]
        return m
