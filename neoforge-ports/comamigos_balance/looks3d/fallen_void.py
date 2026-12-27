"""Coração do Vazio, the Manifestação Primordial of the Coração Caído: all the dead he outlived, heaped around one heart. A nest of
ribs with the heart beating inside, skulls piled on top (the greatest wears the crown), legs that walk and legs that only hang, one
arm grown into a great curved blade, and a black mantle that falls to the ground all round, open in front. It stands and drags
itself: nothing of it floats. Sculpted at half size, in absolute places, and drawn twice as large. Every piece has a bone of its own
(rig.HEART, same names), so nothing tears when it moves."""
import math

from beyond import Sc, T, V, free, rnd, vnoise
from fallen import curve, sym
from vox2 import mx

G = (0.0, 20.6, -0.6)                                                    # the middle of the nest
R3 = (7.4, 6.6, 6.0)
ARM = [(7.6, 27.0, 0.6), (10.6, 25.6, 0.2), (13.4, 20.6, -1.6)]          # shoulder to elbow; mirrored on the left
PIVOT = {'costelas': (0, 16, 1), 'coracao': (0, 20.5, -2), 'cranios': (0, 25, -3), 'mascara': (0, 30, -2), 'manto': (0, 32, 1),
         'barra_t': (0, 20, 9), 'ossos_a': (0, 16, -3), 'ossos_b': (0, 16, -3)}
PIVOT.update({n + e: (x * s, y, z) for n, (x, y, z) in {'perna': (3, 15, 0.5), 'canela': (4, 8, -1.5), 'braco': (7.5, 27, 0.5), 'antebraco': (13.5, 20.5, -1.5),
                                                        'barra': (11.5, 20, 0)}.items() for s, e in ((1, '_d'), (-1, '_e'))})


def on_nest(lon, lat, k=1.0):
    """A point on the nest: lon 0 is the front, 90 his right; lat up from the middle."""
    a, b = math.radians(lon), math.radians(lat)
    return G[0] + R3[0] * k * math.sin(a) * math.cos(b), G[1] + R3[1] * k * math.sin(b), G[2] - R3[2] * k * math.cos(a) * math.cos(b)


def long_bone(P, a, b, r, lvl=3.4):
    """A bone with its two heads."""
    P.tube([a, b], r, r * 0.86, 'bone', (lvl - 0.6, lvl + 0.5))
    for p in (a, b):
        P.blob(p, r * 1.5, 'bone', lvl + 0.5)


def skull(P, at, k, lit=0, roll=0.0, seed=0, tone=3.2):
    """A small skull looking ahead. lit: how strong the light in its sockets."""
    c, s = math.cos(roll), math.sin(roll)
    n = int(3.4 * k / V) + 1
    o = P.cell(at)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = (i + 0.5) * V / k, (j + 0.5) * V / k
            x, y = c * x + s * y, c * y - s * x
            ax = abs(x)
            dome = 1 - (x / 2.05) ** 2 - ((y - 0.5) / 1.9) ** 2
            jaw = ax < 1.35 - 0.12 * (y < -1.9) and -2.6 < y < 0.2
            if dome <= 0 and not jaw:
                continue
            z = -2.0 * math.sqrt(dome) if dome > 0 else 0.0
            if jaw:
                z = min(z, -1.75 + 0.35 * ax * ax * 0.5)
            eye = math.hypot((ax - 0.86) / (0.70 if k > 1.3 else 0.56), (y + 0.02 + 0.22 * (ax - 0.8)) / (0.66 if k > 1.3 else 0.62)) < 1
            nose = ax < 0.32 and -1.10 < y < -0.50
            slit = -2.05 < y < -1.70 and ax < 1.25 or k < 1.3 and 1.05 < ax and y < -0.9 or k >= 1.3 and -2.6 < y < -1.25 and ax < 1.25 and i % 3 == 0
            k0 = int(math.floor(z * k / V))
            back = int(1.9 * k * math.sqrt(max(0.05, dome)) / V) if dome > 0 else 0
            lv = tone + 0.7 * y + (rnd('sv', seed, i, j) - 0.5) * 0.9 - 0.35 * ax + (0.8 if 0.5 < y < 0.95 and ax < 1.5 else 0)
            hole = eye or nose or slit
            for q in range(k0 + (1 if hole else 0), back + 1):
                first = q == k0 + (1 if hole else 0)
                P.put((o[0] + i, o[1] + j, o[2] + q), 'void' if hole and first else 'bone',
                      0.0 if hole and first else lv + (1.0 if -1.72 <= y < -1.2 and ax < 1.2 and i % 2 else 0) - 0.12 * (q - k0))
            d = math.hypot(ax - 0.80, y + 0.02)
            if eye and lit and d < 0.42:
                P.decals.append(((o[0] + i, o[1] + j, o[2] + k0 + 1), (0, 0, -1), lit if d < 0.2 else lit - 1))


