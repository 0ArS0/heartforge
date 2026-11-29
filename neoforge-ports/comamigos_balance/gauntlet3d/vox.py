"""Manopla de Demolição as a voxel sculpture (1 voxel = 1/32 block), painted like pixel art.
A hollow armoured fist: the arm goes in from below (y = 0 is the open cuff), the back of the hand faces -z.
usage: python vox.py preview <out.png>          software render, four views
       python vox.py export <assets dir>        OBJ + MTL + palette texture for the game"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

random.seed(11)


def hx(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


BRASS = [hx(c) for c in ('#5a3a10', '#7a5216', '#9c6c1e', '#b98428', '#d19c34', '#e3b548', '#f1cd68', '#fbe59a')]
STEEL = [hx(c) for c in ('#2c3038', '#444a55', '#5f6672', '#7d8591', '#9ba3ae', '#bcc3cc')]
LEATHER = [hx(c) for c in ('#2f1409', '#401c0c', '#552510', '#682e14', '#773616', '#8e411b')]
DARK = [hx(c) for c in ('#140c06', '#21140a', '#30200f')]
GEM = [hx(c) for c in ('#5c0f0c', '#8f1a14', '#c8302a', '#ee5a48', '#ffb0a0')]

W, H, D = 16, 22, 16            # voxel grid
CX, CZ = 7.5, 7.5               # axis of the arm
LIGHT = (-0.45, 0.75, -0.5)
_n = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _n for v in LIGHT)

vox = {}                        # (x, y, z) -> (ramp, bias)   bias shifts the shade


def rbox(x, z, half, r):
    """Inside a square of the given half size with corners rounded by r (in the xz plane, around the arm axis)."""
    dx, dz = abs(x - CX), abs(z - CZ)
    if dx > half or dz > half:
        return False
    qx, qz = dx - (half - r), dz - (half - r)
    return not (qx > 0 and qz > 0 and qx * qx + qz * qz > r * r)


def put(x, y, z, ramp, bias=0.0):
    if 0 <= x < W and 0 <= y < H and 0 <= z < D:
        vox[(x, y, z)] = (ramp, bias)


CAVITY = 4.0                    # the arm is 8 voxels wide
for y in range(H):
    for x in range(W):
        for z in range(D):
            hollow = y < 17 and rbox(x, z, CAVITY, 0.5)
            if hollow:
                continue
            if y <= 5:                                   # leather cuff, flaring toward the open end
                half = 6.5 - y * 0.12
                if rbox(x, z, half, 2.2):
                    rim = y <= 1 or y == 5
                    put(x, y, z, BRASS if rim else LEATHER, 0.1 if rim else 0.0)
            elif y <= 7:                                 # wrist joint
                if rbox(x, z, 5.0, 1.8):
                    put(x, y, z, STEEL if (x + z) % 3 == 0 else DARK, -0.25)
            elif y <= 18:                                # the fist
                top = max(0.0, y - 15.5)
                half = 6.0 - top * top * 0.22
                if rbox(x, z, half, 2.4 + top * 0.5):
                    put(x, y, z, BRASS)

# knuckle plates: four bumps along the top edge on the back of the hand
for i, kx in enumerate((2.5, 5.9, 9.1, 12.5)):
    for x in range(W):
        for y in range(14, 20):
            for z in range(0, 6):
                d = ((x - kx) / 1.75) ** 2 + ((y - 17.0) / 2.3) ** 2 + ((z - 2.4) / 2.6) ** 2
                if d <= 1.0:
                    put(x, y, z, BRASS, 0.12)

# finger grooves on the back and the top of the fist (painted, one voxel wide)
GROOVES = (4, 7, 8, 11)

# the cogwheel on the back of the hand, with a red stone at its heart
GX, GY = 7.5, 11.0
for x in range(W):
    for y in range(6, 17):
        dx, dy = x - GX, y - GY
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        tooth = math.cos(ang * 8) > 0.25
        if r <= 3.1 or (r <= 4.2 and tooth):
            put(x, y, 1, STEEL, 0.0 if r > 1.6 else -0.1)
        if r <= 2.3:
            put(x, y, 0, STEEL, 0.1)
        if r <= 1.2:
            put(x, y, 0, GEM, -0.15)
for x in (7, 8):
    for y in (10, 11):
        vox[(x, y, 0)] = (GEM, 0.0)

# the thumb, folded along the side
for x in range(11, W):
    for y in range(8, 16):
        for z in range(1, 11):
            d = ((x - 13.4) / 2.5) ** 2 + ((y - 11.5) / 3.8) ** 2 + ((z - 5.0) / 4.2) ** 2
            if d <= 1.0:
                put(x, y, z, BRASS, 0.05)

# rivets around the cuff
for (x, y, z) in list(vox):
    if y == 3 and vox[(x, y, z)][0] is LEATHER:
        a = math.atan2(z - CZ, x - CX)
        if abs(math.sin(a * 4)) < 0.2:
            vox[(x, y, z)] = (BRASS, 0.2)

DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def normal(c):
    nx = ny = nz = 0.0
    x, y, z = c
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            for dz in range(-2, 3):
                if (x + dx, y + dy, z + dz) not in vox:
                    nx += dx
                    ny += dy
                    nz += dz
    n = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / n, ny / n, nz / n


def exposed(c):
    x, y, z = c
    return [d for d in DIRS if (x + d[0], y + d[1], z + d[2]) not in vox]


COLOR = {}
for c in vox:
    faces = exposed(c)
    if not faces:
        continue
    ramp, bias = vox[c]
    x, y, z = c
    n = normal(c)
    lit = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
    t = 0.5 + 0.42 * lit + bias + (random.random() - 0.5) * 0.10
    if ramp is BRASS and y >= 8:
        if x in GROOVES and (z <= 2 or y >= 17) and y >= 13:
            t -= 0.38                                     # the gaps between the finger plates
        if y == 13 and z <= 3:
            t -= 0.22                                     # the line where the finger plates meet the back plate
        if y == 8:
            t -= 0.18
    if ramp is LEATHER and (x + z + y) % 5 == 0:
        t -= 0.08
    if y == 0:
        t -= 0.1
    i = max(0, min(len(ramp) - 1, int(round(t * (len(ramp) - 1)))))
    COLOR[c] = ramp[i]

FACE_SHADE = {(0, 1, 0): 1.0, (0, -1, 0): 0.55, (1, 0, 0): 0.78, (-1, 0, 0): 0.88, (0, 0, 1): 0.7, (0, 0, -1): 0.94}
QUAD = {
    (1, 0, 0): ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
    (-1, 0, 0): ((0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)),
    (0, 1, 0): ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
    (0, -1, 0): ((0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)),
    (0, 0, 1): ((1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)),
    (0, 0, -1): ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
}


def shade(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in col)


def render(yaw, pitch, size=420, scale=17.0):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def proj(px, py, pz):
        px, py, pz = px - W / 2, py - H / 2, pz - D / 2
        rx, rz = px * cy + pz * sy, -px * sy + pz * cy
        ry, rz2 = py * cp - rz * sp, py * sp + rz * cp
        return size / 2 + rx * scale, size / 2 - ry * scale, rz2

    def facing(d):
        rx, rz = d[0] * cy + d[2] * sy, -d[0] * sy + d[2] * cy
        return d[1] * sp + rz * cp < 0

    polys = []
    for c, col in COLOR.items():
        for d in exposed(c):
            if not facing(d):
                continue
            pts = [proj(c[0] + q[0], c[1] + q[1], c[2] + q[2]) for q in QUAD[d]]
            polys.append((sum(p[2] for p in pts) / 4, [(p[0], p[1]) for p in pts], shade(col, FACE_SHADE[d])))
    polys.sort(key=lambda p: -p[0])
    im = Image.new('RGB', (size, size), (46, 46, 52))
    dr = ImageDraw.Draw(im)
    for _, pts, col in polys:
        dr.polygon(pts, fill=col)
    return im


def preview(out):
    views = [(math.radians(a), math.radians(p)) for a, p in ((25, -22), (-40, -22), (160, -22), (25, 35))]
    sheet = Image.new('RGB', (420 * 4, 420), (46, 46, 52))
    for i, (yw, pt) in enumerate(views):
        sheet.paste(render(yw, pt), (420 * i, 0))
    sheet.save(out)
    print('voxels', len(vox), 'surface', len(COLOR))


def export(assets):
    """OBJ in model units (1 voxel = 0.5/16 block... written in block units 0..1), palette texture 64x64."""
    cols = sorted({shade(col, FACE_SHADE[d]) for c, col in COLOR.items() for d in exposed(c)})
    n = 64
    assert len(cols) <= n * n
    tex = Image.new('RGBA', (n, n), (0, 0, 0, 255))
    idx = {}
    for i, col in enumerate(cols):
        tex.putpixel((i % n, i // n), col + (255,))
        idx[col] = i
    os.makedirs(assets + '/textures/item', exist_ok=True)
    os.makedirs(assets + '/models/item', exist_ok=True)
    tex.save(assets + '/textures/item/demolition_gauntlet_3d.png')
    s = 1.0 / 32.0
    ox, oy, oz = 0.5 - W * s / 2, 0.5 - H * s / 2, 0.5 - D * s / 2
    v, vt, f = [], [], []
    for i in range(len(cols)):
        vt.append(((i % n + 0.5) / n, 1.0 - (i // n + 0.5) / n))
    for c, col in COLOR.items():
        for d in exposed(c):
            base = len(v)
            for q in QUAD[d]:
                v.append((ox + (c[0] + q[0]) * s, oy + (c[1] + q[1]) * s, oz + (c[2] + q[2]) * s))
            t = idx[shade(col, FACE_SHADE[d])] + 1
            f.append((base + 1, base + 2, base + 3, base + 4, t))
    with open(assets + '/models/item/demolition_gauntlet_3d.obj', 'w') as o:
        o.write('mtllib demolition_gauntlet_3d.mtl\no gauntlet\n')
        for p in v:
            o.write('v %.5f %.5f %.5f\n' % p)
        for p in vt:
            o.write('vt %.5f %.5f\n' % p)
        o.write('usemtl m\n')
        for a, b, c2, d2, t in f:
            o.write('f %d/%d %d/%d %d/%d %d/%d\n' % (a, t, b, t, c2, t, d2, t))
    with open(assets + '/models/item/demolition_gauntlet_3d.mtl', 'w') as o:
        o.write('newmtl m\nmap_Kd #tex\n')
    print('quads', len(f), 'colours', len(cols))


if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        preview(sys.argv[2])
    else:
        export(sys.argv[2])
