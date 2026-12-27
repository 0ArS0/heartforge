"""Default animations of the race forms, over the skeletons of rig.py. Plain data: the gallery plays and edits them, and
whatever is changed there is saved in this same shape, so that the game can read it later.
clips(kind) -> {name: {'label', 'dur' s, 'loop', 'v' px/s of ground, 'needs' a bone, 'desde' the first stage that knows it, 'keys': {bone: {channel: [[t 0..1, value], ...]}}}}
Channels: rx (limbs forward, body backward), ry (turn to his left), rz (his right side up), in degrees; px py pz in px; s size.
Between keys the curve is smooth and never goes past them. Loops close on themselves."""
import math


def W(a, m=0.0, ph=0.0, f=1):
    """A wave: m + a sin(2 pi (f t + ph)), keyed at its ends and middles."""
    return sorted([round(((k / 4 - ph) / f) % 1.0, 4), round(m + a * (0, 1, 0, -1)[k % 4], 3)] for k in range(4 * f))


def K(*pts):
    return [[round(t, 4), round(v, 3)] for t, v in pts]


def H(v):
    """Held all along."""
    return [[0, v]]


def at(keys, t, loop):
    """Value of a curve, straight between keys."""
    if loop:
        keys = [[keys[-1][0] - 1, keys[-1][1]], *keys, [keys[0][0] + 1, keys[0][1]]]
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * (t - a) / max(1e-9, b - a)
    return keys[-1][1]


# ---- wings. The beat is the one of Fantastic Wings (AnimatorAvian, by Pau101 and Fuzs, MIT): four bones, the outer ones late
def beat(i, t):
    """LiftMovement: (x, y) in degrees of the bone i at the part t of a cycle."""
    pos, time = min(abs(i - 1), 2) / 2, 2 * math.pi * t
    cycle = time - pos * 1.2
    x = (math.sin(cycle + math.pi / 2) - 1) / 2 * 16 + 8
    y = (math.sin(cycle) * 26 + 12) * (1 - pos * (min(math.sin(cycle + math.pi), 0) / 2 + 1) * math.sin(time))
    return x, y


FORE, HAND, TIP = ('asa2_d', 'asa2_e'), ('asa3_d', 'asa3_e'), ('asa4_d', 'asa4_e')
SHUT, OPEN = -20, 44                                                     # how far the shoulder goes back and forward: never through the back or the arms


TRAIL = {'tail0': 26, 'tail1': 11, 'tail2': 7}                              # also in LineageAnim.trail()


def flapping(c, size=1.0, steps=12, most=OPEN):
    """A full beat, for flight."""
    T = [k / steps for k in range(steps)]
    up = [size * (.56 * (beat(0, t)[1] + beat(1, t)[1])) + 10 for t in T]
    c.pair('asa_d', 'asa_e', ry=K(*((t, max(SHUT, min(most, v))) for t, v in zip(T, up))), rx=K(*((t, -.6 * beat(0, t)[0]) for t in T)))
    c.pair(*FORE, ry=K(*((t, size * .9 * beat(2, t)[1]) for t in T)))
    c.pair(*HAND, ry=K(*((t, size * .55 * beat(3, t)[1]) for t in T)))
    c.pair(*TIP, ry=K(*((t, size * .45 * beat(3, t)[1]) for t in T)))
    return c


def gliding(c):
    """GlideMovement: open, still, the tips a little up."""
    c.pair('asa_d', 'asa_e', ry=W(1.2, 25)); c.pair(*FORE, ry=W(1.0, -3, -.08)); c.pair(*HAND, ry=W(1.4, -6, -.16)); c.pair(*TIP, ry=W(1.8, -6, -.24))
    return c


def flex(c, fold=9, most=OPEN):
    """On the ground: what was asked of the wing as one piece runs down its four bones, each a little later. Opening is ry, never the plane
    of the back, or the wings would cross."""
    keys, loop = c.d['keys'], c.d['loop']
    base = keys.get('asa_d')
    if not base:
        return c
    ry, rz = base.get('ry', H(0)), base.get('rz', H(0))
    T = sorted({k[0] for k in ry} | {k[0] for k in rz} | (set() if loop else {0, 1}))
    v = [(t, max(SHUT - 6, min(most, at(ry, t, loop) + .6 * at(rz, t, loop)))) for t in T]
    keys['asa_d'], keys['asa_e'] = {}, {}
    c.pair('asa_d', 'asa_e', ry=K(*v), rz=K(*((t, max(-7, min(7, .2 * at(rz, t, loop)))) for t in T)))
    for names, k, lag in ((FORE, .35, .04), (HAND, .45, .08), (TIP, .5, .12)):
        late = [((t + lag) % 1 if loop else t if t in (0, 1) else min(.98, t + lag * .6), k * x + (fold if loop else 0)) for t, x in v]
        c.pair(*names, ry=K(*sorted(late)))
    return c


class Clip:
    def __init__(self, label, dur, loop=True, v=0):
        self.d = {'label': label, 'dur': dur, 'loop': loop, 'v': round(v, 1), 'keys': {}}

    def __call__(self, bone, **ch):
        self.d['keys'].setdefault(bone, {}).update({k: v if isinstance(v, list) else H(v) for k, v in ch.items()})
        return self

    def pair(self, right, left, shift=0.0, **ch):
        """The same on both sides: turned round for ry, rz and px; shift = part of the cycle the left side is behind."""
        self(right, **ch)
        out = {}
        for k, v in ch.items():
            v = v if isinstance(v, list) else H(v)
            s = -1 if k in ('ry', 'rz', 'px') else 1
            out[k] = sorted([round((t + shift) % 1.0, 4) if shift else t, s * x] for t, x in v)
        return self(left, **out)

    def chain(self, names, ch, a, ph=0.0, lag=0.08, grow=0.0, m=0.0, f=1):
        """A wave running down a tail."""
        for k, n in enumerate(names):
            self(n, **{ch: W(a * (1 + grow * k), m, ph - lag * k, f)})
        return self


# ------------------------------------------------------------------------------------------------ the worn forms
STYLE = {  # stride, arms, seconds a cycle, sway of the hips, arms away from the body, lean, strength of the blows
    'draconico': dict(L=32, A=24, dur=1.0, roll=3.0, out=7, lean=-5, hit=1.0),
    'demon': dict(L=30, A=20, dur=1.12, roll=5.0, out=11, lean=-2, hit=1.15),
    'ent': dict(L=21, A=13, dur=1.65, roll=7.0, out=8, lean=-3, hit=1.1),
    'elfo': dict(L=35, A=26, dur=0.86, roll=1.5, out=4, lean=-4, hit=0.9),
    'fallen': dict(L=27, A=15, dur=1.2, roll=4.0, out=6, lean=-9, hit=1.05)}
TAILS = ['tail%d' % k for k in range(11)]


def dagger(C, k=1.0):
    """The Primordial's dagger floats beside him, and goes where the blow goes. It points down at rest; rx 90 points it ahead."""
    for n, c in C.items():
        if c.d['loop']:
            c('adaga', py=W(1.1 * k, 0, .1), rx=W(3, {'andar': -10, 'correr': -24}.get(n, 0), .3), rz=W(3, 0, .2))
    C['bater']('adaga', rx=K((0, 0), (.22, 70), (.36, 92), (.62, 90), (1, 0)), pz=K((0, 0), (.22, 4 * k), (.42, -17 * k), (.62, -14 * k), (1, 0)), px=K((0, 0), (.42, -6 * k), (.62, -5 * k), (1, 0)))
    C['pesado']('adaga', rx=K((0, 0), (.36, 190), (.56, 70), (.74, 60), (1, 0)), py=K((0, 0), (.36, 13 * k), (.56, -4 * k), (.74, -4 * k), (1, 0)), pz=K((0, 0), (.36, 3 * k), (.56, -16 * k), (.74, -14 * k), (1, 0)))
    C['poder']('adaga', ry=K((0, 0), (.4, 360), (.8, 720), (1, 720)), py=K((0, 0), (.36, 12 * k), (.8, 12 * k), (1, 0)), s=K((0, 1), (.36, 1.5), (.8, 1.45), (1, 1)))
    C['dano']('adaga', rz=K((0, 0), (.25, 28), (1, 0)), px=K((0, 0), (.25, 3 * k), (1, 0)))
    return C


