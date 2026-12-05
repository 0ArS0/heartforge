"""Elfo, children of the moon and the bow. build(t) is a friend's sketch: long ears, a silver circlet, leaf-mail,
vambraces, a quiver, and at the height of the line a crescent behind the head and a cloak. The game uses game(t): no
clothes (they fight the armour) but the body changes by stage - ears, green eyes, glowing tattoos, leaf veins - and at
the height of the line the sketch's tiara comes back and the marks shine, more at night (client.RaceLookClient). The
eyes show over a helmet too. The cloak is a real cape that moves, from the Ascended stage (2) on, drawn by
client.ElfCloakClient with the textures of elf_cloak.py (its moon shines only at the height of the line).
usage: python elf.py <mod assets dir | -> [preview dir]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vox2 import P2, band, sym, mx, hx, vnoise, rnd, V  # noqa: E402
import look  # noqa: E402


def R(*cs):
    return [hx(c) for c in cs]


RAMPS = {
    'silver': R('#3a4250', '#566070', '#768296', '#98a6ba', '#b9c6d8', '#d6e0ee', '#f0f5fc'),
    'gold': R('#4a3a14', '#6e561c', '#947527', '#b99636', '#d6b750', '#ebd47a', '#f8ebb0'),
    'leafg': R('#10301c', '#184428', '#215a34', '#2c7242', '#3b8b52', '#52a568', '#74bf86'),
    'moon': R('#2c4a6e', '#3f6a96', '#5a8cbc', '#7eaed8', '#a8cdec', '#cfe5f7', '#eef8ff'),
    'cloak': R('#0b1524', '#101f36', '#162a48', '#1e375c', '#284672', '#345889', '#4570a4'),
    'leather': R('#2a180e', '#3c2314', '#52311c', '#6a4126', '#845433', '#9e6a43', '#b78257'),
    'shaft': R('#3d2f1c', '#524026', '#685231', '#7f653e', '#96794d', '#ac8e5f', '#c1a476'),
}
GLOW = R('#0b3a1c', '#2fa84f', '#6fe08a', '#c8ffd2',   # 1-3: the green of the eyes and the marks
         '#6aa8ec', '#a6d2ff', '#e6f4ff')              # 4-6: the moon (tiara)
GO = 3
EAR = {0: (5.2, 1.6, 1.8), 1: (5.7, 2.3, 2.5), 2: (6.2, 3.0, 3.2), 3: (6.7, 3.7, 3.9)}


def tiara(P, t, lay='out'):
    """The silver circlet (stage 1+), its wings (2+) and, at the height of the line, the crescent. lay: layer of the
    wings and the crescent ('out' in the sketch; the game uses 'hug', so a helmet hides the whole tiara)."""
    if t >= 1:                                                           # the circlet
        P.box(-4.5, 2.0, -4.5, 4.5, 2.5, -4.0, 'silver', 4.2, 'hug')
        P.box(-4.5, 2.0, 4.0, 4.5, 2.5, 4.5, 'silver', 3.0, 'hug')
        sym(lambda s: P.box(4.0 if s > 0 else -4.5, 2.0, -4.5, 4.5 if s > 0 else -4.0, 2.5, 4.5, 'silver', 3.6, 'hug'))
        P.box(-1.0, 1.5, -4.5, 1.0, 2.0, -4.0, 'silver', 4.6, 'hug')      # dipping to a point over the brow
        P.box(-0.5, 1.0, -4.5, 0.5, 1.5, -4.0, 'silver', 5.0, 'hug')
        P.box(-0.5, 1.5, -5.0, 0.5, 2.5, -4.5, 'moon', 4.5, 'hug')        # moonstone
        P.glow_where(lambda p, d, mat: GO + min(3, t) if (mat == 'moon' and d == (0, 0, -1) and p[2] < -4.5 and abs(p[0]) < 0.5) else 0)
    if t >= 2:                                                           # wings of silver sweeping back from the temples
        def wing(s):
            P.plate((4.3 * s, 2.3, -3.6), (4.3 * s, 2.3, -1.4), (5.0 * s, 4.6 + 0.8 * (t - 2), 1.2), 0.9, 'silver', (3.0, 6.0), layer=lay)
            if t == 3:
                P.plate((4.3 * s, 2.3, -1.8), (4.3 * s, 2.3, 0.4), (5.2 * s, 4.2, 3.2), 0.9, 'gold', (2.5, 5.5), layer=lay)
        sym(wing)
    if t == 3:                                                           # crescent on the brow; the moon rising behind the head
        P.box(-0.5, 2.5, -4.5, 0.5, 4.5, -4.0, 'silver', 5.0, 'hug')        # the tiara's peak, and two lesser ones
        P.box(-0.5, 3.0, -5.0, 0.5, 4.0, -4.5, 'moon', 5.0, 'hug')
        sym(lambda s: P.box(1.5 if s > 0 else -2.0, 2.5, -4.5, 2.0 if s > 0 else -1.5, 3.5, -4.0, 'silver', 4.6, 'hug'))
        sym(lambda s: P.box(3.0 if s > 0 else -3.5, 2.5, -4.5, 3.5 if s > 0 else -3.0, 3.0, -4.0, 'gold', 4.6, 'hug'))
        arc = [(5.6 * math.cos(math.radians(a)), 1.2 + 5.6 * math.sin(math.radians(a)), 5.4) for a in range(-25, 206, 23)]
        P.tube(arc, 0.48, 0.48, 'moon', (3.4, 5.2), layer=lay)
        for a in (-25, 205):                                             # the horns of the crescent taper off
            e = (5.6 * math.cos(math.radians(a)), 1.2 + 5.6 * math.sin(math.radians(a)), 5.4)
            P.tube([e, (e[0] * 1.02, e[1] - 1.4, 5.4)], 0.45, 0.15, 'moon', (4.0, 6.0), layer=lay)
        P.glow_where(lambda p, d, mat: GO + (2 if p[2] > 5 else 3) if (mat == 'moon' and d[2] != 0 and (p[2] > 5 or (p[1] > 2.6 and d[2] < 0))) else 0)


def head(t):
    P = P2('head', (4, 4, 4))

    def ear(s):
        tx, ty, tz = EAR[t]
        P.plate((4.0 * s, 0.7, 0.0), (4.0 * s, -1.3, 0.6), (tx * s, ty, tz), 1.0, 'skin', (2.4, 3.8), layer='skin')
        P.plate((4.0 * s, 0.2, 0.2), (4.0 * s, -0.8, 0.5), ((tx - 0.9) * s, ty - 1.0, tz - 0.9), 1.0, 'skin', (1.6, 2.4), layer='skin')
        if t >= 1:                                                       # a cuff on the ear
            P.blob(((4.0 + (tx - 4.0) * 0.5) * s, 0.7 + (ty - 0.7) * 0.5 + 0.1, tz * 0.5 + 0.1), 0.5, 'gold' if t == 3 else 'silver', 4.5)
    sym(ear)
    tiara(P, t)
    return P


def cloak(P):
    """A cloak of night down the back, with its collar (all of it lies on the skin: a chestplate hides it)."""
    def cm(x, y, z):
        return band(y, -6, 4.6, 0.3) if z > 1.9 else 0.0
    P.hug(cm, 'cloak', faces='b', style='plate', cw=3, rh=24, stagger=False, lvl=3.0,
          thick=(lambda p, m_, r: 2 if p[1] < 0 else 1))
    P.box(-4.5, 4.5, 2.0, 4.5, 5.5, 3.0, 'cloak', 4.2, 'hug')


def leafmat(p, m, r):
    n = vnoise(p[0] / 2.6, p[1] / 2.6, p[2] / 2.6, 90) * 0.6 + r * 0.4
    return 'leafg'


def body(t):
    P = P2('body', (4, 6, 2))
    if t >= 2:                                                           # leaf-mail
        y0 = 1.8 if t == 2 else -3.4

        def m(x, y, z):
            if abs(z) > 1.9 or abs(x) > 3.9:
                return band(y, y0, 6, 0.4)
            return 1.0 if y > 5.9 else 0.0
        P.hug(m, leafmat, faces='fbrlt', lvl=3.2)
        for c in [c for c in P.cells if abs((c[1] + 0.5) * V - (y0 - 0.1)) < 0.6]:   # hem in gold
            P.cells[c][0] = 'gold'
    if t >= 1:                                                           # brooch at the throat; belt
        P.box(-1.0, 4.5, -3.0, 1.0, 5.5, -2.5, 'gold', 4.4, 'hug')
        P.box(-0.5, 4.5, -3.5, 0.5, 5.5, -3.0, 'moon', 4.6, 'hug')
        sym(lambda s: P.plate((0.8 * s, 5.4, -2.7), (0.8 * s, 4.6, -2.7), (2.8 * s, 5.6, -2.7), 0.9, 'leafg', (3.0, 5.5), layer='hug'))
        P.glow_where(lambda p, d, mat: GO + min(3, t) if (mat == 'moon' and d == (0, 0, -1) and p[1] > 4 and p[2] < -3) else 0)
    if t >= 2:
        P.box(-4.5, -4.5, -2.5, 4.5, -3.5, 2.5, 'leather', 3.4, 'hug')
        P.box(-1.0, -4.5, -3.0, 1.0, -3.5, -2.5, 'silver', 4.6, 'hug')
    if t == 3:                                                           # a cloak of night down the back; the tree of the moon on the chest
        cloak(P)
        sigil = {(0, y) for y in range(-2, 5)} | {(-1, 3), (1, 3), (-2, 4), (2, 4), (-1, 1), (1, 1), (-2, 2), (2, 2), (-1, -2), (1, -2)}
        P.glow_where(lambda p, d, mat: GO + 2 if (d == (0, 0, -1) and p[2] < -2 and mat == 'leafg'
                                             and (int(math.floor(p[0] / V)), int(math.floor((p[1] - 0.5) / V))) in sigil) else 0)
    if t >= 1:                                                           # quiver across the back, arrows over the right shoulder
        a, b = (-2.6, -2.2, 3.0 + (0.6 if t == 3 else 0)), (1.6, 5.6, 3.3 + (0.6 if t == 3 else 0))
        P.tube([a, b], 1.15, 1.05, 'leather', (2.4, 4.4), rpow=1.0)
        d = [(b[i] - a[i]) for i in range(3)]
        ln = math.sqrt(sum(v * v for v in d))
        d = [v / ln for v in d]
        P.tube([tuple(b[i] - d[i] * 0.4 for i in range(3)), tuple(b[i] + d[i] * 0.3 for i in range(3))], 1.35, 1.35, 'gold' if t >= 2 else 'leather', (4.0, 5.0))
        for k, (ox, oz) in enumerate([(-0.5, -0.3), (0.5, 0.0), (0.0, 0.5)][:1 + t]):
            top = (b[0] + d[0] * (2.2 + 0.4 * k) + ox, b[1] + d[1] * (2.2 + 0.4 * k), b[2] + oz)
            P.tube([(b[0] + ox, b[1], b[2] + oz), top], 0.3, 0.3, 'shaft', (3.0, 5.0))
            P.blob(top, (0.55, 0.9, 0.55), 'moon' if t == 3 else 'silver', 4.2)
        if t == 3:
            P.glow_where(lambda p, dd, mat: GO + 1 if (mat == 'moon' and p[1] > 6.5 and p[2] > 2.5) else 0)
    return P


def arm(t):
    P = P2('arm', (2, 6, 2))
    if t >= 1:                                                           # band at the wrist, then a full vambrace
        if t == 1:
            P.box(-2.5, -4.5, -2.5, 2.5, -3.5, 2.5, 'silver', 3.8, 'hug')
        else:
            def m(x, y, z):
                return band(y, -5.6, -1.4, 0.3)
            P.hug(m, 'silver', faces='fbrl', style='plate', cw=2, rh=9, stagger=False, lvl=3.8)
            P.fill_edges()
            for c in [c for c in P.cells if (c[1] + 0.5) * V > -1.9 or (c[1] + 0.5) * V < -5.1]:
                P.cells[c][0] = 'gold'
            P.plate((2.5, -1.4, -1.2), (2.5, -1.4, 1.2), (2.9, 0.4 + 0.5 * (t - 2), 0.0), 0.9, 'silver', (3.5, 6.0), layer='hug')
    if t >= 2:                                                           # pauldron of overlapping leaves
        tiers = [(6.0, 3.4, 1.9), (5.0, 3.9, 1.6)] if t == 2 else [(6.4, 3.8, 2.1), (5.4, 4.4, 1.9), (4.3, 4.5, 1.6)]
        for k, (y, out, w) in enumerate(tiers):
            P.plate((0.2, y + 0.3, -w), (0.2, y + 0.3, w), (out, y - 1.2, 0.0), 1.0, 'leafg', (2.6 - 0.3 * k, 5.6), layer='out')
            P.tube([(0.4, y + 0.4, 0.0), (out, y - 1.1, 0.0)], 0.3, 0.2, 'gold', (3.0, 6.0))
    if t == 3:                                                           # runes down the vambrace
        P.glow_where(lambda p, d, mat: GO + 2 if (mat == 'silver' and d == (1, 0, 0) and abs(p[2]) < 0.5 and -4.9 < p[1] < -2.1
                                             and int(math.floor((p[1] + 6) / V)) % 3 != 0) else 0)
        P.glow_where(lambda p, d, mat: GO + 1 if (mat == 'silver' and d == (1, 0, 0) and 0.5 <= abs(p[2]) < 1.0
                                             and int(math.floor((p[1] + 6) / V)) % 3 == 1 and -4.9 < p[1] < -2.1) else 0)
    return P


def leg(t):
    P = P2('leg', (2, 6, 2))
    if t >= 2:                                                           # greaves; boot cuff
        def m(x, y, z):
            return band(y, -6.0, -0.9, 0.3)
        P.hug(m, 'silver', faces='fbrl', style='plate', cw=2, rh=10, stagger=False, lvl=3.8)
        P.fill_edges()
        for c in [c for c in P.cells if (c[1] + 0.5) * V > -1.5 or (c[1] + 0.5) * V < -5.5]:
            P.cells[c][0] = 'gold'
        P.plate((-1.6, -0.8, -2.4), (1.6, -0.8, -2.4), (0.0, 1.2 + 0.6 * (t - 2), -2.9), 0.9, 'silver' if t == 2 else 'leafg', (3.2, 6.0), layer='hug')
    if t >= 1:
        P.box(-2.5, -3.0, -2.5, 2.5, -2.5, 2.5, 'leather', 3.6, 'hug')
        if t == 3:
            P.box(-2.5, -2.5, -2.5, 2.5, -2.0, 2.5, 'gold', 4.2, 'hug')
    return P


def build(t):
    a, l = arm(t), leg(t)
    return {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l')}


# ------------------------------------------------------------------------------------------- what the game uses
# The owner's rule: no clothes before the height of the line, they fight the armour. The stages show on the body: the
# ears (all a full set of armour leaves to see), glowing eyes, glowing tattoos on the face, leaf veins on the arms and
# the throat. At the height of the line (3) the tiara of the sketch above comes back (a helmet hides it) and the marks
# shine, more at night (client.RaceLookClient). The eyes show over a helmet too. The cloak is a real cape from the
# Ascended stage (2) on: client.ElfCloakClient, textures from elf_cloak.py.
EAR_GAME = {0: (5.5, 2.1, 2.2), 1: (7.0, 3.7, 3.3), 2: (7.6, 4.2, 3.7), 3: (8.2, 4.7, 4.1)}
EAR_ROOT = {0: ((4.0, 0.7, 0.0), (4.0, -1.3, 0.6)), 1: ((4.0, 1.0, -0.2), (4.0, -1.6, 0.8))}   # 2 and 3 as 1
TIP = {1: 0.6, 2: 0.56, 3: 0.52}        # where the darkened tip starts, root (0) to point (1)
RAMPS['tip'] = R('#16241a', '#1d2f22', '#263c2b', '#2f4a35', '#3a5a40', '#476c4c', '#557e59')
RAMPS['paint'] = R('#0f3a1f', '#145028', '#1b6633', '#247d3f', '#30954c', '#40ad5d', '#58c473')
RAMPS['vein'] = R('#11281a', '#173522', '#1e432b', '#275235', '#326240', '#3f744d', '#4f875c')


def lerp(a, b, f):
    return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))


def flat(P, z, inside, mat, lvl, layer='hug', axis=2):
    """Paint one layer of voxels lying on a face: every cell of the plane at z (on that axis) whose centre (u, v) is
    inside(u, v). axis 2: the front or back (u, v = x, y); axis 0: a side (u, v = z, y)."""
    k = int(math.floor(z / V))
    for a in range(-18, 18):
        for j in range(-18, 18):
            u, v = (a + 0.5) * V, (j + 0.5) * V
            if inside(u, v):
                P.put((a, j, k) if axis == 2 else (k, j, a), mat, lvl, layer)


def leaf(a, b, w):
    """inside(u, v) for a leaf from a to b, w wide in the middle."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L

    def f(u, v):
        t_ = ((u - a[0]) * ux + (v - a[1]) * uy) / L
        return 0 <= t_ <= 1 and abs(-(u - a[0]) * uy + (v - a[1]) * ux) <= w * math.sin(math.pi * t_) ** 0.7 + 0.05
    return f


