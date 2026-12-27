"""Takes the race forms into the game, for the preview command (/linhagem, client.LineageGallery): stages 0-9 and the
Manifestação of each race, one gzipped file per form in src/main/resources/heartforge_gallery/formas.
The shapes are kept apart by bone, so that they follow the wearer's body.
usage: python -X utf8 looks3d/export_beyond.py [race...]

Also writes animacoes.json: the default clips of anims.py, by skeleton.

File, big endian: skin (0 creature of its own, 1 whole wearer, 2 no legs), name, kind of skeleton, bones (name, parent, pivot in px,
group, own axes or none), meshes. Every mesh hangs from a bone, placed by a matrix in the px of the standing body. Coordinates: 1/128 px."""
import json
import gzip
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'drac3d'), str(HERE)]
import forms as G  # noqa: E402

OUT = HERE.parent / 'src/main/resources/heartforge_gallery/formas'
WINGS = HERE.parent / 'src/main/resources/heartforge_wings'
PIECE, FIRE = range(2)
HUG, SOLID, GLOW, SKIN = range(4)
EXTRA = {'': 0, 'sempre': 1, 'elmo': 2}                                  # 1: over a helmet too; 2: only over a helmet; 3: loose, no armour hides it
BASE_NAMES = {'fallen': G.fallen.NAMES, 'draconico': ('Escamado', 'Despertar', 'Ascendente', 'Ápice')}
NB6 = G.look.NB6
DV = G.look.DV


def rests():
    """Where the pieces of each part of the wearer are placed at rest (LineageGallery.REST is the same)."""
    T, R, Sc = G.beyond.T, G.beyond.R, G.beyond.Sc
    return {'head': T(0, 28, 0) @ Sc(1.03), 'body': T(0, 18, 0), 'arm_r': T(5, 22, 0) @ R(2, .07) @ T(1, -4, 0), 'arm_l': T(-5, 22, 0) @ R(2, -.07) @ T(-1, -4, 0),
            'leg_r': T(2, 6, 0), 'leg_l': T(-2, 6, 0)}


def pack(qs):
    """Quads: 4 corners, face, colour."""
    out = bytearray(struct.pack('>i', len(qs)))
    for corners, d, col in qs:
        a, b, c = (np.array(corners[i], float) for i in (0, 1, 2))
        assert np.dot(np.cross(b - a, c - a), d) > 0, 'face inside out'
        out += struct.pack('>12h4B', *(round(v * 128) for p in corners for v in p), NB6.index(tuple(int(v) for v in d)), *(int(v) for v in col[:3]))
    return bytes(out)


def layers(P, ramps, glow):
    yield HUG, DV.quads(P.faces('hug', ramps))
    yield SOLID, DV.quads(P.faces('out', ramps))
    yield GLOW, DV.quads(P.glow_faces(glow), 0.0625)
    if hasattr(P, 'faces_skin'):
        yield SKIN, [(c, d, (round(255 * s),) * 3) for c, d, s in G.look.skin_quads(P)]


def text(s):
    b = s.encode()
    return struct.pack('>B', len(b)) + b


def meshes(key, t, form, mod, bones, where):
    index, rest, whole = {b[0]: i for i, b in enumerate(bones)}, rests(), form['skin'] == 0

    def piece(on, extra, P, M, axis='y', w=0.0, swing=0.0):
        for lay, qs in layers(P, mod.RAMPS, mod.GLOW):
            if qs:
                yield struct.pack('>4B12fc2f', PIECE, on, extra, lay, *(float(v) for v in M[:3].reshape(-1)), axis.encode(), w, swing) + pack(qs)

    def settle(P):                                                       # the noise of the whole first: what is cut from it keeps its colours
        for lay in ('hug', 'out'):
            P.faces(lay, mod.RAMPS)
    for name, P in (form['parts'] or {}).items():
        if name == 'tail':
            for k, (S, M) in enumerate(zip(P, G.rig.tail_rest(form['tail']))):
                yield from piece(index['tail%d' % k], 0, S, M)
            continue
        bone, _, extra = name.partition('@')
        if extra in EXTRA:                                               # not the Ent's forest mask: a power, not a stage
            yield from piece(index[bone], EXTRA[extra], P, rest[bone])
    for P, M, axis, w, swing in form['moves']:
        if whole and P.name in G.rig.WHOLE:
            settle(P)
            for i, Q in G.rig.split(key, P):
                yield from piece(i, 3, Q, M)
        elif P.name.startswith(('asa', 'luar')):
            settle(P)
            for on, Q in G.rig.wing_split(P):
                yield from piece(index[on], 3, Q, M)
        else:
            yield from piece(index[G.hangs(P.name, whole)], 3, P, M, axis, w, swing)
    if key == 'elfo' and t == 'M':
        yield from piece(index['flecha'], 0, G.rig.arrow(), G.beyond.Sc(2.0))
    for fl in form.get('fire', ()):
        on = G.rig.bone_at(key, fl[:3]) if whole else index[where.get(tuple(round(v, 4) for v in fl[:3]), 'raiz')]
        yield struct.pack('>4B3f', FIRE, on, G.fire.FRAMES, SOLID, *(float(v) for v in fl[:3])) + b''.join(
            pack([([tuple(c - f for c, f in zip(p, fl[:3])) for p in pts], d, col) for pts, d, col, _ in qs]) for qs in G.fire.frames([fl]))


