"""Shared by the race looks (fiend.py, ent.py, elf.py): export to the mod's assets and preview on a mannequin.
A look = {key: parts}; parts = {'head'|'body'|'arm_r'|'arm_l'|'leg_r'|'leg_l': P2, optional '<bone>@<extra>': P2,
optional 'tail': [P2 segments]}. Colours are exported as palette tokens, so one set of meshes can wear several
palettes (texture variants)."""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'drac3d'))
import drac_vox as DV  # noqa: E402
import drac_preview as DP  # noqa: E402
from voxlib import NB6, V  # noqa: E402

BONES = ('head', 'body', 'arm_r', 'arm_l', 'leg_r', 'leg_l')
PUSH = DV.PUSH
SKIN_PREVIEW = (198, 150, 116)


def tokens(ramps):
    return {m: [(m, i) for i in range(len(r))] for m, r in ramps.items()}


def glow_tokens(glow):
    return [('glow', i) for i in range(len(glow))]


def tail_angles(anim, n, k, age=0.0, swing=0.0, speed=0.0):
    sp = max(0.0, min(1.0, speed * 1.4))
    tt = age / 20.0
    b0 = anim['base'] if k == 0 else anim['curl'] + anim['curl_k'] * k
    l0 = anim['lift'] if k == 0 else -0.04
    rx = -(b0 + sp * l0 + math.sin(tt * 2.1 - k * 0.5) * 0.03 * (1 - sp) + math.sin(swing * 0.6662 - k * 0.4) * 0.05 * sp)
    ry = (math.sin(tt * 1.3 - k * 0.55) * (0.04 + 0.012 * k) * (1 - sp * 0.5)
          + math.sin(swing * 0.6662 - k * 0.6) * (0.06 + 0.02 * k) * sp) * anim['sway']
    rz = math.sin(tt * 1.3 - k * 0.55) * 0.02 * k / n
    return rx, ry, rz


def skin_quads(P):
    """[(corners px, normal, shade)] for the layer painted with the wearer's skin."""
    return [(c, d, s) for c, d, s in DV.quads([(c, d, round(s, 2)) for c, d, s in getattr(P, 'faces_skin', list)()])]


