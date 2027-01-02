"""The whole Warden as a cloud of points and his scythe as a field of distances, for espantalho_livre.js.
usage: python espantalho_livre.py <client jar> <out.json>"""
import base64
import json
import os
import sys

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cavaleiro_rig as R  # noqa: E402
import espantalho_rig as Z  # noqa: E402

PAD = 9
b64 = lambda a: base64.b64encode(a.tobytes()).decode()


def field(solid):
    """Distance from every cell to the nearest full one, up to PAD."""
    D = np.full(solid.shape, float(PAD) ** 2, np.float32)
    n = solid.shape
    for off in np.ndindex(*(2 * PAD + 1,) * 3):
        o = np.array(off) - PAD
        d = float(o @ o)
        if d >= PAD * PAD:
            continue
        a = tuple(slice(max(0, k), n[i] + min(0, k)) for i, k in enumerate(o))
        b = tuple(slice(max(0, -k), n[i] + min(0, -k)) for i, k in enumerate(o))
        q = D[a]
        q[solid[b] & (q > d)] = d
    return np.sqrt(D)


if __name__ == '__main__':
    keep = []
    Z.build(sys.argv[1], keep)
    rng, P, B, W, soft, out = np.random.default_rng(3), [], [], [], [], {}
    for name, p, F, rgb, kind in keep:
        if name.startswith(('voo', 'asa')) or name == 'strip':
            continue
        vox = np.argwhere(p.m > 0)
        at = vox + p.o + 0.5
        if name == 'scythe':
            lo, hi = vox.min(0) - PAD, vox.max(0) + PAD + 1
            g = np.zeros(hi - lo, bool)
            g[tuple((vox - lo).T)] = True
            out['foice'] = {'n': [int(k) for k in g.shape], 'o': [float(k) for k in lo + p.o], 'd': b64(np.round(field(g) * 16).astype(np.uint8)), 'p': np.round(at[rng.random(len(at)) < 0.25], 1).tolist()}
            continue
        on = rng.random(len(vox)) < (0.5 if len(vox) < 4000 else 0.2)
        b, w = Z.binding(name, at[on])
        P.append(at[on]), B.append(b), W.append(w), soft.append(np.full(on.sum(), name in {s.name for s in R.Soft.all}))
        print(name, len(vox), int(on.sum()))
    P, B, W, soft = map(np.concatenate, (P, B, W, soft))
    out |= {'N': len(P), 'P': b64(P.astype(np.float32)), 'B': b64(B.astype(np.uint8)), 'W': b64(W.astype(np.float32)), 'S': b64(soft.astype(np.uint8))}
    json.dump(out, open(sys.argv[2], 'w'))
    print('pontos', len(P), 'foice', out['foice']['n'], len(out['foice']['p']))
