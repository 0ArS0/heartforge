"""Bolsas de recompensa das quests (Comum .. Mítica): one source of truth for

 - the loot tables  data/comamigos_balance/loot_table/bags/<r>.json   (what is actually rolled when a bag is opened);
 - BagContents.java (generated)  the same list, for the tooltip (chances) and the opening animation (item quality);
 - item models + placeholder textures (art/loot_bag_<r>.png wins when it exists);
 - bags_lang.json  names/messages, merged into the lang files by gen_assets.py.

A bag always gives exactly 3 items, one per slot: Suprimento (food, potions, travel), Material (ingots, gems) and
Tesouro (experience, books, ink, backpacks, artifacts). Each slot is one weighted roll, so the three are always
different. Few units of each, lots of variety. Each entry has a quality (c comum, u bom, r raro, j prêmio) used by the
opening animation (card glow, sound) - the rarest entry of a slot is the jackpot.
Each rarity only holds what is safe at the earliest tier it can be earned (see RARITIES and gen_quests): materials
never skip a tier heart ingredient, and tier-locked gear (artifacts, elytra) appears at most one tier early.
usage: python gen_bags.py
"""
import json, os, struct, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src/main/resources')
A = os.path.join(RES, 'assets/comamigos_balance')
D = os.path.join(RES, 'data/comamigos_balance')
JAVA = os.path.join(HERE, 'src/main/java/dev/porting/balance/tier/BagContents.java')
ART = os.path.join(HERE, 'art')

# key, name, colour (name/texture/animation), earliest tier it can be earned
RARITIES = [
    ('comum',    'Bolsa Comum',    0xC9C2B4, 0),
    ('incomum',  'Bolsa Incomum',  0x5BD45B, 1),
    ('rara',     'Bolsa Rara',     0x4D8DFF, 1),
    ('epica',    'Bolsa Épica',    0xB04DFF, 4),
    ('lendaria', 'Bolsa Lendária', 0xFFA928, 6),
    ('mitica',   'Bolsa Mítica',   0xFF3B5C, 8),
]
SLOTS = [('suprimento', 'Suprimento'), ('material', 'Material'), ('tesouro', 'Tesouro')]

# tier-locked artifacts (curios), from the tier tags: tier -> list
ARTIFACTS = {
    1: ['anglers_hat', 'cowboy_hat', 'novelty_drinking_hat', 'plastic_drinking_hat', 'snorkel', 'villager_hat'],
    2: ['antidote_vessel', 'aqua_dashers', 'bunny_hoppers', 'charm_of_shrinking', 'charm_of_sinking', 'digging_claws',
        'feral_claws', 'flippers', 'helium_flamingo', 'kitty_slippers', 'night_vision_goggles', 'onion_ring',
        'pickaxe_heater', 'pocket_piston', 'rooted_boots', 'running_shoes', 'snowshoes', 'steadfast_spikes',
        'strider_shoes', 'umbrella', 'universal_attractor'],
    3: ['cloud_in_a_bottle', 'cross_necklace', 'crystal_heart', 'fire_gauntlet', 'flame_pendant', 'golden_hook',
        'lucky_scarf', 'obsidian_skull', 'panic_necklace', 'power_glove', 'scarf_of_invisibility', 'shock_pendant',
        'superstitious_hat', 'thorn_pendant', 'withered_bracelet'],
    4: ['chorus_totem', 'vampiric_glove', 'warp_drive'],
}


def arts(lo, hi):
    return [f'artifacts:{a}' for t in range(lo, hi + 1) for a in ARTIFACTS.get(t, [])]


