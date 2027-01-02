"""The Forge of Hearts as a place: a cathedral inside a mountain, and the machine that beats a heart in the middle of it.
place() is what never moves; moveis() is what does (hammer, gears, counterweights, doors, lids, links, the heart); catedral.js gives those their weight.
Space: px (16 = one block), y = 0 the floor, he stands at the origin looking to +z. The anvil is at AN, behind him; the doors behind the anvil.
usage: python catedral.py   (counts only; the page is made by ultimos_rig.py)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import covil_vol  # noqa: E402
from covil_vol import ID, MATS, Vol  # noqa: E402

fl = np.floor
FUNDO = 64                                                                       # px of rock kept under the floor: the gutters are cut into it
AN = (0.0, -260.0)                                                               # the anvil
TOPO = 66.0                                                                      # its face
RODA, EIXO, POLIA, DENTE = 105.0, 500.0, 60.0, 21                                # great gears: pitch radius, height of the axle, the wheel the chain runs on, teeth
PORTA = dict(z=-622.0, meia=100.0, reto=200.0)                                   # the doors: half width, height where the arch starts
FORNOS = [(385, -572), (612, -372), (642, -30), (628, 330), (-628, 330), (-642, -30), (-612, -372), (-385, -572)]       # mouths of the eight furnaces, going round
ANEL, ANELW, CANAL = 138.0, 13.0, 19.0                                           # the ring of metal round the anvil, half its width, half the width of a gutter
POCAS = (.40, .72)                                                               # where along each gutter it dips and the metal gathers
POCA = 33.0
LABIOS = [(-62, 1), (54, 1), (-62, -1), (54, -1)]                                # where what runs over the anvil leaves it: x, and which side
VALA = (57.0, 9.0)                                                               # the short ditch under each lip: where it starts, half its width
SET = ['', 'pedra', 'pedrab', 'tijolo', 'rocha', 'ferro', 'ferrug', 'ouro', 'osso', 'breu', 'brasa', 'bronze', 'cinza', 'quente', 'musgo', 'poente']
RAMPS = {
    'pedra': '#1d1f27 #262933 #30343f #3c414d #4a505d #5b6270', 'pedrab': '#2a2d36 #363a45 #444956 #545a68 #677080 #7d8696', 'tijolo': '#150f10 #1f1718 #2a2021 #372b2b #463837 #574644',
    'rocha': '#15161b #1c1e24 #25272f #2f323b #3a3e48 #474c57', 'ferro': '#121317 #1b1d23 #262932 #343843 #474d5a #616978', 'ferrug': '#1a100c #2a1912 #3b241a #4e3022 #63402d #7a523b',
    'ouro': '#2c1e0c #443012 #60441b #7d5c27 #9b7738 #b99650', 'osso': '#33343a #43454d #565962 #6b6f79 #838893 #9ea4af', 'breu': '#030304 #050507 #07070a #0a0a0e #0d0d12 #111117',
    'brasa': '#c23a08 #e0520c #f47016 #ff9228 #ffb848 #ffdb86', 'bronze': '#20170f #332518 #493521 #61472d #7c5e3d #9a7850', 'cinza': '#232126 #2d2b31 #39363d #47434b #56525b #68646d',
    'poente': '#0e0403 #1d0704 #340c05 #541507 #7c220a #a8360f',
    'quente': '#7a1e06 #b0340a #e0560f #ff8420 #ffb44a #ffe29a', 'musgo': '#14181a #1b2122 #242b2b #2e3735 #3a4541 #48554f'}


def use():
    MATS[:] = SET
    ID.clear()
    ID.update({m: i for i, m in enumerate(MATS)})
    covil_vol.GLOW.clear()
    covil_vol.GLOW.update((ID['brasa'], ID['quente'], ID['poente']))


def hsh(*q):
    """Something like chance, the same every time, for whole numbers."""
    a = sum(np.asarray(k, float) * m for k, m in zip(q, (127.1, 311.7, 74.7, 19.19)))
    s = np.sin(a) * 43758.5453
    return s - fl(s)


# ------------------------------------------------------------------------------------------------ the plan
CX, CZ, RX, RZ = 0.0, 60.0, 768.0, 724.0
PILARES = [(290, -648), (482, -640), (704, -470), (742, -176), (742, 130), (742, 470), (520, 742), (170, 772)]
PILARES += [(-x, z) for x, z in PILARES]


def rho(x, z):
    """0 in the middle, 1 at the wall: nearly a rectangle with its corners worn round."""
    return ((np.abs(x - CX) / RX) ** 5 + (np.abs(z - CZ) / RZ) ** 5) ** .2


def gutters(x, z):
    """-> (is there a gutter here, how deep its bed lies). The same arithmetic as in catedral.js."""
    dx, dz = x - AN[0], z - AN[1]
    r = np.hypot(dx, dz)
    bed = np.where(abs(r - ANEL) < ANELW, 14.0, 0.0)
    for fx, fz in FORNOS:
        ux, uz = fx - AN[0], fz - AN[1]
        L = math.hypot(ux, uz)
        ux, uz = ux / L, uz / L
        s, d = dx * ux + dz * uz, abs(dx * uz - dz * ux)
        t = (s - ANEL) / (L - ANEL)
        on = (s > ANEL - 4) & (s < L + 26) & (d < CANAL)
        deep = 10 + 20 * np.clip(t, 0, 1)
        for p in POCAS:
            sp = ANEL + p * (L - ANEL)
            pool = np.hypot(s - sp, d) < POCA
            deep = np.where(pool, deep + 10, deep)
            on = on | pool
        bed = np.where(on, np.maximum(bed, deep), bed)
    for xx, s in LABIOS:
        on = (abs(x - xx) < VALA[1]) & (dz * s > VALA[0]) & (dz * s < 128)
        bed = np.where(on, np.maximum(bed, 12.0), bed)
    return bed > 0, bed


# ------------------------------------------------------------------------------------------------ shapes seen from where they look
def seen(at, to, y0=0.0):
    """Turns hall coordinates into a thing's own: u across, v up, w forward (the way it looks)."""
    d = np.array((to[0] - at[0], to[1] - at[1]), float)
    d /= np.linalg.norm(d)
    return lambda x, y, z: ((x - at[0]) * d[1] - (z - at[1]) * d[0], y - y0, (x - at[0]) * d[0] + (z - at[1]) * d[1])


