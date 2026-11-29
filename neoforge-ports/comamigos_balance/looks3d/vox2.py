"""More sculpting on top of drac3d/voxlib.Part: cracked crust, bark, foliage and parts painted with the wearer's skin."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'drac3d'))
from voxlib import Part, V, NB6, DIR, hx, vnoise, rnd, catmull  # noqa: E402,F401


def band(v, lo, hi, s=1.0):
    return max(0.0, min(1.0, min(v - lo, hi - v) / s + 0.5))


def sym(fn):
    fn(1)
    fn(-1)


def mx(pts, s):
    return [(p[0] * s, p[1], p[2]) for p in pts]


class P2(Part):
    def crust(self, mask, mat, faces='fbrlt', size=5.0, crack=0.75, heat=None, thick=None, seed=0, lvl=3.0, fill=None):
        """Irregular plates of hardened hide split by cracks. heat(p) -> 0-3: how hot the crack glows (0 = bare skin)."""
        def seeds(g, a, b):
            out = []
            ga, gb = int(math.floor(a / size)), int(math.floor(b / size))
            for i in range(ga - 1, ga + 2):
                for j in range(gb - 1, gb + 2):
                    out.append(((i + rnd('cs', self.name, seed, g, i, j, 0)) * size,
                                (j + rnd('cs', self.name, seed, g, i, j, 1)) * size, (g, i, j)))
            return out
        for c, f, u, v in self.shell():
            if f not in faces:
                continue
            p = self.centre(c)
            if mask(*p) <= 0.5:
                continue
            g = f if f in 'td' else 's'
            ds = sorted((math.hypot(u + 0.5 - sx, v + 0.5 - sy), key) for sx, sy, key in seeds(g, u + 0.5, v + 0.5))
            (d1, key), d2 = ds[0], ds[1][0]
            d = DIR[f]
            if d2 - d1 < crack:
                h = heat(p) if heat else 0
                if h:
                    self.decals.append(((c[0] - d[0], c[1] - d[1], c[2] - d[2]), d, h))
                elif fill:
                    self.put(c, fill, 0.0, 'hug')                     # a cold crack: a dark seam, not a hole
                continue
            r = rnd('cc', self.name, seed, key)
            mt = mat(p, r) if callable(mat) else mat
            edge = max(0.0, 1.0 - (d2 - d1 - crack) / 1.6)
            th = thick(p, r) if thick else 1
            for t in range(th):
                self.put((c[0] + d[0] * t, c[1] + d[1] * t, c[2] + d[2] * t), mt, lvl + (r - 0.5) * 1.6 - 1.1 * edge + 0.5 * t, 'hug')

    def bark(self, mask, mat, faces='fbrl', seed=0, lvl=3.0, thick=None):
        """Tall, narrow plates of bark with furrows between them."""
        for c, f, u, v in self.shell():
            if f not in faces:
                continue
            p = self.centre(c)
            if mask(*p) <= 0.5:
                continue
            g = f if f in 'td' else 's'
            col = u // 2 if f not in 'td' else u // 2
            off = int(rnd('bk', self.name, seed, g, col) * 7)
            row = (v + off) // 7
            lv = (v + off) % 7
            r = rnd('bp', self.name, seed, g, col, row)
            if lv == 0 and r < 0.8:
                continue                                              # the furrow between two plates
            mt = mat(p, r) if callable(mat) else mat
            s = (0.8 if u % 2 == 0 else -0.6) + (0.5 if lv >= 5 else -0.5 if lv == 1 else 0.0)
            d = DIR[f]
            th = thick(p, r) if thick else 1
            for t in range(th):
                self.put((c[0] + d[0] * t, c[1] + d[1] * t, c[2] + d[2] * t), mt, lvl + s + (r - 0.5) * 1.4 + 0.5 * t, 'hug')

    def foliage(self, p, r, mats, layer='out', seed=0, density=1.0):
        """A ragged clump of leaves: mats = (dark, mid, light) material names."""
        r = r if isinstance(r, (tuple, list)) else (r, r, r)
        c0 = self.cell(p)
        R = [int(math.ceil(x / V)) + 1 for x in r]
        for a in range(-R[0], R[0] + 1):
            for b in range(-R[1], R[1] + 1):
                for cc in range(-R[2], R[2] + 1):
                    c = (c0[0] + a, c0[1] + b, c0[2] + cc)
                    q = self.centre(c)
                    dd = math.sqrt(sum(((q[e] - p[e]) / r[e]) ** 2 for e in range(3)))
                    n = vnoise(q[0] * 1.3, q[1] * 1.3, q[2] * 1.3, 40 + seed)
                    if dd <= 0.62 + 0.55 * n and rnd('fl', self.name, seed, c) < density:
                        k = rnd('fm', self.name, seed, c[0] // 2, c[1] // 2, c[2] // 2)
                        up = (q[1] - p[1]) / r[1]
                        m = mats[0] if k + up * 0.25 < 0.3 else mats[2] if k + up * 0.25 > 0.72 else mats[1]
                        self.put(c, m, 3.0 + 1.6 * up + (rnd('fv', self.name, c) - 0.5) * 1.4, layer)

    def faces_skin(self):
        """Faces of the 'skin' layer: (cell, dir, shade 0..1) - drawn with the wearer's own skin texture."""
        out = []
        for c, (mat, lvl, lay) in self.cells.items():
            if lay != 'skin':
                continue
            n = self.normal(c)
            sh = 0.86 + 0.1 * sum(n[a] * LIGHT_[a] for a in range(3)) + (lvl - 3.0) * 0.06
            for d in NB6:
                q = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if self.inside(q) or (q in self.cells and self.cells[q][2] == 'skin'):
                    continue
                out.append((c, d, max(0.55, min(1.0, sh + (-0.08 if d == (0, -1, 0) else 0.0)))))
        return out

    def mirrored(self, name):
        m = P2(name, self.half)
        m.cells = {(-c[0] - 1, c[1], c[2]): list(v) for c, v in self.cells.items()}
        m.decals = [((-c[0] - 1, c[1], c[2]), (-d[0], d[1], d[2]), lv) for c, d, lv in self.decals]
        m.rims = [((-c[0] - 1, c[1], c[2]), (-d[0], d[1], d[2]), (-p[0], p[1], p[2])) for c, d, p in self.rims]
        return m


from voxlib import LIGHT as LIGHT_  # noqa: E402