# (entry, count, weight, quality)   entry: item id | 'potion:<id>' | 'book:<levels>' | 'treasure:<levels>' | 'artifact:<lo>-<hi>'
BAGS = {
    'comum': {
        'suprimento': [
            ('minecraft:bread', 3, 20, 'c'), ('minecraft:cooked_beef', 2, 18, 'c'), ('minecraft:torch', 6, 14, 'c'),
            ('farmersdelight:beef_stew', 1, 12, 'c'), ('minecraft:golden_carrot', 2, 9, 'u'),
            ('potion:minecraft:healing', 1, 8, 'u'), ('potion:minecraft:night_vision', 1, 7, 'u'),
            ('waystones:return_scroll', 1, 5, 'r'), ('minecraft:golden_apple', 1, 2, 'j'),
        ],
        'material': [
            ('minecraft:iron_ingot', 2, 22, 'c'), ('minecraft:copper_ingot', 4, 18, 'c'), ('create:andesite_alloy', 3, 15, 'c'),
            ('minecraft:coal', 4, 14, 'c'), ('minecraft:leather', 3, 10, 'c'), ('minecraft:gold_ingot', 2, 10, 'u'),
            ('minecraft:lapis_lazuli', 3, 6, 'u'), ('minecraft:emerald', 1, 4, 'r'), ('minecraft:diamond', 1, 1, 'j'),
        ],
        'tesouro': [
            ('minecraft:experience_bottle', 2, 26, 'c'), ('create:experience_nugget', 4, 14, 'c'), ('minecraft:lead', 1, 10, 'c'),
            ('book:5', 1, 10, 'u'), ('minecraft:emerald', 2, 10, 'u'), ('minecraft:name_tag', 1, 8, 'u'),
            ('minecraft:spyglass', 1, 6, 'u'), ('minecraft:saddle', 1, 6, 'u'), ('minecraft:music_disc_pigstep', 1, 3, 'r'),
            ('minecraft:golden_apple', 1, 3, 'r'), ('artifact:1-1', 1, 2, 'j'),
        ],
    },
    'incomum': {
        'suprimento': [
            ('farmersdelight:steak_and_potatoes', 1, 18, 'c'), ('farmersdelight:beef_stew', 2, 16, 'c'),
            ('minecraft:golden_carrot', 4, 16, 'c'), ('potion:minecraft:healing', 1, 12, 'c'),
            ('potion:minecraft:swiftness', 1, 10, 'u'), ('potion:minecraft:fire_resistance', 1, 8, 'u'),
            ('potion:minecraft:regeneration', 1, 8, 'u'), ('minecraft:ender_pearl', 1, 8, 'u'),
            ('waystones:return_scroll', 1, 6, 'u'), ('minecraft:golden_apple', 1, 4, 'j'),
        ],
        'material': [
            ('minecraft:iron_ingot', 4, 20, 'c'), ('create:zinc_ingot', 2, 15, 'c'), ('create:andesite_alloy', 4, 15, 'c'),
            ('minecraft:gold_ingot', 3, 14, 'c'), ('minecraft:redstone', 6, 12, 'c'), ('minecraft:lapis_lazuli', 5, 10, 'c'),
            ('minecraft:amethyst_shard', 3, 8, 'u'), ('create:rose_quartz', 2, 6, 'u'), ('iceandfire:sapphire_gem', 1, 6, 'u'),
            ('minecraft:emerald', 2, 8, 'u'), ('minecraft:diamond', 1, 3, 'j'),
        ],
        'tesouro': [
            ('minecraft:experience_bottle', 4, 24, 'c'), ('book:10', 1, 16, 'u'), ('irons_spellbooks:common_ink', 1, 12, 'c'),
            ('irons_spellbooks:arcane_essence', 2, 12, 'c'), ('minecraft:name_tag', 1, 8, 'u'),
            ('sophisticatedbackpacks:upgrade_base', 1, 6, 'u'), ('sophisticatedbackpacks:backpack', 1, 0.3, 'j'),
            ('artifact:1-1', 1, 4, 'r'), ('minecraft:diamond', 1, 3, 'j'),
        ],
    },
    'rara': {
        'suprimento': [
            ('farmersdelight:steak_and_potatoes', 2, 16, 'c'), ('minecraft:golden_carrot', 6, 14, 'c'),
            ('potion:minecraft:strong_healing', 1, 12, 'c'), ('minecraft:golden_apple', 1, 12, 'u'),
            ('potion:minecraft:long_regeneration', 1, 10, 'u'), ('potion:minecraft:strength', 1, 10, 'u'),
            ('minecraft:ender_pearl', 2, 10, 'c'), ('farmersdelight:roast_chicken_block', 1, 8, 'u'),
            ('potion:minecraft:long_fire_resistance', 1, 6, 'u'), ('minecraft:enchanted_golden_apple', 1, 1, 'j'),
        ],
        'material': [
            ('minecraft:diamond', 1, 20, 'c'), ('create:brass_ingot', 2, 16, 'c'), ('minecraft:gold_ingot', 4, 16, 'c'),
            ('minecraft:emerald', 3, 14, 'c'), ('minecraft:obsidian', 4, 10, 'c'), ('minecraft:diamond', 2, 8, 'u'),
            ('minecraft:heart_of_the_sea', 1, 2, 'j'),
        ],
        'tesouro': [
            ('minecraft:experience_bottle', 6, 20, 'c'), ('book:20', 1, 18, 'u'), ('irons_spellbooks:uncommon_ink', 1, 12, 'c'),
            ('irons_spellbooks:arcane_essence', 4, 12, 'c'), ('sophisticatedbackpacks:upgrade_base', 2, 10, 'c'),
            ('artifact:1-2', 1, 8, 'r'), ('irons_spellbooks:upgrade_orb', 1, 5, 'r'),
            ('sophisticatedbackpacks:iron_backpack', 1, 0.3, 'j'), ('waystones:warp_stone', 1, 3, 'j'),
            ('minecraft:totem_of_undying', 1, 3, 'j'),
        ],
    },
    'epica': {
        'suprimento': [
            ('minecraft:golden_apple', 2, 18, 'c'), ('potion:minecraft:strong_strength', 1, 12, 'c'),
            ('potion:minecraft:strong_regeneration', 1, 12, 'c'), ('potion:minecraft:long_fire_resistance', 1, 12, 'c'),
            ('potion:minecraft:strong_healing', 1, 12, 'c'), ('farmersdelight:roast_chicken_block', 1, 10, 'c'),
            ('create:blaze_cake', 1, 8, 'u'), ('minecraft:totem_of_undying', 1, 5, 'r'),
            ('minecraft:enchanted_golden_apple', 1, 3, 'j'),
        ],
        'material': [
            ('minecraft:diamond', 2, 20, 'c'), ('minecraft:blaze_rod', 3, 16, 'c'), ('minecraft:emerald_block', 1, 14, 'c'),
            ('create:precision_mechanism', 1, 14, 'c'), ('minecraft:echo_shard', 1, 8, 'u'), ('minecraft:ghast_tear', 2, 8, 'u'),
            ('minecraft:netherite_scrap', 1, 8, 'r'), ('minecraft:heart_of_the_sea', 1, 4, 'r'),
            ('minecraft:diamond_block', 1, 2, 'j'),
        ],
        'tesouro': [
            ('book:30', 1, 20, 'c'), ('minecraft:experience_bottle', 10, 18, 'c'), ('irons_spellbooks:rare_ink', 1, 14, 'c'),
            ('irons_spellbooks:upgrade_orb', 1, 12, 'u'), ('artifact:2-3', 1, 12, 'r'), ('comamigos_balance:respec_tome', 1, 4, 'r'), ('waystones:warp_stone', 1, 6, 'r'),
            ('sophisticatedbackpacks:gold_backpack', 1, 0.3, 'j'), ('irons_spellbooks:epic_ink', 1, 4, 'j'),
        ],
    },
    'lendaria': {
        'suprimento': [
            ('minecraft:golden_apple', 3, 20, 'c'), ('minecraft:totem_of_undying', 1, 18, 'u'),
            ('potion:minecraft:strong_strength', 1, 12, 'c'), ('potion:minecraft:strong_regeneration', 1, 12, 'c'),
            ('potion:minecraft:long_slow_falling', 1, 8, 'c'), ('potion:minecraft:long_invisibility', 1, 8, 'c'),
            ('minecraft:enchanted_golden_apple', 1, 8, 'j'),
        ],
        'material': [
            ('minecraft:diamond', 4, 18, 'c'), ('minecraft:netherite_scrap', 2, 16, 'u'), ('minecraft:diamond_block', 1, 14, 'u'),
            ('minecraft:echo_shard', 2, 14, 'c'), ('minecraft:heart_of_the_sea', 1, 8, 'r'),
            ('minecraft:netherite_ingot', 1, 6, 'r'), ('minecraft:nether_star', 1, 3, 'j'),
        ],
        'tesouro': [
            ('treasure:30', 1, 22, 'u'), ('minecraft:experience_bottle', 16, 16, 'c'), ('irons_spellbooks:upgrade_orb', 2, 14, 'c'),
            ('irons_spellbooks:epic_ink', 1, 14, 'u'), ('artifact:3-4', 1, 14, 'r'), ('comamigos_balance:respec_tome', 1, 6, 'r'),
            ('sophisticatedbackpacks:diamond_backpack', 1, 0.4, 'j'), ('irons_spellbooks:legendary_ink', 1, 4, 'j'),
        ],
    },
    'mitica': {
        'suprimento': [
            ('minecraft:totem_of_undying', 2, 30, 'u'), ('minecraft:enchanted_golden_apple', 1, 30, 'r'),
            ('minecraft:golden_apple', 8, 20, 'c'), ('potion:minecraft:strong_turtle_master', 1, 12, 'c'),
            ('minecraft:enchanted_golden_apple', 3, 8, 'j'),
        ],
        'material': [
            ('minecraft:netherite_ingot', 1, 28, 'r'), ('minecraft:diamond_block', 2, 24, 'c'), ('minecraft:shulker_shell', 2, 16, 'c'),
            ('minecraft:nether_star', 1, 14, 'r'), ('minecraft:dragon_breath', 3, 10, 'c'), ('minecraft:netherite_ingot', 2, 8, 'j'),
        ],
        'tesouro': [
            ('treasure:30', 1, 20, 'u'), ('artifact:3-4', 1, 20, 'r'), ('comamigos_balance:respec_tome', 1, 8, 'r'), ('irons_spellbooks:legendary_ink', 1, 16, 'r'),
            ('irons_spellbooks:upgrade_orb', 3, 16, 'u'), ('minecraft:experience_bottle', 32, 12, 'c'),
            ('minecraft:elytra', 1, 14, 'j'), ('sophisticatedbackpacks:netherite_backpack', 1, 0.5, 'j'),
        ],
    },
}