def cap(u, v, w, a, b, r, r1=None):
    """Distance-like value of a limb from a to b: < 1 inside."""
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((u - a[0]) * ab[0] + (v - a[1]) * ab[1] + (w - a[2]) * ab[2]) / (ab @ ab), 0, 1)
    R = r + ((r if r1 is None else r1) - r) * t
    return np.sqrt((u - a[0] - ab[0] * t) ** 2 + (v - a[1] - ab[1] * t) ** 2 + (w - a[2] - ab[2] * t) ** 2) / R


def ell(u, v, w, c, r):
    return np.sqrt(((u - c[0]) / r[0]) ** 2 + ((v - c[1]) / r[1]) ** 2 + ((w - c[2]) / r[2]) ** 2)


def poly(u, v, w, pts, r0, r1):
    n = len(pts) - 1
    return np.minimum.reduce([cap(u, v, w, pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n) for i in range(n)])


def statue(v, at, to, kind, H=330.0):
    """The old peoples, each twenty blocks tall, hands on what it carried: robe, chest, arms, and what makes each one itself."""
    f = seen(at, to)
    lo, hi = (at[0] - 130, 0, at[1] - 130), (at[0] + 130, H + 170, at[1] + 130)
    wide = {'anao': 1.42, 'ent': 1.10, 'elfo': .86, 'vazio': .96}.get(kind, 1.0)
    tall = {'anao': .74, 'elfo': 1.06}.get(kind, 1.0)
    BASE = 56.0

    def loc(x, y, z):
        u, h, w = f(x, y, z)
        return u / wide, (h - BASE) / tall * 300 / (H - BASE), w / wide
    base = lambda x, y, z: (lambda u, h, w: (np.maximum(abs(u), abs(w)) < 62 - 8 * (h > 20) - 6 * ((h > 28) & (h < 46))) & (h < BASE))(*f(x, y, z))
    v.where((lo[0], FUNDO, lo[2]), (hi[0], FUNDO + 70, hi[2]), lambda x, y, z: base(x, y - FUNDO, z), 'pedra', lambda x, y, z: np.where(y - FUNDO > 46, 1.6, 0))

    def body(x, y, z):
        u, h, w = loc(x, y - FUNDO, z)
        a = np.arctan2(u, w)
        out = h < -1e9
        if kind != 'ent':
            R = np.interp(h, (0, 20, 110, 160, 180), (56, 50, 36, 32, 30)) * (1 + .09 * np.cos(a * 9 + .6 * np.sin(h / 30)) * (h < 150))
            out |= (np.hypot(u, w * 1.12) < R) & (h >= 0) & (h < 178)
        out |= ell(u, h, w, (0, 196, 0), (43, 42, 28)) < 1
        out |= cap(u, h, w, (-44, 222, 0), (44, 222, 0), 19) < 1
        for s in (1, -1):
            if kind == 'dragao' and s < 0 or kind == 'vazio':
                continue
            out |= cap(u, h, w, (52 * s, 218, 0), (58 * s, 172, 14), 15, 12) < 1
            out |= cap(u, h, w, (58 * s, 172, 14), (9 * s, 158, 46), 12, 9) < 1
        out |= cap(u, h, w, (0, 226, 0), (0, 246, 2), 13) < 1
        head = ell(u, h, w, (0, 264, 5), (18, 24, 20)) < 1
        if kind == 'caido':
            return (out & (h < 196 + 30 * hsh(fl(u / 16), fl(w / 16)) + u * .5))
        out |= head
        if kind == 'elfo':
            for s in (1, -1):
                out |= cap(u, h, w, (16 * s, 264, 0), (46 * s, 284, -14), 7, 2.5) < 1
            out |= poly(u, h, w, [(0, 276, -12), (0, 230, -24), (0, 170, -30)], 20, 12) < 1
            out |= cap(u, h, w, (0, 0, 52), (0, 300, 52), 5.5) < 1
            out |= (abs(np.hypot(u, h - 300) - 20) < 6) & (abs(w - 52) < 6)
        elif kind == 'anao':
            out |= (ell(u, h, w, (0, 220, 20), (28, 46, 18)) < 1) | (cap(u, h, w, (-16, 282, 2), (16, 282, 2), 13) < 1)
            out |= (cap(u, h, w, (0, 0, 54), (0, 170, 54), 7) < 1) | (abs(u) < 42) & (abs(h - 22) < 24) & (abs(w - 54) < 20)
        elif kind == 'dragao':
            for s in (1, -1):
                out |= poly(u, h, w, [(10 * s, 280, -4), (22 * s, 306, -18), (16 * s, 334, -36)], 8, 3) < 1
                wing = (abs(w + 34 - .10 * abs(u)) < 8) & (u * s > 12) & (h > 60 + .9 * abs(u) + 14 * np.abs(np.sin(abs(u) / 15))) & (h < 318 - .012 * (abs(u) - 64) ** 2) & (abs(u) < 104)
                out |= wing
            out |= cap(u, h, w, (0, 258, 12), (0, 250, 38), 12, 8) < 1
            out |= (cap(u, h, w, (-52, 218, 0), (-56, 172, 14), 15, 12) < 1) | (cap(u, h, w, (-56, 172, 14), (-9, 158, 46), 12, 9) < 1) | (cap(u, h, w, (0, 0, 52), (0, 196, 52), 7, 9) < 1)
        elif kind == 'demonio':
            for s in (1, -1):
                out |= poly(u, h, w, [(12 * s, 276, 4), (38 * s, 290, 2), (46 * s, 318, 6), (32 * s, 346, 14)], 9, 3) < 1
                out |= cap(u, h, w, (38 * s, 232, -14), (78 * s, 276, -34), 9, 3) < 1
            out |= (abs(u) < 9 + 5 * (h > 60)) & (h < 150) & (abs(w - 52) < 5) | (abs(u) < 26) & (abs(h - 152) < 6) & (abs(w - 52) < 7)
        elif kind == 'vazio':
            hood = (ell(u, h, w, (0, 262, 0), (30, 38, 30)) < 1) | (ell(u, h, w, (0, 214, -2), (62, 46, 40)) < 1)
            out = (out | hood) & ~((ell(u, h, w, (0, 258, 22), (17, 24, 22)) < 1))
            out |= (np.hypot(u, h - 160) < 24) & (abs(w - 44) < 8) & (np.hypot(u, h - 160) > 14)
        elif kind == 'ent':
            R = np.interp(h, (0, 30, 120, 200), (58, 38, 30, 36)) * (1 + .16 * np.sin(a * 7 + h / 24))
            out |= (np.hypot(u, w) < R) & (h >= 0) & (h < 200)
            for k in range(7):
                q = 2 * math.pi * k / 7 + .3
                tip = np.array((math.sin(q), 0, math.cos(q)))
                out |= poly(u, h, w, [tip * 8 + (0, 276, 0), tip * 34 + (0, 304, 0), tip * 46 + (0, 344 + 12 * (k % 3), 0)], 8, 3) < 1
                out |= cap(u, h, w, tip * 30 + (0, 14, 0), tip * 76 + (0, 0, 0), 15, 8) < 1
        else:                                                                     # the man with the sword
            out |= (np.hypot(u, w - 5) < 22) & (h > 270) & (h < 284 + 9 * (np.cos(a * 5) > 0))
            out |= (abs(u) < 10) & (h < 168) & (h > 0) & (abs(w - 52) < 5) | (abs(u) < 32) & (abs(h - 152) < 6) & (abs(w - 52) < 7)
            out |= (abs(w + 26) < 9) & (abs(u) < 46 - .03 * abs(h - 100)) & (h > 0) & (h < 222)
        return out & (h > -2)
    v.where((lo[0], FUNDO + 54, lo[2]), (hi[0], FUNDO + H + 110, hi[2]), body, 'osso',
            lambda x, y, z: (lambda u, h, w: np.clip(1.3 * np.cos(np.arctan2(u, w) * 9 + .6 * np.sin(h / 30)) * (h < 150), -1, 1) - 1.0 + 1.0 * (h > 180) + 1.2 * (hsh(fl(x / 24), fl(y / 40), fl(z / 24)) - .5))(*loc(x, y - FUNDO, z)))
    if kind != 'caido':
        eye = {'vazio': 250}.get(kind, 266)

        def eyes(x, y, z):
            u, h, w = loc(x, y - FUNDO, z)
            return (abs(h - eye) < 5) & (abs(abs(u) - 8) < 4.5) & (w > 14)
        v.cut((lo[0], FUNDO + 200, lo[2]), (hi[0], FUNDO + H + 90, hi[2]), eyes)