def coat(C):
    """The Relicário's folded wings hang from the shoulders: they trail behind the step, and give way before an arm drawn back."""
    move = lambda n, **ch: C[n].pair('casaco_d', 'casaco_e', **ch)
    move('parado', rx=W(1.4, -2, .2), rz=W(1.0, 1, .1)); move('andar', rx=W(2.5, -13, .1, 2), rz=W(2, 2, .2)); move('correr', rx=W(4, -36, .1, 2), rz=W(3, 4, .2))
    move('bater', rx=K((0, 0), (.24, -30), (.46, -22), (.7, -10), (1, 0)), rz=K((0, 0), (.25, 10), (.6, 4), (1, 0))); move('pesado', rx=K((0, 0), (.36, -22), (.6, -14), (.8, -16), (1, 0)), rz=K((0, 0), (.4, 14), (.6, 4), (1, 0)))
    move('poder', rz=K((0, 0), (.3, -3), (.45, 34), (.8, 30), (1, 0)), rx=K((0, 0), (.3, 2), (.45, -16), (.8, -14), (1, 0))); move('pular', rx=K((0, 0), (.14, -26), (.45, -20), (.7, -8), (1, 0)), rz=K((0, 0), (.45, 26), (.8, 6), (1, 0)))
    move('dano', rx=K((0, 0), (.3, -9), (1, 0)), rz=K((0, 0), (.3, 7), (1, 0)))
    return C


