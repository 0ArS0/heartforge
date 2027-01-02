"""The wake of the unburied (guardian/Wake.java): signs drawn on the ground, the two textures of the heart oil, the models of the lamp, its recipe and
that of the oil. The sculpture of the lamp and its picture for the bag come from looks3d/coracoes_jogo.py. usage: python gen_wake.py"""
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'src/main/resources/assets/comamigos_balance')
D = os.path.join(HERE, 'src/main/resources/data/comamigos_balance')
HANDS = ('firstperson_righthand', 'firstperson_lefthand', 'thirdperson_righthand', 'thirdperson_lefthand')


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


# ---- the signs: 15 blocks across, 16 pixels each; white, the game gives the colour
N = 240
y, x = np.mgrid[0:N, 0:N]
px, pz = (x + 0.5) / 16 - 7.5, (y + 0.5) / 16 - 7.5                       # across = x, down = z
r, a = np.hypot(px, pz), np.arctan2(px, pz)
v = np.zeros((N, N))
rng = np.random.default_rng(5)
wob = 0.05 * np.sin(a * 7) + 0.035 * np.sin(a * 17 + 1)
line = lambda d, w, k=1.0: np.maximum(v, k * (np.abs(d) < w))
v = line(r - 6.0 - wob, 0.085)
v = line(r - 5.62 - wob, 0.035, 0.7)
v = line(r - 1.05 + wob, 0.06)
v = line(r - 6.42 - wob, 0.035, 0.55)
tick = (np.abs(((a / (2 * np.pi) * 60) % 1) - 0.5) < 0.16) & (r > 5.68) & (r < 5.9)
v = np.maximum(v, 0.8 * tick)
for i in range(5):
    t = i * 2 * np.pi / 5
    along, side = px * np.sin(t) + pz * np.cos(t), px * np.cos(t) - pz * np.sin(t)
    vein = 0.16 * np.sin(along * 2.1 + i) * np.clip((6 - along) / 3, 0, 1) * np.clip((along - 1) / 1.5, 0, 1)
    v = np.maximum(v, 0.95 * ((np.abs(side - vein) < 0.05 + 0.05 * np.clip((3.4 - along) / 3, 0, 1)) & (along > 1.0) & (along < 5.1)))     # the vein that feeds each flame
    for s in (1, -1):                                                    # and where it branches
        b = along - 2.6 - 0.5 * (s > 0)
        v = np.maximum(v, 0.7 * ((np.abs(side - vein - s * b * 0.55 - s * 0.08 * np.sin(b * 5)) < 0.035) & (b > 0) & (b < 1.25)))
    v = np.where(np.hypot(px - 6 * np.sin(t), pz - 6 * np.cos(t)) < 0.62, 0, v)
    v = np.maximum(v, 1.0 * (np.abs(np.hypot(px - 6 * np.sin(t), pz - 6 * np.cos(t)) - 0.62) < 0.07))
    # between two flames, the sign of one of the five: crown, sword, bell, antler, ear of wheat
    q = t + np.pi / 5
    u, w = (px * np.cos(q) - pz * np.sin(q)) / 0.8, (px * np.sin(q) + pz * np.cos(q) - 4.35) / 0.8                                       # w grows outwards
    seg = lambda ax, ay, bx, by, th=0.09: (lambda k: np.hypot(u - ax - k * (bx - ax), w - ay - k * (by - ay)) < th)(np.clip(((u - ax) * (bx - ax) + (w - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1))
    S = {0: [(-.7, -.5, .7, -.5), (-.7, -.5, -.8, .5), (.7, -.5, .8, .5), (-.8, .5, -.35, 0), (-.35, 0, 0, .7), (0, .7, .35, 0), (.35, 0, .8, .5)],
         1: [(0, -.9, 0, .9), (-.45, .35, .45, .35), (-.12, -.7, -.12, .3), (.12, -.7, .12, .3)],
         2: [(-.7, -.6, .7, -.6), (-.6, -.6, -.4, .3), (.6, -.6, .4, .3), (-.4, .3, 0, .7), (.4, .3, 0, .7), (0, -.6, 0, -.9)],
         3: [(0, -.9, 0, -.2), (0, -.2, -.6, .3), (0, -.2, .6, .3), (-.6, .3, -.5, .9), (.6, .3, .5, .9), (-.35, .1, -.1, .6), (.35, .1, .1, .6), (-.6, .3, -.95, .6), (.6, .3, .95, .6)],
         4: [(0, -.95, 0, .9), *[(0, b, s * .4, b + .35) for b in (-.1, .2, .5) for s in (1, -1)]]}[i]
    for e in S:
        v = np.maximum(v, 0.9 * seg(*e))
heart = (px ** 2 + (pz * -1 + 0.06) ** 2 - 0.34) ** 3 - 1.0 * px ** 2 * (pz * -1 + 0.06) ** 3 * 1.15
v = np.maximum(v, 0.9 * (np.abs(heart) < 0.012) * (r < 0.85))
v = v * (0.72 + 0.28 * rng.random((N, N))) * (rng.random((N, N)) > 0.05)   # spilt by hand, over stones
pool = np.clip(1.15 - r * 1.1, 0, 1) * 0.35
al = np.clip(np.maximum(v, pool), 0, 1)
Image.fromarray(np.dstack([np.full((N, N, 3), 255, np.uint8), (np.round(al * 12) / 12 * 255).astype(np.uint8)]), 'RGBA').save(os.path.join(A, 'textures/entity/vigilia.png'))

# ---- the oil: thick, almost black, with something still burning in it. 16 by 16, and it goes round without a seam
RAMP = np.array([(28, 4, 6), (52, 8, 10), (84, 13, 14), (122, 22, 18), (168, 38, 20), (222, 84, 26), (255, 166, 62)], float)


def waves(k, n, flow):
    Y, X = np.mgrid[0:16, 0:16] * 2 * np.pi / 16
    t = 2 * np.pi * k / n
    g = np.sin(X + 1.3 * np.sin(Y + t)) + np.sin((2 * Y if flow else Y) - (2 * t if flow else t) + 1.1 * np.sin(2 * X)) + 0.7 * np.sin(2 * X - Y + t + 1)
    return (g + 2.7) / 5.4


for name, flow, n in (('oleo_de_coracao', False, 16), ('oleo_de_coracao_corrente', True, 16)):
    size = 2 if flow else 1                                              # what runs is read at twice the size
    im = np.vstack([np.tile(RAMP[np.clip((waves(k, n, flow) ** 1.7 * 7.2).astype(int), 0, 6)], (size, size, 1)) for k in range(n)]).astype(np.uint8)
    p = os.path.join(A, 'textures/block', name + '.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), 'RGBA').save(p)
    write(p + '.mcmeta', {'animation': {'frametime': 3, 'interpolate': True}})

# ---- models
for n, full in (('candeia', False), ('candeia_acesa', True)):
    m = {'parent': 'minecraft:item/generated', 'loader': 'neoforge:separate_transforms', 'textures': {'layer0': 'comamigos_balance:item/' + n},
         'base': {'parent': 'minecraft:item/generated', 'loader': 'neoforge:item_layers', 'textures': {'layer0': 'comamigos_balance:item/' + n}},
         'perspectives': {h: {'parent': 'comamigos_balance:item/heart_in_hand'} for h in HANDS}}
    if not full:
        m['overrides'] = [{'predicate': {'comamigos_balance:cheia': 1}, 'model': 'comamigos_balance:item/candeia_acesa'}]
    write(os.path.join(A, 'models/item', n + '.json'), m)

# ---- recipes
# One for each of the five: the lamp is made around his heart and comes out with one night of his oil; a heart under the press gives two.
def oil(who, amount): return {'id': 'comamigos_balance:oleo_de_coracao', 'amount': amount, 'components': {'comamigos_balance:oleo_de': who}}
for who in ('cavaleiro', 'sineiro', 'coroado', 'espantalho', 'rei', 'atlante'):
    write(os.path.join(D, 'recipe/wake/candeia_%s.json' % who), {
        'type': 'minecraft:crafting_shaped', 'category': 'misc', 'group': 'candeia', 'pattern': ['BCB', 'GLG', 'BHB'],
        'key': {'B': {'item': 'minecraft:bone_block'}, 'C': {'item': 'minecraft:chain'}, 'G': {'item': 'minecraft:gold_block'}, 'L': {'item': 'minecraft:soul_lantern'}, 'H': {'item': 'comamigos_balance:%s_heart' % who}},
        'result': {'id': 'comamigos_balance:candeia', 'count': 1, 'components': {'comamigos_balance:candeia_oleo': oil(who, 500)}}})
    write(os.path.join(D, 'recipe/wake/oleo_%s.json' % who), {
        'neoforge:conditions': [{'type': 'neoforge:mod_loaded', 'modid': 'create'}],
        'type': 'create:compacting', 'ingredients': [{'item': 'comamigos_balance:%s_heart' % who}], 'results': [oil(who, 1000)]})
    of = {'comamigos_balance:oleo_de': who}
    write(os.path.join(D, 'recipe/wake/frasco_%s.json' % who), {
        'neoforge:conditions': [{'type': 'neoforge:mod_loaded', 'modid': 'create'}], 'type': 'create:filling',
        'ingredients': [{'item': 'minecraft:glass_bottle'}, {'type': 'neoforge:components', 'amount': 500, 'fluids': 'comamigos_balance:oleo_de_coracao', 'components': of}],
        'results': [{'id': 'comamigos_balance:frasco_de_oleo_de_coracao', 'components': of}]})
    write(os.path.join(D, 'recipe/wake/frasco_%s_vazio.json' % who), {
        'neoforge:conditions': [{'type': 'neoforge:mod_loaded', 'modid': 'create'}], 'type': 'create:emptying',
        'ingredients': [{'type': 'neoforge:components', 'items': 'comamigos_balance:frasco_de_oleo_de_coracao', 'components': of}],
        'results': [{'id': 'minecraft:glass_bottle'}, oil(who, 500)]})
print('ok')

# ---- the flask: a squat glass wound with black wire, the oil up to the shoulder and an ember alive in it
FLASK = '''
................
......rrR.......
......rRd.......
.....wkkkw......
......g.G.......
......gaG.......
.....gaabG......
....wkkwkkkw....
...gabcddcabG...
...gbcdeedcaG...
...kwkkdedkwk...
...gwbcddcbaG...
...Gabbccb.aG...
....Gaabb.aG....
.....GGGGG......
................'''.split()
PAINT = {'r': (122, 30, 26), 'R': (92, 18, 20), 'd': (200, 70, 28), 'w': (118, 116, 124), 'k': (46, 44, 52), 'g': (196, 214, 226), 'G': (112, 138, 160),
         'a': (40, 6, 9), 'b': (74, 11, 13), 'c': (128, 24, 18), 'e': (255, 176, 70)}
im = np.zeros((16, 16, 4), np.uint8)
for j, row in enumerate(FLASK):
    for i, ch in enumerate(row):
        if ch in PAINT:
            im[j, i] = (*PAINT[ch], 255)
Image.fromarray(im, 'RGBA').save(os.path.join(A, 'textures/item/frasco_de_oleo_de_coracao.png'))
write(os.path.join(A, 'models/item/frasco_de_oleo_de_coracao.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'comamigos_balance:item/frasco_de_oleo_de_coracao'}})

# ---- the bucket of oil, and an egg of each of the five for who builds
write(os.path.join(A, 'models/item/balde_de_oleo_de_coracao.json'), {'parent': 'neoforge:item/bucket', 'loader': 'neoforge:fluid_container', 'fluid': 'comamigos_balance:oleo_de_coracao'})
for who in ('cavaleiro_sem_juramento', 'sineiro_afogado', 'coroado_do_inverno', 'guarda_da_seara', 'rei_nao_posto', 'o_peso_do_ceu', 'o_que_dormia_na_pedra', 'a_forja_de_coracoes'):
    write(os.path.join(A, 'models/item/%s_spawn_egg.json' % who), {'parent': 'minecraft:item/template_spawn_egg'})
