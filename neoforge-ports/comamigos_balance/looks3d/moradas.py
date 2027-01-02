"""The places of the guardians as pages one can walk around: every block of the structure as the game has it (models of the player's own copy, one flat colour for
each piece, never the texture), light baked at the corners, the guardian at his post and a person beside him.
Used by guardioes_galeria.py.   usage: python moradas.py <game jar> <out.html> <torre|capela|circulo>"""
import base64
import gzip
import io
import json
import math
import os
import struct
import sys
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cavaleiro_rig as R  # noqa: E402
import covil_vol  # noqa: E402

RES = os.path.join(HERE, '..', 'src', 'main', 'resources')
GRAIN, GLOW, THIN, VOXEL, SOIL, BRICK, PLANK, BARK, TILE = range(9)
SOILS = ('grass_block', 'dirt', 'podzol', 'mud', 'gravel', 'moss_block', 'snow', 'dirt_path')
LAMPS = {'shroomlight': (9, 1.0), 'campfire': (8, 1.0), 'lantern': (7, .8), 'soul_lantern': (6, .8), 'candle': (4, .5)}      # reach in blocks, strength
TINT = {'torre': (.50, .55, .30), 'capela': (.36, .44, .22), 'circulo': (.38, .50, .36), 'seara': (.52, .55, .28), 'poco': (.60, .58, .36), 'praca': (.44, .56, .28), 'nave': (.5, .5, .5)}                       # what the land does to grass and leaves
DEEP = [0]                                                                       # layers of this place that lie under the ground
BOXES = {'chest': [((1, 0, 1), (15, 14, 15), (118, 82, 38)), ((7, 7, 15), (9, 11, 16), (150, 150, 146))], 'skeleton_skull': [((4, 0, 4), (12, 8, 12), (176, 174, 160))],
         'decorated_pot': [((1, 0, 1), (15, 16, 15), (132, 74, 54)), ((5, 16, 5), (11, 19, 11), (120, 66, 48))]}


def read_nbt(path):
    b, p = gzip.open(path).read(), 0

    def num(f):
        nonlocal p
        v = struct.unpack_from('>' + f, b, p)[0]
        p += struct.calcsize('>' + f)
        return v

    def text():
        nonlocal p
        n = num('H')
        p += n
        return b[p - n:p].decode('utf8')

    def value(t):
        if t in (1, 2, 3):
            return num('_bhi'[t])
        if t == 8:
            return text()
        if t == 9:
            k, n = num('b'), num('i')
            return [value(k) for _ in range(n)]
        d = {}
        while (k := num('b')):
            n = text()
            d[n] = value(k)
        return d
    num('b')
    text()
    return value(10)


