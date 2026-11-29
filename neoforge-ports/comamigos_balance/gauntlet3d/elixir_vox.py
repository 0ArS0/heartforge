"""The seven Elixires Purificadores as voxel sculptures (1 voxel = 1/32 block), painted like pixel art.
A round flask of real glass with a cork; the setting around it grows richer with the level. The front faces -z.
Each level is exported in two pieces: the frame (cork and setting, opaque) and the glass (see-through). The liquid is
not part of the model: the game draws it every frame so it can lie level and slosh (client/ElixirClient.java, which
repeats the belly's measures below).
usage: python elixir_vox.py preview <out.png>     software render, every level from two sides
       python elixir_vox.py export <assets dir>   OBJ + MTL + palette textures per level"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw


def hx(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def ramp(*cols):
    return [hx(c) for c in cols]


LIQUID = {
    1: ramp('#1f4a12', '#2f6b1a', '#449024', '#5fb234', '#86d150', '#b9ee86', '#e6ffc4'),
    2: ramp('#0c2a70', '#143f9e', '#1c5ccc', '#2b82ea', '#56a8f8', '#96cdff', '#d8efff'),
    3: ramp('#7a2604', '#a53a06', '#cf550a', '#ee7614', '#ff9a30', '#ffc266', '#ffe6b0'),
    4: ramp('#70082e', '#9c1040', '#c81e58', '#e83c78', '#f8689a', '#ffa0c0', '#ffd8e6'),
    5: ramp('#32106a', '#4a1a94', '#6628be', '#8440e0', '#a468f4', '#c8a0ff', '#ecdcff'),
    6: ramp('#6c8ea8', '#8cb0c8', '#acd0e4', '#c8e6f4', '#def2fa', '#f0fafe', '#ffffff'),
    7: ramp('#c88a08', '#e8b018', '#fcd038', '#ffe468', '#fff09c', '#fff8cc', '#ffffff'),
}
GLASS = ramp('#6f8794', '#8aa2ae', '#a8bec8', '#c4d6de', '#dceaf0', '#f2fafc')
CORK = ramp('#3c2410', '#573618', '#734a22', '#8e6030', '#a87840', '#c09458')
TWINE = ramp('#2a1a0c', '#3e2812', '#55381a', '#6c4a24')
LEATHER = ramp('#2f1409', '#401c0c', '#552510', '#682e14', '#773616', '#8e411b')
BRASS = ramp('#5a3a10', '#7a5216', '#9c6c1e', '#b98428', '#d19c34', '#e3b548', '#f1cd68')
GOLD = ramp('#7a4c04', '#a06a08', '#c88c10', '#e8b020', '#fcd040', '#ffe678', '#fff6c0')
DARKM = ramp('#20140c', '#302012', '#442e18', '#5a3e20', '#74522a', '#916a36', '#b08848')   # aged bronze, for VII
LEAF = ramp('#1c3c10', '#2c5a18', '#3f7c22', '#58a030')
RIBBON = ramp('#0a1c50', '#102c78', '#183ea0', '#2456c8')
GEMS = {5: ramp('#3c0a5c', '#6a1490', '#a030d0', '#d070f8', '#f4c8ff'),
        6: ramp('#0c4a6c', '#1478a0', '#30b0d8', '#80e0f8', '#e0fbff'),
        7: ramp('#5c0f0c', '#8f1a14', '#c8302a', '#ee5a48', '#ffb0a0')}

W, H, D = 16, 24, 16
CX, CZ = 7.5, 7.5
BY, BR, SQ = 7.0, 5.6, 1.06      # centre height, radius and vertical squash of the belly
WALL = 1.0                       # glass thickness
FILL = 0.72                      # how much of the belly the liquid takes
LIGHT = (-0.45, 0.75, -0.5)
_n = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _n for v in LIGHT)
DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
FACE_SHADE = {(0, 1, 0): 1.0, (0, -1, 0): 0.55, (1, 0, 0): 0.78, (-1, 0, 0): 0.88, (0, 0, 1): 0.7, (0, 0, -1): 0.94}
QUAD = {
    (1, 0, 0): ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
    (-1, 0, 0): ((0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)),
    (0, 1, 0): ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
    (0, -1, 0): ((0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)),
    (0, 0, 1): ((1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)),
    (0, 0, -1): ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
}


def radial(x, z):
    return math.hypot(x - CX, z - CZ)


def in_belly(x, y, z, rad):
    return y >= 1 and radial(x, z) ** 2 + ((y - BY) * SQ) ** 2 <= rad * rad


def cavity():
    """The hollow of the belly, where the liquid lives."""
    return [(x, y, z) for x in range(W) for y in range(2, H) for z in range(D) if in_belly(x, y, z, BR - WALL)]


def build(level):
    """-> (frame faces, glass faces, liquid faces at rest); a face is (voxel, direction, rgba)."""
    random.seed(40 + level)
    frame, glass = {}, {}
    liquid = LIQUID[level]
    metal = DARKM if level == 7 else (BRASS if level in (3, 4) else GOLD)
    tint = [tuple(int(g * 0.7 + l * 0.3) for g, l in zip(GLASS[i], liquid[min(len(liquid) - 1, i + 1)])) for i in range(len(GLASS))]
    hollow = set(cavity())

    def put(x, y, z, rmp, bias=0.0):
        if 0 <= x < W and 0 <= y < H and 0 <= z < D:
            frame[(x, y, z)] = (rmp, bias)

    for x in range(W):
        for z in range(D):
            r = radial(x, z)
            for y in range(H):
                if in_belly(x, y, z, BR):
                    if (x, y, z) not in hollow:
                        glass[(x, y, z)] = 0.0
                elif 12 <= y <= 16 and 1.0 < r <= 2.1:       # the neck, a tube
                    glass[(x, y, z)] = 0.05
                elif y == 17 and 1.0 < r <= 2.9:             # the lip
                    glass[(x, y, z)] = 0.2
                elif 17 <= y <= 20 and r <= (1.0 if y == 17 else 2.1 + (0.3 if y == 20 else 0)):   # the cork
                    put(x, y, z, CORK, 0.1 if y == 20 else 0.0)

    def ring(y0, y1, rad, rmp, bias=0.0, thick=1.2):
        for x in range(W):
            for z in range(D):
                if rad - thick <= radial(x, z) <= rad:
                    for y in range(y0, y1 + 1):
                        put(x, y, z, rmp, bias)

    def belly_r(y):
        v = BR * BR - ((y - BY) * SQ) ** 2
        return math.sqrt(v) if v > 0 else 0.0

    def ribs(count, rmp, y0, y1, phase=0.0, wide=0.2):
        """Vertical bands hugging the belly, one voxel proud of the glass."""
        for y in range(y0, y1 + 1):
            rad = belly_r(y) + 1.0
            for x in range(W):
                for z in range(D):
                    if rad - 1.2 <= radial(x, z) <= rad:
                        a = math.atan2(z - CZ, x - CX) + phase
                        if abs(math.sin(a * count / 2.0)) < wide:
                            put(x, y, z, rmp, 0.05)

    # --- the setting, richer with every level ---
    if level == 1:
        ring(13, 14, 2.9, TWINE)                             # twine around the neck
        for (x, y, z) in ((11, 12, 6), (12, 11, 6), (12, 10, 5), (13, 10, 6), (12, 9, 6)):
            put(x, y, z, LEAF, 0.1)                          # a leaf tied to it
    elif level == 2:
        ring(13, 15, 3.0, LEATHER)
        ring(5, 6, belly_r(5.5) + 1.0, LEATHER, thick=1.3)   # a strap around the belly
        for (x, y, z) in ((7, 5, 0), (8, 5, 0), (6, 3, 0), (6, 2, 0), (9, 3, 0), (9, 2, 0), (7, 4, 0), (8, 4, 0)):
            put(x, y, z, RIBBON, 0.1)
    else:
        ring(13, 15, 3.0, metal, 0.05)                       # metal collar
        ring(0, 1, 4.0, metal, 0.0, thick=4.0)               # a foot to stand on
        ribs({3: 2, 4: 4, 5: 4, 6: 6, 7: 4}[level], metal, 1, 12 if level >= 4 else 8, phase=math.pi / 2 if level != 6 else 0.0)
        if level >= 4:
            ring(6, 7, belly_r(6.5) + 1.0, metal, 0.05, thick=1.3)      # the girdle
        if level >= 5:
            g = GEMS[level]
            for x in (7, 8):
                for y in (6, 7):
                    put(x, y, 0, g, 0.15)                    # a stone set in the girdle, front and back
                    put(x, y, D - 1, g, 0.0)
            for (x, y) in ((6, 6), (6, 7), (9, 6), (9, 7), (7, 5), (8, 5), (7, 8), (8, 8)):
                put(x, y, 1, metal, 0.15)
            ring(21, 21, 1.6, metal, 0.2, thick=1.6)         # a cap on the cork
        if level >= 6:
            for i in range(4):                               # prongs rising from the collar
                a = math.pi / 4 + i * math.pi / 2
                for k, y in enumerate((16, 17, 18)):
                    rr = 3.4 + k * 0.5
                    put(int(round(CX + math.cos(a) * rr)), y, int(round(CZ + math.sin(a) * rr)), metal, 0.15)
        if level == 7:
            for x in (7, 8):
                for z in (7, 8):
                    put(x, 22, z, GEMS[7], 0.2)              # the crowning stone
            ring(10, 10, belly_r(10) + 1.0, metal, 0.1, thick=1.3)
    for c in frame:
        glass.pop(c, None)

    solid = set(frame) | set(glass) | hollow

    def normal(c, body):
        nx = ny = nz = 0.0
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    if (c[0] + dx, c[1] + dy, c[2] + dz) not in body:
                        nx, ny, nz = nx + dx, ny + dy, nz + dz
        n = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return nx / n, ny / n, nz / n

    def pick(rmp, t):
        return rmp[max(0, min(len(rmp) - 1, int(round(t * (len(rmp) - 1)))))]

    # the cork (and whatever caps it) is a piece of its own: it comes off before the drinking
    corked = {c for c, (rmp, _) in frame.items() if rmp is CORK or c[1] >= 21}
    frame_faces, glass_faces, liquid_faces, cork_faces = [], [], [], []
    for c, (rmp, bias) in frame.items():
        ex = [d for d in DIRS if (q := (c[0] + d[0], c[1] + d[1], c[2] + d[2])) not in frame or (q in corked) != (c in corked)]
        if not ex:
            continue
        n = normal(c, solid)
        t = 0.48 + 0.4 * (n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]) + bias + (random.random() - 0.5) * 0.08
        if rmp is CORK and (c[0] + c[2]) % 3 == 0:
            t -= 0.1
        col = pick(rmp, t)
        for d in ex:
            (cork_faces if c in corked else frame_faces).append((c, d, tuple(max(0, min(255, int(v * FACE_SHADE[d]))) for v in col) + (255,)))
    for c, bias in glass.items():
        ex = [d for d in DIRS if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in solid]
        if not ex:
            continue
        x, y, z = c
        n = normal(c, solid)
        t = 0.55 + 0.35 * (n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]) + bias
        alpha = 26 + int(44 * abs(n[1]))                     # the wall seen edge-on, above and below, is denser
        # the shine of round glass: a bright spot high on the lit side, a faint one low on the other
        spot = math.sqrt((x - 4.4) ** 2 + (y - 9.8) ** 2 + (z - 3.2) ** 2)
        low = math.sqrt((x - 10.6) ** 2 + (y - 3.6) ** 2 + (z - 3.0) ** 2)
        col = pick(tint, t)
        if spot < 1.3:
            col, alpha = (255, 255, 255), 235
        elif spot < 2.3:
            col, alpha = pick(tint, 1.0), 110
        elif low < 1.4:
            col, alpha = pick(tint, 0.9), 80
        if y >= 12:
            alpha = max(alpha, 70)                           # neck and lip: thicker glass
        for d in ex:
            glass_faces.append((c, d, col + (alpha,)))
    order = sorted(hollow, key=lambda c: c[1])
    filled = set(order[:int(len(order) * FILL)])
    top = max(c[1] for c in filled)
    for c in filled:
        col = pick(liquid, 0.72 if c[1] >= top else 0.5 - (top - c[1]) * 0.035)
        for d in DIRS:
            if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in filled:
                liquid_faces.append((c, d, tuple(max(0, min(255, int(v * FACE_SHADE[d]))) for v in col) + (255,)))
    return frame_faces, glass_faces, liquid_faces, cork_faces


def render(parts, yaw, pitch, size=300, scale=11.5):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def proj(px, py, pz):
        px, py, pz = px - W / 2, py - H / 2, pz - D / 2
        rx, rz = px * cy + pz * sy, -px * sy + pz * cy
        ry, rz2 = py * cp - rz * sp, py * sp + rz * cp
        return size / 2 + rx * scale, size / 2 - ry * scale, rz2

    im = Image.new('RGB', (size, size), (46, 46, 52))
    dr = ImageDraw.Draw(im, 'RGBA')
    frame_faces, glass_faces, liquid_faces, cork_faces = parts
    for faces in (frame_faces + cork_faces + liquid_faces, glass_faces):      # opaque first, the glass over it
        polys = []
        for c, d, col in faces:
            rz = -d[0] * sy + d[2] * cy
            if d[1] * sp + rz * cp >= 0:
                continue
            pts = [proj(c[0] + q[0], c[1] + q[1], c[2] + q[2]) for q in QUAD[d]]
            polys.append((sum(p[2] for p in pts) / 4, [(p[0], p[1]) for p in pts], col))
        polys.sort(key=lambda p: -p[0])
        for _, pts, col in polys:
            dr.polygon(pts, fill=col)
    return im


def preview(out):
    size = 300
    sheet = Image.new('RGB', (size * 7, size * 2), (46, 46, 52))
    for lv in range(1, 8):
        parts = build(lv)
        sheet.paste(render(parts, math.radians(25), math.radians(-20)), (size * (lv - 1), 0))
        sheet.paste(render(parts, math.radians(-150), math.radians(-28)), (size * (lv - 1), size))
        print('level', lv, 'frame', len(parts[0]), 'glass', len(parts[1]))
    sheet.save(out)


def export(assets):
    """models/item/elixir/{frame,glass}_<n>.{obj,mtl,json} and textures/item/elixir/{frame,glass}_<n>.png.
    The last pixel of every frame texture is plain white: the game paints the liquid with it."""
    os.makedirs(assets + '/textures/item/elixir', exist_ok=True)
    os.makedirs(assets + '/models/item/elixir', exist_ok=True)
    n, s = 32, 1.0 / 32.0
    ox, oy, oz = 0.5 - W * s / 2, 0.5 - H * s / 2, 0.5 - D * s / 2
    for lv in range(1, 8):
        frame_faces, glass_faces, _, cork_faces = build(lv)
        # under shaders nothing held blends, so there the glass is drawn as its glints, neck and lip alone
        glint_faces = [(c, d, col[:3] + (255,)) for c, d, col in glass_faces if col[3] >= 100 or c[1] >= 10]   # ... and the dome above the liquid, so the neck does not float
        for part, faces in (('frame', frame_faces), ('glass', glass_faces), ('glint', glint_faces), ('cork', cork_faces)):
            name = '%s_%d' % (part, lv)
            cols = sorted({col for _, _, col in faces})
            assert len(cols) < n * n
            tex = Image.new('RGBA', (n, n), (255, 255, 255, 255) if part == 'frame' else (255, 255, 255, 0))
            idx = {}
            for i, col in enumerate(cols):
                tex.putpixel((i % n, i // n), col)
                idx[col] = i + 1
            tex.save('%s/textures/item/elixir/%s.png' % (assets, name))
            with open('%s/models/item/elixir/%s.obj' % (assets, name), 'w') as o:
                o.write('mtllib %s.mtl\no %s\n' % (name, part))
                for c, d, _ in faces:
                    for q in QUAD[d]:
                        o.write('v %.5f %.5f %.5f\n' % (ox + (c[0] + q[0]) * s, oy + (c[1] + q[1]) * s, oz + (c[2] + q[2]) * s))
                for i in range(len(cols)):
                    o.write('vt %.5f %.5f\n' % ((i % n + 0.5) / n, 1.0 - (i // n + 0.5) / n))
                o.write('usemtl m\n')
                for k, (_, _, col) in enumerate(faces):
                    b, t = k * 4, idx[col]
                    o.write('f %d/%d %d/%d %d/%d %d/%d\n' % (b + 1, t, b + 2, t, b + 3, t, b + 4, t))
            with open('%s/models/item/elixir/%s.mtl' % (assets, name), 'w') as o:
                o.write('newmtl m\nmap_Kd #tex\n')
            with open('%s/models/item/elixir/%s.json' % (assets, name), 'w') as o:
                o.write('{"loader": "neoforge:obj", "model": "comamigos_balance:models/item/elixir/%s.obj", "flip_v": true, '
                        '"shade_quads": false, "automatic_culling": false, "textures": {"tex": "comamigos_balance:item/elixir/%s", '
                        '"particle": "comamigos_balance:item/purifying_elixir_%d"}}\n' % (name, name, lv))
            print(name, 'quads', len(faces), 'colours', len(cols))
    print('liquid colours (deep, body, surface) per level:')
    for lv in range(1, 8):
        print('  {' + ', '.join('0x%02X%02X%02X' % LIQUID[lv][i] for i in (2, 3, 5)) + '},')
    print('cavity voxels', len(cavity()))


if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        preview(sys.argv[2])
    else:
        export(sys.argv[2])