def pier(v, x, z, top):
    """A pillar made of five, bound with iron; it opens into the ribs above."""
    def q(X, Y, Z):
        a, c, y = X - x, Z - z, Y - FUNDO
        fat = 10 * (y < 40) + 6 * (y < 64) + 6 * (abs(y - 250) < 6) + np.clip((y - top + 50) / 3.2, 0, 22)
        core = (np.maximum(abs(a), abs(c)) < 25 + fat) & (abs(a) + abs(c) < 38 + 1.4 * fat)
        for s, t in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            core |= np.hypot(a - 27 * s, c - 27 * t) < 12 + .6 * fat
        return core & (y > -8)
    v.where((x - 66, 0, z - 66), (x + 66, FUNDO + top + 40, z + 66), q, 'pedra', lambda X, Y, Z: (lambda y: 1.5 * (abs(y - 52) < 12) + 1.4 * (y > top - 46) * (y < top - 30) + .9 * (hsh(x, fl(y / 32), fl((X + Z) / 48)) - .5) - .5)(Y - FUNDO))
    v.where((x - 60, FUNDO + 150, z - 60), (x + 60, FUNDO + 260, z + 60), lambda X, Y, Z: (abs(Y - FUNDO - 250) < 5) & (np.maximum(abs(X - x), abs(Z - z)) < 46) & (abs(X - x) + abs(Z - z) < 58), 'bronze', .5, over=False)


def tochas():
    """A bowl of fire on every pillar, on the side that looks at the middle. -> x, z, distance"""
    for x, z in PILARES:
        d = math.hypot(x, z - 60)
        yield x - 62 * x / d, z - 62 * (z - 60) / d, d


