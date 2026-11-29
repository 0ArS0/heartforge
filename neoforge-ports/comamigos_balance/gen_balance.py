from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import zipfile, json, os, re

M = (HF_INSTANCE + 'mods/')
OUT = (HF_HERE + 'src/main/resources/resourcepacks/balance/data/')
J = {'neo': zipfile.ZipFile(M + 'neoorigins-2.2.38-1.21.1.jar'),
     'fan': zipfile.ZipFile(M + 'Origins-Fantasy-1.21.1-NeoOrigins-1.1.3.jar'),
     'bg': zipfile.ZipFile(M + 'Origins-Backgrounds-1.21.1-NeoOrigins-1.0.4.jar'),
     'bg2': zipfile.ZipFile(M + 'Origins-More-Backgrounds-1.21.1-NeoOrigins-1.0.4.jar')}
written = []


def load(j, path):
    return json.loads(J[j].read('data/' + path))


def save(path, obj):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    written.append(path)


def keepmeta(orig, new):
    for k in ('name', 'description', 'hidden', 'badges'):
        if k in orig and k not in new:
            new[k] = orig[k]
    return new


def am(attr, amount, op='add_value', **kw):
    d = {"type": "neoorigins:attribute_modifier", "attribute": attr, "amount": amount, "operation": op}
    d.update(kw)
    return d


def fixtypes(x):
    if isinstance(x, dict):
        return {k: (re.sub(r'^(origins|neoo):', 'neoorigins:', v) if k == 'type' and isinstance(v, str) else fixtypes(v))
                for k, v in x.items()}
    if isinstance(x, list):
        return [fixtypes(v) for v in x]
    return x


NP = 'neoorigins/origins/powers/'
FP = 'origins_fantasy/origins/powers/'
FO = 'origins_fantasy/origins/origins/'
NO = 'neoorigins/origins/origins/'
CB = 'comamigos_balance/origins/powers/'

# ---------------- RACES ----------------
o = load('neo', NP + 'sylvan_mobs_ignore.json')
o['entity_types'] = ["minecraft:wolf", "minecraft:polar_bear", "minecraft:bee", "minecraft:fox", "minecraft:panda",
                     "minecraft:llama", "minecraft:trader_llama", "minecraft:goat"]
save(NP + 'sylvan_mobs_ignore.json', o)

o = load('neo', NP + 'siren_charm.json')
o['entity_types'] = ["minecraft:drowned", "minecraft:guardian", "minecraft:dolphin", "minecraft:pufferfish", "minecraft:axolotl"]
save(NP + 'siren_charm.json', o)

o = load('fan', FP + 'speedy.json'); o['amount'] = 0.15; save(FP + 'speedy.json', o)

save(FP + 'elf_bow_explosion.json', {"type": "neoorigins:modify_damage", "direction": "out", "multiplier": 1.15,
                                     "damage_type": "arrow", "name": "Mestre Arqueiro",
                                     "description": "Anos de prática: suas flechas causam 15% a mais de dano."})

o = load('fan', FO + 'fae.json')
for t in o['tier_powers']:
    t['add'] = [x for x in t['add'] if x != 'origins_fantasy:fae_flight']
    if t['tier'] == 3:
        t['add'].append('origins_fantasy:fae_flight')
save(FO + 'fae.json', o)

o = load('fan', FP + 'iron_restriction.json')
n = fixtypes(o); n['type'] = 'neoorigins:condition_passive'
save(FP + 'iron_restriction.json', n)

o = load('neo', NO + 'draconic.json')
o['powers'] = [p for p in o['powers'] if p != 'neoorigins:draconic_flight']
# a dragon is not hurt by water: it gets soaked (Slowness III) and, having no air to dive, drowns at once (DragonBreath)
o['powers'] = ['comamigos_balance:draconic_waterlogged' if p == 'neoorigins:draconic_water_weakness' else p for p in o['powers']]
for extra in ('comamigos_balance:draconic_fire_breath', 'comamigos_balance:draconic_glands', 'neoorigins:draconic_stamina',
              'comamigos_balance:fire_body', 'comamigos_balance:draconic_wing_dash', 'comamigos_balance:draconic_eruption'):
    if extra in o['powers']:
        o['powers'].remove(extra)
    o['powers'].append(extra)