def human(race, floats=False):
    S = STYLE[race]
    L, A, D, roll, out, lean, hit = (S[k] for k in ('L', 'A', 'dur', 'roll', 'out', 'lean', 'hit'))
    C = {}

    def step(c, L, A, lean, bounce=1.0):
        low = 6 * (1 - math.cos(math.radians(L)))                        # the hips sink as the legs open, so the feet stay down
        if floats:
            c('raiz', rx=lean - 8, py=W(0.9, 2.2, 0, 1), rz=W(2.0, 0, .25))
        else:
            c('raiz', py=W(low * bounce, -low, .25, 2), rz=W(roll * 0.35, 0, 0))
            c.pair('leg_r', 'leg_l', .5, rx=W(L))
        c('body', rx=W(1.0, lean, .1, 2), ry=W(5 + roll * .4, 0, 0), rz=W(roll * .5, 0, .5))
        c.pair('arm_r', 'arm_l', .5, rx=W(A, 4 if not floats else -14, .5))
        c('arm_r', rz=W(1.5, out, .25)); c('arm_l', rz=W(1.5, -out, .25))
        c('head', rx=W(1.4, -lean * .8, .3, 2), ry=W(3 + roll * .3, 0, .5))
        c.chain(TAILS, 'ry', 4.5, .5, .07)
        return c
    c = C['parado'] = Clip('Parado', 4.0)
    c('raiz', py=W(.22, 0 if not floats else 2.2) if not floats else W(1.1, 2.4))
    c('body', rx=W(1.1, lean * .3, .1), ry=W(1.5, 0, .3))
    c.pair('arm_r', 'arm_l', rx=W(2.2, 0, .2), rz=W(1.4, out * .7, .05))
    c('head', rx=W(1.6, -lean * .2, .35), ry=K((0, 0), (.18, 9), (.38, 9), (.55, -6), (.8, -8)))
    c.pair('asa_d', 'asa_e', ry=W(3.5, -4), rz=W(3, 0, .15))
    c.chain(TAILS, 'ry', 3.2, 0, .06)
    c = C['andar'] = step(Clip('Andar', D, v=4 * 12 * math.sin(math.radians(L)) / D if not floats else 26), L, A, lean)
    c.pair('asa_d', 'asa_e', ry=W(3, -16, 0, 2), rz=W(3, -2, .1, 2))
    R = min(50, L * 1.45)
    c = C['correr'] = step(Clip('Correr', D * .62, v=4 * 12 * math.sin(math.radians(R)) / (D * .62) if not floats else 60), R, A * 2.1, lean - 11, .9)
    c.pair('asa_d', 'asa_e', ry=W(4, -28, 0, 2), rz=W(5, 2, .1, 2))
    c.chain(TAILS[1:], 'rx', 1.0, 0, .05, m=2.0)
    c = C['voar'] = Clip('Voar', 1.1, v=70)
    c('raiz', rx=W(3, -58, .1), py=W(2.6, 9, -.05))
    c('head', rx=W(3, 46, .3)); c('body', rx=W(3, 0, .3))
    c.pair('arm_r', 'arm_l', rx=W(4, -22, .2), rz=W(3, 12))
    c.pair('leg_r', 'leg_l', rx=W(5, -6, .4), rz=3)
    c.chain(TAILS, 'rx', 3.0, 0, .08, m=1.5)
    most = 28 if race == 'draconico' else OPEN                           # his arms are wider with scales
    c = flapping(c, most=most)
    c.d['needs'] = 'asa_d'
    c = C['planar'] = gliding(Clip('Planar', 3.2, v=110))
    c('raiz', rx=W(1.5, -66), py=W(.8, 9), rz=W(3, 0, .2)); c('head', rx=W(1.5, 52)); c.pair('arm_r', 'arm_l', rx=W(1.5, -30), rz=W(1, 9)); c.pair('leg_r', 'leg_l', rx=W(1.5, -4), rz=3)
    c.chain(TAILS, 'rx', 1.2, 0, .08, m=1.0); c.d['needs'] = 'asa_d'

    h = hit
    c = C['bater'] = Clip('Bater', .55 * (1.35 if race == 'ent' else 1.0), False)
    if race == 'elfo':                                                   # quick, from the side
        c('arm_r', rx=K((0, 0), (.22, 95), (.42, 70), (.6, 40), (1, 0)), rz=K((0, 0), (.22, 60), (.42, -45), (.6, -30), (1, 0)))
    elif race == 'fallen':                                               # the palm thrust forward
        c('arm_r', rx=K((0, 0), (.25, -40), (.42, 98), (.62, 92), (1, 0)), rz=K((0, 0), (.25, 16), (.42, -6), (1, 0)), pz=K((0, 0), (.25, 1), (.42, -3), (.62, -2.6), (1, 0)))
    else:
        c('arm_r', rx=K((0, 0), (.26, 150), (.44, 42), (.6, 18), (1, 0)), rz=K((0, 0), (.26, 22), (.44, -26), (.6, -18), (1, 0)))
    c('arm_l', rx=K((0, 0), (.26, 24), (.44, -34), (1, 0)), rz=K((0, 0), (.26, -14), (.44, -18), (1, 0)))
    c('body', ry=K((0, 0), (.26, -24 * h), (.44, 30 * h), (.62, 22), (1, 0)), rx=K((0, 0), (.26, 6), (.44, -14 * h), (1, 0)))
    c('head', ry=K((0, 0), (.26, 18), (.44, -20), (1, 0)))
    c('raiz', pz=K((0, 0), (.26, .8), (.44, -2.6), (1, 0)))
    c.pair('asa_d', 'asa_e', ry=K((0, 0), (.26, -20), (.46, 8), (1, 0)))
    c = C['pesado'] = Clip('Golpe pesado', 1.0 * (1.3 if race == 'ent' else 1.0), False)
    c.pair('arm_r', 'arm_l', rx=K((0, 0), (.34, 172), (.42, 176), (.56, 44), (.74, 36), (1, 0)), rz=K((0, 0), (.36, 10), (.56, -14), (.74, -12), (1, 0)))
    c('body', rx=K((0, 0), (.36, 16), (.56, -36 * h), (.74, -30), (1, 0)))
    c('head', rx=K((0, 0), (.36, 14), (.56, 16), (1, 0)))
    c('raiz', py=K((0, 0), (.2, -1), (.4, 3.4), (.56, -1.8), (.74, -1.4), (1, 0)), pz=K((0, 0), (.36, 1.4), (.56, -3.4), (1, 0)))
    c('leg_r', rx=K((0, 0), (.4, -20), (.56, 30), (.74, 26), (1, 0))); c('leg_l', rx=K((0, 0), (.4, 12), (.56, -30), (.74, -26), (1, 0)))
    c.pair('asa_d', 'asa_e', rz=K((0, 0), (.38, 34), (.58, -26), (1, 0)), ry=K((0, 0), (.38, -14), (.58, 12), (1, 0)))
    c = C['poder'] = Clip({'draconico': 'Sopro', 'demon': 'Pacto', 'ent': 'Despertar', 'elfo': 'Marca da lua', 'fallen': 'Vazio'}[race], 1.7, False)
    if race == 'draconico':
        c('body', rx=K((0, 0), (.28, 18), (.4, -22), (.78, -20), (1, 0)))
        c('head', rx=K((0, 0), (.28, 16), (.4, 4), (.78, 6), (1, 0)), ry=K((0, 0), (.4, -14), (.58, 14), (.78, -10), (1, 0)), pz=K((0, 0), (.28, .8), (.4, -1.2), (.78, -1.2), (1, 0)))
        c.pair('arm_r', 'arm_l', rx=K((0, 0), (.28, 20), (.4, -22), (.78, -19), (1, 0)), rz=K((0, 0), (.4, 34), (.78, 31), (1, 0)))
        c('raiz', py=K((0, 0), (.4, -1), (.78, -1), (1, 0)))
        c('leg_r', rx=K((0, 0), (.4, 24), (.78, 24), (1, 0))); c('leg_l', rx=K((0, 0), (.4, -24), (.78, -24), (1, 0)))
    elif race == 'elfo':                                                 # an unseen bow drawn, and let go
        c('body', ry=K((0, 0), (.25, -62), (.8, -62), (1, 0)))
        c('head', ry=K((0, 0), (.25, 58), (.8, 58), (1, 0)))
        c('arm_l', rz=K((0, 0), (.25, -88), (.8, -88), (1, 0)))
        c('arm_r', rz=K((0, 0), (.25, -78), (.6, 74), (.68, 104), (.85, 90), (1, 0)), rx=K((0, 0), (.25, 90), (.6, 14), (.85, 0), (1, 0)))
        c('leg_r', rx=K((0, 0), (.25, -14), (.8, -14), (1, 0))); c('leg_l', rx=K((0, 0), (.25, 14), (.8, 14), (1, 0)))
    else:
        c('body', rx=K((0, 0), (.3, -14), (.45, 15), (.8, 13), (1, 0)))
        c('head', rx=K((0, 0), (.3, -18), (.45, 22), (.8, 20), (1, 0)))
        c.pair('arm_r', 'arm_l', rx=K((0, 0), (.3, 40), (.45, 14), (.8, 18), (1, 0)), rz=K((0, 0), (.3, -16), (.45, 92), (.55, 84), (.65, 92), (.8, 86), (1, 0)))
        c('raiz', py=K((0, 0), (.3, -1.2), (.45, 2.2 if race != 'ent' else 0), (.8, 2 if race != 'ent' else 0), (1, 0)))
    c.pair('asa_d', 'asa_e', rz=K((0, 0), (.28, -10), (.45, 24), (.8, 20), (1, 0)), ry=K((0, 0), (.28, -24), (.45, 14), (.8, 12), (1, 0)))
    c = C['pular'] = Clip('Pular', .85, False)
    c('raiz', py=K((0, 0), (.14, -1.8), (.5, 15), (.86, 0), (.93, -1.6), (1, 0)))
    c('leg_r', rx=K((0, 0), (.14, 16), (.45, 42), (.86, 6), (1, 0))); c('leg_l', rx=K((0, 0), (.14, -10), (.45, -26), (.86, -6), (1, 0)))
    c.pair('arm_r', 'arm_l', rz=K((0, 0), (.14, 6), (.45, 46), (.9, 8), (1, 0)), rx=K((0, 0), (.14, -34), (.45, 20), (1, 0)))
    c.pair('asa_d', 'asa_e', rz=K((0, 0), (.16, 34), (.4, -34), (.7, 20), (1, 0)))
    c = C['dano'] = Clip('Levar golpe', .42, False)
    c('body', rx=K((0, 0), (.25, 17), (1, 0)), ry=K((0, 0), (.25, 10), (1, 0))); c('head', rx=K((0, 0), (.25, 20), (1, 0)))
    c.pair('arm_r', 'arm_l', rz=K((0, 0), (.3, 30), (1, 0)), rx=K((0, 0), (.3, 22), (1, 0)))
    c('raiz', pz=K((0, 0), (.3, 2.6), (1, 0)))
    c.pair('asa_d', 'asa_e', ry=K((0, 0), (.25, 16), (1, 0)))
    if race == 'draconico':                                              # broad wings: the neck and the arms leave them room
        C['pular'].pair('arm_r', 'arm_l', rx=K((0, 0), (.14, -12), (.45, 20), (1, 0)))
        C['voar']('head', rx=W(3, 32, .3)); C['planar']('head', rx=W(1.5, 36))
        C['voar'].pair('arm_r', 'arm_l', rx=W(4, -4, .2), rz=W(3, 9)); C['planar'].pair('arm_r', 'arm_l', rx=W(1.5, -4), rz=W(1, 7)); C['planar'].pair('asa_d', 'asa_e', ry=W(1.2, 17))
                                                                         # the wings carry him from the Ascendente on, and beat from the Ancestral on
        C['planar'].d['desde'], C['voar'].d['desde'] = 2, 3
    for n, c in C.items():
        if n not in ('voar', 'planar'):
            flex(c, most=most)
    for n in ('voar', 'planar'):                                         # lying down, the tail would stand up like a mast: it comes down and trails
        for b, d in TRAIL.items():
            rx = C[n].d['keys'].get(b, {}).get('rx') if n in C else None
            if rx:
                C[n].d['keys'][b]['rx'] = [[t, round(v + d, 2)] for t, v in rx]
    for c in C.values():                                                 # when the body leans back the tail bends up, or it would go into the ground
        back = c.d['keys'].get('body', {}).get('rx')
        if not c.d['loop'] and back:
            c('tail0', rx=[[t, round(-1.15 * max(v, 0), 2)] for t, v in back])
    return C


