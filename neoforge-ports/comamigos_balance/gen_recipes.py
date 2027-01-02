"""Create recipes for the Tier Hearts (Heartforge). Each heart = the previous key boss heart + one item per mod,
made with a Create machine that gets more advanced every tier. Writes data/comamigos_balance/recipe/** and tags.
usage: python gen_recipes.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'src/main/resources/data/comamigos_balance')
MOD = 'comamigos_balance'


def write(rel, obj):
    p = os.path.join(D, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def ing(x):
    return {"tag": x[1:]} if x.startswith('#') else {"item": x}


def oil(who):
    """A flask of the oil pressed out of that guardian's heart (the component says whose it is)."""
    return {"type": "neoforge:components", "items": f'{MOD}:frasco_de_oleo_de_coracao', "components": {f'{MOD}:oleo_de': who}}


def mods_of(obj):
    s = json.dumps(obj)
    import re
    ns = set(re.findall(r'"#?([a-z0-9_]+):[a-z0-9_/]+"', s)) - {'minecraft', 'c', 'neoforge', MOD}
    mod_id = {'iceandfire': 'iceandfire', 'irons_spellbooks': 'irons_spellbooks', 'born_in_chaos_v1': 'born_in_chaos_v1',
              'dwarfs_tyranny': 'dwarfs_tyranny', 'create_enchantment_industry': 'create_enchantment_industry'}
    return sorted(mod_id.get(n, n) for n in ns)


def conditioned(obj):
    return {"neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": m} for m in mods_of(obj)], **obj}


# ---- ingredient tags (any faction / any dragon) ----
TAGS = {
    'faction_token_1': ['vampirism:vampire_fang', 'vampirism:human_heart', 'werewolves:werewolf_tooth'],
    'faction_token_2': ['vampirism:pure_blood_0', 'vampirism:hunter_intel_1', 'werewolves:dark_pelt'],
    'faction_token_3': ['vampirism:pure_blood_2', 'vampirism:hunter_intel_4', 'werewolves:white_pelt'],
    'dragon_hearts': ['iceandfire:fire_dragon_heart', 'iceandfire:ice_dragon_heart', 'iceandfire:lightning_dragon_heart'],
    'dragonsteel_ingots': ['iceandfire:dragonsteel_fire_ingot', 'iceandfire:dragonsteel_ice_ingot', 'iceandfire:dragonsteel_lightning_ingot'],
    # Gaia Guardian II always drops one random Ancient Will (the Gaia Head was a ~8% elementium-axe drop: too random)
    'ancient_wills': ['botania:ancient_will_ahrim', 'botania:ancient_will_dharok', 'botania:ancient_will_guthan',
                      'botania:ancient_will_torag', 'botania:ancient_will_verac', 'botania:ancient_will_karil'],
}
for name, vals in TAGS.items():
    write(f'tags/item/{name}.json', {"replace": False, "values": [{"id": v, "required": False} for v in vals]})

# ---- Tier II: Create Mixer (no heat; brass is not available yet) ----
write('recipe/tier_heart/tier_heart_2.json', conditioned({
    "type": "create:mixing",
    "ingredients": [ing(x) for x in [
        f'{MOD}:wroughtnaut_heart', 'create:andesite_alloy', 'dwarfs_tyranny:mythril_ingot', 'botania:manasteel_ingot',
        'irons_spellbooks:common_ink', 'occultism:silver_ingot', f'#{MOD}:faction_token_1', 'farmersdelight:apple_pie']],
    "results": [{"id": f'{MOD}:tier_heart_2'}],
}))

# ---- Tier III: Mechanical Crafter (needs brass + precision mechanism) ----
# One flask = half a heart of the Oathless Knight, pressed: the other half calls him again. The crafter gives the glass back.
write('recipe/tier_heart/tier_heart_3.json', conditioned({
    "type": "create:mechanical_crafting",
    "accept_mirrored": False,
    "category": "misc",
    "key": {
        "H": ing(f'{MOD}:cornelia_heart'), "P": ing('create:precision_mechanism'), "B": ing('create:brass_ingot'),
        "R": ing('#botania:runes'), "I": ing('irons_spellbooks:uncommon_ink'), "O": ing('occultism:spirit_attuned_gem'),
        "D": ing('born_in_chaos_v1:dark_metal_ingot'), "F": ing(f'#{MOD}:faction_token_2'), "T": oil('cavaleiro'),
        "A": ing('aquamirae:ship_graveyard_echo'), "Q": ing('oddities:orchid_queen_carapace'),
    },
    "pattern": [
        "Q B Q",
        " RPR ",
        "BIHOB",
        " DFT ",
        "  A  ",
    ],
    "result": {"id": f'{MOD}:tier_heart_3'},
    "show_notification": True,
}))