# ---------------------------------------------------------------------- the nest
def nest():
    P = free('costelas')
    for i in range(-16, 16):                                             # the dark inside, behind the heart: nobody sees through him
        for j in range(26, 58):
            for k in range(-14, 14):
                x, y, z = (i + 0.5) * V - G[0], (j + 0.5) * V - G[1], (k + 0.5) * V - G[2]
                d = (x / 6.7) ** 2 + (y / 6.0) ** 2 + (z / 5.3) ** 2
                if 0.80 < d <= 1.0 and (z > -0.6 or y < -4.4 or y > 4.6):
                    P.put((i, j, k), 'void', 1.0 + 1.6 * vnoise(x / 2, y / 2, z / 2, 301))
    for k in range(9):                                                   # the spine it all hangs from
        y = 13.0 + 1.9 * k
        P.blob((0, y, 5.6), (1.2, 0.8, 1.1), 'bone', 3.4)
        P.tube([(0, y, 6.2), (0, y - 0.9, 8.4)], 0.6, 0.18, 'bone', (2.2, 5.4))
    for n, lat in enumerate((46, 31, 16, 1, -14, -29)):                  # its own ribs, parted in front of the heart
        gap = (24, 27, 29, 28, 24, 15)[n]
        for s in (1, -1):
            wob = 5 * (rnd('nw', n, s) - 0.5)
            pts = [on_nest(s * a, lat - 9 * math.sin(math.radians(a)) + wob * (a < 90)) for a in (172, 130, 90, 55, gap)]
            P.tube(pts, 0.66, 0.34, 'gold' if n in (1, 4) else 'bone', (1.2, 5.6))
    for n in range(20):                                                  # and those of others, thrown over them: a bowl of ribs
        lon, lat = -112 + 224 * rnd('nl', n), -24 - 50 * rnd('na', n)
        ln, tilt = 34 + 34 * rnd('nn', n), 30 * (rnd('nt', n) - 0.5)
        pts = [on_nest(lon + ln * f, max(-88, lat + tilt * f + 10 * (1 - f * f)), 1.05 + 0.05 * rnd('nk', n)) for f in (-1, -0.4, 0.4, 1)]
        P.tube(pts, 0.42, 0.28, 'bone', (0.8 + 1.6 * rnd('nv', n), 2.6 + 2.8 * rnd('nw2', n)))
    sym(lambda s: P.tube(mx([(1.0, 26.4, -4.0), (4.4, 27.6, -2.6), (7.6, 27.0, 0.6)], s), 0.95, 0.8, 'bone', (3.0, 4.4), rings=4))    # collar bones
    P.blob((0, 13.6, 1.4), (4.2, 1.6, 2.6), 'bone', 2.6)                 # hips for the two legs that carry it
    sym(lambda s: P.blob((3.0 * s, 14.6, 0.6), (1.8, 1.7, 1.6), 'bone', 3.2))
    return P