def furnace(v, at):
    """A kiln as tall as a house with a chapel's front: the mouth, the iron round it, the chimney that goes up into the dark."""
    f = seen(at, AN)
    box = (at[0] - 130, 0, at[1] - 130), (at[0] + 130, FUNDO + 760, at[1] + 130)

    def shell(x, y, z):
        u, h, w = f(x, y - FUNDO, z)
        half = np.interp(h, (0, 40, 190, 262, 300, 760), (84, 76, 66, 40, 27, 22)) + 5 * (abs(h - 196) < 9) + 4 * ((h > 300) & (h % 92 < 12))
        front = np.interp(h, (0, 190, 262, 300), (0, -4, -26, -34))
        back = np.interp(h, (0, 190, 262, 300), (-112, -108, -96, -88))
        mid, deep = (front + back) / 2, (front - back) / 2
        kiln = np.where(h < 200, (abs(u) < half) & (abs(w - mid) < deep) & (abs(u) + np.maximum(0, w - mid) * .5 < half + 12), np.hypot(u / half, (w - mid) / np.maximum(deep, 1)) < 1)
        gable = (abs(u) < 58 - .80 * np.clip(h - 104, 0, 99)) & (h < 176) & (w < 7) & (w > -30)
        return (kiln | gable) & (h > -60)

    def mouth(x, y, z, k=0.0):
        u, h, w = f(x, y - FUNDO, z)
        return (abs(u) < 35 + k) & (h < 44 + k + 42 * np.sqrt(np.clip(1 - (u / (36 + k)) ** 2, 0, 1)))
    v.where(*box, shell, lambda x, y, z: np.where(mouth(x, y, z, 11) & ~mouth(x, y, z, 2), ID['ferro'], np.where(y - FUNDO > 300, ID['rocha'], ID['tijolo'])),
            lambda x, y, z: (lambda u, h, w: 2.2 * (hsh(fl((u + 400 + 16 * (fl(h / 16) % 2)) / 32), fl(h / 16), at[0]) - .5) + 1.0 * (abs(h - 196) < 9))(*f(x, y - FUNDO, z)))
    for h0 in (112, 196):
        v.where(*box, lambda x, y, z: (lambda u, h, w: shell(x, y, z) & (abs(h - h0) < 5) & (w > -100) & ~mouth(x, y, z, 11))(*f(x, y - FUNDO, z)), 'ferrug', 1.0)
    v.cut(*box, lambda x, y, z: (lambda u, h, w: mouth(x, y, z) & (w > -74) & (w < 30) & (h > -44))(*f(x, y - FUNDO, z)))
    v.where(*box, lambda x, y, z: (lambda u, h, w: mouth(x, y, z, 6) & (w <= -66) & (w > -84) & (h > -44))(*f(x, y - FUNDO, z)), 'brasa',
            lambda x, y, z: (lambda u, h, w: 1.6 - h / 30 + 3 * (v.noise(x, y, z, 22) - .5))(*f(x, y - FUNDO, z)))
    v.where(*box, lambda x, y, z: (lambda u, h, w: mouth(x, y, z, 6) & (w > -70) & (w < -20) & (h < -30) & (h > -48))(*f(x, y - FUNDO, z)), 'brasa', lambda x, y, z: 1.2 + 2 * (v.noise(x, y, z, 18) - .5))
    v.where(*box, lambda x, y, z: (lambda u, h, w: (abs(u) < 9 + 5 * (h < 140)) & (abs(h - 138) < 15) & (w > 0) & (w < 14) & (abs(u) + abs(h - 138) < 20))(*f(x, y - FUNDO, z)), 'ouro', .4)


