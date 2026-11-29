"""Leather satchel as a voxel sculpture (1 voxel = 1/32 block), painted like pixel art.
Design space: sx = screen x when the bag is seen from the front (left -> right), y up, z depth (small = front).
Outputs: OBJ parts + palette texture + pivots, and a front-view preview PNG.
usage: python vox.py <assets dir of the mod> <preview.png>"""
import json
import math
import os
import random
import sys

from PIL import Image

random.seed(5)


def hx(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


LEATHER = [hx(c) for c in ('#2f1409', '#401c0c', '#552510', '#682e14', '#773616', '#823a18', '#8e411b', '#9c4b22', '#b56832')]
SUEDE = [hx(c) for c in ('#2b150a', '#3a1d0e', '#4a2713', '#5a3119')]
STRAP = [hx(c) for c in ('#5e4329', '#88633f', '#9e744a', '#b98c5b', '#c79a65', '#d4a76f', '#deb279', '#ecc48d')]
GOLD = [hx(c) for c in ('#743d07', '#b26c05', '#ca8209', '#e99f13', '#f3b62a', '#facc47', '#fde28a')]
STITCH = [hx(c) for c in ('#bf7439', '#d8904b', '#e8aa66')]
DARK = [hx(c) for c in ('#120703', '#1d0d06', '#2b150a')]

CX, CZ = 16.0, 16.0
Y0, ROWS = 1, 17
TOP = Y0 + ROWS            # first row above the body (20)
LIGHT = (-0.45, 0.7, -0.55)
_n = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _n for v in LIGHT)

_h = {}


def rnd(*k):
    if k not in _h:
        _h[k] = random.random()
    return _h[k]


def vnoise(x, y, z=0.0):
    """Smooth value noise in [0,1]."""
    x0, y0, z0 = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - x0, y - y0, z - z0
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    v = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                v += w * rnd('n', x0 + dx, y0 + dy, z0 + dz)
    return v


def clampi(i, n):
    return max(0, min(n - 1, int(i)))


# ------------------------------------------------------------------ body: a stuffed pouch
def half_width(row):
    t = (row + 0.5) / ROWS
    if t < 0.5:
        return 12.2 * (1 - (1 - t / 0.5) ** 2.4) ** (1 / 2.4)
    w = 12.2 - 1.2 * ((t - 0.5) / 0.5) ** 1.5
    return w - (1.6 if row == ROWS - 1 else 0.5 if row == ROWS - 2 else 0)


mask = set()
for row in range(ROWS):
    for sx in range(32):
        if abs(sx + 0.5 - CX) < half_width(row):
            mask.add((sx, Y0 + row))
outside = [(sx, y) for sx in range(-2, 34) for y in range(Y0 - 2, TOP) if (sx, y) not in mask]


def edge_dist(sx, y, pts):
    return min(math.hypot(sx - a, y - b) for a, b in pts) - 0.5


R = 6.5


def prof(d):
    d = max(0.0, min(d, R))
    return math.sqrt(max(0.0, 1 - (1 - d / R) ** 2))


front, back = {}, {}
body, cavity = {}, set()
for (sx, y) in mask:
    d = min(edge_dist(sx, y, outside), 4.0 * (TOP - (y + 0.5)))
    t = (y - Y0 + 0.5) / ROWS
    p = prof(d)
    lump = 0.9 * (vnoise(sx / 5.0, y / 5.0) - 0.5)
    fd = (5.3 - 1.1 * t + lump) * p
    bd = 3.4 * p
    front[(sx, y)], back[(sx, y)] = fd, bd
    for z in range(32):
        if CZ - fd <= z + 0.5 <= CZ + bd:
            inner = CZ - fd + 1.0 <= z + 0.5 <= CZ + bd - 1.0
            if y >= TOP - 4 and 6 <= sx < 26 and inner:
                cavity.add((sx, y, z))            # the dark mouth of the bag, under the flap
            else:
                body[(sx, y, z)] = None
solid = set(body) | cavity

NB26 = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
NB6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def flap_edge(sx):
    u = abs(sx + 0.5 - CX) / 12.5
    e = Y0 + 6.5 + 4.0 * u ** 2.2
    if u > 0.86:
        e += (u - 0.86) * 13
    return e


