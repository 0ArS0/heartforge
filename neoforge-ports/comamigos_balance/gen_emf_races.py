"""Builds the resource pack "Heartforge Racas.zip": race features (horns, tails...) inside the Fresh Animations player
model (EMF), so they follow every FA+Player animation. For each race with parts, a model variant player<N>.jem /
player_slim<N>.jem = the FA+Player Expressions model + one attached part per body bone carrying our own texture,
chosen by the player's scoreboard team hf_<race> (RaceTeams.java) through player.properties.
The pack must sit ABOVE FA+Player / FA+Player Expressions.
usage: python gen_emf_races.py <instance_dir>
"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import io, json, os, sys, zipfile
from PIL import Image

INST = sys.argv[1] if len(sys.argv) > 1 else HF_INSTANCE.rstrip('/')
RP = os.path.join(INST, 'resourcepacks')
EXPR = os.path.join(RP, 'FA+Player_Expressions-v1.2.zip')
PLR = os.path.join(RP, 'FA+Player-v1.1.zip')
OUT = os.environ.get('HF_OUT') or os.path.join(RP, 'Heartforge Racas.zip')
CEM = 'assets/minecraft/emf/cem/'
TEX = 'textures/entity/heartforge/races.png'

# ------------------------------------------------------------------ palette texture: 4x4 cells, 3 shades each
COLORS = {
    'scale': (138, 28, 24), 'scale_dark': (92, 16, 16), 'belly': (214, 172, 104), 'spike': (60, 22, 18),
    'horn': (214, 200, 168), 'horn_mid': (176, 160, 128), 'horn_tip': (110, 94, 72), 'horn_ring': (150, 134, 104), 'membrane': (170, 46, 36),
    'hell': (150, 24, 24), 'hell_horn': (48, 18, 18), 'hell_tip': (20, 8, 8),
    'feather': (236, 232, 224), 'feather_tip': (120, 90, 60),
    'gill': (210, 120, 130), 'fin': (90, 150, 190),
    'bee': (236, 182, 36), 'bee_black': (34, 26, 18), 'stinger': (60, 50, 40),
    'spider': (44, 36, 34), 'spider_red': (170, 24, 24),
    'snake': (80, 120, 56), 'snake_light': (160, 170, 80),
    'leaf_light': (110, 176, 70), 'bark': (104, 78, 50), 'bark_light': (132, 102, 66), 'bark_dark': (70, 52, 34),
    'leaf': (70, 140, 50), 'leaf_dark': (45, 100, 35), 'flower': (236, 214, 84), 'petal': (220, 120, 170),
    'shroom': (186, 40, 36), 'spot': (240, 236, 226), 'gills_shroom': (220, 200, 170),
    'brass': (190, 146, 62), 'copper': (186, 100, 54), 'steel': (150, 152, 160), 'dark_steel': (62, 62, 70), 'core_glow': (255, 176, 64),
    'sculk': (14, 40, 52), 'sculk_glow': (48, 220, 220), 'bone': (214, 210, 190),
    # Ent: leaves by hydration (green, olive, autumn, dry) + glowing eyes of the mask
    'olive': (122, 132, 52), 'olive_l': (150, 158, 70), 'olive_d': (88, 96, 36),
    'autumn': (206, 140, 44), 'autumn_l': (226, 176, 64), 'autumn_d': (160, 92, 30),
    'dry': (112, 80, 46), 'dry_l': (138, 104, 62), 'dry_d': (78, 54, 30),
    'eye_glow': (140, 240, 70), 'hollow': (30, 22, 14),
}
CELL, W = 4, 64
cells, img = {}, Image.new('RGBA', (128, 128), (0, 0, 0, 0))   # flat palette top-left, painted tiles below
i = 0
for n, (r, g, b) in COLORS.items():
    for s, f in enumerate((1.0, 1.15, 0.75)):
        x, y = (i * CELL) % W, (i * CELL) // W * CELL
        c = tuple(max(0, min(255, int(v * f))) for v in (r, g, b)) + (255,)
        for dx in range(CELL):
            for dy in range(CELL):
                img.putpixel((x + dx, y + dy), c)
        cells[(n, s)] = (x + 1, y + 1, x + CELL - 1, y + CELL - 1)
        i += 1


# ---- painted 16x16 tiles (wood grain, mottled leaves): a box face samples a window of its own size (1 unit = 1 px)
import random as _random
_R = _random.Random(1121)
PAT, TILE = {}, 16
_SLOTS = [(x, y) for y in (0, 16, 32) for x in range(64, 128, 16)] + [(x, y) for y in range(48, 128, 16) for x in range(0, 128, 16)]


def _px(x, y, rgb, f=1.0):
    img.putpixel((x, y), tuple(max(0, min(255, int(v * f))) for v in rgb) + (255,))


def _wood(name, base):
    tx, ty = _SLOTS[len(PAT)]
    PAT[name] = (tx, ty)
    col = [1 + _R.uniform(-0.08, 0.08) for _ in range(TILE)]
    for x in range(TILE):                                              # grooves between grain strands
        if _R.random() < 0.2:
            col[x] = 0.62
    for x in range(TILE):
        for y in range(TILE):
            f = col[x] * (1 + _R.uniform(-0.05, 0.05))
            if col[x] > 0.7 and _R.random() < 0.06:
                f *= 1.2                                               # light fleck
            if col[x] > 0.7 and _R.random() < 0.04:
                f *= 0.8
            _px(tx + x, ty + y, base, f)
    kx, ky = _R.randrange(3, 12), _R.randrange(3, 12)                  # a knot
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        _px(tx + kx + dx, ty + ky + dy, base, 0.55)
    for dx, dy in ((-1, 0), (2, 0), (0, -1), (1, -1), (0, 2), (1, 2)):
        _px(tx + kx + dx, ty + ky + dy, base, 0.78)


def _leaves(name, a, b, c, bias=0):
    tx, ty = _SLOTS[len(PAT)]
    PAT[name] = (tx, ty)
    A, B, C = COLORS[a], COLORS[b], COLORS[c]
    for x in range(0, TILE, 2):                                       # 2x2 leaf clusters, single-pixel highlights
        for y in range(0, TILE, 2):
            r = _R.random() + bias * 0.25
            base = C if r < 0.3 else A if r < 0.78 else B
            for dx in range(2):
                for dy in range(2):
                    q = _R.random()
                    _px(tx + x + dx, ty + y + dy, base, 0.6 if q < 0.06 else 1.15 if q > 0.93 else 1.0)


_wood('wood', COLORS['bark']); _wood('wood_l', COLORS['bark_light']); _wood('wood_d', COLORS['bark_dark'])
for _k, (_a, _b, _c) in {3: ('leaf', 'leaf_light', 'leaf_dark'), 2: ('olive', 'olive_l', 'olive_d'),
                         1: ('autumn', 'autumn_l', 'autumn_d'), 0: ('dry', 'dry_l', 'dry_d')}.items():
    _leaves(f'lf{_k}', _a, _b, _c); _leaves(f'lf{_k}l', _a, _b, _c, 1); _leaves(f'lf{_k}d', _a, _b, _c, -1)


def _uv(name, fw, fh, shade):
    if name not in PAT:
        return list(cells[(name, shade)])
    tx, ty = PAT[name]
    fw, fh = min(max(fw, 0.5), TILE), min(max(fh, 0.5), TILE)
    ox, oy = round(_R.uniform(0, TILE - fw), 2), round(_R.uniform(0, TILE - fh), 2)
    return [tx + ox, ty + oy, tx + ox + fw, ty + oy + fh]


def box(x, y, z, w, h, d, side, top=None, bottom=None):
    """A CEM box (coordinates relative to the submodel pivot): flat-colour faces, or painted when given a tile name."""
    top, bottom = top or side, bottom or side
    return {'coordinates': [x, y, z, w, h, d],
            'uvNorth': _uv(side, w, h, 0), 'uvSouth': _uv(side, w, h, 0), 'uvEast': _uv(side, d, h, 0),
            'uvWest': _uv(side, d, h, 0), 'uvUp': _uv(top, w, d, 1), 'uvDown': _uv(bottom, w, d, 2)}


# Skin regions (64x64 player skin): body back (32,20)-(40,32), body front (20,20)-(28,32)
SKIN = {'body': ((33, 21), (21, 21)), 'head': ((1, 9), (9, 1))}   # (main patch, secondary patch) origins


def skin_box(x, y, z, w, h, d, k, region='body'):
    """A box textured from the wearer's own skin (body: back of the torso + belly from the front; head: side of the
    head + top). k shifts the sampled patch so segments don't look identical."""
    (mx, my), (sx, sy) = SKIN[region]
    bx, by = mx + (k % 3), my + (k * 3) % 5
    fx, fy = sx + (k % 3), sy + (k * 3) % 5
    back = [bx, by, bx + 3, by + 3]
    front = [fx, fy, fx + 3, fy + 3]
    return {'coordinates': [x, y, z, w, h, d], 'uvNorth': back, 'uvSouth': back, 'uvEast': back, 'uvWest': back,
            'uvUp': back, 'uvDown': front}