def place():
    """-> the volume, what fades when it stands before the eye [x, z, radius, from what height]."""
    v = Vol(128, 72, 8, scale=1.0, seed=23)
    n = v.noise
    X, Z = np.meshgrid((np.arange(v.n[0]) + .5) * 8 + v.o[0], (np.arange(v.n[2]) + .5) * 8 + v.o[2], indexing='ij')
    r = rho(X, Z)
    P = np.array(PILARES, float)
    ang = np.arctan2((X - CX) / RX, (Z - CZ) / RZ)
    pa = np.sort(np.arctan2((P[:, 0] - CX) / RX, (P[:, 1] - CZ) / RZ))
    k = np.searchsorted(pa, ang.ravel()).reshape(ang.shape)
    a0, a1 = pa[(k - 1) % len(pa)] - 2 * np.pi * (k == 0), pa[k % len(pa)] + 2 * np.pi * (k == len(pa))
    web = np.sin(np.pi * np.clip((ang - a0) / (a1 - a0), 0, 1))                    # 0 on a rib, 1 between two
    SPRING, KEY = 470.0, 950.0
    top = SPRING + (KEY - SPRING) * np.sqrt(np.clip(1 - np.clip(r, 0, 1) ** 2, 0, 1)) + 96 * web * np.clip(r, 0, 1) ** 1.5
    ribs = np.full(X.shape, 1e9)
    for px, pz in PILARES:
        d = np.array((px - CX, pz - CZ))
        L2 = d @ d
        t = np.clip(((X - CX) * d[0] + (Z - CZ) * d[1]) / L2, 0, 1)
        ribs = np.minimum(ribs, np.hypot(X - CX - d[0] * t, Z - CZ - d[1] * t))
    hoop = np.minimum(abs(r - .36), abs(r - .70)) * 700
    rib = (ribs < 13) | (hoop < 9) | (r < .10)
    low = np.where(rib, top - 26, top)
    wall = np.clip(1 - .018 * web, 0, 1)
    # a niche between two pillars, pointed; above the spring the mountain itself
    cut, bed = gutters(X, Z)
    for j in range(v.n[1]):
        y = (j + .5) * 8 - FUNDO
        if y < 0:
            solid = ~cut | (y < -bed) | (r > 1.02)
            m, l = np.where(cut, ID['ferrug'], ID['rocha']), np.where(cut, -.4, 0)
        else:
            rough = 22 * (n(X, X * 0 + y, Z, 60) - .5) * np.clip((y - 300) / 200, 0, 1)
            # blind arches: the wall steps back between the pillars up to a pointed head
            q = np.clip((1 - web) * 1.25, 0, 1)
            arch = y < 400 - 150 * q ** 2.0
            edge = .965 + .05 * (arch & (web > .28))
            out = r * 740 + rough > edge * 740 + 20 * 0
            solid = out | (y > low + rough)
            course = hsh(fl((X + Z) / 64 + 37 * (fl(y / 32) % 2) * .5), fl(y / 32), 3)
            band = (abs(y - 428) < 9) & (r < 1.0)
            m = np.where(y > low - 1, np.where(rib & (y < top + 8), ID['pedrab'], ID['rocha']), np.where(y > 440, ID['rocha'], ID['pedra']))
            l = np.where(y > low - 1, np.where(rib, .8, .8 * (hsh(fl(X / 48), fl(Z / 48), 5) - .5)), 1.7 * (course - .5) - .5)
            solid, m, l = solid | band & (r > .948), np.where(band, ID['pedrab'], m), np.where(band, 1.2, l)
        v.m[:, j, :][solid] = m[solid]
        v.l[:, j, :][solid] = l[solid]
    for x, z in PILARES:
        pier(v, x, z, SPRING + 6)
    for x, z, d in tochas():
        v.where((x - 30, FUNDO + 110, z - 30), (x + 30, FUNDO + 200, z + 30), lambda X, Y, Z: (lambda a, c, h: (np.hypot(a, c) < 6 + .6 * (h - 138)) & (h > 138) & (h < 154) | (np.hypot(a, c) < 5) & (h > 122) & (h < 140))(X - x, Z - z, Y - FUNDO), 'ferro', .8)
        v.where((x - 30, FUNDO + 110, z - 30), (x + 30, FUNDO + 200, z + 30), lambda X, Y, Z: (lambda a, c, h: (np.hypot(a, c) < 11 - .34 * (h - 152)) & (h > 152) & (h < 176))(X - x, Z - z, Y - FUNDO), 'brasa', lambda X, Y, Z: 1.6 - (Y - FUNDO - 152) / 12)
    for at in FORNOS:
        furnace(v, at)
    # the gate: four arches one inside the other, and behind the doors nothing but the dark he comes out of
    M, R0, z0 = PORTA['meia'], PORTA['reto'], PORTA['z']

    def gate(x, y, k):
        h = y - FUNDO
        return (abs(x) < M + k) & np.where(h < R0, True, np.hypot(abs(x) + M, h - R0) < 2 * M + k)
    v.where((-180, FUNDO, -800), (180, FUNDO + 450, z0 + 40), lambda x, y, z: gate(x, y, 64) & (z < z0 + 30), 'pedra', lambda x, y, z: 1.6 * (hsh(fl(x / 32), fl(y / 32), 7) - .5))
    for i, k in enumerate((50, 34, 18)):
        v.cut((-180, FUNDO, -800), (180, FUNDO + 450, z0 + 60), lambda x, y, z: gate(x, y, k) & (z > z0 + 30 - 12 * (i + 1)))
        v.where((-180, FUNDO, -800), (180, FUNDO + 450, z0 + 60), lambda x, y, z: gate(x, y, k) & ~gate(x, y, k - 8) & (z > z0 + 30 - 12 * (i + 1) - 8) & (z < z0 + 30 - 12 * i), ('ouro', 'pedrab', 'bronze')[i], .6 if i else .2)
    v.cut((-180, FUNDO, -1010), (180, FUNDO + 450, z0 + 60), lambda x, y, z: (gate(x, y, 2) & (z > z0 - 12) | gate(x, y, -12) & (z <= z0 - 12)) & (z > -960))
    for i in range(7):                                                            # a stair that goes down into it, lit from under
        v.where((-110, 0, -980), (110, FUNDO + 380, z0), lambda x, y, z: (abs(z + 680 + 40 * i) < 4) & gate(x, y, -12) & ~gate(x, y, -24), 'pedrab', -2)
    v.where((-110, FUNDO, -968), (110, FUNDO + 380, -950), lambda x, y, z: gate(x, y, -24), 'poente', lambda x, y, z: 2.6 - (y - FUNDO) / 70 - abs(x) / 60 + 1.6 * (v.noise(x, y, z * 0, 44) - .5))      # somewhere below, a fire
    # over it, the sign of the house: a heart inside a wheel of eight
    zs = z0 - 8
    v.where((-90, FUNDO + 400, zs - 60), (90, FUNDO + 600, zs + 40), lambda x, y, z: (lambda a, b: (np.hypot(a, b) < 76) & (z < zs + 18))(x, y - FUNDO - 500), 'pedra', 0)
    v.where((-90, FUNDO + 400, zs), (90, FUNDO + 600, zs + 40), lambda x, y, z: (lambda a, b: (z < zs + 26) & ((abs(np.hypot(a, b) - 70) < 7) | (np.hypot(a, b) < 70) & (np.hypot(a, b) > 30) & (abs(np.sin(4 * np.arctan2(a, b))) < .30)))(x, y - FUNDO - 500), 'ouro', .2)
    v.where((-40, FUNDO + 460, zs), (40, FUNDO + 540, zs + 40), lambda x, y, z: (lambda a, b: (z < zs + 30) & ((a / 24) ** 2 + ((b - .62 * np.abs(a) + 4) / 20) ** 2 < 1))(x, y - FUNDO - 500), 'bronze', 1.2)
    for at, kind in (((206, -634), 'homem'), ((-206, -634), 'demonio'), ((722, -322), 'dragao'), ((-722, -322), 'elfo'), ((726, 234), 'anao'), ((-726, 234), 'ent'), ((340, 742), 'vazio'), ((-340, 742), 'caido')):
        statue(v, at, (0, -100) if abs(at[0]) > 300 else (at[0] * .8, 300), kind)
    # what holds the hammer: two towers of iron and stone, and the beam across
    for s in (1, -1):
        cx = 262 * s
        v.where((cx - 70, 0, -340), (cx + 70, FUNDO + 720, -180), lambda x, y, z: (lambda a, c, h: (np.maximum(abs(a), abs(c)) < 27 + 12 * (h < 44) + 6 * (h < 70) + 7 * (abs(h - 330) < 9) + np.clip((h - 590) / 2.4, 0, 16)) & (abs(a) + abs(c) < 44 + 18 * (h < 44) + 8 * (h < 70) + np.clip((h - 590) / 1.6, 0, 24)) & (h < 650))(x - cx, z - AN[1], y - FUNDO),
                lambda x, y, z: np.where((fl((y - FUNDO) / 8) % 11 < 1) | (abs(y - FUNDO - 330) < 9), ID['bronze'], ID['pedra']), lambda x, y, z: 1.5 * (hsh(s, fl(y / 32), fl(x / 32)) - .5))
    v.where((-340, FUNDO + 630, -330), (340, FUNDO + 720, -190), lambda x, y, z: (abs(z - AN[1]) < 40) & (y - FUNDO > 636) & (y - FUNDO < 688) & ~((abs(y - FUNDO - 662) < 11) & (abs(z - AN[1]) > 30)), lambda x, y, z: np.where(abs(y - FUNDO - 662) < 20, ID['ferro'], ID['bronze']), lambda x, y, z: .8 * ((fl(x / 8) % 6) < 1))
    for s in (1, -1):                                                             # the two hangers that carry each axle
        for zz in (-312, -224):
            v.where((105 * s - 20, FUNDO + 470, zz - 10), (105 * s + 20, FUNDO + 660, zz + 10), lambda x, y, z: (abs(z - zz) < 7) & (np.where(y - FUNDO > EIXO, abs(x - 105 * s) < 9 + .05 * (y - FUNDO - EIXO), np.hypot(x - 105 * s, y - FUNDO - EIXO) < 15) | (np.hypot(x - 105 * s, y - FUNDO - EIXO) < 15)), 'ferro', .6)
    # the anvil: a foot of stone, a waist, the face, one horn
    def anvil(x, y, z):
        h, c = y - FUNDO, z - AN[1]
        foot = (abs(x) < 100 - 12 * (h > 8)) & (abs(c) < 54 - 6 * (h > 8)) & (h < 17)
        waist = (abs(x) < 58 + .16 * (h - 28) ** 2) & (abs(c) < 29 + .05 * (h - 28) ** 2) & (h >= 16) & (h < 42)
        face = (x > -112) & (x < 92) & (abs(c) < 39) & (h >= 40) & (h < TOPO)
        horn = (x >= 92) & (x < 150) & (abs(c) < 36 * np.sqrt(np.clip(1 - (x - 92) / 60, 0, 1))) & (h >= 42 + (x - 92) * .3) & (h < TOPO)
        return foot | waist | face | horn
    v.where((-116, FUNDO, -330), (160, FUNDO + 70, -190), anvil, lambda x, y, z: np.where(y - FUNDO < 17, ID['pedrab'], ID['ferro']), lambda x, y, z: 1.0 * (y - FUNDO > 56) + .9 * (hsh(fl(x / 16), fl(y / 16), fl(z / 16)) - .5) + 1.0 * (y - FUNDO > 56) * (abs(z - AN[1]) > 30))
    for xx, s in LABIOS:
        v.where((xx - 14, FUNDO + 40, AN[1] + 44 * s - 20), (xx + 14, FUNDO + 70, AN[1] + 44 * s + 20), lambda x, y, z: (abs(x - xx) < 9) & ((z - AN[1]) * s > 34) & ((z - AN[1]) * s < 57) & (y - FUNDO > 48) & (y - FUNDO < 57), 'ferrug', .5)
    things = [[262 * s, -260, 66, 0, 66] for s in (1, -1)] + [[0, -260, 140, 0, 140]] + [[x, z, 110, 0, 110] for x, z in FORNOS] + [[x, z, 70, 0, 70] for x, z in PILARES]
    return v, things


