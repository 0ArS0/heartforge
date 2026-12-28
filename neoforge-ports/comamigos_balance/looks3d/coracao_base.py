"""What the taken hearts are made with (coracoes.py holds the hearts): palettes, sculpting tools, and the painter.
Space: 32 units a side, y up, front = +z, origin in the middle of the floor; voxels of half a unit."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol as cv  # noqa: E402
from covil_vol import DIRS, Vol  # noqa: E402

# seven tones, dark to bright. No pink: the race's look has none (what is pink in an icon is violet or cream here)
RAMPS = {
    'meat': '#240406 #3c070b #590c12 #7a141a #9c1f22 #ba302b #d44a38',
    'vein': '#220408 #3d0a12 #5c111c #7d1b28 #9c2a35 #b94646 #d2715f',
    'cape': '#0d0818 #171029 #22183c #30224f #403063 #54427a #6d5a94',
    'gold': '#3a2208 #5e3a0e #875716 #b17b22 #d6a336 #efc95c #fbe89a',
    'bone': '#4a4238 #6d6254 #928571 #b5a890 #d2c8b2 #e8e1d0 #f8f4ea',
    'coal': '#0c0c0e #161619 #212125 #2f2f34 #404046 #55555c #707078',
    'ash': '#1d1c20 #2f2e33 #45434a #5f5d65 #7b7981 #99979e #b8b6bb',
    'rock': '#110d12 #1d171e #2c242c #3e343d #524650 #6a5c66 #877884',
    'fire': '#a42a08 #cc420a #ec6410 #fb8a1c #ffb032 #ffd45c #fff2a8',
    'deep': '#0e0a26 #181138 #241a4e #322566 #42337e #564596 #7060ae',
    'arm': '#221040 #35195e #4b257c #643598 #7f4ab2 #9b66c8 #ba8cdc',
    'cup': '#4c3a78 #6a5498 #8a74b6 #a894cc #c4b4de #dcd0ec #f0e8f8',
    'brass': '#2c1a0a #4a2d10 #6d4418 #925f22 #b67e32 #d3a04c #ecc87c',
    'iron': '#1a1614 #2b2521 #3f3731 #574c44 #72655a #908275 #b0a294',
    'glass': '#0a4a8a #0e6cb8 #1a92dc #3cb8f2 #74d6fc #b4ecff #ecfcff',
    'leafd': '#0c2408 #14360c #1d4a11 #286018 #357720 #458f2a #59a838',
    'leaf': '#1a3e0a #285a0e #397614 #4c921c #63ae28 #80c83c #a4de60',
    'wood': '#251608 #3a240f #523618 #6c4a24 #876132 #a37a44 #be965c',
    'petal': '#8a7a58 #a99a76 #c8ba96 #e0d5b6 #f0e8d0 #f8f4e4 #fffdf4',
    'pit': '#050407 #08060b #0b090f #0f0c14 #13101a #181420 #1e1927',
    'eye': '#5a1a9a #7426c4 #9138e6 #ac58fa #c684ff #deb2ff #f6e6ff',
    'seam': '#2c1470 #3a19a0 #4a1fd0 #6232ea #7a45ff #a88aff #e4dcff',

    'blood': '#1c0407 #30070b #480b10 #631016 #7e181d #982427 #b03632', 'horn': '#1e1512 #33251f #4b382f #665044 #836b5b #a28a78 #c4ae9a',
    'lava': '#8a2204 #b83806 #e0560a #f87a14 #ffa22c #ffc850 #ffeb98', 'pelt': '#1a100c #2b1c15 #3f2b21 #563d30 #6f5242 #8a6a57 #a88874',
    'gash': '#3c0406 #60080a #8a0e10 #b41a18 #d62c24 #ea4a38 #f47458', 'silver': '#3a3e48 #5a606e #7e8696 #a2aaba #c4cad6 #e0e5ec #fafcff',
    'snow': '#46506e #66729a #8a98bc #adb9d6 #ccd5e8 #e6ecf6 #ffffff', 'ice': '#0c3e8a #1258b8 #1e78dc #3c9cf2 #66befc #9cdcff #dcf6ff',
    'sand': '#3e2a14 #5e4322 #826234 #a6834a #c6a466 #dfc48a #f4e2b4', 'lapis': '#081a3c #0e2a5c #163e80 #2056a4 #3272c4 #5494de #86b8f0',
    'jade': '#043a1c #07582b #0c7a3c #18a052 #34c46e #6ce09a #b6f6cc', 'ember': '#1e0906 #35100a #521a0f #712616 #8f3520 #aa4a30 #c46648',
    'black': '#08080b #101014 #19191f #24242c #32323c #454551 #5e5e6c', 'smoke': '#5a6078 #7a829c #9aa2bc #b8c0d6 #d2d8e8 #e8ecf6 #ffffff',
    'bonew': '#3c2a18 #5c432a #806142 #a48460 #c6a784 #e2caa8 #f8e8ce', 'ecto': '#14600a #228a10 #38b41c #58d634 #84f05c #b4fc92 #e4ffd0',
    'teal': '#04242c #083842 #0e505c #166c7a #268a98 #46aab4 #7accd0', 'aqua': '#0a5a80 #1080ac #1ea6d4 #40c8f0 #74e0fc #a8f0ff #e2fcff',
    'clay': '#30120e #4c2019 #6c3226 #8c4837 #aa624e #c68069 #e0a48a', 'amber': '#6a3c04 #945a06 #be7e0c #e2a41c #f8c63c #ffe070 #fff6b8',
    'rot': '#12160c #1f2616 #303a22 #445230 #5c6e42 #788c58 #98ac74', 'moss': '#142408 #22380e #345216 #4a7020 #64902e #82b044 #a6d066',
    'dusk': '#0a0414 #140922 #210f36 #30184e #422468 #583484 #7249a2', 'violet': '#3c0e86 #5418b2 #6e28d8 #8a42f4 #a868ff #c898ff #ecdcff',
    'frost': '#123a66 #1c5690 #2c78b8 #469ad8 #70baee #a4d8fa #e0f4ff', 'navy': '#080e28 #0f183e #182456 #223370 #30468c #4660aa #6482c8',
    'stone': '#2c2218 #443626 #604d38 #7e684e #9c8668 #baa586 #d8c6a8', 'bronze': '#2c1204 #482008 #68320e #8a4816 #aa6222 #c88036 #e2a45a',
    'endb': '#4c3a24 #6e583a #928056 #b6a676 #d4c898 #ecE2ba #fffade', 'steel': '#16161a #26262c #3a3a42 #52525c #6e6e7a #90909c #b8b8c4',
    'hot': '#5c0a04 #8a1406 #b8240a #de4012 #f8661e #ff9640 #ffd08c', 'plum': '#120a26 #1e123e #2e1c5a #402a78 #563c96 #7054b2 #9076cc',
    'red': '#26040a #44080e #660d12 #8a1416 #ae1e1c #cc332a #e4553c', 'rust': '#1e0f08 #32190d #4a2716 #653822 #804b30 #9c6443 #ba825e',
    'sea': '#06182c #0a2846 #103c64 #185484 #266ea4 #3e8cc0 #66aeda', 'cyan': '#046066 #088890 #10b2b6 #24d6d4 #5cf0e8 #9cfcf4 #e0fffc',
    'pump': '#3c1402 #602404 #883808 #b2500c #d46a14 #ee8a28 #fcb04e', 'vine': '#101c06 #1c300a #2c4a10 #3e6618 #548422 #6ea432 #90c44c',
    'indigo': '#1c1a5c #2c2a82 #403eaa #5a58cc #7876e2 #9a9af0 #c4c6fa', 'maroon': '#12060a #220a0f #351118 #4b1922 #62242c #7a3238 #96484a',
    'pale': '#30507c #486ea0 #6890c0 #8cb0d8 #b0cdea #d2e5f6 #f4fbff', 'obs': '#06030c #0d0718 #160c26 #211337 #2f1c4c #402a64 #563c80',
    'orchid': '#1e0e34 #321a54 #4a2a78 #66409c #845cbc #a47ed8 #c8a8f0', 'coral': '#4c0c10 #741820 #9e2a30 #c44444 #de6458 #f08a74 #fcb49a',
    'scale': '#042422 #083a36 #0e544e #167068 #249084 #40b0a0 #6cd0be', 'fin': '#4a4404 #706808 #988e12 #beb424 #dcd444 #f0ec74 #fcfab0',
    'kelp': '#06301c #0c4a2a #14663c #208450 #34a468 #54c284 #84deaa', 'sun': '#5a2c04 #84480a #ae6a10 #d48e1a #f0b22c #fcd050 #ffec94',
    'plume': '#4c0a04 #7a1606 #a82a08 #d2460c #ee6a16 #fc9428 #ffc04c', 'shell': '#46382c #665442 #88725a #a89276 #c4b094 #dccdb4 #f2e8d6',
}
MATS = [''] + list(RAMPS)
ID = {m: i for i, m in enumerate(MATS)}
ids = lambda s: {ID[m] for m in s.split()}
SHINE = ids('fire glass eye seam lava ice ecto aqua amber violet hot cyan jade')
WET = ids('meat vein deep arm cup blood gash red teal sea clay dusk plum orchid navy rot maroon indigo scale kelp coral black pump')
METAL = ids('gold brass iron silver steel bronze rust sun')
ROCK = ids('rock ash coal bone stone obs shell bonew endb sand horn')
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
TABLE = np.array([[(0, 0, 0)] * 7] + [[hx(c) for c in RAMPS[m].split()] for m in MATS[1:]])
cv.ID.clear()
cv.ID.update(ID)                                                         # Vol paints by these names while this module is in use
N, UNIT = 64, 0.5                                                        # voxels a side, and the size of one in units of the drawing
ALL = ((-16, -1, -16), (16, 32, 16))
unit = lambda a: np.array(a, float) / (np.linalg.norm(a) or 1)


# ------------------------------------------------------------------------------------------------ sculpting
def fresh(seed):
    return Vol(4, 4, 1, scale=2.0, seed=seed)


def grid(v):
    q = (np.arange(N) + 0.5) * UNIT
    return np.meshgrid(q - 16, q, q - 16, indexing='ij')


def bare(v, deep=1):
    """The outermost voxels, open to the air."""
    f = v.m > 0
    core = f.copy()
    for _ in range(deep):
        c = core.copy()
        for ax in range(3):
            for d in (1, -1):
                core &= np.roll(c, d, ax)
    return f & ~core


def relief(v, g, deep=1, mats=None, dark=0.8):
    """Furrows: takes the skin off where g(x, y, z) is true."""
    mk = g(*grid(v)) & bare(v, deep)
    if mats:
        mk &= np.isin(v.m, [ID[m] for m in mats])
    v.m[mk] = 0
    v.l[bare(v) & g(*grid(v))] -= dark


def front(v, x, y, back=False):
    """Depth of the surface at (x, y), seen from the front."""
    i, j = int((x + 16) / UNIT), int(y / UNIT)
    if not (0 <= i < N and 0 <= j < N):
        return None
    c = np.flatnonzero(v.m[i, j])
    return None if not len(c) else (c[0 if back else -1] + 0.5) * UNIT - 16


def cling(v, pts, r0, r1, mat, lvl=(1.0, 1.6), back=False, sink=0.35, rings=0):
    """A cord that follows the surface along a line drawn on the front (or on the back)."""
    C, _ = cv.spline([(x, y, 0) for x, y in pts], 0.7)
    out = []
    for x, y, _ in C:
        z = front(v, x, y, back)
        if z is not None:
            out.append((x, y, z + (sink * r0 if back else -sink * r0)))
    if len(out) > 2:
        z = np.array([p[2] for p in out])
        z = np.pad(z, 6, mode='edge')
        z = (np.min if back else np.max)(np.lib.stride_tricks.sliding_window_view(z, 5), -1)     # it lies over what sticks out, never dives between
        z = np.convolve(z, np.ones(9) / 9, 'valid')
        v.tube([(p[0], p[1], q) for p, q in zip(out, z)][::2] + [(out[-1][0], out[-1][1], z[-1])], r0, r1, mat, lvl, rings=rings, depth=0.8)


def paint(v, lo, hi, f, mat, lvl=0.0):
    """Repaint what is already there, never adding to the shape."""
    b = v._box(lo, hi)
    sl, g = b
    mk = f(*g) & (v.m[sl] > 0)
    v.put(sl, mk, mat, lvl(*g) if callable(lvl) else lvl)


def way(pts, w, front=0.5):
    """Near a broken line drawn on the front."""
    def f(x, y, z):
        d = np.full(np.shape(x), 99.0)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = (bx - ax) ** 2 + (by - ay) ** 2 or 1
            t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L, 0, 1)
            d = np.minimum(d, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
        return (d < w) & (z > front)
    return f


def arc(cx, cy, r, a0=0, a1=360, n=16, ry=None):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + (ry or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _skin(v):
    f = v.m > 0
    return f & ~np.roll(f, -1, 2)


def surface(v, a, y, zk=0.8):
    d = np.array((math.cos(a), 0, math.sin(a) * zk))
    q = 16.0
    while q > 1:
        i = tuple(np.clip(np.floor((d * q + (0, y, 0) - v.o) / v.s).astype(int), 0, N - 1))
        if v.m[i]:
            return d, d * q + (0, y, 0)
        q -= 0.5
    return d, None

def halo(v, draw, dark=1.1, r=1):
    """Draws, and leaves a line of shadow around what was drawn, so that it stands off what is under it."""
    m, l = v.m.copy(), v.l.copy()
    draw()
    new = (v.m != m) | (v.l != l)
    d = new.copy()
    for _ in range(r):
        d |= np.any([np.roll(d, s, a) for a in range(3) for s in (1, -1)], 0)
    v.l[d & ~new & (v.m > 0)] -= dark


def cord(v, pts, R, mat, lvl=0.0, step=0.36, over=True):
    """Anything long and round. R = (first, last) or R(t); lvl may be f(t, ox, oy, oz), the o's pointing out from the axis."""
    C, T = cv.spline(pts, step)
    if not callable(R):
        r0, r1 = R
        R = lambda t: r0 + (r1 - r0) * t
    rs = np.array([max(0.28, R(t)) for t in T])
    b = v._box(C.min(0) - rs.max() - 1, C.max(0) + rs.max() + 1)
    if b is None:
        return
    sl, g = b
    lo = np.array([q.flat[0] for q in g])
    best, who, off = np.full(g[0].shape, 9.0), np.zeros(g[0].shape), np.zeros((3,) + g[0].shape)
    for c, t, r in zip(C, T, rs):
        k0 = np.maximum(0, np.floor((c - r - UNIT - lo) / UNIT).astype(int))
        k1 = np.minimum(best.shape, np.ceil((c + r + UNIT - lo) / UNIT).astype(int) + 1)
        if (k1 <= k0).any():
            continue
        q = tuple(slice(i, j) for i, j in zip(k0, k1))
        o = [(g[a][q] - c[a]) / r for a in range(3)]
        d = np.sqrt(o[0] ** 2 + o[1] ** 2 + o[2] ** 2)
        w = d < best[q]
        best[q][w], who[q][w] = d[w], t
        for a in range(3):
            off[a][q][w] = o[a][w]
    v.put(sl, best <= 1, mat, lvl(who, *off) if callable(lvl) else lvl, over)


