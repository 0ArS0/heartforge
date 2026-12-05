"""The Elf's cloak, from the Ascended stage (2) on: a real cape that moves, drawn by client.ElfCloakClient. This
script paints its textures, one per phase of the moon (the moon on the cloak follows the one in the sky, and goes dark
on the new moon, like the elf's night sight).

Each texture is 64x64: the outside of the cloak at (0,0) and its lining at (32,0), both 24x44 texels for a cloak of
12x22 pixels (two texels per pixel, so the leaves can be shaped). Outside the silhouette the texture is clear, so the
cloak is not a rectangle: narrow rounded shoulders opening out, a curved hem, five leaves hanging from it. The _glow
texture holds what shines (the lit moon, the stars, the veins of the hem leaves), drawn on top in the same place, only
at the height of the line (3).

usage: python elf_cloak.py <mod assets dir | -> [preview dir]"""
import math
import os
import sys

from PIL import Image

W, H = 24, 44                    # texels of one face
LINING_U = 32                    # where the lining starts in the texture
PHASES = 8                       # Minecraft's moon phases: 0 full, 1-3 waning, 4 new, 5-7 waxing


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def R(*cs):
    return [hx(c) for c in cs]


# same palettes as elf.py
CLOAK = R('#0b1524', '#101f36', '#162a48', '#1e375c', '#284672', '#345889', '#4570a4')
LEAF = R('#10301c', '#184428', '#215a34', '#2c7242', '#3b8b52', '#52a568', '#74bf86')
MOON = R('#2c4a6e', '#3f6a96', '#5a8cbc', '#7eaed8', '#a8cdec', '#cfe5f7', '#eef8ff')
SILVER = R('#3a4250', '#566070', '#768296', '#98a6ba', '#b9c6d8', '#d6e0ee', '#f0f5fc')
VEIN_GLOW = hx('#2fa84f')

# five leaves hang from the hem: anchor x, degrees from straight down (+ = towards +x), length, half width.
# Drawn last-to-first, so the middle one lies on top of its neighbours.
LEAVES = [(3.2, -16.0, 11.0, 2.5), (7.6, -7.0, 13.0, 2.6), (12.0, 0.0, 14.0, 2.8), (16.4, 7.0, 13.0, 2.6), (20.8, 16.0, 11.0, 2.5)]
MOON_C, MOON_R = (12.0, 13.0), 6.6
STARS = [(4, 6), (20, 5), (18, 23), (5, 21), (21, 14), (3, 14), (13, 24), (8, 25)]


def ramp(r, t):
    t = max(0.0, min(len(r) - 1.0, t))
    i = min(int(t), len(r) - 2)
    f = t - i
    return tuple(round(r[i][k] + (r[i + 1][k] - r[i][k]) * f) for k in range(3))


def noise(x, y, seed=0):
    n = math.sin(x * 12.9898 + y * 78.233 + seed * 37.719) * 43758.5453
    return n - math.floor(n)


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def hem(xc):
    """Where the cloth ends: a curve, longest in the middle."""
    d = (xc - W / 2) / (W / 2)
    return 27.0 + 2.5 * (1.0 - d * d)


def half_width(yc):
    """Half the cloak's width at a row: 8 px wide at the collar (the body's width), opening out to 12 at the hem."""
    h = 8.0 + 4.0 * smooth(0.0, 26.0, yc) ** 0.8
    if yc < 2.0:                                       # rounded shoulders
        h -= 1.6 * (1.0 - yc / 2.0) ** 2
    return h


def leaf_at(x, y):
    """(leaf index, t along it 0..1, signed distance across / its width at t) for the topmost leaf over texel (x, y)."""
    xc, yc = x + 0.5, y + 0.5
    for i in sorted(range(len(LEAVES)), key=lambda i: abs(LEAVES[i][0] - W / 2)):
        ax, deg, ln, hw = LEAVES[i]
        ay = hem(ax) - 1.5
        a = math.radians(deg)
        vx, vy = xc - ax, yc - ay
        along = vx * math.sin(a) + vy * math.cos(a)
        across = vx * math.cos(a) - vy * math.sin(a)
        t = along / ln
        if not 0.0 <= t <= 1.0:
            continue
        wd = hw * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7 if t < 0.87 else hw * 0.42 * (1.0 - t) / 0.13
        if abs(across) < wd:
            return i, t, across / max(wd, 1e-6)
    return None


def cloth(x, y):
    xc, yc = x + 0.5, y + 0.5
    return abs(xc - W / 2) <= half_width(yc) and yc < hem(xc)


def inside(x, y):
    """Is texel (x, y) part of the cloak? Narrow rounded shoulders, a curved hem, leaves hanging from it."""
    if not (0 <= x < W and 0 <= y < H):
        return False
    return cloth(x, y) or leaf_at(x, y) is not None


