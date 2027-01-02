"""Loot of the places where the guardians live, and what those who walk their cellars carry.

Reads : nothing (the numbers are here). `--conta` also reads structure/moradas/*.nbt and, when given, jars with chest tables to compare with.
Writes: data/comamigos_balance/loot_table/moradas/<place>/{comum,reserva,tesouro}.json and loot_table/moradas/equip/<place>.json
Run   : python gen_moradas.py            then look at the git diff
        python gen_moradas.py --conta [client.jar] [mod.jar ...]   expected content per chest and per place (docs/BALANCEAMENTO.md)

The older tables (loot_table/chests/<place>.json) belong to the one chest each place already had and are not touched: places that exist in worlds use them."""
import glob
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'src/main/resources/data/comamigos_balance/loot_table/moradas')
STRUCTURES = os.path.join(HERE, 'src/main/resources/data/comamigos_balance/structure/moradas')
ORDER = ['torre', 'capela', 'circulo', 'seara', 'poco', 'praca', 'nave']           # eras II to VIII: the step of the scale is the place in this list

# what lay about in each place before it died: (item, weight, least, most)
STUFF = {
    'torre': [('bread', 3, 1, 3), ('arrow', 4, 3, 8), ('coal', 3, 1, 4), ('string', 2, 1, 3), ('leather', 2, 1, 2), ('candle', 1, 1, 2), ('paper', 1, 1, 3)],
    'capela': [('cod', 3, 1, 3), ('string', 3, 1, 3), ('candle', 3, 1, 3), ('bone', 2, 1, 3), ('kelp', 2, 2, 5), ('prismarine_crystals', 1, 1, 3), ('copper_ingot', 2, 1, 4)],
    'circulo': [('bone', 3, 1, 4), ('leather', 3, 1, 3), ('snowball', 2, 2, 6), ('sweet_berries', 3, 1, 4), ('rabbit_hide', 2, 1, 2), ('flint', 2, 1, 3), ('candle', 1, 1, 2)],
    'seara': [('wheat', 4, 2, 6), ('wheat_seeds', 2, 2, 5), ('carrot', 2, 1, 3), ('string', 2, 1, 3), ('apple', 2, 1, 2), ('bone_meal', 2, 2, 5), ('leather', 1, 1, 2)],
    'poco': [('clay_ball', 2, 2, 6), ('bone', 3, 1, 3), ('candle', 2, 1, 3), ('glass_bottle', 3, 1, 3), ('dried_kelp', 2, 1, 4), ('gold_nugget', 3, 2, 6), ('blue_dye', 1, 1, 3)],
    'praca': [('bread', 3, 1, 3), ('candle', 2, 1, 3), ('paper', 2, 1, 4), ('book', 1, 1, 1), ('arrow', 3, 3, 8), ('coal', 2, 1, 4), ('amethyst_shard', 1, 1, 2)],
    'nave': [('coal', 4, 2, 6), ('iron_nugget', 3, 3, 9), ('gold_nugget', 2, 3, 8), ('bone', 2, 1, 4), ('blaze_powder', 1, 1, 2), ('magma_cream', 2, 1, 2), ('arrow', 2, 4, 9)],
}
# a thing to remember the place by: (patterns are only looks), and a tool somebody left there, never better than iron
KEEP = {
    'torre': ('sentry_armor_trim_smithing_template', ['iron_sword', 'bow', 'shield']), 'capela': ('coast_armor_trim_smithing_template', ['fishing_rod', 'iron_chestplate', 'iron_pickaxe']),
    'circulo': ('raiser_armor_trim_smithing_template', ['leather_boots', 'iron_axe', 'bow']), 'seara': ('wayfinder_armor_trim_smithing_template', ['iron_hoe', 'iron_boots', 'crossbow']),
    'poco': ('dune_armor_trim_smithing_template', ['golden_helmet', 'golden_sword', 'iron_shovel']), 'praca': ('shaper_armor_trim_smithing_template', ['iron_chestplate', 'iron_leggings', 'crossbow']),
    'nave': ('rib_armor_trim_smithing_template', ['iron_axe', 'iron_chestplate', 'iron_pickaxe']),
}
#            chance and number of diamonds: in the store room, and in the hidden one
DIAMONDS = [((0, 0, 0), (.5, 1, 1)), ((.15, 1, 1), (.8, 1, 1)), ((.25, 1, 1), (1, 1, 2)), ((.35, 1, 1), (1, 1, 2)), ((.5, 1, 1), (1, 1, 3)), ((.6, 1, 2), (1, 2, 3)), ((1, 1, 2), (1, 2, 4))]
# who carries what: (hand or body, weight of nothing, choices)
EQUIP = {
    'torre_skeleton': [('mainhand', 0, ['bow']), ('head', 2, ['chainmail_helmet', 'leather_helmet'])],
    'torre_zombie': [('mainhand', 2, ['iron_sword', 'stone_sword']), ('head', 2, ['iron_helmet', 'chainmail_helmet']), ('chest', 3, ['chainmail_chestplate'])],
    'capela_drowned': [('mainhand', 4, ['fishing_rod']), ('head', 3, ['leather_helmet']), ('legs', 3, ['chainmail_leggings'])],
    'circulo_stray': [('mainhand', 0, ['bow']), ('chest', 2, ['leather_chestplate']), ('feet', 1, ['leather_boots'])],
    'seara_zombie': [('mainhand', 2, ['iron_hoe', 'wooden_hoe']), ('head', 2, ['carved_pumpkin'])],
    'poco_husk': [('mainhand', 2, ['golden_sword']), ('head', 2, ['golden_helmet']), ('chest', 4, ['golden_chestplate'])],
    'praca_bogged': [('mainhand', 0, ['bow']), ('head', 2, ['chainmail_helmet'])],
    'praca_zombie': [('mainhand', 2, ['iron_sword', 'iron_shovel']), ('head', 2, ['iron_helmet']), ('chest', 2, ['chainmail_chestplate'])],
    'nave_wither_skeleton': [('mainhand', 0, ['stone_sword']), ('chest', 3, ['chainmail_chestplate'])],
}