def joints(bones):
    return b''.join(text(n) + struct.pack('>b3f', parent, *(float(v) for v in at)) + text(group) + struct.pack('>B', len(axes)) + b''.join(struct.pack('>9f', *a) for a in axes)
                    for n, parent, at, group, _, *axes in bones)


def make(job):
    key, t = job
    where = {}
    G.rig.watch(G.fire, where)
    G.voxlib._h.clear()                                                  # same noise, same shapes every time
    G.voxlib._rng.seed(11)
    mod = {'draconico': DV, 'demon': G.fiend, 'ent': G.ent, 'elfo': G.elf, 'fallen': G.fallen}[key]
    build = G.elf.game if key == 'elfo' else mod.build
    base = [build(k) for k in G.BASE]
    if t in G.BASE:
        parts = dict(base[t])
        tail = None
        if key == 'draconico':
            n, _, _, length = DV.TAIL[t]
            tail = {'segments': n, 'length': length, 'base': DV.TAIL_BASE, 'anim': {'base': -1.0, 'curl': 0.10, 'curl_k': 0.012, 'lift': 0.55, 'sway': 1.0}}
        elif key == 'demon':
            tail = G.fiend.tail_info(t)
        form = {'parts': parts, 'tail': tail, 'skin': 1, 'moves': G.drac_wings.wings(t) if key == 'draconico' else []}
        if key == 'draconico':
            mod = G.drac_beyond                                          # the same colours and those of the skin of the wings
        name = BASE_NAMES.get(key, ('Base', 'Evoluído', 'Ascendido', 'Ápice'))[t]
    else:
        mod = G.PAST[key]
        form = mod.form(t)
        name = mod.NAMES[t]
    bones = G.rig.bones_of(key, form) if form['skin'] == 0 else G.rig.human(form)
    head = struct.pack('>B', form['skin']) + text(name) + text(G.anims.kind(key, form, t)) + struct.pack('>B', len(bones))
    head += joints(bones)
    body = list(meshes(key, t, form, mod, bones, where))
    data = gzip.compress(head + struct.pack('>H', len(body)) + b''.join(body), 9, mtime=0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ('%s_%s.gz' % (key, str(t).lower()))).write_bytes(data)
    lost = [f[:3] for f in form.get('fire', ()) if tuple(round(v, 4) for v in f[:3]) not in where] if form['skin'] else []
    if key == 'draconico' and t in G.BASE:                               # the wings alone, for the game itself (client.DragonWings)
        only = {'parts': {}, 'tail': None, 'skin': 1, 'moves': form['moves']}
        bones = G.rig.human(only)
        head = struct.pack('>B', 1) + text(name) + text(key) + struct.pack('>B', len(bones)) + joints(bones)
        body2 = list(meshes(key, t, only, mod, bones, where))
        WINGS.mkdir(parents=True, exist_ok=True)
        (WINGS / ('draconico_%d.gz' % t)).write_bytes(gzip.compress(head + struct.pack('>H', len(body2)) + b''.join(body2), 9, mtime=0))
    return '%s %s (%s): %d pieces, %d kB%s' % (key, t, name, len(body), len(data) // 1024, '; flames off the body: %d' % len(lost) if lost else '')


if __name__ == '__main__':
    jobs = [(k, t) for k in (sys.argv[1:] or G.KEYS) for t in (*G.BASE, *range(4, 10), 'M')]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT.parent / 'animacoes.json').write_text(json.dumps(G.anims.everything(), ensure_ascii=False, separators=(',', ':')), encoding='utf8', newline='\n')
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) * 2 // 3)) as pool:
        for line in pool.map(make, jobs):
            print(line, flush=True)
