"""What the half-block sculpture cannot say, said with the blocks of the game: dead trees, the camp of the company that never came back, lanterns,
sunken houses, pews, graves. Called by lugar.py. Coordinates: x, z from the middle of the place, y from its lowest layer."""
import math

import numpy as np

DIRS = {(0, 0, -1): 'north', (0, 0, 1): 'south', (-1, 0, 0): 'west', (1, 0, 0): 'east'}
BACK = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
SOFT = {'air', 'water', 'short_grass', 'dead_bush', 'fern', 'seagrass', 'lily_pad', 'candle', 'cobweb', 'moss_carpet', 'campfire'}


class Site:
    def __init__(self, blocks, half, water, seed):
        self.b, self.h, self.water, self.rng = blocks, half, water, np.random.default_rng(seed)

    def key(self, x, y, z): return int(math.floor(x)) + self.h, int(math.floor(y)), int(math.floor(z)) + self.h
    def get(self, x, y, z): return self.b.get(self.key(x, y, z), ('air', {}))[0]
    def free(self, x, y, z): return self.get(x, y, z) in SOFT
    def solid(self, x, y, z): n = self.get(x, y, z); return n not in SOFT and not n.endswith(('_slab', '_stairs', '_wall', '_fence', 'vines', 'vines_plant', 'lantern', 'banner', 'chain', 'bars', 'pane', 'rod', 'chest'))

    def put(self, x, y, z, name, over=False, **st):
        if not over and not self.free(x, y, z): return False
        if 'waterlogged' in st: st['waterlogged'] = 'true' if y < self.water else 'false'
        self.b[self.key(x, y, z)] = (name, {k: str(v).lower() for k, v in st.items()}); return True

    def top(self, x, z, most=14):
        """The layer above the ground here."""
        for y in range(most, -1, -1):
            if not self.free(x, y, z): return y + 1
        return 0

    def path(self, a, b):
        """Cells from a to b, each touching the next by a face."""
        a, b = np.array(a, float), np.array(b, float); n = int(np.abs(b - a).sum() * 3) + 2; last, out = None, []
        for i in range(n):
            c = tuple(int(v) for v in np.floor(a + (b - a) * i / (n - 1)))
            if c == last: continue
            if last is not None:
                d = [c[k] - last[k] for k in range(3)]; p = list(last)
                for k in (1, 0, 2):
                    if sum(map(abs, d)) > 1 and d[k]: p[k] += d[k]; d[k] = 0; out.append(tuple(p))
            out.append(c); last = c
        return out

    def line(self, a, b):
        """Cells from a to b, each touching the next by a face, an edge or a corner: a slender bough."""
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(math.ceil(np.abs(b - a).max()))); out = []
        for i in range(n + 1):
            c = tuple(int(v) for v in np.floor(a + (b - a) * i / n))
            if not out or c != out[-1]: out.append(c)
        return out

    def tree(self, x, z, h, beard=False, roots=4):
        """A dead tree: a tall slender trunk that bends, boughs one block thick that reach out and then climb, twigs at the tips."""
        r = self.rng; h = int(h * 1.5); y0 = self.top(x, z) - 1; a0 = r.uniform(0, 6.28); bend = r.uniform(1.6, 3.2); p = np.array((x + 0.5, y0, z + 0.5))
        at = lambda t: p + (math.cos(a0) * bend * math.sin(t * 3.4) * t, t * h, math.sin(a0) * bend * math.sin(t * 3.4) * t)
        for y in range(h):
            q = at(y / h)
            for c in self.path(q, at((y + 1) / h)): self.put(*c, 'dark_oak_wood', axis='y')
            if h > 15 and y < h * 0.24: self.put(q[0] + 1, q[1], q[2], 'dark_oak_wood', axis='y'); self.put(q[0], q[1], q[2] + 1, 'dark_oak_wood', axis='y')
        for i in range(roots):                                                    # roots that hold the ground
            a = a0 + i * 6.28 / roots + r.uniform(-0.3, 0.3); L = r.uniform(1.6, 2.8)
            for c in self.path((p[0] + math.cos(a) * 0.9, y0 + 2, p[2] + math.sin(a) * 0.9), (p[0] + math.cos(a) * L, y0 + 0.6, p[2] + math.sin(a) * L)):
                if beard: self.put(*c, 'mangrove_roots', waterlogged=True)
                else: self.put(*c, 'dark_oak_wood', axis='y')
        n, hung = 3 + h // 4, []
        for i in range(n):
            t = 0.42 + 0.55 * i / (n - 1); q = at(t); a = a0 + 0.7 + i * 2.4; L = (1.12 - t) * h * 0.52 + 1.2
            m = q + (math.cos(a) * L * 0.60, L * 0.22, math.sin(a) * L * 0.60); e = m + (math.cos(a + 0.5) * L * 0.34, L * 0.52, math.sin(a + 0.5) * L * 0.34)
            hung += self.bough(q, m, False); self.bough(m, e)
            if L > 4: self.bough(q + (m - q) * 0.6, q + (m - q) * 0.6 + (math.cos(a - 0.9) * L * 0.42, L * 0.30, math.sin(a - 0.9) * L * 0.42))
        if beard:
            for c in hung:
                if r.random() < 0.75 and self.free(c[0], c[1] - 1, c[2]):
                    for k in range(1, int(r.integers(2, 8))):
                        if self.free(c[0], c[1] - k, c[2]) and c[1] - k > self.water: self.put(c[0], c[1] - k, c[2], 'cave_vines_plant', berries=False)
                        else: break

    def bough(self, a, b, twig=True):
        cells = self.line(a, b)
        for c in cells: self.put(*c, 'dark_oak_wood', axis='y')
        if twig:
            c = cells[-1]
            for k in range(1, 2 + int(self.rng.integers(0, 2))):
                if self.free(c[0], c[1] + k, c[2]): self.put(c[0], c[1] + k, c[2], 'dark_oak_fence', waterlogged=False)
        return cells[1:]

    def post(self, x, z, kind='cobblestone_wall', high=2, lamp='lantern'):
        y = self.top(x, z)
        for i in range(high): self.put(x, y + i, z, kind, waterlogged=False, **({'up': True} if kind.endswith('wall') else {}))
        if lamp: self.put(x, y + high, z, lamp, hanging=False, waterlogged=False)

    def flag(self, x, z, h, side, color='red'):
        """A pole with a torn banner."""
        y = self.top(x, z)
        for i in range(h): self.put(x, y + i, z, 'dark_oak_fence', waterlogged=False)
        d = {v: k for k, v in DIRS.items()}[side]; self.put(x + d[0], y + h - 1, z + d[2], color + '_wall_banner', facing=side)

    def hang(self, x, y, z, n, lamp='lantern'):
        """A lamp on a chain under a ceiling: y is the first free block below it."""
        for i in range(n): self.put(x, y - i, z, 'chain', axis='y', waterlogged=False)
        self.put(x, y - n, z, lamp, hanging=True, waterlogged=False)

    def herbs(self, share, what, near, far):
        r = self.rng
        for x in range(-self.h, self.h):
            for z in range(-self.h, self.h):
                d = math.hypot(x, z)
                if not near < d < far or r.random() > share: continue
                y = self.top(x, z, 9); under = self.get(x, y - 1, z)
                if y > self.water and under in ('grass_block', 'podzol', 'coarse_dirt', 'dirt', 'mud', 'moss_block') and self.get(x, y, z) == 'air':
                    n = what[int(r.integers(len(what)))]
                    if n == 'dead_bush' or under in ('grass_block', 'podzol', 'dirt', 'moss_block'): self.put(x, y, z, n)


