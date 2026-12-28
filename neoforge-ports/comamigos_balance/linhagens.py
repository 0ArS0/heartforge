"""What every evolution of the five lineages asks for and gives: the one source of the lineage screen (heartforge_gallery/linhagens.json,
read by client/LineageScreen) and of docs/EVOLUCOES.md. The twelve memories of era III come from docs/ALEM-DO-APICE.md.

Stages 1 to 3 are in the rules (tier/LineageMemories counts them, with the targets of lembrancas.py), and stage 4 of the Dracônico
(tier/DragonTrials); everything else from 4 on is a proposal. A stage counts in game when lembrancas.py has targets for it.

usage: python linhagens.py            writes both files
"""
import json
import os
import re

import lembrancas as T

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, '..', '..', 'docs')
OUT = os.path.join(HERE, 'src', 'main', 'resources', 'heartforge_gallery', 'linhagens.json')
CATS = ('Corpo', 'Instinto', 'Território', 'Descoberta', 'Domínio')
ERAS = ('', '', '', '', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'VIII')
THEMES = ('Nascimento', 'Amadurecimento', 'Amadurecimento', 'Amadurecimento', 'Território', 'Recurso', 'Mobilidade', 'Metabolismo', 'Presença',
          'Manifestação', 'Encarnação')
NEED = (0, 3, 4, 5, 6, 6, 6, 6, 6, 6, 0)                                  # memories
KINDS = (0, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0)                                 # categories they must come from
OLD = (0, 0, 1, 1, 0, 2, 2, 2, 2, 2, 0)                                   # how many may be left over from earlier stages
KILLS = (0, 1000, 2500, 5000)                                             # what the hunt asks for when the memories are turned off


def S(name, gives, asks=(), rite=None, now=None):
    return {'name': name, 'gives': gives, 'asks': asks, 'rite': rite, 'now': now}


