"""Race panel texts for the "raças dinâmicas" (effects live in tier/RaceRules.java, keep both in sync):
 - comamigos_balance:afinidade_<race>  "Afinidades": race + class variants (panel section Afinidades)
 - comamigos_balance:interdito_<race>  what the race's body can never become / walk (panel section Fraquezas)
Reads/writes the race origin files in the balance datapack (run after gen_races.py).
usage: python gen_affinities.py
"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import json, os, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BAL = os.path.join(HERE, 'src', 'main', 'resources', 'resourcepacks', 'balance', 'data')
N, F = 'neoorigins:', 'origins_fantasy:'
M = (HF_INSTANCE + 'mods/')
JARS = {'neoorigins': zipfile.ZipFile(M + 'neoorigins-2.2.38-1.21.1.jar'),
        'origins_fantasy': zipfile.ZipFile(M + 'Origins-Fantasy-1.21.1-NeoOrigins-1.1.3.jar')}
UNDEAD = [N + 'skeleton', N + 'revenant', N + 'necromancer', N + 'wraith', N + 'phantom', N + 'vampire', F + 'lich', F + 'lich_two']
CONSTRUCT = [N + 'automaton', N + 'golem', N + 'stoneguard', N + 'shulk']
FIRE_BLOOD = [N + 'draconic', N + 'blazeling', N + 'cinderborn', N + 'fire_mage']
FIRE_FRAIL = [N + 'blazeling', N + 'cinderborn', N + 'fire_mage']
BLIGHT = [N + 'sporeling', N + 'slime', N + 'sculkborn']
FIEND = [F + 'fiend', F + 'fiend_two', F + 'fiend_three']
ENT = ['comamigos_balance:ent']
FALLEN = ['comamigos_balance:fallen_heart']

# (races, line) — one line per affinity, shown on each race of the group
AFF = [
    (FIEND, 'Clérigo Demoníaco (Clérigo): suas curas incendeiam os inimigos ao redor; curam mais no Nether e menos sob o sol.'),
    (UNDEAD, 'Clérigo Profano (Clérigo): cada inimigo abatido devolve 1 coração, mas toda outra cura rende menos.'),
    ([N + 'draconic'], 'Cavaleiro Dracônico (Guerreiro): golpes corpo a corpo alimentam as glândulas de fogo.'),
    ([N + 'dwarf', F + 'dwarf'], 'Mestre-Forjador (Ferreiro): a bigorna nunca racha em suas mãos e cada reparo devolve mais vida à peça.'),
    ([F + 'elf', F + 'elf_two'], 'Arqueiro Élfico (Arqueiro): nas florestas, o arco se tensiona mais rápido.'),
    ([F + 'lich', F + 'lich_two'], 'Arquilich (Arquimago): a mana flui mais forte à noite e mais fraca sob o sol.'),
    ([F + 'hag', F + 'hag_two'], 'Bruxa do Pacto (Bruxo): seus golpes enfraquecem a vítima de tempos em tempos.'),
    ([F + 'orc'], 'Fúria de Sangue (Berserker): ferido abaixo da metade, você fica mais forte.'),
    ([F + 'goblin'], 'Mercador Trapaceiro (Mercador): aldeões te dão preço de herói.'),
    ([N + 'automaton'], 'Escavadora (Mineiro): no fundo da terra suas engrenagens giram mais rápido; na chuva, emperram.'),
    ([N + 'sylvan'], 'Druida (Herbalista): plantações e mudas ao seu redor crescem sozinhas de tempos em tempos.'),
    ([N + 'merling'], 'Filho das Marés (Pescador): com a vara na mão, o mar te favorece.'),
    ([F + 'troll'], 'Colosso (Titã): quase nada te derruba do lugar.'),
    ([F + 'fae', F + 'fae_two'], 'Canção Feérica (Bardo): de tempos em tempos sua música regenera quem está perto.'),
    ([N + 'siren'], 'Canto da Sereia (Bardo): seus golpes deixam os inimigos lentos e embalados.'),
    ([N + 'golem'], 'Muralha Viva (Sentinela): seu corpo de pedra ganha mais armadura.'),
    ([N + 'caveborn'], 'Olhos da Profundeza (Mineiro): abaixo das pedras-base do mundo antigo, você enxerga no escuro.'),
    (ENT, 'Guardião do Bosque (Herbalista): o Toque da Vida custa metade da fome e se espalha pelas plantas em volta.'),
    (ENT, 'Muralha de Raízes (Sentinela): as Raízes Predatórias recarregam em 25 s.'),
    (ENT, 'Pomar Vivo (Fazendeiro): os frutos caem a cada 6 a 9 min.'),
    (FALLEN, 'Deicida (Bruxo): cada golpe num grande chefe arranca 1 de essência, uma vez a cada 2 s.'),
    ([N + 'vampire'], 'Ascensão (vampiro de verdade): se a sede da noite te aceitar, seu corpo ganha mais 2 corações.'),
]

# interdicts: (races, line)
INTER = [
    (FIRE_BLOOD, 'Seu sangue fervente queima a maldição vampírica antes que ela crie raízes.'),
    (CONSTRUCT, 'Sem sangue nem coração, você nunca será vampiro nem lobisomem.'),
    ([r for r in UNDEAD if r != N + 'vampire'], 'A morte já te reclamou: vampirismo e licantropia não te tocam, e o alho dos caçadores te queima.'),
    ([N + 'vampire'], 'A fera da lua não mora em corpo frio, e o alho dos caçadores te queima.'),
    (BLIGHT, 'A praga não reconhece seu corpo como carne: nem vampiro, nem lobisomem.'),
    ([N + 'draconic'], 'A fera da lua não encontra coração quente o bastante para morar.'),
    (UNDEAD, 'A luz não aceita um Paladino que a morte já reclamou.'),
    ([N + 'tiny', N + 'inchling'], 'Pequeno demais para ser um Titã.'),
    ([F + 'ogre', F + 'troll', N + 'golem'], 'Grande demais para andar nas sombras como Ladino.'),
    (FIRE_FRAIL, 'A água te fere: o caminho do Pescador não é para você.'),
    ([N + 'automaton'], 'Você come só para abastecer o núcleo, sem sentir sabor: nada de Cozinheiro ou Fazendeiro.'),
    (ENT, 'Seiva não é sangue: nem vampiro, nem lobisomem.'),
    (ENT, 'Derrubar árvores seria derrubar irmãos: nada de Lenhador, lenhador de ofício ou açougueiro.'),
    (FALLEN, 'Sem coração no peito, nem a sede da noite nem a fera da lua têm onde morar.'),
    (FALLEN, 'A luz não aceita quem vive de um vazio: nada de Paladino nem de acólito.'),
    (UNDEAD + CONSTRUCT[:3], 'Uma vida comum de lavrador ou recém-chegado nunca foi a sua.'),
]


def path_of(oid):
    ns, p = oid.split(':')
    return ns, p, os.path.join(BAL, ns, 'origins', 'origins', p + '.json')


def write(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf8'), indent=2, ensure_ascii=False)


def collect(table):
    out = {}
    for races, line in table:
        for r in races:
            out.setdefault(r, []).append(line)
    return out


pdir = os.path.join(BAL, 'comamigos_balance', 'origins', 'powers')

# ---- carnivores: only meat and fish (NeoOrigins tag neoorigins:meat_foods, extended with Farmer's Delight meat dishes)
CARNIVORES = [N + 'draconic', N + 'feline', N + 'arachnid', N + 'gorgon']
FD_MEAT = ['bacon', 'cooked_bacon', 'bacon_and_eggs', 'bacon_sandwich', 'baked_cod_stew', 'barbecue_stick', 'beef_patty',
           'beef_stew', 'chicken_cuts', 'cooked_chicken_cuts', 'chicken_sandwich', 'chicken_soup', 'cod_roll', 'cod_slice',
           'cooked_cod_slice', 'mutton_chops', 'cooked_mutton_chops', 'dog_food', 'fish_stew', 'grilled_salmon', 'ham',
           'smoked_ham', 'hamburger', 'honey_glazed_ham', 'minced_beef', 'mutton_wrap', 'pasta_with_meatballs',
           'pasta_with_mutton_chop', 'roast_chicken', 'roasted_mutton_chops', 'salmon_roll', 'salmon_slice',
           'cooked_salmon_slice', 'shepherds_pie', 'steak_and_potatoes']
def scan_meat(mods_dir):
    """Every item of every mod whose id says meat or fish (models/item/*.json names), minus tools/blocks/eggs."""
    import re, zipfile
    words = re.compile(r'(^|_)(beef|pork|porkchop|mutton|chicken|rabbit|cod|salmon|fish|steak|bacon|ham|jerky|sausage|meat|'
                       r'meatball|flesh|drumstick|chop|chops|rib|ribs|kebab|venison|squid|calamari|crab|shrimp|prawn|lobster|'
                       r'tentacle|clam|eel|tuna|trout|carp|catfish|pufferfish|tropical_fish|liver|tongue|bone_marrow|'
                       r'giblets|haunch|loin|fillet|filet|wing|leg|thigh|egg_and_bacon|burger|hamburger|kebab|skewer)(_|$)')
    bad = re.compile(r'spawn_egg|bucket|_rod|fishing|armor|helmet|chestplate|leggings|boots|banner|_block|trophy|pattern|'
                     r'_sign|hook|_net|statue|skull|smithing|_door|_trapdoor|_bed|_carpet|_wool|_slab|_stairs|_wall|_fence|'
                     r'_planks|_log|_leaves|scale|feather|_shield|_sword|_axe|_bow|_staff|_wand|_pickaxe|_shovel|_hoe|'
                     r'chicken_coop|fish_trap|_jar|_mount|_saddle|_skin|_leather|cage|crate|tank|bowl$|pot$|net$')
    found = set()
    for jar in os.listdir(mods_dir):
        if not jar.endswith('.jar'):
            continue
        try:
            with zipfile.ZipFile(os.path.join(mods_dir, jar)) as z:
                for n in z.namelist():
                    m = re.match(r'assets/([a-z0-9_.-]+)/models/item/([a-z0-9_/.-]+)\.json$', n)
                    if not m or '/' in m.group(2):
                        continue
                    ns, item = m.groups()
                    if ns != 'minecraft' and words.search(item) and not bad.search(item):
                        found.add(f'{ns}:{item}')
        except Exception:
            pass
    return sorted(found)


MODS = (HF_INSTANCE + 'mods')
MEAT_IDS = [f'farmersdelight:{i}' for i in FD_MEAT] + scan_meat(MODS)
# common tags for meat/fish dishes + our own hearts (boss and Tier hearts must stay edible for carnivores)
MEAT_TAGS = ['#c:foods/raw_meat', '#c:foods/cooked_meat', '#c:foods/raw_fish', '#c:foods/cooked_fish',
             '#c:foods/raw_meats', '#c:foods/cooked_meats', '#c:foods/raw_fishes', '#c:foods/cooked_fishes',
             '#comamigos_balance:edible_hearts']
write(os.path.join(BAL, 'neoorigins', 'tags', 'item', 'meat_foods.json'),
      {"replace": False, "values": [{"id": i, "required": False} for i in sorted(set(MEAT_IDS)) + MEAT_TAGS]})
print(len(set(MEAT_IDS)), 'meat/fish items in the carnivore diet')
for f in os.listdir(pdir):
    if f.startswith(('afinidade_', 'interdito_')):
        os.remove(os.path.join(pdir, f))

aff, inter = collect(AFF), collect(INTER)
write(os.path.join(pdir, 'interdito_carnivoro.json'), {
    "type": "neoorigins:action_on_event", "event": "food_eaten",
    "entity_action": {"type": "neoorigins:if_else",
                      "condition": {"type": "neoorigins:not", "condition": {"type": "neoorigins:food_item_in_tag", "tag": "#neoorigins:meat_foods"}},
                      "if_action": {"type": "neoorigins:cancel_event"}},
    "name": {"text": "Carnívoro"},
    "description": {"text": "Seu corpo só aceita carne e peixe, crus ou preparados. Pão, frutas e verduras você cospe antes de engolir."}})
missing = []
for oid in sorted(set(aff) | set(inter) | set(CARNIVORES)):
    ns, p, op = path_of(oid)
    if os.path.exists(op):
        o = json.load(open(op, encoding='utf8'))
    else:                                          # not overridden yet: start from the mod's own file
        try:
            o = json.loads(JARS[ns].read(f'data/{ns}/origins/origins/{p}.json').decode('utf8'))
        except KeyError:
            missing.append(oid)
            continue
    o['powers'] = [x for x in o['powers'] if not x.startswith(('comamigos_balance:afinidade_', 'comamigos_balance:interdito_'))]
    tag = p if ns in ('neoorigins', 'comamigos_balance') else f'fantasy_{p}'
    if oid in CARNIVORES:
        o['powers'].append('comamigos_balance:interdito_carnivoro')
    if oid in aff:
        write(os.path.join(pdir, f'afinidade_{tag}.json'), {"type": "neoorigins:simple", "name": {"text": "Afinidades"},
                                                           "description": {"text": ' '.join(aff[oid])}})
        o['powers'].append(f'comamigos_balance:afinidade_{tag}')
    if oid in inter:
        write(os.path.join(pdir, f'interdito_{tag}.json'), {"type": "neoorigins:simple", "name": {"text": "Interditos"},
                                                           "description": {"text": ' '.join(inter[oid])}})
        o['powers'].append(f'comamigos_balance:interdito_{tag}')
    write(op, o)
print(len(aff), 'races with affinities,', len(inter), 'with interdicts; not overridden here:', missing)
