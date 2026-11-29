"""Árvore de Talentos (Pufferfish's Skills), category comamigos_balance:talentos.

Layout: a root in the centre and SIX branches (schools) around it - Combate, Sombra, Precisão, Exploração, Arcano,
Resistência. Each branch: 3 nodes, a hub, then an oath - two paths that exclude each other (pick one) - and a keystone
reached from either path. Between neighbouring branches, a hybrid node links them (a ring: many routes through the tree).

Class integration (TalentAffinity.java, generated here): every talent belongs to a school, and its bonus is multiplied
by the player's affinity with that school = class affinity (focus 125% / secondary 100% / neutral 75% / off-focus 40%)
+ background bonus (+15% in its theme), capped at 140%. Anyone can learn anything, but a Berserker who goes Arcano
gets 40% of it, while a Wizard gets 125%. Hybrid talents use the average of their two schools.
The bonus is applied by our own reward type comamigos_balance:talento (TalentReward.java), recomputed when the class
or background changes.

Limits: shared pool, at most 50 points spent of the 85 a single route through every branch would cost; oaths force a
choice; keystones need 22 points already spent. Points: 2 at Tier I, +3 per tier, +1 per key boss and boss hunt.

Also writes the look: a full-screen background, frames per school and node size (52x52, drawn at 26), line colours.
usage: python gen_skills.py
"""
import json, math, os, shutil, struct, zlib
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'src/main/resources/data/comamigos_balance/puffish_skills')
A_ = os.path.join(HERE, 'src/main/resources/assets/comamigos_balance')
TEX = os.path.join(A_, 'textures/gui/talents')
SPR = os.path.join(A_, 'textures/gui/talents')   # node frames are GUI sprites (looked up in the sprite atlas)
JAVA = os.path.join(HERE, 'src/main/java/dev/porting/balance/tier/TalentAffinity.java')
CAT = 'talentos'
UNIT = 46          # pixels per layout unit (frames are 26 px x size)
SPENT_LIMIT = 50

# ---------------------------------------------------------------- schools
SCHOOLS = ['combate', 'sombra', 'precisao', 'exploracao', 'arcano', 'resistencia']
SCHOOL_PT = {'combate': 'Combate', 'sombra': 'Sombra', 'precisao': 'Precisão', 'exploracao': 'Exploração',
             'arcano': 'Arcano', 'resistencia': 'Resistência'}
SCHOOL_COLOR = {'combate': (230, 70, 60), 'sombra': (150, 90, 220), 'precisao': (240, 160, 50),
                'exploracao': (90, 200, 90), 'arcano': (80, 140, 255), 'resistencia': (70, 210, 210),
                'hibrido': (220, 180, 90), 'raiz': (255, 190, 80)}
F, S, N, O = 1.25, 1.0, 0.75, 0.4


def aff(**kw):
    """affinity vector: schools not given are neutral."""
    return [kw.get(s, N) for s in SCHOOLS]