RACES = {
    'draconico': dict(title='Dracônico', colour=0xff8a1e, home='Covil', source='fogo das glândulas', table='Dracônico', stages=[
        S('Escamado', ['Sopro de fogo, com 50 de fôlego nas glândulas', 'Nado e visão na lava', 'Dois tocos de osso despontam nas costas']),
        S('Despertar', ['+1 coração', 'As asas nascem, pequenas: ainda não o sustentam'],
          ['Banhar-se na lava por um minuto inteiro', 'Sair encharcado da água e só lutar depois de secar junto ao fogo',
           'Dormir três noites sob o mesmo teto, com fogo aceso por perto', 'Pisar no Nether e voltar com as próprias pernas',
           'Assar dez pedaços de carne só com o sopro']),
        S('Ascendente', ['+2 corações no total', '+1 de dano nos golpes', 'As asas já o carregam: planam e mergulham, sem bater'],
          ['Esvaziar as glândulas até a última chama e deixá-las encher sem lutar', 'Lançar-se de 40 blocos de altura e segurar a queda só com o Impulso Alar',
           'Reunir sob o seu teto um primeiro tesouro de três metais', 'Subir a pé ao ponto mais alto de três terras diferentes',
           'Acertar um inimigo com o sopro enquanto cai']),
        S('Ápice', ['+3 corações no total', '+2 de dano nos golpes e passo mais rápido', 'As asas crescem inteiras e batem de verdade: voo livre', 'Mergulho: agachar em pleno voo, olhando para baixo, fecha as asas e troca altura por velocidade', 'Erupção Instintiva quando a vida está por um fio'],
          ['Passar uma noite numa terra gelada sem deixar o corpo congelar', 'Ficar um minuto com 3 corações ou menos sem abandonar a luta',
           'Dormir acima da altura 150, a céu aberto', 'Conhecer três terras diferentes do Nether', 'Acertar o sopro em três inimigos enquanto plana']),
        S('Dragão da Montanha', ['Pouso devastador: um mergulho de 12 blocos ou mais, de asas fechadas até o chão, fere de 1 a 3 corações os inimigos a até 3 blocos. Gasta 20 de Fogo Interior; 12 s de descanso',
                                  'Pressente quem se aproxima do covil, mesmo longe dele', 'Nenhuma queda o fere dentro do covil'],
          rite=('O Voo Sem Chão', 'Com seis lembranças assentadas, toque o Coração de Brasa durante uma tempestade de raios. Voe para longe do covil, cruze três biomas, solte um sopro completo acima da altura 192 e volte voando, sem tocar chão, água nem lava. Se falhar, só depois de três amanheceres.')),
        S('Senhor das Brasas', ['Escolhe o fôlego: curto, com metade do custo e do alcance, ou inteiro', 'No covil, sopro e rugido custam 15% menos'],
          ['Usar o sopro dez vezes num dia sem deixar as glândulas abaixo da metade', 'Voltar de 2 corações à vida cheia sem comida nem poção',
           'Erguer o covil ao terceiro nível', 'Encher as glândulas em cinco fontes de calor diferentes', 'Com uma só carga de sopro, alcançar três grupos separados de inimigos'],
          ('A Forja Viva', 'No covil, manter uma fornalha acesa só com o sopro, do pôr do sol ao amanhecer. Se as glândulas secarem, a chama morre.')),
        S('Soberano dos Céus', ['+1 coração', 'Sobe de graça no ar quente sobre lava, fogo e deserto', 'Rasante: um mergulho longo derruba quem está no caminho, sem ferir (30 s de descanso)'],
          ['Voar do nascer ao pôr do sol pousando no máximo três vezes', 'Ser atingido no ar por três inimigos diferentes e não cair',
           'Firmar poleiro em três picos acima da altura 180 e visitá-los no mesmo dia', 'Sobrevoar dez biomas em um só dia', 'Rasar 100 blocos a menos de 5 do chão, sem pousar'],
          ('A Travessia', 'Voar do covil a um lugar nunca visto, a 3.000 blocos, e voltar em um dia e uma noite. Só um pouso é permitido.')),
        S('Coração de Magma', ['As glândulas guardam 60 de fôlego', 'Quem sai da lava fica 30 s sem se encharcar'],
          ['Viver três dias comendo só o que o próprio sopro assou', 'Ser encharcado em combate e lutar até secar', 'Erguer o covil ao quarto nível',
           'Tocar o fundo de três mares de lava em regiões diferentes', 'Gastar as glândulas cheias duas vezes numa só luta e terminá-la de pé'],
          ('O Sono na Lava', 'Mergulhar na lava ao anoitecer e só emergir ao amanhecer, com o fôlego alimentando o coração. As criaturas de lá vêm provar quem dorme.')),
        S('Dragão Arcaico', ['Rugido Ancestral: alcança 24 blocos e doze criaturas (antes 16 e oito)', 'As criaturas fracas não atacam perto do trono'],
          ['Ficar uma noite inteira imóvel sobre o tesouro', 'Rugir diante de dez inimigos e não ferir nenhum por 30 s', 'Erguer o covil ao quinto nível, o Trono',
           'Rugir no ponto mais alto de cinco terras diferentes', 'Guardar uma criatura mansa por uma noite de ataques sem que ela se fira'],
          ('O Trono', 'Por três noites seguidas, o tesouro chama ladrões de toda parte. Nada pode sair do covil, nem o dragão.')),
        S('Dragão Primordial', ['+1 coração', 'Chama a Encarnação Primordial'],
          ['Tocar o fundo do mundo e o teto do céu no mesmo dia', 'Chegar ao último coração, sobreviver e não se curar até o amanhecer',
           'Guardar no covil uma relíquia de cada era vivida', 'Encontrar os ossos de um dragão antigo e passar a noite ao lado deles', 'Num só voo: mergulhar, rasar, soprar, rugir e pousar no covil'],
          ('A Primeira Chama', 'Entregar o próprio fogo ao trono e caminhar, sem asas nem sopro, até o lugar onde a sua história começou e de volta. No fim, reacender.')),
        S('Encarnação Primordial', ['60 s como dragão inteiro: voo, sopro largo e rugido', 'Só nesta forma o seu sopro acende a forja de dragão'],
          ['Ser Dragão Primordial, com o covil no quinto nível', 'Ter as glândulas cheias e céu aberto sobre a cabeça', 'Uma vez por dia do mundo'])]),
    'demon': dict(title='Demon', colour=0xff4a14, home='Santuário de brasas', source='chama do corpo', table='Demon', stages=[
        S('Base', ['Pacto Infernal: entrega 3 corações para golpear mais forte e correr mais por 20 s', 'O fogo não o fere', 'Toque Infernal: a mão vazia acende fogo']),
        S('Evoluído', ['+1 coração'],
          ['Ficar um minuto dentro da lava', 'Selar o Pacto Infernal e chegar vivo ao fim dele', 'Dormir três noites ao lado de um fogo que não se apagou',
           'Encontrar uma fortaleza do Nether', 'Queimar três inimigos no fogo do próprio toque, sem usar o Pacto']),
        S('Ascendido', ['+2 corações no total', 'Banho de Forja: a lava cura e funde minério na mão', 'Ignição Infernal: 12 s em chamas, com +4 de armadura'],
          ['Passar um dia inteiro sem sair do Nether', 'Ser apagado pela tempestade e reacender antes que a luta acabe', 'Erguer um altar com fogo das almas e velas',
           'Conhecer três terras diferentes do Nether', 'Selar o Pacto duas vezes na mesma noite sem cair']),
        S('Ápice', ['+3 corações no total', 'A Ignição derrete neve e gelo a 5 blocos', 'Fere 50% mais as criaturas da água'],
          ['Encher a vida inteira só com o Banho de Forja', 'Terminar uma Ignição com 3 corações ou menos', 'Manter um altar aceso por três noites seguidas',
           'Achar um bastião e sair dele sem fugir correndo', 'Manter quatro inimigos em chamas até o fim de uma Ignição']),
        S('Guardião das Brasas', ['No santuário, a brasa não se apaga na tempestade', 'Pressente quem cruza o limiar do santuário', 'A comida rende mais perto do altar'],
          rite=('A Noite do Pacto', 'Selar o Pacto diante do santuário e guardar a chama do pôr do sol ao amanhecer, sem se afastar 24 blocos. Vêm hordas atrás do fogo.')),
        S('Senhor do Pacto', ['Escolhe o preço do Pacto: 1, 2 ou 3 corações, com força na mesma medida', 'No santuário, o Pacto cobra 15% menos'],
          ['Passar um dia sem se curar por comida, só por fogo e lava', 'Selar o Pacto com a brasa apagada e vencer o tempo dele', 'Erguer o santuário ao terceiro nível',
           'Acender o próprio fogo em cinco terras geladas', 'Encadear Pacto, Ignição e Banho de Forja numa só luta'],
          ('O Preço Inteiro', 'No altar, entregar todos os corações menos um e ficar assim até o amanhecer. Nada cura, e a brasa atrai o que tem fome.')),
        S('Arauto das Cinzas', ['+1 coração', 'Passo de Cinza: some em fumaça e reaparece a 8 blocos, só onde a vista alcança (20 s de descanso)', 'Corre sobre a lava'],
          ['Cruzar um mar de lava de margem a margem, a pé ou a nado', 'Escapar de um cerco de seis inimigos sem ferir nenhum', 'Acender um braseiro em três regiões do Nether e visitar os três no mesmo dia',
           'Atravessar o Nether por 1.000 blocos e sair por outro portal', 'Alcançar um inimigo que foge, por três vezes, antes que ele saia da vista'],
          ('A Procissão', 'Levar uma chama do santuário ao Nether e trazê-la por outro portal, a pé, em uma só noite. Água e vento a apagam.')),
        S('Sangue de Enxofre', ['O calor do Nether o alimenta devagar', 'A tempestade leva 15 s para apagar a brasa (antes 5)'],
          ['Viver três dias no Nether sem trazer comida de fora', 'Ser ferido por algo sagrado e continuar na luta até o fim', 'Erguer o santuário ao quarto nível',
           'Provar da carne de oito criaturas do Nether', 'Manter a Ignição até a fome apagá-la, e ainda assim sair de pé'],
          ('A Fornalha', 'Do anoitecer ao amanhecer, o corpo vira fornalha: é preciso fundir sem parar, na lava, o que as brasas pedem. Se esfriar, acaba.')),
        S('Arquidemônio', ['As asas de brasa nascem: planam, sem bater', 'Presença: até oito inimigos hesitam 3 s ao vê-lo arder (60 s de descanso)'],
          ['Ficar uma noite inteira de pé diante do altar, sem lutar', 'Ser cercado por dez inimigos e não selar o Pacto', 'Erguer o santuário ao quinto nível, o Trono de Cinzas',
           'Deixar uma chama acesa no ponto mais alto de cinco terras', 'Guardar uma criatura mansa por uma noite de ataques sem que ela se fira'],
          ('O Julgamento', 'O sagrado vem cobrar a dívida: três noites de luz sobre o santuário. O fogo tem de arder nas três, e o demônio não pode se afastar.')),
        S('Demônio Primordial', ['+1 coração', 'As asas batem de verdade', 'Chama o Rei do Abismo'],
          ['Tocar a lava mais funda e o pico mais frio no mesmo dia', 'Chegar ao último coração por vontade própria e viver até o amanhecer', 'Guardar no santuário uma relíquia de cada era vivida',
           'Encontrar um portal em ruínas em três mundos ou regiões distantes', 'Num só combate: Pacto, Ignição, Passo de Cinza e Presença, sem cair'],
          ('A Coroa do Abismo', 'Apagar todas as próprias brasas e descer, frio e sem poderes, até o fundo do Nether. Lá, reacender e subir com a coroa.')),
        S('Rei do Abismo', ['60 s como rei: punhos em brasa, chão que arde, passos que afastam os fracos'],
          ['Ser Demônio Primordial, com o santuário no quinto nível', 'Entregar 3 corações, fora da tempestade', 'Uma vez por dia do mundo'])]),
    'ent': dict(title='Ent', colour=0x8ee04a, home='Bosque', source='seiva', table='Ent', stages=[
        S('Base', ['Vive de sol, água e terra; a seiva vai de 0 a 100', 'Raízes Predatórias e Enraizamento', 'Domínio Silvestre: nas florestas, mais força e velocidade']),
        S('Evoluído', ['+1 coração'],
          ['Matar a fome só com a luz do sol', 'Apagar o próprio fogo na água antes de perder metade da vida', 'Plantar dez mudas e vê-las virar árvore',
           'Tocar com a mão vazia cinco plantas diferentes', 'Prender três criaturas de uma vez com as raízes']),
        S('Ascendido', ['+2 corações no total'],
          ['Passar um dia inteiro sem descer a seiva de 50', 'Aguentar 30 s de ataque com as raízes cravadas', 'Fazer crescer três espécies de árvore no mesmo lugar',
           'Conhecer três florestas diferentes', 'Curar-se por inteiro só com raízes e sol']),
        S('Ápice', ['+3 corações no total', 'Casca Espinhosa: um em cada quatro golpes de perto fere quem golpeou', 'Mais força e resistência com a seiva cheia'],
          ['Secar e encher a seiva inteira só com a chuva', 'Lutar um minuto quase sem seiva', 'Manter um jardim de cinco flores diferentes por três dias',
           'Encontrar um pântano, uma selva e uma floresta escura', 'Prender cinco criaturas e afastar-se sem ferir nenhuma']),
        S('Raiz Profunda', ['No bosque, a seiva não seca', 'Sente os passos de quem pisa no bosque', 'As plantas do bosque crescem 20% mais rápido'],
          rite=('Raiz no Deserto', 'Plantar uma muda num deserto e mantê-la viva um dia e uma noite. Ela seca com o sol, atrai pragas e só bebe da seiva de quem a plantou.')),
        S('Senhor da Seiva', ['Oferta de Seiva: dá 20 da própria seiva e cura 2 corações de quem estiver a 5 blocos (30 s de descanso)', 'No bosque, as raízes custam 15% menos'],
          ['Encher e gastar a seiva inteira três vezes no mesmo dia', 'Secar até 5 de seiva no meio de uma luta e não recuar', 'Erguer o bosque ao terceiro nível',
           'Provar a água de cinco terras diferentes', 'Manter duas criaturas presas e uma curada ao mesmo tempo'],
          ('O Ano Seco', 'Por um dia e uma noite não cai água no bosque. Só a seiva do Ent mantém oito mudas vivas, e ela não dá para todas ao mesmo tempo.')),
        S('Andarilho das Matas', ['+1 coração', 'Caminho Verde: enraíza numa árvore e sai de outra que plantou, a até 64 blocos (60 s de descanso)', 'Folhas e galhos não o detêm'],
          ['Caminhar do nascer ao pôr do sol sem parar nem montar', 'Atravessar um incêndio na mata e sair com metade da vida', 'Plantar um marco vivo em cinco biomas',
           'Visitar dez biomas em três dias, só a pé', 'Prender um inimigo que foge a mais de 12 blocos'],
          ('A Marcha', 'Levar uma muda sagrada do bosque a uma terra morta, a 1.500 blocos, sem montaria. Ela murcha se o Ent parar por muito tempo.')),
        S('Cerne de Âmbar', ['A seiva vai a 120', 'O âmbar fecha as feridas: o fogo dura metade do tempo'],
          ['Viver três dias sem comer nada', 'Arder por 10 s seguidos e continuar de pé', 'Erguer o bosque ao quarto nível',
           'Encontrar três árvores gigantes que não plantou', 'Passar uma noite inteira de luta sem a seiva cair de 60'],
          ('A Ferida de Âmbar', 'Deixar-se queimar no centro do bosque e, sem água, fechar a ferida só com seiva até o amanhecer.')),
        S('Ancião da Floresta', ['Presença: num raio de 24 blocos, os animais não fogem e as criaturas fracas não atacam primeiro', 'Dois guardiões de galho ajudam a defender o bosque'],
          ['Ficar enraizado por um dia inteiro', 'Ser atacado por dez inimigos e só prender, sem ferir', 'Erguer o bosque ao quinto nível, a Árvore-Mãe',
           'Escutar, de mão vazia, vinte e quatro plantas diferentes', 'Guardar uma criatura mansa por três noites de ataques'],
          ('O Machado e o Fogo', 'Por três noites, lenhadores sombrios e chamas vêm pela Árvore-Mãe. Ela não pode perder a copa, e o Ent não pode deixá-la.')),
        S('Ent Primordial', ['+1 coração', 'Chama o Avatar da Floresta'],
          ['Enraizar no fundo do mundo e no pico mais alto no mesmo dia', 'Secar por completo, sobreviver e só beber ao amanhecer', 'Guardar no bosque uma semente de cada terra visitada',
           'Encontrar a árvore mais antiga que puder e dormir aos pés dela', 'Numa só luta: prender, enraizar, curar outro e atravessar o Caminho Verde'],
          ('A Primeira Semente', 'Voltar a ser semente: enterrar-se no deserto, sem poderes, e brotar. São três dias para reverdecer 128 blocos ao redor.')),
        S('Avatar da Floresta', ['60 s como guardião: passos que brotam, raízes a 10 blocos, casca espessa'],
          ['Ser Ent Primordial, com o bosque no quinto nível', 'Ter a seiva cheia e os pés na terra', 'Uma vez por dia do mundo'])]),
    'elfo': dict(title='Elfo', colour=0xcfe4ff, home='Santuário lunar', source='foco', table='Elfo', stages=[
        S('Base', ['Ágil e certeiro com o arco', 'Enxerga à noite sob o céu aberto']),
        S('Evoluído', ['Recupera o coração que faltava'],
          ['Passar uma noite inteira correndo sem armadura de metal', 'Fugir de três inimigos sem ser alcançado', 'Dormir três noites a céu aberto ou sob folhas',
           'Ver a lua nascer em duas terras diferentes', 'Acertar dez flechas em alvos vivos sem errar mais que duas']),
        S('Ascendido', ['+1 coração', 'As flechas causam 15% mais dano', 'Marca do Caçador: a presa atingida brilha por 5 s, só para você'],
          ['Cruzar uma floresta escura sem tocha', 'Ser ferido de perto e responder só com o arco', 'Erguer um mirante acima da altura 120',
           'Encontrar duas ruínas diferentes', 'Acertar um alvo a 40 blocos']),
        S('Ápice', ['+2 corações no total', 'A marca dura 10 s e segue três presas', 'Golpe no Tendão: tiros carregados deixam a presa lenta', 'A armadura de metal deixa de pesar'],
          ['Descer ao fundo de uma caverna e voltar sem acender luz', 'Passar um minuto cercado sem levar um golpe', 'Cercar o mirante de flores, com luz acesa entre elas',
           'Ver a lua cheia do alto de uma montanha', 'Marcar cinco presas na mesma noite sem ferir de perto nenhuma']),
        S('Vigia do Santuário', ['No santuário, vê no escuro mesmo sob teto', 'Ouve quem cruza o limiar', 'O primeiro tiro que parte do santuário voa mais reto'],
          rite=('A Caçada da Lua', 'Na lua cheia surge um cervo de luar. Segui-lo até o amanhecer, sempre entre 12 e 40 blocos, sem ser visto e sem feri-lo.')),
        S('Tecelão do Luar', ['Foco: parado sob a lua, junta até três flechas de luz', 'A flecha de luz atravessa a primeira presa', 'No santuário, o foco se junta 15% mais rápido'],
          ['Passar uma noite inteira sem comer e sem errar um tiro', 'Acertar um tiro carregado logo depois de ser ferido, cinco vezes', 'Erguer o santuário ao terceiro nível',
           'Colher luar em três águas paradas diferentes', 'Acertar três presas marcadas em 5 s'],
          ('O Fio de Prata', 'Numa só noite, acender doze lanternas suspensas com flechas, de longe. Quem erra três vezes espera a próxima lua.')),
        S('Passo de Estrela', ['+1 coração', 'Passo de Estrela: um salto lateral de 6 blocos, sem atravessar paredes (8 s de descanso)', 'Não faz barulho ao correr'],
          ['Percorrer 2.000 blocos numa só noite, a pé', 'Escapar de cinco flechas seguidas sem escudo', 'Marcar uma trilha com três mirantes e visitá-los na mesma noite',
           'Ver cinco biomas entre o pôr e o nascer do sol', 'Acertar três tiros seguidos em pleno salto'],
          ('A Corrida do Eclipse', 'Do pôr do sol à meia-noite, correr por sete pontos de luz que surgem longe uns dos outros. Pisar na lava ou na água apaga todos.')),
        S('Sangue de Prata', ['À noite as feridas se fecham devagar', 'Veneno e definhamento duram metade'],
          ['Viver três noites sem poção e sem dormir', 'Ficar um minuto envenenado e lutar com precisão', 'Erguer o santuário ao quarto nível',
           'Provar de oito flores ou frutos de terras diferentes', 'Passar uma noite de luta sem errar mais que cinco flechas'],
          ('A Noite Sem Lua', 'Na lua nova, sem magia, sem poção e sem armadura, manter acesa a última luz do santuário até o amanhecer.')),
        S('Eclipse Antigo', ['Presença: agachado e imóvel por 3 s, some da vista de criaturas a mais de 8 blocos', 'Aliados por perto enxergam a presa marcada'],
          ['Ficar uma noite inteira sem ser visto por nenhuma criatura', 'Ter a presa a um passo e deixá-la ir, por cinco vezes', 'Erguer o santuário ao quinto nível, o Espelho da Lua',
           'Achar cinco ruínas e passar a meia-noite em cada uma', 'Guardar uma criatura mansa por uma noite, sempre de longe'],
          ('O Eclipse', 'Por três noites a lua se cobre e sombras sobem ao Espelho. É preciso apagá-las antes que o toquem, sempre de longe.')),
        S('Elfo Primordial', ['+1 coração', 'Chama o Avatar da Lua, o único momento em que tem asas'],
          ['Ver a mesma lua do fundo do mundo e do pico mais alto', 'Chegar ao último coração e não ser tocado até o amanhecer', 'Guardar no santuário uma lembrança das oito faces da lua',
           'Encontrar a ruína mais distante que puder e acender nela uma luz', 'Dez tiros, dez presas diferentes, uma noite'],
          ('A Lua Emprestada', 'Entregar os olhos: uma noite de lua cheia sem ver no escuro e sem marcas, guiado só pelo som do cervo, até o Espelho da Lua.')),
        S('Avatar da Lua', ['60 s em corpo de luar: asas, flechas de luz sem fim, passos no ar'],
          ['Ser Elfo Primordial, com o santuário no quinto nível', 'Ser noite, a céu aberto, com o foco completo', 'Uma vez por noite de lua visível'])]),
    'fallen': dict(title='Coração Caído', colour=0x7a45ff, home='Relicário', source='essência', table='Coração Caído', trials=True, stages=[
        S('Oco', ['7 corações e 24 de essência', 'Vazio: 4 blocos por 4 s']),
        S('Fragmentado', ['8 corações e 36 de essência', 'Vazio: 5 blocos por 6 s', 'Reconstituição: a essência refaz a carne'],
          ['Sustentar o Vazio até a última batida com um inimigo dentro, com três espécies diferentes'], now='A mesma prova, da segunda era em diante'),
        S('Devorador', ['9 corações e 48 de essência', 'Vazio: 6 blocos por 8 s'],
          ['Ser ferido por quem está preso no Vazio e fechá-lo antes do fim, com três espécies diferentes'], now='A mesma prova, da quinta era em diante'),
        S('Nexus', ['11 corações e 60 de essência', 'Vazio: 7 blocos por 10 s', 'Último Batimento: segura a vida quando ela está por um fio'],
          ['Ser ferido por um grande inimigo com o Vazio aberto, fechá-lo antes do fim e revidar em 5 s, com dois deles'], now='A mesma prova, da oitava era em diante'),
        S('Relicário', ['No relicário, a essência não se perde com a morte', 'Ouve as batidas de quem se aproxima dele'],
          rite=('O Batimento Emprestado', 'O corpo volta a ser Oco e enfrenta o eco das próprias quatro formas, um por vez. Cada eco se desfaz quando o Vazio se fecha na batida certa.')),
        S('Sorvedouro', ['Escolhe o Vazio: largo e fraco, ou estreito e profundo', 'No relicário, o Vazio custa 15% menos'],
          ['Encher e esvaziar a essência três vezes no mesmo dia', 'Ficar sem uma gota de essência no meio da luta e não fugir', 'Erguer o relicário ao terceiro nível',
           'Abrir o Vazio em cinco terras diferentes', 'Prender três inimigos e fechar o Vazio na batida exata'],
          ('A Sede', 'Uma noite inteira com a essência escoando sem parar. Só o Vazio, aberto na hora certa, a devolve. Se secar, o Rito acaba.')),
        S('Errante', ['+1 coração', 'Passo Oco: o corpo se desfaz por 1 s e atravessa criaturas, nunca paredes (15 s de descanso)', 'As asas o puxam para longe de uma queda'],
          ['Caminhar uma noite inteira pelo mundo profundo sem luz', 'Ser derrubado de uma grande altura e viver', 'Deixar um eco em três lugares onde já quase morreu',
           'Percorrer 1.000 blocos abaixo da altura 0', 'Prender com o Vazio um inimigo que fugia'],
          ('O Caminho dos Mortos', 'Voltar, numa só noite e a pé, aos lugares das próprias últimas mortes, três no máximo, e abrir o Vazio em cada um.')),
        S('Carne de Cristal', ['A essência vai a 72', 'A Falsa Cura afrouxa: comida e poção curam 85%'],
          ['Viver três dias curado só pela Reconstituição', 'Quebrar-se até 1 coração e refazer-se por inteiro sem ajuda', 'Erguer o relicário ao quarto nível',
           'Encontrar cristais em cinco cavernas diferentes', 'Passar uma luta longa sem a essência cair de 20'],
          ('A Lapidação', 'Dentro do relicário, deixar que cada coração se parta e renasça em cristal, um por hora da noite. Nada de fora pode curar.')),
        S('Rei Oco', ['Presença: quem entra a 10 blocos ouve o batimento e fica lento por 3 s (60 s de descanso)', 'O eco de um inimigo preso luta ao lado dele por 15 s'],
          ['Ficar uma noite inteira cercado, com o Vazio fechado', 'Soltar do Vazio um inimigo quase vencido', 'Erguer o relicário ao quinto nível, o Trono Vazio',
           'Ouvir o próprio batimento em cinco lugares do mundo profundo', 'Guardar uma criatura mansa por uma noite, usando só o Vazio'],
          ('A Corte Vazia', 'Por três noites, ecos de tudo o que já foi preso vêm reclamar o trono. Ele não pode ficar vazio.')),
        S('Coração Primordial', ['+1 coração', 'Chama o Coração do Vazio'],
          ['Abrir o Vazio no fundo do mundo e no pico mais alto no mesmo dia', 'Ficar com um único coração do anoitecer ao amanhecer', 'Guardar no relicário uma lembrança de cada era vivida',
           'Encontrar a cidade antiga e ouvi-la bater', 'Num só Vazio: dez batidas, seis presas e nenhum golpe recebido'],
          ('O Coração Devolvido', 'Pôr o próprio coração no relicário e viver um dia e uma noite sem essência, sem Vazio e sem cura. No fim, decidir tomá-lo de volta.')),
        S('Coração do Vazio', ['60 s como o próprio Vazio: puxa tudo a 10 blocos, batida que apaga a luz'],
          ['Ser Coração Primordial, com o relicário no quinto nível', 'Ter a essência cheia, longe da luz do sol', 'Uma vez por dia do mundo'])]),
}