def pipe(v, pts, r0, r1, mat, lvl=(-0.6, 0.9), rings=0):
    """A vessel cut open: ringed, rolled lip, dark inside."""
    n = max(2, int(np.linalg.norm(np.diff(np.array(pts, float), axis=0), axis=1).sum() / 1.5))
    cord(v, pts, lambda t: (r0 + (r1 - r0) * t) * (1 + 0.05 * math.sin(t * n * 6.28)) + 0.32 * (t > 0.90), mat,
         lambda t, x, y, z: lvl[0] + (lvl[1] - lvl[0]) * t + 0.5 * np.sin(t * n * 6.28) + 0.9 * (t > 0.90))
    C, _ = cv.spline(pts, 0.3)
    e = C[-1]
    d = unit(e - C[-6])
    along = lambda x, y, z: (x - e[0]) * d[0] + (y - e[1]) * d[1] + (z - e[2]) * d[2]
    off = lambda x, y, z: np.sqrt(np.maximum(0, (x - e[0]) ** 2 + (y - e[1]) ** 2 + (z - e[2]) ** 2 - along(x, y, z) ** 2))
    lo, hi = e - r1 * 2.4 - 1, e + r1 * 2.4 + 1
    v.cut(lo, hi, lambda x, y, z: (along(x, y, z) > 0.4) & (along(x, y, z) < 2.4) & (off(x, y, z) < r1 + 0.8))
    v.cut(lo, hi, lambda x, y, z: (along(x, y, z) > -0.9) & (off(x, y, z) < r1 * 0.66))
    if r1 > 1.2:
        paint(v, lo, hi, lambda x, y, z: (along(x, y, z) < -0.8) & (along(x, y, z) > -1.8) & (off(x, y, z) < r1 * 0.66), 'pit', -2)


