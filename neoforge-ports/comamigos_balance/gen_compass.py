"""Bússola da Forja data + recipes, from boss_compass.json (researched per boss) and bosses.json (key flags).

Writes:
  data/comamigos_balance/comamigos_boss_compass/<boss>.json   (read by BossCompass.java)
  data/comamigos_balance/recipe/boss_compass.json             (Create mixer, tier I: hard but doable)
  data/comamigos_balance/recipe/boss_compass/attune_<boss>.json  (crafting: compass + ingredient -> attuned compass)
usage: python gen_compass.py
"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'src/main/resources/data/comamigos_balance')
MOD = 'comamigos_balance'

entries = json.load(open(os.path.join(HERE, 'boss_compass.json'), encoding='utf8'))
keys = {b['id']: bool(b.get('key')) for b in json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']}
keys['obsidilith_heart'] = True   # final boss of the campaign (tier VIII)
used = {e['ingredient'] for e in entries}
# The Ice and Fire adult dragon is the tier V key boss but has no Heartforge trophy heart (its heart comes from the mod)
if not any(e['boss'] == 'iaf_dragon' for e in entries):
    assert 'iceandfire:dragonbone' not in used
    entries.append({
        "boss": "iaf_dragon", "entity": "iceandfire:fire_dragon", "tier": 5, "name": "Dragão Adulto",
        "mode": "structure", "targets": ["#iceandfire:dragon_roost", "#iceandfire:dragon_cave"], "dimension": "minecraft:overworld",
        "ingredient": "iceandfire:dragonbone",
        "attune_text": "Osso de dragão chama osso de dragão: a agulha estremece na direção do ninho mais próximo.",
        "book": []})
    keys['iaf_dragon'] = True


def write(rel, obj):
    p = os.path.join(D, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


shutil.rmtree(os.path.join(D, 'comamigos_boss_compass'), ignore_errors=True)
shutil.rmtree(os.path.join(D, 'recipe/boss_compass'), ignore_errors=True)

# base compass: Create mixer (no heat) - tier I materials, but a lot of them
write('recipe/boss_compass.json', {
    "neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": "create"},
                            {"type": "neoforge:mod_loaded", "modid": "dwarfs_tyranny"}],
    "type": "create:mixing",
    "ingredients": [{"item": "minecraft:compass"},
                    {"item": "dwarfs_tyranny:mythril_ingot"}, {"item": "dwarfs_tyranny:mythril_ingot"},
                    {"item": "create:iron_sheet"}, {"item": "create:iron_sheet"}, {"item": "create:iron_sheet"}, {"item": "create:iron_sheet"},
                    {"item": "create:andesite_alloy"}, {"item": "create:andesite_alloy"},
                    {"item": "minecraft:redstone"}, {"item": "minecraft:redstone"}, {"item": "minecraft:redstone"}, {"item": "minecraft:redstone"},
                    {"item": "minecraft:amethyst_shard"}, {"item": "minecraft:amethyst_shard"},
                    {"item": "minecraft:ender_pearl"}],
    "results": [{"id": f"{MOD}:boss_compass"}],
})

for e in entries:
    boss = e['boss']
    data = dict(e)
    data['key'] = keys.get(boss, False)
    write(f'comamigos_boss_compass/{boss}.json', data)
    ns = e['ingredient'].split(':')[0]
    cond = [] if ns in ('minecraft', MOD) else [{"type": "neoforge:mod_loaded", "modid": ns}]
    out = {"id": f"{MOD}:boss_compass_attuned", "count": 1,
           "components": {"minecraft:custom_data": {"heartforge_boss": boss, "heartforge_name": e['name'].split(' (')[0]}}}
    conds = [{"type": "neoforge:mod_loaded", "modid": "create"}] + cond
    # every boss: Create Deployer holding the ingredient, applied to the compass on a depot/belt (ingredient consumed)
    write(f'recipe/boss_compass/attune_{boss}.json', {
        "neoforge:conditions": conds, "type": "create:deploying",
        "ingredients": [[{"item": f"{MOD}:boss_compass"}, {"item": f"{MOD}:boss_compass_attuned"}], {"item": e['ingredient']}],
        "results": [out]})
    # tier I bosses: the Deployer needs brass (tier II), so the Mixer (no heat) also attunes to them
    if e['tier'] <= 1:
        write(f'recipe/boss_compass/attune_{boss}_mixing.json', {
            "neoforge:conditions": conds, "type": "create:mixing",
            "ingredients": [[{"item": f"{MOD}:boss_compass"}, {"item": f"{MOD}:boss_compass_attuned"}], {"item": e['ingredient']}],
            "results": [out]})
print(len(entries), 'bosses written')
