"""How each memory of the first three evolutions is counted, the burdens of every form and the words that explain the path.
Read by linhagens.py. TRACK[race][stage] follows the order of the "asks" there: (target, unit, whole, how), where whole = the attempt
is all or nothing (stopping starts it over) and how = what the character has to do, with the numbers the server uses
(tier/LineageTrials reads target and rhythm from the generated file; every other number in a text is a constant there).
"""
RHYTHM = (0, 1, 2, 3, 1)                                                     # dawns for one memory to settle

TRACK = {
    'draconico': {
        1: [(60, 's', True, 'Mergulhe na lava e fique nela por 60 s seguidos. Sair recomeça a conta.'),
            (3, 'passos', True, 'Molhe-se por 3 s, seque por 10 s a até 5 blocos de um fogo aceso e só então golpeie um inimigo. Golpear antes de secar desfaz tudo.'),
            (3, 'noites', False, 'Durma até o amanhecer sob um teto, com fogueira, fogo ou fornalha acesa a até 6 blocos. As três noites pedem o mesmo lugar.'),
            (2, 'passos', True, 'Fique 3 minutos no Nether e volte vivo por um portal. Morrer lá recomeça.'),
            (10, 'carnes', False, 'Segure carne crua e sopre fogo. Cada pedaço assado conta.')],
        2: [(50, 'de fôlego', True, 'Sopre até esvaziar as glândulas, depois espere que encham por inteiro. Dar ou levar um golpe recomeça.'),
            (40, 'blocos', True, 'Caia de 40 blocos ou mais, use o Impulso Alar no ar e chegue vivo ao chão. Água e lava não contam como chão.'),
            (3, 'metais', False, 'Junte blocos de três metais diferentes, como cobre, ferro e ouro, sob o teto onde você dorme, a até 5 blocos de você.'),
            (3, 'terras', False, 'Chegue andando ao ponto mais alto da região, 15 blocos acima do que há em volta e com altura 90 ou mais, em três biomas. Um pilar erguido à mão não serve.'),
            (1, 'golpe', False, 'Salte de um lugar alto e acerte um inimigo com o sopro durante a queda.')],
        3: [(400, 's', True, 'Passe 400 s de uma mesma noite a céu aberto, numa terra de neve ou gelo. O amanhecer, congelar por inteiro ou sair de lá recomeça.'),
            (60, 's', True, 'Fique 60 s seguidos com 3 corações ou menos, dando ou levando golpes ao menos a cada 10 s.'),
            (1, 'noite', False, 'Ponha a cama na altura 150 ou mais, sem nada acima dela, e durma até o amanhecer.'),
            (3, 'terras', False, 'Pise em três biomas diferentes do Nether.'),
            (3, 'inimigos', True, 'Num só voo, com as asas abertas, acerte três inimigos diferentes com o sopro. Pousar recomeça.')],
        4: [(2, 'passos', True, 'Deixe o frio congelar o corpo por inteiro e, ainda preso no gelo, solte o sopro. Descongelar de outro jeito recomeça.'),
            (60, 'blocos', True, 'Nade 60 blocos com a cabeça sempre dentro da lava. Subir para fora recomeça.'),
            (50, 'de fôlego', True, 'Numa terra de neve ou gelo, sopre até restar menos de um quarto das glândulas e espere ali até que encham. O corpo congelando não produz fogo. Sair recomeça.'),
            (60, 's', True, 'Depois da Erupção Instintiva, fique 60 s com um inimigo a até 24 blocos. Comer, beber poção ou recuperar mais de 2 corações recomeça.'),
            (100, 'blocos', True, 'Em pleno voo, agache olhando para baixo e mergulhe 100 blocos de asas fechadas. Só as abra a menos de 15 do chão.'),
            (400, 's', True, 'Funde o covil abaixo da altura 0 ou acima da 150 e passe nele 400 s de uma mesma noite, sem dormir. Sair recomeça.'),
            (3, 'mundos', False, 'Junte a até 8 blocos do Coração de Brasa um bloco de metal ou gema da superfície, um de quartzo, netherita ou pedra luminosa do Nether e um de púrpura, ovo ou cabeça de dragão do End.'),
            (5, 'biomas', True, 'Cruze cinco biomas num só voo. Tocar o chão ou a água recomeça.'),
            (3, 'lugares', False, 'Pouse voando em três lugares do Nether, a pelo menos 500 blocos um do outro.'),
            (3, 'passos', True, 'Num só voo: desça 80 blocos, siga por 40 a menos de 5 do chão e suba 40. Pousar recomeça.'),
            (5, 'inimigos', True, 'Voando, com o Fogo Interior cheio, acerte cinco inimigos com um único sopro.'),
            (300, 's', True, 'Some 300 s de voo a céu aberto sob uma tempestade de raios. Tocar o chão ou a água recomeça.')]},
    'demon': {
        1: [(60, 's', True, 'Mergulhe na lava e fique nela por 60 s seguidos. Sair recomeça a conta.'),
            (20, 's', True, 'Sele o Pacto Infernal, acerte ao menos um inimigo e esteja vivo 20 s depois.'),
            (3, 'noites', False, 'Durma até o amanhecer a até 6 blocos do mesmo fogo. Se ele se apagar, a conta recomeça.'),
            (1, 'fortaleza', False, 'Entre numa fortaleza do Nether.'),
            (3, 'inimigos', False, 'De mão vazia, ponha fogo no chão com o Toque Infernal e deixe três inimigos se queimarem nele, sem o Pacto selado.')],
        2: [(1200, 's', True, 'Passe 20 minutos seguidos no Nether. Sair ou morrer recomeça.'),
            (2, 'passos', True, 'Lute sob a tempestade até a brasa se apagar e seque enquanto a luta continua.'),
            (4, 'velas', False, 'Acenda um fogo das almas e quatro velas a até 4 blocos dele. Fique por perto até o altar ser reconhecido.'),
            (3, 'terras', False, 'Pise em três biomas diferentes do Nether.'),
            (2, 'pactos', True, 'Sele o Pacto Infernal duas vezes na mesma noite sem morrer.')],
        3: [(100, '%', True, 'Entre na lava com metade da vida ou menos e fique até a vida encher. Comer, beber poção ou sair recomeça.'),
            (1, 'Ignição', False, 'Chegue ao fim de uma Ignição Infernal, sem que a água a apague, com 3 corações ou menos.'),
            (3, 'noites', False, 'Visite o mesmo altar, com o fogo das almas e as quatro velas acesas, em três noites seguidas.'),
            (2, 'passos', True, 'Entre num bastião, fique 30 s lá dentro e saia. Correr em qualquer momento recomeça.'),
            (4, 'inimigos', True, 'Termine uma Ignição Infernal com quatro inimigos em chamas a até 8 blocos.')]},
    'ent': {
        1: [(20, 'de fartura', True, 'Com metade da fome ou mais vazia, fique ao sol até a fome acabar. Comer qualquer coisa recomeça.'),
            (1, 'fogo', False, 'Depois de arder por 2 s, entre na água com pelo menos metade da vida.'),
            (10, 'árvores', False, 'Plante mudas com as próprias mãos. Cada uma conta quando vira árvore.'),
            (5, 'plantas', False, 'Use o Toque da Vida em cinco espécies diferentes de planta ou muda.'),
            (3, 'criaturas', True, 'Prenda três criaturas com um só chamado das Raízes Predatórias.')],
        2: [(1200, 's', True, 'Passe 20 minutos seguidos com 50 ou mais de seiva.'),
            (30, 's', False, 'Some 30 s enraizado, contando só os momentos logo depois de levar um golpe.'),
            (3, 'espécies', False, 'Plante três espécies de muda a até 24 blocos umas das outras e deixe que virem árvore.'),
            (3, 'florestas', False, 'Pise em três biomas de floresta diferentes.'),
            (100, '%', True, 'Com metade da vida ou menos, recupere tudo parado sobre a terra ou de raízes cravadas. Comer, beber poção ou se curar andando recomeça.')],
        3: [(100, 'de seiva', True, 'Deixe a seiva cair a 20 e encha até 100 só com a chuva. Beber ou entrar na água recomeça.'),
            (60, 's', True, 'Lute por 60 s seguidos com 15 de seiva ou menos, dando ou levando golpes ao menos a cada 10 s.'),
            (3, 'dias', False, 'Junte cinco espécies de flor a até 6 blocos e volte ao mesmo jardim em três dias seguidos.'),
            (3, 'matas', False, 'Encontre um pântano, uma selva e uma floresta escura.'),
            (2, 'passos', True, 'Prenda cinco criaturas de uma vez e chegue a 16 blocos dali sem ferir ninguém.')]},
    'elfo': {
        1: [(240, 's', False, 'Some 240 s de corrida durante a noite, sem nenhuma peça de metal no corpo. Vestir metal recomeça.'),
            (3, 'inimigos', True, 'Atraia três inimigos ao mesmo tempo e faça todos perderem você de vista, sem dar nem levar golpe.'),
            (3, 'noites', False, 'Durma até o amanhecer com o céu ou só folhas acima da cama, em três noites.'),
            (2, 'luas', False, 'No começo da noite, a céu aberto, olhe para onde a lua nasce. Vale uma por noite, em biomas diferentes.'),
            (10, 'flechas', True, 'Acerte dez disparos em alvos vivos. O terceiro erro recomeça a conta.')],
        2: [(200, 'blocos', True, 'Ande 200 blocos dentro de uma floresta escura sem luz nas mãos. Sair dela recomeça.'),
            (3, 'inimigos', False, 'Quando um inimigo o ferir de perto, acerte uma flecha nele em até 10 s, sem golpeá-lo à mão.'),
            (40, 'blocos', False, 'Construa com 40 blocos acima da altura 120, num mesmo lugar. Esse passa a ser o seu mirante.'),
            (2, 'ruínas', False, 'Entre em duas ruínas, templos ou torres abandonadas diferentes.'),
            (40, 'blocos', False, 'Acerte uma flecha num alvo vivo a 40 blocos ou mais.')],
        3: [(2, 'passos', True, 'Desça abaixo da altura 0, sem céu, e volte à superfície sem segurar nem pôr luz alguma.'),
            (60, 's', True, 'Com três inimigos atrás de você a até 12 blocos, passe 60 s sem levar golpe.'),
            (8, 'flores', False, 'Plante oito flores a até 8 blocos do mirante, com uma luz acesa entre elas, e visite o lugar.'),
            (1, 'lua', False, 'Em noite de lua cheia, a céu aberto, esteja na altura 150 ou mais.'),
            (5, 'presas', True, 'Marque cinco presas diferentes numa mesma noite. Ferir alguém de perto recomeça.')]},
    'fallen': {
        1: [(3, 'espécies', False, 'Da segunda era em diante: abra o Vazio e segure até a última batida com um inimigo dentro. Cada espécie conta uma vez.')],
        2: [(3, 'espécies', False, 'Da quinta era em diante: seja ferido por quem está preso no Vazio, aguente e feche-o antes do fim. Cada espécie conta uma vez.')],
        3: [(2, 'inimigos', False, 'Da oitava era em diante: com o Vazio aberto, seja ferido por um grande inimigo, feche-o antes do fim e revide em até 5 s.')]},
}

