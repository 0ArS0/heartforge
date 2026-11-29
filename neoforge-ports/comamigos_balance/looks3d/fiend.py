"""Fiend, blood of the abyss: charred, cracked hide with fire in the cracks, ram's horns, a cage of bone over the
chest, hooves and a whip tail with a barbed spade. Stages 0-3; the Infusão only changes how bright the fire is.
usage: python fiend.py <mod assets dir | -> [preview dir]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vox2 import P2, band, sym, mx, hx, vnoise, rnd, V  # noqa: E402
import look  # noqa: E402

RAMPS = {
    'ash': [hx(c) for c in ('#0d0a0b', '#171112', '#231819', '#312122', '#432d2c', '#5a3d3a', '#75524c')],
    'crim': [hx(c) for c in ('#1f0507', '#33080b', '#4c0d10', '#681416', '#871d1c', '#a62a24', '#c33f30')],
    'bone': [hx(c) for c in ('#2e261f', '#4a3f33', '#6b5d4a', '#8f7f66', '#b3a387', '#d3c6aa', '#ece3cd')],
    'hhorn': [hx(c) for c in ('#0c0809', '#160d0e', '#231314', '#351a19', '#4d221d', '#6e2c20', '#963a22')],
    'ember': [hx(c) for c in ('#5a0e08', '#8a1608', '#c0260a', '#e84a0e', '#ff7a1a', '#ffab36', '#ffd870')],
}
GLOW = [hx(c) for c in ('#a01208', '#e02a0c', '#ff5a18', '#ffb040')]


def hide(seed):
    def f(p, r):
        n = vnoise(p[0] / 2.8 + 1.7, p[1] / 2.8, p[2] / 2.8 + 4.2, 60 + seed) * 0.75 + r * 0.25
        return 'ash' if n < 0.6 else 'crim'
    return f


def heat_fn(t, hot=None):
    """Fire in the cracks: nothing before stage 2, a few at 2, most at 3 (hot(p) -> bonus near a furnace)."""
    def f(p):
        if t < 2:
            return 0
        n = rnd('ht', round(p[0] * 2), round(p[1] * 2), round(p[2] * 2)) * 0.5 + vnoise(p[0] / 3, p[1] / 3, p[2] / 3, 77) * 0.5
        h = hot(p) if hot else 0.0
        if t == 2:
            return 1 if n + h > 0.72 else 0
        return 3 if n + h > 1.0 else 2 if n + h > 0.76 else 1 if n + h > 0.6 else 0
    return f


HORN = {
    0: ([(3.8, 2.6, -0.6), (4.9, 3.6, -0.8), (5.2, 4.8, -1.2)], 0.8, 0.3, 0),
    1: ([(3.8, 2.6, -0.4), (5.2, 3.6, -0.4), (5.9, 5.4, -0.8), (5.5, 7.0, -1.6)], 1.0, 0.3, 3),
    2: ([(3.8, 2.6, -0.2), (5.6, 3.4, 0.0), (6.6, 5.4, -0.4), (6.4, 7.6, -1.6), (5.4, 9.0, -3.0)], 1.25, 0.3, 5),
    3: ([(3.8, 2.6, 0.0), (5.9, 3.3, 0.4), (7.2, 5.6, 0.0), (7.2, 8.4, -1.4), (6.0, 10.4, -3.2), (4.6, 11.2, -4.6)], 1.45, 0.3, 7),
}


def head(t):
    P = P2('head', (4, 4, 4))

    def m(x, y, z):
        ax, v = abs(x), 0.0
        if ax > 3.9:
            v = max(v, band(y, 0.5, 4, 1) * band(z, -2.5, 2.5, 1.2))
            if t >= 1:
                v = max(v, band(y, -2.5, 4) * band(z, -3, 4, 1.2))
            if t >= 2:
                v = max(v, band(z, -3.2, 4, 0.8))
        if z > 3.9:
            if t >= 1:
                v = max(v, band(y, 0, 4, 1.2))
            if t >= 2:
                v = 1.0
        if y > 3.9:
            v = max(v, band(ax, 2.2, 4, 0.8) * band(z, -2.5, 2, 1.0))
            if t >= 1:
                v = max(v, band(z, 0.5, 4, 1.2))
            if t >= 2:
                v = max(v, band(z, -2.2, 4, 1.0))
            if t >= 3:
                v = 1.0
        if z < -3.9:
            if t >= 2:
                v = max(v, band(y, 2.6, 4, 0.5))
            if t >= 3:
                v = max(v, band(y, -4, -2.6, 0.4) * band(ax, 1.8, 4, 0.6), band(y, -3.4, -1.4, 0.4) * band(ax, 3.0, 4, 0.4))
        return v * (0.75 + 0.5 * vnoise(x / 2.0 + 3, y / 2.0, z / 2.0, 61))

    P.crust(m, hide(1), heat=heat_fn(t, lambda p: 0.25 if p[1] > 2.5 else 0.0), seed=1, fill='ash')
    P.fill_edges()

    pts, r0, r1, rings = HORN[t]
    sym(lambda s: P.tube(mx(pts, s), r0, r1, 'hhorn', (1.0, 5.6), rings=rings, rpow=0.8, ring_depth=1.0))
    if t == 3:                                                           # the points burn
        sym(lambda s: P.tube(mx(pts[-2:], s), 0.5, 0.3, 'ember', (0.0, 3.6)))
        sym(lambda s: P.tube(mx([(1.7, 4.0, -3.0), (2.0, 5.6, -3.5)], s), 0.5, 0.2, 'hhorn', (2.0, 6.0)))
        P.tube([(0, 4.0, -3.2), (0, 5.4, -3.6), (0, 6.6, -3.4)], 0.55, 0.2, 'hhorn', (2.0, 6.0))
    if t >= 1:                                                           # heavy brow; pointed ears
        def brow(s):
            x0, x1 = (0.5, 4.5) if s > 0 else (-4.5, -0.5)
            P.box(x0, 1.0, -4.5, x1, 2.0, -4.0, 'ash', 3.0, 'hug')
            if t >= 2:
                x0, x1 = (2.0, 4.5) if s > 0 else (-4.5, -2.0)
                P.box(x0, 1.5, -5.0, x1, 2.5, -4.0, 'ash', 4.0, 'hug')
            P.plate((4.0 * s, 0.8, 0.2), (4.0 * s, -1.0, 0.6), ((5.6 + 0.4 * t) * s, 1.4 + 0.3 * t, 1.6), 0.9, 'crim', (2.0, 5.0))
        sym(brow)
    if t >= 2:                                                           # fangs, a spur of bone on the chin
        sym(lambda s: P.box(1.0 if s > 0 else -1.5, -3.5, -4.5, 1.5 if s > 0 else -1.0, -2.5, -4.0, 'bone', 5.0, 'hug'))
        P.tube([(0, -3.8, -4.0), (0, -4.8 - 0.4 * (t - 2), -4.6)], 0.5, 0.2, 'bone', (3.0, 6.0), layer='hug')
        sym(lambda s: P.tube(mx([(4.0, -2.6, -1.0), (4.9, -3.2, -1.6 - 0.5 * (t - 2))], s), 0.55, 0.2, 'bone', (3.0, 6.0)))
    lv = min(3, t + 1)
    P.glow_skin('f', 1, -1, 3, 0, lv)
    P.glow_skin('f', -3, -1, -1, 0, lv)
    if t == 3:
        P.glow_where(lambda p, d, mat: 2 if (mat == 'hhorn' and 3.0 <= p[1] < 3.5 and abs(p[0]) > 4.6) else 0)
    return P


def body(t):
    P = P2('body', (4, 6, 2))

    def m(x, y, z):
        ax, v = abs(x), 0.0
        if z > 1.9:
            v = max(v, band(y, 3.5, 6) * band(ax, 0, 3, 1))
            if t >= 1:
                v = max(v, band(y, 1, 6, 1.2), band(ax, 0, 1.4, 0.8))
            if t >= 2:
                v = 1.0
        if z < -1.9:
            v = max(v, band(y, 4.4, 6, 0.6) * band(ax, 2.4, 4, 0.6))
            if t >= 1:
                v = max(v, band(y, 2.5, 6) * band(ax, 2.0, 4, 0.8))
            if t >= 2:
                v = max(v, band(ax, 2.6, 4, 0.5) * band(y, -2, 6, 1.2), band(y, -6, -3.5, 0.8))
            if t >= 3:
                v = 1.0
        if ax > 3.9:
            if t >= 1:
                v = max(v, band(y, 1, 5, 1.2))
            if t >= 2:
                v = 1.0
        if y > 5.9 and t >= 1:
            v = max(v, band(ax, 1.8, 4, 0.6))
        return v * (0.75 + 0.5 * vnoise(x / 2.0, y / 2.0 + 5, z / 2.0, 62))

    hot = (lambda p: 0.55 * max(0.0, 1 - math.dist(p, (0, 2.5, -2)) / 5.5))
    P.crust(m, hide(2), heat=heat_fn(t, hot), seed=2, fill='ash')
    if t >= 2:                                                           # a cage of bone grown over the chest
        ribs = [4.4, 2.9, 1.4] if t == 2 else [4.4, 2.9, 1.4, -0.1, -1.6]
        for c in [c for c in P.cells if c[2] < -4 and abs((c[0] + 0.5) * V) < 3.2 and ribs[-1] - 1.2 < (c[1] + 0.5) * V < 5.6]:
            del P.cells[c]
        P.decals = [dc for dc in P.decals if not (dc[1] == (0, 0, -1) and abs((dc[0][0] + 0.5) * V) < 3.2
                                                  and ribs[-1] - 1.2 < (dc[0][1] + 0.5) * V < 5.6)]
        P.box(-0.5, ribs[-1] - 0.9, -3.0, 0.5, 5.4, -2.0, 'bone', 4.0, 'hug')                 # breastbone
        for k, y in enumerate(ribs):
            w = 3.5 - 0.25 * k
            for s in (1, -1):
                x0, x1 = (0.5, w - 1.0) if s > 0 else (-(w - 1.0), -0.5)
                P.box(x0, y - 0.5, -3.0, x1, y + 0.5, -2.0, 'bone', 4.4 - 0.15 * k, 'hug')
                x0, x1 = (w - 1.0, w) if s > 0 else (-w, -(w - 1.0))
                P.box(x0, y - 1.0, -2.5, x1, y, -2.0, 'bone', 3.2, 'hug')
        for k in range(len(ribs)):                                       # the furnace behind the ribs
            y0 = ribs[k] - 1.0 if k < len(ribs) - 1 else None
            if y0 is None:
                continue
            lv = 3 if (t == 3 and k < 3) else 2 if t == 3 else 1
            w = 2.5 - 0.25 * k
            P.glow_skin('f', 0.5, y0, w, y0 + 0.5, lv)
            P.glow_skin('f', -w, y0, -0.5, y0 + 0.5, lv)
    P.fill_edges()

    spikes = {1: [(4.0, 0.8), (1.5, 0.7), (-1.0, 0.6)],
              2: [(4.8, 1.5), (2.8, 1.7), (0.8, 1.6), (-1.2, 1.4), (-3.2, 1.2)],
              3: [(5.0, 2.2), (3.0, 2.6), (1.0, 2.4), (-1.0, 2.1), (-3.0, 1.8), (-4.8, 1.4)]}
    for y, ln in spikes.get(t, ()):                                      # vertebrae breaking the skin
        P.tube([(0, y, 2.0), (0, y + ln * 0.25, 2.0 + ln * 0.7), (0, y + ln * 0.7, 2.0 + ln)], 0.6, 0.2, 'bone', (2.5, 6.0))
    if t == 3:                                                           # a ragged collar of hide standing behind the neck
        sym(lambda s: P.plate((1.0 * s, 6.0, 2.2), (4.0 * s, 6.0, 2.2), (3.8 * s, 9.4, 3.2), 0.9, 'crim', (1.5, 5.0)))
        sym(lambda s: P.plate((0.2 * s, 6.0, 2.2), (2.4 * s, 6.0, 2.2), (1.4 * s, 8.4, 3.0), 0.9, 'ash', (2.0, 5.0)))
        sym(lambda s: P.tube(mx([(2.4, 3.4, 2.0), (3.2, 4.6, 3.4), (3.4, 6.2, 4.2)], s), 0.7, 0.2, 'bone', (2.5, 6.0)))
    return P


def arm(t):
    P = P2('arm', (2, 6, 2))

    def m(x, y, z):
        v = 0.0
        if x > 1.9:
            v = max(v, band(y, -5, -1.5) * band(z, -1.5, 1.5))
            if t >= 1:
                v = max(v, band(y, -6, -0.5), band(y, 3.5, 6))
            if t >= 2:
                v = 1.0
        if y > 5.9 and t >= 1:
            v = 1.0 if t >= 2 else max(v, band(x, -0.5, 2))
        if abs(z) > 1.9:
            if t >= 1:
                v = max(v, band(y, -6, -1.5) * band(x, -0.5, 2))
            if t >= 2:
                v = max(v, band(y, -6, 0), band(y, 3, 6))
            if t >= 3:
                v = 1.0
        if x < -1.9 and t >= 3:
            v = max(v, band(y, -6, -2))
        return v * (0.75 + 0.5 * vnoise(x / 2.0 + 11, y / 2.0, z / 2.0, 63))

    P.crust(m, hide(3), heat=heat_fn(t, lambda p: 0.2 if p[1] < -1 else 0.0), seed=3, fill='ash')
    P.fill_edges()
    # Talons: a dark knuckle on the edge of the hand, then a hooked claw of horn that pales to bone at the point. Three
    # fingers along the front edge, splayed, and a thumb on the inner side; longer and more hooked with every stage.
    L = (1.5, 2.2, 3.0, 3.9)[t]
    R0 = (0.4, 0.45, 0.5, 0.56)[t]
    for x, z, splay, k in ((-1.45, -1.3, -0.45, 0.9), (0.0, -1.5, 0.0, 1.0), (1.45, -1.3, 0.45, 0.9), (-1.55, 0.9, -0.5, 0.75)):
        l = L * k
        fwd = -1.0 if z < 0 else -0.35                                   # the thumb hooks less forward
        P.blob((x, -6.0, z), R0 + 0.2, 'ash', 2.2)
        root = [(x, -5.8, z), (x + splay * l * 0.35, -6.0 - l * 0.45, z + fwd * l * 0.42)]
        hook = [root[1], (x + splay * l * 0.5, -6.0 - l * 0.85, z + fwd * l * 0.5), (x + splay * l * 0.45, -6.0 - l * 1.08, z + fwd * l * 0.22)]
        P.tube(root, R0, R0 * 0.85, 'hhorn', (1.5, 4.0))
        P.tube(hook, R0 * 0.85, 0.12, 'bone', (1.5, 6.0))
    if t >= 2:                                                           # horn out of the shoulder, studs of bone down the forearm
        if t == 2:
            P.tube([(1.2, 6.0, 0.0), (2.2, 7.0, 0.0), (2.4, 8.0, -0.6)], 0.7, 0.2, 'bone', (2.5, 6.0))
        else:
            P.tube([(1.2, 6.0, 0.0), (2.8, 7.2, 0.2), (3.4, 9.0, -0.4), (2.8, 10.4, -1.4)], 0.9, 0.2, 'bone', (2.5, 6.0), rings=3)
            P.tube([(1.0, 6.0, 1.4), (1.8, 7.2, 2.0)], 0.5, 0.2, 'bone', (2.5, 6.0))
            P.tube([(1.0, 6.0, -1.4), (1.8, 7.0, -1.9)], 0.5, 0.2, 'bone', (2.5, 6.0))
        for y in ((-1.8, -3.4) if t == 2 else (-1.4, -2.9, -4.4)):
            P.tube([(2.0, y, 0.4), (3.1 + 0.3 * (t - 2), y + 0.5, 1.2)], 0.5, 0.2, 'bone', (2.5, 6.0))
    return P


def leg(t):
    P = P2('leg', (2, 6, 2))

    def m(x, y, z):
        v = 0.0
        if y < -4.4 and t >= 2:
            return 0.0                                                   # the hoof goes here
        if x > 1.9:
            if t >= 1:
                v = max(v, band(y, -6, -1))
            if t >= 2:
                v = max(v, band(y, -6, 2.5))
            if t >= 3:
                v = 1.0
        if abs(z) > 1.9:
            if t >= 2:
                v = max(v, band(y, -6, 0.8, 0.8))
            if t >= 3:
                v = max(v, band(y, -6, 4, 1.2))
        if x < -1.9 and t >= 3:
            v = max(v, band(y, -6, -1.5, 0.8))
        return v * (0.75 + 0.5 * vnoise(x / 2.0 + 17, y / 2.0, z / 2.0, 64))

    P.crust(m, hide(4), faces='fbrl', heat=heat_fn(t), seed=4, fill='ash')
    P.fill_edges()
    if t >= 2:                                                           # cloven hoof
        P.box(-2.5, -6.0, -2.5, 2.5, -4.5, 2.5, 'hhorn', 3.0, 'hug')
        P.box(-2.5, -6.0, -3.5, -0.25, -5.0, -2.5, 'hhorn', 4.0, 'hug')
        P.box(0.25, -6.0, -3.5, 2.5, -5.0, -2.5, 'hhorn', 4.0, 'hug')
        P.box(-2.0, -5.0, -3.0, -0.5, -4.5, -2.5, 'hhorn', 5.0, 'hug')
        P.box(0.5, -5.0, -3.0, 2.0, -4.5, -2.5, 'hhorn', 5.0, 'hug')
        P.tube([(0, -4.6, 2.2), (0, -4.0, 3.2 + 0.4 * (t - 2))], 0.5, 0.2, 'bone', (2.5, 6.0), layer='hug')
    elif t == 1:
        for x in (-1.2, 0.0, 1.2):
            P.tube([(x, -5.5, -2.0), (x, -5.9, -2.7)], 0.45, 0.2, 'hhorn', (2.0, 6.0), layer='hug')
    if t == 3:
        P.tube([(0, 0.6, -2.2), (0, 1.4, -3.0), (0, 2.6, -3.2)], 0.6, 0.2, 'bone', (2.5, 6.0))
    return P


TAIL = {0: 6, 1: 8, 2: 10, 3: 11}
TAIL_LEN = 2.8


def tail(t):
    n, segs = TAIL[t], []
    ra, rb = 1.15 + 0.08 * t, 0.42
    for k in range(n):
        P = P2('tail%d' % k, (0, 0, 0))
        r0, r1 = ra + (rb - ra) * k / n, ra + (rb - ra) * (k + 1) / n
        got = P.tube([(0, 0, -0.4), (0, 0, TAIL_LEN * 0.5), (0, 0, TAIL_LEN + 0.3)], r0, r1, 'crim', (3, 3))
        for c in got:
            x, y, z = P.centre(c)
            nse = vnoise(x / 1.6, (z + k * TAIL_LEN) / 2.4, y / 1.6, 65)
            ring = int(math.floor((z + 100) / V)) % 4 == 0
            P.cells[c] = ['ash' if (nse < 0.42 or y < -0.3 * r0) else 'crim', 3.0 + (1.4 * y / max(r0, 0.4)) - (1.2 if ring else 0.0), 'out']
        if k == n - 1:                                                   # the spade
            L = TAIL_LEN
            w, ln = (0.9, 1.4, 2.0, 2.7)[t], (1.6, 2.4, 3.2, 4.2)[t]
            P.plate((-w, 0, L + ln * 0.25), (w, 0, L + ln * 0.25), (0, 0, L + ln), 0.9, 'crim', (2.0, 5.5))
            P.plate((-w, 0, L + ln * 0.25), (w, 0, L + ln * 0.25), (0, 0, L - 0.4), 0.9, 'crim', (2.5, 3.5))
            if t >= 2:                                                   # barbs
                for s in (1, -1):
                    P.tube([(s * w * 0.8, 0, L + ln * 0.25), (s * (w + 0.9), 0, L - 0.2)], 0.4, 0.15, 'hhorn', (2.0, 6.0))
            if t == 3:
                P.glow_where(lambda p, d, mat: 2 if (d[1] != 0 and p[2] > L + 0.4 and abs(p[0]) < 0.5) else 0)
        segs.append(P)
    return segs


TAIL_ANIM = {'base': -0.55, 'curl': 0.05, 'curl_k': 0.0, 'lift': 0.55, 'sway': 1.6}


def tail_info(t):
    return {'segments': TAIL[t], 'length': TAIL_LEN, 'base': (0.0, -4.6, 1.6), 'anim': TAIL_ANIM}


def build(t):
    a, l = arm(t), leg(t)
    return {'head': head(t), 'body': body(t), 'arm_r': a, 'arm_l': a.mirrored('arm_l'), 'leg_r': l, 'leg_l': l.mirrored('leg_l'),
            'tail': tail(t)}


if __name__ == '__main__':
    builds = {str(t): build(t) for t in range(4)}
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        print(look.export_look(sys.argv[1], 'fiend', builds, RAMPS, GLOW, {str(t): tail_info(t) for t in range(4)}), 'models')
    if len(sys.argv) > 2:
        shots = [look.scene(builds[str(t)], RAMPS, GLOW, tail_info(t)) for t in range(4)]
        look.sheets(sys.argv[2], 'fiend', shots, ['0  base', '1  Evoluido', '2  Ascendido', '3  Apice'])