# ------------------------------------------------------------------------------------------------ the incarnations
def dragon():
    C, CAU = {}, ['cauda%d' % k for k in range(1, 6)]
    c = C['parado'] = Clip('Parado', 4.6)
    c('tronco', rx=W(.7), py=W(.35)); c('pescoco', rx=W(2.4, 0, .1), ry=W(4, 0, .2)); c('pescoco2', ry=W(4, 0, .1), rx=W(1.5, 0, .3))
    c('cabeca', rx=W(2, 0, .5), ry=K((0, 0), (.2, 12), (.42, 10), (.6, -12), (.85, -8))); c('mandibula', rx=W(3, 3, .25))
    c.pair('asa_d', 'asa_e', ry=W(4, -8), rz=W(4, 0, .1)); c.chain(CAU, 'ry', 6, 0, .09, .15)

    def walk(c, a, ph, k=1.0):
        for (up, low, off) in (('coxa_d', 'pe_d', ph[0]), ('pata_d', 'mao_d', ph[1]), ('coxa_e', 'pe_e', ph[2]), ('pata_e', 'mao_e', ph[3])):
            c(up, rx=W(a, 2, off)); c(low, rx=W(-a * .5 * k, -a * .5 * k, off + .25) if up[0] == 'p' else W(a * .45 * k, a * .3 * k, off + .25))
        return c
    c = C['andar'] = walk(Clip('Andar', 1.3, v=4 * 17 * math.sin(math.radians(24)) / 1.3), 24, (0, .75, .5, .25))
    c('raiz', py=W(.7, -.7, .25, 2)); c('tronco', rz=W(2.6, 0, .1), ry=W(3, 0, .3))
    c('pescoco', ry=W(4, 0, .8), rx=W(2, -3, 0, 2)); c('pescoco2', ry=W(3, 0, .7)); c('cabeca', ry=W(-6, 0, .75), rx=W(1.5, 3, .2, 2)); c('mandibula', rx=W(2, 1))
    c.pair('asa_d', 'asa_e', ry=W(3, -20, 0, 2), rz=W(3, -3, .1, 2)); c.chain(CAU, 'ry', 7, .3, .1, .15)
    c = C['correr'] = walk(Clip('Correr', .62, v=4 * 17 * math.sin(math.radians(38)) / .62), 38, (0, .5, .1, .6), 1.3)
    c('raiz', py=W(2.2, 1, .1), rx=W(6, 0, .3)); c('tronco', rx=W(5, 0, .85))
    c('pescoco', rx=W(5, -16, .5)); c('pescoco2', rx=W(4, -10, .4)); c('cabeca', rx=W(5, 24, .2)); c('mandibula', rx=-10)
    c.pair('asa_d', 'asa_e', ry=W(5, -30), rz=W(9, 4, .2)); c.chain(CAU, 'rx', 3, .3, .12, .1, -3.5)
    c = C['voar'] = Clip('Voar', 1.5, v=95)
    c('raiz', py=W(4.5, 26, -.05), rx=W(3, -6, .1)); c('tronco', rx=W(3, 0, .4))
    c('pescoco', rx=W(3, -24, .3)); c('pescoco2', rx=W(3, -18, .2)); c('cabeca', rx=W(3, 40, 0)); c('mandibula', rx=-6)
    c.pair('pata_d', 'pata_e', rx=W(4, -44)); c.pair('mao_d', 'mao_e', rx=-34); c.pair('coxa_d', 'coxa_e', rx=W(4, -52, .2)); c.pair('pe_d', 'pe_e', rx=-20)
    c.chain(CAU, 'rx', 5, .2, .1, .12); flapping(c); c('asas', rx=W(3, -62, .1))
    c = C['planar'] = gliding(Clip('Planar', 4.0, v=140))
    c('raiz', py=W(1.2, 26), rx=W(1.5, -8), rz=W(4, 0, .2)); c('pescoco', rx=-26); c('pescoco2', rx=-20); c('cabeca', rx=W(1.5, 44), ry=W(5, 0, .1)); c('mandibula', rx=-3)
    c.pair('pata_d', 'pata_e', rx=-50); c.pair('mao_d', 'mao_e', rx=-34); c.pair('coxa_d', 'coxa_e', rx=-56); c.pair('pe_d', 'pe_e', rx=-20); c.chain(CAU, 'ry', 3, 0, .1, .15); c('asas', rx=-68)
    c = C['bater'] = Clip('Patada', .8, False)
    c('tronco', rx=K((0, 0), (.3, 17), (.5, -5), (1, 0)), ry=K((0, 0), (.3, -12), (.5, 18), (1, 0)))
    c('pata_d', rx=K((0, 0), (.3, 84), (.46, 50), (.58, 6), (1, 0)), rz=K((0, 0), (.3, 34), (.5, -30), (.62, -20), (1, 0))); c('mao_d', rx=K((0, 0), (.3, -46), (.48, 18), (1, 0)))
    c('pata_e', rx=K((0, 0), (.3, -14), (.5, 6), (1, 0)))
    c('pescoco', rx=K((0, 0), (.3, 14), (.5, -12), (1, 0))); c('cabeca', rx=K((0, 0), (.3, -10), (.5, 12), (1, 0)), ry=K((0, 0), (.3, 12), (.5, -12), (1, 0))); c('mandibula', rx=K((0, 0), (.35, -26), (.6, -22), (1, 0)))
    c.pair('asa_d', 'asa_e', rz=K((0, 0), (.3, 22), (.52, -14), (1, 0)))
    c = C['morder'] = Clip('Mordida', .7, False)
    c('pescoco', rx=K((0, 0), (.3, 26), (.5, -30), (.62, -26), (1, 0))); c('pescoco2', rx=K((0, 0), (.3, 18), (.5, -26), (1, 0))); c('cabeca', rx=K((0, 0), (.3, -26), (.5, 40), (.62, 34), (1, 0)))
    c('mandibula', rx=K((0, 0), (.3, -34), (.46, -38), (.53, 4), (1, 0))); c('raiz', pz=K((0, 0), (.3, 2), (.5, -6), (1, 0)))
    c = C['pesado'] = Clip('Rabada', 1.15, False)
    c('raiz', ry=K((0, 0), (.24, -34), (.36, 0), (.66, 330), (.8, 366), (1, 360)), py=K((0, 0), (.24, -1.4), (.5, 1), (1, 0)))
    for k, n in enumerate(CAU):
        c(n, ry=K((0, 0), (.24, 12), (.42 + .02 * k, -20), (.72, 12), (1, 0)), rx=K((0, 0), (.4, 4), (1, 0)))
    c('pescoco', ry=K((0, 0), (.24, -20), (.5, 26), (1, 0))); c.pair('asa_d', 'asa_e', ry=K((0, 0), (.3, -26), (.8, -16), (1, 0)))
    c = C['poder'] = Clip('Sopro de fogo', 2.2, False)
    c('pescoco', rx=K((0, 0), (.25, 24), (.36, -16), (.8, -14), (1, 0))); c('pescoco2', rx=K((0, 0), (.25, 18), (.36, -14), (.8, -12), (1, 0)), ry=K((0, 0), (.36, -16), (.58, 16), (.8, -10), (1, 0)))
    c('cabeca', rx=K((0, 0), (.25, -18), (.36, 22), (.8, 20), (1, 0))); c('mandibula', rx=K((0, 0), (.25, -4), (.36, -40), (.5, -34), (.64, -40), (.8, -36), (1, 0)))
    c('tronco', rx=K((0, 0), (.25, 8), (.36, -4), (.8, -3), (1, 0)), s=K((0, 1), (.25, 1.05), (.8, 1), (1, 1))); c.pair('asa_d', 'asa_e', rz=K((0, 0), (.28, 26), (.8, 22), (1, 0)), ry=K((0, 0), (.28, 12), (.8, 10), (1, 0)))
    c = C['dano'] = Clip('Levar golpe', .5, False)
    c('raiz', pz=K((0, 0), (.25, 4), (1, 0)), rz=K((0, 0), (.25, 5), (1, 0))); c('pescoco', rx=K((0, 0), (.25, 24), (1, 0)), ry=K((0, 0), (.25, 16), (1, 0))); c('cabeca', rx=K((0, 0), (.3, 14), (1, 0))); c('mandibula', rx=K((0, 0), (.25, -30), (1, 0)))
    for n, c in C.items():
        if n not in ('voar', 'planar'):
            flex(c)
    return C