shell = set()
for (sx, y, z) in solid:
    for a, b, c in NB26:
        q = (sx + a, y + b, z + c)
        if q not in solid:
            shell.add(q)
flap_a, flap_b = {}, {}
for (sx, y, z) in shell:
    if y >= TOP:
        flap_a[(sx, y, z)] = None
    elif y + 0.5 >= flap_edge(sx) and z + 0.5 < 15.5:
        flap_b[(sx, y, z)] = None
flap = set(flap_a) | set(flap_b)
skin = solid | flap


def surf(sx, y, cells):
    zs = [z for z in range(32) if (sx, y, z) in cells]
    return min(zs) if zs else None


# ------------------------------------------------------------------ tab + buckle (the latch)
TAB_X = range(14, 18)
tab_rows = range(Y0 + 1, Y0 + 11)
z_tab = min(surf(sx, y, skin) for sx in TAB_X for y in tab_rows if surf(sx, y, skin) is not None) - 1
latch, tab_root = {}, {}
for y in tab_rows:
    for sx in TAB_X:
        if y == Y0 + 1 and sx in (14, 17):
            continue
        s = surf(sx, y, skin)
        if s is None:
            continue
        dest = tab_root if y >= Y0 + 8 else latch
        for z in range(z_tab, min(s, z_tab + 3)):
            shade = 7 if z == z_tab else 3
            if z == z_tab and y <= Y0 + 2:
                shade = 6
            dest[(sx, y, z)] = LEATHER[shade]
BX0, BX1, BY0, BY1 = 13, 19, Y0 + 2, Y0 + 8
z_b = z_tab - 1
for y in range(BY0, BY1):
    for sx in range(BX0, BX1):
        border = sx in (BX0, BX1 - 1) or y in (BY0, BY1 - 1)
        if not border:
            if (sx, y, z_tab) in latch:
                latch[(sx, y, z_tab)] = LEATHER[4]       # the tab, shadowed inside the buckle
            continue
        g = 4
        if y == BY1 - 1:
            g = 5
        if sx == BX0:
            g = 5 if y < BY1 - 1 else 6
        if sx == BX1 - 1:
            g = 2
        if y == BY0:
            g = 1 if sx > BX0 else 2
        latch[(sx, y, z_b)] = GOLD[g]
        if sx in (BX0, BX1 - 1):
            latch[(sx, y, z_tab)] = GOLD[max(0, g - 2)]
for sx in (15, 16):
    latch[(sx, BY0 + 3, z_b)] = GOLD[5]
    latch[(sx, BY0 + 2, z_b)] = GOLD[2]
LATCH_HINGE = (float(Y0 + 8), float(z_tab + 1))

# ------------------------------------------------------------------ strap: a wide woven ribbon in a loose loop
PTS = [(4.6, 12.5), (2.5, 19.5), (5.8, 27.2), (12.8, 31.0), (21.5, 29.4), (28.6, 22.5), (27.8, 12.5)]


def catmull(p0, p1, p2, p3, t):
    return tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


path = []
ext = [PTS[0]] + PTS + [PTS[-1]]
for i in range(len(PTS) - 1):
    for k in range(120):
        path.append(catmull(ext[i], ext[i + 1], ext[i + 2], ext[i + 3], k / 120))
