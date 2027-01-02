"""The two places (torre.py, capela.py) as structures of the game: the grid of half blocks becomes whole blocks, slabs, stairs, walls and fences.
Writes src/main/resources/data/comamigos_balance/structure/guardian/<name>.nbt.   usage: python lugar.py [torre|capela|circulo|seara|poco|praca|nave]"""
import gzip
import itertools
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capela  # noqa: E402
import circulo  # noqa: E402
import lugar_detalhe  # noqa: E402
import poco  # noqa: E402
import seara  # noqa: E402
import torre  # noqa: E402
from covil_vol import MATS  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'data', 'comamigos_balance', 'structure', 'guardian')
M = 'minecraft:'
# material: whole block, family of its stairs and slab, thin piece (post), and whether it is ground (no half pieces)
WHOLE = {'dbrick': 'deepslate_bricks', 'dtile': 'deepslate_tiles', 'dcrack': 'cracked_deepslate_bricks', 'dcob': 'cobbled_deepslate', 'sbrick': 'stone_bricks', 'scrack': 'cracked_stone_bricks', 'smoss': 'mossy_stone_bricks',
         'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'tuff': 'tuff_bricks', 'black': 'polished_blackstone', 'grass': 'grass_block', 'dirt': 'coarse_dirt', 'earth': 'dirt', 'path': 'dirt_path', 'gravel': 'gravel',
         'log': 'dark_oak_wood', 'plank': 'dark_oak_planks', 'iron': 'polished_blackstone_bricks', 'coal': 'blackstone', 'wool': 'red_terracotta', 'lava': 'shroomlight', 'copper': 'waxed_oxidized_cut_copper', 'podzol': 'podzol',
         'mud': 'mud', 'mudb': 'mud_bricks', 'moss': 'moss_block', 'spruce': 'spruce_planks', 'leaf': 'mangrove_roots'}
FAMILY = {'dbrick': 'deepslate_brick', 'dtile': 'deepslate_tile', 'dcrack': 'deepslate_brick', 'dcob': 'cobbled_deepslate', 'sbrick': 'stone_brick', 'scrack': 'stone_brick', 'smoss': 'mossy_stone_brick', 'cob': 'cobblestone',
          'cobm': 'mossy_cobblestone', 'tuff': 'tuff_brick', 'black': 'polished_blackstone', 'plank': 'dark_oak', 'iron': 'polished_blackstone_brick', 'coal': 'blackstone', 'copper': 'waxed_oxidized_cut_copper', 'mudb': 'mud_brick', 'spruce': 'spruce'}
TOLD = {'campfire': 'campfire', 'barrel': 'barrel', 'decorated_pot': 'decorated_pot', 'skeleton_skull': 'skull', 'lectern': 'lectern'}
GROUND = {'grass', 'dirt', 'earth', 'path', 'gravel', 'podzol', 'mud', 'moss'}
WALLS = {'plank': 'dark_oak_fence', 'spruce': 'spruce_fence', 'copper': None}

# shapes of half blocks: octants [x][y][z]
SHAPES = []
def shape(f, kind, **state): SHAPES.append((np.array([[[bool(f(x, y, z)) for z in (0, 1)] for y in (0, 1)] for x in (0, 1)]).reshape(8), kind, state))
shape(lambda x, y, z: True, 'whole'); shape(lambda x, y, z: y == 0, 'slab', type='bottom'); shape(lambda x, y, z: y == 1, 'slab', type='top')
SIDE = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}; LEFT = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}; RIGHT = {v: k for k, v in LEFT.items()}
def on(side, x, z): dx, dz = SIDE[side]; return (x * 2 - 1) * dx + (z * 2 - 1) * dz > 0
for half, low in (('bottom', 0), ('top', 1)):
    for f in SIDE:
        shape(lambda x, y, z: y == low or on(f, x, z), 'stairs', facing=f, half=half, shape='straight')
        shape(lambda x, y, z: y == low or (on(f, x, z) and on(LEFT[f], x, z)), 'stairs', facing=f, half=half, shape='outer_left')
        shape(lambda x, y, z: y == low or (on(f, x, z) or on(LEFT[f], x, z)), 'stairs', facing=f, half=half, shape='inner_left')
MASKS = np.array([s[0] for s in SHAPES])


def nbt(v):
    """(kind, bytes) of a value: dict, list, str, int, float."""
    if isinstance(v, dict): return 10, b''.join((lambda k, b: bytes([k]) + text(n) + b)(*nbt(x)) for n, x in v.items()) + b'\0'
    if isinstance(v, list):
        items = [nbt(x) for x in v]; return 9, bytes([items[0][0] if items else 0]) + struct.pack('>i', len(items)) + b''.join(b for _, b in items)
    if isinstance(v, str): return 8, text(v)
    if isinstance(v, bool): return 1, bytes([v])
    return 3, struct.pack('>i', v)
def text(s): b = s.encode('utf8'); return struct.pack('>H', len(b)) + b


