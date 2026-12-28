"""Voxel volumes for things that stand in the world (the Dracônico's lair). Same idea as voxlib.Part, but a whole numpy grid, and every
material has a 16x16 pixel art texture of its own: the grid gives the shape, the texture the grain, the vertex shade the light.
Space: px (16 = one block), origin at the middle of the footprint on the ground, y up, front = +z."""
import math
import os

import numpy as np

MATS = ['', 'stone', 'scale', 'bone', 'gold', 'coin', 'skin', 'crust', 'lava', 'red', 'gemr', 'gemg', 'gemb', 'brick']
ID = {m: i for i, m in enumerate(MATS)}
GLOW = {ID['lava']}
DIRS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def spline(pts, step):
    P = [np.array(p, float) for p in (pts[0], *pts, pts[-1])]
    out = []
    for s in range(len(pts) - 1):
        p0, p1, p2, p3 = P[s:s + 4]
        n = max(2, int(np.linalg.norm(p2 - p1) / step))
        for q in range(n):
            t = q / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    out = np.array(out)
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    return out, ln / (ln[-1] or 1)


class Noise:
    def __init__(self, seed):
        self.g = np.random.default_rng(seed).random((32, 32, 32))

    def __call__(self, x, y, z, size):
        q = [np.asarray(a, float) / size for a in (x, y, z)]
        i = [np.floor(a).astype(int) for a in q]
        f = [a - b for a, b in zip(q, i)]
        f = [a * a * (3 - 2 * a) for a in f]
        v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (f[0] if dx else 1 - f[0]) * (f[1] if dy else 1 - f[1]) * (f[2] if dz else 1 - f[2])
                    v = v + w * self.g[(i[0] + dx) % 32, (i[1] + dy) % 32, (i[2] + dz) % 32]
        return v


