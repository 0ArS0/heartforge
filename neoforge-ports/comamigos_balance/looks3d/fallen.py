"""Coração Caído: a body going on without its heart. Stage = tier/FallenHeart.stage (not the race evolution):
0 Oco          one eye is a black hole, the rest of the head untouched; an empty hole in the chest between broken ribs, black fists, the spine showing
1 Fragmentado  only the eyes change, sunk and lit; the same body further gone: more ribs, more spine, the black climbing; a splinter of the heart in the hole
2 Devorador    half a heart, bone breaking out where there was flesh, the jaw bared and split
3 Nexus        the whole heart, a skull with a crown of thorns of bone, great thorns out of the back; from here on he wears nothing
               (client.RaceLookClient). No wings yet: they first show, let down like a coat, in the Relicário
The heart is a real one (lopsided, with its arteries), almost black: only its cracks shine. No pink and no crystal anywhere.
The heart, the eyes and, from the Devorador on, the skull also have an '@elmo' version, drawn over chestplate and helmet.
usage: python fallen.py <mod assets dir | -> [preview dir]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from vox2 import P2, band, catmull, sym, mx, hx, vnoise, rnd, V  # noqa: E402
import look  # noqa: E402

RAMPS = {
    'void': [hx(c) for c in ('#07060b', '#0b0911', '#100d18', '#181322', '#221b30', '#2f2642', '#3f3357')],
    'flesh': [hx(c) for c in ('#2b2733', '#3a3544', '#4c4658', '#625b70', '#7a7288', '#9289a0', '#aea6ba')],
    'bone': [hx(c) for c in ('#3f382f', '#5e5447', '#7f7363', '#a39784', '#c8bca8', '#ddd4c4', '#f0eadf')],
    'heart': [hx(c) for c in ('#0d0818', '#1b112f', '#2b1c49', '#3f2b66', '#574084', '#775da6', '#a690d0')],
    'hide': [hx(c) for c in ('#0b090e', '#131017', '#1c1822', '#27212e', '#332c3c', '#41394b', '#514859')],
    'gold': [hx(c) for c in ('#14110f', '#221d18', '#352c22', '#4d3f2c', '#6b5738', '#91784c', '#bda271')],
}
GLOW = [hx(c) for c in ('#2c1470', '#4a1fd0', '#7a45ff', '#e4dcff')]

# as seen from the front; a = artery, X = muscle turned to crystal, 1-3 = crack and how hot it burns
HEART = ('..aa..a...',
         '..aaa.aa..',
         '.XaaXaaX..',
         'XXXX2XXXX.',
         'XX1X2XXXXX',
         'XXX223XX1X',
         '.XXXX332XX',
         '..X1XX3XXX',
         '...X1X2XX.',
         '....XX21X.',
         '.....X1X..',
         '......X...')
CY = 1.9                                                                 # height of the heart on the chest, px


def heart(P, t, z, layer, grow=1.0):
    """The heart at each stage, standing on the plane z (voxels) and swelling forward."""
    H = {(4 - c, int(round(CY / V)) + 5 - r): ch for r, row in enumerate(HEART) for c, ch in enumerate(row) if ch != '.'}
    if grow != 1.0:                                                      # the same drawing, larger
        cj = int(round(CY / V)) - 1
        H = {(i, j): H[q] for i in range(-12, 12) for j in range(-14, 22)
             for q in [(int(math.floor((i + 0.5) / grow)), cj + int(math.floor((j - cj + 0.5) / grow)))] if q in H}
    tear = lambda i, j: i - (0, 1, 1, 0, -1, 0, 1, 0, -1, -1, -2, -2)[int(round(CY / V)) + 5 - j]
    if t == 1:                                                           # a splinter of it, still lit inside
        H = {q: ch for q, ch in H.items() if abs(q[0] - 0.4 * (q[1] - 3) + 0.5) + 0.62 * abs(q[1] - 3.5) < 2.9 and ch != 'a'}
    if t == 2:                                                           # half of it, torn along the great crack
        H = {q: ch for q, ch in H.items() if tear(*q) >= -1}
    H = {q: ch for q, ch in H.items() if q[1] < 9}                       # it never reaches the chin
    for (i, j), ch in H.items():
        deep = 1
        while deep < 3 + grow and all((i + a * deep, j + c * deep) in H for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            deep += 1
        deep = 1 if ch == 'a' else min(int(2 + grow), deep)
        torn = t == 2 and tear(i, j) == -1 and ch != 'a'
        for k in range(deep):
            P.put((i, j, z - k), 'flesh' if ch == 'a' else 'heart', (3.4 if ch == 'a' else 2.0) + 1.15 * k + 0.14 * (j - 3) + (0.5 if i > 0 else -0.3), layer)
        if ch in '123' or torn:
            P.decals.append(((i, j, z - deep + 1), (0, 0, -1), 3 if torn and 2 <= j <= 5 else 2 if torn else int(ch)))
            if torn:
                for k in range(deep):
                    P.decals.append(((i, j, z - k), (-1, 0, 0), 2))
    if layer == 'hug':                                                   # light spilling on the back of the hole draws its outline
        for i in range(-8, 8):
            for j in range(-8, 12):
                if (i, j) not in H and P.cells.get((i, j, -5), [''])[0] == 'void' and (i, j, -6) not in P.cells:
                    d = min(math.hypot(i - a, (j - c)) for a, c in H)
                    if d < 1.5:
                        P.decals.append(((i, j, -5), (0, 0, -1), 0))
    if t == 1:
        for j in (2, 3, 4, 5):
            q = [i for i, jj in H if jj == j]
            if q:
                P.decals.append((max((c for c in P.cells if c[0] == sorted(q)[len(q) // 2] and c[1] == j and P.cells[c][0] == 'heart'),
                                     key=lambda c: -c[2]), (0, 0, -1), 3 if j == 4 else 2))
    if t == 2:                                                           # what is still missing drifts beside it
        for i, j in ((-4, 5), (-5, 3), (-4, 0), (-4, 7)):
            P.put((i, j, z - 1), 'heart', 4.0, layer)
            P.decals.append(((i, j, z - 1), (0, 0, -1), 1))


def flesh(seed):
    def f(p, r):
        n = vnoise(p[0] / 2.6 + 3.1, p[1] / 2.6, p[2] / 2.6 + 1.4, 160 + seed) * 0.8 + r * 0.2
        return 'void' if n < 0.33 else 'flesh'
    return f


def veins(t, bias=0.0):
    """Light in the cracks: nothing in the Oco, dim at 1, violet at 2, brighter violet at 3."""
    def f(p):
        if t < 1:
            return 0
        n = vnoise(p[0] / 2.6, p[1] / 3.4, p[2] / 2.6, 177) + bias
        if t == 1:
            return 1 if n > 0.78 else 0
        if t == 2:
            return 1 if n > 0.62 else 0
        return 2 if n > 0.74 else 1 if n > 0.54 else 0
    return f


def spike(P, p, tip, r, bend=0.16, lvl=(0.9, 5.8), root=True):
    """A thorn of bone: dark where it tore through, out first and then up, a long clean point."""
    L = math.dist(p, tip)
    mid = tuple(p[a] + (tip[a] - p[a]) * 0.5 - (bend * L if a == 1 else 0) for a in range(3))
    if root:
        P.blob(p, r * 1.2, 'void', 1.6)
    P.tube([p, mid, tip], r * 1.12, 0.14, 'bone', lvl, rpow=0.58)


def curve(pts, n):
    """n points evenly spread along a spline."""
    q = np.array([c for _, c in catmull(list(pts), 60)[0]], float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, d[-1], n), d, q[:, a]) for a in range(3)], 1), d[-1]


def drape(P, fingers, inner, r=0.7, scallop=0.2, billow=0.7, torn=0.2, seed=0, tip=1.6):
    """A folded wing: long fingers of bone hanging from the wrist (first point of each) with dark skin between them.
    inner = the edge of the skin along the spine, bare of bone."""
    lines = [*fingers, inner]
    for k, (a, b) in enumerate(zip(lines, lines[1:])):
        A, la = curve(a, 220)
        B, lb = curve(b, 220)
        across = max(np.linalg.norm(A - B, axis=1))
        for f in np.linspace(0, 1, int(across / 0.3) + 2):
            lim = 1 - 4 * scallop * f * (1 - f)
            Q = A + (B - A) * f
            for q in range(int(220 * lim)):
                d = q / 219
                e = lim - d
                x, y, z = Q[q]
                n = vnoise(x / 1.7, y / 3.6, k, 310 + seed)
                if torn and n > 1.04 - torn * (0.3 + 0.7 * max(0.0, 1 - e / 0.4)):
                    continue
                if e < 0.10 * torn * 4 and rnd('dr', seed, k, int(f * across / 0.9)) < 0.45:   # threads at the hem
                    continue
                z -= billow * math.sin(math.pi * f) * min(1.0, d * 2.2)
                fold = math.sin(math.pi * f * 3)
                P.put(P.cell((x, y, z)), 'hide', 2.2 + 1.5 * fold * min(1, d * 3) + 1.6 * abs(f - 0.5) + 1.2 * (n - 0.5) - 0.8 * d, 'out', over=False)
    for k, a in enumerate(fingers):                                      # the fingers, jointed, their points past the hem
        d = [a[-1][c] - a[-2][c] for c in range(3)]
        m = math.sqrt(sum(v * v for v in d))
        end = tuple(a[-1][c] + d[c] / m * tip for c in range(3))
        P.tube([*a, end], r, 0.2, 'bone', (2.6, 4.4), rpow=0.7)
        for j in a[1:-1]:
            P.blob(j, r * 1.25, 'bone', 3.6)


def fingers(P, L, r=0.55, spread=1.0):
    """Claws of bone where the fingers were: three joints each, bending in at the end."""
    for n, (x, z) in enumerate(((-1.5, -1.5), (-0.2, -1.8), (1.2, -1.6), (1.7, 0.6))):
        l = L * (0.86, 1.0, 0.94, 0.72)[n]
        a, b, c = (x, -5.9, z), (x * (1.1 + 0.18 * spread), -5.9 - 0.42 * l, z * 1.1 - 0.5), (x * (1.05 + 0.2 * spread), -5.9 - 0.75 * l, z * 1.05 - 0.5)
        P.tube([a, b], r, r * 0.8, 'bone', (1.6, 3.4))
        P.tube([b, c], r * 0.8, r * 0.7, 'bone', (3.0, 4.2))
        P.tube([c, (x * 0.85, -5.9 - 1.08 * l, z * 0.7 + 0.2)], r * 0.75, 0.12, 'bone', (3.4, 5.9))
        P.blob(b, r * 1.12, 'bone', 3.4)
        P.blob(c, r * 0.98, 'bone', 3.8)


def toes(P, L, r=0.6):
    """The same at the feet: three claws gripping the ground."""
    for x, k in ((-1.3, 0.85), (0.1, 1.0), (1.5, 0.88)):
        P.tube([(x, -4.6, -1.8), (x * 1.25, -4.5, -2.2 - 0.5 * L * k), (x * 1.35, -5.85, -2.2 - L * k)], r, 0.16, 'bone', (1.8, 5.8))
        P.blob((x * 1.25, -4.5, -2.2 - 0.45 * L * k), r * 1.05, 'bone', 3.4)


# one half of the skull seen from the front, from the middle outwards: # bone, B raised, n and o hollows, t a tooth, F a fang, v dark
SKULL = ('########',
         '########',
         '########',
         '########',
         '########',
         '##BBBB##',
         '#BBBBBB#',
         '+#ooooB#',
         '+ooooo+#',
         'nooooo##',
         'n#ooo###',
         '++####+v',
         'tstsF+vv',
         'tstsFvvv',
         'vvvvFvvv',
         'vvvvvvvv')
JAW = {2: (0.0, 0.5), 3: (0.15, 0.8), 4: (0.25, 0.9), 5: (0.35, 1.1), 6: (0.45, 1.2), 7: (0.5, 1.4)}   # how far it hangs, how far it split
CROWN = {3: (7, 4.4), 4: (7, 5.0), 5: (7, 5.8), 6: (9, 6.6), 7: (9, 7.4), 8: (11, 8.4), 9: (11, 10.6)}   # thorns, height


def skull(P, t):
    """What the face turns into: the jaw first (2), then all of it."""
    whole = t >= 3
    edge = lambda x: -1.9 + 0.5 * math.floor(3 * vnoise(x / 1.1, 3.0, 0, 171)) + 0.3 * abs(x) * (abs(x) > 2.6)      # where skin still holds
    for j, row in enumerate(SKULL):
        for i, ch in enumerate(row):
            for s in (0, 1):
                c, y = (i if s == 0 else -i - 1), 7 - j
                X, Y = (c + 0.5) * V, (y + 0.5) * V
                if not whole and Y > edge(X):
                    continue
                n = (rnd('sk', c, y) - 0.5) * 1.1
                lv = 3.5 + 0.2 * Y + n - 0.16 * max(0, i - 4)
                crack = whole and (abs(X + 1.7 + 0.45 * (Y - 1.5) + 0.4 * (y % 3 == 0)) < 0.26 and Y > 1.0 or abs(X - 2.7 + 0.3 * (Y - 3)) < 0.26 and Y > 2.4)
                P.decals = [d for d in P.decals if not (d[1] == (0, 0, -1) and d[0][:2] == (c, y))]
                if ch in 'onvs' or crack:
                    P.put((c, y, -9), 'void', 0.0 if ch in 'on' else 0.6, 'hug')
                    P.cells.pop((c, y, -10), None)
                    continue
                P.put((c, y, -9), 'bone', lv - 1.3 * (ch == '+') + 0.9 * (ch in 'BtF'), 'hug')   # one layer thick: a skull, not a helmet
                if ch in 'BF':
                    P.put((c, y, -10), 'bone', lv + 0.9, 'hug')
                if ch == 'F' and j == 14:                                # once the jaw is gone the fangs go on below the face
                    for q in range(1, 1 + max(0, t - 6)):
                        P.put((c, y - q, -10), 'bone', 5.4, 'hug')
    if whole:
        def m(x, y, z):                                                  # temples, crown and nape; under the cheekbone it is hollow
            return 0.0 if z < -3.9 else 1.0
        P.crust(m, lambda p, r: 'void' if p[1] < -1.6 + 0.5 * vnoise(p[0], p[2], 1, 172) + 0.22 * (p[2] + 4) * (p[2] < 1) else 'bone', faces='fbrltd'[1:5],
                size=9.0, crack=0.3, seed=31, fill='void', lvl=3.5)
        for q, f, *_ in P.shell():                                       # no skin left anywhere
            if q not in P.cells and (f != 'd' or abs((q[2] + 0.5) * V) > 3.1):   # under it only where the chest is not
                P.put(q, 'void', 0.6, 'hug')
        P.fill_edges()
        for s in (1, -1):                                                # cheekbones, and the light left in the sockets
            P.tube([(3.4 * s, -1.3, -4.5), (4.4 * s, -1.0, -3.6), (4.5 * s, -0.8, -1.4), (4.4 * s, -0.6, 0.6)], 0.4, 0.34, 'bone', (4.4, 2.6), layer='hug')
            i = 3 if s > 0 else -4
            for a, b, lv in ((0, 0, 3), (1, 0, 2), (-1, 0, 2), (0, 1, 2), (0, -1, 2)):
                P.decals.append(((i + a * s, -2 + b, -9), (0, 0, -1), lv))
    if t in JAW:                                                         # split at the chin, each half hanging from its own ear
        drop, gap = JAW[t]
        for s in (1, -1):
            k = drop * (1.0 if s > 0 else 0.6)                           # it opens inside the face: never down to the ribs
            chin = ((gap + 0.45) * s, -4.0 - k, -4.7)
            P.tube([(4.4 * s, -1.4, -0.4), (4.4 * s, -2.9 - 0.4 * k, -1.5), (3.5 * s, -3.8 - 0.7 * k, -4.0), chin], 0.5, 0.46, 'bone', (2.2, 4.4), layer='hug')
            P.tube([((1.9 + 0.7 * gap) * s, -4.1 - 0.9 * k, -4.6), ((gap + 0.4) * s, -4.6 - k, -4.7)], 0.42, 0.3, 'bone', (3.4, 4.6), layer='hug')
            for q in range(4):
                f = q / 3.6
                x, y, z = ((gap + 0.45) + (2.6 - 0.8 * gap) * f) * s, -3.6 - k * (1 - 0.2 * f), -4.7 + 0.5 * f
                for h in range(2 if q == 1 else 1):
                    P.put(P.cell((x, y + 0.5 * h, z)), 'bone', 5.4, 'hug')
    elif t >= 8:                                                         # the jaw is gone; what hangs there is the throat, in strips
        for n in range(7):
            x = (n - 3) * 1.15
            P.plate((x - 0.8, -2.8, -4.2), (x + 0.8, -2.8, -4.2), (x * 1.05, -4.6 - 0.9 * rnd('nk', n), -4.3), 0.6, 'hide', (0.8, 4.0), layer='hug')


def crown(P, t):
    """Thorns growing out of the skull itself, tallest over the brow."""
    n, h = CROWN[t]
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2
        c, q = math.cos(a), math.sin(a)
        m = 3.5 / max(abs(c), abs(q))
        front = 0.5 - 0.5 * q
        L = h * (0.5 + 0.5 * front) * (1.0 if k == 0 else 0.62 + 0.32 * rnd('cw', k))
        spike(P, (c * m, 3.8, q * m), (c * m * (1.05 + 0.025 * L), 3.8 + L, q * m * (1.0 + 0.015 * L)), 0.52 + 0.035 * h, bend=0.04, lvl=(2.2, 5.9), root=False)
    for a in range(0, 360, 12):                                          # a rough rim where they fuse
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m = 3.7 / max(abs(c), abs(q))
        P.blob((c * m, 4.1 + 0.25 * vnoise(a / 20, 0, 0, 175), q * m), 0.45, 'bone', 2.6)


def eyes(P, t, k=0, layer='hug'):
    """Oco: one eye is a hole with nothing in it. After him both are sunk in the dark and lit from inside, cut at a slant.
    Nothing else of the face changes."""
    if t == 0:
        for j, row in ((1, '.rrr..'), (0, 'r00r..'), (-1, 'r000r.'), (-2, 'r000r.'), (-3, '.r00r.'), (-4, '..rr..')):   # black, its rim giving way
            for n, ch in enumerate(row):
                if ch != '.':
                    P.put((n - 7, j, -9 - k), 'void', 0.0 if ch == '0' else 3.0 + 1.6 * rnd('oe', n, j), layer)
        return
    for s in (1, -1):
        for i in range(2, 6):
            for j in (-2, -1):
                c = (i if s > 0 else -i - 1, j, -9 - k)
                P.put(c, 'void', 0.0, layer)
                if (i, j) not in ((2, -1), (5, -2)):
                    P.decals.append((c, (0, 0, -1), 3 if i == 3 else 2))


def head(t):
    P = P2('head', (4, 4, 4))
    if t < 3:
        eyes(P, t)
    if t >= 2:
        skull(P, t)
    if t >= 3:
        crown(P, t)
    return P


def bare(p, r):
    """Skin of the stages that wear nothing: black, with a little dead grey in it."""
    return 'flesh' if vnoise(p[0] / 2.4 + 5, p[1] / 3.0, p[2] / 2.4, 171) > 0.70 else 'void'


def body(t, back=True, own=True):
    """own = False: without the heart that is his, to make room for one he has taken."""
    P = P2('body', (4, 6, 2))
    hw, hy0, hy1 = 3.1, CY - 3.1, CY + 3.1                             # the hole

    def hole(x, y):
        return (abs(x) / hw) ** 2.6 + (abs(y - (hy0 + hy1) / 2) / ((hy1 - hy0) / 2)) ** 2.6 < 1.0

    def m(x, y, z):
        if t == 3:                                                       # nothing he wore is left: bare black flesh
            return 1.0
        ax, v = abs(x), 0.0
        if z < -1.9:
            d = math.hypot(x / 1.05, (y - CY) / 1.1)
            v = max(v, band(d, 0, 4.2 + 0.7 * t, 1.0))
            if t >= 2:
                v = max(v, band(y, -4.5, 6, 0.6))
        if z > 1.9:
            v = max(v, band(ax, 0, 1.2 + 0.7 * t, 0.8) * band(y, -1.5 - 1.2 * t, 5.5, 1.0))
        if ax > 3.9 and t >= 1:
            v = max(v, band(y, 0.5 - 1.5 * t, 5.5, 1.0))
        if y > 5.9 and t >= 2:
            v = max(v, band(ax, 1.5, 4, 0.5))
        return v * (0.74 + 0.5 * vnoise(x / 2.0, y / 2.0 + 7, z / 2.0, 162))

    P.crust(m, bare if t == 3 else flesh(2), heat=lambda p: veins(t, 0.0 if p[2] < 0 else -0.1)(p), size=4.2, seed=22, fill='void', faces='fbrld' if t == 3 else 'fbrlt',
            thick=lambda p, r: 2 if p[2] < -2 and math.hypot(p[0], p[1] - CY) < 4.0 else 1)
    P.fill_edges()
    for c in [c for c in P.cells if c[2] < -4 and hole((c[0] + 0.5) * V, (c[1] + 0.5) * V)]:
        del P.cells[c]
    P.decals = [dc for dc in P.decals if not (dc[1] == (0, 0, -1) and hole((dc[0][0] + 0.5) * V, (dc[0][1] + 0.5) * V))]
    for i in range(-8, 8):                                               # nothing in there
        for j in range(-12, 12):
            x, y = (i + 0.5) * V, (j + 0.5) * V
            if hole(x, y):
                P.put((i, j, -5), 'void', 0.2, 'hug')
            elif hole(x * 0.88, CY + (y - CY) * 0.88):                   # torn lip around it
                P.put((i, j, -5), 'flesh', 1.2, 'hug')
                P.put((i, j, -6), 'flesh', 4.6 if y > CY else 2.4, 'hug')
    # ribs snapped short on both sides of the hole, uneven
    for k, y in enumerate((3.9, 2.5, 1.1, -0.2)):
        for s in (1, -1):
            ln = (1.5, 1.0, 1.3, 0.8)[k if s > 0 else (k + 2) % 4] * (1.0, 1.1, 0.7, 0.35)[t]   # worn back as the heart grows
            P.tube([(3.8 * s, y - 0.3, -2.4), (3.3 * s, y, -3.3), ((3.0 - ln) * s, y - 0.25, -3.5)], 0.5, 0.26, 'bone', (3.0, 5.6), layer='hug')
    if t >= 1:
        for (x0, y0), (x1, y1) in (((2.6, 3.4), (1.0, 3.4)), ((-2.6, 0.4), (-1.2, 0.8)), ((2.4, 0.2), (0.6, 0.8)), ((-2.6, 3.2), (-1.4, 2.6)))[:t + 1]:
            P.tube([(x0, y0, -2.7), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.4, -2.8), (x1, y1, -2.9)], 0.3, 0.26, 'flesh', (1.0, 2.0), layer='hug')
        if own:
            heart(P, t, -6, 'hug')                                       # hung in there by a few sinews
    # the back: the spine shows from the start, then bone breaks out beside it
    for y in ((4.0, 2.2, 0.4), (4.6, 2.8, 1.0, -0.8, -2.6), (4.6, 2.8, 1.0, -0.8, -2.6), (4.6, 2.8, 1.0, -0.8, -2.6))[t] if back else ():
        k = 1.0 if t == 0 else 1.3
        P.tube([(0, y, 2.2), (0, y - 0.3 * k, 3.0 * k)], 0.55 * k, 0.3, 'bone', (3.0, 5.0))
        if t:                                                            # and the ribs that leave it
            sym(lambda s: P.tube([(0.3 * s, y, 2.3), (1.9 * s, y + 0.2, 2.7), ((3.0 + 0.4 * (y > 0)) * s, y - 0.5, 2.2)], 0.42, 0.24, 'bone', (3.4, 1.8), layer='hug'))
    if t == 1:                                                           # the first to come through
        spike(P, (1.2, 4.4, 2.2), (2.4, 6.6, 4.6), 0.55)
        spike(P, (-1.4, 3.0, 2.2), (-3.0, 4.6, 4.2), 0.5)
    if t == 2:
        for s, k in ((1, 1.0), (-1, 0.82)):
            spike(P, (1.4 * s, 4.2, 2.0), (4.6 * s * k, 9.2 * k + 0.6, 5.4), 0.95)
            spike(P, (1.7 * s, 2.6, 2.0), (5.6 * s * k, 5.0 * k, 5.2), 0.8)
            spike(P, (1.4 * s, 0.6, 2.0), (3.8 * s, 0.9, 4.6), 0.6)
    if t == 3 and back:                                                  # the greatest thorns, where the wings will come
        for s in (1, -1):
            for (px, py), (tx, ty), r in (((2.6, 3.8), (11.0, 12.4), 1.15), ((2.6, 3.0), (12.4, 8.4), 1.1), ((2.4, 1.8), (11.4, 4.4), 0.9), ((1.9, 0.8), (8.6, 0.6), 0.75)):
                if s < 0 and ty == 8.4:
                    tx, ty = 7.6, 7.2                                    # one of them snapped
                spike(P, (px * s, py, 2.8), (tx * s, ty, 6.0), r, bend=0.24)      # out past the head before they rise
    return P


def frame(t):
    """The hollow and its ribs brought out over a chestplate, for a taken heart to come through it (that one is 0.6 px further out too)."""
    P = P2('frame', (4, 6, 2))
    inside = lambda i, j, k: (abs((i + 0.5) * V * k) / 3.1) ** 2.6 + (abs(((j + 0.5) * V - CY) * k) / 3.1) ** 2.6 < 1.0
    for i in range(-8, 8):
        for j in range(-6, 12):
            if inside(i, j, 1):
                P.put((i, j, -6), 'void', 0.2, 'out')
            elif inside(i, j, 0.88):
                P.put((i, j, -6), 'flesh', 1.2, 'out')
                P.put((i, j, -7), 'flesh', 4.6 if (j + 0.5) * V > CY else 2.4, 'out')
    for k, y in enumerate((3.9, 2.5, 1.1, -0.2)):
        for s in (1, -1):
            ln = (1.5, 1.0, 1.3, 0.8)[k if s > 0 else (k + 2) % 4] * (1.0, 1.1, 0.7, 0.35)[t]
            P.tube([(3.8 * s, y - 0.3, -3.0), (3.3 * s, y, -3.9), ((3.0 - ln) * s, y - 0.25, -4.1)], 0.5, 0.26, 'bone', (3.0, 5.6), layer='out')
    return P


def chest_over(t):
    """The same heart, shown through a chestplate."""
    P = P2('chestover', (4, 6, 2))
    heart(P, t, -7, 'out')
    return P


def head_over(t):
    """The skull below the brow, brought out to the open face of a helmet, and the light of its sockets."""
    P, S = P2('headover', (4, 4, 4)), P2('head', (4, 4, 4))
    if t < 3:
        eyes(P, t, 2, 'out')
    if t < 2:
        return P
    skull(S, t)
    P.cells |= {(i, j, k - 2): [m, lv, 'out'] for (i, j, k), (m, lv, _) in S.cells.items() if k <= -8 and j < 2}
    for s in (1, -1) if t >= 3 else ():
        for a, b, lv in ((0, 0, 3), (1, 0, 2), (-1, 0, 2), (0, 1, 2), (0, -1, 2)):
            c = ((3 if s > 0 else -4) + a * s, -2 + b, -11)
            P.put(c, 'void', 0.0, 'out')
            P.decals.append((c, (0, 0, -1), lv))
    return P


def arm(t, claws=0.0, thorns=True):
    P = P2('arm', (2, 6, 2))
    reach = (-4.6, -3.4, -0.8, 1.6)[t]                                   # how far the black climbs from the hand

    def m(x, y, z):
        if t == 3:
            return 0.0 if y > 5.9 and x < -1.4 else 1.0                  # clear of the neck
        v = band(y, -7, reach + 1.4 * (vnoise(x, z, 0, 164) - 0.5), 0.6)
        if y < -5.9:
            return 1.0
        if x > 1.9 and t >= 1:
            v = max(v, band(y, 2.5 - t, 6, 0.8))
        return v * (0.8 + 0.4 * vnoise(x / 2.0 + 11, y / 2.0, z / 2.0, 163))

    P.crust(m, bare if t == 3 else lambda p, r: 'void' if p[1] < reach - 1.0 + r else 'flesh', faces='fbrltd' if t else 'fbrld',
            size=3.6, seed=23, fill='void')
    P.fill_edges()
    if t >= 2:                                                           # veins crawling up from the wrist
        for k, (f, u) in enumerate((('f', 0.6), ('r', -0.7), ('b', 0.4), ('r', 0.9))[:3 + (t - 2)]):
            v, top = -5.75, (2.4, 3.6, 1.6, 4.6)[k] + (t - 2)
            while v < top:
                d = {'f': (0, 0, -1), 'b': (0, 0, 1), 'r': (1, 0, 0)}[f]
                c = P.cell({'f': (u, v, -1.9), 'b': (u, v, 1.9), 'r': (1.9, v, u)}[f])
                o = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                while (o[0] + d[0], o[1] + d[1], o[2] + d[2]) in P.cells:   # on the outermost layer
                    o = (o[0] + d[0], o[1] + d[1], o[2] + d[2])
                P.decals.append((o if o in P.cells else c, d, 2 if t == 3 and v < -2 else 1))
                if round((v + 5.75) / 0.5) % 3 == 2:                     # a kink every third step
                    u = max(-1.6, min(1.6, u + (0.5 if rnd('vs', k, round(v * 2)) < 0.5 else -0.5)))
                v += 0.5
    if claws or t == 3:                                                  # bone shows at the ends of the fingers
        fingers(P, claws or 2.8)
    elif t:
        for x, z in ((-1.4, -1.4), (0.0, -1.6), (1.4, -1.4)):
            L = (0.0, 0.8, 1.6)[t]
            P.tube([(x, -6.2, z), (x, -6.4 - L * 0.6, z - 0.3), (x, -6.4 - L, z)], 0.5, 0.2, 'void' if t == 1 else 'bone', (2.0, 5.0))
    if t >= 2 and thorns:
        spike(P, (1.6, 4.8, 0.2), (4.4 + 0.6 * (t - 2), 8.2 + 1.2 * (t - 2), 0.8), 0.85)
        spike(P, (1.8, 3.2, -0.6), (4.4, 5.0, -1.2), 0.6)
    return P


def leg(t):
    P = P2('leg', (2, 6, 2))
    reach = (-9, -4.0, -2.0, 0.6)[t]

    def m(x, y, z):
        if t == 3:
            return 1.0
        v = band(y, -7, reach + 1.6 * (vnoise(x, z, 3, 166) - 0.5), 0.6)
        if t == 0:
            v = band(y, 0.5, 4.5, 0.8) * (1 if x > 1.9 else 0)
        return v * (0.8 + 0.4 * vnoise(x / 2.0 + 17, y / 2.0, z / 2.0, 165))

    P.crust(m, bare if t == 3 else lambda p, r: 'void' if t and p[1] < reach - 1.0 + r else 'flesh', faces='fbrld' if t == 3 else 'fbrl', heat=veins(t), size=3.8, seed=24, fill='void')
    P.fill_edges()
    if t >= 2:
        spike(P, (1.8, -0.6 + (t - 2), -0.4), (3.6, 1.8 + 1.2 * (t - 2), -1.2), 0.6)
    if t == 3:
        toes(P, 1.4, 0.5)
    return P


def taken(t):
    """What the game draws instead of the chest when a taken heart beats in it (client/TakenClient.java draws the heart)."""
    out = {'body@moldura': frame(t)}
    if t >= 1:
        out['body@tomado'] = body(t, own=False)
    return bedded(out)


def build(t):
    a, l = arm(t), leg(t)
    out = {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l')}
    out['head@elmo'] = head_over(t)
    if t >= 1:
        out['body@elmo'] = chest_over(t)
    return bedded(out)


def bedded(out):
    for P in out.values():
        # light is added over what is behind it: on the wearer's own clothes violet turns pink, so every crack gets a dark bed
        for i, (c, d, lv) in enumerate(P.decals):
            if c not in P.cells:
                c = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if c not in P.cells:
                    P.put(c, 'void', 0.0, 'hug')
                P.decals[i] = (c, d, lv)
        best = {}
        for c, d, lv in P.decals:
            best[(c, d)] = max(lv, best.get((c, d), 0))
        P.decals = [(c, d, lv) for (c, d), lv in best.items()]
    return out


NAMES = ['Oco', 'Fragmentado', 'Devorador', 'Nexus']


def placed(P, M):
    """Quads of one part under a matrix."""
    import numpy as np
    out = []
    for qs, g in ((look.DV.quads(P.faces('hug', RAMPS)), False), (look.DV.quads(P.faces('out', RAMPS)), False),
                  (look.DV.quads(P.glow_faces(GLOW), look.PUSH), True)):
        for corners, d, col in qs:
            out.append(([tuple((M @ np.array([*c, 1.0]))[:3]) for c in corners], tuple(M[:3, :3] @ np.array(d, float)), col, g))
    return out


def scene(t, builds=None):
    """Quads of one stage on the mannequin, for previews."""
    parts = dict(builds[str(t)] if builds else build(t))
    return look.scene(parts, RAMPS, GLOW)


if __name__ == '__main__':
    builds = {str(t): build(t) for t in range(4)}
    tk, gtk = look.tokens(RAMPS), look.glow_tokens(GLOW)
    for parts in builds.values():                                        # their grain is settled first, so that the new ones change nothing in them
        for P in parts.values():
            P.faces('hug', tk), P.faces('out', tk), P.glow_faces(gtk)
    for t in range(4):
        builds[str(t)] |= taken(t)
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        print(look.export_look(sys.argv[1], 'fallen', builds, RAMPS, GLOW), 'models')
    if len(sys.argv) > 2:
        shots = [scene(t, builds) for t in range(4)]
        look.sheets(sys.argv[2], 'fallen', shots, NAMES)