# What each form carries. "Name: text"; a later line with the same name replaces the earlier one; LIFTS drops the name for good.
BURDENS = {
    'draconico': {
        0: ['Fogo encharcado: na água o corpo fica muito lento e o ar acaba na hora', 'Fome de dragão: tudo o que você faz gasta 50% mais comida',
            'Carnívoro: só carne e peixe alimentam', 'Garganta ocupada: ao puxar o ar você não golpeia nem atira, e soprando mal consegue andar'],
        2: ['Asas e metal: armadura pesada torna o voo lento e cansativo; pesada demais, prende você ao chão'],
        3: ['Erupção: consome 30 do fôlego das glândulas'],
        10: ['Mãos de dragão: não usa armas, armadura nem mochila', 'Depois da Encarnação: glândulas vazias e 3 minutos sem sopro']},
    'demon': {
        0: ['Brasa Apagada: na água, ou após 5 s sob tempestade, você fica fraco, lento e no escuro', 'Profano: o sagrado fere 50% mais, até quando cura',
            'Fome Infernal: tudo o que você faz gasta 50% mais comida', 'Carnívoro: só carne alimenta, e a podre alimenta melhor', 'Magia de água: causa muito mais dano',
            'Preço do Pacto: 3 corações por vez'],
        2: ['Ignição: queima a sua comida enquanto arde e se apaga na água'],
        10: ['Mãos de rei: não usa armas, armadura nem mochila', 'Depois da Encarnação: 3 minutos apagado, sem Pacto nem Ignição']},
    'ent': {
        0: ['Corpo Inflamável: fogo, lava e magia de fogo ferem 50% mais, e as chamas duram mais', 'Corpo Lenhoso: golpes de machado ferem 50% mais',
            'Sede: com 15 de seiva ou menos você fica lento e fraco; seco, a madeira racha', 'Só vegetais: carne e peixe não alimentam'],
        10: ['Corpo de tronco: lento, não usa armas, armadura nem mochila', 'Depois da Encarnação: a seiva cai a 10 e as raízes dormem por 3 minutos']},
    'elfo': {
        0: ['Corpo leve: 1 coração a menos', 'Peso do metal: cada peça de armadura de metal tira de 3% a 10% da velocidade',
            'Ouvido Sensível: explosões a até 10 blocos atordoam por 4 s'],
        3: ['Fragilidade: golpes de perto ferem 15% mais'],
        10: ['Corpo de luar: não usa armadura nem mochila', 'Depois da Encarnação: 3 minutos sem marca nem foco']},
    'fallen': {
        0: ['Falsa Cura: comida, poção e magia curam só metade', 'Peito partido: a morte leva toda a essência', 'Fome do Vazio: abri-lo consome comida e 3 de essência por segundo'],
        1: ['Falsa Cura: comida, poção e magia curam 60%'], 2: ['Falsa Cura: comida, poção e magia curam 70%'], 3: ['Falsa Cura: comida, poção e magia curam 80%'],
        7: ['Falsa Cura: comida e poção curam 85%'],
        10: ['Corpo vazio: não usa armas, armadura nem mochila', 'Depois da Encarnação: essência zerada e 3 minutos sem o Vazio']},
}
LIFTS = {'elfo': {1: 'Corpo leve', 3: 'Peso do metal'}}

