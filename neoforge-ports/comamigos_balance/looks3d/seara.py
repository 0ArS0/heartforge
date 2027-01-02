"""The Harvest Nobody Reaped: the field the fourth guardian was set to watch. The wheat still stands; only a circle of it was ever cut, by him, walking round his own
post. A mill that stopped, the table of the harvest supper laid for a village that never sat down, and small crosses along the road, one for each who tried to reap.
Units: blocks; the way in = +z.
usage: python seara.py <game jar> <out dir> <longe|perto|mesa> [size]"""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
import torre  # noqa: E402
from covil_vol import ID, Vol  # noqa: E402

BLOCKS = {'grass': 'grass_block_top', 'dirt': 'coarse_dirt', 'farm': 'farmland', 'path': 'dirt_path_top', 'podzol': 'podzol_top', 'hay': 'hay_block_side', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'stone': 'stone_bricks',
          'scrack': 'cracked_stone_bricks', 'log': 'stripped_oak_log', 'bark': 'oak_log', 'plank': 'spruce_planks', 'dark': 'dark_oak_planks', 'roof': 'dark_oak_planks', 'cloth': 'brown_wool', 'white': 'white_wool',
          'wool': 'red_wool', 'lava': 'shroomlight', 'iron': 'netherite_block', 'bone': 'bone_block_side', 'pumpkin': 'pumpkin_side'}
MILL = (-13.0, -19.0)
fl = np.floor


def use():
    torre.BLOCKS = BLOCKS
    torre.use()


def textures(jar):
    t = torre.textures(jar)
    t[ID['grass']] = t[ID['grass']] * np.array((0.62, 0.56, 0.34)) * 0.8
    t[ID['white']] *= 0.62
    for m in ('farm', 'dirt', 'path', 'podzol'):
        t[ID[m]] *= 0.72
    return t


def land(x, z):
    r = np.hypot(x, z)
    return 1.5 + 0.7 * np.sin(x * 0.13 + 1) * np.cos(z * 0.11) * np.clip((r - 12) / 10, 0, 1) + 2.2 * np.exp(-((x - MILL[0]) ** 2 + (z - MILL[1]) ** 2) / 90)


def half(y):
    return np.round(np.asarray(y, float) * 2) / 2


def road(z):
    return 2.6 * np.sin((z - 9) * 0.16) * np.clip((z - 9) / 8, 0, 1)


def bare(x, z):
    """Where the wheat is down: the circle he walked, the road, the mill's yard, the table's place. 1 = bare."""
    r, a = np.hypot(x, z), np.arctan2(x, z)
    spiral = (r < 15.5) & ((r - 1.05 * a) % 6.6 < 1.9) & (r > 9)
    return (r < 9.2 + 0.5 * np.sin(a * 5)) | spiral | ((z > 6) & (abs(x - road(z)) < 1.7)) | (np.hypot(x - MILL[0], z - MILL[1]) < 7.0) | ((abs(x - 12.5) < 3.4) & (abs(z + 6.5) < 6.2))