def torre(S, road, H0=5.5):
    r, F = S.rng, 6
    for x, z, h in ((-25, 6, 12), (-27, -9, 14), (25, 2, 12), (-9, 33, 9), (27, 22, 10), (19, -19, 13), (-12, -25, 12), (4, -28, 9)): S.tree(x, z, h)
    # nothing grows green near the flame: ash, burnt earth, a little gravel, the grass only coming back at the rim
    for (kx, ky, kz), (n, _) in list(S.b.items()):
        x, z = kx - S.h + 0.5, kz - S.h + 0.5; d = math.hypot(x, z)
        if n in ('grass_block', 'dirt') and ky < 8 and d > 6.9:
            k = 0.5 + 0.28 * math.sin(kx * 0.61 + kz * 0.23) + 0.22 * math.sin(kz * 0.53 - kx * 0.37) + r.uniform(-0.18, 0.18)
            if k + (26 - d) / 22 > 0.72: S.b[kx, ky, kz] = (('coarse_dirt', 'coarse_dirt', 'rooted_dirt', 'gravel', 'tuff', 'podzol')[int(r.integers(6))], {})
            if S.b[kx, ky, kz][0] == 'podzol': S.b[kx, ky, kz] = ('podzol', {'snowy': 'false'})
    # the road, lit by somebody who still does it every night
    for i, z in enumerate((33, 29, 21, 16)):
        x = float(road(np.array(float(z))))
        for s in (-1, 1):
            if (i + (s > 0)) % 4 != 3: S.post(x + 3.4 * s, z, ('cobblestone_wall', 'mossy_cobblestone_wall')[i % 2], 2, 'lantern' if (i + s) % 3 else None)
    # the company that never came back: banners, tents, a cold fire, graves with the helmets on
    for x, z, h, d in ((-8, 21, 6, 'east'), (-12, 15, 5, 'east'), (-9, 28, 6, 'east'), (12, 25, 6, 'west'), (-14, 23, 5, 'east'), (9, 31, 5, 'west')): S.flag(x, z, h, d)
    for x0, z0, color in ((-18, 19, 'brown'), (-21, 25, 'gray')):
        y = max(S.top(x0 + i, z0 + k, 6) for i in (-2, 2) for k in (0, 4))
        for k in range(5):
            for i, j in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):
                if r.random() > 0.16 or i == 0: S.put(x0 + i, y + j, z0 + k, color + '_wool')
                if abs(i) == 2:
                    for q in range(1, 3): S.put(x0 + i, y - q, z0 + k, 'coarse_dirt')
        for k in (0, 4):
            for j in range(2): S.put(x0, y + j, z0 + k, 'dark_oak_fence', waterlogged=False)
        S.put(x0 - 1, y, z0 + 2, 'hay_block', axis='z'); S.put(x0 + 1, y, z0 + 3, 'barrel', facing='up', open=False)
    y = S.top(-15, 24); S.put(-15, y, 24, 'campfire', facing='north', lit=False, signal_fire=False, waterlogged=False)
    for dx, dz, f in ((-2, 0, 'x'), (0, 2, 'z')): S.put(-15 + dx, S.top(-15 + dx, 24 + dz), 24 + dz, 'dark_oak_wood', axis='z' if f == 'x' else 'x')
    for i, (x, z) in enumerate(((16, -8), (19, -6), (17, -4), (21, -9), (20, -3), (23, -6))):
        y = S.top(x, z); S.put(x, y, z, ('cobblestone', 'mossy_cobblestone')[i % 2]); S.put(x, y + 1, z, 'skeleton_skull' if i % 3 == 0 else 'cobblestone_wall', **({'rotation': int(r.integers(16)), 'powered': False} if i % 3 == 0 else {'up': True, 'waterlogged': False}))
        S.put(x, S.top(x, z + 1), z + 1, 'coarse_dirt'); S.put(x, S.top(x, z + 2), z + 2, 'podzol', snowy=False)
    # inside: a hall with light enough to see what it was, the stair lit turn after turn
    for a in range(0, 360, 60):
        x, z = 5.4 * math.sin(math.radians(a + 30)), 5.4 * math.cos(math.radians(a + 30)); y = F
        if a in (60, 240): S.put(x, y, z, 'candle', candles=3, lit=True, waterlogged=False)
        elif a in (120, 300): S.put(x, y, z, 'decorated_pot', facing='north', cracked=False, waterlogged=False)
        else: S.put(x, y, z, 'barrel', facing='up', open=False)
    for turn in range(4):
        for a in (40 + 90 * turn, 220 + 90 * turn):
            x, z = 5.0 * math.sin(math.radians(a)), 5.0 * math.cos(math.radians(a))
            for y in range(F + 5 + 9 * turn, F + 14 + 9 * turn):
                if S.free(x, y, z) and not S.free(x, y + 1, z): S.hang(x, y, z, int(r.integers(1, 3))); break
    for a in (20, 110, 200, 290):                                                 # the hall: four lamps close to the wall, so that nobody walks in blind
        x, z = 5.9 * math.sin(math.radians(a)), 5.9 * math.cos(math.radians(a))
        if S.free(x, F, z) and S.put(x, F, z, 'deepslate_brick_wall', waterlogged=False, up=True): S.put(x, F + 1, z, 'lantern', hanging=False, waterlogged=False)
    for (kx, ky, kz), (n, _) in list(S.b.items()):                                # webs in the corners high above
        x, y, z = kx - S.h, ky, kz - S.h
        if y > 12 and math.hypot(x, z) < 6.5 and S.solid(x, y, z) and S.get(x, y - 1, z) == 'air' and r.random() < 0.16: S.put(x, y - 1, z, 'cobweb')
    # chains that hang from the crown, outside
    for a in (20, 75, 150, 200, 260, 320):
        x, z = 9.6 * math.sin(math.radians(a)), 9.6 * math.cos(math.radians(a))
        for y in range(48, 20, -1):
            if not S.free(x, y, z):
                for i in range(1, int(r.integers(4, 10))):
                    if not S.put(x, y - i, z, 'chain', axis='y', waterlogged=False): break
                break
    for s in (-1, 1): S.post(3.5 * s, 12, 'polished_blackstone_wall', 1, None); S.put(3.5 * s, S.top(3.5 * s, 12), 12, 'campfire', facing='south', lit=True, signal_fire=False, waterlogged=False)
    S.herbs(0.13, ('dead_bush', 'short_grass', 'short_grass', 'fern'), 11, 33)


