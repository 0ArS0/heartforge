"""Race data for the Heartforge balance datapack (resourcepacks/balance/data):

 - every race gets one "Assinatura do Heartforge" (signature) power: comamigos_balance:sig_<race>; the mechanics live in
   Signatures.java. Active ones (key G, "Habilidade da Raça") end in _g.
 - the three dragon races are taken out of the race layer (they need Dragon Survival, which is not in the pack).
 - races and powers written in English inside their JSON are overridden with Portuguese text.
Writes origin overrides (adding the signature to each race, keeping earlier Heartforge overrides), the signature
power files, translated power files, the race layer override and sig_lang.json (Ajustes pack lang for name keys).
usage: python gen_races.py
"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import json, os, zipfile
from lore_texts import LORE, G_CONDITIONS

HERE = os.path.dirname(os.path.abspath(__file__))
BAL = os.path.join(HERE, 'src/main/resources/resourcepacks/balance/data')
M = (HF_INSTANCE + 'mods/')
JARS = {'neoorigins': zipfile.ZipFile(M + 'neoorigins-2.2.38-1.21.1.jar'),
        'origins_fantasy': zipfile.ZipFile(M + 'Origins-Fantasy-1.21.1-NeoOrigins-1.1.3.jar')}


def read(ns, rel):
    p = os.path.join(BAL, ns, rel)
    if os.path.exists(p):
        return json.load(open(p, encoding='utf8'))
    return json.loads(JARS[ns].read(f'data/{ns}/{rel}').decode('utf8'))


def write(ns, rel, obj):
    p = os.path.join(BAL, ns, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf8'), indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- signatures: race -> (key suffix, name, description)
# "(G)" in the text = active, used with the race ability key. Numbers here must match Signatures.java.
SIG = {
    'neoorigins:human': ('', 'Versatilidade Humana', 'Humanos aprendem de tudo um pouco: +1 ponto de talento nos Tiers I, IV e VII, e talentos fora do foco da classe rendem 60% em vez de 40%.'),
    'neoorigins:merling': ('_g', 'Bolha das Marés', '(G) Você e os aliados a até 8 blocos ganham Respiração Aquática e Graça do Golfinho por 45 s. Recarga de 90 s.'),
    'neoorigins:avian': ('_g', 'Olhos de Águia', '(G) Toda criatura hostil a até 48 blocos brilha por 10 s, até através das paredes. Recarga de 30 s.'),
    'neoorigins:blazeling': ('_g', 'Fornalha Viva', '(G, segurar) O fogo do seu corpo funde o item da mão secundária, um por segundo, como uma fornalha, à custa de fome.'),
    'neoorigins:elytrian': ('_g', 'Batida de Asas', '(G, planando) Um impulso forte das asas, como um foguete, sem precisar de fogos. Gasta fome. Recarga de 5 s.'),
    'neoorigins:enderian': ('_g', 'Bolso do Vazio', '(G) Abre o seu baú do Ender em qualquer lugar.'),
    'neoorigins:arachnid': ('', 'Sentido Aracnídeo', 'Quando uma criatura começa a te caçar a até 20 blocos, ela brilha por 4 s e um arrepio te avisa. Teia: seus golpes corpo a corpo têm 15% de chance de enredar o alvo (Lentidão IV por 2 s).'),
    'neoorigins:shulk': ('', 'Fuga da Concha', 'Ao cair abaixo de 30% da vida, você se teleporta para longe do perigo (até 8 blocos) e ganha Resistência II por 3 s. Recarga de 60 s.'),
    'neoorigins:phantom': ('_g', 'Véu da Noite', '(G, só à noite) Você some na escuridão: fica invisível e as criaturas te perdem de vista por 6 s. Recarga de 45 s.'),
    'neoorigins:feline': ('', 'Passos de Veludo', 'Agachado, você não é percebido por criaturas a mais de 4 blocos.'),
    'origins_fantasy:dwarf': ('_g', 'Faro de Veios', '(G) Você sente a pedra: por 10 s, os veios a até 10 blocos brilham através da rocha, cada minério com a sua cor (diamante em ciano, ouro em amarelo, redstone em vermelho, esmeralda em verde, veios estranhos em violeta). Só você enxerga esse brilho. Recarga de 20 s.'),
    'neoorigins:golem': ('_g', 'Remendo de Ferro', '(G) Funde um lingote de ferro do inventário ao corpo e recupera 3 corações. Recarga de 4 s.'),
    'origins_fantasy:fae': ('_g', 'Pó de Fada', '(G) Você e os aliados a até 8 blocos ganham Regeneração II por 5 s e Queda Lenta por 10 s; as plantações em volta crescem. Recarga de 60 s.'),
    'neoorigins:caveborn': ('', 'Garimpo', 'Quebrar pedra, ardósia ou rocha profunda tem 3% de chance de revelar uma pepita de cobre, ferro ou ouro.'),
    'origins_fantasy:goblin': ('', 'Mão Leve', 'Criaturas que você mata têm 20% de chance de soltar um item a mais. Facada nas Costas: golpes dados pelas costas de uma criatura causam +40% de dano.'),
    'neoorigins:sylvan': ('', 'Raízes Vivas', 'Parado sobre grama, terra ou musgo por 3 s, você cria raízes e recupera 1 coração a cada 4 s.'),
    'origins_fantasy:elf': ('', 'Olho Élfico', 'Flechas disparadas com o arco totalmente puxado voam retas por 1 s, sem cair, e causam +25% de dano em alvos a mais de 15 blocos.'),
    'origins_fantasy:fiend': ('_g', 'Pacto Infernal', '(G) Você paga 3 corações em sangue e ganha Força II e Velocidade I por 20 s. Recarga de 120 s.'),
    'neoorigins:revenant': ('', 'Fome de Almas', 'Cada criatura que você mata te devolve 1 coração e um pouco de fome. Rancor: quem te fere fica marcado por 15 s (brilha) e leva 20% mais dano dos seus golpes.'),
    'neoorigins:tiny': ('', 'Esconderijo', 'Agachado e parado por 2 s, você é tão pequeno que as criaturas te perdem de vista.'),
    'origins_fantasy:troll': ('_g', 'Sangue de Troll', 'Pedregulho: arranca um naco do chão e o arremessa; quem levar a pedrada sofre um golpe pesado e fica lento, e os estilhaços ferem quem estiver a até 2,5 blocos. Recarga de 15 s; gasta fome; precisa dos pés no chão. Regeneração: sem tomar dano por 5 s, você regenera 1 coração a cada 3 s, mas a carne nova consome fome; o fogo corta a regeneração por 10 s. Pele de Pedra: ao cair abaixo de 30% da vida, a pele endurece por 5 s (Resistência III e nada te empurra, mas Lentidão III). Recarga de 90 s. Veneno e Murchar passam pelo seu sangue na metade do tempo.'),
    'neoorigins:abyssal': ('', 'Pressão Abissal', 'Seus golpes debaixo d\'água esmagam o alvo com a pressão do fundo: Lentidão II e Fraqueza por 3 s.'),
    'origins_fantasy:lich': ('_g', 'Armadura de Ossos', '(G) Consome 4 ossos e ergue 4 placas de osso que orbitam o seu corpo: cada placa anula um golpe por completo e se estilhaça, ferindo o atacante (2 de dano e Lentidão). Duram 30 s ou até acabarem. Recarga de 60 s. Colheita de Ossos: mortos-vivos que você mata têm 50% de chance de soltar um osso a mais.'),
    'neoorigins:voidwalker': ('_g', 'Âncora do Vazio', '(G) O primeiro toque marca o lugar onde você está; o segundo (até 60 s depois, a até 64 blocos) te puxa de volta para ele. Recarga de 30 s.'),
    'origins_fantasy:ogre': ('_g', 'Brutamontes', '(G) Arremesso: agarra a criatura que você olha (até 4 blocos) e a arremessa longe; quem ela atingir no caminho leva 4 de dano e é derrubado, e ela se esborracha ao cair. Recarga de 12 s; gasta fome; não funciona em grandes chefes nem em criaturas com mais de 40 de vida. Além disso, carne crua ou podre nunca te dá Fome: estômago de ogro.'),
    'neoorigins:stoneguard': ('_g', 'Baluarte', '(G) Os aliados a até 6 blocos ganham Resistência I por 8 s; você ganha Resistência II, mas fica lento. Recarga de 40 s.'),
    'origins_fantasy:orc': ('_g', 'Grito de Guerra', '(G) Os aliados a até 10 blocos ganham Força I por 10 s e as criaturas hostis a até 8 blocos ficam com Fraqueza por 6 s. Recarga de 60 s.'),
    'origins_fantasy:hag': ('_g', 'Bruxaria', '(G) Mau-Olhado: amaldiçoa a criatura que você olha (até 16 blocos); por 10 s ela fica lenta e fraca e sofre 25% mais dano de todos. Recarga de 35 s. Além disso, as poções que você bebe duram 50% mais e respingam nos aliados a até 4 blocos (com metade da duração), e as bruxas te reconhecem como irmã e não te atacam.'),
    'neoorigins:verdant': ('', 'Colheita Abençoada', 'Colher uma plantação madura a replanta sozinha e tem 30% de chance de render colheita extra.'),
    'neoorigins:umbral': ('', 'Golpe das Sombras', 'O primeiro golpe dado da escuridão (luz 4 ou menos) causa +60% de dano. Recarga de 8 s.'),
    'neoorigins:inchling': ('_g', 'Carona', '(G, olhando uma criatura ou aliado a até 3 blocos) Você sobe nas costas dela. Agache para descer. Não funciona em grandes chefes.'),
    'neoorigins:sporeling': ('', 'Simbiose', 'Comer cogumelos ou pratos de cogumelo dá Regeneração II por 8 s. Nuvem de Esporos: ao levar um golpe corpo a corpo, você solta esporos que envenenam (Veneno I por 4 s) e enjoam quem estiver a até 3 blocos. Recarga de 10 s.'),
    'neoorigins:frostborn': ('', 'Toque Gélido', 'Seus golpes congelam o alvo aos poucos, como a neve fofa. As raças de fogo sofrem o dobro com isso.'),
    'neoorigins:strider': ('', 'Banho Quente', 'Mergulhado na lava, você se alimenta do calor: recupera 1 de fome a cada 2 s.'),
    'neoorigins:siren': ('_g', 'Canto Hipnótico', '(G) As criaturas a até 10 blocos param de atacar e ficam em transe por 6 s. Recarga de 60 s.'),
    'neoorigins:piglin': ('_g', 'Escambo', '(G) Troca 1 lingote de ouro do inventário por um item da troca dos piglins, na hora. Recarga de 3 s.'),
    'neoorigins:hiveling': ('_g', 'Enxame', '(G) Solta 3 abelhas furiosas contra a criatura que você está olhando; elas se dispersam em 20 s. Recarga de 60 s.'),
    'neoorigins:cinderborn': ('', 'Renascer das Cinzas', 'Ao morrer, você explode em chamas (ferindo quem estiver perto) e renasce das cinzas com 6 corações. Recarga de 15 min.'),
    'neoorigins:sculkborn': ('', 'Catalisador', 'As criaturas que você mata soltam 50% mais experiência. Eco Sombrio: agachado e parado por 2 s, você sente as vibrações, e as criaturas hostis que se mexem a até 16 blocos brilham.'),
    'neoorigins:enderite': ('', 'Domínio do End', 'No End você está em casa: +25% de dano e Regeneração I. Em qualquer lugar, flechas e projéteis têm 25% de chance de errar, porque você pisca alguns blocos para o lado, como um enderman. E os endermen não se irritam com o seu olhar.'),
    'neoorigins:necromancer': ('', 'Aura Necrótica', 'Mortos-vivos hostis te ignoram, a menos que você os ataque.'),
    'neoorigins:gorgon': ('', 'Olhar Fixo', 'As criaturas que estão te mirando a até 12 blocos ficam lentas, presas ao seu olhar. Quem te encarar por 5 s seguidos vira pedra por 2 s e não consegue se mexer. Não funciona em grandes chefes.'),
    'neoorigins:kraken': ('', 'Agarrar', 'Seus golpes debaixo d\'água puxam o alvo para perto de você.'),
    'neoorigins:warden': ('', 'Fúria Ancestral', 'Cada dano que você recebe enche a sua raiva (barra Raiva). Cheia, o próximo golpe causa o dobro de dano e cega o alvo com Escuridão.'),
    'neoorigins:dwarf': ('', 'Ferramentas de Herança', 'As suas ferramentas e armas têm 50% de chance de não perder durabilidade. Filho da Mina: no subsolo (abaixo da altura 50 e sem céu à vista), você ganha Pressa I.'),
    'neoorigins:breeze': ('', 'Rajada de Retorno', 'Ao levar um golpe corpo a corpo, 25% de chance de uma rajada arremessar o atacante para longe.'),
    'neoorigins:monster_tamer': ('', 'Vínculo Animal', 'Seus animais domesticados (lobos, gatos, cavalos...) a até 16 blocos ganham Força I e Resistência I.'),
    'neoorigins:vampire': ('', 'Sede Noturna', 'À noite, os seus golpes te curam em 10% do dano causado e matar uma criatura viva te sacia (2 de fome). Forma de Névoa: à noite, ao cair abaixo de 30% da vida, você vira névoa por 3 s (Invisibilidade e Velocidade II, e as criaturas te perdem de vista). Recarga de 90 s.'),
    'neoorigins:earth_mage': ('', 'Tremor', 'Cair de 4 blocos ou mais solta uma onda de choque que fere os inimigos a até 4 blocos.'),
    'neoorigins:water_mage': ('', 'Maré Arcana', "Na água ou na chuva, a sua mana se regenera 50% mais rápido. Corpo d'Água: quando você pega fogo, ele se apaga na hora numa nuvem de vapor (recarga de 20 s). Seus golpes encharcam: criaturas de fogo (blazes, cubos de magma...) levam 50% mais dano de você."),
    'neoorigins:fire_mage': ('', 'Mãos em Brasa', 'Seus golpes corpo a corpo põem fogo no alvo por 3 s. A cada 3 golpes num alvo que já está em chamas, o fogo explode numa labareda: 3 de dano de fogo em quem estiver a até 2,5 blocos dele. Perto do fogo (fogo, lava ou fogueira a até 4 blocos), a sua mana se regenera 50% mais rápido.'),
    'neoorigins:air_mage': ('_g', 'Passo no Vento', '(G, no ar) Um segundo pulo sobre o próprio vento. Recarga de 2 s.'),
    'neoorigins:gravity_mage': ('_g', 'Colapso', '(G) Puxa as criaturas a até 8 blocos para um ponto à sua frente. Recarga de 30 s.'),
    'neoorigins:darkness_mage': ('_g', 'Eclipse', '(G) Os inimigos a até 12 blocos ficam com Cegueira por 5 s. Recarga de 90 s.'),
    'neoorigins:wraith': ('', 'Toque Assombrado', 'Seus golpes gelam a alma do alvo: Lentidão I e Fraqueza I por 2 s. Visão das Almas: criaturas a até 12 blocos com menos de 30% da vida brilham. Forma Espectral: um golpe que te deixaria com menos de 3 corações te desfaz em névoa: 2 s sem tomar dano e invisível. Recarga de 120 s.'),
    'neoorigins:skeleton': ('', 'Recompor Ossos', 'Um golpe fatal consome 3 ossos do inventário e você se remonta com 4 corações. Recarga de 8 min.'),
    'neoorigins:slime': ('', 'Corpo Elástico', 'Flechas e projéteis têm 25% de chance de quicar no seu corpo sem te ferir.'),
    'neoorigins:asura': ('', 'Mil Braços', 'A cada 4 golpes seguidos, o próximo atinge todos os inimigos a até 3 blocos.'),
    'neoorigins:windwalker': ('', 'Correnteza', 'Correndo, você ganha +2% de velocidade por segundo, até +20%. Parar zera o embalo.'),
    'neoorigins:qi_cultivator': ('', 'Palma Interior', 'A cada 5 golpes, o próximo atordoa o alvo por 1 s.'),
    'neoorigins:golden_body': ('', 'Sino Interior', 'Levar 3 golpes em 5 s faz o corpo tocar como um sino: Absorção II por 6 s. Recarga de 30 s.'),
    'neoorigins:iron_monk': ('', 'Contragolpe', 'Agachado, você tem 30% de chance de devolver metade do dano recebido ao atacante.'),
    'neoorigins:sword_immortal': ('', 'Intenção da Espada', 'Cada criatura morta com espada aumenta o seu dano em +2% por 60 s, até +20%.'),
}
# ---------------------------------------------------------------- burdens: one creative weakness for races that had (almost) none
BURDEN = {
    'neoorigins:qi_cultivator': ('Desequilíbrio do Qi', 'Comida impura (carne crua ou podre, olho de aranha, peixe cru) perturba o Qi: Náusea e Fraqueza por 10 s.'),
    'neoorigins:arachnid': ('Exoesqueleto Seco', "Dentro d'água, o exoesqueleto pesa: Lentidão II."),
    'neoorigins:golden_body': ('Corpo Fechado', 'O corpo temperado se fecha também para a cura: toda cura que você recebe é 30% menor.'),
    'neoorigins:shulk': ('Concha Pesada', 'Correr mais de 5 s seguidos te esgota: a corrida para e você fica com Lentidão II por 2 s.'),
    'origins_fantasy:elf': ('Ouvido Sensível', 'Explosões a até 10 blocos te atordoam: Náusea e Lentidão II por 4 s.'),
    'origins_fantasy:goblin': ('Bolsos Furados', 'Ao levar dano, 5% de chance de deixar cair um item aleatório da mochila.'),
    'neoorigins:stoneguard': ('Peso da Rocha', 'Corpo de pedra cai pesado: +50% de dano de queda, e seus pulos mal passam de um bloco.'),
    'neoorigins:sword_immortal': ('Juramento da Espada', 'Sem uma espada na mão, os seus golpes corpo a corpo causam 30% menos dano.'),
    'neoorigins:dwarf': ('Vertigem', 'Acima da altura 120 o mundo gira: Náusea e Lentidão I.'),
    'neoorigins:enderian': ('Instável', 'Ao levar dano, 15% de chance de se teleportar sem querer para perto.'),
    'neoorigins:wraith': ('Etéreo', 'Mãos que atravessam as coisas não seguram escudos: você não consegue erguer um escudo.'),
    'neoorigins:slime': ('Corpo Gelatinoso', 'Fogo e lava derretem a sua gelatina: 50% mais dano.'),
    'neoorigins:voidwalker': ('Eco do Vazio', 'Os endermen sentem o vazio em você e atacam assim que te veem.'),
    'neoorigins:avian': ('Claustrofobia', 'Em lugares fechados, sem céu e com teto baixo, o ar falta: Lentidão I e Fraqueza I.'),
    'origins_fantasy:hag': ('Leite Azedo', 'O leite talha na sua boca: beber leite não tem efeito nenhum em você.'),
    'neoorigins:iron_monk': ('Voto Vegetariano', 'Quebrar o voto pesa: comer carne ou peixe causa Náusea e Fraqueza por 10 s.'),
    'neoorigins:inchling': ('Presa Fácil', 'Gatos, jaguatiricas e raposas veem em você uma presa e te caçam.'),
    'neoorigins:sylvan': ('Medo do Machado', 'Golpes de machado causam 50% mais dano em você.'),
    'neoorigins:umbral': ('Sombra Frágil', 'Perto de luz forte (tochas, lanternas: luz 12 ou mais), Fraqueza I.'),
    'neoorigins:verdant': ('Seiva Fria', 'Em lugares frios e nevados, a seiva engrossa: Lentidão I.'),
    'neoorigins:windwalker': ('Leve Demais', 'Seu corpo pesa tão pouco que você sofre 50% mais repulsão.'),
    'origins_fantasy:dwarf': ('Filho das Profundezas', 'Sob o sol, a céu aberto, Fraqueza I.'),
    'neoorigins:asura': ('Fúria Sem Alvo', 'Dois minutos sem acertar ninguém e a fúria se volta contra você: Lentidão I e Fraqueza I até voltar a lutar.'),
    'neoorigins:automaton': ('Ferrugem', 'Molhado por mais de 10 s, o chassi enferruja: -4 de armadura e Lentidão I até secar (10 s depois de sair da água).'),
    'neoorigins:breeze': ('Disperso', 'Explosões espalham o seu corpo de vento: o dobro de dano.'),
    'neoorigins:feline': ('Pelos Molhados', 'Na água ou na chuva, o pelo encharca: Lentidão I.'),
    'neoorigins:golem': ('Pesado Demais', 'Ferro não nada: na água você afunda e mal consegue subir.'),
    'neoorigins:gorgon': ('Sangue Frio', 'Em lugares frios e nevados, Lentidão I e Fraqueza I.'),
}

WARDEN_RAGE = {"type": "neoorigins:resource", "min": 0, "max": 100, "start_value": 0, "regen_rate": 0, "regen_interval": 20,
               "hud_render": {"label": "Raiva", "color": "#3FA8C8", "animated": "neoorigins:tinted", "tint_end": "#8FF0FF"},
               "name": {"text": "Raiva Ancestral"},
               "description": {"text": "Enche com cada dano recebido. Cheia, o próximo golpe causa o dobro e cega o alvo."}}

DRAGONS = ['neoorigins:cave_dragon', 'neoorigins:forest_dragon', 'neoorigins:sea_dragon']

# ---------------------------------------------------------------- translations
ORIGIN_PT = {   # origins written in English inside their JSON
    'neoorigins:windwalker': ('Andarilho do Vento', 'Mestre do qinggong, a arte da leveza: salta, desliza pelas paredes e corre com o vento.'),
    'neoorigins:qi_cultivator': ('Cultivador de Qi', 'Praticante das artes internas que canaliza o Qi em golpes de palma e cura pela meditação.'),
    'neoorigins:golden_body': ('Corpo Dourado', 'Mestre do qigong duro, as artes do Corpo de Ferro: uma armadura viva que devolve os golpes.'),
    'neoorigins:iron_monk': ('Monge de Ferro', 'Monge defensor: cada arte bebe de uma só reserva de vigor, e a guarda erguida é quase impenetrável.'),
    'neoorigins:sword_immortal': ('Imortal da Espada', 'Um imortal da espada: voa sobre a lâmina, lança energia cortante e faz chover espadas do céu.'),
    'neoorigins:asura': ('Asura', 'Um berserker de corpo frágil que fica mais rápido e mais forte quanto mais perto da morte.'),
    'origins_fantasy:dwarf': ('Anão das Profundezas', None),
}
NAME_KEYS_PT = {   # races whose name is a lang key
    'origins.neoorigins.avian.name': 'Aviano',
    'origins.neoorigins.shulk.name': 'Shulker',
}
POWER_PT = {
    'neoorigins:golden_bell_iron_shirt': ('Camisa de Ferro', 'A carne treinada desvia as lâminas: +8 de armadura.'),
    'origins_fantasy:aqua_spell_resist_iss': ('Vulnerabilidade a Feitiços Aquáticos', 'Você sofre muito mais dano de magias de água.'),
    'origins_fantasy:starting_gear_dwarf': ('Machado e Elmo de Herança', 'Você começa com o machado e o elmo herdados dos seus ancestrais.'),
    'origins_fantasy:day_blindness': ('Cegueira Diurna', 'Fica cego sob o sol se estiver sem capacete.'),
    'neoorigins:asura_frail_frame': ('Corpo Frágil', 'Seu corpo é quebradiço: -3 corações de vida máxima.'),
    'neoorigins:asura_bloodrage_1': ('Fúria de Sangue I', 'Abaixo de dois terços da vida, a fúria dá Força I e Velocidade I.'),
    'neoorigins:asura_bloodrage_2': ('Fúria de Sangue II', 'Abaixo de 40% da vida, a fúria se aprofunda: Força II e Velocidade II.'),
    'neoorigins:asura_bloodrage_3': ('Fúria de Sangue III', 'À beira da morte, com 25% da vida, você se torna um Asura: Força III e Velocidade III.'),
    'neoorigins:asura_unmovable': ('Ira Inabalável', 'À beira da morte, com 25% da vida, nada te move: 100% de resistência a repulsão.'),
    'neoorigins:asura_slam': ('Investida do Asura', 'Avança e martela o chão, arremessando para longe todos os inimigos em volta enquanto passa por eles.'),
    'neoorigins:asura_frenzy': ('Frenesi', 'Explode numa fúria de batalha: Força II, Velocidade II e Resistência I por 6 segundos.'),
    'neoorigins:asura_undying_rage': ('Fúria Imortal', 'Abaixo de 15% da vida, a fúria não deixa o corpo cair: Regeneração II e imunidade a fogo.'),
    'neoorigins:asura_blood_tithe': ('Dízimo de Sangue', 'Cada golpe acertado alimenta o fogo: drena um pouco de vida de cada inimigo atingido.'),
    'neoorigins:asura_wrath_eruption': ('Erupção da Ira', 'Liberta o Asura interior: uma onda de fúria pura explode em volta, ferindo e arremessando tudo por perto.'),
    'neoorigins:windwalker_featherfall': ('Queda de Folha', 'Você flutua como uma folha e nunca sofre dano de queda.'),
    'neoorigins:windwalker_lofty_leap': ('Salto Elevado', 'O vento ergue cada passo: você pula mais alto que qualquer guerreiro preso ao chão.'),
    'neoorigins:windwalker_cloud_steps': ('Passos nas Nuvens', 'Pule no ar para pisar no próprio ar, até duas vezes antes de tocar o chão. Mantém o embalo.'),
    'neoorigins:windwalker_wall_grace': ('Graça da Andorinha', 'Agarra e escala paredes como uma andorinha num penhasco.'),
    'neoorigins:windwalker_gale_dash': ('Investida da Ventania', 'Dispara para frente numa rajada de vento. Mire para cima para saltar no ar.'),
    'neoorigins:windwalker_swift_current': ('Corrente Ligeira', 'Você se move com a leveza do vento, sempre um passo mais rápido.'),
    'neoorigins:windwalker_typhoon': ('Tufão Rasga-Céus', 'Pisa forte e chama um ciclone rugindo que puxa os inimigos, os golpeia e os lança ao céu.'),
    'neoorigins:windwalker_sky_dancer': ('Dançarino do Céu', 'Abre as vestes ao vento e plana livremente, como se tivesse asas.'),
    'neoorigins:windwalker_riding_wind': ('Montado no Vento', 'Mestre da leveza enfim: pisa no próprio céu e voa para onde quiser.'),
    'neoorigins:windwalker_eye_of_storm': ('Olho da Tempestade', 'Chama um ciclone muito maior que o Tufão: um vórtice imenso que puxa, golpeia e lança tudo ao céu.'),
    'neoorigins:qi_resource': ('Qi', 'Sua energia interior. Gasta nas artes de palma e recuperada devagar, ou depressa meditando.'),
    'neoorigins:qi_meditation_charge': ('Meditação', 'Agache e fique imóvel para juntar Qi muito mais rápido do que ele volta sozinho.'),
    'neoorigins:qi_meditation_heal': ('Calma Interior', 'Enquanto medita (agachado), o Qi que circula cura as suas feridas.'),
    'neoorigins:qi_vibrating_palm': ('Palma Vibrante', 'Lança um raio de Qi comprimido que atinge à distância. Custa 25 de Qi.'),
    'neoorigins:qi_hardened': ('Qi Endurecido', 'Inunda o corpo de Qi para endurecê-lo: Resistência II por 6 segundos. Custa 30 de Qi.'),
    'neoorigins:qi_dantian_expansion': ('Expansão do Dantian', 'Seu núcleo interior se alargou: o Qi circula e se recupera mesmo enquanto você se move e luta.'),
    'neoorigins:qi_core_pressure': ('Pressão do Núcleo', 'Com o Qi profundo, cada palma pesa mais: +30% de dano enquanto o núcleo estiver pelo menos pela metade.'),
    'neoorigins:qi_flying_sword': ('Espada Voadora de Qi', 'Condensa o Qi numa lâmina de energia pura e a lança: um raio rápido que explode no impacto. Custa 40 de Qi.'),
    'neoorigins:golden_bell_rooted': ('Postura Enraizada', 'Você fica firme como uma montanha e é difícil de empurrar.'),
    'neoorigins:golden_bell_hard_qigong': ('Qigong Duro', 'Os golpes contra o seu corpo temperado voltam para o atacante.'),
    'neoorigins:golden_bell_ring': ('Corpo Dourado', 'Forja o corpo dourado por dentro: proteção quase total (Resistência V) por 5 segundos.'),
    'neoorigins:golden_bell_heavy_stance': ('Postura Pesada', 'Todo esse treino pesa: você se move um pouco mais devagar.'),
    'neoorigins:golden_bell_diamond_body': ('Corpo de Diamante', 'A arte do Corpo de Ferro aperfeiçoada: os golpes mal são sentidos. +6 de dureza de armadura.'),
    'neoorigins:golden_bell_reflected_force': ('Força Refletida', 'O corpo temperado não só aguenta os golpes: devolve a força deles com o dobro de violência ao atacante.'),
    'neoorigins:golden_bell_bell_toll': ('Toque do Sino', 'Bate no corpo dourado como num grande sino: o som ressoa, golpeia os inimigos em volta e os deixa fracos e lentos.'),
    'neoorigins:iron_monk_stamina': ('Vigor', 'Alimenta a guarda e as técnicas. Só se recupera com a guarda baixada.'),
    'neoorigins:iron_monk_guard': ('Guarda', 'Ergue a guarda: enquanto erguida, você fica enraizado (Lentidão) mas absorve quase todo o dano, gastando vigor. Aperte de novo para baixar.'),
    'neoorigins:iron_monk_guard_drain': ('Manter a Guarda', 'Manter a guarda erguida gasta vigor sem parar.'),
    'neoorigins:iron_monk_guard_block': ('Baluarte', 'Com a guarda erguida e vigor sobrando, o dano recebido cai 90%.'),
    'neoorigins:iron_monk_guard_react': ('Aparar', 'Cada golpe bloqueado ressoa como um escudo e morde um pedaço do seu vigor.'),
    'neoorigins:iron_monk_palm_strike': ('Golpe de Palma', 'Bate uma onda de choque em tudo à sua volta, ferindo e arremessando os inimigos próximos. Custa 20 de vigor.'),
    'neoorigins:iron_monk_iron_resolve': ('Determinação de Ferro', 'Um defensor não sai da postura com facilidade.'),
    'neoorigins:iron_monk_counter_stance': ('Postura de Revide', 'Com a guarda erguida, os golpes que chegam até você voltam para o atacante com metade da força.'),
    'neoorigins:iron_monk_sea_of_stamina': ('Mar de Vigor', 'Sua reserva virou um mar: o vigor volta aos poucos mesmo com a guarda erguida.'),
    'neoorigins:iron_monk_lohan_palm': ('Palma de Lohan', 'A arte de mão aberta mais poderosa do templo: uma palma trovejante que explode numa onda larga, esmagando e arremessando os inimigos em volta.'),
    'neoorigins:jianxian_sword_heart': ('Coração da Espada', 'Com uma lâmina na mão você golpeia muito mais forte. De mãos vazias, é só um mortal.'),
    'neoorigins:jianxian_keen_edge': ('Fio Afiado', 'Sua espada se recupera quase na hora entre um corte e outro.'),
    'neoorigins:jianxian_sword_qi': ('Qi da Espada', 'Solta um crescente de energia que voa e corta à distância. Precisa de uma espada na mão.'),
    'neoorigins:jianxian_riding_sword': ('Montado na Espada', 'Sobe na lâmina e ganha o céu. Ative a arte e aperte pular duas vezes para voar livremente; pular sobe, agachar desce.'),
    'neoorigins:jianxian_flickering_slash': ('Corte Cintilante', 'Avança num lampejo de aço para encurtar a distância ou fugir.'),
    'neoorigins:jianxian_immortal_body': ('Corpo Imortal', 'Um imortal da espada não morre de queda: você não sofre dano de queda.'),
    'neoorigins:jianxian_ten_thousand_swords': ('Retorno das Dez Mil Espadas', 'Lança uma lâmina espectral para onde mira. Onde ela cai, uma tempestade de espadas chove do céu e corta tudo em volta.'),
    'neoorigins:jianxian_sword_heart_unity': ('União do Coração e da Espada', 'Lâmina e coração viram um só. Com uma espada na mão, cada golpe corta mais fundo. +2 de dano de ataque.'),
    'neoorigins:jianxian_heavenly_formation': ('Formação Celestial de Espadas', 'Chama um anel de lâminas espectrais que chovem à sua volta e cortam todos os inimigos próximos. Precisa de uma espada na mão.'),
    'neoorigins:jianxian_heaven_severing_slash': ('Corte que Divide o Céu', 'Junta toda a energia da espada num crescente imenso e o solta. O golpe atravessa tudo que toca. Precisa de uma espada na mão.'),
}

# ---------------------------------------------------------------- write
def fardo(oid):
    ns, path = oid.split(':')
    return f'fardo_{path}' if ns == 'neoorigins' else f'fardo_{ns.split("_")[-1]}_{path}'


def add_burden(oid, o):
    if oid in BURDEN:
        bn, bd = BURDEN[oid]
        write('comamigos_balance', f'origins/powers/{fardo(oid)}.json', {"type": "neoorigins:simple", "name": {"text": bn}, "description": {"text": bd}})
        o['powers'].append(f'comamigos_balance:{fardo(oid)}')


def narrative(desc):
    for mark, cond in G_CONDITIONS.items():
        if desc.startswith(mark):
            rest = desc[len(mark):]
            if cond.endswith(', '):
                rest = rest[:1].lower() + rest[1:]
            return cond + rest
    return desc


done = 0
for oid, (suffix, name, desc) in SIG.items():
    desc = narrative(desc)
    ns, path = oid.split(':')
    pid = f'comamigos_balance:sig_{path}{suffix}'
    write('comamigos_balance', f'origins/powers/sig_{path}{suffix}.json',
          {"type": "neoorigins:simple", "name": {"text": name}, "description": {"text": desc}})
    o = read(ns, f'origins/origins/{path}.json')
    o['powers'] = [p for p in o['powers'] if not p.startswith(('comamigos_balance:sig_', 'comamigos_balance:fardo_'))]
    o['powers'].insert(0, pid)
    add_burden(oid, o)
    if oid == 'neoorigins:warden' and 'comamigos_balance:warden_rage' not in o['powers']:
        o['powers'].append('comamigos_balance:warden_rage')
    if ns == 'origins_fantasy':   # these declare no name: NeoOrigins would title-case the id ("Fae", "Fiend"); point at the translated keys
        o.setdefault('name', f'origins.{ns}.{path}.name')
        o.setdefault('description', f'origins.{ns}.{path}.description')
    if oid in ORIGIN_PT:
        n, d = ORIGIN_PT[oid]
        o['name'] = {"text": n}
        if d:
            o['description'] = {"text": d}
    write(ns, f'origins/origins/{path}.json', o)
    done += 1
for oid in BURDEN:                                # races without a signature entry (the Autômato) still get their burden
    if oid in SIG:
        continue
    ns, path = oid.split(':')
    o = read(ns, f'origins/origins/{path}.json')
    o['powers'] = [p for p in o['powers'] if not p.startswith('comamigos_balance:fardo_')]
    add_burden(oid, o)
    write(ns, f'origins/origins/{path}.json', o)
write('comamigos_balance', 'origins/powers/warden_rage.json', WARDEN_RAGE)
_live = {f'sig_{oid.split(":")[1]}{suf}.json' for oid, (suf, _n, _d) in SIG.items()} | {f'{fardo(oid)}.json' for oid in BURDEN}
_live |= {'sig_ent_g.json', 'sig_fallen_heart_g.json'}  # signatures defined outside SIG
_pdir = os.path.join(BAL, 'comamigos_balance', 'origins', 'powers')
for _f in os.listdir(_pdir):                      # a race that changed its signature leaves no stale file behind
    if _f.startswith(('sig_', 'fardo_')) and _f not in _live:
        os.remove(os.path.join(_pdir, _f))

for pid, (n, d) in POWER_PT.items():
    ns, path = pid.split(':')
    j = read(ns, f'origins/powers/{path}.json')
    j['name'] = {"text": n}
    j['description'] = {"text": d}
    write(ns, f'origins/powers/{path}.json', j)
for pid, d in LORE.items():                       # system-speak rewritten in the world's voice
    ns, path = pid.split(':')
    if pid in POWER_PT:
        continue
    j = read(ns, f'origins/powers/{path}.json')
    j['description'] = {"text": d}
    write(ns, f'origins/powers/{path}.json', j)
_dup = set(LORE) & set(POWER_PT)
if _dup:
    raise SystemExit(f'LORE entries already translated in POWER_PT (edit them there): {_dup}')

layer = read('neoorigins', 'origins/origin_layers/origin.json')
if 'comamigos_balance:fallen_heart' not in layer['origins']:
    layer['origins'].append('comamigos_balance:fallen_heart')
layer['origins'] = [o for o in layer['origins'] if not (isinstance(o, str) and o in DRAGONS)]
write('neoorigins', 'origins/origin_layers/origin.json', layer)

_lp = os.path.join(HERE, 'ajustes_pack', 'lang', 'neoorigins.pt.json')   # race names that are lang keys (Ajustes pack)
_l = json.load(open(_lp, encoding='utf8'))
_l.update(NAME_KEYS_PT)
json.dump(_l, open(_lp, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(f'{done} signatures, {len(POWER_PT)} translated powers, dragons removed from the race layer')
