"""The taken hearts where they belong: sunk in the hollow of the chest of each form, alone, in two, three and four, and over a chestplate.
usage: python coracoes_peito.py <preview dir>"""
import functools
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

import coracoes as C
import fallen
import look
from coracao_base import DIRS, ID, SHINE, UNIT, grid, quads

fallen_heart = fallen.heart
SCALE, THIN = 0.196, 0.165                                               # px of the body for each unit of the drawing: across, and in depth
BULGE = 9                                                                # how far the middle is pushed out, in voxels
SINEW = ID['ash']
BACK = -2.0                                                              # what lies behind this depth is inside the body and is never drawn
DARK = np.array((6, 4, 11))


def _smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def ribs(t):
    """The ribs of fallen.body: (height, side, how near the middle its tip comes), in px."""
    return [(h, s, 3.0 - (1.5, 1.0, 1.3, 0.8)[k if s > 0 else (k + 2) % 4] * (1.0, 1.1, 0.7, 0.35)[t]) for k, h in enumerate((3.9, 2.5, 1.1, -0.2)) for s in (1, -1)]


@functools.lru_cache(1)
def sinews():
    """What ties it to the dark behind it."""
    v = C.fresh(5)
    for i, a in enumerate((18, 52, 128, 160, 205, 248, 292, 335)):   # sinews, behind it
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        w = 1.0 if i % 2 else 0.7
        C.cord(v, [(15.8 * c, 14.6 + 15.6 * q, -1.4), (11.5 * c + 1.6 * q, 14.6 + 11.5 * q, 0.2 + (i % 3) * 0.5), (5 * c, 14.6 + 5 * q, 1.4)], (w * 1.25, w * 0.8), 'ash', lambda u, e, f, g: -0.6 + 1.2 * f)
    return C.colours_loose(v)


def swell(m, rgb, t):
    """Pushed out through the hole: the middle bulges past the ribs, each rib sinks its own furrow in it (nothing passes through anything),
    and sinews run from it into the dark, so that it has a root there."""
    x, y, z = grid(C.fresh(0))
    k0 = int((BACK + 16) / UNIT)
    m, rgb = m.copy(), rgb.copy()
    m[:, :, :k0] = 0
    sm, srgb = sinews()
    sm = sm.copy()
    sm[:, :, :k0] = 0
    dome = 1 - _smooth(np.hypot(x[:, :, 0] / 11.5, (y[:, :, 0] - 14.0) / 12.5), 0.12, 1.0)
    push = np.round(BULGE * dome).astype(int)
    k = np.arange(m.shape[2])[None, None, :] - push[:, :, None]
    k = np.where(np.arange(m.shape[2])[None, None, :] >= k0, np.maximum(k, k0), 0)
    m, rgb = np.take_along_axis(m, k, 2), np.take_along_axis(rgb, k[..., None], 2)
    px, py, pz = -x * SCALE, (y - 15.0) * SCALE + fallen.CY, 2.5 + (z - BACK) * THIN
    for h, side, tip in ribs(t):
        d = np.hypot(np.maximum(0, tip - 0.1 - px * side), py - h + 0.06)
        m[(d < 0.52) & (pz > 3.0)] = 0
    free = (m == 0) & (sm > 0)
    m[free], rgb[free] = SINEW, srgb[free]
    return m, rgb


def sunk(m, rgb, t=0):
    """What makes it come out of the chest: the middle stands in the light, the sides turn away into the dark of the hollow, its upper
    lip shades the top, and the ribs that hold it throw their shadow on it."""
    x, y, z = grid(C.fresh(0))
    top = np.where((m > 0).any(2), (m > 0).shape[2] - 1 - np.argmax((m > 0)[:, :, ::-1], 2), 0) * UNIT - 16      # depth of the surface at each point
    near = (np.hypot(x[:, :, 0], y[:, :, 0] - 14) < 9) & (m > 0).any(2)
    peak = np.percentile(top[near], 85)
    r = np.hypot(x / 14.0, (y - 14.0) / 15.0)
    lit = (0.05 + 0.95 * _smooth(z, BACK - 1.0, peak - 1.2)) * (1 - 0.66 * _smooth(r, 0.45, 1.0)) * (1 - 0.35 * _smooth(y, 19, 29)) * (1 - 0.25 * _smooth(-y, -9, 0))
    px, py, pz = -x * SCALE, (y - 15.0) * SCALE + fallen.CY, 2.5 + (z - BACK) * THIN
    shade = np.ones_like(lit)
    for h, side, tip in ribs(t):
        under = _smooth(py, h - 1.3, h - 0.6) * (1 - _smooth(py, h + 0.55, h + 0.8)) * (1 - _smooth(pz, 3.9, 4.6))
        shade = np.minimum(shade, 1 - 0.68 * under * _smooth(px * side, tip - 0.6, tip + 0.1))
    lit = lit * shade
    lit = np.where(m == SINEW, 0.22 + 0.45 * _smooth(-r, -1.1, -0.5), np.where(np.isin(m, list(SHINE)), lit ** 0.6, lit))[..., None]
    out = np.round((DARK * (1 - lit) + np.minimum(rgb * 1.08, 255) * lit) / 6) * 6
    out[m == 0] = 0
    return np.clip(out, 0, 255).astype(np.uint8)


def in_chest(names, t=0, painted=True):
    """[(corners in px of the body bone, normal, colour, glowing)]; the front of the body is -z."""
    out, k0 = [], int((BACK + 16) / UNIT)
    m, rgb = swell(*C.fused(names), t)
    for a, b, d, c, mat in quads(m, sunk(m, rgb, t), painted):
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
    for pts, n, col, g in in_chest(names, t):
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
    w, h = 480, 480
    B, W, I, K = 'vampire_baron', 'wither', 'ignis', 'kraken'
    one = [(0, [B], 198), (0, [B], 228), (0, [B], 256), (0, ['cyclops'], 214),
           (0, [W], 198), (0, [I], 214), (0, ['warden'], 198), (0, ['gaia'], 214),
           (1, [B, W], 190), (1, ['leviathan', I], 198), (3, [B, 'alpha_werewolf'], 214), (2, ['cogwork', 'gaia', 'umvuthi'], 198),
           (3, ['maledictus', 'krampus', 'amarok'], 198), (3, [B, W, I, K], 190), (3, ['warden', 'lord_pumpkinhead', 'tyros', 'dread_lich'], 214), (0, [B], 214, True)]
    shots = [(a[0], a[1], len(a) > 3, a[2], w, h, 40) for a in one]
    im = Image.new('RGB', (w * 4, h * 4))
    with Pool(4) as pool:
        for i, p in enumerate(pool.imap(shot, shots)):
            im.paste(p, (w * (i % 4), h * (i // 4)))
    im.save(os.path.join(out, 'peito.png'))
    for n in (['vampire_baron'], ['vampire_baron', 'wither', 'ignis', 'kraken']):
        print(n, 'faces no peito', len(in_chest(n, painted=False)))
