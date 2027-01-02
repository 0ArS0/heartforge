# Executed by gen_quests.py: the "Desafios" page. Hard, optional feats of every kind (hunting, feasts, engineering,
# collections, trophies), each worth doing. All open from the start, none depends on another; each section has one
# great feat at its centre. The lines on the page are drawn pictures, not dependencies.
def _talent(n, key):
    title = f'{n} brasa{"s" if n > 1 else ""} de talento (+{n} na Árvore de Talentos)'
    rid = qid(f'reward:challenge_talent:{key}')
    LANG[f"reward.{rid}.title"] = title
    return {"id": rid, "type": "command", "title": title, "icon": {"count": 1, "id": f"{H}:tier_heart_5"},
            "elevate_perms": True, "silent": True, "command": f"/puffish_skills points add {{p}} comamigos_balance:talentos {n}"}


def _bag(r):
    return give(f'{H}:loot_bag_{r}')


PETALS = ['white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray', 'light_gray', 'cyan', 'purple',
          'blue', 'brown', 'green', 'red', 'black']
# (tier, key, title, icon, tasks, lore, goal, rewards); 'T<n>' in rewards = n talent points
CHALLENGES = [
    (1, 'coroas', 'Cemitério de Coroas', 'comamigos_balance:dwarf_king_heart',
     [kill('dwarfs_tyranny:skeleton_dwarf_king', 5)],
     ['Cada cidade anã morta tem o seu rei, e cada rei acha que é o último.', 'Prove o contrário cinco vezes.'],
     'Derrote &65 Reis Anões Esqueletos&r. Cada cidade enterrada guarda um.', [_bag('rara'), 'T1', xp(800)]),
    (1, 'banquete', 'Mesa de Rei', 'farmersdelight:roast_chicken_block',
     [item(f'farmersdelight:{b}') for b in ('roast_chicken_block', 'stuffed_pumpkin_block', 'honey_glazed_ham_block',
                                            'shepherds_pie_block', 'rice_roll_medley_block')],
     ['Uma companhia que come bem luta melhor. Uma que come assim nem precisa lutar: os inimigos vêm pedir lugar à mesa.'],
     'Prepare os &6cinco banquetes&r da cozinha: frango assado, abóbora recheada, presunto glaceado, torta de pastor e rolinhos de arroz.',
     [_bag('rara'), xp(600)]),
    (1, 'engenho', 'O Primeiro Engenho', 'create:water_wheel',
     [item('create:andesite_alloy', 128), item('create:water_wheel', 8), item('create:mechanical_press', 4)],
     ["Um moinho é um brinquedo. Oito rodas d'água movendo prensas é uma oficina."],
     "Junte &6128 Ligas de Andesito&r, &68 Rodas d'Água&r e &64 Prensas Mecânicas&r.", [_bag('incomum'), _bag('incomum'), xp(500)]),
    (2, 'herbario', 'Herbário Místico', 'botania:white_petal',
     [item(f'botania:{c}_petal', 4) for c in PETALS],
     ['As flores místicas crescem de todas as dezesseis cores. Quase ninguém tem paciência de achar todas.'],
     'Junte &64 pétalas místicas de cada uma das 16 cores&r.', [_bag('rara'), 'T1', xp(900)]),
    (2, 'caca_vampiros', 'A Noite Sem Fim', 'vampirism:vampire_fang',
     [kill('vampirism:vampire', 40), kill('vampirism:advanced_vampire', 5)],
     ['Os vampiros são poucos agora. Isso não quer dizer que sejam fáceis de achar, nem de matar.'],
     'Derrote &640 vampiros&r e &65 vampiros avançados&r.', [_bag('epica'), 'T1', xp(1000)]),
    (2, 'relojoeiro', 'O Relojoeiro', 'create:precision_mechanism',
     [item('create:precision_mechanism', 32), item('create:brass_block', 8)],
     ['Um mecanismo de precisão já é difícil. Trinta e dois é uma linha de montagem que funciona sem você.'],
     'Junte &632 Mecanismos de Precisão&r e &68 Blocos de Latão&r. Dica: monte a esteira de sequência.', [_bag('epica'), xp(1200)]),
    (3, 'trofeus', 'Galeria de Troféus', 'comamigos_balance:cornelia_heart',
     [item(f'{H}:{h}') for h in ('dwarf_king_heart', 'bonescaller_heart', 'black_charro_heart', 'cornelia_heart',
                                  'yeti_heart', 'orchid_queen_heart')],
     ['Há quem coma os corações. Há quem os pendure na parede. Esta é a parede.'],
     'Tenha ao mesmo tempo os corações do &6Rei Anão&r, do &6Invocador Supremo&r, do &6Charro Negro&r, da &6Cornelia&r, de &6Skor&r e da &6Rainha das Orquídeas&r. Não precisam ser gastos.',
     [_bag('epica'), 'T2', xp(1500)]),
    (3, 'trolls', 'Presas de Pedra', 'iceandfire:troll_tusk',
     [kill('iceandfire:troll', 10), kill('mowziesmobs:ferrous_wroughtnaut', 2)],
     ['Os trolls viram pedra ao sol. O Colosso Ferroso já é de ferro. Nenhum dos dois entende o recado na primeira vez.',
      'Eles moram no fundo das cavernas, sob florestas, montanhas e neve, longe de onde o mundo começou.'],
     'Derrote &610 trolls&r e o &6Colosso Ferroso&r duas vezes.', [_bag('epica'), 'T1', xp(1500)]),
    (4, 'tripla_coroa', 'A Tripla Coroa', 'minecraft:wither_skeleton_skull',
     [kill('minecraft:wither', 3)],
     ['Invocar o Wither uma vez é coragem. Três vezes é teimosia, e teimosia ganha guerras.'],
     'Derrote o &8Wither&r três vezes.', [_bag('lendaria'), 'T2', xp(2500)]),
    (4, 'labirinto', 'O Campeão Caído, Duas Vezes', 'comamigos_balance:minotaur_heart',
     [kill('asterion:minotaur', 2)],
     ['O Minotauro sempre volta para o centro do labirinto. A companhia também.'],
     'Derrote o &6Minotauro&r duas vezes.', [_bag('lendaria'), 'T2', xp(2500)]),
    (4, 'netherita', 'Forja de Netherita', 'minecraft:netherite_block',
     [item('minecraft:netherite_block', 2), item('create:netherite_backtank')],
     ['Netherita só sai do misturador superaquecido, e sai devagar. Dois blocos é um ano de trabalho para um ferreiro comum.'],
     'Junte &62 Blocos de Netherita&r e um &6Tanque de Netherita&r.', [_bag('lendaria'), xp(2500)]),
    (5, 'dragoes', 'Matador de Dragões', 'iceandfire:dragonsteel_fire_ingot',
     [kill('iceandfire:fire_dragon'), kill('iceandfire:ice_dragon'), kill('iceandfire:lightning_dragon')],
     ['Fogo, gelo e raio. Os três dragões nunca dividem o mesmo céu, e cada um acha que é o único que importa.'],
     'Derrote um dragão de &cfogo&r, um de &bgelo&r e um de &eraio&r.', [_bag('lendaria'), _bag('epica'), 'T3', xp(4000)]),
    (5, 'terrasteel', 'Terra Viva', 'botania:terrasteel_block',
     [item('botania:terrasteel_block', 4), item('botania:gaia_ingot', 2)],
     ['O terrasteel é mana e metal fundidos sob o céu. Um bloco já é raro; quatro é um jardim inteiro dedicado a isso.'],
     'Junte &64 Blocos de Terrasteel&r e &62 Lingotes de Gaia&r.', [_bag('lendaria'), 'T2', xp(4000)]),
    (6, 'cataclismo', 'Sobrevivente do Cataclismo', 'cataclysm:ignitium_ingot',
     [kill(f'cataclysm:{b}') for b in ('ignis', 'netherite_monstrosity', 'the_harbinger', 'the_leviathan',
                                        'ancient_remnant', 'maledictus', 'scylla')],
     ['Sete titãs dormiam sob o mundo. A companhia acordou todos, um por um, e saiu viva de cada quarto.'],
     'Derrote os sete titãs: &6Ignis, Monstruosidade de Netherita, Arauto, Leviatã, Remanescente Antigo, Maledictus&r e &6Scylla&r.',
     [_bag('mitica'), give(f'{H}:respec_tome'), 'T3', xp(6000)]),
    (6, 'arsenal', 'Arsenal Lendário', 'irons_spellbooks:legendary_ink',
     [item('irons_spellbooks:legendary_ink', 8), item('cataclysm:ignitium_block'), item('cataclysm:cursium_block')],
     ['Tinta lendária é escrita com o que sobra de uma lenda. Oito frascos é muita lenda.'],
     'Junte &68 Tintas Lendárias&r, um &6Bloco de Ignitium&r e um &6Bloco de Cursium&r.', [_bag('lendaria'), _bag('lendaria'), xp(6000)]),
    (7, 'fim', 'O Fim, Outra Vez', 'minecraft:dragon_egg',
     [kill('minecraft:ender_dragon', 3), item('minecraft:dragon_egg')],
     ['O dragão do End renasce quando chamado. A companhia chamou três vezes, só para ter certeza.'],
     'Derrote o &5Dragão do End&r três vezes e guarde o &5Ovo do Dragão&r.', [_bag('mitica'), 'T3', xp(8000)]),
    (8, 'ausentes', 'Os Grandes Ausentes', 'minecraft:crying_obsidian',
     [kill(f'bosses_of_mass_destruction:{b}') for b in ('lich', 'gauntlet', 'void_blossom', 'obsidilith')],
     ['Quatro guardiões que ninguém mandou vigiar nada, e que ninguém conseguiu tirar do lugar. Até agora.'],
     'Derrote o &bLich Noturno&r, a &cManopla do Nether&r, a &5Flor do Vazio&r e o &8Obsidilith&r.',
     [_bag('mitica'), _bag('mitica'), 'T5', xp(12000)]),
    (8, 'reliquias', 'Relíquias Impossíveis', 'minecraft:beacon',
     [item('minecraft:beacon', 2), item('minecraft:conduit'), item('minecraft:enchanted_golden_apple', 2),
      item('minecraft:totem_of_undying', 3)],
     ['Coisas que o mundo não deixa fazer duas vezes. A companhia fez duas vezes, e guardou.'],
     'Junte &62 Faróis&r, um &6Conduíte&r, &62 Maçãs Douradas Encantadas&r e &63 Totens da Imortalidade&r.',
     [_bag('mitica'), 'T3', xp(10000)]),
]