# ------------------------------------------------------------------------------------------------ what moves
def small(blocks=4, px=4, seed=9):
    """A grid for one piece: px px to a voxel, its middle at (0, 8*blocks*px/... , 0)."""
    return Vol(blocks, blocks, 1, scale=1.0 / px, seed=seed)


def moveis():
    """-> {name: (volume, pivot)}: each in px, turned as it hangs in the hall when nothing has moved."""
    out = {}
    v = small(4, 4)                                                               # 256 px wide, 4 px to a voxel
    c = np.array((0, 128, 0.0))

    c = np.array((0, 50, 0.0))

    def head(x, y, z):                                                            # a striking face that flares, a waist, shoulders, and the shaft that goes up into the machine
        h = y - c[1]
        k = np.interp(h, (-46, -30, -29, -12, 12, 26, 46), (77, 77, 66, 58, 58, 70, 62))
        d = np.interp(h, (-46, -30, -29, -12, 12, 26, 46), (52, 52, 44, 38, 38, 48, 42))
        a = (abs(x) < k) & (abs(z) < d) & (abs(x) / k + abs(z) / d < 1.72) & (abs(h) < 46)
        return a | (h >= 46) & (h < 196) & (np.maximum(abs(x), abs(z)) < 15 + 5 * (h < 58) + 4 * (h % 48 > 42)) & (abs(x) + abs(z) < 23 + 7 * (h < 58) + 6 * (h % 48 > 42))
    v.where((-90, 0, -70), (90, 250, 70), head, 'ferro', lambda x, y, z: (lambda h: .8 * (hsh(fl(x / 16), fl(y / 12), fl(z / 16)) - .5) + 1.3 * (abs(h + 30) < 3) + 1.2 * (abs(h - 24) < 3) - .5 * (abs(h) < 14))(y - c[1]))
    v.where((-90, 0, -70), (90, 250, 70), lambda x, y, z: head(x, y, z) & (abs(y - c[1]) < 46) & (abs(y - c[1]) > 10) & (abs(abs(x) - 42) < 6), 'bronze', .2)
    v.where((-90, 0, -70), (90, 250, 70), lambda x, y, z: head(x, y, z) & (abs(y - c[1] + 24) < 5) & ~((abs(x) % 20 < 12) | (abs(z) < 30) & (abs(x) > 50) & (abs(z) % 20 < 12)), 'ouro', .5)      # a row of studs
    v.where((-90, 0, -70), (90, 250, 70), lambda x, y, z: head(x, y, z) & (y - c[1] < -38), 'quente', lambda x, y, z: 1.0 - np.hypot(x / 26, z / 20) + 2 * (v.noise(x, y, z, 14) - .5))      # the face that has been on the heart
    for s in (1, -1):                                                             # the sign of the house on both sides, and the rings the chains take
        v.where((-30, 20, -60), (30, 80, 60), lambda x, y, z: (lambda a, b: (a / 17) ** 2 + ((b - .62 * np.abs(a) + 3) / 15) ** 2 < 1)(x, y - c[1]) & (z * s > 30) & (z * s < 43), 'ouro', .3)
        v.where((45 * s - 14, 90, -14), (45 * s + 14, 126, 14), lambda x, y, z: (abs(np.hypot(x - 45 * s, y - c[1] - 52) - 9) < 4) & (abs(z) < 6), 'ferro', 1.2)
    out['cabeca'] = (v, c)
    v = small(4, 4)

    def gear(x, y, z):
        r, a = np.hypot(x, y - c[1]), np.arctan2(x, y - c[1])
        tooth = np.cos(a * DENTE) > -.1 + .05 * (r - RODA)
        rim = (r < RODA - 7) & (r > RODA - 27) | (r >= RODA - 8) & (r < RODA + 7) & tooth
        arm = (abs(((a / (2 * np.pi) * 6) % 1) - .5) * 2 * np.pi * r / 6 < 10) & (r < RODA - 20)
        return (rim | arm | (r < 26)) & (abs(z) < 11 - 3 * (r > RODA - 8)) & (r > 9)
    v.where((-120, 0, -20), (120, 256, 20), gear, 'ferrug', lambda x, y, z: (lambda r: 1.2 * (abs(r - RODA + 24) < 4) - .6 * (r < RODA - 27) + .9 * (hsh(fl(x / 12), fl(y / 12)) - .5))(np.hypot(x, y - c[1])))
    out['roda'] = (v, c)
    v = small(4, 4)
    v.where((-80, 40, -40), (80, 216, 40), lambda x, y, z: (lambda r: ((r < POLIA - 6) & (r > 38) | (r < POLIA + 5) & (r > 38) & (abs(z) > 10) | (r < 16) | (abs(x) < 7) & (r < 44) | (abs(y - c[1]) < 7) & (r < 44)) & (abs(z) < 16 + 8 * (r < 16) * 3.4))(np.hypot(x, y - c[1])), 'ferro',
            lambda x, y, z: .9 * (abs(z) > 10) + .8 * (hsh(fl(x / 12), fl(y / 12)) - .5))
    out['polia'] = (v, c)
    v = small(4, 4)
    v.where((-40, 60, -40), (40, 200, 40), lambda x, y, z: (lambda h: (abs(x) < 27 - 4 * (abs(h) % 30 > 25)) & (abs(z) < 27 - 4 * (abs(h) % 30 > 25)) & (abs(h) < 44) | (abs(np.hypot(x, h - 50) - 9) < 4) & (abs(z) < 6))(y - c[1]), 'ferro', lambda x, y, z: .9 * (hsh(fl(x / 16), fl(y / 30), fl(z / 16)) - .5) + .3)
    v.where((-40, 60, -40), (40, 200, 40), lambda x, y, z: (abs(y - c[1]) < 9) & (np.maximum(abs(x), abs(z)) < 29), 'ouro', -.2)
    out['peso'] = (v, c)
    M, R0 = PORTA['meia'], PORTA['reto']
    for s, k in ((1, 'L'), (-1, 'R')):                                            # the leaves hang by their outer edge
        v = Vol(6, 6, 1, scale=.25, seed=5)
        inside = lambda x, y, z: (x * s > .5) & (x * s < M - 1) & (y > 3) & np.where(y < R0, True, np.hypot(abs(x) + M, y - R0) < 2 * M - 2)
        panel = lambda x, y: (abs((abs(x) % 50) - 25) < 17) & (abs((y % 76) - 38) < 29)
        v.where((-M, 0, -12), (M, 384, 12), lambda x, y, z: inside(x, y, z) & (abs(z) < 6 - 2.5 * panel(x, y)), 'bronze', lambda x, y, z: 1.0 * ~panel(x, y) + .8 * (hsh(fl(x / 12), fl(y / 24)) - .5) - .9)
        v.where((-M, 0, -14), (M, 384, 14), lambda x, y, z: inside(x, y, z) & (abs(z) < 8) & ((y % 76 < 7) | (abs(abs(x) - 6) < 4)), 'ferro', .9)
        # each panel has a heart beaten into it, pierced by a nail
        heart = lambda x, y: (lambda a, b: (a / 11) ** 2 + ((b - .62 * np.abs(a) + 2) / 10) ** 2 < 1)((abs(x) % 50) - 25, (y % 76) - 38)
        v.where((-M, 0, -14), (M, 384, 14), lambda x, y, z: inside(x, y, z) & (abs(z) < 7.9) & heart(x, y) & panel(x, y), 'ouro', -.6)
        v.where((14 * s - 14, 90, 0), (14 * s + 14, 130, 20), lambda x, y, z: (abs(np.hypot(x - 22 * s, y - 112) - 10) < 3.4) & (z > 6) & (z < 14), 'ouro', 1.2)
        out['porta' + k] = (v, np.array((M * s, 0, 0.0)))
    v = small(3, 4)
    v.where((-50, 0, -10), (50, 110, 10), lambda x, y, z: (abs(x) < 41) & (y < 92) & (abs(z) < 5) & ((abs(x) % 20 < 11) | (y % 30 < 8) | (y > 80) | (abs(x) > 34)), 'ferro', lambda x, y, z: 1.0 * (y % 30 < 8) + .7 * (hsh(fl(x / 8), fl(y / 8)) - .5))
    out['tampa'] = (v, np.array((0, 0, 0.0)))
    v = Vol(3, 3, 1, scale=1 / 3, seed=5)                                         # one link: 44 px from end to end, longer than whoever fights here
    lc = np.array((0, 72, 0.0))

    def link(x, y, z):
        h = np.maximum(0, abs(y - lc[1]) - 9)
        return (abs(np.hypot(x, h) - 9.6) < 3.9) & (abs(z) < 4)
    v.where((-20, 40, -10), (20, 104, 10), link, 'ferro', lambda x, y, z: 1.3 * (z > 1) + 1.0 * (hsh(fl(x / 6), fl(y / 9)) - .5) - .2)
    out['elo'] = (v, lc)
    v = Vol(3, 3, 1, scale=1 / 2, seed=5)                                         # the heart, still a lump: veins of light over what has begun to set
    hc = np.array((0, 24, 0.0))

    def heart(x, y, z):
        h = y - hc[1]
        lobe = (x / 17) ** 2 + ((h - .34 * np.abs(x) + 2) / 15) ** 2 + (z / 13) ** 2 < 1
        return lobe | (np.hypot(x - 5, z) < 4.5) & (h > 8) & (h < 21) | (np.hypot(x + 6, z - 2) < 3.6) & (h > 8) & (h < 18)
    v.where((-22, 0, -20), (22, 48, 20), heart, 'quente', lambda x, y, z: 1.3 - 4.2 * (abs(v.noise(x, y, z, 7) - .5) > .11) * (v.noise(x + 9, y, z, 12) > .40) + .5 * (v.noise(x, y, z, 4) - .5))
    out['coracao'] = (v, np.array((0, 24 - 15.0, 0)))
    return out