def build(name):
    mod = capela if name == 'capela' else torre
    mod.use(); drowned = name == 'capela'
    v = mod.chapel(live=False) if drowned else mod.tower(live=False)
    m = v.m; w, h = v.wide, v.high; names = list(MATS)
    cells = m.reshape(w, 2, h, 2, w, 2).transpose(0, 2, 4, 1, 3, 5).reshape(w, h, w, 8)
    full = cells > 0; half = w // 2; blocks = {}
    water = int(np.ceil(capela.WATER)) if drowned else 0                          # layers under water
    xs = np.arange(w) - half + 0.5; X, Z = np.meshgrid(xs, xs, indexing='ij'); far = np.hypot(X, Z)
    count = full.sum(3); hang = []; rng = np.random.default_rng(11)
    for x, y, z in zip(*np.nonzero(count)):
        c = cells[x, y, z]; ids, n = np.unique(c[c > 0], return_counts=True); mat = names[ids[n.argmax()]]; k = count[x, y, z]; f = full[x, y, z]; wet = y < water
        above = y + 1 < h and count[x, y + 1, z] > 0
        if mat == 'moss' and drowned and y > 7 and not any(names[q] in ('dtile', 'dbrick', 'spruce', 'plank') for q in np.unique(cells[max(0, x - 1):x + 2, y - 1:y + 2, max(0, z - 1):z + 2])):
            hang.append((x, y, z)); continue
        if mat in GROUND:
            if k < 4 and y > 0: continue
            if y > 0 and y < 9 and (drowned and abs(X[x, z]) < 4.6 and -19 < Z[x, z] < 11 or not drowned and far[x, z] < 6.9):   # indoors somebody laid a floor
                blocks[x, y, z] = ((('stone_bricks', 'mossy_stone_bricks', 'mossy_cobblestone', 'cracked_stone_bricks', 'mud') if drowned else ('deepslate_tiles', 'cobbled_deepslate', 'cracked_deepslate_bricks', 'deepslate_tiles', 'coarse_dirt'))[int(rng.integers(5))], {}); continue
            b = WHOLE[mat]; st = {}
            if b in ('grass_block', 'podzol', 'dirt_path') and (above and count[x, y + 1, z] >= 4 or wet and not drowned): b = 'dirt'
            if b in ('grass_block', 'podzol'): st = {'snowy': 'false'}
            if b == 'grass_block' and y + 1 < water: b, st = 'mud', {}
            blocks[x, y, z] = (b, st); continue
        if mat == 'log':
            if k >= 3: blocks[x, y, z] = (WHOLE[mat], {'axis': 'y'})
            elif k == 2: blocks[x, y, z] = ('dark_oak_fence', {'waterlogged': str(bool(wet)).lower()})
            continue
        if mat == 'leaf': blocks[x, y, z] = ('mangrove_roots', {'waterlogged': str(bool(wet)).lower()}); continue
        if mat == 'wool':
            if k >= 2: blocks[x, y, z] = ('red_terracotta', {})
            continue
        if mat == 'lava':
            if drowned: blocks[x, y, z] = ('candle', {'candles': str(1 + (x + z) % 3), 'lit': 'true', 'waterlogged': 'false'})
            elif k >= 3: blocks[x, y, z] = ('shroomlight', {})
            continue
        if k >= 7: blocks[x, y, z] = (WHOLE[mat], {}); continue
        miss = (MASKS & ~f).sum(1) * 0.9 + (~MASKS & f).sum(1); best = int(miss.argmin())
        if miss[best] > k * 0.95 and k <= 2 or k == 1:                             # a crumb: a post, if it stands on something
            fam = FAMILY[mat]
            if y > 0 and count[x, y - 1, z] >= 4 and fam not in ('dark_oak', 'spruce', 'waxed_oxidized_cut_copper') and k >= 2: blocks[x, y, z] = (fam + '_wall', {'up': 'true', 'waterlogged': str(bool(wet)).lower()})
            continue
        _, kind, st = SHAPES[best]
        if kind == 'whole': blocks[x, y, z] = (WHOLE[mat], {})
        else: blocks[x, y, z] = (FAMILY[mat] + '_' + kind, {**st, 'waterlogged': str(bool(wet and not (kind == 'slab' and False))).lower()})
    for (x, y, z) in sorted(hang, key=lambda p: -p[1]):                           # old man's beard, from the wood down
        up = blocks.get((x, y + 1, z), ('',))[0]
        if (x, y, z) not in blocks and up in ('dark_oak_wood', 'cave_vines_plant'): blocks[x, y, z] = ('cave_vines_plant', {'berries': 'false'})
    for (x, y, z), (b, _) in list(blocks.items()):
        if b == 'cave_vines_plant' and (x, y - 1, z) not in blocks: blocks[x, y, z] = ('cave_vines', {'age': '25', 'berries': 'false'})
        if b == 'dark_oak_fence' and not any((x + i, y + j, z + k) in blocks for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): del blocks[x, y, z]
    if drowned:                                                                  # where he fights the water reaches the knee, no more
        for x, z in zip(*np.nonzero(((X / 16) ** 2 + ((Z - 23) / 13) ** 2 < 1) & (Z > 11.5))):
            for y in (0, 1):
                if blocks.get((x, y, z), ('water',))[0] == 'water': blocks[x, y, z] = ('mud', {})
    else:                                                                        # the last flame smokes: it is seen from far
        tops = {}
        for (x, y, z), (b, _) in blocks.items():
            if b == 'shroomlight': tops[x, z] = max(y, tops.get((x, z), 0))
        for (x, z), y in tops.items():
            if (x, y + 1, z) not in blocks: blocks[x, y + 1, z] = ('campfire', {'facing': 'north', 'lit': 'true', 'signal_fire': 'true', 'waterlogged': 'false'}) if y == max(tops.values()) or (x + z) % 3 == 0 else ('air', {})
    # what is taken from the land: the air over the ground he fights on, the water of the marsh, and nothing beyond the edge
    land = mod.land(np.floor(X) + 0.5, np.floor(Z) + 0.5); edge = half - 2.5 + 1.6 * np.sin(np.arctan2(X, Z) * 7) * np.cos(np.arctan2(X, Z) * 4)
    for x, z in itertools.product(range(w), range(w)):
        out = far[x, z] > edge[x, z]; g = max([y for y in range(h) if (x, y, z) in blocks and y < 8], default=0)
        if out:
            for y in range(h):
                b = blocks.get((x, y, z))
                if b and (b[0] in {WHOLE[k] for k in GROUND} or b[0] == 'dirt'): del blocks[x, y, z]
            continue
        for y in range(0, water): blocks.setdefault((x, y, z), ('water', {'level': '0'}))
        for y in range(max(water, 1), max(water, int(land[x, z])) + 9): blocks.setdefault((x, y, z), ('air', {}))
        if far[x, z] < 9 and not drowned:
            for y in range(6, h): blocks.setdefault((x, y, z), ('air', {}))
    site = lugar_detalhe.Site(blocks, half, water, 5)
    (lugar_detalhe.capela if drowned else lugar_detalhe.torre)(site, mod.way if drowned else mod.road)
    solid = set(blocks)
    for (x, y, z), (b, st) in list(blocks.items()):                               # candles need a floor; fences hold hands
        if b == 'candle' and (x, y - 1, z) not in solid: del blocks[x, y, z]
        if b == 'dark_oak_fence' or b.endswith('_wall'):
            for s, (dx, dz) in SIDE.items():
                o = blocks.get((x + dx, y, z + dz)); join = o is not None and not (o[0] in lugar_detalhe.SOFT or o[0].endswith(('_slab', '_stairs', 'roots', 'lantern', 'chain', 'banner', 'skull', 'pot', 'vine', 'vines', 'vines_plant', 'lectern', 'rod')) or b == 'dark_oak_fence' and o[0].endswith('_wall') or b.endswith('_wall') and o[0].endswith('_fence'))
                st[s] = ('low' if join else 'none') if b.endswith('_wall') else str(join).lower()
    # where he waits
    zs = 18 if not drowned else 21; xo = float(mod.road(np.array(float(zs))) if not drowned else mod.way(np.array(float(zs)))); x = int(np.floor(xo)) + half; z = zs + half
    top = max(y for y in range(8) if (x, y, z) in blocks and blocks[x, y, z][0] not in lugar_detalhe.SOFT)
    seat = 'comamigos_balance:assento_' + ('sineiro' if drowned else 'cavaleiro'); blocks[x, top, z] = (seat, {'facing': 'south'})
    for dx, dy, dz in itertools.product(range(-2, 3), range(1, 6), range(-3, 4)):
        q = (x + dx, top + dy, z + dz)
        if blocks.get(q, ('',))[0] not in ('air', 'water', ''): blocks[q] = ('water', {'level': '0'}) if top + dy < water else ('air', {})
    extra = {(x, top, z): {'id': 'comamigos_balance:assento'}}
    # what those who climb (or dive) find
    spot = ((half, None, half + 5) if drowned else (half + 4, None, half - 4)); cx, _, cz = spot
    cy = max(y for y in range(9) if (cx, y, cz) in blocks and blocks[cx, y, cz][0] not in lugar_detalhe.SOFT) + 1
    blocks[cx, cy, cz] = ('chest', {'facing': 'south', 'type': 'single', 'waterlogged': str(cy < water).lower()}); extra[cx, cy, cz] = {'id': M + 'chest', 'LootTable': 'comamigos_balance:chests/' + name}
    write(name, blocks, extra, w, (int(half + np.floor(xo)), top, zs + half))


