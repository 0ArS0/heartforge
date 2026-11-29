"""Tomo do Esquecimento texture (32x32) from the user's AI art (book on a dark grid with a purple glow).
The book has a near-black outline: everything outside it (grid, glow, sparks) is removed by a flood fill from the
crop border that cannot cross the outline. usage: python make_tome.py <art.png> <out.png> <preview.png>"""
import sys
from collections import deque
import numpy as np
from PIL import Image, ImageEnhance

src, out, prev = sys.argv[1:4]
im = Image.open(src).convert('RGB')
X0, Y0, X1, Y1 = 146, 120, 531, 578          # book bbox (outline at x 151..525, y 125..572) + margin
crop = np.asarray(im.crop((X0, Y0, X1, Y1))).astype(int)
H, W = crop.shape[:2]
wall = crop.sum(axis=2) < 75                  # the outline
# the book = what lies between the first and the last outline pixel of its row AND of its column (the outline has
# gaps, so a flood fill leaks; the glow and grid outside never sit between two outline pixels of both axes)
rows = np.zeros((H, W), bool)
cols = np.zeros((H, W), bool)
for y in range(H):
    xs = np.where(wall[y])[0]
    if len(xs) >= 2:
        rows[y, xs[0]:xs[-1] + 1] = True
for x in range(W):
    ys = np.where(wall[:, x])[0]
    if len(ys) >= 2:
        cols[ys[0]:ys[-1] + 1, x] = True
outside = ~(rows & cols)
alpha = np.where(outside, 0, 255).astype(np.uint8)
rgba = Image.fromarray(np.dstack([crop.astype(np.uint8), alpha]), 'RGBA')
bbox = rgba.getbbox()
rgba = rgba.crop(bbox)

# premultiplied box downscale to fit 30px tall, crisp alpha
s = 30 / max(rgba.size)
w, h = max(1, round(rgba.width * s)), max(1, round(rgba.height * s))
arr = np.asarray(rgba).astype(float)
arr[..., :3] *= arr[..., 3:4] / 255
sm = np.asarray(Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((w, h), Image.BOX)).astype(float)
al = sm[..., 3:4]
rgb = np.where(al > 0, sm[..., :3] * 255 / np.maximum(al, 1), 0)
res = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.where(al[..., 0] >= 120, 255, 0)]).astype(np.uint8), 'RGBA')
a_ = res.getchannel('A')
res = ImageEnhance.Brightness(ImageEnhance.Contrast(res.convert('RGB')).enhance(1.12)).enhance(1.12).convert('RGBA')
res.putalpha(a_)
canvas = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
canvas.paste(res, ((32 - w) // 2, (32 - h) // 2), res)
# 1px dark outline where the edge got lost
p = canvas.load()
o = canvas.copy()
op = o.load()
for y in range(32):
    for x in range(32):
        if not p[x, y][3] and any(0 <= x + dx < 32 and 0 <= y + dy < 32 and p[x + dx, y + dy][3]
                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            op[x, y] = (20, 10, 30, 255)
o.save(out)
pv = Image.new('RGBA', (32 * 8 * 2 + 30, 32 * 8 + 20), (40, 44, 52, 255))
big = o.resize((256, 256), Image.NEAREST)
pv.paste(big, (10, 10), big)
pv.paste(rgba.resize((round(rgba.width * 256 / rgba.height), 256)), (276, 10), rgba.resize((round(rgba.width * 256 / rgba.height), 256)))
pv.save(prev)
print('tome', (w, h), 'bbox', bbox)