# ------------------------------------------------------------------------------------------------ for the page
def dados(R, pal):
    """R = cavaleiro_rig (faces, pack), pal = the page's palette. -> (packed faces of the place, its size, things, DATA.arena)"""
    use()
    ramp = np.zeros((len(MATS), 6, 3))
    for i, m in enumerate(MATS[1:], 1):
        ramp[i] = [[int(c[j:j + 2], 16) for j in (1, 3, 5)] for c in RAMPS[m].split()]
    hot = np.isin(np.arange(64), [ID['brasa'], ID['quente'], ID['poente']])

    def paint(v, F, sh, dim=1.0):
        i = tuple(F[:, :3].T)
        mat, l = v.m[i].astype(int), v.l[i]
        step = np.clip(2.3 + 1.05 * l + .8 * (hsh(F[:, 0], F[:, 1], F[:, 2]) - .5), 0, 4.99)
        a = step.astype(int)
        rgb = ramp[mat, a] + (ramp[mat, np.minimum(5, a + 1)] - ramp[mat, a]) * (np.round((step - a) * 3) / 3)[:, None]
        lit = np.round(np.clip(sh[i], .25, 1.25) * 12) / 12
        return np.where(hot[mat][:, None], rgb, rgb * lit[:, None] * dim), np.where(hot[mat], 2, np.where(np.isin(mat, [ID[m] for m in ('ferro', 'ouro', 'bronze')]), 1, 0))
    v, things = place()
    sh = v.shade() * 1.05
    F = R.faces(v.m)
    N = v.m.shape
    edge = (F[:, 0] == 0) & (F[:, 3] == 1) | (F[:, 2] == 0) & (F[:, 3] == 5) | (F[:, 0] == N[0] - 1) & (F[:, 3] == 0) | (F[:, 2] == N[2] - 1) & (F[:, 3] == 4) | (F[:, 1] == 0) & (F[:, 3] == 3) | (F[:, 1] == N[1] - 1) & (F[:, 3] == 2)
    floor = (F[:, 1] == FUNDO // 8 - 1) & (F[:, 3] == 2)                              # the floor itself is painted by the page
    F = F[~edge & ~floor]
    y = (F[:, 1] + .5) * 8 - FUNDO
    rgb, kind = paint(v, F, sh, 1.22)
    dark = np.clip(1.12 - np.clip(y - 120, 0, None) / 900, .34, 1.12)                # the light does not reach the vaults
    kind[kind == 1] = 0
    rgb = np.where((kind == 2)[:, None], rgb, rgb * (np.round(dark * 16) / 16)[:, None]).clip(0, 255)
    warm = np.zeros(len(F))                                                       # the light of the bowls and of the slots in the lids, laid on the stone by hand
    c = np.c_[(F[:, 0] + .5) * 8 + v.o[0], y, (F[:, 2] + .5) * 8 + v.o[2]]
    nrm = np.array(covil_vol.DIRS, float)[F[:, 3]]
    for q, k, a in [((x, 166, z), 1.15, 74.0) for x, z, _ in tochas()] + [((x + 40 * (AN[0] - x) / 560, 46, z + 40 * (AN[1] - z) / 560), .9, 80.0) for x, z in FORNOS]:
        d = np.array(q) - c
        e = np.linalg.norm(d, axis=1)
        warm += k * np.exp(-(e / a) ** 1.5) * np.clip(.35 + .65 * (d * nrm).sum(1) / np.maximum(e, 1), 0, 1)
    warm = np.round(np.clip(warm, 0, 1.3) * 10)[:, None] / 10
    rgb = np.where((kind == 2)[:, None], rgb, rgb * (1 + warm * (1.25, .78, .38)) + warm * (26, 12, 4)).clip(0, 255)
    far = R.pack(F, pal(rgb, kind))
    mv, raw, at = {}, [], 0
    for name, (p, piv) in moveis().items():
        F = R.faces(p.m)
        q = p.m.shape
        rgb, kind = paint(p, F, np.clip(p.shade() * 1.1, 0, 1.2), .80)
        raw.append(R.pack(F, pal(rgb, kind), np.zeros((len(F), 4), int), np.tile((1.0, 0, 0, 0), (len(F), 1))))
        mv[name] = {'de': at, 'n': len(F), 'px': p.s, 'o': [float(a) for a in p.o], 'piv': [float(a) for a in piv]}
        at += len(F)
    print('catedral: lugar', len(far), 'moveis', {k: q['n'] for k, q in mv.items()})
    b64 = lambda a: R.base64.b64encode(a.tobytes()).decode()
    return far, N, things, {'pecas': mv, 'faces': b64(np.concatenate(raw)), 'fundo': FUNDO, 'an': AN, 'topo': TOPO, 'roda': RODA, 'eixo': EIXO, 'polia': POLIA, 'dente': DENTE, 'porta': PORTA,
                            'fornos': FORNOS, 'anel': ANEL, 'anelw': ANELW, 'canal': CANAL, 'pocas': POCAS, 'poca': POCA, 'labios': LABIOS, 'vala': VALA}


if __name__ == '__main__':
    import time

    import cavaleiro_rig as R
    t = time.time()
    dados(R, R.Palette())
    print('s', round(time.time() - t, 1))