def write(name, blocks, extra, w, seat):
    palette, index, rows = [], {}, []
    for (x, y, z), (b, st) in sorted(blocks.items(), key=lambda e: (e[0][1], e[0][0], e[0][2])):
        key = (b, tuple(sorted(st.items())))
        if key not in index: index[key] = len(palette); palette.append({'Name': b if ':' in b else M + b, **({'Properties': st} if st else {})})
        row = {'pos': [int(x), int(y), int(z)], 'state': index[key]}
        if (x, y, z) in extra: row['nbt'] = extra[x, y, z]
        elif b in TOLD: row['nbt'] = {'id': M + TOLD[b]}
        elif b.endswith('_banner'): row['nbt'] = {'id': M + 'banner'}
        rows.append(row)
    high = 1 + max(p[1] for p in blocks)
    data = {'DataVersion': 3955, 'size': [w, high, w], 'palette': palette, 'blocks': rows, 'entities': []}
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, name + '.nbt')
    with open(f, 'wb') as o: o.write(gzip.compress(b'\x0a\0\0' + nbt(data)[1], 9, mtime=0))
    kinds = {}
    for b, _ in blocks.values(): kinds[b] = kinds.get(b, 0) + 1
    print(name, (w, high, w), 'blocks', len(rows), 'palette', len(palette), 'KB', os.path.getsize(f) >> 10, 'seat', seat); print(sorted(kinds.items(), key=lambda e: -e[1]))


SNOWY = {'snow': 'snow_block', 'pack': 'packed_ice', 'ice': 'blue_ice', 'stone': 'stone', 'andes': 'andesite', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'tuff': 'tuff', 'deep': 'cobbled_deepslate', 'dirt': 'coarse_dirt',
         'gravel': 'gravel', 'log': 'spruce_wood', 'dark': 'dark_oak_wood', 'plank': 'spruce_planks', 'leaf': 'spruce_leaves', 'wool': 'red_wool', 'hay': 'hay_block', 'lava': 'soul_lantern', 'bone': 'bone_block'}
KIN = {'stone': 'stone', 'andes': 'andesite', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'tuff': 'tuff', 'deep': 'cobbled_deepslate', 'plank': 'spruce'}