class Vol:
    def __init__(self, wide, high, px, scale=1.0, seed=5):
        """wide, high in blocks; px = pixels of one voxel; scale = pixels of the world for each unit of the drawing."""
        self.px, self.wide, self.high, self.scale = px, wide, high, scale
        self.s = s = px / scale                                                # one voxel in units of the drawing
        self.n = (wide * 16 // px, high * 16 // px, wide * 16 // px)
        self.o = np.array((-wide * 8.0, 0.0, -wide * 8.0)) / scale
        self.m = np.zeros(self.n, np.int8)
        self.l = np.zeros(self.n, np.float32)                                  # light of the painter: -3 dark .. +3 bright
        self.noise = Noise(seed)
        self.rng = np.random.default_rng(seed)

    def _box(self, lo, hi):
        a = np.maximum(0, np.floor((np.array(lo) - self.o) / self.s).astype(int))
        b = np.minimum(self.n, np.ceil((np.array(hi) - self.o) / self.s).astype(int) + 1)
        if (b <= a).any():
            return None
        sl = tuple(slice(i, j) for i, j in zip(a, b))
        g = np.meshgrid(*[(np.arange(i, j) + 0.5) * self.s + o for i, j, o in zip(a, b, self.o)], indexing='ij')
        return sl, g

    def put(self, sl, mask, mat, lvl=0.0, over=True):
        if not over:
            mask = mask & (self.m[sl] == 0)
        if callable(mat):
            raise TypeError
        self.m[sl][mask] = ID[mat] if isinstance(mat, str) else np.broadcast_to(mat, mask.shape)[mask]
        self.l[sl][mask] = np.broadcast_to(lvl, mask.shape)[mask]

    def where(self, lo, hi, f, mat, lvl=0.0, over=True):
        """Fill where f(x, y, z) is true; mat and lvl may be functions of the same."""
        b = self._box(lo, hi)
        if b is None:
            return
        sl, g = b
        mk = f(*g)
        self.put(sl, mk, mat(*g) if callable(mat) else mat, lvl(*g) if callable(lvl) else lvl, over)

    def cut(self, lo, hi, f):
        b = self._box(lo, hi)
        if b:
            self.m[b[0]][f(*b[1])] = 0

    def ball(self, p, r, mat, lvl=0.0, rough=0.0, over=True):
        r = np.array(r if isinstance(r, (tuple, list)) else (r, r, r), float)
        p = np.array(p, float)
        self.where(p - r - 1, p + r + 1, lambda x, y, z: ((x - p[0]) / r[0]) ** 2 + ((y - p[1]) / r[1]) ** 2 + ((z - p[2]) / r[2]) ** 2
                   <= 1 + (rough * (self.noise(x, y, z, 5) - 0.5) * 2 if rough else 0), mat, lvl, over)

    def tube(self, pts, r0, r1, mat, lvl=(0.0, 0.0), rings=0, depth=1.4, flat=(1, 1, 1), rpow=1.0, over=True, mid=None, facets=0):
        """Horn, rib, neck, tail: tapering along a spline. rings = growth rings of a horn. mid = radius halfway (a belly)."""
        C, T = spline(pts, self.s * 0.75)
        R = r1 + (r0 - r1) * (1 - T) ** rpow
        if mid is not None:
            R = R + (mid - (r0 + r1) / 2) * np.sin(np.pi * T)
        F = np.array(flat, float)
        pad = R.max() * F.max() + self.s
        b = self._box(C.min(0) - pad, C.max(0) + pad)
        if b is None:
            return
        sl, g = b
        lo = np.array([q.flat[0] for q in g])
        best, who = np.full(g[0].shape, 9.0), np.zeros(g[0].shape)
        for c, t, r in zip(C, T, R):
            k0 = np.maximum(0, np.floor((c - r * F - self.s - lo) / self.s).astype(int))
            k1 = np.minimum(best.shape, np.ceil((c + r * F + self.s - lo) / self.s).astype(int) + 1)
            if (k1 <= k0).any():
                continue
            q = tuple(slice(i, j) for i, j in zip(k0, k1))
            d = np.sqrt(sum(((g[a][q] - c[a]) / F[a]) ** 2 for a in range(3))) / max(r, 0.8 * self.s)
            w = d < best[q]
            best[q][w] = d[w]
            who[q][w] = t
        L = lvl[0] + (lvl[1] - lvl[0]) * who
        if rings:
            L = L - depth * ((who * rings) % 1.0 > 0.55) * (who < 0.9)
        self.put(sl, best <= 1, mat(who, *g) if callable(mat) else mat, L, over)

    def fin(self, a, b, tip, th, mat, lvl=(0.0, 0.0), curve=0.0, over=True):
        """Flat triangular plate: base a-b, point at tip."""
        a, b, tip = (np.array(p, float) for p in (a, b, tip))
        e1, e2 = b - a, tip - a
        n = np.cross(e1, e2)
        n /= np.linalg.norm(n) or 1
        d00, d01, d11 = e1 @ e1, e1 @ e2, e2 @ e2
        den = d00 * d11 - d01 ** 2 or 1
        lo, hi = np.minimum(np.minimum(a, b), tip) - th - 1, np.maximum(np.maximum(a, b), tip) + th + 1
        bx = self._box(lo, hi)
        if bx is None:
            return
        sl, g = bx
        w = [g[i] - a[i] for i in range(3)]
        h = sum(w[i] * n[i] for i in range(3))
        d20, d21 = sum(w[i] * e1[i] for i in range(3)), sum(w[i] * e2[i] for i in range(3))
        v, u = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        self.put(sl, (abs(h - curve * u * u) <= th / 2 * (1.15 - 0.6 * u)) & (v >= -0.03) & (u >= -0.03) & (u + v <= 1.03), mat, lvl[0] + (lvl[1] - lvl[0]) * np.clip(u, 0, 1), over)

    def sheet(self, A, B, th, mat, lvl=0.0, billow=0.0, scallop=0.0, n=60, creases=0, glow=None, over=False):
        """Skin of a wing between two curves A(t), B(t) (functions 0..1 -> point); billow pushes the middle out along the normal."""
        A, B = (spline(p, 0.5) for p in (A, B))
        at = lambda c, t: np.stack([np.interp(t, c[1], c[0][:, i]) for i in range(3)], -1)
        size = max(np.linalg.norm(np.diff(A[0], axis=0), axis=1).sum(), np.linalg.norm(np.diff(B[0], axis=0), axis=1).sum(), np.linalg.norm(A[0] - at(B, A[1]), axis=1).max())
        k = int(size / self.s * 1.7) + 2
        t, u = np.meshgrid(np.linspace(0, 1, k), np.linspace(0, 1, k), indexing='ij')
        a, b = at(A, t.ravel()).reshape(k, k, 3), at(B, t.ravel()).reshape(k, k, 3)
        p = a + (b - a) * u[..., None]
        nn = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
        nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9
        p = p + nn * (billow * np.sin(np.pi * u) * np.sin(np.pi * np.clip(t * 1.1, 0, 1)))[..., None]
        keep = t <= 1 - scallop * 4 * u * (1 - u)
        lev = lvl - 1.0 * np.sin(np.pi * u) + 1.1 * t
        if creases:
            lev = lev - 1.0 * (np.abs(np.sin(np.pi * u * creases)) < 0.2)
        for h in np.arange(-th / 2, th / 2 + 0.01, self.s * 0.6):
            c = np.floor((p + nn * h - self.o) / self.s).astype(int)
            ok = keep & (c >= 0).all(-1) & (c < np.array(self.n)).all(-1)
            c, l, tt, uu = c[ok], lev[ok], t[ok], u[ok]
            i = tuple(c.T)
            if not over:
                fr = self.m[i] == 0
                i, l, tt, uu = tuple(q[fr] for q in i), l[fr], tt[fr], uu[fr]
            self.m[i] = ID[mat]
            self.l[i] = l
            if glow is not None:
                w = glow(tt, uu)
                self.m[tuple(q[w] for q in i)] = ID['lava']

    def repaint(self, f):
        """f(mat ids, x, y, z) -> (ids, shade) over the whole grid."""
        g = np.meshgrid(*[(np.arange(k) + 0.5) * self.s + o for k, o in zip(self.n, self.o)], indexing='ij')
        self.m, d = f(self.m, *g)
        self.l = self.l + d

    # ------------------------------------------------------------------ out
    def shade(self):
        """Light baked by the painter: soft sun from the front left, darkness in the hollows; -> 0..1 for each voxel."""
        occ = np.pad((self.m > 0).astype(np.float32), 3)

        def blur(a, r):
            for ax in range(3):
                c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in range(3)]), axis=ax)
                hi = np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax)
                lo = np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)
                a = (hi - lo) / (2 * r + 1)
            return a
        b1, b3 = blur(occ, 1), blur(occ, 3)
        gr = np.gradient(b1)
        ln = np.sqrt(sum(q * q for q in gr)) + 1e-6
        sun = -(gr[0] * -0.42 + gr[1] * 0.72 + gr[2] * 0.52) / ln
        c = (slice(3, -3),) * 3
        return np.clip(0.70 + 0.22 * sun[c] - 0.62 * (b3[c] - 0.45) + 0.075 * self.l, 0.22, 1.0)

    def faces(self):
        """Merged quads split by block: {(bx, by, bz): [(x0, y0, z0, x1, y1, z1 in px inside the block, dir, mat, shade 0-15)]}"""
        k, s = 16 // self.px, self.px
        sh = np.clip(np.round(self.shade() * 7.5) * 2, 0, 15).astype(int)           # eight tones: fewer, larger quads
        sh[np.isin(self.m, list(GLOW))] = 15
        code = self.m.astype(int) * 16 + sh
        pad = np.pad(self.m, 1)
        air = np.zeros(pad.shape, bool)                                        # what can be seen from outside: hollows shut in the rock are left out
        air[0] = air[-1] = air[:, :, 0] = air[:, :, -1] = air[:, -1] = True
        free, n = pad == 0, 0
        while n != (n := int(air.sum())):
            for _ in range(6):
                for ax in range(3):
                    for d in (1, -1):
                        q = np.roll(air, d, ax)
                        air |= q & free
        out, total = {}, 0
        for d, (dx, dy, dz) in enumerate(DIRS):
            nb = pad[1 + dx:pad.shape[0] - 1 + dx, 1 + dy:pad.shape[1] - 1 + dy, 1 + dz:pad.shape[2] - 1 + dz]
            see = air[1 + dx:pad.shape[0] - 1 + dx, 1 + dy:pad.shape[1] - 1 + dy, 1 + dz:pad.shape[2] - 1 + dz]
            vis = np.where((self.m > 0) & (nb == 0) & see, code, 0)
            if d == 3:
                vis[:, 0, :] = 0                                               # what touches the ground is never seen
            ax = d // 2
            for bx in range(self.wide):
                for by in range(self.high):
                    for bz in range(self.wide):
                        cell = vis[bx * k:bx * k + k, by * k:by * k + k, bz * k:bz * k + k]
                        if not cell.any():
                            continue
                        lst = out.setdefault((bx, by, bz), [])
                        for p in range(k):
                            pl = np.take(cell, p, axis=ax).copy()
                            for i in range(k):
                                j = 0
                                while j < k:
                                    c = pl[i, j]
                                    if not c:
                                        j += 1
                                        continue
                                    w = 1
                                    while j + w < k and pl[i, j + w] == c:
                                        w += 1
                                    h = 1
                                    while i + h < k and (pl[i + h, j:j + w] == c).all():
                                        h += 1
                                    pl[i:i + h, j:j + w] = 0
                                    a, b = [i, j], [i + h, j + w]
                                    a.insert(ax, p + (1 if d % 2 == 0 else 0))
                                    b.insert(ax, p + (1 if d % 2 == 0 else 0))
                                    lst.append((*(q * s for q in a), *(q * s for q in b), d, c // 16, c % 16))
                                    total += 1
                                    j += w
        self.count = total
        return out


def export(vol, path):
    """What the game reads (LairForm.java): size, then for each block its 4x4x4 collision mask and its light, then the quads of each block."""
    import gzip
    import struct
    k = 16 // vol.px
    out = [struct.pack('>bb', vol.wide, vol.high)]
    quads = vol.faces()
    lava = np.isin(vol.m, list(GLOW))
    full = vol.m > 0
    solid = 0
    for bx in range(vol.wide):
        for by in range(vol.high):
            for bz in range(vol.wide):
                sl = (slice(bx * k, bx * k + k), slice(by * k, by * k + k), slice(bz * k, bz * k + k))
                c = full[sl]
                mask = 0
                if c.any():
                    q = c.reshape(4, k // 4, 4, k // 4, 4, k // 4).mean((1, 3, 5))
                    on = q >= 0.4
                    if not on.any():
                        on = q >= q.max()
                    for x, y, z in np.argwhere(on):
                        mask |= 1 << int(x * 16 + y * 4 + z)
                    solid += 1
                hot = sum((q[3] - q[0] or 1) * (q[4] - q[1] or 1) * (q[5] - q[2] or 1) for q in quads.get((bx, by, bz), ()) if q[7] in GLOW)
                out.append(struct.pack('>Qb', mask, 0 if hot < 10 else min(15, 9 + hot // 24)))
    out.append(struct.pack('>i', len(quads)))
    for (bx, by, bz), lst in quads.items():
        out.append(struct.pack('>hi', (bx * vol.high + by) * vol.wide + bz, len(lst)))
        for q in lst:
            out.append(struct.pack('8B', *(int(v) for v in q[:6]), q[6], int(q[7]) << 4 | int(q[8])))
    data = b''.join(out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(gzip.compress(data, 9, mtime=0))
    print(os.path.basename(path), 'blocks', solid, 'quads', vol.count, 'KB', os.path.getsize(path) // 1024)


def preview(vol, tex, yaw=28, pitch=16, W=760, H=820, zoom=None, look=None, bg=(30, 32, 40)):
    """Quick picture: every visible voxel face as textured points, nearest wins."""
    from PIL import Image
    s = vol.px
    sh = vol.shade()
    pad = np.pad(vol.m, 1)
    ya, pi = math.radians(yaw), math.radians(pitch)
    ext = vol.wide * 16
    top = np.nonzero(vol.m.any((0, 2)))[0].max() * s
    zoom = zoom or min(W / (ext * 1.3), H / (top * 1.12 + ext * 0.45))
    look = look or (0, top * 0.5, 0)
    k = max(2, int(math.ceil(s * zoom * 1.25)))
    sub = (np.arange(k) + 0.5) / k
    zb, im = np.full(W * H, -1e9), np.tile(np.array(bg, float), (W * H, 1))
    im *= np.repeat(np.linspace(1.25, 0.7, H), W)[:, None]
    for d, D in enumerate(DIRS):
        n = np.array([D[0] * math.cos(ya) - D[2] * math.sin(ya), D[1], D[0] * math.sin(ya) + D[2] * math.cos(ya)])
        if n[1] * math.sin(pi) + n[2] * math.cos(pi) <= 0:
            continue
        nb = pad[1 + D[0]:pad.shape[0] - 1 + D[0], 1 + D[1]:pad.shape[1] - 1 + D[1], 1 + D[2]:pad.shape[2] - 1 + D[2]]
        c = np.argwhere((vol.m > 0) & (nb == 0))
        if not len(c):
            continue
        mat, lit = vol.m[tuple(c.T)], sh[tuple(c.T)]
        ax = d // 2
        a0, a1 = [a for a in range(3) if a != ax]
        for su in sub:
            for sv in sub:
                p = c.astype(float)
                p[:, a0] += su
                p[:, a1] += sv
                p[:, ax] += 1 if d % 2 == 0 else 0
                p = p * s
                q = p + vol.o * vol.scale
                x, y, z = (q - np.array(look)).T
                X = x * math.cos(ya) - z * math.sin(ya)
                Z = x * math.sin(ya) + z * math.cos(ya)
                Y = y * math.cos(pi) - Z * math.sin(pi)
                dep = Z * math.cos(pi) + y * math.sin(pi)
                i, j = (W / 2 + X * zoom).astype(int), (H / 2 - Y * zoom).astype(int)
                u = (p[:, 2] if ax == 0 else p[:, 0]).astype(int) % 16
                v = (p[:, 2] if ax == 1 else -p[:, 1] - 0.01).astype(int) % 16
                ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
                key, dep = (j * W + i)[ok], dep[ok]
                col = tex[mat[ok], v[ok], u[ok]]
                f = np.where(np.isin(mat[ok], list(GLOW)), 1.0, lit[ok] * (1.0, 0.8, 0.62, 0)[0 if d == 2 else 1 if d in (4, 5) else 2])
                o = np.argsort(dep, kind='stable')
                key, dep, col, f = key[o], dep[o], col[o], f[o]
                w = dep > zb[key]
                key, dep, col, f = key[w], dep[w], col[w], f[w]
                zb[key] = dep
                im[key] = col * f[:, None]
                # the same pixel twice in one pass: the last (nearest) one stays, as it was sorted
    return Image.fromarray(np.clip(im, 0, 255).reshape(H, W, 3).astype('uint8'))