def capela(S, way, W=3):
    r = S.rng
    for x, z, h in ((-16, 4, 11), (27, 12, 13), (-33, 5, 14), (31, 3, 12), (-13, 33, 10), (14, -21, 13), (-22, -27, 14), (33, -19, 12), (17, 33, 9)): S.tree(x, z, h, True)
    for x0, z0, L, w, yaw in ((-23, 15, 4, 3, 0), (22, -6, 5, 4, 1), (-27, -13, 4, 3, 1), (25, 21, 4, 3, 0), (-30, 27, 3, 3, 0), (20, -30, 4, 3, 1)): house(S, x0, z0, L, w, yaw, W)
    # the causeway: posts with the cold light of who rings for them
    for i, z in enumerate((35, 30, 25, 18, 14)):
        x = float(way(np.array(float(z))))
        for s in (-1, 1):
            if (i * 2 + s) % 5: S.post(x + 3.0 * s, z, 'mossy_cobblestone_wall', 2 if i % 2 else 1, 'soul_lantern' if (i + s) % 2 else None)
    for i, (x, z) in enumerate(((-6, 17), (-8, 19), (-6, 21), (-9, 23), (-7, 25), (7, 19), (9, 21), (7, 24), (10, 26), (8, 28))):
        y = max(S.top(x, z), W - 1)
        for q in range(S.top(x, z), y): S.put(x, q, z, 'mud')
        S.put(x, y, z, ('mossy_stone_bricks', 'stone_bricks', 'cracked_stone_bricks')[i % 3]); S.put(x, y + 1, z, ('mossy_stone_brick_wall', 'stone_brick_slab', 'mossy_stone_brick_slab')[i % 3], waterlogged=False, **({'up': True} if i % 3 == 0 else {'type': 'bottom'}))
        if i % 4 == 1: S.put(x, y, z + 1, 'candle', candles=2, lit=True, waterlogged=False)
    # the nave: pews in two rows, some gone; the altar; lamps from the ribs; what is left of the glass
    for z in range(-12, 1, 2):
        for s in (-1, 1):
            if r.random() < 0.22: continue
            for x in (2, 3, 4):
                X = x if s > 0 else -x - 1; y = S.top(X, z, 7)
                if 2 <= y <= 5 and r.random() > 0.15: S.put(X, y, z, 'dark_oak_stairs', facing='south', half='bottom', shape='straight', waterlogged=False)
    for x in (-4, -3, -2, 1, 2, 3, 0, -1):
        y = S.top(x, -17, 7); S.put(x, y, -17, 'candle', candles=int(r.integers(1, 5)), lit=bool(r.random() > 0.25), waterlogged=False)
    y = S.top(2, -14, 7); S.put(2, y, -14, 'lectern', facing='south', has_book=False, powered=False)
    for z in (-17, -12, -7):
        for x in (-4, 3):
            for y in range(17, 7, -1):
                if S.free(x, y, z) and not S.free(x, y + 1, z): S.hang(x, y, z, 2, 'soul_lantern' if z == -12 else 'lantern'); break
    for z0 in (-15, -10, -5):
        for x in (-6, 5):
            for z in range(z0 - 1, z0 + 2):
                for y in range(5, 11):
                    if r.random() < 0.34 and S.get(x, y, z) == 'air' and (not S.free(x, y - 1, z) or not S.free(x, y + 1, z)): S.put(x, y, z, ('cyan_stained_glass_pane', 'light_gray_stained_glass_pane', 'green_stained_glass_pane')[int(r.integers(3))], north=True, south=True, east=False, west=False, waterlogged=False)
    # the belfry: cut chains where the bell was, webs, ivy outside
    for x, z in ((-1, 6), (0, 7), (-2, 8)):
        for y in range(26, 16, -1):
            if S.free(x, y, z) and not S.free(x, y + 1, z):
                for i in range(int(r.integers(2, 6))): S.put(x, y - i, z, 'chain', axis='y', waterlogged=False)
                break
    for (kx, ky, kz), (n, _) in list(S.b.items()):
        x, y, z = kx - S.h, ky, kz - S.h
        if y > 5 and abs(x) < 9 and -21 < z < 13 and S.solid(x, y, z):
            for (dx, dy, dz), side in DIRS.items():
                if abs(x + dx) >= 5 and r.random() < 0.10:
                    for i in range(int(r.integers(2, 8))):
                        if y - i < W or not S.solid(x, y - i, z) or S.get(x + dx, y - i, z + dz) != 'air': break
                        S.put(x + dx, y - i, z + dz, 'vine', **{BACK[side]: True, 'up': False, side: False, **{q: False for q in ('north', 'south', 'east', 'west') if q not in (side, BACK[side])}})
            if abs(x) < 5 and y > 9 and S.get(x, y - 1, z) == 'air' and r.random() < 0.10: S.put(x, y - 1, z, 'cobweb')
    # the water: lilies, weeds, reeds at the banks
    for x in range(-S.h, S.h):
        for z in range(-S.h, S.h):
            if S.get(x, W - 1, z) != 'water' or math.hypot(x, z) > S.h - 3: continue
            q = r.random(); y = S.top(x, z, W)
            if q < 0.035 and S.get(x, W, z) == 'air' and math.sin(x * 0.5) + math.cos(z * 0.4) > 0.5: S.put(x, W, z, 'lily_pad')
            elif q < 0.22 and y < W and S.get(x, y - 1, z) in ('mud', 'dirt', 'grass_block', 'moss_block'): S.put(x, y, z, 'seagrass')
    S.herbs(0.22, ('short_grass', 'fern', 'short_grass', 'dead_bush'), 9, 38)