def muscle(v, mat, fibre=1.0, pipes=None, veins=None, ears=True):
    """The lopsided shape of a real heart: two chambers above, the point down and to one side; its great vessels on top, bundles of
    muscle wound around it, the ears of the upper chambers, and the coronaries that branch over it."""
    warp = lambda x, y, z: (x * np.where(z > 0, 0.80, -0.80) + y * 0.52 + 0.35 * np.abs(z) + 3.2 * v.noise(x, y, z, 6)) * 1.9
    grain = lambda x, y, z: fibre * (0.8 * np.sin(warp(x, y, z)) + 0.5 * np.sin(warp(x, y, z) * 2.7 + 1.3))
    f = lambda x, y, z: (((x + 5.0) / 6.2) ** 2 + ((y - 18.2) / 6.2) ** 2 + (z / 5.6) ** 2 < 1) | (((x - 5.2) / 5.8) ** 2 + ((y - 17.6) / 5.8) ** 2 + (z / 5.4) ** 2 < 1) \
        | ((y > 1.2) & (y < 19) & (((x - 2.6 + 0.16 * y) / (1.2 + 0.62 * np.clip(y - 1, 0, 99) ** 0.93 + 1e-6).clip(0.1, 10.6)) ** 2 + (z / (1.4 + 0.42 * np.clip(y - 1, 0, 99) ** 0.92).clip(0.1, 6.4)) ** 2 < 1))
    v.where((-14, 0, -9), (14, 27, 9), f, mat, grain)
    if fibre > 0.3:
        relief(v, lambda x, y, z: np.sin(warp(x, y, z)) < -0.72, 1, None, 0.9)
        if ears:
            for s, y in ((1, 20.6), (-1, 21.2)):
                v.ball((8.0 * s, y, 1.8), (3.5, 2.5, 3.6), mat, 0.4, rough=0.35)
                v.ball((5.4 * s, y + 0.8, 3.8), (2.6, 1.9, 2.0), mat, 0.6, rough=0.35)
            relief(v, lambda x, y, z: (y > 17.8) & (np.abs(x) > 3.4) & (np.sin((np.abs(x) * 0.5 - y) * 3.1 + 2 * v.noise(x, y, z, 3)) < -0.66), 1, None, 1.0)
    if pipes:
        a = pipes
        pipe(v, [(6.6, 20, -1.6), (9.4, 23.0, -1.8), (12.6, 24.0, -1.8)], 1.5, 1.25, a)      # the veins from the lungs, behind
        pipe(v, [(-6.6, 20, -2.6), (-10.0, 22.6, -2.8), (-12.6, 22.8, -2.8)], 1.5, 1.25, a)
        cord(v, [(-1.6, 19, -0.5), (-2.6, 24.6, -0.8), (0.8, 27.8, -1.2), (4.8, 25.6, -2.2), (5.2, 21, -3)], (2.7, 2.1), a, lambda t, x, y, z: 0.3 + 0.6 * np.sin(t * 60))
        for p in ([(-1.6, 26, -0.8), (-2.4, 28.6, -0.7), (-3.4, 30.8, -0.6)], [(0.6, 27, -1.2), (0.8, 29.4, -1.2), (0.5, 31.2, -1.2)], [(3.0, 26.4, -1.6), (4.0, 28.8, -1.6), (5.2, 30.6, -1.4)]):
            pipe(v, p, 1.15, 0.95, a)
        halo(v, lambda: pipe(v, [(2.0, 19, 1.8), (3.6, 23.4, 2.4), (6.4, 25.4, 2.2), (9.6, 26.6, 1.2)], 2.3, 1.75, a))
        halo(v, lambda: pipe(v, [(-6.6, 20, -0.4), (-7.4, 24.6, -0.6), (-7.2, 28.6, -0.8)], 1.95, 1.6, a))
    if fibre > 0.3 and veins != '':
        w = veins or mat
        for back in (False, True):
            s = -1 if back else 1
            tree = lambda: [cling(v, [(q * s + 1, y) for q, y in pts], a, b, w, (1.8, 2.4), back) for a, b, pts in (
                (0.80, 0.40, ((0.2, 18), (-1.4, 14), (-0.6, 9), (1.0, 4.4), (1.2, 1.8))),
                (0.55, 0.30, ((-1.4, 14.6), (-4.0, 12.6), (-5.4, 9.0), (-4.6, 6.2))), (0.55, 0.30, ((-1.2, 11.6), (1.8, 10.2), (4.0, 7.0))),
                (0.62, 0.30, ((-0.8, 16.0), (3.6, 14.6), (7.0, 11.8), (7.2, 8.4))), (0.62, 0.30, ((0.2, 17.4), (-4.2, 16.6), (-8.0, 14.4), (-9.0, 11.6))),
                (0.45, 0.28, ((3.6, 14.6), (4.4, 11.6), (5.6, 9.6))), (0.45, 0.28, ((-4.2, 16.6), (-6.4, 13.4))), (0.45, 0.28, ((-0.6, 8.6), (-2.4, 6.6), (-2.6, 4.6))))]
            halo(v, tree, 1.3)
    return v