# class id -> affinity (focus / secondary / off-focus); name key for messages
CLASSES = {
    'neoorigins:class_warrior': aff(combate=F, resistencia=S, arcano=O),
    'neoorigins:class_berserker': aff(combate=F, sombra=S, arcano=O),
    'neoorigins:class_titan': aff(resistencia=F, combate=S, sombra=O, arcano=O),
    'neoorigins:class_sentinel': aff(resistencia=F, combate=S, arcano=O),
    'neoorigins:class_paladin': aff(resistencia=F, combate=S, sombra=O),
    'neoorigins:class_archer': aff(precisao=F, sombra=S, arcano=O),
    'neoorigins:class_rogue': aff(sombra=F, precisao=S, arcano=O),
    'neoorigins:class_scout': aff(exploracao=F, sombra=S),
    'neoorigins:class_explorer': aff(exploracao=F, precisao=S),
    'neoorigins:class_beastmaster': aff(exploracao=F, combate=S),
    'neoorigins:class_herbalist': aff(exploracao=F, arcano=S),
    'neoorigins:class_cleric': aff(arcano=F, resistencia=S, sombra=O),
    'neoorigins:class_miner': aff(exploracao=F, resistencia=S),
    'neoorigins:class_lumberjack': aff(exploracao=F, combate=S),
    'neoorigins:class_blacksmith': aff(exploracao=F, resistencia=S),
    'neoorigins:class_mason': aff(exploracao=F, resistencia=S),
    'neoorigins:class_farmer': aff(exploracao=F),
    'neoorigins:class_rancher': aff(exploracao=F),
    'neoorigins:class_fisher': aff(exploracao=F, precisao=S),
    'neoorigins:class_cook': aff(exploracao=F, resistencia=S),
    'neoorigins:class_merchant': aff(exploracao=F, sombra=S),
    'neoorigins:class_nitwit': aff(),
    'origins_classes_iss:bard': aff(arcano=F, sombra=S),
    'origins_classes_iss:warlock': aff(arcano=F, sombra=S),
    'origins_classes_iss:sorcerer': aff(arcano=F, combate=O),
    'origins_classes_iss:shadowcaster': aff(arcano=F, sombra=S, combate=O),
    'origins_classes_iss:mystic': aff(arcano=F, resistencia=S, combate=O),
    'origins_classes_iss:warmage': aff(arcano=F, combate=S),
    'origins_classes_iss:wizard': aff(arcano=F, exploracao=S, combate=O),
    'origins_classes_iss:archmagus': aff(arcano=F, combate=O, precisao=O),
}
BG = 0.15
BACKGROUNDS = {
    'origins_backgrounds:acolyte': 'arcano', 'origins_backgrounds:athlete': 'exploracao',
    'origins_backgrounds:coalminer': 'exploracao', 'origins_backgrounds:cryptkeeper': 'sombra',
    'origins_backgrounds:cultist': 'arcano', 'origins_backgrounds:farmhand': 'exploracao',
    'origins_backgrounds:fisher': 'exploracao', 'origins_backgrounds:guard': 'resistencia',
    'origins_backgrounds:haunted': 'sombra', 'origins_backgrounds:novice_mage': 'arcano',
    'origins_backgrounds:pirate': 'sombra', 'origins_backgrounds:retainer': 'resistencia',
    'origins_backgrounds:sailor': 'exploracao', 'origins_backgrounds:scribe': 'arcano',
    'origins_backgrounds:soldier': 'combate',
    'origins_backgrounds_two:acrobat': 'sombra', 'origins_backgrounds_two:alchemist': 'arcano',
    'origins_backgrounds_two:angler': 'exploracao', 'origins_backgrounds_two:blacksmith': 'resistencia',
    'origins_backgrounds_two:bounty_hunter': 'precisao', 'origins_backgrounds_two:butcher': 'combate',
    'origins_backgrounds_two:cook': 'resistencia', 'origins_backgrounds_two:deep_miner': 'exploracao',
    'origins_backgrounds_two:disenchanter': 'arcano', 'origins_backgrounds_two:greenwitch': 'arcano',
    'origins_backgrounds_two:hunter': 'precisao', 'origins_backgrounds_two:miner': 'exploracao',
    'origins_backgrounds_two:pickpocket': 'sombra', 'origins_backgrounds_two:sentry': 'resistencia',
    'origins_backgrounds_two:street_rat': 'sombra', 'origins_backgrounds_two:swashbuckler': 'combate',
    'origins_backgrounds_two:trader': 'exploracao', 'origins_backgrounds_two:woodsman': 'exploracao',
}


# ---------------------------------------------------------------- attributes (base values at 100% affinity)
def A(attr, value, text, op='addition'):
    return (attr, op, value, text)


