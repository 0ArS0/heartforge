"""The Ring of Names: where a village crowned a beast and asked it for spring. The stones, the spring pole with its hoop of ribbons, and the people who knelt
to wait, still kneeling under the snow. Built of whole and half blocks of the game, so the drawing is the building. Units: blocks; the way in = +z.
usage: python circulo.py <game jar> <out dir> <longe|perto|lado> [size]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
import torre  # noqa: E402
from covil_vol import ID, Vol  # noqa: E402

BLOCKS = {'snow': 'snow', 'pack': 'packed_ice', 'ice': 'blue_ice', 'stone': 'stone', 'andes': 'andesite', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'tuff': 'tuff', 'deep': 'cobbled_deepslate', 'dirt': 'coarse_dirt',
          'gravel': 'gravel', 'log': 'spruce_log', 'dark': 'dark_oak_log', 'plank': 'spruce_planks', 'leaf': 'spruce_leaves', 'wool': 'red_wool', 'hay': 'hay_block_side', 'lava': 'sea_lantern', 'bone': 'bone_block_side'}


def use():
    torre.BLOCKS = BLOCKS
    torre.use()


def textures(jar):
    t = torre.textures(jar)
    t[ID['leaf']] = (t[ID['leaf']] + 24) * np.array((0.30, 0.40, 0.33))
    t[ID['snow']] *= np.array((0.60, 0.66, 0.76))
    for m in ('stone', 'andes', 'cob', 'cobm', 'tuff', 'deep'):
        t[ID[m]] *= np.array((0.62, 0.66, 0.74))
    t[ID['pack']] *= np.array((0.62, 0.68, 0.74))
    return t


def land(x, z):
    r = np.hypot(x, z)
    return 1.5 + 0.6 * np.sin(x * 0.16 + 1) * np.cos(z * 0.19) * np.clip((r - 14) / 8, 0, 1) + 4.2 * np.clip((r - 24) / 14, 0, 1) ** 1.5 * np.clip(1 - z / 22.0, 0, 1) + 0.5 * (r < 17)


STONES = ((20, 7.5, .10), (52, 9, -.06), (82, 6.5, .16), (112, 8.5, -.12), (142, 7, .05), (218, 8, .08), (248, 5, -.2), (278, 9.5, .06), (308, 7, -.14), (340, 8, .1))


def ring(wide=80, high=30, seed=23, live=True):
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, half, fl = v.noise, wide / 2, np.floor
    gy = lambda x, z: round(float(land(np.array(x), np.array(z))) * 2) / 2

    def soil(x, y, z):
        a, c = fl(x), fl(z)
        q, r = n(a, a * 0, c, 5.0), np.hypot(a, c)
        m = np.where(r < 15, np.where(q > 0.64, ID['pack'], np.where(q < 0.30, ID['gravel'], ID['snow'])), ID['snow'])
        return np.where((r < 15) & (n(a * 2.3, a * 0 + 4, c * 2.1, 1.0) > 0.84), ID['dirt'], m)
    v.where((-half, 0, -half), (half, 9, half), lambda x, y, z: y < np.round(land(fl(x) + 0.5, fl(z) + 0.5) * 2) / 2, soil)
    rock = torre.pick(v, 7, size=3.0, stone=3, andes=2, cob=1.4, tuff=1.6, cobm=0.7, deep=0.8)

    def slab(x0, z0, ang, h, w, th, tilt, y0=None, lie=False):
        """A standing stone: broad, rough, leaning; snow on its shoulders."""
        c, s = math.cos(ang), math.sin(ang)
        b = gy(x0, z0) if y0 is None else y0

        def f(x, y, z):
            x, y, z = fl(x * 2) / 2 + .25, fl(y * 2) / 2 + .25, fl(z * 2) / 2 + .25
            k = (y - b) * tilt
            a, d = (x - x0) * c - (z - z0) * s - k, (x - x0) * s + (z - z0) * c - k * 0.6
            t = np.clip((y - b) / h, 0, 1)
            ww = w * (1 - 0.34 * t ** 2) + 0.8 * (n(x, y, z, 3.0) - 0.5)
            top = h * (1 - 0.13 * np.clip(a / w, -1, 1)) + 0.7 * (n(x, y * 0, z, 2.0) - 0.5)
            return (abs(a) < ww) & (abs(d) < th * (1 - 0.25 * t) + 0.5 * (n(x + 9, y, z, 2.0) - 0.5)) & (y > b - 2) & (y < b + top)
        v.where((x0 - 5, 0, z0 - 5), (x0 + 5, b + h + 2, z0 + 5), f, rock, lambda x, y, z: 0.8 - 1.6 * np.clip(1 - (y - b) / 3, 0, 1))

    tops = []
    for deg, h, tilt in STONES:
        a = math.radians(deg)
        x, z = 16.5 * math.sin(a), 16.5 * math.cos(a)
        slab(x, z, a, h, 1.7, 0.95, tilt)
        tops.append((deg, P3(x + h * .8 * tilt, gy(x, z) + h * 0.80, z)))
    # the gate at the back: two great stones and the one across them
    for s in (1, -1):
        slab(3.6 * s, -17, 0.0, 12.0, 1.7, 1.3, -0.015 * s)
    v.where((-7.5, 13, -20), (7.5, 18, -14), lambda x, y, z: (abs(x + 0.25) < 6.4 + 0.6 * (n(x * 0, y, z, 1.5) - .5)) & (abs(z + 17) < 1.5) & (y > 13.5 + 0.05 * x) & (y < 15.7 + 0.05 * x + 0.7 * (n(x, y * 0, z, 2.0) - .5)), rock, 0.5)
    tops += [(172, P3(5.0, 10.4, -16.2)), (188, P3(-5.0, 10.4, -16.2))]
    # a stone that fell, broken in two
    v.tube([(10.5, 2.2, 9.0), (14.0, 2.4, 11.6)], 1.3, 1.5, rockfn(rock), flat=(1, .62, 1))
    v.tube([(-9.4, 2.3, 12.0), (-13.4, 2.6, 14.2)], 1.5, 1.2, rockfn(rock), flat=(1, .62, 1))
    # the table of the gifts, and what froze on it
    v.where((-3.5, 1, -13.5), (3.5, 4.5, -9.5), lambda x, y, z: (abs(x) < 3.0) & (abs(z + 11.5) < 1.5) & (y > 3) & (y < 4), 'stone', 0.8)
    for s in (1, -1):
        v.where((-3, 1, -13), (3, 3.2, -10), lambda x, y, z: (abs(x - 2 * s) < .55) & (abs(z + 11.5) < 1.05) & (y > 1.4) & (y < 3), 'cob', -.6)
    for x, z, h, m in ((-2, -11.4, 1, 'hay'), (-.9, -12, .5, 'plank'), (.3, -11, .5, 'bone'), (1.4, -11.8, 1, 'plank'), (2.2, -11, .5, 'wool')):
        v.where((x - .6, 3.9, z - .6), (x + .6, 5.2, z + .6), lambda X, Y, Z: (abs(X - x) < .5) & (abs(Z - z) < .5) & (Y > 4) & (Y < 4 + h), m)
    # the spring pole: a whole spruce, its hoop hung with ribbons, leaning since the beast pulled free
    p0, p1 = P3(-11.6, 1.5, -5.5), P3(-14.0, 19.5, -7.5)
    v.tube([p0, p1], 0.55, 0.42, 'log', (0, .5))
    hoop = p0 + (p1 - p0) * 0.86
    for i in range(60):
        a = i * math.pi / 30
        q = hoop + (3.4 * math.cos(a), 0.8 * math.cos(a), 3.4 * math.sin(a))
        v.ball(q, 0.34, 'dark', .4)
        if i % 7 == 0 and i < 56:
            L = 3.0 + 4.0 * ((i // 7 * 3) % 5) / 4
            v.tube([q, q + (.5, -L * .5, .5), q + (1.3, -L, 1.1)], .27, .25, 'wool', (.6, -.8))
    for k in range(4):
        a = k * math.pi / 2
        v.tube([hoop, hoop + (3.4 * math.cos(a), 0.8 * math.cos(a), 3.4 * math.sin(a))], .26, .26, 'dark')
    # ropes from stone to stone, a ribbon for each name
    tops.sort(key=lambda t: t[0])
    for (d0, a), (d1, b) in zip(tops, tops[1:]):
        if d1 - d0 > 62 or (d0 == 172):
            continue
        L = np.linalg.norm(b - a)
        for i in range(int(L * 4) + 1):
            t = i / int(L * 4)
            q = a + (b - a) * t - (0, 7.0 * t * (1 - t), 0)
            v.ball(q, .26, 'dark', -.5)
            if i % 7 == 3:
                h = 1.0 + .5 * ((i * 5 + d0) % 4)
                v.where(q - (1, h + 1, 1), q + 1, lambda x, y, z: (abs(x - q[0]) < .3) & (abs(z - q[2]) < .3) & (y < q[1]) & (y > q[1] - h), 'wool', lambda x, y, z: .8 - .6 * (q[1] - y))
    for deg in (35, 130, 232, 325):                                              # cold lamps on posts
        a = math.radians(deg)
        x, z = 11.8 * math.sin(a), 11.8 * math.cos(a)
        v.where((x - 1, 1, z - 1), (x + 1, 6, z + 1), lambda X, Y, Z: (abs(X - x) < .28) & (abs(Z - z) < .28) & (Y > 1.5) & (Y < 4), 'dark')
        v.where((x - 1, 3.9, z - 1), (x + 1, 6, z + 1), lambda X, Y, Z: (abs(X - x) < .3) & (abs(Z - z) < .3) & (Y > 4) & (Y < 4.7), 'lava')
    if live:
        r = np.random.default_rng(4)
        for i in range(74):
            a, d = r.uniform(0, 6.283), r.uniform(23.5, 39)
            x, z = d * math.sin(a), d * math.cos(a)
            if abs(x) > 38 or abs(z) > 38 or (z > 9 and abs(x) < 7 + .25 * z):
                continue
            fir(v, x, gy(x, z), z, r.uniform(9, 19), r)
    # snow on everything that looks at the sky
    up = np.zeros_like(v.m, bool)
    up[:, 1:] = (v.m[:, 1:] == 0) & (v.m[:, :-1] > 0) & ~np.isin(v.m[:, :-1], [ID[k] for k in ('snow', 'pack', 'gravel', 'dirt', 'lava', 'wool')])
    sky = np.cumsum((v.m > 0)[:, ::-1], axis=1)[:, ::-1] == 0
    up &= sky & (v.rng.random(v.m.shape) < .86)
    v.m[up], v.l[up] = ID['snow'], 1.0
    return v


P3 = lambda *a: np.array(a, float)


def rockfn(rock):
    return lambda who, x, y, z: rock(x, y, z)


def fir(v, x, y, z, h, r):
    """A spruce bent by snow: boughs in skirts, each lower than the one above is wide."""
    v.tube([(x, y - 1, z), (x, y + h, z)], .5, .3, 'log')
    k = int(h / 1.9)
    for i in range(k):
        t = i / k
        R, yy = (1 - t) * h * .23 + .7, y + h * (.16 + .84 * t)
        v.where((x - R - 1, yy - 1.5, z - R - 1), (x + R + 1, yy + 2, z + R + 1), lambda X, Y, Z: np.hypot(X - x, Z - z) < (R * np.clip(1 - (Y - yy) / 2.0, 0, 1) + .9 * (v.noise(X, Y, Z, 1.5) - .5)) * ((Y > yy - .6)), 'leaf', lambda X, Y, Z: -1.2 + 1.2 * np.hypot(X - x, Z - z) / R)


def kneeling(seed=1):
    """One of those who waited: on the knees, head down, a cloak of snow."""
    v = Vol(2, 2, 1, seed=seed)
    n = v.noise
    v.ball((0, 3, -3), (5.6, 3.6, 7.2), 'dark', -1)
    v.tube([(0, 4, -4), (0, 10, -2.5), (0, 15, .5)], 5.4, 3.9, 'dark', (-1, 0), flat=(1.06, 1, .86))
    for s in (1, -1):
        v.tube([(4.4 * s, 14, 0), (5.2 * s, 9.5, 3.2), (1.0 * s, 9.0, 6.6)], 1.9, 1.4, 'dark', (0, .6))
    v.ball((0, 18.6, 2.8), (3.5, 3.7, 3.6), 'dark', 0)
    v.ball((0, 17.6, 5.0), (2.2, 2.4, 1.9), 'deep', -3)
    v.tube([(-3.6, 15, 1), (0, 14.4, 4.0), (3.6, 15, 1)], 1.2, 1.2, 'wool', (0, 0))
    v.tube([(2.0, 14.6, 3.2), (2.7, 9, 4.4)], 1.1, .8, 'wool', (0, -1))
    up = np.zeros_like(v.m, bool)
    for k in (1, 2):
        up[:, k:] |= (v.m[:, k:] == 0) & (v.m[:, :-k] > 0)
    g = np.meshgrid(*[np.arange(q) for q in v.m.shape], indexing='ij')
    up &= n(*g, 4) > .36
    v.m[up], v.l[up] = ID['snow'], 1
    return v


def falling(im, seed=2, much=900):
    """Snow in the air, near flakes large and soft."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = im.size
    r = np.random.default_rng(seed)
    for size, k, soft, a in ((1.0, 1.0, 0, 120), (1.9, .30, 1, 130), (4.2, .05, 3, 90)):
        m = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(m)
        for _ in range(int(much * k)):
            x, y, s = r.uniform(0, W), r.uniform(0, H), size * r.uniform(.7, 1.4) * W / 1280
            d.line((x, y, x + s * 2.4, y + s * 1.5), fill=int(a * r.uniform(.5, 1)), width=max(1, int(s)))
        im = Image.composite(Image.new('RGB', (W, H), (214, 228, 244)), im, m.filter(ImageFilter.GaussianBlur(soft)) if soft else m)
    return im


