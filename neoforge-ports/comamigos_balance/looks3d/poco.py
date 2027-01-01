"""The Well at the End of the Road: where the King Who Was Never Set Down was being carried to. A basin as wide as a village, and over it a giant of stone pouring a jar
from which nothing falls. The water had gone before they came. Round the rim stand the jars of everyone who walked there before, each left by someone who could not go back.
Built of whole and half blocks of the game (the jars apart). Units: blocks; the way in = +z.
usage: python poco.py <game jar> <out dir> <longe|perto|jarros> [size]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
import torre  # noqa: E402
from covil_vol import ID, Vol  # noqa: E402

BLOCKS = {'sand': 'sand', 'sandst': 'sandstone_top', 'cut': 'cut_sandstone', 'stone': 'sandstone', 'chis': 'chiseled_sandstone', 'base': 'sandstone_bottom', 'mud': 'packed_mud', 'mudb': 'mud_bricks', 'crack': 'brown_terracotta',
          'salt': 'bone_block_side', 'blue': 'blue_wool', 'blued': 'blue_terracotta', 'gold': 'gold_block', 'wood': 'stripped_dark_oak_log', 'dark': 'black_terracotta', 'lava': 'shroomlight', 'giant': 'sandstone_top', 'jar': 'terracotta'}
fl = np.floor
P = lambda *a: np.array(a, float)


def use():
    torre.BLOCKS = BLOCKS
    torre.use()


def textures(jar):
    t = torre.textures(jar)
    for m in ('sand', 'sandst', 'cut', 'stone', 'chis', 'base'):
        t[ID[m]] = t[ID[m]] * np.array((0.84, 0.72, 0.60))
    t[ID['mud']] = t[ID['mud']] * 0.95
    t[ID['blue']] = t[ID['blue']] * np.array((0.95, 0.72, 0.52))
    t[ID['jar']] = t[ID['jar']] * np.array((0.60, 0.58, 0.56))
    t[ID['salt']] = t[ID['salt']] * np.array((0.86, 0.80, 0.72))
    t[ID['gold']] = t[ID['gold']] * np.array((0.72, 0.60, 0.42))
    return t


def half(y):
    return np.round(np.asarray(y, float) * 2) / 2


RIM = 16.0


def land(x, z):
    """Dry bed, three steps up to the rim, and outside it the desert, which has already come over on one side."""
    r, a = np.hypot(x, z), np.arctan2(x, z)
    bed = 1.5
    rim = np.clip(np.ceil((r - RIM) / 0.9) * 0.5, 0, 1.5) * (r < RIM + 5)
    out = 1.5 + 1.1 * np.sin(x * 0.15 + 1.0) * np.cos(z * 0.10 - .4) + 1.6 * np.exp(-((x + 25) ** 2 + (z - 6) ** 2) / 90) + 2.2 * np.exp(-((x - 27) ** 2 + (z + 8) ** 2) / 110)
    drift = 3.4 * np.exp(-((x + 15) ** 2 + (z - 3) ** 2) / 26.0) + 2.6 * np.exp(-((x - 14) ** 2 + (z + 9) ** 2) / 20.0)
    edge = np.clip((39 - np.maximum(abs(x), abs(z))) / 8, 0, 1)
    gate = (z > 8) & (abs(x) < 3.2)
    h = np.where(r < RIM + 5, bed + rim * np.where(gate, 0.34, 1), 1.0 + (out - 1.0) * edge)
    return np.maximum(h, 1.5 + drift * (r > 6)) + 0 * a


def place(wide=84, high=36, seed=41):
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2
    plates = [(math.cos(i * 2.4) * 1.9 * math.sqrt(i) * 1.02, math.sin(i * 2.4) * 1.9 * math.sqrt(i) * 1.02) for i in range(90)]

    def soil(x, y, z):
        a, c = fl(x) + .5, fl(z) + .5
        r = np.hypot(a, c)
        q = n(a, a * 0, c, 4.0)
        best, second = np.full(x.shape, 99.0), np.full(x.shape, 99.0)
        for px, pz in plates:                                                   # dried mud, parted in plates
            d = np.hypot(x - px, z - pz)
            second = np.where(d < best, best, np.minimum(second, d))
            best = np.minimum(best, d)
        floor = np.where(second - best < 0.42, ID['crack'], np.where(q > .60, ID['mudb'], ID['mud']))
        stain = (abs(a) < 1.6 + .10 * (c + 15)) & (c < -4) & (n(a * 2, a * 0, c, 1.5) > .36)
        floor = np.where(stain, ID['salt'], floor)
        ring = np.where(n(a, a * 0 + 3, c, 2.0) > .62, ID['stone'], ID['cut'])
        flat = y < np.where(r < RIM, 1.5, 3.0)
        way = (c > RIM) & (abs(a + 2.0 * np.sin(c * .13 - 2.1)) < 2.3) & (n(a * 3, a * 0 + 1, c * 3, 1.0) > .34)
        return np.where((r < RIM) & flat, floor, np.where((r < RIM + 5) & flat & (q < .66), ring, np.where(way, ID['cut'], ID['sand'])))
    v.where((-h, 0, -h), (h, 8, h), lambda x, y, z: y < half(land(fl(x) + .5, fl(z) + .5)), soil)
    gy = lambda x, z: float(half(land(np.array(fl(x) + .5), np.array(fl(z) + .5))))
    box = lambda lo, hi, m, l=0.0, over=True: v.where(np.array(lo) - 1, np.array(hi) + 1, lambda x, y, z: (x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1]) & (z > lo[2]) & (z < hi[2]), m, l, over)
    wall = torre.pick(v, 5, size=3.0, cut=4, stone=2.5, sandst=2.0, base=.9)
    body = torre.pick(v, 11, size=4.0, sandst=6, cut=1.4, stone=.6)
    course = lambda x, y, z: 0.8 * ((fl(y * 2) % 4) < 1) - 0.25

    # ---- the giant that pours
    Z = -23.0
    for k, (w, d, y) in enumerate(((9.5, 7.5, 2.5), (8.0, 6.0, 4.0), (7.0, 5.0, 5.5))):
        v.where((-w, 0, Z - d), (w, y + 1, Z + d), lambda x, Y, z: (abs(x) < w) & (abs(z - Z) < d) & (Y < y), wall, lambda x, Y, z: 1.0 * (Y > y - .5) - .2)
    box((-5.5, 4.0, Z + 5.0), (5.5, 5.0, Z + 5.5), 'chis', .8)
    for s in (1, -1):
        v.tube([(3.2 * s, 7.4, Z - 2.5), (4.2 * s, 8.2, Z + 3.2)], 2.3, 1.9, 'giant')        # knees
        v.tube([(4.2 * s, 8.0, Z + 3.2), (3.8 * s, 6.2, Z - 2.0)], 1.5, 1.2, 'giant')
    v.tube([(0, 7.2, Z - 2.4), (0, 12.5, Z - 1.8), (0, 17.6, Z + .6)], 3.9, 3.7, 'giant', mid=3.0, flat=(1, 1, .82))
    for s in (1, -1):
        v.ball((4.0 * s, 17.4, Z + .6), (2.3, 2.1, 2.2), 'giant')
    hd = P(0, 21.6, Z + 2.4)
    v.tube([(0, 18.6, Z + .8), hd + (0, -1, -.4)], 1.9, 1.7, 'giant')
    v.ball(hd, (2.5, 3.1, 2.7), 'giant')
    v.where(hd - 6, hd + 6, lambda x, y, z: (lambda X, Y, Q: (((X / 3.3) ** 2 + ((Y - .5) / 3.6) ** 2 + ((Q + .7) / 3.3) ** 2) < 1) & ~((abs(X) < 2.0) & (Q > .4) & (Y < 1.9)))(x - hd[0], y - hd[1], z - hd[2]), wall, lambda x, y, z: 1.0 * ((fl(y * 2) % 3) < 1) - .2, False)
    for s in (1, -1):                                                             # the hood goes on down over the shoulders
        v.sheet([hd + (2.6 * s, 1, -1), hd + (3.2 * s, -2, -1), hd + (4.0 * s, -6, -1.6)], [hd + (1.0 * s, 1, -3), hd + (1.6 * s, -2, -3.4), hd + (2.0 * s, -8, -4.2)], .9, 'giant', .3, over=True)
    v.cut(hd - 5, hd + 5, lambda x, y, z: (x - hd[0]) * .8 + (y - hd[1]) * .75 + (z - hd[2]) * .35 + 1.0 * (n(x, y, z, 1.5) - .5) > 3.0)     # the side of the head that fell
    A, B = P(.3, 16.6, Z + 4.2), P(-.5, 11.2, Z + 11.4)                           # the jar: belly to mouth
    ax = (B - A) / np.linalg.norm(B - A)
    L = np.linalg.norm(B - A)

    def jarf(x, y, z):
        q = [x - A[0], y - A[1], z - A[2]]
        t = (q[0] * ax[0] + q[1] * ax[1] + q[2] * ax[2])
        r = np.sqrt(np.maximum(0, q[0] ** 2 + q[1] ** 2 + q[2] ** 2 - t * t))
        R = np.where(t < 6.4, 3.3 * np.sqrt(np.clip(1 - ((t - 2.9) / 4.1) ** 2, 0, 1)), 1.45) + 0.75 * (t > L - .9)
        R = np.maximum(R, np.where((t > 5) & (t < L), 1.45, 0))
        return t, r, R
    v.where(A - 6, B + (6, 6, 6), lambda x, y, z: (lambda t, r, R: (r < R) & (t > -1.5) & (t < L) & ~((t > 4.5) & (r < .95)))(*jarf(x, y, z)), lambda x, y, z: (lambda t, r, R: np.where(abs(t - 2.6) < .5, ID['blued'], np.where(abs(t - 4.1) < .3, ID['gold'], ID['jar'])))(*jarf(x, y, z)), .2)
    v.tube([(-4.4, 17.2, Z + .8), (-6.2, 13.6, Z + 4.2), (-3.0, 12.3, Z + 8.0)], 1.5, 1.15, 'giant')           # the arm that still holds
    for k in range(3):
        v.tube([P(-3.2, 12.4, Z + 7.4 + k * .9), P(-1.9, 11.6, Z + 7.7 + k * .9)], .5, .4, 'giant')
    v.tube([(4.4, 17.2, Z + .8), (6.0, 14.8, Z + 3.0)], 1.5, 1.3, 'giant')                                   # the one that broke off
    hx, hz = 7.6, -8.6                                                            # its hand lies in the bed, open
    v.tube([(hx + 3.6, 1.6, hz - 2.4), (hx + .8, 2.1, hz - .4)], 1.15, 1.3, 'giant')
    for k in range(4):
        q = P(hx + .2 - .55 * k, 2.2, hz - .9 + .85 * k)
        v.tube([q, q + (-1.5, 1.0 + .2 * (k % 2), .8), q + (-2.0, 2.0, 1.2)], .5, .36, 'giant')
    v.where((-12, 0, Z - 9), (13, 30, 0), lambda x, y, z: v.m[v._box((-12, 0, Z - 9), (13, 30, 0))[0]] == ID['giant'], body, course)
    sl = v._box(hd - 4, hd + 4)[0]                                                # eyes worn down to two holes, and a line for the mouth
    v.where(hd - 4, hd + 4, lambda x, y, z: (v.m[sl] > 0) & (z > hd[2] + .8) & (((abs(abs(x - hd[0]) - 1.1) < .6) & (abs(y - hd[1] - .4) < .5)) | ((abs(x - hd[0]) < .9) & (abs(y - hd[1] + 1.6) < .26))), 'dark', -1)
    v.where((-6, 8, Z - 7), (6, 12, Z + 4), lambda x, y, z: (v.m[v._box((-6, 8, Z - 7), (6, 12, Z + 4))[0]] > 0) & (abs(y - 10.2) < .5) & (z < Z + 2.5), 'blued', .8)     # a belt with what is left of its blue
    # ---- the channel that used to bring it, on arches, and the desert through it
    AZ, top = -27.5, 13.0
    for s in (1, -1):
        for k in range(6):
            x0 = s * (11.5 + 5.6 * k)
            H = top - (0 if (s, k) not in ((1, 2), (1, 3), (-1, 4)) else (6.5, 9, 5)[((1, 2), (1, 3), (-1, 4)).index((s, k))])
            v.where((x0 - 1.5, 0, AZ - 2), (x0 + 1.5, H + 1, AZ + 2), lambda x, y, z: (abs(x - x0) < 1.0 + .5 * (y < 3)) & (abs(z - AZ) < 1.0 + .5 * (y < 3)) & (y < H + 1.6 * (n(x, y * 0, z, 1.2) - .5)), wall, course)
            if (s, k) in ((1, 2), (1, 1), (1, 3), (-1, 3), (-1, 4)) or k == 5:
                continue
            x1 = s * (11.5 + 5.6 * (k + 1))
            m, w = (x0 + x1) / 2, abs(x1 - x0) / 2 - .9
            v.where((m - 4, top - 5, AZ - 2), (m + 4, top + 1, AZ + 2), lambda x, y, z: (abs(x - m) < 2.9) & (abs(z - AZ) < 1.0) & (y < top) & (((x - m) / w) ** 2 + ((y - (top - 4.2)) / 2.9) ** 2 > 1) & (y > top - 4.2), wall, course)
            v.where((m - 4, top - 1, AZ - 2), (m + 4, top + 2, AZ + 2), lambda x, y, z: (abs(x - m) < 3.0) & (abs(z - AZ) < 1.5) & (y > top) & (y < top + 1.5) & ((abs(z - AZ) > .9) | (y < top + .5)), 'cut', .4)
    for s in (1, -1):
        box((min(7 * s, 12.5 * s), top, AZ - 1.5), (max(7 * s, 12.5 * s), top + .5, AZ + 1.5), 'cut', .4)
    for i, (x, z, w) in enumerate(((21, -23, 1.6), (25.5, -24.5, 1.2), (23.5, -20.5, .9), (-31, -23.5, 1.3), (19, -25, .8))):
        g = gy(x, z)
        v.where((x - 3, g - 1, z - 3), (x + 3, g + 3, z + 3), lambda X, y, q: (abs((X - x) + .3 * (y - g)) < w) & (abs(q - z) < w * .8) & (y < g + w * .9), wall, course)
    # ---- along the road, posts with the blue of his house, set up by those who walked ahead
    for i, (x, z, H) in enumerate(((-5.2, 17.5, 7.5), (5.2, 17.5, 6.0), (-7.0, 25, 7.0), (4.6, 26, 3.0), (-9.5, 33, 6.5), (1.8, 34, 7.0))):
        g = gy(x, z)
        box((x - 1, g - 1, z - 1), (x + 1, g + 1, z + 1), 'chis', .3)
        box((x - .5, g, z - .5), (x + .5, g + H, z + .5), 'cut', .2)
        if H > 5:
            s = 1 if x > 0 else -1
            box((x - 1, g + H, z - 1), (x + 1, g + H + .5, z + 1), 'gold', .5)
            box((x - .25, g + H + .5, z - .25), (x + .25, g + H + 1.5, z + .25), 'gold', 1)
            v.where((x - 2, g + 1, z), (x + 2, g + H, z + 2), lambda X, y, q: (abs(X - x) < .95) & (q > z + .5) & (q < z + 1.0) & (y < g + H - .3) & (y > g + 1.6 + 2.0 * n(X + i * 5, y * 0, q * 0, .8)), 'blue', lambda X, y, q: .7 * np.sin(X * 4 + i))
    # the pegs of a tent nobody struck
    for s in (1, -1):
        v.tube([(-12 + 1.8 * s, 2.6, 13.2), (-12, 6.2, 13.6)], .28, .28, 'wood', (.4, .4))
    return v


def thrown(x, z):
    return float(half(land(np.array(fl(x) + .5), np.array(fl(z) + .5))))


def jars(seed=6, wide=46):
    """The jars, by the hundred, round the rim and down the steps (colours of andor.py)."""
    v = Vol(wide, 8, 2, scale=16.0, seed=seed)
    r = np.random.default_rng(seed)
    spots = []
    for _ in range(4000):
        a, d = r.uniform(-math.pi, math.pi), RIM + r.normal(1.2, 1.5)
        x, z = d * math.sin(a), d * math.cos(a)
        if (z > 8 and abs(x) < 4.2) or (z < -11 and abs(x) < 10.5) or abs(x) > wide / 2 - 1 or abs(z) > wide / 2 - 1:
            continue
        if abs(math.sin(a * 2.5 + .7)) < .30 or any((x - p) ** 2 + (z - q) ** 2 < .62 for p, q in spots):
            continue
        spots.append((x, z))
        if len(spots) > 190:
            break
    spots += [(5.5, 7.2), (-6.4, 5.8), (6.6, 6.5), (-3.9, 9.2)]
    for i, (x, z) in enumerate(spots):
        g, k = thrown(x, z), r.uniform(.60, 1.05)
        lie = r.random() < .30 or i > 190
        u = P(r.normal(), .10, r.normal()) if lie else P(r.normal() * .07, 1, r.normal() * .07)
        u /= np.linalg.norm(u)
        h, w = 1.05 * k, .44 * k
        o = P(x, g + (w * .9 if lie else 0), z) - (u * h * .4 if lie else 0)
        hole, side = r.random() < .35, P(r.normal(), r.normal() * .4, r.normal())
        side /= np.linalg.norm(side)
        mat = ('clay', 'clay', 'clay', 'boned', 'goldd')[i % 5] if i % 17 else 'clothd'

        def f(X, Y, Q):
            q = [X - o[0], Y - o[1], Q - o[2]]
            t = (q[0] * u[0] + q[1] * u[1] + q[2] * u[2]) / h
            d = np.sqrt(np.maximum(0, q[0] ** 2 + q[1] ** 2 + q[2] ** 2 - (t * h) ** 2))
            R = w * np.where(t < .74, .42 + .58 * np.sin(np.pi * np.clip(t / .74, 0, 1) ** .8), np.where(t < .9, .40, .58))
            on = (t > 0) & (t < 1) & (d < R) & ((d > R - .15) | (t < .12))
            return on & ~(hole & ((q[0] - u[0] * h * .45) * side[0] + (q[1] - u[1] * h * .45) * side[1] + (q[2] - u[2] * h * .45) * side[2] > w * .62))
        v.where(o - 1.6, o + 1.6, f, mat, lambda X, Y, Q: 1.3 * ((fl((Y - o[1]) * 8 / k) % 4) < 1) - .4 + .5 * math.sin(i))
    return v


def dusk(sun, size):
    """The day going out behind the giant: a white sun in dust, and above it already night."""
    import cena
    old, m = cena.sky, np.array(sun, float) / np.linalg.norm(sun)

    def sky(D, seed=5):
        c = old(D, seed)
        q = np.round(np.arctan2(D[:, 0], D[:, 2]) * 46) / 46
        up, toward = np.clip(D[:, 1], 0, 1), np.clip((D @ m + .3) / 1.3, 0, 1) ** 2
        c = c * (.9, 1.05, 1.25) + (np.exp(-up * 3.4) * (.35 + .65 * toward))[:, None] * np.array((.235, .088, .030)) + (np.exp(-((up - .42) / .22) ** 2) * toward)[:, None] * np.array((.030, .030, .046))
        ang = np.arccos(np.clip(D @ m, -1, 1))
        c = c + np.exp(-np.maximum(0, ang - size) * 7)[:, None] * np.array((.30, .125, .035))
        band = np.exp(-((D[:, 1] - .24 - .03 * np.sin(q * 5)) / .018) ** 2) + .7 * np.exp(-((D[:, 1] - .33 - .02 * np.sin(q * 4 + 2)) / .012) ** 2)
        disc = ang < size
        c[disc] = np.array((1.50, .86, .36))
        c = c * (1 - .42 * np.clip(band, 0, 1))[:, None]
        for k, (h, col) in enumerate(((.085, (.120, .052, .028)), (.045, (.070, .032, .022)))):      # dunes, long and soft
            hh = h * (.60 + .32 * np.sin(q * 2.3 + k * 2) + .14 * np.sin(q * 5.1 + k))
            c[D[:, 1] < np.round(hh * 110) / 110] = col
        return c
    return sky


def dust(im, seed=2, much=300):
    from PIL import Image, ImageDraw, ImageFilter
    W, H = im.size
    r = np.random.default_rng(seed)
    for size, k, soft, a in ((1.0, 1.0, 0, 110), (2.0, .25, 1, 80), (16.0, .05, 12, 60)):
        m = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(m)
        for _ in range(int(much * k)):
            x, y, s = r.uniform(0, W), H * (1 - r.random() ** 1.6 * .8), size * r.uniform(.7, 1.4) * W / 1280
            d.line((x, y, x + s * 9, y - s * r.uniform(-.3, .8)), fill=int(a * r.uniform(.5, 1)), width=max(1, int(s)))
        im = Image.composite(Image.new('RGB', (W, H), (226, 160, 98)), im, m.filter(ImageFilter.GaussianBlur(soft * W / 1280)) if soft else m)
    return im


if __name__ == '__main__':
    import andor
    import cena
    jar, out, what = sys.argv[1:4]
    big = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    use()
    cena.ID = {'grass': ID['sand'], 'dirt': ID['sand'], 'podzol': ID['sandst']}
    cold = (.34, 1.75, .98)
    things = [cena.Thing(place(), textures(jar), shine=cold)]
    andor.use()
    tex = andor.textures()
    things.append(cena.Thing(jars(), tex))
    view = {
        'longe': dict(k=(3.4, 2.5, 24), eye=(1.4, 4.2, 16.0), look=(-.8, 9.0, -3), fov=66, mist=95.0, moon=.62),
        'perto': dict(k=(0, 0, 14), eye=(3.6, 2.6, 9.6), look=(.1, 6.7, .8), fov=62, mist=80.0, moon=.66),
        'jarros': dict(k=(4.2, 1.5, 62), eye=(18.8, 4.7, 10.2), look=(2.6, 7.3, -4.6), fov=60, mist=80.0, moon=.62),
    }[what]
    x, z, yaw = view.pop('k')
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    g = thrown(x, z)
    at = lambda px, py, pz: (x + (c * px + s * pz) / 16, g + py / 16, z + (-s * px + c * pz) / 16)
    green = (.36, 1.0, .66)
    eye = np.array(view['eye'])
    lamps = [(at(-6, 88, 20), green, 2.4, .35), (at(18, 69, 44), green, 1.0, .3), (at(-18, 69, 45), green, 1.0, .3),
             ((-8, 13.0, -46.0), (1.0, .50, .20), 1500.0, .6), (tuple(eye + (-4.0, 6.0, 1.0)), (1.0, .74, .56), {'longe': 130.0}.get(what, 46.0), .2)]
    things.append(cena.Thing(andor.carried(), tex, (x, g, z), yaw, shine=cold))
    l = np.array(view['look'])
    f = (l - eye) / np.linalg.norm(l - eye)
    aim = f * (1, 0, 1) + np.cross(f, (0, 1, 0)) * {'longe': -.34, 'perto': -.42, 'jarros': .30}[what] + (0, {'longe': .13, 'perto': .24, 'jarros': .13}[what], 0)
    cena.sky = dusk(aim, {'longe': .15}.get(what, .16))
    im = cena.paint(things, W=int(1280 * big), H=int(900 * big), lamps=lamps, fogc=(.105, .050, .028), bright=1.25, **view)
    dust(im).save(os.path.join(out, what + '.png'))
    print(what, 'seconds', round(time.time() - t0, 1))