def rune(v, lines, mat, w=0.62, lvl=1.0, sink=False):
    """Drawn on the front, carved if sink. What burns gets a dim border and a bright core."""
    burn = ID[mat] in SHINE
    for pts in lines:
        for k in (1.7, 1.2) if sink else ():
            v.m[_skin(v) & way(pts, w * k)(*grid(v))] = 0
    if burn:
        for pts in lines:
            paint(v, *ALL, way(pts, w * 1.55), mat, lvl - 2.6)
        for pts in lines:
            paint(v, *ALL, way(pts, w), mat, lvl - 0.4)
    for pts in lines:
        paint(v, *ALL, way(pts, w * (0.5 if burn else 1.0)), mat, lvl + (1.0 if burn else 0))


def leaf(v, a, tip, side, w, mat, lvl=0.0, bend=0.0, th=0.5, ribs=2.6, prof=None, mid=1.0, over=True, notch=0.0):
    """Leaf, petal, feather, fin or rag: flat, pointed, with a midrib and ribs slanting to the tip. bend lifts its middle along the normal."""
    a, tip = np.array(a, float), np.array(tip, float)
    L = np.linalg.norm(tip - a)
    d = (tip - a) / L
    s = np.array(side, float)
    s = unit(s - d * (s @ d))
    n = np.cross(d, s)
    pad = w + abs(bend) + 1
    b = v._box(np.minimum(a, tip) - pad, np.maximum(a, tip) + pad)
    if b is None:
        return
    sl, g = b
    q = [g[i] - a[i] for i in range(3)]
    dot = lambda e: q[0] * e[0] + q[1] * e[1] + q[2] * e[2]
    t, u = dot(d) / L, dot(s) / w
    h = dot(n) - bend * np.sin(np.pi * np.clip(t, 0, 1)) + 0.35 * w * u * u * np.sign(bend or 1)
    k = np.clip(t, 0, 1)
    p = prof(k) if prof else np.sin(np.pi * k ** 0.75) ** 0.8
    if notch:
        p = p * (1 - notch * (np.sin((t * L - np.abs(u) * w) * ribs) > 0.7))
    au = np.abs(u)
    lv = lvl - 0.9 + 1.7 * k - 0.6 * au + mid * 1.3 * (au < 0.32 / w + 0.02) - 0.9 * (np.sin((t * L - au * w * 0.9) * ribs) > 0.5) * (au > 0.12)
    v.put(sl, (t >= 0) & (t <= 1) & (au < np.maximum(p, 0.05)) & (np.abs(h) < th), mat, lv, over)


def crystal(v, a, d, L, r, mat, lvl=0.0, cut=0.42):
    """Six-sided, pointed, every face with its own light and a bright edge between them."""
    a, d = np.array(a, float), unit(d)
    e = unit(np.cross(d, (0.3, 0.2, 1.0) if abs(d[2]) < 0.9 else (0, 1, 0)))
    w = np.cross(d, e)
    b = v._box(np.minimum(a, a + d * L) - r - 1, np.maximum(a, a + d * L) + r + 1)
    if b is None:
        return
    sl, g = b
    q = [g[i] - a[i] for i in range(3)]
    dot = lambda k: q[0] * k[0] + q[1] * k[1] + q[2] * k[2]
    t = dot(d) / L
    dirs = [e * math.cos(k * math.pi / 3) + w * math.sin(k * math.pi / 3) for k in range(6)]
    P = np.stack([dot(k) for k in dirs])
    o = np.sort(P, 0)
    tone = np.array([k @ unit((-0.5, 0.6, 0.62)) for k in dirs])
    rr = r * np.clip((1 - t) / cut, 0, 1)
    v.put(sl, (t > 0) & (t < 1) & (o[-1] < np.maximum(rr, 0.3)), mat, lvl - 0.9 + 2.2 * tone[P.argmax(0)] + np.array((0.7, -0.7) * 3)[P.argmax(0)] + 2.0 * (o[-1] - o[-2] < 0.26) + 1.0 * t)


def cluster(v, at, out, L, r, mat, n=3, spread=0.5, lvl=0.0):
    out = unit(out)
    for i in range(n)[::-1]:
        d = out + (v.rng.uniform(-spread, spread, 3) if i else 0)
        k = 1 if i == 0 else v.rng.uniform(0.45, 0.8)
        halo(v, lambda: crystal(v, np.array(at, float) - unit(d) * 0.8, d, L * k, r * (0.55 + 0.45 * k), mat, lvl), 0.8)


def flame(v, x, y, h, mat, r=1.7, lean=1.0, z=1.0, lick=2, lvl=0.0):
    """A bunch of thin tongues twisting up out of one root, the tallest in the middle; dim at the foot, bright at the tips, streaked."""
    n = 3 + 2 * lick
    g = v.rng
    for k in range(n)[::-1]:
        a = 2 * math.pi * k / (n - 1) + 0.6
        o = 0.0 if k == 0 else 0.62 * r
        ox, oz = o * math.cos(a), o * math.sin(a) * 0.8
        t1 = h * (1.0 if k == 0 else g.uniform(0.45, 0.82))
        w = r * (0.52 if k == 0 else g.uniform(0.32, 0.46))
        s = lean * (1 if k % 2 == 0 else -0.7)
        tone = g.uniform(-0.5, 0.4) + lvl
        halo(v, lambda: cord(v, [(x + ox * 0.7, y - 0.6, z + oz), (x + ox + 0.5 * r * s, y + t1 * 0.30, z + oz * 1.1), (x + ox * 1.2 - 0.42 * r * s, y + t1 * 0.62, z + oz), (x + ox * 1.1 + 0.55 * r * s, y + t1, z + oz * 0.8)],
                             lambda t: w * (0.75 + 0.55 * math.sin(math.pi * min(1, 2 * t))) * (1 - t) ** 0.75, mat, lambda t, a, b, c: tone - 0.9 + 2.9 * t + 0.7 * (a < -0.3) - 0.6 * (a > 0.5)), 0.7)


def horn(v, pts, r, mat='horn', tip=0.35, rings=8, lvl=0.0, both=True):
    for s in (1, -1) if both else (1,):
        cord(v, [(x * s, y, z) for x, y, z in pts], lambda t: (r + (tip - r) * t ** 1.15) * (1 + 0.13 * ((t * rings) % 1.0) * (t < 0.86)), mat,
             lambda t, a, b, c: lvl - 0.9 + 2.2 * t + np.where(t < 0.86, 1.2 * ((t * rings) % 1.0) - 1.6 * (((t * rings) % 1.0) < 0.22), 0) + 0.35 * (np.sin(9 * np.arctan2(c, a)) > 0.6))


def ring(v, p, n, R, r, mat, lvl=0.0, along=None, long=0.0):
    """A ring, or a link of chain when stretched by `long` along `along`."""
    p, n = np.array(p, float), unit(n)
    e = unit(along if along is not None else np.cross(n, (0.31, 0.9, 0.2)))
    e = unit(e - n * (e @ n))
    w = np.cross(n, e)
    b = v._box(p - R - long - r - 1, p + R + long + r + 1)
    if b is None:
        return
    sl, g = b
    q = [g[i] - p[i] for i in range(3)]
    dot = lambda k: q[0] * k[0] + q[1] * k[1] + q[2] * k[2]
    a = dot(e)
    a = np.sign(a) * np.maximum(np.abs(a) - long, 0)
    v.put(sl, (np.hypot(a, dot(w)) - R) ** 2 + dot(n) ** 2 < r * r, mat, lvl)