def sub(id_, translate, boxes=(), subs=(), rotate=None):
    m = {'id': id_, 'translate': list(translate), 'boxes': list(boxes), 'submodels': list(subs)}
    if rotate:
        m['rotate'] = list(rotate)
    return m


# ------------------------------------------------------------------ Dracônico
def dragon_tail():
    """8 nested segments hanging from the lower back (+z is behind the player), thick at the base, tapering to a
    blade. Each segment: scaled top, pale belly, a dorsal spike. Joint names hf_t0..hf_t7 (animated)."""
    n = 10
    widths = [5.2, 4.8, 4.4, 4.0, 3.6, 3.1, 2.7, 2.2, 1.8, 1.3]
    length = [4.2, 4.2, 4.0, 4.0, 3.8, 3.8, 3.6, 3.4, 3.2, 3.0]
    inner = None
    for k in reversed(range(n)):
        w, L = widths[k], length[k]
        b = [skin_box(-w / 2, -w / 2, 0, w, w, L + 0.3, k)]
        if k < n - 1:                                              # dorsal spike
            sw = max(0.4, w / 4)
            b.append(skin_box(-sw / 2, w / 2, L * 0.3, sw, max(0.8, w / 2.6), L * 0.45, k + 5))
        else:                                                      # blade at the tip
            b.append(skin_box(-0.3, -2.4, L - 0.2, 0.6, 5.0, 4.2, k + 2))
            b.append(skin_box(-2.4, -0.3, L - 0.2, 4.8, 0.6, 3.0, k + 4))
        kids = [inner] if inner else []
        # first joint sits on the body; the others at the end of the previous segment
        inner = sub(f'hf_t{k}', (0, 0, length[k - 1] - 0.4) if k else (0, 15.0, 0.4), b, kids)   # base sunk into the back
    return inner


def dragon_horn(side):
    """Swept dragon horns: a thick base on the temple, sweeping back along the skull, then curling slightly up at the
    tip. 7 tapering joints, ivory fading to a dark tip, with growth rings at every other joint, plus a small spur."""
    m = 1 if side == 'r' else -1
    #        width, length, pitch (back), yaw-out, colour
    segs = [(2.6, 1.6, -38, 14, 'horn'), (2.3, 1.6, -22, 4, 'horn'), (2.0, 1.6, -16, 2, 'horn_mid'),
            (1.7, 1.5, -10, 0, 'horn_mid'), (1.4, 1.4, 6, -2, 'horn_mid'), (1.1, 1.3, 14, -2, 'horn_tip'),
            (0.7, 1.2, 18, 0, 'horn_tip')]
    inner = None
    for k in reversed(range(len(segs))):
        w, L, pitch, yaw, col = segs[k]
        boxes = [box(-w / 2, 0, -w / 2, w, L + 0.25, w, col, col, col)]
        if k in (1, 3):                                            # growth ring
            boxes.append(box(-w / 2 - 0.15, 0.2, -w / 2 - 0.15, w + 0.3, 0.4, w + 0.3, 'horn_ring', 'horn_ring', 'horn_ring'))
        if k == 1:                                                 # small spur pointing back
            boxes.append(box(-0.35, 0.3, w / 2 - 0.1, 0.7, 0.7, 1.4, 'horn_mid', 'horn_mid', 'horn_mid'))
        kids = [inner] if inner else []
        inner = sub(f'hf_horn_{side}{k}', (2.9 * m, 31.0, -0.6) if k == 0 else (0, segs[k - 1][1], 0), boxes, kids,
                    rotate=[pitch, 0, -yaw * m])
    return inner


# Animation (EMF expressions, radians). Tails hang relaxed: the first joint points down-back, the rest follow a
# per-joint curl; they sway side to side with a lag along the tail, lift and swing with the stride when walking, and
# settle slowly when standing (limb_speed is smoothed by Minecraft). Inside the flipped frame pitch is negated.
def tail_anims(n, base=-1.0, curl=None, lift=0.55, sway=1.0, prefix='hf_t'):
    curl = curl or (lambda k: 0.10 + 0.012 * k)
    a = {'var.hf_sp': 'clamp(limb_speed * 1.4, 0, 1)', 'var.hf_t': 'age / 20'}
    for k in range(n):
        b0 = base if k == 0 else curl(k)
        l0 = lift if k == 0 else -0.04
        a[f'{prefix}{k}.rx'] = (f'-({b0} + var.hf_sp * {l0} + sin(var.hf_t * 2.1 - {k * 0.5}) * 0.03 * (1 - var.hf_sp)'
                                f' + sin(limb_swing * 0.6662 - {k * 0.4}) * 0.05 * var.hf_sp)')
        a[f'{prefix}{k}.ry'] = (f'(sin(var.hf_t * 1.3 - {k * 0.55}) * {0.04 + 0.012 * k} * (1 - var.hf_sp * 0.5)'
                                f' + sin(limb_swing * 0.6662 - {k * 0.6}) * {0.06 + 0.02 * k} * var.hf_sp) * {sway}')
        a[f'{prefix}{k}.rz'] = f'sin(var.hf_t * 1.3 - {k * 0.55}) * {0.02 * k / n}'
    return a


def tail(widths, lengths, start=(0, 15.0, 0.4), spikes=False, tip=None, prefix='hf_t', color=None):
    """Generic skin-coloured tail: nested tapering segments; optional dorsal spikes and a tip (list of boxes)."""
    n, inner = len(widths), None
    for k in reversed(range(n)):
        w, L = widths[k], lengths[k]
        b = [box(-w / 2, -w / 2, 0, w, w, L + 0.3, color, color, color) if color else skin_box(-w / 2, -w / 2, 0, w, w, L + 0.3, k)]
        if spikes and k < n - 1:
            sw = max(0.4, w / 4)
            b.append(skin_box(-sw / 2, w / 2, L * 0.3, sw, max(0.8, w / 2.6), L * 0.45, k + 5))
        if k == n - 1 and tip:
            b += tip(L, k)
        kids = [inner] if inner else []
        inner = sub(f'{prefix}{k}', (0, 0, lengths[k - 1] - 0.4) if k else start, b, kids)
    return inner


def taper(a, b, n):
    return [round(a + (b - a) * k / (n - 1), 2) for k in range(n)]


def pair(fn):
    return [fn('r', 1), fn('l', -1)]


def horn(side, m, base, segs, rings=(), spur=False, prefix='hf_horn'):
    """Nested horn: segs = [(width, length, pitch, yaw_out, colour)]; base = pivot on the head."""
    inner = None
    for k in reversed(range(len(segs))):
        w, L, pitch, yaw, col = segs[k]
        boxes = [box(-w / 2, 0, -w / 2, w, L + 0.25, w, col, col, col)]
        if k in rings:
            boxes.append(box(-w / 2 - 0.15, 0.2, -w / 2 - 0.15, w + 0.3, 0.4, w + 0.3, 'horn_ring', 'horn_ring', 'horn_ring'))
        if spur and k == 1:
            boxes.append(box(-0.35, 0.3, w / 2 - 0.1, 0.7, 0.7, 1.4, 'horn_mid', 'horn_mid', 'horn_mid'))
        kids = [inner] if inner else []
        inner = sub(f'{prefix}_{side}{k}', base if k == 0 else (0, segs[k - 1][1], 0), boxes, kids, rotate=[pitch, 0, -yaw * m])
    return inner