def dmg(p): return A('minecraft:generic.attack_damage', p / 100, f'+{p}% de dano corpo a corpo', 'multiply_base')
def aspd(p): return A('minecraft:generic.attack_speed', p / 100, f'+{p}% de velocidade de ataque', 'multiply_base')
def sweep(p): return A('minecraft:player.sweeping_damage_ratio', p / 100, f'+{p}% de dano do golpe em área')
def crit(p): return A('apothic_attributes:crit_chance', p / 100, f'+{p}% de chance de crítico')
def critd(p): return A('apothic_attributes:crit_damage', p / 100, f'+{p}% de dano crítico')
def leech(p): return A('apothic_attributes:life_steal', p / 100, f'+{p}% de roubo de vida')
def pierce(n): return A('apothic_attributes:armor_pierce', n, f'+{n} de perfuração de armadura')
def arrow(p): return A('apothic_attributes:arrow_damage', p / 100, f'+{p}% de dano de flecha')
def avel(p): return A('apothic_attributes:arrow_velocity', p / 100, f'+{p}% de velocidade da flecha')
def draw(p): return A('apothic_attributes:draw_speed', p / 100, f'+{p}% de velocidade ao puxar o arco')
def dodge(p): return A('apothic_attributes:dodge_chance', p / 100, f'+{p}% de chance de esquiva')
def mana(n): return A('irons_spellbooks:max_mana', n, f'+{n} de mana máxima')
def regen(p): return A('irons_spellbooks:mana_regen', p / 100, f'+{p}% de regeneração de mana')
def spow(p): return A('irons_spellbooks:spell_power', p / 100, f'+{p}% de poder mágico')
def cdr(p): return A('irons_spellbooks:cooldown_reduction', p / 100, f'+{p}% de redução de recarga das magias')
def cast(p): return A('irons_spellbooks:cast_time_reduction', p / 100, f'+{p}% de conjuração mais rápida')
def sres(p): return A('irons_spellbooks:spell_resist', p / 100, f'+{p}% de resistência a magia')
def hp(n): return A('minecraft:generic.max_health', n, f'+{n // 2} coração' + ('s' if n > 2 else '') + ' de vida')
def armor(n): return A('minecraft:generic.armor', n, f'+{n} de armadura')
def tough(n): return A('minecraft:generic.armor_toughness', n, f'+{n} de dureza de armadura')
def kbres(p): return A('minecraft:generic.knockback_resistance', p / 100, f'+{p}% de resistência a repulsão')
def heal(p): return A('apothic_attributes:healing_received', p / 100, f'+{p}% de cura recebida')
def burn(p): return A('minecraft:generic.burning_time', -p / 100, f'-{p}% de tempo pegando fogo', 'multiply_base')
def mine(p): return A('minecraft:player.block_break_speed', p / 100, f'+{p}% de velocidade de mineração', 'multiply_base')
def speed(p): return A('minecraft:generic.movement_speed', p / 100, f'+{p}% de velocidade de movimento', 'multiply_base')
def luck(n): return A('minecraft:generic.luck', n, f'+{n:g} de sorte')
def xpg(p): return A('apothic_attributes:experience_gained', p / 100, f'+{p}% de experiência ganha')
def reach(n): return A('minecraft:player.block_interaction_range', n, f'+{n:g} bloco de alcance para construir')
def fall(n): return A('minecraft:generic.safe_fall_distance', n, f'+{n} blocos de queda sem dano')
def breath(n): return A('minecraft:generic.oxygen_bonus', n, f'+{n} de fôlego debaixo d\'água')
def step(n): return A('minecraft:generic.step_height', n, 'Sobe blocos inteiros andando')