def heart():
    H = free('coracao')
    x0, y0, z0 = PIVOT['coracao']
    at = lambda *p: (x0 + p[0], y0 + p[1], z0 + p[2])
    H.blob(at(-1.7, 1.6, 0), (2.6, 2.6, 2.4), 'heart', 3)
    H.blob(at(1.9, 1.4, 0), (2.4, 2.4, 2.2), 'heart', 3)
    H.tube([at(0.1, 1.0, 0), at(0.4, -1.8, -0.2), at(1.0, -5.0, -0.4)], 3.4, 0.4, 'heart', (3, 3), flat=(1, 1, 0.82))
    for c, v in H.cells.items():
        x, y, z = (a - b for a, b in zip(H.centre(c), (x0, y0, z0)))
        v[1] = 3.0 + 0.2 * y + 0.9 * (z < -1.0) + 2.0 * (vnoise(x / 1.3, y / 1.6, z / 1.3, 190) - 0.5) - 0.14 * x
    for pts, r in (([at(-0.8, 3.6, 0), at(-1.2, 5.2, 0.2), at(0.8, 6.0, 0.6)], 1.0), ([at(1.2, 3.4, -0.6), at(0.8, 5.0, -1.0), at(-1.6, 5.4, -0.8)], 0.8)):
        H.tube(pts, r, r * 0.7, 'flesh', (2.6, 4.8), rings=5)
    crack = lambda p: abs(vnoise(p[0] / 2.0, p[1] / 2.4, p[2] / 2.0, 191) - 0.5)
    H.glow_where(lambda p, d, m: (3 if crack(p) < 0.012 else 2 if crack(p) < 0.045 else 1 if crack(p) < 0.075 else 0) if m == 'heart' else 0)
    return H


# ---------------------------------------------------------------------- what is left of the heads
HEAP = [((-4.7, 30.0, -4.0), 0.98, 0.16), ((4.8, 30.4, -3.8), 0.94, -0.2), ((-2.4, 27.6, -6.0), 1.06, -0.1), ((2.5, 27.9, -5.9), 1.0, 0.14), ((-7.0, 26.6, -3.4), 0.92, 0.3),
        ((7.0, 26.9, -3.2), 0.96, -0.28), ((-5.0, 24.6, -5.6), 0.9, 0.05), ((5.2, 24.9, -5.5), 0.86, 0.1)]


def heap():
    P = free('cranios')
    P.blob((0, 28.0, -0.6), (6.2, 4.6, 4.0), 'void', 1.2)                # the dark they are sunk in
    for n, (at, k, roll) in enumerate(HEAP):
        skull(P, at, k, roll=roll, seed=n, tone=2.1 + 0.9 * rnd('ht', n) + 0.10 * (at[1] - 24))
    return P


def mask():
    P = free('mascara')
    P.tube([(0, 28.6, 0.4), (0, 32.0, 0.0)], 2.4, 1.8, 'void', (1.0, 2.0))
    skull(P, (0, 34.0, -2.6), 1.62, lit=3, seed=40, tone=4.0)
    cx, cz = 0.0, -2.3
    for q in range(72):                                                  # the crown, thorns in an iron band
        a = 2 * math.pi * q / 72
        P.blob((cx + 3.25 * math.cos(a), 36.1, cz + 3.1 * math.sin(a)), (0.5, 0.75, 0.5), 'gold', 3.3)
    for n in range(9):
        a = 2 * math.pi * n / 9 - math.pi / 2
        c, q = math.cos(a), math.sin(a)
        L = (6.6 if n == 0 else 3.4 + 2.2 * rnd('vc', n)) * (0.78 - 0.22 * q)
        P.tube([(cx + 3.1 * c, 36.5, cz + 2.9 * q), (cx + 3.7 * c, 36.7 + 0.5 * L, cz + 3.5 * q), (cx + 4.2 * c, 36.7 + L, cz + 4.0 * q)], 0.62, 0.14, 'bone', (2.0, 5.9), rpow=0.6)
    return P


# ---------------------------------------------------------------------- limbs
def leg(s):
    """One of the two that carry the weight: thigh, and shin with the foot."""
    A, B = free('perna_d' if s > 0 else 'perna_e'), free('canela_d' if s > 0 else 'canela_e')
    long_bone(A, (3.0 * s, 14.6, 0.5), (4.0 * s, 8.2, -1.5), 1.05)
    B.blob((4.0 * s, 8.0, -1.9), (1.4, 1.3, 1.3), 'bone', 4.0)
    B.tube([(4.0 * s, 7.6, -1.5), (4.1 * s, 4.6, -0.6), (4.0 * s, 1.6, 0.6)], 0.95, 0.75, 'bone', (2.6, 3.8))
    B.tube([(4.9 * s, 7.0, -0.9), (5.0 * s, 4.4, 0.0), (4.7 * s, 1.6, 0.9)], 0.5, 0.42, 'bone', (2.2, 3.2))
    B.blob((4.1 * s, 1.1, 0.5), (1.3, 1.0, 1.5), 'bone', 3.2)
    for dx, k in ((-1.3, 0.85), (0.0, 1.0), (1.3, 0.85)):
        B.tube([((4.1 + dx * 0.5) * s, 1.2, -0.2), ((4.1 + dx) * s, 1.3, -2.4 * k), ((4.1 + dx * 1.3) * s, 0.4, -4.6 * k)], 0.6, 0.16, 'bone', (2.6, 5.6))
    return A, B