def place(wide=72, high=34, seed=31):
    v = Vol(wide, high, 8, scale=16.0, seed=seed)
    n, h = v.noise, wide / 2

    def soil(x, y, z):
        a, c = fl(x), fl(z)
        q = n(a, a * 0, c, 4.0)
        m = np.where(bare(x, z), np.where(q > 0.60, ID['podzol'], np.where(q < 0.34, ID['path'], ID['dirt'])), np.where((c % 5) < 1, ID['dirt'], ID['farm']))
        return np.where(np.hypot(x, z) > 33 + 3 * q, ID['grass'], m)
    v.where((-h, 0, -h), (h, 7, h), lambda x, y, z: y < half(land(fl(x) + 0.5, fl(z) + 0.5)), soil)
    gy = lambda x, z: float(half(land(np.array(fl(x) + .5), np.array(fl(z) + .5))))
    box = lambda lo, hi, m, l=0.0, over=True: v.where(np.array(lo) - 1, np.array(hi) + 1, lambda x, y, z: (x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1]) & (z > lo[2]) & (z < hi[2]), m, l, over)
    # the hole his post left
    v.cut((-2, 0, -2), (2, 3, 2), lambda x, y, z: (np.hypot(x, z) < 1.0) & (y > 0.6))
    for i in range(9):
        a = i * 0.7
        box((1.7 * math.sin(a) - .35, 1.4, 1.7 * math.cos(a) - .35), (1.7 * math.sin(a) + .35, 1.9 + .5 * (i % 2), 1.7 * math.cos(a) + .35), 'dirt')
    # the mill: a stone foot, a body of planks that leans, the cap half gone, the sails of sacking still on their arms
    mx, mz = MILL
    b = gy(mx, mz)
    wall = torre.pick(v, 5, size=3.0, cob=3, cobm=1.6, stone=1.4, scrack=1)
    lean = lambda y: 0.035 * np.maximum(0, y - b - 6)

    def body(x, y, z):
        t = (y - b) / 20.0
        R = 5.0 - 1.9 * t
        X, Z = abs(x - mx - lean(y)), abs(z - mz)
        r = np.maximum(np.maximum(X, Z), (X + Z) * 0.7071)
        return (r < R) & (r > R - 1.0) & (y > b - 1) & (y < b + 20)
    v.where((mx - 7, b - 1, mz - 7), (mx + 8, b + 22, mz + 7), body, lambda x, y, z: np.where(y < b + 6 + 1.2 * (n(x, y * 0, z, 2.0) - .5), wall(x, y, z), np.where(n(x, y, z, 1.6) > 0.70, ID['dark'], ID['plank'])), lambda x, y, z: 0.7 * ((fl(y * 2) % 4) < 1) - 0.2)
    for k in range(3):
        y = b + 6.25 + 6.0 * k
        v.where((mx - 7, y - 1, mz - 7), (mx + 8, y + 1, mz + 7), lambda x, Y, z: (lambda X, Z: (lambda r: (r < 5.5 - 0.095 * (y - b)) & (r > 3.6 - 0.095 * (y - b)) & (abs(Y - y) < .3))(np.maximum(np.maximum(X, Z), (X + Z) * .7071)))(abs(x - mx - lean(Y)), abs(z - mz)), 'log', 0.6)
    v.where((mx - 7, b + 19, mz - 7), (mx + 9, b + 27, mz + 7), lambda x, y, z: (lambda q, r: (r < 4.1 * (1 - q / 6.5)) & (r > 4.1 * (1 - q / 6.5) - 0.9) & (q > 0) & (n(x, y, z, 2.2) > 0.36))(y - b - 20, np.hypot(x - mx - .5, z - mz)), 'roof', 0.3)
    v.cut((mx - 2, b - .5, mz + 2), (mx + 2, b + 4, mz + 7), lambda x, y, z: (abs(x - mx) < 1.05) & (y > b) & (y < b + 3) & (z > mz + 3))
    for dx, y in ((-1.6, b + 9), (1.2, b + 14)):
        v.cut((mx + dx - 1, y - 1, mz + 1), (mx + dx + 2, y + 2, mz + 7), lambda x, Y, z: (abs(x - mx - dx - .5) < .55) & (abs(Y - y - .6) < 1.0) & (z > mz + 2))
        box((mx + dx, y - .4, mz + 2.0), (mx + dx + 1, y + 1.5, mz + 2.6), 'lava' if dx > 0 else 'iron')
    hub = np.array((mx + .6, b + 17.5, mz + 5.2))
    v.tube([hub - (0, 0, 3), hub + (0, 0, .6)], .8, .8, 'bark', (0, .6))
    for i, (ang, L) in enumerate(((.35, 14.5), (.35 + math.pi / 2, 13.5), (.35 + math.pi, 7.0), (.35 + 3 * math.pi / 2, 14.5))):
        d, e = np.array((math.sin(ang), math.cos(ang), 0)), np.array((math.cos(ang), -math.sin(ang), 0))
        v.tube([hub, hub + d * L], .42, .32, 'log', (.3, .8))
        for k in range(3, int(L)):
            if (k * 7 + i) % 9 == 4:
                continue
            v.tube([hub + d * k, hub + d * k + e * 2.9], .26, .26, 'log', (.4, .4))
        v.tube([hub + d * 3 + e * 2.9, hub + d * (L - 1.5) + e * 2.9], .26, .26, 'log')
        v.where(hub - 16, hub + 16, lambda x, y, z: (lambda p, q: (p > 3) & (p < L - 1) & (q > 0) & (q < 2.8) & (abs(z - hub[2] - .4) < .3) & (n(x, y, z + i * 9, 1.8) > (.50 if i != 3 else .40)))((x - hub[0]) * d[0] + (y - hub[1]) * d[1], (x - hub[0]) * e[0] + (y - hub[1]) * e[1]), 'cloth', .5, False)
    # the harvest supper: one long table, benches, and nobody
    tx, tz, tb = 12.5, -6.5, gy(12.5, -6.5)
    box((tx - 1.0, tb + .5, tz - 5), (tx + 1.0, tb + 1.0, tz + 5), 'plank', .5)
    box((tx - .5, tb + 1.0, tz - 5), (tx + .5, tb + 1.02, tz + 5), 'white')
    for k in (-4.2, 0, 4.2):
        box((tx - .5, tb, tz + k - .25), (tx + .5, tb + .5, tz + k + .25), 'log')
    for s in (1, -1):
        box((tx + 1.9 * s - .25 - .25, tb, tz - 4.5), (tx + 1.9 * s + .25, tb + .5, tz + 4.5), 'dark')
    for k, (z, m, H) in enumerate(((-4, 'bone', .5), (-2.5, 'pumpkin', 1), (-1, 'lava', .5), (.5, 'hay', .5), (2, 'pumpkin', .5), (3.3, 'lava', .5), (4.2, 'bone', .5))):
        x = tx + (.25 if k % 2 else -.25)
        box((x - .25 * (1 + (H > .5)), tb + 1, tz + z - .25 * (1 + (H > .5))), (x + .25 * (1 + (H > .5)), tb + 1 + H, tz + z + .25 * (1 + (H > .5))), m)
    for z in (-6.5, 6.5):                                                          # two poles with a rope of rags over the table
        box((tx - .25, tb, tz + z - .25), (tx + .25, tb + 5, tz + z + .25), 'log', .3)
    for i in range(81):
        t = i / 80
        q = np.array((tx, tb + 4.8 - 5.0 * t * (1 - t), tz - 6.5 + 13 * t))
        v.ball(q, .42, 'dark', -.3)
        if i % 6 == 3:
            box((q[0] - .25, q[1] - 1.1 - .4 * (i % 4 == 3), q[2] - .25), (q[0] + .25, q[1], q[2] + .25), 'wool' if i % 12 == 3 else 'cloth', .4)
    # sheaves, and the small crosses: each wears what was left of its reaper
    for x, z, R in ((-7.5, 5.5, 1.5), (-9.6, 3.2, 1.2), (6.9, 8.8, 1.3), (-5.6, -11.5, 1.6)):
        g = gy(x, z)
        v.where((x - 3, g - 1, z - 3), (x + 3, g + 4, z + 3), lambda X, Y, Z: np.hypot(X - x, Z - z) < R * np.sqrt(np.clip(1 - (Y - g) / (R * 2.1), 0, 1)) + .3 * (n(X, Y, Z, 1.0) - .5), 'hay', .3)
    for i, (x, z, k) in enumerate(((-6.6, 12.5, 0), (7.6, 13.0, 1), (-8.5, 18, 2), (10.6, 19.5, 0), (-12.5, 8.5, 1), (13.5, 4.5, 2), (-13.5, -4.5, 0), (4.5, -14.5, 1), (-10.5, 25, 1))):
        g, t = gy(x, z), .06 * ((i % 3) - 1)
        v.tube([(x, g - .5, z), (x + t * 3.5, g + 3.3, z)], .3, .27, 'dark', (0, .6))
        v.tube([(x - 1.25 + t * 2.5, g + 2.5 + t, z), (x + 1.25 + t * 2.5, g + 2.4 - t, z)], .27, .27, 'dark', (.4, .4))
        box((x + t * 2 - .5, g + 1.1, z - .3), (x + t * 2 + .5, g + 2.6, z + .3), ('cloth', 'wool', 'dark')[k], .2)
        box((x + t * 3.2 - .4, g + 3.0, z - .4), (x + t * 3.2 + .4, g + 3.7, z + .4), ('hay', 'pumpkin', 'hay')[i % 3], .2)
    # a fence that gave up
    for i in range(26):
        a = i * 2 * math.pi / 26
        x, z = 33 * math.sin(a), 33 * math.cos(a)
        if i % 5 != 2 and not (z > 20 and abs(x - road(z)) < 5):
            g = gy(x, z)
            box((x - .25, g, z - .25), (x + .25, g + 1.5, z + .25), 'log', .2)
    return v


