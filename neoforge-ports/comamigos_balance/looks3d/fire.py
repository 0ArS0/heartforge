"""Living fire for the looks: tongues that rise, lick and break apart, in voxels, as a loop of FRAMES frames at FPS.
Nothing here touches the sculptures' noise (voxlib.rnd), so adding a flame never repaints a body.
A flame = (x, y, z, rx, rz, height, seed) with its foot at that point; frames(flames) -> FRAMES lists of quads."""
import math

import numpy as np

import look
from voxlib import V, NB6

FRAMES, FPS = 16, 12
COLOURS = [(0x6e, 0x14, 0x08), (0xa8, 0x22, 0x08), (0xdb, 0x3d, 0x0a), (0xf7, 0x66, 0x10), (0xff, 0x92, 0x1e), (0xff, 0xbd, 0x3c), (0xff, 0xe0, 0x78), (0xff, 0xf6, 0xc8)]
RISE = 4                                                                 # lattice cells the noise climbs in one loop (keeps it seamless)


def _hash(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def _noise(x, y, z, seed, period):
    """Value noise, periodic along y."""
    i, j, k = (np.floor(a).astype(np.int64) for a in (x, y, z))
    fx, fy, fz = (a - b for a, b in ((x, i), (y, j), (z, k)))
    fx, fy, fz = (f * f * (3 - 2 * f) for f in (fx, fy, fz))
    out = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (fx if a else 1 - fx) * (fy if b else 1 - fy) * (fz if c else 1 - fz)
                out = out + w * _hash(i + a, (j + b) % period, k + c, seed)
    return out


def _cells(flame, n):
    """{cell: colour} of one flame at frame n."""
    x0, y0, z0, rx, rz, h, seed = flame
    t = ((n + 5 * seed) % FRAMES) / FRAMES
    lo = [math.floor((c - 1.9 * r - 1) / V) for c, r in ((x0, rx), (z0, rz))]
    hi = [math.ceil((c + 1.9 * r + 1) / V) for c, r in ((x0, rx), (z0, rz))]
    j0 = math.floor(y0 / V)
    I, J, K = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(j0, j0 + math.ceil(h * 1.3 / V)), np.arange(lo[1], hi[1]), indexing='ij')
    X, Y, Z = ((a + 0.5) * V for a in (I, J, K))
    f = np.clip((Y - y0) / h, 0, 1.3)
    a = 2 * math.pi * t
    lean = 0.10 * h * f ** 1.6
    dx = (X - x0 - lean * np.sin(a - 3.0 * f + seed)) / rx
    dz = (Z - z0 - lean * np.cos(a - 2.4 * f + 2 * seed)) / rz
    wide = (0.78 + 0.9 * f * np.exp(-4.5 * f)) * np.maximum(0.0, 1.06 - f) ** 0.75 + 0.02
    d = np.sqrt(dx * dx + dz * dz) / wide
    big = _noise(X / 1.9, Y / 2.7 - RISE * t, Z / 1.9, seed, RISE)
    small = _noise(X / 0.95 + 9, Y / 1.35 - 2 * RISE * t, Z / 0.95, seed + 31, 2 * RISE)
    n01 = 0.68 * big + 0.32 * small
    heat = 1 - d + (n01 - 0.5) * (0.5 + 2.6 * f) - 0.22 * f
    hot = heat * 0.75 + 0.62 * (1 - f) - 0.05                             # white at the heart of the foot, dark red at the tips
    lit = heat > 0.03
    lv = np.clip((hot * 7.2).astype(int), 0, 7)
    out = dict(zip(zip(I[lit].tolist(), J[lit].tolist(), K[lit].tolist()), lv[lit].tolist()))
    for s in range(2 + int(h > 5) + int(h > 8)):                         # sparks: born in the flame, they cool as they climb
        q = (t + _hash(s, 3, 1, seed)) % 1.0
        ang = 6.283 * _hash(s, 5, 2, seed) + 1.6 * q
        r = 0.4 + 1.5 * q
        c = (math.floor((x0 + rx * r * math.cos(ang)) / V), math.floor((y0 + h * (0.55 + 1.15 * q)) / V), math.floor((z0 + rz * r * math.sin(ang)) / V))
        if q < 0.9:
            out.setdefault(c, 6 - int(5.5 * q))
    return out


def frames(flames):
    out = []
    for n in range(FRAMES):
        cells = {}
        for fl in flames:
            for c, lv in _cells(fl, n).items():
                cells[c] = max(lv, cells.get(c, 0))
        faces = [(c, d, COLOURS[lv]) for c, lv in cells.items() for d in NB6 if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in cells]
        out.append([([tuple(float(v) for v in p) for p in pts], d, col, True) for pts, d, col in look.DV.quads(faces)])
    return out


# ---- where a flame stands: points of a bone in the wearer's space (as in look.scene, at rest)
def spot(bone, p):
    T, R, Sc = look.DP.T, look.DP.R, look.DP.Sc
    M = {'head': T(0, 28, 0) @ Sc(1.03), 'body': T(0, 18, 0), 'arm_r': T(5, 22, 0) @ R(2, .07) @ T(1, -4, 0), 'leg_r': T(2, 6, 0)}[bone]
    return tuple(float(v) for v in (M @ np.array([*p, 1.0]))[:3])


def tail_spot(tail, p):
    """A point of the last segment of the tail."""
    T, R = look.DP.T, look.DP.R
    M = T(0, 18, 0) @ T(*tail['base'])
    for k in range(tail['segments']):
        rx, ry, rz = look.tail_angles(tail['anim'], tail['segments'], k)
        M = M @ R(0, rx) @ R(1, ry) @ R(2, rz)
        if k < tail['segments'] - 1:
            M = M @ T(0, 0, tail['length'])
    return tuple(float(v) for v in (M @ np.array([*p, 1.0]))[:3])


def both(bone, p, *rest):
    """The same flame on the two sides, out of step."""
    x, y, z = spot(bone, p)
    return [(x, y, z, *rest), (-x, y, z, *rest[:-1], rest[-1] + 7)]