def circulo(S):
    """Ribbons that hang as cloth hangs, bells of ice under the ropes, those who knelt, firs bent by the snow, the sledges that brought the gifts."""
    r = S.rng
    for (kx, ky, kz), (n, st) in list(S.b.items()):                                # a ribbon is a cloth tied to the rope, not a cube; only those of the pole are long
        if n != 'red_wool': continue
        st.pop('ribbon', None); x, z = kx - S.h, kz - S.h
        if math.hypot(x + 13.7, z + 7.2) < 7.5 or ky < 5 and math.hypot(x, z) < 14: continue
        S.b[kx, ky, kz] = ('air', {}); up = S.b.get((kx, ky + 1, kz), ('air',))[0]
        if up.endswith('_fence'):
            axis = (1, 0) if abs(x) > abs(z) else (0, 1)
            for s in (1, -1):
                q = (kx + axis[0] * s, ky + 1, kz + axis[1] * s)
                if S.b.get(q, ('air',))[0] == 'air': S.b[q] = ('red_wall_banner' if r.random() < 0.8 else 'brown_wall_banner', {'facing': DIRS[axis[0] * s, 0, axis[1] * s]})
    for (kx, ky, kz), (n, st) in list(S.b.items()):                                # names: banners tied to the ropes and the pole
        if n.endswith('_fence') and ky > 6 and S.b.get((kx, ky - 1, kz), ('air',))[0] == 'air' and r.random() < 0.20:
            S.b[kx, ky - 1, kz] = ('chain', {'axis': 'y', 'waterlogged': 'false'})
            if r.random() < 0.55: S.b[kx, ky - 2, kz] = ('bell', {'attachment': 'ceiling', 'facing': 'north', 'powered': 'false'}) if r.random() < 0.3 else ('chain', {'axis': 'y', 'waterlogged': 'false'})
    for i, (x, z) in enumerate(((-5, -8), (4, -8), (8, -5), (-4, 10), (10, 1), (-11, 3), (-8, 8), (8, 7), (5, 11), (-10, -3), (11, -3), (2, 12))): kneeler(S, x, z, i)
    for i in range(64):
        a, d = r.uniform(0, 6.283), r.uniform(23, 36); x, z = d * math.sin(a), d * math.cos(a)
        if z > 8 and abs(x) < 6 + 0.25 * z: continue
        fir(S, math.floor(x), math.floor(z), int(r.integers(8, 19)))
    # the way they came: posts with a cold light, and two sledges that were never taken home
    for i, z in enumerate((33, 28, 23, 18)):
        for s in (-1, 1):
            if (i * 2 + s) % 5: S.post(4 * s + (i % 2), z, 'spruce_fence', 2, 'soul_lantern' if (i + s) % 3 else None)
    for x0, z0 in ((-7, 24), (9, 27)):
        y = S.top(x0, z0, 8)
        for k in range(4):
            for i in (0, 1): S.put(x0 + i, y, z0 + k, 'spruce_slab', type='bottom', waterlogged=False)
        S.put(x0, y + 1, z0 + 1, 'barrel', facing='up', open=False); S.put(x0 + 1, y + 1, z0 + 2, 'hay_block', axis='x')
        for i in (0, 1): S.put(x0 + i, y, z0 + 4, 'spruce_fence', waterlogged=False)
        for q in range(2):
            for k in range(-1, 5): 
                if S.free(x0 + q, y - 1, z0 + k): S.put(x0 + q, y - 1, z0 + k, 'snow_block')
    for _ in range(150):                                                          # drifts
        a, d = r.uniform(0, 6.283), r.uniform(7, 36); x, z = d * math.sin(a), d * math.cos(a); y = S.top(x, z, 9)
        if S.get(x, y - 1, z) in ('snow_block', 'coarse_dirt', 'gravel') and S.get(x, y, z) == 'air': S.put(x, y, z, 'snow', layers=int(r.integers(1, 5)))


