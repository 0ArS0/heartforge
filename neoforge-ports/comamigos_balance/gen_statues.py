"""Boss statues (trophies): one crafting recipe per boss of bosses.json (its heart + stonework + a metal by chapter),
the pedestal model, names, the pickaxe tag, BossStatueIds.java and the hooks in ComamigosBalance / ModItems.
usage: python gen_statues.py"""
import json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src/main/resources')
A = os.path.join(RES, 'assets/comamigos_balance')
D = os.path.join(RES, 'data/comamigos_balance')
JAVA = os.path.join(HERE, 'src/main/java/dev/porting/balance')
BOSSES = json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']
METAL = {1: 'minecraft:iron_block', 2: 'minecraft:iron_block', 3: 'minecraft:gold_block', 4: 'minecraft:gold_block',
         5: 'minecraft:diamond_block', 6: 'minecraft:diamond_block', 7: 'minecraft:netherite_ingot', 8: 'minecraft:netherite_ingot'}
SHOWN = {'lord_pumpkinhead_heart': 'born_in_chaos_v1:lord_pumpkinhead'}     # the form worth a statue, when the first one listed is not
NO_STATUE = {'dread_queen_heart'}      # its creature does not exist in this pack: the pedestal would stay empty
FACES = ("north", "south", "east", "west", "up")


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj, indent=2, ensure_ascii=False))


shutil.rmtree(os.path.join(D, 'recipe/statue'), ignore_errors=True)
names, ents = {}, []
for bo in BOSSES:
    if bo['id'] in NO_STATUE:
        continue
    ent = bo['entity'][0] if isinstance(bo['entity'], list) else bo['entity']
    ent = SHOWN.get(bo['id'], ent)
    heart = bo.get('existing') or 'comamigos_balance:' + bo['id']
    ns, path = ent.split(':')
    mods = sorted({m for m in (ns, heart.split(':')[0]) if m not in ('minecraft', 'comamigos_balance')})
    write(os.path.join(D, 'recipe/statue/%s.json' % bo['id'].replace('_heart', '')), {
        "neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": m} for m in mods],
        "type": "minecraft:crafting_shaped", "category": "building",
        "pattern": ["SMS", "SHS", "BBB"],
        "key": {"S": {"item": "minecraft:chiseled_stone_bricks"}, "M": {"item": METAL[bo['tier']]}, "H": {"item": heart},
                "B": {"item": "minecraft:polished_deepslate"}},
        "result": {"id": "comamigos_balance:boss_statue", "count": 1,
                   "components": {"minecraft:block_entity_data": {"id": "comamigos_balance:boss_statue", "entity": ent}}}})
    names['comamigos_balance.statue.%s.%s' % (ns, path)] = re.sub(r'\s*\(.*?\)', '', bo.get('boss_pt') or bo['pt']).strip()
    ents.append(ent)
names['item.comamigos_balance.boss_statue'] = 'Estátua de Pedra'
names['item.comamigos_balance.boss_statue.of'] = 'Estátua: %s'
names['item.comamigos_balance.boss_statue.gold'] = 'Estátua Dourada: %s'
names['item.comamigos_balance.boss_statue.no_room'] = 'Esta estátua pede um chão livre de %s por %s blocos.'
for lang in ('pt_br', 'en_us'):
    p = os.path.join(A, 'lang/%s.json' % lang)
    d = json.load(open(p, encoding='utf8'))
    d.update(names)
    for old in ('block.comamigos_balance.boss_statue', 'block.comamigos_balance.boss_statue.of'):
        d.pop(old, None)      # the block is nameless on purpose (see StatueItem.getDescriptionId)
    write(p, dict(sorted(d.items())))
write(os.path.join(A, 'blockstates/boss_statue.json'), {"variants": {
    "gold=false,wide=false": {"model": "comamigos_balance:block/boss_statue"},
    "gold=true,wide=false": {"model": "comamigos_balance:block/boss_statue_gold"},
    "wide=true": {"model": "comamigos_balance:block/boss_statue_base"}}})      # a wide pedestal is drawn by the statue itself
write(os.path.join(A, 'blockstates/boss_statue_base.json'), {"variants": {"": {"model": "comamigos_balance:block/boss_statue_base"}}})
write(os.path.join(A, 'models/block/boss_statue_base.json'), {"textures": {"particle": "minecraft:block/polished_deepslate"}})
write(os.path.join(A, 'models/block/boss_statue_gold.json'), {
    "parent": "comamigos_balance:block/boss_statue",
    "textures": {"base": "minecraft:block/gold_block", "top": "minecraft:block/cut_copper", "particle": "minecraft:block/gold_block"}})
write(os.path.join(A, 'models/block/boss_statue.json'), {
    "parent": "minecraft:block/block",
    "textures": {"base": "minecraft:block/polished_deepslate", "top": "minecraft:block/chiseled_stone_bricks",
                 "particle": "minecraft:block/polished_deepslate"},
    "elements": [
        {"from": [1, 0, 1], "to": [15, 3, 15],
         "faces": {**{f: {"texture": "#base"} for f in FACES}, "down": {"texture": "#base", "cullface": "down"}}},
        {"from": [2, 3, 2], "to": [14, 5, 14], "faces": {f: {"texture": "#top"} for f in FACES}},
        {"from": [3, 5, 3], "to": [13, 6, 13], "faces": {f: {"texture": "#base"} for f in FACES}}]})
write(os.path.join(A, 'models/item/boss_statue.json'), {     # drawn by code (pedestal + creature); only the poses are data
    "parent": "minecraft:builtin/entity", "gui_light": "side",
    "display": {"gui": {"rotation": [20, 205, 0], "translation": [0, -1.5, 0], "scale": [0.95, 0.95, 0.95]},
                "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
                "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
                "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
                "firstperson_righthand": {"rotation": [0, 200, 0], "translation": [0, 2, 0], "scale": [0.62, 0.62, 0.62]},
                "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.40, 0.40, 0.40]}}})
tp = os.path.join(RES, 'data/minecraft/tags/block/mineable/pickaxe.json')
t = json.load(open(tp, encoding='utf8')) if os.path.exists(tp) else {"replace": False, "values": []}
for _b in ('comamigos_balance:boss_statue', 'comamigos_balance:boss_statue_base'):
    if _b not in t['values']:
        t['values'].append(_b)
write(tp, t)
write(os.path.join(JAVA, 'statue/BossStatueIds.java'),
      'package dev.porting.balance.statue;\n\n/** Generated by gen_statues.py from bosses.json. Do not edit. */\npublic final class BossStatueIds {\n'
      '    private BossStatueIds() {}\n\n    public static final String[] ENTITIES = {\n' + ',\n'.join('            "%s"' % e for e in ents) + '\n    };\n}\n')


def hook(rel, after, line):
    p = os.path.join(JAVA, rel)
    t = open(p, encoding='utf8').read()
    if line in t:
        return
    assert after in t, (rel, after)
    with open(p, 'w', encoding='utf8', newline='\n') as f:
        f.write(t.replace(after, after + line, 1))


hook('ComamigosBalance.java', '        ModItems.register(modBus);\n',
     '        dev.porting.balance.statue.BossStatue.register(modBus);   // estátuas-troféu dos chefes\n')
hook('ComamigosBalance.java', '            dev.porting.balance.client.CompassClient.register(modBus);\n',
     '            dev.porting.balance.client.BossStatueClient.register(modBus);\n')
hook('tier/ModItems.java', '                out.accept(RESET.get());\n',
     '                dev.porting.balance.statue.BossStatue.fillTab(out);\n')
print(len(ents), 'statues')
