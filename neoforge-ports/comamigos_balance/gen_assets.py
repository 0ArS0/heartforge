"""Generate assets/data for the progression items: textures (16x16 PNG), item models, lang (pt_br/en_us),
advancements comamigos_balance:tier/*, and boss heart drop files. usage: python gen_assets.py"""
import json, os, struct, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src/main/resources')
A = os.path.join(RES, 'assets/comamigos_balance')
D = os.path.join(RES, 'data/comamigos_balance')

def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f:
        if isinstance(obj, str): f.write(obj)
        else: json.dump(obj, f, indent=2, ensure_ascii=False)

ART = os.path.join(HERE, 'art')  # hand-made textures (32x32) win over the generated placeholders

def png(path, pixels):
    custom = os.path.join(ART, os.path.basename(path))
    if os.path.exists(custom):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(open(custom, 'rb').read())
        return
    h = len(pixels); w = len(pixels[0])
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in pixels)
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) \
        + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)

HEART = [
    "................",
    "..OOO.....OOO...",
    ".OHHHO...OMMMO..",
    "OHWHMMO.OMMMMMO.",
    "OHHMMMMOMMMMMMO.",
    "OHMMMMMMMMMMMDO.",
    "OMMMMMMMMMMMMDO.",
    ".OMMMMMMMMMMDO..",
    "..OMMMMMMMMDO...",
    "...OMMMMMMDO....",
    "....OMMMMDO.....",
    ".....OMMDO......",
    "......ODO.......",
    ".......O........",
    "................",
    "................",
]
def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def heart(base, gem=None, outline=(30, 10, 20)):
    pal = {'O': outline + (255,), 'M': base + (255,), 'H': shade(base, 1.35) + (255,), 'W': (255, 255, 255, 255),
           'D': shade(base, 0.6) + (255,), '.': (0, 0, 0, 0)}
    px = [[pal[ch] for ch in row] for row in HEART]
    if gem:  # small rune gem in the middle for tier hearts
        for (x, y) in [(7, 6), (8, 6), (7, 7), (8, 7), (6, 6), (9, 6), (7, 5), (8, 8)]:
            px[y][x] = gem + (255,)
    return px

TIER_NAMES_PT = ["", "Andarilho", "Aprendiz", "Cavaleiro", "Herói", "Campeão", "Lenda", "Mito", "Divino"]
TIER_NAMES_EN = ["", "Wanderer", "Apprentice", "Knight", "Hero", "Champion", "Legend", "Myth", "Divine"]
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
TIER_COLORS = {2: ((120, 200, 90), (230, 255, 200)), 3: ((70, 130, 220), (200, 230, 255)), 4: ((220, 80, 40), (255, 220, 120)),
               5: ((200, 60, 60), (255, 200, 60)), 6: ((150, 70, 210), (255, 215, 255)), 7: ((40, 40, 60), (200, 120, 255)),
               8: ((245, 205, 70), (255, 255, 255))}
BOSS = {  # id: (entity, color, pt name, en name)
    'dwarf_king_heart': ('dwarfs_tyranny:skeleton_dwarf_king', (190, 180, 150), 'Coração do Rei Anão', 'Dwarf King Heart'),
    'cornelia_heart': ('aquamirae:captain_cornelia', (60, 170, 170), 'Coração da Capitã Cornelia', 'Captain Cornelia Heart'),
    'dead_king_heart': ('irons_spellbooks:dead_king', (90, 110, 90), 'Coração do Rei Morto', 'Dead King Heart'),
    'wither_heart': ('minecraft:wither', (50, 50, 55), 'Coração do Wither', 'Wither Heart'),
    'scylla_heart': ('cataclysm:scylla', (40, 120, 200), 'Coração de Scylla', 'Scylla Heart'),
    'ender_dragon_heart': ('minecraft:ender_dragon', (120, 40, 160), 'Coração do Dragão do Fim', 'Ender Dragon Heart'),
}

pt, en = {}, {}
for t in range(1, 9):
    pt[f'comamigos_balance.tier.{t}'] = f'Tier {ROMAN[t]} - {TIER_NAMES_PT[t]}'
    en[f'comamigos_balance.tier.{t}'] = f'Tier {ROMAN[t]} - {TIER_NAMES_EN[t]}'
