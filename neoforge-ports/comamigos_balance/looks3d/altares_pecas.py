"""What the altars of altares.py begin with and what raises them: for each lineage the core (one block) and four pieces (two blocks a side,
shrunk to one in the hand), made of the same materials.
usage: python altares_pecas.py <preview dir> [demon elf ent fallen]
       python altares_pecas.py --export      writes, for the five sizes and the pieces, assets/comamigos_balance/lair/<lineage>_*.bin (tier/LairForm),
       textures/block/lair/<lineage>/*.png and the images of the meter, textures/gui/forge/*.png (client/ForgeMeter)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altares import SETS, bark_of, block, cage, crescent, fire, heart_dead, leaves, ram, rivers, star, textures, use  # noqa: E402
from covil import chain, octa  # noqa: E402
from covil_vol import ID, Vol, preview  # noqa: E402


def ring(v, q0, q1, y0, y1, mat, lvl=0.4):
    v.where((-q1 - 1, y0, -q1 - 1), (q1 + 1, y1, q1 + 1), lambda x, y, z: (np.hypot(x, z) < q1) & (np.hypot(x, z) >= q0) & (y >= y0) & (y < y1), mat, lvl)


def around(n, turn=0.0):
    for i in range(n):
        a = math.radians(360 / n * i + turn)
        yield i, math.cos(a), math.sin(a)


# ------------------------------------------------------------------------------------------------ Demon
def demon1():
    v = Vol(1, 1, 1, seed=61)
    block(v, -7, 7, 0, 2, -7, 7, 'stone', 0.4)
    block(v, -5, 5, 2, 7, -5, 5, 'brick', 0.3)
    block(v, -6, 6, 7, 9, -6, 6, 'gold', 0.6)
    fire(v, (0, 8.6, 0), 6.5, 2.6, 'soul', 9)
    for _, c, s in around(4, 45):
        v.tube([(7.6 * c, 2, 7.6 * s), (9.4 * c, 7, 9.4 * s), (8.4 * c, 11, 8.4 * s), (6.0 * c, 14, 6.0 * s)], 1.5, 0.5, 'horn', (-0.8, 2.4), rings=4, depth=0.8)
    return v


def demon_horns():
    v = Vol(2, 2, 1, seed=62)
    ring(v, 5, 10, 0, 4, 'brick')
    ring(v, 9, 11, 1, 3, 'gold', 1.0)
    fire(v, (0, 2, 0), 13, 3.6, 'soul', 3)
    for _, c, s in around(4, 45):
        v.tube([(9 * c, 3, 9 * s), (13 * c, 11, 13 * s), (12 * c, 21, 12 * s), (6 * c, 29, 6 * s)], 2.8, 0.5, 'horn', (-1, 2.4), rings=8, depth=1)
    return v


def demon_ram():
    v = Vol(2, 2, 1, seed=63)
    ram(v, (0, 17.5, -1), 1.30, 0.84)
    ring(v, 0, 6, 0, 2, 'brick')
    v.tube([(0, 1, -3), (0, 14, -4)], 1.8, 1.8, 'horn', (-0.4, 0.4), rings=4)
    return v


def demon_seal():
    """The pact, written: a disc of black iron stood on its edge, the star burning in it, held by a chain."""
    v = Vol(2, 2, 1, seed=64)
    mark = star(9.4, 0.8)
    v.where((-15, 1, -3), (15, 31, 3), lambda x, y, z: (np.hypot(x, y - 16) < 14.4) & (np.abs(z) < 2), 'iron', lambda x, y, z: 0.3 + 1.6 * (np.hypot(x, y - 16) > 12.6))
    v.where((-15, 1, 1), (15, 31, 3), lambda x, y, z: (np.hypot(x, y - 16) < 14.4) & (np.hypot(x, y - 16) > 12.8) & (z < 3), 'gold', 0.8)
    v.where((-15, 1, 0), (15, 31, 3), lambda x, y, z: mark(x, y - 16) & (z < 2) & (z > 0) & (np.hypot(x, y - 16) < 12.6), 'lava')
    v.ball((0, 16, 2.4), (2.6, 2.6, 1.6), 'crim', 1.4)
    chain(v, (-13, 24, 2), (13, 24, 2), 9, 1.1, 'iron')
    block(v, -7, 7, 0, 3, -5, 5, 'brick', 0.5)
    return v


def demon_crown():
    v = Vol(2, 2, 1, seed=65)
    ring(v, 8.4, 10.8, 1, 8, 'iron')
    ring(v, 8.2, 11.6, 1, 2, 'gold', 1.2)
    ring(v, 8.2, 11.6, 7, 8, 'gold', 1.2)
    for i, c, s in around(8, 22.5):
        v.tube([(10 * c, 7, 10 * s), (11.4 * c, 12, 11.4 * s), (10.2 * c, 17 if i % 2 else 14, 10.2 * s)], 1.6, 0.4, 'iron', (0, 2.2))
        v.ball((11.2 * c, 4.5, 11.2 * s), 1.3, 'lava')
    for s in (1, -1):
        v.tube([(9 * s, 5, -2), (13.6 * s, 10, -4), (13.6 * s, 20, -3), (8.6 * s, 29, 2)], 2.7, 0.4, 'horn', (-1.2, 2.4), rings=9, depth=0.8)
    fire(v, (0, 9, 10), 9, 2.2, 'soul', 5)
    return v


# ------------------------------------------------------------------------------------------------ Elf
def basin(v, y, r, h, foot):
    """A silver dish with the sky in it."""
    v.tube([(0, 0, 0), (0, y, 0)], foot, foot * 0.55, 'silver', (0.4, 0.8), rpow=2)
    v.where((-r - 1, y, -r - 1), (r + 1, y + h, r + 1), lambda x, Y, z: (np.hypot(x, z) < r * (0.45 + 0.55 * np.sqrt(np.clip((Y - y) / h, 0, 1)))) & (Y < y + h), 'silver', lambda x, Y, z: -0.4 + 1.8 * (Y > y + h - 1.1))
    v.where((-r, y + h - 1, -r), (r, y + h, r), lambda x, Y, z: (np.hypot(x, z) < r * 0.80) & (Y > y + h - 1), lambda x, Y, z: np.where((np.hypot(x, z) < r * 0.55) & (np.hypot(x - r * 0.24, z + r * 0.10) > r * 0.46), ID['lava'], ID['water']), 0.8)


def elf1():
    v = Vol(1, 1, 1, seed=66)
    ring(v, 0, 6, 0, 1, 'brick')
    basin(v, 1, 7.4, 6, 3.2)
    for s in (1, -1):
        v.tube([(6.4 * s, 6, -2), (7.2 * s, 10, -3), (5 * s, 13.6, -3.4)], 1.0, 0.5, 'silver', (0.4, 2))
    moon = ('..####..', '.###....', '###.....', '##......', '##......', '###....#', '.######.', '..####..')      # so small, it is drawn by hand
    for j, row in enumerate(moon):
        for i, c in enumerate(row):
            if c == '#':
                block(v, i - 4, i - 3, 15 - j, 16 - j, -5, -3, 'lava')
    return v


def elf_cup():
    v = Vol(2, 2, 1, seed=67)
    ring(v, 0, 8, 0, 2, 'silver', 0.6)
    basin(v, 2, 13.6, 14, 4.4)
    ring(v, 2.2, 3.6, 7, 9, 'gold', 1)
    for _, c, s in around(5, 18):
        v.tube([(5 * c, 6, 5 * s), (12.6 * c, 10, 12.6 * s), (14.2 * c, 18, 14.2 * s), (12.4 * c, 23, 12.4 * s)], 1.2, 0.5, 'silver', (0, 2))
        v.ball((12.4 * c, 23.6, 12.4 * s), 1.4, 'lava')
    return v


def elf_arch():
    v = Vol(2, 2, 1, seed=68)
    block(v, -13, 13, 0, 3, -5, 5, 'brick', 0.4)
    for s in (1, -1):
        v.tube([(10 * s, 2, 0), (13 * s, 11, -1), (11 * s, 21, -1), (3 * s, 28, 0)], 2.4, 1.0, 'bark', (-0.4, 1.4))
        leaves(v, (11.4 * s, 22, -1), 4.2, ('leaf', 'leafl', 'leaf'), 5 + s)
        leaves(v, (12.0 * s, 10, -2), 3.0, ('leafl', 'leaf', 'leafl'), 8 + s)
    leaves(v, (0, 28, 0), 3.6, ('leaf', 'leafl', 'leaf'), 4)
    crescent(v, (0, 15, 0), 7.4, 2, turn=0.5)
    return v


def elf_astrolabe():
    v = Vol(2, 2, 1, seed=69)
    C = 17.5
    v.tube([(0, 0, 0), (0, 6, 0)], 5.6, 1.6, 'silver', (0.6, 0.4), rpow=1.6)
    hoop = lambda f, r, t: v.where((-15, 1, -15), (15, 32, 15), lambda x, y, z: (np.abs(np.sqrt(x * x + (y - C) ** 2 + z * z) - r) < t) & (np.abs(f(x, y - C, z)) < t), 'gold', 0.9)
    hoop(lambda x, y, z: z, 13.4, 1.1)
    hoop(lambda x, y, z: 0.80 * y + 0.60 * x, 11.0, 1.0)
    v.where((-15, 1, -15), (15, 32, 15), lambda x, y, z: (np.abs(np.sqrt(x * x + (y - C) ** 2 + z * z) - 11.2) < 1) & (np.abs(0.80 * (y - C) - 0.45 * x + 0.40 * z) < 1), 'silver', 1)
    v.ball((0, C, 0), 5.6, 'night', 0.6)
    crescent(v, (0, C, 5.2), 3.2, 1.4, turn=0.5)
    for a, r in ((40, 13.4), (160, 13.4), (285, 13.4)):
        v.ball((r * math.cos(math.radians(a)), C + r * math.sin(math.radians(a)), 0), 1.7, 'lava')
    return v


def elf_diadem():
    v = Vol(2, 2, 1, seed=70)
    ring(v, 9.4, 11.2, 3, 6, 'silver', 0.8)
    for i, c, s in around(12, 15):
        h = 5 if s < 0.8 else 1
        v.tube([(10.6 * c, 5, 10.6 * s), (11.6 * c, 6 + h * 0.6, 11.6 * s), (10.8 * c, 6 + h, 10.8 * s)], 1.1, 0.4, 'silver', (0.4, 2))
        if i % 3 == 1:
            v.ball((11.2 * c, 4.5, 11.2 * s), 1.4, 'lava')
    crescent(v, (0, 17.4, 11), 7.6, 1.2, turn=math.pi / 2, cut=0.88, off=0.44)
    v.ball((0, 19.4, 11), (1.5, 2.2, 1.2), 'gold', 1.6)
    for s in (1, -1):
        v.tube([(3.0 * s, 6, 11), (8.2 * s, 7.6, 8.6), (11.6 * s, 13, 4.0)], 1.1, 0.5, 'gold', (0.4, 1.8))
    return v


# ------------------------------------------------------------------------------------------------ Ent
def seed_of(v, y, r, k, n, bark, spread):
    v.ball((0, y, 0), (r, r * 1.25, r), 'lava')
    for _, c, s in around(n, 12):
        v.tube([(spread * c, 1 * k, spread * s), (spread * 0.72 * c, 3 * k, spread * 0.72 * s), (r * 1.12 * c, y, r * 1.12 * s), (r * 0.5 * c, y + r * 1.35, r * 0.5 * s)], 1.5 * k, 0.7 * k, bark, (-0.2, 1.2))


def sprout(v, y, k):
    v.tube([(0, y, 0), (0.6 * k, y + 4 * k, 0)], 1.0 * k, 0.7 * k, 'leaf', (0, 1))
    for s in (1, -1):
        v.ball((3.4 * k * s + 0.6 * k, y + (4.8 + 0.5 * s) * k, 0), (3.4 * k, 1.1 * k, 1.9 * k), 'leafl', 0.8 + 0.6 * s)


def ent1():
    v = Vol(1, 1, 1, seed=74)
    v.where((-8, 0, -8), (8, 3, 8), lambda x, y, z: (np.hypot(x, z) < 7.2 - 0.9 * y), 'moss', lambda x, y, z: (v.noise(x, y, z, 2) - 0.4) * 2.4)
    seed_of(v, 6.2, 3.2, 0.75, 6, bark_of(v, 0, 5), 7.0)
    sprout(v, 10, 0.95)
    return v


def ent_sprout():
    v = Vol(2, 2, 1, seed=75)
    v.where((-14, 0, -14), (14, 5, 14), lambda x, y, z: (np.hypot(x, z) < 13 - 1.1 * y), 'moss', lambda x, y, z: (v.noise(x, y, z, 3) - 0.4) * 2.4)
    seed_of(v, 11, 5.4, 1.5, 7, bark_of(v, 0, 8), 13)
    sprout(v, 18, 1.9)
    v.ball((-9, 5, 8), 1.7, 'bloom', 1.8)
    v.ball((9, 5, 9), 1.5, 'shroom', 1.4)
    return v


def ent_knot():
    """Roots that closed round a drop of amber."""
    v = Vol(2, 2, 1, seed=76)
    bark = bark_of(v, 0, 9)
    v.ball((0, 16, 0), 6.4, 'lava')
    for i, (tilt, r, w) in enumerate(((0.1, 11.4, 2.9), (1.15, 10.4, 2.7), (2.2, 11.2, 2.8))):
        pts = [(math.cos(a) * r * math.cos(tilt), 16 + math.sin(a) * r, math.cos(a) * r * math.sin(tilt)) for a in np.linspace(0, 2 * math.pi, 13)]
        v.tube(pts, w, w * 0.9, bark, (-0.3 + 0.3 * i, 0.8))
    for a, y in ((0.6, 27), (2.7, 6), (4.4, 24)):
        p = (math.cos(a) * 10, y, math.sin(a) * 10)
        leaves(v, p, 3.4, ('leaf', 'leafl', 'leaf'), int(a * 10))
    for _, c, s in around(4, 30):
        v.tube([(6 * c, 6, 6 * s), (10 * c, 3, 10 * s), (13.4 * c, 0.8, 13.4 * s)], 1.9, 0.7, bark, (0, 0.8))
    return v


def ent_mask():
    v = Vol(2, 2, 1, seed=77)
    bark = bark_of(v, -8, 9)
    v.where((-13, 0, -7), (13, 32, 9), lambda x, y, z: (((x / (10.6 - 0.16 * np.abs(y - 18))) ** 2 + ((y - 16) / 14.6) ** 2) < 1) & (z < 5.5 - 0.045 * x * x) & (z > -1 - 0.05 * x * x),
            lambda x, y, z: bark(0, x, y, z), lambda x, y, z: (v.noise(x * 2, y * 0.4, z, 3) - 0.5) * 3)
    for s in (1, -1):
        v.tube([(1.6 * s, 20.4, 5.0), (5.4 * s, 23.4, 5.2), (9.4 * s, 22, 2.6)], 1.8, 0.9, 'wood', (1.0, 1.6))
        v.ball((4.8 * s, 18.8, 4.6), (2.5, 1.5, 1.8), 'woodd', -3)
        v.ball((4.8 * s, 18.6, 5.4), (1.6, 0.95, 1.4), 'lava')
        v.tube([(2.2 * s, 12, 5.4), (4.8 * s, 9.6, 4.8), (5.4 * s, 3, 3)], 1.7, 0.6, 'moss', (1, 0))
        v.tube([(6 * s, 28, 1), (10 * s, 30, 0), (12.6 * s, 31, 0)], 1.4, 0.5, 'wood', (0, 1.6))
        leaves(v, (10.6 * s, 27.4, 0), 3.4, ('leaf', 'leafl', 'leafd'), 3 + s)
    v.tube([(0, 20, 5.2), (0, 15, 7.2), (0, 13.2, 6.6)], 1.3, 1.9, 'wood', (0.4, 1.4))
    v.where((-4, 9, 2), (4, 11, 7), lambda x, y, z: (np.abs(x) < 3.6) & (np.abs(y - 10) < 0.9), 'woodd', -3)
    v.tube([(0, 8.6, 4.8), (0.6, 4, 4), (0, 0.6, 2.4)], 2.6, 0.7, 'moss', (0.8, -0.4))
    leaves(v, (0, 29, 1), 4.0, ('leaf', 'leafl', 'leaf'), 9)
    return v


def ent_crown():
    v = Vol(2, 2, 1, seed=78)
    bark = bark_of(v, 0, 10)
    for w in (0, 1, 2):
        v.tube([(math.cos(a) * (10 + 0.8 * math.sin(3 * a + 2 * w)), 4 + 1.8 * math.sin(4 * a + 2.1 * w), math.sin(a) * (10 + 0.8 * math.cos(3 * a + 2 * w))) for a in np.linspace(0, 2 * math.pi, 25)], 1.5, 1.4, bark, (0, 0.6))
    for i, c, s in around(7, 90):
        h = (24, 17, 20, 15, 15, 20, 17)[i]
        v.tube([(10 * c, 4, 10 * s), (12.6 * c, 4 + h * 0.45, 12.6 * s), (11.4 * c, 4 + h, 11.4 * s)], 1.7, 0.5, bark, (0, 1.6))
        v.tube([(12.4 * c, 4 + h * 0.5, 12.4 * s), (13.4 * c - 2 * s, 5 + h * 0.75, 13.4 * s + 2 * c)], 0.9, 0.4, 'wood', (0, 1.6))
        leaves(v, (11.4 * c, 4 + h * 0.92, 11.4 * s), 2.8, ('leaf', 'leafl', 'leaf'), 30 + i)
        v.ball((11.6 * c, 6.4, 11.6 * s), 1.6, 'bloom' if i % 2 else 'lava', 1.6)
    return v


# ------------------------------------------------------------------------------------------------ Coração Caído
def fallen1():
    v = Vol(1, 1, 1, seed=84)
    v.where((-8, 0, -8), (8, 3, 8), lambda x, y, z: octa(x, z) < 6.8 - 0.6 * (y > 1), 'brick', 0.4)
    heart_dead(v, (0, 7.8, 0), 3.7)
    for y in (6.4, 10):
        for s in (1, -1):
            v.tube([(0.8 * s, y + 1, -5), (5.2 * s, y + 1.4, -2.6), (5.4 * s, y, 1.6), (3.0 * s, y - 1.2, 4.6)], 0.95, 0.5, 'bone', (0, 1.8))
    v.tube([(0, 2, -5), (0, 8, -6), (0, 13.6, -4)], 1.2, 0.9, 'bone', (-0.4, 1))
    return v


def fallen_urn():
    v = Vol(2, 2, 1, seed=85)
    R = lambda y: np.interp(y, (0, 2, 4, 12, 19, 23, 25, 28), (6.4, 6.4, 4.8, 11.4, 9.8, 5.4, 5.2, 7.4))
    run = rivers(5, 5, 1, 17, (1, 13), 3.4, 0.8, 0.4, 1.1)
    v.where((-13, 0, -13), (13, 28, 13), lambda x, y, z: (np.hypot(x, z) < R(y)) & ((np.hypot(x, z) > R(y) - 2.2) | (y < 21)) & ~((x > 1) & (y > 24 - 0.6 * x) & (z > 0)),
            lambda x, y, z: np.where((z > 0) & (run(x, y) < -0.1), ID['lava'], np.where(np.abs(y - 20.5) < 1, ID['iron'], ID['brick'])), lambda x, y, z: 0.2 + 1.4 * (np.abs(y - 20.5) < 1) + (v.noise(x, y, z, 4) - 0.5) * 1.6)
    v.where((-5, 20, -5), (5, 22, 5), lambda x, y, z: np.hypot(x, z) < 4, 'lava')
    for s in (1, -1):
        v.tube([(8.6 * s, 20, 0), (13 * s, 22, 0), (12.6 * s, 15, 0), (10.4 * s, 11, 0)], 1.4, 1.0, 'bone', (0.4, 1.4))
    return v


def fallen_hand():
    """A hand that came up from below and did not let go."""
    v = Vol(2, 2, 1, seed=86)
    v.where((-12, 0, -12), (12, 4, 12), lambda x, y, z: (octa(x, z) < 10.6 - 0.7 * y), 'brick', 0.4)
    run = rivers(4, 6, 3, 11, (0, 0), 3, 0.5, 0.2, 1.1)
    v.where((-12, 1, -12), (12, 4, 12), lambda x, y, z: (run(x, z) < -0.2) & (octa(x, z) < 10.6 - 0.7 * y), 'lava')
    for x in (-1.8, 1.8):
        v.tube([(x, 2, 0), (x * 0.8, 11, -1)], 1.7, 1.4, 'bone', (-0.8, 0.6))
    v.ball((0, 13, -1), (6.4, 3.2, 2.4), 'bone', 0.2)
    for x, L, lean in ((-5.6, 11, -5.0), (-2.0, 14, -2.0), (2.0, 13.4, 1.8), (5.6, 10, 5.0)):                     # open, the tips bent over what it holds
        a, b, c = (x, 14, -2), (x + lean * 0.8, 14 + L * 0.62, -3.6), (x + lean * 0.7, 14 + L, 0.6)
        for p, q in ((a, b), (b, c)):
            v.tube([p, q], 1.2, 0.9, 'bone', (0.2, 1))
            v.ball(b, 1.45, 'bone', 1.4)
        v.tube([c, (c[0] * 0.86, c[1] - 1.6, 3.8)], 0.9, 0.4, 'bone', (1, 2))
    v.tube([(5, 11, 0), (9.6, 13.6, 4), (9.2, 17.6, 7)], 1.5, 0.6, 'bone', (0, 1.6))
    heart_dead(v, (0, 19.4, 3.2), 4.6)
    return v


def fallen_ribs():
    v = Vol(2, 2, 1, seed=87)
    back = [(0, 1, -7), (0, 11, -10), (0, 21, -9), (0, 30, -4)]
    v.tube(back, 2.2, 1.4, 'bone', (-0.6, 0.8))
    for y, z in ((4, -8), (9, -9.6), (14, -10), (19, -9.4), (24, -7.6)):
        v.ball((0, y, z), (2.9, 1.3, 2.6), 'bone', 0.7)
    heart_dead(v, (0, 14, 0), 6.8)
    cage(v, 0, 10, 23, 12, 9, 4, 1.6)
    return v


def fallen_crown():
    """No points of gold: a ring of rib ends, broken on one side, and one crack that still shines."""
    v = Vol(2, 2, 1, seed=88)
    gap = lambda x, z: np.abs(np.arctan2(z, x) - 0.75) < 0.30
    run = lambda x, y, z: np.abs(y - 6 - 1.6 * np.sin(np.arctan2(z, x) * 7)) < 0.75
    v.where((-13, 2, -13), (13, 11, 13), lambda x, y, z: (np.hypot(x, z) < 11.4) & (np.hypot(x, z) > 8.6) & (y >= 2) & (y < 10) & ~gap(x, z),
            lambda x, y, z: np.where(run(x, y, z), ID['lava'], ID['iron']), lambda x, y, z: 0.3 + 1.2 * ((y < 3) | (y > 9)))
    for i, c, s in around(9, 20):
        if i == 0:
            continue
        h = (0, 14, 17, 15, 11, 9, 9, 11, 14)[i]
        v.tube([(10.6 * c, 8, 10.6 * s), (12.4 * c, 9 + h * 0.6, 12.4 * s), (9.0 * c, 10 + h, 9.0 * s)], 1.8, 0.5, 'bone', (-0.2, 2.0), rings=4, depth=0.4)
    heart_dead(v, (0, 7.6, 11.2), 3.4)
    return v


CORES = {'demon': demon1, 'elf': elf1, 'ent': ent1, 'fallen': fallen1}
PIECES = {'demon': {'horns': demon_horns, 'ram': demon_ram, 'seal': demon_seal, 'crown': demon_crown},
          'elf': {'cup': elf_cup, 'arch': elf_arch, 'astrolabe': elf_astrolabe, 'diadem': elf_diadem},
          'ent': {'sprout': ent_sprout, 'knot': ent_knot, 'mask': ent_mask, 'crown': ent_crown},
          'fallen': {'urn': fallen_urn, 'hand': fallen_hand, 'ribs': fallen_ribs, 'crown': fallen_crown}}

# the plate of the meter: its line of metal (dark, bright, when ready) and its claws
PLATES = {'demon': (((120, 34, 28), (196, 70, 40), (111, 228, 220)), (120, 88, 74)), 'elf': (((118, 130, 150), (185, 198, 216), (225, 240, 255)), (206, 216, 230)),
          'ent': (((92, 66, 36), (102, 136, 57), (253, 213, 102)), (132, 98, 59)), 'fallen': (((74, 56, 128), (138, 100, 255), (200, 184, 255)), (200, 188, 168))}
# what shines breathes: how fast, and in what rhythm
BREATH = {'demon': (3, lambda q: 0.5 + 0.5 * math.sin(2 * math.pi * q)), 'elf': (6, lambda q: 0.5 + 0.5 * math.sin(2 * math.pi * q)), 'ent': (5, lambda q: 0.5 + 0.5 * math.sin(2 * math.pi * q)),
          'fallen': (3, lambda q: max(math.exp(-((q - 0.12) / 0.07) ** 2), 0.6 * math.exp(-((q - 0.36) / 0.08) ** 2)))}


def write():
    import json
    from PIL import Image
    from altares import BUILD, RAMPS, SHINE
    from covil import hx
    from covil_medidor import icon, plate
    from covil_vol import MATS, export
    res = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'comamigos_balance')
    save = lambda a, *p: (os.makedirs(os.path.dirname(os.path.join(res, 'textures', *p)), exist_ok=True), Image.fromarray(a.clip(0, 255).astype('uint8')).save(os.path.join(res, 'textures', *p)))
    for race in SETS:
        use(race)
        tex = textures(race)
        for i, m in enumerate(MATS[1:], 1):
            t = tex[i]
            if m in SHINE:
                ramp = np.array([hx(q) for q in RAMPS[race][m].split()], float)
                rank = np.unique(t.mean(2), return_inverse=True)[1].reshape(16, 16)
                time, beat = BREATH[race]
                t = np.concatenate([ramp[np.clip(np.round(rank - 0.4 + 1.1 * beat(f / 16)), 0, len(ramp) - 1).astype(int)] for f in range(16)])
                here = os.path.join(res, 'textures', 'block', 'lair', race)
                os.makedirs(here, exist_ok=True)
                with open(os.path.join(here, m + '.png.mcmeta'), 'w', encoding='utf8', newline='\n') as f:
                    json.dump({'animation': {'frametime': time, 'interpolate': True}}, f)
            save(t, 'block', 'lair', race, m + '.png')
        for n, f in {1: CORES[race], **BUILD[race]}.items():
            export(f(), os.path.join(res, 'lair', f'{race}_{n}.bin'))
        for name, f in PIECES[race].items():
            v = f()
            export(v, os.path.join(res, 'lair', f'{race}_{name}.bin'))
            save(icon(v, tex), 'gui', 'forge', f'{race}_{name}.png')
        save(plate(False, *PLATES[race]), 'gui', 'forge', f'plate_{race}.png')
        save(plate(True, *PLATES[race]), 'gui', 'forge', f'plate_{race}_ready.png')


if __name__ == '__main__':
    from PIL import Image
    if sys.argv[1] == '--export':
        write()
        sys.exit()
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    races = sys.argv[2:] or list(SETS)
    im = Image.new('RGB', (1750, 370 * len(races)))
    for r, race in enumerate(races):
        use(race)
        tex = textures(race)
        for i, f in enumerate((CORES[race], *PIECES[race].values())):
            im.paste(preview(f(), tex, 28, 20, 350, 370), (350 * i, 370 * r))
    im.save(os.path.join(out, 'pecas-altares.png'))