def hanging(name, limbs, seed):
    """Legs that carry nothing: thigh, shin and a limp foot. limb = (x, z, top, length, sway)."""
    P = free(name)
    for n, (x, z, top, L, dx) in enumerate(limbs):
        r = 0.40 + 0.10 * rnd('hr', seed, n)
        dark = 1.5 + 2.6 * rnd('hl', seed, n)
        knee, heel = (x + dx, top - 0.5 * L, z - 0.7), (x + 0.4 * dx, top - L + 1.0, z + 0.1)
        long_bone(P, (x, top, z), knee, r, dark)
        long_bone(P, (knee[0], knee[1] - 0.7, knee[2]), heel, r * 0.85, dark - 0.3)
        P.tube([heel, (heel[0], heel[1] - 0.9, heel[2] - 1.0), (heel[0] + 0.2, heel[1] - 1.7, heel[2] - 1.5)], 0.5, 0.22, 'bone', (dark - 0.6, dark + 1.0))
    return P


def blade(P):
    """The great curved blade the forearm ends in: bone, darker at the back, his light in a groove along it."""
    line, _ = curve([(16.6, 14.6, -4.4), (20.6, 13.6, -5.4), (24.6, 16.6, -5.8), (27.2, 22.4, -5.4), (28.2, 30.0, -4.4), (28.0, 36.5, -3.4)], 160)
    near = {}
    for n, (x, y, z) in enumerate(line):
        f = n / 159
        a, b = line[max(0, n - 1)], line[min(159, n + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        m = math.hypot(tx, ty) or 1
        nx, ny = ty / m, -tx / m                                         # to the cutting side, outside of the curve
        w = 2.5 * (1 - f) ** 0.62 + 0.25 + 0.8 * math.sin(math.pi * min(1, f * 1.5)) * (f < 0.67)
        q = -0.62 * w
        while q <= w:
            c = P.cell((x + nx * q, y + ny * q, z))
            e = q / w
            if c not in near or abs(e) < abs(near[c][0]):
                near[c] = (e, f)
            q += 0.22
    for (i, j, k), (e, f) in near.items():
        jag = e > 0.8 and rnd('bj', int(f * 40)) < 0.3                   # a chipped edge
        if jag:
            continue
        lv = (5.4 if e > 0.45 else 3.6 if e > -0.2 else 2.2) + (rnd('bl', i, j) - 0.5) * 0.9 - 0.8 * (f < 0.15)
        groove = -0.30 < e < -0.02 and 0.10 < f < 0.78
        for d in (-1, 0, 1) if e < 0.45 and f < 0.9 else (0,):
            P.put((i, j, k + d), 'void' if groove else 'bone', 0.0 if groove else lv - 0.5 * (d != 0))
        if groove and -0.22 < e < -0.08:
            P.decals += [((i, j, k - 1), (0, 0, -1), 2), ((i, j, k + 1), (0, 0, 1), 2)]


def arm(s):
    up, low = free('braco_d' if s > 0 else 'braco_e'), free('antebraco_d' if s > 0 else 'antebraco_e')
    A = mx(ARM, s)
    up.blob(A[0], 1.9, 'bone', 3.0)
    up.tube(A, 1.05, 0.85, 'bone', (2.6, 4.0), rings=3)
    up.blob(A[2], 1.4, 'bone', 4.0)
    for n, (f, L) in enumerate(((0.10, 13.0), (0.28, 15.0), (0.46, 12.6), (0.64, 13.6), (0.80, 10.0), (0.94, 7.4))):   # the mantle goes on over the arm
        x, y, z = (A[0][e] + (A[2][e] - A[0][e]) * f for e in range(3))
        y += 1.2 * math.sin(math.pi * f) + 0.6
        for dz in (-1.2, 0.2, 1.5):
            l = L * (0.75 + 0.45 * rnd('sl', s, n, dz))
            up.tube([(x, y, z + dz * 0.8), (x + 0.5 * s, y - 0.45 * l, z + dz * 1.3), (x + (0.8 * rnd('sm', n, dz) - 0.4), y - l, z + dz * 1.5)], 1.2, 0.26, 'void', (4.4 - 1.6 * rnd('sn', n, dz), 1.8), rpow=0.8)
    if s > 0:
        wrist = (16.6, 14.8, -4.4)
        low.tube([A[2], (15.4, 17.4, -3.2), wrist], 1.0, 1.1, 'bone', (2.6, 3.8))
        blade(low)
        for n in range(6):                                               # ribs clenched round the root of the blade
            f = n / 5
            c = (15.0 + 5.6 * f, 17.6 - 3.9 * f + 0.8 * f * f, -3.0 - 2.4 * f)
            r = 2.0 + 0.5 * math.sin(math.pi * f)
            low.tube([(c[0] + r * 0.75 * math.cos(a), c[1] + r * 0.95 * math.cos(a), c[2] + 1.25 * r * math.sin(a)) for a in (math.radians(q) for q in range(20 + 25 * (n % 2), 321, 50))],
                     0.42, 0.24, 'gold' if n == 5 else 'bone', (1.0, 5.4))
    else:
        w = (-15.6, 14.8, -4.6)
        low.tube([A[2], (-14.9, 17.6, -3.0), w], 0.85, 0.65, 'bone', (2.6, 3.8))
        low.tube([(A[2][0] - 0.8, A[2][1] - 0.6, A[2][2] + 0.7), (-15.8, 17.6, -2.2), (w[0] - 0.4, w[1], w[2] + 0.6)], 0.45, 0.4, 'bone', (2.2, 3.4))
        low.blob(w, (1.3, 1.1, 1.3), 'bone', 3.2)
        for dx, dy, dz in ((1.4, -1.5, -1.6), (0.4, -2.0, -2.2), (-0.8, -2.0, -2.0), (-1.8, -1.4, -1.0)):     # long claws, half open
            b = (w[0] + dx, w[1] + dy, w[2] + dz)
            c = (b[0] + dx * 0.5, b[1] - 2.3, b[2] - 0.8)
            low.tube([w, b], 0.55, 0.45, 'bone', (2.4, 3.6))
            low.tube([b, c], 0.45, 0.4, 'bone', (3.0, 4.2))
            low.tube([c, (c[0] - dx * 0.4, c[1] - 2.2, c[2] + 0.5)], 0.42, 0.12, 'bone', (3.4, 5.9))
            low.blob(b, 0.6, 'bone', 3.8)
    return up, low


# ---------------------------------------------------------------------- the mantle
RIM = [(0.0, 16.4), (8.0, 14.4), (16.0, 12.9), (22.0, 12.0), (27.0, 10.4), (31.0, 8.0), (34.0, 5.6), (36.0, 3.0), (37.0, 0.8)]   # height, how wide


def mantle():
    """Black, in strands, heavier than cloth: [the top, his right, the back, his left]. The hem drags on the ground."""
    parts = {n: free(n) for n in ('manto', 'barra_d', 'barra_t', 'barra_e')}

    def width(y):
        for (a, r), (b, q) in zip(RIM, RIM[1:]):
            if y <= b:
                return r + (q - r) * (y - a) / (b - a)
        return 0.0
    for n in range(210):                                                 # strand by strand, from the front of one side to the other
        phi = 46 + 268 * n / 209                                         # 0 = the front
        a = math.radians(phi)
        side = abs(180 - phi)                                            # 0 the back, 134 the edge in front
        lock = vnoise(n / 4.0, 0, 0, 320)
        bulge = 1.0 + 0.10 * (lock - 0.5) + 0.05 * math.sin(n * 1.9)
        end = 0.3 + (5.5 * max(0.0, vnoise(n / 2.5, 5, 0, 321) - 0.45) * 2 if rnd('me', n) < 0.8 else 6.0 * rnd('mf', n))
        shade = 1.3 + 2.8 * rnd('ms', n // 2) + 0.8 * (n % 3 == 0)
        y = 37.0
        while y > end:
            y -= 0.4
            up = max(0.0, y - 27.0)
            if side > 134 - 30 * vnoise(n / 3, y / 9, 0, 322) * (y < 20) - 0.6 * up:       # the opening, ragged; it closes round the crowned skull
                continue
            if 74 < side < 108 and 16.5 < y < 27.5 and abs(y - (22.6 - 0.1 * (side - 90))) < 4.4:       # where the arms come out
                continue
            r = width(y) * bulge
            x, z = r * math.sin(a), 1.2 - 0.80 * r * math.cos(a)
            low = y < 21.0
            name = 'manto' if not low else 'barra_t' if side < 50 else 'barra_d' if phi < 180 else 'barra_e'
            lv = shade + 0.9 * vnoise(n / 2.0, y / 5.0, 1, 323) + 0.035 * (y - 18)
            for k in (0, 1) if lock > 0.52 else (0,):                    # the thicker locks stand out
                q = 1 + 0.5 * k / max(1.0, r)
                P = parts[name]
                c = P.cell((x * q, y, 1.2 + (z - 1.2) * q))
                P.put(c, 'hide' if k and lock > 0.6 else 'void', lv, over=False)
                if low and y > 18.6:                                     # shared with the top, so that no gap opens when it sways
                    parts['manto'].put(c, 'hide' if k and lock > 0.6 else 'void', lv, over=False)
                if low and abs(side - 50) < 5:                           # and with its neighbour
                    parts['barra_t' if name != 'barra_t' else 'barra_d' if phi < 180 else 'barra_e'].put(c, 'hide' if k and lock > 0.6 else 'void', lv, over=False)
    top = parts['manto']                                                 # loose locks over the top and down the front edges
    for s in (1, -1):
        for n in range(9):
            f = n / 8
            x0, y0, z0 = (2.0 + 5.6 * f) * s, 36.4 - 5.4 * f, 1.4 - 2.8 * f
            L = 9 + 13 * f + 5 * rnd('lk', s, n)
            x1 = x0 + (1.8 + 2.6 * f) * s
            top.tube([(x0, y0, z0), (x1, y0 - 0.30 * L, z0 - 0.6), (x1 + (0.8 + 1.4 * f) * s, y0 - L, z0 - 0.4 + rnd('lz', s, n))], 1.0, 0.2, 'hide' if n % 3 == 0 else 'void', (3.6, 1.8), rpow=0.7)
    return list(parts.values())


def hung(P):
    """The piece about its own pivot, and where that stands."""
    p = PIVOT[P.name]
    d = [int(round(v / V)) for v in p]
    m = lambda c: (c[0] - d[0], c[1] - d[1], c[2] - d[2])
    P.cells = {m(c): v for c, v in P.cells.items()}
    P.decals = [(m(c), n, lv) for c, n, lv in P.decals]
    return P, Sc(2.0) @ T(*(v * V for v in d))


def form(dark):
    a = [(-5.0, -3.0, 16.6, 12.6, -0.6), (-1.7, -4.2, 15.4, 12.0, 0.5), (1.9, -4.4, 15.2, 13.4, -0.4), (5.2, -2.8, 16.4, 11.0, 0.6)]
    b = [(-3.4, -4.4, 15.6, 9.6, 0.4), (0.2, -4.9, 14.8, 10.4, -0.5), (3.6, -4.1, 15.6, 12.0, 0.5), (-6.4, -1.4, 17.6, 11.4, -0.4), (6.5, -1.2, 17.4, 12.8, 0.3)]
    parts = [nest(), heart(), heap(), mask(), *leg(1), *leg(-1), hanging('ossos_a', a, 1), hanging('ossos_b', b, 2), *arm(1), *arm(-1), *mantle()]
    out = []
    for P in parts:
        dark(P)
        P, M = hung(P)
        out.append((P, M, 'b', 0.05, 0.05) if P.name == 'coracao' else (P, M, 'y', 0.0, 0.0))
    return out