# ---- Dracônico (approved look)
def dragon_tail2():
    return tail([4.6, 4.2, 3.9, 3.5, 3.1, 2.7, 2.3, 1.9, 1.5, 1.1], [3.6, 3.6, 3.4, 3.4, 3.2, 3.2, 3.0, 2.9, 2.7, 2.6],
                start=(0, 15.0, 0.4), spikes=True,
                tip=lambda L, k: [skin_box(-0.3, -2.0, L - 0.2, 0.6, 4.2, 3.6, k + 2),
                                  skin_box(-2.0, -0.3, L - 0.2, 4.0, 0.6, 2.6, k + 4)])


def dragon_horn2(s, m):
    return horn(s, m, (2.9 * m, 31.0, -0.6),
                [(2.6, 1.6, -38, 14, 'horn'), (2.3, 1.6, -22, 4, 'horn'), (2.0, 1.6, -16, 2, 'horn_mid'),
                 (1.7, 1.5, -10, 0, 'horn_mid'), (1.4, 1.4, 6, -2, 'horn_mid'), (1.1, 1.3, 14, -2, 'horn_tip'),
                 (0.7, 1.2, 18, 0, 'horn_tip')], rings=(1, 3), spur=True)


# ---- Dracônico by evolution stage (volcanic lineage; scales/plates/glow are OBJ models drawn by client.DraconicClient)
DRAC_HORN = [(2.6, 1.6, -38, 14, 'horn'), (2.3, 1.6, -22, 4, 'horn'), (2.0, 1.6, -16, 2, 'horn_mid'),
             (1.7, 1.5, -10, 0, 'horn_mid'), (1.4, 1.4, 6, -2, 'horn_mid'), (1.1, 1.3, 14, -2, 'horn_tip'),
             (0.7, 1.2, 18, 0, 'horn_tip')]


def drac_horns(tier):
    if tier == 0:                                                   # Escamado: small buds on the forehead
        segs = [(2.2, 1.2, -20, 10, 'horn'), (1.5, 1.0, -10, 4, 'horn_tip')]
    elif tier == 1:                                                 # Despertar: growing, curving back
        segs = DRAC_HORN[:2] + [(1.6, 1.4, -18, 2, 'horn_mid'), (1.0, 1.2, -8, 0, 'horn_tip')]
    elif tier == 2:                                                 # Ascendente: robust
        segs = [(w * 1.12, L, p, y, c) for w, L, p, y, c in DRAC_HORN]
    else:                                                           # Ancestral: full size
        segs = [(w * 1.18, L * 1.08, p, y, c) for w, L, p, y, c in DRAC_HORN]
    hs = [horn(s, m, (2.9 * m, 31.0, -0.6), segs, rings=(1, 3) if tier >= 2 else (), spur=tier >= 2) for s, m in (('r', 1), ('l', -1))]
    if tier == 3:                                                   # an asymmetric crown swept back: two lesser horns, one side
        hs.append(horn('r', 1, (1.6, 31.6, 1.6), [(1.2, 1.2, -50, 8, 'horn'), (0.9, 1.1, -30, 2, 'horn_mid'),
                                                   (0.6, 1.0, -16, 0, 'horn_tip')], prefix='hf_crown_a'))
        hs.append(horn('r', 1, (3.4, 30.4, 2.2), [(1.0, 1.0, -60, 18, 'horn'), (0.6, 0.9, -34, 4, 'horn_tip')],
                       prefix='hf_crown_b'))
    return hs


def drac_tail(tier):
    if tier == 0:                                                   # short, undeveloped
        return tail([4.2, 3.6, 2.9, 2.1], [3.2, 3.0, 2.8, 2.4], start=(0, 15.0, 0.4))
    if tier == 1:                                                   # longer, with a rigid point
        return tail([4.4, 4.0, 3.6, 3.1, 2.6, 2.1, 1.6], [3.4, 3.4, 3.2, 3.0, 2.9, 2.7, 2.5], start=(0, 15.0, 0.4),
                    tip=lambda L, k: [skin_box(-0.4, -0.4, L - 0.2, 0.8, 0.8, 2.0, k + 2)])
    if tier == 2:                                                   # long, plated along the top
        return tail([4.6, 4.2, 3.9, 3.5, 3.1, 2.7, 2.3, 1.9, 1.5, 1.1], [3.6, 3.6, 3.4, 3.4, 3.2, 3.2, 3.0, 2.9, 2.7, 2.6],
                    start=(0, 15.0, 0.4), spikes=True, tip=lambda L, k: [skin_box(-0.4, -0.4, L - 0.2, 0.8, 0.8, 2.2, k + 2)])
    return dragon_tail2()                                           # Ancestral: bony blade at the tip


def fiend_horns(tier):
    """Abyss horns: out from the temples, sweeping up and curling inwards; they grow with the bloodline."""
    k = (0.55, 0.8, 1.0, 1.25)[tier]
    segs = [(1.9, 1.4, -8, 30, 'hell_horn'), (1.7, 1.4, -4, 10, 'hell_horn'), (1.5, 1.4, 0, -14, 'hell_horn'),
            (1.3, 1.3, 6, -24, 'hell_horn'), (1.0, 1.2, 10, -26, 'hell_tip'), (0.7, 1.1, 14, -22, 'hell_tip')]
    n = (3, 4, 6, 6)[tier]
    segs = [(w * (0.8 + 0.2 * k), L * k, p, y, c) for w, L, p, y, c in segs[:n]]
    if tier == 3:
        segs[-2:] = [(w, L, p, y, 'hell') for w, L, p, y, c in segs[-2:]]   # tips glowing red-hot
    return [horn(s, m, (3.0 * m, 31.0, -1.0), segs, rings=(1, 3) if tier >= 2 else (), spur=tier >= 3, prefix='hf_fhorn')
            for s, m in (('r', 1), ('l', -1))]


def fiend_spec(tier):
    return {'drawn_by_mod': True}      # voxel sculpture: client.RaceLookClient (looks3d/fiend.py)


def drac_spec(tier):
    # horns, tail, scales: all voxel sculpture drawn by client.DraconicClient (drac3d/drac_vox.py); nothing from EMF
    return {'drawn_by_mod': True}


# ---- Demônio: short dark horns rising up and out; long thin whip tail ending in a spade
def fiend_horn(s, m):
    return horn(s, m, (2.6 * m, 31.2, -1.6),
                [(1.8, 1.3, -8, 18, 'hell_horn'), (1.5, 1.3, -6, -6, 'hell_horn'), (1.2, 1.2, 4, -10, 'hell_horn'),
                 (0.9, 1.1, 12, -12, 'hell_tip'), (0.6, 1.0, 16, -10, 'hell_tip')], prefix='hf_fhorn')


def fiend_tail():
    """Infernal red whip tail (own colour, so it never vanishes against dark clothes), thicker at the base, with a
    broad spade at the tip."""
    return tail(taper(2.3, 1.0, 10), [3.0] * 10, start=(0, 14.5, 0.5), color='hell',
                tip=lambda L, k: [box(-2.2, -0.4, L, 4.4, 0.8, 1.8, 'hell', 'hell', 'hell_horn'),
                                  box(-1.5, -0.4, L + 1.7, 3.0, 0.8, 1.3, 'hell', 'hell', 'hell_horn'),
                                  box(-0.7, -0.4, L + 2.9, 1.4, 0.8, 1.0, 'hell_horn', 'hell_horn', 'hell_horn')])