WSCALE = 10   # weights can be fractional (0.3 = extremely rare): written x10 as integers


def W(w):
    return max(1, round(w * WSCALE))


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f, indent=2, ensure_ascii=False)


def items_of(entry):
    if entry.startswith('artifact:'):
        lo, hi = map(int, entry.split(':')[1].split('-'))
        return arts(lo, hi)
    if entry.startswith(('book:', 'treasure:')):
        return ['minecraft:book']
    if entry.startswith('potion:'):
        return ['minecraft:potion']
    return [entry]


def loot_entry(entry, count, weight):
    weight = W(weight)
    fns = []
    if entry.startswith('artifact:'):
        lo, hi = entry.split(':')[1].split('-')
        return {"type": "minecraft:loot_table", "value": f"comamigos_balance:bags/artifacts_{lo}_{hi}", "weight": weight}
    if entry.startswith(('book:', 'treasure:')):
        kind, lv = entry.split(':')
        fn = {"function": "minecraft:enchant_with_levels", "levels": int(lv)}
        if kind == 'treasure':
            fn["options"] = "#minecraft:on_random_loot"
        return {"type": "minecraft:item", "name": "minecraft:book", "weight": weight, "functions": [fn]}
    if entry.startswith('potion:'):
        return {"type": "minecraft:item", "name": "minecraft:potion", "weight": weight,
                "functions": [{"function": "minecraft:set_potion", "id": entry[7:]}]}
    if count > 1:
        fns.append({"function": "minecraft:set_count", "count": count})
    e = {"type": "minecraft:item", "name": entry, "weight": weight}
    if fns:
        e["functions"] = fns
    return e