def ring():
    """The Ring of Names: stones, the pole of spring, ropes of ribbons and those who knelt. No water, no house: snow over everything."""
    steep = circulo.land; circulo.land = lambda x, z: 1.5 + (steep(x, z) - 1.5) * (1 - np.clip((np.hypot(x, z) - 29) / 7, 0, 1))      # the rim comes down to the land around
    circulo.use(); v = circulo.ring(live=False); w, h = v.wide, v.high; names = list(MATS); half = w // 2
    cells = v.m.reshape(w, 2, h, 2, w, 2).transpose(0, 2, 4, 1, 3, 5).reshape(w, h, w, 8); full = cells > 0; count = full.sum(3); blocks = {}
    xs = np.arange(w) - half + 0.5; X, Z = np.meshgrid(xs, xs, indexing='ij'); far = np.hypot(X, Z); land = circulo.land(X, Z)
    soft = {names.index(k) for k in ('snow', 'pack', 'gravel', 'dirt')}
    for x, y, z in zip(*np.nonzero(count)):
        c = cells[x, y, z]; f = full[x, y, z]; k = int(count[x, y, z]); ids, n = np.unique(c[c > 0], return_counts=True); mat = names[ids[n.argmax()]]; ground = y < land[x, z]
        if set(ids.tolist()) <= soft:
            if ground and k >= 4: blocks[x, y, z] = (SNOWY[mat], {})
            elif (x, y - 1, z) in blocks: blocks[x, y, z] = ('snow', {'layers': str(4 if ground else 1 + (x * 7 + z * 3) % 3)})
            continue
        hard = [(n[i], names[q]) for i, q in enumerate(ids) if q not in soft]; mat = max(hard)[1]; f = f & ~np.isin(c, list(soft)); k = int(f.sum())
        if mat in ('dark', 'log'):
            if mat == 'log' and k >= 3: blocks[x, y, z] = ('spruce_log', {'axis': 'y'})
            elif mat == 'log' and k or k >= 1 and y > 5: blocks[x, y, z] = (('spruce' if mat == 'log' else 'dark_oak') + '_fence', {'waterlogged': 'false'})
            elif k: blocks[x, y, z] = ('dark_oak_fence', {'waterlogged': 'false'})
        elif mat == 'wool': blocks[x, y, z] = ('red_wool', {}) if k >= 4 else ('red_wool', {'ribbon': '1'})
        elif mat == 'lava': blocks[x, y, z] = ('soul_lantern', {'hanging': 'false', 'waterlogged': 'false'})
        elif mat in ('hay', 'bone'): blocks[x, y, z] = (SNOWY[mat], {'axis': 'y'})
        elif k >= 7: blocks[x, y, z] = (SNOWY[mat], {})
        elif k >= 2:
            miss = (MASKS & ~f).sum(1) * 0.9 + (~MASKS & f).sum(1); best = int(miss.argmin()); _, kind, st = SHAPES[best]
            if miss[best] > k * 0.95 and k <= 2: continue
            blocks[x, y, z] = (SNOWY[mat], {}) if kind == 'whole' else (KIN[mat] + '_' + kind, {**st, 'waterlogged': 'false'})
    edge = half - 2.5 + 1.6 * np.sin(np.arctan2(X, Z) * 7) * np.cos(np.arctan2(X, Z) * 4)
    for x, z in itertools.product(range(w), range(w)):
        if far[x, z] > edge[x, z]:
            for y in range(h): blocks.pop((x, y, z), None)
            continue
        for y in range(1, int(land[x, z]) + (26 if far[x, z] < 22 else 9)): blocks.setdefault((x, y, z), ('air', {}))
    site = lugar_detalhe.Site(blocks, half, 0, 5); lugar_detalhe.circulo(site)
    for (x, y, z), (b, st) in list(blocks.items()):                               # snow lies only on what can hold it
        if b == 'snow' and blocks.get((x, y - 1, z), ('air',))[0].endswith(('air', 'snow', 'ice', '_fence', '_wall', '_slab', '_stairs', 'lantern', 'chain', 'banner')): blocks[x, y, z] = ('air', {})
    fences(blocks)
    x, z = half, half - 1; top = max(y for y in range(8) if blocks.get((x, y, z), ('air',))[0] not in lugar_detalhe.SOFT | {'snow'}); blocks[x, top, z] = ('comamigos_balance:assento_coroado', {'facing': 'south'})
    for dx, dy, dz in itertools.product(range(-3, 4), range(1, 8), range(-5, 6)): blocks[x + dx, top + dy, z + dz] = ('air', {})
    extra = {(x, top, z): {'id': 'comamigos_balance:assento'}}
    cx, cz = half, half - 15; cy = max(y for y in range(8) if blocks.get((cx, y, cz), ('air',))[0] not in lugar_detalhe.SOFT | {'snow'}) + 1   # behind the table, under the gate
    blocks[cx, cy, cz] = ('chest', {'facing': 'south', 'type': 'single', 'waterlogged': 'false'}); extra[cx, cy, cz] = {'id': M + 'chest', 'LootTable': 'comamigos_balance:chests/circulo'}; blocks[cx, cy + 1, cz] = ('air', {})
    write('circulo', blocks, extra, w, (x, top, z))


def halves(v):
    """The sculpture by whole blocks: what each of its eight halves is made of, and which are there."""
    w, h = v.wide, v.high; cells = v.m.reshape(w, 2, h, 2, w, 2).transpose(0, 2, 4, 1, 3, 5).reshape(w, h, w, 8); xs = np.arange(w) - w // 2 + 0.5
    return cells, cells > 0, *np.meshgrid(xs, xs, indexing='ij')


def piece(f, k, whole, kin, only_slab=False):
    """The block of the game nearest to these halves, or nothing."""
    if k >= 7: return whole, {}
    if k < 2 or kin is None: return (whole, {}) if k >= 4 else None
    some = np.arange(3) if only_slab else np.arange(len(SHAPES)); miss = (MASKS[some] & ~f).sum(1) * 0.9 + (~MASKS[some] & f).sum(1); best = int(miss.argmin())
    if miss[best] > k * 0.95 and k <= 2: return None
    _, kind, st = SHAPES[best]
    return (whole, {}) if kind == 'whole' else (kin + '_' + kind, {**st, 'waterlogged': 'false'})