def king():
    C, CAU = {}, ['cauda1', 'cauda2', 'cauda3']

    def wear(c, back, f=1):
        c('tanga_f', rx=W(3, -back * .3, 0, f)); c('tanga_t', rx=W(4, -back, .2, f))
        return c
    c = C['parado'] = wear(Clip('Parado', 3.8), 2)
    c('quadril', py=W(.4)); c('peito', rx=W(1.6, 0, .1), s=W(.012, 1.0, .1)); c('cabeca', rx=W(2, 0, .4), ry=K((0, 0), (.2, 10), (.45, 8), (.6, -10), (.85, -8))); c('mandibula', rx=W(3, -2, .2))
    c.pair('braco_d', 'braco_e', rz=W(2, 3, .1), rx=W(2, 0, .3)); c.pair('antebraco_d', 'antebraco_e', rx=W(3, 3, .4)); c.pair('bracinho_d', 'bracinho_e', .3, rx=W(6, 0), rz=W(3, 0, .3))
    c.pair('asa_d', 'asa_e', ry=W(4, -4), rz=W(4, 0, .15)); c.chain(CAU, 'ry', 9, 0, .1, .2)

    def walk(c, a, arm, lean):
        c.pair('coxa_d', 'coxa_e', .5, rx=W(a, 4)); c.pair('perna_d', 'perna_e', .5, rx=W(-a * .55, -a * .4, .25)); c.pair('casco_d', 'casco_e', .5, rx=W(a * .5, a * .3, .25))
        c('raiz', py=W(a * .045, -a * .045, .25, 2), rx=lean * .4); c('quadril', rz=W(3.5, 0, 0), ry=W(4, 0, .5)); c('peito', ry=W(8, 0, 0), rz=W(-3, 0, 0), rx=W(1.5, lean, .1, 2))
        c.pair('braco_d', 'braco_e', .5, rx=W(arm, 4, .5)); c('braco_d', rz=5); c('braco_e', rz=-5); c.pair('antebraco_d', 'antebraco_e', .5, rx=W(arm * .5, arm * .7, .45))
        c.pair('bracinho_d', 'bracinho_e', .5, rx=W(7, 0, .2)); c('cabeca', ry=W(-6, 0, 0), rx=W(2, -lean * .9, .3, 2))
        return c.chain(CAU, 'ry', 10, .5, .1, .2)
    c = C['andar'] = wear(walk(Clip('Andar', 1.25, v=4 * 20 * math.sin(math.radians(25)) / 1.25), 25, 20, -4), 7, 1)
    c.pair('asa_d', 'asa_e', ry=W(3, -14, 0, 2), rz=W(3, 0, .1, 2)); c('mandibula', rx=W(2, -2))
    c = C['correr'] = wear(walk(Clip('Correr', .7, v=4 * 20 * math.sin(math.radians(38)) / .7), 38, 42, -22), 22, 2)
    c.pair('asa_d', 'asa_e', ry=W(4, -26, 0, 2), rz=W(6, 4, .1, 2)); c('mandibula', rx=-14)
    c = C['voar'] = wear(Clip('Voar', 1.35, v=80), 26)
    c('raiz', py=W(4.5, 24, -.05), rx=W(3, -30, .1)); c('cabeca', rx=W(3, 24, .3)); c('peito', rx=W(3, -4, .3)); c('mandibula', rx=-8)
    c.pair('coxa_d', 'coxa_e', .1, rx=W(6, -10)); c.pair('perna_d', 'perna_e', .1, rx=W(5, -26, .2)); c.pair('braco_d', 'braco_e', rx=W(4, -14, .2), rz=W(4, 16)); c.pair('antebraco_d', 'antebraco_e', rx=16)
    c.chain(CAU, 'rx', 6, .2, .1); flapping(c); c('asas', rx=W(3, -36, .1))
    c = C['planar'] = gliding(wear(Clip('Planar', 3.6, v=120), 30))
    c('raiz', py=W(1.2, 24), rx=W(1.5, -52), rz=W(4, 0, .2)); c('cabeca', rx=W(1.5, 44)); c('mandibula', rx=-4); c('asas', rx=-22)
    c.pair('coxa_d', 'coxa_e', rx=W(2, -8)); c.pair('perna_d', 'perna_e', rx=-22); c.pair('braco_d', 'braco_e', rx=W(2, -26), rz=W(2, 14)); c.pair('antebraco_d', 'antebraco_e', rx=14); c.chain(CAU, 'ry', 4, 0, .1, .15)
    c = C['bater'] = Clip('Garra', .75, False)
    c('braco_d', rx=K((0, 0), (.3, 138), (.48, 34), (.62, 8), (1, 0)), rz=K((0, 0), (.3, 40), (.5, -20), (1, 0))); c('antebraco_d', rx=K((0, 0), (.3, 62), (.48, 14), (1, 0)))
    c('peito', ry=K((0, 0), (.3, -26), (.5, 34), (.64, 26), (1, 0)), rx=K((0, 0), (.3, 8), (.5, -16), (1, 0))); c('cabeca', ry=K((0, 0), (.3, 20), (.5, -24), (1, 0)))
    c('braco_e', rx=K((0, 0), (.3, 18), (.5, -26), (1, 0))); c('mandibula', rx=K((0, 0), (.4, -24), (.7, -18), (1, 0))); c('raiz', pz=K((0, 0), (.3, 1), (.5, -5), (1, 0)))
    c.pair('asa_d', 'asa_e', ry=K((0, 0), (.3, -18), (.55, 6), (1, 0)))
    c = C['pesado'] = Clip('Esmagar', 1.3, False)
    c.pair('braco_d', 'braco_e', rx=K((0, 0), (.36, 160), (.44, 164), (.56, 58), (.76, 52), (1, 0)), rz=K((0, 0), (.36, 22), (.56, -6), (.76, -6), (1, 0))); c.pair('antebraco_d', 'antebraco_e', rx=K((0, 0), (.36, 50), (.56, 8), (.76, 8), (1, 0)))
    c('peito', rx=K((0, 0), (.38, 18), (.56, -44), (.76, -40), (1, 0))); c('cabeca', rx=K((0, 0), (.38, 14), (.56, 26), (.76, 22), (1, 0))); c('mandibula', rx=K((0, 0), (.36, -34), (.76, -26), (1, 0)))
    c('raiz', py=K((0, 0), (.2, -2), (.42, 5), (.56, -4), (.76, -3.6), (1, 0)), pz=K((0, 0), (.38, 2), (.56, -5), (1, 0)))
    c.pair('coxa_d', 'coxa_e', rx=K((0, 0), (.42, 0), (.56, 26), (.76, 24), (1, 0)), rz=K((0, 0), (.56, 8), (1, 0))); c.pair('perna_d', 'perna_e', rx=K((0, 0), (.42, -14), (.56, -40), (.76, -38), (1, 0))); c.pair('casco_d', 'casco_e', rx=K((0, 0), (.56, 16), (.76, 15), (1, 0)))
    c.pair('asa_d', 'asa_e', rz=K((0, 0), (.4, 34), (.6, -24), (1, 0)))
    c = C['poder'] = Clip('Rugido do Abismo', 2.0, False)
    c('peito', rx=K((0, 0), (.2, -14), (.34, 16), (.8, 14), (1, 0)), s=K((0, 1), (.34, 1.06), (.8, 1.04), (1, 1))); c('cabeca', rx=K((0, 0), (.2, -16), (.34, 20), (.8, 18), (1, 0)), ry=K((0, 0), (.34, -10), (.5, 10), (.64, -10), (.8, 6), (1, 0)))
    c('mandibula', rx=K((0, 0), (.2, 0), (.34, -40), (.46, -34), (.6, -42), (.8, -34), (1, 0)))
    c.pair('braco_d', 'braco_e', rz=K((0, 0), (.2, -8), (.34, 52), (.8, 48), (1, 0)), rx=K((0, 0), (.34, -12), (.8, -10), (1, 0))); c.pair('antebraco_d', 'antebraco_e', rx=K((0, 0), (.34, 44), (.8, 40), (1, 0))); c.pair('bracinho_d', 'bracinho_e', rz=K((0, 0), (.34, 30), (.8, 26), (1, 0)), rx=K((0, 0), (.34, 24), (.8, 20), (1, 0)))
    c.pair('asa_d', 'asa_e', rz=K((0, 0), (.2, -12), (.36, 26), (.8, 22), (1, 0)), ry=K((0, 0), (.2, -20), (.36, 14), (.8, 12), (1, 0)))
    c = C['dano'] = Clip('Levar golpe', .5, False)
    c('peito', rx=K((0, 0), (.25, 18), (1, 0)), ry=K((0, 0), (.25, 12), (1, 0))); c('cabeca', rx=K((0, 0), (.25, 22), (1, 0))); c('mandibula', rx=K((0, 0), (.25, -26), (1, 0))); c('raiz', pz=K((0, 0), (.3, 4), (1, 0))); c.pair('braco_d', 'braco_e', rz=K((0, 0), (.3, 24), (1, 0)))
    for n, c in C.items():
        if n not in ('voar', 'planar'):
            flex(c)
    return C