def wheat(wide=64, seed=8):
    """The standing crop, stalk by stalk (colours of espantalho.py)."""
    v = Vol(wide, 6, 2, scale=16.0, seed=seed)
    k = v.n[0]
    g = (np.arange(k) + .5) / 8 - wide / 2
    x, z = np.meshgrid(g, g, indexing='ij')
    r = np.random.default_rng(seed)
    n = v.noise(x, x * 0, z, 5.0)
    on = ~bare(x, z) & (r.random(x.shape) < .30 + .12 * n) & (fl(z) % 5 >= 1) & (np.hypot(x, z) < 31 + 2 * n)
    top = half(land(fl(x) + .5, fl(z) + .5)) + 0.95 + 0.75 * n + 0.22 * r.random(x.shape)
    ys = (np.arange(v.n[1]) + .5) / 8
    for j, y in enumerate(ys):
        st = on & (y < top) & (y > half(land(fl(x) + .5, fl(z) + .5)))
        er = st & (y > top - .46)
        v.m[:, j][st] = ID['strawd']
        v.m[:, j][st & (y > top - .8)] = ID['straw']
        v.m[:, j][er] = ID['wheat']
        v.l[:, j] = np.where(er, 1.3, -2.0 + 2.4 * np.clip((y - top + 1.2), 0, 1))
    return v