# ---- Felino: ears from the head skin; long thin tail, hanging then curling up at the end
def cat_ear(s, m):
    return sub(f'hf_ear_{s}', (2.6 * m, 32.0, -0.4), [
        skin_box(-1.6, 0, -0.5, 3.2, 1.4, 1.0, 1, 'head'), skin_box(-1.1, 1.3, -0.45, 2.2, 1.2, 0.9, 2, 'head'),
        skin_box(-0.6, 2.4, -0.4, 1.2, 1.0, 0.8, 3, 'head')], rotate=[-6, 0, -8 * m])


def cat_tail():
    return tail(taper(1.8, 1.3, 10), [2.6] * 10, start=(0, 14.0, 0.6),
                tip=lambda L, k: [skin_box(-0.8, -0.8, L, 1.6, 1.6, 1.2, k + 1)])


# ---- Elfo: long pointed ears sweeping back and up
def elf_ear(s, m):
    return sub(f'hf_ear_{s}', (4.0 * m, 28.3, 0.4), [
        skin_box(-0.4 if m > 0 else -1.6, -1.2, -0.4, 2.0, 2.4, 1.0, 1, 'head'),
        skin_box(1.4 if m > 0 else -2.8, -0.6, 0.0, 1.4, 1.4, 0.8, 2, 'head'),
        skin_box(2.6 if m > 0 else -3.6, -0.2, 0.3, 1.0, 0.8, 0.6, 3, 'head')], rotate=[0, 30 * m, -25 * m])


# ---- Aviano: fan of tail feathers
def feather_fan():
    kids = []
    for k in range(5):
        col = 'feather' if k % 2 == 0 else 'feather_tip'
        kids.append(sub(f'hf_fe{k}', (0, 0, 0), [box(-0.9, -0.3, 0, 1.8, 0.6, 9 - abs(k - 2), col, col, 'feather_tip')],
                        rotate=[0, (k - 2) * 15, 0]))
    return sub('hf_t0', (0, 13.5, 1.6), [], kids, rotate=[35, 0, 0])   # + droops in the flipped frame


# ---- Merling / Sereia: skin-coloured fish tail with a wide fluke; gills or frills on the head
def fish_tail():
    return tail(taper(3.6, 1.4, 7), [3.2] * 7, start=(0, 14.5, 0.4),
                tip=lambda L, k: [skin_box(-0.3, -3.2, L - 0.4, 0.6, 6.4, 2.6, k + 1),
                                  skin_box(-0.3, -1.8, L + 2.0, 0.6, 3.6, 1.4, k + 2)])


GILLS = [box(4.0 if m > 0 else -5.0, 25.4 + k * 1.5, -1.0, 1.0, 0.6, 2.6, 'gill', 'gill', 'gill') for k in range(3) for m in (1, -1)]


def frill(s, m):
    return sub(f'hf_frill_{s}', (4.0 * m, 28.0, 0.0),
               [box(-0.15, -1.0 + k * 1.1, -0.5 + k * 0.5, 0.3, 1.2 + k * 0.4, 3.0 + k * 0.6, 'fin', 'fin', 'fin') for k in range(3)],
               rotate=[0, 25 * m, 0])


# ---- Colmeiano / Aracnídeo: abdomen hanging from the lower back
def abdomen(c1, c2, stinger, mark=None):
    b = [box(-2.6 + k * 0.3, -2.6 + k * 0.3, k * 2.4, 5.2 - k * 0.6, 5.2 - k * 0.6, 2.6,
             c1 if k % 2 == 0 else c2, c1 if k % 2 == 0 else c2, c1) for k in range(4)]
    if stinger:
        b.append(box(-0.4, -0.4, 9.6, 0.8, 0.8, 2.4, 'stinger', 'stinger', 'stinger'))
    if mark:
        b.append(box(-0.8, -2.75, 3.0, 1.6, 0.2, 3.0, mark, mark, mark))
    return sub('hf_t0', (0, 13.0, 1.4), b, rotate=[35, 0, 0])   # + droops in the flipped frame


def antenna(s, m):
    return sub(f'hf_ant_{s}', (1.6 * m, 32.0, -3.0), [
        box(-0.25, 0, -0.25, 0.5, 3.2, 0.5, 'bee_black', 'bee_black', 'bee_black'),
        box(-0.5, 3.1, -0.5, 1.0, 1.0, 1.0, 'bee_black', 'bee_black', 'bee_black')], rotate=[-25, 0, -15 * m])


SPIDER_EYES = [box(-2.8 + k * 1.6, 29.4, -4.25, 0.6, 0.6, 0.3, 'spider_red', 'spider_red', 'spider_red') for k in range(4)]


# ---- Górgona: long lizard tail (skin) and short snake locks at the back of the head
def lizard_tail():
    return tail(taper(3.4, 0.8, 10), [3.4] * 10, start=(0, 14.5, 0.4))


SNAKE_LOCKS = [sub(f'hf_lock{k}', (-3 + k * 1.5, 30.5, 3.6), [
    box(-0.4, -0.4, 0, 0.8, 0.8, 2.4, 'snake', 'snake_light', 'snake'),
    box(-0.35, -1.4, 2.2, 0.7, 1.4, 0.7, 'snake', 'snake_light', 'snake')], rotate=[25 + (k % 2) * 15, (k - 2) * 8, 0])
    for k in range(5)]

# ---- Silvestre: crown of leaves with flowers
LEAVES = [sub(f'hf_leaf{k}', (0, 32.0, 0), [box(-1.3, 0, -4.4, 2.6, 2.6 + (k % 2), 0.4,
                                               'leaf' if k % 2 else 'leaf_dark', 'leaf', 'leaf_dark')], rotate=[-15, k * 45, 0])
          for k in range(8)]
FLOWERS = [box(2.2, 32.0, -4.6, 1.2, 1.2, 0.8, 'flower', 'flower', 'flower'),
           box(-3.4, 32.2, -3.0, 1.0, 1.0, 0.8, 'petal', 'petal', 'petal')]

# ---- Esporado: mushroom cap with spots
MUSHROOM = [box(-5.2, 32.0, -5.2, 10.4, 2.0, 10.4, 'shroom', 'shroom', 'gills_shroom'),
            box(-3.8, 34.0, -3.8, 7.6, 1.2, 7.6, 'shroom', 'shroom', 'shroom'),
            box(-3.0, 34.9, -1.8, 1.6, 0.4, 1.6, 'spot', 'spot', 'spot'),
            box(1.2, 34.9, 1.0, 1.6, 0.4, 1.6, 'spot', 'spot', 'spot'),
            box(-5.4, 32.6, 1.0, 0.4, 1.2, 1.4, 'spot', 'spot', 'spot'),
            box(5.0, 32.6, -2.4, 0.4, 1.2, 1.4, 'spot', 'spot', 'spot')]


# ---- Nascido do Sculk: bony tendrils with glowing tips
def sculk_horn(s, m):
    return horn(s, m, (2.8 * m, 31.0, 0.6),
                [(1.6, 1.5, -30, 22, 'sculk'), (1.3, 1.5, -18, 6, 'sculk'), (1.0, 1.4, -12, 0, 'sculk'),
                 (0.8, 1.2, -6, 0, 'sculk_glow')], prefix='hf_shorn')


# ---- Silvestre (v2): branch antlers growing from the temples, forking into tines with leaf tufts; small moss and
# leaf tufts tucked along the hairline instead of a ring of flat plates.
def leaf_tuft(id_, at, size=1.0, rot=(0, 0, 0)):
    s = size
    return sub(id_, at, [
        box(-0.9 * s, -0.5 * s, -0.9 * s, 1.8 * s, 1.0 * s, 1.8 * s, 'leaf', 'leaf', 'leaf_dark'),
        box(-0.5 * s, 0.4 * s, -1.3 * s, 1.0 * s, 0.8 * s, 1.0 * s, 'leaf_dark', 'leaf', 'leaf_dark'),
        box(0.3 * s, -0.2 * s, 0.4 * s, 1.0 * s, 0.9 * s, 0.9 * s, 'leaf_light', 'leaf_light', 'leaf')], rotate=list(rot))