def export_look(assets, name, builds, ramps, glow, tails=None, variants=None):
    """tails: {key: {'segments', 'length', 'base': (x, y, z), 'anim': {base, curl, curl_k, lift, sway}}}
    variants: {suffix: ramps} - same materials, other colours (default: just '')."""
    variants = variants or {'': ramps}
    tk, gtk = tokens(ramps), glow_tokens(glow)
    pal = [t for m in ramps for t in tk[m]]
    assert len(pal) <= 256, len(pal)
    mdir = os.path.join(assets, 'models/item/look', name)
    os.makedirs(mdir, exist_ok=True)
    for f in os.listdir(mdir):
        os.remove(os.path.join(mdir, f))
    names, skin = [], {}

    def write(part, qs, palette, glowing):
        if not qs:
            return
        mtl = 'glow' if glowing else 'look'
        with open(os.path.join(mdir, part + '.obj'), 'w') as f:
            f.write('mtllib %s.mtl\nusemtl %s\no %s\n' % (mtl, mtl, part))
            vi, vl = {}, []
            for corners, d, col in qs:
                for v in corners:
                    if v not in vi:
                        vi[v] = len(vl) + 1
                        vl.append(v)
            for v in vl:
                f.write('v %.5f %.5f %.5f\n' % (v[0] / 16, v[1] / 16, v[2] / 16))
            for i in range(len(palette)):
                f.write('vt %.5f %.5f\n' % (((i % 16) * 4 + 2) / 64, 1 - ((i // 16) * 4 + 2) / 64))
            for d in NB6:
                f.write('vn %d %d %d\n' % d)
            for corners, d, col in qs:
                f.write('f ' + ' '.join('%d/%d/%d' % (vi[v], palette.index(col) + 1, NB6.index(d) + 1) for v in corners) + '\n')
        for suffix in ([''] if glowing else variants):
            tex = 'comamigos_balance:item/look_%s%s' % (name, '_glow' if glowing else suffix)
            json.dump({'loader': 'neoforge:obj', 'model': 'comamigos_balance:models/item/look/%s/%s.obj' % (name, part), 'flip_v': True,
                       'automatic_culling': False, 'textures': {mtl: tex, 'particle': tex}},
                      open(os.path.join(mdir, part + suffix + '.json'), 'w'))
        names.append(part)

    for key, parts in builds.items():
        for pname, P in parts.items():
            if pname == 'tail':
                for k, S in enumerate(P):
                    write('tail_%s_%d' % (key, k), DV.quads(S.faces('out', tk)), pal, False)
                    write('tail_%s_%d_glow' % (key, k), DV.quads(S.glow_faces(gtk), PUSH), gtk, True)
                continue
            base = '%s_%s' % (pname.replace('@', '-'), key)
            write(base + '_hug', DV.quads(P.faces('hug', tk)), pal, False)
            write(base + '_out', DV.quads(P.faces('out', tk)), pal, False)
            write(base + '_glow', DV.quads(P.glow_faces(gtk), PUSH), gtk, True)
            sq = skin_quads(P)
            if sq:
                skin[base] = [[round(v / 16, 5) for c in corners for v in c] + list(d) + [s] for corners, d, s in sq]
    open(os.path.join(mdir, 'look.mtl'), 'w').write('newmtl look\nKd 1 1 1\nmap_Kd #look\n')
    open(os.path.join(mdir, 'glow.mtl'), 'w').write('newmtl glow\nKd 1 1 1\nmap_Kd #glow\n')

    def texture(colours, fname):
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        for i, col in enumerate(colours):
            for yy in range(4):
                for xx in range(4):
                    img.putpixel(((i % 16) * 4 + xx, (i // 16) * 4 + yy), tuple(col) + (255,))
        img.save(os.path.join(assets, 'textures/item', fname))

    for suffix, vr in variants.items():
        texture([vr[m][i] for m, i in pal], 'look_%s%s.png' % (name, suffix))
    texture(glow, 'look_%s_glow.png' % name)
    json.dump({'models': names, 'variants': list(variants), 'tail': tails or {}, 'skin': skin},
              open(os.path.join(assets, 'look_%s.json' % name), 'w'))
    return len(names)


# ---------------------------------------------------------------------------------------------------------- preview
def skin_colour(i, corners, shade):
    """What stands for the wearer's skin in a preview. The gallery swaps this for the texel the client reads."""
    return tuple(int(v * shade) for v in SKIN_PREVIEW)


def scene(parts, ramps, glow, tail=None, extras=(), age=0.0, swing=0.0, speed=0.0, walk=0.0):
    T, R, Sc = DP.T, DP.R, DP.Sc
    sw = math.sin(swing * 0.6662) * walk
    bones = {
        'head': (T(0, 28, 0) @ Sc(1.03), (4, 4, 4), T(0, 28, 0)),
        'body': (T(0, 18, 0), (4, 6, 2), None),
        'arm_r': (T(5, 22, 0) @ R(2, 0.07) @ R(0, sw) @ T(1, -4, 0), (2, 6, 2), None),
        'arm_l': (T(-5, 22, 0) @ R(2, -0.07) @ R(0, -sw) @ T(-1, -4, 0), (2, 6, 2), None),
        'leg_r': (T(2, 12, 0) @ R(0, -sw * 1.2) @ T(0, -6, 0), (2, 6, 2), None),
        'leg_l': (T(-2, 12, 0) @ R(0, sw * 1.2) @ T(0, -6, 0), (2, 6, 2), None),
    }
    out = []

    def add(M, qs, glowing):
        for corners, d, col in qs:
            w = [tuple((M @ np.array([c[0], c[1], c[2], 1.0]))[:3]) for c in corners]
            out.append((w, tuple(M[:3, :3] @ np.array(d, float)), col, glowing))

    def draw(M, P):
        add(M, DV.quads(P.faces('hug', ramps)), False)
        add(M, DV.quads(P.faces('out', ramps)), False)
        add(M, DV.quads(P.glow_faces(glow), PUSH), True)
        add(M, [(c, d, skin_colour(i, c, s)) for i, (c, d, s) in enumerate(skin_quads(P))], False)

    for name, (M, half, Mskin) in bones.items():
        for corners, d, col, g in DP.mannequin(name, half):
            add(Mskin if Mskin is not None else M, [(corners, d, col)], False)
        if name in parts:
            draw(M, parts[name])
        for e in extras:
            if name + '@' + e in parts:
                draw(M, parts[name + '@' + e])
    if tail and 'tail' in parts:
        n, L = tail['segments'], tail['length']
        M = bones['body'][0] @ T(*tail['base'])
        for k, P in enumerate(parts['tail']):
            rx, ry, rz = tail_angles(tail['anim'], n, k, age, swing, speed)
            M = M @ R(0, rx) @ R(1, ry) @ R(2, rz)
            draw(M, P)
            M = M @ T(0, 0, L)
    return out


def sheets(out, name, shots, labels):
    """shots: [quads per column]. Writes <name>_frente/costas/lado.png and <name>_busto_<i>.png."""
    os.makedirs(out, exist_ok=True)
    W, H, S = 470, 560, 10.5
    for vn, yaw, pitch in (('frente', 205, 12), ('costas', 30, 12), ('lado', 270, 6)):
        img = Image.new('RGB', (W * len(shots), H))
        for i, q in enumerate(shots):
            img.paste(DP.render(q, yaw, pitch, (W, H), S, centre=(0, 20, 3)), (W * i, 0))
            ImageDraw.Draw(img).text((W * i + 12, 10), labels[i], fill=(230, 220, 200))
        img.save(os.path.join(out, '%s_%s.png' % (name, vn)))
    for i, q in enumerate(shots):
        im = Image.new('RGB', (1000, 620))
        im.paste(DP.render(q, 205, 10, (500, 620), 24, centre=(0, 27, 1)), (0, 0))
        im.paste(DP.render(q, 40, 14, (500, 620), 24, centre=(0, 26, 3)), (500, 0))
        im.save(os.path.join(out, '%s_busto_%d.png' % (name, i)))
