"""Azhur, the Witness of the First Sin. The Eye was the only creature that saw the first company die, and it has watched ever since.
What the company meets is an eye shut between rings of stone. The eye is only the part that shows: behind it there are nerves, arms, little eyes and a
mouth that opens sideways. And inside the pupil there is a sky, and somebody in it.
Every piece lives in a box of its own (Bloco), where it is easiest to carve, not where it stands: azhur_anim.js puts it together.
Big stone and flesh are carved in voxels of 2 px; what looks and what bites, in voxels of 1 px. Space: px (16 = one block), front = +z.
usage: python azhur.py <preview dir> <piece[,piece]> [yaw pitch zoom]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from andor import P, unit  # noqa: E402
from covil import smooth, tones  # noqa: E402
from covil_vol import ID, MATS, Noise, Vol, spline  # noqa: E402

RAMPS = {
    'escl': '#857f6a #9b957d #b1ab92 #c6c0a8 #d9d4bd #eae6d3',                   # the white of it, which has not been white for an age
    'esclf': '#4a4436 #5d5645 #716955 #857c66 #988f78 #aaa18a',
    'veia': '#250807 #360d0a #48140f #5b1c15 #6c251c #7d3025',
    'limbo': '#090a07 #0f110c #161911 #1e2217 #272c1e #313726',
    'irA': '#4a310c #563a0f #634411 #6f4e15 #7b5819 #87621d',
    'irB': '#94691f #a07423 #ac7f28 #b88b2f #c39637 #cea140',
    'irC': '#dcb558 #e3bf66 #eaca76 #f0d588 #f5df9b #f9e8ae',
    'irF': '#1c1205 #221606 #291a07 #301f09 #37240b #3e290d',
    'ceu': '#02030a #03050e #040712 #060916 #080c1b #0a1022',
    'astro': '#9fb4e0 #b9c9ee #d2ddf8 #e8eefd #ffffff #ffffff',
    'carne': '#0c0b09 #14120e #1d1a14 #27231b #322d23 #3f382c',
    'carnec': '#35301f #474029 #5a5235 #6e6442 #827751 #968a61',
    'crua': '#120605 #1a0806 #230b08 #2d0f0b #37140e #421a12',
    'dente': '#6a604c #867b62 #a29578 #bdb090 #d5caaa #ebe2c6',
    'pedra': '#161a1c #1c2224 #232a2d #2b3336 #343d40 #3e484b',
    'pedrac': '#2c3335 #373f40 #434b4b #505857 #5e6663 #6e7570',
    'runa': '#a8842f #c49e3f #dcb957 #eed279 #f9e6a4 #fff6d4',
    'ferro': '#0b0c0e #121417 #1a1d21 #24282d #2f343a #3c4249',
    'ferroc': '#2c1c12 #3d2718 #50341f #644228 #785132 #8c623e',
    'noite': '#030408 #05070e #080b16 #0c1020 #11172b #171e37',
    'noitec': '#141b30 #1c2540 #263152 #324066 #40507b #506290',
    'negro': '#020303 #040605 #070a09 #0b100e #101715 #17201d',
    'memk': '#ffdf9a #ffe6ae #ffedc2 #fff3d6 #fff9ea #ffffff', 'memf': '#ffdf9a #ffe6ae #ffedc2 #fff3d6 #fff9ea #ffffff',
    'mem': '#ffdf9a #ffe6ae #ffedc2 #fff3d6 #fff9ea #ffffff',
}
SET = ['', *RAMPS]
# how each thing takes the light (ultimos_palco.js): 0 dull, 1 metal, 2 iris, 4 the sky through the pupil, 5 wet, 6 inscription, 7 memory; +8 = the night with an edge
TIPO = {'irA': 2, 'irB': 2, 'irC': 2, 'irF': 2, 'ceu': 4, 'astro': 3, 'escl': 5, 'esclf': 5, 'veia': 5, 'limbo': 5, 'carne': 5, 'carnec': 5, 'crua': 5, 'negro': 5, 'ferro': 1, 'ferroc': 1, 'runa': 6, 'noite': 12, 'noitec': 12, 'mem': 7, 'memk': 7, 'memf': 7}
LUZ = ('irA', 'irB', 'irC', 'irF', 'ceu', 'astro', 'runa', 'mem', 'memk', 'memf')


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update(ID[m] for m in LUZ)


def textures():
    t = np.zeros((len(MATS), 16, 16, 3))
    for i, m in enumerate(MATS[1:], 1):
        t[i] = tones(np.clip(0.6 * smooth(i * 11 + 1, 2) + 0.4 * smooth(i * 11 + 2), 0, 0.999), RAMPS[m].split())
    return t


N3 = Noise(71)
E, RO = P(0, 120, 0), 44.0                                                       # the eye: where it is carved and how big
RI = 25.0                                                                       # the window of the iris
GLYPHS = [int(k, 2) for k in ('111101111', '101111010', '010111101', '111010010', '110011110', '101010101', '011110011', '111100111', '100111001', '010101111', '110101011', '011010110')]


class Bloco(Vol):
    """A box of voxels anywhere in the space. tapa = what hides its faces without being drawn; escuro = its shade, when it was part of something bigger."""
    def __init__(self, lo, hi, px=2):
        self.px, self.scale, self.s = px, 1.0, float(px)
        self.o = np.floor(np.array(lo, float) / px) * px
        self.n = tuple(int(q) for q in np.ceil((np.array(hi, float) - self.o) / px))
        self.m, self.l = np.zeros(self.n, np.int8), np.zeros(self.n, np.float32)
        self.noise, self.rng, self.tapa, self.escuro = N3, np.random.default_rng(7), None, None

    def grid(self):
        return np.meshgrid(*[(np.arange(k) + .5) * self.px + o for k, o in zip(self.n, self.o)], indexing='ij')

    def along(self, C, pad):
        """The voxels near a curve: -> where they are in the grid, their centres, and the sample of the curve each is nearest to."""
        best, who = np.full(self.n, 1e9, np.float32), np.zeros(self.n, np.int32)
        ax = [(np.arange(k) + .5) * self.px + o for k, o in zip(self.n, self.o)]
        for i, c in enumerate(C):
            a = [np.searchsorted(ax[k], c[k] - pad) for k in range(3)]
            b = [np.searchsorted(ax[k], c[k] + pad) for k in range(3)]
            sl = tuple(slice(p, q) for p, q in zip(a, b))
            d = (ax[0][sl[0]] - c[0])[:, None, None] ** 2 + (ax[1][sl[1]] - c[1])[None, :, None] ** 2 + (ax[2][sl[2]] - c[2])[None, None, :] ** 2
            w = d < best[sl]
            best[sl][w] = d[w]
            who[sl][w] = i
        at = np.nonzero(best < pad * pad)
        return at, np.stack([ax[k][at[k]] for k in range(3)], 1), who[at]


class Pecas:
    """All the pieces. 'nome_x' follows the bone 'nome'."""
    def __init__(self):
        self.parts = {}

    def new(self, name, lo, hi, px=2):
        self.parts[name] = b = Bloco(lo, hi, px)
        return b


def paint(v, at, on, mat, lvl=0.0):
    i = tuple(q[on] for q in at)
    v.m[i] = ID[mat] if isinstance(mat, str) else mat[on]
    v.l[i] = np.broadcast_to(lvl, on.shape)[on]


def ids(*pairs, size):
    """First condition that holds gives the material."""
    out = np.zeros(size, np.int8)
    for cond, mat in reversed(pairs):
        out[np.broadcast_to(cond, size)] = ID[mat]
    return out


# ------------------------------------------------------------------------------------------------ the eye
def veins(seed=3):
    """Blood that climbs from behind the ball toward the iris, forking: points on the sphere, and how thick."""
    g = np.random.default_rng(seed)
    out = []

    def grow(a, th, w, steps, turn):
        for k in range(steps):
            d = unit(P(math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))
            out.append((*(d * RO), w))
            th -= .021 + .006 * g.random()
            turn = .72 * turn + g.normal(0, .020)
            a += turn / max(.35, math.sin(th))
            w *= .990
            if th < .70:
                return
            if g.random() < .036 and w > .50:
                grow(a, th, w * .68, int((steps - k) * .75), turn + (1 if g.random() < .5 else -1) * (.035 + .03 * g.random()))
    for i in range(13):
        grow(2 * math.pi * (i + g.random() * .8) / 13, 2.0 + .5 * g.random(), 1.0 + .55 * g.random(), 80, 0)
    return np.array(out)


def ball(X, V):
    """Colour and light of the ball at each point X (from its middle)."""
    r = np.linalg.norm(X, axis=1)
    U = X / r[:, None] * RO
    near, wide = np.full(len(X), 1e9), np.zeros(len(X))
    for s in range(0, len(U), 4000):
        d = np.linalg.norm(U[s:s + 4000, None] - V[None, :, :3], axis=2) - V[None, :, 3]
        near[s:s + 4000] = d.min(1)
    th = np.degrees(np.arccos(np.clip(U[:, 2] / RO, -1, 1)))
    n = N3(*U.T, 9.0) * .6 + N3(*U.T, 4.0) * .4
    mat = ids((th < 38.5 + 2.2 * (n - .5), 'limbo'), (near < 0, 'veia'), ((near < .8) & (n > .5), 'esclf'), (th > 112 + 30 * (n - .5), 'crua'), ((n > .74) | (th > 84 + 22 * (n - .5)), 'esclf'), (True, 'escl'), size=len(X))
    return mat, 1.6 * (n - .5) - 1.5 * np.clip((44 - th) / 6, 0, 1) - 1.0 * np.clip((th - 62) / 30, 0, 1)


def seam(y):
    """Where the front of it will tear one day."""
    return 1.8 * np.sin(y * .31) + 1.5 * np.sin(y * .83 + 1.0) + 1.0 * np.sin(y * 1.9)


def eye(v):
    V, ZC = veins(), 20.0
    # behind: a bowl, and in the bowl the sky
    b = v.new('globo', E - 46, E + (46, 46, ZC), 2)
    x, y, z = b.grid()
    X = np.stack([x, y, z], -1) - E
    r = np.linalg.norm(X, axis=-1)
    on = (r < RO) & ((r > 37.5) | (X[..., 2] < -12))
    at = np.nonzero(on)
    m, l = ball(X[on], V)
    b.m[at], b.l[at] = m, l
    deep = on & (r < 39.5) & (X[..., 2] > -14.5)
    b.m[deep & (r < 40)] = ID['ceu']
    b.l[deep] = 0
    edge = on & (X[..., 2] > ZC - 2.5)
    b.m[edge & (r < 42)] = ID['crua']
    # before: two halves that are one until it tears
    full = None
    for s, n in ((1, 'capR'), (-1, 'capL')):
        c = v.new(n, E + (-46, -46, ZC), E + (46, 46, 46), 1)
        x, y, z = c.grid()
        X = np.stack([x, y, z], -1) - E
        r, q = np.linalg.norm(X, axis=-1), np.hypot(X[..., 0], X[..., 1])
        shell = (r < RO) & (r > 40.4) & (q > RI)
        half = (X[..., 0] - seam(X[..., 1]) > 0) == (s > 0)
        on = shell & half
        m, l = ball(X[on], V)
        c.m[on], c.l[on] = m, l
        c.m[on & (r < 41.6)] = ID['crua']
        if full is None:
            from cavaleiro_rig import blur
            full = blur(np.pad((r < RO).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3]
        c.escuro = full
        c.tapa = (r <= 40.4) | (z < ZC + .1) & (r < RO)
        f = v.new(n + '_f', E + (-46, -46, ZC), E + (46, 46, 46), 2)             # the raw inside of it, which only shows when it is torn
        x, y, z = f.grid()
        X = np.stack([x, y, z], -1) - E
        r, q = np.linalg.norm(X, axis=-1), np.hypot(X[..., 0], X[..., 1])
        on = (r < 41) & (r > 37.6) & (q > RI + 1) & ((X[..., 0] - seam(X[..., 1]) > 0) == (s > 0))
        f.m[on] = ID['crua']
        f.l[on] = (2.0 * (N3(x, y, z, 6.0) - .5))[on]
        f.tapa = (r >= 41) & (r < RO) & (q > RI)


def slit(y):
    """Half the width of the pupil when it is calm."""
    return 2.7 * np.maximum(0, 1 - (np.abs(y) / 20.5) ** 2.0) ** .8


def iris(v):
    """Three sheets on each side, one behind the other; the innermost opens the most."""
    for s, k in ((1, 'R'), (-1, 'L')):
        for j, (n, z0, lo, hi) in enumerate((('irisA', 33.5, 16.5, 27.5), ('irisB', 31.0, 8.0, 21.0), ('irisC', 28.5, 0.0, 12.5))):
            b = v.new(n + k, E + (-31, -31, 24), E + (31, 31, 40), 1)
            x, y, z = b.grid()
            X, Y, Z = x - E[0], y - E[1], z - E[2]
            q, a = np.hypot(X, Y), np.arctan2(Y, X)
            inner = lo + (1.6 * np.sin(a * 17 + 1) + 1.1 * np.sin(a * 31) if j < 2 else 0)
            sheet = z0 - .050 * np.maximum(0, 25 - q) + 0
            on = (X * s > 0) & (q < hi) & (q > inner) & (Z < sheet) & (Z > sheet - 2.0)
            on &= np.abs(X) > slit(Y)
            fib = np.sin(a * (34, 26, 18)[j] + 1.3 * np.sin(q * .45 + j)) + .45 * np.sin(a * 71 + j)
            rim = np.minimum(q - inner if j < 2 else 9, (np.abs(X) - slit(Y)) * (1 if j == 2 else 1.4))
            b.m[on] = ids((rim < 1.1, ('irB', 'irC', 'irF')[j]), ((fib < -.95) | (j == 0) & (q > 23.6), 'irF'), ((fib > .80) & (j < 2), ('irB', 'irC')[min(j, 1)]), (True, ('irA', 'irB', 'irC')[j]), size=b.m.shape)[on]
            b.tapa = (Z <= sheet - 2.0) & (q < hi)
            b.escuro = np.full(b.m.shape, .5, np.float32)


def lids(v):
    """Two shells that turn on the same axle as the ball: hide like old bark, and the stone of the rings grown into it."""
    for s, k in ((1, 'S'), (-1, 'I')):
        b = v.new('pal' + k, E - 54, E + 54, 2)
        x, y, z = b.grid()
        X, Y, Z = x - E[0], (y - E[1]) * s, z - E[2]
        r, f = np.sqrt(X * X + Y * Y + Z * Z), np.degrees(np.arctan2(Y, Z))
        edge = 1.0 + 1.2 * np.sin(X * .17 + s) + .8 * np.sin(X * .43)            # the two edges fit one another
        edge = edge * s if s > 0 else -edge * -1
        edge = (1.2 * np.sin(X * .17) + .9 * np.sin(X * .41)) * s
        fold = np.sin((f + 5 * np.sin(X * .07)) * .30 + 3.2 * N3(X, Y, Z, 15.0))
        thick = 50.0 + 1.2 * fold + 2.2 * np.clip(1 - (f - edge) / 9, 0, 1) - 3.0 * (np.abs(X) / 50) ** 4
        on = (r > 45.4) & (r < thick) & (f > edge) & (f < 103 + 8 * (N3(x, y, z, 9.0) - .5)) & (np.abs(X) < 49)
        plate = (N3(x + 50, y, z, 13.0) > .60) & (f > 26) & (f < 88)              # slabs grown in
        on |= plate & (r > 45.4) & (r < 52.6) & (np.abs(X) < 42)
        crack = np.abs(N3(x, y, z + 30, 7.0) - .5) < .045
        mat = ids((plate & ~crack, 'pedra'), ((f < edge + 5) & (N3(x, y, z, 4.0) > .35), 'crua'), (True, 'carne'), size=b.m.shape)
        b.m[on] = mat[on]
        b.l[on] = (2.6 * fold - .4 + 1.6 * plate - 1.6 * (plate & crack))[on]
        b.tapa = r <= 45.4


def seal(v):
    """What shut it in from behind."""
    b = v.new('selo', E + (-38, -38, -60), E + (38, 38, -38), 2)
    x, y, z = b.grid()
    X, Y, Z = x - E[0], y - E[1], z - E[2]
    q, a = np.hypot(X, Y), np.arctan2(Y, X)
    step = np.where(q < 14, -58, np.where(q < 24, -55, -51))
    on = (q < 35 - 2 * (np.sin(a * 8) > .8)) & (Z > step) & (np.sqrt(X * X + Y * Y + Z * Z) > RO)
    b.m[on] = ID['pedra']
    b.l[on] = (1.2 * (N3(x, y, z, 7.0) - .5))[on]
    face = on & (Z < step + 2)
    b.m[face & (((np.abs(q - 14) < 2) | (np.abs(q - 24) < 2) | (np.abs(q - 33) < 1.6)))] = ID['pedrac']
    for r0, r1, n in ((16, 22, 14), (26, 32, 24)):
        g = np.array(GLYPHS)[(np.floor((a / (2 * math.pi) % 1) * n).astype(int) * 5) % len(GLYPHS)]
        i, j = np.floor(((a / (2 * math.pi) % 1) * n % 1) * 4).astype(int), np.floor((q - r0) / (r1 - r0) * 3).astype(int)
        b.m[face & (i < 3) & (j >= 0) & (j < 3) & (((g >> (np.clip(j, 0, 2) * 3 + np.clip(i, 0, 2))) & 1) == 1)] = ID['runa']


# ------------------------------------------------------------------------------------------------ the rings
n1 = unit(P(1, 1, 1))
_a = unit(P(1, 0, 0) - n1 * n1[0])                                              # the long arm of A points up and forward; B and C low, to the sides
Q = np.stack([np.cross(_a, n1) * -1, _a, n1])
EIXOS = {'A': (P(1, 0, 0), P(0, 1, 0)), 'B': (P(0, 1, 0), P(0, 0, 1)), 'C': (P(0, 0, 1), P(1, 0, 0))}      # Borromean: each goes through the next, and none touches another
RA, RB = 104.0, 69.0


def ring(k):
    """Its frame: middle, long arm, short arm, normal."""
    a, b = (Q @ q for q in EIXOS[k])
    return a, b, np.cross(a, b)


def rings(v):
    """Square beams that make a quarter of a turn on themselves before they meet: follow an edge and you never come back to where you were."""
    n = 760
    for w, k in enumerate('ABC'):
        a, b, _ = ring(k)
        t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        C = E + RA * np.cos(t)[:, None] * a + RB * np.sin(t)[:, None] * b
        T = -RA * np.sin(t)[:, None] * a + RB * np.cos(t)[:, None] * b
        ln = np.linalg.norm(T, axis=1)
        S = np.r_[0, np.cumsum(ln * 2 * math.pi / n)][:-1]
        T /= ln[:, None]
        N = np.cross(np.cross(a, b), T)
        Bn = np.cross(a, b)[None].repeat(n, 0)
        tw = t / 4 + w * .9
        N1, N2 = N * np.cos(tw)[:, None] + Bn * np.sin(tw)[:, None], Bn * np.cos(tw)[:, None] - N * np.sin(tw)[:, None]
        for h in (0, 1):
            name = 'anel%s%d' % (k, h)
            own = (np.arange(n) >= n // 2) == bool(h)
            lo, hi = C[own].min(0) - 24, C[own].max(0) + 24
            p = v.new(name, lo, hi, 2)
            at, X, i = p.along(C, 11.5)
            keep = own[i]
            at, X, i = tuple(q[keep] for q in at), X[keep], i[keep]
            d = X - C[i]
            u, q1, q2 = (d * T[i]).sum(1), (d * N1[i]).sum(1), (d * N2[i]).sum(1)
            s = S[i] + u
            block = S[-1] / 22                                                     # how it was laid: stone by stone
            e = np.minimum(s % block, block - s % block)
            chip = 2.0 * (N3(*(X + 31 * w).T, 12.0) > .76)
            big = 6.6 - .8 * (e < 1.2)
            on = (np.abs(q1) < big) & (np.abs(q2) < big) & (np.minimum(big - np.abs(q1), big - np.abs(q2)) + np.maximum(big - np.abs(q1), big - np.abs(q2)) > chip)
            near1 = np.abs(q1) > np.abs(q2)
            across, out = np.where(near1, q2, q1), np.maximum(np.abs(q1), np.abs(q2))
            edge = np.abs(across) > 4.2
            gi, gj = np.floor((s % 9.0) / 2.25).astype(int), np.floor((across + 3.4) / 2.27).astype(int)
            g = np.array(GLYPHS)[((s // 9).astype(int) * 7 + near1 * 3 + w * 5) % len(GLYPHS)]
            rune = (out > 4.4) & ~edge & (gi < 3) & (gj >= 0) & (gj < 3) & ((s // 9).astype(int) % 6 < 4) & near1 & (((g >> (np.clip(gj, 0, 2) * 3 + np.clip(gi, 0, 2))) & 1) == 1) & (e > 2.5)
            m = ids((rune, 'runa'), (edge & (out > 4.4) & (e > 1.2), 'pedrac'), (True, 'pedra'), size=len(s))
            paint(p, at, on, m, 1.4 * (N3(*X.T, 8.0) - .5) + .5 * edge - 2.0 * (e < 1.2) - .6 * (chip > 0))
            if k == 'A':                                                           # this one bites
                sgn = 1 if h else -1
                p = v.new('presa%s%d' % (k, h), lo - 8, hi + 8, 2)                            # and its teeth only come out when it does
                for f in np.linspace(.09, .91, 9):
                    c = int((f + h) * n / 2)
                    d0 = np.cross(a, b) * sgn
                    L = 17 if 0.25 < f < .75 else 12
                    p.tube([C[c] + d0 * 4, C[c] + d0 * (5 + L * .6) + N[c] * -1.0, C[c] + d0 * (6 + L)], 5.4, .9, 'dente', (-1.6, 1.2), over=False)
            if k != 'A':                                                            # where the chains hold it
                c = C[0 if not h else n // 2]
                for z in (-1, 1):
                    p.ball(c + unit(c - E) * 7 + (0, 0, 0), (7, 7, 7), 'ferro', .3)
                break_at = c + unit(c - E) * 10
                p.tube([break_at, break_at + unit(c - E) * 5], 4.5, 3.5, 'ferroc', (.5, .5))


# ------------------------------------------------------------------------------------------------ what hangs: the curve each one is carved along
def chain_rest(i, n=10):
    """Half a turn round the room: the only way so much chain fits in it."""
    a = np.linspace(-1.52, 1.52, n) + math.pi * (i % 2)
    return np.stack([100 * np.sin(a), 24 + 46 * i + 0 * a, 100 * np.cos(a)], 1)


CLEN = 2 * 1.52 * 100
TN, TL = 9, (236, 236, 204, 204, 196, 196)                                        # two nerves, four arms


def tent_rest(i):
    L = TL[i]
    return np.stack([np.linspace(-L / 2, L / 2, TN), np.full(TN, 20.0 + 32 * i), np.full(TN, 0.0)], 1)


def tent_r(i, t):
    if i < 2:
        return 9.6 * (1 - t) ** .8 + 3.0 + 2.0 * np.exp(-((t - .97) / .05) ** 2)
    return 12.0 * (1 - t) ** .75 + 2.3


def trunk_rest():
    return np.stack([np.linspace(-118, 118, 8), np.full(8, 60.0), np.full(8, 0.0)], 1)


def trunk_r(t):
    return 16 + 14 * np.exp(-((t - .50) / .25) ** 2) - 10 * np.clip((t - .72) / .28, 0, 1) ** 1.3


def tail_rest(i):
    return np.stack([np.full(3, 40.0 * (i % 3) - 40), np.full(3, 150.0 + 24 * (i // 3)), np.array((-9.0, -24, -40))], 1)


def arm_rest(s):
    return np.stack([np.full(14, 70.0 * s), np.linspace(6, 234, 14), np.full(14, -60.0)], 1)      # long: what is not out yet is still on the other side


LINK = CLEN / 15                                                                 # from one link to the next


def chains(v):
    for i in range(4):
        R0 = chain_rest(i)
        b = v.new('corr%d' % i, R0.min(0) - 12, R0.max(0) + 12, 2)
        for j in range(15):
            a = -1.52 + 3.04 * (j + .5) / 15 + math.pi * (i % 2)
            c, d, side = P(100 * math.sin(a), R0[0][1], 100 * math.cos(a)), P(math.cos(a), 0, -math.sin(a)), P(math.sin(a), 0, math.cos(a))
            w, o = (P(0, 1, 0), side) if j % 2 else (side, P(0, 1, 0))
            lo, hi = c - 17, c + 17
            bx = b._box(lo, hi)
            if bx is None:
                continue
            sl, g = bx
            D = [g[k] - c[k] for k in range(3)]
            dt = lambda q: D[0] * q[0] + D[1] * q[1] + D[2] * q[2]
            u, p, q = dt(d), dt(w), dt(o)
            e = np.hypot(np.maximum(np.abs(u) - 7.6, 0), p) - 6.0
            f = e * e + q * q
            on = f < 7.6
            rust = N3(*g, 9.0) > .74
            b.put(sl, on & rust, 'ferroc', .5)
            b.put(sl, on & ~rust, 'ferro', np.where(np.hypot(np.maximum(np.abs(u) - 7.6, 0), p) > 7.2, 2.6, .4) + (j % 2) * .8)
    return v


def tentacles(v):
    for i in range(6):
        R0 = tent_rest(i)
        L = TL[i]
        b = v.new('ten%d' % i, R0[0] - 16, R0[-1] + 16, 2)
        x, y, z = b.grid()
        t = np.clip((x - R0[0][0]) / L, 0, 1)
        Y, Z = y - R0[0][1], z
        r, a = np.hypot(Y, Z), np.arctan2(Y, Z)                                     # a = +90 on its back
        R = tent_r(i, t)
        cap = np.where(x > R0[-1][0], np.hypot(r, x - R0[-1][0]), np.where(x < R0[0][0], np.hypot(r, x - R0[0][0]), r))
        if i < 2:                                                                  # an optic nerve: cords wound round one another, and the sheath torn open
            tw = a * 3 + x * .105 + i * 2
            cord = np.cos(tw)
            sheath = (N3(x, y, z, 17.0) > .56) & (t < .8)
            surf = R * (.86 + .15 * np.maximum(cord, -.6)) + 1.4 * sheath
            on = cap < surf
            v_ = np.abs(N3(x, y, z, 8.0) - .5) < .05
            mat = ids((sheath & v_, 'crua'), (sheath, 'carne'), (cord < -.35, 'crua'), (v_, 'veia'), (True, 'carnec'), size=b.m.shape)
            lv = 1.5 * cord - .4
        else:
            belly = a < -.45
            belly &= a > -math.pi + .45
            row = np.abs(np.abs(Z) - R * .42)
            u = (x % (3.2 + .55 * R.clip(3, 20))) / (3.2 + .55 * R.clip(3, 20))
            cup = belly & (np.hypot(row, (u - .5) * (3.2 + .55 * R)) < .30 * R) & (t < .95)
            pit = belly & (np.hypot(row, (u - .5) * (3.2 + .55 * R)) < .14 * R)
            ridge = (a > 1.0) & (a < 2.15)
            bump = np.sin(x * .42 + 2.6 * N3(x, y, z, 15.0))
            on = cap < R + 1.1 * cup
            spot = N3(x, y, z + 40, 9.0) > .66
            mat = ids((pit, 'crua'), (cup, 'dente'), (belly, 'carnec'), (ridge & (bump > .55), 'carnec'), (spot, 'crua'), (True, 'carne'), size=b.m.shape)
            lv = 1.2 * bump * ridge + .9 * cup
        on &= x > -126
        b.m[on] = mat[on]
        b.l[on] = np.broadcast_to(lv, b.m.shape)[on]


def trunk(v):
    """Behind the eye: the part nobody had seen."""
    R0 = trunk_rest()
    b = v.new('tronco', R0[0] - (22, 44, 44), R0[-1] + (10, 44, 44), 2)
    x, y, z = b.grid()
    t = np.clip((x - R0[0][0]) / 236, 0, 1)
    Y, Z = y - R0[0][1], z
    r, a = np.hypot(Y, Z), np.arctan2(Y, Z)
    R = trunk_r(t)
    rib = np.sin(x * .36 + .6 * np.sin(a * 2))                                     # rings of muscle
    spine = np.abs(a - math.pi / 2) < .32
    cap = np.where(x > R0[-1][0], np.hypot(r, (x - R0[-1][0]) * 2), np.where(x < R0[0][0], np.hypot(r, x - R0[0][0]), r))
    on = (cap < R + 1.5 * rib + 3.0 * spine * (rib > .2)) & (r > R - 7) & (x > -126)
    vein = np.abs(N3(x * .6, y, z, 14.0) - .5) < .035
    mat = ids((spine & (rib > .2), 'pedrac'), (vein, 'veia'), (rib < -.55, 'crua'), ((a < -.7) & (a > -2.4), 'carnec'), (N3(x, y + 60, z, 12.0) > .64, 'carnec'), (True, 'carne'), size=b.m.shape)
    b.m[on], b.l[on] = mat[on], (1.1 * rib)[on]
    b.tapa = r <= R - 7
    for i, (q, ang, sz) in enumerate(((-34, 2.5, 6), (-14, .7, 7), (4, 2.9, 5), (20, .35, 6), (34, 2.2, 7), (50, .9, 5))):      # eyes that never opened
        tt = (q - R0[0][0]) / 236
        c = P(q, 60 + trunk_r(tt) * math.sin(ang), trunk_r(tt) * math.cos(ang))
        b.ball(c, sz + 1.5, 'carne', 1.0)
        b.where(c - sz - 2, c + sz + 2, lambda X, Y, Z: (np.linalg.norm(np.stack([X, Y, Z], -1) - c, axis=-1) < sz + 1.8) & (np.abs(Y - c[1]) < 1.3), 'crua', -1.5)


def jaws(v):
    """The mouth it always had: it opens to the sides, and the eye is what it shows to call whoever comes."""
    for s, k in ((1, 'R'), (-1, 'L')):
        b = v.new('man' + k, E + ((-4, -92, -40) if s > 0 else (-70, -92, -40)), E + ((70, 92, 72) if s > 0 else (4, 92, 72)), 2)
        x, y, z = b.grid()
        X, Y, Z = (x - E[0]) * s, y - E[1], z - E[2]
        rad, az = np.hypot(X, Z), np.degrees(np.arctan2(X, Z))
        f = np.sqrt((rad / 63) ** 2 + (Y / 88) ** 2)
        lip = 10 + 3.0 * np.sin(Y * .11)
        band = (az > lip) & (az < 34 + 4 * np.sin(Y * .09) - 10 * (np.abs(Y) / 80) ** 2) & (np.abs(Y) < 82)
        rb = np.minimum(np.abs(np.abs(Y) - 17), np.abs(np.abs(Y) - 50)) < 6.2 - .020 * np.maximum(az - 30, 0)
        ribs = rb & (az >= 30) & (az < 99)
        hinge = (az > 84) & (az < 99) & (np.abs(Y) < 57)
        knob = 1.6 * np.sin(Y * .30) * band
        on = (band | ribs | hinge) & (f < 1.0 + .018 * (knob + 1.5 * ribs)) & (f > .885)
        inner = f < .915
        mat = ids((inner, 'crua'), (band & (az < lip + 5), 'crua'), (ribs & (f > .985), 'dente'), (band & (knob > 1.1), 'dente'), (N3(x, y, z, 9.0) > .62, 'carnec'), (True, 'carne'), size=b.m.shape)
        b.m[on], b.l[on] = mat[on], (.8 * knob + .8 * ribs + .8 * (N3(x, y, z, 7.0) - .5))[on]
        d = v.new('man' + k + '_d', E + ((-16, -90, 20) if s > 0 else (-50, -90, 20)), E + ((50, 90, 80) if s > 0 else (16, 90, 80)), 1)
        for i in range(10):                                                         # teeth, each between two of the other side
            yy = -74 + 16.4 * i + (8.2 if s < 0 else 0)
            if abs(yy) > 80:
                continue
            rr = 63 * math.sqrt(max(.05, 1 - (yy / 88) ** 2)) * .955
            az0 = math.radians(13 + 3.0 * math.sin(yy * .11))
            p0 = E + P(s * rr * math.sin(az0), yy, rr * math.cos(az0))
            L = 19 - 7 * abs(yy) / 80 + 2.5 * math.sin(i * 2.3)
            d.tube([p0 + P(3 * s, 0, -1), p0 + P(-L * .55 * s, yy * .03, 3.0), p0 + P(-L * s, yy * .05, 1.0)], 3.9, .5, 'dente', (-1.6, 1.3), rings=7, depth=.9, rpow=.85)


def little(v):
    """The ones that go by themselves."""
    for i in range(6):
        c = P(40.0 * (i % 3) - 40, 150 + 24 * (i // 3), 0)
        R = 8.6 - .5 * (i % 3)
        b = v.new('olhinho%d' % i, c - 11, c + 11, 1)
        x, y, z = b.grid()
        X, Y, Z = x - c[0], y - c[1], z - c[2]
        r, q = np.sqrt(X * X + Y * Y + Z * Z), np.hypot(X, Y)
        a = np.arctan2(Y, X)
        n = N3(x + 20 * i, y, z, 4.0)
        vein = (np.abs(np.sin(a * 4 + 1.6 * n * 3 + i)) < .16) & (Z < 5)
        on = (r < R) | (r < R + 1.2) & (Z < -3 + 3 * n)
        mat = ids(((r > R - 3) & (Z > 0) & (np.abs(X) < 1.1 * np.maximum(0, 1 - (np.abs(Y) / 4.4) ** 2)), 'limbo'), ((q < 4.7) & (Z > 0) & (q > 3.8), 'irF'), ((q < 3.0) & (Z > 0), 'irC'), ((q < 4.7) & (Z > 0), 'irB'),
                  ((r >= R - .2) & (Z < -2 + 3 * n), 'carne'), (vein, 'veia'), (Z < -1, 'esclf'), (True, 'escl'), size=b.m.shape)
        b.m[on] = mat[on]
        b.escuro = np.full(b.m.shape, .45, np.float32) + .16 * (q > 6)
        R0 = tail_rest(i)
        t = v.new('rabo%d' % i, R0.min(0) - 6, R0.max(0) + 6, 2)
        t.tube([R0[0], R0[1] + (1, 1.5, 0), R0[2]], 4.0, 1.4, 'carnec', (-.2, .8))
        t.tube([R0[0] + (2, 1.5, 0), R0[1] + (-1.5, 2.5, 0), R0[2] + (0, 1, 4)], 1.7, 1.2, 'crua', (0, 0))


# ------------------------------------------------------------------------------------------------ what comes through
MAO = {1: P(70, 60, 60), -1: P(-70, 60, 60)}                                     # palm: fingers to +y, palm to +z, thumb inwards
DEDOS = ((-13.0, 17.0, (21, 17, 14), 4.6), (-4.6, 20.0, (25, 20, 16), 5.0), (4.2, 19.0, (23, 18, 15), 4.9), (12.6, 14.5, (18, 14, 12), 4.3))      # index first: across, height of the knuckle, bones, thickness


def finger_points(s):
    """Name of each bone of the fingers and where its joint is."""
    out, c = [], MAO[s]
    k = 'R' if s > 0 else 'L'
    for i, (a, h, L, r) in enumerate(DEDOS):
        y = h
        for j in range(3):
            out.append(('dedo%s%d%d' % (k, i, j), c + P(a * s, y, 0), L[j], r - .55 * j, P(0, 1, 0)))
            y += L[j]
    d = unit(P(-s * .78, .62, .10))
    p = c + P(-13 * s, -8, 3)
    for j, L in enumerate((15, 15, 12)):
        out.append(('dedo%s4%d' % (k, j), p.copy(), L, 5.4 - .5 * j, d))
        p = p + d * L
    return out


def hands(v):
    """Too long by a bone. The night is their skin, and there are stars in it."""
    for s, k in ((1, 'R'), (-1, 'L')):
        c = MAO[s]
        b = v.new('palma' + k, c - (24, 30, 14), c + (24, 30, 14), 2)
        x, y, z = b.grid()
        X, Y, Z = (x - c[0]) * s, y - c[1], z - c[2]
        w = 17.5 - 5.5 * np.clip((-Y - 2) / 22, 0, 1) - 1.0 * np.clip((Y - 10) / 10, 0, 1)
        top = 19 - .030 * (X + 4) ** 2 * .5
        d = 7.6 - .010 * X * X + 1.5 * np.clip(-Y / 20, 0, 1)
        hollow = 3.2 * np.exp(-((X - 1) ** 2 + (Y - 1) ** 2) / 90) * (Z > 0)
        pad = 2.6 * np.exp(-((X + 10) ** 2 + (Y + 9) ** 2) / 50) * (Z > 0)
        ten = sum(1.5 * np.exp(-((X - a * (.35 + .65 * np.clip((Y + 18) / 36, 0, 1))) / 1.5) ** 2) for a, *_ in DEDOS) * (Z < 0) * (Y > -18)
        on = (np.abs(X) < w) & (Y < top) & (Y > -27) & (np.abs(Z) < d + ten + pad - hollow) & ((np.abs(X) / w) ** 4 + (np.abs(Z) / (d + 2)) ** 4 < 1.15)
        b.m[on] = np.where((ten > 1.0) | (N3(x, y, z, 8.0) > .70), ID['noitec'], ID['noite'])[on]
        b.l[on] = (ten * 1.1 - .6 * hollow)[on]
        for a, h, L, r in DEDOS:                                                     # knuckles
            b.ball(c + P(a * s, h - 1, -1.0), (r + .9, r + .6, r + 1.4), 'noitec', .9)
        for n, p, L, r, d in finger_points(s):
            last = n[-1] == '2'
            f = v.new(n, np.minimum(p, p + d * (L + 13 * last)) - 9, np.maximum(p, p + d * (L + 13 * last)) + 9, 2)
            f.ball(p, r + .5, 'noitec', .5)
            f.tube([p, p + d * L * .5, p + d * (L - .5)], r - .1, r - .7, 'noite', (0, .8), mid=r - .7)
            f.tube([p + d * 1.5 + (0, 0, -r * .62), p + d * (L - 2) + (0, 0, -r * .55)], 1.5, 1.3, 'noitec', (1.3, 1.3))      # the tendon on its back
            if last:                                                                # claw
                q = p + d * (L - 2)
                f.tube([q + (0, 0, -1.2), q + d * 7 + (0, 0, .2), q + d * 13 + (0, 0, 3.6)], r - .9, .8, 'dente', (-1.0, 1.6), over=True)


def arms(v):
    for s, k in ((1, 'R'), (-1, 'L')):
        R0 = arm_rest(s)
        b = v.new('braco' + k, R0.min(0) - 17, R0.max(0) + 17, 2)
        x, y, z = b.grid()
        t = np.clip((y - 6) / 228, 0, 1)
        X, Z = (x - R0[0][0]) * s, z + 60
        r, a = np.hypot(X, Z), np.arctan2(Z, X)
        R = 9.6 + 4.6 * np.sin(math.pi * np.clip((t - .44) / .50, 0, 1)) ** .8 + 2.4 * np.sin(math.pi * np.clip(t / .40, 0, 1)) + 1.4 * np.exp(-((t - .42) / .035) ** 2)
        cord = np.cos(a * 4 + t * 5)
        cap = np.where(y > 234, np.hypot(r, y - 234), np.where(y < 6, np.hypot(r, y - 6), r))
        on = (cap < R + 1.1 * cord) & (y > 1) & (y < 249)
        b.m[on] = np.where(cord > .55, ID['noitec'], ID['noite'])[on]
        b.l[on] = (1.2 * cord)[on]


VU = P(0, 120, 60)                                                              # the head of whoever is in there, where it is carved


def other(v):
    """Aquilo que Existe do Outro Lado. It has a face in the way a night has one: a slit of light, upright, like the pupil it is looking out of."""
    b = v.new('vulto', VU - (30, 44, 30), VU + (30, 44, 30), 2)
    x, y, z = b.grid()
    X, Y, Z = x - VU[0], y - VU[1], z - VU[2]
    w = np.where(Y > 0, 17.5 * np.sqrt(np.maximum(0, 1 - (Y / 27) ** 2)), 17.5 - 10 * np.clip(-Y / 34, 0, 1) ** 1.4)
    dp = np.where(Y > 0, 21 * np.sqrt(np.maximum(0, 1 - (Y / 27) ** 2)), 20 - 9 * np.clip(-Y / 34, 0, 1))
    zc = -2 + 3 * np.clip(-Y / 34, 0, 1)
    on = (Y > -34) & (Y < 27) & ((np.abs(X) / (w + .01)) ** 2.3 + (np.abs(Z - zc) / (dp + .01)) ** 2.3 < 1)
    b.m[on] = ID['noite']
    brow = on & (np.abs(Y - 7 - .10 * np.abs(X) ** 1.3) < 2.4) & (Z > 4)
    b.m[brow], b.l[brow] = ID['noitec'], 1.8
    for s in (1, -1):                                                              # cheek plates, and hollows where eyes would be
        b.tube([VU + (15 * s, 4, 9), VU + (11.5 * s, -10, 14), VU + (4.5 * s, -28, 11)], 3.6, 1.6, 'noitec', (1.0, 1.6))
        b.cut(VU + (s * 9 - 7, -7, 6), VU + (s * 9 + 7, 8, 26), lambda x, y, z: ((x - VU[0] - 8.5 * s) / 5.2) ** 2 + ((y - VU[1] - 0) / 4.6) ** 2 + ((z - VU[2] - 19) / 7) ** 2 < 1)
        for i, (h, g, L) in enumerate(((18, 24, 30), (8, 34, 24), (-4, 42, 17))):        # thin horns swept back: the torn edge of the sky it came out of
            p = VU + P(14 * s, h, -4)
            d = unit(P(s * math.sin(math.radians(g)), .55 - .25 * i, -1.0))
            b.tube([p, p + d * L * .5 + P(0, 2, 0), p + d * L + P(2 * s, 9 - 3 * i, 0)], 3.2, .7, 'noitec', (.4, 2.0))
    f = v.new('vulto_f', VU - (6, 34, 0), VU + (6, 28, 30), 1)
    x, y, z = f.grid()
    X, Y, Z = x - VU[0], y - VU[1], z - VU[2]
    front = 18.6 - .012 * np.maximum(Y, 0) ** 2 - .0035 * np.minimum(Y, 0) ** 2
    sl = (np.abs(X) < 1.9 * np.maximum(0, 1 - ((Y + 2) / 22) ** 2)) & (Z < front + 1.4) & (Z > front - 3)
    f.m[sl] = ID['astro']
    t = v.new('vpeito', VU + (-58, -104, -34), VU + (58, -22, 22), 2)
    x, y, z = t.grid()
    X, Y, Z = np.abs(x - VU[0]), y - VU[1] + 60, z - VU[2] + 6
    on = (X / (40 - .18 * np.maximum(-Y, 0))) ** 2.2 + (np.abs(Y + 6) / 34) ** 2.6 + (np.abs(Z) / 17) ** 2.2 < 1
    neck = (X < 9 - .05 * (Y - 20)) & (Y > 10) & (Y < 40) & (np.abs(Z + 1) < 8)
    sh = ((X - 42) / 13) ** 2 + ((Y - 12) / 12) ** 2 + (Z / 12) ** 2 < 1
    rib = np.sin((Y - .22 * X) * .62) * (Z > 0) * (X > 3) * (Y < 14)
    on = on | neck | sh
    on &= ~((rib < -.55) & (Z > 11))
    t.m[on] = np.where((rib > .55) | sh & (Y > 16) | (X < 2.2) & (Z > 8), ID['noitec'], ID['noite'])[on]
    t.l[on] = (1.4 * rib)[on]


# ------------------------------------------------------------------------------------------------ what lies about
def stones(v):
    g = np.random.default_rng(12)
    for i in range(8):
        c = P(-90 + 26 * i, 226, 90)
        b = v.new('solta%d' % i, c - 20, c + 20, 2)
        x, y, z = b.grid()
        r = P(*(g.uniform(.55, 1, 3) * (13 if i % 3 else 17)))
        M = np.linalg.qr(g.normal(size=(3, 3)))[0]
        D = np.stack([x - c[0], y - c[1], z - c[2]], -1) @ M
        e = r - np.abs(D)
        bite = 3.2 * (N3(x + 40 * i, y, z, 9.0) - .45)
        on = (e > np.maximum(0, bite)[..., None]).all(-1) & (np.sort(e, -1)[..., :2].sum(-1) > 3 + bite)
        b.m[on] = np.where(np.sort(e, -1)[..., 1] < 2.6, ID['pedrac'], ID['pedra'])[on]
        b.l[on] = (1.6 * (N3(x, y, z, 7.0) - .5))[on]
        if i % 2:
            face = on & (e[..., 2] < 2.2) & (np.abs(D[..., 0]) < 3.2)
            b.m[face & (np.floor(D[..., 1] / 2).astype(int) % 4 < 3) & (N3(x * 3, y * 3, z * 3, 5.0) > .5)] = ID['runa']


def ooze(v):
    """Lágrimas Negras: what falls, and what it becomes."""
    for i in range(3):
        c = P(-80 + 80 * i, 200, -80)
        b = v.new('gota%d' % i, c - (10, 18, 10), c + (10, 18, 10), 2)
        b.ball(c - (0, 4, 0), (7, 8, 7), 'negro', .5)
        b.tube([c - (0, 2, 0), c + (.5, 14, 0)], 5.6, .7, 'negro', (.3, 1.5))
        c = P(-84 + 84 * i, 2, 60)
        b = v.new('poca%d' % i, c - (40, 2, 40), c + (40, 34, 40), 2)
        x, y, z = b.grid()
        X, Y, Z = x - c[0], y, z - c[2]
        a, q = np.arctan2(Z, X), np.hypot(X, Z)
        R = 29 + 4.5 * np.sin(a * 3 + i) + 3 * np.sin(a * 5 + 2 * i) + 2 * np.sin(a * 9)
        h = 3.0 + 2.2 * np.sin(q * .42 + i) * (q < R - 5)
        on = (q < R) & (y < h * np.clip((R - q) / 5, .2, 1) + 1)
        b.m[on] = ID['negro']
        b.l[on] = (2.0 * np.sin(q * .42 + i))[on]
        for j in range(7):                                                        # it reaches
            a = j * .9 + i
            d = (5, 17, 12, 21, 15, 22, 10)[j]
            p = P(c[0] + d * math.cos(a), 1, c[2] + d * math.sin(a))
            L = (26, 15, 20, 11, 18, 9, 22)[j]
            b.tube([p, p + (2 * math.sin(a), L * .55, 2), p + (-4 * math.cos(a), L, -3 * math.sin(a))], 3.6, .9, 'negro', (0, 1.8))


# ------------------------------------------------------------------------------------------------ what it saw
CAV = P(0, 0, -20)
GENTE = ((-70, 0), (-34, 1), (34, 2), (70, 3))


def memory(v):
    """Light in the shape of people. The first company, small; and the one who was waiting for them, five blocks tall, with a crown."""
    bx = lambda b, c, r, over=True: b.where(P(*c) - r, P(*c) + r, lambda x, y, z: (np.abs(x - c[0]) <= r[0]) & (np.abs(y - c[1]) <= r[1]) & (np.abs(z - c[2]) <= r[2]), 'mem', 0, over)
    o, K, F = CAV, 'memk', 'memf'
    blade = lambda b, lo, hi, f, m=K: b.where(o + P(*lo), o + P(*hi), lambda x, y, z: f(x - o[0], y - o[1], z - o[2]), m)
    b = v.new('vperna', o - (26, 0, 22), o + (26, 46, 22), 2)
    for s in (1, -1):
        b.tube([o + (6.5 * s, 42, 0), o + (8.5 * s, 24, 2 + 3 * s)], 6.6, 5.0, K)
        b.tube([o + (8.5 * s, 22, 2 + 3 * s), o + (10 * s, 13, -1 + 4 * s), o + (10 * s, 5, -2 + 4 * s)], 5.6, 4.6, K)
        b.ball(o + (9 * s, 23, 5 + 3 * s), (4.6, 4.6, 5), K)                           # a knee with a spike on it
        b.tube([o + (9 * s, 24, 9 + 3 * s), o + (9.6 * s, 31, 13 + 3 * s)], 2.0, .7, K)
        b.tube([o + (10 * s, 3, -5 + 4 * s), o + (11 * s, 2, 9 + 4 * s)], 4.6, 2.2, K)
    b = v.new('vcorpo', o + (-38, 28, -20), o + (42, 92, 20), 2)
    b.tube([o + (0, 42, 0), o + (0, 50, 0)], 8.0, 8.4, K, flat=(1.1, 1, .8))
    b.tube([o + (0, 50, 0), o + (0, 60, 1), o + (0, 68, 0)], 8.6, 13.5, K, flat=(1.12, 1, .78))
    for s in (1, -1):                                                              # a skirt of plates, one over the other
        for j in range(3):
            b.tube([o + ((5 + 3 * j) * s, 46 - 3 * j, 3 - 3 * j), o + ((8 + 5 * j) * s, 31 - 1 * j, 7 - 6 * j)], 3.6, 4.2, K)
    for s, big in ((1, 1.0), (-1, .74)):                                             # one shoulder bigger than the other: three lames, and what grows on them
        for j in range(3):
            c = o + P(s * (15 + 5.5 * j * big), 70 - 6.5 * j * big, 0)
            b.ball(c, ((10.5 - 1.2 * j) * big, 5.2 * big, (10.5 - 1.4 * j) * big), K)
        for j in range(4 if s > 0 else 2):
            b.tube([o + (s * (15 + 5 * j) * big, 73 - 2.5 * j, 0), o + (s * (19 + 7.5 * j) * big, (91 - 6.5 * j) if s > 0 else 82 - 5 * j, -4)], 2.4, .7, K)
    h = v.new('vcabeca', o + (-15, 66, -14), o + (15, 112, 16), 1)
    x, y, z = h.grid()
    X, Y, Z = x - o[0], y - o[1] - 79, z - o[2] - 1                                  # a closed helm with a keel, and the crown is part of it
    w = 6.4 - .10 * np.maximum(Y - 1, 0) ** 1.25 - .16 * np.maximum(-Y, 0)
    d = 7.0 + .05 * np.maximum(-Y, 0)
    on = (np.abs(X) < w) & (np.abs(Z) < d) & (Y > -9.5) & (Y < 10) & (np.abs(X) / (w + .01) * .62 + np.maximum(Z, -Z * .8) / d * .72 < 1)
    h.m[on] = ID[K]
    rim = (np.hypot(X / 1.0, Z / 1.1) < 7.9 - .05 * Y) & (np.hypot(X / 1.0, Z / 1.1) > 4.5) & (np.abs(Y - 6.4) < 1.6)
    h.m[rim] = ID[K]
    slit = on & (np.abs(Y - .6 - .10 * np.abs(X)) < .9) & (Z > 1) & (np.abs(X) > .8)
    h.m[slit] = ID[F]
    for i in range(3):                                                             # where it would breathe
        for s in (1, -1):
            h.m[on & (np.abs(X - s * (1.8 + 1.1 * i)) < .5) & (Y < -3) & (Y > -7.5 + i) & (Z > 2)] = 0
    for i, L in enumerate((11, 15, 22, 15, 11)):
        a = math.radians(-76 + 38 * i)
        p = o + P(7.0 * math.sin(a), 85, 1 + 7.2 * math.cos(a))
        h.tube([p, p + P(1.4 * math.sin(a), L * .55, .8 * math.cos(a)), p + P(.2 * math.sin(a), L, -.6 * math.cos(a))], 2.0, .5, K)
    for s in (1, -1):
        p = o + P(5.5 * s, 85, -6)
        h.tube([p, p + P(1.5 * s, 9, -2)], 1.8, .5, K)
    b = v.new('vbraco', o + (-34, 34, -14), o + (34, 84, 34), 2)                        # both arms on one hilt
    hx = o + (0, 52, 22)
    for s in (1, -1):
        b.tube([o + (19 * s, 64, 0), o + (19 * s, 52, 10)], 5.2, 4.8, K)
        b.ball(o + (19.5 * s, 51, 9), (5.2, 5, 5.4), K)
        b.tube([o + (19 * s, 51, 11), hx + (3.5 * s, 4 * s, 0)], 4.8, 3.9, K)
    e = v.new('vbraco_e', hx + (-16, -20, -6), hx + (16, 90, 6), 1)                     # the sword: as long as he is tall, and chipped
    x, y, z = e.grid()
    X, Y, Z = np.abs(x - hx[0]), y - hx[1], np.abs(z - hx[2])
    half = np.where(Y < 76, 5.6 - .018 * (Y - 14) + 1.5 * np.exp(-((Y - 17) / 4) ** 2), 4.5 * np.clip((88 - Y) / 12, 0, 1))
    nick = (N3(x * 0, y, z * 0, 3.0) > .66) * 1.3
    on = (Y > 13) & (Y < 88) & (X < half - nick * (Y < 74)) & (Z < 2.6 * (1 - .55 * X / (half + .01)))
    e.m[on] = ID[K]
    e.m[on & (X < 1.0) & (Y > 18) & (Y < 66)] = 0                                     # the fuller is open: light comes through it
    e.m[(X < .9) & (Z < .9) & (Y > 18) & (Y < 66)] = ID[F]
    e.m[(Y > -14) & (Y < 13) & (np.hypot(X, Z) < 1.9 + .3 * np.sin(Y * 1.6))] = ID[K]
    e.m[(np.hypot(X, Y + 15.5) < 3.6) & (Z < 2.4)] = ID[K]
    e.m[(X < 14) & (np.abs(Y - 13 + .012 * X ** 2) < 2.3 - .09 * X) & (Z < 2.4)] = ID[K]
    b = v.new('vcapa', o + (-38, 0, -44), o + (38, 74, -4), 2)
    x, y, z = b.grid()
    X, Y, Z = x - o[0], y, z - o[2]
    u = np.clip((70 - Y) / 66, 0, 1)
    bot = 3 + 15 * N3(x, y * 0, z * 0, 4.0) ** 1.5 + 6 * np.abs(np.sin(X * .21 + 1))
    on = (np.abs(X) < 15 + 17 * u ** .8) & (np.abs(Z + 10 + 19 * u ** 1.2 + 2.4 * np.sin(X * .34 + u)) < 2.0) & (Y > bot) & (Y < 71)
    on &= ~((N3(x, y, z * 0, 4.5) > .70) & (u > .45))                                 # it has been through fire
    b.m[on] = ID[K]
    for xx, i in GENTE:
        c = P(xx, 0, 40)
        b = v.new('gente%d' % i, c - (12, 0, 12), c + (12, 32, 12), 1)
        bx(b, c + (0, 25, 0), (3.6, 3.9, 3.6))
        bx(b, c + (0, 15.5, 0), (4, 5.6, 2.2))
        bx(b, c + (-2.2, 5, 1.2), (1.7, 5, 1.7))
        bx(b, c + (2.2, 5, -1.2), (1.7, 5, 1.7))
        if i == 2:
            bx(b, c + (0, 27, 0), (5.4, .9, 5.4)); bx(b, c + (0, 30, 0), (2.4, 2, 2.4))           # one had a hat
        bx(b, c + (-5.4, 15.5, .6), (1.5, 5.4, 1.7))
        a = v.new('arma%d' % i, c + (0, 4, -6), c + (14, 46, 20), 1)
        bx(a, c + (5.5, 18, 3.5), (1.5, 1.8, 4.8))
        if i == 0:
            bx(a, c + (5.5, 27, 8), (1.1, 11, .6)); bx(a, c + (5.5, 17.5, 8), (2.8, .8, .8))
        elif i == 1:
            bx(a, c + (5.5, 24, 8), (.6, 18, .6)); bx(a, c + (5.5, 38, 9.5), (.7, 4, 3))
        elif i == 2:
            bx(a, c + (5.5, 23, 8), (.7, 15, .7)); bx(a, c + (5.5, 39, 8), (2, 2, 2))
        else:
            bx(a, c + (5.5, 19, 9), (4.5, 6.5, .8))


def pieces():
    v = Pecas()
    for f in (eye, iris, lids, seal, rings, chains, tentacles, trunk, jaws, little, hands, arms, other, stones, ooze, memory):
        f(v)
    return v


# ------------------------------------------------------------------------------------------------ where it waits
def abyss(wide=88, high=40, seed=17):
    """What is left of a round hall built round it, so that it could not see out. It saw the walls come down."""
    from fim import fl
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2
    ang = lambda x, z: np.degrees(np.arctan2(x, -z))                                # 0 = behind it

    def top(x, z):
        a = ang(x, z)
        t = 27 - 15 * np.clip((np.abs(a) - 78) / 50, 0, 1) + 6 * (n(np.floor(a / 3), 0 * a, 0 * a, 2.6) - .5) - 9 * (n(np.floor(a / 2), 0 * a + 9, 0 * a, 5.0) > .66)
        return np.where(np.abs(a) > 128, 0, np.floor(t))

    def wall(x, y, z):
        X, Z, Y = fl(x) + .5, fl(z) + .5, y
        r, a = np.hypot(X, Z), ang(X, Z)
        pil = np.abs((a + 9) % 18 - 9) < 2.1                                         # ribs of the wall
        nich = (np.abs((a) % 18 - 9) < 4.3) & (Y > 7) & (Y < 17 - .22 * (np.abs(a % 18 - 9)) ** 2)
        cor = (np.abs(Y - 20.5) < 1.1) | (np.abs(Y - 5.5) < .6)
        return (r > 25.5 - 1.0 * pil - .9 * cor + 1.6 * nich) & (r < 29.0) & (Y < top(X, Z))

    def skin(x, y, z):
        X, Z = fl(x) + .5, fl(z) + .5
        a = ang(X, Z)
        pil = np.abs((a + 9) % 18 - 9) < 2.1
        cor = (np.abs(y - 20.5) < 1.1) | (np.abs(y - 5.5) < .6)
        q = n(x, y, z, 3.0)
        return np.where(cor, ID['dtile'], np.where(pil, ID['deep'], np.where(q > .62, ID['obsi'], np.where(q < .30, ID['dtile'], ID['deep']))))
    v.where((-31, 0, -31), (31, high - 1, 31), wall, skin, lambda x, y, z: .5 * (n(x, y, z, 4.0) - .5))
    v.where((-h, 0, -h), (h, 3, h), lambda x, y, z: (y < 2) & (np.hypot(x, z) > 30) & (np.hypot(x, z) < h - 1), 'deep')
    g = np.random.default_rng(seed)
    for k in range(46):                                                            # the wall, where it is no longer
        a, d, s = g.uniform(0, 6.28), g.uniform(19, 38), g.uniform(.5, 1.9)
        x, z = d * math.sin(a), d * math.cos(a)
        if z > 0 and abs(x) < 12 or 23.5 < d < 30 and z < 6:
            continue
        v.ball((x, 2, z), (s, s * .8, s), 'deep' if k % 3 else 'dtile', .2, rough=.5)
    for x, z, w, H in ((-35, -24, 3.2, 34), (37, -20, 2.8, 30), (-12, -39, 3, 36), (16, -40, 2.6, 30), (-38, 6, 2.4, 20), (39, 8, 2.2, 15)):
        v.where((x - 5, 0, z - 5), (x + 5, H + 4, z + 5), lambda X, Y, Z: (np.hypot(fl(X) + .5 - x, fl(Z) + .5 - z) < w - .02 * Y) & (Y < H + 4 * (n(fl(X), Y * 0, fl(Z), 1.5) - .5)), 'obsi', .4)
    for x, y, z in ANCORAS:                                                         # the irons of the chains
        if y > 40:
            v.ball((x / 16 * 1.04, y / 16, z / 16 * 1.04), 2.0, 'obsi', .8)
        else:
            v.ball((x / 16, 2.2, z / 16), (1.7, 1.5, 1.7), 'obsi', .8)
    return v


ANCORAS = (P(-318, 12, 176), P(318, 12, 176), P(318, 250, -205), P(-318, 250, -205))      # the far ends: two in the ground before it, two high on the wall behind


if __name__ == '__main__':
    from PIL import Image
    from cavaleiro_rig import blur
    use()
    tex = textures()
    if sys.argv[2] == 'tudo':
        v = pieces()
        from ultimos_rig import seen
        tot = {n: len(seen(p)) for n, p in v.parts.items()}
        print(sum(tot.values()), tot)
        sys.exit()
    v = Pecas()
    groups = {'olho': (eye, iris), 'aberto': (eye, iris), 'pal': (lids,), 'selo': (seal,), 'anel': (rings,), 'corr': (chains,), 'ten': (tentacles,), 'tronco': (trunk,), 'man': (jaws,), 'olhinho': (little,), 'palma': (hands,), 'braco': (arms,), 'vulto': (other,), 'solta': (stones,), 'poca': (ooze,), 'mem': (memory,)}
    for g in sys.argv[2].split(','):
        for f in groups[g]:
            f(v)
    big = Vol(20, 16, 1)
    dark = np.zeros(big.n, np.float32)
    for n, p in v.parts.items():
        if 'aberto' in sys.argv[2] and n.startswith(('cap', 'iris')):
            continue
        m, l = (np.repeat(np.repeat(np.repeat(q, p.px, 0), p.px, 1), p.px, 2) for q in (p.m, p.l))
        o = (p.o + (160, 0, 160)).astype(int)
        sl = tuple(slice(a, a + k) for a, k in zip(o, m.shape))
        on = m > 0
        big.m[sl][on], big.l[sl][on] = m[on], l[on]
    from covil_vol import preview
    args = [float(q) for q in sys.argv[3:6]]
    at = np.argwhere(big.m > 0)
    lo, hi = at.min(0) + big.o, at.max(0) + big.o
    os.makedirs(sys.argv[1], exist_ok=True)
    look, size = (lo + hi) / 2, np.linalg.norm(hi - lo)
    out = Image.new('RGB', (1500, 750))
    for i, (ya, pi) in enumerate(((args[0], args[1]), (args[0] + 150, args[1])) if args else ((20, 8), (205, 12))):
        out.paste(preview(big, tex, ya, pi, 750, 750, zoom=args[2] if args else 800 / size, look=tuple(look), bg=(74, 78, 92)), (750 * i, 0))
    out.save(os.path.join(sys.argv[1], 'az_' + sys.argv[2].replace(',', '_') + '.png'))
    print('voxels', len(at), lo, hi)