def line(pts, r=0.3):
    """inside(u, v) for a polyline about one voxel wide."""
    def f(u, v):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            t_ = max(0.0, min(1.0, ((u - x0) * dx + (v - y0) * dy) / (dx * dx + dy * dy)))
            if math.hypot(u - x0 - dx * t_, v - y0 - dy * t_) <= r:
                return True
        return False
    return f


def game_head(t):
    """The head and, apart, what still shows over a helmet: the darkened tips of the ears (they shine at night at 3),
    and the eyes again on the face of the helmet (O: a head 5 px across, as big as a helmet), drawn only over one."""
    P, E, O = P2('head', (4, 4, 4)), P2('head', (4, 4, 4)), P2('head', (5, 5, 5))
    tx, ty, tz = EAR_GAME[t]
    ra, rb = EAR_ROOT[min(1, t)]
    for s in (1, -1):
        a, b, tip = (ra[0] * s, ra[1], ra[2]), (rb[0] * s, rb[1], rb[2]), (tx * s, ty, tz)
        P.plate(a, b, tip, 1.0, 'skin', (2.4, 3.8), layer='skin')
        P.plate((4.0 * s, 0.2, 0.2), (4.0 * s, -0.8, 0.5), ((tx - 1.1) * s, ty - 1.2, tz - 1.0), 1.0, 'skin', (1.6, 2.4), layer='skin')
        if t >= 1:                                                       # the far part of the ear darkens
            m = lerp(a, b, 0.5)
            d = [tip[i] - m[i] for i in range(3)]
            dd = sum(v * v for v in d)
            for c in [c for c, v in P.cells.items() if v[2] == 'skin' and (c[0] + 0.5) * s > 0]:
                q = P.centre(c)
                if sum((q[i] - m[i]) * d[i] for i in range(3)) / dd >= TIP[t]:
                    lv = P.cells.pop(c)[1]
                    E.cells[c] = ['tip', lv + 0.8, 'out']
    if t >= 1:                                                           # glowing tattoos: under each eye, up to the temple
        for s in (1, -1):
            flat(P, -4.25, line([(1.1 * s, -1.25), (3.2 * s, -1.25), (4.1 * s, -0.4)], 0.26), 'paint', 3.4)
            flat(P, 4.25 * s, line([(-4.1, -0.4), (-2.6, 0.5)], 0.26), 'paint', 3.2, axis=0)
        flat(P, -4.25, line([(0.0, 0.9), (0.0, 2.1)], 0.26), 'paint', 3.4)              # and one between the brows
    if t >= 2:                                                           # they grow: brows, a leaf on each temple, the cheeks
        for s in (1, -1):
            flat(P, -4.25, line([(1.0 * s, 0.75), (3.0 * s, 0.75), (3.9 * s, 1.5)], 0.26), 'paint', 3.4)
            flat(P, 4.25 * s, leaf((-2.7, 0.6), (-0.9, 2.3), 0.5), 'paint', 3.2, axis=0)
            flat(P, -4.25, line([(2.3 * s, -1.75), (2.9 * s, -3.0)], 0.26), 'paint', 3.2)
    if t >= 3:                                                           # a leaf between the brows, and down the cheeks
        flat(P, -4.25, leaf((0.0, 0.8), (0.0, 2.8), 0.55), 'paint', 3.6)
        for s in (1, -1):
            flat(P, -4.25, leaf((2.9 * s, -3.0), (3.4 * s, -3.9), 0.35), 'paint', 3.2)
    if t >= 1:
        lv = {1: 1, 2: 2, 3: 2}[t]
        P.glow_where(lambda p, d, mat: lv if (mat == 'paint' and d[1] == 0 and (p[2] < -4 or abs(p[0]) > 4)) else 0)
        for Q in (P, O):
            Q.glow_skin('f', 1, -1, 3, 0, {1: 2, 2: 3, 3: 3}[t])       # green eyes, at the skin's usual height
            Q.glow_skin('f', -3, -1, -1, 0, {1: 2, 2: 3, 3: 3}[t])
    if t == 3:
        tiara(P, 3, 'hug')
        E.glow_where(lambda p, d, mat: 1 if mat == 'tip' else 0)
    return P, E, O