class Models:
    """Blockstate -> quads in the block (0..16), with the colour of each and whether the neighbour may cover it."""
    def __init__(self, jar, tint):
        self.zip, self.tint, self.tex, self.known = zipfile.ZipFile(jar), tint, {}, {}

    def file(self, kind, name, ext='json'):
        space, _, path = name.rpartition(':')
        if space and space != 'minecraft':
            return open(os.path.join(RES, 'assets', space, kind, path + '.' + ext), 'rb').read()
        return self.zip.read('assets/minecraft/%s/%s.%s' % (kind, path, ext))

    def texture(self, name):
        if name not in self.tex:
            from PIL import Image
            im = np.asarray(Image.open(io.BytesIO(self.file('textures', name, 'png'))).convert('RGBA')).astype(float)
            self.tex[name] = im[:16, :16]                                          # the first picture of those that move
        return self.tex[name]

    def model(self, name):
        m = json.loads(self.file('models', name))
        if 'parent' in m and not m['parent'].startswith('builtin'):
            up = self.model(m['parent'])
            return {'textures': {**up['textures'], **m.get('textures', {})}, 'elements': m.get('elements', up['elements'])}
        return {'textures': m.get('textures', {}), 'elements': m.get('elements', [])}

    def parts(self, name, st):
        s = json.loads(self.file('blockstates', name))
        one = lambda v: v[0] if isinstance(v, list) else v
        fits = lambda w: any(map(fits, w['OR'])) if 'OR' in w else all(map(fits, w['AND'])) if 'AND' in w else all(st.get(k, 'false') in str(v).lower().split('|') for k, v in w.items())
        if 'variants' in s:
            for k, v in s['variants'].items():
                if all(st.get(q.split('=')[0]) == q.split('=')[1] for q in k.split(',') if q):
                    return [one(v)]
            return [one(next(iter(s['variants'].values())))]
        return [one(p['apply']) for p in s['multipart'] if 'when' not in p or fits(p['when'])]

    def quads(self, name, st):
        key = (name, tuple(sorted(st.items())))
        if key not in self.known:
            self.known[key] = [q for p in self.parts(name, st) for q in self.cut(p)]
        return self.known[key]

    def cut(self, p):
        m = self.model(p['model'])
        for e in m['elements']:
            a, b = np.array(e['from'], float), np.array(e['to'], float)
            for side, f in e['faces'].items():
                t = f['texture']
                while t.startswith('#'):
                    t = m['textures'][t[1:]]
                im = self.texture(t)
                ax = {'west': 0, 'east': 0, 'down': 1, 'up': 1, 'north': 2, 'south': 2}[side]
                high = side in ('east', 'up', 'south')
                # corner at (u, v) in 0..1, u to the right and v down as one looks at the face
                def at(u, v):
                    w = b - a
                    q = a.copy()
                    q[ax] = b[ax] if high else a[ax]
                    if ax == 1:
                        q[0], q[2] = a[0] + u * w[0], a[2] + (v if high else 1 - v) * w[2]
                    else:
                        q[1] = b[1] - v * w[1]
                        o = 2 if ax == 0 else 0
                        q[o] = a[o] + (u if side in ('south', 'west') else 1 - u) * w[o]
                    return q
                q0, q1 = at(0, 0), at(1, 1)
                uv = f.get('uv') or ([q0[2 if ax == 0 else 0], 16 - q0[1], q1[2 if ax == 0 else 0], 16 - q1[1]] if ax != 1 else [q0[0], q0[2], q1[0], q1[2]])
                u0, v0, u1, v1 = [min(16.0, max(0.0, c)) for c in uv]
                if abs(u1 - u0) < .01 or abs(v1 - v0) < .01:
                    continue
                x0, x1, y0, y1 = int(min(u0, u1)), math.ceil(max(u0, u1)), int(min(v0, v1)), math.ceil(max(v0, v1))
                part = im[y0:y1, x0:x1]
                tint = np.array(self.tint if f.get('tintindex', -1) >= 0 else (1, 1, 1)) * (1.6 if f.get('tintindex', -1) >= 0 else 1)
                solid = part[..., 3] > 100
                if t.endswith('_leaves'):                                          # a whole wood of cut-out leaves would be millions of faces
                    part, solid = np.where(solid[..., None], part, part[solid].mean(0) * .6), np.ones_like(solid)
                if not solid.any():
                    continue
                rects = [(0, 0, 1, 1, part[solid][:, :3].mean(0))]
                if not solid.all():                                                # a cut-out: the pixels that are there, joined in strips
                    rects, free = [], solid.copy()
                    H, W = solid.shape
                    for y in range(H):
                        for x in range(W):
                            if free[y, x]:
                                r = x
                                while r + 1 < W and free[y, r + 1]:
                                    r += 1
                                d = y
                                while d + 1 < H and free[d + 1, x:r + 1].all():
                                    d += 1
                                free[y:d + 1, x:r + 1] = False
                                rects.append((x / W, y / H, (r + 1) / W, (d + 1) / H, part[y:d + 1, x:r + 1][solid[y:d + 1, x:r + 1]][:, :3].mean(0)))
                fu, fv = u1 < u0, v1 < v0
                for s0, t0, s1, t1, rgb in rects:
                    if fu:
                        s0, s1 = 1 - s1, 1 - s0
                    if fv:
                        t0, t1 = 1 - t1, 1 - t0
                    c = np.array([at(s0, t0), at(s1, t0), at(s0, t1), at(s1, t1)])
                    n = np.zeros(3)
                    n[ax] = 1 if high else -1
                    if 'rotation' in e:
                        r = e['rotation']
                        k, g, o = 'xyz'.index(r['axis']), math.radians(r['angle']), np.array(r['origin'], float)
                        i, j = (k + 1) % 3, (k + 2) % 3
                        grow = 1 / math.cos(g) if r.get('rescale') else 1
                        for v, base in ((c, o), (n[None], np.zeros(3))):
                            d = v - base
                            A, B = d[:, i].copy(), d[:, j].copy()
                            s = grow if v is c else 1
                            v[:, i], v[:, j] = base[i] + (A * math.cos(g) - B * math.sin(g)) * s, base[j] + (A * math.sin(g) + B * math.cos(g)) * s
                    for turn, (i, j) in ((p.get('x', 0), (1, 2)), (p.get('y', 0), (2, 0))):   # the turns of the blockstate: clockwise seen from above / from the east
                        for _ in range(turn // 90 % 4):
                            A, B = c[:, i] - 8, c[:, j] - 8
                            c[:, i], c[:, j] = 8 + B, 8 - A
                            A, B = n[i], n[j]
                            n[i], n[j] = B, -A
                    yield c, n, np.clip(rgb * tint, 0, 255), solid.all(), 'rotation' not in e


def material(name):
    n = name.split(':')[1]
    if any(n.startswith(k) or k + '_' in n for k in SOILS):
        return SOIL
    if 'tiles' in n or 'tile_' in n:
        return TILE
    if 'brick' in n:
        return BRICK
    if n.endswith(('_wood', '_log', 'roots')):
        return BARK
    if 'planks' in n or n.startswith(('dark_oak', 'spruce', 'barrel', 'lectern')):
        return PLANK
    return GRAIN


class Sheet:
    """Quads gathered in pixels (1/16 block), centred on the place."""
    def __init__(self):
        self.c, self.n, self.rgb, self.kind = [], [], [], []

    def add(self, c, n, rgb, kind):
        self.c.append(np.asarray(c, float).reshape(-1, 4, 3))
        k = len(self.c[-1])
        self.n.append(np.broadcast_to(np.asarray(n, float), (k, 3)))
        self.rgb.append(np.broadcast_to(np.asarray(rgb, float), (k, 3)))
        self.kind.append(np.broadcast_to(kind, k))

    def box(self, a, b, rgb, kind=GRAIN, turn=None):
        v = np.ones((1, 1, 1), np.int8)
        c, n = cells(R.faces(v), 1.0)
        c = np.asarray(a, float) + c * (np.asarray(b, float) - a)
        self.add(c, n, rgb, kind)


def cells(F, size):
    """Faces (i, j, k, dir) of a grid -> corners and normals."""
    ax, up = F[:, 3] // 2, F[:, 3] % 2 == 0
    c = np.repeat(F[:, None, :3].astype(float), 4, 1)
    i = np.arange(len(F))
    c[i, :, ax] += up[:, None]
    for k, (u, v) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        c[i, k, (ax + 1) % 3] += u
        c[i, k, (ax + 2) % 3] += v
    n = np.zeros((len(F), 3))
    n[i, ax] = np.where(up, 1, -1)
    return c * size, n


def figure(sheet, vol, tex, at, yaw, kind=VOXEL):
    """A sculpture standing in the place, a pixel for each of its voxels."""
    F = R.faces(vol.m)
    i = tuple(F[:, :3].T)
    ax = F[:, 3] // 2
    u, t = np.where(ax == 0, F[:, 2], F[:, 0]) % 16, np.where(ax == 1, F[:, 2], -F[:, 1] - 1) % 16
    dark = R.blur(np.pad((vol.m > 0).astype(np.float32), 3), 3)[3:-3, 3:-3, 3:-3][i]
    rgb = tex[vol.m[i].astype(int), t, u] * np.clip(1.10 - 0.72 * (dark - 0.40), .35, 1.35)[:, None]
    c, n = cells(F, 1.0)
    c[..., 0] -= vol.m.shape[0] / 2
    c[..., 2] -= vol.m.shape[2] / 2
    s, k = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    M = np.array(((k, 0, s), (0, 1, 0), (-s, 0, k)))
    sheet.add(c @ M.T + np.asarray(at, float), n @ M.T, rgb, kind)


def person(sheet, at, yaw):
    s = Sheet()
    for a, b, rgb in (((-4, 24, -4), (4, 32, 4), (176, 132, 104)), ((-4.3, 28, -4.3), (4.3, 32.3, 4.3), (62, 42, 30)), ((-4, 12, -2), (4, 24, 2), (64, 104, 132)), ((-8, 12, -2), (-4, 24, 2), (58, 94, 120)),
                      ((4, 12, -2), (8, 24, 2), (58, 94, 120)), ((-4, 0, -2), (0, 12, 2), (62, 58, 78)), ((0, 0, -2), (4, 12, 2), (56, 52, 72))):
        s.box(a, b, rgb, VOXEL)
    q, k = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    M = np.array(((k, 0, q), (0, 1, 0), (-q, 0, k)))
    for c, n, rgb, kind in zip(s.c, s.n, s.rgb, s.kind):
        sheet.add(c @ M.T * (1.8 * 16 / 32) + np.asarray(at, float), n @ M.T, rgb, kind)


def light(sheet, full, half, lamps):
    """Corner light: how much of the sky each corner sees, and how much of the lamps."""
    c, n = np.concatenate(sheet.c), np.concatenate(sheet.n)
    P = c.reshape(-1, 3) / 16 + (half, DEEP[0], half)
    N = np.repeat(n, 4, 0)
    pad = 8
    occ = np.pad(full.astype(np.float32), pad)
    occ[:, :pad] = 1
    near, wide = R.blur(occ.copy(), 1), R.blur(occ.copy(), 4)
    roof = np.cumsum(occ[:, ::-1], axis=1)[:, ::-1]                                   # how much stands above
    roof = 1 - np.exp(-R.blur(roof.copy(), 2) * .8)

    def look(a, p):
        q = p + pad - .5
        i = np.floor(q).astype(int)
        f = q - i
        out = 0
        for d in np.ndindex(2, 2, 2):
            w = np.prod(np.where(np.array(d) == 1, f, 1 - f), axis=1)
            j = [np.clip(i[:, k] + d[k], 0, a.shape[k] - 1) for k in range(3)]
            out = out + w * a[tuple(j)]
        return out
    sky = (1 - .95 * np.clip(look(near, P + N * .55) * 1.25, 0, 1)) * (1 - .55 * look(wide, P + N * 2.2)) * (1 - .62 * look(roof, P + N * .6 + (0, .4, 0)))
    warm = np.zeros(len(P))
    cold = np.zeros(len(P))
    Q = P + N * .08
    for at, reach, k, blue in lamps:
        d = np.asarray(at, float) - Q
        L = np.linalg.norm(d, axis=1)
        m = np.nonzero(L < reach)[0]
        if not len(m):
            continue
        face = np.clip((d[m] * N[m]).sum(1) / (L[m] + .2) * .75 + .35, 0, 1)
        pass_ = np.ones(len(m))
        for t in np.linspace(.12, .88, 9):
            s = np.floor(Q[m] + d[m] * t).astype(int)
            ok = np.linalg.norm(d[m] * (1 - t), axis=1) > .9
            s = np.clip(s, 0, np.array(full.shape) - 1)
            pass_ *= 1 - .45 * (full[tuple(s.T)] * ok)
        (cold if blue else warm)[m] += k * face * pass_ * (1 - L[m] / reach) ** 2 * 1.5
    return sky.reshape(-1, 4), warm.reshape(-1, 4), cold.reshape(-1, 4)


def pack(sheet, sky, warm, cold):
    """40 bytes a quad: corners (12 shorts, 1/8 px), colour, kind, and sky, warm and cold light at each corner."""
    c = np.concatenate(sheet.c)
    out = np.zeros(len(c), np.dtype([('p', '<i2', 12), ('c', 'u1', 4), ('s', 'u1', 4), ('w', 'u1', 4), ('f', 'u1', 4)]))
    out['p'] = np.round(c * 8).reshape(-1, 12)
    out['c'][:, :3] = np.clip(np.concatenate(sheet.rgb), 0, 255)
    out['c'][:, 3] = np.concatenate(sheet.kind)
    for k, v in (('s', sky), ('w', warm), ('f', cold)):
        out[k] = np.clip(v * 255, 0, 255)
    out = out[np.lexsort((out['p'][:, 0], out['p'][:, 2], out['p'][:, 1], out['c'][:, 3]))]
    col = out.view('u1').reshape(len(out), 40).copy()
    p = out['p'].copy()
    p[:, 3:] -= np.tile(p[:, :3], 3)                                                # the other corners from the first, the first from the one before: squeezes far better
    p[1:, :3] -= p[:-1, :3].copy()
    col[:, :24] = p.view('u1').reshape(len(out), 24)
    return gzip.compress(col.T.tobytes(), 9, mtime=0), len(out)


def from_game(name, jar):
    d = read_nbt(os.path.join(RES, 'data', 'comamigos_balance', 'structure', 'moradas', name + '.nbt'))
    sunk = d.get('heartforge_fundo', 0)
    DEEP[0] = sunk
    W, H, _ = d['size']
    lost = [b for b in d['blocks'] if not all(0 <= q < m for q, m in zip(b['pos'], d['size']))]
    if lost:
        print(name, 'fora do tamanho:', len(lost))
    d['blocks'] = [b for b in d['blocks'] if b not in lost] if lost else d['blocks']
    half, M, sheet = W / 2, Models(jar, TINT[name]), Sheet()
    grid = np.full((W, H, W), -1, np.int32)
    for b in d['blocks']:
        grid[tuple(b['pos'])] = b['state']
    names = [p['Name'] for p in d['palette']]
    soft = ('air', 'water', 'grass', 'fern', 'bush', 'vine', 'vines_plant', 'lantern', 'chain', 'candle', 'campfire', 'cobweb', 'pad', 'skull', 'pot', 'banner', 'pane', 'chest', 'seagrass', 'roots', 'wheat', 'trapdoor', 'carpet')
    full = np.array([0.0 if n.endswith(soft) else .5 if n.endswith(('_slab', '_stairs')) else .25 if n.endswith(('_wall', '_fence', 'lectern')) else 1.0 for n in names] + [0.0])
    full[[i for i, n in enumerate(names) if n == 'minecraft:snow']] = .2
    solid = full[grid]
    lamps, water, seat = [], np.zeros((W, H, W), bool), None
    group = {}
    for b in d['blocks']:
        group.setdefault(b['state'], []).append(b['pos'])
    for s, at in group.items():
        name_, st = names[s], d['palette'][s].get('Properties', {})
        n, at = name_.split(':')[1], np.array(at, float)
        if n == 'water' or st.get('waterlogged') == 'true' or n == 'seagrass':
            water[tuple(at.astype(int).T)] = True
        if n in ('air', 'water'):
            continue
        if n.startswith('assento'):
            seat = at[0]
        if n in LAMPS and st.get('lit', 'true') == 'true':
            lamps += [(p + (.5, .6, .5), *LAMPS[n], n == 'soul_lantern') for p in at]
        base = (at - (half, sunk, half)) * 16
        if n in BOXES or n.endswith('_wall_banner'):
            f = st.get('facing', 'south')
            if n in BOXES:
                for a, b, rgb in BOXES[n]:
                    for p in base:
                        sheet.box(p + a, p + b, rgb, PLANK if n == 'chest' else GRAIN)
            else:
                a, b = {'north': ((1, -12, 14.5), (15, 14, 15.5)), 'south': ((1, -12, .5), (15, 14, 1.5)), 'west': ((14.5, -12, 1), (15.5, 14, 15)), 'east': ((.5, -12, 1), (1.5, 14, 15))}[f]
                for p in base:
                    sheet.box(p + a, p + b, {'brown': (88, 60, 40), 'blue': (38, 48, 128), 'black': (30, 28, 34)}.get(n.split('_')[0], (122, 30, 26)), GRAIN)
            continue
        kind = material(name_)
        i = at.astype(int)
        for c, nn, rgb, whole, still in M.quads(name_, st):
            keep = np.ones(len(at), bool)
            ax = int(abs(nn).argmax())
            if whole and still and abs(nn[ax]) > .99 and (np.allclose(c[:, ax], 16) or np.allclose(c[:, ax], 0)):      # against the wall of another: nobody sees it
                j = i.copy()
                j[:, ax] += 1 if c[0, ax] > 8 else -1
                inside = (j >= 0).all(1) & (j < (W, H, W)).all(1)
                q = np.clip(j, 0, (W - 1, H - 1, W - 1))
                keep = ~(inside & (solid[tuple(q.T)] == 1.0)) & ~((j[:, 1] < 0))
            if keep.any():
                glow = n in ('shroomlight', 'magma_block') or n in ('campfire', 'lantern', 'soul_lantern', 'candle') and max(rgb) > 190
                sheet.add(c[None] + base[keep][:, None], nn, rgb * (1.25 if glow else 1), GLOW if glow else kind if whole else THIN)
    # the skin of the water
    top = water & ~np.pad(water, ((0, 0), (0, 1), (0, 0)))[:, 1:]
    w = np.argwhere(top)
    pool = [[float(x - half), float(y - sunk + .88), float(z - half)] for x, y, z in w]
    return sheet, solid, half, lamps, pool, seat


def spots(name, sheet, solid, half, seat):
    """Who lives there and, for size, someone of ours."""
    floor = lambda x, z, most=12: max([y for y in range(min(most, solid.shape[1] - DEEP[0])) if solid[int(x + half), y + DEEP[0], int(z + half)] >= .5], default=0) + 1
    if name == 'circulo':
        import coroado
        coroado.use()
        figure(sheet, coroado.beast(), coroado.textures(), (0, 32, 0), 12)
        person(sheet, (4.5 * 16, 32, 9.5 * 16), 200)
        return
    x, z = seat[0] + .5 - half, seat[2] + .5 - half
    y = seat[1] + 1 - DEEP[0]
    if name == 'torre':
        import cavaleiro as C
        C.use()
        figure(sheet, C.knight(), C.textures(), (x * 16, y * 16, z * 16), 0)
    elif name == 'seara':
        import espantalho as C
        C.use()
        figure(sheet, C.warden(), C.textures(), (x * 16, y * 16, z * 16), 0)
    elif name == 'poco':
        import andor as C
        C.use()
        figure(sheet, C.carried(), C.textures(), (x * 16, y * 16, z * 16), 0)
    elif name == 'praca':
        import atlante as C
        C.use()
        figure(sheet, C.whole(), C.textures(), (x * 16, y * 16, z * 16), 0)
    elif name == 'nave':
        import forja as C
        C.use()
        figure(sheet, C.whole(), C.textures(), (x * 16, y * 16, z * 16), 0)
    else:
        import sineiro as C
        C.use()
        figure(sheet, C.ringer(), C.textures(), (x * 16, y * 16, z * 16), 0)
    px, pz = x + 4.5, z + 5.5
    person(sheet, (px * 16, floor(px, pz) * 16, pz * 16), 205)


VIEW = {'torre': dict(nome='A Torre da Última Chama', ceu='brasa', nivel=14, chao=(.16, .165, .09), cam=[(0, 'De longe', 30, 10, 1480, [0, 390, 0]), (1, 'O guardião', 32, 7, 250, [0, 125, 300]), (2, 'De cima', 30, 52, 1250, [0, 230, 0])]),
        'capela': dict(nome='A Capela Afogada', ceu='brejo', nivel=44, agua=True, chao=(.05, .075, .060), cam=[(0, 'De longe', 38, 12, 1250, [0, 190, 0]), (1, 'O guardião', 28, 7, 250, [0, 95, 350]), (2, 'De cima', 30, 55, 1100, [0, 110, 0])]),
        'circulo': dict(nome='O Círculo dos Nomes', ceu='gelo', nivel=23, chao=(.34, .40, .52), cam=[(0, 'De longe', 4, 33, 1150, [0, 60, 0]), (1, 'O guardião', 30, 7, 205, [0, 78, 0]), (2, 'De cima', 30, 62, 900, [0, 40, 0])]),
        'seara': dict(nome='A Seara que Ninguém Colheu', ceu='brasa', nivel=14, chao=(.17, .165, .085), cam=[(0, 'De longe', 24, 13, 1150, [0, 130, 0]), (1, 'O guardião', 30, 7, 270, [0, 90, 0]), (2, 'De cima', 30, 52, 1050, [0, 60, 0])]),
        'poco': dict(nome='O Poço do Fim da Estrada', ceu='brasa', nivel=14, chao=(.42, .34, .22), cam=[(0, 'De longe', 22, 13, 1300, [0, 150, 0]), (1, 'O guardião', 30, 7, 290, [0, 85, 0]), (2, 'De cima', 30, 52, 1200, [0, 70, 0])]),
        'praca': dict(nome='A Praça Onde o Céu Caiu', ceu='brasa', nivel=14, chao=(.15, .18, .08), cam=[(0, 'De longe', 24, 13, 1400, [0, 170, 0]), (1, 'O guardião', 28, 6, 420, [0, 140, 0]), (2, 'De cima', 30, 52, 1300, [0, 80, 0])]),
        'nave': dict(nome='A Nave da Forja', ceu='brasa', nivel=0, chao=(.03, .025, .025), cam=[(0, 'Da porta', 8, 4, 560, [0, 150, 0]), (1, 'O guardião', 28, 6, 400, [0, 130, 0])])}


def page(name, jar):
    sheet, full, half, lamps, pool, seat = from_game(name, jar)
    spots(name, sheet, full, half, seat)
    sky, warm, cold = light(sheet, full, half, lamps)
    raw, many = pack(sheet, sky, warm, cold)
    first = sum(len(c) for c, k in zip(sheet.c, sheet.kind) if k[0] != VOXEL)
    data = {**VIEW[name], 'lado': half * 16, 'alto': full.shape[1] * 16, 'poca': np.round(np.array(pool) * 16).astype(int).ravel().tolist(), 'malha': base64.b64encode(raw).decode()}
    print(name, 'faces', many, 'de bloco', first, 'lampadas', len(lamps), 'MB', round(len(raw) / 1e6, 1))
    return open(os.path.join(HERE, 'morada_palco.html'), encoding='utf8').read().replace('/*DADOS*/', json.dumps(data, separators=(',', ':'), ensure_ascii=False))


if __name__ == '__main__':
    with open(sys.argv[2], 'w', encoding='utf8', newline='\n') as f:
        f.write(page(sys.argv[3], sys.argv[1]))