def branch_antler(s, m):
    """Main beam: 4 bark segments up and back from the temple; tines fork outward/forward at joints 1 and 2;
    leaf tufts on the tips."""
    beam = [(1.4, 2.0, -20, 18), (1.2, 2.0, -12, 6), (1.0, 1.8, -10, -4), (0.8, 1.6, -6, -8)]
    inner = leaf_tuft(f'hf_atip_{s}', (0, beam[-1][1] + 0.3, 0), 1.1)
    for k in reversed(range(len(beam))):
        w, L, pitch, yaw = beam[k]
        kids = [inner]
        if k in (1, 2):                                            # a tine forking off this joint
            tl = 1.8 if k == 1 else 1.5
            kids.append(sub(f'hf_tine_{s}{k}', (0, L * 0.6, 0), [box(-0.35, 0, -0.35, 0.7, tl, 0.7, 'bark', 'bark', 'bark_dark')],
                            [leaf_tuft(f'hf_ttip_{s}{k}', (0, tl + 0.2, 0), 0.7)], rotate=[28 if k == 1 else 20, 0, -35 * m]))
        inner = sub(f'hf_ant_{s}{k}', (2.7 * m, 31.2, -0.4) if k == 0 else (0, beam[k - 1][1], 0),
                    [box(-w / 2, 0, -w / 2, w, L + 0.25, w, 'bark', 'bark_light', 'bark_dark')], kids, rotate=[pitch, 0, -yaw * m])
    return inner


SYLVAN_HAIR = [leaf_tuft('hf_tuft0', (-3.2, 32.2, -2.6), 1.0, (0, 20, 10)),
               leaf_tuft('hf_tuft1', (0.6, 32.3, 3.2), 1.2, (0, -30, 0)),
               leaf_tuft('hf_tuft2', (-3.8, 30.0, 3.4), 0.9, (20, 40, 0)),
               leaf_tuft('hf_tuft3', (3.6, 29.6, 3.6), 0.8, (15, -20, 0)),
               sub('hf_flower0', (-2.0, 32.4, -3.6), [box(-0.6, 0, -0.6, 1.2, 0.6, 1.2, 'flower', 'flower', 'leaf_dark'),
                                                       box(-0.25, 0.5, -0.25, 0.5, 0.4, 0.5, 'petal', 'petal', 'petal')]),
               sub('hf_flower1', (2.4, 32.3, 2.2), [box(-0.5, 0, -0.5, 1.0, 0.5, 1.0, 'petal', 'petal', 'leaf_dark')])]


# ---- Autômato: a brass boiler-core on the back with two exhaust stacks and a turning gear; gear "ears" and a
# sensor mast with a glowing lamp on the head.
def gear(id_, centre, r, thick, col, axis='z'):
    """A blocky gear: hub + 4 crossed teeth bars (axis = facing)."""
    cx, cy, cz = centre
    b = []
    if axis == 'z':
        b.append(box(-r * 0.6, -r * 0.6, -thick / 2, r * 1.2, r * 1.2, thick, col, col, col))
        b.append(box(-r, -0.45, -thick / 2 + 0.05, r * 2, 0.9, thick - 0.1, col, col, col))
        b.append(box(-0.45, -r, -thick / 2 + 0.05, 0.9, r * 2, thick - 0.1, col, col, col))
        b.append(box(-0.5, -0.5, -thick / 2 - 0.15, 1.0, 1.0, thick + 0.3, 'dark_steel', 'dark_steel', 'dark_steel'))
    else:   # facing x (on the side of the head)
        b.append(box(-thick / 2, -r * 0.6, -r * 0.6, thick, r * 1.2, r * 1.2, col, col, col))
        b.append(box(-thick / 2 + 0.05, -r, -0.45, thick - 0.1, r * 2, 0.9, col, col, col))
        b.append(box(-thick / 2 + 0.05, -0.45, -r, thick - 0.1, 0.9, r * 2, col, col, col))
        b.append(box(-thick / 2 - 0.15, -0.5, -0.5, thick + 0.3, 1.0, 1.0, 'dark_steel', 'dark_steel', 'dark_steel'))
    return sub(id_, centre, b)


def rivets(points, size=0.45, col='dark_steel'):
    return [box(x - size / 2, y - size / 2, z - size / 2, size, size, size, col, col, col) for x, y, z in points]


# v2: a rounded riveted boiler with a pressure gauge, a caged glowing core, two flared smokestacks, copper pipes
# into the shoulders and a big side gear; on the head bolted brass ear plates, a turning gear, a brass eyepiece and
# a coiled antenna with a lamp.
_BOILER = [
    box(-3.2, 13.4, 2.0, 6.4, 9.2, 3.4, 'brass', 'brass', 'brass'),                  # main tank
    box(-2.6, 13.2, 1.9, 5.2, 9.6, 4.1, 'brass', 'brass', 'brass'),                  # rounds the corners
    box(-3.4, 14.6, 1.9, 6.8, 0.8, 3.7, 'copper', 'copper', 'copper'),               # bands
    box(-3.4, 21.0, 1.9, 6.8, 0.8, 3.7, 'copper', 'copper', 'copper'),
    box(-2.2, 22.5, 2.4, 4.4, 0.8, 2.6, 'copper', 'copper', 'copper'),               # top cap
    # caged core window
    box(-1.5, 16.2, 5.95, 3.0, 3.6, 0.2, 'core_glow', 'core_glow', 'core_glow'),
    box(-1.8, 15.9, 6.0, 3.6, 0.35, 0.3, 'dark_steel', 'dark_steel', 'dark_steel'),
    box(-1.8, 19.75, 6.0, 3.6, 0.35, 0.3, 'dark_steel', 'dark_steel', 'dark_steel'),
    box(-0.9, 15.9, 6.05, 0.3, 4.2, 0.3, 'dark_steel', 'dark_steel', 'dark_steel'),
    box(0.6, 15.9, 6.05, 0.3, 4.2, 0.3, 'dark_steel', 'dark_steel', 'dark_steel'),
    # smokestacks with flared caps
    box(-2.9, 22.6, 2.8, 1.5, 6.0, 1.5, 'steel', 'steel', 'steel'),
    box(-3.25, 28.4, 2.45, 2.2, 0.9, 2.2, 'dark_steel', 'dark_steel', 'dark_steel'),
    box(1.4, 22.6, 2.8, 1.5, 4.8, 1.5, 'steel', 'steel', 'steel'),
    box(1.05, 27.2, 2.45, 2.2, 0.9, 2.2, 'dark_steel', 'dark_steel', 'dark_steel'),
    # copper pipes running into the shoulders
    box(-3.9, 19.8, 3.0, 1.0, 1.0, 1.0, 'copper', 'copper', 'copper'),
    box(-4.3, 19.8, 2.0, 1.0, 3.8, 1.0, 'copper', 'copper', 'copper'),
    box(2.9, 19.8, 3.0, 1.0, 1.0, 1.0, 'copper', 'copper', 'copper'),
    box(3.3, 19.8, 2.0, 1.0, 3.8, 1.0, 'copper', 'copper', 'copper'),
] + rivets([(x, y, 5.45) for x in (-2.7, 2.7) for y in (14.0, 17.0, 20.0)] + [(x, 22.0, 5.45) for x in (-1.6, 0, 1.6)])

_GAUGE = sub('hf_gauge', (2.0, 21.4, 5.5), [
    box(-1.0, -1.0, 0, 2.0, 2.0, 0.4, 'dark_steel', 'dark_steel', 'dark_steel'),
    box(-0.8, -0.8, 0.25, 1.6, 1.6, 0.2, 'spot', 'spot', 'spot')],
    [sub('hf_needle', (0, 0, 0.5), [box(-0.08, 0, -0.05, 0.16, 0.7, 0.1, 'spider_red', 'spider_red', 'spider_red')])])

AUTOMATON_BACK = [sub('hf_core', (0, 0, 0), _BOILER),
                  _GAUGE,
                  gear('hf_gear', (-3.6, 17.6, 3.8), 2.4, 0.6, 'brass', 'x')]


