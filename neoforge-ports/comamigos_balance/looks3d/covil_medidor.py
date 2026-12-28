"""The images of the forge meter (client/ForgeMeter): each lair piece seen from the front, and the plate behind it, cold and tempered.
Writes assets/comamigos_balance/textures/gui/forge/*.png. usage: python looks3d/covil_medidor.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from covil import ITEMS, textures
from covil_vol import GLOW

OUT = os.path.join(HERE, '../src/main/resources/assets/comamigos_balance/textures/gui/forge')
W, H = 48, 50


def icon(v, tex):
    """The sculpture from the front and a little from above: one voxel is one pixel."""
    sh, out = v.shade(), np.zeros((48, 32, 4))
    for z in range(32):
        for y in range(32):
            for x in np.nonzero(v.m[:, y, z])[0]:
                m, top = v.m[x, y, z], y == 31 or not v.m[x, y + 1, z]
                f = 1.0 if m in GLOW else sh[x, y, z] * (1.12 if top else 0.88)
                out[36 - y + int(z * 0.28), x] = (*np.clip(tex[m, (z if top else 15 - y % 16) % 16, x % 16] * f, 0, 255), 255)
    ys = np.nonzero(out[..., 3].any(1))[0]
    out = out[ys[0]:ys[-1] + 1][:40]
    full, k = np.zeros((40, 32, 4)), (40 - len(out)) // 2
    full[k:k + len(out)] = out
    return full


def plate(ready, line=((176, 122, 38), (236, 184, 74), (255, 214, 104)), claw=(232, 218, 186)):
    """Basalt with cut corners and a line of metal (dark, bright, ready), held from above by two claws."""
    a, rng = np.zeros((H, W, 4)), np.random.default_rng(4)
    for y in range(4, H - 3):
        for x in range(2, W - 2):
            c = min(x - 2, W - 3 - x) + min(y - 4, H - 4 - y)
            if c < 5:
                continue
            n = rng.random()
            a[y, x] = (14, 11, 17, 255) if c < 6 or x in (2, W - 3) or y in (4, H - 4) else (30 + 8 * n, 25 + 6 * n, 36 + 9 * n, 226)
            if c == 7 or (c > 7 and (x in (4, W - 5) or y in (6, H - 6))):
                g = np.array(line[2] if ready else line[0] if (x + y) % 5 else line[1], float)
                a[y, x] = (*g * (1 if ready else 0.85), 255)
    for s in (0, 1):
        for i, (x, y) in enumerate(((11, 9), (10, 8), (9, 7), (8, 6), (7, 5), (6, 4), (6, 3), (6, 2), (7, 1), (9, 0))):
            for d in range((1, 2, 3, 3, 4, 4, 4, 4, 4, 3)[i]):
                a[y, x + d if s == 0 else W - 1 - x - d] = (*(np.array(claw) * (1.08 - 0.03 * i - 0.15 * d)), 255)
    return a


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    tex = textures()
    for name, a in [(n, icon(make(), tex)) for n, make in ITEMS.items()] + [('plate', plate(False)), ('plate_ready', plate(True))]:
        Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA').save(os.path.join(OUT, name + '.png'))
        print(name, os.path.getsize(os.path.join(OUT, name + '.png')))
