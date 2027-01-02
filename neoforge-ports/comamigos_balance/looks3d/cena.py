"""Paints sculptures standing together in a scene: perspective, moon with shadows, the light of a flame, mist, stars.
usage: python cena.py <game jar> <out dir> [longe|perto|estrada]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro  # noqa: E402
import covil_vol  # noqa: E402
import torre  # noqa: E402

ID = None
FAINT = 0.004                                                                     # below this a lamp is not worth following

MOON = np.array((-0.55, 0.52, 0.42)) / np.linalg.norm((-0.55, 0.52, 0.42))


class Thing:
    """A sculpture at a place of the scene, in blocks, turned by yaw."""
    def __init__(self, v, tex, at=(0, 0, 0), yaw=0.0, shine=(1.9, 0.72, 0.17)):
        self.shine = np.array(shine)
        self.cell, self.at, self.tex = v.px / 16, np.array(at, float), tex
        self.lo = np.array((-v.wide / 2, 0, -v.wide / 2))
        self.m, self.sh, self.glow = v.m, v.shade().astype(np.float32), np.isin(np.arange(64), list(covil_vol.GLOW))
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.R = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))                     # from its own space to the scene

    def march(self, O, D, far=1e9, any_=False):
        """First voxel hit by each ray: distance (inf = none), index, axis of the face."""
        o, d = (O - self.at) @ self.R, D @ self.R
        d = np.where(np.abs(d) < 1e-9, 1e-9, d)
        n, size = np.array(self.m.shape), np.array(self.m.shape) * self.cell
        t0, t1 = (self.lo - o) / d, (self.lo + size - o) / d
        ent, ex = np.minimum(t0, t1), np.maximum(t0, t1)
        a, b = np.maximum(ent.max(1), 1e-4), np.minimum(ex.min(1), far)
        T, IX, AX = np.full(len(o), np.inf), np.zeros((len(o), 3), np.int32), np.zeros(len(o), np.int8)
        k = np.nonzero(a < b)[0]
        ax, a, b, d = ent[k].argmax(1), a[k], b[k], d[k]
        p = (o[k] + d * (a[:, None] + 1e-5) - self.lo) / self.cell
        i = np.clip(np.floor(p).astype(np.int32), 0, n - 1)
        st = np.sign(d).astype(np.int32)
        dt = np.abs(self.cell / d)
        nx = a[:, None] + np.where(d > 0, i + 1 - p, p - i) * dt
        t = a.copy()
        while len(k):
            hit = self.m[i[:, 0], i[:, 1], i[:, 2]] > 0
            if hit.any():
                q = k[hit]
                T[q], IX[q], AX[q] = t[hit], i[hit], ax[hit]
            ax2 = nx.argmin(1)
            r = np.arange(len(k))
            t2 = nx[r, ax2]
            i[r, ax2] += st[r, ax2]
            nx[r, ax2] += dt[r, ax2]
            go = ~hit & (t2 < b) & (i[r, ax2] >= 0) & (i[r, ax2] < n[ax2])
            k, i, nx, dt, st, b, ax, t = k[go], i[go], nx[go], dt[go], st[go], b[go], ax2[go], t2[go]
        return T, IX, AX


def sky(D, seed=5):
    up = np.clip(D[:, 1], 0, 1)[:, None]
    low, high = np.array((0.050, 0.064, 0.105)), np.array((0.006, 0.009, 0.022))
    c = high + (low - high) * np.exp(-up * 3.6)
    a, e = np.arctan2(D[:, 0], D[:, 2]), np.arcsin(np.clip(D[:, 1], -1, 1))
    g = np.random.default_rng(seed).random((1024, 512))
    ia, ie = (a / (2 * math.pi) * 2300).astype(int) % 1024, ((e + 1.6) * 366).astype(int) % 512
    st = np.clip((g[ia, ie] - 0.9975) / 0.0025, 0, 1) * np.clip(up[:, 0] * 5, 0, 1)
    c = c + st[:, None] * np.array((0.40, 0.45, 0.60))
    for k, (h, col) in enumerate(((0.115, (0.036, 0.047, 0.080)), (0.065, (0.022, 0.030, 0.053)))):      # two rows of hills, in steps
        q = np.round(a * 46) / 46
        hh = h * (0.62 + 0.25 * np.sin(q * 3.1 + k * 2) + 0.18 * np.sin(q * 7.7 + k) + 0.08 * np.sin(q * 19 + 3 * k))
        c[D[:, 1] < np.round(hh * 110) / 110] = col
    return c


def blur(a, r):
    for ax in (0, 1):
        for _ in range(2):
            c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in range(3)], mode='edge'), axis=ax)
            a = (np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


def trace(things, O, D, lamps, mist, moon, fogc):
    """Colour of each ray, mist included, and how far it went."""
    T = np.full(len(D), np.inf)
    base, shade, N, emit = np.zeros((len(D), 3)), np.zeros(len(D)), np.zeros((len(D), 3)), np.zeros(len(D), bool)
    shine = np.zeros((len(D), 3))
    for th in things:
        t, ix, ax = th.march(O, D)
        w = np.nonzero(t < T)[0]
        T[w] = t[w]
        i, a = ix[w], ax[w]
        m = th.m[i[:, 0], i[:, 1], i[:, 2]]
        q = ((O[w] + D[w] * t[w][:, None] - th.at) @ th.R - th.lo) * 16
        tu, tv = np.where(a == 0, q[:, 2], q[:, 0]), np.where(a == 1, q[:, 2], -q[:, 1])
        base[w] = (th.tex[m, np.floor(tv).astype(int) % 16, np.floor(tu).astype(int) % 16] / 255) ** 2.2
        shade[w], emit[w], shine[w] = th.sh[i[:, 0], i[:, 1], i[:, 2]], th.glow[m], th.shine[m] if th.shine.ndim == 2 else th.shine
        nn = np.zeros((len(w), 3))
        nn[np.arange(len(w)), a] = -np.sign((D[w] @ th.R)[np.arange(len(w)), a])
        N[w] = nn @ th.R.T
    g = np.nonzero((D[:, 1] < -1e-4))[0]                                         # the plain beyond the sculpture
    t = (1.0 - O[g, 1]) / D[g, 1]
    w = g[(t > 0) & (t < T[g]) & (t < 900)]
    T[w] = (1.0 - O[w, 1]) / D[w, 1]
    q = O[w] + D[w] * T[w][:, None]
    a = np.sin(np.floor(q[:, 0]) * 0.31) * np.cos(np.floor(q[:, 2]) * 0.27) + 0.6 * np.sin(np.floor(q[:, 0]) * 0.11 + np.floor(q[:, 2]) * 0.17)
    m = np.where(a > 0.62, ID['dirt'], np.where(a < -0.72, ID['podzol'], ID['grass']))
    base[w] = (things[0].tex[m, np.floor(q[:, 2] * 16).astype(int) % 16, np.floor(q[:, 0] * 16).astype(int) % 16] / 255) ** 2.2
    shade[w], N[w], emit[w] = 0.72, (0, 1, 0), False
    on = np.nonzero(np.isfinite(T) & ~emit)[0]
    P = O[on] + D[on] * T[on][:, None] + N[on] * 0.01
    L = np.array((0.040, 0.051, 0.088)) * (0.55 + 0.45 * N[on][:, 1:2].clip(-0.6, 1))
    nd = (N[on] @ MOON).clip(0)
    lit = np.nonzero(nd > 0)[0]
    free = np.ones(len(lit), bool)
    for th in things:
        free &= ~np.isfinite(th.march(P[lit], np.broadcast_to(MOON, (len(lit), 3)))[0])
    L = np.repeat(L, 1, 0)
    L[lit] += (nd[lit] * free)[:, None] * np.array((0.52, 0.64, 0.95)) * moon
    for at, color, power, hide in lamps:
        to = np.array(at) - P
        d = np.linalg.norm(to, axis=1)
        to /= d[:, None]
        nd = (to * N[on]).sum(1)
        q = np.nonzero((nd > 0) & (power / (d * d + 2) > FAINT))[0]
        ok = np.ones(len(q), bool)
        for th in things:
            ok &= ~(th.march(P[q], to[q], 1e9)[0] < d[q] - hide)
        L[q] += (nd[q] * ok * power / (d[q] ** 2 + 2))[:, None] * np.array(color)
    s = (shade[on] / 0.78) ** 1.6
    C = sky(D)
    C[on] = base[on] * L * s[:, None] * 2.1
    em = np.nonzero(emit & np.isfinite(T))[0]
    hot = base[em].mean(1, keepdims=True)
    C[em] = shine[em] * (0.45 + 1.7 * hot)
    hz = 1 - np.exp(-np.where(np.isfinite(T), T, 400) / mist)
    hi = np.exp(-np.clip((O[:, 1] + D[:, 1] * np.minimum(T, 200)) / 26, 0, 9))
    w = np.where(emit, 0.15, 1) * hz * (0.25 + 0.75 * hi)
    for at, color, power, _ in lamps:                                             # the mist glows round the flame
        v = np.array(at) - O
        al = np.clip((D * v).sum(1), 0, np.minimum(T, 400))
        C += (power / 3300 / (np.linalg.norm(O + D * al[:, None] - np.array(at), axis=1) ** 1.35 + 1.2))[:, None] * np.array(color)
    return C * (1 - w)[:, None] + np.array(fogc) * w[:, None], T


def paint(things, eye, look, fov, W, H, lamps, mist=90.0, moon=0.60, fogc=(0.040, 0.052, 0.086), water=None, bright=1.5):
    eye, look = np.array(eye, float), np.array(look, float)
    f = look - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    y, x = np.mgrid[0:H, 0:W]
    k = math.tan(math.radians(fov / 2)) / (H / 2)
    D = f + ((x.ravel() + 0.5 - W / 2) * k)[:, None] * r + ((H / 2 - y.ravel() - 0.5) * k)[:, None] * u
    D /= np.linalg.norm(D, axis=1)[:, None]
    O = np.array(np.broadcast_to(eye, D.shape))
    C, T = trace(things, O, D, lamps, mist, moon, fogc)
    if water is not None:                                                        # still water: what stands over it, upside down, broken by small waves
        g = np.nonzero(D[:, 1] < -1e-4)[0]
        t = (water - eye[1]) / D[g, 1]
        g, t = g[t < T[g]], t[t < T[g]]
        P = eye + D[g] * t[:, None]
        a, b = (np.floor(P[:, i] * 8) / 8 for i in (0, 2))
        fade = 1 / (1 + t / 22)
        n = np.stack([0.030 * fade * (np.sin(a * 2.1 + b * 3.7) + np.sin(a * 5.3 - b * 2.9 + 1)), np.ones(len(g)), 0.050 * fade * (np.sin(b * 4.6 + a * 0.7) + np.sin(b * 9.1 - a * 1.9 + 2))], 1)
        n /= np.linalg.norm(n, axis=1)[:, None]
        R = D[g] - 2 * (D[g] * n).sum(1)[:, None] * n
        R[:, 1] = np.maximum(R[:, 1], 0.015)
        R /= np.linalg.norm(R, axis=1)[:, None]
        c, _ = trace(things, P + (0, 0.01, 0), R, lamps, mist, moon, fogc)
        F = (0.20 + 0.80 * (1 - np.clip(-(D[g] * n).sum(1), 0, 1)) ** 4)[:, None]
        deep = np.clip((T[g] - t) * np.abs(D[g, 1]) / 1.3, 0, 1)[:, None]           # the bed shows through where it is shallow
        bed = C[g] * np.array((0.45, 0.62, 0.55)) * (1 - deep) + np.array((0.006, 0.014, 0.015)) * deep
        w = (1 - np.exp(-t / mist))[:, None] * 0.9
        C[g] = (c * F + bed * (1 - F)) * (1 - w) + np.array(fogc) * w
    C = C.reshape(H, W, 3)
    br = np.clip(C - 0.55, 0, 3)
    C = C + 0.50 * blur(br, max(2, W // 300)) + 0.42 * blur(br, W // 50)
    C = C * bright
    C = C * (1 + C / 6) / (1 + C)
    from PIL import Image
    return Image.fromarray((np.clip(C * 1.12, 0, 1) ** (1 / 2.2) * 255).astype('uint8'))


if __name__ == '__main__':
    jar, out, what = sys.argv[1], sys.argv[2], sys.argv[3]
    big = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    torre.use()
    ID = dict(covil_vol.ID)
    tw = Thing(torre.tower(), torre.textures(jar))
    fire = ((0, torre.H0 + 47, 0), (1.0, 0.47, 0.15), 900.0, 5.0)
    gy = lambda x, z: round(float(torre.land(np.array(math.floor(x) + 0.5), np.array(math.floor(z) + 0.5))) * 2) / 2
    cavaleiro.use()
    kx, kz = float(torre.road(np.array(31.0))), 31.0
    W, H = int(1280 * big), int(900 * big)
    view = {
        'longe': dict(k=(kx, kz, 35), eye=(-22, 5.0, 73), look=(3, 22.5, 0), fov=50, lamps=[fire], mist=170.0),
        'estrada': dict(k=(kx + 0.6, kz, -14), eye=(3.6, 2.6, 46), look=(2.0, 20.5, 8), fov=70, lamps=[fire], mist=120.0),
        'perto': dict(k=(kx, kz, -12), eye=(kx + 4.4, 2.1, kz + 6.2), look=(kx - 0.5, gy(kx, kz) + 3.0, kz), fov=54, lamps=[fire, ((kx + 7, gy(kx, kz) + 4, kz + 9), (1.0, 0.72, 0.46), 32.0, 0.3)], mist=120.0),
    }[what]
    x, z, yaw = view.pop('k')
    kn = Thing(cavaleiro.knight(), cavaleiro.textures(), (x, gy(x, z), z), yaw)
    im = paint([tw, kn], W=W, H=H, **view)
    im.save(os.path.join(out, what + '.png'))
    print(what, 'seconds', round(time.time() - t0, 1))
