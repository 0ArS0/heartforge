"""The blood of each of the six: what it looks like running, the vessel it is kept in and the bucket it is carried in, and the models that choose between
them by whose it is (component oleo_de, client/VigilClient.java). Ids still say "oleo": it was called so when it was first carried home.
usage: python gen_blood.py [sheet.png]"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'src/main/resources/assets/comamigos_balance')
WHO = ('cavaleiro', 'sineiro', 'coroado', 'espantalho', 'rei', 'atlante')        # the order of Wake.NAMES: the models count on it
hx = lambda s: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]

# from the darkest to what burns in it
BLOOD = {'cavaleiro': hx('1c0406 3a070a 620d10 8f1814 c0321a ee7026 ffc060'),
         'sineiro': hx('04161a 07282c 0c4244 15645e 2c9080 62c8a4 c8f4d0'),
         'coroado': hx('0c1a38 163260 23568e 3a84bc 66b4de a8def4 f2fcff'),
         'espantalho': hx('2a1204 4c2206 7c3c08 b0620e dc9018 f8c440 fff0a0'),
         'rei': hx('120210 28041c 4a0726 740c2c a01830 d23a34 ffc848'),
         'atlante': hx('06061c 0c0e34 181c58 2a3488 4a5cc0 94a8f0 ffffff')}
IRON, BLACK = hx('1e2026 3a3d46 5e626e 8b909c c4c9d2'), hx('0e0e12 1c1c22 30303a 4a4a56 74747f')
BRONZE, VERD = hx('2a1a0c 54381a 86602c b88c48 ecc888'), hx('0e2c2a 1c4c46 347a6c 5cae94 a4e0c4')
GOLD, WOOD = hx('3a2206 74480e b07c1a e4b43a fff09a'), hx('1e1208 3c2612 62421f 8a6434 b48e54')
STRAW, ICE = hx('3e2808 78561a b48a30 dcb850 f8e490'), hx('1c3c60 3c6c9c 74a8d0 b4dcf0 f4fcff')
STONE, CLOTH = hx('16181e 2a2e38 464c5a 6c7484 a0a8b8'), hx('2c2014 503c26 7a6040 a48660 ccb088')
GLASS = hx('243444 4c6880 86a8c0 c0dcec f8ffff')


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


class Sheet:
    """32 by 32, light from above on the left."""
    def __init__(self):
        self.p = np.zeros((32, 32, 4), np.uint8)

    def dot(self, x, y, c):
        if 0 <= x < 32 and 0 <= y < 32:
            self.p[y, x] = (*c, 255)

    def dots(self, c, *at):
        for x, y in at:
            self.dot(x, y, c)

    def turned(self, rows, ramp, cx=15.5, flat=0.0):
        """Something round: rows = {y: half width}."""
        ys = sorted(rows)
        for y in ys:
            w = rows[y]
            for x in range(32):
                t = (x - cx) / w
                if abs(t) <= 1:
                    k = 0.62 - 0.52 * t - 0.30 * max(0, abs(t) - 0.55) / 0.45 + 0.10 * (ys[len(ys) // 2] - y) / max(1, len(ys)) + flat
                    self.dot(x, y, ramp[int(np.clip(k * 5, 0, 4))])

    def glass(self, rows, blood, level, seed, lump=1.0):
        """A glass full of it up to `level`: the wall, the blood that moves inside, and the shine on the left."""
        rng = np.random.default_rng(seed)
        low, high = max(rows), min(rows)
        for y in rows:
            w = rows[y]
            for x in range(32):
                t = (x - 15.5) / w
                if abs(t) > 1:
                    continue
                edge = w - abs(x - 15.5) < 1
                if edge or y == low:
                    self.dot(x, y, GLASS[2 if x < 15.5 and y != low else 1])
                elif y < level:
                    self.dot(x, y, tuple(int(c * 0.55) for c in GLASS[1]) if t > -0.3 else GLASS[1])
                elif y == level:
                    self.dot(x, y, blood[5 if t < 0.2 else 4])
                else:
                    s = np.sin(x * 0.75 + 1.7 * np.sin(y * 0.55 + seed)) + np.sin(y * 0.8 - x * 0.35 + seed * 2)
                    k = 2.5 + 0.85 * lump * s - 1.5 * max(0, t) - 1.2 * (y - level) / (low - level) + 0.5 * (t < -0.2)
                    self.dot(x, y, blood[int(np.clip(round(k), 0, 4))])
        for y in rows:                                                      # the shine, and what comes back from the other side
            w = rows[y]
            if high + 2 < y < low - 3 and w > 4:
                x = int(round(15.5 - w * 0.68))
                self.dot(x, y, GLASS[4 if y < high + 0.55 * (low - high) else 2])
                if y > level + 2:
                    self.dot(int(round(15.5 + w * 0.78)), y, blood[4])

    def outlined(self, c=(14, 12, 16)):
        a = self.p[..., 3] > 0
        g = np.zeros_like(a)
        g[1:] |= a[:-1]; g[:-1] |= a[1:]; g[:, 1:] |= a[:, :-1]; g[:, :-1] |= a[:, 1:]
        self.p[g & ~a] = (*c, 255)
        return self.p


def ball(cy, r, squash=1.0, fat=1.0):
    return {y: fat * np.sqrt(max(0.3, r * r - ((y - cy) / squash) ** 2)) for y in range(int(np.ceil(cy - r * squash)), int(cy + r * squash) + 1)}


def span(a, b, w0, w1=None):
    w1 = w0 if w1 is None else w1
    return {y: w0 + (w1 - w0) * (y - a) / max(1, b - a) for y in range(a, b + 1)}


# ---- the six vessels
def cavaleiro(s, b):
    """Squat and strapped like a breastplate, a broken sword for a stopper."""
    s.turned(span(9, 13, 2.6, 3.4), GLASS, flat=-0.25)
    s.glass({**span(13, 14, 4.6, 7.0), **ball(21.5, 9.2, 0.86)}, b, 16, 1)
    s.turned(span(8, 9, 4.1), BLACK, flat=0.15)
    s.turned(span(1, 7, 1.1), IRON); s.turned({5: 4.2}, IRON); s.turned({1: 1.8, 2: 1.8}, BLACK, flat=0.2)
    for y in range(13, 30):                                                 # two straps crossing over the blood, and the rivet
        for k in (1, -1):
            x = int(round(15.5 + k * (y - 21.5) * 0.95))
            if s.p[y, x, 3] and abs(x - 15.5) < 8.5:
                s.dot(x, y, BLACK[3 if k > 0 else 2]); s.dot(x + 1, y, BLACK[1])
    s.turned({20: 2.1, 21: 2.6, 22: 2.6, 23: 2.1}, IRON); s.dots(b[5], (15, 21), (16, 21), (15, 22), (16, 22)); s.dot(15, 21, b[6])


def sineiro(s, b):
    """A bell hung upright: the wider it gets the deeper it is, and it came up from under water."""
    rows = {**span(9, 12, 4.5, 6.6), **span(13, 22, 6.9, 8.4), **span(23, 27, 9.0, 12.0)}
    s.glass(rows, b, 13, 4)
    s.turned({27: 12.6, 28: 13.0, 29: 12.4}, BRONZE); s.turned({8: 5.1, 9: 5.5}, BRONZE)
    s.turned({18: 7.9}, BRONZE, flat=-0.05)
    for x, y in ((12, 1), (13, 0), (14, 0), (15, 0), (16, 0), (17, 0), (18, 1), (11, 2), (19, 2), (11, 3), (19, 3), (12, 4), (18, 4), (12, 5), (18, 5)):
        s.dot(x, y + 1, BRONZE[3 if x < 15 else 2]); s.dot(x, y + 2, BRONZE[1])
    s.turned(span(5, 7, 3.0, 4.0), BRONZE)
    s.dots(VERD[3], (6, 28), (7, 28), (12, 28), (21, 29), (13, 8), (19, 9), (24, 27), (9, 18), (20, 18)); s.dots(VERD[2], (6, 29), (8, 29), (13, 29), (22, 28), (14, 9), (18, 8), (21, 18))
    s.dots(VERD[2], (8, 30), (8, 31), (22, 30), (13, 30)); s.dots(b[6], (14, 16), (17, 21), (12, 23), (20, 24)); s.dots(b[5], (15, 15), (18, 20), (13, 22), (16, 25))


def coroado(s, b):
    """Cut out of ice, with the crown closed on the neck of it."""
    rows = {**span(10, 13, 3.6, 8.0), **span(14, 22, 8.4), **span(23, 29, 8.0, 3.4)}
    s.glass(rows, b, 14, 3, 0.7)
    for y in range(13, 29):                                                 # the edges of the cut
        w = rows[y]
        for f, c in ((-0.38, ICE[4]), (0.42, ICE[1])):
            if y > 14:
                s.dot(int(round(15.5 + w * f)), y, c)
    for i in range(7):
        s.dot(13 + i, 14 + (i % 2), ICE[3])
    s.turned({8: 5.4, 9: 5.8, 10: 5.4}, BLACK, flat=0.12)
    for i, x in enumerate((9, 12, 15, 18, 21)):
        for k in range((5, 4, 7, 4, 5)[i]):
            s.dot(x, 7 - k, BLACK[4 if k > 2 else 3]); s.dot(x + 1, 7 - k, BLACK[1 if k < 4 else 2])
    s.dots(ICE[3], (11, 9), (15, 9), (20, 9)); s.dots(ICE[4], (15, 8), (16, 9))
    for x, n in ((7, 4), (9, 2), (22, 2), (24, 5)):                          # ice still growing on it
        for k in range(n):
            s.dot(x, 20 + k, ICE[4 - min(3, k)])
    s.dots(b[6], (15, 19), (16, 20), (15, 20), (14, 20), (15, 21), (15, 18), (15, 22), (13, 20), (17, 20))


def espantalho(s, b):
    """A gourd with a sackcloth over the mouth, tied with the straw she is made of."""
    up, down = ball(13, 5.6, 0.9), ball(22.5, 9.0, 0.8)
    s.glass({**up, **{y: max(up.get(y, 0), down.get(y, 0)) for y in down}}, b, 14, 7)
    s.turned({8: 5.0, 9: 5.8, 10: 6.3, 11: 5.2}, CLOTH); s.turned(span(4, 6, 3.6, 2.4), CLOTH, flat=0.08); s.turned({7: 2.9}, STRAW)
    s.dots(CLOTH[1], (13, 9), (17, 10), (15, 5), (18, 9)); s.dots(CLOTH[4], (11, 9), (12, 10), (13, 4))
    for y0, w in ((17, 6.6), (18, 7.2)):
        for x in range(32):
            if abs(x - 15.5) <= w:
                s.dot(x, y0, STRAW[[3, 2, 4, 1][(x + y0 * 2) % 4]])
    for x, y, c in ((20, 19, 3), (21, 20, 3), (21, 21, 2), (22, 22, 3), (23, 23, 1), (19, 19, 2), (19, 20, 4), (19, 21, 3), (18, 22, 2), (18, 23, 3), (23, 16, 3), (24, 15, 4), (25, 14, 2), (8, 16, 3), (7, 15, 2)):
        s.dot(x, y, STRAW[c])
    s.dots(CLOTH[0], (11, 22), (12, 23), (14, 22), (13, 24), (12, 21), (13, 22), (11, 24), (14, 24), (12, 22))             # a stitched eye
    s.dots(b[6], (16, 25), (15, 26), (21, 26)); s.dots(b[5], (17, 25), (16, 26), (20, 26))


def rei(s, b):
    """One drop, the last, held by four gold claws under a crown."""
    rows = {y: 9.0 * np.sin(np.pi * min(1, ((y - 7) / 15.0)) / 2) ** 1.5 for y in range(9, 22)}
    rows.update({y: np.sqrt(max(1, 81 - (y - 21) ** 2 * 1.35)) for y in range(21, 29)})
    s.glass(rows, b, 13, 2)
    s.turned({8: 3.8, 9: 4.2, 10: 3.8}, GOLD)
    for x, n in ((11, 4), (15, 6), (16, 6), (20, 4), (13, 2), (18, 2)):
        for k in range(n):
            s.dot(x, 7 - k, GOLD[4 if k == n - 1 else 3 if x < 16 else 2])
    s.turned({29: 5.6, 30: 7.4}, GOLD)
    for k in (-1, 1):                                                       # claws up both sides
        for y in range(17, 29):
            x = int(round(15.5 + k * (rows[y] - 0.2))); s.dot(x, y, GOLD[3 if k < 0 else 1]); s.dot(x - k, y, GOLD[2 if k < 0 else 2]) if y % 4 == 0 or y > 25 else None
    for y, xs in {20: (15,), 21: (15, 16), 22: (14, 15, 16), 23: (14, 15, 16, 17), 24: (14, 15, 16, 17), 25: (15, 16)}.items():     # what is left of his
        for x in xs:
            s.dot(x, y, b[6] if x < 16 and y < 25 else b[5])
    s.dot(15, 9, hx('2cc8c0')[0]); s.dot(16, 9, hx('128088')[0])


def atlante(s, b):
    """A sky shut in a globe, in the ring that was holding it up."""
    s.glass(ball(18, 9.4), b, 11, 5)
    s.turned({6: 3.2, 7: 3.6, 8: 4.4, 9: 5.0}, STONE); s.turned(span(2, 5, 2.4, 1.6), STONE, flat=0.1); s.turned({2: 3.0}, GOLD)
    s.turned({28: 5.0, 29: 6.6, 30: 7.4}, STONE); s.turned({28: 5.4}, GOLD)
    for i in range(120):                                                    # the ring, in front below and behind above
        q = 2 * np.pi * i / 120
        x, y = 15.5 + 13.6 * np.cos(q), 18 + 3.4 * np.sin(q) - 3.4 * np.cos(q) * 0.9
        x, y = int(round(x)), int(round(y))
        if np.sin(q) > 0 or not s.p[y, x, 3] if 0 <= x < 32 else False:
            s.dot(x, y, GOLD[4 if np.cos(q) < -0.5 else 3 if np.cos(q) < 0.3 else 2])
    s.dots(b[6], (13, 14), (18, 16), (11, 18), (20, 22), (15, 24), (16, 13), (22, 17)); s.dots(b[5], (12, 14), (14, 14), (13, 13), (13, 15), (19, 24), (10, 22))


# ---- and the six buckets
def bucket(s, who, b):
    metal = {'cavaleiro': IRON, 'sineiro': BRONZE, 'coroado': BLACK, 'espantalho': WOOD, 'rei': GOLD, 'atlante': STONE}[who]
    band = {'cavaleiro': BLACK, 'sineiro': VERD, 'coroado': ICE, 'espantalho': STRAW, 'rei': hx('28041c 4a0726 740c2c a01830 d23a34'), 'atlante': GOLD}[who]
    grip = {'espantalho': STRAW, 'rei': GOLD, 'atlante': GOLD, 'sineiro': BRONZE}.get(who, IRON)
    for i in range(90):                                                     # the handle, leaning back
        q = np.pi * i / 89
        x, y = int(round(15.5 + 11.6 * np.cos(q))), int(round(9.5 - 7.5 * np.sin(q)))
        s.dot(x, y, grip[3 if x < 15 else 2]); s.dot(x, y + 1, grip[1])
    s.turned({y: 11.4 - (y - 10) * 0.2 for y in range(10, 29)}, metal)
    for x in range(32):                                                     # the mouth, and what is in it
        for y in range(6, 15):
            d = ((x - 15.5) / 12.0) ** 2 + ((y - 10) / 4.0) ** 2
            if d <= 1:
                s.dot(x, y, metal[4 if x < 13 else 3 if x < 21 else 2] if d > 0.68 else metal[0])
            e = ((x - 15.5) / 9.9) ** 2 + ((y - 10.6) / 2.9) ** 2
            if e <= 1:
                k = 2.6 + 1.3 * np.sin(x * 0.8 + 1.4 * np.sin(y * 1.3 + len(who))) + (1 if y < 9 else 0)
                s.dot(x, y, b[int(np.clip(round(k), 1, 5))])
    s.dots(b[6], (11, 10), (12, 10), (18, 11))
    for y in ((17, 18, 25) if who != 'sineiro' else (16, 24, 25)):
        w = 11.4 - (y - 10) * 0.2 + 0.6
        s.turned({y: w}, band, flat=-0.05)
    for x, n in ((9, 4), (10, 7), (11, 3), (20, 5), (21, 2)):                  # it ran over the lip
        for k in range(n):
            s.dot(x, 13 + k, b[4 if k == 0 else 3 if k < n - 1 else 5])
    if who == 'cavaleiro':
        s.dots(IRON[4], (7, 17), (15, 18), (23, 17), (8, 25), (15, 25), (22, 25)); s.dots(IRON[0], (17, 21), (18, 22), (17, 22), (19, 23))
    if who == 'sineiro':
        s.dots(VERD[3], (7, 20), (8, 21), (14, 22), (15, 27), (22, 19), (23, 20)); s.dots(VERD[2], (7, 21), (13, 22), (16, 27), (22, 20), (22, 21))
    if who == 'coroado':
        for x, n in ((7, 4), (9, 2), (13, 3), (16, 5), (19, 2), (23, 4)):
            for k in range(n):
                s.dot(x, 19 + k, ICE[4 - min(3, k)])
        s.dots(ICE[4], (5, 8), (6, 7), (4, 10), (26, 9), (14, 7))
    if who == 'espantalho':
        for x in (8, 12, 16, 20, 23):
            for y in range(15, 29):
                if y not in (17, 18, 25) and s.p[y, x, 3] and tuple(s.p[y, x, :3]) not in b:
                    s.dot(x, y, WOOD[0])
        s.dots(STRAW[4], (24, 16), (25, 15), (26, 14), (25, 19), (26, 20)); s.dots(STRAW[2], (25, 16), (24, 19))
    if who == 'rei':
        for x, n in ((13, 1), (14, 2), (15, 3), (16, 3), (17, 2), (18, 1)):
            for k in range(n):
                s.dot(x, 20 + k, b[5 if x < 16 else 4])
        s.dots(GOLD[4], (6, 5 + 8), (8, 20), (8, 22)); s.dot(15, 20, hx('2cc8c0')[0]); s.dot(16, 20, hx('128088')[0])
    if who == 'atlante':
        s.dots(BLOOD['atlante'][6], (13, 21), (18, 20), (21, 22), (15, 27), (8, 22)); s.dots(BLOOD['atlante'][5], (12, 21), (14, 21), (13, 20), (13, 22))
        s.dots(STONE[0], (17, 22), (16, 23), (17, 23), (18, 24), (22, 27))


# ---- running: 16 by 16, and it goes round without a seam
def waves(k, n, flow):
    Y, X = np.mgrid[0:16, 0:16] * 2 * np.pi / 16
    t = 2 * np.pi * k / n
    g = np.sin(X + 1.3 * np.sin(Y + t)) + np.sin((2 * Y if flow else Y) - (2 * t if flow else t) + 1.1 * np.sin(2 * X)) + 0.7 * np.sin(2 * X - Y + t + 1)
    return (g + 2.7) / 5.4


def main():
    os.makedirs(os.path.join(A, 'textures/item/sangue'), exist_ok=True)
    shown = Image.new('RGB', (6 * 132 + 8, 3 * 132 + 8), (139, 139, 139))
    for i, who in enumerate(WHO):
        b = BLOOD[who]
        for j, kind in enumerate(('frasco', 'balde')):
            s = Sheet()
            globals()[who](s, b) if kind == 'frasco' else bucket(s, who, b)
            im = Image.fromarray(s.outlined(), 'RGBA')
            im.save(os.path.join(A, 'textures/item/sangue/%s_%s.png' % (kind, who)))
            write(os.path.join(A, 'models/item/sangue/%s_%s.json' % (kind, who)), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'comamigos_balance:item/sangue/%s_%s' % (kind, who)}})
            big = im.resize((128, 128), 0); shown.paste(big, (i * 132 + 6, j * 132 + 6), big)
        for name, flow in (('sangue_%s' % who, False), ('sangue_%s_corrente' % who, True)):
            size = 2 if flow else 1                                          # what runs is read at twice the size
            im = np.vstack([np.tile(np.array(b, np.uint8)[np.clip((waves(k, 16, flow) ** 1.7 * 7.2).astype(int), 0, 6)], (size, size, 1)) for k in range(16)])
            p = os.path.join(A, 'textures/block', name + '.png')
            Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), 'RGBA').save(p)
            write(p + '.mcmeta', {'animation': {'frametime': 3, 'interpolate': True}})
            if not flow:
                shown.paste(Image.fromarray(im[:16]).resize((128, 128), 0), (i * 132 + 6, 2 * 132 + 6))
    for kind in ('frasco', 'balde'):
        write(os.path.join(A, 'models/item/%s_de_oleo_de_coracao.json' % kind), {
            'parent': 'minecraft:item/generated', 'textures': {'layer0': 'comamigos_balance:item/sangue/%s_%s' % (kind, WHO[0])},
            'overrides': [{'predicate': {'comamigos_balance:de_quem': i / 8}, 'model': 'comamigos_balance:item/sangue/%s_%s' % (kind, w)} for i, w in enumerate(WHO) if i]})
    if len(sys.argv) > 1:
        shown.save(sys.argv[1])
    print('ok')


if __name__ == '__main__':
    main()