def settle(blocks, half, land, air):
    """Nothing beyond the round edge; the air over the ground is taken from the land."""
    w = half * 2; xs = np.arange(w) - half + 0.5; X, Z = np.meshgrid(xs, xs, indexing='ij'); far = np.hypot(X, Z); edge = half - 2.5 + 1.6 * np.sin(np.arctan2(X, Z) * 7) * np.cos(np.arctan2(X, Z) * 4)
    for x, z in itertools.product(range(w), range(w)):
        if far[x, z] > edge[x, z]:
            for y in range(64): blocks.pop((x, y, z), None)
            continue
        for y in range(1, int(land[x, z]) + (air if far[x, z] < half - 12 else 9)): blocks.setdefault((x, y, z), ('air', {}))


def ends(name, blocks, half, seat, clear, chest):
    """Where he waits, and what is found behind him."""
    x, z = half, half - 1; top = 1; blocks[x, top, z] = ('comamigos_balance:assento_' + seat, {'facing': 'south'})
    for dx, dy, dz in itertools.product(range(-clear[0], clear[0] + 1), range(1, clear[1]), range(-clear[2], clear[2] + 1)): blocks[x + dx, top + dy, z + dz] = ('air', {})
    cx, cz = half + chest[0], half + chest[1]; cy = max(y for y in range(9) if blocks.get((cx, y, cz), ('air',))[0] not in lugar_detalhe.SOFT | {'wheat'}) + 1
    blocks[cx, cy, cz] = ('chest', {'facing': 'south', 'type': 'single', 'waterlogged': 'false'}); blocks[cx, cy + 1, cz] = ('air', {})
    extra = {(x, top, z): {'id': 'comamigos_balance:assento'}, (cx, cy, cz): {'id': M + 'chest', 'LootTable': 'comamigos_balance:chests/' + name}}
    return extra, (x, top, z)


FIELD = {'grass': 'grass_block', 'dirt': 'coarse_dirt', 'farm': 'farmland', 'path': 'dirt_path', 'podzol': 'podzol', 'hay': 'hay_block', 'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'stone': 'stone_bricks', 'scrack': 'cracked_stone_bricks',
         'plank': 'spruce_planks', 'dark': 'dark_oak_planks', 'roof': 'dark_oak_planks', 'log': 'stripped_oak_log', 'bark': 'oak_log', 'pumpkin': 'carved_pumpkin', 'bone': 'bone_block'}
FIELD_KIN = {'cob': 'cobblestone', 'cobm': 'mossy_cobblestone', 'stone': 'stone_brick', 'scrack': 'stone_brick', 'plank': 'spruce', 'dark': 'dark_oak', 'roof': 'dark_oak'}


def harvest():
    """The Harvest Nobody Reaped: wheat that stands, the circle he walked, the mill, the table."""
    steep = seara.land; seara.land = lambda x, z: 1.5 + (steep(x, z) - 1.5) * (1 - np.clip((np.hypot(x, z) - 25) / 7, 0, 1))
    seara.use(); v = seara.place(); w, half, names = v.wide, v.wide // 2, list(MATS); cells, full, X, Z = halves(v); land = seara.half(seara.land(X, Z)); blocks = {}; rng = np.random.default_rng(17)
    earth = {'grass', 'dirt', 'farm', 'path', 'podzol'}
    for x, y, z in zip(*np.nonzero(full.sum(3))):
        c = cells[x, y, z]; f = full[x, y, z]; ids, n = np.unique(c[f], return_counts=True); mat = names[ids[n.argmax()]]; k = int(f.sum())
        if mat in earth:
            if y >= land[x, z] or k < 4: continue
            blocks[x, y, z] = ('dirt' if y + 1 < land[x, z] else 'grass_block' if mat == 'farm' and np.hypot(X[x, z], Z[x, z]) > 30.5 else FIELD[mat], {}); continue
        if y < land[x, z]: blocks[x, y, z] = ('coarse_dirt', {}); continue                          # feet of walls and posts, under the ground
        if any(abs(X[x, z] - a) < 2.6 and abs(Z[x, z] - b) < 2.1 for a, b in lugar_detalhe.CROSSES) or abs(X[x, z] - 12.5) < 3.6 and abs(Z[x, z] + 6.5) < 7.6: continue      # the crosses and the supper are laid by hand
        hard = [(n[i], names[q]) for i, q in enumerate(ids) if names[q] not in earth]; mat = max(hard)[1]; f = f & np.isin(c, [names.index(m) for _, m in hard]); k = int(f.sum())
        sail = Z[x, z] > seara.MILL[1] + 4 and y > 6 and abs(X[x, z] - seara.MILL[0]) < 16 and Z[x, z] < -8
        if sail and any(m == 'cloth' and q > 1 for q, m in hard): blocks[x, y, z] = ('spruce_trapdoor', {'facing': 'south', 'half': 'bottom', 'open': 'true', 'powered': 'false', 'waterlogged': 'false'})
        elif mat in ('cloth', 'wool'): continue
        elif mat == 'lava': blocks[x, y, z] = ('jack_o_lantern', {'facing': 'south'}) if y > 6 else ('air', {})
        elif mat == 'iron': blocks[x, y, z] = ('iron_bars', {'waterlogged': 'false'})
        elif mat == 'pumpkin': blocks[x, y, z] = ('carved_pumpkin', {'facing': ('south', 'east', 'west')[int(rng.integers(3))]})
        elif mat in ('log', 'bark') or mat == 'dark' and k <= 4 and abs(X[x, z] - 12.5) > 4:
            if k >= 6: blocks[x, y, z] = (FIELD[mat], {} if mat == 'dark' else {'axis': 'y'})
            elif k >= 1: blocks[x, y, z] = ('dark_oak_fence' if mat == 'dark' else 'oak_fence', {'waterlogged': 'false'})
        elif mat in ('hay', 'bone'):
            if k >= 3: blocks[x, y, z] = (FIELD[mat], {'axis': 'y'})
        else:
            b = piece(f, k, FIELD[mat], FIELD_KIN.get(mat))
            if b: blocks[x, y, z] = b
    settle(blocks, half, land, 22)
    S = lugar_detalhe.Site(blocks, half, 0, 5); lugar_detalhe.seara(S, seara)
    extra, seat = ends('seara', blocks, half, 'seara', (2, 9, 2), (-13, -19))
    for (x, y, z), (b, st) in list(blocks.items()):                               # tilled earth and trodden paths do not lie under things
        over = blocks.get((x, y + 1, z), ('air',))[0]
        if b in ('farmland', 'dirt_path', 'grass_block', 'podzol') and over not in lugar_detalhe.SOFT | {'wheat', 'chest'} and not over.endswith(('_fence', 'lantern', 'skull', 'pot', '_wall')): blocks[x, y, z] = ('dirt', {})
        elif b == 'farmland': blocks[x, y, z] = (b, {'moisture': '0'})
        elif b in ('grass_block', 'podzol'): blocks[x, y, z] = (b, {'snowy': 'false'})
        if b == 'wheat' and blocks.get((x, y - 1, z), ('',))[0] != 'farmland': blocks[x, y, z] = ('air', {})
    fences(blocks); write('seara', blocks, extra, w, seat)