def dusk(moon, size):
    """A harvest moon, low and too large, and what is left of the day round it."""
    import cena
    old, m = cena.sky, np.array(moon, float) / np.linalg.norm(moon)

    def sky(D, seed=5):
        c = old(D, seed)
        q = np.round(np.arctan2(D[:, 0], D[:, 2]) * 46) / 46
        up, toward = np.clip(D[:, 1], 0, 1), .45 + .55 * np.clip((D @ m + .2) / 1.2, 0, 1) ** 2
        c = c * (1.0, .86, .80) + (np.exp(-up * 5.0) * toward)[:, None] * np.array((.120, .046, .016))
        ang = np.arccos(np.clip(D @ m, -1, 1))
        side = D @ np.cross((0, 1, 0), m)
        spot = .5 + .5 * np.sin(side * 34 + 2) * np.sin(D[:, 1] * 41 + 1)
        c = c + np.exp(-np.maximum(0, ang - size) * 8)[:, None] * np.array((.120, .056, .014))
        disc = ang < size
        c[disc] = np.array((.86, .47, .13)) * (1 - .22 * (spot[disc] > .62) - .13 * (spot[disc] < .2))[:, None]
        for k, (h, col) in enumerate(((.100, (.040, .022, .018)), (.055, (.022, .013, .012)))):
            hh = h * (.62 + .25 * np.sin(q * 3.1 + k * 2) + .18 * np.sin(q * 7.7 + k) + .08 * np.sin(q * 19 + 3 * k))
            c[D[:, 1] < np.round(hh * 110) / 110] = col
        return c
    return sky