# ---- Tiers IV..VIII: Sequenced Assembly (deployers + spout + press) ----
# From III to VII each heart asks for a flask of the oil of one of the five who were never laid to rest, one for each age.
def seq(tier, base, steps, loops=1):
    inc = f'{MOD}:incomplete_tier_heart_{tier}'
    sequence = []
    for kind, x in steps:
        if kind == 'deploy':
            sequence.append({"type": "create:deploying", "ingredients": [{"item": inc}, x if isinstance(x, dict) else ing(x)], "results": [{"id": inc}]})
        elif kind == 'fill':
            fluid, amount = x
            sequence.append({"type": "create:filling", "ingredients": [{"item": inc},
                             {"type": "neoforge:single", "amount": amount, "fluid": fluid}], "results": [{"id": inc}]})
        elif kind == 'press':
            sequence.append({"type": "create:pressing", "ingredients": [{"item": inc}], "results": [{"id": inc}]})
    write(f'recipe/tier_heart/tier_heart_{tier}.json', conditioned({
        "type": "create:sequenced_assembly",
        "ingredient": ing(base),
        "loops": loops,
        "results": [{"id": f'{MOD}:tier_heart_{tier}'}],
        "sequence": sequence,
        "transitional_item": {"id": inc},
    }))


seq(4, f'{MOD}:dead_king_heart', [
    ('deploy', 'botania:elementium_ingot'), ('deploy', 'irons_spellbooks:rare_ink'),
    ('deploy', 'cataclysm:ancient_metal_ingot'), ('deploy', 'occultism:iesnium_ingot'),
    ('deploy', f'#{MOD}:faction_token_3'), ('fill', ('create_enchantment_industry:experience', 100)),
    ('deploy', oil('sineiro')), ('press', None)])
seq(5, f'{MOD}:wither_heart', [
    ('deploy', 'minecraft:netherite_ingot'), ('deploy', 'occultism:afrit_essence'), ('deploy', 'cataclysm:ignitium_ingot'),
    ('deploy', 'irons_spellbooks:epic_ink'), ('deploy', 'born_in_chaos_v1:krampus_horn'), ('deploy', 'mowziesmobs:ice_crystal'),
    ('deploy', 'mythsandlegends:infernum_ingot'), ('deploy', f'{MOD}:minotaur_heart'),
    ('deploy', oil('coroado')), ('press', None)])
seq(6, f'#{MOD}:dragon_hearts', [
    ('deploy', 'botania:terrasteel_ingot'), ('deploy', 'occultism:marid_essence'), ('deploy', 'cataclysm:cursium_ingot'),
    ('deploy', f'#{MOD}:dragonsteel_ingots'), ('deploy', 'irons_spellbooks:epic_ink'),
    ('deploy', oil('espantalho')), ('press', None)])
seq(7, f'{MOD}:scylla_heart', [
    ('deploy', 'botania:gaia_ingot'), ('deploy', 'irons_spellbooks:legendary_ink'), ('deploy', 'cataclysm:essence_of_the_storm'),
    ('deploy', 'cataclysm:abyssal_sacrifice'), ('deploy', 'minecraft:nether_star'),
    ('deploy', oil('rei')), ('press', None)])
seq(8, f'{MOD}:ender_dragon_heart', [
    ('deploy', 'minecraft:dragon_breath'), ('deploy', 'irons_spellbooks:dragonskin'), ('deploy', 'cataclysm:void_core'),
    ('deploy', 'darkdoppelganger:doppelganger_ring'), ('deploy', f'#{MOD}:ancient_wills'),
    ('deploy', oil('atlante')), ('press', None)])
print('recipes written')

# Elixir Purificador I..VII: brewed on the Brewing Stand (see ElixirBrewing.java), no crafting recipes.
