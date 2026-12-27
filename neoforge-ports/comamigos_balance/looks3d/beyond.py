"""Shared by the looks past the Ápice (drac_beyond, fiend_beyond, ent_beyond, elf_beyond): stages 4-9 grow on top of
stage 3 of each race, and 'M' is the Manifestação Primordial, a creature with a rig of its own. Gallery only for now.
A form = {'parts': worn parts, 'tail': tail info or None, 'moves': [move], 'skin': 0 none, 1 whole, 2 no legs,
          'fire': [flame], optional, see fire.py}
move = (P, matrix, axis 'y'|'z', radians per tick, swing in radians or 0 to turn for ever; axis 'b' beats: beats per tick, growth)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vox2 import P2, V, vnoise, rnd  # noqa: E402
import look  # noqa: E402
import fire  # noqa: E402
from PIL import Image, ImageFont  # noqa: E402

T, R, Sc = look.DP.T, look.DP.R, look.DP.Sc
HEAD = T(0, 28, 0) @ Sc(1.03)
BODY = T(0, 18, 0)
ERAS = {4: 'III', 5: 'IV', 6: 'V', 7: 'VI', 8: 'VII', 9: 'VIII', 'M': 'VIII'}
FONT = ImageFont.load_default(16)
STAGES = (4, 5, 6, 7, 8, 9, 'M')


def up(P, name=None):
    """A copy that can grow (the parts of drac_vox are plain Parts)."""
    Q = P2(name or P.name, P.half)
    Q.cells = {c: list(v) for c, v in P.cells.items()}
    Q.decals, Q.rims = list(P.decals), list(P.rims)
    return Q


def free(name):
    return P2(name, (0, 0, 0))


def repaint(P, f):
    for c, v in P.cells.items():
        m = f(P.centre(c), v[0], v[2])
        if m:
            v[0] = m


def cut(P, gone):
    """Remove the cells where gone(point, material) and the lights on them."""
    dead = {c for c, v in P.cells.items() if gone(P.centre(c), v[0])}
    P.cells = {c: v for c, v in P.cells.items() if c not in dead}
    P.decals = [d for d in P.decals if d[0] not in dead]


def scaly(P, mats, seed=0, belly=None, size=1.5, keep=()):
    """Paint free-standing volumes as rows of scales. mats = (dark, mid, light); belly(p) -> True for scutes."""
    for c, v in P.cells.items():
        if v[0] in keep:
            continue
        x, y, z = P.centre(c)
        i = int(math.floor((x + (0.5 * size if int(math.floor((y + z) / size)) % 2 else 0)) / size))
        w = (y + z) / size
        f = w - math.floor(w)
        if belly and belly((x, y, z)):
            zb = int(math.floor((z - y) / V)) % 3
            v[0], v[1] = 'brz', 3.4 + (1.0 if zb == 2 else -1.1 if zb == 0 else 0.0)
            continue
        n = 0.62 * vnoise(x / 3.0, y / 3.0, z / 3.0, 200 + seed) + 0.38 * rnd('sc', P.name, seed, i, int(math.floor(w)), int(z // size))
        v[0] = mats[0] if n < 0.52 else mats[1] if n < 0.72 else mats[2]
        v[1] = 3.0 + (1.0 if f > 0.6 else -1.1 if f < 0.34 else 0.0)


def wing(name, bones, tips, root, mats, r=0.9, scallop=0.24, camber=5.0, billow=0.8, veins=None, torn=0.0, claw=None, glow=2, seed=0):
    """One bat wing in its own frame, spreading along +x from the shoulder at the origin.
    bones = (elbow, wrist); tips = finger ends, leading edge first; root = where the skin meets the flank.
    mats = (bone, membrane, membrane by the edge). veins(p, f) -> True where fire runs in the skin. torn 0..1."""
    P = free(name)
    E, W = bones
    U = max(p[0] for p in tips)
    z_at = lambda u: camber * (max(0.0, u) / U) ** 1.7

    def fan(o, a, b, sc, k):
        ax, ay, bx, by = a[0] - o[0], a[1] - o[1], b[0] - o[0], b[1] - o[1]
        det = ax * by - ay * bx or 1e-6
        us = [q[0] for q in (o, a, b)]
        vs = [q[1] for q in (o, a, b)]
        for i in range(int(min(us) / V) - 1, int(max(us) / V) + 2):
            for j in range(int(min(vs) / V) - 1, int(max(vs) / V) + 2):
                u, v = (i + 0.5) * V, (j + 0.5) * V
                px, py = u - o[0], v - o[1]
                p, q = (px * by - py * bx) / det, (ax * py - ay * px) / det
                if p < -0.01 or q < -0.01 or p + q < 1e-6:
                    continue
                f, d = q / (p + q), p + q
                lim = 1 - sc * 4 * f * (1 - f)
                if d > lim:
                    continue
                e = lim - d
                n = vnoise(u / 2.2, v / 2.2, k, 300 + seed)
                if torn and (n > 1.02 - torn * (0.35 + 0.65 * max(0.0, 1 - e / 0.45)) or (e < 0.12 and rnd('tn', name, i // 2, k) < torn)):
                    continue
                z = z_at(u) + billow * math.sin(math.pi * f) * min(1.0, d * 1.4)
                c = (i, j, int(math.floor(z / V)))
                crease = abs(math.sin(math.pi * f * 3)) < 0.28
                P.put(c, mats[2] if e < 0.07 else mats[1], 1.7 + 2.0 * d - 0.7 * math.sin(math.pi * f) - (0.7 if crease else 0) + (n - 0.5) * 1.6, 'out', over=False)
                if veins and veins((u, v), f, d):
                    P.decals.append((c, (0, 0, -1), glow))
                    P.decals.append((c, (0, 0, 1), glow))
    for k, (a, b) in enumerate(zip(tips, tips[1:])):
        fan(W, a, b, scallop, k)
    fan(E, W, tips[-1], 0.0, 50)
    fan(E, tips[-1], root, scallop * 0.8, 51)
    fan(E, root, (0, 0), 0.0, 52)
    at = lambda p, dz=0.0: (p[0], p[1], z_at(p[0]) + dz)
    P.tube([(0, 0, 0), at((E[0] * 0.5, E[1] * 0.5 + 0.4)), at(E)], r * 1.35, r, mats[0], (2.6, 4.0), rings=3)
    P.tube([at(E), at(((E[0] + W[0]) / 2, (E[1] + W[1]) / 2 + 0.5)), at(W)], r, r * 0.85, mats[0], (2.8, 4.2), rings=3)
    for tip in tips:
        mid = ((W[0] + tip[0]) / 2 + 0.06 * (tip[1] - W[1]) * -1, (W[1] + tip[1]) / 2 + 0.06 * (tip[0] - W[0]))
        P.tube([at(W), at(mid, billow * 0.2), at(tip)], r * 0.62, 0.28, mats[0], (2.6, 5.0), rings=4, ring_depth=0.8)
    P.blob(at(W), r * 1.15, mats[0], 3.8)
    P.blob(at(E), r * 1.1, mats[0], 3.4)
    if claw:
        P.tube([at(W), at((W[0] - 0.4, W[1] + 1.6), -0.6), at((W[0] - 1.6, W[1] + 3.0), -1.8)], r * 0.8, 0.2, claw, (2.0, 6.0))
    P.decals = [d for d in P.decals if d[0] in P.cells and P.cells[d[0]][0] in mats[1:]]
    P.creases = [((0, 0, 0), None), (at(E), at(tips[-1])), (at(W), at(tips[-1])), (at(W), at(tips[1]))]   # where it folds: shoulder, elbow, wrist, first finger
    return P


def pair(P, at, yaw, pitch=0.0, lean=0.0, w=0.055, swing=0.09, base=BODY, k=1.0):
    """The two wings on the body: moves that sway about their own shoulder."""
    out = []
    for s in (1, -1):
        M = base @ T(at[0] * s, at[1], at[2]) @ R(1, -yaw * s) @ R(2, lean * s) @ R(0, pitch) @ Sc(k)
        Q = P if s > 0 else P.mirrored(P.name + '_l')
        if s < 0 and hasattr(P, 'creases'):
            Q.creases = [tuple(p and (-p[0], *p[1:]) for p in c) for c in P.creases]
        out.append((Q, M, 'y', w * s, swing))
    return out


def ring(P, rad, arcs, thick=4, mat='bone', z=0.1, lvl=3.2):
    """A hoop in the plane of the back, thinner at the ends of each piece."""
    for a0, a1 in arcs:
        whole = a1 - a0 >= 360
        step = 28.0 / rad
        for n in range(int((a1 - a0) / step) + 1):
            a = a0 + n * step
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            e = 99 if whole else min(a - a0, a1 - a)
            for k in range(thick if e > 12 else max(1, thick - 1) if e > 6 else 1):
                r = rad + (k - (thick - 1) / 2) * V
                P.put(P.cell((r * c, r * s, z)), mat, lvl + 1.5 * s + 0.6 * (k - (thick - 1) / 2), 'out')


def polar(r, a, z=0.0):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)


def bed(parts, dark):
    """A dark cell under every light that would fall on the clothes: light adds up in game and would tint them."""
    for P in parts:
        best = {}
        for c, d, lv in P.decals:
            if c not in P.cells and not P.inside(c):
                continue
            best[(c, d)] = max(lv, best.get((c, d), 0))
        P.decals = [(c, d, lv) for (c, d), lv in best.items()]
    return dark


def placed(P, M, ramps, glow):
    DV, out = look.DV, []
    for qs, g in ((DV.quads(P.faces('hug', ramps)), False), (DV.quads(P.faces('out', ramps)), False), (DV.quads(P.glow_faces(glow), look.PUSH), True)):
        for corners, d, col in qs:
            out.append(([tuple((M @ np.array([*c, 1.0]))[:3]) for c in corners], tuple(M[:3, :3] @ np.array(d, float) / np.cbrt(np.linalg.det(M[:3, :3]))), col, g))
    return out


def moving(form, ramps, glow):
    return [(placed(P, M, ramps, glow), tuple(float(v) for v in M[:3, 3]), ax, w, swing) for P, M, ax, w, swing in form['moves']]


def shot(form, ramps, glow, extras=()):
    """Everything standing still, for a preview."""
    full = look.DP.mannequin
    if form['skin'] != 1:
        look.DP.mannequin = lambda bone, half: [] if form['skin'] == 0 or bone.startswith('leg') else full(bone, half)
    q = look.scene(form['parts'], ramps, glow, form['tail'], extras=extras) if form['parts'] or form['skin'] else []
    look.DP.mannequin = full
    return q + [f for m in moving(form, ramps, glow) for f in m[0]] + (fire.frames(form['fire'])[3] if form.get('fire') else [])


def quick(quads, yaw, pitch, size, scale, centre):
    """look.DP.render for drafts: far faces first instead of a depth buffer."""
    C = (R(0, math.radians(pitch)) @ R(1, math.radians(yaw)))[:3, :3]
    W, H = size
    im = Image.new('RGB', size, (34, 36, 44))
    n = np.array([q[1] for q in quads], float) @ C.T
    pts = (np.array([q[0] for q in quads], float) - np.array(centre, float)) @ C.T
    glow = np.array([bool(q[3]) for q in quads])
    light = np.array((-0.45, 0.75, 0.5))
    light /= np.linalg.norm(light)
    sh = np.where(glow, 1.0, 0.5 + 0.5 * np.maximum(0, n @ light) ** 0.8)[:, None]
    col = np.minimum(255, np.array([q[2][:3] for q in quads], float) * sh).astype(int)
    xy = np.stack([W / 2 + pts[..., 0] * scale, H / 2 - pts[..., 1] * scale], -1)
    depth = pts[..., 2].mean(1) + glow * 0.12
    d = look.ImageDraw.Draw(im)
    for i in np.argsort(depth):
        if n[i, 2] > 0.02:
            d.polygon([tuple(p) for p in xy[i]], fill=tuple(col[i]))
    return im


def _one(job):
    mod, t, view = job
    m = __import__(mod)
    f = m.form(t)
    q = shot(f, m.RAMPS, m.GLOW, getattr(m, 'EXTRAS', ()))
    ys = [p[1] for w, *_ in q for p in w]
    rs = max(math.hypot(p[0], p[2]) for w, *_ in q for p in w)
    out = {}
    for vn, yaw, pitch in view:
        sz = (560, 620)
        s = min(560 / (rs * 2.05), 600 / (max(ys) - min(0, min(ys)) + 4))
        im = quick(q, yaw, pitch, sz, s, centre=(0, (max(ys) + min(0, min(ys))) / 2, 0))
        if vn.startswith('busto'):                                       # close on the face
            im = quick(q, yaw, pitch, sz, 21 if t != 'M' else 9, centre=getattr(m, 'FACE', {}).get(t, (0, 27, -2)))
        look.ImageDraw.Draw(im).text((10, 8), '%s  %s   Tier %s   %d faces' % (t, m.NAMES[t], ERAS[t], len(q)), fill=(230, 220, 200), font=FONT)
        out[vn] = im
    return out


def sheets(mod, out, stages=STAGES, views=(('frente', 205, 10), ('costas', 30, 14), ('lado', 270, 6), ('busto', 205, 8), ('busto2', 240, 8))):
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(min(7, len(stages))) as ex:
        got = list(ex.map(_one, [(mod, t, views) for t in stages]))
    for vn, *_ in views:
        cols = min(4, len(got))
        rows = -(-len(got) // cols)
        im = Image.new('RGB', (560 * cols, 620 * rows), (24, 26, 32))
        for i, g in enumerate(got):
            im.paste(g[vn], (560 * (i % cols), 620 * (i // cols)))
        im.save(os.path.join(out, '%s_%s.png' % (mod, vn)))


def cli(mod):
    st = [int(c) if c.isdigit() else c for c in sys.argv[2]] if len(sys.argv) > 2 else STAGES
    sheets(mod, sys.argv[1], st)