def ear_plate(s, m):
    return sub(f'hf_plate_{s}', (4.0 * m, 28.0, 0.0), [
        box(0 if m > 0 else -0.6, -1.8, -1.8, 0.6, 3.6, 3.6, 'brass', 'brass', 'brass'),
        box(0.4 if m > 0 else -1.0, -0.7, -0.7, 0.6, 1.4, 1.4, 'copper', 'copper', 'copper')]
        + rivets([((0.65 if m > 0 else -0.65), y, z) for y in (-1.3, 1.3) for z in (-1.3, 1.3)], 0.4))


EYEPIECE = sub('hf_eyepiece', (-2.0, 27.5, -4.0), [
    box(-1.6, -1.6, -0.6, 3.2, 0.5, 0.7, 'brass', 'brass', 'brass'),
    box(-1.6, 1.1, -0.6, 3.2, 0.5, 0.7, 'brass', 'brass', 'brass'),
    box(-1.6, -1.1, -0.6, 0.5, 2.2, 0.7, 'brass', 'brass', 'brass'),
    box(1.1, -1.1, -0.6, 0.5, 2.2, 0.7, 'brass', 'brass', 'brass'),
    box(-1.1, -1.1, -0.35, 2.2, 2.2, 0.1, 'sculk_glow', 'sculk_glow', 'sculk_glow'),
    box(1.5, -0.3, -0.3, 2.6, 0.6, 0.6, 'dark_steel', 'dark_steel', 'dark_steel')])   # strap toward the ear

AUTOMATON_HEAD = pair(ear_plate) + [
    gear('hf_gear_l', (-4.9, 30.2, 2.2), 1.3, 0.5, 'copper', 'x'),
    EYEPIECE,
    sub('hf_mast', (3.0, 32.0, 1.6), [
        box(-0.3, 0, -0.3, 0.6, 4.2, 0.6, 'steel', 'steel', 'steel'),
        box(-0.7, 1.0, -0.7, 1.4, 0.35, 1.4, 'copper', 'copper', 'copper'),
        box(-0.7, 1.7, -0.7, 1.4, 0.35, 1.4, 'copper', 'copper', 'copper'),
        box(-0.7, 2.4, -0.7, 1.4, 0.35, 1.4, 'copper', 'copper', 'copper'),
        box(-0.65, 4.1, -0.65, 1.3, 1.3, 1.3, 'core_glow', 'core_glow', 'core_glow')], rotate=[-10, 0, -8])]
GEAR_SPIN = {'hf_gear.rx': 'age * 0.05', 'hf_needle.rz': 'sin(age / 9) * 0.5 + sin(age / 3.1) * 0.08'}
EAR_GEARS = {'hf_gear_l.rx': '-age * 0.07'}


# ---- Ent (Guardião Ancestral): thick branch antlers that grow and fork with each evolution, leaves and a leaf mantle
# coloured by the hydration (team hf_ent_<0-3>[m].<evolution>), bark plates from Guardião on, thorns at the Ápice, and
# a wooden face mask with glowing eyes inside forests (Domínio Silvestre). Wood and leaves use painted tiles.
ENT_LEAVES = {h: (f'lf{h}', f'lf{h}l', f'lf{h}d') for h in range(4)}
WB, WL, WD = 'wood', 'wood_l', 'wood_d'


def ent_tuft(id_, at, size, L, rot=(0, 0, 0)):
    a, b, c = L
    s = size
    return sub(id_, at, [
        box(-1.1 * s, -0.6 * s, -1.1 * s, 2.2 * s, 1.2 * s, 2.2 * s, a, b, c),
        box(-0.6 * s, 0.5 * s, -1.5 * s, 1.2 * s, 0.9 * s, 1.2 * s, c, a, c),
        box(0.4 * s, -0.3 * s, 0.5 * s, 1.2 * s, 1.1 * s, 1.1 * s, b, b, a),
        box(-1.5 * s, -0.2 * s, 0.2 * s, 0.9 * s, 0.8 * s, 0.9 * s, a, b, c)], rotate=list(rot))


ENT_BEAM = [(2.2, 2.2, -16, 18), (1.85, 2.1, -12, 8), (1.55, 2.0, -8, -2), (1.3, 1.8, -6, -8), (1.05, 1.6, -4, -10)]


def ent_antler(s, m, tier, L):
    beam = ENT_BEAM[:2 + tier]
    inner = ent_tuft(f'hf_eatip_{s}', (0, beam[-1][1] + 0.4, 0), 1.05 + 0.08 * tier, L)
    for k in reversed(range(len(beam))):
        w, ln, pitch, yaw = beam[k]
        kids = [inner]
        if k >= 1:                                                 # a tine at every joint above the base...
            tl = 2.3 - 0.2 * k
            rot = [30, 0, -40 * m] if k % 2 else [-26, 0, -32 * m]
            kids.append(sub(f'hf_etine_{s}{k}', (0, ln * 0.6, 0), [box(-0.45, 0, -0.45, 0.9, tl, 0.9, WB, WL, WD)],
                            [ent_tuft(f'hf_ettip_{s}{k}', (0, tl + 0.3, 0), 0.85, L)], rotate=rot))
        if k >= 2:                                                 # ...and a second, outward one higher up
            tl = 1.7 - 0.15 * k
            kids.append(sub(f'hf_etine2_{s}{k}', (0, ln * 0.3, 0), [box(-0.38, 0, -0.38, 0.76, tl, 0.76, WB, WL, WD)],
                            [ent_tuft(f'hf_ettip2_{s}{k}', (0, tl + 0.25, 0), 0.8, L)], rotate=[-10, 0, 44 * m]))
        inner = sub(f'hf_eant_{s}{k}', (2.8 * m, 31.0, -0.2) if k == 0 else (0, beam[k - 1][1], 0),
                    [box(-w / 2, 0, -w / 2, w, ln + 0.3, w, WB, WL, WD)], kids, rotate=[pitch, 0, -yaw * m])
    return inner