def game_body(t):
    P = P2('body', (4, 6, 2))
    if t >= 1:                                                           # a leaf vein down from the throat
        mat = 'vein' if t == 1 else 'gold'
        for s in (1, -1):                                                # a V from the shoulders, ending in a leaf
            flat(P, -2.25, line([(2.8 * s, 6.0), (0.0, 4.4)], 0.26), mat, 3.4)
        flat(P, -2.25, leaf((0.0, 4.6), (0.0, 2.4), 0.55), mat, 3.0)
    if t == 3:                       # the cloak is no longer painted here: it is a real cape that moves (client.ElfCloakClient)
        P.glow_where(lambda p, d, mat: 1 if (mat == 'gold' and d == (0, 0, -1)) else 0)
    return P


def game_arm(t):
    P = P2('arm', (2, 6, 2))
    if t >= 1:                                                           # a leaf vein down the outside of the arm
        mat = 'vein' if t == 1 else 'gold'
        flat(P, 2.25, line([(0.0, 4.0), (0.0, -4.5)], 0.26), mat, 3.4, axis=0)
        for y in ((2.0, -1.0) if t == 1 else (2.6, 0.6, -1.4)):
            for s in (1, -1):
                flat(P, 2.25, line([(0.0, y), (1.3 * s, y + 1.0)], 0.26), mat, 3.0, axis=0)
    if t == 3:
        P.glow_where(lambda p, d, mat: 1 if (mat == 'gold' and d[1] == 0) else 0)
    return P


