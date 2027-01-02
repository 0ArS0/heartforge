"""What lies under the places of the guardians, and the tools it is dug with: rooms are sets of empty cells, and the stone round them is laid by itself.
Used by lugar_moradas.py. Coordinates as in lugar_detalhe: x, z from the middle of the place, y from the lowest layer of the old template (below it: negative)."""
import math

import numpy as np

from lugar_detalhe import SOFT

WAY = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
BACK = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
SIDES = {'north': ('west', 'east'), 'south': ('east', 'west'), 'west': ('south', 'north'), 'east': ('north', 'south')}
NATURAL = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'gravel', 'sand', 'snow_block', 'farmland', 'dirt_path', 'mud', 'moss_block', 'tuff', 'packed_ice'}
M = 'minecraft:'

# who rises where; what they wear comes from a table of their own and never falls from them (gen_moradas.py)
WHO = {'torre': ('skeleton', 'zombie'), 'capela': ('drowned', 'drowned'), 'circulo': ('stray', 'stray'), 'seara': ('zombie', 'spider'), 'poco': ('husk', 'husk'), 'praca': ('bogged', 'zombie'), 'nave': ('wither_skeleton', 'magma_cube')}


def light(top): return {'block_light_limit': {'min_inclusive': 0, 'max_inclusive': top}, 'sky_light_limit': {'min_inclusive': 0, 'max_inclusive': 15}}