# ---------- validation against the pack ----------
_ids_p = os.path.join(HERE, 'quests_ids', 'ids_items.txt')
IDS = set(open(_ids_p, encoding='utf8').read().split()) if os.path.exists(_ids_p) else None
TIER = {}
for _t in range(2, 9):
    for _v in json.load(open(os.path.join(D, 'tags/item', f'tier_{_t}.json'), encoding='utf8'))['values']:
        TIER[_v['id'] if isinstance(_v, dict) else _v] = _t
problems = []
for key, name, col, earliest in RARITIES:
    if set(BAGS[key]) != {s for s, _ in SLOTS}:
        problems.append(f'{key}: slots {sorted(BAGS[key])}')
    for slot, lines in BAGS[key].items():
        for entry, count, weight, q in lines:
            if q not in 'curj':
                problems.append(f'{key}/{slot}: bad quality {q}')
            for i in items_of(entry):
                if IDS is not None and i not in IDS and not i.startswith('comamigos_balance:'):
                    problems.append(f'{key}/{slot}: unknown item {i}')
                if TIER.get(i, 1) > max(earliest, 1) + 1:
                    problems.append(f'{key}/{slot}: {i} is tier {TIER[i]}, bag can be earned at tier {earliest}')
if problems:
    raise SystemExit('\n'.join(problems))

# ---------- loot tables ----------
_lt = os.path.join(D, 'loot_table/bags')
for f in os.listdir(_lt) if os.path.isdir(_lt) else []:
    os.remove(os.path.join(_lt, f))
_art_tables = set()
for key, *_ in RARITIES:
    pools = []
    for slot, _label in SLOTS:
        pools.append({"rolls": 1, "entries": [loot_entry(e, c, w) for e, c, w, q in BAGS[key][slot]]})
        _art_tables |= {e for e, *_r in BAGS[key][slot] if e.startswith('artifact:')}
    write(os.path.join(_lt, key + '.json'), {"type": "minecraft:gift", "pools": pools,
                                             "random_sequence": f"comamigos_balance:bags/{key}"})