def grove():
    C, TOP = {}, ('copa_l_d', 'copa_l_e')

    def leaves(c, a, ph=0.0, f=1):
        c('copa', rz=W(a, 0, ph - .12, f), rx=W(a * .5, 0, ph + .1, f)); c('copa_l_d', rz=W(a * 1.2, 0, ph - .18, f)); return c('copa_l_e', rz=W(a * 1.2, 0, ph - .06, f))
    c = C['parado'] = leaves(Clip('Parado', 5.4), 1.6)
    c('tronco', rx=W(1.2), py=W(.5), s=W(.008, 1, .1)); c('cabeca', ry=K((0, 0), (.25, 9), (.48, 8), (.7, -9), (.9, -6)), rx=W(1.5, 0, .3)); c.pair('braco_d', 'braco_e', rz=W(1.2, 0)); c.pair('antebraco_d', 'antebraco_e', rx=W(1.2, 0, .2))

    def walk(c, a, ph):
        for up, low, o in (('perna_d', 'pe_d', ph[0]), ('braco_d', 'antebraco_d', ph[1]), ('perna_e', 'pe_e', ph[2]), ('braco_e', 'antebraco_e', ph[3])):
            arm = up[0] == 'b'
            c(up, rx=W(a * (1.0 if not arm else .85), 2, o)); c(low, rx=W(-a * .45, -a * .3, o + .25) if not arm else W(a * .55, a * .35, o + .25))
        return c
    c = C['andar'] = leaves(walk(Clip('Andar', 2.0, v=4 * 16 * math.sin(math.radians(18)) / 2.0), 18, (0, .5, .5, 0)), 4)
    c('raiz', py=W(.8, -.6, .25, 2)); c('tronco', rz=W(5, 0, .1), ry=W(5, 0, .3), rx=W(1.5, -2, 0, 2)); c('cabeca', ry=W(-6, 0, .3), rz=W(-3, 0, .1))
    c = C['correr'] = leaves(walk(Clip('Correr', 1.05, v=4 * 16 * math.sin(math.radians(30)) / 1.05), 30, (0, .45, .08, .53)), 7)
    c('raiz', py=W(2.6, 1, .1), rx=W(6, -3, .3)); c('tronco', rx=W(6, -4, .8)); c('cabeca', rx=W(6, 8, .3))
    c = C['bater'] = Clip('Punho', 1.05, False)
    c('braco_d', rx=K((0, 0), (.34, 92), (.52, 34), (.66, 10), (1, 0)), rz=K((0, 0), (.34, 34), (.54, -24), (1, 0))); c('antebraco_d', rx=K((0, 0), (.34, 48), (.52, 6), (1, 0)))
    c('tronco', ry=K((0, 0), (.34, -20), (.54, 28), (1, 0)), rx=K((0, 0), (.34, 8), (.54, -9), (1, 0))); c('cabeca', ry=K((0, 0), (.34, 14), (.54, -18), (1, 0))); c('copa', rz=K((0, 0), (.36, 7), (.6, -10), (1, 0))); c.pair(*TOP, rz=K((0, 0), (.4, 6), (.62, -8), (1, 0)))
    c = C['pesado'] = Clip('Esmagar o chão', 1.6, False)
    c.pair('braco_d', 'braco_e', rx=K((0, 0), (.4, 138), (.47, 142), (.58, 22), (.76, 18), (1, 0)), rz=K((0, 0), (.4, 12), (1, 0))); c.pair('antebraco_d', 'antebraco_e', rx=K((0, 0), (.4, 34), (.58, 0), (1, 0)))
    c('tronco', rx=K((0, 0), (.42, 26), (.58, -14), (.76, -12), (1, 0))); c('raiz', py=K((0, 0), (.42, 2), (.58, -2.4), (.76, -2), (1, 0))); c('cabeca', rx=K((0, 0), (.42, 12), (.58, 12), (1, 0))); c('copa', rx=K((0, 0), (.42, 6), (.62, -14), (.8, 5), (1, 0)))
    c.pair(*TOP, rx=K((0, 0), (.42, 6), (.62, -14), (.8, 5), (1, 0)))
    c = C['poder'] = Clip('Despertar da Floresta', 2.4, False)
    c('tronco', rx=K((0, 0), (.3, 12), (.8, 10), (1, 0)), s=K((0, 1), (.35, 1.05), (.8, 1.04), (1, 1))); c('cabeca', rx=K((0, 0), (.3, 18), (.8, 16), (1, 0)))
    c.pair('braco_d', 'braco_e', rz=K((0, 0), (.3, 46), (.8, 42), (1, 0)), rx=K((0, 0), (.3, 26), (.8, 22), (1, 0))); c.pair('antebraco_d', 'antebraco_e', rx=K((0, 0), (.3, 30), (.8, 26), (1, 0)))
    c('copa', s=K((0, 1), (.4, 1.22), (.8, 1.18), (1, 1)), rz=K((0, 0), (.4, -5), (.5, 5), (.6, -5), (.7, 5), (.8, -3), (1, 0))); c.pair(*TOP, s=K((0, 1), (.4, 1.25), (.8, 1.2), (1, 1)), rz=K((0, 0), (.42, 7), (.54, -4), (.66, 7), (1, 0)))
    c = C['dano'] = Clip('Levar golpe', .7, False)
    c('tronco', rx=K((0, 0), (.25, 10), (1, 0)), rz=K((0, 0), (.25, 6), (1, 0))); c('cabeca', rx=K((0, 0), (.25, 14), (1, 0))); c('copa', rx=K((0, 0), (.3, 12), (.6, -6), (1, 0))); c.pair(*TOP, rx=K((0, 0), (.3, 12), (.6, -6), (1, 0))); c('raiz', pz=K((0, 0), (.3, 3), (1, 0)))
    return C