WELL = {'sand': 'sand', 'sandst': 'smooth_sandstone', 'giant': 'smooth_sandstone', 'cut': 'cut_sandstone', 'stone': 'sandstone', 'chis': 'chiseled_sandstone', 'base': 'sandstone', 'mud': 'packed_mud', 'mudb': 'mud_bricks', 'crack': 'brown_terracotta',
        'salt': 'bone_block', 'blued': 'blue_terracotta', 'gold': 'waxed_cut_copper', 'wood': 'stripped_dark_oak_log', 'dark': 'black_terracotta', 'jar': 'terracotta', 'blue': 'blue_wool'}
WELL_KIN = {'sandst': 'smooth_sandstone', 'giant': 'smooth_sandstone', 'cut': 'sandstone', 'stone': 'sandstone', 'chis': 'sandstone', 'base': 'sandstone', 'mudb': 'mud_brick', 'gold': 'waxed_cut_copper'}


def well():
    """The Well at the End of the Road: a dry bed with steps, the giant, the channel, the jars."""
    steep = poco.land; poco.land = lambda x, z: 1.5 + (steep(x, z) - 1.5) * (1 - np.clip((np.hypot(x, z) - 31) / 8, 0, 1))
    poco.use(); v = poco.place(); posts = [(-6, 17, 7), (5, 17, 6), (-8, 25, 7), (4, 26, 3), (-10, 32, 6), (1, 33, 7)]; w, half, names = v.wide, v.wide // 2, list(MATS); cells, full, X, Z = halves(v); land = poco.half(poco.land(X, Z)); far = np.hypot(X, Z); blocks = {}
    ground = {'sand', 'mud', 'mudb', 'crack', 'salt'}
    for x, y, z in zip(*np.nonzero(full.sum(3))):
        c = cells[x, y, z]; f = full[x, y, z]; ids, n = np.unique(c[f], return_counts=True); mat = names[ids[n.argmax()]]; k = int(f.sum())
        if y < land[x, z] and mat in ground | {'cut', 'stone', 'sandst'} and not (y >= 2 and far[x, z] < 21.5 and mat != 'sand'):
            if k >= 4: blocks[x, y, z] = (('sandstone' if y == 0 else 'sand') if mat == 'sand' else WELL[mat], {'axis': 'y'} if mat == 'salt' else {})
            continue
        if mat == 'sand':
            if k >= 4: blocks[x, y, z] = ('sand', {})
        elif mat in ('blue', 'wood') or y >= land[x, z] and any(abs(X[x, z] - a - .5) < 2.1 and abs(Z[x, z] - b - .5) < 2.1 for a, b, _ in posts): continue       # the posts are set by hand
        elif mat in ('jar', 'blued', 'gold') and y > 7 and Z[x, z] > -21: continue                     # the jar is turned below, block by block
        else:
            b = piece(f, k, WELL[mat], WELL_KIN.get(mat))
            if b: blocks[x, y, z] = b
    a, b = np.array((.5, 16.5, -18.5)), np.array((-.5, 11.0, -11.0)); ax = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a)
    for x, y, z in itertools.product(range(-6, 7), range(6, 23), range(-25, -6)):
        q = np.array((x + .5, y + .5, z + .5)) - a; s = float(q @ ax); d = float(np.sqrt(max(0, q @ q - s * s)))
        R = 3.6 * np.sqrt(max(0, 1 - ((s - 2.4) / 4.3) ** 2)) if s < 5.6 else 0
        if 4.6 < s < L: R = max(R, 1.75)
        if L - 1.1 < s < L + .3: R = 2.5
        if d >= R or s < -1.8: continue
        blocks[x + half, y, z + half] = ('black_terracotta' if s > L - 1.2 and d < 1.25 else 'blue_terracotta' if 1.9 < s < 2.9 else 'waxed_cut_copper' if 3.6 < s < 4.3 else 'terracotta', {})
    settle(blocks, half, land, 30)
    for (x, y, z), (b, st) in list(blocks.items()):                               # sand lies only on what holds it
        if b == 'sand' and y and blocks.get((x, y - 1, z), ('air',))[0] in ('air', ''): blocks[x, y, z] = ('sandstone', {})
    for x, z in zip(*np.nonzero((far > 14.9) & (far < 18.6))):                     # a kerb all round, so that the water that comes back stays
        if blocks.get((x, 2, z), ('air',))[0] == 'air' and np.hypot(x - half, z - half + 1) > 15.2: blocks[x, 2, z] = ('cut_sandstone_slab', {'type': 'bottom', 'waterlogged': 'false'})
    S = lugar_detalhe.Site(blocks, half, 0, 5); pots = lugar_detalhe.poco(S, posts)
    extra, seat = ends('poco', blocks, half, 'rei', (4, 10, 5), (0, -14))
    for i, q in enumerate(pots):
        if blocks.get(q, ('',))[0] == 'decorated_pot' and i % 9 == 4: extra[q] = {'id': M + 'decorated_pot', 'LootTable': 'comamigos_balance:chests/jarros'}
    fences(blocks); write('poco', blocks, extra, w, seat)