HOW = [
    ('Viva', 'Cada forma pede feitos próprios da sua raça. Escolha quais viver: não é preciso cumprir todos, e cada um vale uma só vez na vida.'),
    ('Varie', 'Os feitos têm naturezas: Corpo, Instinto, Território, Descoberta e Domínio. A forma seguinte exige mais de uma.'),
    ('Espere amanhecer', 'Um feito vivido ainda precisa assentar no corpo. Só um assenta por vez: a cada amanhecer rumo à segunda forma, a cada dois rumo à terceira e a cada três rumo ao Ápice.'),
    ('Desperte', 'Quando houver lembranças bastantes, o chamado acende nesta tela. A mudança só acontece quando você aceita.'),
    ('O que se perde', 'Morrer ou parar desfaz a tentativa em curso, nunca o que já foi vivido. O que sobra pode servir uma vez à forma seguinte.')]
HOW_FALLEN = [
    ('Uma prova por forma', 'Quem perdeu o coração não amadurece como os outros. Cada forma guarda uma única prova, vivida com o Vazio aberto.'),
    ('Espécies diferentes', 'O peito não se lembra duas vezes do mesmo tipo de inimigo. Procure outros.'),
    ('A era certa', 'As provas só despertam quando o mundo chega à segunda, à quinta e à oitava era.'),
    ('A mudança', 'Cumprida a prova, o corpo se refaz na hora, sem esperar o amanhecer.')]