def moon():
    C = {}

    def cloth(c, back, a, f=1):
        c('saia', rx=W(a, -back, 0, f), rz=W(a * .5, 0, .3, f)); c('barra', rx=W(a * 1.4, -back * 1.1, -.12, f), rz=W(a * .7, 0, .18, f)); c('capuz', rx=W(a, -back * .9, -.1, f))
        return c.pair('manga_d', 'manga_e', rx=W(a, -back * .9, -.08, f), rz=W(a * .5, 0, .2, f))
    c = C['parado'] = cloth(Clip('Parado', 5.0), 0, 2.5)
    c('raiz', py=W(1.8, 1.5)); c('peito', rx=W(1, 0, .2), ry=W(2, 0, .4)); c('cabeca', ry=K((0, 0), (.22, 8), (.5, 7), (.7, -9), (.9, -6)), rx=W(1.4, 0, .3))
    c('braco_d', rx=W(3, 0, .1)); c('antebraco_d', rx=W(4, 0, .3)); c('braco_e', rz=W(2, 0, .2)); c.pair('asa_d', 'asa_e', ry=W(4, 0), rz=W(4, 0, .2))
    c = C['andar'] = cloth(Clip('Deslizar', 2.6, v=30), 11, 4)
    c('raiz', py=W(1.6, 2), rx=-8, rz=W(1.5, 0, .3)); c('cabeca', rx=6, ry=W(2)); c('braco_d', rx=W(4, -6)); c('braco_e', rx=W(3, -4, .3)); c.pair('asa_d', 'asa_e', ry=W(4, -12), rz=W(5, 2, .2))
    c = C['correr'] = cloth(Clip('Avançar', 1.3, v=78), 27, 6)
    c('raiz', py=W(1.6, 3), rx=-24); c('cabeca', rx=20); c('braco_d', rx=W(5, -34)); c('braco_e', rx=W(4, -16, .2)); c.pair('asa_d', 'asa_e', ry=W(5, -26), rz=W(8, 6, .2))
    c = C['voar'] = cloth(Clip('Voar', 1.4, v=60), 18, 6)
    c('raiz', py=W(4, 22, -.05), rx=W(2, -16)); c('cabeca', rx=14); c('braco_d', rx=W(4, -20)); flapping(c, .8); c('asas', rx=W(3, -40, .1))
    c = C['planar'] = gliding(cloth(Clip('Planar', 3.6, v=90), 34, 3))
    c('raiz', py=W(1.6, 22), rx=W(1.5, -34), rz=W(3, 0, .2)); c('cabeca', rx=28); c('braco_d', rx=W(2, -34)); c('braco_e', rx=-12); c('asas', rx=-32)
    c = C['bater'] = Clip('Flecha de luar', 1.15, False)
    c('peito', ry=K((0, 0), (.28, -52), (.78, -52), (1, 0)), rx=K((0, 0), (.56, 3), (.62, -4), (1, 0))); c('cabeca', ry=K((0, 0), (.28, 50), (.78, 50), (1, 0))); c('arco', ry=K((0, 0), (.28, 52), (.78, 52), (1, 0)), rx=K((0, 0), (.6, 0), (.66, -12), (.85, 0), (1, 0)))
    c('braco_d', rx=K((0, 0), (.28, 54), (.58, 38), (.64, 60), (.8, 40), (1, 0)), ry=K((0, 0), (.28, 50), (.58, 6), (.64, -30), (.85, -10), (1, 0))); c('antebraco_d', rx=K((0, 0), (.28, 10), (.58, 34), (.66, 0), (1, 0)))
    c('flecha', s=K((0, 0), (.26, 0), (.42, 1), (.9, 1), (.94, 0), (1, 0)), pz=K((0, 0), (.3, 0), (.58, 9), (.62, -20), (.92, -190), (1, -190))); c('barra', rx=K((0, 0), (.6, 0), (.7, 10), (1, 0)))
    c = C['pesado'] = Clip('Lançar o crescente', 1.7, False)
    c('lua', pz=K((0, 0), (.26, 8), (.55, -110), (.8, -30), (1, 0)), py=K((0, 0), (.26, 8), (.5, -26), (.8, -8), (1, 0)), rz=K((0, 0), (.26, 20), (.55, -340), (1, -720)), s=K((0, 1), (.26, .85), (.5, 1.1), (1, 1)))
    c('peito', rx=K((0, 0), (.24, 12), (.4, -18), (.6, -12), (1, 0))); c('braco_d', rx=K((0, 0), (.24, 110), (.4, 40), (1, 0)), rz=K((0, 0), (.24, 40), (.4, -16), (1, 0))); c('braco_e', rz=K((0, 0), (.24, -30), (.4, 6), (1, 0))); c('cabeca', rx=K((0, 0), (.24, 10), (.4, 8), (1, 0)))
    c('raiz', py=K((0, 0), (.24, 4), (.42, 0), (1, 0))); c('barra', rx=K((0, 0), (.24, -8), (.46, 14), (1, 0)))
    c = C['poder'] = Clip('Chamar a lua', 2.6, False)
    c('raiz', py=K((0, 0), (.4, 9), (.8, 9), (1, 0))); c('peito', rx=K((0, 0), (.35, 10), (.8, 9), (1, 0))); c('cabeca', rx=K((0, 0), (.35, 18), (.8, 16), (1, 0)))
    c('braco_d', rx=K((0, 0), (.35, 80), (.8, 76), (1, 0)), rz=K((0, 0), (.35, 34), (.8, 30), (1, 0))); c('braco_e', rz=K((0, 0), (.35, -36), (.8, -32), (1, 0)), rx=K((0, 0), (.35, 20), (1, 0)))
    c('lua', s=K((0, 1), (.2, .85), (.45, 1.4), (.8, 1.34), (1, 1)), rz=K((0, 0), (.45, 90), (.8, 250), (1, 360))); c.pair('asa_d', 'asa_e', rz=K((0, 0), (.4, 26), (.8, 22), (1, 0)), ry=K((0, 0), (.4, 14), (.8, 12), (1, 0)), s=K((0, 1), (.4, 1.15), (.8, 1.12), (1, 1))); c('barra', s=K((0, 1), (.4, 1.15), (.8, 1.12), (1, 1)))
    c = C['dano'] = Clip('Levar golpe', .55, False)
    c('peito', rx=K((0, 0), (.25, 16), (1, 0))); c('cabeca', rx=K((0, 0), (.25, 16), (1, 0))); c('raiz', pz=K((0, 0), (.3, 5), (1, 0))); c('barra', rx=K((0, 0), (.3, 18), (1, 0))); c('saia', rx=K((0, 0), (.3, 10), (1, 0)))
    for n, c in C.items():
        if n not in ('voar', 'planar'):
            flex(c)
    return C