def chain(v, pts, mat='steel', size=1.0, on=False):
    """Links, one flat and one on edge. on = laid over the surface along a line drawn on the front."""
    if on:
        C, _ = cv.spline([(x, y, 0) for x, y in pts], 0.5)
        pts = [(x, y, z + 0.5 * size) for x, y, z in ((x, y, front(v, x, y)) for x, y, _ in C[::4]) if z is not None]
    C, _ = cv.spline(pts, 0.25)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    m0, l0 = v.m.copy(), v.l.copy()
    for i, k in enumerate(np.arange(0.8, d[-1], 1.75 * size)):
        j = int(np.searchsorted(d, k))
        t = unit(C[min(j + 2, len(C) - 1)] - C[max(j - 2, 0)])
        flat = np.array((0.0, 0.0, 1.0))
        ring(v, C[j], flat if i % 2 else np.cross(t, flat), 0.78 * size, 0.42 * size, mat, 1.2 if i % 2 else 0.2, t, 0.62 * size)
    new = (v.m != m0) | (v.l != l0)
    d = np.any([np.roll(new, s, a) for a in range(3) for s in (1, -1)], 0)
    v.l[d & ~new & (v.m > 0)] -= 1.4


def skull(v, p, r, mat='bone', glow=None, jaw=True, crack=1):
    """A head of bone: brow, cheekbones, deep sockets, the hole of the nose, teeth one by one, and the seams of the cranium."""
    x0, y0, z0 = p
    B = ((x0 - 1.3 * r, y0 - 1.5 * r, z0 - 1.1 * r), (x0 + 1.3 * r, y0 + 1.3 * r, z0 + 1.3 * r))
    loc = lambda f: lambda x, y, z: f((x - x0) / r, (y - y0) / r, (z - z0) / r)
    dome = lambda u, w, q: (u ** 2 + ((w - 0.28) / 0.78) ** 2 + (q / 0.95) ** 2 < 1)
    v.where(*B, loc(dome), mat, loc(lambda u, w, q: 0.5 - 1.7 * (np.abs(u - 0.07 * np.sin(w * 22)) < 0.045) * (w > 0.45) - 1.2 * (np.abs(w - 0.62 + 0.25 * u * u - 0.05 * np.sin(u * 20)) < 0.04)))
    v.where(*B, loc(lambda u, w, q: (np.abs(u) < 0.60 + 0.12 * w) & (w > -0.74) & (w < 0.1) & (q < 0.80 - 0.42 * u * u) & (q > -0.3)), mat, 0.1)
    for s in (1, -1):
        v.ball((x0 + 0.62 * r * s, y0 - 0.22 * r, z0 + 0.42 * r), (0.28 * r, 0.17 * r, 0.36 * r), mat, 0.9)
        cord(v, [(x0 + 0.08 * r * s, y0 + 0.16 * r, z0 + 0.86 * r), (x0 + 0.40 * r * s, y0 + 0.31 * r, z0 + 0.84 * r), (x0 + 0.78 * r * s, y0 + 0.16 * r, z0 + 0.50 * r)], (0.15 * r, 0.12 * r), mat, 1.3)
        paint(v, *B, loc(lambda u, w, q: (np.abs(u * s - 0.86) < 0.12) & (np.abs(w - 0.12) < 0.2)), mat, -1.6)
        hole = lambda k: loc(lambda u, w, q: ((u * s - 0.37) / (0.25 * k)) ** 2 + ((w + 0.03 + 0.16 * (u * s - 0.37)) / (0.22 * k)) ** 2 < 1)
        paint(v, (B[0][0], B[0][1], z0 + 0.3 * r), B[1], hole(1.3), mat, -1.8)
        v.cut((B[0][0], B[0][1], z0 + 0.34 * r), B[1], hole(1.0))
        paint(v, (B[0][0], B[0][1], z0 - 0.2 * r), B[1], hole(1.12), 'pit', -2)
        if glow:
            v.ball((x0 + 0.37 * r * s, y0 - 0.04 * r, z0 + 0.40 * r), max(0.62, 0.13 * r), glow, 2.6)
    nose = loc(lambda u, w, q: (np.abs(u) < 0.05 + 0.32 * np.clip(-0.24 - w, 0, 1)) & (w > -0.54) & (w < -0.24))
    v.cut((B[0][0], B[0][1], z0 + 0.5 * r), B[1], nose)
    paint(v, (B[0][0], B[0][1], z0 + 0.2 * r), B[1], nose, 'pit', -2)
    v.where(*B, loc(lambda u, w, q: (np.abs(u) < 0.50) & (w > -1.0) & (w < -0.70) & (q < 0.62 - 0.5 * u * u) & (q > -0.1)), 'pit', -1)     # the dark behind the teeth
    if jaw:
        v.where(*B, loc(lambda u, w, q: (np.abs(u) < 0.56 - 0.3 * np.clip(-1.05 - w, 0, 1)) & (w > -1.32) & (w < -0.98) & (q < 0.72 - 0.5 * u * u) & (q > -0.1)), mat, 0.0)
        for s in (1, -1):
            cord(v, [(x0 + 0.66 * r * s, y0 - 0.35 * r, z0 + 0.1 * r), (x0 + 0.60 * r * s, y0 - 0.8 * r, z0 + 0.2 * r), (x0 + 0.46 * r * s, y0 - 1.12 * r, z0 + 0.4 * r)], (0.12 * r, 0.14 * r), mat, -0.2)
    pit = 1.0 / r                                                          # a tooth is one voxel, and so is the gap
    tooth = lambda u: np.floor((u * r + 0.25) / UNIT).astype(int) % 2 == 0
    v.where(*B, loc(lambda u, w, q: (np.abs(u) < 0.48) & tooth(u) & (w > -0.88) & (w < -0.70) & (q < 0.80 - 0.5 * u * u) & (q > 0.2)), mat, 1.8)
    if jaw:
        v.where(*B, loc(lambda u, w, q: (np.abs(u) < 0.42) & tooth(u + 0.5 * pit) & (w > -1.0) & (w < -0.91) & (q < 0.76 - 0.5 * u * u) & (q > 0.2)), mat, 1.4)
    if crack:
        s = 1 if crack > 0 else -1
        paint(v, *B, lambda x, y, z: way([(x0 + 0.30 * r * s, y0 + 1.02 * r), (x0 + 0.48 * r * s, y0 + 0.74 * r), (x0 + 0.34 * r * s, y0 + 0.56 * r), (x0 + 0.52 * r * s, y0 + 0.36 * r)], 0.24, z0)(x, y, z), mat, -3.0)