class Fundo:
    def __init__(self, S, extra, name, seed=7):
        self.S, self.extra, self.name, self.rng, self.air, self.shell, self.marks = S, extra, name, np.random.default_rng(seed), {}, {}, {'bau': [], 'gerador': []}

    # ---- digging
    def cell(self, x, y, z, zone): self.air[int(math.floor(x)), int(math.floor(y)), int(math.floor(z))] = zone

    def box(self, x0, y0, z0, x1, y1, z1, zone):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                for y in range(y0, y1 + 1): self.air[x, y, z] = zone

    def round(self, cx, cz, r, y, h, zone, dome=0.0):
        R = int(math.ceil(r)) + 1
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                d = math.hypot(x, z)
                if d > r + .35: continue
                for k in range(int(round(h + dome * math.sqrt(max(0, 1 - (d / (r + .4)) ** 2))))): self.air[cx + x, y + k, cz + z] = zone

    def hall(self, x0, z0, x1, z1, y, h, w, zone):
        """A passage with an arched top, 2w+1 wide."""
        along = x0 != x1
        for t in range(min(x0, x1) if along else min(z0, z1), (max(x0, x1) if along else max(z0, z1)) + 1):
            for u in range(-w, w + 1):
                top = h - int(round((w + .5) - math.sqrt(max(0, (w + .5) ** 2 - u * u)))) if w else h
                for k in range(top): self.air[(t, y + k, z0 + u) if along else (x0 + u, y + k, t)] = zone

    def cave(self, a, b, r, zone, rough=.9):
        """A hole nobody squared: a fat line from a to b whose wall comes and goes."""
        a, b = np.array(a, float), np.array(b, float); R = int(math.ceil(r + rough)) + 1; n = max(1, int(np.abs(b - a).max()))
        for i in range(n + 1):
            c = a + (b - a) * i / n
            for x in range(-R, R + 1):
                for y in range(-R, R + 1):
                    for z in range(-R, R + 1):
                        q = np.floor(c) + (x, y, z); k = rough * (math.sin(q[0] * .9 + q[1] * .7) + math.sin(q[2] * .8 - q[1] * .5 + 1.3)) * .5
                        if x * x + (y * 1.25) ** 2 + z * z < (r + k) ** 2 and q[1] >= math.floor(a[1] - r * .62 + (b[1] - a[1]) * i / n): self.air[int(q[0]), int(q[1]), int(q[2])] = zone

    def steps(self, x, y, z, way, n, w, zone, stair, high=4):
        """A flight that goes down: the first step is set in the layer y of the floor. Returns where it ends and the layer one walks in there."""
        dx, dz = WAY[way]; sx, sz = abs(dz), abs(dx); treads = []
        for i in range(n):
            for u in range(w):
                q = (x + dx * i + sx * u, z + dz * i + sz * u)
                for k in range(high + 1): self.air[q[0], y - i + k, q[1]] = zone
                treads.append((q[0], y - i, q[1]))
        self.later = getattr(self, 'later', []) + [(t, stair, BACK[way]) for t in treads]
        return x + dx * n, z + dz * n, y - n + 1

    def pick(self, share, x, y, z):
        """One of several stones, in patches."""
        k = .5 + .21 * math.sin(x * .83 + z * .47 + y * .9) + .17 * math.sin(z * .71 - x * .39 + y * 1.3 + 2) + self.rng.uniform(-.24, .24); w = np.cumsum([s for _, s in share]); return share[int(np.searchsorted(w, min(max(k, 0), .999) * w[-1], side='right'))][0]

    def seal(self, skins):
        """The stone round every empty cell. skins: zone -> (wall, floor, ceiling), each a list of (block, share)."""
        rank = {'chao': 3, 'teto': 2, 'parede': 1}
        for (x, y, z), zone in self.air.items():
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        q = (x + dx, y + dy, z + dz)
                        if q in self.air: continue
                        kind = 'chao' if dy == -1 and not dx and not dz else 'teto' if dy == 1 and not dx and not dz else 'parede'
                        if q not in self.shell or rank[kind] > rank[self.shell[q][0]]: self.shell[q] = (kind, zone)
        for (x, y, z), (kind, zone) in self.shell.items():
            old = self.S.b.get(self.S.key(x, y, z))
            if y >= 0 and (old is None or old[0] not in NATURAL) and not (zone in getattr(self, 'force', ()) and (old is None or old[0] in SOFT)): continue
            b = self.pick(skins[zone][{'parede': 0, 'chao': 1, 'teto': 2}[kind]], x, y, z)
            self.S.b[self.S.key(x, y, z)] = (b, {'axis': 'y'} if b.endswith(('_log', '_wood', 'basalt', '_hyphae', 'bone_block', 'hay_block')) or b == 'deepslate' else {'snowy': 'false'} if b == 'podzol' else {})
        for (x, y, z) in self.air: self.S.b[self.S.key(x, y, z)] = ('air', {})
        for (x, y, z), stair, face in getattr(self, 'later', []):
            s = stair[int(self.rng.integers(len(stair)))] if isinstance(stair, (list, tuple)) else stair
            self.put(x, y, z, s, facing=face, half='bottom', shape='straight', waterlogged=False)
            below = self.S.key(x, y - 1, z)
            if y >= 1 and self.S.b.get(below, ('air',))[0] in SOFT: self.S.b[below] = ('cobblestone', {})

    # ---- furniture
    def put(self, x, y, z, name, **st): self.S.b[self.S.key(x, y, z)] = (name, {k: str(v).lower() for k, v in st.items()}); self.extra.pop(self.S.key(x, y, z), None); return True
    def get(self, x, y, z): return self.S.get(x, y, z)
    def open(self, x, y, z): return self.S.get(x, y, z) == 'air'
    def stands(self, x, y, z): n = self.S.get(x, y - 1, z); return self.S.solid(x, y - 1, z) and n not in ('spawner', 'barrel')
    def set(self, x, y, z, name, **st): return self.open(x, y, z) and self.put(x, y, z, name, **st)
    def wall(self, x, y, z): return self.S.solid(x, y, z) and self.get(x, y, z) not in ('barrel', 'spawner')

    def floor(self, x, z, y, most=10):
        """The first free layer over the floor, looking down from y."""
        while y > -60 and self.get(x, y, z) in SOFT: y -= 1
        return y + 1

    def ceiling(self, x, z, y):
        for k in range(24):
            if not self.get(x, y + k, z) in SOFT: return y + k
        return None

    def chest(self, x, y, z, facing, grade, kind='chest'):
        table = grade if ':' in grade else f'comamigos_balance:moradas/{self.name}/{grade}'; k = self.S.key(x, y, z)
        if kind == 'chest': self.put(x, y, z, 'chest', facing=facing, type='single', waterlogged=self.get(x, y, z) == 'water')
        else: self.put(x, y, z, 'barrel', facing=facing, open=False)
        self.extra[k] = {'id': M + kind, 'LootTable': table}; self.marks['bau'].append((x, y, z, grade))
        if self.get(x, y + 1, z) not in SOFT and kind == 'chest': self.put(x, y + 1, z, 'air')

    def spawner(self, x, y, z, which=0, wait=(400, 900), count=2, most=4, near=12, around=4, lit=7):
        who = WHO[self.name][which]
        body = {'id': M + who, 'CanPickUpLoot': False, **({'Size': 1} if who == 'magma_cube' else {}), **({'DeathLootTable': M + 'entities/skeleton'} if who == 'wither_skeleton' else {})}
        data = {'entity': body, 'custom_spawn_rules': light(lit), **({} if who in ('magma_cube', 'spider') else {'equipment': {'loot_table': f'comamigos_balance:moradas/equip/{self.name}_{who}', 'slot_drop_chances': 0}})}
        self.put(x, y, z, 'spawner')
        self.extra[self.S.key(x, y, z)] = {'id': M + 'mob_spawner', 'Delay': 200, 'MinSpawnDelay': wait[0], 'MaxSpawnDelay': wait[1], 'SpawnCount': count, 'MaxNearbyEntities': most, 'RequiredPlayerRange': near, 'SpawnRange': around,
                                           'SpawnData': data, 'SpawnPotentials': [{'weight': 1, 'data': data}]}
        self.marks['gerador'].append((x, y, z, who, wait, count, most, near))

    def cage(self, x, y, z, which=0, block='chiseled_deepslate', **k):
        """A thing that keeps calling them, on a stone of its own."""
        self.put(x, y, z, block, **({'axis': 'y'} if block.endswith(('basalt', 'bone_block', 'hay_block')) else {})); self.spawner(x, y + 1, z, which, **k)

    def hang(self, x, z, y, n, lamp='lantern'):
        c = self.ceiling(x, z, y)
        if c is None: return
        n = min(n, c - y - 1)
        for i in range(1, n + 1): self.put(x, c - i, z, 'chain', axis='y', waterlogged=False)
        self.put(x, c - n - 1, z, lamp, hanging=True, waterlogged=False)

    def candle(self, x, y, z, n=3, lit=True, color=''): return self.set(x, y, z, color + 'candle', candles=n, lit=lit, waterlogged=False)
    def skull(self, x, y, z, turn=None, kind='skeleton_skull'): return self.set(x, y, z, kind, rotation=int(self.rng.integers(16)) if turn is None else turn, powered=False)
    def pot(self, x, y, z, table=None):
        if self.set(x, y, z, 'decorated_pot', facing=('north', 'south', 'east', 'west')[int(self.rng.integers(4))], cracked=False, waterlogged=False) and table:
            self.extra[self.S.key(x, y, z)] = {'id': M + 'decorated_pot', 'LootTable': table if ':' in table else f'comamigos_balance:moradas/{self.name}/{table}'}

    def pillar(self, x, z, y, shaft, foot, big=False, top=None):
        """A pillar with a spread foot and a spread head. shaft: list of (block, share); foot: the stair of it."""
        c = top or self.ceiling(x, z, y)
        if c is None: return
        cells = [(x + i, z + j) for i in (0, 1) for j in (0, 1)] if big else [(x, z)]
        for i, j in cells:
            for k in range(y, c): self.put(i, k, j, self.pick(shaft, i, k, j), **({'axis': 'y'} if shaft[0][0].endswith(('basalt', 'log', 'wood', 'bone_block')) else {}))
        for i, j in cells:
            for s, (dx, dz) in WAY.items():
                q = (i + dx, j + dz)
                if q in cells: continue
                if self.open(q[0], y, q[1]): self.put(q[0], y, q[1], foot, facing=BACK[s], half='bottom', shape='straight', waterlogged=False)
                if self.open(q[0], c - 1, q[1]): self.put(q[0], c - 1, q[1], foot, facing=BACK[s], half='top', shape='straight', waterlogged=False)

    def vault(self, zones, stair, share=1.0):
        """The edge where the wall meets the roof is never a right angle."""
        for (x, y, z), zone in list(self.air.items()):
            if zone not in zones or not self.open(x, y, z) or self.open(x, y + 1, z) or not self.wall(x, y + 1, z): continue
            if not self.open(x, y - 1, z) or not self.open(x, y - 2, z): continue
            for s, (dx, dz) in WAY.items():
                if self.wall(x + dx, y, z + dz) and self.open(x - dx, y, z - dz) and self.rng.random() < share: self.put(x, y, z, stair, facing=s, half='top', shape='straight', waterlogged=False); break

    def edge(self, zones, share, what):
        """Things that gather along the walls. what: list of (name, state, share)."""
        for (x, y, z), zone in list(self.air.items()):
            if zone not in zones or self.rng.random() > share or not self.open(x, y, z) or not self.stands(x, y, z): continue
            near = [s for s, (dx, dz) in WAY.items() if self.wall(x + dx, y, z + dz)]
            if not near or len(near) > 2 or any(self.get(x + dx, y, z + dz).endswith(('_stairs', 'chest', 'ladder')) for dx, dz in WAY.values()): continue
            n, st = [w[:2] for w in what][int(np.searchsorted(np.cumsum([w[2] for w in what]) / sum(w[2] for w in what), self.rng.random(), side='right'))]
            if n.endswith('_stairs'): st = {'facing': near[0], 'half': 'bottom', 'shape': 'straight', 'waterlogged': False}
            elif n == 'skeleton_skull': st = {'rotation': int(self.rng.integers(16)), 'powered': False}
            elif n == 'decorated_pot': st = {'facing': near[0], 'cracked': False, 'waterlogged': False}
            self.put(x, y, z, n, **st)

    def webs(self, zones, share, what='cobweb'):
        for (x, y, z), zone in list(self.air.items()):
            if zone in zones and self.open(x, y, z) and self.wall(x, y + 1, z) and sum(self.wall(x + dx, y, z + dz) for dx, dz in WAY.values()) >= 1 and self.rng.random() < share: self.put(x, y, z, what)

    def drips(self, zones, share, what, most=3, **st):
        """What hangs from the roof: roots, icicles, chains."""
        for (x, y, z), zone in list(self.air.items()):
            if zone in zones and self.open(x, y, z) and self.wall(x, y + 1, z) and self.rng.random() < share:
                n = int(self.rng.integers(1, most + 1))
                if not all(self.open(x, y - i, z) for i in range(n + 2)): continue
                for i in range(n):
                    if what == 'pointed_dripstone': self.put(x, y - i, z, what, thickness='tip' if i == n - 1 else 'frustum' if i == n - 2 else 'middle' if i else 'base', vertical_direction='down', waterlogged=False)
                    else: self.put(x, y - i, z, what, **st)

    def niche(self, x, y, z, side, back, *inside):
        """A hole in the wall, one block deep, with something in it; (x, y, z) is the free cell before the wall."""
        dx, dz = WAY[side]; q = (x + dx, y, z + dz)
        if not self.wall(*q) or any(self.S.get(q[0] + a * dx + b * dz, y + c, q[2] + a * dz + b * dx) == 'air' for a, b, c in ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): return False
        for a, b, c in ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            k = (q[0] + a * dx + b * dz, y + c, q[2] + a * dz + b * dx)
            if self.S.key(*k) not in self.S.b: self.put(*k, back)
        self.put(*q, 'air')
        if inside: n, st = inside[int(self.rng.integers(len(inside)))]; self.put(*q, n, **({'rotation': {'north': 8, 'south': 0, 'west': 4, 'east': 12}[side], 'powered': False} if n == 'skeleton_skull' else st))
        return True

    def tomb(self, x, y, z, axis, stone, slab, shut=True, head='chiseled_deepslate'):
        """Three blocks of stone with a lid; a lid that was moved shows who is there."""
        dx, dz = (1, 0) if axis == 'x' else (0, 1)
        for i in (-1, 0, 1):
            self.put(x + dx * i, y, z + dz * i, head if i == -1 else stone)
            if shut or i != 1: self.put(x + dx * i, y + 1, z + dz * i, slab, type='bottom', waterlogged=False)
        if not shut: self.skull(x + dx, y + 1, z + dz)

    def ivy(self, share, low, high, where=lambda x, z: True, most=7):
        """What climbs down the outside of walls."""
        for (kx, ky, kz), (n, _) in list(self.S.b.items()):
            x, y, z = kx - self.S.h, ky, kz - self.S.h
            if not low < y < high or n in NATURAL or not where(x, z) or not self.S.solid(x, y, z): continue
            for s, (dx, dz) in WAY.items():
                if self.get(x + dx, y, z + dz) != 'air' or self.rng.random() > share: continue
                for i in range(int(self.rng.integers(2, most + 1))):
                    if not self.S.solid(x, y - i, z) or self.get(x + dx, y - i, z + dz) != 'air' or self.S.key(x + dx, y - i, z + dz) not in self.S.b: break
                    self.put(x + dx, y - i, z + dz, 'vine', up=False, **{q: q == BACK[s] for q in WAY})

    def glimmer(self, apart=8, colour=''):
        """What is left of the light: where nothing at all is seen, two candles on the floor along a wall. Six of light at most, so that no spawner minds."""
        def gives(n, st):
            if n.endswith('candle'): return 3 * int(st.get('candles', 1)) if st.get('lit') in (True, 'true') else 0
            if n == 'sea_pickle': return 3 + 3 * int(st.get('pickles', 1))
            return {'lantern': 15, 'soul_lantern': 10, 'shroomlight': 15, 'sea_lantern': 15, 'torch': 14, 'wall_torch': 14, 'campfire': 15, 'soul_campfire': 10, 'lava': 15, 'glow_lichen': 7, 'jack_o_lantern': 15, 'amethyst_cluster': 5,
                    'crying_obsidian': 10, 'end_rod': 14, 'glowstone': 15, 'soul_torch': 10, 'soul_wall_torch': 10, 'magma_block': 3}.get(n, 0)
        cells = {k for k in self.air if k[1] < 1}; lit = {}; todo = []
        def spread(q, v):
            todo.append((q, v))
            while todo:
                (x, y, z), v = todo.pop(0)
                if lit.get((x, y, z), 0) >= v or v <= 0: continue
                lit[x, y, z] = v
                for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    c = (x + d[0], y + d[1], z + d[2])
                    if c in cells and not self.S.solid(*c): todo.append((c, v - 1))
        for q in list(self.S.b):
            n, st = self.S.b[q][0], self.S.b[q][1]; v = gives(n, st)
            if v and q[1] < 3: spread((q[0] - self.S.h, q[1], q[2] - self.S.h), v)
        put = []
        for c in sorted(cells):
            x, y, z = c
            if lit.get(c, 0) > 1 or not self.stands(*c) or any(math.dist(c, q) < apart for q in put): continue
            near = [s for s, (dx, dz) in WAY.items() if self.wall(x + dx, y, z + dz)]
            if not 1 <= len(near) <= 2 or len(near) == 2 and abs(WAY[near[0]][0]) == abs(WAY[near[1]][0]) or any('door' in self.get(x + dx, y, z + dz) for dx, dz in WAY.values()): continue
            if self.get(*c) == 'water': self.put(x, y, z, 'sea_pickle', pickles=1, waterlogged=True)
            elif self.open(*c): self.put(x, y, z, colour + 'candle', candles=2, lit=True, waterlogged=False)
            else: continue
            spread(c, 6); put.append(c)
        print('  luzes postas no escuro:', len(put))

    def line(self, zones):
        """Cells of a zone that stand on the floor, in a fixed order."""
        return sorted(k for k, v in self.air.items() if v in zones and self.open(*k) and self.stands(*k))


