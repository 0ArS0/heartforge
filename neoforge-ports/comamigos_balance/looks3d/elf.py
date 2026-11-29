"""Elfo, children of the moon and the bow: long ears (painted with the wearer's own skin), a silver circlet, leaf-mail,
vambraces, a quiver, and at the height of the line a crescent behind the head. Stages 0-3. The moonstones and runes
shine brighter at night (client.RaceLookClient).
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
GLOW = R('#3a78c8', '#6aa8ec', '#a6d2ff', '#e6f4ff')
EAR = {0: (5.2, 1.6, 1.8), 1: (5.7, 2.3, 2.5), 2: (6.2, 3.0, 3.2), 3: (6.7, 3.7, 3.9)}


def head(t):
    P = P2('head', (4, 4, 4))

    def ear(s):
        tx, ty, tz = EAR[t]
        P.plate((4.0 * s, 0.7, 0.0), (4.0 * s, -1.3, 0.6), (tx * s, ty, tz), 1.0, 'skin', (2.4, 3.8), layer='skin')
        P.plate((4.0 * s, 0.2, 0.2), (4.0 * s, -0.8, 0.5), ((tx - 0.9) * s, ty - 1.0, tz - 0.9), 1.0, 'skin', (1.6, 2.4), layer='skin')
        if t >= 1:                                                       # a cuff on the ear
            P.blob(((4.0 + (tx - 4.0) * 0.5) * s, 0.7 + (ty - 0.7) * 0.5 + 0.1, tz * 0.5 + 0.1), 0.5, 'gold' if t == 3 else 'silver', 4.5)
    sym(ear)
    if t >= 1:                                                           # the circlet
        P.box(-4.5, 2.0, -4.5, 4.5, 2.5, -4.0, 'silver', 4.2, 'hug')
        P.box(-4.5, 2.0, 4.0, 4.5, 2.5, 4.5, 'silver', 3.0, 'hug')
        sym(lambda s: P.box(4.0 if s > 0 else -4.5, 2.0, -4.5, 4.5 if s > 0 else -4.0, 2.5, 4.5, 'silver', 3.6, 'hug'))
        P.box(-1.0, 1.5, -4.5, 1.0, 2.0, -4.0, 'silver', 4.6, 'hug')      # dipping to a point over the brow
        P.box(-0.5, 1.0, -4.5, 0.5, 1.5, -4.0, 'silver', 5.0, 'hug')
        P.box(-0.5, 1.5, -5.0, 0.5, 2.5, -4.5, 'moon', 4.5, 'hug')        # moonstone
        P.glow_where(lambda p, d, mat: min(3, t) if (mat == 'moon' and d == (0, 0, -1) and p[2] < -4.5 and abs(p[0]) < 0.5) else 0)
    if t >= 2:                                                           # wings of silver sweeping back from the temples
        def wing(s):
            P.plate((4.3 * s, 2.3, -3.6), (4.3 * s, 2.3, -1.4), (5.0 * s, 4.6 + 0.8 * (t - 2), 1.2), 0.9, 'silver', (3.0, 6.0))
            if t == 3:
                P.plate((4.3 * s, 2.3, -1.8), (4.3 * s, 2.3, 0.4), (5.2 * s, 4.2, 3.2), 0.9, 'gold', (2.5, 5.5))
        sym(wing)
    if t == 3:                                                           # crescent on the brow; the moon rising behind the head
        P.box(-0.5, 2.5, -4.5, 0.5, 4.5, -4.0, 'silver', 5.0, 'hug')        # the tiara's peak, and two lesser ones
        P.box(-0.5, 3.0, -5.0, 0.5, 4.0, -4.5, 'moon', 5.0, 'hug')
        sym(lambda s: P.box(1.5 if s > 0 else -2.0, 2.5, -4.5, 2.0 if s > 0 else -1.5, 3.5, -4.0, 'silver', 4.6, 'hug'))
        sym(lambda s: P.box(3.0 if s > 0 else -3.5, 2.5, -4.5, 3.5 if s > 0 else -3.0, 3.0, -4.0, 'gold', 4.6, 'hug'))
        arc = [(5.6 * math.cos(math.radians(a)), 1.2 + 5.6 * math.sin(math.radians(a)), 5.4) for a in range(-25, 206, 23)]
        P.tube(arc, 0.48, 0.48, 'moon', (3.4, 5.2))
        for a in (-25, 205):                                             # the horns of the crescent taper off
            e = (5.6 * math.cos(math.radians(a)), 1.2 + 5.6 * math.sin(math.radians(a)), 5.4)
            P.tube([e, (e[0] * 1.02, e[1] - 1.4, 5.4)], 0.45, 0.15, 'moon', (4.0, 6.0))
        P.glow_where(lambda p, d, mat: (2 if p[2] > 5 else 3) if (mat == 'moon' and d[2] != 0 and (p[2] > 5 or (p[1] > 2.6 and d[2] < 0))) else 0)
    return P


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
        P.glow_where(lambda p, d, mat: min(3, t) if (mat == 'moon' and d == (0, 0, -1) and p[1] > 4 and p[2] < -3) else 0)
    if t >= 2:
        P.box(-4.5, -4.5, -2.5, 4.5, -3.5, 2.5, 'leather', 3.4, 'hug')
        P.box(-1.0, -4.5, -3.0, 1.0, -3.5, -2.5, 'silver', 4.6, 'hug')
    if t == 3:                                                           # a cloak of night down the back; the tree of the moon on the chest
        def cm(x, y, z):
            return band(y, -6, 4.6, 0.3) if z > 1.9 else 0.0
        P.hug(cm, 'cloak', faces='b', style='plate', cw=3, rh=24, stagger=False, lvl=3.0,
              thick=(lambda p, m_, r: 2 if p[1] < 0 else 1))
        P.box(-4.5, 4.5, 2.0, 4.5, 5.5, 3.0, 'cloak', 4.2, 'hug')
        sigil = {(0, y) for y in range(-2, 5)} | {(-1, 3), (1, 3), (-2, 4), (2, 4), (-1, 1), (1, 1), (-2, 2), (2, 2), (-1, -2), (1, -2)}
        P.glow_where(lambda p, d, mat: 2 if (d == (0, 0, -1) and p[2] < -2 and mat == 'leafg'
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
            P.glow_where(lambda p, dd, mat: 1 if (mat == 'moon' and p[1] > 6.5 and p[2] > 2.5) else 0)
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
        P.glow_where(lambda p, d, mat: 2 if (mat == 'silver' and d == (1, 0, 0) and abs(p[2]) < 0.5 and -4.9 < p[1] < -2.1
                                             and int(math.floor((p[1] + 6) / V)) % 3 != 0) else 0)
        P.glow_where(lambda p, d, mat: 1 if (mat == 'silver' and d == (1, 0, 0) and 0.5 <= abs(p[2]) < 1.0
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


def ears():
    """What the game uses: just the long ears (painted with the wearer's skin), the same at every stage."""
    P = P2('head', (4, 4, 4))
    tx, ty, tz = EAR[2]
    for s in (1, -1):
        P.plate((4.0 * s, 0.7, 0.0), (4.0 * s, -1.3, 0.6), (tx * s, ty, tz), 1.0, 'skin', (2.4, 3.8), layer='skin')
        P.plate((4.0 * s, 0.2, 0.2), (4.0 * s, -0.8, 0.5), ((tx - 0.9) * s, ty - 1.0, tz - 0.9), 1.0, 'skin', (1.6, 2.4), layer='skin')
    return {'head': P}


if __name__ == '__main__':
    builds = {str(t): ears() for t in range(4)}
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        print(look.export_look(sys.argv[1], 'elf', builds, RAMPS, GLOW), 'models')
    if len(sys.argv) > 2:
        shots = [look.scene(builds[str(t)], RAMPS, GLOW) for t in range(4)]
        look.sheets(sys.argv[2], 'elf', shots, ['0  base', '1  Evoluido', '2  Ascendido', '3  Apice'])
