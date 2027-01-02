# Corações tomados: plano para o Coração Caído

Proposta em revisão; os três pontos em aberto foram decididos pelo Arthur em 27/12/2026 e já estão no texto. 
**Estado em 28/12/2026:** as regras, os 48 dons e maldições, o sangue, a sede e o visual foram publicados na 1.0.135. Também entraram os acordes, a cor do Vazio pela natureza e os corações na tela da linhagem. Faltam o terceiro e o quarto lugar,
que dependem de formas que ainda não existem no jogo. O que foi visto funcionando está em [Provas](#provas).

A tabela dos 48 é escrita por `gen_taken.py`: mude lá, nunca aqui. O mesmo arquivo escreve os textos do jogo e a natureza que o código lê; os
efeitos ficam em `tier/TakenGifts.java`.

## A ideia

O Coração Caído não tem coração, então usa o dos outros. Ele come o coração de um chefe, o coração aparece em 3D no buraco do
peito e passa a mandar no corpo: dá um dom, cobra uma maldição e decide se ali corre sangue. Morreu, perdeu.

## Regras

1. **Comer guarda.** Para as outras raças o coração continua como hoje: efeitos por alguns minutos. No Coração Caído esses efeitos
   passageiros saem, e entram o dom e a maldição, que duram até a morte.
2. **Os lugares crescem cada vez mais devagar**, como em Fibonacci: 1 no Oco, 2 no Fragmentado, 3 no Relicário (quinta forma) e 4 na
   oitava. Entre uma e outra nada muda. Os corações dividem o peito em partes iguais.
3. **Peito cheio:** comer outro troca o mais antigo. O item avisa antes qual vai sair. O que sai se desfaz, não volta para a bolsa.
4. **Morreu, perdeu tudo:** corações, dons, maldições, sangue e sede. Totem que impede a morte preserva.
5. **Repetido não soma.** Dois corações do mesmo chefe não são aceitos.
6. **Coração que é ingrediente da forja** continua pedindo agachar para comer, com o aviso de hoje.
7. **Vale a era:** só bate no peito coração de era que o mundo já alcançou.
8. Trocar de raça apaga os corações. Sair e voltar ao jogo não.

## Naturezas: o que o corpo passa a ser

Cada coração pertence a uma de sete naturezas. É ela que define as regras do corpo, em vez de 48 exceções soltas no código.

| Natureza | Corações | Tem sede | Pode virar vampiro ou lobisomem | O Vazio aberto muda para |
|---|---:|---|---|---|
| *Nenhum coração* | | não | não | violeta de hoje |
| Sangue | 10 | sim | sim | osso e carne viva, vermelho |
| Mar | 6 | sim | sim (menos Cornelia) | gotas subindo, azul |
| Fogo | 6 | não | só Ashlord | brasa, laranja |
| Morte | 11 | não | não | pó de osso, cinza |
| Pedra e metal | 6 | não | não | faísca, bronze |
| Seiva | 4 | sim | não | folhas, verde |
| Vazio | 5 | não | só o Dragão do Fim | o visual de hoje, violeta |

Sem coração nenhum ele deixou de sentir sede (antes sentia, como as outras raças).

Com duas naturezas, vale o que habilita: se uma tem sede, o corpo tem sede; se uma tem sangue, pode ser mordido.

## Vampiro e lobisomem

- **Barão Vampiro** transforma na hora, no primeiro nível de vampiro. **Lobisomem Alfa** faz o mesmo com o lobisomem.
- Os outros corações com sangue só **permitem**: ele ainda precisa ser mordido ou beber, como qualquer um.
- Barão e Lobisomem Alfa juntos: o corpo só aceita um sangue. Vale o comido por último, e o outro fica só com dom e maldição menores.
- Morreu ou perdeu o último coração com sangue: deixa de ser vampiro, e o nível alcançado **adormece**. Um coração com sangue sozinho não o
  acorda: ele volta quando o corpo virar vampiro de novo, por mordida com um coração que tenha sangue, ou comendo outro Barão Vampiro.
  O mesmo vale para o lobisomem.

## Os 48 corações

Dom e maldição de cada um. A força do dom cresce pouco com a era do chefe; a maldição não encolhe.

### Sangue

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Barão Vampiro | 1 | O sangue da noite acorda em você na mesma hora: você se torna vampiro. | O sol te queima mesmo de chapéu, até restarem 2 corações. Só sangue mata a sua fome. |
| Lobisomem Alfa | 1 | A fera da lua acorda em você na mesma hora: você se torna lobisomem. | Na noite de lua cheia a fera toma o corpo: as mãos não abrem baús nem seguram armas. |
| Skor, o Yeti | 2 | O frio não te congela, e a neve fofa sustenta seus pés. | No calor do deserto e do Nether, a fome gasta o dobro. |
| Ciclope | 2 | Golpes seguidos no mesmo alvo ferem 15% mais. | Você só enxerga bem no centro: o que vem dos lados e das costas fere 15% mais. |
| Minotauro | 4 | Correr por 3 s junta uma investida: o primeiro inimigo no caminho leva 2 corações de dano e voa longe. | Em corredor estreito e sem céu você perde o rumo e anda 15% mais devagar. |
| Frostmaw | 4 | A cada 4 s, um golpe firme solta uma rajada de gelo que fere e atrasa quem está em volta do alvo. | O sono não te descansa: você acorda fraco por 2 min. |
| Krampus | 4 | Um em cada cinco inimigos que você mata larga algo a mais. | Ele cobra o presente: a cada amanhecer, 3 de fome a menos. |
| Amarok | 6 | Você corre 10% mais, e outros 10% à noite. | Ferido, você uiva sem querer e chama os inimigos a até 24 blocos. |
| Inverno Cativo | 4 | Abaixo de 40% da vida, o inverno sai do seu peito: quem está a até 5 blocos congela por 2 s. Repousa 90 s. | O que passou pelo fogo já não te serve: carne e peixe assados alimentam 30% menos. |
| Umvuthi | 5 | Sob o sol aberto, meio coração volta a cada 6 s. | No escuro total, a luz do peito te entrega: os inimigos a até 24 blocos te enxergam. |
| Sirok, o Verme da Areia | 3 | Você cava terra e areia duas vezes e meia mais rápido. | Seu passo é pesado: agachar não esconde mais você. |

### Mar

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Capitã Cornelia | 2 | Você respira debaixo da água. | Cada dia inteiro sem tocar água custa 1 coração, até 3. Molhar-se devolve todos. |
| Mãe do Labirinto | 2 | Debaixo da água, você enxerga até o fundo. | Longe da água, um golpe faz o mundo ondular por alguns segundos. |
| Scylla | 6 | Na água ou na chuva, a cada 3 s um golpe solta uma descarga que salta para outro inimigo. | Na tempestade, os raios procuram por você. Nunca tiram seus 2 últimos corações. |
| Leviatã | 6 | Na água, você resiste a 15% do dano. | Fora dela, a sede chega duas vezes mais rápido. |
| Nerakyss, o Kraken | 6 | Agache e chame o Vazio mirando um inimigo a até 8 blocos: um tentáculo o arrasta até você. Repousa 30 s. | Barco nenhum te aguenta: em 5 s ele te larga na água. |
| Serpente Marinha | 6 | Você nada 30% mais rápido. | Fogo te fere 25% mais. |
| Sino dos Afogados | 3 | O inimigo que você derruba dobra o sino: você e os companheiros a até 12 blocos recuperam 1 coração. Repousa 20 s. | Depois da badalada os braços pesam: por 4 s, seus golpes ferem 20% menos. |

### Fogo

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Ignis | 4 | Seus golpes põem fogo no alvo por 3 s. | Mergulhar apaga você: meio coração por segundo, até restarem 2. |
| Monstruosidade de Netherite | 4 | Nada te empurra. | Você anda 10% mais devagar, e 20% na chuva. |
| Sentinela Chamuscada | 4 | Fogo e lava ferem só metade. | Seus passos deixam cinza, e os inimigos te percebem de 30% mais longe. |
| Ashlord | 4 | Fogo não te fere, e a lava fere só metade. Ali corre sangue: você pode ser mordido. | Carne e peixe crus queimam na sua mão: só desce o que passou pelo fogo. |
| Forja | 8 | Cada golpe certeiro, sem 3 s de pausa, acelera o compasso: o seguinte fere 3% mais, até 18%. | Perdido o compasso, o ferro esfria: por 6 s seus golpes ferem 15% menos. |
| Eco de Tyros | 5 | Com menos de metade da vida, você fere 15% mais. | Cada golpe dado nesse estado também gasta a sua fome. |
| Abaddon | 6 | Você fere 12% mais, sempre. | Toda cura chega 20% menor. |
| Último da Vigília | 3 | Com um companheiro a até 12 blocos, tudo te fere 12% menos. | Sem ninguém por perto, tudo te fere 10% mais. |

### Morte

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Rei Anão | 1 | Debaixo da terra, você minera 15% mais rápido. | Cobiça: ao trocar o que tem na mão, seus dedos demoram 1 s para largar, e os golpes saem fracos. |
| Invocador Supremo | 1 | A cada 60 s, um inimigo que você mata se ergue como esqueleto e luta por você durante 30 s. | Lobos sem dono te atacam assim que sentem o cheiro. |
| Charro Negro | 1 | À noite, sua montaria corre 20% mais. | Todo aldeão cobra 25% mais caro de você. |
| Rei Morto | 3 | O primeiro golpe em cada inimigo fere 20% mais. | Poção de cura ou de regeneração te queima por dentro: 2 corações, sem tirar os 2 últimos. |
| Lich Noturno | 3 | No ar, segure o passo agachado e você desce devagar. | A luz do dia apaga o que você guardou: 1 de essência por minuto sob o sol. |
| Helvar | 3 | Erguer o escudo no instante do golpe devolve 40% dele a quem o deu. | Correr por 5 s com um inimigo no encalço te enfraquece. |
| Wither | 4 | Seus golpes apodrecem o alvo por 3 s. | Sua carne também apodrece: parado por 30 s, você perde meio coração a cada 10 s, até restarem 5. |
| Maledictus | 5 | Agache e chame o Vazio com um inimigo na mira, a até 6 blocos: você o atravessa num passo. Repousa 20 s. | O espelho cobra: um em cada dez golpes seus volta com um quarto da força. |
| Lich do Pavor | 5 | Mortos-vivos comuns te ignoram até você ferir um deles. | Nenhum fogo te aquece: em lugar gelado, o frio pesa nas pernas e embaça a vista. |
| Rainha do Pavor | 6 | Quem te fere de perto fica lento por 2 s. | O calor do Nether e do deserto tira 2 corações enquanto durar. |
| Remanescente Antigo | 3 | Areia nenhuma te atrasa, e você ganha 2 de armadura. | Seu corpo só se refaz sozinho quando você está parado. |
| Rei da Última Gota | 5 | Abaixo de 30% da vida, quem te fere de perto afunda na areia e não sai do lugar por 2 s. Repousa 15 s. | Sua garganta é pó: tudo o que você bebe demora o dobro para descer. |

### Pedra e metal

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Égide de Guerra | 2 | Machado nenhum derruba o seu escudo. | Depois de aparar um golpe, 2 s de passo pesado. |
| Colosso Ferroso | 1 | O que vem pela frente fere 10% menos. | O que vem pelas costas fere 20% mais. |
| Manopla do Nether | 4 | Cada quarto golpe é um soco que arremessa. | Mãos pesadas: o arco demora 25% mais para armar. |
| Tongbi, o Escultor | 5 | Pedra se quebra na sua mão vazia como sob uma picareta. | Você cai como pedra: a queda fere 50% mais. |
| Construto de Engrenagens | 5 | Cada inimigo morto conserta um pouco o que está na sua mão. | Você precisa de corda: um dia inteiro sem pó de redstone na bolsa e o passo emperra, 15% mais lento. |
| Peso do Céu | 7 | Caia agachado de 4 blocos ou mais e você pousa como a estrela: a queda não te fere, e quem está a até 4 blocos leva 3 corações e voa longe. Repousa 30 s. | O céu ainda pesa nos seus ombros: seus saltos são mais baixos, e a queda de quem não se agacha fere 30% mais. |
| Arauto | 6 | Agache e chame o Vazio mirando um inimigo a até 20 blocos: um raio de 4 corações o atinge. Repousa 45 s. | Depois do raio você superaquece: 5 s de passo muito pesado. |

### Seiva

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Lorde Cabeça de Abóbora | 2 | À noite, criaturas fracas fogem de você. | Machado te fere 30% mais. |
| Guardião de Gaia | 5 | De pé sobre a grama e sem lutar, meio coração volta a cada 6 s. | Longe do verde, no Nether, no Fim ou debaixo da terra, seu corpo não se refaz sozinho. |
| Flor do Vazio | 5 | Espinhos: quem te fere de perto leva 15% de volta. | Você desabrocha: ao cair abaixo de metade da vida, o próprio veneno te toma por 4 s. |
| Rainha das Orquídeas | 2 | Você salta mais alto, e as abelhas por perto te defendem. | Na neve e no frio, seus golpes perdem 15% da força. |
| Fome de Palha | 4 | Parado por 3 s, você é só palha: as criaturas te notam de um terço da distância. | Palha queima: o fogo te fere 30% mais. |

### Vazio

| Coração | Era | Dom | Maldição |
|---|---:|---|---|
| Dragão do Fim | 7 | Você ganha 2 corações. Ali corre sangue: você pode ser mordido. | Cristais que explodem e flechas de luz ferem 50% mais. |
| Guardião do Ender | 7 | Projéteis ferem 20% menos. | Cada salto de pérola custa 2 corações, sem tirar os 2 últimos. |
| Warden | 7 | No escuro, você sente quem se move a até 16 blocos. | Em lugar claro, a vista escurece. |
| Doppelganger Sombrio | 7 | A cada 90 s, um golpe erra você e acerta a sombra. | Uma vez por noite, a sua sombra se ergue e te ataca. |
| Que Dormia na Pedra | 8 | O que atiram em você pela frente volta a quem atirou. Repousa 8 s. | Depois de cada uma o olho se fecha: por 4 s você mal enxerga e anda devagar. |
| Obsidilith | 8 | Parado, nada te empurra e você ganha 4 de armadura. | Você não nada: na água, afunda. |

### O que mudou em relação ao plano, e por quê

| Coração | Era no plano | Ficou | Motivo |
|---|---|---|---|
| Minotauro | bússola e mapa não funcionam | 15% mais lento em corredor | o mapa é de outro mod |
| Frostmaw | não consegue dormir | dorme, mas acorda fraco | não dormir impediria a noite de passar para todos |
| Kraken | o barco afunda | o barco o larga na água | afundar destruiria o barco e o que há nele |
| Ashlord | fogo não fere | fogo não, lava pela metade | imunidade a lava na quarta era seria demais |
| Rei Morto | terreno sagrado e cura ferem | só poção de cura ou regeneração | não existe "terreno sagrado" para medir |
| Colosso | armadura pela frente | 10% menos pela frente, 20% mais pelas costas | armadura não tem lado no jogo |
| Guardião do Ender | pérola e portal pequeno | só a pérola | os portais são de vários mods |
| Obsidilith, Construto, Lich Noturno | sem número | com número | faltava no plano |

Os poderes que pedem um alvo (Kraken, Maledictus, Arauto) saem com agachar + a tecla do Vazio; sem alvo na mira, a tecla mostra o que falta,
como antes. Para cuidar do servidor: `/heartforge coracoes <quem> ver | dar <coração> | tirar | ritmo <0-3>` (só administração).

## Acordes: dois corações que se entendem

Além dos dois dons e das duas maldições, alguns pares de naturezas ganham um efeito próprio. O item avisa antes qual acorde vai se formar. Os outros funcionam normalmente, sem acorde.

| Par | Acorde | Efeito |
|---|---|---|
| Sangue + Morte | Sangue Fúnebre | Ferir um morto-vivo, ou quem está apodrecendo, devolve um pouco de vida: até meio coração a cada 3 s. |
| Sangue + Fogo | Febre | Ferido, seus golpes ficam 8% mais rápidos por 4 s. |
| Sangue + Mar | Maré Alta | Em noite de lua cheia, a fome gasta metade. |
| Sangue + Seiva | Enxerto | Comer fruta, baga ou legume devolve meio coração, uma vez a cada 10 s. |
| Mar + Fogo | Vapor | Entrar na água solta uma nuvem: por 4 s, os inimigos a até 5 blocos te perdem de vista. Repousa 30 s. |
| Mar + Pedra e metal | Âncora | Parado, nada te empurra. |
| Fogo + Pedra e metal | Forja | Sua armadura se gasta 25% menos. |
| Morte + Vazio | Silêncio | Agachado, as criaturas só te notam 25% mais de perto. |
| Seiva + Morte | Adubo | O inimigo que você mata faz crescer até três pés da plantação em volta. Repousa 5 s. |
| Pedra e metal + Vazio | Gravidade | Quem o Vazio aberto prende fica preso 1 s a mais. |

## Balanceamento

Hoje os efeitos do coração são fortes porque acabam logo (até resistência III). Permanentes, seriam absurdos. Por isso:

| | Hoje, comendo | No peito |
|---|---|---|
| Duração | 3 a 10 min | até a morte |
| Teto de dano a mais | força III | +15%, quase sempre com condição |
| Teto de defesa | resistência III, cerca de 60% | 15 a 20%, com condição |
| Preço | 1 a 3 min de efeito ruim | maldição o tempo todo |
| Vários corações | os efeitos somam | dano a mais somado no máximo +20% com dois e +25% com três ou quatro; defesa no máximo 20%; maldições sempre inteiras |

- A raça tem 7 a 11 corações de vida e cura reduzida; as outras têm 10 a 13. O espaço para os dons é essa diferença.
- Coração custa derrubar o chefe de novo a cada morte. É a raça que mais perde ao morrer, e isso paga a versatilidade.
- **Evolução não muda:** continua por lembranças, nunca por abates. Entra uma lembrança opcional: carregar três naturezas
  diferentes, cada uma por um amanhecer. Ninguém fica preso sem ela.
- Nenhuma maldição apaga item, impede sair de um lugar ou mata sozinha. Todas param em um limite.

## Visual

- **48 esculturas em voxel**, no estilo das que já existem, seguindo o desenho de cada ícone. O ícone da bolsa continua o de hoje.
- **Na mão** aparece a escultura, para você e para quem olha.
- **No peito** o coração sai do escuro da cavidade: o meio vem à luz, as bordas e o fundo somem na sombra, as costelas passam na frente. E bate. Cada um do seu jeito: o de engrenagens gira, o do Wither bate três vezes, o de
  Ignis queima, o do Construto trava e volta.
- **Dois, três ou quatro corações:** cada um guarda o seu lado e eles crescem um no outro, sem linha e sem corte. Numa fronteira torta, a forma
  de um incha ou afunda até virar a do outro, e as cores vão junto (aprovado em 28/12/2026; a costura de luz foi recusada).
- **Volume:** o meio passa das costelas, cada costela marca a carne em vez de atravessar, e nervos escuros prendem o coração ao fundo.
- **Com peitoral** o coração aparece por cima da armadura, como já acontece hoje. Se algum peitoral atrapalhar, o coração tem prioridade.
- **Na tela da linhagem (O)** há uma aba "Corações", a primeira para quem tem a raça: um cartão por coração com o retrato vivo, a natureza, o
  dom e a maldição, e embaixo o acorde. Com coração no peito a tela já abre nela.
- **Na interface** ficam os ícones dos corações que batem. Segurar Alt+O mostra dom, maldição e acorde sem abrir tela; ao comer, o mesmo
  cartão aparece sozinho por 9 s. Com o chat aberto, passar por cima mostra e clicar leva à aba. O lugar se arrasta na tela H, como o medidor
  da forja, e fica em `config/heartforge/coracoes.txt` (nunca vai para o pack).
- Ao comer: a cavidade se abre, o coração voa da mão, encaixa e dá a primeira batida. Ao morrer: ele se parte e apaga.

## Limites técnicos

| | Limite |
|---|---|
| Tamanho somado ao pack | 1 MB no total, os 48 juntos (não é 1 MB cada) |
| Faces por peito | cerca de 450 (ver nota) |
| Queda de FPS com a única pessoa da raça na tela, com quatro corações | 1% |
| Memória | só carrega os corações que alguém por perto está usando |
| Rede | uma mensagem ao mudar ou ao se aproximar, nada por instante |

Medido nas 48 esculturas (28/12/2026, 64 voxels de lado, `coracoes.py`): forma e cores comprimidas somam 424 KB, dentro do limite. Os corações
juntos não ocupam espaço: o jogo os funde a partir do volume inteiro.

Cada camada de voxels é **um retângulo com recorte transparente**, e não uma face por mancha de cor: o desenho sai igual, voxel por voxel, com
394 a 458 faces por peito, contra 4.500 a 6.900 da primeira versão. O peito também não é
desenhado na passada de sombra do shader, porque fica dentro do corpo e a sombra dele não aparece. Medida em [Provas](#provas).

Colisão: um teste automático passa cada coração, inteiro e cortado, pelas 11 formas e por todas as animações, e falha se um voxel
atravessar corpo, costela, armadura ou outra metade.

## Riscos

| Risco | Como evitar |
|---|---|
| Sair do vampirismo no meio de um poder (morcego, caixão) | encerrar o poder antes e testar cada caso |
| Nível de vampiro perdido por erro | guardar cópia antes de mexer e só apagar depois de devolver |
| Atualização do mod de vampiros mudar por dentro | integração opcional: se falhar, a raça segue sem ela e avisa no registro |
| Efeito que sobra depois da morte | tudo é recalculado a partir da lista de corações, nunca somado e subtraído |
| Regra duplicada entre servidor e tela | os textos saem da mesma tabela que o código lê |

## Etapas

1. **Amostra visual:** Barão, Wither, Ignis, Kraken, Construto e Gaia; inteiros, na mão, no peito, em pares e em quatro. O tamanho real em KB vai junto. **Para aqui e espera aprovação.**
2. **Regras:** guardar, trocar, perder, sede, sangue, vampiro e lobisomem, com esses seis.
3. **Os outros 42**, em três levas, com imagens de cada leva.
4. **Acordes**, cor do Vazio por natureza e tela da linhagem.
5. **Provas:** morrer, totem, reconectar, trocar de dimensão e de raça, duas pessoas juntas, servidor sem permissões, colisão, FPS e tamanho.
   Só depois disso se fala em publicar.

## Provas

Medido em cliente leve (só este mod e o que ele exige), com `heartforge-pack-tools/teste/roteiros/coracoes-tomados-*.txt`. Golpe de 10 em alvo de
100 de vida, salvo quando dito.

| O quê | Medido |
|---|---|
| Sem coração / Abaddon / Rei Morto (1º e 2º golpe) / Ciclope (1º e 2º) | 10 / 11,2 / 12 e 10 / 10 e 11,5 |
| Abaddon + Rei Morto, teto de 20% | 12, e não 13,2 |
| Tyros abaixo da metade / Orquídeas no frio | 11,5 / 8,5 |
| Colosso, golpe de 10 pela frente e pelas costas | 9 e 12 |
| Leviatã na água / Guardião do Ender, projétil / Serpente, fogo de 8 | 8,5 / 8 / 10 |
| Machado com a Cabeça de Abóbora / queda com o Escultor | 13 no lugar de 10 / 15 no lugar de 10 |
| Dragão do Fim | 24 para 28 de vida |
| Monstruosidade, Amarok de dia, Construto sem redstone por um dia | passo 0,09 / 0,11 / 0,085 (normal 0,10) |
| Limite das maldições: Barão ao sol, Wither parado, raio da Scylla, sombra do Doppelganger | param em 4 / 10 / 4 / 4 de vida |
| Krampus em 40 abates | 111 itens contra 98 |
| Kraken, alvo a 7 blocos | para a 1,6 bloco |
| Yeti no deserto: saciedade depois do mesmo esforço | 12, contra 16 sem ele |
| Cornelia dois dias seca / depois de se molhar | 20 / 24 de vida |
| Lich do Pavor: 5 s com um morto-vivo a 6 blocos / depois de feri-lo | nenhum dano / é atacado |
| Sangue Fúnebre | 0,8 de vida por vez, no máximo a cada 3 s (a cura da raça já descontada) |
| Febre / Maré Alta / Forja em 40 golpes | 4,00 para 4,32 golpes por segundo / 2 de saciedade no lugar de 4 / 31 de desgaste no lugar de 40 |
| Silêncio: inimigo a 24 blocos, você agachado | não vem; sem o acorde, vem |
| Sair do jogo e voltar, e ir ao Fim, com Barão e Dragão | corações, nível 4 de vampiro e vida iguais |
| Barão, Alfa, nível que dorme e volta, sangue de antes da raça devolvido | como nas regras |
| Um portador na tela, cliente leve | 612, 613 e 601 FPS sem corações; 612, 612 e 624 com dois |
| Um portador na tela, pack completo com shader (média de três) | dia: 64 sem, 62 com Leviatã e Ignis; noite: 72 sem, 78 com. A variação entre rodadas é maior que a diferença |
| O mesmo com o Barão, que faz do portador um vampiro | dia 56, noite 64: cerca de 12% a menos. É o preço de ser vampiro em qualquer raça: um humano foi de 160 para 122 na média de seis rodadas, cerca de 2 ms por quadro nos dois casos |
| Frostmaw: dormir uma noite | acorda com fraqueza por 2 min |
| Gravidade: lentidão de quem o Vazio prende | 47 instantes no lugar de 26, lidos logo após a batida |
| Servidor dedicado com o pack inteiro (192 mods) | sobe, 20 TPS, nenhum erro novo |

Observação: `hydra` está na lista de chefes, mas não tem coração como item; ficou de fora.