def n(lo, hi): return lo if lo == hi else {'type': 'minecraft:uniform', 'min': lo, 'max': hi}


def item(name, weight=1, lo=1, hi=1, *more):
    e = {'type': 'minecraft:item', 'name': f'minecraft:{name}', 'weight': weight}; f = ([] if lo == hi == 1 else [{'function': 'minecraft:set_count', 'count': n(lo, hi)}]) + list(more)
    return {**e, 'functions': f} if f else e


def pool(rolls, *entries, chance=None):
    return {'rolls': rolls, 'entries': list(entries), **({'conditions': [{'condition': 'minecraft:random_chance', 'chance': round(chance, 3)}]} if chance is not None and chance < 1 else {})}


def charm(lo, hi): return {'function': 'minecraft:enchant_with_levels', 'levels': n(lo, hi), 'options': '#minecraft:on_random_loot'}


def nothing(w): return {'type': 'minecraft:empty', 'weight': w}


def chests(name):
    L = ORDER.index(name); stuff = [item(*s) for s in STUFF[name]]; trim, tools = KEEP[name]; (c1, a1, b1), (c2, a2, b2) = DIAMONDS[L]
    yield 'comum', [pool(n(2, 4), *stuff), pool(1, nothing(5), item('iron_ingot', 3, 1, 2 + L // 3), item('gold_nugget', 2, 2, 6 + L), item('emerald', 1))]
    yield 'reserva', [pool(n(2, 3), *stuff), pool(1, item('iron_ingot', 1, 2, 5 + L // 2)), pool(1, item('gold_ingot', 2, 1, 3 + L // 2), item('lapis_lazuli', 1, 3, 8), item('redstone', 1, 3, 8)), pool(1, item('emerald', 1, 1, 2 + L // 3)),
                      pool(1, item('book', 1, 1, 1, charm(6 + 2 * L, 12 + 2 * L)), chance=.5), *([pool(1, item('diamond', 1, a1, b1), chance=c1)] if c1 else [])]
    yield 'tesouro', [pool(n(1, 2), *stuff), pool(1, item('iron_ingot', 1, 3, 6 + L)), pool(1, item('gold_ingot', 1, 2, 5 + L)), pool(1, item('emerald', 1, 2, 4 + L // 2)), pool(1, item('diamond', 1, a2, b2), chance=c2),
                      pool(1, item('book', 1, 1, 1, charm(10 + 2 * L, 16 + 2 * L))), pool(1, *(item(t, 1, 1, 1, charm(8 + 2 * L, 14 + 2 * L)) for t in tools), chance=.5), pool(1, item('golden_apple'), chance=.2 + .05 * L),
                      pool(1, item('experience_bottle', 1, 2, 4 + L // 2)), pool(1, item(trim), chance=.25), *([pool(1, item('netherite_scrap'), chance=.35)] if name == 'nave' else [])]


def wear(rows):
    return [pool(1, *([nothing(w)] if w else []), *(item(c) for c in choices)) for _, w, choices in rows]


def write(path, kind, pools):
    path = os.path.join(OUT, path + '.json'); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f: json.dump({'type': f'minecraft:{kind}', 'pools': pools}, f, indent=1); f.write('\n')


# ---- what it all comes to
def mean(v):
    if isinstance(v, (int, float)): return v
    if 'min' in v: return (mean(v['min']) + mean(v['max'])) / 2
    return mean(v.get('value', v.get('n', 1)) if 'p' not in v else v['n'] * v['p'])


WATCH = ['iron_ingot', 'gold_ingot', 'emerald', 'diamond', 'golden_apple', 'enchanted_golden_apple', 'netherite_scrap', 'encantado', 'armadura/arma de diamante']


def expect(table, read, deep=0):
    """Mean number of each thing in one opening. Conditions other than plain chance count as always true."""
    out = {}
    for p in table.get('pools', []):
        k = mean(p.get('rolls', 1)); total = sum(e.get('weight', 1) for e in p['entries'])
        for c in p.get('conditions', []): k *= c.get('chance', 1) if isinstance(c.get('chance', 1), (int, float)) else 1
        for e in p['entries']:
            w = k * e.get('weight', 1) / total; kind = e['type'].split(':')[-1]
            for c in e.get('conditions', []): w *= c.get('chance', 1) if isinstance(c.get('chance', 1), (int, float)) else 1
            if kind == 'loot_table' and deep < 4:
                t = e['value'] if isinstance(e.get('value'), dict) else read(e.get('value') or e.get('name'))
                for i, q in expect(t or {}, read, deep + 1).items(): out[i] = out.get(i, 0) + q * w
            if kind != 'item': continue
            c = 1; magic = False
            for f in e.get('functions', []):
                g = f['function'].split(':')[-1]
                if g == 'set_count': c = mean(f['count'])
                magic |= g.startswith('enchant')
            i = e['name'].split(':')[-1]; i = {'diamond_block': 'diamond', 'iron_block': 'iron_ingot', 'gold_block': 'gold_ingot', 'emerald_block': 'emerald'}.get(i, i)
            if i != e['name'].split(':')[-1]: c *= 9
            out[i] = out.get(i, 0) + c * w
            if magic: out['encantado'] = out.get('encantado', 0) + w
            if re.match(r'diamond_(sword|axe|pickaxe|shovel|hoe|helmet|chestplate|leggings|boots|horse)', i): out['armadura/arma de diamante'] = out.get('armadura/arma de diamante', 0) + w
    return out


def count(jars):
    import gzip
    row = lambda name, e: print(f'{name:58}' + ''.join(f'{e.get(w, 0):9.2f}' for w in WATCH))
    print(f'{"":58}' + ''.join(f'{w[:8]:>9}' for w in WATCH))
    def own(name):
        with open(os.path.join(OUT, '..', name.split(':')[-1] + '.json'), encoding='utf8') as f: return json.load(f)
    for name in ORDER:
        raw = gzip.open(os.path.join(STRUCTURES, name + '.nbt')).read(); whole = {}
        for t in ('chests/' + name, *(f'moradas/{name}/{k}' for k in ('comum', 'reserva', 'tesouro')), 'chests/jarros'):
            k = len(re.findall(re.escape(f'comamigos_balance:{t}'.encode()) + rb'(?![a-z_])', raw))
            if not k: continue
            e = expect(own(t), lambda q: None); row(f'  {t} (x{k})', e)
            for i, q in e.items(): whole[i] = whole.get(i, 0) + q * k
        row(f'{name}: a morada inteira, uma pessoa', whole)
    for jar in jars:
        z = zipfile.ZipFile(jar); names = {m: m for m in z.namelist() if re.match(r'data/[^/]+/loot_table/.*\.json$', m)}
        def read(q):
            ns, p = q.split(':') if ':' in q else ('minecraft', q); m = f'data/{ns}/loot_table/{p}.json'
            return json.loads(z.read(m)) if m in names else None
        for m in sorted(names):
            if 'chest' not in m and 'treasure' not in m: continue
            try: row(re.sub(r'^data/|loot_table/|\.json$', '', m)[-58:], expect(json.loads(z.read(m)), read))
            except Exception as x: print('  nao lido', m, type(x).__name__)


if __name__ == '__main__':
    if '--conta' in sys.argv: count([j for a in sys.argv[2:] for j in (glob.glob(a) or [a])]); sys.exit()
    for name in ORDER:
        for kind, pools in chests(name): write(f'{name}/{kind}', 'chest', pools)
    for name, rows in EQUIP.items(): write(f'equip/{name}', 'equipment', wear(rows))