def coat(v, mats, n=200, L=(3.4, 5.2), w=(0.7, 1.1), lift=1.1, y=(3, 25), where=None, lvl=(-1.6, 1.8), flow=0.0, r=None):
    """Fur: locks laid over one another from below up, dark at the root and pale at the tip."""
    g = v.rng
    for h in np.sort(g.uniform(*y, n)):
        a = g.uniform(0, 2 * math.pi)
        d, p = surface(v, a, h)
        if p is None or where and not where(*p):
            continue
        side, l, k = np.array((-d[2], 0, d[0])), g.uniform(*L), g.uniform(*w)
        c = side * (g.uniform(-0.9, 0.9) + flow * (1 if d[2] > 0 else -1))
        tone = g.uniform(-0.6, 0.5)
        cord(v, [p - d * 0.3, p + d * lift - (0, l * 0.45, 0) + c * 0.4, p + d * lift * 0.75 - (0, l, 0) + c], lambda t: k * (1 - 0.8 * t), mats[int(g.integers(len(mats)))],
             lambda t, a, b, c: tone + lvl[0] + (lvl[1] - lvl[0]) * t, step=0.5)


def crown(v, y, r, mat, points=7, h=4.0, x=0.0, gem=None, tilt=0.0, zk=0.8, ball=True):
    """Band with a beaded border and set stones; points like leaves, tall and short."""
    Y = lambda q, w: w - tilt * (q - x) - y
    v.where((x - r - 1, y - 6, -r - 1), (x + r + 1, y + 8, r + 1), lambda q, w, e: (lambda R: (R < r) & (R > r - 1.5) & (Y(q, w) > 0) & (Y(q, w) < 3.0))(np.hypot(q - x, e / zk)), mat,
            lambda q, w, e: 0.2 - 1.8 * (np.abs(Y(q, w) - 1.5) < 0.7) + 0.9 * ((np.sin(np.arctan2(e / zk, q - x) * r * 3.2) > 0) & (np.abs(Y(q, w) - 1.5) >= 0.7)))
    for z in (0.1, 2.9):
        v.where((x - r - 1, y - 6, -r - 1), (x + r + 1, y + 8, r + 1), lambda q, w, e: (np.abs(np.hypot(q - x, e / zk) - r) < 0.6) & (np.abs(Y(q, w) - z) < 0.45), mat, 1.6)
    for i in range(points):
        a = 2 * math.pi * i / points + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        q, e = x + (r - 0.7) * c, (r - 0.7) * zk * s
        b, k = y + 2.6 + tilt * (q - x), 1.0 if i % 2 == 0 else 0.62
        leaf(v, (q, b - 0.8, e), (q + 0.7 * c, b + h * k, e + 0.7 * s), (-s, 0, c * zk), 1.7 if k == 1 else 1.2, mat, 0.6, 0.2, 0.62, 0.01, lambda t: (1 - t) ** 0.8 * (0.72 + 0.5 * np.sin(np.pi * t)))
        if ball:
            v.ball((q + 0.7 * c, b + h * k, e + 0.7 * s), 0.72, mat, 1.8)
        if gem and s > -0.3:
            v.ball((x + r * c, y + 1.5 + tilt * r * c, r * zk * s), 0.95 if i else 1.5, gem, 1.0 if i else 1.6)


def eye(v, p, r, iris, slit=True, lid=None, wide=1.0, look=(0, 0)):
    """Lids with folds, a wet ball, an iris of threads, the pupil, and one glint."""
    x, y, z = p
    if lid:
        v.ball((x, y, z - 0.9), (r * 1.62 * wide, r * 1.36, r * 0.82), lid, -0.6)
        for s in (1, -1):
            for k, q in ((1.30, 0.6), (1.62, -0.4)):
                cord(v, [(x - r * k * wide, y - 0.05 * r * s, z - 0.55 * r), (x - r * 0.62 * wide, y + s * r * 0.70 * k, z + 0.32 * r), (x + r * 0.62 * wide, y + s * r * 0.70 * k, z + 0.32 * r), (x + r * k * wide, y - 0.05 * r * s, z - 0.55 * r)], lambda t: 0.62 + 0.5 * math.sin(math.pi * t), lid, q + 0.5)
    v.ball(p, (r * 1.12 * wide, r * 0.92, r * 0.7), 'pit', -2)
    v.ball((x, y, z + 0.5), (r * wide, r * 0.82, r * 0.70), iris, -0.8)
    a, b = x + look[0], y + look[1]
    B = ((x - r * wide, y - r, z - 1), (x + r * wide, y + r, z + r + 1))
    paint(v, *B, lambda q, w, e: np.hypot(q - a, w - b) < 0.70 * r, iris, lambda q, w, e: 1.5 + 1.0 * np.sin(np.arctan2(w - b, q - a) * 11) - 1.4 * np.hypot(q - a, w - b) / r)
    paint(v, *B, lambda q, w, e: np.abs(np.hypot(q - a, w - b) - 0.72 * r) < 0.3, iris, -2.4)
    paint(v, *B, lambda q, w, e: np.abs(q - a) / (0.24 * r) + np.abs(w - b) / (r * 0.78) < 1 if slit else np.hypot(q - a, w - b) < 0.32 * r, 'pit', -2)
    paint(v, *B, lambda q, w, e: np.hypot(q - a + 0.34 * r, w - b - 0.34 * r) < max(0.36, 0.15 * r), 'bone', 3)


def shards(v, mat, n=34, tone=2.0, gap=0.45, joint=None, lvl=0.0, keep=None, seam=0.0):
    """Broken stone: every shard at its own light, furrows between them, or something burning in the joints."""
    c = v.rng.uniform((-13, 0, -9), (13, 30, 9), (n, 3))
    hue = v.rng.uniform(-tone / 2, tone / 2, n)
    near = []

    def cells(x, y, z):
        q = np.stack([np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - e) ** 2) for a, b, e in c])
        s = np.sort(q, 0)
        near[:] = [q.argmin(0)]
        return s[1] - s[0]
    g = grid(v)
    d = cells(*g)
    ok = v.m > 0
    if keep is not None:
        ok &= keep(*g)
    v.m[ok], v.l[ok] = ID[mat], (hue[near[0]] + lvl + 1.0 * (d < gap + 0.7))[ok]
    if joint:
        q = ok & (d < gap)
        v.m[q], v.l[q] = ID[joint], seam
        v.m[q & bare(v)] = 0
        q &= v.m > 0
        v.m[q], v.l[q] = ID[joint], seam + 0.8
    else:
        v.m[ok & (d < gap * 0.7) & bare(v)] = 0


def scales(v, mat, w=2.6, h=2.2, lvl=0.0, where=None):
    """Rows of rounded scales, each with a keel and a dark edge cut under it."""
    def at(x, y, z):
        row = np.floor(y / h)
        a = np.arctan2(z * 1.4, x) * 9 / w + row % 2 * 0.5
        return (a % 1) - 0.5, (y / h) % 1
    edge = lambda x, y, z: (lambda u, t: t < 0.16 + 1.1 * u * u * 2)(*at(x, y, z)) & (where(x, y, z) if where else True)
    relief(v, edge, 1, [mat], 0.6)
    paint(v, *ALL, where or (lambda x, y, z: x == x), mat, lambda x, y, z: (lambda u, t: lvl - 1.6 * edge(x, y, z) + 1.1 * (1 - t) + 0.8 * (np.abs(u) < 0.1) - 0.3)(*at(x, y, z)))