# easy row (above the gate line): small feats, common rewards, no talent points
EASY = [
    (1, 'pescador', 'O Pescador Paciente', 'minecraft:cod', [item('minecraft:cod', 16), item('minecraft:salmon', 16)],
     ['Nem toda vitória é com espada. Algumas são com linha, isca e uma tarde inteira à beira do rio.'],
     'Pesque &616 bacalhaus&r e &616 salmões&r.', [_bag('comum'), xp(150)]),
    (1, 'mortos_vivos', 'Noite de Vigília', 'minecraft:rotten_flesh', [kill('minecraft:zombie', 30), kill('minecraft:skeleton', 20)],
     ['Toda noite eles voltam. Toda noite alguém precisa ficar acordado.'],
     'Derrote &630 zumbis&r e &620 esqueletos&r.', [_bag('comum'), xp(200)]),
    (2, 'horta', 'A Horta da Companhia', 'farmersdelight:cabbage',
     [item(f'farmersdelight:{c}', 32) for c in ('cabbage', 'tomato', 'onion', 'rice')],
     ['Exército de barriga vazia não marcha. Uma horta de verdade alimenta a companhia por semanas.'],
     'Colha &632 repolhos, tomates, cebolas e arroz&r.', [_bag('incomum'), xp(300)]),
    (2, 'aranhas', 'Teias e Mais Teias', 'minecraft:spider_eye', [kill('minecraft:spider', 25), item('minecraft:amethyst_shard', 16)],
     ['Nas cavernas de ametista as aranhas fazem ninho. Os cristais brilham bonito mesmo assim.'],
     'Derrote &625 aranhas&r e junte &616 fragmentos de ametista&r.', [_bag('comum'), _bag('comum'), xp(300)]),
    (3, 'perolas', 'Olhos do Vazio', 'minecraft:ender_pearl', [item('minecraft:ender_pearl', 16)],
     ['Os andarilhos do vazio guardam pérolas no peito. Dezesseis pérolas é muita gente alta irritada.'],
     'Junte &616 pérolas de Ender&r.', [_bag('incomum'), xp(400)]),
    (3, 'creepers', 'Silêncio Antes do Estouro', 'minecraft:gunpowder', [kill('minecraft:creeper', 25)],
     ['O som é sempre o mesmo, e sempre tarde demais. Aprenda a ouvir antes.'],
     'Derrote &625 creepers&r.', [_bag('incomum'), xp(400)]),
    (4, 'blazes', 'Varas de Fogo', 'minecraft:blaze_rod', [item('minecraft:blaze_rod', 16), item('minecraft:magma_cream', 8)],
     ['Na fortaleza do Nether o fogo tem corpo e o corpo tem ossos de chama.'],
     'Junte &616 varas de blaze&r e &68 cremes de magma&r.', [_bag('incomum'), _bag('comum'), xp(600)]),
    (4, 'wither_esqueletos', 'Crânios Negros', 'minecraft:wither_skeleton_skull', [kill('minecraft:wither_skeleton', 30)],
     ['Os esqueletos negros guardam as fortalezas e, às vezes, a própria cabeça.'],
     'Derrote &630 esqueletos wither&r.', [_bag('rara'), xp(600)]),
    (5, 'lagrimas', 'Lágrimas no Fogo', 'minecraft:ghast_tear', [item('minecraft:ghast_tear', 8)],
     ['Os ghasts choram quando morrem. Quem os derruba aprende a pegar as lágrimas antes que caiam na lava.'],
     'Junte &68 lágrimas de ghast&r.', [_bag('rara'), xp(800)]),
    (5, 'saqueadores', 'Fim da Patrulha', 'minecraft:crossbow', [kill('minecraft:pillager', 20), kill('minecraft:evoker', 2)],
     ['As patrulhas dos saqueadores andam armadas e em bando. Quebre a patrulha e o bando se desfaz.'],
     'Derrote &620 saqueadores&r e &62 evocadores&r.', [_bag('rara'), xp(800)]),
    (6, 'oceano', 'Pedras do Mar', 'minecraft:prismarine_shard', [item('minecraft:prismarine_shard', 64), kill('minecraft:drowned', 20)],
     ['Os templos do mar são feitos de uma pedra que só os guardiões sabem cortar. Ou sabiam.'],
     'Junte &664 fragmentos de prismarinho&r e derrote &620 afogados&r.', [_bag('rara'), _bag('incomum'), xp(1000)]),
    (7, 'cidades_end', 'Cascas do Fim', 'minecraft:shulker_shell', [item('minecraft:shulker_shell', 8), item('minecraft:chorus_fruit', 32)],
     ['As cidades do End flutuam em silêncio. Os shulkers não são silenciosos com quem chega perto.'],
     'Junte &68 cascas de shulker&r e &632 frutas do coro&r.', [_bag('epica'), xp(1500)]),
    (8, 'cristais', 'Cristais de Reserva', 'minecraft:end_crystal', [item('minecraft:end_crystal', 4)],
     ['Quem já invocou um dragão sabe: sempre bom ter quatro cristais guardados, só por precaução.'],
     'Faça &64 cristais do End&r.', [_bag('epica'), xp(2000)]),
]

