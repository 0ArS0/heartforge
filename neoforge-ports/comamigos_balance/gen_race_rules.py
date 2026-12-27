"""Race rules ("raças dinâmicas"): which classes / backgrounds each race can pick.

Writes, into the balance datapack (resourcepacks/balance, TOP priority):
 - data/neoorigins/origins/origin_layers/class.json       (NeoOrigins classes; the Classes-ISS layer folds in untouched)
 - data/origins_backgrounds/origin_layers/background.json (both background mods, merged, replace=true)
Each forbidden pairing becomes a conditioned entry: NeoOrigins hides it on the picker and rejects it on the server.
The faction rules (vampire / werewolf / hunter) and the race+class affinities live in Java (tier/RaceRules.java).
usage: python gen_race_rules.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BAL = os.path.join(HERE, 'src', 'main', 'resources', 'resourcepacks', 'balance', 'data')

N = 'neoorigins:'
F = 'origins_fantasy:'
UNDEAD = [N + 'skeleton', N + 'revenant', N + 'necromancer', N + 'wraith', N + 'phantom', N + 'vampire', F + 'lich', F + 'lich_two']
CONSTRUCT = [N + 'automaton', N + 'golem', N + 'stoneguard']
FIRE = [N + 'blazeling', N + 'cinderborn', N + 'fire_mage']
TINY = [N + 'tiny', N + 'inchling']
UNHOLY = [F + 'fiend', F + 'fiend_two', F + 'fiend_three', F + 'hag', F + 'hag_two']   # sangue infernal / pacto profano
HUGE = [F + 'ogre', F + 'troll', N + 'golem']
ENT = ['comamigos_balance:ent']
FALLEN = ['comamigos_balance:fallen_heart']

# origin -> races that can NOT pick it
CLASS_RULES = {
    N + 'class_paladin': UNDEAD + UNHOLY + FALLEN,        # a luz rejeita quem a morte ou o inferno já reclamou
    N + 'class_titan': TINY,
    N + 'class_rogue': HUGE,                     # grandes demais para andar nas sombras
    N + 'class_fisher': FIRE,                    # a água fere
    N + 'class_cook': [N + 'automaton'],         # não come, não entende de sabor
    N + 'class_farmer': [N + 'automaton'],
    N + 'class_lumberjack': ENT,                 # derrubar árvores seria derrubar irmãos
}
BACKGROUND_RULES = {
    'origins_backgrounds:acolyte': UNDEAD + UNHOLY + FALLEN,      # nenhum templo aceitaria
    'origins_backgrounds:fisher': FIRE,
    'origins_backgrounds_two:angler': FIRE,
    'origins_backgrounds:farmhand': UNDEAD + CONSTRUCT,   # vida comum de quem nunca morreu nem foi forjado
    'origins_backgrounds:fresh_face': UNDEAD + CONSTRUCT,
    'origins_backgrounds_two:woodsman': ENT,
    'origins_backgrounds_two:butcher': ENT,
}

CLASSES = ['class_warrior', 'class_archer', 'class_miner', 'class_beastmaster', 'class_explorer', 'class_sentinel',
           'class_blacksmith', 'class_cleric', 'class_cook', 'class_farmer', 'class_fisher', 'class_herbalist',
           'class_lumberjack', 'class_mason', 'class_merchant', 'class_nitwit', 'class_paladin', 'class_rancher',
           'class_rogue', 'class_scout', 'class_titan', 'class_berserker']
BACKGROUNDS = ['origins_backgrounds:fresh_face', 'origins_backgrounds:acolyte', 'origins_backgrounds:athlete',
               'origins_backgrounds:farmhand', 'origins_backgrounds:fisher', 'origins_backgrounds:guard',
               'origins_backgrounds:haunted', 'origins_backgrounds:retainer', 'origins_backgrounds:novice_mage',
               'origins_backgrounds:sailor', 'origins_backgrounds:pirate', 'origins_backgrounds:cultist',
               'origins_backgrounds:scribe', 'origins_backgrounds:soldier', 'origins_backgrounds:coalminer',
               'origins_backgrounds:cryptkeeper',
               'origins_backgrounds_two:greenwitch', 'origins_backgrounds_two:hunter', 'origins_backgrounds_two:trader',
               'origins_backgrounds_two:swashbuckler', 'origins_backgrounds_two:deep_miner', 'origins_backgrounds_two:miner',
               'origins_backgrounds_two:blacksmith', 'origins_backgrounds_two:cook', 'origins_backgrounds_two:sentry',
               'origins_backgrounds_two:bounty_hunter', 'origins_backgrounds_two:disenchanter',
               'origins_backgrounds_two:pickpocket', 'origins_backgrounds_two:woodsman', 'origins_backgrounds_two:angler',
               'origins_backgrounds_two:acrobat', 'origins_backgrounds_two:butcher', 'origins_backgrounds_two:alchemist',
               'origins_backgrounds_two:street_rat']


def entry(origin, rules):
    banned = rules.get(origin)
    if not banned:
        return origin
    return {"origin": origin, "condition": {"type": "neoorigins:and", "conditions": [
        {"type": "neoorigins:origin", "layer": "neoorigins:origin", "origin": r, "inverted": True} for r in banned]}}


def write(rel, obj):
    p = os.path.join(BAL, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


write('neoorigins/origins/origin_layers/class.json', {
    "replace": True, "order": 2, "name": "origins.layer.class", "allow_random": True, "auto_choose": False,
    "hidden": False, "enabled": True, "origins": [entry(N + c, CLASS_RULES) for c in CLASSES]})
write('origins_backgrounds/origin_layers/background.json', {
    "replace": True, "order": 15, "enabled": True, "allow_random": True,
    "origins": [entry(b, BACKGROUND_RULES) for b in BACKGROUNDS]})
print(len(CLASS_RULES), 'class rules,', len(BACKGROUND_RULES), 'background rules')