RUIN = {**{k: WHOLE[k] for k in ('sbrick', 'scrack', 'smoss', 'cob', 'tuff', 'grass', 'gravel', 'plank', 'podzol', 'deep') if k in WHOLE}, 'dirt': 'coarse_dirt', 'black2': 'blackstone', 'deep': 'cobbled_deepslate', 'black': 'polished_blackstone', 'pbrick': 'polished_blackstone_bricks',
        'pcrack': 'cracked_polished_blackstone_bricks', 'gild': 'gilded_blackstone', 'candle': 'shroomlight', 'wool': 'nether_wart_block', 'iron': 'blackstone', 'coal': 'blackstone'}
RUIN_KIN = {**FAMILY, 'black2': 'blackstone', 'deep': 'cobbled_deepslate', 'pbrick': 'polished_blackstone_brick', 'pcrack': 'polished_blackstone_brick', 'gild': None, 'candle': None, 'wool': None, 'iron': 'blackstone', 'coal': None}


def carved(v, land, skip=lambda x, y, z, mat, k: None):
    """Any of the last two places by whole blocks; skip may answer with a block of its own, or with False to leave it out."""
    names, (cells, full, X, Z), blocks, earth = list(MATS), halves(v), {}, {'grass', 'dirt', 'gravel', 'podzol'}
    for x, y, z in zip(*np.nonzero(full.sum(3))):
        c, f = cells[x, y, z], full[x, y, z]; ids, n = np.unique(c[f], return_counts=True); mat = names[ids[n.argmax()]]; k = int(f.sum()); own = skip(X[x, z], y, Z[x, z], mat, k)
        if own is False: continue
        if own: blocks[x, y, z] = own; continue
        if mat in earth:
            if k >= 4: blocks[x, y, z] = ('dirt' if y + 1 < land[x, z] else RUIN[mat], {})
            continue
        b = piece(f, k, RUIN[mat], RUIN_KIN.get(mat), only_slab=y < land[x, z] + .5)
        if b: blocks[x, y, z] = b
    return blocks, X, Z