for t in range(2, 9):
    base, gem = TIER_COLORS[t]
    png(os.path.join(A, f'textures/item/tier_heart_{t}.png'), heart(base, gem))
    write(os.path.join(A, f'models/item/tier_heart_{t}.json'), {"parent": "minecraft:item/generated", "textures": {"layer0": f"comamigos_balance:item/tier_heart_{t}"}})
    pt[f'item.comamigos_balance.tier_heart_{t}'] = f'Coração do Tier {ROMAN[t]} ({TIER_NAMES_PT[t]})'
    en[f'item.comamigos_balance.tier_heart_{t}'] = f'Tier {ROMAN[t]} Heart ({TIER_NAMES_EN[t]})'
# ---- boss hearts (trophies), from bosses.json ----
import shutil as _sh
_sh.rmtree(os.path.join(D, 'comamigos_boss_hearts'), ignore_errors=True)
BOSSES = json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']
def tinted(col):
    """Recolor the organic boss-heart art (Dwarf King heart) to a boss color, keeping light and outline."""
    from PIL import Image
    im = Image.open(os.path.join(ART, 'dwarf_king_heart.png')).convert('RGBA'); px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            if a == 0: continue
            l = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
            k = min(1.35, l * 1.45)
            px[x, y] = tuple(min(255, int(c * k)) for c in col) + (a,)
    return im
java_ids = []
for bo in BOSSES:
    ents = bo['entity'] if isinstance(bo['entity'], list) else [bo['entity']]
    item = bo.get('existing') or f"comamigos_balance:{bo['id']}"
    for n, ent in enumerate(ents):
        write(os.path.join(D, f"comamigos_boss_hearts/{bo['id'].replace('_heart', '')}{'' if n == 0 else '_' + str(n)}.json"),
              {"entity": ent, "item": item, "count": 1})
    if bo.get('existing'):
        continue
    i = bo['id']; java_ids.append(i)
    tex = os.path.join(A, f'textures/item/{i}.png'); os.makedirs(os.path.dirname(tex), exist_ok=True)
    if os.path.exists(os.path.join(ART, i + '.png')):
        open(tex, 'wb').write(open(os.path.join(ART, i + '.png'), 'rb').read())
    else:
        tinted(tuple(bo['color'])).save(tex)
    write(os.path.join(A, f'models/item/{i}.json'), {"parent": "minecraft:item/generated", "textures": {"layer0": f"comamigos_balance:item/{i}"}})
    pt[f'item.comamigos_balance.{i}'] = bo['pt']
    en[f'item.comamigos_balance.{i}'] = bo['en']
# Java list of the trophy heart items (registered by ModItems)
jp = os.path.join(HERE, 'src/main/java/dev/porting/balance/tier/BossHeartIds.java')
NL = chr(10)
java_src = [
    "package dev.porting.balance.tier;", "",
    "/** Generated by gen_assets.py from bosses.json. Do not edit. */",
    "public final class BossHeartIds {",
    "    private BossHeartIds() {}", "",
    "    public static final String[] IDS = {",
    ("," + NL).join(f'            "{x}"' for x in java_ids),
    "    };", "",
    "    public static final BossHeartItem.Def[] DEFS = {",
    ("," + NL).join(
        '            new BossHeartItem.Def("%s", %d, %s, new String[]{%s}, new String[]{%s})' % (
            b['id'], b['tier'], 'true' if b.get('key') else 'false',
            ', '.join('"%s"' % x for x in b.get('buffs', [])), ', '.join('"%s"' % x for x in b.get('debuffs', [])))
        for b in BOSSES if not b.get('existing')),
    "    };",
    "}", ""]
open(jp, 'w', encoding='utf8').write(NL.join(java_src))