exec(open(os.path.join(HERE, 'gen_challenges_more.py'), encoding='utf8').read())   # FOLLOW: chains growing from each challenge


# the centre of each section: one great feat, harder than everything around it. (tier, title, icon, tasks, lore, goal, rewards)
_TITANS = ('ignis', 'netherite_monstrosity', 'the_harbinger', 'the_leviathan', 'ancient_remnant', 'maledictus', 'scylla')
MAIN = [
    (1, 'A Primeira Lenda', 'minecraft:iron_sword',
     [kill('minecraft:zombie', 150), kill('minecraft:skeleton', 100), kill('minecraft:spider', 50), kill('minecraft:creeper', 50),
      kill('dwarfs_tyranny:skeleton_dwarf_king', 3)],
     ['Toda companhia começa igual: gente demais com medo do escuro. Lenda é quem atravessa o escuro tantas vezes que ele passa a ter medo.'],
     'Derrote &6150 zumbis&r, &6100 esqueletos&r, &650 aranhas&r, &650 creepers&r e &63 Reis Anões Esqueletos&r.',
     [_bag('epica'), 'T2', xp(1500)]),
    (2, 'Senhor da Noite e da Engrenagem', 'create:precision_mechanism',
     [kill('vampirism:vampire', 80), kill('vampirism:advanced_vampire', 15), item('create:precision_mechanism', 64)],
     ['De dia a oficina não para. De noite a caçada não para. Alguém nesta companhia esqueceu de dormir.'],
     'Derrote &680 vampiros&r e &615 vampiros avançados&r, e junte &664 Mecanismos de Precisão&r.',
     [_bag('epica'), _bag('rara'), 'T2', xp(2500)]),
    (3, 'Salão dos Colossos', 'iceandfire:troll_tusk',
     [kill('mowziesmobs:ferrous_wroughtnaut', 5), kill('iceandfire:troll', 30), item(f'{H}:yeti_heart', 2), item(f'{H}:orchid_queen_heart', 2)],
     ['Um colosso derrubado é uma história. Um salão cheio deles é um aviso para os próximos.'],
     'Derrote o &6Colosso Ferroso&r cinco vezes e &630 trolls&r, e guarde &62 corações de Skor&r e &62 da Rainha das Orquídeas&r.',
     [_bag('lendaria'), 'T3', xp(3500)]),
    (4, 'Senhor do Inferno', 'minecraft:nether_star',
     [kill('minecraft:wither', 5), kill('asterion:minotaur', 3), kill('minecraft:wither_skeleton', 100), item('minecraft:netherite_block', 4)],
     ['O Nether não tem rei. Tem só quem ainda não foi derrubado, e essa lista ficou curta.'],
     'Derrote o &8Wither&r cinco vezes, o &6Minotauro&r três vezes e &6100 esqueletos wither&r, e junte &64 Blocos de Netherita&r.',
     [_bag('lendaria'), _bag('lendaria'), 'T3', xp(5000)]),
    (5, 'Céu Sem Dragões', 'iceandfire:dragonsteel_fire_ingot',
     [kill('iceandfire:fire_dragon', 3), kill('iceandfire:ice_dragon', 3), kill('iceandfire:lightning_dragon', 3),
      item('botania:terrasteel_block', 8)],
     ['Houve um tempo em que se olhava para cima com medo. A companhia resolveu isso do jeito mais trabalhoso.'],
     'Derrote &63 dragões de cada sopro&r (&cfogo&r, &bgelo&r e &eraio&r) e junte &68 Blocos de Terrasteel&r.',
     [_bag('mitica'), 'T4', xp(7000)]),
    (6, 'O Segundo Cataclismo', 'cataclysm:ignitium_ingot',
     [kill(f'cataclysm:{b}', 2) for b in _TITANS],
     ['Da primeira vez podia ter sido sorte. Os titãs também pensaram assim, e voltaram para conferir.'],
     'Derrote &6cada um dos sete titãs duas vezes&r: Ignis, Monstruosidade de Netherita, Arauto, Leviatã, Remanescente Antigo, Maledictus e Scylla.',
     [_bag('mitica'), _bag('lendaria'), 'T4', xp(10000)]),
    (7, 'Dono do Fim', 'minecraft:dragon_head',
     [kill('minecraft:ender_dragon', 6), kill('minecraft:shulker', 50), kill('minecraft:enderman', 200)],
     ['O End era o lugar onde as coisas acabavam. Agora é só mais um quintal da companhia.'],
     'Derrote o &5Dragão do End&r seis vezes, &650 shulkers&r e &6200 andarilhos do vazio&r.',
     [_bag('mitica'), _bag('mitica'), 'T4', xp(12000)]),
    (8, 'Além da Vitória', 'minecraft:nether_star',
     [kill(f'bosses_of_mass_destruction:{b}', 3) for b in ('lich', 'gauntlet', 'void_blossom', 'obsidilith')] + [item('minecraft:beacon', 4)],
     ['A jornada tinha um fim. A companhia chegou nele, olhou em volta e decidiu continuar.'],
     'Derrote o &bLich Noturno&r, a &cManopla do Nether&r, a &5Flor do Vazio&r e o &8Obsidilith&r, &6três vezes cada&r, e junte &64 Faróis&r.',
     [_bag('mitica'), _bag('mitica'), _bag('mitica'), give(f'{H}:respec_tome'), 'T6', xp(20000)]),
]