# ---------------------------------------------------------------- tree
# branch: school, oath names (A, B), nodes {slot: (title, icon, attrs)}
# slots: s1 s2 s3 (spine) H (hub) | a1 a2 NA (oath A) | b1 b2 NB (oath B) | K (keystone)
BRANCHES = [
    ('combate', ('Fúria', 'Esmagador'), {
        's1': ('Punho Firme', 'minecraft:stone_sword', [dmg(2)]),
        's2': ('Braço Forte', 'minecraft:iron_ingot', [dmg(2)]),
        's3': ('Ritmo de Batalha', 'minecraft:iron_sword', [aspd(3)]),
        'H': ('Guerreiro', 'minecraft:iron_axe', [dmg(3), pierce(1)]),
        'a1': ('Sangue Quente', 'minecraft:blaze_powder', [aspd(3)]),
        'a2': ('Ímpeto', 'minecraft:rabbit_foot', [dmg(3)]),
        'NA': ('Fúria Rubra', 'minecraft:crimson_fungus', [dmg(5), aspd(4)]),
        'b1': ('Peso do Golpe', 'minecraft:anvil', [pierce(2)]),
        'b2': ('Arco Largo', 'minecraft:golden_sword', [sweep(15)]),
        'NB': ('Esmagador', 'minecraft:mace', [pierce(3), sweep(20), dmg(3)]),
        'K': ('Mestre de Armas', 'minecraft:netherite_sword', [dmg(6), aspd(4), crit(3)]),
    }),
    ('sombra', ('Assassino', 'Sanguessuga'), {
        's1': ('Passos Leves', 'minecraft:leather_boots', [speed(2)]),
        's2': ('Olho Frio', 'minecraft:spyglass', [crit(2)]),
        's3': ('Esquiva', 'minecraft:phantom_membrane', [dodge(1)]),
        'H': ('Lâmina Oculta', 'minecraft:iron_sword', [crit(2), critd(8)]),
        'a1': ('Ponto Fraco', 'minecraft:arrow', [critd(8)]),
        'a2': ('Golpe Preciso', 'minecraft:flint', [crit(2)]),
        'NA': ('Assassino', 'minecraft:wither_skeleton_skull', [crit(3), critd(15)]),
        'b1': ('Lâmina Sedenta', 'minecraft:redstone', [leech(1)]),
        'b2': ('Sangria', 'minecraft:nether_wart', [leech(1)]),
        'NB': ('Sede de Sangue', 'minecraft:fermented_spider_eye', [leech(2), heal(5)]),
        'K': ('Sombra Viva', 'minecraft:ender_eye', [dodge(4), crit(3), speed(3)]),
    }),
    ('precisao', ('Franco-atirador', 'Saraivada'), {
        's1': ('Mira', 'minecraft:arrow', [arrow(4)]),
        's2': ('Puxada Firme', 'minecraft:string', [draw(5)]),
        's3': ('Flecha Veloz', 'minecraft:feather', [avel(5)]),
        'H': ('Atirador', 'minecraft:bow', [arrow(5), draw(5)]),
        'a1': ('Respiração Contida', 'minecraft:spectral_arrow', [arrow(4)]),
        'a2': ('Ponta de Aço', 'minecraft:iron_nugget', [arrow(4)]),
        'NA': ('Olho de Águia', 'minecraft:ender_pearl', [arrow(8), avel(10)]),
        'b1': ('Dedos Ligeiros', 'minecraft:tripwire_hook', [draw(6)]),
        'b2': ('Aljava Cheia', 'minecraft:bundle', [draw(6)]),
        'NB': ('Saraivada', 'minecraft:crossbow', [draw(10), speed(3)]),
        'K': ('Mestre Arqueiro', 'minecraft:tipped_arrow', [arrow(8), draw(8), crit(3)]),
    }),
    ('exploracao', ('Garimpeiro', 'Viajante'), {
        's1': ('Mão Calejada', 'minecraft:stone_pickaxe', [mine(5)]),
        's2': ('Passo Largo', 'minecraft:leather_boots', [speed(2)]),
        's3': ('Trevo no Bolso', 'minecraft:emerald', [luck(0.5)]),
        'H': ('Andarilho', 'minecraft:compass', [mine(5), speed(2)]),
        'a1': ('Picareta Afiada', 'minecraft:iron_pickaxe', [mine(6)]),
        'a2': ('Aprendiz Atento', 'minecraft:experience_bottle', [xpg(5)]),
        'NA': ('Faro de Tesouro', 'minecraft:diamond', [luck(1), xpg(10), mine(5)]),
        'b1': ('Pouso Leve', 'minecraft:feather', [fall(2)]),
        'b2': ('Braço Longo', 'minecraft:scaffolding', [reach(0.5)]),
        'NB': ('Pés Leves', 'minecraft:golden_boots', [speed(4), fall(3), breath(2)]),
        'K': ('Mestre Explorador', 'minecraft:netherite_pickaxe', [mine(10), speed(3), luck(1), step(0.5)]),
    }),
    ('arcano', ('Arquimago', 'Maré Arcana'), {
        's1': ('Centelha', 'minecraft:lapis_lazuli', [mana(15)]),
        's2': ('Foco', 'minecraft:amethyst_shard', [spow(2)]),
        's3': ('Fluxo', 'minecraft:prismarine_crystals', [regen(5)]),
        'H': ('Erudito', 'minecraft:book', [mana(25), spow(3)]),
        'a1': ('Palavra de Poder', 'minecraft:glowstone_dust', [spow(3)]),
        'a2': ('Língua Rápida', 'minecraft:clock', [cast(3)]),
        'NA': ('Arquimago', 'minecraft:enchanted_book', [spow(6), cast(4)]),
        'b1': ('Mente Ágil', 'minecraft:sugar', [cdr(3)]),
        'b2': ('Poço Profundo', 'minecraft:heart_of_the_sea', [regen(8)]),
        'NB': ('Maré Arcana', 'minecraft:conduit', [cdr(5), regen(10), mana(25)]),
        'K': ('Coração Arcano', 'minecraft:nether_star', [spow(6), mana(50), cdr(4)]),
    }),
    ('resistencia', ('Muralha', 'Sangue de Ferro'), {
        's1': ('Pele Grossa', 'minecraft:leather_chestplate', [armor(1)]),
        's2': ('Postura', 'minecraft:iron_boots', [kbres(5)]),
        's3': ('Vigor', 'minecraft:golden_apple', [hp(2)]),
        'H': ('Couraça Viva', 'minecraft:shield', [armor(1), tough(1)]),
        'a1': ('Escudo de Ferro', 'minecraft:iron_block', [armor(1)]),
        'a2': ('Pés no Chão', 'minecraft:anvil', [kbres(5)]),
        'NA': ('Inabalável', 'minecraft:netherite_chestplate', [armor(2), tough(1), kbres(10)]),
        'b1': ('Sangue Quente', 'minecraft:glistering_melon_slice', [heal(5)]),
        'b2': ('Coração Forte', 'minecraft:apple', [hp(2)]),
        'NB': ('Sangue de Ferro', 'minecraft:enchanted_golden_apple', [heal(10), hp(2), sres(4)]),
        'K': ('Bastião', 'minecraft:totem_of_undying', [hp(2), armor(2), burn(25), sres(4)]),
    }),
]
# hybrid node between branch i and i+1
HYBRIDS = [
    ('Duelista', 'minecraft:golden_sword', [dmg(3), crit(2)]),               # combate - sombra
    ('Caçador Noturno', 'minecraft:spectral_arrow', [arrow(4), dodge(1)]),   # sombra - precisao
    ('Batedor', 'minecraft:spyglass', [draw(5), speed(2)]),                  # precisao - exploracao
    ('Erudito Andarilho', 'minecraft:map', [xpg(5), mana(15)]),             # exploracao - arcano
    ('Égide Mística', 'minecraft:shield', [sres(5), armor(1)]),             # arcano - resistencia
    ('Guardião', 'minecraft:iron_chestplate', [armor(1), dmg(3)]),          # resistencia - combate
]
LAYOUT = {'s1': (1.25, 0), 's2': (2.25, 0), 's3': (3.25, 0), 'H': (4.45, 0),
          'a1': (5.5, -0.85), 'a2': (6.5, -1.3), 'NA': (7.6, -1.6),
          'b1': (5.5, 0.85), 'b2': (6.5, 1.3), 'NB': (7.6, 1.6), 'K': (8.9, 0)}