msgs = {
    'itemGroup.comamigos_balance': ('Heartforge', 'Heartforge'),
    'comamigos_balance.tier.unlocked': ('Novos equipamentos, magias e terras liberados', 'New gear, spells and lands unlocked'),
    'comamigos_balance.tier.reached': ('O grupo alcançou o %s!', 'The group reached %s!'),
    'comamigos_balance.victory.title': ('VITÓRIA', 'VICTORY'),
    'comamigos_balance.victory.subtitle': ('O Obsidilith caiu. A jornada está completa!', 'The Obsidilith has fallen. The journey is complete!'),
    'comamigos_balance.victory.chat': ('O Obsidilith foi derrotado! O grupo completou a campanha.', 'The Obsidilith was defeated! The group completed the campaign.'),
    'comamigos_balance.victory.too_early': ('O Obsidilith caiu, mas o grupo ainda não alcançou o %s: a vitória não conta.', 'The Obsidilith fell, but the group has not reached %s yet: the victory does not count.'),
    'comamigos_balance.heart.already': ('O grupo já alcançou o %s.', 'The group already reached %s.'),
    'comamigos_balance.heart.too_early': ('Ainda não: o grupo precisa estar no %s para comer este coração.', 'Not yet: the group must be at %s to eat this heart.'),
    'comamigos_balance.heart.tooltip': ('Coma para levar o grupo ao %s', 'Eat to take the group to %s'),
    'comamigos_balance.heart.tooltip2': ('Só funciona com o grupo no %s', 'Only works while the group is at %s'),
    'comamigos_balance.boss_heart': ('%s obteve %s!', '%s obtained %s!'),
    'comamigos_balance.lock.item': ('%s exige o %s', '%s requires %s'),
    'comamigos_balance.lock.tooltip': ('Requer o %s', 'Requires %s'),
    'comamigos_balance.lock.tooltip_armor': ('%s: abaixo dele, -%s%% de proteção e Lentidão por tier', '%s: below it, -%s%% protection and Slowness per tier'),
    'comamigos_balance.lock.tooltip_armor2': ('%s: abaixo dele, -%s%% de proteção, Lentidão e desgaste x%s por tier', '%s: below it, -%s%% protection, Slowness and x%s wear per tier'),
    'comamigos_balance.lock.tooltip_weapon': ('%s: abaixo dele, -%s%% de dano, Fraqueza e desgaste x%s por tier', '%s: below it, -%s%% damage, Weakness and x%s wear per tier'),
    'comamigos_balance.lock.weapon': ('Arma acima do seu tier (+%s): -%s%% de dano, Fraqueza %s e desgaste x%s', 'Weapon above your tier (+%s): -%s%% damage, Weakness %s and x%s wear'),
    'comamigos_balance.lock.armor':('Armadura acima do seu tier (+%s): até -%s%% de proteção e Lentidão %s', 'Armor above your tier (+%s): up to -%s%% protection and Slowness %s'),
    'comamigos_balance.lock.spell': ('Magias %s exigem o %s', '%s spells require %s'),
    'comamigos_balance.lock.dimension': ('Esta terra só se abre no %s', 'This land only opens at %s'),
    'comamigos_balance.cmd.current': ('O grupo está no %s', 'The group is at %s'),
}
for k, (a, b) in msgs.items():
    pt[k], en[k] = a, b

# advancements: tier/root (tier 1) -> tier_2 ... tier_8 -> victory
ADV = os.path.join(D, 'advancement/tier')
def adv(name, icon, title_pt, title_en, desc_pt, desc_en, parent, frame='goal'):
    key = f'advancements.comamigos_balance.{name}'
    pt[key + '.title'], en[key + '.title'] = title_pt, title_en
    pt[key + '.desc'], en[key + '.desc'] = desc_pt, desc_en
    a = {"display": {"icon": {"id": icon}, "title": {"translate": key + '.title', "fallback": title_pt},
                     "description": {"translate": key + '.desc', "fallback": desc_pt}, "frame": frame,
                     "show_toast": True, "announce_to_chat": False, "hidden": False},
         "criteria": {"reached": {"trigger": "minecraft:impossible"}}, "requirements": [["reached"]]}
    if parent: a["parent"] = f'comamigos_balance:tier/{parent}'
    else: a["display"]["background"] = "minecraft:textures/block/polished_blackstone_bricks.png"
    write(os.path.join(ADV, f'{name}.json'), a)
