"""The place where the hearts are made: a cathedral inside a mountain. Eight furnaces, two rows of pillars, the first peoples in stone, a hammer that hangs from the dark
over an anvil, and behind it a door nobody has opened from this side. It stands in no land: nothing outside its walls, and nobody can break it.
Coordinates: x, z from the middle, the floor is layer 1, one walks in layer 2; the way in (the crack) is at z = DOOR."""
import math

import numpy as np

import lugar_detalhe
from lugar_fundo import BACK, WAY

HALF, DOOR, HIGH, AISLE, WALL, Z0, Z1 = 54, 44, 46, 25, 41, -46, 49                 # aisles go from the pillars (x 22) to the outer wall
PILLARS = (-29, -17, -5, 7, 19, 31)
FURNACES = (-23, -11, 1, 13)                                                       # four on each side
STATUES = (('dragao', -1, 25), ('elfo', 1, 25), ('ent', -1, 37), ('demonio', 1, 37))
BLACK = [('polished_blackstone_bricks', 5), ('cracked_polished_blackstone_bricks', 2), ('blackstone', 1.5), ('deepslate_bricks', 1)]
DARK = [('deepslate_tiles', 4), ('cracked_deepslate_tiles', 2), ('polished_blackstone_bricks', 1)]
FLOOR = [('polished_blackstone', 3), ('polished_blackstone_bricks', 4), ('cracked_polished_blackstone_bricks', 2), ('deepslate_tiles', 2)]


def vault(x):
    """How high the roof is over the nave and over the aisles: a pointed arch between two lower ones."""
    a = abs(x)
    if a <= 22: return int(round(31 + 14 * math.sqrt(max(0, 1 - (a / 23) ** 1.7))))
    return int(round(19 + 6 * math.sqrt(max(0, 1 - (abs(a - 32) / 10) ** 2))))


def shell(F):
    """Floor, walls and roof; the channels where the metal ran are under glass, so that it is seen and nobody steps in it."""
    S, r = F.S, F.rng
    for x in range(-WALL - 1, WALL + 1):
        for z in range(Z0 - 1, Z1 + 1):
            X = x + .5; d = math.hypot(X, z + .5)
            if x in (-WALL - 1, WALL) or z in (Z0 - 1, Z1):
                for y in range(0, vault(min(abs(x), WALL - 1) * (1 if x > 0 else -1)) + 2): F.put(x, y, z, F.pick(BLACK, x, y, z))
                continue
            F.put(x, 0, z, 'blackstone'); ring = 9 <= d < 10 or 15 <= d < 16; run = 13 <= abs(X) < 14.6 and -36 < z < 40 or any(abs(z - f) < 1 and 14 < abs(X) < 40 for f in FURNACES) or z in (-36, -35) and abs(X) < 14.6 and abs(X) > 3
            if run: F.put(x, 0, z, 'lava', level=0); F.put(x, 1, z, 'orange_stained_glass')
            elif ring: F.put(x, 1, z, 'gilded_blackstone' if int(d * 2 + math.atan2(X, z) * 9) % 5 == 0 else 'chiseled_polished_blackstone' if (x + z) % 2 else 'polished_deepslate')
            elif abs(X) < 1.6 and z > 10: F.put(x, 1, z, 'red_nether_bricks' if (x + z) % 3 else 'nether_bricks')
            else: F.put(x, 1, z, F.pick(FLOOR, x, 0, z))
            top = vault(X)
            for k in (0, 1): F.put(x, top + k, z, F.pick(DARK if k else BLACK, x, top, z))
            side = vault(X + (1 if x >= 0 else -1))                                # no gap where the roof steps down
            for y in range(min(top, side), max(top, side)): F.put(x, y + 1, z, F.pick(BLACK, x, y, z))
    for z in range(Z0, Z1):                                                       # the wall over the arches, between the nave and the aisles
        for s in (-1, 1):
            x = 22 * s if s > 0 else -23
            q = min(abs(z + .5 - (p + 6)) for p in (-41, *PILLARS, 43)); arch = 17 + 6 * math.sqrt(max(0, 1 - (q / 5.2) ** 2)) if q < 5.2 else 0
            for y in range(2, 33):
                if y < arch: continue
                if y < 20 and abs(z) > 38 and False: continue
                if 26 <= y <= 29 and q < 1.6: F.put(x, y, z, 'red_stained_glass' if y != 29 or q < 1 else 'chiseled_polished_blackstone'); continue      # slits up high, and fire behind them
                F.put(x, y, z, 'gilded_blackstone' if y == 24 and z % 3 == 0 else 'polished_blackstone_bricks' if y in (24, 32) else F.pick(BLACK, x, y, z))
            if q < 1.6:
                for y in (26, 27, 28): F.put(x + s, y, z, 'shroomlight')
                for y in (25, 29): F.put(x + s, y, z, 'blackstone')