def ent_mask(L):
    """Wooden MASK over the face only: a tall central plank rising above the head, a peaked forehead, an angry
    stepped brow over two dark sockets with green eyes, cheeks narrowing to the chin, moss dripping. The rest of the
    head stays the player's own skin."""
    a, b, c = L
    H = 'hollow'
    bx = [box(-4.3, 24.2, -4.62, 8.6, 7.6, 0.1, WD, WD, WD),                   # dark backing behind the planks
          box(-0.9, 22.8, -5.3, 1.8, 11.2, 0.55, WL, WL, WD)]                  # central plank (above head to chin)
    for m in (1, -1):
        def X(x0, w):
            return x0 if m > 0 else -x0 - w
        bx += [box(X(0.9, 1.75), 29.5, -5.1, 1.75, 3.6, 0.45, WB, WL, WD),       # forehead: inner plank (higher)
               box(X(2.65, 1.85), 29.3, -5.0, 1.85, 2.7, 0.4, WL, WL, WD),       #           outer plank (lower)
               box(X(2.85, 2.0), 28.9, -5.5, 2.0, 0.9, 0.5, WD, WL, WD),         # brow, outer step (higher)
               box(X(0.9, 2.05), 28.35, -5.5, 2.05, 0.9, 0.5, WD, WL, WD),       # brow, inner step (lower)
               box(X(0.9, 2.9), 26.4, -4.75, 2.9, 2.5, 0.12, H, H, H),           # eye socket
               box(X(1.35, 1.7), 26.75, -4.86, 1.7, 0.75, 0.1, 'eye_glow', 'eye_glow', 'eye_glow'),
               box(X(3.8, 1.0), 25.6, -5.05, 1.0, 3.6, 0.4, WB, WL, WD),         # cheek guard beside the eye
               box(X(0.9, 2.95), 25.0, -5.05, 2.95, 1.45, 0.4, WL, WL, WD),      # upper cheek
               box(X(0.9, 1.95), 23.7, -5.0, 1.95, 1.35, 0.4, WB, WL, WD),       # lower cheek (narrower)
               box(X(0.9, 1.0), 22.9, -4.95, 1.0, 0.85, 0.35, WD, WB, WD),       # jaw tip beside the chin
               box(X(1.3, 0.55), 25.2, -4.95, 0.55, 1.25, 0.3, a, b, c),         # moss dripping from the socket
               box(X(2.6, 0.45), 25.5, -4.95, 0.45, 0.9, 0.3, c, a, c)]
    bx += [box(-0.95, 33.4, -5.4, 1.9, 0.55, 0.7, a, b, c),                      # moss on top of the central plank
           box(-0.6, 31.2, -5.38, 1.0, 1.3, 0.12, b, a, c),
           box(1.1, 32.7, -5.2, 1.3, 0.5, 0.55, a, a, c),
           box(-3.9, 31.5, -5.1, 1.4, 0.6, 0.55, c, a, c),
           box(3.0, 29.9, -5.65, 1.2, 0.35, 0.5, b, b, c),
           box(-0.5, 22.3, -5.2, 0.6, 0.7, 0.3, c, a, c),
           box(-4.0, 27.4, -5.15, 0.5, 1.6, 0.3, a, b, c)]
    # branches growing out of the mask's edges and strapping it to the head: one per side from the temple to the
    # nape, a band across the back joining them, one over the crown from the central plank down to that band
    for m in (1, -1):
        def X(x0, w):
            return x0 if m > 0 else -x0 - w
        bx += [box(X(4.3, 0.8), 29.3, -4.9, 0.8, 0.8, 4.9, WB, WL, WD),
               box(X(4.3, 0.8), 29.0, 0.0, 0.8, 0.8, 5.1, WB, WL, WD)]
    bx += [box(-5.1, 29.0, 4.3, 10.2, 0.8, 0.8, WB, WL, WD),
           box(-0.45, 32.4, -4.9, 0.9, 0.7, 9.2, WL, WL, WD),
           box(-0.45, 29.8, 4.35, 0.9, 3.3, 0.7, WB, WL, WD)]
    return sub('hf_emask', (0, 0, 0), bx)


def ent_hair(tier, L):
    spots = [((-3.2, 32.2, -2.6), 1.15, (0, 20, 10)), ((0.6, 32.3, 3.2), 1.35, (0, -30, 0)),
             ((-3.8, 30.0, 3.4), 1.0, (20, 40, 0)), ((3.6, 29.6, 3.6), 0.95, (15, -20, 0))]
    return [ent_tuft(f'hf_ehair{k}', at, sz, L, rot) for k, (at, sz, rot) in enumerate(spots[:2 + min(2, tier)])]


def ent_body(tier, L):
    a, b, c = L
    parts = [sub('hf_etwig_r', (2.6, 24.6, 0.2), [box(-0.4, 0, -0.4, 0.8, 2.4, 0.8, WB, WL, WD)],
                 [ent_tuft('hf_etwig_rl', (0, 2.5, 0), 0.8, L)], rotate=[8, 0, -28])]
    # leaf mantle over the shoulders and the chest; it grows longer and wider with each evolution
    g = 0.6 + 0.15 * tier
    mant = [box(-4.5, 21.6, -2.65, 9.0, 3.0, 5.3, a, b, c)]                     # collar
    for m in (1, -1):                                                           # over the shoulders
        sw = 3.6 + 0.4 * min(tier, 2)
        mant += [box(3.9 if m > 0 else -3.9 - sw, 22.2 - 0.3 * tier, -2.7, sw, 2.9 + 0.3 * tier, 5.4, b, a, c),
                 box(4.2 if m > 0 else -4.2 - sw * 0.7, 25.0, -1.6, sw * 0.7, 0.6, 3.0, a, b, c)]
    for k, (x0, w, ln) in enumerate([(-4.5, 1.6, 3.4), (-2.9, 1.5, 4.6), (-1.4, 1.3, 2.8), (-0.1, 1.5, 5.2),
                                     (1.4, 1.4, 3.6), (2.8, 1.7, 4.8)]):        # ragged drapes front and back
        L2 = (a, b, c)[k % 3]
        mant.append(box(x0, 21.7 - ln * g, -2.95, w, ln * g, 0.5, L2, a, c))
        mant.append(box(x0, 21.7 - ln * g * 0.8, 2.45, w, ln * g * 0.8, 0.5, (c, a, b)[k % 3], a, c))
    parts.append(sub('hf_emantle', (0, 0, 0), mant))
    if tier >= 1:
        parts.append(sub('hf_etwig_l', (-2.8, 24.6, -0.4), [box(-0.35, 0, -0.35, 0.7, 2.0, 0.7, WB, WL, WD)],
                         [ent_tuft('hf_etwig_ll', (0, 2.1, 0), 0.7, L)], rotate=[-6, 0, 30]))
        for m in (1, -1):
            parts.append(ent_tuft(f'hf_eshtuft{"r" if m > 0 else "l"}', (6.0 * m, 25.4, 0.4), 0.85, L, (0, 25 * m, 0)))
    plates = []
    if tier >= 2:                                                               # Guardião: bark below the mantle, root belt
        plates += [box(-3.8, 13.4, -2.7, 3.4, 4.6, 0.6, WB, WL, WD),
                   box(0.6, 13.8, -2.7, 3.2, 4.0, 0.6, WL, WL, WB),
                   box(-3.6, 13.0, 2.1, 7.2, 4.6, 0.6, WD, WB, WD),
                   box(-4.3, 12.2, -2.45, 8.6, 1.0, 4.9, WD, WB, WD)]
    if tier >= 3:                                                               # Ancestral: thorns
        for x, y in ((-2.4, 16.6), (2.0, 15.4), (-1.0, 14.2), (2.6, 17.0)):
            plates.append(box(x - 0.25, y - 0.25, -3.6, 0.5, 0.5, 1.0, 'bark_dark', 'bark_dark', 'spike'))
        for m in (1, -1):
            for k in range(3):
                x = (4.6 + k * 1.3) if m > 0 else -(5.1 + k * 1.3)
                plates.append(box(x, 25.3, -0.25 + (k - 1) * 1.4, 0.5, 1.2, 0.5, 'bark_dark', 'spike', 'bark_dark'))
    if plates:
        parts.append(sub('hf_ebark', (0, 0, 0), plates))
    return parts


def ent_spec(tier, h, mask):
    L = ENT_LEAVES[h]
    head = [ent_antler('r', 1, tier, L), ent_antler('l', -1, tier, L)] + ent_hair(tier, L)
    # the forest mask is now a 3D model drawn by the mod (client.EntMaskClient, OBJ from Blender); the 'm' variants
    # stay so the team name carries the forest flag, and look the same as the plain ones
    return {'drawn_by_mod': True}      # voxel sculpture: client.RaceLookClient (looks3d/ent.py)