adv('tier_1', 'minecraft:compass', 'Tier I - Andarilho', 'Tier I - Wanderer', 'O começo da jornada do grupo', "The start of the group's journey", None, 'task')
for t in range(2, 9):
    adv(f'tier_{t}', f'comamigos_balance:tier_heart_{t}', f'Tier {ROMAN[t]} - {TIER_NAMES_PT[t]}', f'Tier {ROMAN[t]} - {TIER_NAMES_EN[t]}',
        f'Comer o Coração do Tier {ROMAN[t]}', f'Eat the Tier {ROMAN[t]} Heart', f'tier_{t-1}', 'challenge' if t == 8 else 'goal')
adv('victory', 'minecraft:dragon_egg', 'Vitória', 'Victory', 'Derrotar o Obsidilith no Tier VIII', 'Defeat the Obsidilith at Tier VIII', 'tier_8', 'challenge')

# "Ar Escaldante" effect: icon, damage type (not fire, bypasses armor), names, death messages
FLAME = [
    "..................", "........O.........", ".......OYO........", ".......OYO....O...", "......OYYYO..OYO..",
    "..O...OYRYO..OYO..", ".OYO.OYRRYO.OYYO..", ".OYYOOYRRRYOOYRYO.", "OYRYYYRRWRRYYRRYO.", "OYRRRRRWWRRRRRRYO.",
    "OYRRRRWWWWRRRRRYO.", ".OYRRRWWWWRRRRYO..", ".OYRRRRWWRRRRRYO..", "..OYRRRRRRRRRYO...", "...OYYRRRRRYYO....",
    "....OOYYYYYOO.....", "......OOOOO.......", "..................",
]
fp = {'O': (60, 20, 10, 255), 'Y': (255, 200, 60, 255), 'R': (240, 90, 20, 255), 'W': (255, 250, 220, 255), '.': (0, 0, 0, 0)}
png(os.path.join(A, 'textures/mob_effect/nether_heat.png'), [[fp[c] for c in row] for row in FLAME])
write(os.path.join(D, 'damage_type/nether_heat.json'), {"message_id": "comamigos_balance.nether_heat", "exhaustion": 0.1, "scaling": "never", "effects": "burning"})
write(os.path.join(RES, 'data/minecraft/tags/damage_type/bypasses_armor.json'), {"replace": False, "values": ["comamigos_balance:nether_heat"]})
pt['effect.comamigos_balance.nether_heat'], en['effect.comamigos_balance.nether_heat'] = 'Ar Escaldante', 'Scorching Air'
pt['death.attack.comamigos_balance.nether_heat'] = '%1$s foi cozido pelo ar do Nether'
en['death.attack.comamigos_balance.nether_heat'] = '%1$s was cooked by the Nether air'
pt['death.attack.comamigos_balance.nether_heat.player'] = '%1$s foi cozido pelo ar do Nether fugindo de %2$s'
en['death.attack.comamigos_balance.nether_heat.player'] = '%1$s was cooked by the Nether air while fleeing %2$s'
pt['comamigos_balance.nether_heat.enter'] = 'O ar do Nether queima seu corpo! Só o Coração do %s protege você.'
en['comamigos_balance.nether_heat.enter'] = 'The Nether air burns your body! Only the %s Heart protects you.'

# "Arma Pesada" effect icon (a chained sword) + texts
SWORD = [
    "..................", "..............OO..", ".............OWWO.", "............OWSO..", "...........OWSO...",
    "..........OWSO....", ".........OWSO.....", "..CC....OWSO......", ".C..C..OWSO.......", ".C..CCOWSO........",
    "..CC.OGSO.........", "....OGGO..........", "...OGOOGO.........", "..OBO..CC.........", ".OBO..C..C........",
    ".OO...C..C........", "........CC........", "..................",
]
sp = {'O': (30, 30, 40, 255), 'W': (235, 235, 245, 255), 'S': (160, 165, 180, 255), 'G': (200, 160, 60, 255),
      'B': (110, 70, 40, 255), 'C': (120, 120, 130, 255), '.': (0, 0, 0, 0)}