LINKS = [('s1', 's2'), ('s2', 's3'), ('s3', 'H'), ('H', 'a1'), ('a1', 'a2'), ('a2', 'NA'), ('H', 'b1'), ('b1', 'b2'),
         ('b2', 'NB'), ('NA', 'K'), ('NB', 'K')]
KIND = {'H': 'hub', 'NA': 'notable', 'NB': 'notable', 'K': 'keystone'}
COST = {'small': 1, 'hub': 2, 'notable': 2, 'keystone': 3, 'hybrid': 2}
REQ_SPENT = {'notable': 10, 'keystone': 22, 'hybrid': 6}
SIZE = {'small': 1.0, 'hub': 1.2, 'notable': 1.2, 'keystone': 1.5, 'hybrid': 1.15}


def hexcol(c):
    return '#%02X%02X%02X' % c


definitions, skills = {}, {}
links, exclusive = [], []
_rid = [0]


def node(sid, title, icon, attrs, kind, schools, label, extra_lines=()):
    col = SCHOOL_COLOR['hibrido' if kind == 'hybrid' else ('raiz' if not schools else schools[0])]
    frame_key = ('hibrido' if kind == 'hybrid' else ('raiz' if not schools else schools[0]))
    shape = {'small': 'small', 'hub': 'notable', 'notable': 'notable', 'keystone': 'keystone', 'hybrid': 'notable'}[kind]
    rewards = []
    for i, (attr, op, value, _t) in enumerate(attrs):
        rewards.append({"type": "comamigos_balance:talento",
                        "data": {"id": f"{sid}_{i}", "attribute": attr, "operation": op, "value": round(value, 4),
                                 "schools": schools, "title": title, "notify": i == 0}})
    cost = COST[kind]
    lines = [f'{label} • custa {cost} ponto' + ('s' if cost > 1 else '')]
    if REQ_SPENT.get(kind):
        lines.append(f'Exige {REQ_SPENT[kind]} pontos já gastos na árvore.')
    lines += list(extra_lines)
    if schools:
        lines.append('O efeito depende da afinidade da sua classe com ' +
                     ' e '.join(SCHOOL_PT[s] for s in schools) + ' (/afinidade).')
    d = {
        "title": {"text": title, "color": hexcol(col), "bold": kind != 'small'},
        "description": {"text": '\n'.join(a[3] for a in attrs), "color": "#C8C8D0"},
        "extra_description": {"text": '\n'.join(lines), "color": "#7A7A88"},
        "icon": {"type": "item", "data": {"item": icon}},
        "frame": {"type": "texture", "data": {
            s: f"comamigos_balance:textures/gui/talents/{shape}_{frame_key}_{s}.png"
            for s in ('unlocked', 'available', 'locked', 'excluded')}},
        "size": SIZE[kind],
        "rewards": rewards,
        "cost": cost,
    }
    if REQ_SPENT.get(kind):
        d["required_spent_points"] = REQ_SPENT[kind]
    definitions[sid] = d


