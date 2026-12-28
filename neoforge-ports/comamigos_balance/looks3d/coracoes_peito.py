"""The taken hearts where they belong: in the hollow of the chest of each form, alone, in two, three and four, and over a chestplate.
usage: python coracoes_peito.py <preview dir>"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import coracoes as C
import fallen
import look
from coracoes import DIRS, HEARTS, N, SHINE, TABLE

fallen_heart = fallen.heart
SCALE, THIN = 0.205, 0.17                                                # px of the body for each voxel: across, and in depth
FRONT = 14                                                               # what lies behind this voxel is inside the body and is never drawn


def in_chest(names, beat=1.0):
    """[(corners in px of the body bone, normal, colour, glowing)]; the front of the body is -z."""
    out = []
    for m, lv in C.slices(names):
        m = m.copy()
        m[:, :, :FRONT] = 0
        for a, b, d, c in C.quads(m, lv):
            if d == 5 and a[2] == FRONT:
                continue
            pts = [(-(p[0] - N / 2) * SCALE * beat, fallen.CY + (p[1] - 15.0) * SCALE * beat, -2.5 - (p[2] - FRONT) * THIN * beat) for p in C.corners(a, b, d)]
            D = DIRS[d]
            out.append((pts, (-D[0], D[1], -D[2]), tuple(int(q) for q in TABLE[c // 7, c % 7]), c // 7 in SHINE))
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
    for pts, n, col, g in in_chest(names):
        q.append(([(x, y + 18, z - out) for x, y, z in pts], n, col, g))
    return q


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    B, W, I, K, G, V = HEARTS
    shots = [(0, [B]), (0, [W]), (0, [I]), (0, [K]), (0, [G]), (0, [V]),
             (1, [B, W]), (1, [K, I]), (2, [G, V]), (2, [B, V]), (3, [W, I]), (3, [K, G]),
             (3, [B, W, I]), (3, [K, G, V]), (3, [B, W, I, K]), (3, [V, G, I, B]), (0, [B]), (3, [B, W])]
    w, h = 420, 460
    im = Image.new('RGB', (w * 6, h * 3))
    for i, (t, names) in enumerate(shots):
        arm = i >= 16
        q = body(t, names, arm)
        p = look.DP.render(q, 198, 6, (w, h), 25, centre=(0, 21.5, 0))
        ImageDraw.Draw(p).text((8, 8), fallen.NAMES[t] + (' com peitoral' if arm else '') + ': ' + ', '.join(names), fill=(235, 225, 205))
        im.paste(p, (w * (i % 6), h * (i // 6)))
    im.save(os.path.join(out, 'peito.png'))
    for n in ([B], [B, W], [B, W, I], [B, W, I, K]):
        print(n, 'faces no peito', len(in_chest(n)))