png(os.path.join(A, 'textures/mob_effect/heavy_weapon.png'), [[sp[c] for c in row] for row in SWORD])
pt['effect.comamigos_balance.heavy_weapon'], en['effect.comamigos_balance.heavy_weapon'] = 'Arma Pesada', 'Unwieldy Weapon'
for k, a_, b_ in [
    ('comamigos_balance.lock.tooltip_above', '%s (+%s acima do grupo)', '%s (+%s above the group)'),
    ('comamigos_balance.lock.tooltip_armor3', ' -%s%% de proteção, Lentidão %s, desgaste x%s', ' -%s%% protection, Slowness %s, x%s wear'),
    ('comamigos_balance.lock.tooltip_weapon3', ' -%s%% de dano, Arma Pesada %s, desgaste x%s; habilidade bloqueada', ' -%s%% damage, Unwieldy Weapon %s, x%s wear; ability locked'),
    ('comamigos_balance.lock.tooltip_locked', ' Bloqueado até o grupo alcançar este tier', ' Locked until the group reaches this tier'),
    ('comamigos_balance.lock.weapon', 'Arma acima do seu tier (+%s): -%s%% de dano, Arma Pesada %s e desgaste x%s', 'Weapon above your tier (+%s): -%s%% damage, Unwieldy Weapon %s and x%s wear'),
]:
    pt[k], en[k] = a_, b_

for k, a_, b_ in [
    ('effect.comamigos_balance.inexperience', 'Inexperiência', 'Inexperience'),
    ('comamigos_balance.lock.tool', 'Ferramenta acima do seu tier (+%s): Inexperiência %s, cansaço ao minerar e desgaste x%s', 'Tool above your tier (+%s): Inexperience %s, mining fatigue and x%s wear'),
    ('comamigos_balance.lock.harvest', 'Você ainda não domina esta ferramenta para este bloco', 'You have not mastered this tool for this block yet'),
    ('comamigos_balance.lock.tooltip_tool', ' Inexperiência %s (-%s%% mineração), cansaço, desgaste x%s', ' Inexperience %s (-%s%% mining), fatigue, x%s wear'),
    ('comamigos_balance.lock.tooltip_tool_diamante', ' Não colhe blocos de nível diamante', ' Cannot harvest diamond-level blocks'),
    ('comamigos_balance.lock.tooltip_tool_ferro', ' Não colhe blocos de nível ferro ou acima', ' Cannot harvest iron-level blocks or harder'),
    ('comamigos_balance.lock.tooltip_tool_pedra', ' Não colhe blocos de nível pedra ou acima', ' Cannot harvest stone-level blocks or harder'),
]:
    pt[k], en[k] = a_, b_
# "Inexperiência" icon: a cracked pickaxe
PICK = [
    "..................", "....OOOOOOOO......", "...OSSSSSSSSO.....", "..OSSOOOOOSSSO....", "..OSO.....OOSSO...",
    "..OO.......OBOSO..", "...........OBO.O..", "..........OBO.....", ".........OBO......", "........OBO.......",
    ".......OBO..RR....", "......OBO..R..R...", ".....OBO....RR....", "....OBO...........", "...OBO............",
    "...OO.............", "..................", "..................",
]
pk = {'O': (40, 30, 20, 255), 'S': (170, 175, 190, 255), 'B': (130, 90, 50, 255), 'R': (220, 60, 50, 255), '.': (0, 0, 0, 0)}
png(os.path.join(A, 'textures/mob_effect/inexperience.png'), [[pk[c] for c in row] for row in PICK])

# incomplete hearts (Create sequenced assembly): darker, desaturated copy of the tier heart art
try:
    from PIL import Image
    for t in range(4, 9):
        src = os.path.join(ART, f'tier_heart_{t}.png')
        if not os.path.exists(src): continue
        im = Image.open(src).convert('RGBA'); px = im.load()
        for y in range(im.size[1]):
            for x in range(im.size[0]):
                r, g, b, a = px[x, y]
                l = int(0.3 * r + 0.59 * g + 0.11 * b)
                px[x, y] = (int(l * 0.55 + r * 0.25), int(l * 0.55 + g * 0.25), int(l * 0.55 + b * 0.25), a)
        dst = os.path.join(A, f'textures/item/incomplete_tier_heart_{t}.png')
        os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst)
        write(os.path.join(A, f'models/item/incomplete_tier_heart_{t}.json'), {"parent": "minecraft:item/generated", "textures": {"layer0": f"comamigos_balance:item/incomplete_tier_heart_{t}"}})
        pt[f'item.comamigos_balance.incomplete_tier_heart_{t}'] = f'Coração do Tier {ROMAN[t]} (em montagem)'
        en[f'item.comamigos_balance.incomplete_tier_heart_{t}'] = f'Tier {ROMAN[t]} Heart (in assembly)'