def near_edge(x, y, r):
    return any(not inside(x + dx, y + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if dx * dx + dy * dy <= r * r)


def lit(x, y, phase):
    """0 = outside the moon; 1 = the moon's dark part; 2 = the lit part; 3 = its rim."""
    dx, dy = (x + 0.5 - MOON_C[0]) / MOON_R, (y + 0.5 - MOON_C[1]) / MOON_R
    r = math.hypot(dx, dy)
    if r > 1.0 + 0.9 / MOON_R:
        return 0
    if r > 1.0:
        return 3
    w = math.sqrt(max(0.0, 1.0 - dy * dy))
    k = {0: -1.0, 1: -0.707, 2: 0.0, 3: 0.707, 4: 1.0, 5: 0.707, 6: 0.0, 7: -0.707}[phase]
    side = dx if phase >= 5 or phase == 0 else -dx                    # waxing lit on one side, waning on the other
    return 2 if side > k * w + 1e-6 else 1


def paint(phase):
    tex = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    glow = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if not inside(x, y):
                continue
            xc = x + 0.5
            # outside: night blue, lighter towards the hem, with soft folds and a darker edge
            fold = 0.45 * math.sin((xc - W / 2) * 0.85 + 0.7 * math.sin(y * 0.17))
            t = 1.3 + 1.9 * (y / H) + fold + (noise(x, y, phase * 0 + 1) - 0.5) * 0.35
            if near_edge(x, y, 1):
                t -= 0.8
            c = ramp(CLOAK, t)
            g = None
            lf = None if cloth(x, y) else leaf_at(x, y)
            if lf is not None:                                         # a leaf: light on one half, dark rim, a vein
                _, lt_, ac = lf
                c = ramp(LEAF, 3.3 + (0.7 if ac > 0 else 0.0) - 0.6 * lt_)
                if abs(ac) > 0.74 or lt_ > 0.9:
                    c = ramp(LEAF, 1.4)
                elif abs(ac) < 0.22 and 0.08 < lt_ < 0.85:
                    c = ramp(LEAF, 5.4)
                    g = VEIN_GLOW + (120,)
            elif y + 0.5 > hem(x + 0.5) - 1.0 and not cloth(x, y + 1):  # a moon-silver thread along the hem
                c = ramp(MOON, 2.2)
            if y <= 1:                                                 # the silver collar, with two moonstone clasps
                c = ramp(SILVER, 3.5 if y == 0 else 2.5)
            if 1 <= y <= 2 and (6 <= x <= 7 or 16 <= x <= 17):
                c = ramp(MOON, 5.0)
            if (x, y) in STARS:
                c = ramp(MOON, 5.5)
                g = MOON[5] + (170,)
            m = lit(x, y, phase)
            if m == 3:
                c = ramp(MOON, 1.0)
            elif m == 1:
                c = ramp(CLOAK, 3.6)
            elif m == 2:
                dx = (xc - MOON_C[0]) / MOON_R
                shade = 5.6 - 0.8 * abs(dx) + (-0.9 if noise(x, y, 7) > 0.86 else 0.0)  # a few craters
                c = ramp(MOON, shade)
                g = c + (225,)
            tex.putpixel((x, y), c + (255,))
            if g is not None:
                glow.putpixel((x, y), g)
            # lining: deep forest green, faint leaf pattern, same silhouette (the client maps it to the same place)
            lt = 0.7 + 0.5 * (noise(x // 2, y // 2, 3)) + (0.6 if (x + y) % 7 == 0 and y > 2 else 0.0)
            lc = ramp(SILVER, 2.0) if y <= 1 else ramp(LEAF, lt)
            if lf is not None:
                lc = ramp(LEAF, 1.2 if abs(lf[2]) > 0.74 or lf[1] > 0.9 else 2.6 - 0.5 * lf[1])
            tex.putpixel((LINING_U + x, y), lc + (255,))
    return tex, glow


def main():
    out = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None
    prev = sys.argv[2] if len(sys.argv) > 2 else None
    sheet = Image.new('RGBA', (PHASES * 3 * (W + 2) * 8, H * 8 + 16), (24, 26, 32, 255)) if prev else None
    for p in range(PHASES):
        tex, glow = paint(p)
        if out:
            d = os.path.join(out, 'textures', 'entity')
            os.makedirs(d, exist_ok=True)
            tex.save(os.path.join(d, f'elf_cloak_{p}.png'))
            glow.save(os.path.join(d, f'elf_cloak_glow_{p}.png'))
        if sheet:
            x0 = p * 3 * (W + 2) * 8
            face = tex.crop((0, 0, W, H)).resize((W * 8, H * 8), Image.NEAREST)
            lining = tex.crop((LINING_U, 0, LINING_U + W, H)).resize((W * 8, H * 8), Image.NEAREST)
            gl = glow.crop((0, 0, W, H)).resize((W * 8, H * 8), Image.NEAREST)
            lit_face = Image.alpha_composite(face, Image.merge('RGBA', (*gl.split()[:3], gl.split()[3])))
            sheet.alpha_composite(face, (x0, 8))
            sheet.alpha_composite(lit_face, (x0 + (W + 2) * 8, 8))
            sheet.alpha_composite(lining, (x0 + 2 * (W + 2) * 8, 8))
    if sheet:
        os.makedirs(prev, exist_ok=True)
        sheet.save(os.path.join(prev, 'elf_cloak_fases.png'))
    print('cloak textures:', PHASES, 'phases' + (' written' if out else ''))


if __name__ == '__main__':
    main()