# no elytra flight: dragons fly with their real wings (Fantastic Wings; awake at Tier V or at Ascendido, WingRules)
save(NO + 'draconic.json', o)

# hiveling: same, its elytra glide is replaced by the real wings
o = load('neo', NO + 'hiveling.json')
o['powers'] = [p for p in o['powers'] if p != 'neoorigins:hiveling_flight']
save(NO + 'hiveling.json', o)

o = load('fan', FP + 'infernal_power.json'); o['amount'] = 1; save(FP + 'infernal_power.json', o)
o = load('fan', FP + 'impure.json')
save(FP + 'impure.json', keepmeta(o, {"type": "neoorigins:entity_group", "group": "undead"}))
# ---- FIEND (begin) ----------------------------------------------------------------------------------------------
# Demônio (origins_fantasy:fiend). Its powers are translated in lang_extra.json (power.comamigos_balance.<id>.*):
#   fiend_devourer (tier/FiendFlesh), fiend_infernal_touch (InfernalTouch), fiend_magma_oils (client/MagmaOilsClient),
#   fiend_infernal_ignition (InfernalIgnition), fiend_doused_ember (DousedEmber): every tier;
#   fiend_forge_bath (ForgeBath): tier 2 = Ascendido (kept at Ápice); fiend_ignition_thaw (InfernalIgnition): tier 3 = Ápice.
# ---- FIEND (begin) ----------------------------------------------------------------------------------------------
# Demônio (origins_fantasy:fiend). Its powers are translated in lang_extra.json (power.comamigos_balance.<id>.*):
#   fiend_devourer (tier/FiendFlesh), fiend_infernal_touch (InfernalTouch), fiend_magma_oils (client/MagmaOilsClient),
#   fiend_infernal_ignition (InfernalIgnition), fiend_doused_ember (DousedEmber): every tier;
#   fiend_forge_bath (ForgeBath): tier 2 = Ascendido (kept at Ápice); fiend_ignition_thaw (InfernalIgnition): tier 3 = Ápice.
c = load('neo', NP + 'classic_arachnid_carnivore.json')
c['name'] = 'Carnívoro'; c['description'] = 'Demônios só se alimentam de carne.'
save(CB + 'fiend_carnivore.json', c)
FIEND_BASE = ['fiend_devourer', 'fiend_infernal_touch', 'fiend_magma_oils', 'fiend_doused_ember']
# Fome Infernal: the fiend burns through food 1.5x faster, like the Dracônico (NeoOrigins mod_exhaustion)
save(CB + 'fiend_hunger_drain.json', {"type": "neoorigins:action_on_event", "event": "mod_exhaustion",
                                     "modifier": {"operation": "multiplication", "value": 1.5},
                                     "name": {"translate": "power.comamigos_balance.fiend_hunger_drain.name"},
                                     "description": {"translate": "power.comamigos_balance.fiend_hunger_drain.description"}})
FIEND_TIER = {2: ['fiend_forge_bath', 'fiend_infernal_ignition'], 3: ['fiend_ignition_thaw']}   # Ignição: Ascendido
for p in FIEND_BASE + [x for v in FIEND_TIER.values() for x in v]:
    save(CB + p + '.json', {"type": "neoorigins:simple", "name": {"translate": f"power.comamigos_balance.{p}.name"},
                            "description": {"translate": f"power.comamigos_balance.{p}.description"}})
# Profano (HolyWeakness): his own -50% holy resist, the same attribute style as the origin's ice_spell_resist_iss
save(CB + 'fiend_holy_weakness.json', {"required_mods": ["irons_spellbooks"], "type": "neoorigins:attribute_modifier",
                                      "attribute": "irons_spellbooks:holy_magic_resist", "amount": -0.5, "operation": "add_value",
                                      "name": {"translate": "power.comamigos_balance.fiend_holy_weakness.name"},
                                      "description": {"translate": "power.comamigos_balance.fiend_holy_weakness.description"}})