except ImportError:
    print('PIL missing: incomplete heart textures not generated')

for k, a_, b_ in [
    ('comamigos_balance.nether_heat.rise', 'O calor aumenta... (Ar Escaldante %s)', 'The heat rises... (Scorching Air %s)'),
    ('comamigos_balance.nether_heat.no_resist', 'O calor atravessa tudo: nem a resistência ao fogo te protege mais! (Ar Escaldante %s)', 'The heat goes through everything: not even fire resistance protects you now! (Scorching Air %s)'),
]:
    pt[k], en[k] = a_, b_

# "Mira Trêmula" icon: a bow with tremor marks
BOW = [
    "..................", "......OOO.........", ".....OBBO.....Y...", "....OBO.S....Y....", "...OBO..S.........",
    "...OBO...S...Y....", "..OBO....S...Y....", "..OBO.....S.......", "..OGO......S......", "..OBO.....S.......",
    "..OBO....S...Y....", "...OBO...S...Y....", "...OBO..S.........", "....OBO.S....Y....", ".....OBBO.....Y...",
    "......OOO.........", "..................", "..................",
]
bp = {'O': (45, 30, 20, 255), 'B': (150, 100, 55, 255), 'S': (225, 225, 230, 255), 'G': (210, 170, 60, 255),
      'Y': (255, 210, 80, 255), '.': (0, 0, 0, 0)}
png(os.path.join(A, 'textures/mob_effect/shaky_aim.png'), [[bp[c] for c in row] for row in BOW])
for k, a_, b_ in [
    ('effect.comamigos_balance.shaky_aim', 'Mira Trêmula', 'Shaky Aim'),
    ('comamigos_balance.lock.ranged', 'Arma de disparo acima do seu tier (+%s): Mira Trêmula %s, -%s%% de dano, recarga lenta e desgaste x%s', 'Ranged weapon above your tier (+%s): Shaky Aim %s, -%s%% damage, slow draw and x%s wear'),
    ('comamigos_balance.lock.tooltip_ranged', ' Mira Trêmula %s: -%s%% de dano, disparo impreciso e %s%% mais fraco', ' Shaky Aim %s: -%s%% damage, inaccurate and %s%% weaker shots'),
    ('comamigos_balance.lock.tooltip_ranged2', ' Recarga %s%% mais lenta, %s%% das flechas quebram, desgaste x%s', ' %s%% slower draw, %s%% of arrows break, x%s wear'),
]:
    pt[k], en[k] = a_, b_

