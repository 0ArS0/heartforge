# Moradas dos guardiões

O que há em cada morada, o que se acha nela e o que anda lá embaixo. Os números de saque saem de
`python gen_moradas.py --conta <jars>` (conta, não medição); os dos geradores, da configuração deles.

## Onde muda o quê

| Assunto | Onde |
|---|---|
| Forma da parte de cima e do subsolo | `looks3d/lugar.py`, `looks3d/lugar_moradas.py` (as seis), `looks3d/lugar_nave.py` (a Forja) |
| Ferramentas do subsolo: salas, móveis, baús, geradores, conferência de caminho | `looks3d/lugar_fundo.py` |
| Saque e o que as criaturas vestem | `gen_moradas.py` |
| Como a morada entra no terreno | `guardian/Place.java` (campo `sunk`: quantas camadas ficam embaixo da terra) |
| Como a Forja é posta na dimensão dela | `guardian/Rift.java` |

Para refazer uma: `cd looks3d && python lugar.py torre` (sem nome, todas). Ele escreve `structure/moradas/<nome>.nbt`, acerta o
`sunk` no JSON da construção e diz, baú por baú e gerador por gerador, se dá para chegar a pé ("chega") ou só cavando.

## Mundos que já existem

As moradas já geradas **não mudam**, e nada nelas é apagado. Os modelos antigos continuam em `structure/guardian/` de propósito: uma
morada começada antes da atualização e terminada depois (os pedaços de terreno nascem aos poucos) guarda no mundo o nome do modelo
antigo e termina com ele. Só terreno novo recebe as novas. A Forja é posta na primeira vez que alguém entra nela: onde já
entraram, fica a antiga, com a porta antiga; onde ninguém entrou, nasce a catedral. Não apague `structure/guardian/`.

## O que há em cada uma

| Morada | Era | Em cima | Embaixo | Segredo |
|---|---|---|---|---|
| Torre da Última Chama | II | muralha com três torreões, panos rasgados, covas | cripta, arsenal, sala dos livros, cela | sala atrás do corredor desabado |
| Capela Afogada | III | sacristia, campanário com andares, casas da vila, barco, covas | galeria alagada de nichos, cisterna, cova onde o sino foi fundido | câmara seca, chega-se nadando |
| Círculo dos Nomes | IV | anel de pedras de fora, porta no monte | procissão congelada, salão de abóbada, sala dos nomes, gruta de gelo | atrás do gelo |
| Seara que Ninguém Colheu | V | celeiro, silo | porão do feno, sala da mesa posta, toca de raízes | sala atrás do feno |
| Poço do Fim da Estrada | VI | pavilhão de cúpula, colunata, ossada | cisterna de colunas, túmulo do rei, oficina do oleiro | dentro do gigante caído, por escada de mão |
| Praça Onde o Céu Caiu | VII | arco da cidade, bancas, hera | uma rua inteira soterrada, com oito casas | a lasca da estrela, atrás do entulho |
| Nave da Forja | VIII | catedral: oito fornalhas, canais de metal sob vidro, estátuas dos primeiros povos, martelo suspenso por correntes, bigorna, portas | sala dos moldes, celas, câmara da primeira companhia | fresta atrás das teias |

Na Forja não se quebra bloco: o segredo de lá é uma passagem, não uma parede.

## Saque

Três graus de baú: **comum** (o que estava por ali), **reserva** (o que guardavam) e **tesouro** (um por morada, escondido). O baú que
cada morada já tinha continua igual. Nenhum coração, nenhum frasco de sangue, nenhum equipamento acima de ferro, nada de chefe.