save('comamigos_balance/tags/damage_type/holy.json', {"replace": False, "values": [{"id": i, "required": False} for i in
     ['irons_spellbooks:holy_magic', 'vampirism:holy_water']]})
# dead flesh the fiend devours without harm (FiendFlesh): monster/undead/rotten flesh and their smoked forms
FIEND_FLESH = ['minecraft:rotten_flesh', 'born_in_chaos_v1:monster_flesh', 'born_in_chaos_v1:rotten_fish',
               'born_in_chaos_v1:smoked_flesh', 'born_in_chaos_v1:smoked_monster_flesh', 'born_in_chaos_v1:smoked_fish',
               'iceandfire:fire_dragon_flesh', 'iceandfire:ice_dragon_flesh', 'iceandfire:lightning_dragon_flesh']
save('comamigos_balance/tags/item/fiend_flesh.json', {"replace": False, "values": [{"id": i, "required": False} for i in FIEND_FLESH]})
o = load('fan', FO + 'fiend.json')
o['powers'] = ['comamigos_balance:fiend_carnivore' if p == 'origins:carnivore' else p for p in o['powers']
               if p != 'origins_fantasy:water_damage']   # water no longer hurts: Brasa Apagada (DousedEmber) instead
if 'comamigos_balance:fire_body' not in o['powers']:
    o['powers'].append('comamigos_balance:fire_body')   # made of fire: no thirst (see DragonBreath / FireBody)
for p in FIEND_BASE + ['fiend_holy_weakness', 'fiend_hunger_drain']:
    if 'comamigos_balance:' + p not in o['powers']:
        o['powers'].append('comamigos_balance:' + p)
for t in o['tier_powers']:
    t['remove'] = [x for x in t['remove'] if x != 'origins_fantasy:water_damage']
    for p in FIEND_TIER.get(t['tier'], []):
        if 'comamigos_balance:' + p not in t['add']:
            t['add'].append('comamigos_balance:' + p)
save(FO + 'fiend.json', o)
# ---- FIEND (end) ------------------------------------------------------------------------------------------------
# ---- FIEND (end) ------------------------------------------------------------------------------------------------

o = load('fan', FP + 'nether_power.json')
o['condition'] = o.pop('entity_condition')
save(FP + 'nether_power.json', o)
o = load('fan', FP + 'beefy.json'); o['amount'] = 12; save(FP + 'beefy.json', o)
o = load('fan', FP + 'heavy_hitter.json'); o['amount'] = 0.3; save(FP + 'heavy_hitter.json', o)

o = load('neo', NO + 'automaton.json')
o['powers'] = [p for p in o['powers'] if p not in ('neoorigins:automaton_iron_frame', 'neoorigins:automaton_no_hunger', 'neoorigins:automaton_hide_hunger_bar')]
for t in o['tier_powers']:
    if t['tier'] == 2:
        t['add'].append('neoorigins:automaton_iron_frame')
save(NO + 'automaton.json', o)

save(CB + 'human_adaptable_health.json', am("minecraft:generic.max_health", 2.0, name="Adaptável",
                                            description="Humanos se adaptam a tudo: +1 coração."))
save(CB + 'human_adaptable_luck.json', am("minecraft:generic.luck", 1.0, name="Sorte de Viajante",
                                          description="+1 de sorte em loot e pesca."))
o = load('neo', NO + 'human.json')
o['powers'] = list(o.get('powers', [])) + [CB_ID for CB_ID in ('comamigos_balance:human_adaptable_health',
                                                               'comamigos_balance:human_adaptable_luck')]
save(NO + 'human.json', o)

for p, attr, amt in [('dwarf_legs', 'minecraft:generic.jump_strength', 0.05),
                     ('fae_spryness', 'minecraft:generic.jump_strength', 0.08),
                     ('goblin_legs', 'minecraft:generic.jump_strength', 0.06),
                     ('goblin_natural_armor', 'minecraft:generic.armor', 4.0)]:
    o = load('fan', FP + p + '.json')
    save(FP + p + '.json', keepmeta(o, am(attr, amt)))

