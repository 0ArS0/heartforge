"""Loot bag textures (32x32) from the user's AI sheet of 6 bags on a white background.
usage: python make_bags.py <sheet.png> <out_dir>"""
import colorsys, os, sys
from collections import deque
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
KEYS = ['comum', 'incomum', 'rara', 'epica', 'lendaria', 'mitica']
im = Image.open(src).convert('RGB')
a = np.asarray(im).astype(int)
H, W = a.shape[:2]
a[:, :12] = 255   # the screenshot's dark border on the far left


def is_bg(p):
    r, g, b = p
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return v > 0.86 and s < 0.10


# background mask: flood fill from the borders through near-white pixels
bg = np.zeros((H, W), bool)
q = deque([(0, x) for x in range(W)] + [(H - 1, x) for x in range(W)] + [(y, 0) for y in range(H)] + [(y, W - 1) for y in range(H)])
while q:
    y, x = q.popleft()
    if not (0 <= y < H and 0 <= x < W) or bg[y, x] or not is_bg(a[y, x]):
        continue
    bg[y, x] = True
    q.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))


def solid(p):
    """Part of the bag itself, not the soft glow/haze around the legendary and mythic bags."""
    r, g, b = p
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return v < 0.80 or s > 0.55


fgm = ~bg & np.array([[solid(a[y, x]) for x in range(W)] for y in range(H)])
cols = fgm.sum(axis=0) > 2
segs, inside = [], False
for x in range(W):
    if cols[x] and not inside:
        start, inside = x, True
    elif not cols[x] and inside:
        if x - start > 25:
            segs.append((start, x))
        inside = False
assert len(segs) == 6, segs

boxes = []
for x0, x1 in segs:
    ys = np.where(fgm[:, x0:x1].sum(axis=1) > 0)[0]
    boxes.append((x0, ys[0], x1, ys[-1] + 1))
tallest = max(max(b[2] - b[0], b[3] - b[1]) for b in boxes)
scale = 30 / tallest          # one scale for all bags: the biggest fills 30px


def outline(img):
    w, h = img.size
    o = img.copy()
    p, op = img.load(), o.load()
    for y in range(h):
        for x in range(w):
            if p[x, y][3]:
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and p[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = (30, 18, 12, 255)
    return o


rgba = np.dstack([np.asarray(im), (fgm * 255).astype(np.uint8)])
full = Image.fromarray(rgba.astype(np.uint8), 'RGBA')
preview = Image.new('RGBA', (6 * 202 + 10, 212), (40, 44, 52, 255))
for i, (k, (x0, y0, x1, y1)) in enumerate(zip(KEYS, boxes)):
    crop = full.crop((x0, y0, x1, y1))
    # premultiplied box downscale: transparent pixels do not bleed white into the edges
    arr = np.asarray(crop).astype(float)
    arr[..., :3] *= arr[..., 3:4] / 255
    w, h = max(1, round(crop.width * scale)), max(1, round(crop.height * scale))
    pm = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((w, h), Image.BOX)
    sm = np.asarray(pm).astype(float)
    al = sm[..., 3:4]
    rgb = np.where(al > 0, sm[..., :3] * 255 / np.maximum(al, 1), 0)
    keep = al[..., 0] >= 135
    res = np.dstack([np.clip(rgb, 0, 255), np.where(keep, 255, 0)]).astype(np.uint8)
    sprite = Image.fromarray(res, 'RGBA').copy()
    # drop stray glow specks (pixels with fewer than 2 solid neighbours), then a little more contrast/saturation
    sp = sprite.load()
    for _ in range(2):
        kill = [(x, y) for y in range(h) for x in range(w) if sp[x, y][3] and sum(
            1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < w and 0 <= y + dy < h and sp[x + dx, y + dy][3]) < 2]
        for x, y in kill:
            sp[x, y] = (0, 0, 0, 0)
    from PIL import ImageEnhance
    al_ = sprite.getchannel('A')
    rgb_ = ImageEnhance.Brightness(ImageEnhance.Color(ImageEnhance.Contrast(sprite.convert('RGB')).enhance(1.15)).enhance(1.15)).enhance(1.08)
    sprite = rgb_.convert('RGBA')
    sprite.putalpha(al_)
    canvas = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    canvas.paste(sprite, ((32 - w) // 2, 32 - h - 1), sprite)
    canvas = outline(canvas)
    canvas.save(os.path.join(out, f'loot_bag_{k}.png'))
    big = canvas.resize((192, 192), Image.NEAREST)
    preview.paste(big, (10 + i * 202, 10), big)
preview.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bag_preview.png'))
print('6 bags ->', out, 'scale', round(scale, 3), [(b[2] - b[0], b[3] - b[1]) for b in boxes])