# ---- Curses (heart N -> curse) and Elixir Purificador I..VII ----
CURSES = {
    'curse_indigestion': ('Indigestão', 'Indigestion', 'Fome constante: o coração ainda pesa no estômago', 'Constant hunger: the heart still weighs on your stomach', (127, 214, 90)),
    'curse_brass_heart': ('Coração de Latão', 'Brass Heart', '-1 coração de vida máxima', '-1 heart of max health', (200, 160, 64)),
    'curse_magma_fever': ('Febre de Magma', 'Magma Fever', '+50% de dano de fogo', '+50% fire damage taken', (255, 106, 31)),
    'curse_withering_blood': ('Sangue Murcho', 'Withering Blood', 'Toda cura recebida é reduzida pela metade', 'All healing received is halved', (90, 90, 100)),
    'curse_dragon_weight': ('Peso do Dragão', 'Dragon Weight', '-10% de velocidade e de pulo', '-10% speed and jump', (224, 48, 58)),
    'curse_drowned_lungs': ('Pulmões Afogados', 'Drowned Lungs', "-1 coração de vida; o ar acaba 2x mais rápido debaixo d'água", '-1 heart of max health; air runs out twice as fast underwater', (46, 123, 176)),
    'curse_void_within': ('Vazio Interior', 'Void Within', '-2 corações de vida e pulsos de Escuridão a cada minuto', '-2 hearts of max health and Darkness pulses every minute', (150, 70, 210)),
}
CRACKED = [
    "..................", "..................", "...OOO......OOO...", "..OMMMO....OMMMO..", ".OMHHMMO..OMMMMMO.",
    ".OMHMMMMOOMMXMMMO.", ".OMMMMMMMMMMXMMMO.", ".OMMMMMMMMMXMMMMO.", "..OMMMMMMMXXMMMO..", "...OMMMMMMXMMMO...",
    "....OMMMMMXMMO....", ".....OMMMXMMO.....", "......OMMXMO......", ".......OMMO.......", "........OO........",
    "..................", "..................", "..................",
]
for cid, (npt, nen, dpt, den, col) in CURSES.items():
    cp = {'O': (25, 10, 15, 255), 'M': col + (255,), 'H': shade(col, 1.3) + (255,), 'X': (20, 5, 5, 255), '.': (0, 0, 0, 0)}
    png(os.path.join(A, f'textures/mob_effect/{cid}.png'), [[cp[c] for c in row] for row in CRACKED])
    pt[f'effect.comamigos_balance.{cid}'], en[f'effect.comamigos_balance.{cid}'] = 'Maldição: ' + npt, 'Curse: ' + nen
    pt[f'effect.comamigos_balance.{cid}.description'], en[f'effect.comamigos_balance.{cid}.description'] = dpt, den

BOTTLE = [
    "................", "......OOOO......", "......OCCO......", ".......OO.......", "......OGGO......",
    ".....OGGGGO.....", "....OGLLLLGO....", "...OGLLLLLLGO...", "...OLLHLLLLLO...", "...OLHLLLLLLO...",
    "...OLLLLLLLLO...", "...OLLLLLLLDO...", "....OLLLLLDO....", ".....OOOOOO.....", "................", "................",
]
for l in range(1, 8):
    col = {1: (127, 214, 90), 2: (91, 155, 255), 3: (255, 106, 31), 4: (224, 48, 58), 5: (180, 92, 255), 6: (224, 123, 255), 7: (255, 216, 74)}[l]
    bp2 = {'O': (40, 40, 55, 255), 'C': (150, 100, 60, 255), 'G': (200, 220, 235, 255), 'L': col + (255,),
           'H': (255, 255, 255, 255), 'D': shade(col, 0.6) + (255,), '.': (0, 0, 0, 0)}
    png(os.path.join(A, f'textures/item/purifying_elixir_{l}.png'), [[bp2[c] for c in row] for row in BOTTLE])
    write(os.path.join(A, f'models/item/purifying_elixir_{l}.json'), {"parent": "minecraft:item/generated", "textures": {"layer0": f"comamigos_balance:item/purifying_elixir_{l}"}})
    pt[f'item.comamigos_balance.purifying_elixir_{l}'] = f'Elixir Purificador {ROMAN[l]}'
    en[f'item.comamigos_balance.purifying_elixir_{l}'] = f'Purifying Elixir {ROMAN[l]}'
for k, a_, b_ in [
    ('comamigos_balance.curse.gained', 'O coração pesa no seu corpo: %s', 'The heart weighs on your body: %s'),
    ('comamigos_balance.heart.curse', 'Quem comer carrega: %s', 'Whoever eats it carries: %s'),
    ('comamigos_balance.elixir.cured', 'O elixir queima por dentro... e as maldições se desfazem.', 'The elixir burns inside... and the curses fade away.'),
    ('comamigos_balance.elixir.nothing', 'O elixir não encontrou nenhuma maldição que possa curar.', 'The elixir found no curse it can cure.'),
    ('comamigos_balance.elixir.tooltip', 'Cura as maldições dos Corações do Tier II ao %s', 'Cures the curses of the Tier II to %s Hearts'),
    ('comamigos_balance.elixir.tooltip2', 'Pode ser fortalecido para o próximo nível', 'Can be strengthened to the next level'),
]:
    pt[k], en[k] = a_, b_