# ---------------- CLASSES ----------------
o = load('neo', NP + 'class_berserker_damage.json'); o['amount'] = 2.0; save(NP + 'class_berserker_damage.json', o)
o = load('neo', NP + 'class_warrior_damage.json'); o['amount'] = 2.0; save(NP + 'class_warrior_damage.json', o)

# ---------------- BACKGROUNDS ----------------
B1 = 'origins_backgrounds/powers/'
B2 = 'origins_backgrounds_two/powers/'


def bg(j, path, new, name=None, desc=None):
    o = load(j, path)
    n = keepmeta(o, new)
    if name:
        n['name'] = name
    if desc:
        n['description'] = desc
    save(path, n)


ocean = {"type": "neoorigins:biome", "tag": "minecraft:is_ocean"}
bg('bg', B1 + 'attack_in_ocean.json', am("minecraft:generic.attack_speed", 0.25, "add_multiplied_total", condition=ocean),
   desc="No mar você luta melhor: +25% de velocidade de ataque em biomas oceânicos.")
bg('bg', B1 + 'cooked_fishes.json', {"type": "neoorigins:action_on_event", "event": "food_finished", "entity_action": {
    "type": "neoorigins:if_else_list", "actions": [
        {"condition": {"type": "neoorigins:food_item_id", "id": "minecraft:cooked_cod"},
         "action": {"type": "neoorigins:modify_food", "food": 7, "saturation": 7.0}},
        {"condition": {"type": "neoorigins:food_item_id", "id": "minecraft:cooked_salmon"},
         "action": {"type": "neoorigins:modify_food", "food": 8, "saturation": 10.6}}]}})
bg('bg', B1 + 'eyepatch.json', {"type": "neoorigins:condition_passive", "interval": 100,
                                "condition": {"type": "neoorigins:and", "conditions": [{"type": "neoorigins:night"}, ocean]},
                                "entity_action": {"type": "neoorigins:apply_effect", "effect": "minecraft:night_vision",
                                                  "duration": 400, "amplifier": 0}})
bg('bg', B1 + 'paperbacks.json', {"type": "neoorigins:action_on_event", "event": "mod_enchant_level",
                                  "modifier": {"operation": "add_base", "value": 2}},
   name="Erudito", desc="Anos copiando tomos: +2 níveis na mesa de encantamento.")
bg('bg', B1 + 'sacrifice.json', {"type": "neoorigins:action_on_event", "event": "kill",
                                 "entity_action": {"type": "neoorigins:add_xp", "points": 2}},
   desc="Cada vida tirada é uma oferenda: +2 de experiência por abate.")
bg('bg', B1 + 'shield_prowess.json', am("minecraft:generic.armor", 2.0, equipment_condition={"slot": "offhand", "item": "minecraft:shield"}),
   desc="Treinado na muralha: +2 de armadura segurando um escudo.")
bg('bg', B1 + 'swordsmanship.json', am("minecraft:generic.attack_damage", 0.05, "add_multiplied_total",
                                       equipment_condition={"slot": "mainhand", "tag": "minecraft:swords"}))
bg('bg2', B2 + 'axemanship.json', am("minecraft:generic.attack_damage", 0.05, "add_multiplied_total",
                                     equipment_condition={"slot": "mainhand", "tag": "minecraft:axes"}))
bg('bg2', B2 + 'better_armor.json', am("minecraft:generic.armor", 2.0,
                                       condition={"type": "neoorigins:armor_value", "comparison": ">=", "compare_to": 10}),
   desc="Você sabe ajustar uma armadura: +2 de armadura usando 10 ou mais de armadura.")
bg('bg2', B2 + 'bonemeal_dry.json', {"type": "neoorigins:crop_growth_accelerator", "radius": 3, "tick_interval": 100,
                                     "growths_per_interval": 1},
   desc="Plantações perto de você crescem mais rápido.")