# root: a small, neutral first point
node('raiz', 'Despertar do Coração', 'comamigos_balance:tier_heart_2', [xpg(3)], 'small', [], 'Origem',
     ['O primeiro passo de qualquer caminho.'])
definitions['raiz']['title']['bold'] = True
definitions['raiz']['size'] = 1.3
skills['raiz'] = {"x": 0, "y": 0, "definition": "raiz", "root": True}

n_br = len(BRANCHES)
for i, (school, (oath_a, oath_b), nodes) in enumerate(BRANCHES):
    ang = -math.pi / 2 + i * 2 * math.pi / n_br       # combate straight up, then clockwise
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    for slot, (title, icon, attrs) in nodes.items():
        kind = KIND.get(slot, 'small')
        sid = f'{school}_{slot.lower()}'
        extra = []
        if slot in ('a1', 'b1'):
            extra.append(f'Juramento: escolher {oath_a if slot == "a1" else oath_b} fecha o caminho de '
                         f'{oath_b if slot == "a1" else oath_a} neste ramo.')
        node(sid, title, icon, attrs, kind, [school], SCHOOL_PT[school], extra)
        d, l = LAYOUT[slot]
        skills[sid] = {"x": round((dx * d + px * l) * UNIT), "y": round((dy * d + py * l) * UNIT), "definition": sid}
    links.append(['raiz', f'{school}_s1'])
    links += [[f'{school}_{a.lower()}', f'{school}_{b.lower()}'] for a, b in LINKS]
    exclusive.append([f'{school}_a1', f'{school}_b1'])

for i, (title, icon, attrs) in enumerate(HYBRIDS):
    s1, s2 = BRANCHES[i][0], BRANCHES[(i + 1) % n_br][0]
    sid = f'hibrido_{s1}_{s2}'
    node(sid, title, icon, attrs, 'hybrid', [s1, s2], f'{SCHOOL_PT[s1]} + {SCHOOL_PT[s2]}',
         ['Liga dois ramos vizinhos.'])
    ang = -math.pi / 2 + (i + 0.5) * 2 * math.pi / n_br
    r = 3.05
    skills[sid] = {"x": round(math.cos(ang) * r * UNIT), "y": round(math.sin(ang) * r * UNIT), "definition": sid}
    links.append([f'{s1}_s2', sid])
    links.append([sid, f'{s2}_s2'])

# route cost: root + per branch (spine, hub, one oath, keystone) + hybrids
route = 1 + sum(3 + COST['hub'] + 2 + COST['notable'] + COST['keystone'] for _ in BRANCHES) + COST['hybrid'] * len(HYBRIDS)

# ---------------------------------------------------------------- textures
os.makedirs(TEX, exist_ok=True)
os.makedirs(SPR, exist_ok=True)
for f in os.listdir(TEX):
    os.remove(os.path.join(TEX, f))
SS = 4            # supersampling
R = 52            # texture size


