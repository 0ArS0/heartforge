"""The taken hearts where they belong: sunk in the hollow of the chest of each form, alone, in two, three and four, and over a chestplate.
usage: python coracoes_peito.py <preview dir>"""
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

import coracoes as C
import fallen
import look
from coracao_base import DIRS, ID, N, SHINE, UNIT, grid, quads

fallen_heart = fallen.heart
SCALE, THIN = 0.192, 0.105                                               # px of the body for each unit of the drawing: across, and in depth
BACK = -2.0                                                              # what lies behind this depth is inside the body and is never drawn
DARK = np.array((9, 7, 15))


def _smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def sunk(m, rgb):
    """The dark of the hollow lies over the heart: what is deep in it, near its rim or under its upper lip is swallowed; the middle comes out."""
    x, y, z = grid(C.fresh(0))
    r = np.hypot(x / 14.5, (y - 14.5) / 15.5)
    lit = (0.14 + 0.86 * _smooth(z, -3.0, 3.6)) * (1 - 0.70 * _smooth(r, 0.52, 1.04)) * (1 - 0.32 * _smooth(y, 20, 30))
    lit = np.where(np.isin(m, list(SHINE - {ID['seam']})), lit ** 0.55, np.where(m == ID['seam'], lit ** 0.7, lit))[..., None]
    out = np.round((DARK * (1 - lit) + rgb * lit) / 7) * 7
    out[m == 0] = 0
    return np.clip(out, 0, 255).astype(np.uint8)


def in_chest(names, painted=True):
    """[(corners in px of the body bone, normal, colour, glowing)]; the front of the body is -z."""
    out, k0 = [], int((BACK + 16) / UNIT)
    for m, rgb in C.slices(names):
        m = m.copy()
        m[:, :, :k0] = 0
        for a, b, d, c, mat in quads(m, sunk(m, rgb), painted):
            if d == 5 and a[2] == k0:
                continue
            pts = [(-(p[0] * UNIT - 16) * SCALE, fallen.CY + (p[1] * UNIT - 15.0) * SCALE, -2.5 - (p[2] * UNIT - 16 - BACK) * THIN) for p in C.corners(a, b, d)]
            D = DIRS[d]
            out.append((pts, (-D[0], D[1], -D[2]), c, mat in SHINE))
    return out


def body(t, names, armour=False):
    fallen.heart = lambda *a, **k: None                                  # his own makes room
    try:
        parts = fallen.build(t)
    finally:
        fallen.heart = fallen_heart
    q = look.scene(parts, fallen.RAMPS, fallen.GLOW)
    if armour:                                                           # a plain chestplate, 1 px off the body as the game wears it
        x, y0, y1, z = 4.9, 11.2, 24.9, 2.95
        for z0, n in ((-z, -1), (z, 1)):
            q.append(([(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0)], (0, 0, n), (112, 206, 206), False))
        for x0, n in ((-x, -1), (x, 1)):
            q.append(([(x0, y0, -z), (x0, y0, z), (x0, y1, z), (x0, y1, -z)], (n, 0, 0), (96, 186, 188), False))
    out = 0.62 if armour else 0.0
    if armour:                                                           # the hollow shows through the plate
        for i in range(-13, 13):
            for j in range(-13, 13):
                a, b = i * 0.25, fallen.CY + j * 0.25
                if (abs(a + 0.125) / 3.1) ** 2.6 + (abs(j * 0.25 + 0.125) / 3.1) ** 2.6 < 1:
                    q.append(([(a, b + 18, -3.05), (a + 0.25, b + 18, -3.05), (a + 0.25, b + 18.25, -3.05), (a, b + 18.25, -3.05)], (0, 0, -1), tuple(int(c) for c in DARK), False))
    for pts, n, col, g in in_chest(names):
        q.append(([(x, y + 18, z - out) for x, y, z in pts], n, col, g))
    return q


def shot(a):
    t, names, arm, yaw, w, h, zoom = a
    p = look.DP.render(body(t, names, arm), yaw, 6, (w, h), zoom, centre=(0, 20.6, 0))
    ImageDraw.Draw(p).text((8, 8), fallen.NAMES[t] + (' com peitoral' if arm else '') + ': ' + ', '.join(names), fill=(235, 225, 205))
    return p


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    w, h = 400, 400
    one = [(0, ['vampire_baron'], 198), (0, ['vampire_baron'], 225), (0, ['wither'], 198), (0, ['ignis'], 198), (0, ['kraken'], 198),
           (0, ['gaia'], 198), (0, ['warden'], 198), (0, ['cyclops'], 198), (1, ['vampire_baron', 'wither'], 198), (1, ['leviathan', 'ignis'], 198),
           (2, ['cogwork', 'gaia', 'umvuthi'], 198), (3, ['maledictus', 'krampus', 'amarok'], 198), (3, ['vampire_baron', 'wither', 'ignis', 'kraken'], 198), (3, ['warden', 'lord_pumpkinhead', 'tyros', 'dread_lich'], 198), (0, ['vampire_baron'], 198, True)]
    shots = [(a[0], a[1], len(a) > 3, a[2], w, h, 32) for a in one]
    im = Image.new('RGB', (w * 5, h * 3))
    with Pool(4) as pool:
        for i, p in enumerate(pool.imap(shot, shots)):
            im.paste(p, (w * (i % 5), h * (i // 5)))
    im.save(os.path.join(out, 'peito.png'))
    for n in (['vampire_baron'], ['vampire_baron', 'wither', 'ignis', 'kraken']):
        print(n, 'faces no peito', len(in_chest(n, False)))