bg('bg2', B2 + 'bonemeal_wet.json', {"type": "neoorigins:simple", "hidden": True})
bg('bg2', B2 + 'fence_hop.json', am("minecraft:generic.jump_strength", 0.2, "add_multiplied_base"),
   desc="Seu pulo é 20% mais alto: dá para pular cercas.")
bg('bg2', B2 + 'in_the_depths.json', {"type": "neoorigins:condition_passive", "interval": 40,
                                      "condition": {"type": "neoorigins:height", "comparison": "<=", "compare_to": -16},
                                      "entity_action": {"type": "neoorigins:apply_effect", "effect": "minecraft:haste",
                                                        "duration": 100, "amplifier": 0}},
   desc="Abaixo de Y -16 você ganha Pressa I.")
bg('bg2', B2 + 'passado.json', am("minecraft:generic.attack_speed", 0.10, "add_multiplied_total",
                                  equipment_condition={"slot": "mainhand", "tag": "minecraft:swords"}),
   desc="+10% de velocidade de ataque com espadas.")
bg('bg2', B2 + 'safe_flesh.json', {"type": "neoorigins:effect_immunity", "effects": ["minecraft:hunger"]},
   desc="Estômago de rua: imune ao efeito Fome (carne podre não faz mal).")
bg('bg2', B2 + 'safe_potate.json', {"type": "neoorigins:simple", "hidden": True})
bg('bg2', B2 + 'sous_chef.json', {"type": "neoorigins:action_on_event", "event": "mod_crafted_food_saturation",
                                  "modifier": {"operation": "add_base", "value": 0.25}},
   desc="Comida que você prepara sacia mais.")
bg('bg2', B2 + 'swipe.json', {"type": "neoorigins:sneaky"}, name="Mãos Leves",
   desc="Você passa despercebido: mobs só te notam de mais perto.")
bg('bg2', B2 + 'suspicion.json', {"type": "neoorigins:simple", "hidden": True})

bg('bg', B1 + 'legacy_sword.json', {"type": "neoorigins:starting_equipment", "grant_id": "sword", "item": "minecraft:iron_sword",
                                    "enchantments": [{"id": "minecraft:smite", "level": 2}, {"id": "minecraft:unbreaking", "level": 2}]},
   desc="Começa com a espada de ferro da família (Julgamento II, Inquebrável II).")


# ---------------- ORIGINS: CLASSES ISS (active spells in the old Origins wrapper) ----------------
J['iss'] = zipfile.ZipFile((HF_INSTANCE + 'mods/Origins-Classes-ISS-1.21.1-NeoOrigins-1.0.2.jar'))
IP = 'origins_classes_iss/origins/powers/'
o = load('iss', IP + 'warlock_magic_missile.json')
cast = o['entity_action']
save(IP + 'warlock_magic_missile.json', keepmeta(o, {"type": "neoorigins:active_ability", "cooldown_ticks": 60,
     "cooldown_icon": "minecraft:amethyst_shard",
     "entity_action": {"type": "neoorigins:if_else", "condition": {"type": "neoorigins:night"}, "if_action": cast}}))
o = load('iss', IP + 'sorcerer_spells.json')
ea = o['entity_action']
ea['condition'] = {"type": "neoorigins:biome", "tag": "c:is_cold"}
save(IP + 'sorcerer_spells.json', keepmeta(o, {"type": "neoorigins:active_ability", "cooldown_ticks": 60,
     "cooldown_icon": "minecraft:blaze_powder", "entity_action": ea}))
o = load('iss', IP + 'warlock_golden_apple.json')
o['entity_action'] = {"type": "neoorigins:and", "actions": [
    {"type": "neoorigins:apply_effect", "effect": "minecraft:weakness", "duration": 24000, "amplifier": 1},
    {"type": "neoorigins:apply_effect", "effect": "minecraft:slowness", "duration": 24000, "amplifier": 1}]}
save(IP + 'warlock_golden_apple.json', o)
for p_ in ('warlock_penalties', 'warlock_cooldown'):
    o = load('iss', IP + p_ + '.json')
    save(IP + p_ + '.json', {"type": "neoorigins:simple", "hidden": True})

print(len(written), 'files')
print('\n'.join(written))