def pillars(F):
    for s in (-1, 1):
        for cz in PILLARS:
            cx = 22.5 * s
            for x in range(int(cx) - 6, int(cx) + 7):
                for z in range(cz - 6, cz + 7):
                    a, b = abs(x + .5 - cx), abs(z + .5 - cz); m, o = max(a, b), a + b
                    for y in range(2, 33):
                        w = 3.0 + 1.0 * (y < 4) + .5 * (y == 4) + .6 * (y in (13, 14)) + max(0, (y - 24) * .28)
                        if m < w and o < w * 1.5: F.put(x, y, z, 'chiseled_polished_blackstone' if y == 13 and m > w - 1 else 'gilded_blackstone' if y == 14 and (x + z) % 3 == 0 else F.pick(BLACK, x, y, z) if y > 4 else 'polished_deepslate')
            for k, (dx, dz) in enumerate(WAY.values()):                           # a light on each face, low, and a torn cloth on the one that looks to the nave
                x, z = cx + dx * 4.4, cz + .5 + dz * 4.4
                if k > 1: continue
                F.put(x, 9, z, 'polished_blackstone_brick_wall', up=True, waterlogged=False); F.put(x, 10, z, 'soul_lantern' if s * cz % 2 else 'lantern', hanging=False, waterlogged=False)
            x = math.floor(cx - 3.6 * s)
            for y in range(12, 24):
                for dz in (-1, 0, 1):
                    if y < 15 and (y * 3 + dz * 5 + cz) % 4 == 0 or y == 12 and dz: continue
                    if F.S.free(x, y, cz + dz): F.put(x, y, cz + dz, 'black_wool' if y in (22, 23) else 'nether_wart_block')
    for cz in PILLARS:                                                            # ribs of the vault
        for x in range(-22, 22):
            t = vault(x + .5)
            for k in (1, 2):
                if t - k > 24 and F.S.free(x, t - k, cz): F.put(x, t - k, cz, 'polished_deepslate' if k == 1 or x % 4 else 'chiseled_deepslate')


def furnaces(F):
    """Each is a mouth as high as a house, with bars for teeth. What burns there is never low."""
    for s in (-1, 1):
        for f in FURNACES:
            for z in range(f - 7, f + 8):
                for y in range(2, 19):
                    q = abs(z + .5 - f - .0); inside = q < 4.3 and y < 8 + 4.3 * math.sqrt(max(0, 1 - (q / 4.3) ** 2)); rim = not inside and q < 6 and y < 9.5 + 6 * math.sqrt(max(0, 1 - (q / 6.05) ** 2))
                    wall = WALL - 1 if s > 0 else -WALL
                    if inside:
                        for d in range(0, 6):
                            x = wall + d * s
                            F.put(x, y, z, 'air')
                            if d == 1: F.put(x, y, z, 'iron_bars', waterlogged=False) if z % 2 == 0 or y in (6, 11) else None
                            if d >= 2 and y < 4: F.put(x, y, z, 'lava', level=0)
                            if d == 5: F.put(x, y, z, 'shroomlight' if (y * 3 + z * 5) % 7 < 3 and y < 9 else 'magma_block' if y < 11 else 'blackstone')
                            if d == 0 and y == 2: F.put(x, y, z, 'polished_blackstone_brick_slab', type='bottom', waterlogged=False)
                            if d == 1 and y < 4: F.put(x, y, z, 'polished_blackstone_bricks')
                    elif rim:
                        F.put(wall, y, z, 'gilded_blackstone' if (y + z) % 4 == 0 else 'chiseled_polished_blackstone' if (y + z) % 2 else 'polished_blackstone')
                        if y in (2, 3) or q > 5: F.put(wall - s, y, z, 'polished_blackstone_brick_stairs', facing='east' if s > 0 else 'west', half='bottom' if y < 9 else 'top', shape='straight', waterlogged=False) if y in (2, 3, 9) else None
                    for d in range(1, 7):                                         # the body of it, outside
                        x = wall + d * s
                        if F.S.free(x, y, z) and F.S.key(x, y, z) not in F.S.b and q < 6: F.put(x, y, z, 'blackstone')
            for z in range(f - 5, f + 6):
                for d in range(1, 7): F.put((WALL - 1 if s > 0 else -WALL) + d * s, 1, z, 'blackstone'); F.put((WALL - 1 if s > 0 else -WALL) + d * s, 19, z, 'blackstone')
            x = (WALL - 2) if s > 0 else -WALL + 1                                # the heart it was lit with, over its mouth
            for dz in (-1, 0, 1):
                for dy in (0, 1, 2):
                    if not (dy == 0 and dz): F.put(x, 15 + dy, f + dz, 'nether_wart_block' if (dz, dy) != (0, 1) else 'shroomlight')