def shape_poly(shape, s):
    c = s / 2
    if shape == 'small':      # octagon
        r = s * 0.46
        return [(c + r * math.cos(math.pi / 8 + k * math.pi / 4), c + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    if shape == 'notable':    # rounded diamond-square (45° square with cut tips)
        r = s * 0.49
        pts = []
        for k in range(4):
            a = k * math.pi / 2
            for off in (-0.10, 0.10):
                pts.append((c + r * math.cos(a + off), c + r * math.sin(a + off)))
        return pts
    # keystone: 8-point star
    pts = []
    for k in range(16):
        a = -math.pi / 2 + k * math.pi / 8
        rr = s * (0.49 if k % 2 == 0 else 0.36)
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    return pts


def frame_png(path, shape, color, state):
    s = R * SS
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    outer = shape_poly(shape, s)
    c = s / 2

    def scaled(k):
        return [(c + (x - c) * k, c + (y - c) * k) for x, y in outer]

    if state == 'unlocked':
        rim, inner, fill, glow = color, tuple(min(255, int(v * 1.35 + 40)) for v in color), \
            tuple(int(v * 0.32) for v in color), True
    elif state == 'available':
        rim, inner, fill, glow = tuple(int(v * 0.75 + 50) for v in color), (210, 205, 190), (28, 26, 34), False
    elif state == 'excluded':
        rim, inner, fill, glow = (110, 30, 30), (70, 20, 20), (22, 12, 14), False
    else:  # locked
        rim, inner, fill, glow = (70, 68, 78), (48, 46, 54), (20, 19, 24), False
    if glow:
        g = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        ImageDraw.Draw(g).polygon(scaled(1.0), fill=color + (150,))
        g = g.filter(ImageFilter.GaussianBlur(s * 0.05))
        img = Image.alpha_composite(img, g)
        d = ImageDraw.Draw(img)
    d.polygon(scaled(0.98), fill=(12, 10, 14, 255))                 # dark outline
    d.polygon(scaled(0.92), fill=rim + (255,))                       # coloured rim
    d.polygon(scaled(0.80), fill=(12, 10, 14, 255))
    d.polygon(scaled(0.76), fill=inner + (255,))                     # thin inner ring
    d.polygon(scaled(0.71), fill=fill + (255,))                      # body
    # soft top light on the body
    hl = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((c - s * 0.25, c - s * 0.33, c + s * 0.25, c - s * 0.02), fill=(255, 255, 255, 22 if state != 'locked' else 8))
    hl = hl.filter(ImageFilter.GaussianBlur(s * 0.04))
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).polygon(scaled(0.71), fill=255)
    img.paste(Image.alpha_composite(img, hl), (0, 0), mask)
    img.resize((R, R), Image.LANCZOS).save(path)


for key in list(SCHOOLS) + ['hibrido', 'raiz']:
    for shape in ('small', 'notable', 'keystone'):
        for state in ('unlocked', 'available', 'locked', 'excluded'):
            frame_png(os.path.join(SPR, f'{shape}_{key}_{state}.png'), shape, SCHOOL_COLOR[key], state)


def background(path, w=1024, h=1024):
    """Dark arcane parchment: deep blue-violet, soft centre glow, faint concentric rings and a hex rosette."""
    import random
    random.seed(7)
    img = Image.new('RGB', (w, h), (14, 12, 22))
    px = img.load()
    cx, cy = w / 2, h / 2
    for y in range(h):
        for x in range(w):
            r = math.hypot(x - cx, y - cy) / (w * 0.72)
            k = max(0.0, 1 - r)
            n = random.random() * 6
            px[x, y] = (int(12 + 26 * k * k + n), int(10 + 18 * k * k + n), int(20 + 36 * k * k + n))
    d = ImageDraw.Draw(img, 'RGBA')
    for rr in range(90, int(w * 0.75), 90):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(200, 170, 110, 14), width=2)
    for k in range(6):
        a = -math.pi / 2 + k * math.pi / 3
        d.line((cx, cy, cx + math.cos(a) * w, cy + math.sin(a) * w), fill=(200, 170, 110, 10), width=2)
    for k in range(3):
        a0 = -math.pi / 2 + k * 2 * math.pi / 3
        tri = [(cx + 300 * math.cos(a0 + j * 2 * math.pi / 3), cy + 300 * math.sin(a0 + j * 2 * math.pi / 3)) for j in range(3)]
    for flip in (0, math.pi):
        tri = [(cx + 330 * math.cos(-math.pi / 2 + flip + j * 2 * math.pi / 3),
                cy + 330 * math.sin(-math.pi / 2 + flip + j * 2 * math.pi / 3)) for j in range(3)]
        d.polygon(tri, outline=(200, 170, 110, 16), width=2)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(path)


background(os.path.join(TEX, 'background.png'))

# ---------------------------------------------------------------- data files
shutil.rmtree(D, ignore_errors=True)


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


write(os.path.join(D, 'config.json'), {"version": 3, "categories": [CAT]})
C = os.path.join(D, 'categories', CAT)
write(os.path.join(C, 'category.json'), {
    "title": {"text": "Talentos", "color": "#FFB347"},
    "description": {"text": "Seis ramos, um juramento em cada. O quanto cada talento rende depende da sua classe.", "color": "#C8C8D0"},
    "extra_description": {"text": f"No máximo {SPENT_LIMIT} pontos gastos. Pontos: Corações de Tier, bosses-chave e caçadas. Veja /afinidade.", "color": "#7A7A88"},
    "icon": {"type": "item", "data": {"item": "comamigos_balance:tier_heart_5"}},
    "background": {"texture": "comamigos_balance:textures/gui/talents/background.png", "width": 1024, "height": 1024, "position": "fill"},
    "colors": {
        "connections": {"locked": {"fill": "#2E2C38", "stroke": "#0C0A10"},
                        "available": {"fill": "#B8A27A", "stroke": "#0C0A10"},
                        "affordable": {"fill": "#F0D08A", "stroke": "#0C0A10"},
                        "unlocked": {"fill": "#FFC860", "stroke": "#3A2408"},
                        "excluded": {"fill": "#6E2020", "stroke": "#0C0A10"}},
        "points": {"fill": "#FFC860", "stroke": "#3A2408"},
    },
    "unlocked_by_default": True,
    "exclusive_root": False,
    "starting_points": 0,
    "spent_points_limit": SPENT_LIMIT,
})
write(os.path.join(C, 'definitions.json'), definitions)
write(os.path.join(C, 'skills.json'), skills)
write(os.path.join(C, 'connections.json'), {"normal": {"bidirectional": links}, "exclusive": {"bidirectional": exclusive}})

