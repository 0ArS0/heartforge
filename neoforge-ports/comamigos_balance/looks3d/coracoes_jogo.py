"""Takes the 53 taken hearts (and the lamp of the unburied, held like them) into the game: one small file each in src/main/resources/heartforge_hearts, plus the sinews of the chest.
The game fuses them, sets them in the hollow and paints them by itself (client/TakenShape.java repeats coracoes.fused and coracoes_peito).
File (gzip, big endian): colours (count - 1, then r g b shines), 64x64x64 bits of what is solid (x, y, z), one colour for each voxel of the skin.
usage: python coracoes_jogo.py [names]      python coracoes_jogo.py --icone <names> (the picture for the bag, for those that had none)      python coracoes_jogo.py --prova <dir with what TakenShapeTest wrote>"""
import gzip
import os
import sys
from multiprocessing import Pool

import numpy as np

import coracoes as C
import coracoes_peito as P
from coracao_base import SHINE

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/resources/heartforge_hearts')


def skin(m):
    f = np.pad(m > 0, 1)
    core = f.copy()
    for ax in range(3):
        for d in (1, -1):
            core &= np.roll(f, d, ax)
    return (f & ~core)[1:-1, 1:-1, 1:-1]


def pack(m, rgb):
    s = skin(m)
    c = np.c_[rgb[s].astype(np.int64), np.isin(m[s], list(SHINE))]
    key = c[:, 0] << 17 | c[:, 1] << 9 | c[:, 2] << 1 | c[:, 3]
    seen, back, n = np.unique(key, return_inverse=True, return_counts=True)
    pal = np.c_[seen >> 17, seen >> 9 & 255, seen >> 1 & 255, seen & 1]
    if len(pal) > 256:                                                   # the rarest take the nearest of the others
        keep = np.argsort(-n, kind='stable')[:256]
        d = ((pal[:, None, :3] - pal[keep][None, :, :3]) ** 2).sum(2) + 1000000 * (pal[:, None, 3] != pal[keep][None, :, 3])
        back, pal = d.argmin(1)[back], pal[keep]
    raw = bytes([len(pal) - 1]) + pal.astype(np.uint8).tobytes() + np.packbits(m > 0).tobytes() + back.astype(np.uint8).tobytes()
    return gzip.compress(raw, 9, mtime=0), len(seen)


def one(n):
    data, colours = pack(*(P.sinews() if n == 'nervos' else C.colours({**C.HEARTS, **C.THINGS}[n]())))
    open(os.path.join(OUT, n + '.gz'), 'wb').write(data)
    return n, len(data), colours


def icon(n):
    """The sculpture from the front, a little from above, as a picture of 32 by 32 with a dark line around it."""
    from PIL import Image
    thing = n in C.THINGS
    m, rgb = C.colours({**C.HEARTS, **C.THINGS}[n]())
    f = m > 0
    shine = np.isin(m, list(SHINE))
    big, solid = np.zeros((64, 64, 3), np.float32), np.zeros((64, 64), bool)
    for y in range(64):
        for z in range(64):
            on = f[:, y, z]
            top = on & ~(f[:, y + 1, z] if y < 63 else np.zeros(64, bool))
            v = 63 - y + int((z - 32) * 0.16)
            if 0 <= v < 64 and on.any():
                big[v, on] = (rgb[on, y, z] * np.where(shine[on, y, z], 1.0, np.where(top[on], 1.16, 0.94))[:, None]).clip(0, 255)
                solid[v, on] = True
    ys, xs = np.nonzero(solid)
    k = 60 / max(np.ptp(ys) + 1, np.ptp(xs) + 1)
    img = Image.fromarray(np.dstack([big, solid * 255.0]).astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    a = np.asarray(img).astype(np.float32)
    w, h = max(1, round(img.width * k / 2)), max(1, round(img.height * k / 2))
    pre = np.dstack([a[..., :3] * (a[..., 3:] / 255), a[..., 3:]])
    small = np.dstack([np.asarray(Image.fromarray(pre[..., c]).resize((w, h), Image.BOX)) for c in range(4)])
    q = small[..., 3] > 110
    col = small[..., :3] / np.maximum(small[..., 3:], 1) * 255
    col = np.clip((col - 110) * 1.14 + 112, 0, 255)
    out = np.zeros((32, 32, 4), np.uint8)
    y0, x0 = (32 - h) // 2, (32 - w) // 2
    out[y0:y0 + h, x0:x0 + w][q] = np.c_[np.round(col[q] / 8) * 8, np.full(q.sum(), 255)].clip(0, 255).astype(np.uint8)
    p = np.pad(out[..., 3] > 0, 1)
    edge = (np.roll(p, 1, 0) | np.roll(p, -1, 0) | np.roll(p, 1, 1) | np.roll(p, -1, 1))[1:-1, 1:-1] & ~p[1:-1, 1:-1]
    out[edge] = (18, 12, 16, 255)
    there = os.path.join(OUT, '../assets/comamigos_balance/textures/item', {'candeia': 'candeia', 'candeia_acesa': 'candeia_acesa'}.get(n, n + '_heart') + '.png')
    Image.fromarray(out, 'RGBA').save(there)


def compare(d):
    """What the game makes of them against what the generator makes: the same voxels, and how far the colours that can be seen are."""
    bad = 0
    for f in sorted(os.listdir(d)):
        t, names = int(f[0]), f[2:-4].split('+')
        raw = np.fromfile(os.path.join(d, f), np.uint8).reshape(64, 64, 64, 4)
        m, rgb = P.swell(*C.fused(names), t)
        rgb = P.sunk(m, rgb, t)
        there, here = raw[..., 0] > 0, m > 0
        s = skin(m) & there
        s[:, :, :29] = False
        off = np.abs(raw[..., 1:].astype(int) - rgb)[s].max(1)
        diff = int((there != here).sum())
        ok = diff < 0.004 * here.sum() and off.mean() < 6
        bad += not ok
        print(f'{f[:-4]:58} voxels {here.sum():6} diferentes {diff:4}  cor: media {off.mean():.2f}, 99% ate {np.percentile(off, 99):.0f}', '' if ok else '  <-- FORA')
    sys.exit(bool(bad))


if __name__ == '__main__':
    if sys.argv[1:2] == ['--prova']:
        compare(sys.argv[2])
    if sys.argv[1:2] == ['--icone']:
        [icon(n) for n in sys.argv[2:]]
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as pool:
        r = list(pool.imap(one, sys.argv[1:] or [*C.NAMES, *C.THINGS, 'nervos']))
    print(len(r), 'arquivos,', sum(q[1] for q in r) // 1024, 'KB; mais cores num so:', max(q[2] for q in r))