_LINES = []


def _line(x1, y1, x2, y2):
    """A drawn guide line (a picture, not a dependency: no challenge waits for another). Horizontal or vertical only."""
    _LINES.append({"x": float((x1 + x2) / 2), "y": float((y1 + y2) / 2), "width": float(max(abs(x2 - x1), 0.07)),
                   "height": float(max(abs(y2 - y1), 0.07)), "rotation": 0.0, "image": "minecraft:textures/block/light_gray_concrete.png",
                   "alpha": 90, "order": -10, "hover": [], "click": "", "dev": False, "corner": False})


def _chain(parent, x, y, direction, label, shape, size):
    """Places FOLLOW[parent] in a straight line away from the centre row (direction +1 = down, -1 = up)."""
    n = 0
    for k, (key, title, icon, tasks, lore, goal, rw) in enumerate(FOLLOW.get(parent, [])):
        rewards = [_talent(int(r[1:]), key) if isinstance(r, str) else r for r in rw]
        _ch.q(key, title, x, y + direction * 2.0 * (k + 1), tasks,
              [f'&7{l}' for l in lore] + ['', f'{label}:&r {goal}'], rewards,
              shape=shape, size=size, icon=icon, subtitle=label)
        _ch.quests[-1]['optional'] = True
        n = k + 1
    _line(x, direction * 1.15, x, y + direction * 2.0 * n)