def arm(v, pts, r0, r1, mat, cup=None, turn=1.0, lvl=0.0):
    """A tentacle: ringed skin, spotted, two rows of cups with a hollow in each."""
    rings = np.linalg.norm(np.diff(np.array(pts, float), axis=0), axis=1).sum() / 1.3
    R = lambda t: r1 + (r0 - r1) * (1 - t) ** 0.85
    halo(v, lambda: cord(v, pts, lambda t: R(t) * (1 + 0.05 * math.sin(t * rings * 6.28)), mat, lambda t, x, y, z: lvl - 0.4 + 1.2 * t + 0.6 * np.sin(t * rings * 6.28) + 0.8 * (y > 0.45) - 0.9 * (y < -0.5)))
    if cup:
        C, T = cv.spline(pts, 0.25)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        for i, k in enumerate(np.arange(1.0, d[-1] * 0.94, 1.15)):
            j = int(np.searchsorted(d, k))
            t = unit(C[min(j + 2, len(C) - 1)] - C[max(j - 2, 0)])
            r = R(T[j])
            s = np.cross(t, (0, 0, 1.0)) * turn
            o = unit(np.array((0, 0, 1.0)) + s * (0.75 if i % 2 else -0.05))
            q = C[j] + o * r
            v.ball(q, max(0.5, 0.34 * r), cup, -0.7)
            if r > 1.2:
                v.ball(q + o * 0.45, 0.42, mat, -2.4)


def gear(v, p, r, teeth, d=1.8, mat='brass', turn=0.0, spokes=5):
    """Toothed wheel: rim, spokes with the dark behind them, hub and bolts."""
    x0, y0, z0 = p
    P = lambda x, y: (np.hypot(x - x0, y - y0) / r, np.arctan2(y - y0, x - x0) + turn)
    paint(v, (x0 - 1.6 * r, y0 - 1.6 * r, 0), (x0 + 1.6 * r, y0 + 1.6 * r, z0 + 1), lambda x, y, z: P(x, y)[0] < 1.32, 'pit', 0)

    def f(x, y, z):
        q, a = P(x, y)
        rim = (q > 0.68) & (q < 1.0 + 0.24 * (np.cos(a * teeth) > 0.05))
        return (np.abs(z - z0) < d / 2) & (rim | ((q < 0.7) & (np.abs(((a * spokes / 6.283) % 1) - 0.5) * q * r * 6.283 / spokes < 0.62) & (z < z0 + 0.3)))

    def lv(x, y, z):
        q, a = P(x, y)
        return 0.2 + 1.4 * (np.abs(q - 0.97) < 0.05) - 1.5 * (np.abs(q - 0.84) < 0.05) + 1.0 * ((x0 - x) + (y - y0)) / r + 1.6 * ((np.abs(q - 0.84) < 0.07) & (np.cos(a * teeth) > 0.75))
    halo(v, lambda: v.where((x0 - 1.4 * r, y0 - 1.4 * r, z0 - d), (x0 + 1.4 * r, y0 + 1.4 * r, z0 + d), f, mat, lv))
    v.ball((x0, y0, z0 + 0.3), (0.30 * r, 0.30 * r, 1.1), mat, 1.2)
    v.ball((x0, y0, z0 + 1.0), 0.13 * r + 0.3, 'iron', -1.5)


def bolt(v, x, y, mat, r=0.62, lvl=2.0):
    z = front(v, x, y)
    if z is not None:
        halo(v, lambda: v.ball((x, y, z), r, mat, lvl), 1.6)


def drip(v, x, y, L, r, mat, lvl=0.8):
    """Something thick that runs down the front and hangs in a drop."""
    z = front(v, x, y)
    if z is not None:
        zs = [front(v, x, max(1.0, y - L * k)) for k in (0.35, 0.7)]
        P = [(x, y, z), (x + 0.2, y - L * 0.35, (zs[0] if zs[0] is not None else z) + 0.2), (x, y - L * 0.7, (zs[1] if zs[1] is not None else z - 1) + 0.3)]
        P.append((x, y - L, P[-1][2]))
        halo(v, lambda: (cord(v, P, (r, r * 0.55), mat, lambda t, a, b, c: lvl + 0.8 * t + 0.9 * (a < -0.2)), v.ball(P[-1], (r, r * 1.35, r), mat, lvl + 1.4)))


def folds(v, A, B, th, mat, lvl=0.0, n=5, depth=1.0):
    """Cloth between two lines, falling in folds."""
    m, l = v.m.copy(), v.l.copy()
    v.sheet(A, B, th, mat, lvl, over=True)
    new = (v.m != m) | (v.l != l)
    x, y, z = grid(v)
    c = np.array(A, float).mean(0)
    v.l[new] += (depth * 1.5 * np.sin(np.arctan2(x - 0.3 * c[0], 26 - y) * n * 6))[new]


# ------------------------------------------------------------------------------------------------ painting and seeing


def settle(v):
    """Nothing hangs in the air: what does not touch the heart is taken away."""
    f = v.m > 0
    s = np.zeros_like(f)
    s[28:36, 24:36, 28:36] = True
    s &= f
    n = 0
    while n != (n := int(s.sum())):
        for ax in range(3):
            for d in (1, -1):
                for _ in range(2):
                    s |= np.roll(s, d, ax) & f
    v.lost = int(f.sum()) - n
    v.m[~s] = 0


