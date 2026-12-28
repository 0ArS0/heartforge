"""The Coração de Brasa (tier/Lair): a heart of fire under a cracked black shell, in a bowl of obsidian, held by four golden claws. This is the
Ninho and the cold heart (0); the greater forms, from Toca to Trono, and the four pieces that raise them are sculptures of looks3d/covil.py.
Writes textures/block/ember_heart*.png (+ the glow's .mcmeta), models, blockstates, recipes and tags of all of it.

usage: python gen_lair.py
"""
import json, math, os, random
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src', 'main', 'resources')
A = os.path.join(RES, 'assets', 'comamigos_balance')
NS = 'comamigos_balance:block/'


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


def noise(size, ramp, seed, grain=2):
    """Pixel art stone: a few tones in clumps, lit from the top left."""
    rnd = random.Random(seed)
    im = Image.new('RGBA', (size, size))
    cells = {(x, y): rnd.random() for x in range(size // grain + 1) for y in range(size // grain + 1)}
    for x in range(size):
        for y in range(size):
            v = cells[x // grain, y // grain] * 0.55 + rnd.random() * 0.2 + (1 - (x + y) / (2 * size)) * 0.35
            im.putpixel((x, y), ramp[min(len(ramp) - 1, int(v * len(ramp)))] + (255,))
    return im


OBSIDIAN = [(13, 9, 20), (20, 14, 31), (28, 20, 43), (39, 28, 58), (57, 42, 80)]
GOLD = [(98, 58, 14), (146, 92, 20), (196, 134, 32), (232, 178, 52), (255, 222, 112)]
CRUST = [(24, 13, 15), (34, 18, 19), (47, 24, 22), (64, 32, 26), (84, 42, 30)]
COLD = [(36, 30, 32), (48, 40, 42), (62, 52, 52), (80, 68, 66)]


def ember(frames=16):
    """The living heart: dark crust over fire, and the light that swells twice, as a heart does, then rests."""
    size, sheet = 16, Image.new('RGBA', (16, 16 * frames))
    rnd = random.Random(7)
    crust = {(x, y): rnd.random() for x in range(size) for y in range(size)}
    vein = [[abs(math.sin(x * 0.9 + 2.2 * math.sin(y * 0.55)) + 0.5 * math.sin(y * 1.1 + x * 0.3)) for x in range(size)] for y in range(size)]
    for f in range(frames):
        t = f / frames
        beat = max(math.exp(-((t - 0.12) / 0.07) ** 2), 0.7 * math.exp(-((t - 0.34) / 0.08) ** 2))
        for x in range(size):
            for y in range(size):
                v = vein[y][x] - 0.42 * beat + crust[x // 2, y // 2] * 0.3
                c = (255, 236, 150) if v < 0.05 else (255, 196, 74) if v < 0.4 else (252, 146, 34) if v < 0.9 else (232, 96, 18) if v < 1.3 else (204, 62, 14)
                sheet.putpixel((x, y + f * size), c + (255,))
    return sheet


def box(a, b, tex, shade=True, light=0, uv=None):
    faces = {}
    for d in ('north', 'south', 'east', 'west', 'up', 'down'):
        w = (b[2] - a[2]) if d in ('east', 'west') else (b[0] - a[0])
        h = (b[2] - a[2]) if d in ('up', 'down') else (b[1] - a[1])
        if uv == 'world':                                                     # the paint runs on from one box to the next
            u, v = (a[2] if d in ('east', 'west') else a[0]), (a[2] if d in ('up', 'down') else 16 - b[1])
            faces[d] = {'uv': [max(0, u), max(0, v), min(16, u + w), min(16, v + h)], 'texture': '#' + tex}
            if light:
                faces[d]['neoforge_data'] = {'block_light': light, 'sky_light': light, 'ambient_occlusion': False}
            continue
        u, v = (uv or (int(a[0] * 3 + a[2]) % max(1, int(17 - w)), int(a[1] * 5) % max(1, int(17 - h))))
        faces[d] = {'uv': [u, v, min(16, u + w), min(16, v + h)], 'texture': '#' + tex}
        if light:
            faces[d]['neoforge_data'] = {'block_light': light, 'sky_light': light, 'ambient_occlusion': False}
    return {'from': list(a), 'to': list(b), 'faces': faces, 'shade': shade}


def lava(x, y, z):
    """Is this point of the cube (-1..1) inside the heart? Two lobes over a point, deeper in the middle than at the rims."""
    y = y * 1.12 + 0.12
    x, z = x * 1.12, z * 1.25
    a = x * x + 2.0 * z * z + y * y - 1
    return a ** 3 - x * x * y ** 3 - 0.12 * z * z * y ** 3 <= 0


def heart(level, bottom):
    """The heart in voxels: fire inside, and over it a dark shell broken in plates. The higher the level, the bigger it is and the wider the cracks."""
    k, n, deep = max(level, 1), 11, 9
    s = (5.2 + 0.62 * k) / n                                                  # side of a voxel
    full = {(x, y, z) for x in range(n) for y in range(n) for z in range(deep)
            if lava((x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1, ((z + .5) - deep / 2) / n * 2)}
    low = min(y for _, y, _ in full)
    pos = lambda x, y, z: (8 + (x - n / 2) * s, bottom + (y - low) * s, 8 + (z - deep / 2) * s)
    side = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    skin = sorted(v for v in full if any((v[0] + a, v[1] + b, v[2] + c) not in full for a, b, c in side))
    rnd, seeds = random.Random(11), []
    for v in rnd.sample(skin, len(skin)):                                     # the plates: every voxel of skin belongs to its nearest seed
        if all(math.dist(v, o) > 3.1 for o in seeds):
            seeds.append(v)
    def plate(v):
        d = sorted((math.dist(v, o), i) for i, o in enumerate(seeds))
        return d[0][1] if d[1][0] - d[0][0] > (0.65 + 0.2 * level if level else 0.2) else None
    of = {v: plate(v) for v in skin}
    e, glow = [], 15 if level else 0
    for y in range(n):                                                        # fire: each layer in the fewest boxes
        left = {(x, z) for x, yy, z in full if yy == y}
        while left:
            x0, z0 = min(left, key=lambda c: (c[1], c[0]))
            x1, z1 = x0, z0
            while (x1 + 1, z0) in left: x1 += 1
            while all((x, z1 + 1) in left for x in range(x0, x1 + 1)): z1 += 1
            left -= {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
            b = box(pos(x0, y, z0), pos(x1 + 1, y + 1, z1 + 1), 'heart', not level, glow, 'world')
            for d, (a, c) in {'up': (1, 0), 'down': (-1, 0)}.items():
                if all((x, y + a, z) in full for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)):
                    del b['faces'][d]
            e.append(b)
    out = 0.22                                                                # shell: runs of the same plate, a little proud of the fire
    for y in range(n):
        for z in range(deep):
            x = 0
            while x < n:
                if of.get((x, y, z)) is None:
                    x += 1
                    continue
                x1 = x
                while of.get((x1 + 1, y, z)) == of[x, y, z]: x1 += 1
                a, b = pos(x, y, z), pos(x1 + 1, y + 1, z + 1)
                e.append(box([v - out for v in a], [v + out for v in b], 'crust', True, 0, 'world'))
                e[-1]['faces'] = {d: f for d, f in e[-1]['faces'].items() if any((q + {'east': 1, 'west': -1}.get(d, 0), y + {'up': 1, 'down': -1}.get(d, 0),
                                  z + {'south': 1, 'north': -1}.get(d, 0)) not in full for q in range(x, x1 + 1)) or d in ('east', 'west')}
                x = x1 + 1
    top = bottom + (max(y for _, y, _ in full) - low) * s
    e += [box((7.1, top - 0.6, 7.3), (8.3, top + 1.0, 8.5), 'crust'), box((7.4, top + 1.0, 7.5), (8.6, top + 1.7, 8.4), 'crust')]   # the vessel
    return e


def model(level):
    hot = level > 0
    k = max(level, 1)
    e = []
    # the bowl: a foot, a broken shell of obsidian higher at the corners
    e += [box((4, 0, 4), (12, 1, 12), 'stone'), box((3, 1, 3), (13, 3, 13), 'stone'), box((2, 3, 3), (14, 4, 13), 'stone'), box((3, 3, 2), (13, 4, 14), 'stone')]
    for x, z in ((2, 3), (12, 3), (2, 10), (12, 10)):
        e.append(box((x, 4, z), (x + 2, 5 + (x + z) % 3 * 0.5, z + 3), 'stone'))
    for x, z in ((4, 2), (9, 2), (4, 12), (9, 12)):
        e.append(box((x, 4, z), (x + 3, 5 + (x * z) % 2 * 0.7, z + 2), 'stone'))
    # golden band
    for a, b in (((2.8, 2.2, 2.8), (13.2, 3.1, 3.4)), ((2.8, 2.2, 12.6), (13.2, 3.1, 13.2)), ((2.8, 2.2, 3.4), (3.4, 3.1, 12.6)), ((12.6, 2.2, 3.4), (13.2, 3.1, 12.6))):
        e.append(box(a, b, 'gold'))
    # what burns at the bottom of the bowl
    e.append(box((4, 4, 4), (12, 4.4, 12), 'heart', not hot, 15 if hot else 0, 'world'))
    e += heart(level, 4.6)
    c = 8
    # four claws of gold, taller with each level
    up = 5.5 + 0.75 * k
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        def at(d, w, y0, y1, tex='gold'):
            x0, z0 = c + sx * d - w / 2, c + sz * d - w / 2
            return box((round(x0, 2), y0, round(z0, 2)), (round(x0 + w, 2), y1, round(z0 + w, 2)), tex)
        e += [at(5.0, 1.5, 3.4, 6), at(4.9, 1.2, 6, up), at(4.3, 0.9, up, up + 1.3)]
        if level >= 3:
            e.append(at(3.8, 0.6, up + 1.3, up + 2.2))
    if level >= 5:                                                             # the crown of the throne
        for dx, dz in ((0, -5.6), (0, 5.6), (-5.6, 0), (5.6, 0)):
            e.append(box((c + dx - 0.6, 4.5, c + dz - 0.6), (c + dx + 0.6, 9.5, c + dz + 0.6), 'gold'))
            e.append(box((c + dx - 0.35, 9.5, c + dz - 0.35), (c + dx + 0.35, 11, c + dz + 0.35), 'heart', False, 15))
    for b in e:
        for q in ('from', 'to'):
            b[q] = [round(v, 3) for v in b[q]]
        for f in b['faces'].values():
            f['uv'] = [round(v, 3) for v in f['uv']]
    return {'parent': 'minecraft:block/block', 'render_type': 'minecraft:solid',
            'textures': {'particle': NS + 'ember_heart_stone', 'stone': NS + 'ember_heart_stone', 'gold': NS + 'ember_heart_gold', 'crust': NS + 'ember_heart_crust',
                         'heart': NS + ('ember_heart' if hot else 'ember_heart_cold')}, 'elements': e}


if __name__ == '__main__':
    tex = os.path.join(A, 'textures', 'block')
    os.makedirs(tex, exist_ok=True)
    noise(16, OBSIDIAN, 3).save(os.path.join(tex, 'ember_heart_stone.png'))
    noise(16, GOLD, 5, 1).save(os.path.join(tex, 'ember_heart_gold.png'))
    noise(16, CRUST, 21, 1).save(os.path.join(tex, 'ember_heart_crust.png'))
    noise(16, COLD, 9).save(os.path.join(tex, 'ember_heart_cold.png'))
    ember().save(os.path.join(tex, 'ember_heart.png'))
    save(os.path.join(tex, 'ember_heart.png.mcmeta'), {'animation': {'frametime': 2, 'interpolate': True}})
    for n in range(2):
        with open(os.path.join(A, 'models', 'block', f'ember_heart_{n}.json'), 'w', encoding='utf8', newline='\n') as f:
            json.dump(model(n), f, separators=(',', ':'))
    turn = {'south': 0, 'west': 90, 'north': 180, 'east': 270}
    var = {f'nivel={n},facing={f}': {'model': f'{NS}ember_heart_{n}', 'y': y} for n in range(2) for f, y in turn.items()}
    for n in range(2, 6):
        save(os.path.join(A, 'models', 'block', f'ember_lair_{n}.json'), {'loader': 'comamigos_balance:lair', 'form': str(n), 'render_type': 'minecraft:solid'})
        save(os.path.join(A, 'blockstates', f'ember_lair_{n}.json'), {'variants': {'': {'model': f'{NS}ember_lair_{n}'}}})
        var.update({f'nivel={n},facing={f}': {'model': f'{NS}ember_lair_{n}'} for f in turn})
    save(os.path.join(A, 'blockstates', 'ember_heart.json'), {'variants': var})
    save(os.path.join(A, 'models', 'item', 'ember_heart.json'), {'parent': NS + 'ember_heart_1'})
    # what it costs: obsidian, gold and bone are easy; the rest marks the era the form belongs to
    O, C, M, G, D = ('minecraft:' + q for q in ('obsidian', 'crying_obsidian', 'magma_block', 'gold_block', 'diamond_block'))
    B, F, N, S, H = ('minecraft:' + q for q in ('bone_block', 'blaze_rod', 'netherite_ingot', 'wither_skeleton_skull', 'chain'))
    # with dragons in the world the greater pieces ask for what only dragons give: bones (any carcass, IV), a skull (VI), steel and the heart of
    # one brought down (VII); without them, the plain recipes of before
    X, W = 'iceandfire:dragonbone', '#iceandfire:dragon_skulls'
    loaded = {'type': 'neoforge:mod_loaded', 'modid': 'iceandfire'}
    crown = {'E': 'minecraft:emerald_block', 'T': 'minecraft:nether_star', 'D': D, 'N': 'minecraft:netherite_block'}
    for name, pattern, key, *when in (
            ('ember_heart', ('OMO', 'GDG', 'OMO'), {'O': O, 'M': M, 'G': G, 'D': D}),
            ('lair_claws', ('B B', 'GDG', 'OOO'), {'B': B, 'G': G, 'D': D, 'O': O}),
            ('lair_ribs', ('BNB', 'BFB', 'GDG'), {'B': X, 'N': N, 'F': F, 'G': G, 'D': D}, loaded),
            ('lair_ribs_plain', ('BNB', 'BFB', 'GDG'), {'B': B, 'N': N, 'F': F, 'G': G, 'D': D}, {'type': 'neoforge:not', 'value': loaded}),
            ('lair_skull', ('NWN', 'HSH', 'DCD'), {'W': W, 'H': H, 'N': N, 'C': C, 'S': S, 'D': D}, loaded),
            ('lair_skull_plain', ('HNH', 'CSC', 'DND'), {'H': H, 'N': N, 'C': C, 'S': S, 'D': D}, {'type': 'neoforge:not', 'value': loaded}),
            ('lair_crown', ('ETE', 'AKA', 'DND'), {**crown, 'A': '#iceandfire:dragon_steels', 'K': '#iceandfire:dragon_hearts'}, loaded),
            ('lair_crown_plain', ('ETE', 'GKG', 'DND'), {**crown, 'G': G, 'K': 'minecraft:dragon_head'}, {'type': 'neoforge:not', 'value': loaded})):
        save(os.path.join(RES, 'data', 'comamigos_balance', 'recipe', name + '.json'), {**({'neoforge:conditions': when} if when else {}), 'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': list(pattern),
             'key': {k: {'tag': v[1:]} if v[0] == '#' else {'item': v} for k, v in key.items()}, 'result': {'id': 'comamigos_balance:' + name.removesuffix('_plain'), 'count': 1}})
        if name != 'ember_heart' and not name.endswith('_plain'):
            save(os.path.join(A, 'models', 'item', name + '.json'), {'parent': 'minecraft:block/block', 'loader': 'comamigos_balance:lair', 'form': name, 'render_type': 'minecraft:solid'})
    mine = ['comamigos_balance:ember_heart'] + [f'comamigos_balance:ember_lair_{n}' for n in range(2, 6)]
    tags = os.path.join(RES, 'data', 'minecraft', 'tags', 'block')
    path = os.path.join(tags, 'mineable', 'pickaxe.json')
    old = json.load(open(path, encoding='utf8'))['values']
    save(path, {'replace': False, 'values': old + [m for m in mine if m not in old]})
    save(os.path.join(RES, 'data', 'create', 'tags', 'block', 'non_movable.json'), {'replace': False, 'values': mine})
    print('faces:', [sum(len(b['faces']) for b in model(n)['elements']) for n in range(2)])