FISH = dict(base=-1.2, curl=lambda k: 0.12, sway=1.4)
RACES = {
    'draconic': {'head': pair(dragon_horn2), 'body': [dragon_tail2()], 'body_anims': tail_anims(10), 'skin_bones': ('body',)},
    'fiend': {'head': pair(fiend_horn), 'body': [fiend_tail()],
              'body_anims': tail_anims(10, base=-0.55, curl=lambda k: 0.05, sway=1.6)},
    'feline': {'head': pair(cat_ear), 'body': [cat_tail()],
               'body_anims': tail_anims(10, base=-0.75, curl=lambda k: 0.06 - 0.05 * max(0, k - 5), sway=1.8),
               'skin_bones': ('head', 'body')},
    'elf': {'drawn_by_mod': True},     # ears: voxel sculpture in the wearer's skin, client.RaceLookClient (looks3d/elf.py)
    'avian': {'body': [feather_fan()]},
    'merling': {'head': [sub('hf_gills', (0, 0, 0), GILLS)], 'body': [fish_tail()], 'body_anims': tail_anims(7, **FISH),
                'skin_bones': ('body',)},
    'siren': {'head': pair(frill), 'body': [fish_tail()], 'body_anims': tail_anims(7, **FISH), 'skin_bones': ('body',)},
    'hiveling': {'head': pair(antenna), 'body': [abdomen('bee', 'bee_black', True)]},
    'arachnid': {'head': [sub('hf_eyes', (0, 0, 0), SPIDER_EYES)], 'body': [abdomen('spider', 'spider', False, 'spider_red')]},
    'gorgon': {'head': [sub('hf_locks', (0, 0, 0), [], SNAKE_LOCKS)], 'body': [lizard_tail()],
               'body_anims': tail_anims(10, base=-1.1, curl=lambda k: 0.11), 'skin_bones': ('body',)},
    'sylvan': {'head': pair(branch_antler) + SYLVAN_HAIR},
    'sporeling': {'head': [sub('hf_cap', (0, 0, 0), MUSHROOM)]},
    'sculkborn': {'head': pair(sculk_horn)},
    'automaton': {'head': AUTOMATON_HEAD, 'head_anims': EAR_GEARS, 'body': AUTOMATON_BACK, 'body_anims': GEAR_SPIN},
}
TEAMS = {r: ['hf_' + r] for r in RACES}
TEAMS['fiend'] = [f'hf_fiend_{i}' for i in range(4)]   # Infusão level (glow only, client.FiendClient), all bloodlines
TEAMS['elf'] = ['hf_elf', 'hf_elf_two']
TEAMS['draconic'] = [f'hf_draconic_{b}' for b in range(4)]   # Brasa level (glow only, client.DraconicClient)


GROWTH = [0.7, 0.8, 0.9, 1.0]   # size of horns/tails/ears/antlers per race evolution (base, Evoluído, Ascendido, Ápice)


def grow(model, s, root=True):
    """Scales a feature around its attachment point: its own pivot stays, everything below it grows by s."""
    for b in model.get('boxes', []):
        b['coordinates'] = [round(v * s, 3) for v in b['coordinates']]
    for c in model.get('submodels', []):
        c['translate'] = [round(v * s, 3) for v in c['translate']]
        grow(c, s, False)


def variant(base_jem, race, tier=0, spec=None):
    d = json.loads(json.dumps(base_jem))
    spec = spec or RACES[race]
    for bone in ('head', 'body'):
        if not spec.get(bone):
            continue
        # attached parts render in the vanilla bone frame, flipped on X and Y around the pivot (y=24) compared with
        # the FA model's own coordinates: one 180-degree turn about Z puts our 'y up, absolute' parts back in place
        kids = json.loads(json.dumps(spec[bone]))
        for k in kids:
            if any(abs(v) > 0 for v in k['translate']):    # pivot-based features grow; absolute ones (caps, gills) don't
                grow(k, 1.0 if race == 'elf' else GROWTH[tier])   # the Elf's ears are the same at every stage
            k['translate'][1] -= 24
        fix = {'id': f'hf_{race}_{bone}_frame', 'translate': [0, 24, 0], 'rotate': [0, 0, 180], 'boxes': [], 'submodels': kids}
        part = {'part': bone, 'id': f'hf_{race}_{bone}', 'attach': True, 'textureSize': [64, 64] if bone in spec.get('skin_bones', ()) else list(img.size),
                'translate': [0, -24, 0], 'submodels': [fix]}
        if bone not in spec.get('skin_bones', ()):
            part['texture'] = TEX                     # otherwise: the wearer's own skin
        if spec.get(bone + '_anims'):
            part['animations'] = [spec[bone + '_anims']]
        d['models'].append(part)
    return d


def volcanic_wings():
    """Fantastic Wings' dragon wings (used only by the Dracônico) recoloured volcanic: wine-red membranes, basalt and
    copper bones. Returns PNG bytes, or None when the mod isn't in the instance."""
    import glob, colorsys
    jars = glob.glob(os.path.join(INST, 'mods', 'FantasticWings-*.jar'))
    if not jars:
        return None
    with zipfile.ZipFile(jars[0]) as fz:
        src = Image.open(io.BytesIO(fz.read('assets/fantasticwings/textures/entity/dragon_wings.png'))).convert('RGBA')
    out = Image.new('RGBA', src.size)
    for y in range(src.size[1]):
        for x in range(src.size[0]):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if r > g * 1.6:                                  # the red membrane -> deep wine, warmer where it's light
                t = min(1.0, l / 0.5)
                c = tuple(int(lo + (hi - lo) * t) for lo, hi in zip((58, 10, 18), (142, 34, 28)))
            else:                                            # the tan bones -> basalt, bronze where it's light
                t = min(1.0, max(0.0, (l - 0.4) / 0.45))
                c = tuple(int(lo + (hi - lo) * t) for lo, hi in zip((38, 32, 34), (132, 96, 56)))
            out.putpixel((x, y), c + (a,))
    buf = io.BytesIO()
    out.save(buf, 'PNG')
    return buf.getvalue()


def main():
    with zipfile.ZipFile(EXPR) as z:
        base = {'player': json.loads(z.read(CEM + 'player.jem')), 'player_slim': json.loads(z.read(CEM + 'player_slim.jem'))}
    with zipfile.ZipFile(PLR) as z:
        ladder = z.read(CEM + 'player.properties').decode()
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 34, 'supported_formats': [15, 99],
                                                       'description': '§6Heartforge: traços das linhagens'}}))
        z.writestr('assets/minecraft/' + TEX, buf.getvalue())
        # self-contained: the variants reference FA+Player's animation files (a_player_*.jpm, player_face.jpm...),
        # so bundle FA+Player then FA+Player Expressions (base assets only; we are on 1.21.1) - the race looks then
        # work even when someone has those two packs switched off. Our own player*.jem / .properties win.
        ours = {CEM + 'player.properties', CEM + 'player_slim.properties'}
        bundled = {}
        for src in (PLR, EXPR):
            with zipfile.ZipFile(src) as fz:
                for info in fz.infolist():
                    n = info.filename
                    if n.startswith('assets/') and not n.endswith('/') and n not in ours:
                        bundled[n] = fz.read(n)
        for n, data in bundled.items():
            z.writestr(n, data)
        dw = volcanic_wings()
        if dw:
            z.writestr('assets/fantasticwings/textures/entity/dragon_wings.png', dw)
        rules, idx = [], 1
        n = 2
        for race in RACES:
            for tier in range(4):                       # one variant per race evolution: team hf_<race>.<tier>
                for kind in ('player', 'player_slim'):
                    spec = drac_spec(tier) if race == 'draconic' else fiend_spec(tier) if race == 'fiend' else None
                    z.writestr(f'{CEM}{kind}{n}.jem', json.dumps(variant(base[kind], race, tier, spec)))
                teams = ' '.join(f'{t}.{tier}' for t in TEAMS[race])
                rules.append(f'models.{idx}={n}\nteams.{idx}={teams}\n')
                idx += 1
                n += 1
        for tier in range(4):                           # Ent: evolution x leaf colour (hydration) x forest mask
            for h in range(4):
                for mask in (0, 1):
                    spec = ent_spec(tier, h, mask)
                    for kind in ('player', 'player_slim'):
                        z.writestr(f'{CEM}{kind}{n}.jem', json.dumps(variant(base[kind], 'ent', tier, spec)))
                    rules.append(f'models.{idx}={n}\nteams.{idx}=hf_ent_{h}{"m" if mask else ""}.{tier}\n')
                    idx += 1
                    n += 1
        # keep FA+Player's ladder direction lock after the race rules (renumbered)
        for line in ladder.splitlines():
            if line.startswith('models.') or line.startswith('blocks.'):
                key, val = line.split('=', 1)
                kind, num = key.split('.')
                rules.append(f'{kind}.{int(num) + idx - 1}={val}\n')
        props = '# Heartforge: race variants by team, then FA+Player ladder lock\n' + ''.join(rules)
        z.writestr(CEM + 'player.properties', props)
        z.writestr(CEM + 'player_slim.properties', props)
    print('wrote', OUT, '-', len(RACES) + 1, 'races (+ Ent: 32 variants)')


main()
