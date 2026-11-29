"""Bússola da Forja: 16x16 body (from the user's AI art: brass diamond frame, gem points, cream face, 4 ticks, heart)
+ 32 needle frames following the vanilla convention (frame 16 = up, increasing clockwise). Writes boss_compass_00..31.png
and a preview sheet."""
import math, os, sys
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
HERE = os.path.dirname(os.path.abspath(__file__))

# palette sampled from the user's art
O = (58, 22, 8, 255)        # outline
B0 = (150, 82, 20, 255)     # brass shadow
B1 = (205, 128, 30, 255)    # brass
B2 = (236, 168, 44, 255)    # brass light
B3 = (255, 214, 92, 255)    # brass highlight
B4 = (255, 240, 170, 255)   # shine
F0 = (226, 196, 150, 255)   # face shade
F1 = (243, 222, 184, 255)   # face
F2 = (252, 238, 210, 255)   # face light
TK = (170, 132, 88, 255)    # tick marks
H0 = (110, 12, 16, 255)     # heart dark
H1 = (196, 30, 36, 255)     # heart
H2 = (240, 90, 90, 255)     # heart light
N1 = (232, 32, 32, 255)     # needle tip
N0 = (150, 20, 20, 255)     # needle tip, near the pivot
NT = (84, 84, 96, 255)      # needle tail (steel)

C = 8.0  # centre between pixels 7 and 8


def body():
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()

    def inside(x, y):
        dx, dy = x + 0.5 - C, y + 0.5 - C
        return math.hypot(dx, dy) <= 6.6 or abs(dx) + abs(dy) <= 8.0
    for y in range(16):
        for x in range(16):
            if not inside(x, y):
                continue
            dx, dy = x + 0.5 - C, y + 0.5 - C
            d = math.hypot(dx, dy)
            light = -(dx + dy) / max(d, 0.01)   # +1 top-left .. -1 bottom-right
            edge = any(not (0 <= x + ox < 16 and 0 <= y + oy < 16) or not inside(x + ox, y + oy)
                       for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                px[x, y] = O
            elif d <= 4.3:
                px[x, y] = F2 if light > 0.55 and d > 2.2 else (F0 if light < -0.55 and d > 2.6 else F1)
            elif d <= 5.1:
                px[x, y] = O
            else:
                px[x, y] = B3 if light > 0.6 else B2 if light > 0.1 else B1 if light > -0.6 else B0
    # gems at the four points: a bright stone with a dark slit, like the original art
    for (x, y) in [(7, 1), (8, 1), (1, 7), (1, 8), (14, 7), (14, 8), (7, 14), (8, 14)]:
        if px[x, y][3] and px[x, y] != O:
            px[x, y] = B4 if (x + y) % 2 == 0 else B3
    for (x, y) in [(7, 2), (2, 7), (13, 8), (8, 13)]:
        if px[x, y][3] and px[x, y] != O:
            px[x, y] = O
    # 4 tick marks on the face
    for (x, y) in [(7, 4), (8, 4), (7, 11), (8, 11), (4, 7), (4, 8), (11, 7), (11, 8)]:
        px[x, y] = TK
    return im


def heart(px):
    # tiny heart pivot over the needle's centre (2x2 + highlight)
    px[7, 7] = H2
    px[8, 7] = H1
    px[7, 8] = H1
    px[8, 8] = H0


def line(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def frame(k):
    im = body()
    px = im.load()
    ang = math.radians((k - 16) * 11.25)          # 0 = up, clockwise (vanilla: frame 16 points up)
    ux, uy = math.sin(ang), -math.cos(ang)
    # one straight 1-px line from the tail end to the tip end, coloured by which side of the pivot each pixel is on
    tx, ty = int(math.floor(C + ux * 4.0)), int(math.floor(C + uy * 4.0))
    bx, by = int(math.floor(C - ux * 3.0)), int(math.floor(C - uy * 3.0))
    for (x, y) in line(bx, by, tx, ty):
        if math.hypot(x + 0.5 - C, y + 0.5 - C) > 4.3:
            continue
        t = (x + 0.5 - C) * ux + (y + 0.5 - C) * uy     # position along the needle
        px[x, y] = N1 if t > 1.2 else N0 if t > 0 else NT
    heart(px)
    return im


os.makedirs(OUT, exist_ok=True)
frames = [frame(k) for k in range(32)]
for k, f in enumerate(frames):
    f.save(os.path.join(OUT, f'boss_compass_{k:02d}.png'))
sheet = Image.new('RGBA', (8 * 16 * 8 + 70, 4 * 16 * 8 + 30), (55, 60, 70, 255))
for k, f in enumerate(frames):
    sheet.paste(f.resize((128, 128), Image.NEAREST), (10 + (k % 8) * 136, 10 + (k // 8) * 136))
sheet.save(os.path.join(HERE, 'preview_sheet.png'))
print('32 frames ->', OUT)