def reach(S, start):
    """Where a person gets to on foot from there without breaking anything: up one block at a time, down three, through water as they like, up ladders."""
    hard = lambda q: not (S.get(*q) in SOFT or S.get(*q).endswith(('chain', 'lantern', 'banner', 'candle', 'carpet', 'vine', 'vines', 'vines_plant', 'ladder', 'roots', 'skull', 'sign', 'torch', 'rail', 'wire', 'wheat', 'fenda', 'dripstone', 'bell', '_door')) or S.get(*q) in ('snow', 'cobweb'))
    low = lambda q: S.get(*q).endswith(('_slab', '_stairs', '_bed')) or S.get(*q) in ('barrel_', 'farmland', 'dirt_path')
    wet = lambda q: S.get(*q) == 'water' or S.get(*q).endswith('ladder')
    free = lambda q: not hard(q)
    def fits(x, y, z):                                                            # feet in this cell: on a floor, on the half block in it, or held by water
        if low((x, y, z)): return free((x, y + 1, z)) and free((x, y + 2, z))
        return free((x, y, z)) and free((x, y + 1, z)) and (hard((x, y - 1, z)) or wet((x, y, z)))
    seen, todo = {start}, [start]
    while todo:
        x, y, z = todo.pop()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                q = (x + dx, y + dy, z + dz)
                if q in seen or not fits(*q): continue
                if dy == 1 and not free((x, y + 2, z)): continue
                if dy < 0 and not all(free((q[0], y + k, q[2])) for k in range(dy + 1, 2)): continue
                seen.add(q); todo.append(q)
        for dy in (1, -1):
            q = (x, y + dy, z)
            if q not in seen and (wet((x, y, z)) or wet(q)) and free(q) and free((x, y + dy + 1, z)): seen.add(q); todo.append(q)
    return seen