def square():
    """What is left of the city he fell on: a square that gave way under two feet, and the walls that were round it."""
    import fim
    steep = fim.skyland; fim.skyland = lambda x, z: 2.0 + (steep(x, z) - 2.0) * (1 - np.clip((np.hypot(x, z) - 30) / 6, 0, 1))
    fim.use(); v, _ = fim.city(); w, half = v.wide, v.wide // 2; xs = np.arange(w) - half + .5; land = fim.half(fim.skyland(*np.meshgrid(xs, xs, indexing='ij')))
    blocks, X, Z = carved(v, land); settle(blocks, half, land, 30); S = lugar_detalhe.Site(blocks, half, 0, 23); r = S.rng
    for _ in range(420):                                                          # nobody has walked here for an age
        a, d = r.uniform(0, 6.283), r.uniform(9, 40); x, z = d * math.sin(a), d * math.cos(a); y = S.top(x, z, 34); under = S.get(x, y - 1, z)
        if under in ('grass_block', 'podzol') and S.get(x, y, z) == 'air': S.put(x, y, z, 'short_grass' if r.random() < .7 else 'fern')
        elif y > 5 and S.solid(x, y - 1, z) and S.get(x, y, z) == 'air': S.put(x, y, z, 'moss_carpet')
    for i in range(7):                                                            # where it dragged its chains: they are still there, and they are as thick as a man
        a = i * 6.283 / 7 + .3
        for d in np.arange(5.5, 12.5, 1.0):
            x, z = d * math.sin(a), d * math.cos(a); y = S.top(x, z, 6)
            if S.solid(x, y - 1, z) and S.get(x, y, z) == 'air' and r.random() < .8: S.put(x, y, z, 'chain', axis='x' if abs(math.sin(a)) > .7 else 'z', waterlogged=False)
    for x, z in ((-7, 27), (8, 27), (-21, 2), (21, -4)): S.post(x, z, 'cobblestone_wall', 3, 'soul_lantern')
    extra, seat = ends('praca', blocks, half, 'atlante', (3, 14, 3), (-24, -12))
    for (x, y, z), (b, st) in list(blocks.items()):
        if b in ('grass_block', 'podzol'): blocks[x, y, z] = (b, {'snowy': 'false'}) if blocks.get((x, y + 1, z), ('air',))[0] in lugar_detalhe.SOFT or blocks[x, y + 1, z][0].endswith(('_wall', 'chest')) else ('dirt', {})
    for x, z in itertools.product(range(w), range(w)):                             # where he fights no tree takes root: moss lies over the earth
        if math.hypot(x - half + .5, z - half + .5) > 35: continue
        for y in range(30, 0, -1):
            n = blocks.get((x, y, z), ('air',))[0]
            if n == 'air' or n in lugar_detalhe.SOFT: continue
            if n in ('grass_block', 'podzol', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block'):
                up = blocks.get((x, y + 1, z), ('air',))[0]
                if up == 'air' or up in ('short_grass', 'fern', 'moss_carpet'): blocks[x, y + 1, z] = ('moss_carpet', {})
                else: blocks[x, y, z] = ('mossy_cobblestone', {})
                if n in ('dirt', 'coarse_dirt') and r.random() < .5: blocks[x, y, z] = ('mossy_cobblestone', {}); blocks[x, y + 1, z] = ('air', {}) if up in ('air', 'short_grass', 'fern') else blocks[x, y + 1, z]
            break
    fences(blocks); write('praca', blocks, extra, w, seat)


def nave():
    """Where the hearts are made: it stands in no land at all, so it has walls, and a door that is a crack."""
    import fim
    fim.use(); v = fim.hall(); w, half, high = v.wide, v.wide // 2, v.high; land = np.full((w, w), 2.0)

    def own(x, y, z, mat, k):
        if mat == 'coal' and y > 3: return ('chain', {'axis': 'y', 'waterlogged': 'false'}) if k >= 1 else False
        if mat == 'iron' and z < -34: return ('iron_bars', {'waterlogged': 'false'}) if k >= 1 else False
        if mat == 'candle' and y > 2: return ('magma_block', {}) if (int(x * 3 + y * 5 + z) % 3) else ('shroomlight', {})
        return None
    blocks, X, Z = carved(v, land, own); S = lugar_detalhe.Site(blocks, half, 0, 11); r = S.rng
    for x, z in itertools.product(range(-half, half), range(-half, half)):        # the floor has no hole, and the walls no end
        for y in (0, 1): blocks.setdefault((x + half, y, z + half), ('blackstone', {}))
        d = max(abs(x + .5), abs(z + .5))
        if d > half - 3:
            deep = d > half - 2 or (x // 4 + z // 4) % 2 == 0
            for y in range(2, high):
                if z < -33 and abs(x) < 17: break                                # the fire is there
                if deep: blocks[x + half, y, z + half] = (('polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'blackstone', 'deepslate_bricks')[int(r.choice(4, p=(.55, .2, .15, .1)))], {})
                elif y % 11 == 5: blocks[x + half, y, z + half] = ('gilded_blackstone', {})
    for x, z in itertools.product(range(-half, half), range(-half, half)):        # a roof, black, where the chains come from
        for y in (high,): blocks[x + half, y, z + half] = ('blackstone' if r.random() < .8 else 'polished_blackstone', {})
        if (x % 11 == 0 or z % 11 == 0): blocks[x + half, high - 1, z + half] = ('polished_blackstone_bricks', {})
    for s in (-1, 1):                                                             # what she makes, in rows, along the walls: hearts that nobody has asked for yet
        for z in range(-28, 34, 6):
            x = s * 36
            for y in range(2, 5): S.put(x, y, z, 'polished_blackstone_wall' if y < 4 else 'chiseled_polished_blackstone', True, **({'up': True, 'waterlogged': False} if y < 4 else {}))
            S.put(x, 5, z, 'nether_wart_block' if (z // 6) % 3 else 'redstone_block', True); S.put(x, 6, z, 'soul_lantern' if (z // 6) % 2 else 'lantern', True, hanging=False, waterlogged=False)
    for (x, y, z) in list(blocks):
        if y > 2 and max(abs(x - half + .5), abs(z - half + .5)) < 11.5 and y < 24: blocks[x, y, z] = ('air', {})
    for (x, y, z), (b, st) in list(blocks.items()):                               # a chain that holds nothing and hangs from nothing is not there
        if b == 'chain' and blocks.get((x, y + 1, z), ('air',))[0] == 'air': blocks[x, y, z] = ('air', {})
    x, z = half, half - 2; top = 1; blocks[x, top, z] = ('comamigos_balance:assento_forja', {'facing': 'south'}); extra = {(x, top, z): {'id': 'comamigos_balance:assento'}}
    fences(blocks); blocks = {k: b for k, b in blocks.items() if b[0] != 'air'}      # around it there is nothing at all
    write('nave', blocks, extra, w, (x, top, z))


def fences(blocks):
    for (x, y, z), (b, st) in list(blocks.items()):
        if b.endswith('_fence') or b.endswith('_wall') or b == 'iron_bars':
            for s, (dx, dz) in SIDE.items():
                o = blocks.get((x + dx, y, z + dz), ('air',))[0]
                join = o.endswith('_fence') if b.endswith('_fence') and o.endswith(('_fence', '_wall')) else o.endswith('_wall') if o.endswith(('_fence', '_wall')) else not (o in lugar_detalhe.SOFT or o == 'snow' or o.endswith(('_slab', '_stairs', 'lantern', 'chain', 'banner', 'skull', 'pot', 'leaves', 'chest', 'carpet')))
                st[s] = ('low' if join else 'none') if b.endswith('_wall') else str(bool(join)).lower()


if __name__ == '__main__':
    for n in sys.argv[1:] or ('torre', 'capela', 'circulo', 'seara', 'poco', 'praca', 'nave'): {'circulo': ring, 'seara': harvest, 'poco': well, 'praca': square, 'nave': nave}[n]() if n in ('circulo', 'seara', 'poco', 'praca', 'nave') else build(n)