| Morada | Baú | Quantos | Ferro | Ouro | Esmeralda | Diamante | Maçã dourada | Encantado |
|---|---|---|---|---|---|---|---|---|
| Torre (II) | o que já existia | 1 | 2,71 | 1,44 | 0 | 0 | 0 | 1 |
| Torre (II) | comum | 8 | 0,41 | 0 | 0,09 | 0 | 0 | 0 |
| Torre (II) | reserva | 2 | 3,5 | 1 | 1,5 | 0 | 0 | 0,5 |
| Torre (II) | tesouro | 1 | 4,5 | 3,5 | 3 | 0,5 | 0,2 | 1,5 |
| **Torre (II)** | **tudo, uma pessoa** | | **17,48** | **6,94** | **6,73** | **0,5** | **0,2** | **3,5** |
| Capela (III) | o que já existia | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| Capela (III) | comum | 6 | 0,41 | 0 | 0,09 | 0 | 0 | 0 |
| Capela (III) | reserva | 2 | 3,5 | 1 | 1,5 | 0,15 | 0 | 0,5 |
| Capela (III) | tesouro | 1 | 5 | 4 | 3 | 0,8 | 0,25 | 1,5 |
| **Capela (III)** | **tudo, uma pessoa** | | **14,45** | **6** | **6,55** | **1,1** | **0,25** | **3,5** |
| Círculo (IV) | o que já existia | 1 | 2,12 | 1,13 | 0 | 0 | 0 | 1 |
| Círculo (IV) | comum | 4 | 0,41 | 0 | 0,09 | 0 | 0 | 0 |
| Círculo (IV) | reserva | 1 | 4 | 1,25 | 1,5 | 0,25 | 0 | 0,5 |
| Círculo (IV) | tesouro | 1 | 5,5 | 4,5 | 3,5 | 1,5 | 0,3 | 1,5 |
| **Círculo (IV)** | **tudo, uma pessoa** | | **13,26** | **6,88** | **5,36** | **1,75** | **0,3** | **3** |
| Seara (V) | o que já existia | 1 | 1,95 | 1,04 | 0 | 0 | 0 | 1 |
| Seara (V) | comum | 5 | 0,55 | 0 | 0,09 | 0 | 0 | 0 |
| Seara (V) | reserva | 1 | 4 | 1,25 | 2 | 0,35 | 0 | 0,5 |
| Seara (V) | tesouro | 1 | 6 | 5 | 3,5 | 1,5 | 0,35 | 1,5 |
| **Seara (V)** | **tudo, uma pessoa** | | **14,68** | **7,29** | **5,95** | **1,85** | **0,35** | **3** |
| Poço (VI) | o que já existia | 1 | 1,88 | 1,88 | 0 | 0 | 0 | 1 |
| Poço (VI) | comum | 6 | 0,55 | 0 | 0,09 | 0 | 0 | 0 |
| Poço (VI) | reserva | 1 | 4,5 | 1,5 | 2 | 0,5 | 0 | 0,5 |
| Poço (VI) | tesouro | 1 | 6,5 | 5,5 | 4 | 2 | 0,4 | 1,5 |
| **Poço (VI)** | **tudo, uma pessoa** | | **16,15** | **8,88** | **7,92** | **2,5** | **0,4** | **3** |
| Praça (VII) | o que já existia | 1 | 3,12 | 2,73 | 0 | 0 | 0 | 1 |
| Praça (VII) | comum | 8 | 0,55 | 0 | 0,09 | 0 | 0 | 0 |
| Praça (VII) | reserva | 1 | 4,5 | 1,5 | 2 | 0,9 | 0 | 0,5 |
| Praça (VII) | tesouro | 1 | 7 | 6 | 4 | 2,5 | 0,45 | 1,5 |
| **Praça (VII)** | **tudo, uma pessoa** | | **18,98** | **10,23** | **6,73** | **3,4** | **0,45** | **3** |
| Forja (VIII) | comum | 5 | 0,68 | 0 | 0,09 | 0 | 0 | 0 |
| Forja (VIII) | reserva | 2 | 5 | 1,75 | 2,5 | 1,5 | 0 | 0,5 |
| Forja (VIII) | tesouro | 1 | 7,5 | 6,5 | 4,5 | 3 | 0,5 | 1,5 |
| **Forja (VIII)** | **tudo, uma pessoa** | | **20,91** | **10** | **9,95** | **6** | **0,5** | **2,5** |

