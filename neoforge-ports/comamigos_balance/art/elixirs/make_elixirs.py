"""Elixir Purificador I-VII textures (32x32) from the user's AI sheet of 6 bottles.
I green, II blue, III orange, IV pink, V purple, VI pearl (recoloured purple), VII gold.
usage: python make_elixirs.py <sheet.png> <out_dir>"""
import colorsys, os, sys
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGB')
W, H = im.size
SEGS = [(59, 233), (348, 529), (630, 824), (905, 1126), (1200, 1412), (1491, 1727)]
Y0, Y1 = 60, 470
SCALE = 31 / 395            # one scale for all: the golden VII (tallest) fills the 32px height


def fg(p):
    r, g, b = p
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return (s > 0.45 and v > 0.35) or v > 0.6


def extract(a, b):
    """Find this bottle's own pixel grid (block size + offset with the most uniform blocks) and take each block's
    median colour: crisp pixels instead of blurred averages."""
    import numpy as np
    crop = np.asarray(im.crop((a - 14, Y0, b + 14, Y1))).astype(float)
    ch, cw = crop.shape[:2]
    best = None
    for s10 in range(120, 152, 2):
        sz = s10 / 10
        for ox in range(int(sz)):
            for oy in range(int(sz)):
                tot, n = 0.0, 0
                for y in np.arange(oy, ch - sz, sz)[::2]:
                    for x in np.arange(ox, cw - sz, sz)[::2]:
                        blk = crop[int(y + sz * .25):int(y + sz * .75), int(x + sz * .25):int(x + sz * .75)]
                        tot += blk.var(axis=(0, 1)).sum()
                        n += 1
                if best is None or tot / n < best[0]:
                    best = (tot / n, sz, ox, oy)
    _, sz, ox, oy = best
    ys, xs = np.arange(oy, ch - sz + 1, sz), np.arange(ox, cw - sz + 1, sz)
    out = Image.new('RGBA', (len(xs), len(ys)), (0, 0, 0, 0))
    op = out.load()
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            blk = crop[int(y + sz * .2):int(y + sz * .8), int(x + sz * .2):int(x + sz * .8)].reshape(-1, 3)
            med = np.median(blk, axis=0)
            r, g, b_ = (int(v) for v in med)
            fgc = sum(1 for px in blk if fg(tuple(int(v) for v in px)))
            dark = (r + g + b_) / 3 < 60
            if fgc / len(blk) > 0.35 or (dark and fgc > 0):
                op[i, j] = (r, g, b_, 255)
    # drop dark cells that only touch the background (the blurred backdrop, not the outline)
    w, h = out.size
    px = out.load()
    for j in range(h):
        for i in range(w):
            r, g, b_, al = px[i, j]
            if al and (r + g + b_) / 3 < 60:
                bright = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                             if 0 <= i + dx < w and 0 <= j + dy < h and px[i + dx, j + dy][3] and sum(px[i + dx, j + dy][:3]) / 3 >= 60)
                if not bright:
                    px[i, j] = (0, 0, 0, 0)
    return out.crop(out.getbbox())


def outline(img):
    """1px dark outline around the silhouette (where the AI's black border was lost against the dark background)."""
    w, h = img.size
    out = img.copy()
    p, o = img.load(), out.load()
    for y in range(h):
        for x in range(w):
            if p[x, y][3]:
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and p[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[x, y] = (34, 18, 14, 255)
    return out


def place(sprite):
    canvas = Image.new('RGBA', (34, 34), (0, 0, 0, 0))
    w, h = sprite.size
    canvas.paste(sprite, ((34 - w) // 2, 34 - h - 1), sprite)
    canvas = outline(canvas)
    return canvas.crop((1, 1, 33, 33))


def pearl(img):
    """Purple liquid -> pearl white with a faint cyan sheen; the gold frame and cork stay as they are."""
    out = img.copy()
    p = out.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = p[x, y]
            if not a:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 0.68 <= h <= 0.92 and s > 0.25:          # purples / magentas only
                nv = min(1.0, 0.45 + v * 0.6)
                nr, ng, nb = colorsys.hsv_to_rgb(0.52, min(0.18, s * 0.25), nv)
                p[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    return out


sprites = [extract(a, b) for a, b in SEGS]
order = [sprites[0], sprites[1], sprites[2], sprites[3], sprites[4], pearl(sprites[4]), sprites[5]]
sheet = Image.new('RGBA', (7 * 32 * 6 + 80, 32 * 6 + 20), (40, 44, 52, 255))
for lvl, s in enumerate(order, 1):
    t = place(s)
    t.save(os.path.join(out, f'purifying_elixir_{lvl}.png'))
    sheet.paste(t.resize((192, 192), Image.NEAREST), (10 + (lvl - 1) * 202, 10), t.resize((192, 192), Image.NEAREST))
sheet.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'elixir_preview.png'))
print('7 elixirs ->', out, [s.size for s in sprites])