def kneeler(S, x, z, i):
    """One who waited: stone by now, bowed to the middle of the ring, snow on the back. The step is the cloak, the wall is the trunk, a skull looks down."""
    a = math.degrees(math.atan2(-x, -z)) % 360; side = ('south', 'east', 'north', 'west')[int((a + 45) // 90) % 4]; dx, _, dz = {v: k for k, v in DIRS.items()}[side]
    y = S.top(x, z, 7)
    while S.get(x, y - 1, z) == 'snow': y -= 1
    S.put(x - dx, y, z - dz, 'deepslate_tile_stairs', True, facing=side, half='bottom', shape='straight', waterlogged=False)
    S.put(x, y, z, 'polished_deepslate', True)
    turn = {'south': 8, 'west': 12, 'north': 0, 'east': 4}[side]
    if i % 4 != 3: S.put(x, y + 1, z, 'skeleton_skull', True, rotation=turn, powered=False)
    else: S.put(x, y + 1, z, 'snow', True, layers=2)
    if i % 3 == 0: S.put(x + dx, y, z + dz, 'candle', True, candles=1 + i % 3, lit=False, waterlogged=False)
    elif i % 3 == 1: S.put(x + dx, y, z + dz, 'red_carpet', True)


def fir(S, x, z, h):
    """A spruce under snow: skirts of boughs, narrow at the top, white on every ledge."""
    y0 = S.top(x, z, 14)
    while y0 > 0 and S.get(x, y0 - 1, z) == 'snow': y0 -= 1
    if y0 < 1 or not S.solid(x, y0 - 1, z): return
    for y in range(h): S.put(x, y0 + y, z, 'spruce_log', True, axis='y')
    k = 0
    for y in range(h, 1, -1):
        R = min(4.2, 0.5 + 0.9 * (k % 3) + 0.28 * (k // 3) * 1.1); k += 1
        for i in range(-5, 6):
            for j in range(-5, 6):
                if (i or j or y == h) and math.hypot(i, j) < R + 0.25: S.put(x + i, y0 + y, z + j, 'spruce_leaves', distance=1, persistent=True, waterlogged=False)
    for i in range(-5, 6):
        for j in range(-5, 6):
            for y in range(h + 2, 1, -1):
                if S.get(x + i, y0 + y, z + j) == 'spruce_leaves':
                    if S.rng.random() < 0.85: S.put(x + i, y0 + y + 1, z + j, 'snow', layers=int(S.rng.integers(1, 3)))
                    break


CROSSES = ((-6.6, 12.5), (7.6, 13.0), (-8.5, 18), (10.6, 19.5), (-12.5, 8.5), (13.5, 4.5), (-13.5, -4.5), (4.5, -14.5), (-10.5, 25))


def seara(S, place):
    """The wheat itself, the rags on the rope, what was served and never eaten, and the grass that took the edge of the field."""
    r = S.rng
    for (kx, ky, kz), (n, _) in list(S.b.items()):
        if n == 'farmland' and S.b.get((kx, ky + 1, kz), ('air',))[0] == 'air':
            x, z = kx - S.h + .5, kz - S.h + .5
            if math.hypot(x, z) < 31 and not bool(place.bare(np.array(x), np.array(z))) and r.random() < .97: S.b[kx, ky + 1, kz] = ('wheat', {'age': str(int(r.choice((6, 6, 6, 6, 6, 5))))})
    for i, (cx, cz) in enumerate(CROSSES):                                        # one for each who tried to reap: two sticks, a rag, something for a head
        x, z = math.floor(cx), math.floor(cz); g = S.top(x, z, 5) if S.get(x, S.top(x, z, 5) - 1, z) != 'wheat' else S.top(x, z, 5) - 1
        S.put(x, g - 1, z, 'coarse_dirt', True); face = 'south' if abs(cz) > abs(cx) * .6 and cz > 0 else 'east' if cx < 0 else 'west'; d = {v: k for k, v in DIRS.items()}[face]; side = (1, 0) if d[2] else (0, 1)
        for y in range(3): S.put(x, g + y, z, 'dark_oak_fence', True, waterlogged=False)
        for s in (1, -1):
            if (i + s) % 7: S.put(x + side[0] * s, g + 2, z + side[1] * s, 'dark_oak_fence', True, waterlogged=False)
        S.put(x + d[0], g + 2, z + d[2], ('brown', 'red', 'black')[i % 3] + '_wall_banner', True, facing=face)
        if i % 3 == 1: S.put(x, g + 3, z, 'carved_pumpkin', True, facing=face)
        elif i % 3 == 0: S.put(x, g + 3, z, 'hay_block', True, axis='y')
        else: S.put(x, g + 3, z, 'skeleton_skull', True, rotation={'south': 8, 'west': 12, 'north': 0, 'east': 4}[face], powered=False)
    x0, z0 = 12, -7; g = max(S.top(x, z, 3) for x in (x0, x0 + 1) for z in range(z0 - 5, z0 + 6) if S.get(x, S.top(x, z, 3) - 1, z) != 'wheat')     # the supper: one long table, benches, and nobody
    for z in range(z0 - 6, z0 + 7):
        for x in range(x0 - 3, x0 + 5):
            for y in range(g, g + 7): S.put(x, y, z, 'air', True)
            for y in range(1, g):
                if S.free(x, y, z) or S.get(x, y, z) in ('wheat', 'farmland'): S.put(x, y, z, 'coarse_dirt', True)
    for z in range(z0 - 5, z0 + 6):
        for x in (x0, x0 + 1): S.put(x, g, z, 'spruce_slab', True, type='top', waterlogged=False)
        if abs(z - z0) in (1, 5):
            for x in (x0, x0 + 1): S.put(x, g, z, 'spruce_planks', True)
        for x, f in ((x0 - 2, 'west'), (x0 + 3, 'east')):
            if (z * 3 + x) % 8: S.put(x, g, z, 'dark_oak_slab', True, type='bottom', waterlogged=False)
    lit = lambda n: ('candle', dict(candles=n, lit=True, waterlogged=False))
    for x, z, (n, st) in ((0, -5, ('carved_pumpkin', dict(facing='west'))), (1, -4, lit(3)), (0, -3, ('decorated_pot', dict(facing='west', cracked=False, waterlogged=False))), (1, -2, ('skeleton_skull', dict(rotation=4, powered=False))), (0, -1, lit(4)), (1, 0, ('cake', dict(bites=0))),
                          (0, 1, ('jack_o_lantern', dict(facing='west'))), (1, 2, lit(2)), (0, 3, ('hay_block', dict(axis='x'))), (1, 4, ('skeleton_skull', dict(rotation=12, powered=False))), (0, 5, lit(1))): S.put(x0 + x, g + 1, z0 + z, n, True, **st)
    for z in (z0 - 6, z0 + 6):
        for y in range(5): S.put(x0, g + y, z, 'dark_oak_fence', True, waterlogged=False)
    for z in range(z0 - 5, z0 + 6):                                               # the rope that sags over it, and its rags
        y = g + 4 - (abs(z - z0) < 5) + (abs(z - z0) == 5) * 0
        S.put(x0, y, z, 'chain', True, axis='z', waterlogged=False)
    for i in range(70):                                                           # dead trees far off, grass at the rim
        a, d = r.uniform(0, 6.283), r.uniform(29, 34); x, z = d * math.sin(a), d * math.cos(a); y = S.top(x, z, 6)
        if S.get(x, y - 1, z) in ('grass_block', 'podzol', 'coarse_dirt') and S.get(x, y, z) == 'air': S.put(x, y, z, 'dead_bush' if i % 3 == 0 and S.get(x, y - 1, z) != 'grass_block' else 'short_grass' if S.get(x, y - 1, z) == 'grass_block' else 'dead_bush')
    for x, z, h in ((-27, 8, 9), (24, -20, 11), (26, 15, 8), (-4, -30, 10)):
        if S.get(x, S.top(x, z, 6) - 1, z) not in ('air', 'wheat'): S.tree(x, z, h)
    for s in (-1, 1):                                                             # two lights where the road comes in
        S.post(float(place.road(np.array(29.))) + 3.2 * s, 29, 'oak_fence', 2, 'lantern')


def poco(S, posts):
    """The jars of everyone who walked here, the blue of his house on the posts, and the camp of those who carried him."""
    r, pots = S.rng, []
    for x, z, h in posts:
        g = S.top(x, z, 7); S.put(x, g - 1, z, 'sandstone', True)
        S.put(x, g, z, 'chiseled_sandstone', True)
        for d, f in (((1, 0), 'west'), ((-1, 0), 'east'), ((0, 1), 'north'), ((0, -1), 'south')): S.put(x + d[0], g, z + d[1], 'sandstone_stairs', True, facing=f, half='bottom', shape='straight', waterlogged=False)
        for y in range(1, h): S.put(x, g + y, z, 'cut_sandstone' if y % 3 else 'sandstone', True)
        if h > 5:
            S.put(x, g + h, z, 'waxed_cut_copper_slab', True, type='bottom', waterlogged=False)
            for y in (h - 1, h - 3): S.put(x, g + y, z + 1, 'blue_wall_banner', True, facing='south')
        else: S.put(x, g + h, z, 'sandstone_slab', True, type='bottom', waterlogged=False); S.put(x + 2, S.top(x + 2, z + 1, 7), z + 1, 'cut_sandstone', True)
    for _ in range(4000):
        if len(pots) > 130: break
        a = r.uniform(-math.pi, math.pi); d = 17.6 + r.normal(0, 1.9); x, z = math.floor(d * math.sin(a)), math.floor(d * math.cos(a))
        if d < 15.8 or z > 8 and abs(x) < 4.5 or z < -11 and abs(x) < 10.5 or abs(math.sin(a * 2.5 + .7)) < .28: continue
        y = S.top(x, z, 6); k = S.key(x, y, z)
        if k in pots or not S.solid(x, y - 1, z) or S.get(x, y - 1, z) == 'decorated_pot' or S.get(x, y, z) != 'air': continue
        S.b[k] = ('decorated_pot', {'facing': ('north', 'south', 'east', 'west')[int(r.integers(4))], 'cracked': 'false', 'waterlogged': 'false'}); pots.append(k)
    x, z = -17, 16; y = S.top(x, z, 6)                                             # they meant to go on in the morning
    for dx, dz, n, st in ((3, -3, 'campfire', dict(facing='north', lit=False, signal_fire=False, waterlogged=False)), (1, -5, 'skeleton_skull', dict(rotation=6, powered=False)), (5, -2, 'skeleton_skull', dict(rotation=3, powered=False)), (4, -5, 'blue_carpet', {}), (5, -5, 'blue_carpet', {})):
        q = S.top(x + dx, z + dz, 6)
        if S.solid(x + dx, q - 1, z + dz): S.put(x + dx, q, z + dz, n, **st)
    for i in range(60):
        a, d = r.uniform(0, 6.283), r.uniform(22, 38); x, z = d * math.sin(a), d * math.cos(a); y = S.top(x, z, 8)
        if S.get(x, y - 1, z) == 'sand' and S.get(x, y, z) == 'air': S.put(x, y, z, 'dead_bush')
    return pots


def house(S, x0, z0, L, w, turned, W):
    """A house up to its eaves in the water: gable roof with holes, the beams showing, a chimney."""
    r = S.rng; at = (lambda a, c: (x0 + c, z0 + a)) if turned else (lambda a, c: (x0 + a, z0 + c)); f = (('south', 'north') if turned else ('east', 'west')); ax = 'x' if turned else 'z'
    for c in range(-L, L + 1):
        for a in range(-w, w + 1):
            x, z = at(a, c)
            for y in range(0, W + 1):                                             # the walls under the eaves, and rooms full of water
                edge = abs(a) == w - 1 and abs(c) < L or abs(c) == L - 1 and abs(a) < w
                if edge and not (abs(a) < 1 and y > 0): S.put(x, y, z, 'dark_oak_log' if abs(a) == w - 1 and abs(c) == L - 1 else 'spruce_planks' if y > 1 else 'mossy_cobblestone', True, **({'axis': 'y'} if abs(a) == w - 1 and abs(c) == L - 1 else {}))
        for a in range(-w - 1, w + 2):
            x, z = at(a, c); y = W + (w + 1 - abs(a)); gone = math.sin(c * 1.3 + x0) + math.cos(a * 1.1 + z0 * 0.7) + r.uniform(-0.5, 0.5) > (1.05 if a > 0 else 1.45)
            if a == 0: S.put(x, y, z, 'dark_oak_slab' if r.random() > 0.2 else 'mossy_cobblestone_slab', type='bottom', waterlogged=False); S.put(x, y - 1, z, 'dark_oak_log', axis=ax)
            elif gone:
                if c % 2 == 0: S.put(x, y - 1, z, 'dark_oak_fence', waterlogged=False)
            else: S.put(x, y, z, 'spruce_stairs' if r.random() > 0.22 else 'dark_oak_stairs', True, facing=f[1] if a > 0 else f[0], half='bottom', shape='straight', waterlogged=False)
            if abs(c) == L - 1 and not gone:                                      # the gable under the roof, with its window
                for q in range(W + 1, y):
                    if not (a == 0 and q == W + 2): S.put(x, q, z, 'spruce_planks' if r.random() > 0.15 else 'mud_bricks')
    x, z = at(w - 1, L - 2)
    for y in range(0, W + w + 3): S.put(x, y, z, ('bricks', 'mud_bricks', 'bricks')[y % 3], True)
    S.put(x, W + w + 3, z, 'brick_wall', up=True, waterlogged=False)
