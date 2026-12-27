"""Preview of the Dracônico on a mannequin, without the game: the same quads the mod draws, placed on the bones.
usage: python drac_preview.py <out dir> [stages e.g. 0123]"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drac_vox as D  # noqa: E402
from voxlib import rnd, hx  # noqa: E402


def T(x, y, z):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def R(axis, a):
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def Sc(k):
    m = np.eye(4)
    m[0, 0] = m[1, 1] = m[2, 2] = k
    return m


SKIN, HAIR, TUNIC, BELT, PANTS, BOOT = [hx(c) for c in ('#c69674', '#3b2a20', '#4a5560', '#2b2320', '#3a3340', '#231c1a')]


def skin(bone, d, p):
    x, y, z = p
    if bone == 'head':
        if d == (0, 1, 0) or d == (0, 0, 1) and y > -2 or d[0] != 0 and (y > 0 or z > 1) or d == (0, 0, -1) and y > 2:
            return HAIR
        if d == (0, 0, -1) and -1 <= y < 0 and 1 <= abs(x) < 3:
            return (58, 90, 140) if abs(x) < 2 else (235, 235, 235)
        if d == (0, 0, -1) and -3 <= y < -2 and abs(x) < 1:
            return (138, 90, 72)
        return SKIN
    if bone == 'body':
        if -5 <= y < -4:
            return BELT
        return SKIN if (d == (0, 0, -1) and y > 5 and abs(x) < 1) else TUNIC
    if bone.startswith('arm'):
        return TUNIC if y > 2 else SKIN
    return PANTS if y > -3 else BOOT


def mannequin(bone, half):
    out = []
    hxs, hys, hzs = half
    for d in D.NB6:
        ax = [a for a in range(3) if d[a] == 0]
        fa = [a for a in range(3) if d[a] != 0][0]
        for u in range(-half[ax[0]], half[ax[0]]):
            for v in range(-half[ax[1]], half[ax[1]]):
                corners = []
                for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    c = [0.0, 0.0, 0.0]
                    c[ax[0]], c[ax[1]], c[fa] = u + du, v + dv, half[fa] * d[fa]
                    corners.append(tuple(c))
                mid = [0.0, 0.0, 0.0]
                mid[ax[0]], mid[ax[1]], mid[fa] = u + 0.5, v + 0.5, half[fa] * d[fa]
                col = skin(bone, d, mid)
                k = 0.94 + 0.12 * rnd('sk', bone, d, u, v)
                out.append((corners, d, tuple(min(255, int(c * k)) for c in col), False))
    return out


def scene(t, age=0.0, swing=0.0, speed=0.0, walk=0.0, parts=None):
    """[(4 world corners, world normal, colour, glow)]"""
    parts = parts or D.build(t)
    sw = math.sin(swing * 0.6662) * walk
    bones = {
        'head': (T(0, 28, 0) @ Sc(1.03), (4, 4, 4), T(0, 28, 0)),
        'body': (T(0, 18, 0), (4, 6, 2), None),
        'arm_r': (T(5, 22, 0) @ R(2, 0.07) @ R(0, sw) @ T(1, -4, 0), (2, 6, 2), None),
        'arm_l': (T(-5, 22, 0) @ R(2, -0.07) @ R(0, -sw) @ T(-1, -4, 0), (2, 6, 2), None),
        'leg_r': (T(2, 12, 0) @ R(0, -sw * 1.2) @ T(0, -6, 0), (2, 6, 2), None),
        'leg_l': (T(-2, 12, 0) @ R(0, sw * 1.2) @ T(0, -6, 0), (2, 6, 2), None),
    }
    out = []

    def add(M, qs, glow):
        for corners, d, col in qs:
            w = [tuple((M @ np.array([c[0], c[1], c[2], 1.0]))[:3]) for c in corners]
            n = tuple((M[:3, :3] @ np.array(d, float)))
            out.append((w, n, col, glow))

    for name, (M, half, Mskin) in bones.items():
        P = parts[name]
        for corners, d, col, g in mannequin(name, half):
            add(Mskin if Mskin is not None else M, [(corners, d, col)], False)
        add(M, D.quads(P.faces('hug', D.RAMPS)), False)
        add(M, D.quads(P.faces('out', D.RAMPS)), False)
        add(M, D.quads(P.glow_faces(D.GLOW), D.PUSH), True)
    n, _, _, L = D.TAIL[t]
    M = bones['body'][0] @ T(*D.TAIL_BASE)
    for k, P in enumerate(parts['tail']):
        rx, ry, rz = D.tail_angles(n, k, age, swing, speed)
        M = M @ R(0, rx) @ R(1, ry) @ R(2, rz)
        add(M, D.quads(P.faces('out', D.RAMPS)), False)
        add(M, D.quads(P.glow_faces(D.GLOW), D.PUSH), True)
        M = M @ T(0, 0, L)
    return out


def render(quads, yaw, pitch, size, scale, centre=(0, 18, 3), bg=(34, 36, 44)):
    """Orthographic, z-buffered."""
    C = (R(0, math.radians(pitch)) @ R(1, math.radians(yaw)))[:3, :3]
    light = np.array((-0.45, 0.75, 0.5))
    light /= np.linalg.norm(light)
    W, H = size
    k = (np.arange(H) / H)[:, None, None]
    img = (np.array(bg, float)[None, None, :] * (1.18 - 0.42 * k)) * np.ones((H, W, 1))
    zb = np.full((H, W), -1e9)
    cen = np.array(centre, float)
    for w, n, col, glow in quads:
        nv = C @ np.array(n)
        if nv[2] <= 0.02:
            continue
        pts = np.array([C @ (np.array(p) - cen) for p in w])
        sx = W / 2 + pts[:, 0] * scale
        sy = H / 2 - pts[:, 1] * scale
        x0, x1 = max(0, int(math.floor(sx.min()))), min(W - 1, int(math.ceil(sx.max())))
        y0, y1 = max(0, int(math.floor(sy.min()))), min(H - 1, int(math.ceil(sy.max())))
        if x0 > x1 or y0 > y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        e1x, e1y, e2x, e2y = sx[1] - sx[0], sy[1] - sy[0], sx[3] - sx[0], sy[3] - sy[0]
        det = e1x * e2y - e1y * e2x
        if abs(det) < 1e-9:
            continue
        a = ((gx - sx[0]) * e2y - (gy - sy[0]) * e2x) / det
        b = ((gy - sy[0]) * e1x - (gx - sx[0]) * e1y) / det
        ins = (a >= -0.02) & (a <= 1.02) & (b >= -0.02) & (b <= 1.02)
        z = pts[0, 2] + a * (pts[1, 2] - pts[0, 2]) + b * (pts[3, 2] - pts[0, 2]) + (0.03 if glow else 0.0)
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        ok = ins & (z > sub)
        if not ok.any():
            continue
        sh = 1.0 if glow else 0.5 + 0.5 * max(0.0, float(nv @ light)) ** 0.8
        sub[ok] = z[ok]
        img[y0:y1 + 1, x0:x1 + 1][ok] = np.minimum(255, np.array(col, float) * sh)
    return Image.fromarray(img.astype(np.uint8))


def sheet(out, stages):
    views = [('frente', 205, 12), ('costas', 30, 12), ('lado', 270, 6)]
    W, H, S = 470, 560, 10.5
    names = ['Escamado', 'Despertar', 'Ascendente', 'Ancestral']
    for vn, yaw, pitch in views:
        img = Image.new('RGB', (W * len(stages), H))
        for i, t in enumerate(stages):
            q = scene(t)
            img.paste(render(q, yaw, pitch, (W, H), S, centre=(0, 20, 3)), (W * i, 0))
            ImageDraw.Draw(img).text((W * i + 12, 10), '%d  %s' % (t, names[t]), fill=(230, 220, 200))
        img.save(os.path.join(out, 'drac_%s.png' % vn))
    for t in stages:                                                     # portrait, close on the head and chest
        q = scene(t)
        im = Image.new('RGB', (1000, 620))
        im.paste(render(q, 205, 10, (500, 620), 24, centre=(0, 27, 1)), (0, 0))
        im.paste(render(q, 40, 14, (500, 620), 24, centre=(0, 26, 3)), (500, 0))
        im.save(os.path.join(out, 'drac_busto_%d.png' % t))


if __name__ == '__main__':
    o = sys.argv[1]
    os.makedirs(o, exist_ok=True)
    sheet(o, [int(c) for c in (sys.argv[2] if len(sys.argv) > 2 else '0123')])
    print('ok')