for e in _art_tables:
    lo, hi = map(int, e.split(':')[1].split('-'))
    write(os.path.join(_lt, f'artifacts_{lo}_{hi}.json'),
          {"type": "minecraft:gift", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": i} for i in arts(lo, hi)]}]})

# ---------- textures (placeholder pouch, tinted) + models ----------
def png(path, pixels):
    custom = os.path.join(ART, os.path.basename(path))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(custom):
        open(path, 'wb').write(open(custom, 'rb').read())
        return
    h, w = len(pixels), len(pixels[0])
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in pixels)
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


POUCH = ["................", "......kkkk......", ".....kTTTTk.....", "......kTTk......", ".....kRRRRk.....",
         "......kddk......", ".....kbbbbk.....", "....kbBBBbbk....", "...kbBBBBbbdk...", "..kbBBBBBbbddk..",
         "..kbBBBBbbbddk..", "..kbBBBbbbbddk..", "..kbbbbbbbdddk..", "...kbbbbbdddk...", "....kkkkkkkk....",
         "................"]
for key, name, col, earliest in RARITIES:
    rgb = ((col >> 16) & 255, (col >> 8) & 255, col & 255)
    pal = {'.': (0, 0, 0, 0), 'k': (40, 24, 14, 255), 'T': (128, 89, 53, 255), 'd': (90, 63, 37, 255), 'R': rgb + (255,),
           'b': (150, 105, 62, 255), 'B': (187, 131, 77, 255)}
    png(os.path.join(A, f'textures/item/loot_bag_{key}.png'), [[pal[ch] for ch in row] for row in POUCH])
    write(os.path.join(A, f'models/item/loot_bag_{key}.json'),
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"comamigos_balance:item/loot_bag_{key}"}})

# ---------- lang ----------
lang = {f'item.comamigos_balance.loot_bag_{key}': [name, name] for key, name, col, earliest in RARITIES}
for s, label in SLOTS:
    lang[f'comamigos_balance.bag.slot.{s}'] = [label, label]
lang.update({
    'comamigos_balance.bag.use': ['Clique direito para abrir (agachado: abre a pilha toda)'] * 2,
    'comamigos_balance.bag.shift': ['Segure Shift para ver o que pode sair'] * 2,
    'comamigos_balance.bag.header': ['Sai 1 item de cada grupo:'] * 2,
    'comamigos_balance.bag.book': ['Livro Encantado (nível %s)'] * 2,
    'comamigos_balance.bag.treasure': ['Livro Encantado raro (nível %s)'] * 2,
    'comamigos_balance.bag.artifact': ['Artefato aleatório'] * 2,
    'comamigos_balance.bag.close': ['Clique para fechar'] * 2,
    'comamigos_balance.bag.skip': ['Clique para revelar tudo'] * 2,
    'comamigos_balance.bag.many': ['%s bolsas abertas'] * 2,
})
write(os.path.join(HERE, 'bags_lang.json'), lang)

# ---------- BagContents.java ----------
QN = {'c': 0, 'u': 1, 'r': 2, 'j': 3}
out = ['// GENERATED by gen_bags.py - do not edit.', 'package dev.porting.balance.tier;', '',
       '/** Tooltip/animation view of the bag loot tables (data/comamigos_balance/loot_table/bags). */',
       'public final class BagContents {', '    private BagContents() {}', '',
       '    /** quality: 0 comum, 1 bom, 2 raro, 3 prêmio. */',
       '    public record Line(String entry, int count, int weight, int quality) {}',
       '    public record Slot(String key, Line[] lines) {',
       '        public int total() { int t = 0; for (Line l : lines) t += l.weight(); return t; }',
       '    }',
       '    public record Bag(String key, int color, Slot[] slots) {}', '',
       '    public static final Bag[] BAGS = {']
for key, name, col, earliest in RARITIES:
    out.append(f'        new Bag("{key}", 0x{col:06X}, new Slot[] {{')
    for slot, _label in SLOTS:
        out.append(f'            new Slot("{slot}", new Line[] {{')
        for entry, count, weight, q in BAGS[key][slot]:
            out.append(f'                new Line("{entry}", {count}, {W(weight)}, {QN[q]}),')
        out.append('            }),')
    out.append('        }),')
out += ['    };', '}', '']
write(JAVA, '\n'.join(out))

for key, *_ in RARITIES:
    print(f'{key}: ' + ', '.join(f'{s} {len(BAGS[key][s])}' for s, _ in SLOTS))