def third_era():
    """The twelve memories of era III of each race: {title: [(category, text)]}."""
    out, now = {}, None
    for line in open(os.path.join(DOCS, 'ALEM-DO-APICE.md'), encoding='utf8'):
        if line.startswith('#'):
            now = line.strip('# \n')
        m = re.match(r'\| (%s) \| (.+?) \|' % '|'.join(CATS), line)
        if m:
            out.setdefault(now, []).append((m[1], m[2]))
    return out


def key_of(text):
    """Lines about the same thing replace each other as the body grows."""
    low = text.lower()
    if ':' not in text and 'coraç' in low[:22]:
        return 'vida'
    if low.startswith('+') or 'de dano nos golpes' in low:
        return 'golpes'
    if low.startswith('as asas') or 'tocos de osso' in low:
        return 'asas'
    if low.startswith(('a marca', 'marca do')):
        return 'marca'
    return text.split(':')[0]


def carried(stages, i, lifts=()):
    """What earlier forms left that this one does not replace: [text]."""
    kept = {}
    for j in range(i):
        if lifts and j in lifts:
            kept.pop(lifts[j], None)
        for t in stages[j]:
            kept.pop(key_of(t), None)
            kept[key_of(t)] = t
    if lifts and i in lifts:
        kept.pop(lifts[i], None)
    for t in stages[i]:
        kept.pop(key_of(t), None)
    return list(kept.values())