def game(t):
    H, E, O = game_head(t)
    a = game_arm(t)
    parts = {'head': H, 'body': game_body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l')}
    if E.cells:
        parts['head@sempre'] = E
    if O.decals:
        parts['head@elmo'] = O
    return parts


def armoured(parts):
    """What a full set of armour leaves: the parts drawn over armour ('out', the wearer's skin) and the extras 'sempre'
    and 'elmo' (the eyes on the helmet)."""
    out = {}
    for k, P in parts.items():
        if k.endswith('@sempre') or k.endswith('@elmo'):
            out[k] = P
            continue
        Q = P2(P.name, P.half)
        Q.cells = {c: v for c, v in P.cells.items() if v[2] in ('out', 'skin')}
        out[k] = Q
    return out


if __name__ == '__main__':
    builds = {str(t): game(t) for t in range(4)}
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        print(look.export_look(sys.argv[1], 'elf', builds, RAMPS, GLOW), 'models')
    if len(sys.argv) > 2:
        names = ['0  base', '1  Evoluido', '2  Ascendido', '3  Apice']
        look.sheets(sys.argv[2], 'elf', [look.scene(builds[str(t)], RAMPS, GLOW, extras=('sempre',)) for t in range(4)], names)
        look.sheets(os.path.join(sys.argv[2], 'armadura'), 'elf',
                    [look.scene(armoured(builds[str(t)]), RAMPS, GLOW, extras=('sempre', 'elmo')) for t in range(4)], names)