Cada pessoa tem a sua cópia do baú (Lootr), e quem abre depois do primeiro acha uns 70% (`tier/LootShares.java`): numa companhia de
cinco, multiplique por 3,8 para saber quanto entra no mundo.

Comparado com o que já existe (mesma conta, um baú):

| Baú | Ferro | Ouro | Esmeralda | Diamante | Maçã dourada | Arma ou armadura de diamante |
|---|---|---|---|---|---|---|
| Tesouro enterrado | 9,3 | 4,6 | 4,0 | 1,0 | 0 | 0 |
| Naufrágio, tesouro | 8,1 | 0,9 | 3,6 | 0,15 | 0 | 0 |
| Cidade do Fim | 2,8 | 3,2 | 0,4 | 1,1 | 0 | 1,0 |
| Cidade antiga | 0 | 0 | 0 | 0 | 0 | 0,5 |
| Dungeons Arise, aviário, tesouro | 8,9 | 8,9 | 2,0 | 0,2 | 0,5 | 0 |
| Dungeons Arise, complexo de minas, tesouro | 0 | 5,6 | 0 | 5,6 | 7,3 | 0,14 |
| Dungeons Arise, desafiante celeste, tesouro | 2,6 | 9,4 | 8,4 | 8,1 | 0 | 1,3 |
| **Tesouro da Torre (era II)** | 4,5 | 3,5 | 3,0 | 0,5 | 0,2 | 0 |
| **Tesouro da Praça (era VII)** | 7,0 | 6,0 | 4,0 | 2,5 | 0,45 | 0 |

- **O que paga por isso**: o caminho até lá embaixo passa pelas criaturas, e a morada é guardada.
- **O que impede abuso**: cada baú dá uma vez por pessoa; a morada inteira da última era vale menos diamante que **um** baú de tesouro
  do complexo de minas. Quem chega cedo a uma morada de era alta (elas nascem em qualquer era) leva no máximo uns 3,4 diamantes em média, e o
  equipamento de diamante continua preso à era dele.
- **Fragmento de netherite**: só no tesouro da Forja, 35% de um; quem chega lá já está na era VIII, e a Forja já paga 2 a 4.

## Criaturas

| Morada | Geradores | Quem | Distância do centro da luta |
|---|---|---|---|
| Torre | 2 | esqueleto, zumbi | 41 e 42 |
| Capela | 2 | afogado | 14 (embaixo, atrás de pedra) e 45 |
| Círculo | 2 | errante | 29 e 31 |
| Seara | 2 | zumbi, aranha | 29 e 29 |
| Poço | 3 | zumbi do deserto | 31, 31 e 40 |
| Praça | 3 | esqueleto do brejo (2), zumbi | 23, 24 e 38, sob a praça |
| Forja | 3 | esqueleto wither (2), cubo de magma | 30, 36 e 36 |

| | Gerador comum do jogo | Moradas | Forja |
|---|---|---|---|
| Espera entre levas | 10 a 40 s | 20 a 45 s | 30 a 60 s |
| Criaturas por leva | 4 | 2 | 2 |
| Máximo por perto | 6 | 4 | 3 |
| Só trabalha com alguém a | 16 blocos | 12 blocos | 12 blocos |
| Teto por hora (conta) | 576 | 222 | 160 |

- Uma tocha perto apaga o gerador (luz de bloco acima de 7), como no jogo comum; na Forja ninguém põe tocha, e por isso lá ele é mais lento.
- Nada do que vestem cai. O esqueleto wither da Forja deixa o saque de esqueleto comum: **nenhuma caveira**, para não virar fábrica de Wither.
- Peso para o servidor: no pior caso 12 criaturas numa morada, e só com gente espalhada por três salas ao mesmo tempo.