_ch = Chapter('desafios', '&6Desafios', 'minecraft:nether_star', 'Feitos difíceis para quem quer mais: nada aqui é obrigatório')
_ch.q('sobre', 'Desafios', -3.0, 0, [check()],
      ['&7A campanha leva a companhia até a Forja de Corações. Os desafios são outra coisa: feitos que ninguém pede, que dão trabalho',
       '&7de verdade e que pagam como trabalho de verdade. Bolsas raras e acima, brasas de talento, às vezes um Tomo do Esquecimento.',
       '', '&7Na linha do meio, o &dgrande feito&7 de cada seção: o mais duro dela. Abaixo, os &6desafios&7. Acima, os &adesafios simples&7.',
       '&7Todos estão abertos desde o primeiro dia e nenhum espera por outro: comece por onde quiser, o que for feito antes conta.',
       '&7Cada seção foi pensada para uma altura da jornada, da esquerda para a direita. Nenhum desafio é exigido para avançar.'],
      [xp(50)], shape='square', size=2.0, icon='minecraft:nether_star')
_x = 0.0
_line(-3.0, 0, 5.6 * 7, 0)
for _t in range(1, 9):
    _row = [c for c in CHALLENGES if c[0] == _t]
    _mt, _mtitle, _micon, _mtasks, _mlore, _mgoal, _mrw = MAIN[_t - 1]
    _ch.q(f'main{_t}', _mtitle, _x, 0, _mtasks,
          [f'&7{l}' for l in _mlore] + ['', f'&dGrande feito:&r {_mgoal}', '', f'&8Seção pensada para o {COLOR[_t]}Tier {ROM[_t]}&8.'],
          [_talent(int(r[1:]), f'main{_t}') if isinstance(r, str) else r for r in _mrw], shape='hexagon', size=1.6,
          icon=_micon, subtitle=f'&dGrande feito &8· {COLOR[_t]}Tier {ROM[_t]}')
    _ch.quests[-1]['optional'] = True
    _n = len(_row)
    for _i, (_tt, _k, _title, _icon, _tasks, _lore, _goal, _rw) in enumerate(_row):
        _rewards = [_talent(int(r[1:]), _k) if isinstance(r, str) else r for r in _rw]
        _y = 2.3
        _ch.q(_k, _title, _x + (_i - (_n - 1) / 2) * 1.7, _y, _tasks, [f'&7{l}' for l in _lore] + ['', f'&6Desafio:&r {_goal}'], _rewards,
              shape='octagon', size=1.25, icon=_icon, subtitle='&6Desafio')
        _ch.quests[-1]['optional'] = True
        _chain(_k, _x + (_i - (_n - 1) / 2) * 1.7, _y, +1, '&6Desafio', 'octagon', 1.1)
    _erow = [c for c in EASY if c[0] == _t]
    for _i, (_tt, _k, _title, _icon, _tasks, _lore, _goal, _rw) in enumerate(_erow):
        _ch.q(_k, _title, _x + (_i - (len(_erow) - 1) / 2) * 1.7, -2.3, _tasks,
              [f'&7{l}' for l in _lore] + ['', f'&aDesafio simples:&r {_goal}'], list(_rw),
              shape='circle', size=1.0, icon=_icon, subtitle='&aDesafio simples')
        _ch.quests[-1]['optional'] = True
        _chain(_k, _x + (_i - (len(_erow) - 1) / 2) * 1.7, -2.3, -1, '&aDesafio simples', 'circle', 0.9)
    # the bracket that ties a section together: a stem from the centre, a bar across the columns
    for _d, _m in ((+1, _n), (-1, len(_erow))):
        if _m:
            _line(_x, 0, _x, _d * 1.15)
            _line(_x - (_m - 1) / 2 * 1.7, _d * 1.15, _x + (_m - 1) / 2 * 1.7, _d * 1.15)
    _x += 5.6
_ch.images = _LINES