def link(F, a, b, size=2.3, block='polished_basalt'):
    """A chain whose links are taller than a man."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); w = (b - a) / L; u = np.cross(w, (0, 0, 1) if abs(w[2]) < .8 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(w, u); step = size * 1.55; n = max(1, int(L / step))
    for i in range(n + 1):
        c = a + w * min(L, i * step); e = u if i % 2 else v
        for t in np.linspace(0, 2 * math.pi, 26):
            p = c + w * math.sin(t) * size + e * math.cos(t) * size * .55
            if F.S.free(*p): F.put(*p, block, axis='y') if block.endswith('basalt') else F.put(*p, block)


def gear(F, cx, cy, z, R, block, deep=2):
    for x in range(-R - 2, R + 3):
        for y in range(-R - 2, R + 3):
            d = math.hypot(x, y); a = math.atan2(x, y); tooth = math.sin(a * max(8, R * 2)) > .1
            if d < R - 1.6 and d > R * .36 and not abs(math.sin(a * 2.5)) < .32 or d > R + 1.3 or d > R and not tooth or d < 1.1: continue
            for k in range(deep): F.put(cx + x, cy + y, z + k, block if (x + y) % 5 else 'waxed_weathered_cut_copper')


def smithy(F):
    """The far end: steps, the anvil, the hammer on its chains, the wheels that raised it, and the door."""
    for z in range(Z0, -30):
        for x in range(-20, 20):
            k = min((-30 - z + 1) // 2, 3); g = min(k, (20 - abs(x + .5)) // 1.5)
            for y in range(1, int(2 + g)): F.put(x, y, z, F.pick(BLACK, x, y, z) if y < 1 + g else 'polished_blackstone' if (x + z) % 4 else 'chiseled_polished_blackstone')
            if z == -30 - 2 * k + 1 and abs(x + .5) < 20 - 2 * k and k < 4 and g == k: F.put(x, int(1 + g), z, 'polished_blackstone_brick_stairs', facing='north', half='bottom', shape='straight', waterlogged=False)
    gz = -38
    for x in range(-8, 9):                                                        # the anvil, as big as a house
        for z in range(-4, 5):
            for y in range(5, 15):
                h = y - 5; a, b = abs(x), abs(z)
                w, t = ((5.4, 3.4), (5.0, 3.1), (3.4, 2.2), (2.8, 1.8), (2.8, 1.8), (3.6, 2.3), (5.6, 3.1), (7.0, 3.5), (7.0, 3.5), (7.0, 3.5))[h]
                if h >= 6 and x > 5: t = 3.5 - (x - 5) * 1.05                       # its horn
                if a <= w and b <= t: F.put(x, y, gz + z, 'netherite_' if False else 'shroomlight' if h == 3 and (x + z) % 2 == 0 else 'polished_andesite' if h == 9 else 'polished_deepslate' if h > 7 and (x + z) % 3 else 'deepslate_tiles' if h > 6 else F.pick(DARK, x, y, z))
    for x in range(-2, 3):                                                        # what is on it: it has not stopped
        for z in range(-2, 2):
            for y in range(0, 4):
                q = math.hypot(abs(abs(x) - .9) * 1.05, (y - 1.5) * .95, z * 1.1 + .5)
                if q < 1.75 and not (y == 3 and x == 0): F.put(x, 15 + y, gz + z, 'shroomlight' if (x + y + z) % 3 == 0 else 'nether_wart_block' if (x * 3 + y) % 4 else 'redstone_block')
    for x in range(-5, 6):                                                        # the hammer
        for z in range(-4, 5):
            for y in range(25, 34):
                a, b = abs(x), abs(z); w, t = (5, 3.6) if y in (25, 26, 32, 33) else (4.2, 3.0)
                if a <= w and b <= t: F.put(x, y, gz + z, 'polished_deepslate' if y in (25, 26) else 'shroomlight' if y == 29 and a < 2 else 'waxed_cut_copper' if y in (29,) and (a > 3 or b > 2) else 'chiseled_deepslate' if y == 32 and (x + z) % 2 else F.pick(DARK, x, y, z))
    for x in (-3, 3): link(F, (x + .5, 34, gz + .5), (x + .5, 43, gz + .5), 2.1)
    for s in (-1, 1):
        link(F, (5.5 * s, 31, gz + .5), (19 * s, 36, gz - 3), 2.0); gear(F, 13 * s, 30, Z0 + 1, 6, 'waxed_cut_copper'); gear(F, 18 * s, 21, Z0 + 1, 4, 'waxed_exposed_cut_copper'); gear(F, 5 * s, 38, Z0 + 1, 3, 'waxed_exposed_cut_copper')
    for x in range(-9, 9):                                                        # the door: twice as high as anything that should need one
        for y in range(5, 28):
            X = x + .5; top = 19 + 8 * math.sqrt(max(0, 1 - (X / 7.6) ** 2)) if abs(X) < 7.6 else 0
            if y < top:
                seam = abs(X) < 1; band = y in (8, 9, 14, 15, 20, 21)
                F.put(x, y, Z0, 'shroomlight' if seam and y % 5 == 2 else 'waxed_cut_copper' if band else 'chiseled_deepslate' if abs(X) > 2 and abs(X) < 6 and y in (11, 12, 17, 18) and (x + y) % 2 else 'polished_basalt', **({'axis': 'y'} if not (seam and y % 5 == 2 or band or abs(X) > 2 and abs(X) < 6 and y in (11, 12, 17, 18) and (x + y) % 2) else {}))
            elif abs(X) < 9 and y < (21 + 8 * math.sqrt(max(0, 1 - (X / 9.1) ** 2))): F.put(x, y, Z0, 'gilded_blackstone' if (x + y) % 3 == 0 else 'chiseled_polished_blackstone')
    for s in (-1, 1):                                                             # two falls of metal behind bars, that feed the channels
        for y in range(6, 30): F.put(20.5 * s, y, Z0, 'lava', level=0) if y == 29 else F.put(20.5 * s, y, Z0, 'lava', level=8); F.put(20.5 * s, y, Z0 + 1, 'iron_bars', waterlogged=False); [F.put(20.5 * s + d, y, Z0, 'blackstone') for d in (-1, 1)]
        F.put(20.5 * s, 5, Z0, 'magma_block'); F.put(20.5 * s, 30, Z0, 'blackstone'); F.put(20.5 * s, 30, Z0 + 1, 'blackstone')


def fires(F):
    """Bowls of fire as tall as a man: down both sides of the nave, before the steps, and round the anvil."""
    for x, y, z, big in [(17 * s, 2, z, 0) for s in (-1, 1) for z in (-23, -11, 1, 13, 25, 37)] + [(10 * s, 2, -28, 1) for s in (-1, 1)] + [(12 * s, 5, -40, 1) for s in (-1, 1)] + [(7 * s, 2, 41, 1) for s in (-1, 1)]:
        F.put(x, y, z, 'chiseled_polished_blackstone'); F.put(x, y + 1, z, 'polished_blackstone_wall', up=True, waterlogged=False)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                f = {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}.get((dx, dz))
                if f: F.put(x + dx, y + 2, z + dz, 'polished_blackstone_brick_stairs', facing=f, half='top', shape='straight', waterlogged=False)
                elif dx or dz: F.put(x + dx, y + 2, z + dz, 'polished_blackstone_brick_slab', type='top', waterlogged=False) if big else None
        F.put(x, y + 2, z, 'shroomlight'); F.put(x, y + 3, z, 'campfire', facing='north', lit=True, signal_fire=False, waterlogged=False)
    for x in range(-13, 14):                                                      # metal that ran off the anvil and lies round it, under glass
        for z in range(Z0 + 1, -30):
            if 1 < max(abs(x) - 8, abs(z + 38) - 4) <= 2 and F.S.solid(x, 4, z): F.put(x, 4, z, 'orange_stained_glass'); F.put(x, 3, z, 'lava', level=0)


def figure(F, who, cx, cz, turn):
    """One of the first peoples, in stone, twice the height of a house door; leaning on what each carried."""
    g = 2; B = [('stone_bricks', 3), ('andesite', 2), ('cracked_stone_bricks', 1), ('tuff', 1)]
    def p(u, y, w, n=None, **st):                                                 # u to his left, w to the front; turned to look across the nave
        x, z = (cx + w * turn, cz + u) if turn else (cx + u, cz + w)
        F.put(x, g + y, z, n or F.pick(B, x, y, z), **st)
    def block(a, b, n=None):
        for u in range(a[0], b[0] + 1):
            for y in range(a[1], b[1] + 1):
                for w in range(a[2], b[2] + 1): p(u, y, w, n)
    block((-4, 0, -4), (4, 1, 4), 'polished_deepslate'); block((-3, 2, -3), (3, 2, 3), 'chiseled_deepslate')
    block((-2, 3, -1), (-1, 7, 0)); block((1, 3, -1), (2, 7, 0)); block((-2, 8, -1), (2, 13, 1)); block((-4, 8, -1), (-3, 13, 0)); block((3, 8, -1), (4, 13, 0)); block((-1, 14, -1), (1, 16, 1)); block((-2, 7, -1), (2, 8, 1))
    for u in (-1, 1): p(u, 15, 1, 'shroomlight' if who in ('demonio', 'dragao') else 'sea_lantern')
    p(0, 14, 2); p(0, 16, 1)
    for u in (-1, 0, 1):                                                          # both hands on what stands before him
        p(u * 2, 9, 2); p(u * 3, 9, 1)
    if who == 'dragao':
        for s in (-1, 1):
            for k in range(8):
                for j in range(0, 9 - k // 2): p(s * (3 + k), 16 - k // 2 - j + (k > 2) * 1, -2 - k // 3, 'tuff' if j and (j + k) % 4 else 'polished_deepslate') if 16 - k // 2 - j > 4 else None
            p(s * 2, 17, 0); p(s * 2, 18, -1); p(s * 3, 19, -2)
        for k in range(7): p(0, 6 - k // 2 if k < 6 else 3, -2 - k // 2)
        block((-1, 3, 3), (1, 3, 3), 'polished_deepslate'); [p(0, y, 3, 'polished_deepslate') for y in range(3, 11)]
    elif who == 'elfo':
        for s in (-1, 1): p(s * 2, 15, 0); p(s * 3, 16, -1)
        for y in range(-1, 15): w = 3 + int(round(1.8 * math.sin((y + 1) / 15 * math.pi))); p(0, 3 + y, w, 'stripped_dark_oak_log', axis='y') if 3 + y > 2 else None
        for y in range(3, 14): p(0, y, 3, 'chain', axis='y', waterlogged=False) if F.S.free(*((cx + 3 * turn, g + y, cz) if turn else (cx, g + y, cz + 3))) else None
        block((-3, 4, -2), (3, 13, -2), 'mossy_stone_bricks'); block((-1, 17, -1), (1, 17, 0))
    elif who == 'ent':
        for s in (-1, 1):
            for k in range(6): p(s * (1 + k // 2 + (k > 3)), 17 + k, -(k % 2), 'dark_oak_wood', axis='y'); p(s * (3 + k // 2), 18 + k // 2, -1 + k % 3, 'dark_oak_wood', axis='y')
            for k in range(4): p(s * (4 + k // 2), 14 + k, 0, 'dark_oak_wood', axis='y')
        block((-2, 13, 2), (2, 13, 2), 'mossy_cobblestone'); block((-1, 10, 2), (1, 12, 2), 'mossy_cobblestone'); block((0, 3, 3), (0, 12, 3), 'dark_oak_wood')
        for u in (-3, 3): block((u, 3, 0), (u, 4, 0), 'dark_oak_wood')
    else:
        for s in (-1, 1): p(s * 2, 17, 0, 'blackstone'); p(s * 3, 18, 0, 'blackstone'); p(s * 3, 19, 0, 'blackstone'); p(s * 2, 20, 1, 'blackstone'); block((s * 4 if s > 0 else -5, 13, -1), (5 if s > 0 else -4, 14, 0), 'blackstone')
        for k in range(3, 15): p(0, k, 3, 'polished_basalt', axis='y')
        for u in (-2, -1, 1, 2): p(u, 11, 3, 'polished_blackstone')
        block((-1, 12, 3), (1, 13, 3), 'polished_blackstone')
    return p


def porch(F):
    """Where one comes in: an arch round the crack, a round window over it, those who watch the way."""
    for x in range(-8, 9):
        for y in range(2, 16):
            q = math.hypot(x, max(0, y - 8))
            if 5.2 < q < 8 and y < 17:
                for z in (Z1 - 1, Z1 - 2): F.put(x, y, z, 'gilded_blackstone' if (x + y) % 5 == 0 and z == Z1 - 2 else F.pick(BLACK, x, y, z))
    for x in range(-9, 10):
        for y in range(-9, 10):
            d = math.hypot(x, y)
            if d < 8.2: F.put(x, 27 + y, Z1, 'polished_blackstone' if d > 7.2 or abs(d - 3.6) < .5 or abs(math.sin(math.atan2(x, y) * 4)) < .22 and d > 1 else ('red_stained_glass', 'orange_stained_glass', 'red_stained_glass')[int(d) % 3]); F.put(x, 27 + y, Z1 + 1, 'shroomlight' if d < 7.2 else 'blackstone')
    for who, s, z in STATUES: figure(F, who, 34 * s, z, -s)
    for s in (-1, 1):
        for z in (19, 31, 43):
            F.put(39 * s, 2, z, 'polished_blackstone_wall', up=True, waterlogged=False); F.put(39 * s, 3, z, 'soul_lantern', hanging=False, waterlogged=False)


def under(F):
    """Below: where the moulds were kept, where those who would not burn were kept, and the company that came first."""
    r = F.rng; Y = -14; S = F.S; st = ('polished_blackstone_brick_stairs', 'polished_blackstone_stairs', 'blackstone_stairs')
    F.steps(-36, 1, -40, 'south', 16, 3, 'escada', st); F.steps(34, 1, -40, 'south', 16, 3, 'escada', st)
    F.box(-40, Y, -24, -30, Y + 5, -14, 'ante'); F.hall(-35, -13, -35, -8, Y, 5, 1, 'passo'); F.box(-42, Y, -7, -20, Y + 7, 14, 'moldes')
    F.box(30, Y, -24, 40, Y + 5, -14, 'ante'); F.hall(35, -13, 35, -8, Y, 5, 1, 'passo'); F.box(20, Y, -7, 42, Y + 5, 14, 'celas')
    F.hall(-19, 4, 19, 4, Y, 6, 2, 'canal'); F.box(-19, Y - 1, 4, 19, Y - 1, 4, 'rego'); F.hall(0, 7, 0, 14, Y, 5, 1, 'passo'); F.round(0, 23, 8, Y, 7, 'primeiros', 4)
    F.hall(-12, 23, -9, 23, Y, 3, 0, 'fresta'); F.box(-22, Y, 18, -13, Y + 4, 28, 'selada')
    F.seal({'escada': (BLACK, BLACK, BLACK), 'ante': (BLACK, FLOOR, BLACK), 'passo': (BLACK, FLOOR, BLACK), 'canal': (BLACK, FLOOR, DARK), 'rego': (BLACK, [('blackstone', 1)], BLACK), 'moldes': (DARK, [('packed_mud', 3), ('coarse_dirt', 1), ('blackstone', 2)], BLACK), 'celas': (BLACK, [('blackstone', 2), ('soul_soil', 1), ('polished_blackstone_bricks', 2)], DARK),
            'primeiros': ([('stone_bricks', 3), ('cracked_stone_bricks', 2), ('tuff_bricks', 2)], [('polished_andesite', 2), ('stone_bricks', 2)], [('tuff_bricks', 2), ('stone_bricks', 1)]), 'fresta': (DARK, DARK, DARK), 'selada': ([('gilded_blackstone', 1), ('polished_blackstone_bricks', 6)], FLOOR, BLACK)})
    F.vault(('ante', 'passo', 'celas', 'selada', 'moldes'), 'polished_blackstone_brick_stairs')
    for (x, y, z), v in list(F.air.items()):
        if v == 'rego': F.put(x, y, z, 'lava', level=0)
    for x in range(-19, 20): F.put(x, Y - 1, 4, 'orange_stained_glass'); F.put(x, Y - 2, 4, 'lava', level=0); [F.put(x, Y - 2, 4 + d, 'blackstone') for d in (-1, 1)]; F.put(x, Y - 3, 4, 'blackstone')
    for x in (-20, 20): F.put(x, Y - 2, 4, 'blackstone'); F.put(x, Y - 1, 4, 'blackstone')
    # the heads of the two stairs, in the aisles
    for x0 in (-36, 34):
        for x in (x0 - 1, x0 + 3):
            for z in range(-40, -31): F.put(x, 2, z, 'polished_blackstone_brick_wall', up=True, waterlogged=False)
        for x in range(x0 - 1, x0 + 4): F.put(x, 2, -31, 'polished_blackstone_brick_wall', up=True, waterlogged=False)
        for x in (x0 - 1, x0 + 3): F.put(x, 2, -40, 'polished_blackstone'); F.put(x, 3, -40, 'soul_lantern', hanging=False, waterlogged=False)
    for s in (-1, 1):
        for x, z in ((32, -22), (38, -22), (32, -16), (38, -16)): F.pillar(x * s, z, Y, [('polished_blackstone_bricks', 3), ('chiseled_polished_blackstone', 1)], 'polished_blackstone_brick_stairs')
        F.hang(35 * s, -19, Y, 1, 'soul_lantern'); F.chest(40 * s, Y, -19, 'west' if s > 0 else 'east', 'comum', 'barrel')
    # the moulds: men of sand in rows, each with the hollow where the metal went in
    for x in range(-40, -21, 4):
        for z in (-4, 0, 9, 12):
            if abs(z - 4) < 3 and x > -24: continue
            F.put(x, Y, z, 'packed_mud'); F.put(x, Y + 1, z, 'mud_bricks'); F.put(x, Y + 2, z, 'packed_mud') if (x + z) % 3 else F.skull(x, Y + 2, z, kind='wither_skeleton_skull')
            for d in (-1, 1): F.put(x + d, Y + 1, z, 'mud_brick_wall', up=True, waterlogged=False) if (x + z + d) % 4 else None
    for x in range(-40, -22, 6): F.hang(x, 4, Y, 3, 'soul_lantern' if x % 4 else 'lantern')
    for z in (-7, 14):
        for x in range(-41, -20, 5): F.put(x, Y, z, 'blast_furnace', facing='south' if z < 0 else 'north', lit=False); F.put(x, Y + 1, z, 'polished_blackstone_bricks'); F.put(x, Y + 2, z, 'polished_blackstone_wall', up=True, waterlogged=False)
    F.cage(-32, Y, 5, 1, 'polished_blackstone', wait=(600, 1200), most=3); F.chest(-42, Y, 4, 'east', 'comum'); F.chest(-21, Y, -6, 'west', 'comum', 'barrel')
    # the cells: four on each side, one door open
    for i, x in enumerate(range(21, 42, 5)):
        for z0, z1, zb in ((-7, -4, -3), (11, 14, 10)):
            for z in range(z0, z1 + 1):
                for y in range(Y, Y + 6): F.put(x + 4, y, z, F.pick(BLACK, x, y, z)) if x + 4 < 43 else None
            for xx in range(x - (i == 0), x + 4):
                for y in range(Y, Y + 6):
                    if xx == x + 1 and y < Y + 2 and i != 2: F.put(xx, y, zb, 'air'); continue
                    F.put(xx, y, zb, 'iron_bars' if y < Y + 4 else 'polished_blackstone_bricks', **({'waterlogged': False} if y < Y + 4 else {}))
            if i % 2: F.put(x + 2, Y, z0 if z0 < 0 else z1, 'hay_block', axis='x')
            F.skull(x, Y, z0 if z0 < 0 else z1, kind='skeleton_skull'); F.put(x + 1, Y + 3, z0 if z0 < 0 else z1, 'chain', axis='y', waterlogged=False)
    for x in (24, 31, 38): F.hang(x, 4, Y, 1, 'soul_lantern')
    F.cage(33, Y, 4, 0, 'chiseled_polished_blackstone', wait=(600, 1200), most=3); F.chest(41, Y, 13, 'north', 'comum', 'barrel') if F.open(41, Y, 13) else None; F.chest(23, Y, -6, 'south', 'reserva')
    # the first company, each under his own stone; the sixth was never filled: he is upstairs
    for k in range(6):
        a = math.radians(60 * k + 30); x, z = int(round(5 * math.sin(a))), 23 + int(round(5 * math.cos(a)))
        F.tomb(x, Y, z, 'x' if abs(math.cos(a)) > .6 else 'z', 'polished_andesite', 'polished_andesite_slab', k != 2, 'chiseled_stone_bricks')
        q = (x + (1 if x < 0 else -1 if x > 0 else 0), z + (1 if z < 23 else -1)); F.candle(q[0], Y, q[1], 3, k != 2, 'red_')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): F.put(dx, Y - 1, 23 + dz, 'gilded_blackstone' if dx or dz else 'shroomlight')
    for k in range(4): F.hang((-4, 4, 0, 0)[k], 23 + (0, 0, 4, -4)[k], Y, 3, 'lantern')
    F.chest(0, Y, 30, 'north', 'reserva'); F.cage(7, Y, 23, 0, 'chiseled_stone_bricks', wait=(600, 1200), most=3)
    for z in (21, 25): F.put(-8, Y, z, 'stone_bricks')
    F.put(-9, Y, 23, 'cobweb'); F.put(-9, Y + 1, 23, 'cobweb')
    F.chest(-21, Y, 23, 'east', 'tesouro'); F.put(-22, Y, 23, 'gilded_blackstone'); F.put(-22, Y + 1, 23, 'nether_wart_block')
    for x in (-21, -15):
        for z in (19, 27): F.pillar(x, z, Y, [('polished_blackstone', 1), ('gilded_blackstone', .5)], 'polished_blackstone_brick_stairs')
    for z in (21, 25): F.put(-21, Y, z, 'polished_blackstone_wall', up=True, waterlogged=False); F.put(-21, Y + 1, z, 'lantern', hanging=False, waterlogged=False)
    F.edge(('ante', 'passo', 'celas', 'moldes'), .10, [('polished_blackstone_brick_slab', dict(type='bottom', waterlogged=False), 3), ('blackstone_stairs', {}, 2), ('skeleton_skull', {}, 1), ('cobweb', {}, 1)]); F.drips(('celas', 'ante', 'moldes', 'primeiros'), .03, 'chain', 3, axis='y', waterlogged=False); F.webs(('escada', 'ante', 'fresta'), .05)


def nave(F, S, seat):
    shell(F); pillars(F); furnaces(F); smithy(F); porch(F); fires(F)
    for (x, z, b, t) in ((-12, -26, 20, 44), (11, -24, 24, 44), (-17, 27, 22, 40), (16, 34, 19, 40), (-31, -30, 11, 22), (32, 41, 12, 22), (-6, 24, 30, 45), (8, -20, 31, 44)): link(F, (x + .5, b, z + .5), (x + .5, t, z + .5), 1.9)
    for z in (16, 34):                                                            # wheels of light over the nave
        for k in range(48):
            a = k * math.pi / 24; x, q = 5.2 * math.sin(a), z + 5.2 * math.cos(a); F.put(x, 27, q, 'polished_blackstone_bricks') if F.S.free(x, 27, q) else None
            if k % 6 == 0: F.put(x, 28, q, 'lantern', hanging=False, waterlogged=False)
        for s, t in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(28, 46): F.put(5 * s, y, z + 5 * t, 'chain', axis='y', waterlogged=False) if F.S.free(5 * s, y, z + 5 * t) and y > 28 - 1 and F.get(5 * s, y, z + 5 * t) != 'lantern' else None
    under(F)
    for (x, y, z) in [(kx - S.h, ky, kz - S.h) for kx, ky, kz in list(S.b)]:     # where she fights there is nothing but floor
        if 2 <= y < 24 and max(abs(x + .5), abs(z + .5)) < 12.5: F.put(x, y, z, 'air')
    for k in range(4): F.put(0, 2 + k, DOOR, 'comamigos_balance:fenda')