def build():
    third, out = third_era(), {}
    for key, r in RACES.items():
        stages = []
        assert len(r['stages']) == 11, key
        for i, s in enumerate(r['stages']):
            trial = r.get('trials') and 1 <= i <= 3
            asks = third[r['table']] if i == 4 else [('Prova' if trial else 'Chamado', a) for a in s['asks']] if trial or i == 10 else list(zip(CATS, s['asks']))
            assert i in (0, 10) or trial or len(asks) == (12 if i == 4 else 5), (key, i, len(asks))
            if i in T.TRACK[key]:                                          # [nature, text, target, unit, whole attempt, how]
                assert len(asks) == len(T.TRACK[key][i]), (key, i)
                asks = [list(a) + [n, unit, int(whole), how] for a, (n, unit, whole, how) in zip(asks, T.TRACK[key][i])]
            burdens = [T.BURDENS[key].get(j, []) for j in range(11)]
            lifts = T.LIFTS.get(key, {})
            d = {'nome': s['name'], 'era': ERAS[i], 'tema': THEMES[i], 'pede': [list(a) for a in asks], 'da': s['gives'],
                 'guarda': carried([x['gives'] for x in r['stages']], i) if i < 10 else [], 'pesa': burdens[i], 'pesava': carried(burdens, i, lifts),
                 'bastam': 1 if trial else NEED[i], 'categorias': 0 if trial else KINDS[i], 'antigas': 0 if trial else OLD[i]}
            if s['rite']:
                d['rito'] = list(s['rite'])
            if i in lifts:
                d['livra'] = lifts[i]
            if i in T.TRACK[key] and not trial:
                d['ritmo'] = T.RHYTHM[i]
            if 1 <= i <= 3:
                d['hoje'] = s['now'] or '%s abates' % f'{KILLS[i]:,}'.replace(',', '.')
            stages.append(d)
        out[key] = {'nome': r['title'], 'cor': r['colour'], 'lar': r['home'], 'fonte': r['source'], 'etapas': stages,
                    'como': [list(x) for x in (T.HOW_FALLEN if r.get('trials') else T.HOW)]}
    return out


if __name__ == '__main__':
    data = build()
    with open(OUT, 'w', encoding='utf8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print(os.path.getsize(OUT), 'bytes', {k: sum(len(s['pede']) for s in v['etapas']) for k, v in data.items()})