if __name__ == '__main__':
    import cena
    import coroado
    jar, out, what = sys.argv[1:4]
    big = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    use()
    cena.ID = {'grass': ID['snow'], 'dirt': ID['snow'], 'podzol': ID['pack']}
    tex = textures(jar)
    things = [cena.Thing(ring(), tex, shine=(.55, 1.25, 1.75))]
    who = kneeling()
    spots = ((-4.5, -7.5, 200), (4.6, -7.9, 158), (7.9, -4.5, 120), (-3.6, 9.8, 20), (9.6, .8, 88), (-10.0, 3.0, -82), (-7.9, 7.6, -45), (8.0, 6.6, 50), (4.7, 10.3, 24))
    for x, z, _ in spots:
        y = round(float(land(np.array(math.floor(x) + .5), np.array(math.floor(z) + .5))) * 2) / 2
        things.append(cena.Thing(who, tex, (x, y, z), math.degrees(math.atan2(-x, -z))))                          # all of them turned to him
    coroado.use()
    view = {
        'longe': dict(k=(0.3, 3.0, -16), eye=(1.0, 4.2, 23), look=(-.6, 7.4, 0), fov=50, mist=62.0, moon=.75),
        'perto': dict(k=(-.6, 0.0, -24), eye=(2.6, 3.0, 10.4), look=(-.9, 5.7, 0), fov=58, mist=50.0, moon=.85),
        'lado': dict(k=(-.5, 0.0, -68), eye=(1.0, 3.6, 10.5), look=(-.3, 5.0, 0), fov=56, mist=50.0, moon=.85),
    }[what]
    x, z, yaw = view.pop('k')
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    at = lambda px, py, pz: (x + (c * px + s * pz) / 16, 2 + py / 16, z + (-s * px + c * pz) / 16)
    cold = (.45, .78, 1.0)
    lamps = [(at(13, 48, 2), cold, 15.0, .6), ((x * .5 - 1.0, 9.0, z - 9.0), (.50, .70, 1.0), 120.0, .3)]           # the heart, and the light the storm keeps behind him
    lamps.append((tuple(np.array(view['eye']) + (2.5, 4.5, 1.0)), (.70, .80, 1.0), {'longe': 130.0}.get(what, 46.0), .3))   # the moon breaks through on his face
    for deg in (35, 130, 232, 325):
        a = math.radians(deg)
        lamps.append(((11.8 * math.sin(a), 4.4, 11.8 * math.cos(a)), cold, 9.0, .8))
    things.append(cena.Thing(coroado.beast(), coroado.textures(), (x, 2, z), yaw, shine=(.55, 1.25, 1.75)))
    im = cena.paint(things, W=int(1280 * big), H=int(900 * big), lamps=lamps, fogc=(.034, .050, .084), bright=1.35, **view)
    falling(im).save(os.path.join(out, what + '.png'))
    print(what, 'seconds', round(time.time() - t0, 1))
