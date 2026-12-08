"""Arcos do Heartforge: one table with every bow and bow accessory, and every file made from it.

Reads: only this file.
Writes (inside the mod, so the jar carries them):
  src/main/resources/data/comamigos_balance/loot_table/arcos/<place>.json      one weighted pool per place
  src/main/resources/data/comamigos_balance/loot_modifiers/arcos/<place>.json  neoforge:add_table on that place's tables
  src/main/resources/data/neoforge/loot_modifiers/global_loot_modifiers.json   other entries kept, arcos ones rewritten
  src/main/resources/resourcepacks/balance/data/too_many_bows/recipe/*.json    TMB recipes switched off or moved up an era
  docs/ARCOS.md                                                                the table for the group
gen_tiers.py imports ERAS from here (item -> era; era 1 items are never tagged).
With --configs <instance dir> it also writes the Too Many Bows and Simply Bows config values into that instance
(the published pack and the server take their configs from the main instance; the test instance gets them the same way).

Loot rule (no bow spam): a place is a group of loot tables of the same kind of structure, from any mod. One modifier
per place, one roll per chest or boss kill, and that roll gives at most ONE item from the place's list. A table may be
in only one place, so a chest can never give two bows. Chances were set per chest, with the chest count of each
structure in mind (see the "por estrutura" column of docs/ARCOS.md).

Damage: DPS targets are per tier window (measured in game on 2026-12-05 against melee). Each bow's factor k scales
every damage value of its config from the mod default (snapshot below), so re-running never compounds.
usage: python gen_arcos.py [--configs DIR]
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src/main/resources')
DATA = os.path.join(RES, 'data')
LOOT = os.path.join(DATA, 'comamigos_balance/loot_table/arcos')
GLM = os.path.join(DATA, 'comamigos_balance/loot_modifiers/arcos')
GLM_LIST = os.path.join(DATA, 'neoforge/loot_modifiers/global_loot_modifiers.json')
RECIPES = os.path.join(RES, 'resourcepacks/balance/data/too_many_bows/recipe')
DOC = os.path.join(HERE, '..', '..', 'docs', 'ARCOS.md')

# DPS window per era (small target, no enchantments, no accessories), from the melee weapons of the same era.
WINDOW = {1: (5, 7), 2: (7, 9), 3: (8.5, 10.5), 4: (10, 12), 5: (11.5, 13.5), 6: (13, 15), 7: (15, 18)}

# ---------------------------------------------------------------------------------------------------------------------
# Items. dps = target on a small target; medido = measured with the mod defaults (small / big target, 1 s draw, or the
# bow's own draw), 2026-12-05, arena with 1024 HP creeper and giant. k = factor on every damage value of its config.
# Multishot bows are tuned so a big target stays under 1.5x the era cap, so on a small one they rend less.
# ---------------------------------------------------------------------------------------------------------------------
TMB, SB = 'too_many_bows', 'simplybows'


def I(item, era, elem, dps, medido, poder, k=None, cfg=None, java=None, receita=None, suporte=False, nome=None):
    return dict(item=item, era=era, elem=elem, dps=dps, medido=medido, poder=poder, k=k, cfg=cfg, java=java,
                receita=receita, suporte=suporte, nome=nome)


BOWS = [
    # ---- era I ----
    I('minecraft:bow', 1, 'Físico', 6.7, (6.7, 7.0), 'Nenhum: a referência.', nome='Arco', receita='receita comum'),
    I(f'{TMB}:hunter_bow', 1, 'Físico', 6.5, (5.6, 5.0), 'Mais dano em animais; pode soltar pé de coelho.', k=1.16,
      cfg='hunter_bow', nome='Arco do Caçador', receita='2 couros + arco'),
    I(f'{TMB}:emerald_sage_bow', 1, 'Arcano', 6.5, (5.6, 5.0), 'Acertos dão experiência extra.', k=1.16,
      cfg='emerald_sage_bow', nome='Arco do Sábio Esmeralda'),
    I(f'{TMB}:ironclad_bow', 1, 'Físico', 6.5, (5.0, 5.0), 'Pulso magnético: puxa os inimigos para o ponto do impacto.',
      k=1.3, cfg='ironclad', nome='Arco Encouraçado', receita='8 ferros + arco'),
    I(f'{TMB}:tidal_bow', 1, 'Água', 6.5, (5.0, 5.0), 'Atira debaixo d\'água como em terra; prende e deixa lento.',
      k=1.3, cfg='tidal_bow', nome='Arco da Maré'),
    I(f'{SB}:bee_bow/bee_bow', 1, 'Natureza', 6.5, (5.8, 6.0), 'Flechas que envenenam; runas chamam abelhas.', k=1.12,
      cfg='beeBow', nome='Buzzkill'),
    # ---- era II ----
    I(f'{TMB}:sentinels_wrath', 2, 'Físico', 7.5, (5.0, 5.0), 'Muito mais dano em saqueadores, bruxas e devastadores.',
      k=1.5, cfg='sentinel_wrath', nome='Ira do Sentinela'),
    I(f'{TMB}:spectral_whisper', 2, 'Alma', 7.5, (7.0, 7.0), 'A flecha atravessa o primeiro bloco no caminho.', k=1.07,
      cfg='spectral_whisper', nome='Sussurro Espectral'),
    I(f'{TMB}:astral_bound', 2, 'Estelar', 8, (7.0, 7.0), 'A flecha ricocheteia nas superfícies.', k=1.14,
      cfg='astral_bound', nome='Preso Astral'),
    I('botania:livingwood_bow', 2, 'Natureza', 8.9, (8.9, 8.5), 'Gasta mana em vez de durabilidade.',
      nome='Arco de Madeira Viva', receita='receita do Botania (sem mudança)'),
    I(f'{TMB}:ancient_sage_bow', 2, 'Arcano', 8, (5.7, 5.7), 'A flecha atravessa os inimigos e fere cada um.', k=1.4,
      cfg='ancient_sage_bow', nome='Arco do Sábio Antigo', receita='esmeralda + 2 cristais de poder + arco'),
    I(f'{TMB}:ethereal_hunter', 2, 'Arcano', 8, (5.6, 5.0), 'Flechas etéreas que não caem.', k=1.43,
      cfg='ethereal_hunter', nome='Caçador Etéreo', receita='ametista + 2 cristais de poder + pó de blaze + arco'),
    I(f'{TMB}:twin_shadows', 2, 'Sombra', 8, (5.6, 13.0), 'Duas flechas, uma de luz e uma de sombra.', k=1.04,
      cfg='twin_shadows', nome='Sombras Gêmeas', receita='obsidiana + 2 pérolas do fim + diamante + arco'),
    I(f'{SB}:vine_bow/vine_bow', 2, 'Natureza', 8, (6.9, 7.1), 'Campo de vinhas que fere inimigos e cura aliados.',
      k=1.16, cfg='vineBow', nome='Everbloom'),
    I(f'{TMB}:wind_bow', 2, 'Vento', 8.5, (8.0, 8.0), 'Rajada que empurra os inimigos; dá velocidade e queda lenta.',
      k=1.06, cfg='wind_bow', nome='Arco do Vento'),
    I(f'{TMB}:vitality_weaver', 2, 'Sangue', 5, (2.0, 2.0), 'Suporte: cura quem atira com 30% do dano causado.',
      k=2.5, cfg='vitality_weaver', suporte=True, nome='Tecelão da Vitalidade'),
    I(f'{TMB}:verdant_vigor', 2, 'Natureza', 5, (2.0, 2.0), 'Suporte: vida extra para quem atira e regeneração aos '
      'aliados por perto.', k=2.5, cfg='verdant_vigor', suporte=True, nome='Vigor Verdejante',
      receita='diamante + 2 vinhas + maçã dourada + arco'),
    # ---- era III ----
    I('aquaculture:neptunium_bow', 3, 'Água', 9.5, (6.8, 6.0), 'Flechas rápidas debaixo d\'água.', java=1.4,
      nome='Arco de Netúnio', receita='receita do Aquaculture (sem mudança)'),
    I('botania:crystal_bow', 3, 'Luz', 9.75, (8.5, 6.0), 'Gasta mana em vez de flechas.', java=1.15, nome='Arco de Cristal',
      receita='receita do Botania (sem mudança)'),
    I(f'{SB}:ice_bow/ice_bow', 3, 'Gelo', 9.5, (1.8, 1.7), 'Três estilhaços de gelo que perseguem o alvo e congelam.',
      k=5.3, cfg='iceBow', nome='Winterfang'),
    I(f'{SB}:bubble_bow/bubble_bow', 3, 'Água', 9.5, (9.2, 7.3), 'Coluna de bolhas que prende e ergue os inimigos.',
      k=1.03, cfg='bubbleBow', nome='Bubbleveil'),
    I(f'{TMB}:verdant_viper', 3, 'Veneno', 10, (10.6, 10.0), 'Nuvem de veneno no impacto.', k=0.94,
      cfg='verdant_viper', nome='Víbora Verdejante'),
    I(f'{TMB}:webstring', 3, 'Físico', 9, (5.6, 17.5), 'Leque de 5 flechas que deixam lento.', k=0.9,
      cfg='webstring', nome='Fio de Teia'),
    I(f'{TMB}:arcane_bow', 3, 'Arcano', 9, (5.0, 15.0), 'Três flechas arcanas de uma vez.', k=1.05,
      cfg='arcane_bow', nome='Arco Arcano'),
    I(f'{TMB}:beacon_beam_bow', 3, 'Luz', 9.5, (7.0, 7.0), 'O impacto solta luz que salta para inimigos próximos.',
      k=1.36, cfg='beacon_beam_bow', nome='Arco Raio do Farol'),
    I(f'{TMB}:solar_bow', 3, 'Fogo', 9.5, (6.0, 6.0), 'Tornado de fogo no ponto do impacto.', k=1.58,
      cfg='solar_bow', nome='Chama Solar'),
    I(f'{TMB}:demons_grasp', 3, 'Sombra', 10, (9.5, 8.5), 'Garra que puxa o alvo para perto.', k=1.05,
      cfg='demons_grasp', nome='Garra do Demônio'),
    # ---- era IV ----
    I(f'{TMB}:flame_bow', 4, 'Fogo', 11, (8.0, 9.2), 'Explosões de fogo em área no impacto.', k=1.375,
      cfg='flame_bow', nome='Abraço da Pira'),
    I(f'{TMB}:frostbite', 4, 'Gelo', 11.5, (14.6, 12.0), 'Congela o alvo e quem estiver perto.', k=0.79,
      cfg='frostbite', nome='Mordida Gélida'),
    I(f'{TMB}:torchbearer', 4, 'Fogo', 11, (19.2, 15.0), 'Flechas de fogo que deixam tochas onde batem.', k=0.57,
      cfg='torchbearer', nome='Portador de Tocha'),
    I(f'{TMB}:arc_heavens', 4, 'Raio', 11.5, (5.0, 7.5), 'Raio no alvo a cada acerto direto.', k=2.3,
      cfg='arc_heavens', nome='Arco dos Céus'),
    I(f'{SB}:earth_bow/earth_bow', 4, 'Terra', 11, (4.5, 5.8), 'Espinhos de pedra brotam do chão e lançam para cima.',
      k=2.44, cfg='earthBow', nome='Tremorstrike'),
    I(f'{TMB}:dusk_reaper', 4, 'Sombra', 11.5, (8.0, 10.0), 'Dano mágico extra, enfraquece; o alvo explode ao morrer.',
      k=1.44, cfg='dusk_reaper', nome='Ceifador do Crepúsculo',
      receita='fragmento de alma + 2 membranas de phantom + lingote de netherite + arco'),
    I(f'{TMB}:scatter_bow', 4, 'Físico', 8.5, (22.5, 48.0), 'Até 8 flechas em leque: mais forte quanto maior o alvo.',
      k=0.375, cfg='scatter_bow', nome='Tiro Disperso'),
    I(f'{TMB}:blunted_edge', 7, 'Físico', 0, (5.2, 6.0), 'Peça das provas das Relíquias, não uma arma para usar.',
      nome='O Fio Embotado', receita='provas das Relíquias (do próprio Too Many Bows)'),
    # ---- era V ----
    I('iceandfire:dragonbone_bow', 5, 'Dragão', 12, (8.0, 8.0), 'Arco de osso de dragão, sem habilidade.', java=1.5,
      nome='Arco de Osso de Dragão', receita='receita do Ice and Fire (sem mudança)'),
    I('cataclysm:cursed_bow', 5, 'Sombra', 11.7, (9.0, 24.0), 'Flecha amaldiçoada que persegue o alvo.', java=1.3,
      nome='Arco Amaldiçoado', receita='receita do Cataclysm (sem mudança)'),
    I(f'{TMB}:aethers_call', 5, 'Vento', 12.5, (15.0, 15.0), 'Estouro que faz os inimigos levitarem; quem atira cai '
      'devagar.', k=0.83, cfg='aethers_call', nome='Chamado do Éter'),
    I(f'{TMB}:radiance', 5, 'Luz', 12.5, (15.4, 6.0), 'Explosão sagrada; mortos-vivos sofrem o dobro.', k=0.81,
      cfg='radiant', nome='Radiância'),
    I(f'{TMB}:necro_flame_bow', 5, 'Fogo', 13, (15.0, 12.0), 'Fogo amaldiçoado: impede a cura e não apaga na água.',
      k=0.87, cfg='necro_flame', nome='Arco da Chama Necrótica'),
    I(f'{TMB}:cyroheart_bow', 5, 'Gelo', 13, (20.0, 19.0), 'Dano mágico de gelo e lentidão forte.', k=0.65,
      cfg='cyroheart_bow', nome='Arco Coração Gélido'),
    I(f'{TMB}:crimson_nexus', 5, 'Sangue', 13, (21.5, 18.5), 'Paga vida para atirar e drena a vida dos inimigos ao '
      'redor.', k=0.6, cfg='crimson_nexus', nome='Nexo Carmesim',
      receita='sangue de dragão de fogo + 2 cremes de magma + tijolo do Nether + arco'),
    I(f'{TMB}:burnt_relic', 5, 'Fogo', 13, (18.0, 17.5), 'Relíquia dos deuses antigos: flechas infinitas.', k=0.72,
      cfg='burnt_relic', nome='Relíquia Queimada'),
    I(f'{SB}:blossom_bow/blossom_bow', 5, 'Natureza', 12.5, (16.3, 16.2), 'Tempestade de pétalas que salta entre os '
      'inimigos.', k=0.77, cfg='blossomBow', nome='Petalwind'),
    # ---- era VI ----
    I(f'{TMB}:gravewire_bow', 6, 'Alma', 14, (36.0, 36.0), 'Duas flechas; o dano corre em corrente e floresce da cova.',
      k=0.39, cfg='gravewire_bow', nome='Arco Gravewire'),
    I(f'{TMB}:soulhoard', 6, 'Alma', 14.5, (29.5, 26.0), 'Guarda almas das mortes e as solta em caveiras que caçam.',
      k=0.49, cfg='soulhoard_bow', nome='Acumulador de Almas'),
    I(f'{TMB}:auroras_grace', 6, 'Luz', 14.5, (30.0, 29.0), 'Flecha da aurora que cura e protege.', k=0.48,
      cfg='auroras_grace', nome='Graça da Aurora'),
    I(f'{TMB}:vaultpiercer', 6, 'Vazio', 15, (77.4, 20.5), 'Marca o alvo e abre portais que disparam de novo.', k=0.3,
      cfg='vaultpiercer', nome='Arco Perfura-Cofres'),
    # ---- era VII ----
    I(f'{TMB}:dark_bow', 7, 'Sônico', 16, (20.0, 20.0), 'O rugido do Warden: onda sônica que atravessa tudo.', k=0.8,
      cfg='dark_bow', nome='Arco Sombrio'),
    I(f'{SB}:echo_bow/echo_bow', 7, 'Sônico', 15.5, (35.8, 38.0), 'Ecos que explodem e um buraco negro com runas.',
      k=0.43, cfg='echoBow', nome='Echo'),
    I(f'{TMB}:dragons_breath', 7, 'Dragão', 16.5, (35.8, 35.0), 'Sopro de dragão: respingo e nuvem que fere.', k=0.46,
      cfg='dragons_breath', nome='Hálito do Dragão'),
    I(f'{TMB}:shulker_blast', 7, 'Vazio', 15, (15.2, 15.0), 'Projéteis de shulker que perseguem e fazem levitar.',
      k=1.0, cfg='shulker_blast', nome='Explosão do Shulker',
      receita='2 diamantes + 2 cascas de shulker + 2 pérolas do fim + arco'),
    I(f'{TMB}:godsplitter', 7, 'Raio', 16, (64.5, 71.5), 'Relíquia: tiro na cabeça e golpe de misericórdia.',
      nome='Parte-Deuses', receita='provas das Relíquias (do próprio Too Many Bows)'),
    I(f'{TMB}:eventide', 7, 'Estelar', 18, (483.0, 455.5), 'Relíquia: lanças de estrelas e o golpe final.',
      nome='Crepúsculo Eterno', receita='ritual do Arco Celestial Adormecido, à meia-noite no teto do mundo'),
    I(f'{TMB}:dormant_celestial_bow', 7, 'Estelar', 0, (0, 0), 'Peça do ritual do Crepúsculo Eterno.',
      nome='Arco Celestial Adormecido', receita='haste + corda + empunhadura celestiais'),
    I(f'{TMB}:worldeater', 7, 'Dragão', 45, (149.0, 49.5), 'Relíquia: o dragão mergulha e cospe fogo. O arco mais forte '
      'do mundo, par da Espada Flamejante de Aço Dracônico.', nome='Devorador de Mundos',
      receita='Coração da Serpe + 2 lingotes de aço dracônico + sopro do dragão + arco'),
]

ACCESSORIES = [
    I(f'{TMB}:fletchers_talisman', 1, None, None, None, 'Colar: 25% de chance de o arco não gastar durabilidade.', nome='Talismã do Flecheiro'),
    I(f'{TMB}:dead_eyes_pendant', 2, None, None, None, 'Colar: +8% de chance de acerto crítico com arco.',
      nome='Pingente dos Olhos Mortos'),
    I(f'{TMB}:sharpshot_ring', 3, None, None, None, 'Anel: +15% de dano com arco.', nome='Anel do Tiro Certeiro'),
    I(f'{TMB}:wind_glove', 4, None, None, None, 'Luvas: puxa o arco 30% mais rápido.', nome='Luvas Tecidas pelo Vento'),
    I(f'{TMB}:stormbound_signet', 5, None, None, None, 'Anel: +30% de dano com arco.',
      nome='Sinete Preso à Tempestade'),
    I(f'{TMB}:cursed_lantern', 5, None, None, None, 'Amuleto: mais dano para o Arco da Chama Necrótica.',
      nome='Lanterna Amaldiçoada'),
    I(f'{TMB}:soul_lantern', 6, None, None, None, 'Amuleto: mais dano para o Gravewire e almas extras no Acumulador.',
      nome='Lanterna das Almas'),
]
ALL = {b['item']: b for b in BOWS + ACCESSORIES}
ERAS = {i: b['era'] for i, b in ALL.items() if b['item'] != 'minecraft:bow'}

# ---------------------------------------------------------------------------------------------------------------------
# Places. (key, description, chests per structure (for the report), boss?, tables, {item: chance per roll})
# A boss place only counts kills by a player. Tables are checked against the loot tables of the pack's mods.
# ---------------------------------------------------------------------------------------------------------------------
V = 'minecraft:chests/'
IDA = 'dungeons_arise:chests/'
PLACES = [
    # era I
    ('vila_casas', 'casas de vila (comum, Stellarity, Terralith)', 3, False,
     [V + 'village/village_plains_house', V + 'village/village_taiga_house', V + 'village/village_savanna_house',
      V + 'village/village_snowy_house', V + 'village/village_desert_house', 'stellarity:village/house/common',
      'stellarity:village/house/regular', 'terralith:village/desert/generic', 'terralith:village/fortified/generic'],
     {f'{SB}:bee_bow/bee_bow': 0.03}),
    ('apiario', 'apiário das vilas do Stellarity', 1, False, ['stellarity:village/apiary'],
     {f'{SB}:bee_bow/bee_bow': 0.15}),
    ('arqueiros', 'flecheiro e armeiro das vilas, torres de arqueiro, salas de arqueiro das minas', 1, False,
     [V + 'village/village_fletcher', V + 'village/village_weaponsmith', 'stellarity:village/fletcher',
      'stellarity:village/archer_tower', 'stellarity:village/weaponsmith', 'terralith:village/desert/archer',
      'terralith:village/fortified/archer', 'hopo:chests/mineshaft/base/archer', 'hopo:chests/mineshaft/big_rooms/archer'],
     {f'{TMB}:emerald_sage_bow': 0.06, f'{TMB}:fletchers_talisman': 0.08}),
    ('naufragios', 'naufrágios e ruínas submersas (comum e Hopo)', 1, False,
     [V + 'shipwreck_treasure', V + 'underwater_ruin_big', V + 'underwater_ruin_small', 'hopo:chests/small_ruin_cold',
      'hopo:chests/small_ruin_warm', 'hopo:chests/coral'],
     {f'{TMB}:tidal_bow': 0.08}),
    ('wroughtnaut', 'Ferrous Wroughtnaut', 1, True, ['mowziesmobs:entities/ferrous_wroughtnaut'],
     {f'{TMB}:ironclad_bow': 0.5}),
    # era II
    ('postos_saqueadores', 'posto avançado de saqueadores, acampamento illager (Dungeons Arise)', 1, False,
     [V + 'pillager_outpost', IDA + 'illager_campsite/illager_campsite_treasure'],
     {f'{TMB}:sentinels_wrath': 0.15}),
    ('mansao', 'mansão da floresta (muitos baús)', 12, False, [V + 'woodland_mansion'],
     {f'{TMB}:sentinels_wrath': 0.04}),
    ('fortalezas', 'corredores e cruzamentos das fortalezas (comum e Moog\'s)', 6, False,
     [V + 'stronghold_corridor', V + 'stronghold_crossing', 'mtr:stronghold_corridor_common',
      'mtr:stronghold_corridor_uncommon', 'mtr:stronghold_corridor_rare', 'mtr:stronghold_barracks_chest'],
     {f'{TMB}:spectral_whisper': 0.04}),
    ('bibliotecas', 'biblioteca das fortalezas (comum e Moog\'s)', 2, False,
     [V + 'stronghold_library', 'mtr:stronghold_library_chest', 'mtr:stronghold_library_trapped_chest'],
     {f'{TMB}:spectral_whisper': 0.08}),
    ('piramides', 'pirâmide do deserto (comum e Moog\'s)', 4, False,
     [V + 'desert_pyramid', 'mtr:desert_temple_lower_chamber', 'mtr:desert_temple_crypt_chest',
      'mtr:desert_temple_pillar_chest', 'mtr:desert_temple_wall_chest'],
     {f'{TMB}:astral_bound': 0.07}),
    ('salao_deserto', 'tesouro do Salão do Deserto (Dungeons Arise)', 1, False,
     [IDA + 'desert_hall/desert_hall_treasure'], {f'{TMB}:astral_bound': 0.15}),
    ('templos_selva', 'templo da selva (comum e Moog\'s)', 2, False,
     [V + 'jungle_temple', 'mtr:jungle_temple_puzzle_treasure', 'mtr:jungle_temple_main_double',
      'mtr:jungle_temple_upper_double', 'mtr:jungle_temple_crypt_chest'],
     {f'{SB}:vine_bow/vine_bow': 0.12}),
    ('portal_exuberante', 'portal em ruínas das cavernas exuberantes (Hopo)', 1, False,
     ['hopo:chests/portal/lush_portal'], {f'{SB}:vine_bow/vine_bow': 0.08}),
    ('camaras_teste', 'cofre das câmaras de teste', 6, False, [V + 'trial_chambers/reward'],
     {f'{TMB}:wind_bow': 0.04, f'{TMB}:dead_eyes_pendant': 0.04}),
    ('camaras_teste_sinistro', 'cofre sinistro das câmaras de teste', 3, False, [V + 'trial_chambers/reward_ominous'],
     {f'{TMB}:wind_bow': 0.08, f'{TMB}:dead_eyes_pendant': 0.06}),
    ('vampiros', 'cripta e cabana dos vampiros (Vampirism)', 1, False,
     ['vampirism:chests/crypt', 'vampirism:chests/vampire_hut'], {f'{TMB}:vitality_weaver': 0.12}),
    ('torres_bandidos', 'tesouro das Torres dos Bandidos (Dungeons Arise)', 1, False,
     [IDA + 'bandit_towers/bandit_towers_treasure'], {f'{TMB}:dead_eyes_pendant': 0.10}),
    # era III
    ('iglus', 'porão do iglu (comum e Terralith)', 1, False, [V + 'igloo_chest', 'terralith:igloo'],
     {f'{SB}:ice_bow/ice_bow': 0.15}),
    ('gelo_profundo', 'toca da aranha de gelo (Iron\'s) e baú congelado (Aquamirae)', 2, False,
     ['irons_spellbooks:chests/ice_spider_den/spawner_reward', 'irons_spellbooks:chests/ice_spider_den/dungeon',
      'aquamirae:chests/frozen_chest'], {f'{SB}:ice_bow/ice_bow': 0.09}),
    ('guardiao_ancestral', 'Guardião Ancestral', 1, True, ['minecraft:entities/elder_guardian'],
     {f'{SB}:bubble_bow/bubble_bow': 0.25}),
    ('ruinas_prismarinho', 'ruínas de prismarinho (Hopo) e templo do oceano (Moog\'s)', 1, False,
     ['hopo:chests/prismarine', 'mtr:ocean_temple_treasure'], {f'{SB}:bubble_bow/bubble_bow': 0.10}),
    ('tesouro_enterrado', 'tesouro enterrado', 1, False, [V + 'buried_treasure'],
     {f'{SB}:bubble_bow/bubble_bow': 0.10}),
    ('cabana_mangue', 'cabana do mangue (Iron\'s)', 1, False, ['irons_spellbooks:chests/mangrove_hut'],
     {f'{TMB}:verdant_viper': 0.12}),
    ('caverna_hidra', 'caverna da hidra (Ice and Fire)', 1, False, ['iceandfire:chest/hydra_cave'],
     {f'{TMB}:verdant_viper': 0.15}),
    ('hidra', 'Hidra', 1, True, ['iceandfire:entities/hydra'], {f'{TMB}:verdant_viper': 0.35}),
    ('templo_infestado', 'tesouro do topo do Templo Infestado (Dungeons Arise)', 1, False,
     [IDA + 'infested_temple/infested_temple_top_treasure'], {f'{TMB}:webstring': 0.15}),
    ('templo_infestado_salas', 'salas do Templo Infestado (Dungeons Arise), armadilha de aranha das minas (Hopo)', 4,
     False, [IDA + 'infested_temple/infested_temple_room_normal', IDA + 'infested_temple/infested_temple_room_supply',
             'hopo:chests/mineshaft/dungeontraps/cavespiderpotion'], {f'{TMB}:webstring': 0.04}),
    ('cofre_rei_morto', 'cofre do Rei Morto nas catacumbas (Iron\'s)', 1, False,
     ['irons_spellbooks:chests/catacombs/dead_king_vault'], {f'{TMB}:arcane_bow': 0.20}),
    ('catacumbas', 'arsenal e caixões das catacumbas (Iron\'s)', 4, False,
     ['irons_spellbooks:chests/catacombs/armory_loot', 'irons_spellbooks:chests/catacombs/coffin_loot'],
     {f'{TMB}:arcane_bow': 0.04}),
    ('rei_morto', 'Rei Morto', 1, True, ['irons_spellbooks:entities/dead_king', 'irons_spellbooks:entities/dead_king_ominous'],
     {f'{TMB}:arcane_bow': 0.35}),
    ('santuarios', 'casa do sacerdote (Iron\'s) e tesouro do Santuário Kisegi (Dungeons Arise)', 1, False,
     ['irons_spellbooks:chests/priest_house', IDA + 'kisegi_sanctuary/kisegi_sanctuary_treasure'],
     {f'{TMB}:beacon_beam_bow': 0.12}),
    ('piramide_maldita', 'tesouro da pirâmide do Remanescente (Cataclysm)', 1, False, ['cataclysm:chests/desert_treasure'],
     {f'{TMB}:solar_bow': 0.20}),
    ('remanescente', 'Remanescente Ancestral', 1, True, ['cataclysm:entities/ancient_remnant'],
     {f'{TMB}:solar_bow': 0.35}),
    ('fortaleza_nether', 'fortaleza do Nether, templo do Nether (Moog\'s)', 3, False,
     [V + 'nether_bridge', 'mtr:nether_temple_rare'], {f'{TMB}:demons_grasp': 0.06}),
    ('arena_submundo', 'arena do Submundo (Block Factory\'s Bosses)', 1, False,
     ['block_factorys_bosses:chests/underworld_arena_rare', 'block_factorys_bosses:chests/underworld_arena_vault'],
     {f'{TMB}:demons_grasp': 0.12}),
    ('cavaleiro_submundo', 'Cavaleiro do Submundo (Helvar)', 1, True, ['block_factorys_bosses:entities/underworld_knight'],
     {f'{TMB}:demons_grasp': 0.35}),
    ('forte_kayra', 'tesouros da Fortaleza Kayra (Dungeons Arise)', 2, False,
     [IDA + 'keep_kayra/keep_kayra_treasure', IDA + 'keep_kayra/keep_kayra_library_treasure',
      IDA + 'keep_kayra/keep_kayra_garden_treasure'], {f'{TMB}:sharpshot_ring': 0.10}),
    # era IV
    ('ignis', 'Ignis', 1, True, ['cataclysm:entities/ignis'], {f'{TMB}:flame_bow': 0.40}),
    ('ashlord', 'Ashlord (dragão infernal)', 1, True, ['block_factorys_bosses:entities/infernal_dragon'],
     {f'{TMB}:flame_bow': 0.30, f'{TMB}:wind_glove': 0.20}),
    ('frostmaw', 'Frostmaw', 1, True, ['mowziesmobs:entities/frostmaw'], {f'{TMB}:frostbite': 0.40}),
    ('bastiao_tesouro', 'tesouro do bastião', 2, False, [V + 'bastion_treasure'],
     {f'{TMB}:torchbearer': 0.15, f'{TMB}:wind_glove': 0.06}),
    ('bastiao', 'demais baús do bastião (muitos)', 10, False, [V + 'bastion_other', V + 'bastion_bridge'],
     {f'{TMB}:torchbearer': 0.02}),
    ('celestiais', 'tesouros celestiais (Dungeons Arise: Desafiante, Conquistador e Cavaleiro Celestial)', 1, False,
     [IDA + 'heavenly_challenger/heavenly_challenger_treasure', IDA + 'heavenly_conqueror/heavenly_conqueror_treasure',
      IDA + 'heavenly_rider/heavenly_rider_treasure'], {f'{TMB}:arc_heavens': 0.20}),
    ('monstruosidade', 'Monstruosidade de Netherite', 1, True, ['cataclysm:entities/netherite_monstrosity'],
     {f'{SB}:earth_bow/earth_bow': 0.40}),
    ('arena_asterion', 'cofre da arena do labirinto (Asterion)', 1, False, ['asterion:chests/arena_vault_treasure'],
     {f'{SB}:earth_bow/earth_bow': 0.15}),
    ('wither', 'Wither', 1, True, ['minecraft:entities/wither'], {f'{TMB}:dusk_reaper': 0.30}),
    ('manopla', 'baú da Manopla (Bosses of Mass Destruction)', 1, False, ['bosses_of_mass_destruction:chests/gauntlet'],
     {f'{TMB}:scatter_bow': 0.35}),
    # era V
    ('umvuthi', 'Umvuthi', 1, True, ['mowziesmobs:entities/umvuthi'], {f'{TMB}:aethers_call': 0.40}),
    ('bosque_umvuthana', 'bosque dos Umvuthana', 1, False, ['mowziesmobs:chests/umvuthana_grove_chest'],
     {f'{TMB}:aethers_call': 0.10}),
    ('mausoleu', 'mausoléu (Ice and Fire)', 1, False, ['iceandfire:chest/mausoleum_chest'], {f'{TMB}:radiance': 0.15}),
    ('lich_pavor', 'Lich do Pavor (nasce em gerador: chance baixa)', 1, True, ['iceandfire:entities/dread_lich'],
     {f'{TMB}:radiance': 0.05}),
    ('tyros', 'Tyros (chefe de fogo do Iron\'s)', 1, True,
     ['irons_spellbooks:entities/fire_boss', 'irons_spellbooks:entities/fire_boss_ominous'],
     {f'{TMB}:necro_flame_bow': 0.40, f'{TMB}:cursed_lantern': 0.25}),
    ('ninho_gelo', 'caverna do dragão de gelo (Ice and Fire)', 2, False,
     ['iceandfire:chest/ice_dragon_female_cave', 'iceandfire:chest/ice_dragon_male_cave'],
     {f'{TMB}:cyroheart_bow': 0.25}),
    ('poleiro_gelo', 'poleiro do dragão de gelo (Ice and Fire)', 1, False, ['iceandfire:chest/ice_dragon_roost'],
     {f'{TMB}:cyroheart_bow': 0.10}),
    ('ninho_raio', 'caverna e poleiro do dragão do raio (Ice and Fire)', 2, False,
     ['iceandfire:chest/lightning_dragon_female_cave', 'iceandfire:chest/lightning_dragon_male_cave',
      'iceandfire:chest/lightning_dragon_roost'], {f'{TMB}:stormbound_signet': 0.10}),
    ('escultor', 'Escultor', 1, True, ['mowziesmobs:entities/sculptor'], {f'{TMB}:burnt_relic': 0.40}),
    ('mosteiro', 'mosteiro do Escultor', 1, False, ['mowziesmobs:chests/monastery_chest'], {f'{TMB}:burnt_relic': 0.12}),
    ('flor_vazio', 'Flor do Vazio', 1, True, ['bosses_of_mass_destruction:entities/void_blossom'],
     {f'{SB}:blossom_bow/blossom_bow': 0.40}),
    # era VI
    ('harbinger', 'Harbinger', 1, True, ['cataclysm:entities/the_harbinger'],
     {f'{TMB}:gravewire_bow': 0.40, f'{TMB}:soul_lantern': 0.15}),
    ('abaddon', 'Abaddon', 1, True, ['mythsandlegends:entities/abaddon'],
     {f'{TMB}:soulhoard': 0.40, f'{TMB}:soul_lantern': 0.25}),
    ('amarok', 'Amarok', 1, True, ['mythsandlegends:entities/amarok'], {f'{TMB}:auroras_grace': 0.40}),
    ('leviata', 'Leviatã', 1, True, ['cataclysm:entities/the_leviathan'], {f'{TMB}:vaultpiercer': 0.40}),
    # era VII
    ('warden', 'Warden', 1, True, ['minecraft:entities/warden'],
     {f'{TMB}:dark_bow': 0.50, f'{SB}:echo_bow/echo_bow': 0.25}),
    ('cidade_antiga', 'cidade ancestral (muitos baús)', 12, False, [V + 'ancient_city'],
     {f'{SB}:echo_bow/echo_bow': 0.03, f'{TMB}:dark_bow': 0.02}),
    ('cidade_end', 'tesouro da cidade do End', 3, False, [V + 'end_city_treasure'], {f'{TMB}:dragons_breath': 0.10}),
]

# ---------------------------------------------------------------------------------------------------------------------
# Too Many Bows recipes: switched off (the bow now comes from its place) or moved to its era's materials.
# ---------------------------------------------------------------------------------------------------------------------
OFF = {'neoforge:conditions': [{'type': 'neoforge:false'}]}


def shaped(pattern, key, result, mods=()):
    r = {}
    if mods: r['neoforge:conditions'] = [{'type': 'neoforge:mod_loaded', 'modid': m} for m in mods]
    r.update({'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'pattern': pattern,
              'key': {k: ({'tag': v[1:]} if v.startswith('#') else {'item': v}) for k, v in key.items()},
              'result': {'id': result, 'count': 1}})
    return r


def shapeless(items, result, mods=()):
    r = {}
    if mods: r['neoforge:conditions'] = [{'type': 'neoforge:mod_loaded', 'modid': m} for m in mods]
    r.update({'type': 'minecraft:crafting_shapeless', 'category': 'equipment',
              'ingredients': [({'tag': v[1:]} if v.startswith('#') else {'item': v}) for v in items],
              'result': {'id': result, 'count': 1}})
    return r


RECIPE_FILES = {
    # era II from now on: the black dye was too cheap
    'twin_shadows': shaped([' O ', 'EBE', ' D '], {'O': 'minecraft:obsidian', 'E': 'minecraft:ender_pearl',
                           'B': 'minecraft:bow', 'D': 'minecraft:diamond'}, f'{TMB}:twin_shadows'),
    # support bow of era II: emerald, vine and oak log were era I materials
    'verdant_vigor': shaped([' D ', 'VAV', ' B '], {'D': 'minecraft:diamond', 'V': 'minecraft:vine',
                            'A': 'minecraft:golden_apple', 'B': 'minecraft:bow'}, f'{TMB}:verdant_vigor'),
    # era V: fire dragon blood instead of crimson planks
    'crimson_nexus': shaped([' C ', 'MBM', ' P '], {'C': 'iceandfire:fire_dragon_blood', 'M': 'minecraft:magma_cream',
                            'B': 'minecraft:bow', 'P': 'minecraft:nether_brick'}, f'{TMB}:crimson_nexus',
                            mods=('iceandfire',)),
    # the ranged outlier asks for dragonsteel, like the sword it mirrors
    'worldeater': shapeless([f'{TMB}:heart_of_the_wyrm', 'minecraft:bow', 'minecraft:dragon_breath',
                             '#comamigos_balance:dragonsteel_ingots', '#comamigos_balance:dragonsteel_ingots'],
                            f'{TMB}:worldeater', mods=('iceandfire',)),
    # these come from their places now (bosses or structures of their era)
    'sentinel_wrath': OFF, 'frostbite': OFF, 'radiance': OFF, 'necro_bow': OFF,
}

# ---------------------------------------------------------------------------------------------------------------------
# Config values. Defaults are a snapshot of the mod configs (Too Many Bows 4.1.1, Simply Bows 0.1.4), so the values
# written are always default * k.
# ---------------------------------------------------------------------------------------------------------------------
TMB_DEFAULT = {"aethers_call": {"direct_hit_damage": 6.0}, "ancient_sage_bow": {"direct_hit_damage_override": -1.0},
    "arc_heavens": {"direct_hit_damage_override": -1.0}, "arcane_bow": {"direct_hit_damage_override": -1.0},
    "astral_bound": {"direct_hit_damage": 7.0}, "auroras_grace": {"direct_hit_damage": 7.0},
    "beacon_beam_bow": {"direct_hit_damage": 7.0, "minimum_link_damage": 1.0}, "burnt_relic": {"base_damage": 5.0},
    "crimson_nexus": {"base_damage": 5.0, "life_drain_base_damage": 1.0},
    "cyroheart_bow": {"direct_hit_damage": 8.0, "bonus_magic_damage_base": 8.0}, "dark_bow": {"sonic_damage_base": 20.0},
    "demons_grasp": {"base_damage": 2.0},
    "dragons_breath": {"direct_hit_damage": 7.0, "splash_damage_base": 4.0, "cloud_damage_base": 6.0},
    "dusk_reaper": {"direct_hit_damage": 8.0, "bonus_magic_damage_base": 8.0, "death_explosion_damage": 8.0},
    "emerald_sage_bow": {"direct_hit_damage_override": -1.0}, "ethereal_hunter": {"direct_hit_damage_override": -1.0},
    "flame_bow": {"aoe_damage_base": 4.0, "direct_hit_damage_override": -1.0}, "frostbite": {"direct_hit_damage": 5.0},
    "gravewire_bow": {"direct_hit_damage": 6.5, "chain_damage_base": 2.75, "grave_bloom_damage_base": 3.0},
    "hunter_bow": {"direct_hit_damage_override": -1.0}, "ironclad": {"direct_hit_damage_override": -1.0},
    "necro_flame": {"base_fire_damage": 4.0, "direct_hit_damage_override": -1.0},
    "radiant": {"base_explosion_damage": 3.0, "direct_hit_damage_override": -1.0}, "scatter_bow": {"base_damage": 2.0},
    "sentinel_wrath": {"bonus_damage_base": 6.0, "direct_hit_damage_override": -1.0},
    "shulker_blast": {"direct_hit_damage": 6.0},
    "solar_bow": {"tornado_damage_base": 4.0, "direct_hit_damage_override": -1.0},
    "soulhoard_bow": {"direct_hit_damage": 9.5, "bonus_arrow_damage_per_soul": 1.5, "skull_damage_base": 6.0},
    "spectral_whisper": {"direct_hit_damage": 7.0}, "tidal_bow": {"direct_hit_damage_override": -1.0},
    "torchbearer": {"direct_hit_damage": 5.0},
    "twin_shadows": {"light_arrow_base_damage": 2.0, "dark_arrow_base_damage": 3.0},
    "vaultpiercer": {"direct_hit_damage": 7.5, "follow_up_damage_base": 4.5, "follow_up_impact_burst_damage_base": 2.5},
    "verdant_vigor": {"base_damage": 2.0}, "verdant_viper": {"direct_hit_damage_override": -1.0},
    "vitality_weaver": {"direct_hit_damage_override": -1.0}, "webstring": {"direct_hit_damage_override": -1.0},
    "wind_bow": {"direct_hit_damage": 3.0, "gust_damage": 1.5}}
ARROW_BASE = 2.0   # an override of -1 means "arrow default", which is base damage 2.0
TMB_EXTRA = {   # values set outright, not scaled
    'vitality_weaver': {'heal_percent_of_damage_dealt': 0.3},   # 50% of the damage dealt was a regeneration IV
    'all_accessories': {'drawSpeedGloveBonus': 0.3},            # was 0.75: the glove alone was most of an era
    # relics: the max-health fractions made them kill any boss; flat values brought down to their windows
    'forbidden_three': {'eventideDamage': 12.0, 'lanceDamage': 20.0, 'finalMaxHealthFraction': 0.02,
                        'worldeaterDamage': 18.0, 'dragonDiveDamage': 34.0, 'dragonfireDamage': 16.0,
                        'godsplitterDamage': 12.5, 'headshotMultiplier': 3.0, 'executeHealthFraction': 0.10},
}
TMB_MAIN = {'easyLootEnabled': False, 'mediumLootEnabled': False, 'hardLootEnabled': False,
            'endgameLootEnabled': False, 'globalBowPullSpeed': 20.0}
SB_DEFAULT = {"iceBow": {"baseDamage": 2.0},
    "vineBow": {"baseDamage": 1.5, "hostileDamage": 2.0, "undeadBonusDamage": 0.6, "chaosBaseDrainDamage": 2.0,
                "chaosDrainDamagePerEnergy": 0.3, "chaosMaxDrainDamage": 12.0},
    "bubbleBow": {"baseDamage": 1.75, "bountyBaseDamage": 3.75, "chaosBaseDamage": 3.5, "chaosDamagePerFrame": 1.35},
    "beeBow": {"baseDamage": 2.0, "chaosDiveDamage": 16.0},
    "blossomBow": {"baseDamage": 1.5, "stormDamage": 1.5, "chaosContactDamage": 3.0},
    "earthBow": {"baseDamage": 2.0, "spikeDamage": 3.0},
    "echoBow": {"baseDamage": 2.0, "painExplosionMinDamage": 2.0, "chaosBlackHoleDamagePerTick": 2.0}}
SB_SET = {'loot': {'baseUniqueBowChance': 0.0, 'boostedBowChance': 0.0},   # their bows come from our places now
          'upgrades': {'damageMultiplierPerFrame': 0.2}}                   # 5 frames: x2.0 instead of x3.75
# arrow damage multipliers done in Java (BowBalance), for bows with no config of their own
JAVA_MULT = {b['item']: b['java'] for b in BOWS if b['java']}


def rnd(x):
    return round(x + 1e-9, 2)


def tmb_values():
    out = {}
    for b in BOWS:
        if not b['item'].startswith(TMB + ':') or not b['cfg'] or b['k'] is None: continue
        vals = {}
        for key, v in TMB_DEFAULT[b['cfg']].items():
            vals[key] = rnd((ARROW_BASE if v < 0 else v) * b['k']) if key == 'direct_hit_damage_override' else rnd(v * b['k'])
        out[b['cfg']] = vals
    for cfg, vals in TMB_EXTRA.items():
        out.setdefault(cfg, {}).update(vals)
    return out


def sb_values():
    out = {sec: dict(v) for sec, v in SB_SET.items()}
    for b in BOWS:
        if b['item'].startswith(SB + ':') and b['cfg'] and b['k'] is not None:
            out[b['cfg']] = {key: rnd(v * b['k']) for key, v in SB_DEFAULT[b['cfg']].items()}
    return out


# ---------------------------------------------------------------------------------------------------------------------
def check():
    seen = {}
    for key, desc, n, boss, tables, items in PLACES:
        assert re.fullmatch(r'[a-z0-9_]+', key), key
        for t in tables:
            assert t not in seen, f'{t} is in two places ({seen[t]} and {key}): a chest could give two items'
            seen[t] = key
        for i in items:
            assert i in ALL, f'{key}: {i} is not in the item table'
        assert sum(items.values()) <= 0.75, f'{key}: one roll above 75%'
    for b in BOWS + ACCESSORIES:
        if b['era'] >= 1 and b['item'] not in ('minecraft:bow',) and not b['receita'] \
                and not any(b['item'] in p[5] for p in PLACES):
            raise SystemExit(f"{b['item']} has no way to be obtained")
    return seen


def mods_of(items):
    return sorted({i.split(':')[0] for i in items} - {'minecraft'})


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')


def write_loot():
    for d in (LOOT, GLM):
        if os.path.isdir(d): shutil.rmtree(d)
    ids = []
    for key, desc, n, boss, tables, items in PLACES:
        cond = [{'type': 'neoforge:mod_loaded', 'modid': m} for m in mods_of(items)]
        write_json(os.path.join(LOOT, key + '.json'), {
            'neoforge:conditions': cond, 'type': 'minecraft:generic',
            'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': i, 'weight': int(round(c * 1000))}
                                               for i, c in items.items()]}]})
        conds = [{'condition': 'minecraft:any_of',
                  'terms': [{'condition': 'neoforge:loot_table_id', 'loot_table_id': t} for t in tables]}]
        if boss: conds.append({'condition': 'minecraft:killed_by_player'})
        conds.append({'condition': 'minecraft:random_chance', 'chance': rnd(sum(items.values()))})
        write_json(os.path.join(GLM, key + '.json'), {'neoforge:conditions': cond, 'type': 'neoforge:add_table',
                                                      'table': f'comamigos_balance:arcos/{key}', 'conditions': conds})
        ids.append(f'comamigos_balance:arcos/{key}')
    with open(GLM_LIST, encoding='utf8') as f:
        glm = json.load(f)
    glm['entries'] = [e for e in glm['entries'] if not e.startswith('comamigos_balance:arcos/')] + ids
    write_json(GLM_LIST, glm)
    return len(ids)


def write_recipes():
    for name, r in RECIPE_FILES.items():
        write_json(os.path.join(RECIPES, name + '.json'), r)


ROMAN = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII'}


def estimate(b):
    """(small, big) DPS expected after the change, or None when only a target exists (relics: measure in game)."""
    f = b['k'] or b['java']
    if not b['medido'] or not b['medido'][0]: return None
    if f: return b['medido'][0] * f, b['medido'][1] * f
    if b['item'].split(':')[0] != TMB: return b['medido']   # bows left as they are
    return None


def dps_text(b):
    if not b['dps']: return '—'
    e = estimate(b)
    if e is None: t = f"alvo {b['dps']:g}"
    else:
        t = f'{e[0]:.1f}'
        if e[1] > 1.3 * e[0]: t += f' ({e[1]:.1f} em alvo grande)'
    return t.replace('.', ',') + (' (suporte)' if b['suporte'] else '')


def sources(item):
    out = []
    for key, desc, n, boss, tables, items in PLACES:
        if item in items:
            c = items[item]
            out.append(f"{desc}: {c * 100:.0f}%" + (' por abate' if boss else ' por baú'))
    return out


def write_doc():
    L = ['# Arcos do Heartforge', '',
         'Gerado por `neoforge-ports/comamigos_balance/gen_arcos.py`: mude lá, não aqui.', '',
         'Cada era tem uma janela de dano por segundo (DPS), tirada das armas corpo a corpo da mesma era. O DPS abaixo é '
         'num alvo pequeno, sem encantamento e sem acessório, com o arco puxado até o fim. Arcos de várias flechas '
         'rendem menos num alvo pequeno e até 1,5 vez o teto da era num alvo grande. Arcos de suporte ficam abaixo do '
         'arco comum de propósito.', '',
         '| Era | Janela de DPS |', '|---|---|']
    L += [f'| {ROMAN[e]} | {a} a {b} |' for e, (a, b) in WINDOW.items()]
    L += ['', 'O Devorador de Mundos é a exceção de propósito: cerca de 45 de DPS, par da Espada Flamejante de Aço '
          'Dracônico (44,8), e pede aço dracônico.', '',
          '## Como os arcos aparecem no saque', '',
          'Cada lugar é um grupo de baús do mesmo tipo de estrutura, de qualquer mod (a pirâmide comum e a do Moog\'s '
          'contam como o mesmo lugar). Um baú ou um chefe sorteia **no máximo um** item do seu lugar, então nunca saem '
          'dois arcos do mesmo baú. Os arcos do Too Many Bows e do Simply Bows não aparecem mais em baús comuns por '
          'conta própria: só nos lugares abaixo. Chefes só soltam quando quem mata é uma pessoa.', '']
    for era in range(1, 8):
        L += [f'## Era {ROMAN[era]}', '', '| Arco | Elemento | Poder | DPS | Como conseguir |', '|---|---|---|---|---|']
        for b in BOWS:
            if b['era'] != era: continue
            how = sources(b['item'])
            if b['receita']: how = [f"receita: {b['receita']}"] + how
            L.append(f"| {b['nome']} | {b['elem']} | {b['poder']} | {dps_text(b)} | {'<br>'.join(how)} |")
        acc = [a for a in ACCESSORIES if a['era'] == era]
        if acc:
            L += ['', '| Acessório | Efeito | Como conseguir |', '|---|---|---|']
            L += [f"| {a['nome']} | {a['poder']} | {'<br>'.join(sources(a['item']))} |" for a in acc]
        L.append('')
    L += ['## Quantos itens por estrutura', '',
          'Chance por baú vezes o número de baús desse tipo numa estrutura (estimado). É o número esperado de itens '
          'deste sistema por estrutura explorada; o resto do saque não muda.', '',
          '| Lugar | Chance por sorteio | Baús por estrutura | Itens por estrutura |', '|---|---|---|---|']
    for key, desc, n, boss, tables, items in PLACES:
        c = sum(items.values())
        L.append(f"| {desc} | {c * 100:.0f}% | {'abate' if boss else n} | {c * n:.2f}".replace('.', ',') + ' |')
    L += ['', '## Acessórios do Too Many Bows em outros arcos', '',
          'Os anéis, colares e luvas do Too Many Bows agora valem também no arco comum, nos arcos do Simply Bows e nos '
          'arcos dos outros mods: dano com arco, chance de crítico e velocidade de puxar. Vale para a flecha; o dano '
          'das habilidades dos arcos do Simply Bows (campos, espinhos, bolhas) não muda com eles.', '',
          'As molduras do Simply Bows não entram nos arcos do Too Many Bows: os arcos dele não leem as melhorias do '
          'Simply Bows. Cada moldura agora dá +20% de dano (antes +55%), então 5 molduras dobram o dano.', '']
    with open(DOC, 'w', encoding='utf8', newline='\n') as f:
        f.write('\n'.join(L))


# ---------------------------------------------------------------------------------------------------------------------
def patch_configs(inst):
    cfg = os.path.join(inst, 'config')
    main = os.path.join(cfg, 'too_many_bows.json')
    with open(main, encoding='utf8') as f:
        d = json.load(f)
    d.update(TMB_MAIN)
    write_json(main, d)
    for name, vals in tmb_values().items():
        p = os.path.join(cfg, 'too_many_bows', 'bows', name + '.json')
        if not os.path.exists(p): raise SystemExit(f'{p} is missing: open the game once with Too Many Bows first')
        with open(p, encoding='utf8') as f:
            d = json.load(f)
        for k in vals:
            if k not in d: raise SystemExit(f'{p}: no key {k} (Too Many Bows changed its config?)')
        d.update(vals)
        write_json(p, d)
    toml = os.path.join(cfg, 'simplybows', 'config.toml')
    with open(toml, encoding='utf8') as f:
        lines = f.read().split('\n')
    want, sec, done = sb_values(), None, set()
    for n, line in enumerate(lines):
        m = re.match(r'\[(\w+)\]\s*$', line)
        if m: sec = m.group(1); continue
        m = re.match(r'(\w+)(\s*=\s*)(\S+)(.*)$', line)
        if m and sec in want and m.group(1) in want[sec]:
            lines[n] = f'{m.group(1)}{m.group(2)}{want[sec][m.group(1)]}{m.group(4)}'
            done.add((sec, m.group(1)))
    miss = [(s, k) for s, kv in want.items() for k in kv if (s, k) not in done]
    if miss: raise SystemExit(f'{toml}: keys not found {miss}')
    with open(toml, 'w', encoding='utf8', newline='\n') as f:
        f.write('\n'.join(lines))
    print(f'configs written in {cfg}')


def report():
    for b in BOWS:
        e = estimate(b)
        if not b['dps'] or e is None: continue
        f = b['k'] or b['java'] or 1
        lo, hi = WINDOW[b['era']]
        p, g = e
        flag = '' if lo <= p <= hi or b['suporte'] else '  <- fora da janela (alvo pequeno)'
        if g > 1.5 * hi and not b['item'].endswith('worldeater'): flag += '  <- acima de 1,5x o teto (alvo grande)'
        print(f"  {ROMAN[b['era']]:>3} {b['nome'][:26]:26s} k={f:<5} estimado P={p:5.1f} G={g:5.1f}{flag}")


if __name__ == '__main__':
    tables = check()
    n = write_loot()
    write_recipes()
    write_doc()
    print(f'{n} places, {len(tables)} loot tables, {len(RECIPE_FILES)} recipes, {len(ERAS)} items with an era')
    report()
    if '--configs' in sys.argv:
        patch_configs(sys.argv[sys.argv.index('--configs') + 1])
