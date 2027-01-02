"""The second hand on the places of the guardians: what stands round them, what lies under them, what is kept there and what rises there.
finish(name, blocks, extra, half, seat) is called by lugar.py on the finished blocks of each place; the ground where the guardian fights is left as it was."""
import math

import numpy as np

import lugar_detalhe
import lugar_nave
from lugar_detalhe import SOFT
from lugar_fundo import BACK, M, WAY, Fundo, reach


def near_seat(seat, half, x, z): return math.hypot(x - seat[0] + half, z - seat[2] + half)


# ------------------------------------------------------------------------------------------------------------------------------ II: the tower
def torre(F, S, seat):
    """Under the tower sleep the ones who kept the flame before him: a round crypt, the room of their arms, the room where each night was written down."""
    r = F.rng; Y = -10                                                            # the layer one walks in
    F.steps(3, 5, 1, 'north', 16, 2, 'escada', ('deepslate_brick_stairs', 'deepslate_tile_stairs', 'deepslate_brick_stairs', 'cobbled_deepslate_stairs'))
    F.box(0, Y, -22, 8, Y + 4, -15, 'ante')
    F.hall(-9, -18, -1, -18, Y, 4, 1, 'passo'); F.hall(9, -18, 13, -18, Y, 4, 1, 'passo')
    F.round(-17, -18, 7, Y, 6, 'cripta', 4)
    F.box(14, Y, -24, 23, Y + 4, -12, 'armas')
    F.hall(-17, -10, -17, -5, Y, 4, 1, 'passo'); F.box(-25, Y, -4, -11, Y + 5, 7, 'livros')
    F.hall(-17, -30, -17, -26, Y, 3, 1, 'desabou'); F.box(-21, Y, -37, -13, Y + 4, -31, 'selada')
    F.hall(-26, 2, -29, 2, Y, 3, 0, 'passo'); F.box(-34, Y, -2, -30, Y + 3, 5, 'cela')
    old = [('deepslate_bricks', 5), ('cracked_deepslate_bricks', 3), ('deepslate_tiles', 2), ('cobbled_deepslate', 2)]; ground = [('deepslate_tiles', 4), ('cracked_deepslate_tiles', 3), ('cobbled_deepslate', 2), ('gravel', 1)]
    warm = [('stone_bricks', 4), ('cracked_stone_bricks', 3), ('tuff_bricks', 2), ('deepslate_bricks', 1)]
    F.seal({'escada': (old, old, old), 'ante': (old, ground, old), 'passo': (old, ground, old), 'cripta': (old, ground, [('deepslate_tiles', 3), ('deepslate_bricks', 2)]), 'armas': (warm, [('cobblestone', 3), ('stone_bricks', 3), ('gravel', 1)], warm),
            'livros': (old, [('dark_oak_planks', 6), ('spruce_planks', 2), ('deepslate_tiles', 1)], [('dark_oak_planks', 3), ('deepslate_bricks', 2)]), 'desabou': ([('cobbled_deepslate', 3), ('tuff', 2)], [('cobbled_deepslate', 2), ('gravel', 2)], [('tuff', 2), ('cobbled_deepslate', 2)]),
            'selada': ([('polished_blackstone_bricks', 4), ('cracked_polished_blackstone_bricks', 2), ('deepslate_tiles', 2)], [('polished_blackstone', 3), ('deepslate_tiles', 2)], [('polished_blackstone_bricks', 1)]), 'cela': (old, [('coarse_dirt', 2), ('gravel', 1), ('cobbled_deepslate', 2)], old)})
    F.vault(('ante', 'armas', 'livros', 'selada', 'passo'), 'deepslate_brick_stairs')
    # the anteroom: who came to keep the flame left here what was theirs
    for x, z in ((1, -21), (7, -21), (1, -16), (7, -16)): F.pillar(x, z, Y, [('deepslate_bricks', 3), ('deepslate_tiles', 2)], 'deepslate_brick_stairs')
    F.hang(4, -18, Y, 1); F.chest(8, Y, -19, 'west', 'comum', 'barrel'); F.chest(8, Y + 1, -19, 'west', 'comum', 'barrel'); F.put(8, Y, -20, 'barrel', facing='up', open=False)
    for x in (3, 4, 5): F.set(x, Y, -22, 'dark_oak_slab', type='top', waterlogged=False)
    F.candle(4, Y + 1, -22, 4); F.skull(3, Y + 1, -22, 0)
    for s, z in (('west', -20), ('west', -16), ('east', -16)): F.niche(0 if s == 'west' else 8, Y + 1, z, s, 'deepslate_bricks', ('candle', dict(candles=2, lit=True, waterlogged=False)), ('skeleton_skull', {}))
    # the crypt: eight pillars, six of them in stone, one grave open; in the middle the fire that was brought down with each
    for k in range(8):
        a = math.radians(22.5 + 45 * k); F.pillar(-17 + int(round(5.2 * math.sin(a))), -18 + int(round(5.2 * math.cos(a))), Y, [('polished_deepslate', 3), ('deepslate_tiles', 1)], 'polished_deepslate_stairs', top=Y + 6)
    for i, (x, z, ax) in enumerate(((-23, -18, 'z'), (-17, -24, 'x'), (-21, -14, 'x'), (-21, -22, 'x'), (-13, -22, 'x'), (-13, -14, 'x'))): F.tomb(x, Y, z, ax, 'polished_deepslate', 'polished_deepslate_slab', i != 4)
    F.box(0, 0, 0, -1, -1, -1, 'x')
    for x in range(-18, -15):
        for z in range(-19, -16): F.put(x, Y - 1, z, 'chiseled_deepslate' if (x, z) == (-17, -18) else 'polished_blackstone')
    F.put(-17, Y, -18, 'polished_blackstone'); F.spawner(-17, Y + 1, -18, 0); F.put(-17, Y + 2, -18, 'polished_blackstone_slab', type='bottom', waterlogged=False)
    for dx, dz in ((1, 1), (-1, -1), (1, -1), (-1, 1)): F.candle(-17 + dx, Y, -18 + dz, 1 + int(r.integers(4)))
    for k in range(4): F.hang(-17 + (3, -3, 0, 0)[k], -18 + (0, 0, 3, -3)[k], Y, 3, 'soul_lantern') if k % 2 else F.drips(('nada',), 0, 'chain')
    F.chest(-11, Y, -19, 'west', 'comum')
    # the arms: racks, a forge gone cold, bars; they still get up when somebody walks in
    for z in range(-24, -11, 3):
        for x in (14, 23):
            if F.open(x, Y, z): F.put(x, Y, z, 'polished_blackstone_wall', up=True, waterlogged=False); F.put(x, Y + 1, z, 'iron_bars', waterlogged=False); F.put(x, Y + 2, z, 'iron_bars', waterlogged=False)
    for x, z, n, st in ((15, -24, 'anvil', dict(facing='west')), (17, -24, 'blast_furnace', dict(facing='south', lit=False)), (18, -24, 'furnace', dict(facing='south', lit=False)), (19, -24, 'water_cauldron', dict(level=2)), (21, -24, 'grindstone', dict(face='floor', facing='south')), (22, -24, 'smithing_table', {}),
                        (17, -12, 'hay_block', dict(axis='x')), (18, -12, 'hay_block', dict(axis='z')), (18, Y and -13, 'target', {}), (21, -12, 'barrel', dict(facing='up', open=False))): F.put(x, Y, z, n, **st)
    F.put(17, Y + 1, -12, 'hay_block', axis='z'); F.cage(19, Y, -18, 1, 'chiseled_stone_bricks')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)): F.put(19 + dx, Y, -18 + dz, 'stone_brick_slab', type='bottom', waterlogged=False)
    F.chest(22, Y, -12, 'north', 'reserva'); F.chest(14, Y, -14, 'east', 'comum', 'barrel'); F.hang(16, -14, Y, 1); F.candle(21, Y + 1, -12, 2)
    # the book of the vigil: a line for each night
    for x in range(-25, -10):
        for z in (-4, 7):
            if F.open(x, Y, z) and abs(x + 17) > 2:
                for k in range(4):
                    if r.random() > .14 or k == 0: F.put(x, Y + k, z, 'bookshelf' if r.random() > .3 else 'chiseled_bookshelf', **({}))
    for (x, y, z), v in list(F.air.items()):
        if v == 'livros' and F.get(x, y, z) == 'chiseled_bookshelf': F.put(x, y, z, 'chiseled_bookshelf', facing='south' if z < 0 else 'north', **{f'slot_{i}_occupied': bool(r.random() < .5) for i in range(6)})
    for x, z in ((-22, 0), (-22, 3), (-14, 0), (-14, 3)): F.pillar(x, z, Y, [('dark_oak_log', 1)], 'dark_oak_stairs')
    for z in range(0, 4): F.put(-18, Y, z, 'dark_oak_slab', type='top', waterlogged=False); F.put(-17, Y, z, 'dark_oak_slab', type='top', waterlogged=False)
    F.candle(-18, Y + 1, 0, 4); F.candle(-17, Y + 1, 3, 2); F.put(-17, Y + 1, 1, 'lectern', facing='east', has_book=False, powered=False); F.skull(-18, Y + 1, 2, 12)
    for z in (0, 2): F.put(-16, Y, z, 'dark_oak_stairs', facing='east', half='bottom', shape='straight', waterlogged=False)
    F.put(-20, Y, 3, 'dark_oak_stairs', facing='west', half='bottom', shape='straight', waterlogged=False); F.put(-12, Y, -3, 'cartography_table'); F.chest(-11, Y, 2, 'west', 'comum'); F.hang(-18, 2, Y, 1); F.hang(-12, 5, Y, 1); F.chest(-25, Y, 6, 'east', 'comum', 'barrel')
    for x, z in ((-19, 5), (-15, 5), (-19, -2), (-15, -2)): F.set(x, Y, z, 'red_carpet')
    # a cell for who did not want to go up any more
    F.put(-34, Y, 4, 'hay_block', axis='x'); F.put(-33, Y, 4, 'hay_block', axis='x'); F.skull(-34, Y + 1, 4, 4); F.put(-32, Y, -2, 'cauldron'); F.candle(-30, Y, -2, 1)
    for k in range(3): F.put(-26, Y + k, 2, 'iron_bars', waterlogged=False) if k == 2 else None
    for z in (-1, 1): F.put(-34, Y + 2, z, 'chain', axis='y', waterlogged=False)
    # what they did not want found: the roof was brought down on the way to it
    for (x, y, z), v in list(F.air.items()):
        if v == 'desabou' and -30 <= z <= -27 and F.open(x, y, z): F.put(x, y, z, ('gravel', 'cobbled_deepslate', 'gravel', 'tuff')[int(r.integers(4))] if z > -30 or r.random() < .6 else 'air')
    for x in (-20, -14):
        for z in (-36, -32): F.pillar(x, z, Y, [('polished_blackstone_bricks', 2), ('chiseled_polished_blackstone', 1)], 'polished_blackstone_brick_stairs')
    F.tomb(-17, Y, -35, 'x', 'gilded_blackstone', 'polished_blackstone_slab', True, 'chiseled_polished_blackstone'); F.chest(-17, Y, -33, 'south', 'tesouro')
    for x in (-19, -15): F.put(x, Y, -33, 'polished_blackstone_wall', up=True, waterlogged=False); F.put(x, Y + 1, -33, 'soul_lantern', hanging=False, waterlogged=False)
    for s in ('west', 'east'):
        for z in (-36, -34, -32): F.niche(-21 if s == 'west' else -13, Y + 1, z, s, 'polished_blackstone_bricks', ('candle', dict(candles=3, lit=True, waterlogged=False)), ('skeleton_skull', {}))
    F.edge(('ante', 'passo', 'cripta', 'armas', 'desabou'), .13, [('cobbled_deepslate_slab', dict(type='bottom', waterlogged=False), 3), ('deepslate_tile_stairs', {}, 2), ('cobweb', {}, 1), ('skeleton_skull', {}, 1), ('bone_block', dict(axis='x'), .5), ('decorated_pot', {}, 1)])
    F.edge(('livros',), .10, [('cobweb', {}, 1), ('bookshelf', {}, 1), ('candle', dict(candles=2, lit=False, waterlogged=False), 1)])
    F.webs(('escada', 'ante', 'passo', 'cripta', 'armas', 'livros'), .07); F.drips(('cripta', 'selada', 'armas'), .03, 'chain', 3, axis='y', waterlogged=False)
    # ---- above: the wall that was round the hill, standing only behind; long rags of their colours; more graves than anybody counted
    low = {a: S.top(28.8 * math.sin(math.radians(a)), 28.8 * math.cos(math.radians(a)), 4) for a in (150, 205, 262)}
    for k in range(0, 3600):
        a = math.radians(k / 10); c = 28.4 + .6 * math.sin(a * 9); x, z = c * math.sin(a), c * math.cos(a)
        if z > 7: continue
        h = 6.5 + 3.2 * math.sin(a * 3 + 1) + 1.6 * math.sin(a * 11); h = max(1, h) if math.sin(a * 2.5 + 4) > -.55 else 1 + (k // 60) % 2
        for d in (0, 1):
            X, Z = (c + d) * math.sin(a), (c + d) * math.cos(a); g = S.top(X, Z, 5)
            for y in range(max(0, g - 1), int(g + h)):
                if S.free(X, y, Z): F.put(X, y, Z, F.pick([('deepslate_bricks', 4), ('cracked_deepslate_bricks', 2), ('cobbled_deepslate', 2), ('stone_bricks', 2), ('mossy_cobblestone', 1)], X, y, Z))
            if h > 5 and int(c * a) % 3 == 0 and d and S.free(X, int(g + h), Z): F.put(X, int(g + h), Z, 'deepslate_brick_wall', up=True, waterlogged=False)
    for a in (150, 205, 262):                                                     # three turrets in it
        x0, z0 = int(28.8 * math.sin(math.radians(a))), int(28.8 * math.cos(math.radians(a))); g = low[a]; H = 11 + a % 5
        for x in range(-3, 4):
            for z in range(-3, 4):
                d = math.hypot(x, z)
                if d > 3.3: continue
                for y in range(0, g + H + 2):
                    if y > g + H - 1 and (d < 2.4 or (x + z) % 2) or d < 2.3 and y >= g and y not in (g + 4,): 
                        if d < 2.3 and not S.free(x0 + x, y, z0 + z): F.put(x0 + x, y, z0 + z, 'air')
                        continue
                    if y == g + 4 and d < 2.3 and r.random() < .35: F.put(x0 + x, y, z0 + z, 'air'); continue
                    if y > g + H - 3 and math.sin(x * 1.3 + z * .8 + a) > .5: continue
                    F.put(x0 + x, y, z0 + z, 'dark_oak_planks' if y == g + 4 and d < 2.3 else F.pick([('deepslate_bricks', 4), ('cracked_deepslate_bricks', 2), ('deepslate_tiles', 2), ('cobbled_deepslate', 1)], x, y, z))
        m = math.hypot(x0, z0); ix, iz = -x0 / m, -z0 / m
        for t in np.arange(1.6, 5, .5):
            for k in range(3):
                q = (x0 + ix * t, g + k, z0 + iz * t)
                if not S.free(*q): F.put(*q, 'air')
        for k in range(4): F.put(x0 - int(round(ix * 2)), g + k, z0 - int(round(iz * 2)), 'ladder', facing='south' if iz > .5 else 'east' if ix > .5 else 'west', waterlogged=False) if abs(iz) < 0 else None
        F.chest(x0, g, z0, 'south', 'comum', 'barrel') if a != 205 else (F.put(x0, g, z0, 'hay_block', axis='x'), F.skull(x0, g + 1, z0))
        F.candle(x0 + 1, g, z0, 2)
    for x0, top, drop in ((-5, 27, 13), (4, 25, 10)):                              # what hangs down the front of the tower
        out = [max((q for q in range(3, 12) if S.solid(x, y, q)), default=0) for x in range(x0, x0 + 3) for y in range(top - drop, top + 1)]; Z = max(out) + 1
        for i in range(drop):
            for u in range(3):
                if i > drop - 5 and (u * 7 + i * 5 + x0) % 4 == 0 or i == drop - 1 and u != 1: continue
                if S.free(x0 + u, top - i, Z): F.put(x0 + u, top - i, Z, 'black_wool' if u != 1 and i % 6 == 2 else 'nether_wart_block')
    for i in range(26):
        x, z = 11 + (i % 6) * 3 + (i // 6) % 2, -24 + (i // 6) * 4 - (i % 3)
        if math.hypot(x, z) > 26 or math.hypot(x, z) < 12: continue
        y = S.top(x, z, 8)
        if not S.solid(x, y - 1, z) or not S.free(x, y, z) or not S.free(x, y + 1, z): continue
        F.put(x, y, z, ('cobblestone_wall', 'deepslate_brick_wall', 'mossy_cobblestone_wall')[i % 3], up=True, waterlogged=False)
        if i % 4 == 0: F.skull(x, y + 1, z)
        if S.solid(x, S.top(x, z + 1, 8) - 1, z + 1) and S.get(x, S.top(x, z + 1, 8), z + 1) in ('air', 'short_grass', 'fern', 'dead_bush'): F.put(x, S.top(x, z + 1, 8) - 1, z + 1, 'coarse_dirt')


# ------------------------------------------------------------------------------------------------------------------------------ III: the chapel
def capela(F, S, seat):
    """Under the marsh the dead are kept in rows and the water has found them. At the end is the pit where the bell was poured."""
    r = F.rng; Y = -9
    F.box(10, 3, -14, 14, 7, -6, 'sacristia'); F.box(5, 3, -11, 9, 5, -10, 'porta')
    F.steps(13, 2, -7, 'north', 12, 2, 'escada', ('stone_brick_stairs', 'mossy_stone_brick_stairs', 'mossy_cobblestone_stairs'))
    F.box(9, Y, -26, 15, Y + 4, -19, 'ante'); F.hall(4, -23, 8, -23, Y, 4, 1, 'passo')
    F.hall(0, -27, 0, 5, Y, 7, 3, 'galeria')
    F.box(0, Y - 1, -25, 0, Y - 1, 4, 'rego'); F.box(-1, Y - 1, -25, -1, Y - 1, 4, 'rego'); F.box(1, Y - 1, -25, 1, Y - 1, 4, 'rego')
    F.hall(-8, -16, -4, -16, Y, 4, 1, 'passo'); F.box(-23, Y - 3, -24, -9, Y + 5, -8, 'cisterna')
    F.round(0, 11, 5, Y - 1, 8, 'sino', 2)
    F.box(-30, Y - 3, -17, -24, Y - 2, -16, 'cano'); F.box(-37, Y - 3, -17, -31, Y - 2, -16, 'cano'); F.box(-37, Y, -20, -31, Y + 3, -13, 'seca'); F.box(-35, Y - 3, -17, -33, Y - 1, -16, 'cano')
    wet = [('mossy_stone_bricks', 5), ('mossy_cobblestone', 3), ('mud_bricks', 2), ('cracked_stone_bricks', 1)]; up = [('stone_bricks', 4), ('mossy_stone_bricks', 3), ('cracked_stone_bricks', 2), ('tuff_bricks', 1)]; bed = [('mud', 3), ('mossy_cobblestone', 3), ('mud_bricks', 2), ('gravel', 1)]
    dark = [('deepslate_tiles', 4), ('deepslate_bricks', 3), ('cracked_deepslate_tiles', 2)]; green = [('waxed_oxidized_cut_copper', 4), ('waxed_weathered_cut_copper', 2), ('deepslate_tiles', 2)]
    F.seal({'sacristia': (up, [('stone_bricks', 2), ('mossy_stone_bricks', 2), ('spruce_planks', 1)], [('air', 1)]), 'porta': (up, up, up), 'escada': (up, up, up), 'ante': (wet, bed, up), 'passo': (wet, bed, up), 'galeria': (up, [('mossy_stone_bricks', 3), ('stone_bricks', 2), ('mud_bricks', 1)], up), 'rego': (wet, bed, wet),
            'cisterna': (wet, bed, up), 'sino': (dark, [('packed_mud', 4), ('mud_bricks', 1), ('coarse_dirt', 1)], green), 'cano': (wet, bed, wet), 'seca': (dark, [('deepslate_tiles', 3), ('mossy_cobblestone', 1)], dark)})
    F.vault(('ante', 'passo', 'sino', 'cisterna', 'seca'), 'stone_brick_stairs')
    for (x, y, z), v in list(F.air.items()):                                      # the water: a runnel in the gallery, a tank, the pipe one has to swim
        if v == 'rego' or v == 'cano' and y < Y or v == 'cisterna' and y < Y: F.put(x, y, z, 'water', level=0)
    # the sacristy: walls, a roof of which a half is left
    for x in range(9, 16):
        for z in range(-15, -4):
            edge = x in (9, 15) or z in (-15, -5)
            if edge:
                h = 7 + int(1.6 * math.sin(x * 1.1 + z * .7)) - (3 if x == 15 and -9 < z < -5 else 0)
                for y in range(0, h + 1):
                    if F.air.get((x, y, z)) and y < 6 and x == 9 and z in (-11, -10): continue
                    if x == 15 and z in (-12, -9) and y in (5, 6): F.put(x, y, z, 'green_stained_glass_pane' if y == 5 and z == -12 else 'air'); continue
                    if S.get(x, y, z) in SOFT or S.get(x, y, z) in ('grass_block', 'moss_block', 'dirt', 'mud'): F.put(x, y, z, F.pick(wet if y < 5 else up, x, y, z))
        for z in range(-16, -4):
            k = 12 - x; y = 11 - abs(k); gone = math.sin(z * .9 + x * .5) + .5 * math.sin(x * 2.1) > .25 - .25 * (z < -12)
            if not gone and abs(k) < 5: F.put(x, y, z, 'deepslate_tile_stairs' if k else 'deepslate_tile_slab', **(dict(facing='west' if k < 0 else 'east', half='bottom', shape='straight', waterlogged=False) if k else dict(type='bottom', waterlogged=False)))
            elif abs(k) < 4 and z % 3 == 0: F.put(x, y - 1, z, 'dark_oak_fence', waterlogged=False)
    for x, z, n, st in ((10, -14, 'barrel', dict(facing='up', open=False)), (10, -6, 'lectern', dict(facing='north', has_book=False, powered=False)), (11, -14, 'bookshelf', {}), (10, -7, 'cauldron', {})): F.put(x, 3, z, n, **st)
    F.chest(10, 4, -14, 'south', 'comum', 'barrel'); F.candle(11, 4, -14, 3); F.put(14, 3, -14, 'cobweb')
    # the first room and the gallery: a drowned company laid in the walls, a lamp for each ten
    F.chest(9, Y, -26, 'south', 'comum', 'barrel'); F.hang(12, -23, Y, 1, 'soul_lantern')
    for z in range(-26, 6, 4):
        for s in (-3, 3):
            if s == 3 and z == -22 or s == -3 and z in (-18, -14): continue
            for k in range(0, 5): F.put(s, Y + k, z, 'stone_bricks' if k % 2 else 'mossy_stone_bricks')
            F.put(s - (1 if s > 0 else -1), Y + 4, z, 'mossy_stone_brick_stairs', facing='east' if s > 0 else 'west', half='top', shape='straight', waterlogged=False)
        for x in range(-2, 3):
            c = F.ceiling(x, z, Y)
            if c and F.open(x, c - 1, z): F.put(x, c - 1, z, 'mossy_stone_brick_slab', type='top', waterlogged=False)
    for z in range(-27, 6):
        for s, x in (('west', -3), ('east', 3)):
            for k in (0, 2): F.niche(x, Y + k, z, s, 'mud_bricks', ('skeleton_skull', {}), ('skeleton_skull', {}), ('candle', dict(candles=1, lit=True, waterlogged=False)), ('candle', dict(candles=2, lit=False, waterlogged=False)), ('bone_block', dict(axis='x')), ('mossy_cobblestone_slab', dict(type='bottom', waterlogged=False)), ('decorated_pot', dict(facing='north', cracked=False, waterlogged=False)))
    for i, z in enumerate(range(-24, 4, 8)): F.hang(0, z, Y, 1, 'soul_lantern' if i % 2 else 'lantern')
    for z in (-20, -9, 1):                                                        # planks over the runnel
        for x in (-1, 0, 1): F.put(x, Y - 1, z, 'spruce_slab', type='top', waterlogged=True)
    F.chest(0, Y, -27, 'south', 'comum')
    # the tank: half sunk, with a way of boards on posts; they rise from under it
    for x in (-20, -15, -11):
        for z in (-21, -16, -11): F.pillar(x, z, Y - 3, [('stone_bricks', 3), ('mossy_stone_bricks', 3)], 'stone_brick_stairs', top=Y + 6) if (x, z) != (-15, -16) else None
    for x in range(-23, -8):
        if (x * 5) % 7 != 2: F.put(x, Y - 1, -14, 'spruce_planks' if x % 3 else 'dark_oak_planks')
        if x > -18: F.put(x, Y - 1, -17, 'spruce_slab', type='top', waterlogged=True)
    for z in range(-17, -13): F.put(-9, Y - 1, z, 'mossy_stone_bricks'); F.put(-23, Y - 1, z, 'mossy_stone_bricks')
    for z in range(-23, -14): F.put(-18, Y - 1, z, 'spruce_planks' if z % 4 else 'dark_oak_planks')
    F.put(-15, Y - 3, -11, 'mossy_cobblestone') if F.get(-15, Y - 3, -11) == 'water' else None
    F.put(-13, Y - 3, -19, 'chiseled_tuff'); F.spawner(-13, Y - 2, -19, 0); F.put(-18, Y, -23, 'mossy_cobblestone_slab', type='bottom', waterlogged=False) if False else None
    for x, z in ((-17, -23), (-18, -24), (-17, -24), (-19, -24)): F.put(x, Y - 1, z, 'mossy_cobblestone')
    F.chest(-18, Y, -24, 'south', 'reserva'); F.candle(-17, Y, -24, 3); F.hang(-18, -19, Y, 1, 'soul_lantern'); F.hang(-12, -14, Y, 2, 'soul_lantern')
    for k in range(40):
        x, z = int(r.integers(-23, -8)), int(r.integers(-24, -7))
        if F.get(x, Y - 1, z) == 'water' and F.open(x, Y, z) and k % 2: F.put(x, Y, z, 'lily_pad')
        elif F.get(x, Y - 3, z) == 'water' and F.get(x, Y - 4, z) in ('mud', 'gravel', 'mossy_cobblestone'): F.put(x, Y - 3, z, 'seagrass')
    # the pit of the bell: the mould was never broken, the metal is still in it
    for x in range(-3, 4):
        for z in range(8, 15):
            d = math.hypot(x, z - 11)
            for k, R in enumerate((3.3, 3.1, 2.7, 2.4, 2.2, 1.5)):
                if R - 1.25 < d <= R: F.put(x, Y - 1 + k, z, 'waxed_oxidized_copper' if (x * 3 + z + k) % 4 else 'waxed_weathered_copper')
                elif d <= R - 1.25 and k == 5: F.put(x, Y - 1 + k, z, 'waxed_oxidized_copper')
    for k in range(3): F.put(0, Y - 1 + k, 8, 'air'); F.put(0, Y - 1 + k, 9, 'air')    # the side where it tore: one can go into it
    F.put(0, Y + 3, 11, 'chain', axis='y', waterlogged=False); F.put(0, Y + 2, 11, 'bell', attachment='ceiling', facing='north', powered=False)
    for k in range(5, 9): F.put(0, Y + k, 11, 'chain', axis='y', waterlogged=False) if F.open(0, Y + k, 11) else None
    F.chest(0, Y - 1, 12, 'north', 'reserva'); F.put(-4, Y - 1, 8, 'blast_furnace', facing='south', lit=False); F.put(4, Y - 1, 8, 'blast_furnace', facing='south', lit=False); F.cage(4, Y - 1, 14, 1, 'chiseled_tuff'); F.candle(-4, Y - 1, 14, 3); F.put(0, Y - 1, 6, 'mossy_stone_brick_stairs', facing='north', half='bottom', shape='straight', waterlogged=False)
    for x in (-1, 1): F.put(x, Y - 1, 6, 'mossy_stone_brick_stairs', facing='north', half='bottom', shape='straight', waterlogged=False) if F.open(x, Y - 1, 6) else None
    # where the water does not come: whoever kept the offerings swam for them
    F.chest(-36, Y, -17, 'east', 'tesouro'); F.tomb(-34, Y, -20, 'x', 'deepslate_tiles', 'deepslate_tile_slab', True)
    for x, z in ((-37, -14), (-31, -14), (-37, -20), (-31, -20)): F.candle(x, Y, z, 4)
    F.hang(-34, -14, Y, 0, 'soul_lantern')
    for s, z in (('west', -19), ('west', -15), ('east', -19)): F.niche(-37 if s == 'west' else -31, Y + 1, z, s, 'deepslate_tiles', ('skeleton_skull', {}))
    F.edge(('ante', 'passo', 'sino'), .14, [('mossy_cobblestone_slab', dict(type='bottom', waterlogged=False), 3), ('mossy_stone_brick_stairs', {}, 2), ('skeleton_skull', {}, 1), ('moss_carpet', {}, 3), ('brown_mushroom', {}, 1)])
    F.edge(('galeria',), .05, [('moss_carpet', {}, 3), ('skeleton_skull', {}, 1), ('candle', dict(candles=1, lit=True, waterlogged=False), 1)])
    F.drips(('ante', 'passo', 'galeria', 'cisterna'), .035, 'hanging_roots', 1, waterlogged=False); F.webs(('escada', 'galeria', 'sino'), .05)
    # ---- above: floors in the belfry and the way up it; more of the village; a boat that came for somebody
    for y0, hole in ((9, (-3, 9)), (16, (2, 5))):
        for x in range(-3, 3):
            for z in range(4, 11):
                if (x, z) == hole or not S.free(x, y0, z) or math.sin(x * 1.7 + z * 2.3 + y0) > .72: continue
                F.put(x, y0, z, 'spruce_planks' if (x + z) % 4 else 'dark_oak_planks')
    for (x, z), lo, hi in (((-3, 9), 3, 9), ((2, 5), 10, 16)):
        side = 'west' if x < 0 else 'east'
        for y in range(lo, hi + 1):
            if not S.solid(x + WAY[side][0], y, z): F.put(x + WAY[side][0], y, z, 'mossy_stone_bricks')
            F.put(x, y, z, 'ladder', facing=BACK[side], waterlogged=False)
    F.chest(-2, 17, 5, 'east', 'comum'); F.candle(-3, 17, 6, 2); F.put(-2, 10, 5, 'barrel', facing='up', open=False); F.put(-1, 10, 5, 'hay_block', axis='x')
    for x0, z0, L, w, yaw in ((-31, 15, 4, 3, 1), (13, 32, 4, 3, 1), (32, 7, 3, 3, 0)): lugar_detalhe.house(S, x0, z0, L, w, yaw, 3)
    for x0, z0 in ((22, -6), (-27, -13), (25, 21)):                               # under the eaves of three of them something was carried up, out of the water
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1): F.put(x0 + dx, 3, z0 + dz, 'spruce_planks')
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if not S.free(x0 + dx, 4, z0 + dz): F.put(x0 + dx, 4, z0 + dz, 'air')
        F.chest(x0, 4, z0, 'south', 'comum', 'barrel') if x0 != 25 else F.skull(x0, 4, z0); F.candle(x0 + 1, 4, z0, 2, False)
    x0, z0 = 10, 27                                                               # a boat, on its side
    for k in range(-3, 4):
        w = (0, 1, 1, 1, 1, 1, 0)[k + 3]
        for u in range(-w, w + 1): F.put(x0 + k, 2, z0 + u, 'spruce_slab', type='bottom', waterlogged=True) if S.free(x0 + k, 2, z0 + u) else None
        for u in (-w - 1, w + 1):
            if S.free(x0 + k, 3, z0 + u): F.put(x0 + k, 2, z0 + u, 'spruce_planks'); F.put(x0 + k, 3, z0 + u, 'dark_oak_slab', type='bottom', waterlogged=False)
    F.skull(x0 + 1, 3, z0); F.post = None
    for i, (x, z) in enumerate(((-12, 17), (-15, 20), (-11, 22), (-14, 25), (-17, 23), (13, 14), (15, 17), (16, 13), (18, 16))):       # and more stones with names
        g = S.top(x, z, 5)
        for y in range(max(0, g), 3): F.put(x, y, z, 'mud')
        F.put(x, 3, z, ('mossy_stone_brick_wall', 'stone_brick_wall', 'mossy_cobblestone_wall')[i % 3], up=True, waterlogged=False)
        if i % 3 == 0: F.skull(x, 4, z)
        elif i % 3 == 1: F.put(x, 4, z, 'stone_brick_slab', type='bottom', waterlogged=False)


# ------------------------------------------------------------------------------------------------------------------------------ IV: the ring
def circulo(F, S, seat):
    """Behind the ring a mound with a door of three stones. Under it those who asked for the spring, and the ice that answered."""
    r = F.rng; Y = -11; X0, Z0 = 21, -15
    for (x, y, z), (n, _) in [((kx - S.h, ky, kz - S.h), b) for (kx, ky, kz), b in list(S.b.items())]:          # no fir stands on the mound nor before its door
        if y > 0 and math.hypot(x - X0 - 3, z - Z0) < 11.5 and n.startswith(('spruce', 'snow')) and (n != 'snow_block' or y > 2): F.put(x, y, z, 'air')
    for x in range(-10, 11):
        for z in range(-10, 11):
            d = math.hypot(x, z * 1.05); h = 7.2 * math.sqrt(max(0, 1 - (d / 9.6) ** 2)) + .5 * math.sin(x * 1.1 + z * .8)
            if d > 9.6: continue
            X, Z = X0 + 3 + x, Z0 + z
            for y in range(1, int(2 + h)): F.put(X, y, Z, 'packed_ice' if r.random() < .06 else 'coarse_dirt' if y < 1 + h - 1 else 'snow_block')
            if S.get(X, int(2 + h), Z) in ('air', 'snow') and h > 1: F.put(X, int(2 + h), Z, 'snow', layers=int(r.integers(1, 5)))
            if 8.6 < d <= 9.6 and (x + z) % 2 == 0:
                for y in range(1, 3 + (x * 3 + z) % 2): F.put(X, y, Z, ('andesite', 'tuff', 'cobblestone', 'mossy_cobblestone')[(x + 2 * z) % 4])
    F.box(13, 2, Z0, 17, 4, Z0 + 1, 'porta'); F.steps(18, 1, Z0, 'east', 13, 2, 'escada', ('andesite_stairs', 'cobblestone_stairs', 'stone_stairs'))
    F.box(31, Y, -19, 36, Y + 4, -10, 'ante'); F.hall(33, -26, 33, -20, Y, 4, 1, 'passo'); F.hall(13, -27, 33, -27, Y, 4, 1, 'passo')
    F.round(4, -27, 8, Y, 6, 'salao', 6)
    F.hall(-8, -27, -5, -27, Y, 4, 1, 'passo'); F.cave((-12, Y + 2, -26), (-22, Y + 1, -22), 5.2, 'gelo'); F.cave((-22, Y + 1, -22), (-24, Y + 1, -12), 4.2, 'gelo')
    F.hall(4, -36, 4, -35, Y, 4, 1, 'passo'); F.box(0, Y, -39, 8, Y + 4, -37, 'nomes')
    F.cave((-34, Y + 2, -27), (-32, Y + 2, -24), 2.6, 'guardado', .4)
    rock = [('stone', 3), ('andesite', 3), ('cobblestone', 2), ('tuff', 2), ('mossy_cobblestone', .6)]; cold = [('packed_ice', 5), ('blue_ice', 2), ('snow_block', 2), ('stone', 1)]; slabs = [('polished_andesite', 3), ('andesite', 3), ('stone', 2), ('snow_block', .7)]
    F.seal({'porta': (rock, slabs, [('stone', 1)]), 'escada': (rock, rock, rock), 'ante': (rock, slabs, rock), 'passo': (rock, slabs, rock), 'salao': ([('stone', 3), ('tuff', 3), ('andesite', 2), ('packed_ice', 1)], slabs, rock), 'gelo': (cold, [('packed_ice', 3), ('snow_block', 3), ('blue_ice', 2)], cold), 'nomes': (rock, slabs, rock), 'guardado': (cold, [('snow_block', 1)], cold)})
    for dz in (-1, 2):                                                            # the door: two that stand and the one across
        for y in range(1, 6): F.put(13, y, Z0 + dz, 'andesite' if y % 3 else 'stone'); F.put(12, y, Z0 + dz, 'tuff' if y < 3 else 'andesite') if y < 5 else None
    for dz in range(-2, 4):
        for x in (12, 13): F.put(x, 6, Z0 + dz, 'andesite' if dz % 2 else 'stone')
        F.put(12, 7, Z0 + dz, 'snow', layers=3); F.put(13, 7, Z0 + dz, 'snow', layers=4)
    for dz in (0, 1):
        for x in (12, 13):
            for y in (2, 3, 4, 5): F.put(x, y, Z0 + dz, 'air')
            F.put(x, 1, Z0 + dz, 'polished_andesite')
        for x in range(8, 12):
            for y in range(2, 6): F.put(x, y, Z0 + dz, 'air')
            F.put(x, 1, Z0 + dz, 'snow_block' if x % 2 else 'andesite')
    F.put(11, 2, Z0 - 1, 'soul_lantern', hanging=False, waterlogged=False); F.put(11, 2, Z0 + 2, 'soul_lantern', hanging=False, waterlogged=False)
    F.hang(33, -14, Y, 1, 'soul_lantern'); F.chest(36, Y, -12, 'west', 'comum', 'barrel'); F.chest(31, Y, -19, 'south', 'comum', 'barrel')
    for z in (-18, -15, -12): F.put(36, Y, z, 'spruce_slab', type='bottom', waterlogged=False) if F.open(36, Y, z) else None
    F.put(32, Y, -19, 'hay_block', axis='x'); F.put(36, Y, -19, 'loom', facing='west')
    for x in range(14, 32, 3):                                                    # frozen as they walked, one behind the other
        for s, z in (('north', -28), ('south', -26)): F.niche(x, Y, z, s, 'packed_ice', ('skeleton_skull', {}), ('packed_ice', {}), ('soul_lantern', dict(hanging=False, waterlogged=False)), ('blue_ice', {})) ; F.niche(x + 1, Y + 1, z, s, 'packed_ice', ('candle', dict(candles=1, lit=False, waterlogged=False)), ('skeleton_skull', {}))
    # the hall of who waited: ten stones, the table, all of them bowed
    for k in range(10):
        a = math.radians(18 + 36 * k); x, z = 4 + 6.4 * math.sin(a), -27 + 6.4 * math.cos(a)
        if abs(z + 27) < 2.2 and abs(x - 4) > 4 or abs(x - 4) < 1.6 and z < -30: continue
        for y in range(Y, Y + 5 + k % 3): F.put(x, y, z, ('andesite', 'stone', 'tuff')[(k + y) % 3])
        F.put(x, Y + 5 + k % 3, z, 'snow', layers=2)
        b = math.radians(18 + 36 * k + 18); lugar_detalhe.kneeler(S, 4 + 4.2 * math.sin(b), -27 + 4.2 * math.cos(b), k) if False else None
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1): F.put(4 + dx, Y, -27 + dz, 'polished_andesite' if dx or dz else 'chiseled_stone_bricks')
    F.spawner(4, Y + 1, -27, 0)
    for dx, dz, n, st in ((1, 1, 'red_candle', dict(candles=3, lit=True, waterlogged=False)), (-1, 1, 'red_candle', dict(candles=2, lit=True, waterlogged=False)), (1, -1, 'candle', dict(candles=4, lit=True, waterlogged=False)), (-1, 0, 'skeleton_skull', dict(rotation=3, powered=False)), (1, 0, 'bell', dict(attachment='floor', facing='north', powered=False))): F.put(4 + dx, Y + 1, -27 + dz, n, **st)
    for i, (dx, dz, f) in enumerate(((3, 3, 'north'), (-3, 3, 'north'), (3, -3, 'south'), (-3, -3, 'south'), (0, 4, 'north'))):
        t = {'south': 8, 'north': 0}[f]; F.put(4 + dx, Y, -27 + dz, 'polished_deepslate'); F.put(4 + dx, Y + 1, -27 + dz, 'skeleton_skull', rotation=8 - t if f == 'north' else 0, powered=False); k = 1 if f == 'north' else -1; F.put(4 + dx, Y, -27 + dz + k, 'deepslate_tile_stairs', facing=f, half='bottom', shape='straight', waterlogged=False)
    for k in range(6):
        a = k * 1.05 + .5; F.hang(int(4 + 5 * math.sin(a)), int(-27 + 5 * math.cos(a)), Y, 3 + k % 3, 'soul_lantern') if k % 2 else None
    F.chest(-3, Y, -31, 'east', 'comum') if F.open(-3, Y, -31) else F.chest(-1, Y, -32, 'south', 'comum')
    # the names: a banner for each, a bell for the last
    for x in range(0, 9, 2):
        for z, f in ((-39, 'south'),): F.put(x, Y + 2, z, ('red', 'brown', 'white', 'red', 'black')[x // 2] + '_wall_banner', facing=f)
    F.chest(8, Y, -38, 'west', 'reserva'); F.put(0, Y, -38, 'lectern', facing='east', has_book=False, powered=False); F.candle(4, Y, -39, 4); F.hang(4, -38, Y, 0, 'soul_lantern'); F.skull(7, Y, -39, 0)
    # the cave that the cold made after them: a pond of blue ice, pillars of it, and what froze while it ran
    for (x, y, z), v in list(F.air.items()):
        if v == 'gelo' and F.open(x, y, z) and F.wall(x, y - 1, z):
            k = math.sin(x * .7 + 1) + math.cos(z * .6)
            if k > .9: F.put(x, y, z, 'snow', layers=int(r.integers(1, 5)))
            elif k < -1.1: F.put(x, y - 1, z, 'blue_ice')
    for x, z in ((-15, -23), (-20, -25), (-24, -18), (-20, -20)):
        c = F.ceiling(x, z, Y + 2)
        if c:
            for y in range(Y - 2, c): F.put(x, y, z, 'blue_ice' if y < Y + 1 or y > c - 2 else 'packed_ice')
            for s, (dx, dz) in WAY.items():
                for y in (Y - 1, Y, c - 1): F.put(x + dx, y, z + dz, 'packed_ice') if F.open(x + dx, y, z + dz) and r.random() < .7 else None
    gy = F.floor(-25, -13, Y + 1); F.put(-25, gy, -13, 'packed_ice'); F.spawner(-25, gy + 1, -13, 1)
    gy = F.floor(-22, -10, Y + 1); F.chest(-22, gy, -10, 'north', 'comum'); gy = F.floor(-17, -21, Y + 1); F.put(-17, gy, -21, 'soul_lantern', hanging=False, waterlogged=False)
    gy = F.floor(-25, -20, Y + 1); F.put(-25, gy, -20, 'soul_lantern', hanging=False, waterlogged=False)
    gy = F.floor(-33, -26, Y + 2); F.chest(-33, gy, -26, 'east', 'tesouro'); F.candle(-33, gy, -25, 3) ; F.candle(-32, gy, -27, 2)
    for x in range(-31, -25):                                                     # thin ice, lit from behind: who looks well sees a light in the wall
        for y in range(Y + 1, Y + 3): F.put(x, y, -25, 'ice')
    F.drips(('gelo', 'salao'), .05, 'pointed_dripstone', 3)
    F.edge(('ante', 'passo', 'salao', 'nomes', 'porta'), .16, [('snow', dict(layers=2), 4), ('snow', dict(layers=4), 2), ('cobblestone_slab', dict(type='bottom', waterlogged=False), 2), ('skeleton_skull', {}, 1)]); F.webs(('ante', 'escada'), .04)
    # ---- above: an outer ring, lower and older, and a light kept before some of its stones
    for k in range(22):
        a = math.radians(k * 360 / 22 + 5); d = 26.5 + .8 * math.sin(k * 2.3); x, z = d * math.sin(a), d * math.cos(a)
        if z > 16 and abs(x) < 12 or math.hypot(x - X0 - 3, z - Z0) < 12: continue
        for (dx, dz) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(1, 14):
                if S.get(x + dx, y, z + dz).startswith('spruce'): F.put(x + dx, y, z + dz, 'air')
        g = 1; H = (4, 6, 3, 7, 5, 2)[k % 6]
        for y in range(g, g + H):
            F.put(x, y, z, ('stone', 'andesite', 'mossy_cobblestone', 'tuff')[(k + y // 2) % 4])
            if y < g + H - 1 - k % 2: F.put(x + (abs(z) > abs(x)), y, z + (abs(x) >= abs(z)), ('andesite', 'stone', 'cobblestone')[(k + y // 3) % 3])
        F.put(x, g + H, z, 'snow', layers=3)
        if k % 4 == 1:
            m = math.hypot(x, z); q = (x - 2 * x / m, z - 2 * z / m); F.put(q[0], S.top(q[0], q[1], 4), q[1], 'soul_lantern', hanging=False, waterlogged=False)


# ------------------------------------------------------------------------------------------------------------------------------ V: the harvest
def seara(F, S, seat):
    """The barn is empty. Under it is where everything that was ever reaped here went, and what it became."""
    r = F.rng; Y = -10
    X0, X1, Z0, Z1 = 5, 17, -28, -18
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            for y in range(2, 16): F.put(x, y, z, 'air')
            F.put(x, 1, z, 'coarse_dirt' if (x * 5 + z * 3) % 4 else 'packed_mud'); F.put(x, 0, z, 'dirt')
    F.steps(15, 1, -26, 'west', 12, 2, 'escada', ('mud_brick_stairs', 'cobblestone_stairs', 'mud_brick_stairs'))
    F.box(-4, Y, -29, 3, Y + 3, -22, 'ante'); F.hall(-9, -25, -5, -25, Y, 3, 1, 'terra')
    F.round(-16, -23, 6, Y, 8, 'silo', 3)
    F.hall(-1, -21, -1, -17, Y, 3, 1, 'terra'); F.box(-6, Y, -16, 6, Y + 4, -12, 'adega') if False else None
    F.hall(0, -17, 10, -17, Y, 3, 1, 'terra'); F.box(11, Y, -20, 23, Y + 4, -10, 'mesa')
    F.cave((-16, Y + 1, -15), (-21, Y + 1, -9), 2.6, 'raiz'); F.cave((-21, Y + 1, -9), (-24, Y + 1, 2), 4.4, 'raiz'); F.cave((-24, Y + 1, 2), (-17, Y + 1, 9), 3.0, 'raiz')
    F.box(-29, Y, -25, -25, Y + 2, -21, 'guardado')
    mud = [('packed_mud', 4), ('mud_bricks', 3), ('rooted_dirt', 2), ('coarse_dirt', 2)]; earth = [('rooted_dirt', 4), ('coarse_dirt', 3), ('dirt', 2), ('packed_mud', 1)]; stone = [('cobblestone', 3), ('mossy_cobblestone', 2), ('mud_bricks', 3)]
    F.seal({'escada': (stone, stone, mud), 'ante': (stone, [('packed_mud', 3), ('coarse_dirt', 2), ('spruce_planks', 1)], [('spruce_planks', 3), ('dark_oak_planks', 1)]), 'terra': (mud, earth, mud), 'silo': ([('mud_bricks', 5), ('packed_mud', 2), ('cobblestone', 1)], [('hay_block', 2), ('packed_mud', 2), ('coarse_dirt', 2)], [('mud_bricks', 2), ('packed_mud', 1)]),
            'mesa': (stone, [('spruce_planks', 4), ('dark_oak_planks', 2), ('packed_mud', 1)], [('spruce_planks', 1)]), 'raiz': (earth, [('rooted_dirt', 2), ('coarse_dirt', 2), ('podzol', 1), ('soul_soil', 1)], earth), 'guardado': (stone, [('packed_mud', 1)], stone)})
    for x in range(-4, 3, 3):                                                     # beams and posts
        for z in range(-29, -21): F.put(x, Y + 3, z, 'dark_oak_log', axis='z') if F.open(x, Y + 3, z) else None
        for z in (-29, -22): [F.put(x, Y + k, z, 'dark_oak_fence', waterlogged=False) for k in range(3) if F.open(x, Y + k, z)]
    F.hang(-1, -25, Y, 0); F.chest(-4, Y, -27, 'east', 'comum', 'barrel'); F.put(-4, Y, -28, 'barrel', facing='up', open=False); F.put(-4, Y + 1, -28, 'barrel', facing='east', open=True); F.put(2, Y, -29, 'composter', level=3); F.put(1, Y, -29, 'hay_block', axis='x')
    # the silo: a heap that came up to the roof once, gnawed out from inside
    for x in range(-22, -9):
        for z in range(-29, -16):
            d = math.hypot(x + 16, z + 23); h = 3.4 - .9 * abs(d - 4.4) + .8 * math.sin(x * 1.3 + z) if d > 2 else 0
            if z > -23 and abs(x + 16) < 2 or x > -17 and abs(z + 25) < 2: continue
            for k in range(int(h)):
                if F.open(x, Y + k, z): F.put(x, Y + k, z, 'hay_block' if r.random() < .8 else 'brown_mushroom_block' if r.random() < .3 else 'coarse_dirt', **({'axis': ('x', 'y', 'z')[int(r.integers(3))]}))
    for (x, y, z), v in list(F.air.items()):
        if v == 'silo' and F.get(x, y, z) in ('coarse_dirt', 'brown_mushroom_block'): F.put(x, y, z, 'coarse_dirt')
    F.cage(-16, Y, -23, 0, 'hay_block')
    for k in range(7): F.put(-16, Y + 10 - k, -23, 'chain', axis='y', waterlogged=False) if F.open(-16, Y + 10 - k, -23) else None
    F.put(-16, Y + 3, -23, 'carved_pumpkin', facing='south'); F.chest(-13, Y, -27, 'south', 'comum')
    for k in range(2):                                                            # a gnawed way through the heap, to what was hidden from all of them
        F.put(-23, Y + k, -23, 'hay_block', axis='x'); F.put(-24, Y + k, -23, 'hay_block', axis='x'); F.put(-22, Y + k, -23, 'hay_block', axis='x')
    F.chest(-29, Y, -23, 'east', 'tesouro'); F.candle(-28, Y, -25, 3); F.candle(-28, Y, -21, 2); F.put(-25, Y, -21, 'hay_block', axis='x'); F.put(-29, Y, -25, 'decorated_pot', facing='east', cracked=False, waterlogged=False); F.put(-29, Y, -21, 'decorated_pot', facing='east', cracked=False, waterlogged=False)
    # the other table: this one was used
    for x in range(13, 22):
        F.put(x, Y, -15, 'dark_oak_slab', type='top', waterlogged=False); F.put(x, Y, -14, 'dark_oak_slab', type='top', waterlogged=False)
        if x % 4 != 3: F.put(x, Y, -17, 'spruce_stairs', facing='north', half='bottom', shape='straight', waterlogged=False); F.put(x, Y, -12, 'spruce_stairs', facing='south', half='bottom', shape='straight', waterlogged=False)
    for x, z, n, st in ((13, -15, 'skeleton_skull', dict(rotation=4, powered=False)), (14, -14, 'candle', dict(candles=3, lit=True, waterlogged=False)), (15, -15, 'bone_block', dict(axis='x')), (16, -14, 'decorated_pot', dict(facing='north', cracked=False, waterlogged=False)), (17, -15, 'skeleton_skull', dict(rotation=9, powered=False)),
                        (18, -14, 'candle', dict(candles=4, lit=True, waterlogged=False)), (19, -15, 'carved_pumpkin', dict(facing='west')), (20, -14, 'bone_block', dict(axis='z')), (21, -15, 'skeleton_skull', dict(rotation=13, powered=False))): F.put(x, Y + 1, z, n, **st)
    for x in (12, 17, 22):
        for z in (-20, -10): [F.put(x, Y + k, z, 'dark_oak_log', axis='y') for k in range(5)]
        for z in range(-19, -10): F.put(x, Y + 4, z, 'dark_oak_log', axis='z')
    F.put(23, Y, -18, 'smoker', facing='west', lit=False); F.put(23, Y, -17, 'furnace', facing='west', lit=False); F.put(23, Y, -16, 'cauldron'); F.chest(23, Y, -12, 'west', 'comum'); F.chest(11, Y, -11, 'east', 'comum', 'barrel'); F.hang(15, -18, Y, 0); F.cage(20, Y, -19, 1, 'hay_block')
    for i, x in enumerate(range(13, 23, 2)): F.put(x, Y + 3, -20, 'chain', axis='y', waterlogged=False); F.put(x, Y + 2, -20, ('bone_block', 'hay_block')[i % 2], axis='y') if i % 3 == 1 else None
    # the burrow: what the field pulls down with its roots
    for (x, y, z), v in list(F.air.items()):
        if v != 'raiz' or not F.open(x, y, z): continue
        if F.wall(x, y + 1, z) and r.random() < .22: F.put(x, y, z, 'hanging_roots', waterlogged=False)
        elif F.wall(x, y - 1, z) and r.random() < .10: F.put(x, y, z, ('brown_mushroom', 'skeleton_skull', 'bone_block', 'dead_bush', 'cobweb')[int(r.integers(5))], **{})
    for (x, y, z), v in list(F.air.items()):
        if v == 'raiz':
            n = F.get(x, y, z)
            if n == 'skeleton_skull': F.put(x, y, z, n, rotation=int(r.integers(16)), powered=False)
            elif n == 'bone_block': F.put(x, y, z, n, axis=('x', 'z')[int(r.integers(2))])
    for a, b in (((-27, Y + 5, -6), (-22, Y - 1, -4)), ((-20, Y + 5, 0), (-25, Y, 4)), ((-22, Y + 4, -11), (-18, Y, -8)), ((-28, Y + 3, 2), (-23, Y + 4, -2))):
        for c in S.path(a, b): F.put(*c, 'mangrove_roots', waterlogged=False) if F.open(*c) and r.random() < .9 else None
    gy = F.floor(-16, 9, Y + 1); F.chest(-16, gy, 9, 'west', 'reserva'); gy = F.floor(-24, 0, Y + 2); F.put(-24, gy, 0, 'jack_o_lantern', facing='south'); gy = F.floor(-20, -9, Y + 2); F.candle(-20, gy, -9, 2)
    F.edge(('ante', 'terra', 'mesa', 'escada'), .12, [('hay_block', dict(axis='x'), 1), ('cobweb', {}, 2), ('decorated_pot', {}, 1), ('brown_mushroom', {}, 1), ('skeleton_skull', {}, 1)]); F.webs(('ante', 'mesa', 'escada', 'silo'), .08); F.drips(('terra', 'escada'), .12, 'hanging_roots', 1, waterlogged=False)
    # ---- above: the barn, leaning, half of its roof on the floor
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            edge = x in (X0, X1) or z in (Z0, Z1); post = x in (X0, 9, 13, X1) and z in (Z0, -23, Z1); top = 6
            if post:
                for y in range(1, top + 1): F.put(x, y, z, 'dark_oak_log', axis='y')
            elif edge:
                if z == Z1 and 9 < x < 13: F.put(x, top, z, 'dark_oak_log', axis='x'); continue      # the doors, open
                for y in range(1, top + 1):
                    if y == 1: F.put(x, y, z, 'cobblestone' if r.random() < .6 else 'mossy_cobblestone')
                    elif math.sin(x * 1.9 + z * 1.3) + .8 * math.sin(y * 1.2 + x) < 1.15: F.put(x, y, z, 'dark_oak_log' if y == top else 'spruce_planks' if r.random() < .8 else 'oak_planks', **({'axis': 'x' if z in (Z0, Z1) else 'z'} if y == top else {}))
    for x in range(X0 - 1, X1 + 2):                                               # the gable runs along z
        for z in range(Z0 - 1, Z1 + 2):
            k = x - 11; y = 13 - abs(k); gone = math.sin(x * .6 + z * .55 + 2) + .5 * math.sin(z * 1.7) > (.15 if k > 0 else .75)
            if z in (Z0, Z1):
                for q in range(7, y): F.put(x, q, z, 'spruce_planks' if (x + q) % 5 else 'oak_planks') if not (abs(k) < 2 and q in (9, 10)) and not (gone and q > y - 3) else None
            if gone:
                if z % 5 == 2: F.put(x, y - 1, z, 'dark_oak_fence', waterlogged=False)
                if r.random() < .16 and 1 <= x - X0 and x < X1 and Z0 < z < Z1 and F.open(x, 2, z) and F.air.get((x, 1, z)) is None: F.put(x, 2, z, 'dark_oak_slab', type='bottom', waterlogged=False)
            elif k: F.put(x, y, z, 'dark_oak_stairs', facing='west' if k > 0 else 'east', half='bottom', shape='straight', waterlogged=False)
            else: F.put(x, y, z, 'dark_oak_slab', type='bottom', waterlogged=False)
    for z in (Z0, -23, Z1):
        for x in range(X0 + 1, X1): F.put(x, 7, z, 'dark_oak_log', axis='x') if F.open(x, 7, z) else None
    for x, z, h in ((6, -20, 2), (6, -21, 1), (7, -20, 1), (16, -20, 2), (16, -21, 1), (6, -22, 1)): [F.put(x, 2 + k, z, 'hay_block', axis=('x', 'y', 'z')[(x + z + k) % 3]) for k in range(h)]
    for x in range(X0 + 1, 9):                                                    # the loft that is left, and a ladder to it
        for z in range(Z0 + 1, Z1): F.put(x, 7, z, 'spruce_planks') if (x * 3 + z) % 9 else None
    for y in range(2, 8): F.put(9, y, -24, 'ladder', facing='south', waterlogged=False)
    for y in range(1, 9): F.put(9, y, -25, 'dark_oak_log', axis='y')
    F.chest(6, 8, -26, 'east', 'comum'); F.put(6, 8, -25, 'hay_block', axis='z'); F.put(6, 8, -24, 'jack_o_lantern', facing='east'); F.hang(11, -23, 8, 1); F.put(16, 2, -19, 'barrel', facing='up', open=False) if F.open(16, 2, -19) else None
    for i, (x, z) in enumerate(((3, -16), (5, -15), (19, -16), (21, -19))): F.put(x, S.top(x, z, 5), z, 'carved_pumpkin' if i % 2 else 'hay_block', **({'facing': 'south'} if i % 2 else {'axis': 'y'})) if S.solid(x, S.top(x, z, 5) - 1, z) else None


# ------------------------------------------------------------------------------------------------------------------------------ VI: the well
def poco(F, S, seat):
    """The well is dry because all the water went down to one place, and there it still is, with a roof on forty pillars and nobody to drink it."""
    r = F.rng; Y = -12; F.force = {'colo'}
    F.steps(27, 1, 6, 'north', 14, 3, 'escada', ('smooth_sandstone_stairs', 'sandstone_stairs', 'smooth_sandstone_stairs'))
    F.box(24, Y, -16, 32, Y + 4, -8, 'ante'); F.hall(19, -12, 23, -12, Y, 4, 1, 'passo')
    F.box(-18, Y, -32, 18, Y + 7, -9, 'cisterna'); F.box(-18, Y - 1, -32, 18, Y - 1, -9, 'agua')
    F.hall(-23, -19, -19, -19, Y, 4, 1, 'passo'); F.box(-35, Y, -26, -24, Y + 5, -12, 'esquife')
    F.hall(28, -20, 28, -17, Y, 4, 1, 'passo'); F.box(22, Y, -32, 34, Y + 4, -21, 'oleiro')
    F.box(1, -4, -23, 1, 3, -23, 'colo'); F.box(0, 4, -23, 2, 6, -20, 'colo')
    sand = [('cut_sandstone', 4), ('sandstone', 3), ('smooth_sandstone', 2), ('chiseled_sandstone', .5)]; damp = [('sandstone', 3), ('cut_sandstone', 2), ('mud_bricks', 2), ('packed_mud', 1)]; tiles = [('cut_sandstone', 3), ('smooth_sandstone', 2), ('packed_mud', 1)]; clay = [('mud_bricks', 4), ('packed_mud', 3), ('terracotta', 1)]
    F.seal({'escada': (sand, sand, sand), 'ante': (sand, tiles, sand), 'passo': (sand, tiles, sand), 'cisterna': (sand, damp, sand), 'agua': (damp, [('packed_mud', 3), ('mud', 2), ('clay', 1), ('sandstone', 1)], damp), 'esquife': (sand, [('smooth_sandstone', 3), ('cut_sandstone', 1)], [('blue_concrete', 1)]), 'oleiro': (clay, clay, [('packed_mud', 2), ('mud_bricks', 1)]), 'colo': (sand, sand, sand)})
    F.vault(('ante', 'passo', 'oleiro', 'esquife'), 'sandstone_stairs')
    path = lambda x, z: z in (-20, -19) or x in (-1, 0, 1) and z < -8 or z in (-12, -11) and x > 0 or x in (-13, -12) and z > -20
    for (x, y, z), v in list(F.air.items()):
        if v == 'agua':
            if path(x, z) and math.sin(x * 1.9 + z * 2.7) < .88: F.put(x, y, z, 'cut_sandstone' if (x + z) % 3 else 'smooth_sandstone')
            else: F.put(x, y, z, 'water', level=0)
    for i, x in enumerate((-15, -9, -4, 4, 9, 15)):                               # the forty, or those one can count
        for j, z in enumerate((-29, -24, -15, -9)):
            if path(x, z): continue
            F.pillar(x, z, Y - 1, [('cut_sandstone', 3), ('sandstone', 1)], 'sandstone_stairs')
            F.put(x, Y - 1, z, 'chiseled_sandstone'); F.put(x, Y + 3, z, 'waxed_cut_copper' if (i + j) % 3 == 0 else 'chiseled_sandstone')
    for z in (-29, -24, -15):
        for x in range(-18, 19):
            if F.open(x, Y + 7, z): F.put(x, Y + 7, z, 'sandstone_slab', type='top', waterlogged=False) if x % 5 else F.put(x, Y + 7, z, 'cut_sandstone')
    for x in (-15, -9, -4, 4, 9, 15):
        for z in range(-32, -8):
            if F.open(x, Y + 7, z): F.put(x, Y + 7, z, 'cut_sandstone')
    for x, z, n in ((-6, -20, 2), (6, -19, 2), (-16, -19, 2), (14, -11, 2), (0, -30, 1)): F.hang(x, z, Y, n, 'soul_lantern')
    F.put(-6, Y - 1, -28, 'chiseled_sandstone'); F.spawner(-6, Y, -28, 0); F.put(12, Y - 1, -27, 'chiseled_sandstone'); F.spawner(12, Y, -27, 1)
    for x, z in ((-7, -28), (-5, -28), (-6, -27), (11, -27), (13, -27), (12, -26), (12, -28)): F.put(x, Y - 1, z, 'packed_mud')
    F.chest(-17, Y - 1, -31, 'south', 'comum') if False else F.chest(18, Y, -20, 'west', 'comum'); F.chest(0, Y, -32, 'south', 'comum')
    for x, z in ((-2, -32), (2, -32)): F.put(x, Y - 1, z, 'cut_sandstone'); F.pot(x, Y, z, 'comamigos_balance:chests/jarros')
    for k in range(26):
        x, z = int(r.integers(-18, 19)), int(r.integers(-32, -8))
        if F.get(x, Y - 1, z) == 'water' and F.open(x, Y, z): F.put(x, Y, z, 'lily_pad') if k % 3 == 0 else None
    # the anteroom
    for x, z in ((25, -15), (31, -15), (25, -9), (31, -9)): F.pillar(x, z, Y, [('cut_sandstone', 2), ('chiseled_sandstone', 1)], 'sandstone_stairs')
    F.hang(28, -12, Y, 1); F.chest(32, Y, -12, 'west', 'comum', 'barrel'); F.pot(24, Y, -14, 'comamigos_balance:chests/jarros'); F.pot(24, Y, -13); F.pot(32, Y, -10)
    # the bed that was made for him: they never got this far with the body
    for x in (-34, -30, -26):
        for z in (-25, -13): F.pillar(x, z, Y, [('chiseled_sandstone', 1), ('cut_sandstone', 2)], 'smooth_sandstone_stairs')
    for x in range(-32, -28):
        for z in range(-22, -15): F.put(x, Y, z, 'smooth_sandstone' if x in (-32, -29) or z in (-22, -16) else 'blue_concrete')
    for z in range(-21, -16):
        for x in (-31, -30): F.put(x, Y + 1, z, 'waxed_cut_copper' if z not in (-21, -17) else 'waxed_chiseled_copper'); F.put(x, Y + 2, z, 'waxed_cut_copper_slab', type='bottom', waterlogged=False) if z > -20 else None
    for x, z in ((-32, -22), (-29, -22), (-32, -16), (-29, -16)): F.candle(x, Y + 1, z, 3, True, 'yellow_')
    F.chest(-35, Y, -19, 'east', 'reserva'); F.hang(-27, -19, Y, 1); F.hang(-34, -19, Y, 2)
    for i, x in enumerate((-32, -28)):
        F.put(x, Y + 2, -26, 'blue_wall_banner', facing='south'); F.put(x, Y + 2, -12, 'blue_wall_banner', facing='north')
    for k in range(9):
        x, z = (-25, -24, -24, -35, -34, -35, -26, -33, -24)[k], (-24, -24, -23, -13, -14, -14, -14, -24, -13)[k]; F.pot(x, Y, z, 'comamigos_balance:chests/jarros' if k % 4 == 0 else None) if F.stands(x, Y, z) else None
    # the potter: a jar for each who walked; the kiln still has the last ones
    for x in (23, 26, 29, 32):
        for k in range(3): F.put(x, Y + k, -32, 'mud_bricks') if k != 1 else F.put(x, Y + k, -32, 'mud_brick_slab', type='top', waterlogged=False)
    for x in range(22, 35):
        if x % 3 != 2 and F.open(x, Y, -32): F.pot(x, Y, -32, 'comamigos_balance:chests/jarros' if x % 5 == 0 else None)
    for x in range(30, 34):
        for z in range(-28, -24):
            for k in range(4):
                edge = x in (30, 33) or z in (-28, -25)
                if k == 3 or edge: F.put(x, Y + k, z, 'bricks' if (x + z + k) % 4 else 'mud_bricks')
    F.put(30, Y, -27, 'air'); F.put(30, Y + 1, -27, 'air'); F.pot(32, Y, -26); F.put(31, Y, -26, 'soul_campfire', facing='west', lit=False, signal_fire=False, waterlogged=False)
    for x, z, n, st in ((23, -24, 'crafting_table', {}), (23, -25, 'clay', {}), (24, -25, 'clay', {}), (23, -26, 'terracotta', {})): F.put(x, Y, z, n, **st)
    F.chest(34, Y, -22, 'west', 'comum', 'barrel'); F.chest(22, Y, -28, 'east', 'comum'); F.hang(26, -27, Y, 1); F.cage(26, Y, -29, 1, 'chiseled_sandstone')
    # inside the giant that poured: the offering was put in his lap, from below
    for y in range(Y, -4): F.put(1, y, -24, 'cut_sandstone' if y % 3 else 'chiseled_sandstone')
    for y in range(Y + 3, 5): F.put(1, y, -23, 'ladder', facing='south', waterlogged=False)
    F.put(1, 4, -24, 'cut_sandstone'); F.chest(1, 4, -20, 'north', 'tesouro'); F.candle(0, 4, -20, 3, True, 'yellow_'); F.candle(2, 4, -20, 2, True, 'yellow_')
    F.edge(('ante', 'passo', 'esquife', 'oleiro', 'escada'), .11, [('sandstone_slab', dict(type='bottom', waterlogged=False), 3), ('decorated_pot', {}, 2), ('skeleton_skull', {}, 1), ('cobweb', {}, 1), ('dead_bush_', {}, 0)]); F.webs(('ante', 'passo', 'escada', 'esquife'), .05); F.drips(('cisterna',), .02, 'hanging_roots', 1, waterlogged=False)
    # ---- above: the little dome over the stair; a colonnade that fell; the beast they came with
    for x in range(23, 34):
        for z in range(-1, 10):
            for y in range(2, 12): F.put(x, y, z, 'air')
            if F.air.get((x, 1, z)) is None: F.put(x, 1, z, 'cut_sandstone' if (x + z) % 2 else 'smooth_sandstone'); F.put(x, 0, z, 'sandstone')
    for x in range(24, 33):
        for z in range(0, 9):
            d = max(abs(x - 28), abs(z - 4)); arch = (abs(x - 28) < 2 or abs(z - 4) < 2)
            if d == 4:
                for y in range(2, 8):
                    if arch and y < 6 or abs(x - 28) == 2 and y < 5 and z in (0, 8) or abs(z - 4) == 2 and y < 5 and x in (24, 32): continue
                    F.put(x, y, z, 'chiseled_sandstone' if y == 6 and arch else 'cut_sandstone' if (x + y + z) % 4 else 'sandstone')
            R = math.hypot(x - 28, z - 4)
            for y in range(8, 16):
                q = math.hypot(R, max(0, y - 9) * .78)
                if (3.2 < q < 4.35 or y == 15 and R < 1) and not (x > 29 and z > 5 and y > 9): F.put(x, y, z, 'waxed_cut_copper' if y > 12 else 'blue_concrete' if y == 9 else 'smooth_sandstone')
    for x in range(23, 34):
        for z in range(-1, 10):
            if max(abs(x - 28), abs(z - 4)) == 5 and (x + z) % 2 == 0 and abs(x - 28) > 1 and abs(z - 4) > 1: F.put(x, 7, z, 'sandstone_slab', type='bottom', waterlogged=False)
    for x in (25, 31): F.put(x, 2, 1, 'sandstone_wall', up=True, waterlogged=False); F.put(x, 3, 1, 'lantern', hanging=False, waterlogged=False)
    for k in range(20):
        a = math.radians(18 * k + 9); d = 24.5; x, z = d * math.sin(a), d * math.cos(a)
        if z > 12 and abs(x) < 15 or math.hypot(x - 28, z - 4) < 8.5 or z < -16 and abs(x) < 20: continue
        g = S.top(x, z, 6); H = (7, 3, 5, 1, 8, 2, 6)[k % 7]; x, z = math.floor(x), math.floor(z)
        F.put(x, g, z, 'chiseled_sandstone')
        for s, (dx, dz) in WAY.items(): F.put(x + dx, S.top(x + dx, z + dz, 6), z + dz, 'sandstone_stairs', facing=BACK[s], half='bottom', shape='straight', waterlogged=False)
        for y in range(1, H): F.put(x, g + y, z, 'cut_sandstone' if y % 3 else 'sandstone')
        if H > 5: F.put(x, g + H, z, 'chiseled_sandstone'); [F.put(x + dx, g + H, z + dz, 'sandstone_stairs', facing=BACK[s], half='top', shape='straight', waterlogged=False) for s, (dx, dz) in WAY.items()]; F.put(x, g + H + 1, z, 'waxed_cut_copper_slab', type='bottom', waterlogged=False)
        elif H < 4:
            m = math.hypot(x, z); dx, dz = (1, 0) if abs(x) > abs(z) else (0, 1)
            for i in range(2, 7): q = (x + (dx * i if x > 0 else -dx * i), z + (dz * i if z > 0 else -dz * i)); F.put(q[0], S.top(*q, 6), q[1], 'cut_sandstone') if i != 4 and math.hypot(*q) < 38 else None
    bx, bz = -29, 20                                                              # ribs as tall as a house, half in the sand
    for i in range(9):
        x = bx - 6 + i * 1.5; g = 1; H = 7.5 - abs(i - 3.5) * .9; W = 4.4 - abs(i - 3.5) * .45
        if i in (6,): continue
        for s in (-1, 1):
            last = None
            for t in np.linspace(0, 1, 15):
                a = t * math.pi * .55; c = (x + .25 * s, g + math.sin(a * 1.02) * H * .95, bz + s * (W * math.cos(a) + .6)); c = tuple(int(math.floor(v)) for v in c)
                if c != last and not (i == 2 and s > 0 and t > .6) and math.hypot(c[0], c[2]) < 38.5: F.put(*c, 'bone_block', axis='y' if t < .6 else 'z')
                last = c
    for i in range(16): x = bx - 7 + i; F.put(x, 1 + (i % 3 == 0) + (4 < i < 11), bz, 'bone_block', axis='x') if math.hypot(x, bz) < 38.5 else None
    for dx in range(0, 4):
        for dz in range(-1, 2):
            for dy in range(1, 4 - dx // 2): F.put(bx + 11 + dx, dy, bz + dz, 'bone_block', axis='x') if not (dy == 2 and dz and dx == 1) else F.put(bx + 11 + dx, dy, bz + dz, 'black_terracotta')
    F.chest(bx - 1, S.top(bx - 1, bz + 2, 1), bz + 2, 'north', 'comum', 'barrel')


# ------------------------------------------------------------------------------------------------------------------------------ VII: the square
def praca(F, S, seat):
    """When the sky fell the city went down a storey. The street is still there, with its doors, and some of those doors open."""
    r = F.rng; Y = -12
    for x in range(-28, -21):
        for z in range(-4, 15):
            for y in range(3, 10):
                if S.get(x, y, z) not in ('air',): F.put(x, y, z, 'air')
            F.put(x, 2, z, 'mossy_cobblestone' if (x * 3 + z) % 5 == 0 else 'stone_bricks')
    F.steps(-26, 2, 12, 'north', 15, 3, 'escada', ('stone_brick_stairs', 'mossy_stone_brick_stairs', 'cobblestone_stairs'))
    F.box(-29, Y, -10, -21, Y + 4, -3, 'ante'); F.hall(-25, -16, -25, -11, Y, 4, 1, 'passo')
    F.box(-32, Y, -23, 28, Y + 6, -17, 'rua')
    N = {-26: 4, -14: 4, -2: 4, 10: 4, 22: 4}; M_ = {-12: 4, 4: 4, 18: 4}
    for x, w in N.items(): F.box(x, Y, -24, x, Y + 1, -24, 'porta'); F.box(x - w, Y, -32, x + w, Y + 3, -25, f'casa{x}')
    for x, w in M_.items(): F.box(x, Y, -16, x, Y + 1, -16, 'porta'); F.box(x - w, Y, -15, x + w, Y + 3, -9, f'casa{x}')
    F.cave((33, Y + 1, -19), (38, Y + 1, -13), 4.4, 'estrela')
    brick = [('stone_bricks', 5), ('cracked_stone_bricks', 3), ('mossy_stone_bricks', 3), ('tuff_bricks', 1)]; pave = [('cobblestone', 4), ('mossy_cobblestone', 3), ('stone_bricks', 2), ('gravel', 1)]; roof = [('cobblestone', 2), ('rooted_dirt', 3), ('mossy_cobblestone', 2), ('stone_bricks', 2)]
    plaster = [('calcite', 3), ('diorite', 2), ('stone_bricks', 2), ('mossy_stone_bricks', 1)]; wood = [('dark_oak_planks', 3), ('spruce_planks', 2), ('mossy_cobblestone', 1)]
    skins = {'escada': (brick, brick, brick), 'ante': (brick, pave, brick), 'passo': (brick, pave, brick), 'rua': (brick, pave, roof), 'porta': (brick, brick, brick), 'estrela': ([('smooth_basalt', 3), ('calcite', 2), ('blackstone', 2), ('obsidian', 1)], [('smooth_basalt', 3), ('blackstone', 1), ('obsidian', 1)], [('smooth_basalt', 2), ('obsidian', 1), ('calcite', 1)])}
    for x in [*N, *M_]: skins[f'casa{x}'] = (plaster if x % 4 else brick, wood, [('dark_oak_planks', 3), ('spruce_planks', 1)])
    F.seal(skins); F.vault(('ante', 'passo', 'escada'), 'stone_brick_stairs')
    for x in range(-29, -20):                                                     # a parapet round the hole in the pavement
        for z in range(1, 15):
            if (x in (-28, -22) and z < 14 or z == 1 and -28 <= x <= -22) and (x * 7 + z * 3) % 6: F.put(x, 3, z, 'mossy_stone_brick_wall' if (x + z) % 3 else 'stone_brick_wall', up=True, waterlogged=False)
    for x in (-28, -22): F.put(x, 3, 13, 'stone_bricks'); F.put(x, 4, 13, 'soul_lantern', hanging=False, waterlogged=False)
    F.hang(-25, -6, Y, 1); F.chest(-29, Y, -9, 'south', 'comum', 'barrel'); F.chest(-21, Y, -4, 'west', 'comum', 'barrel')
    # the street: fronts of houses, each with its door, window and lintel; posts with lamps; what came through the roof
    for side, doors, zw, f in (('n', N, -24, 'south'), ('s', M_, -16, 'north')):
        zi = zw + (1 if side == 'n' else -1)
        for x, w in doors.items():
            for y in range(Y, Y + 7):
                for i in (-w - 1, w + 1):
                    if F.open(x + i, y, zi) and side == 'n' or F.open(x + i, y, zi): F.put(x + i, y, zi, 'stripped_dark_oak_log', axis='y')
            for i in range(-w, w + 1):
                F.put(x + i, Y + 4, zw, 'stripped_dark_oak_log', axis='x')
                if F.open(x + i, Y + 4, zi) and abs(i) < 2: F.put(x + i, Y + 3, zi, 'dark_oak_stairs', facing=BACK[f], half='bottom', shape='straight', waterlogged=False)
                if abs(i) == 3: F.put(x + i, Y + 1, zw, 'brown_stained_glass_pane' if (x + i) % 3 else 'iron_bars', waterlogged=False, east=True, west=True, north=False, south=False)
                if y and abs(i) in (1, 2) and r.random() < .5: F.put(x + i, Y + 5, zw, 'cracked_stone_bricks')
            for k in (0, 1): F.put(x - 1, Y + k, zw, 'stripped_dark_oak_log', axis='y'); F.put(x + 1, Y + k, zw, 'stripped_dark_oak_log', axis='y')
            if x in (-14, 18, 22): F.put(x, Y, zw, 'dark_oak_door', facing=f, half='lower', hinge='left', open=False, powered=False); F.put(x, Y + 1, zw, 'dark_oak_door', facing=f, half='upper', hinge='left', open=False, powered=False)
    for i, x in enumerate((-30, -20, -8, 7, 16, 27)):
        z = -18 if i % 2 else -22
        for k in range(3): F.put(x, Y + k, z, 'polished_blackstone_wall', up=True, waterlogged=False)
        F.put(x, Y + 3, z, 'lantern' if i % 3 else 'soul_lantern', hanging=False, waterlogged=False)
    for cx, R in ((-7, 3.2), (13, 2.8), (24, 2.2)):                               # heaps under the places where the roof gave way
        for x in range(-4, 5):
            for z in range(-3, 4):
                h = R - .75 * math.hypot(x, z) + .6 * math.sin(x * 2.1 + z + cx)
                for k in range(int(h)):
                    if F.open(cx + x, Y + k, -20 + z) and abs(z + (1 if cx < 0 else -2)) > .5: F.put(cx + x, Y + k, -20 + z, ('mossy_cobblestone', 'cobblestone', 'gravel', 'cracked_stone_bricks')[int(r.integers(4))])
    F.cage(1, Y, -20, 0, 'mossy_stone_bricks', lit=7)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)): F.put(1 + dx, Y, -20 + dz, 'mossy_stone_brick_stairs', facing={(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[dx, dz], half='bottom', shape='straight', waterlogged=False)   # the fountain
    # behind the doors
    def things(*rows):
        for x, y, z, n, st in rows: F.put(x, Y + y, z, n, **st)
    bar = dict(facing='up', open=False); top = dict(type='top', waterlogged=False); st = lambda f: dict(facing=f, half='bottom', shape='straight', waterlogged=False)
    things(*((x, 0, -29, 'dark_oak_slab', top) for x in range(-30, -25)), (-30, 0, -32, 'barrel', bar), (-29, 0, -32, 'barrel', bar), (-30, 1, -32, 'barrel', dict(facing='south', open=False)), (-28, 0, -27, 'spruce_stairs', st('north')), (-26, 1, -29, 'skeleton_skull', dict(rotation=2, powered=False)), (-24, 0, -28, 'dark_oak_slab', top), (-24, 1, -28, 'candle', dict(candles=2, lit=True, waterlogged=False)), (-23, 0, -28, 'spruce_stairs', st('east')))
    F.chest(-28, Y, -32, 'south', 'comum', 'barrel')                              # the tavern
    things((-18, 0, -32, 'smoker', dict(facing='south', lit=False)), (-17, 0, -32, 'furnace', dict(facing='south', lit=False)), (-16, 0, -32, 'bricks', {}), (-16, 1, -32, 'brick_wall', dict(up=True, waterlogged=False)), (-10, 0, -32, 'hay_block', dict(axis='x')), (-10, 0, -31, 'hay_block', dict(axis='z')), (-13, 0, -29, 'dark_oak_slab', top), (-12, 0, -29, 'dark_oak_slab', top), (-12, 1, -29, 'decorated_pot', dict(facing='south', cracked=False, waterlogged=False)))
    for x in range(-6, 3):                                                        # this one the street fell into
        for z in range(-32, -24):
            for k in range(int(3.2 - .5 * math.hypot(x + 3, z + 30) + math.sin(x * 1.7 + z))): F.put(x, Y + k, z, ('cobblestone', 'mossy_cobblestone', 'rooted_dirt', 'gravel')[int(r.integers(4))]) if F.open(x, Y + k, z) else None
    F.chest(2, Y, -26, 'west', 'comum')
    for z in (-31, -28): F.put(6, Y, z, 'iron_bars', waterlogged=False); F.put(6, Y + 1, z, 'iron_bars', waterlogged=False)
    things((14, 0, -32, 'anvil', dict(facing='west')), (12, 0, -32, 'smithing_table', {}), (11, 0, -32, 'grindstone', dict(face='floor', facing='south')), (7, 0, -32, 'target', {}), (10, 0, -29, 'dark_oak_slab', top), (11, 0, -29, 'dark_oak_slab', top), (10, 1, -29, 'candle', dict(candles=3, lit=True, waterlogged=False)), (14, 0, -28, 'polished_blackstone_wall', dict(up=True, waterlogged=False)), (14, 1, -28, 'iron_bars', dict(waterlogged=False)))
    F.chest(8, Y, -32, 'south', 'reserva')                                        # the watch
    F.cage(22, Y, -29, 1, 'rooted_dirt'); F.chest(26, Y, -32, 'west', 'comum'); things((18, 0, -32, 'red_bed', dict(facing='north', part='head', occupied=False)), (18, 0, -31, 'red_bed', dict(facing='north', part='foot', occupied=False)), (20, 0, -32, 'chiseled_bookshelf', {'facing': 'south', **{f'slot_{i}_occupied': i % 2 == 0 for i in range(6)}}))
    for x in range(-16, -7):                                                      # books
        for k in range(3): F.put(x, Y + k, -9, 'bookshelf') if (x * 3 + k) % 5 else F.put(x, Y + k, -9, 'cobweb')
    things((-13, 0, -12, 'dark_oak_slab', top), (-12, 0, -12, 'dark_oak_slab', top), (-11, 0, -12, 'dark_oak_slab', top), (-12, 1, -12, 'candle', dict(candles=4, lit=True, waterlogged=False)), (-16, 0, -15, 'lectern', dict(facing='south', has_book=False, powered=False)), (-8, 0, -14, 'cartography_table', {}), (-12, 0, -13, 'dark_oak_stairs', st('north')))
    F.chest(-16, Y, -12, 'east', 'comum')
    things((8, 0, -9, 'loom', dict(facing='west')), (0, 0, -9, 'red_bed', dict(facing='south', part='head', occupied=False)), (0, 0, -10, 'red_bed', dict(facing='south', part='foot', occupied=False)), (2, 0, -9, 'white_bed', dict(facing='south', part='head', occupied=False)), (2, 0, -10, 'white_bed', dict(facing='south', part='foot', occupied=False)), (4, 0, -9, 'barrel', bar), (4, 1, -9, 'candle', dict(candles=1, lit=True, waterlogged=False)), (8, 0, -12, 'flower_pot', {}))
    for x in range(14, 23, 2): F.niche(x, Y + 1, -9, 'south', 'stone_bricks', ('candle', dict(candles=2, lit=True, waterlogged=False)), ('skeleton_skull', {}))
    F.cage(18, Y, -11, 0, 'mossy_cobblestone'); F.chest(22, Y, -10, 'west', 'comum', 'barrel')
    # at the end of the street, a splinter of what fell: nobody lived to tell that it had broken
    for x in range(29, 33):
        for z in range(-21, -18):
            for y in range(Y, Y + 3): F.put(x, y, z, ('gravel', 'cobblestone', 'mossy_cobblestone')[int(r.integers(3))] if x == 29 or x == 30 and r.random() < .7 else 'air')
    for (x, y, z), v in list(F.air.items()):
        if v == 'estrela' and F.open(x, y, z):
            d = abs(x - 38) * .9 + abs(z + 12) * .8 + abs(y - Y - 2) * 1.1
            if d < 3.4: F.put(x, y, z, 'crying_obsidian' if d < 1.6 else 'obsidian' if r.random() < .6 else 'blackstone')
            elif d < 5.2 and F.wall(x, y - 1, z) and r.random() < .5: F.put(x, y, z, 'purple_candle', candles=int(r.integers(1, 4)), lit=True, waterlogged=False) if F.S.solid(x, y - 1, z) else None
    gy = F.floor(34, -17, Y + 1); F.chest(34, gy, -17, 'west', 'tesouro')
    F.edge(('rua', 'ante', 'passo'), .15, [('mossy_cobblestone_slab', dict(type='bottom', waterlogged=False), 3), ('mossy_stone_brick_stairs', {}, 2), ('moss_carpet', {}, 4), ('skeleton_skull', {}, .7), ('decorated_pot', {}, .7)])
    F.edge([f'casa{x}' for x in [*N, *M_]], .07, [('cobweb', {}, 2), ('moss_carpet', {}, 2), ('decorated_pot', {}, 1)]); F.webs(('rua', *[f'casa{x}' for x in [*N, *M_]]), .05); F.drips(('rua', 'ante'), .11, 'hanging_roots', 1, waterlogged=False)
    # ---- above: green over everything that stands, stalls of the market, the arch of the city
    F.ivy(.10, 4, 30, lambda x, z: math.hypot(x, z) > 23, 9)
    for x0, z0, c in ((-16, 31, 'red'), (-9, 34, 'brown'), (16, 30, 'green')):
        g = S.top(x0, z0, 5)
        for dx in (0, 4):
            for dz in (0, 2): [F.put(x0 + dx, g + k, z0 + dz, 'spruce_fence', waterlogged=False) for k in range(3 if (dx, dz) != (4, 2) else 2)]
        for dx in range(5):
            for dz in range(3):
                if math.sin(dx * 2.3 + dz * 1.7 + x0) < .55: F.put(x0 + dx, g + 3, z0 + dz, (c if dx % 2 == 0 else 'white') + '_wool')
        for dx in (1, 2, 3): F.put(x0 + dx, g, z0, 'spruce_slab', type='top', waterlogged=False)
        F.put(x0 + 2, g, z0 + 2, 'barrel', **bar); F.pot(x0 + 1, g, z0 + 1)
    F.chest(-13, S.top(-13, 32, 5), 32, 'south', 'comum', 'barrel')
    for s, H in ((-1, 12), (1, 7)):                                               # the arch by which one came in
        x0 = 6 * s; g = S.top(x0, 36, 4)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for y in range(0, H + int(1.5 * math.sin(dx * 2 + dz))): F.put(x0 + dx, g - 1 + y, 36 + dz, F.pick(brick, dx, y, dz)) if y < 1 or max(abs(dx), abs(dz)) == 1 or y == H - 1 else F.put(x0 + dx, g - 1 + y, 36 + dz, 'cobblestone')
        for dx in (-2, 2): F.put(x0 + dx, g, 36, 'stone_brick_stairs', facing='east' if dx < 0 else 'west', half='bottom', shape='straight', waterlogged=False)
        if s < 0:
            for t in np.linspace(0, 1.05, 14):
                x, y = -6 * math.cos(t), g + H - 2 + 5.5 * math.sin(t)
                for dz in (-1, 0, 1):
                    for k in (0, 1): F.put(x + .3, y + k, 36 + dz, F.pick(brick, x, y, dz))
    F.ivy(.14, 4, 20, lambda x, z: z > 33, 6)
    for x in N: F.put(x, Y, -25, 'air')                                           # the way in of each house stays free
    for x in M_: F.put(x, Y, -15, 'air')


ALL = {'torre': torre, 'capela': capela, 'circulo': circulo, 'seara': seara, 'poco': poco, 'praca': praca, 'nave': lugar_nave.nave}


def high_place(F, S, got, grade, least):
    """Something for who climbs to where the stairs still go."""
    at = sorted((c for c in got if c[1] >= least and S.get(*c) == 'air' and S.solid(c[0], c[1] - 1, c[2]) and S.get(c[0], c[1] + 1, c[2]) == 'air'), key=lambda c: (-c[1], c))
    for c in at:
        side = [s for s, (dx, dz) in WAY.items() if (c[0] + dx, c[1], c[2] + dz) in got]
        if len(side) in (1, 2): F.chest(*c, side[0], grade); return c
    return None


def finish(name, blocks, extra, half, seat):
    """Everything above, and how deep the template goes now."""
    if name not in ALL: return 0
    S = lugar_detalhe.Site(blocks, half, 0, 5); F = Fundo(S, extra, name); ALL[name](F, S, seat); F.glimmer(colour={'circulo': 'light_blue_', 'nave': 'red_'}.get(name, ''))
    start = (0, 2, lugar_nave.DOOR - 2) if name == 'nave' else (0, max(y for y in range(12) if S.solid(0, y - 1, half - 8) or y == 0), half - 8); got = reach(S, start)
    if name == 'torre': print('  no alto:', high_place(F, S, got, 'reserva', 20))
    beside = lambda q: any((q[0] + dx, q[1] + dy, q[2] + dz) in got for dx, dz in WAY.values() for dy in (-2, -1, 0, 1)) or (q[0], q[1] + 1, q[2]) in got
    for x, y, z, grade in F.marks['bau']: print('  bau', grade, (x, y, z), 'chega' if beside((x, y, z)) else 'so cavando', S.get(x, y + 1, z))
    for g in F.marks['gerador']: print('  gerador', g, 'do assento', round(math.dist(g[:3], (seat[0] - half, seat[1], seat[2] - half)), 1), 'chega' if beside(g[:3]) else 'NAO CHEGA')
    print('  pisavel embaixo:', sum(1 for c in got if c[1] < 0), 'de', sum(1 for c in F.air if F.stands(*c) and c[1] < 0 and F.open(*c)))
    if name == 'poco':                                                           # half steps one over the other made a saw of every upright edge: dressed stone instead
        step = lambda q: blocks.get(q, ('', {}))[0].endswith('sandstone_stairs') and blocks[q]
        for (x, y, z), b in list(blocks.items()):
            if y < 3 or not step((x, y, z)) or step((x, y - 1, z)) and step((x, y - 1, z))[1].get('facing') == b[1].get('facing'): continue
            k = 1
            while step((x, y + k, z)) and step((x, y + k, z))[1].get('facing') == b[1].get('facing'): k += 1
            if k > 2:
                for i in range(k): blocks[x, y + i, z] = ('chiseled_sandstone' if i in (0, k - 1) else 'cut_sandstone', {})
    if name == 'praca':                                                          # boards that nothing holds fell long ago
        held, todo = set(), [k for k in blocks if k[1] <= 2 and blocks[k][0] != 'air']; held.update(todo)
        while todo:
            x, y, z = todo.pop()
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x + d[0], y + d[1], z + d[2])
                if q in blocks and q not in held and blocks[q][0] != 'air': held.add(q); todo.append(q)
        for k, b in list(blocks.items()):
            if b[0] != 'air' and k not in held: blocks[k] = ('air', {})
    return -min(0, min(p[1] for p in blocks))