def _blur(a, r):
    for ax in range(3):
        c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in range(a.ndim)]), axis=ax)
        a = (np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


def colours(v):
    """(material, rgb 0-255) of every voxel. Everything the painter knows: the sun, the dark of the hollows at three sizes, the worn edge,
    the shine of what is wet, polished or cut in facets, the grain of each stuff, and the light that burning parts throw on their neighbours."""
    settle(v)
    m, l = v.m.astype(int), v.l
    f = m > 0
    X, Y, Z = grid(v)
    occ = np.pad(f.astype(np.float32), 8)
    c = (slice(8, -8),) * 3
    b1, b2, b4, b8 = (_blur(occ, r)[c] for r in (1, 2, 4, 7))
    g = np.gradient(_blur(np.pad(b2, 0), 1))
    ln = np.sqrt(sum(q * q for q in g)) + 1e-6
    nx, ny, nz = (-q / ln for q in g)
    sun = nx * -0.46 + ny * 0.66 + nz * 0.60
    rim = np.clip(nx * 0.80 + ny * 0.10 - nz * 0.35, 0, 1) ** 2
    hollow = np.clip(b2 - 0.56, -0.3, 0.5) * 1.5 + np.clip(b4 - 0.50, -0.3, 0.5) * 1.5 + np.clip(b8 - 0.42, -0.2, 0.5) * 0.7
    edge = np.clip(0.60 - b1, 0, 0.4)
    spec = np.clip(nx * -0.36 + ny * 0.55 + nz * 0.76, 0, 1)
    fine, mid = v.noise(X, Y, Z, 0.9) - 0.5, v.noise(X + 9, Y, Z, 2.4) - 0.5
    is_ = lambda s: np.isin(m, list(s))
    L = 1.95 + 1.75 * sun - 3.5 * hollow + 0.72 * l + 1.5 * edge + 0.7 * mid + 0.35 * rim
    wet, metal, rock, hot = is_(WET), is_(METAL), is_(ROCK), is_(SHINE)
    L = np.where(wet, L + 2.6 * spec ** 26 + 0.5 * fine, L)
    L = np.where(metal, L + 2.6 * spec ** 16 + 1.4 * edge - 0.6 + 0.9 * np.clip(rim, 0, 1) + 0.5 * (np.abs(np.sin((X + Y * 0.4) * 5 + 6 * mid)) > 0.93), L)
    crack = np.abs(v.noise(X, Y, Z, 3.4) - 0.5) < 0.022
    L = np.where(rock, L + 1.1 * fine - 1.5 * crack + 0.8 * edge, L)
    L = np.where(hot, 2.35 + 0.80 * l + 0.9 * sun + 1.5 * edge + 0.6 * mid - 0.9 * hollow, L)
    L = np.where(m == ID['pit'], 1.2 + 0.5 * l + 0.8 * sun, L)
    L = np.where(L > 3.6, 3.6 + (L - 3.6) * 0.62, L)                       # the brightest tones are kept for what really shines
    L = np.clip(np.round(L * 2) / 2, 0, 6)
    i = np.floor(L).astype(int)
    t = (L - i)[..., None]
    rgb = TABLE[m, i] * (1 - t) + TABLE[m, np.minimum(i + 1, 6)] * t
    cold = np.clip((2.6 - L) / 2.6, 0, 1)[..., None] * 0.16                # shadows lean to violet, as everything of this race
    rgb = np.where(hot[..., None], rgb, rgb * (1 - cold) + np.array((34, 22, 58)) * cold)
    if hot.any():
        src = np.pad(np.where((hot & bare(v))[..., None], TABLE[m, 4], 0).astype(np.float32), ((8, 8), (8, 8), (8, 8), (0, 0)))
        spill = _blur(_blur(src, 2), 1)[c] * 1.0 + _blur(_blur(src, 5), 2)[c] * 1.3
        add = spill * (0.35 + rgb / 255 * 1.2)
        rgb = np.where(hot[..., None], rgb, rgb + np.clip(add, 0, 95))
    rgb = np.clip(np.round(rgb / 6) * 6, 0, 255)
    rgb[~f] = 0
    return m, rgb.astype(np.uint8)


def sector(k, n):
    """Which voxels belong to slice k of n, seen from the front, clockwise from the top; a seam between them."""
    q = (np.arange(N) + 0.5) * UNIT
    x, y = np.meshgrid(q - 16, q - 15.0, indexing='ij')
    if n == 1:
        return np.ones((N, N, N), bool), np.zeros((N, N, N), bool)
    a0 = {2: 0.0, 3: math.pi / 2 - 2 * math.pi / 3, 4: 0.0}[n]
    ang = (math.pi / 2 - np.arctan2(y, x) - a0) % (2 * math.pi)
    who = np.minimum((ang / (2 * math.pi / n)).astype(int), n - 1)
    if n == 2:
        who = (x < 0).astype(int)
    mine = who == k
    edge = np.zeros_like(mine)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge |= mine & ~np.roll(np.roll(mine, dx, 0), dy, 1)
    edge[0] = edge[-1] = edge[:, 0] = edge[:, -1] = False
    return np.repeat(mine[:, :, None], N, 2), np.repeat(edge[:, :, None], N, 2)


def quads(m, rgb, painted=True):
    """Merged faces that can be seen: [(corner, corner, direction, rgb, material)] in voxels. painted = False: as the game will have them,
    one face for each flat piece whatever its colours, which come from a picture."""
    pack = rgb[..., 0].astype(int) << 16 | rgb[..., 1].astype(int) << 8 | rgb[..., 2]
    code = np.where(m > 0, (m << 24 | pack) if painted else 1, 0)
    pad = np.pad(m > 0, 1)
    air = np.zeros(pad.shape, bool)
    air[0] = air[-1] = air[:, 0] = air[:, -1] = air[:, :, 0] = air[:, :, -1] = True
    n = 0
    while n != (n := int(air.sum())):
        for ax in range(3):
            for d in (1, -1):
                air |= np.roll(air, d, ax) & ~pad
    out = []
    for d, D in enumerate(DIRS):
        nb = air[1 + D[0]:N + 1 + D[0], 1 + D[1]:N + 1 + D[1], 1 + D[2]:N + 1 + D[2]]
        vis, ax = np.where((m > 0) & nb, code, 0), d // 2
        for p in range(N):
            pl = np.take(vis, p, axis=ax).tolist()
            for i in range(N):
                row = pl[i]
                j = 0
                while j < N:
                    c = row[j]
                    if not c:
                        j += 1
                        continue
                    w = 1
                    while j + w < N and row[j + w] == c:
                        w += 1
                    h, want = 1, [c] * w
                    while i + h < N and pl[i + h][j:j + w] == want:
                        pl[i + h][j:j + w] = [0] * w
                        h += 1
                    a, b = [i, j], [i + h, j + w]
                    a.insert(ax, p + (d % 2 == 0))
                    b.insert(ax, p + (d % 2 == 0))
                    out.append((tuple(a), tuple(b), d, (c >> 16 & 255, c >> 8 & 255, c & 255), c >> 24))
                    j += w
    return out


def corners(a, b, d):
    ax = d // 2
    u, w = [q for q in range(3) if q != ax]
    p = [list(a) for _ in range(4)]
    p[1][u], p[2][u], p[2][w], p[3][w] = b[u], b[u], b[w], b[w]
    return [tuple(q) for q in p]


def look_at(sets, yaw=20, pitch=8, W=420, H=440, zoom=12.0, bg=(38, 38, 46)):
    """Picture of one or more (m, rgb), every voxel face painted flat: what the game will draw, before its light."""
    from PIL import Image
    zb, im = np.full(W * H, -1e9), np.tile(np.array(bg, float), (W * H, 1))
    ya, pi = math.radians(yaw), math.radians(pitch)
    k = int(zoom * UNIT * 1.35) + 1
    sub = (np.arange(k) + 0.5) / k
    for m, rgb in sets:
        pad = np.pad(m, 1)
        for d, D in enumerate(DIRS):
            n = (D[0] * math.cos(ya) - D[2] * math.sin(ya), D[1], D[0] * math.sin(ya) + D[2] * math.cos(ya))
            if n[1] * math.sin(pi) + n[2] * math.cos(pi) <= 0:
                continue
            c = np.argwhere((m > 0) & (pad[1 + D[0]:N + 1 + D[0], 1 + D[1]:N + 1 + D[1], 1 + D[2]:N + 1 + D[2]] == 0))
            if not len(c):
                continue
            t = tuple(c.T)
            f = np.where(np.isin(m[t], list(SHINE)), 1.0, (0.90, 0.84, 1.0, 0.72, 0.97, 0.8)[d])
            col = rgb[t] * f[:, None]
            ax = d // 2
            u, w = [q for q in range(3) if q != ax]
            for su in sub:
                for sw in sub:
                    p = c.astype(float)
                    p[:, u] += su
                    p[:, w] += sw
                    p[:, ax] += d % 2 == 0
                    x, y, z = (p * UNIT - (16, 15.5, 16)).T
                    X, Z = x * math.cos(ya) - z * math.sin(ya), x * math.sin(ya) + z * math.cos(ya)
                    Y, dep = y * math.cos(pi) - Z * math.sin(pi), Z * math.cos(pi) + y * math.sin(pi)
                    i, j = (W / 2 + X * zoom).astype(int), (H / 2 - Y * zoom).astype(int)
                    ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
                    key, q, cc = (j * W + i)[ok], dep[ok], col[ok]
                    o = np.argsort(q, kind='stable')
                    key, q, cc = key[o], q[o], cc[o]
                    s = q > zb[key]
                    zb[key[s]], im[key[s]] = q[s], cc[s]
    return Image.fromarray(np.clip(im, 0, 255).reshape(H, W, 3).astype('uint8'))