# ---------------------------------------------------------------- TalentAffinity.java
out = ['// GENERATED by gen_skills.py - do not edit.', 'package dev.porting.balance.tier;', '',
       'import java.util.Map;', '',
       '/** Affinity of each class with the talent schools, and the school each background favours. */',
       'public final class TalentAffinity {', '    private TalentAffinity() {}', '',
       '    public static final String[] SCHOOLS = {' + ', '.join(f'"{s}"' for s in SCHOOLS) + '};',
       '    public static final String[] SCHOOL_PT = {' + ', '.join(f'"{SCHOOL_PT[s]}"' for s in SCHOOLS) + '};',
       f'    public static final float NEUTRAL = {N}f, BACKGROUND_BONUS = {BG}f, MAX = 1.4f;', '',
       '    public static final Map<String, float[]> CLASSES = Map.ofEntries(']
ents = [f'            Map.entry("{k}", new float[] {{' + ', '.join(f'{v}f' for v in vals) + '})' for k, vals in CLASSES.items()]
out.append(',\n'.join(ents) + ');')
out.append('')
out.append('    public static final Map<String, Integer> BACKGROUNDS = Map.ofEntries(')
out.append(',\n'.join(f'            Map.entry("{k}", {SCHOOLS.index(v)})' for k, v in BACKGROUNDS.items()) + ');')
out += ['}', '']
os.makedirs(os.path.dirname(JAVA), exist_ok=True)
open(JAVA, 'w', encoding='utf8').write('\n'.join(out))

# ---------------------------------------------------------------- lang (respec item + affinity texts)
lang = {
    'item.comamigos_balance.respec_tome': ['Tomo do Esquecimento'] * 2,
    'comamigos_balance.respec.tooltip': ['Esquece todos os talentos e devolve os pontos gastos.'] * 2,
    'comamigos_balance.respec.how': ['Agache e use para ler.'] * 2,
    'comamigos_balance.respec.sneak': ['Agache e use para ler o tomo: todos os talentos serão esquecidos.'] * 2,
    'comamigos_balance.respec.done': ['As páginas se apagam... e os talentos com elas. Os pontos voltaram.'] * 2,
    'comamigos_balance.talent.learned': ['%s: eficácia %s%%'] * 2,
    'comamigos_balance.talent.offfocus': ['%s: eficácia %s%% (%s não é o foco de %s)'] * 2,
    'comamigos_balance.affinity.header': ['Afinidade dos talentos de %s:'] * 2,
    'comamigos_balance.affinity.noclass': ['sem classe'] * 2,
    'comamigos_balance.affinity.line': ['  %s: %s%%'] * 2,
    'comamigos_balance.affinity.background': ['Antecedente %s: +%s%% em %s'] * 2,
    'comamigos_balance.affinity.legend': ['125% foco da classe, 100% secundário, 75% neutro, 40% fora do foco.'] * 2,
}
write(os.path.join(HERE, 'skills_lang.json'), lang)

# respec item model/texture
write(os.path.join(A_, 'models/item/respec_tome.json'),
      {"parent": "minecraft:item/generated", "textures": {"layer0": "comamigos_balance:item/respec_tome"}})
_art = os.path.join(HERE, 'art', 'respec_tome.png')
if os.path.exists(_art):
    shutil.copyfile(_art, os.path.join(A_, 'textures/item/respec_tome.png'))

print(f'{len(skills)} talents ({len(BRANCHES)} branches, {len(HYBRIDS)} hybrids, {len(exclusive)} oaths), '
      f'one full route {route} points, spend limit {SPENT_LIMIT}; {len(os.listdir(TEX))} textures')