def chaff(im, seed=2, much=260):
    """Straw dust in the light."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = im.size
    r = np.random.default_rng(seed)
    for size, k, soft, a in ((1.0, 1.0, 0, 130), (2.0, .25, 1, 110), (4.5, .05, 3, 70)):
        m = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(m)
        for _ in range(int(much * k)):
            x, y, s = r.uniform(0, W), r.uniform(H * .2, H), size * r.uniform(.7, 1.4) * W / 1280
            d.line((x, y, x + s * 3, y - s * r.uniform(-.4, 1.2)), fill=int(a * r.uniform(.5, 1)), width=max(1, int(s)))
        im = Image.composite(Image.new('RGB', (W, H), (240, 196, 110)), im, m.filter(ImageFilter.GaussianBlur(soft)) if soft else m)
    return im


def flying(seed, k=1.0):
    """A crow in the air (colours of espantalho.py)."""
    import espantalho
    from cavaleiro import Layers
    L = Layers(4, 2, seed)
    espantalho.crow(L, 'c', (0, 10, 0), 0, k, wings=True)
    return L.whole()


if __name__ == '__main__':
    import cena
    import espantalho
    jar, out, what = sys.argv[1:4]
    big = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    use()
    cena.ID = {'grass': ID['grass'], 'dirt': ID['dirt'], 'podzol': ID['podzol']}
    warm = (1.7, 1.02, .34)
    things = [cena.Thing(place(), textures(jar), shine=warm)]
    espantalho.use()
    tex = espantalho.textures()
    things.append(cena.Thing(wheat(), tex))
    view = {
        'longe': dict(k=(.2, 2.0, -6), eye=(1.6, 4.6, 23.5), look=(-2.4, 7.6, 0), fov=52, mist=95.0, moon=.55),
        'perto': dict(k=(-.6, 3.6, 16), eye=(2.4, 2.9, 13.6), look=(-1.5, 6.2, 3.6), fov=66, mist=70.0, moon=.60),
        'mesa': dict(k=(3.0, -3.0, 40), eye=(17.6, 4.9, 3.2), look=(5.6, 4.7, -6.5), fov=60, mist=70.0, moon=.60),
    }[what]
    x, z, yaw = view.pop('k')
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    g = float(half(land(np.array(fl(x) + .5), np.array(fl(z) + .5))))
    at = lambda px, py, pz: (x + (c * px + s * pz) / 16, g + py / 16, z + (-s * px + c * pz) / 16)
    gold = (1.0, .74, .34)
    lamps = [(at(6, 86, 12), gold, 9.0, .45), ((x + 9, 17.0, z - 15.0), (1.0, .56, .24), 90.0, .42)]      # the heart, its light on his face, the moon behind
    lamps.append((tuple(np.array(view['eye']) + (-5.0, 6.0, 1.0)), (.72, .74, .98), {'longe': 90.0}.get(what, 40.0), {'longe': .16}.get(what, .15)))
    lamps += [((12.5, 3.6, -7.5), (1.0, .60, .24), 7.0, .5), ((12.5, 3.6, -3.2), (1.0, .60, .24), 7.0, .5), ((MILL[0] + 2, 18.5, MILL[1] + 6.0), (1.0, .55, .2), 9.0, .6)]
    things.append(cena.Thing(espantalho.warden(), tex, (x, g, z), yaw, shine=warm))
    bird = flying(3)
    for p, a in ((((-6.5, 11.5, 3.0), 60), ((7.5, 13.0, -4.0), -40), ((10.0, 9.5, 2.0), -80), ((-9.5, 14.5, -6.0), 20), ((4.0, 15.5, -9.0), 130))):
        things.append(cena.Thing(bird, tex, p, a, shine=warm))
    e, l = np.array(view['eye']), np.array(view['look'])
    f = (l - e) / np.linalg.norm(l - e)
    aim = f * (1, 0, 1) + np.cross(f, (0, 1, 0)) * {'longe': .30, 'perto': .34, 'mesa': -.30}[what] + (0, {'longe': .27, 'perto': .42, 'mesa': .36}[what], 0)
    cena.sky = dusk(aim, {'longe': .125}.get(what, .14))
    im = cena.paint(things, W=int(1280 * big), H=int(900 * big), lamps=lamps, fogc=(.062, .036, .026), bright=1.3, **view)
    chaff(im).save(os.path.join(out, what + '.png'))
    print(what, 'seconds', round(time.time() - t0, 1))