path.append(PTS[-1])
arc = [0.0]
for a, b in zip(path, path[1:]):
    arc.append(arc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
LEN = arc[-1]
S_BUCKLE = LEN * 0.21
strap = {}
best = {}
for i, (px, py) in enumerate(path):
    j0, j1 = max(0, i - 3), min(len(path) - 1, i + 3)
    tx, ty = path[j1][0] - path[j0][0], path[j1][1] - path[j0][1]
    tl = math.hypot(tx, ty) or 1
    nx, ny = -ty / tl, tx / tl                       # left of the direction of travel = outside of the loop
    if (px - CX) * nx + (py - 19) * ny < 0:
        nx, ny = -nx, -ny
    t = arc[i] / LEN
    zc = 17.0 - 2.3 * math.sin(2 * math.pi * t) * min(1.0, 4 * t, 4 * (1 - t))
    s = arc[i]
    near = abs(s - S_BUCKLE)
    o = -2.75
    while o <= 2.75:
        cx_, cy_ = math.floor(px + nx * o), math.floor(py + ny * o)
        for dz in (-1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25):
            z = math.floor(zc + dz + 0.5)
            ring = False
            in_strap = abs(o) <= 1.15 and -1.0 <= dz < 1.0
            if not (ring or in_strap):
                continue
            key = (cx_, cy_, z)
            score = (0 if ring else 1, abs(o))
            if key in best and best[key][0] <= score:
                continue
            lam = nx * LIGHT[0] + ny * LIGHT[1]
            if ring:
                g = 4 + (1 if o > 1.25 else 0) - (2 if o < -1.25 else 0) + (1 if lam > 0.5 else 0)
                col = GOLD[clampi(g, len(GOLD))]
            else:
                idx = 4 + (1 if o > 0.5 else 0) - (1 if o < -0.5 else 0) + round(1.1 * lam)
                if int(s * 1.0) % 2 == 0:
                    idx -= 1                         # the weave
                col = STRAP[clampi(idx, len(STRAP))]
            best[key] = (score, col)
        o += 0.25
for key, (_, col) in best.items():
    strap[key] = col
STRAP_PIVOT = (float(Y0 + 12), 17.0)
# the slide buckle of the strap: an upright frame around the near-vertical left run of the ribbon
_i = min(range(len(path) // 2), key=lambda k: abs(path[k][1] - 19.5))
_t = arc[_i] / LEN
_zc = round(17.0 - 2.3 * math.sin(2 * math.pi * _t) * min(1.0, 4 * _t, 4 * (1 - _t)))
_cx = int(math.floor(path[_i][0]))
for sx in range(_cx - 2, _cx + 3):
    for y in range(17, 22):
        edge = sx in (_cx - 2, _cx + 2) or y in (17, 21)
        bar = y == 19
        if not (edge or bar):
            continue
        g = 4
        if y == 21:
            g = 5
        if sx == _cx - 2:
            g = 6 if y == 21 else 5
        if sx == _cx + 2:
            g = 2
        if y == 17:
            g = 1 if sx > _cx - 2 else 2
        if bar and not edge:
            g = 3
        for z in range(_zc - 2, _zc + 2):
            if bar and not edge and z != _zc - 2:
                continue
            strap[(sx, y, z)] = GOLD[g if z == _zc - 2 else max(0, g - 2)]

# ------------------------------------------------------------------ painting the leather
occ_body = solid
occ_flap = skin


def normal(c, occ):
    gx = gy = gz = 0.0
    for a in range(-2, 3):
        for b in range(-2, 3):
            for d in range(-2, 3):
                if (c[0] + a, c[1] + b, c[2] + d) not in occ:
                    gx += a
                    gy += b
                    gz += d
    l = math.sqrt(gx * gx + gy * gy + gz * gz) or 1
    return gx / l, gy / l, gz / l


def is_surface(c, occ):
    return any((c[0] + a, c[1] + b, c[2] + d) not in occ for a, b, d in NB6)


flap_front = {}
for (sx, y, z) in flap:
    if y < TOP:
        flap_front[(sx, y)] = min(z, flap_front.get((sx, y), 99))
flap2d = set(flap_front)
free_pts = [(sx, y) for sx in range(-1, 33) for y in range(Y0 - 1, TOP) if (sx, y) not in flap2d]
body2d_out = outside
over = set((sx, y) for (sx, y, z) in list(latch) + list(tab_root) + list(strap))


def leather_shade(c, occ, base):
    n = normal(c, occ)
    lam = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
    blotch = vnoise(c[0] / 3.5, c[1] / 3.5, c[2] / 3.5) - 0.5
    grad = 0.9 * (c[1] - (Y0 + ROWS / 2)) / (ROWS / 2) - 0.6 * (c[0] - CX) / 12
    v = base + lam * 2.6 - 1.0 + grad + blotch * 1.5 + (rnd('j', *c) - 0.5) * 0.5
    return int(round(v))


def seam(mask2d, ymax):
    """Pixels of a dotted seam: the ring 2 px inside the free edge of mask2d (the top edge does not count)."""
    dist = {}
    todo = [p for p in mask2d if any((p[0] + a, p[1] + b) not in mask2d and p[1] + b < ymax
                                     for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in todo:
        dist[p] = 1
    while todo:
        nxt = []
        for p in todo:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (p[0] + a, p[1] + b)
                if q in mask2d and q not in dist:
                    dist[q] = dist[p] + 1
                    nxt.append(q)
        todo = nxt
    ring = [p for p, d in dist.items() if d == 3]
    half = sorted((p for p in ring if p[0] <= 15), key=lambda p: (-p[1], p[0]))
    # walk the left half from its top end, then mirror, so the dots are symmetric
    chain, left = [], set(half)
    cur = half[0] if half else None
    while cur:
        chain.append(cur)
        left.discard(cur)
        near = sorted(left, key=lambda q: (abs(q[0] - cur[0]) + abs(q[1] - cur[1])))
        cur = near[0] if near and abs(near[0][0] - cur[0]) + abs(near[0][1] - cur[1]) <= 3 else None
    on = set(p for i, p in enumerate(chain) if i % 2 == 0)
    return on | set((31 - p[0], p[1]) for p in on)


body_front2d = set(mask)
SEAM_BODY = seam(body_front2d, TOP)
SEAM_FLAP = seam(flap2d, TOP)


for c in body:
    if not is_surface(c, occ_body):
        body[c] = LEATHER[3]
        continue
    sx, y, z = c
    idx = leather_shade(c, occ_body, 4)
    is_front = surf(sx, y, body) == z
    if is_front:
        e = flap_edge(sx)
        if y + 0.5 < e:                                    # shadow cast by the flap
            idx -= 2 if e - (y + 0.5) < 1.2 else (1 if e - (y + 0.5) < 2.4 else 0)
        if any((sx + a, y + b) in over for a in (-1, 0, 1) for b in (-1, 0, 1)) and (sx, y) not in over:
            idx -= 1
        d = edge_dist(sx, y, body2d_out)
        if (sx, y) in SEAM_BODY and y < Y0 + 11:
            body[c] = STITCH[1 if idx >= 4 else 0]
            continue
        if rnd('s', *c) < 0.02:
            idx += 2                                       # a scuff
    body[c] = LEATHER[clampi(idx, len(LEATHER) - 1)]
for part in (flap_a, flap_b):
    for c in part:
        sx, y, z = c
        idx = leather_shade(c, occ_flap, 5)
        if y < TOP and flap_front.get((sx, y)) == z:
            d = edge_dist(sx, y, free_pts)
            if d < 0.75:
                idx -= 1                                   # the cut edge of the hide
            if any((sx + a, y) in over for a in (-1, 1)) and (sx, y) not in over:
                idx -= 2
            if (sx, y) in SEAM_FLAP and (sx, y) not in over:
                part[c] = STITCH[2 if idx >= 6 else 1]
                continue
            if rnd('s', *c) < 0.02:
                idx += 2
        part[c] = LEATHER[clampi(idx, len(LEATHER))]
flap_b.update(tab_root)

PARTS = {'body': body, 'flap_a': flap_a, 'flap_b': flap_b, 'latch': latch, 'strap': strap}
za = [z for (sx, y, z) in flap_a]
PIVOTS = {
    'flap_a': [float(TOP), float(max(za) + 1)],                  # y, z of the back hinge
    'flap_b': [float(TOP), float(min(za))],                      # the fold at the front edge of the top
    'latch': list(LATCH_HINGE),
    'strap': list(STRAP_PIVOT),
    'apex': [float(32 - 12.5), 32.0, 17.0],                      # model-space voxel coords of the top of the loop
}


# ------------------------------------------------------------------ meshing
def face_color(part, c, d, col):
    nb = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
    if part == 'body' and nb in cavity:
        depth = TOP - c[1]
        return DARK[clampi(3 - depth, 3)]
    if part in ('flap_a', 'flap_b') and (d == (0, 0, 1) or d == (0, -1, 0)) and c not in tab_root:
        return SUEDE[clampi(1 + round(2 * vnoise(c[0] / 3.0, c[1] / 3.0, c[2] / 3.0)), 4)]
    return col


QUAD = {
    (1, 0, 0): [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
    (-1, 0, 0): [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)],
    (0, 1, 0): [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
    (0, -1, 0): [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
    (0, 0, 1): [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
    (0, 0, -1): [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)],
}


def build(out_assets, preview):
    palette = []
    meshes = {}
    for name, cells in PARTS.items():
        faces = []
        for c, col in cells.items():
            for d in NB6:
                nb = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                if nb in cells:
                    continue
                fc = face_color(name, c, d, col)
                if fc not in palette:
                    palette.append(fc)
                # design -> model: mirror x
                mc = (31 - c[0], c[1], c[2])
                md = (-d[0], d[1], d[2])
                faces.append((mc, md, palette.index(fc)))
        meshes[name] = faces
    assert len(palette) <= 256, len(palette)
    if out_assets:
        tex = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        for i, col in enumerate(palette):
            for yy in range(4):
                for xx in range(4):
                    tex.putpixel(((i % 16) * 4 + xx, (i // 16) * 4 + yy), col + (255,))
        tex.save(os.path.join(out_assets, 'textures/item/leather_satchel_3d.png'))
        mdir = os.path.join(out_assets, 'models/item/satchel')
        os.makedirs(mdir, exist_ok=True)
        open(os.path.join(mdir, 'satchel.mtl'), 'w').write('newmtl satchel\nKd 1 1 1\nmap_Kd #satchel\n')
        for name, faces in meshes.items():
            with open(os.path.join(mdir, name + '.obj'), 'w') as f:
                f.write('mtllib satchel.mtl\nusemtl satchel\no %s\n' % name)
                vi = {}
                vl = []
                for mc, md, pi in faces:
                    for q in QUAD[md]:
                        v = (mc[0] + q[0], mc[1] + q[1], mc[2] + q[2])
                        if v not in vi:
                            vi[v] = len(vl) + 1
                            vl.append(v)
                for v in vl:
                    f.write('v %.5f %.5f %.5f\n' % (v[0] / 32, v[1] / 32, v[2] / 32))
                for i in range(len(palette)):
                    f.write('vt %.5f %.5f\n' % (((i % 16) * 4 + 2) / 64, 1 - ((i // 16) * 4 + 2) / 64))
                for d in NB6:
                    f.write('vn %d %d %d\n' % d)
                for mc, md, pi in faces:
                    ni = NB6.index(md) + 1
                    f.write('f ' + ' '.join('%d/%d/%d' % (vi[(mc[0] + q[0], mc[1] + q[1], mc[2] + q[2])], pi + 1, ni)
                                            for q in QUAD[md]) + '\n')
            json.dump({'loader': 'neoforge:obj', 'model': 'comamigos_balance:models/item/satchel/%s.obj' % name, 'flip_v': True,
                       'automatic_culling': False,
                       'textures': {'satchel': 'comamigos_balance:item/leather_satchel_3d',
                                    'particle': 'comamigos_balance:item/leather_satchel'}},
                      open(os.path.join(mdir, name + '.json'), 'w'))
        json.dump(PIVOTS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pivots.json'), 'w'))   # not an asset: models/ only takes models
    if preview:
        S = 14
        img = Image.new('RGB', (36 * S, 38 * S), (24, 24, 28))
        top = {}
        for name, cells in PARTS.items():
            for (sx, y, z), col in cells.items():
                if (sx, y) not in top or z < top[(sx, y)][0]:
                    top[(sx, y)] = (z, col)
        for (sx, y), (z, col) in top.items():
            for yy in range(S):
                for xx in range(S):
                    img.putpixel(((sx + 2) * S + xx, (35 - y) * S + yy), col)
        img.save(preview)
    return {'palette': len(palette), 'faces': {k: len(v) for k, v in meshes.items()}, 'pivots': PIVOTS, 'z_tab': z_tab}


if __name__ == '__main__':
    print(json.dumps(build(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None,
                           sys.argv[2] if len(sys.argv) > 2 else None)))