# "Coração do Recomeço" (creative reset): the Divine heart drained of color, with a dark crack
try:
    from PIL import Image
    src = os.path.join(ART, 'tier_heart_8.png')
    if os.path.exists(src) and not os.path.exists(os.path.join(ART, 'tier_reset.png')):
        im = Image.open(src).convert('RGBA'); px = im.load(); w, h = im.size
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                l = int(0.3 * r + 0.59 * g + 0.11 * b)
                px[x, y] = (int(l * 0.7), int(l * 0.75), int(l * 0.85), a)
        crack = [(16, 6), (15, 8), (17, 10), (15, 12), (16, 14), (18, 16), (16, 18), (15, 20), (17, 22), (16, 24)]
        for (cx, cy) in crack:
            for dx in (0, 1):
                if 0 <= cx + dx < w and 0 <= cy < h and px[cx + dx, cy][3] > 0:
                    px[cx + dx, cy] = (25, 15, 35, 255)
                    if cy + 1 < h and px[cx + dx, cy + 1][3] > 0: px[cx + dx, cy + 1] = (25, 15, 35, 255)
        dst = os.path.join(A, 'textures/item/tier_reset.png'); os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst)
    elif os.path.exists(os.path.join(ART, 'tier_reset.png')):
        open(os.path.join(A, 'textures/item/tier_reset.png'), 'wb').write(open(os.path.join(ART, 'tier_reset.png'), 'rb').read())
    write(os.path.join(A, 'models/item/tier_reset.json'), {"parent": "minecraft:item/generated", "textures": {"layer0": "comamigos_balance:item/tier_reset"}})
except ImportError:
    pass
for k, a_, b_ in [
    ('item.comamigos_balance.tier_reset', 'Coração do Recomeço', 'Heart of Rebirth'),
    ('comamigos_balance.reset.denied', 'Só um administrador ou alguém no modo criativo pode usar isto.', 'Only an admin or someone in creative mode can use this.'),
    ('comamigos_balance.reset.sneak', 'Agache e use para recomeçar a progressão do servidor.', 'Sneak and use to restart the server progression.'),
    ('comamigos_balance.reset.tooltip', 'Agache + usar: o servidor volta ao %s', 'Sneak + use: the server goes back to %s'),
    ('comamigos_balance.reset.tooltip2', 'Limpa vitória, conquistas de tier e maldições dos jogadores online', "Clears victory, tier advancements and online players' curses"),
    ('comamigos_balance.reset.tooltip3', 'Item de administrador (criativo/op)', 'Admin item (creative/op)'),
    ('comamigos_balance.reset.title', 'Recomeço', 'Rebirth'),
    ('comamigos_balance.reset.chat', 'A progressão foi reiniciada: o grupo voltou ao %s.', 'Progression was reset: the group is back to %s.'),
]:
    pt[k], en[k] = a_, b_

# extra texts kept in lang_extra.json ({key: [pt, en]}) to avoid quoting issues
for k, (a_, b_) in json.load(open(os.path.join(HERE, 'lang_extra.json'), encoding='utf8')).items():
    pt[k], en[k] = a_, b_
# loot bag names/messages (generated by gen_bags.py)
for _extra in ('bags_lang.json', 'skills_lang.json', 'altars_lang.json', 'taken_lang.json'):   # generated by gen_bags.py / gen_skills.py / gen_altars.py / gen_taken.py
    if os.path.exists(os.path.join(HERE, _extra)):
        for k, (a_, b_) in json.load(open(os.path.join(HERE, _extra), encoding='utf8')).items():
            pt[k], en[k] = a_, b_

write(os.path.join(A, 'lang/pt_br.json'), dict(sorted(pt.items())))
# en_us ships the same Portuguese texts (Demônio texts included): the owner's client runs en_us
EN_US_KEYS = [   # names shown in English on English clients (the rest stays Portuguese)
    "block.comamigos_balance.ancient_birch_sapling", "block.comamigos_balance.ancient_yellow_birch_sapling",
    "block.comamigos_balance.ancient_oak_sapling",
]
write(os.path.join(A, 'lang/en_us.json'), dict(sorted({**pt, **{k: en[k] for k in EN_US_KEYS}}.items())))   # Heartforge speaks Portuguese in any game language, but see EN_US_KEYS
print(len(pt), 'lang keys')