def heart():
    """Heavy and on the ground: two legs carry it, the others only swing, and the mantle drags behind."""
    C = {}

    def drag(c, back, a, f=1, ph=0.0):
        """What hangs: the idle legs out of step with each other, and the hem of the mantle."""
        c('ossos_a', rx=W(a * 1.5, -back * .5, ph, f), rz=W(a * .6, 0, ph + .2, f)); c('ossos_b', rx=W(a * 1.8, -back * .5, ph + .37, f), rz=W(a * .7, 0, ph + .6, f))
        c('manto', rx=W(a * .25, -back * .12, ph, f)); c('barra_t', rx=W(a * .7, -back * .8, ph - .1, f), rz=W(a * .4, 0, ph + .2, f))
        return c.pair('barra_d', 'barra_e', .5, rx=W(a * .6, -back * .5, ph - .05, f), rz=W(a * .5, a * .4, ph + .1, f))

    def walk(c, a, f=1):
        for up, low, o in (('perna_d', 'canela_d', 0), ('perna_e', 'canela_e', .5)):
            c(up, rx=W(a, 3, o, f)); c(low, rx=W(-a * .7, -a * .7, o + .25, f))
        return c
    speed = lambda a, dur: 4 * 28 * math.sin(math.radians(a)) / dur
    c = C['parado'] = drag(Clip('Parado', 5.2), 0, 1.8)
    c('costelas', s=W(.012, 1, .1), rx=W(1, 0, .2), rz=W(.8, 0, .4)); c('cranios', rx=W(1, 0, .3)); c('mascara', ry=K((0, 0), (.2, 9), (.45, 8), (.6, -11), (.85, -7)), rz=W(2.5, 0, .2), rx=W(2, 0, .4))
    c('braco_d', rz=W(2.5, 0), rx=W(2, 0, .2)); c('antebraco_d', rx=W(2.5, 0, .3)); c('braco_e', rz=W(2.5, 0, .6), rx=W(3, 0, .8)); c('antebraco_e', rx=W(5, 3, .9))
    c = C['andar'] = drag(walk(Clip('Arrastar-se', 2.4, v=speed(17, 2.4)), 17), 9, 4.5)
    c('raiz', py=W(.9, -.9, .25, 2), rz=W(3.2, 0, .1), rx=W(1.2, -4, 0, 2)); c('costelas', ry=W(4, 0, .3), rz=W(-1.5, 0, .15)); c('mascara', rx=W(1.5, 5, .1, 2), ry=W(-4, 0, .3), rz=W(-2, 0, .1))
    c('braco_d', rx=W(5, -3, .5), rz=W(2, 1)); c('antebraco_d', rx=W(3, 0, .6)); c('braco_e', rx=W(10, 2), rz=W(2, 0)); c('antebraco_e', rx=W(7, 5, .85))
    c = C['correr'] = drag(walk(Clip('Avançar', 1.25, v=speed(29, 1.25)), 29), 13, 7)
    c('raiz', py=W(1.8, -1.2, .25, 2), rz=W(4.5, 0, .1), rx=W(2, -11, 0, 2)); c('costelas', ry=W(7, 0, .3)); c('mascara', rx=W(3, 15, .1, 2), ry=W(-6, 0, .3))
    c('braco_d', rx=W(6, -16, .5), rz=W(3, 8)); c('antebraco_d', rx=W(4, -4, .6)); c('braco_e', rx=W(20, 34), rz=W(3, -4)); c('antebraco_e', rx=W(10, 14, .85))
    c = C['bater'] = Clip('Ceifar', 1.0, False)                          # the blade comes round from his right and across
    c('costelas', ry=K((0, 0), (.34, -30), (.54, 38), (.68, 34), (1, 0)), rx=K((0, 0), (.34, 5), (.54, -9), (1, 0))); c('braco_d', rx=K((0, 0), (.34, -8), (.54, 40), (.68, 36), (1, 0)), ry=K((0, 0), (.34, -18), (.54, 52), (.68, 48), (1, 0)), rz=K((0, 0), (.34, 14), (.54, -8), (1, 0)))
    c('antebraco_d', ry=K((0, 0), (.34, -14), (.56, 26), (1, 0)), rx=K((0, 0), (.34, -42), (.54, -78), (.68, -74), (1, 0))); c('mascara', ry=K((0, 0), (.34, 24), (.54, -28), (1, 0))); c('raiz', pz=K((0, 0), (.34, 2), (.54, -6), (1, 0)))
    c('braco_e', rx=K((0, 0), (.34, 20), (.54, -14), (1, 0))); c('ossos_a', rz=K((0, 0), (.4, 9), (.62, -13), (.82, 5), (1, 0))); c('ossos_b', rz=K((0, 0), (.44, 10), (.68, -14), (.86, 5), (1, 0)))
    c('barra_t', rz=K((0, 0), (.4, 7), (.64, -9), (1, 0))); c.pair('barra_d', 'barra_e', rx=K((0, 0), (.4, 4), (.62, -6), (1, 0)))
    c = C['pesado'] = Clip('Cravar a lâmina', 1.6, False)                # raised over the crown, then down on the ground ahead
    c('braco_d', rx=K((0, 0), (.4, 74), (.46, 78), (.58, 26), (.76, 24), (1, 0)), rz=K((0, 0), (.4, 30), (.58, -10), (.76, -8), (1, 0))); c('antebraco_d', rx=K((0, 0), (.4, -34), (.46, -34), (.58, -132), (.76, -130), (1, 0)))
    c('costelas', rx=K((0, 0), (.42, 13), (.58, -20), (.76, -17), (1, 0)), ry=K((0, 0), (.4, -12), (.58, 14), (1, 0))); c('mascara', rx=K((0, 0), (.42, 10), (.58, 14), (1, 0))); c('raiz', py=K((0, 0), (.42, 1.5), (.58, -2.5), (.76, -2), (1, 0)), pz=K((0, 0), (.42, 3), (.58, -7), (1, 0)))
    c('braco_e', rx=K((0, 0), (.4, 26), (.58, -20), (1, 0)), rz=K((0, 0), (.4, -16), (1, 0))); c('ossos_a', rx=K((0, 0), (.44, -10), (.64, 22), (.8, -6), (1, 0))); c('ossos_b', rx=K((0, 0), (.48, -12), (.68, 26), (.84, -7), (1, 0)))
    c('barra_t', rx=K((0, 0), (.44, 6), (.64, -9), (1, 0))); c.pair('barra_d', 'barra_e', rz=K((0, 0), (.44, 9), (.64, 0), (1, 0)))
    c = C['poder'] = Clip('Abrir o Vazio', 2.6, False)                   # the mantle spreads and the heart shows
    c('coracao', s=K((0, 1), (.2, .82), (.34, 1.24), (.46, 1.08), (.58, 1.26), (.8, 1.12), (1, 1))); c('costelas', rx=K((0, 0), (.2, -9), (.36, 10), (.8, 8), (1, 0)), s=K((0, 1), (.36, 1.05), (.8, 1.04), (1, 1)))
    c.pair('barra_d', 'barra_e', rz=K((0, 0), (.2, -3), (.38, 26), (.8, 22), (1, 0))); c('barra_t', rx=K((0, 0), (.2, 3), (.38, -16), (.8, -13), (1, 0))); c('manto', s=K((0, 1), (.38, 1.06), (.8, 1.05), (1, 1)))
    c('braco_d', rz=K((0, 0), (.2, -8), (.36, 30), (.8, 26), (1, 0)), rx=K((0, 0), (.36, 12), (.8, 10), (1, 0))); c('braco_e', rz=K((0, 0), (.2, 8), (.36, -52), (.8, -46), (1, 0)), rx=K((0, 0), (.36, 18), (.8, 14), (1, 0))); c('antebraco_e', rx=K((0, 0), (.36, 30), (.8, 26), (1, 0)))
    c('mascara', rx=K((0, 0), (.2, -12), (.36, 20), (.8, 18), (1, 0))); c('ossos_a', rx=K((0, 0), (.36, 20), (.5, 12), (.64, 20), (.8, 14), (1, 0))); c('ossos_b', rx=K((0, 0), (.36, 14), (.5, 24), (.64, 14), (.8, 20), (1, 0)))
    c = C['dano'] = Clip('Levar golpe', .6, False)
    c('costelas', rx=K((0, 0), (.25, 9), (1, 0)), ry=K((0, 0), (.25, 7), (1, 0))); c('mascara', rx=K((0, 0), (.25, 18), (1, 0)), rz=K((0, 0), (.25, 12), (1, 0))); c('raiz', pz=K((0, 0), (.3, 3), (1, 0))); c('coracao', s=K((0, 1), (.2, .84), (1, 1)))
    c('ossos_a', rx=K((0, 0), (.35, 16), (.7, -6), (1, 0))); c('ossos_b', rx=K((0, 0), (.4, 20), (.75, -7), (1, 0))); c('barra_t', rx=K((0, 0), (.35, -8), (1, 0)))
    return C


KINDS = {**{r: lambda r=r: human(r) for r in STYLE}, 'fallen': lambda: coat(dagger(human('fallen'))), 'fallen_ar': lambda: human('fallen', True), 'dragao': dragon, 'rei': king, 'bosque': grove, 'lua': moon, 'coracao': heart}


def everything():
    return {k: {n: c.d for n, c in f().items()} for k, f in KINDS.items()}


def kind(key, form, t):
    import rig
    return rig.RIG_OF[key] if t == 'M' else key + ('_ar' if form['skin'] == 2 else '')


if __name__ == '__main__':                                               # every bone named here must exist in its skeleton
    import rig
    for k, cs in everything().items():
        wings = {'asas', *(rig.wing_name(i, l) for i in range(4) for l in (0, 1))}
        known = wings | {b[0] for b in rig.RIGS[k]} if k in rig.RIGS else {'raiz', 'body', 'head', 'arm_r', 'arm_l', 'leg_r', 'leg_l', 'adaga', 'casaco_d', 'casaco_e', *TAILS, *wings}
        wrong = {(n, b) for n, c in cs.items() for b in c['keys'] if b not in known}
        print(k, len(cs), 'animações', 'ERRO' if wrong else 'ok', sorted(wrong))
